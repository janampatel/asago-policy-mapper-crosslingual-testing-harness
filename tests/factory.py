"""Build schema-faithful ``risk-extraction.json`` payloads for tests.

The shape follows asago-policy-mapper @ ca4309a; ``test_adapter`` validates
these payloads against the vendored upstream models so the fixtures cannot
drift from the real contract.
"""

from __future__ import annotations

from typing import Any

from asago_mt.adapters.policy_mapper import parent_id

BASE_METADATA: dict[str, Any] = {
    "model": "gpt-6-luna",
    "bi_encoder_model": "text-embedding-3-large",
    "use_cross_encoder": False,
    "no_judge": False,
    "no_grounding": False,
    "expand_siblings": False,
    "grounding_passes": 3,
    "no_causal_synthesis": True,
    "grounding_batch_size": 15,
    "query_gen": True,
}


def _risk(rid: str, accepted_by: str = "rrf", mitigations: list[str] | None = None) -> dict[str, Any]:
    out = {
        "risk_id": rid,
        "risk_name": f"Name of {rid}",
        "risk_description": f"Description of {rid}",
        "taxonomy": "ibm-risk-atlas",
        "confidence": 0.03,
        "grounding_confidence": "high",
        "accepted_by": accepted_by,
        "evidence": [{"text": f"evidence for {rid}", "document": "policy.txt", "chunk_index": 0}],
        "scores": {"bm25_rank": 1, "embedding_distance": 0.2, "cross_encoder_score": 0.0, "rrf_score": 0.03},
    }
    if mitigations:
        out["mitigations"] = [{"action_id": a, "source": "test"} for a in mitigations]
    return out


def _call(stage: str, call_id: str, ids: list[str], response: Any, summary: str, chunk: int = 0) -> dict[str, Any]:
    return {
        "call_id": call_id,
        "stage": stage,
        "chunk_index": chunk,
        "risk_ids": ids,
        "messages": [{"role": "user", "content": "..."}],
        "response": response,
        "duration_ms": 10.0,
        "result_summary": summary,
    }


def make_trace(
    final: list[str],
    *,
    retrieved: list[str] | None = None,
    grounded: list[str] | None = None,
    passes: int = 1,
    batch_size: int = 15,
    judged: list[str] | None = None,
    judge_accepted: list[str] | None = None,
    queries: list[str] | None = None,
    variants_offered: dict[str, list[str]] | None = None,
    expansion: list[str] | None = None,
    n_chunks: int = 1,
    metadata: dict[str, Any] | None = None,
    mitigations: dict[str, list[str]] | None = None,
    chunks: list[tuple[str, list[str]]] | None = None,
) -> dict[str, Any]:
    """Trace whose stages are consistent with ``final``.

    ``retrieved`` are the parent IDs sent to grounding (defaults to the parents
    of ``final``); ``grounded`` the ones grounding accepted (defaults to the
    parents of non-expansion ``final`` risks). Expansion-only risks listed in
    ``expansion`` are marked ``accepted_by: expansion``.
    """
    expansion = expansion or []
    core = [r for r in final if r not in expansion]
    parents = sorted({parent_id(r) for r in core})
    retrieved = sorted(set(retrieved if retrieved is not None else parents))
    grounded_set = set(grounded if grounded is not None else parents)
    judged = judged or []
    judge_accepted = judge_accepted if judge_accepted is not None else judged

    calls: list[dict[str, Any]] = []
    queries = queries if queries is not None else ["default query"]
    if queries:
        calls.append(_call("query_gen", "querygen-0", [], {"queries": queries}, f"{len(queries)} queries generated"))
    if judged:
        calls.append(
            _call(
                "judge",
                "judge-001",
                judged,
                [{"risk_id": r, "relevant": r in judge_accepted, "justification": f"judged {r}"} for r in judged],
                f"{len(judge_accepted)}/{len(judged)} accepted",
            )
        )
    n = 0
    for p in range(passes):
        for b in range(0, len(retrieved), batch_size):
            batch = retrieved[b : b + batch_size]
            n += 1
            calls.append(
                _call(
                    "grounding",
                    f"ground-{n:03d}",
                    batch,
                    [
                        {
                            "risk_id": r,
                            "grounded": r in grounded_set,
                            "confidence": "high" if r in grounded_set else "low",
                            "quotes": [f"evidence for {r}"] if r in grounded_set else [],
                        }
                        for r in batch
                    ],
                    f"{sum(r in grounded_set for r in batch)}/{len(batch)} grounded (pass {p + 1})",
                )
            )
    for parent, offered in (variants_offered or {}).items():
        calls.append(
            _call(
                "variant_grounding",
                f"variant-{parent}",
                offered,
                [{"risk_id": v, "grounded": v in final, "confidence": "medium", "quotes": []} for v in offered],
                f"variants of {parent}",
            )
        )
    if expansion:
        calls.append(
            _call(
                "grounding",
                "expand-001",
                expansion,
                [{"risk_id": r, "grounded": True, "confidence": "medium", "quotes": []} for r in expansion],
                f"{len(expansion)}/{len(expansion)} grounded (expansion)",
            )
        )

    filtered = [
        {
            "risk_id": r,
            "risk_name": f"Name of {r}",
            "taxonomy": "ibm-risk-atlas",
            "cross_encoder_score": 0.0,
            "rrf_score": 0.02,
            "bm25_rank": 5,
            "accepted_by": "rrf",
            "chunk_index": 0,
        }
        for r in retrieved
        if r not in grounded_set
    ]
    return {
        "version": "0.3",
        "risks": [_risk(r, "expansion" if r in expansion else "rrf", (mitigations or {}).get(r)) for r in final],
        "source_documents": ["policy.txt"],
        "token_usage": {},
        "retrieval_stats": {
            "total_chunks": n_chunks,
            "total_candidates_retrieved": len(retrieved),
            "auto_accepted": len(retrieved),
            "llm_judged": 0,
            "grounding_filtered": len(filtered),
            "timing_ms": {},
        },
        "metadata": {
            **BASE_METADATA,
            "timestamp": "2026-11-01T00:00:00+00:00",
            "query_gen_queries": [{"query": q, "chunk_indices": [0], "section": None} for q in queries],
            "query_gen_fallback_chunks": [],
            **(metadata or {}),
        },
        "chunks": [
            {
                "index": i,
                "source": "policy.txt",
                "text_preview": "...",
                "candidates_retrieved": len(retrieved),
                "auto_accepted": len(retrieved),
                "borderline": 0,
                "discarded": 0,
            }
            for i in range(n_chunks)
        ]
        if chunks is None
        else [
            {
                "index": i,
                "source": "policy.txt",
                "section": section,
                "text_preview": "...",
                "candidates_retrieved": len(accepted),
                "auto_accepted": len(accepted),
                "borderline": 0,
                "discarded": 0,
                "accepted_risk_ids": accepted,
            }
            for i, (section, accepted) in enumerate(chunks)
        ],
        "llm_calls": calls,
        "grounding_filtered_candidates": filtered,
    }
