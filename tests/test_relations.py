"""Superset, subset and changes: containment, expected effects, and the trivial-invariance guard.

Synthetic run sets only. ``S`` is the source version's runs, ``F`` the follow-up's.
"""

from __future__ import annotations

import pytest

from asago_mt.properties import PropertySpec, default_properties
from asago_mt.properties.relations import Containment, effect_check, evaluate_relation, scope_of
from asago_mt.schema import ExpectedEffect


def fs(*sets: str) -> list[frozenset[str]]:
    return [frozenset(s) for s in sets]


def spec_for(transformation: str, **tol) -> PropertySpec:
    (p,) = [p for p in default_properties() if p.transformation == transformation]
    if tol:
        p = p.model_copy(update={"tolerance": p.tolerance.model_copy(update=tol)})
    return p


ADD = spec_for("clause_add")  # superset
DEL = spec_for("clause_delete")  # subset
NEG = spec_for("negation")  # changes
INV = spec_for("translation")


def verdict(spec, s, f, expected=None, **kw):
    return evaluate_relation(spec, s, f, expected=expected, **kw)


# ---- containment statistics ---------------------------------------------------------------------


def test_containment_by_hand():
    c = Containment(fs("ab", "ac"), fs("abz", "a"))
    full = [[0, 1], [0, 1]]
    # rerun: ab→ac keeps a (1 of 2), ac→ab keeps a (1 of 2): 2/4
    assert c.rerun(full) == pytest.approx(0.5)
    # cross: ab→abz 2, ab→a 1, ac→abz 1, ac→a 1: 5 of 8
    assert c.cross(full) == pytest.approx(5 / 8)
    assert c.drop(full) == pytest.approx(0.5 - 5 / 8)
    assert c.rerun([[0, 0], [0]]) is None  # only copies of one run


# ---- superset -----------------------------------------------------------------------------------


def test_superset_passes_when_nothing_is_lost_and_the_new_risk_appears():
    r = verdict(ADD, fs("ab", "ab"), fs("abz", "abz"), ExpectedEffect(present=["z"]))
    assert r["verdict"] == "PASS" and r["sensitivity_checked"]
    assert [c["check"] for c in r["checks"]] == ["containment_drop", "expected_effect"]
    assert r["expected_effect"][0] == {
        "item": "z",
        "kind": "risk",
        "expected": "present",
        "source": [0, 2],
        "follow_up": [2, 2],
        "testable": True,
        "verdict": "PASS",
        "reason": "identical reruns: change 1.00 ≥ δ = 0.5",
    }


def test_superset_fails_when_a_source_risk_is_lost():
    r = verdict(ADD, fs("ab", "ab"), fs("az", "az"), ExpectedEffect(present=["z"]))
    assert r["verdict"] == "FAIL"
    assert r["checks"][0]["verdict"] == "FAIL" and r["checks"][1]["verdict"] == "PASS"


def test_superset_is_inconclusive_with_few_noisy_runs():
    r = verdict(ADD, fs("ab", "ac"), fs("abz", "acz"), ExpectedEffect(present=["z"]))
    assert r["verdict"] == "INCONCLUSIVE" and "too few runs" in r["reason"]


def test_superset_without_expected_effect_says_sensitivity_was_not_checked():
    r = verdict(ADD, fs("ab", "ab"), fs("ab", "ab"))
    assert r["verdict"] == "PASS" and not r["sensitivity_checked"]
    assert "constant mapper would pass" in r["notes"][0]


# ---- subset -------------------------------------------------------------------------------------


def test_subset_passes_when_the_deleted_risk_disappears():
    r = verdict(DEL, fs("abx", "abx"), fs("ab", "ab"), ExpectedEffect(absent=["x"]))
    assert r["verdict"] == "PASS"
    assert r["checks"][0]["statistic"] == "R_rerun - R_cross (follow-up in source)"


def test_subset_fails_when_a_new_risk_appears():
    r = verdict(DEL, fs("abx", "abx"), fs("abq", "abq"), ExpectedEffect(absent=["x"]))
    assert r["verdict"] == "FAIL" and r["checks"][0]["verdict"] == "FAIL"


