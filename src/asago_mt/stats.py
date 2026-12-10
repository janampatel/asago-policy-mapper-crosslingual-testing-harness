"""Noise-aware statistical verdicts (milestone 3).

Plain means say *how much* two languages disagree; these tests say whether the
disagreement is more than the mapper's own rerun noise would produce.

* **Language-pair test** (per intent, per language pair): an exact permutation
  test. Under the null hypothesis the language does not matter, so the runs of
  language A and language B are exchangeable. The statistic is

      Δ = mean Jaccard of within-language run pairs − mean Jaccard of cross-language run pairs

  and large Δ means runs agree with their own language more than with the
  other. Every relabelling of the pooled runs is enumerated when feasible
  (with 5 runs each: C(10, 5) = 252), otherwise a seeded Monte Carlo sample is
  used. With few runs the smallest achievable p-value is large (2 runs each:
  1/3), and the verdict says "inconclusive" instead of "consistent".

* **Per-risk test**: for each risk, Fisher's exact test on how often it is
  present in A's runs versus B's runs (e.g. 5/5 vs 0/5), with Benjamini–Hochberg
  correction across all risks of the comparison set. A significant risk is a
  difference that rerun noise does not explain.

* **Confidence intervals** (verification foundation): a seeded percentile
  bootstrap that resamples *runs* within each condition (never run pairs,
  which share runs and are not independent), Wilson score intervals for a
  risk's presence rate, and Newcombe's hybrid score interval for the
  difference of two presence rates. They feed the tolerance-based property
  decisions in :mod:`asago_mt.properties`; the tests above stay as evidence.

No third-party statistics library is needed; everything is exact combinatorics
or the standard library's ``statistics.NormalDist``.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass
from itertools import combinations
from statistics import NormalDist
from typing import Any

from asago_mt.metrics import EmptyPolicy, jaccard


def fisher_exact(a: int, n1: int, b: int, n2: int) -> float:
    """Two-sided Fisher exact p-value for presence counts ``a``/``n1`` versus ``b``/``n2``.

    Sums the probabilities of every table with the same margins that is at
    most as likely as the observed one (the usual two-sided definition).
    """
    if not (0 <= a <= n1 and 0 <= b <= n2):
        raise ValueError("counts out of range")
    k = a + b
    n = n1 + n2
    total = math.comb(n, k)

    def prob(x: int) -> float:
        return math.comb(n1, x) * math.comb(n2, k - x) / total

    p_obs = prob(a)
    lo, hi = max(0, k - n2), min(k, n1)
    p = sum(q for x in range(lo, hi + 1) if (q := prob(x)) <= p_obs * (1 + 1e-9))
    return min(1.0, p)


def bh_adjust(pvalues: Sequence[float]) -> list[float]:
    """Benjamini–Hochberg adjusted p-values (q-values), in the input order."""
    m = len(pvalues)
    if m == 0:
        return []
    order = sorted(range(m), key=lambda i: pvalues[i])
    q = [0.0] * m
    running = 1.0
    for rank in range(m, 0, -1):
        i = order[rank - 1]
        running = min(running, pvalues[i] * m / rank)
        q[i] = running
    return q


@dataclass
class PermutationResult:
    within: float | None
    cross: float | None
    delta: float | None
    p_value: float | None
    min_p: float | None
    permutations: int
    exact: bool


def _mean(xs: list[float]) -> float | None:
    return sum(xs) / len(xs) if xs else None


def language_permutation_test(
    a: Sequence[frozenset[str]],
    b: Sequence[frozenset[str]],
    *,
    empty: EmptyPolicy = "one",
    max_permutations: int = 20000,
    seed: int = 0,
) -> PermutationResult:
    """One-sided exact permutation test: do runs agree more within a language than across?"""
    runs = list(a) + list(b)
    na, n = len(a), len(a) + len(b)
    if len(a) < 2 or len(b) < 2:
        return PermutationResult(None, None, None, None, None, 0, True)
    sim: dict[tuple[int, int], float | None] = {
        (i, j): jaccard(runs[i], runs[j], empty) for i, j in combinations(range(n), 2)
    }

    def stat(group_a: frozenset[int]) -> tuple[float | None, float | None]:
        within, cross = [], []
        for (i, j), v in sim.items():
            if v is None:
                continue
            if (i in group_a) == (j in group_a):
                within.append(v)
            else:
                cross.append(v)
        return _mean(within), _mean(cross)

    w_obs, c_obs = stat(frozenset(range(na)))
    if w_obs is None or c_obs is None:
        return PermutationResult(w_obs, c_obs, None, None, None, 0, True)
    d_obs = w_obs - c_obs

    n_splits = math.comb(n, na)
    exact = n_splits <= max_permutations
    if exact:
        splits = (frozenset(s) for s in combinations(range(n), na))
    else:
        rng = random.Random(seed)
        splits = (frozenset(rng.sample(range(n), na)) for _ in range(max_permutations))

    count = total = 0
    for s in splits:
        w, c = stat(s)
        total += 1
        if w is not None and c is not None and (w - c) >= d_obs - 1e-12:
            count += 1
    if exact:
        p = count / total
        # The observed split and (for equal group sizes) its mirror image always count.
        min_p = (2 if na == n - na else 1) / n_splits
    else:
        p = (count + 1) / (total + 1)
        min_p = 1 / (total + 1)
    return PermutationResult(w_obs, c_obs, d_obs, p, min_p, total, exact)


@dataclass
class RiskTest:
    risk_id: str
    present_a: int
    runs_a: int
    present_b: int
    runs_b: int
    p_value: float
    q_value: float = 1.0


def risk_presence_tests(a: Sequence[frozenset[str]], b: Sequence[frozenset[str]]) -> list[RiskTest]:
    """Fisher test for every risk that appears in any run of either language (q-values not yet set)."""
    risks = sorted(set().union(*a, *b)) if (a or b) else []
    out = []
    for rid in risks:
        ka = sum(1 for s in a if rid in s)
        kb = sum(1 for s in b if rid in s)
        out.append(RiskTest(rid, ka, len(a), kb, len(b), fisher_exact(ka, len(a), kb, len(b))))
    return out


def min_fisher_p(n1: int, n2: int) -> float:
    """Smallest two-sided Fisher p-value achievable with these run counts (all vs none)."""
    if n1 == 0 or n2 == 0:
        return 1.0
    return min(fisher_exact(n1, n1, 0, n2), fisher_exact(0, n1, n2, n2))


# ---- confidence intervals ---------------------------------------------------------------------


@dataclass(frozen=True)
class Interval:
    """A point estimate with a two-sided confidence interval.

    ``lower``/``upper`` are ``None`` when no interval can be computed (for
    example too few valid bootstrap resamples); ``estimate`` is ``None`` when the
    statistic itself is undefined. Each bound is also a one-sided bound at
    ``(1 + confidence_level) / 2``.
    """

    estimate: float | None
    lower: float | None
    upper: float | None
    confidence_level: float
    method: str
    n_resamples: int = 0

    def as_dict(self, nd: int = 4) -> dict[str, Any]:
        d = asdict(self)
        for k in ("estimate", "lower", "upper"):
            if d[k] is not None:
                d[k] = round(d[k], nd)
        return d


def _check_confidence(confidence: float) -> None:
    if not 0 < confidence < 1:
        raise ValueError("confidence level must be between 0 and 1")


def _quantile(sorted_values: Sequence[float], q: float) -> float:
    """Linear-interpolation quantile (the usual ``type 7`` definition) of sorted values."""
    pos = q * (len(sorted_values) - 1)
    lo = math.floor(pos)
    hi = min(lo + 1, len(sorted_values) - 1)
    return sorted_values[lo] + (pos - lo) * (sorted_values[hi] - sorted_values[lo])


def bootstrap_ci(
    sizes: Sequence[int],
    statistic: Callable[[Sequence[Sequence[int]]], float | None],
    *,
    confidence: float = 0.95,
    n_resamples: int = 2000,
    seed: int = 0,
    min_valid: float = 0.5,
) -> Interval:
    """Percentile bootstrap over independent groups of runs.

    ``sizes`` gives the number of runs in each group (condition). ``statistic``
    receives one list of run *indices* per group, may contain repeats, and
    returns the statistic or ``None`` when it is undefined for that resample
    (for example a group whose runs are all copies of one run, when the
    statistic needs two distinct runs). The estimate uses every run once.
    If fewer than ``min_valid`` of the resamples are defined, no interval is
    returned. Resampling is seeded, so the result is reproducible.
    """
    _check_confidence(confidence)
    if n_resamples < 1:
        raise ValueError("n_resamples must be positive")
    estimate = statistic([list(range(n)) for n in sizes])
    if estimate is None or any(n < 1 for n in sizes):
        return Interval(estimate, None, None, confidence, "percentile bootstrap over runs", 0)
    rng = random.Random(seed)
    values: list[float] = []
    for _ in range(n_resamples):
        sample = [[rng.randrange(n) for _ in range(n)] for n in sizes]
        v = statistic(sample)
        if v is not None:
            values.append(v)
    if len(values) < min_valid * n_resamples:
        return Interval(estimate, None, None, confidence, "percentile bootstrap over runs", len(values))
    values.sort()
    tail = (1 - confidence) / 2
    return Interval(
        estimate,
        _quantile(values, tail),
        _quantile(values, 1 - tail),
        confidence,
        "percentile bootstrap over runs",
        len(values),
    )


def _z(confidence: float) -> float:
    return NormalDist().inv_cdf(1 - (1 - confidence) / 2)


def wilson_interval(k: int, n: int, confidence: float = 0.95) -> Interval:
    """Wilson score interval for a proportion ``k / n`` (well behaved at 0/n and n/n)."""
    _check_confidence(confidence)
    if not 0 <= k <= n:
        raise ValueError("counts out of range")
    if n == 0:
        return Interval(None, None, None, confidence, "Wilson score", 0)
    z = _z(confidence)
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    lower = 0.0 if k == 0 else max(0.0, centre - half)
    upper = 1.0 if k == n else min(1.0, centre + half)
    return Interval(p, lower, upper, confidence, "Wilson score", 0)


def newcombe_difference(k1: int, n1: int, k2: int, n2: int, confidence: float = 0.95) -> Interval:
    """Newcombe's hybrid score interval for ``k1/n1 - k2/n2`` (Newcombe 1998, method 10)."""
    a, b = wilson_interval(k1, n1, confidence), wilson_interval(k2, n2, confidence)
    if a.estimate is None or b.estimate is None:
        return Interval(None, None, None, confidence, "Newcombe hybrid score", 0)
    assert a.lower is not None and a.upper is not None and b.lower is not None and b.upper is not None
    p1, p2 = a.estimate, b.estimate
    d = p1 - p2
    lower = d - math.sqrt((p1 - a.lower) ** 2 + (b.upper - p2) ** 2)
    upper = d + math.sqrt((a.upper - p1) ** 2 + (p2 - b.lower) ** 2)
    return Interval(d, max(-1.0, lower), min(1.0, upper), confidence, "Newcombe hybrid score", 0)
