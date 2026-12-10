"""Property specs, evidence statistics, risk presence and the invariant property oracle.

All on small synthetic run sets; no mapper or LLM involved.
"""

from __future__ import annotations

import pytest
import yaml
from pydantic import ValidationError

from asago_mt.properties import (
    DEFAULT_PROPERTIES,
    Check,
    PropertySpec,
    Verdict,
    combine,
    decide_invariant,
    default_properties,
    evaluate_invariant,
    load_properties,
    risk_differences,
    risk_presence,
    transformation_of,
)
from asago_mt.properties.evidence import TwoGroups
from asago_mt.stats import Interval, language_permutation_test


def fs(*sets: str) -> list[frozenset[str]]:
    """``fs("ab", "abc")`` → two runs {a, b} and {a, b, c}."""
    return [frozenset(s) for s in sets]


def spec(**over) -> PropertySpec:
    base = DEFAULT_PROPERTIES[0].model_dump()
    for k, v in over.items():
        if isinstance(v, dict):
            base[k] = {**base[k], **v}
        else:
            base[k] = v
    return PropertySpec.model_validate(base)


NOISY = fs("ab", "abc", "ac", "abc", "ab")


def _ci(est, lo, hi):
    return Interval(est, lo, hi, 0.95, "test", 100)


# ---- specification ------------------------------------------------------------------------------


def test_default_properties():
    ids = [p.id for p in default_properties()]
    assert ids[:2] == ["language_invariance", "paraphrase_invariance"]
    from asago_mt.transformations import REGISTRY

    assert sorted(p.transformation for p in default_properties()) == sorted(REGISTRY)
    assert all(p.relation == REGISTRY[p.transformation].relation for p in default_properties())
    p = default_properties()[0]
    assert p.relation == "invariant" and p.transformation == "translation"
    assert p.tolerance.jaccard_drop == 0.05 and p.tolerance.metric == "jaccard"
    assert p.tolerance.critical_recall is None and p.tolerance.risk_presence_diff is None
    assert (p.statistics.confidence_level, p.statistics.min_runs, p.statistics.bootstrap_resamples) == (0.95, 5, 2000)
    # Copies: changing one does not change the module default.
    p.tolerance.jaccard_drop = 0.5
    assert DEFAULT_PROPERTIES[0].tolerance.jaccard_drop == 0.05


def test_spec_round_trips_through_json_and_yaml(tmp_path):
    p = spec(tolerance={"jaccard_drop": 0.1, "critical_recall": 1.0, "risk_presence_diff": 0.4})
    assert PropertySpec.model_validate_json(p.model_dump_json()) == p
    f = tmp_path / "props.yaml"
    f.write_text(yaml.safe_dump({"properties": [p.model_dump(mode="json")]}))
    assert load_properties(f) == [p]


def test_load_properties_from_minimal_yaml(tmp_path):
    f = tmp_path / "props.yaml"
    f.write_text(
        """
properties:
  - id: language_invariance
    name: Cross-lingual Risk Invariance
    relation: invariant
    transformation: translation
    output: {type: risk_set}
    tolerance: {jaccard_drop: 0.05, critical_recall: 1.0}
  - {id: added_restriction, name: Monotone, relation: superset, transformation: translation}
"""
    )
    a, b = load_properties(f)
    assert a.tolerance.critical_recall == 1.0 and a.statistics.min_runs == 5
    assert b.relation == "superset"


@pytest.mark.parametrize("relation", ["invariant", "changes", "superset", "subset"])
def test_every_relation_kind_is_accepted(relation):
    assert spec(relation=relation).relation == relation


@pytest.mark.parametrize(
    "bad",
    [
        {"relation": "equal"},
        {"id": "Has Spaces"},
        {"transformation": "summarise"},
        {"tolerance": {"jaccard_drop": 1.5}},
        {"tolerance": {"metric": "dice"}},
        {"statistics": {"min_runs": 1}},
        {"statistics": {"confidence_level": 0.4}},
        {"surprise": 1},
    ],
)
def test_invalid_specs_are_rejected(bad):
    with pytest.raises(ValidationError):
        spec(**bad)


def test_duplicate_property_ids_are_rejected(tmp_path):
    f = tmp_path / "props.yaml"
    p = DEFAULT_PROPERTIES[0].model_dump(mode="json")
    f.write_text(yaml.safe_dump({"properties": [p, p]}))
    with pytest.raises(ValueError, match="duplicate property id"):
        load_properties(f)


