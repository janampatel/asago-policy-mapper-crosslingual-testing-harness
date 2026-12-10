"""Read a Policy Mapper ``risk-extraction.json`` into per-stage risk sets.

This is the only module that knows the mapper's trace format. It was written
against asago-policy-mapper @ ca4309a (ExtractionResult version "0.3"); the
schema copy in ``tests/upstream_schema`` pins that contract.

How each stage is recovered from the trace (query-generation mode):

* **query_gen** - ``metadata.query_gen_queries`` (one entry per query) or, if
  absent, the ``query_gen`` LLM call responses.
* **retrieval** - the candidates that left retrieval are exactly the risk IDs
  the pipeline sent to the judge or to grounding. Grounding is batched and
  repeated (multi-pass), so the union over all ``grounding`` calls for a chunk
  is that chunk's candidate list. ``grounding_filtered_candidates`` and the
  parents of grounded risks are added for robustness. Expansion grounding
  calls (``result_summary`` ends with "(expansion)") are kept apart because
  sibling expansion is a separate, later stage.
* **judge** - ``judge`` calls; a risk judged but never sent to grounding was
  rejected by the judge.
* **grounding** - a candidate is grounded when any pass returned
  ``grounded: true`` for it; ``grounding_filtered_candidates`` lists the rest.
* **variant_grounding** - variant IDs (``parent---variant``) are collapsed to
  their parent during retrieval and grounding; ``variant_grounding`` calls
  decide which variants survive in the final list.
"""

from __future__ import annotations

import json
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

QUERY_GEN_CANDIDATE_CAP = 50  # pipeline._QUERY_GEN_MAX_CANDIDATES at ca4309a
_EXPANSION_SUFFIX = "(expansion)"

# Metadata keys that legitimately differ between runs of one configuration.
_VOLATILE_METADATA = {"timestamp", "query_gen_queries", "query_gen_fallback_chunks", "expansion_stats"}


def parent_id(risk_id: str) -> str:
    """Variant risks ``parent---variant`` are retrieved and grounded as ``parent``."""
    return risk_id.rsplit("---", 1)[0] if "---" in risk_id else risk_id


@dataclass
class Verdict:
    """One LLM verdict about one risk, from the call record that produced it."""

    stage: str
    call_id: str
    chunk_index: int
    risk_id: str
    accepted: bool
    confidence: str | None = None
    quotes: list[str] = field(default_factory=list)
    justification: str | None = None


@dataclass
class FinalRisk:
    risk_id: str
    name: str
    accepted_by: str
    grounding_confidence: str
    quotes: list[str]
    taxonomy: str = ""
    bm25_rank: int | None = None  # 0 or None: no BM25 match
    embedding_distance: float | None = None
    mitigations: tuple[str, ...] = ()  # action IDs the mapper attaches to this risk (downstream controls)


@dataclass
class RunTrace:
    run_id: str
    case_id: str
    path: Path | None
    final: dict[str, FinalRisk]
    queries: list[str]
    n_chunks: int
    judged: set[str]
    candidates: set[str]  # parent-level IDs that reached grounding (or ungrounded acceptance)
    candidates_per_chunk: dict[int, int]
    grounded_parents: set[str]
    grounding_rejected: set[str]
    expansion_candidates: set[str]
    verdicts: dict[str, list[Verdict]]
    variant_verdicts: dict[str, list[Verdict]]
    config: dict[str, Any]
    model: str | None
    token_usage: dict[str, Any]
    record: dict[str, Any] = field(default_factory=dict)  # the runner's run.json, when present
    chunk_sections: dict[int, str] = field(default_factory=dict)  # chunk index -> section heading text
    chunk_accepted: dict[int, frozenset[str]] = field(default_factory=dict)  # chunk index -> accepted risk IDs

    @property
    def final_ids(self) -> frozenset[str]:
        return frozenset(self.final)

    @property
    def mitigation_ids(self) -> frozenset[str]:
        """Every mitigation action the run's final risks imply (the downstream controls)."""
        return frozenset(a for r in self.final.values() for a in r.mitigations)

    @property
    def retrieved(self) -> set[str]:
        """Parent IDs that came out of retrieval (before the judge)."""
        return self.candidates | self.judged

    @property
    def cap_hit(self) -> bool:
        return any(n >= QUERY_GEN_CANDIDATE_CAP for n in self.candidates_per_chunk.values())

    @property
    def query_gen_enabled(self) -> bool:
        return bool(self.config.get("query_gen", bool(self.queries)))

    @property
    def grounding_enabled(self) -> bool:
        return not self.config.get("no_grounding", False)

    def comparable_config(self) -> dict[str, Any]:
        cfg = {k: v for k, v in self.config.items() if k not in _VOLATILE_METADATA}
        cfg["model"] = self.model
        return cfg


def _as_verdict_list(response: Any) -> list[dict[str, Any]]:
    if isinstance(response, list):
        return [r for r in response if isinstance(r, dict)]
    if isinstance(response, dict) and isinstance(response.get("items"), list):
        return [r for r in response["items"] if isinstance(r, dict)]
    return []


