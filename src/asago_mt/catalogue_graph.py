"""How close two risks are, according to the risk catalogue (for the *loose* evaluation mode).

The strict evaluation (upstream ``asago-policy-mapper eval``) counts a ground-truth risk as found
only if the very same risk ID is output. The loose mode also accepts a *close* risk. Closeness
comes from what the catalogue (AI Atlas Nexus) defines, plus an optional embedding similarity:

=============  ==========================================================================
relation       two different risks are close when ...
=============  ==========================================================================
``mapped``     a SKOS mapping links them: exact, close, broad or narrow match (either way)
``hierarchy``  they are at most ``max_distance`` steps apart in the risk hierarchy
``related``    a SKOS related match links them (weaker: "see also")
``semantic``   the cosine similarity of their name + description embeddings is at least a
               threshold (pairs stored at snapshot time, see :data:`SNAPSHOT_PROBE`)
=============  ==========================================================================

**The hierarchy.** Every risk sits in one risk group (``isPartOf``). Variant risks
(``<parent>---<variant>``, e.g. *Unauthorized disclosure - Health data*) add a level: group →
parent risk → variant. The mapper collapses variants into their parent when it indexes, and the
ground truth sometimes names the parent, which the mapper cannot output itself. Distances are
tree distances: variant ↔ its parent 1; two variants of one parent 2; two plain risks of one group
2; variants of different parents in one group 4. The default ``max_distance`` of 2 is the analogue
of two CWE weaknesses under the same CWE category, while keeping very large groups (AIR's
*Privacy violations/sensitive data combinations* has 72 risks) from matching everything.

The harness does not depend on ``ai-atlas-nexus``: a *snapshot* of the catalogue graph is made
with the mapper's own Python (``asago-mt catalogue-snapshot``) and stored as JSON. One for the
catalogue of upstream ``main`` ships with the package.

Loose scores are higher by construction, and coarse relations can be met by chance.
:func:`loose_eval` therefore also gives what a random output of the same size, drawn from the
risks the mapper can output, would score (computed exactly, not sampled), and the
chance-corrected score ``(observed - chance) / (1 - chance)``.
"""

from __future__ import annotations

import json
import math
import random
import subprocess
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any

from .gold_eval import sanitise
from .runner import venv_python

SNAPSHOT_VERSION = 1
RELATIONS = ("mapped", "hierarchy", "related", "semantic")  # strongest first
DEFAULT_RELATIONS = RELATIONS
DEFAULT_MAX_DISTANCE = 2
DEFAULT_SEMANTIC_THRESHOLD = 0.70
MATCHINGS = ("one-to-one", "many-to-many")
DEFAULT_SNAPSHOT = Path(__file__).parent / "data" / "catalogue_graph.json"
VARIANT_SEP = "---"  # the mapper's variant convention (extract/index.py, _collapse_variants)

_MAPPED_KINDS = ("exact_mappings", "close_mappings", "broad_mappings", "narrow_mappings")

