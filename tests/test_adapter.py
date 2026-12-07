from __future__ import annotations

import pytest

from asago_mt.adapters.policy_mapper import QUERY_GEN_CANDIDATE_CAP, parent_id, parse_trace
from tests.factory import make_trace
from tests.upstream_schema.models_ca4309a import ExtractionResult


def _parse(data):
    return parse_trace(data, case_id="c", run_id="c#1")


@pytest.mark.parametrize(
    "data",
    [
        make_trace(["a", "b"], retrieved=["a", "b", "c"]),
        make_trace(["a", "p---x"], retrieved=["a", "p"], variants_offered={"p": ["p---x", "p---y"]}),
        make_trace(["a", "s"], expansion=["s"], judged=["j"], judge_accepted=[]),
        make_trace([], retrieved=["a"], grounded=[]),
    ],
)
def test_factory_payloads_match_upstream_contract(data):
    ExtractionResult.model_validate(data)


def test_parent_id():
    assert parent_id("unauthorized-processing---biometric-data") == "unauthorized-processing"
    assert parent_id("plain") == "plain"


def test_candidates_union_over_passes_and_batches():
    ids = [f"r{i:02d}" for i in range(20)]
    t = _parse(make_trace(["r00"], retrieved=ids, passes=3, batch_size=7))
    assert t.candidates == set(ids)
    assert t.candidates_per_chunk == {0: 20}
    assert t.grounded_parents == {"r00"}
    assert t.grounding_rejected == set(ids) - {"r00"}
    assert len(t.verdicts["r05"]) == 3  # one verdict per pass
    assert not t.cap_hit


def test_cap_hit_detected():
    ids = [f"r{i:02d}" for i in range(QUERY_GEN_CANDIDATE_CAP)]
    assert _parse(make_trace(["r00"], retrieved=ids)).cap_hit


def test_variants_map_to_parent():
    t = _parse(make_trace(["p---x"], retrieved=["p"], variants_offered={"p": ["p---x", "p---y"]}))
    assert t.final_ids == {"p---x"}
    assert "p" in t.candidates and "p" in t.grounded_parents
    assert [v.accepted for v in t.variant_verdicts["p---y"]] == [False]


def test_expansion_kept_apart_from_retrieval():
    t = _parse(make_trace(["a", "s"], expansion=["s"]))
    assert "s" not in t.candidates
    assert t.expansion_candidates == {"s"}
    assert t.final["s"].accepted_by == "expansion"


def test_queries_and_config():
    t = _parse(make_trace(["a"], queries=["q one", "q two"]))
    assert t.queries == ["q one", "q two"]
    assert t.model == "gpt-6-luna"
    cfg = t.comparable_config()
    assert "timestamp" not in cfg and "query_gen_queries" not in cfg
    assert cfg["grounding_passes"] == 3


def test_queries_fall_back_to_call_records():
    data = make_trace(["a"], queries=["only in calls"])
    data["metadata"].pop("query_gen_queries")
    assert _parse(data).queries == ["only in calls"]


def test_verdicts_for_unrequested_risks_are_ignored():
    data = make_trace(["a"], retrieved=["a", "b"])
    call = next(c for c in data["llm_calls"] if c["stage"] == "grounding")
    call["response"].append({"risk_id": "zz", "grounded": True, "confidence": "high", "quotes": []})
    t = _parse(data)
    assert "zz" not in t.grounded_parents and "zz" not in t.verdicts
