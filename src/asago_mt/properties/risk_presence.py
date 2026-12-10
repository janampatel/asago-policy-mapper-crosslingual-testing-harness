"""Risk-level probability model.

The pipeline is stochastic, so each risk ``r`` has a presence probability
``p(r, version)``: the chance that a run of that version lists it. From
repeated runs it is estimated as ``presence_count / run_count`` with a Wilson
score interval, and two versions are compared by the difference of their
rates with Newcombe's hybrid score interval. A risk-level invariance property
is ``|p_A - p_B| <= ε_r``.

Fisher's exact test with Benjamini–Hochberg correction (in
:mod:`asago_mt.stats`) remains a complementary diagnostic; it is not the
property oracle.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from asago_mt.properties.spec import Verdict
from asago_mt.stats import Interval, newcombe_difference, wilson_interval


@dataclass(frozen=True)
class RiskPresence:
    risk_id: str
    presence_count: int
    run_count: int
    rate: Interval

    @property
    def presence_rate(self) -> float | None:
        return self.rate.estimate

    def as_dict(self) -> dict[str, Any]:
        return {
            "risk_id": self.risk_id,
            "presence_count": self.presence_count,
            "run_count": self.run_count,
            "presence_rate": self.rate.as_dict()["estimate"],
            "lower": self.rate.as_dict()["lower"],
            "upper": self.rate.as_dict()["upper"],
            "confidence_level": self.rate.confidence_level,
        }


def risk_presence(runs: Sequence[frozenset[str]], confidence: float = 0.95) -> dict[str, RiskPresence]:
    """Presence rate of every risk listed by at least one run, keyed by risk ID."""
    risks = sorted(frozenset().union(*runs)) if runs else []
    n = len(runs)
    out = {}
    for rid in risks:
        k = sum(1 for s in runs if rid in s)
        out[rid] = RiskPresence(rid, k, n, wilson_interval(k, n, confidence))
    return out


@dataclass(frozen=True)
class RiskDifference:
    risk_id: str
    source: RiskPresence
    follow_up: RiskPresence
    difference: Interval  # p_source - p_follow_up
    verdict: Verdict | None = None
    reason: str = ""

    def as_dict(self) -> dict[str, Any]:
        return {
            "risk_id": self.risk_id,
            "source": [self.source.presence_count, self.source.run_count],
            "follow_up": [self.follow_up.presence_count, self.follow_up.run_count],
            "source_rate": self.source.rate.as_dict(),
            "follow_up_rate": self.follow_up.rate.as_dict(),
            "difference": self.difference.as_dict(),
            "verdict": self.verdict.value if self.verdict else None,
            "reason": self.reason,
        }


def decide_risk_difference(
    diff: Interval, tolerance: float, *, runs: tuple[int, int], min_runs: int, deterministic: bool
) -> tuple[Verdict, str]:
    """|p_A - p_B| <= tolerance? Exact for deterministic reruns, else by the interval."""
    d = diff.estimate
    if d is None:
        return Verdict.INCONCLUSIVE, "no runs"
    if deterministic:
        if abs(d) <= tolerance:
            return Verdict.PASS, f"deterministic reruns: |Δp| = {abs(d):.2f} ≤ {tolerance}"
        return Verdict.FAIL, f"deterministic reruns: |Δp| = {abs(d):.2f} > {tolerance}"
    if min(runs) < min_runs:
        return Verdict.INCONCLUSIVE, f"needs ≥ {min_runs} runs per version, has {runs[0]} and {runs[1]}"
    assert diff.lower is not None and diff.upper is not None
    if diff.lower > tolerance or diff.upper < -tolerance:
        return Verdict.FAIL, f"Δp interval [{diff.lower:.2f}, {diff.upper:.2f}] lies outside ±{tolerance}"
    if -tolerance <= diff.lower and diff.upper <= tolerance:
        return Verdict.PASS, f"Δp interval [{diff.lower:.2f}, {diff.upper:.2f}] lies within ±{tolerance}"
    return Verdict.INCONCLUSIVE, f"Δp interval [{diff.lower:.2f}, {diff.upper:.2f}] crosses ±{tolerance}"


def risk_differences(
    a: Sequence[frozenset[str]],
    b: Sequence[frozenset[str]],
    *,
    confidence: float = 0.95,
    tolerance: float | None = None,
    min_runs: int = 5,
    deterministic: bool = False,
) -> list[RiskDifference]:
    """One row per risk listed by any run of either version, sorted by |Δp| then risk ID."""
    pa, pb = risk_presence(a, confidence), risk_presence(b, confidence)
    rows = []
    for rid in sorted(set(pa) | set(pb)):
        sa = pa.get(rid) or RiskPresence(rid, 0, len(a), wilson_interval(0, len(a), confidence))
        sb = pb.get(rid) or RiskPresence(rid, 0, len(b), wilson_interval(0, len(b), confidence))
        diff = newcombe_difference(sa.presence_count, len(a), sb.presence_count, len(b), confidence)
        verdict, reason = (None, "")
        if tolerance is not None:
            verdict, reason = decide_risk_difference(
                diff, tolerance, runs=(len(a), len(b)), min_runs=min_runs, deterministic=deterministic
            )
        rows.append(RiskDifference(rid, sa, sb, diff, verdict, reason))
    rows.sort(key=lambda r: (-abs(r.difference.estimate or 0.0), r.risk_id))
    return rows