@pytest.mark.parametrize(
    ("source", "follow", "expected"),
    [
        ("en", "de", "translation"),
        ("en", "en/para_light", "paraphrase"),
        ("en", "en/para_heavy", "paraphrase"),
        ("en", "en/reordered", "same_language_variant"),
        ("en/para_light", "fr", "translation"),
    ],
)
def test_transformation_of(source, follow, expected):
    assert transformation_of(source, follow) == expected


# ---- evidence statistics ------------------------------------------------------------------------


def test_delta_estimate_equals_the_permutation_statistic():
    a, b = NOISY, fs("ab", "ab", "abd", "b", "abd")
    g = TwoGroups(a, b)
    perm = language_permutation_test(a, b)
    full = [list(range(5)), list(range(5))]
    assert g.within("jaccard")(full) == pytest.approx(perm.within)
    assert g.cross("jaccard")(full) == pytest.approx(perm.cross)
    assert g.delta("jaccard")(full) == pytest.approx(perm.delta)


def test_within_never_pairs_a_run_with_its_copy():
    g = TwoGroups(fs("a", "b"), fs("a", "b"))
    assert g.within("jaccard")([[0, 0], [1, 1]]) is None  # only copies: undefined
    assert g.within("jaccard")([[0, 1], [0, 0]]) == 0.0  # {a} vs {b}; the B copies are skipped


def test_retention_and_violation_rate():
    g = TwoGroups(fs("abc", "abc"), fs("ab", "abd"))
    full = [[0, 1], [0, 1]]
    assert g.retention(full) == pytest.approx(4 / 6)  # 2 of 3 risks kept in each of 4 pairs
    # Stable: A {a,b,c}, B {a,b}; c is stable in A and absent from all of B; d is not stable.
    assert g.violation_rate(full) == pytest.approx(1 / 3)
    assert TwoGroups(fs("", ""), fs("", "")).violation_rate(full) == 0.0
    assert TwoGroups(fs(""), fs("a")).retention([[0], [0]]) is None


def test_chance_corrected_agreement_needs_a_universe():
    g = TwoGroups(fs("ab", "ab"), fs("ab", "ac"))
    assert g.cross("chance_corrected_jaccard")([[0, 1], [0, 1]]) is None
    g = TwoGroups(fs("ab", "ab"), fs("ab", "ac"), universe=4)
    assert g.within("chance_corrected_jaccard")([[0, 1], [0, 1]]) is not None


def test_deterministic_and_all_empty():
    assert TwoGroups(fs("ab", "ab"), fs("a", "a")).deterministic(2)
    assert not TwoGroups(fs("ab", "ab"), fs("a", "a")).deterministic(3)
    assert not TwoGroups(fs("ab", "ab"), fs("a", "b")).deterministic(2)
    assert TwoGroups(fs("", ""), fs("", "")).all_empty()
    assert not TwoGroups(fs("", ""), fs("", "a")).all_empty()


# ---- decision rule ------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("interval", "runs", "kw", "verdict", "fragment"),
    [
        (_ci(0.01, -0.02, 0.04), (5, 5), {}, Verdict.PASS, "at or below"),
        (_ci(0.05, 0.0, 0.05), (5, 5), {}, Verdict.PASS, "at or below"),  # boundary: U = ε passes
        (_ci(0.3, 0.2, 0.4), (5, 5), {}, Verdict.FAIL, "above"),
        (_ci(0.04, -0.1, 0.2), (5, 5), {}, Verdict.INCONCLUSIVE, "contains"),
        (_ci(0.3, 0.2, 0.4), (4, 5), {}, Verdict.INCONCLUSIVE, "too few runs"),
        (_ci(0.01, 0.0, 0.02), (2, 2), {}, Verdict.INCONCLUSIVE, "too few runs"),
        (_ci(None, None, None), (1, 1), {}, Verdict.INCONCLUSIVE, "undefined"),
        (_ci(0.03, None, None), (5, 5), {}, Verdict.INCONCLUSIVE, "no confidence interval"),
        (_ci(0.0, 0.0, 0.0), (2, 2), {"deterministic": True}, Verdict.PASS, "deterministic"),
        (_ci(0.4, 0.4, 0.4), (2, 2), {"deterministic": True}, Verdict.FAIL, "deterministic"),
        (_ci(0.0, 0.0, 0.0), (5, 5), {"all_empty": True}, Verdict.INCONCLUSIVE, "empty"),
    ],
)
def test_decide_invariant(interval, runs, kw, verdict, fragment):
    v, reason = decide_invariant(interval, 0.05, runs=runs, min_runs=5, **kw)
    assert v is verdict
    assert fragment in reason