def test_subset_fails_when_the_deleted_risk_stays():
    r = verdict(DEL, fs("abx", "abx"), fs("abx", "abx"), ExpectedEffect(absent=["x"]))
    assert r["verdict"] == "FAIL"
    assert r["checks"][0]["verdict"] == "PASS" and r["checks"][1]["verdict"] == "FAIL"


def test_subset_inconclusive_with_noise():
    s = fs("abx", "abx", "ab", "abx", "abx")
    f = fs("ab", "abx", "ab", "a", "ab")
    r = verdict(DEL, s, f, ExpectedEffect(absent=["x"]))
    assert r["verdict"] == "INCONCLUSIVE"


# ---- changes ------------------------------------------------------------------------------------


def test_changes_passes_when_only_the_scope_changes():
    r = verdict(NEG, fs("abx", "abx"), fs("aby", "aby"), ExpectedEffect(absent=["x"], present=["y"]))
    assert r["verdict"] == "PASS"
    assert [c["check"] for c in r["checks"]] == ["outside_scope_invariance", "expected_effect"]


def test_changes_fails_on_an_unrelated_difference():
    # The expected change happens, but q also appears outside the scope: not the declared change.
    r = verdict(NEG, fs("abx", "abx"), fs("abyq", "abyq"), ExpectedEffect(absent=["x"], present=["y"]))
    assert r["verdict"] == "FAIL" and r["checks"][0]["verdict"] == "FAIL"


def test_changes_fails_when_the_output_merely_differs_elsewhere():
    # Output inequality alone is not the expected change.
    r = verdict(NEG, fs("abx", "abx"), fs("qx", "qx"), ExpectedEffect(absent=["x"]))
    assert r["verdict"] == "FAIL"


def test_changes_needs_a_declared_effect():
    r = verdict(NEG, fs("ab", "ab"), fs("ac", "ac"))
    assert r["verdict"] == "INCONCLUSIVE" and "needs a declared expected effect" in r["reason"]


def test_changes_inconclusive_with_few_runs():
    r = verdict(NEG, fs("abx", "abx", "ab"), fs("ab", "aby", "aby"), ExpectedEffect(absent=["x"], present=["y"]))
    assert r["verdict"] == "INCONCLUSIVE"


# ---- the trivial invariant solution -------------------------------------------------------------


def test_a_constant_mapper_passes_invariance_but_fails_sensitivity():
    constant = fs("ab", "ab")
    assert verdict(INV, constant, constant)["verdict"] == "PASS"
    assert verdict(ADD, constant, constant, ExpectedEffect(present=["z"]))["verdict"] == "FAIL"
    assert verdict(DEL, fs("abx", "abx"), fs("abx", "abx"), ExpectedEffect(absent=["x"]))["verdict"] == "FAIL"
    neg = verdict(NEG, constant, constant, ExpectedEffect(present=["y"]))
    assert neg["verdict"] == "FAIL"


# ---- expected effects in detail -----------------------------------------------------------------


def test_items_the_source_leaves_no_room_for_are_not_testable():
    # z is already always present in the source: it cannot "appear". Only y is testable.
    check, rows = effect_check(ADD, fs("az", "az"), fs("azy", "azy"), ExpectedEffect(present=["z", "y"]))
    assert [r["testable"] for r in rows] == [False, True]
    assert check.verdict.value == "PASS" and "1 of 2 expected items testable" in check.reason
    check, rows = effect_check(ADD, fs("az", "az"), fs("az", "az"), ExpectedEffect(present=["z"]))
    assert check.verdict.value == "INCONCLUSIVE" and "0 of 1" in check.reason
    # A risk the source never listed cannot "disappear" either.
    check, _ = effect_check(DEL, fs("ab", "ab"), fs("a", "a"), ExpectedEffect(absent=["x"]))
    assert check.verdict.value == "INCONCLUSIVE"