def load_trace(path: Path, *, case_id: str, run_id: str) -> RunTrace:
    data = json.loads(path.read_text(encoding="utf-8"))
    return parse_trace(data, case_id=case_id, run_id=run_id, path=path)


def parse_trace(data: dict[str, Any], *, case_id: str, run_id: str, path: Path | None = None) -> RunTrace:
    metadata: dict[str, Any] = dict(data.get("metadata") or {})
    final: dict[str, FinalRisk] = {}
    for r in data.get("risks") or []:
        final[r["risk_id"]] = FinalRisk(
            risk_id=r["risk_id"],
            name=r.get("risk_name", ""),
            accepted_by=r.get("accepted_by", ""),
            grounding_confidence=r.get("grounding_confidence", ""),
            quotes=[e.get("text", "") for e in r.get("evidence") or []],
            taxonomy=r.get("taxonomy", ""),
            bm25_rank=(r.get("scores") or {}).get("bm25_rank"),
            embedding_distance=(r.get("scores") or {}).get("embedding_distance"),
            mitigations=tuple(
                sorted(
                    {
                        str(m["action_id"])
                        for m in r.get("mitigations") or []
                        if isinstance(m, dict) and m.get("action_id")
                    }
                )
            ),
        )

    queries = [q["query"] for q in metadata.get("query_gen_queries") or [] if isinstance(q, dict) and "query" in q]
    judged: set[str] = set()
    candidates_by_chunk: dict[int, set[str]] = defaultdict(set)
    expansion_candidates: set[str] = set()
    verdicts: dict[str, list[Verdict]] = defaultdict(list)
    variant_verdicts: dict[str, list[Verdict]] = defaultdict(list)
    grounded_parents: set[str] = set()
    call_queries: list[str] = []

    for call in data.get("llm_calls") or []:
        stage = call.get("stage")
        ids = call.get("risk_ids") or []
        chunk = int(call.get("chunk_index", -1))
        response = call.get("response")
        if stage == "query_gen":
            if isinstance(response, dict):
                call_queries.extend(str(q) for q in response.get("queries") or [])
            continue
        if stage == "grounding" and str(call.get("result_summary", "")).endswith(_EXPANSION_SUFFIX):
            expansion_candidates.update(ids)
            stage = "expansion_grounding"
        elif stage == "grounding":
            candidates_by_chunk[chunk].update(ids)
        elif stage == "judge":
            judged.update(ids)
        else:
            if stage != "variant_grounding":
                continue
        batch = set(ids)
        for v in _as_verdict_list(response):
            rid = v.get("risk_id")
            if not isinstance(rid, str) or rid not in batch:
                continue  # the pipeline ignores verdicts for risks it did not ask about
            accepted = bool(v.get("grounded", v.get("relevant", False)))
            verdict = Verdict(
                stage=stage,
                call_id=str(call.get("call_id", "")),
                chunk_index=chunk,
                risk_id=rid,
                accepted=accepted,
                confidence=v.get("confidence"),
                quotes=[str(q) for q in v.get("quotes") or []],
                justification=v.get("justification"),
            )
            if stage == "variant_grounding":
                variant_verdicts[rid].append(verdict)
            else:
                verdicts[rid].append(verdict)
                if stage == "grounding" and accepted:
                    grounded_parents.add(rid)

    rejected = {c["risk_id"] for c in data.get("grounding_filtered_candidates") or []}
    for c in data.get("grounding_filtered_candidates") or []:
        candidates_by_chunk[int(c.get("chunk_index", -1))].add(c["risk_id"])

    candidates = set().union(*candidates_by_chunk.values()) if candidates_by_chunk else set()
    for rid, fr in final.items():
        if fr.accepted_by != "expansion":
            candidates.add(parent_id(rid))
            if fr.grounding_confidence not in ("", "ungrounded"):
                grounded_parents.add(parent_id(rid))

    chunks = data.get("chunks") or []
    n_chunks = int((data.get("retrieval_stats") or {}).get("total_chunks", len(chunks)))

    return RunTrace(
        run_id=run_id,
        case_id=case_id,
        path=path,
        final=final,
        queries=queries or call_queries,
        n_chunks=n_chunks,
        chunk_sections={
            int(c["index"]): str(c["section"]) for c in chunks if isinstance(c, dict) and c.get("section") is not None
        },
        chunk_accepted={
            int(c["index"]): frozenset(str(x) for x in c.get("accepted_risk_ids") or [])
            for c in chunks
            if isinstance(c, dict) and "index" in c
        },
        judged=judged,
        candidates=candidates,
        candidates_per_chunk={k: len(v) for k, v in candidates_by_chunk.items() if k >= 0},
        grounded_parents=grounded_parents,
        grounding_rejected=rejected - grounded_parents,
        expansion_candidates=expansion_candidates,
        verdicts=dict(verdicts),
        variant_verdicts=dict(variant_verdicts),
        config={k: v for k, v in metadata.items() if k != "model"},
        model=metadata.get("model"),
        token_usage=dict(data.get("token_usage") or {}),
    )