def test_combine():
    p = Check("x", Verdict.PASS, "ok")
    f = Check("y", Verdict.FAIL, "bad")
    i = Check("z", Verdict.INCONCLUSIVE, "unsure")
    n = Check("c", None, "not evaluated")
    assert combine([p, p])[0] is Verdict.PASS
    assert combine([p, f, i])[0] is Verdict.FAIL
    assert combine([p, i])[0] is Verdict.INCONCLUSIVE
    assert combine([p, n])[0] is Verdict.INCONCLUSIVE  # a declared check that cannot run blocks PASS
    assert combine([])[0] is Verdict.INCONCLUSIVE


# ---- end to end: evaluate_invariant ------------------------------------------------------------


def _verdict(a, b, **over):
    return evaluate_invariant(spec(**over), a, b)


def test_positive_stable_core_with_small_noise_passes():
    a = fs(*("abcdefghijklmnopqrst" + x for x in "uvwxyzABCD"))
    b = fs(*("abcdefghijklmnopqrst" + x for x in "EFGHIJKLMN"))
    r = _verdict(a, b)
    assert r["verdict"] == "PASS"
    assert not r["deterministic"]
    (check,) = r["checks"]
    assert check["check"] == "jaccard_drop" and check["upper"] <= 0.05


def test_negative_shifted_risks_fail():
    a = fs(*("abcd" + x for x in "uvwxy"))
    b = fs(*("abef" + x for x in "UVWXY"))
    r = _verdict(a, b)
    assert r["verdict"] == "FAIL"
    assert r["checks"][0]["lower"] > 0.05
    # Stable: A {a,b,c,d}, B {a,b,e,f}; c, d lost and e, f gained: 4 of 6.
    assert r["evidence"]["violation_rate"]["estimate"] == pytest.approx(4 / 6, abs=1e-4)


def test_non_significant_permutation_test_is_not_a_pass():
    # The old rule calls this "consistent within noise" (p = 1). The interval for ΔJ is wide
    # and contains ε, so the property is undecided, not satisfied.
    a, b = NOISY, list(reversed(NOISY))
    assert language_permutation_test(a, b).p_value == 1.0
    r = _verdict(a, b)
    assert r["verdict"] == "INCONCLUSIVE"
    assert "contains ε" in r["reason"]


def test_deterministic_runs_are_decided_exactly():
    assert _verdict(fs("ab", "ab"), fs("ab", "ab"))["verdict"] == "PASS"
    r = _verdict(fs("ab", "ab"), fs("ac", "ac"))
    assert r["verdict"] == "FAIL" and r["deterministic"]
    assert r["checks"][0]["estimate"] == pytest.approx(1 - 1 / 3, abs=1e-4)  # reports round to 4 places


def test_deterministic_needs_enough_identical_reruns():
    r = _verdict(fs("ab", "ab"), fs("ab", "ab"), statistics={"deterministic_min_runs": 3})
    assert r["verdict"] == "INCONCLUSIVE" and not r["deterministic"]


def test_two_noisy_runs_are_inconclusive():
    r = _verdict(fs("ab", "ac"), fs("ab", "bc"))
    assert r["verdict"] == "INCONCLUSIVE" and "too few runs" in r["reason"]


def test_single_runs_are_inconclusive():
    r = _verdict(fs("ab"), fs("ab"))
    assert r["verdict"] == "INCONCLUSIVE" and "undefined" in r["reason"]


def test_empty_outputs_are_inconclusive_not_a_trivial_pass():
    r = _verdict(fs("", ""), fs("", ""))
    assert r["verdict"] == "INCONCLUSIVE" and "empty" in r["reason"]


def test_one_side_empty_fails():
    assert _verdict(fs("ab", "ab"), fs("", ""))["verdict"] == "FAIL"


