"""Stage-level properties: where along the pipeline does an invariance property break?

The system property (the final risks agree) is decomposed into one invariance property per
pipeline stage, each decided with the same tolerance and decision rule (ΔJ = J_rerun − J_cross):

* ``chunking``: the documents are cut into the same sections (agreement of the per-section
  chunk counts; sections are matched across versions through the aligned headings);
* ``retrieval``: the same candidate risks are retrieved;
* ``judge``: *given the same candidates*, the judge accepts the same ones (agreement on the
  candidates both runs sent to the judge);
* ``grounding``: *given the same candidates*, grounding keeps the same ones;
* ``final``: the final risks agree (the property itself).

A stage the runs did not execute (LLM-free runs skip judge and grounding) is *not applicable*.
The first failing stage is where the property is first observed to break; that a later stage
passes *given* its inputs says the break is not made worse there. Neither is a causal claim:
see :mod:`asago_mt.diagnosis` for interventions.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Sequence
from typing import Any

from asago_mt.adapters.policy_mapper import RunTrace
from asago_mt.properties.evidence import TwoGroups
from asago_mt.properties.oracle import decide_invariant
from asago_mt.properties.spec import PropertySpec
from asago_mt.stats import bootstrap_ci

STAGES = ("chunking", "retrieval", "judge", "grounding", "final")


def chunk_units(run: RunTrace, text: str, ids_from: str) -> Counter[str] | None:
    """How many chunks fall in each section unit, or None when sections cannot be matched."""
    from asago_mt.sections import units

    if not run.chunk_sections:
        return None
    try:
        us = units(text, ids_from)
    except ValueError:
        try:
            us = units(text)  # same-language versions with moved sections: match by own headings
        except ValueError:
            return None
    by_heading = {u.heading: u.id for u in us}
    out: Counter[str] = Counter()
    for _i, heading in sorted(run.chunk_sections.items()):
        uid = by_heading.get(heading)
        if uid is None:
            return None
        out[uid] += 1
    return out


def _multiset_jaccard(a: Counter[str], b: Counter[str]) -> float | None:
    keys = set(a) | set(b)
    den = sum(max(a[k], b[k]) for k in keys)
    return sum(min(a[k], b[k]) for k in keys) / den if den else None


def _judge_io(r: RunTrace) -> tuple[frozenset[str], frozenset[str]]:
    accepted = {rid for rid, vs in r.verdicts.items() if any(v.stage == "judge" and v.accepted for v in vs)}
    return frozenset(r.judged), frozenset(accepted)


def _grounding_io(r: RunTrace) -> tuple[frozenset[str], frozenset[str]]:
    return frozenset(r.candidates), frozenset(r.grounded_parents)


def _conditional(io: Sequence[tuple[frozenset[str], frozenset[str]]]) -> Callable[[int, int], float | None]:
    """Agreement of two runs' outputs on the inputs both had."""

    def sim(i: int, j: int) -> float | None:
        common = io[i][0] & io[j][0]
        if not common:
            return None
        a, b = io[i][1] & common, io[j][1] & common
        union = a | b
        return len(a & b) / len(union) if union else 1.0

    return sim


def _stage_check(
    spec: PropertySpec, sizes: tuple[int, int], sim: Callable[[int, int], float | None], identical: bool
) -> dict[str, Any]:
    st, eps = spec.statistics, spec.tolerance.jaccard_drop
    g = TwoGroups([frozenset()] * sizes[0], [frozenset()] * sizes[1], custom=sim)
    interval = bootstrap_ci(
        sizes, g.delta("custom"), confidence=st.confidence_level, n_resamples=st.bootstrap_resamples, seed=st.seed
    )
    out: dict[str, Any] = {"applicable": True, **interval.as_dict()}
    if eps is None:
        return {**out, "verdict": None, "reason": "no jaccard_drop tolerance declared"}
    deterministic = identical and min(sizes) >= st.deterministic_min_runs
    verdict, reason = decide_invariant(interval, eps, runs=sizes, min_runs=st.min_runs, deterministic=deterministic)
    return {**out, "verdict": verdict.value, "reason": reason}


def evaluate_stages(
    spec: PropertySpec,
    ra: Sequence[RunTrace],
    rb: Sequence[RunTrace],
    final_check: dict[str, Any] | None,
    *,
    text_a: str | None = None,
    text_b: str | None = None,
) -> dict[str, Any]:
    """One invariance check per pipeline stage, and the first stage at which the property fails."""
    runs = list(ra) + list(rb)
    sizes = (len(ra), len(rb))
    stages: list[dict[str, Any]] = []

    def identical(key: Callable[[RunTrace], object]) -> bool:
        return all(len({repr(key(r)) for r in g}) == 1 for g in (ra, rb))

    # chunking
    counts = None
    if text_a is not None and text_b is not None:
        counts = [chunk_units(r, text_a, text_a) for r in ra] + [chunk_units(r, text_b, text_a) for r in rb]
    if counts is None or any(c is None for c in counts):
        stages.append(
            {"stage": "chunking", "applicable": False, "reason": "sections cannot be matched across versions"}
        )
    else:
        cs = [c for c in counts if c is not None]
        stages.append(
            {
                "stage": "chunking",
                "statistic": "agreement of chunks per section",
                **_stage_check(
                    spec,
                    sizes,
                    lambda i, j: _multiset_jaccard(cs[i], cs[j]),
                    identical(lambda r: sorted(r.chunk_sections.items())),
                ),
            }
        )
    # retrieval
    retrieved = [frozenset(r.retrieved) for r in runs]
    stages.append(
        {
            "stage": "retrieval",
            "statistic": "agreement of the retrieved candidates",
            **_stage_check(
                spec,
                sizes,
                lambda i, j: (
                    (len(retrieved[i] & retrieved[j]) / len(retrieved[i] | retrieved[j]))
                    if (retrieved[i] | retrieved[j])
                    else 1.0
                ),
                identical(lambda r: sorted(r.retrieved)),
            ),
        }
    )
    # judge, grounding: only if the runs executed them
    for stage, io_fn, ran in (
        ("judge", _judge_io, lambda r: any(v.stage == "judge" for vs in r.verdicts.values() for v in vs)),
        (
            "grounding",
            _grounding_io,
            lambda r: r.grounding_enabled and bool(r.grounded_parents or r.grounding_rejected),
        ),
    ):
        if not all(ran(r) for r in runs):
            stages.append({"stage": stage, "applicable": False, "reason": "the stage did not run in these runs"})
            continue
        io = [io_fn(r) for r in runs]
        same = all(len({repr(io[k]) for k in idx}) == 1 for idx in (range(sizes[0]), range(sizes[0], len(runs))))
        stages.append(
            {
                "stage": stage,
                "statistic": f"{stage} agreement on the candidates both runs had",
                **_stage_check(spec, sizes, _conditional(io), same),
            }
        )
    if final_check is not None:
        stages.append(
            {
                "stage": "final",
                "applicable": True,
                "statistic": final_check.get("statistic"),
                **{
                    k: final_check.get(k)
                    for k in ("estimate", "lower", "upper", "confidence_level", "verdict", "reason")
                },
            }
        )
    first = next((s["stage"] for s in stages if s.get("applicable") and s.get("verdict") == "FAIL"), None)
    return {"stages": stages, "first_failing_stage": first}
