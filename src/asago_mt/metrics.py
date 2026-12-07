"""Set-agreement measures used throughout the report."""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence
from itertools import combinations, product
from typing import Literal, TypeVar

T = TypeVar("T")

EmptyPolicy = Literal["one", "zero", "skip"]
Pairing = Literal["all", "index"]


def jaccard(a: Iterable[str], b: Iterable[str], empty: EmptyPolicy = "one") -> float | None:
    """Jaccard index of two risk-ID sets.

    Two empty outputs are identical (``one``), but agreeing on nothing is not
    useful agreement, so callers may score it ``zero`` or drop it (``skip``).
    The report counts empty pairs separately whichever policy is chosen.
    """
    sa, sb = set(a), set(b)
    union = sa | sb
    if not union:
        return {"one": 1.0, "zero": 0.0, "skip": None}[empty]
    return len(sa & sb) / len(union)


def chance_jaccard(size_a: int, size_b: int, universe: int) -> float | None:
    """Expected Jaccard index of two random sets of these sizes drawn from ``universe`` items."""
    if universe <= 0 or (size_a == 0 and size_b == 0):
        return None
    inter = size_a * size_b / universe
    union = size_a + size_b - inter
    return inter / union if union > 0 else None


def chance_corrected_jaccard(a: Iterable[str], b: Iterable[str], universe: int | None) -> float | None:
    """Jaccard rescaled so 0 = what random sets of the same sizes would share and 1 = identical.

    Larger outputs overlap more by chance, so raw Jaccard rewards configurations that
    return many risks; this correction (in the spirit of Cohen's kappa) removes that.
    """
    if not universe:
        return None
    sa, sb = set(a), set(b)
    j = jaccard(sa, sb, "skip")
    jc = chance_jaccard(len(sa), len(sb), universe)
    if j is None or jc is None or jc >= 1:
        return None
    return (j - jc) / (1 - jc)


def mean(values: Iterable[float | None]) -> float | None:
    vals = [v for v in values if v is not None]
    return sum(vals) / len(vals) if vals else None


def stdev(values: Iterable[float | None]) -> float | None:
    vals = [v for v in values if v is not None]
    if len(vals) < 2:
        return None
    m = sum(vals) / len(vals)
    return math.sqrt(sum((v - m) ** 2 for v in vals) / (len(vals) - 1))


def within_pairs(runs: Sequence[T]) -> list[tuple[T, T]]:
    return list(combinations(runs, 2))


def cross_pairs(a: Sequence[T], b: Sequence[T], pairing: Pairing = "all") -> list[tuple[T, T]]:
    """Run pairs between two cases: every combination, or run k with run k."""
    if pairing == "index":
        return list(zip(a, b, strict=False))
    return list(product(a, b))


def stable_set(sets: Sequence[frozenset[str]], threshold: float = 1.0) -> frozenset[str]:
    """Risks present in at least ``threshold`` of the runs (1.0 = every run)."""
    if not sets:
        return frozenset()
    need = max(1, math.ceil(threshold * len(sets) - 1e-9))
    counts: dict[str, int] = {}
    for s in sets:
        for r in s:
            counts[r] = counts.get(r, 0) + 1
    return frozenset(r for r, n in counts.items() if n >= need)


def ratio(n: int, d: int) -> float | None:
    return n / d if d else None