# Runs with the mapper's Python. argv: model name ('' for no embeddings), top-k, minimum cosine.
SNAPSHOT_PROBE = r"""
import hashlib, json, sys
from ai_atlas_nexus import AIAtlasNexus
try:
    from asago_policy_mapper.cli import EXCLUDED_TAXONOMIES
except Exception:
    EXCLUDED_TAXONOMIES = None
try:
    from asago_policy_mapper.taxonomy import apply_description_overrides
except Exception:
    apply_description_overrides = list
import importlib.metadata as md

model_name, top_k, min_cos = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
nexus = AIAtlasNexus()
kinds = ("exact_mappings", "close_mappings", "broad_mappings", "narrow_mappings", "related_mappings")
risks, desc_of = {}, {}
for r in apply_description_overrides(nexus.get_all_risks()):
    d = r.model_dump()
    desc_of[r.id] = " ".join((d.get("description") or "").split())
    tax = d.get("isDefinedByTaxonomy")
    risks[r.id] = {
        "name": d.get("name") or "",
        "taxonomy": tax,
        "group": d.get("isPartOf"),
        "output": EXCLUDED_TAXONOMIES is None or tax not in EXCLUDED_TAXONOMIES,
        **{k: sorted(d.get(k) or []) for k in kinds if d.get(k)},
    }
groups = {}
for g in nexus.get_all("groups"):
    d = g.model_dump()
    groups[g.id] = {"name": d.get("name") or "", "taxonomy": d.get("isDefinedByTaxonomy")}
semantic = {}
if model_name:
    from sentence_transformers import SentenceTransformer
    ids = sorted(i for i, v in risks.items() if v["output"])
    texts = [f"{risks[i]['name']}: {desc_of[i]}".strip() for i in ids]
    emb = SentenceTransformer(model_name).encode(texts, normalize_embeddings=True, batch_size=64)
    sims = emb @ emb.T
    for a, i in enumerate(ids):
        order = sims[a].argsort()[::-1]
        near = [(ids[b], round(float(sims[a][b]), 4)) for b in order if b != a and sims[a][b] >= min_cos][:top_k]
        if near:
            semantic[i] = near
try:
    nexus_version = md.version("ai-atlas-nexus")
except Exception:
    nexus_version = None
print(json.dumps({
    "ai_atlas_nexus": nexus_version,
    "excluded_taxonomies": sorted(EXCLUDED_TAXONOMIES) if EXCLUDED_TAXONOMIES is not None else None,
    "semantic_model": model_name or None, "semantic_top_k": top_k, "semantic_min_cosine": min_cos,
    "risks": risks, "groups": groups, "semantic": semantic,
}))
"""


def make_snapshot(
    mapper_exe: Path,
    *,
    model: str = "sentence-transformers/all-MiniLM-L6-v2",
    top_k: int = 25,
    min_cosine: float = 0.6,
    catalogue_id: str | None = None,
    timeout: int = 1800,
) -> dict[str, Any]:
    """Snapshot the catalogue graph with the Python environment of ``mapper_exe``."""
    python = venv_python(mapper_exe)
    if not python.exists():
        raise FileNotFoundError(f"no Python next to {mapper_exe}")
    proc = subprocess.run(
        [str(python), "-c", SNAPSHOT_PROBE, model, str(top_k), str(min_cosine)],
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"catalogue snapshot failed:\n{proc.stderr[-3000:]}")
    data = json.loads(proc.stdout.strip().splitlines()[-1])
    return {"snapshot_version": SNAPSHOT_VERSION, "catalogue": catalogue_id, **data}


@dataclass(frozen=True)
class LooseSettings:
    relations: tuple[str, ...] = DEFAULT_RELATIONS
    max_distance: int = DEFAULT_MAX_DISTANCE
    threshold: float = DEFAULT_SEMANTIC_THRESHOLD
    matching: str = "one-to-one"  # or "many-to-many"
    chance_samples: int = 200  # random outputs for the one-to-one chance level
    seed: int = 0

    def __post_init__(self) -> None:
        unknown = [r for r in self.relations if r not in RELATIONS]
        if unknown:
            raise ValueError(f"unknown relation(s) {unknown}; choose from {list(RELATIONS)}")
        if self.matching not in MATCHINGS:
            raise ValueError(f"matching must be one of {list(MATCHINGS)}")

    def describe(self) -> dict[str, Any]:
        out: dict[str, Any] = {"relations": list(self.relations), "matching": self.matching}
        if "hierarchy" in self.relations:
            out["max_distance"] = self.max_distance
        if "semantic" in self.relations:
            out["semantic_threshold"] = self.threshold
        return out


