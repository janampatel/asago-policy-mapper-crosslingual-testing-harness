"""Severity-aware evidence and the critical-risk preservation check.

For a source version S and a follow-up version F, pooled over every (S run x, F run y) pair:

    critical_recall          = Σ |crit(x) ∩ y| / Σ |crit(x)|
    high_risk_recall         = the same for risks rated high or critical
    severity_weighted_recall = Σ w(x ∩ y) / Σ w(x)
    severity_weighted_jaccard = mean over pairs of w(x ∩ y) / w(x ∪ y)

with w the weights of the case's severity policy. ``critical_risk_violations`` are the
critical risks stable in S and absent from every run of F. Risks the relation expects to
change (``exclude``: an expected disappearance, or the scope of a ``changes`` relation) do
not count.

The check ``critical_recall >= r`` (r from the property, else the policy, default 1.0) is
decided on its own, never through overall agreement: PASS when the interval's lower bound is
at least r, FAIL when its upper bound is below r, INCONCLUSIVE otherwise or with fewer than
``min_runs`` runs; exact when reruns are identical. Without critical risks in the source there
is nothing to preserve: the requirement holds vacuously, and the check PASSes with a reason
that says so.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import Any

from asago_mt.metrics import stable_set
from asago_mt.properties.oracle import Check
from asago_mt.properties.spec import PropertySpec, Verdict
from asago_mt.severity import Severity
from asago_mt.stats import Interval, bootstrap_ci

Indices = Sequence[Sequence[int]]


def _pooled(
    a: Sequence[frozenset[str]], b: Sequence[frozenset[str]], keep: Callable[[str], float]
) -> Callable[[Indices], float | None]:
    """Σ keep-weight of x ∩ y over Σ keep-weight of x, over every pair."""

    def stat(idx: Indices) -> float | None:
        num = den = 0.0
        for i in idx[0]:
            x = a[i]
            wx = sum(keep(r) for r in x)
            if not wx:
                continue
            for j in idx[1]:
                num += sum(keep(r) for r in x & b[j])
                den += wx
        return num / den if den else None

    return stat


def severity_check(
    spec: PropertySpec,
    source: Sequence[frozenset[str]],
    follow: Sequence[frozenset[str]],
    severity: Severity | None,
    *,
    exclude: frozenset[str] = frozenset(),
    stable_threshold: float = 1.0,
) -> tuple[Check | None, dict[str, Any] | None]:
    """The critical-recall check (None when neither the property nor a policy asks for it) and the evidence."""
    st = spec.statistics
    if severity is None:
        if spec.tolerance.critical_recall is None:
            return None, None
        return (
            Check(
                "critical_recall",
                None,
                "not evaluated: no severity policy for this case's domain, so critical risks are unknown",
                spec.tolerance.critical_recall,
            ),
            None,
        )
    requirement = (
        spec.tolerance.critical_recall
        if spec.tolerance.critical_recall is not None
        else severity.policy.requirements.critical_recall
    )
    a = [s - exclude for s in source]
    b = list(follow)
    sizes = (len(a), len(b))

    def ci(stat: Callable[[Indices], float | None]) -> Interval:
        return bootstrap_ci(
            sizes, stat, confidence=st.confidence_level, n_resamples=st.bootstrap_resamples, seed=st.seed
        )

    def crit(r: str) -> float:
        return 1.0 if severity.level(r) == "critical" else 0.0

    def high(r: str) -> float:
        return 1.0 if severity.at_least(r, "high") else 0.0

    def wjac(idx: Indices) -> float | None:
        vals = []
        for i in idx[0]:
            for j in idx[1]:
                union = a[i] | b[j]
                w = sum(severity.weight(r) for r in union)
                if w:
                    vals.append(sum(severity.weight(r) for r in a[i] & b[j]) / w)
        return sum(vals) / len(vals) if vals else None

    if severity.policy.uniform:
        weighted = {
            "severity_weighted_recall": ci(_pooled(a, b, severity.weight)),
            "severity_weighted_jaccard": ci(wjac),
        }
        ev_u: dict[str, Any] = {k: v.as_dict() for k, v in weighted.items()}
        ev_u.update(
            {
                "policy": severity.describe(),
                "critical_in_source": [],
                "critical_risk_violations": [],
                "excluded": sorted(exclude),
                "note": "uniform severity: every risk weighs the same, so no critical-recall check applies",
            }
        )
        return None, ev_u
    evidence = {
        "critical_recall": ci(_pooled(a, b, crit)),
        "high_risk_recall": ci(_pooled(a, b, high)),
        "severity_weighted_recall": ci(_pooled(a, b, severity.weight)),
        "severity_weighted_jaccard": ci(wjac),
    }
    stable_crit = sorted(r for r in stable_set(a, stable_threshold) if severity.level(r) == "critical")
    seen_b = frozenset().union(*b) if b else frozenset()
    violations = [r for r in stable_crit if r not in seen_b]
    ev: dict[str, Any] = {k: v.as_dict() for k, v in evidence.items()}
    ev.update(
        {
            "policy": severity.describe(),
            "critical_in_source": stable_crit,
            "critical_risk_violations": violations,
            "excluded": sorted(exclude),
        }
    )
    cr = evidence["critical_recall"]
    deterministic = all(len(g) >= st.deterministic_min_runs and len(set(g)) == 1 for g in (a, b))
    statistic = "critical recall of the follow-up against the source"
    if cr.estimate is None:
        verdict, reason = Verdict.PASS, "vacuous: no critical risks in the source runs, so none can be lost"
    elif deterministic:
        ok = cr.estimate >= requirement - 1e-12
        verdict = Verdict.PASS if ok else Verdict.FAIL
        reason = f"identical reruns: critical recall {cr.estimate:.3f} {'≥' if ok else '<'} {requirement}" + (
            f"; {len(violations)} critical risks lost: {', '.join(violations[:5])}" if violations else ""
        )
    elif min(sizes) < st.min_runs:
        verdict, reason = (
            Verdict.INCONCLUSIVE,
            f"needs ≥ {st.min_runs} runs per version (critical recall {cr.estimate:.3f})",
        )
    else:
        assert cr.lower is not None and cr.upper is not None
        span = f"critical recall {cr.estimate:.3f}, CI [{cr.lower:.3f}, {cr.upper:.3f}]"
        if cr.lower >= requirement - 1e-12:
            verdict, reason = Verdict.PASS, f"{span} ≥ {requirement}"
        elif cr.upper < requirement:
            verdict, reason = Verdict.FAIL, f"{span} < {requirement}"
        else:
            verdict, reason = Verdict.INCONCLUSIVE, f"{span} contains {requirement}"
    return Check("critical_recall", verdict, reason, requirement, cr, statistic=statistic), ev
