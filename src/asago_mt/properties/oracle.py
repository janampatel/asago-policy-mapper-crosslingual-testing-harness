"""Property oracle: turn evidence into PASS / FAIL / INCONCLUSIVE.

The decision for an invariant property is a non-inferiority test on

    D = J_rerun - J_cross        (property: D <= ε, i.e. J_cross >= J_rerun - ε)

with a bootstrap interval [L, U] for D at the declared confidence level:

* FAIL when L > ε: even the most favourable plausible D exceeds the tolerance;
* PASS when U <= ε and each version has at least ``min_runs`` runs;
* INCONCLUSIVE otherwise: the interval crosses ε, or there are too few runs to
  trust a bootstrap interval, or no agreement can be computed.

When both versions rerun identically (at least ``deterministic_min_runs``
identical runs each), rerun noise is taken to be absent, D is exact and the
decision is PASS iff D <= ε. This is an explicit assumption, recorded in the
result. When every run of both versions is empty, agreement on nothing is not
evidence and the verdict is INCONCLUSIVE.

A non-significant permutation test is never a reason to PASS; its p-value is
reported as evidence only.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from asago_mt.metrics import EmptyPolicy
from asago_mt.properties.evidence import TwoGroups, agreement_evidence
from asago_mt.properties.risk_presence import risk_differences
from asago_mt.properties.spec import PropertySpec, Verdict
from asago_mt.stats import Interval


@dataclass(frozen=True)
class Check:
    """One requirement of a property, decided on its own."""

    name: str
    verdict: Verdict | None  # None: declared but not evaluated
    reason: str
    tolerance: float | None = None
    interval: Interval | None = None
    statistic: str = ""

    def as_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {
            "check": self.name,
            "statistic": self.statistic,
            "tolerance": self.tolerance,
            "verdict": self.verdict.value if self.verdict else None,
            "evaluated": self.verdict is not None,
            "reason": self.reason,
        }
        if self.interval is not None:
            d.update(self.interval.as_dict())
        return d


def decide_invariant(
    delta: Interval,
    epsilon: float,
    *,
    runs: tuple[int, int],
    min_runs: int,
    deterministic: bool = False,
    all_empty: bool = False,
) -> tuple[Verdict, str]:
    """Decide ``D <= epsilon`` from the interval for D = J_rerun - J_cross."""
    if all_empty:
        return Verdict.INCONCLUSIVE, "every run of both versions is empty; agreement on nothing is not evidence"
    d = delta.estimate
    if d is None:
        return Verdict.INCONCLUSIVE, (
            f"rerun agreement is undefined with {runs[0]} and {runs[1]} runs (needs ≥ 2 runs per version)"
        )
    if deterministic:
        if d <= epsilon:
            return Verdict.PASS, f"reruns are identical (assumed deterministic): ΔJ = {d:.3f} ≤ ε = {epsilon}"
        return Verdict.FAIL, f"reruns are identical (assumed deterministic): ΔJ = {d:.3f} > ε = {epsilon}"
    if min(runs) < min_runs:
        return Verdict.INCONCLUSIVE, (
            f"too few runs to decide: {runs[0]} and {runs[1]}, needs ≥ {min_runs} per version (ΔJ = {d:.3f})"
        )
    if delta.lower is None or delta.upper is None:
        return Verdict.INCONCLUSIVE, f"no confidence interval could be computed (ΔJ = {d:.3f})"
    span = f"ΔJ = {d:.3f}, {delta.confidence_level:.0%} CI [{delta.lower:.3f}, {delta.upper:.3f}]"
    if delta.lower > epsilon:
        return Verdict.FAIL, f"{span} lies above ε = {epsilon}"
    if delta.upper <= epsilon:
        return Verdict.PASS, f"{span} lies at or below ε = {epsilon}"
    return Verdict.INCONCLUSIVE, f"{span} contains ε = {epsilon}"


def combine(checks: Sequence[Check]) -> tuple[Verdict, str]:
    """FAIL if any check fails; PASS only if every declared check passes; else INCONCLUSIVE.

    A declared check that could not be evaluated prevents PASS.
    """
    if not checks:
        return Verdict.INCONCLUSIVE, "the property declares no tolerance to check"
    failed = [c for c in checks if c.verdict is Verdict.FAIL]
    if failed:
        return Verdict.FAIL, "; ".join(f"{c.name}: {c.reason}" for c in failed)
    open_ = [c for c in checks if c.verdict is not Verdict.PASS]
    if open_:
        return Verdict.INCONCLUSIVE, "; ".join(f"{c.name}: {c.reason}" for c in open_)
    return Verdict.PASS, "; ".join(f"{c.name}: {c.reason}" for c in checks)


def evaluate_invariant(
    spec: PropertySpec,
    a: Sequence[frozenset[str]],
    b: Sequence[frozenset[str]],
    *,
    universe: int | None = None,
    empty: EmptyPolicy = "one",
    stable_threshold: float = 1.0,
    severity: Any = None,
    levels: Any = None,
) -> dict[str, Any]:
    """Evaluate an invariant property on the runs of a source (``a``) and follow-up (``b``) version.

    With ``levels`` (:class:`~asago_mt.properties.agreement.AgreementLevels`) every agreement level
    is reported and ``agreement_level`` may choose a looser one; with ``severity``
    (:class:`~asago_mt.severity.Severity`) critical-risk preservation is checked and reported.
    """
    from asago_mt.properties.evidence import level_evidence
    from asago_mt.properties.severity_checks import severity_check

    if spec.relation != "invariant":
        raise ValueError(f"evaluate_invariant got a {spec.relation!r} property")
    st, tol = spec.statistics, spec.tolerance
    groups = TwoGroups(
        list(a), list(b), universe=universe, empty=empty, stable_threshold=stable_threshold, levels=levels
    )
    runs = groups.sizes
    deterministic = groups.deterministic(st.deterministic_min_runs)
    evidence = agreement_evidence(
        groups, confidence=st.confidence_level, n_resamples=st.bootstrap_resamples, seed=st.seed
    )
    level = tol.agreement_level
    if level != "exact" and levels is not None:
        from asago_mt.stats import bootstrap_ci

        evidence[f"{level}_delta"] = bootstrap_ci(
            groups.sizes,
            groups.delta(level),
            confidence=st.confidence_level,
            n_resamples=st.bootstrap_resamples,
            seed=st.seed,
        )
    checks: list[Check] = []
    if tol.jaccard_drop is not None:
        key = (
            f"{level}_delta" if level != "exact" else ("delta" if tol.metric == "jaccard" else "chance_corrected_delta")
        )
        statistic = f"J_rerun - J_cross ({tol.metric if level == 'exact' else level + ' agreement'})"
        if level != "exact" and levels is None:
            checks.append(
                Check(
                    "jaccard_drop",
                    None,
                    f"{level} agreement needs the risk catalogue, which was not given",
                    tol.jaccard_drop,
                    statistic=statistic,
                )
            )
        elif tol.metric == "chance_corrected_jaccard" and universe is None:
            checks.append(
                Check(
                    "jaccard_drop",
                    None,
                    "chance-corrected agreement needs the size of the output universe, which the runs do not record",
                    tol.jaccard_drop,
                    statistic=f"J_rerun - J_cross ({tol.metric})",
                )
            )
        else:
            verdict, reason = decide_invariant(
                evidence[key],
                tol.jaccard_drop,
                runs=runs,
                min_runs=st.min_runs,
                deterministic=deterministic,
                all_empty=groups.all_empty(),
            )
            checks.append(
                Check(
                    "jaccard_drop",
                    verdict,
                    reason,
                    tol.jaccard_drop,
                    evidence[key],
                    statistic=statistic,
                )
            )
    diffs = risk_differences(
        a,
        b,
        confidence=st.confidence_level,
        tolerance=tol.risk_presence_diff,
        min_runs=st.min_runs,
        deterministic=deterministic,
    )
    if tol.risk_presence_diff is not None:
        counts = {v: sum(1 for d in diffs if d.verdict is v) for v in Verdict}
        summary = ", ".join(f"{n} {v.value}" for v, n in counts.items() if n) or "no risks in any run"
        if counts[Verdict.FAIL]:
            verdict = Verdict.FAIL
        elif counts[Verdict.INCONCLUSIVE]:
            verdict = Verdict.INCONCLUSIVE
        else:
            verdict = Verdict.PASS
        checks.append(
            Check(
                "risk_presence_diff",
                verdict,
                f"per risk |p_source - p_follow_up| ≤ {tol.risk_presence_diff}: {summary}",
                tol.risk_presence_diff,
                statistic="max over risks of |p_source - p_follow_up|",
            )
        )
    sev_check, sev_evidence = severity_check(spec, a, b, severity, stable_threshold=stable_threshold)
    if sev_check is not None:
        checks.append(sev_check)
    verdict, reason = combine(checks)
    extra: dict[str, Any] = {}
    if levels is not None:
        extra["agreement_levels"] = level_evidence(
            groups, confidence=st.confidence_level, n_resamples=st.bootstrap_resamples, seed=st.seed
        )
    if sev_evidence is not None:
        extra["severity"] = sev_evidence
    return {
        "property_id": spec.id,
        "relation": spec.relation,
        "transformation": spec.transformation,
        "runs": list(runs),
        "deterministic": deterministic,
        "verdict": verdict.value,
        "reason": reason,
        "checks": [c.as_dict() for c in checks],
        "evidence": {k: v.as_dict() for k, v in evidence.items()} | extra,
        "risk_presence": [d.as_dict() for d in diffs],
    }
