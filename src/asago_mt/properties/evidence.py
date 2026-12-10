"""Set statistics over two groups of runs, with bootstrap confidence intervals.

The groups are the runs of a *source* version (A) and a *follow-up* version (B)
of one policy. Every statistic is a function of run indices so that
:func:`~asago_mt.stats.bootstrap_ci` can resample runs within each group.

* ``within``: mean agreement of run pairs of the same version, pooled over A
  and B (the rerun agreement, J_rerun). A resample can repeat a run; a run is
  never paired with a copy of itself.
* ``cross``: mean agreement of every (A run, B run) pair (J_cross).
* ``delta``: ``within - cross``, the drop in agreement caused by the
  transformation beyond rerun noise. Its estimate is exactly the statistic of
  the permutation test in :mod:`asago_mt.stats`.
* ``retention``: share of the risks in A's runs that are present in B's runs,
  pooled over every (A run, B run) pair.
* ``violation_rate``: risks stable in one version and absent from every run of
  the other, divided by the risks stable in either (the definition of the
  metamorphic-relations table).

Agreement is Jaccard or chance-corrected Jaccard (:mod:`asago_mt.metrics`), or, given an
:class:`~asago_mt.properties.agreement.AgreementLevels`, one of its looser levels
(``taxonomic``, ``semantic``, ``group``, ``downstream``).
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from itertools import combinations
from typing import Any

from asago_mt.metrics import EmptyPolicy, chance_corrected_jaccard, jaccard, stable_set
from asago_mt.stats import Interval, bootstrap_ci

Indices = Sequence[Sequence[int]]


@dataclass
class TwoGroups:
    a: list[frozenset[str]]
    b: list[frozenset[str]]
    universe: int | None = None
    empty: EmptyPolicy = "one"
    stable_threshold: float = 1.0
    levels: Any = None  # AgreementLevels, for the taxonomic / semantic / group / downstream metrics
    custom: Callable[[int, int], float | None] | None = None  # pairwise similarity for the "custom" metric
    _cache: dict[tuple[str, int, int], float | None] = field(default_factory=dict, repr=False)

    @property
    def runs(self) -> list[frozenset[str]]:
        return self.a + self.b

    @property
    def sizes(self) -> tuple[int, int]:
        return len(self.a), len(self.b)

    def _sim(self, metric: str, i: int, j: int) -> float | None:
        """Agreement of pooled runs ``i`` and ``j`` (B's runs are numbered after A's)."""
        key = (metric, min(i, j), max(i, j))
        if key not in self._cache:
            x, y = self.runs[i], self.runs[j]
            if metric == "jaccard":
                self._cache[key] = jaccard(x, y, self.empty)
            elif metric == "chance_corrected_jaccard":
                self._cache[key] = chance_corrected_jaccard(x, y, self.universe)
            elif metric == "custom":
                if self.custom is None:
                    raise ValueError("the custom metric needs a pairwise similarity")
                self._cache[key] = self.custom(min(i, j), max(i, j))
            else:
                if self.levels is None:
                    raise ValueError(f"the {metric} agreement level needs the catalogue (AgreementLevels)")
                self._cache[key] = self.levels.similarity(metric, x, y)
        return self._cache[key]

    def _pooled(self, idx: Indices) -> tuple[list[int], list[int]]:
        ia, ib = idx
        return list(ia), [len(self.a) + j for j in ib]

    def within(self, metric: str) -> Callable[[Indices], float | None]:
        def stat(idx: Indices) -> float | None:
            vals: list[float] = []
            for group in self._pooled(idx):
                for i, j in combinations(group, 2):
                    if i != j and (v := self._sim(metric, i, j)) is not None:
                        vals.append(v)
            return sum(vals) / len(vals) if vals else None

        return stat

    def cross(self, metric: str) -> Callable[[Indices], float | None]:
        def stat(idx: Indices) -> float | None:
            ga, gb = self._pooled(idx)
            vals = [v for i in ga for j in gb if (v := self._sim(metric, i, j)) is not None]
            return sum(vals) / len(vals) if vals else None

        return stat

    def delta(self, metric: str) -> Callable[[Indices], float | None]:
        w, c = self.within(metric), self.cross(metric)

        def stat(idx: Indices) -> float | None:
            wv, cv = w(idx), c(idx)
            return None if wv is None or cv is None else wv - cv

        return stat

    def retention(self, idx: Indices) -> float | None:
        ia, ib = idx
        kept = total = 0
        for i in ia:
            for j in ib:
                kept += len(self.a[i] & self.b[j])
                total += len(self.a[i])
        return kept / total if total else None

    def violation_rate(self, idx: Indices) -> float | None:
        ia, ib = idx
        if not ia or not ib:
            return None
        ra, rb = [self.a[i] for i in ia], [self.b[j] for j in ib]
        sa, sb = stable_set(ra, self.stable_threshold), stable_set(rb, self.stable_threshold)
        seen_a, seen_b = frozenset().union(*ra), frozenset().union(*rb)
        union = sa | sb
        return (len(sa - seen_b) + len(sb - seen_a)) / len(union) if union else 0.0

    # ---- facts about the observed runs --------------------------------------------------

    def deterministic(self, min_runs: int) -> bool:
        """Every version reran at least ``min_runs`` times with identical outputs."""
        return all(len(g) >= min_runs and len(set(g)) == 1 for g in (self.a, self.b))

    def all_empty(self) -> bool:
        return bool(self.a or self.b) and not any(self.a) and not any(self.b)


def agreement_evidence(groups: TwoGroups, *, confidence: float, n_resamples: int, seed: int) -> dict[str, Interval]:
    """Every statistic above with its bootstrap interval, keyed by name."""

    def ci(stat: Callable[[Indices], float | None]) -> Interval:
        return bootstrap_ci(groups.sizes, stat, confidence=confidence, n_resamples=n_resamples, seed=seed)

    out: dict[str, Interval] = {}
    for metric, prefix in (("jaccard", ""), ("chance_corrected_jaccard", "chance_corrected_")):
        m: str = metric
        out[f"{prefix}within"] = ci(groups.within(m))
        out[f"{prefix}cross"] = ci(groups.cross(m))
        out[f"{prefix}delta"] = ci(groups.delta(m))
    out["retention"] = ci(groups.retention)
    out["violation_rate"] = ci(groups.violation_rate)
    return out


def level_evidence(groups: TwoGroups, *, confidence: float, n_resamples: int, seed: int) -> dict[str, Any]:
    """Within, cross and delta at every agreement level, with chance levels for the loose ones."""
    if groups.levels is None:
        return {}

    def ci(stat: Callable[[Indices], float | None]) -> Interval:
        return bootstrap_ci(groups.sizes, stat, confidence=confidence, n_resamples=n_resamples, seed=seed)

    out: dict[str, Any] = {}
    from asago_mt.properties.agreement import LEVELS

    for level in LEVELS:
        metric = "jaccard" if level == "exact" else level
        block: dict[str, Any] = {
            "within": ci(groups.within(metric)).as_dict(),
            "cross": ci(groups.cross(metric)).as_dict(),
            "delta": ci(groups.delta(metric)).as_dict(),
        }
        if level != "exact":
            chances = [groups.levels.chance(level, len(x), len(y)) for x in groups.a for y in groups.b]
            good = [c for c in chances if c is not None]
            chance = sum(good) / len(good) if good else None
            cross = block["cross"]["estimate"]
            block["chance_cross"] = None if chance is None else round(chance, 4)
            block["cross_chance_corrected"] = (
                None if chance is None or cross is None or chance >= 1 else round((cross - chance) / (1 - chance), 4)
            )
        if level == "downstream":
            cov = groups.levels.coverage(groups.a + groups.b)
            block["coverage"] = None if cov is None else round(cov, 4)
        out[level] = block
    return out