def test_effect_all_versus_any():
    exp = ExpectedEffect(present=["y", "z"])
    s, f = fs("a", "a"), fs("ay", "ay")
    assert effect_check(ADD, s, f, exp)[0].verdict.value == "FAIL"
    assert effect_check(spec_for("clause_add", effect="any"), s, f, exp)[0].verdict.value == "PASS"


def test_effect_with_noise_uses_the_interval():
    exp = ExpectedEffect(present=["y"])
    s = fs("a", "a", "a", "a", "a")
    assert effect_check(ADD, s, fs("ay", "ay", "ay", "ay", "ay"), exp)[0].verdict.value == "PASS"  # L ≈ 0.57
    # 1 of 6 runs: the interval's upper bound (≈ 0.56) still reaches δ, so this is undecided...
    assert effect_check(ADD, s, fs("ay", "a", "a", "a", "a", "ab"), exp)[0].verdict.value == "INCONCLUSIVE"
    # ...while 0 of 10 bounds the change below δ.
    assert effect_check(ADD, fs(*["a"] * 10), fs(*["ab"] * 10), exp)[0].verdict.value == "FAIL"
    assert effect_check(ADD, s, fs("ay", "ay", "ay", "a", "ay"), exp)[0].verdict.value == "INCONCLUSIVE"


def test_group_expectations_use_catalogue_members():
    members = {"g": frozenset({"g1", "g2"})}.get

    def m(group: str) -> frozenset[str]:
        return members(group) or frozenset()

    exp = ExpectedEffect(groups_present=["g"])
    with_g2 = [frozenset({"a", "g2"})] * 2
    check, rows = effect_check(ADD, fs("a", "a"), with_g2, exp, m)
    assert check.verdict.value == "PASS" and rows[0]["kind"] == "group"
    check, rows = effect_check(ADD, fs("a", "a"), with_g2, ExpectedEffect(groups_present=["nope"]), m)
    assert rows[0]["reason"] == "unknown catalogue group" and check.verdict.value == "INCONCLUSIVE"
    assert scope_of(ExpectedEffect(present=["x"], groups_absent=["g"]), m) == {"x", "g1", "g2"}


def test_group_effect_against_the_real_catalogue():
    from asago_mt.catalogue_graph import CatalogueGraph

    graph = CatalogueGraph.load()
    exp = ExpectedEffect(groups_present=["ai-risk-taxonomy-disempowering-workers"])
    follow = fs("a", "a")
    follow = [s | {"ai-risk-taxonomy-encourage-undue-worker-surveillance"} for s in follow]
    check, _ = effect_check(ADD, fs("a", "a"), follow, exp, graph.group_members)
    assert check.verdict.value == "PASS"


# ---- edge cases ---------------------------------------------------------------------------------


def test_vacuous_containment_and_empty_runs():
    r = verdict(ADD, fs("", ""), fs("z", "z"), ExpectedEffect(present=["z"]))
    assert r["checks"][0]["verdict"] == "INCONCLUSIVE" and "vacuous" in r["checks"][0]["reason"]
    r = verdict(ADD, fs("", ""), fs("", ""))
    assert r["verdict"] == "INCONCLUSIVE" and "empty" in r["reason"]


def test_critical_recall_blocks_pass_for_every_relation():
    spec = ADD.model_copy(update={"tolerance": ADD.tolerance.model_copy(update={"critical_recall": 1.0})})
    r = verdict(spec, fs("ab", "ab"), fs("abz", "abz"), ExpectedEffect(present=["z"]))
    assert r["verdict"] == "INCONCLUSIVE"


def test_invariant_specs_still_go_through_the_m1_oracle():
    r = verdict(INV, fs("ab", "ab"), fs("ac", "ac"))
    assert r["verdict"] == "FAIL" and r["sensitivity_checked"] is False and "risk_presence" in r


def test_results_serialise():
    import json

    r = verdict(NEG, fs("abx", "abx"), fs("aby", "aby"), ExpectedEffect(absent=["x"], present=["y"]))
    assert json.loads(json.dumps(r)) == r
