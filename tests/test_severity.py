"""Severity policies, severity-aware metrics, and the critical-risk preservation check."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from asago_mt.catalogue_graph import CatalogueGraph
from asago_mt.properties import default_properties
from asago_mt.properties.relations import evaluate_relation
from asago_mt.properties.severity_checks import severity_check
from asago_mt.schema import ExpectedEffect
from asago_mt.severity import Severity, SeverityPolicy, load_policies, load_policy, uniform_policy

ROOT = Path(__file__).resolve().parents[1]
POLICY = {
    "id": "test",
    "domain": "testing",
    "provenance": {"author": "tests", "basis": "made up", "reviewed": True},
    "groups": {"g": "medium"},
    "variants": {"health-data": "critical"},
    "risks": {"c": "critical", "h": "high", "parent": "low"},
}
GROUPS = {"g1": "g", "g2": "g", "parent---other": "g"}


def sev(**over) -> Severity:
    return Severity(SeverityPolicy.model_validate(POLICY | over), GROUPS.get)


def fs(*sets: str) -> list[frozenset[str]]:
    return [frozenset(s) for s in sets]


def spec(transformation: str = "translation", **tol):
    (p,) = [p for p in default_properties() if p.transformation == transformation]
    return p.model_copy(update={"tolerance": p.tolerance.model_copy(update=tol)}) if tol else p


# ---- policy -------------------------------------------------------------------------------------


def test_lookup_order():
    s = sev()
    assert s.level("c") == "critical" and s.level("h") == "high"
    assert s.level("parent---health-data") == "critical"  # variant suffix
    assert s.level("parent---other") == "medium"  # a "risks" entry for the parent is not inherited
    assert s.level("parent") == "low"
    assert s.level("g1") == "medium" and s.level("nowhere") is None
    assert s.weight("c") == 4 and s.weight("nowhere") == 1
    assert s.at_least("c", "high") and s.at_least("h", "high") and not s.at_least("g1", "high")


@pytest.mark.parametrize(
    "bad",
    [
        {"weights": {"critical": 4}},
        {"weights": {"critical": -1, "high": 3, "medium": 2, "low": 1, "unrated": 1}},
        {"groups": {"g": "severe"}},
        {"id": "Bad Id"},
        {"provenance": {"author": "x"}},
        {"requirements": {"critical_recall": 2}},
    ],
)
def test_invalid_policies(bad):
    with pytest.raises(ValidationError):
        SeverityPolicy.model_validate(POLICY | bad)


def test_load_policies(tmp_path):
    assert load_policies(None) == {} and load_policies(tmp_path / "missing") == {}
    (tmp_path / "a.yaml").write_text(yaml.safe_dump(POLICY))
    assert list(load_policies(tmp_path)) == ["testing"]
    (tmp_path / "b.yaml").write_text(yaml.safe_dump(POLICY | {"id": "other"}))
    with pytest.raises(ValueError, match="two severity policies"):
        load_policies(tmp_path)


def test_the_healthcare_draft():
    pol = load_policy(ROOT / "benchmark/severity/healthcare.yaml")
    graph = CatalogueGraph.load()
    assert not pol.reviewed  # a draft until a person reviews it
    assert all(graph.group_members(g) for g in pol.groups), "every rated group exists in the catalogue"
    s = Severity(pol, graph.group_of)
    assert s.level("ai-risk-taxonomy-unauthorized-disclosure---health-data") == "critical"
    assert s.level("ai-risk-taxonomy-unauthorized-disclosure---educational-records") == "high"
    assert s.level("atlas-hallucination") == "critical"
    assert s.level("ai-risk-taxonomy-lobbying") == "low"
    assert s.describe()["reviewed"] is False


# ---- metrics and the check ----------------------------------------------------------------------


def test_metrics_by_hand():
    # Source keeps c (critical) and h (high) and g1 (medium); the follow-up drops h.
    check, ev = severity_check(spec(), [frozenset({"c", "h", "g1"})] * 2, [frozenset({"c", "g1"})] * 2, sev())
    assert ev["critical_recall"]["estimate"] == 1.0
    assert ev["high_risk_recall"]["estimate"] == 0.5
    assert ev["severity_weighted_recall"]["estimate"] == pytest.approx((4 + 2) / (4 + 3 + 2), abs=1e-4)
    assert ev["severity_weighted_jaccard"]["estimate"] == pytest.approx(6 / 9, abs=1e-4)
    assert check.verdict.value == "PASS" and ev["critical_risk_violations"] == []


def test_critical_loss_fails_even_when_overall_agreement_is_high():
    many = {f"x{i}" for i in range(30)}
    a = [frozenset(many | {"c"})] * 2
    b = [frozenset(many)] * 2
    r = evaluate_relation(spec(), a, b, severity=sev())
    jac = next(c for c in r["checks"] if c["check"] == "jaccard_drop")
    crit = next(c for c in r["checks"] if c["check"] == "critical_recall")
    assert jac["verdict"] == "PASS" and crit["verdict"] == "FAIL"  # ΔJ ≈ 0.03 < ε, but c is lost
    assert r["verdict"] == "FAIL" and r["evidence"]["severity"]["critical_risk_violations"] == ["c"]


def test_critical_recall_inconclusive_with_noise_and_few_runs():
    check, _ = severity_check(spec(), [frozenset({"c"}), frozenset({"c", "a"})], [frozenset({"c"}), frozenset()], sev())
    assert check.verdict.value == "INCONCLUSIVE" and "needs ≥ 5 runs" in check.reason


def test_critical_recall_with_enough_noisy_runs():
    s = [frozenset({"c", "a"})] * 3 + [frozenset({"c"})] * 3
    assert severity_check(spec(), s, [frozenset({"c"})] * 6, sev())[0].verdict.value == "PASS"
    lost = [frozenset({"c"})] * 2 + [frozenset()] * 4
    assert severity_check(spec(), s, lost, sev())[0].verdict.value == "FAIL"


def test_nothing_to_preserve_and_no_policy():
    check, _ = severity_check(spec(), fs("ab", "ab"), fs("ab", "ab"), sev())
    assert check.verdict.value == "PASS" and check.reason.startswith("vacuous")
    assert severity_check(spec(), fs("a"), fs("a"), None) == (None, None)  # nobody asked
    check, ev = severity_check(spec(critical_recall=1.0), fs("a"), fs("a"), None)
    assert check.verdict is None and "no severity policy" in check.reason and ev is None


def test_requirement_from_policy_or_property():
    a, b = [frozenset({"c", "c2"})] * 2, [frozenset({"c"})] * 2
    two = sev(risks={"c": "critical", "c2": "critical"})
    assert severity_check(spec(), a, b, two)[0].verdict.value == "FAIL"  # policy default 1.0
    assert severity_check(spec(critical_recall=0.5), a, b, two)[0].verdict.value == "PASS"
    lax = sev(risks={"c": "critical", "c2": "critical"}, requirements={"critical_recall": 0.5})
    assert severity_check(spec(), a, b, lax)[0].verdict.value == "PASS"


def test_risks_expected_to_change_are_excluded():
    deletion = spec("clause_delete")
    r = evaluate_relation(
        deletion,
        [frozenset({"c", "a"})] * 2,
        [frozenset({"a"})] * 2,
        expected=ExpectedEffect(absent=["c"]),
        severity=sev(),
    )
    crit = next(c for c in r["checks"] if c["check"] == "critical_recall")
    assert crit["verdict"] == "PASS" and crit["reason"].startswith("vacuous")  # c was expected to go
    assert r["evidence"]["severity"]["excluded"] == ["c"]


def test_unreviewed_policy_marks_the_verdict_provisional():
    r = evaluate_relation(
        spec(), fs("ab", "ab"), fs("ab", "ab"), severity=sev(provenance={"author": "x", "basis": "y"})
    )
    assert r["provisional"] == ["severity policy not reviewed"] and r["reason"].startswith("provisional")
    r = evaluate_relation(spec(), fs("ab", "ab"), fs("ab", "ab"), severity=sev())
    assert r["provisional"] == [] and not r["reason"].startswith("provisional")
    add = evaluate_relation(spec("clause_add"), fs("a", "a"), fs("az", "az"), expected=ExpectedEffect(present=["z"]))
    assert add["provisional"] == ["expected effect not reviewed"]


# ---- uniform fallback ---------------------------------------------------------------------------


def test_uniform_policy_treats_every_risk_equally():
    u = Severity(uniform_policy(), GROUPS.get)
    for rid in ("c", "g1", "parent---health-data", "nowhere"):
        assert u.level(rid) is None and u.weight(rid) == 1 and not u.at_least(rid, "low")
    d = u.describe()
    assert d["uniform"] is True and d["id"] == "uniform" and d["reviewed"] is True
    assert sev().describe()["uniform"] is False
    with pytest.raises(ValidationError, match="uniform policy rates no"):
        SeverityPolicy.model_validate(POLICY | {"uniform": True})


def test_uniform_severity_reports_plain_recall_and_adds_no_check():
    u = Severity(uniform_policy())
    a, b = fs("abcd", "abcd"), fs("ab", "ab")
    for p in (spec(), spec(critical_recall=1.0)):  # even when the property asks for critical recall
        check, ev = severity_check(p, a, b, u)
        assert check is None
        assert ev["severity_weighted_recall"]["estimate"] == pytest.approx(0.5)  # plain recall
        assert ev["severity_weighted_jaccard"]["estimate"] == pytest.approx(0.5)  # plain Jaccard
        assert "critical_recall" not in ev and ev["critical_risk_violations"] == []
        assert ev["policy"]["uniform"] and "uniform severity" in ev["note"]


@pytest.mark.parametrize(
    ("follow", "verdict"),
    [("ab", "PASS"), ("cd", "FAIL")],
)
def test_uniform_severity_leaves_the_verdict_to_the_tolerance(follow, verdict):
    u = Severity(uniform_policy())
    r = evaluate_relation(spec(critical_recall=1.0), fs("ab", "ab"), fs(follow, follow), severity=u)
    assert r["verdict"] == verdict and r["provisional"] == []
    assert [c["check"] for c in r["checks"]] == ["jaccard_drop"]
    assert r["evidence"]["severity"]["policy"]["uniform"]
    # The same property without any severity information cannot PASS: critical recall is unknown.
    none = evaluate_relation(spec(critical_recall=1.0), fs("ab", "ab"), fs("ab", "ab"))
    assert none["verdict"] == "INCONCLUSIVE"


def test_uniform_severity_with_too_few_noisy_runs_is_inconclusive():
    u = Severity(uniform_policy())
    r = evaluate_relation(spec(), fs("ab", "abc"), fs("ab", "ab"), severity=u)
    assert r["verdict"] == "INCONCLUSIVE" and r["evidence"]["severity"]["policy"]["uniform"]
