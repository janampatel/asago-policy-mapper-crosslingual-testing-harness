"""Agreement between two risk sets at several levels, side by side.

* ``exact``: Jaccard of the risk IDs (the measure everything else in the report uses).
* ``taxonomic``: soft Jaccard where two different risks also match when the catalogue maps
  them to each other (SKOS exact/close/broad/narrow) or puts them at most 2 steps apart in its
  hierarchy (e.g. two variants of one parent risk).
* ``semantic``: as ``taxonomic``, also accepting SKOS related matches and an embedding cosine
  of at least 0.70 between the risks' names and descriptions.
* ``group``: Jaccard of the risk *groups* (themes) the two outputs cover, each risk replaced
  by the catalogue group it belongs to (``isPartOf``; a variant by its parent's group; a risk
  without a group stands for itself). Two outputs that name different privacy risks still agree
  that the policy raises the privacy theme.
* ``downstream``: Jaccard of the mitigation actions the two outputs imply (the controls a
  policy owner would put in place), from the ``mitigations`` the mapper attaches to each risk.

Soft Jaccard is M / (|A| + |B| - M), with M the size of a maximum one-to-one matching of
close risks (exact pairs first), so each risk counts at most once. Looser levels match more by
construction, so each also gets a *chance level*: the mean agreement of random outputs of the
same sizes (seeded Monte Carlo; drawn from the risks the mapper can output, then mapped to
their groups for ``group``, or for
``downstream`` from the risks whose mitigations are known), and a chance-corrected value
(observed - chance) / (1 - chance). Exact agreement is never replaced.
"""

from __future__ import annotations

import random
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Literal

from asago_mt.catalogue_graph import RELATIONS, CatalogueGraph, LooseSettings, _match_one_to_one
from asago_mt.metrics import jaccard

Level = Literal["exact", "taxonomic", "semantic", "group", "downstream"]
LEVELS: tuple[str, ...] = ("exact", "taxonomic", "semantic", "group", "downstream")

SETTINGS: dict[str, LooseSettings] = {
    "taxonomic": LooseSettings(relations=("mapped", "hierarchy"), max_distance=2),
    "semantic": LooseSettings(relations=RELATIONS, max_distance=2, threshold=0.70),
}


@dataclass
class AgreementLevels:
    """Similarity of two risk sets at each level, with caches (one instance per analysis)."""

    graph: CatalogueGraph
    mitigations: Mapping[str, frozenset[str]] = field(default_factory=dict)  # risk ID -> action IDs
    chance_samples: int = 100
    seed: int = 0
    _near: dict[tuple[str, str], set[str]] = field(default_factory=dict, repr=False)
    _chance: dict[tuple[str, int, int], float | None] = field(default_factory=dict, repr=False)
    _group: dict[str, str] = field(default_factory=dict, repr=False)

    def near(self, level: str, rid: str) -> set[str]:
        key = (level, rid)
        if key not in self._near:
            self._near[key] = self.graph.neighbourhood(rid, SETTINGS[level])
        return self._near[key]

    def soft_jaccard(self, level: str, a: frozenset[str], b: frozenset[str]) -> float | None:
        if not a and not b:
            return 1.0
        s = SETTINGS[level]
        exp = sorted(a)
        nb = {r: self.near(level, r) for r in exp}
        matched = len(_match_one_to_one(exp, set(b), nb, lambda x, y: self.graph.relation(x, y, s) or "none"))
        return matched / (len(a) + len(b) - matched)

    def groups(self, risks: frozenset[str]) -> frozenset[str]:
        """The risk groups (themes) a set of risks covers; an ungrouped risk stands for itself."""
        out = set()
        for r in risks:
            if r not in self._group:
                g = self.graph.group_of(r)
                self._group[r] = f"group:{g}" if g is not None else f"risk:{r}"
            out.add(self._group[r])
        return frozenset(out)

    def actions(self, risks: frozenset[str]) -> frozenset[str]:
        return frozenset(x for r in risks for x in self.mitigations.get(r, ()))

    def similarity(self, level: str, a: frozenset[str], b: frozenset[str]) -> float | None:
        if level == "exact":
            return jaccard(a, b)
        if level == "downstream":
            return jaccard(self.actions(a), self.actions(b))
        if level == "group":
            return jaccard(self.groups(a), self.groups(b))
        return self.soft_jaccard(level, a, b)

    def similarity_fn(self, level: str) -> Callable[[frozenset[str], frozenset[str]], float | None]:
        return lambda a, b: self.similarity(level, a, b)

    def coverage(self, runs: list[frozenset[str]]) -> float | None:
        """Share of output risks that carry at least one mitigation (for the downstream level)."""
        total = sum(len(r) for r in runs)
        return sum(1 for r in runs for x in r if self.mitigations.get(x)) / total if total else None

    def chance(self, level: str, size_a: int, size_b: int) -> float | None:
        """Mean similarity of random outputs of these sizes.

        Taxonomic / semantic / group: drawn from the mapper's output universe. Downstream: drawn from the
        risks whose mitigations are known (those seen in the runs), an approximation, since the
        mitigations of risks never output are not in the traces.
        """
        if level == "exact":
            return None
        key = (level, size_a, size_b)
        if key not in self._chance:
            universe = sorted(self.mitigations) if level == "downstream" else sorted(self.graph.universe)
            if not universe or max(size_a, size_b) > len(universe) or (size_a == 0 and size_b == 0):
                self._chance[key] = None
            else:
                rng = random.Random(f"{self.seed}:{level}:{size_a}:{size_b}")
                vals = [
                    self.similarity(
                        level, frozenset(rng.sample(universe, size_a)), frozenset(rng.sample(universe, size_b))
                    )
                    for _ in range(self.chance_samples)
                ]
                good = [v for v in vals if v is not None]
                self._chance[key] = sum(good) / len(good) if good else None
        return self._chance[key]