@dataclass
class CatalogueGraph:
    """Closeness between risks, over sanitised IDs."""

    risks: dict[str, dict[str, Any]]
    groups: dict[str, dict[str, Any]] = field(default_factory=dict)
    semantic: dict[str, list[tuple[str, float]]] = field(default_factory=dict)
    meta: dict[str, Any] = field(default_factory=dict)
    _mapped: dict[str, set[str]] = field(default_factory=dict, repr=False)
    _related: dict[str, set[str]] = field(default_factory=dict, repr=False)
    _paths: dict[str, tuple[str, ...]] = field(default_factory=dict, repr=False)
    _by_group: dict[str, set[str]] = field(default_factory=dict, repr=False)
    _sim: dict[str, dict[str, float]] = field(default_factory=dict, repr=False)

    def __post_init__(self) -> None:
        for rid, v in self.risks.items():
            for kinds, store in ((_MAPPED_KINDS, self._mapped), (("related_mappings",), self._related)):
                for k in kinds:
                    for other in v.get(k) or []:
                        o = sanitise(other)
                        if o != rid:
                            store.setdefault(rid, set()).add(o)
                            store.setdefault(o, set()).add(rid)
        for rid in self.risks:
            self._add_path(rid)
            if VARIANT_SEP in rid:  # parents exist only implicitly, through their variants
                self._add_path(rid.split(VARIANT_SEP, 1)[0])
        for a, near in self.semantic.items():
            for b, cos in near:
                if a != b:
                    best = max(self._sim.get(a, {}).get(b, 0.0), float(cos))
                    self._sim.setdefault(a, {})[b] = best
                    self._sim.setdefault(b, {})[a] = best

    def _add_path(self, rid: str) -> None:
        if rid in self._paths:
            return
        group = (self.risks.get(rid) or {}).get("group")
        if VARIANT_SEP in rid:
            parent = rid.split(VARIANT_SEP, 1)[0]
            group = group or (self.risks.get(parent) or {}).get("group")
            path: tuple[str, ...] = (f"group:{group}", parent, rid) if group else (parent, rid)
        else:
            if group is None:  # an implicit parent: take its variants' group
                group = next(
                    (
                        v.get("group")
                        for k, v in self.risks.items()
                        if k.startswith(rid + VARIANT_SEP) and v.get("group")
                    ),
                    None,
                )
            path = (f"group:{group}", rid) if group else (rid,)
        self._paths[rid] = path
        self._by_group.setdefault(path[0], set()).add(rid)

    @classmethod
    def from_snapshot(cls, data: dict[str, Any]) -> CatalogueGraph:
        if data.get("snapshot_version") != SNAPSHOT_VERSION:
            raise ValueError(f"catalogue snapshot format {data.get('snapshot_version')} is not supported")
        risks = {sanitise(k): v for k, v in data["risks"].items()}
        semantic = {
            sanitise(k): [(sanitise(b), float(c)) for b, c in v] for k, v in (data.get("semantic") or {}).items()
        }
        meta = {k: v for k, v in data.items() if k not in ("risks", "groups", "semantic")}
        return cls(risks=risks, groups=data.get("groups") or {}, semantic=semantic, meta=meta)

    @classmethod
    def load(cls, path: Path = DEFAULT_SNAPSHOT) -> CatalogueGraph:
        return _load_cached(path.resolve())

    def group_of(self, rid: str) -> str | None:
        """The risk group a risk (or variant) belongs to, if the catalogue says."""
        self._add_path(rid)
        head = self._paths[rid][0]
        return head.removeprefix("group:") if head.startswith("group:") else None

    def group_members(self, group: str) -> frozenset[str]:
        """Every risk and variant in a risk group (empty for an unknown group)."""
        return frozenset(self._by_group.get(f"group:{group}", ()))

    @property
    def universe(self) -> frozenset[str]:
        """Risks the mapper can output: its taxonomies, with variants instead of their parents."""
        return frozenset(r for r, v in self.risks.items() if v.get("output", True))

    def distance(self, a: str, b: str) -> int | None:
        """Tree distance in the hierarchy (group → [parent →] risk), or None if unrelated."""
        if a == b:
            return 0
        pa, pb = self._paths.get(a), self._paths.get(b)
        if pa is None or pb is None:
            return None
        common = 0
        for x, y in zip(pa, pb, strict=False):
            if x != y:
                break
            common += 1
        return None if common == 0 else len(pa) + len(pb) - 2 * common

    def similarity(self, a: str, b: str) -> float | None:
        return self._sim.get(a, {}).get(b)

    def relation(self, a: str, b: str, s: LooseSettings) -> str | None:
        """The strongest enabled relation between two risks: ``exact``, one of :data:`RELATIONS`, or None."""
        if a == b:
            return "exact"
        for rel in RELATIONS:
            if rel not in s.relations:
                continue
            if rel == "mapped" and b in self._mapped.get(a, ()):
                return rel
            if rel == "hierarchy":
                d = self.distance(a, b)
                if d is not None and d <= s.max_distance:
                    return rel
            if rel == "related" and b in self._related.get(a, ()):
                return rel
            if rel == "semantic":
                sim = self.similarity(a, b)
                if sim is not None and sim >= s.threshold:
                    return rel
        return None

    def neighbourhood(self, rid: str, s: LooseSettings) -> set[str]:
        """``rid`` and every risk close to it under ``s``."""
        out = {rid}
        if "mapped" in s.relations:
            out |= self._mapped.get(rid, set())
        if "related" in s.relations:
            out |= self._related.get(rid, set())
        if "hierarchy" in s.relations and rid in self._paths:
            out |= {
                x
                for x in self._by_group.get(self._paths[rid][0], ())
                if (d := self.distance(rid, x)) is not None and d <= s.max_distance
            }
        if "semantic" in s.relations:
            out |= {b for b, sim in self._sim.get(rid, {}).items() if sim >= s.threshold}
        return out


