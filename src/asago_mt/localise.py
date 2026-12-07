"""Find the first pipeline stage where a risk that one run kept was lost in another."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

from asago_mt.adapters.policy_mapper import RunTrace, Verdict, parent_id


class Stage(StrEnum):
    CATALOGUE = "catalogue"
    CHUNKING = "chunking"
    QUERY_GEN = "query_gen"
    RETRIEVAL = "retrieval"
    JUDGE = "judge"
    GROUNDING = "grounding"
    VARIANT_GROUNDING = "variant_grounding"
    POST = "post_processing"

    @property
    def label(self) -> str:
        return _LABELS[self]


_LABELS = {
    Stage.CATALOGUE: "0 Catalogue",
    Stage.CHUNKING: "1 Chunking",
    Stage.QUERY_GEN: "2 Queries",
    Stage.RETRIEVAL: "3 Retrieval",
    Stage.JUDGE: "4 Judge",
    Stage.GROUNDING: "5 Grounding",
    Stage.VARIANT_GROUNDING: "5b Variant grounding",
    Stage.POST: "6 Post-processing",
}

PIPELINE_ORDER = list(Stage)


@dataclass
class Loss:
    """Why ``risk_id`` is in ``kept_by``'s final list but not in ``lost_by``'s."""

    risk_id: str
    stage: Stage
    reason: str
    kept_by: str
    lost_by: str
    details: dict[str, Any] = field(default_factory=dict)


def _verdict_summary(vs: list[Verdict]) -> list[dict[str, Any]]:
    out = []
    for v in vs:
        item: dict[str, Any] = {"call": v.call_id, "accepted": v.accepted}
        if v.confidence:
            item["confidence"] = v.confidence
        if v.quotes:
            item["quotes"] = v.quotes[:2]
        if v.justification:
            item["justification"] = v.justification
        out.append(item)
    return out


def locate_loss(risk_id: str, kept: RunTrace, lost: RunTrace) -> Loss:
    """Return the earliest stage at which ``lost`` dropped ``risk_id``.

    ``kept`` is the run whose final list contains the risk; its evidence is
    attached so a reader can see what the other run failed to recognise.
    """
    parent = parent_id(risk_id)
    kept_risk = kept.final.get(risk_id)
    details: dict[str, Any] = {
        "kept_evidence": (kept_risk.quotes[:2] if kept_risk else []),
        "kept_accepted_by": kept_risk.accepted_by if kept_risk else None,
    }

    def loss(stage: Stage, reason: str, **extra: Any) -> Loss:
        return Loss(risk_id, stage, reason, kept.run_id, lost.run_id, {**details, **extra})

    if kept_risk is not None and kept_risk.accepted_by == "expansion":
        return loss(
            Stage.POST,
            "kept run found this risk only through sibling expansion, a post-grounding stage",
            lost_parent_grounded=parent in lost.grounded_parents,
        )

    if lost.n_chunks == 0:
        return loss(Stage.CHUNKING, "the run produced no chunks, so nothing could be retrieved")

    if parent not in lost.retrieved:
        cap = lost.cap_hit
        reason = "never retrieved: not among the candidates passed on from retrieval"
        if cap:
            reason += f" (candidate list was capped at {max(lost.candidates_per_chunk.values())})"
        return loss(
            Stage.RETRIEVAL,
            reason,
            cap_hit=cap,
            candidates_per_chunk=lost.candidates_per_chunk,
            queries=lost.queries,
            kept_queries=kept.queries,
        )

    if parent in lost.judged and parent not in lost.candidates:
        return loss(
            Stage.JUDGE,
            "rejected by the LLM judge before grounding",
            verdicts=_verdict_summary([v for v in lost.verdicts.get(parent, []) if v.stage == "judge"]),
        )

    if lost.grounding_enabled and parent not in lost.grounded_parents:
        vs = [v for v in lost.verdicts.get(parent, []) if v.stage == "grounding"]
        n_pass = len(vs)
        reason = (
            f"retrieved, but every grounding pass rejected it ({n_pass} verdict(s))"
            if n_pass
            else "retrieved, but grounding returned no verdict for it"
        )
        return loss(Stage.GROUNDING, reason, verdicts=_verdict_summary(vs))

    if risk_id != parent:
        vs = lost.variant_verdicts.get(risk_id, [])
        return loss(
            Stage.VARIANT_GROUNDING,
            "parent risk was grounded, but this variant was not selected",
            verdicts=_verdict_summary(vs),
            lost_variants=sorted(r for r in lost.final if parent_id(r) == parent),
        )

    return loss(Stage.POST, "grounded, but missing from the final list (merge or post-processing)")