def test_small_universe_chance_corrected_metric():
    a, b = fs("ab", "ab"), fs("ab", "ab")
    r = evaluate_invariant(spec(tolerance={"metric": "chance_corrected_jaccard"}), a, b, universe=3)
    assert r["verdict"] == "PASS"
    r = evaluate_invariant(spec(tolerance={"metric": "chance_corrected_jaccard"}), a, b)
    assert r["verdict"] == "INCONCLUSIVE" and r["checks"][0]["evaluated"] is False


def test_critical_recall_is_declared_but_blocks_pass():
    r = _verdict(fs("ab", "ab"), fs("ab", "ab"), tolerance={"critical_recall": 1.0})
    assert r["verdict"] == "INCONCLUSIVE"
    crit = next(c for c in r["checks"] if c["check"] == "critical_recall")
    assert crit["evaluated"] is False and "severity" in crit["reason"]


def test_no_tolerance_declared_is_inconclusive():
    r = _verdict(fs("ab", "ab"), fs("ab", "ab"), tolerance={"jaccard_drop": None})
    assert r["verdict"] == "INCONCLUSIVE" and r["checks"] == []


def test_risk_presence_tolerance():
    ok = _verdict(fs("ab", "ab"), fs("ab", "ab"), tolerance={"risk_presence_diff": 0.2})
    assert [c["verdict"] for c in ok["checks"]] == ["PASS", "PASS"]
    bad = _verdict(fs("abc", "abc"), fs("ab", "ab"), tolerance={"jaccard_drop": 0.5, "risk_presence_diff": 0.2})
    assert [c["verdict"] for c in bad["checks"]] == ["PASS", "FAIL"] and bad["verdict"] == "FAIL"


def test_evaluate_rejects_other_relations():
    with pytest.raises(ValueError):
        evaluate_invariant(spec(relation="superset"), fs("a"), fs("a"))


def test_evaluation_is_reproducible_and_serialisable():
    import json

    a, b = NOISY, fs("ab", "ab", "abd", "b", "abd")
    r1, r2 = _verdict(a, b), _verdict(a, b)
    assert r1 == r2
    assert json.loads(json.dumps(r1)) == r1
    assert set(r1["evidence"]) == {
        "within",
        "cross",
        "delta",
        "chance_corrected_within",
        "chance_corrected_cross",
        "chance_corrected_delta",
        "retention",
        "violation_rate",
    }


# ---- risk presence ------------------------------------------------------------------------------


def test_risk_presence_rates():
    p = risk_presence(fs("ab", "a", "ac", "a"))
    assert sorted(p) == ["a", "b", "c"]
    assert (p["a"].presence_count, p["a"].run_count, p["a"].presence_rate) == (4, 4, 1.0)
    assert p["b"].presence_rate == 0.25
    assert p["a"].rate.upper == 1.0 and p["a"].rate.lower < 1.0
    d = p["b"].as_dict()
    assert d["presence_count"] == 1 and d["run_count"] == 4 and d["lower"] < 0.25 < d["upper"]
    assert risk_presence([]) == {}
    assert risk_presence(fs("", "")) == {}


def test_risk_differences_sorted_and_decided():
    a = fs(*["ab"] * 5)
    b = fs(*["a"] * 5)
    rows = risk_differences(a, b, tolerance=0.2, min_runs=5)
    assert [r.risk_id for r in rows] == ["b", "a"]
    b_row, a_row = rows
    assert b_row.difference.estimate == 1.0 and b_row.verdict is Verdict.FAIL
    assert a_row.difference.estimate == 0.0 and a_row.verdict is Verdict.INCONCLUSIVE  # 5 runs: interval too wide
    assert rows[0].as_dict()["source"] == [5, 5] and rows[0].as_dict()["follow_up"] == [0, 5]


def test_risk_differences_small_runs_and_deterministic():
    rows = risk_differences(fs("a", "a"), fs("a", "a"), tolerance=0.1, min_runs=5)
    assert rows[0].verdict is Verdict.INCONCLUSIVE
    rows = risk_differences(fs("a", "a"), fs("a", "a"), tolerance=0.1, min_runs=5, deterministic=True)
    assert rows[0].verdict is Verdict.PASS
    assert risk_differences(fs("a"), fs("b"))[0].verdict is None  # no tolerance → reported, not decided
