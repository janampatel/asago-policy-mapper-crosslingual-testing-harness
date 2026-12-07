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

No third-party statistics library is needed; everything is exact combinatorics.
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from dataclasses import dataclass
from itertools import combinations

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