@lru_cache(maxsize=4)
def _load_cached(path: Path) -> CatalogueGraph:
    return CatalogueGraph.from_snapshot(json.loads(path.read_text(encoding="utf-8")))


def _p_hit(universe: int, near: int, n: int) -> float:
    """Probability that ``n`` risks drawn at random without replacement from ``universe``
    include at least one of ``near`` given risks."""
    if near <= 0 or n <= 0:
        return 0.0
    if n > universe - near:
        return 1.0
    return 1.0 - math.comb(universe - near, n) / math.comb(universe, n)


def _cc(observed: float, chance: float) -> float | None:
    return None if chance >= 1.0 else (observed - chance) / (1.0 - chance)


_ORDER = {"exact": 0, **{r: i + 1 for i, r in enumerate(RELATIONS)}}


def _by_strength(g: str, xs: set[str], rel: Callable[[str, str], str]) -> list[str]:
    return sorted(xs, key=lambda x: (_ORDER[rel(g, x)], x))


def _match_one_to_one(
    exp: list[str], ext: set[str], nb: dict[str, set[str]], rel: Callable[[str, str], str]
) -> dict[str, str]:
    """Ground-truth risk -> output risk, each output used at most once.

    Exact pairs are fixed first; the rest is a maximum bipartite matching (augmenting paths)
    that tries each ground-truth risk's candidates strongest relation first.
    """
    owner: dict[str, str] = {g: g for g in exp if g in ext}
    cands = {g: _by_strength(g, nb[g] & ext - {g}, rel) for g in exp if g not in ext}

    def augment(g: str, seen: set[str]) -> bool:
        for x in cands[g]:
            if x in seen:
                continue
            seen.add(x)
            holder = owner.get(x)
            if holder is None or (holder != x and holder in cands and augment(holder, seen)):
                owner[x] = g
                return True
        return False

    for g in exp:
        if g in cands:
            augment(g, set())
    return {g: x for x, g in owner.items()}


def _match_many(
    exp: list[str], ext: set[str], nb: dict[str, set[str]], rel: Callable[[str, str], str]
) -> dict[str, str]:
    out = {}
    for g in exp:
        found = _by_strength(g, nb[g] & ext, rel)
        if found:
            out[g] = found[0]
    return out


