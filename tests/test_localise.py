from __future__ import annotations

from asago_mt.adapters.policy_mapper import parse_trace
from asago_mt.localise import Stage, locate_loss
from tests.factory import make_trace


def T(run_id: str, data):
    return parse_trace(data, case_id=run_id.split("#")[0], run_id=run_id)


KEPT = T(
    "en#1",
    make_trace(
        ["a", "p---x", "s"],
        retrieved=["a", "p"],
        expansion=["s"],
        variants_offered={"p": ["p---x"]},
        queries=["english query"],
    ),
)


def test_never_retrieved():
    lost = T("es#1", make_trace(["b"], retrieved=["b", "c"], queries=["consulta en español"]))
    loss = locate_loss("a", KEPT, lost)
    assert loss.stage is Stage.RETRIEVAL
    assert loss.details["queries"] == ["consulta en español"]
    assert loss.details["kept_evidence"] == ["evidence for a"]
    assert loss.details["cap_hit"] is False


def test_never_retrieved_with_cap():
    ids = [f"r{i:02d}" for i in range(50)]
    lost = T("es#1", make_trace(["r00"], retrieved=ids))
    loss = locate_loss("a", KEPT, lost)
    assert loss.stage is Stage.RETRIEVAL and loss.details["cap_hit"]
    assert "capped at 50" in loss.reason


def test_rejected_at_grounding_with_verdicts():
    lost = T("de#1", make_trace([], retrieved=["a"], grounded=[], passes=3))
    loss = locate_loss("a", KEPT, lost)
    assert loss.stage is Stage.GROUNDING
    assert len(loss.details["verdicts"]) == 3
    assert all(v["accepted"] is False for v in loss.details["verdicts"])


def test_rejected_by_judge():
    lost = T("fr#1", make_trace(["b"], retrieved=["b"], judged=["a"], judge_accepted=[]))
    loss = locate_loss("a", KEPT, lost)
    assert loss.stage is Stage.JUDGE
    assert loss.details["verdicts"][0]["justification"] == "judged a"


def test_variant_not_selected():
    lost = T("de#1", make_trace(["p---y"], retrieved=["p"], variants_offered={"p": ["p---x", "p---y"]}))
    loss = locate_loss("p---x", KEPT, lost)
    assert loss.stage is Stage.VARIANT_GROUNDING
    assert loss.details["lost_variants"] == ["p---y"]


def test_expansion_only_risk_is_post_processing():
    lost = T("de#1", make_trace(["a"]))
    assert locate_loss("s", KEPT, lost).stage is Stage.POST


def test_no_chunks():
    lost = T("de#1", make_trace([], retrieved=[], n_chunks=0))
    assert locate_loss("a", KEPT, lost).stage is Stage.CHUNKING