def loose_eval(
    expected: Iterable[str],
    extracted: Iterable[str],
    graph: CatalogueGraph,
    settings: LooseSettings | None = None,
    *,
    acceptable: Iterable[str] = (),
) -> dict[str, Any]:
    """Recall and precision where a close risk counts as a match.

    With ``one-to-one`` matching (the default), every output risk can stand for at most one
    ground-truth risk, so one broad output cannot cover a whole family of ground-truth risks:

    * loose recall = matched ground-truth risks / ground-truth risks;
    * loose precision = (matched output risks + acceptable ones) / output risks;
    * ``on_topic``: share of output risks that are, or are close to, *some* ground-truth risk
      (many-to-one, the precision of ``many-to-many`` matching).

    With ``many-to-many``, a ground-truth risk is matched if any close risk is output, and
    precision is ``on_topic``.

    ``by_relation`` counts matched ground-truth risks by the relation they were matched through
    (``exact`` equals the strict count). ``chance`` gives the scores of a random output of the
    same size drawn from :attr:`CatalogueGraph.universe`: exact for many-to-many and for
    ``on_topic``, the mean of ``chance_samples`` seeded random outputs for one-to-one.
    """
    s = settings or LooseSettings()
    exp = sorted({sanitise(r) for r in expected})
    ext = {sanitise(r) for r in extracted}
    acc = {sanitise(r) for r in acceptable}
    nb = {g: graph.neighbourhood(g, s) for g in exp}

    def rel(a: str, b: str) -> str:
        return graph.relation(a, b, s) or "semantic"  # neighbourhoods are symmetric; never None

    match = _match_one_to_one if s.matching == "one-to-one" else _match_many
    pairs = match(exp, ext, nb, rel)
    close_to_gold: set[str] = set().union(*nb.values()) if nb else set()
    on_topic_set = {x for x in ext if x in close_to_gold or x in acc}

    n = len(ext)
    recall = len(pairs) / len(exp) if exp else 0.0
    on_topic = len(on_topic_set) / n if n else 0.0
    if s.matching == "one-to-one":
        precision = len(set(pairs.values()) | (ext & acc)) / n if n else 0.0
    else:
        precision = on_topic
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0

    universe = sorted(graph.universe)
    u = len(universe)
    chance_on_topic = len((close_to_gold | acc) & set(universe)) / u if u else 0.0
    if s.matching == "many-to-many":
        chance_recall = sum(_p_hit(u, len(nb[g] & set(universe)), n) for g in exp) / len(exp) if exp else 0.0
        chance_precision = chance_on_topic
    else:
        rnd = random.Random(s.seed)
        k = min(n, u)
        rec_s, prec_s = 0.0, 0.0
        for _ in range(s.chance_samples):
            sample = set(rnd.sample(universe, k))
            m = _match_one_to_one(exp, sample, nb, rel)
            rec_s += len(m) / len(exp) if exp else 0.0
            prec_s += len(set(m.values()) | (sample & acc)) / k if k else 0.0
        chance_recall = rec_s / s.chance_samples if s.chance_samples else 0.0
        chance_precision = prec_s / s.chance_samples if s.chance_samples else 0.0

    by_relation = {"exact": 0, **{r: 0 for r in RELATIONS if r in s.relations}}
    matches = {}
    for g, x in sorted(pairs.items()):
        r = "exact" if g == x else rel(g, x)
        by_relation[r] += 1
        matches[g] = {"relation": r, "via": x}
    return {
        "recall": recall,
        "precision": precision,
        "f1": f1,
        "on_topic": on_topic,
        "matched": len(pairs),
        "expected": len(exp),
        "extracted": n,
        "by_relation": by_relation,
        "matches": matches,
        "unmatched": sorted(set(exp) - set(pairs)),
        "chance": {"recall": chance_recall, "precision": chance_precision, "on_topic": chance_on_topic, "universe": u},
        "recall_chance_corrected": _cc(recall, chance_recall),
        "precision_chance_corrected": _cc(precision, chance_precision),
        "on_topic_chance_corrected": _cc(on_topic, chance_on_topic),
    }
