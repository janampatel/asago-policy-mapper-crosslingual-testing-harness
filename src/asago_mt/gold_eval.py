"""Evaluation against the upstream ground truth (``evals/ground_truth/<policy>.yaml``).

Per run, this scores exactly like upstream's ``asago-policy-mapper eval``
(``evals/eval.py`` at ca4309a; a test compares the two on the same inputs):

* risk IDs are sanitised (anything after a space is dropped) and matched exactly;
* precision = matched / (matched + spurious), recall = matched / (matched + missing),
  F1 their harmonic mean (0.0 when undefined, as upstream);
* a run *passes* when recall >= 0.80 and precision >= 0.60 (upstream defaults);
* a per-taxonomy breakdown (taxonomy from the trace, else from the ID prefix);
* a category-level score: risks are mapped to NIST AI RMF, OWASP LLM, OWASP ASI and
  AILuminate categories through the same SSSOM file (strong predicates only).

One extension: risks a case lists as ``acceptable`` count as correct for precision (they are
neither matched nor spurious for recall). Upstream ground truth has none, so its numbers are
unchanged.

On top of that, :func:`ground_truth_by_language` does what a single-language eval cannot:
it compares, per ground-truth risk, how often each language version finds it.
"""

from __future__ import annotations

import re
from collections import defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from difflib import SequenceMatcher
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

SSSOM_PATH = Path(__file__).parent / "data" / "risk_to_category.sssom.tsv"
MIN_RECALL = 0.80  # upstream evaluate_extraction defaults
MIN_PRECISION = 0.60

_TAXONOMY_PREFIXES = [  # upstream eval._TAXONOMY_PREFIXES, same order
    ("ai-risk-taxonomy-", "ai-risk-taxonomy"),
    ("atlas-", "ibm-risk-atlas"),
    ("credo-", "credo-ucf"),
    ("mit-ai-risk-", "mit-ai-risk-repository"),
    ("mit-ai-causal-", "mit-ai-risk-repository-causal"),
    ("nist-", "nist-ai-rmf"),
    ("ail-", "ailuminate-v1.0"),
    ("granite-", "ibm-granite-guardian"),
    ("llm", "owasp-llm-2.0"),
    ("asi0", "owasp-asi"),
    ("shieldgemma-", "shieldgemma-taxonomy"),
]
_CATEGORY_TAXONOMIES = {"nist-ai-rmf", "owasp-llm-2.0", "ailuminate-v1.0", "owasp-asi"}
_STRONG_PREDICATES = {"skos:exactMatch", "skos:closeMatch", "skos:broadMatch"}


def sanitise(risk_id: str) -> str:
    """Upstream's ``_sanitise_risk_id``: strip a name appended after a space in malformed IDs."""
    return risk_id.split(" ")[0].strip()


def infer_taxonomy(risk_id: str) -> str:
    for prefix, taxonomy in _TAXONOMY_PREFIXES:
        if risk_id.startswith(prefix):
            return taxonomy
    return "unknown"


@lru_cache(maxsize=4)
def load_risk_to_category(path: Path = SSSOM_PATH) -> dict[str, dict[str, frozenset[str]]]:
    """``{risk_id: {category_taxonomy: {category_ids}}}`` from the SSSOM mapping (strong predicates)."""
    out: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    if not path.exists():
        return {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or line.startswith("subject_id") or not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) < 5:
            continue
        subj, _src, pred, obj, obj_src = parts[:5]
        if pred in _STRONG_PREDICATES and obj_src.strip() in _CATEGORY_TAXONOMIES:
            out[subj][obj_src.strip()].add(obj)
    return {r: {t: frozenset(c) for t, c in cats.items()} for r, cats in out.items()}


def _prf(matched: int, expected: int, extracted: int) -> tuple[float | None, float | None, float | None]:
    """Upstream ``compute_prf`` (None when undefined); used for the breakdowns."""
    precision = matched / extracted if extracted > 0 else None
    recall = matched / expected if expected > 0 else None
    f1 = 2 * matched / (expected + extracted) if expected + extracted > 0 else None
    return precision, recall, f1


def _r(x: float | None) -> float | None:
    return None if x is None else round(x, 3)


@dataclass
class GroundTruth:
    """An upstream ground-truth file: risk IDs, names and the evidence quotes behind them."""

    path: Path | None
    risks: dict[str, dict[str, Any]] = field(default_factory=dict)  # id -> {name, evidence: [{text, section, page}]}

    @property
    def ids(self) -> frozenset[str]:
        return frozenset(self.risks)

    @classmethod
    def load(cls, path: Path) -> GroundTruth:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        risks: dict[str, dict[str, Any]] = {}
        if "risks" in data:
            for r in data["risks"]:
                risks[sanitise(str(r["id"]))] = {"name": r.get("name", ""), "evidence": r.get("evidence") or []}
        else:
            for rid in data.get("risk_ids") or []:
                risks[sanitise(str(rid))] = {"name": "", "evidence": []}
        return cls(path=path, risks=risks)

    @classmethod
    def from_ids(cls, ids: Iterable[str]) -> GroundTruth:
        return cls(path=None, risks={sanitise(i): {"name": "", "evidence": []} for i in ids})


def evaluate_run(
    expected: Iterable[str],
    extracted: Iterable[str],
    *,
    acceptable: Iterable[str] = (),
    taxonomy_of: dict[str, str] | None = None,
    risk_to_category: dict[str, dict[str, frozenset[str]]] | None = None,
    min_recall: float = MIN_RECALL,
    min_precision: float = MIN_PRECISION,
) -> dict[str, Any]:
    """Score one run like upstream ``evaluate_extraction`` (same keys and rounding)."""
    exp = {sanitise(x) for x in expected}
    ext = {sanitise(x) for x in extracted}
    ok = {sanitise(x) for x in acceptable}
    matched = exp & ext
    missing = sorted(exp - ext)
    spurious = sorted(ext - exp - ok)
    allowed = len(matched) + len((ext & ok) - exp)  # acceptable extras count as correct for precision
    precision = allowed / (allowed + len(spurious)) if allowed or spurious else 0.0
    recall = len(matched) / (len(matched) + len(missing)) if matched or missing else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0

    tax_map = taxonomy_of or {}
    by_tax: dict[str, dict[str, set[str]]] = defaultdict(lambda: {"expected": set(), "extracted": set()})
    for rid in exp | ext:
        t = tax_map.get(rid) or infer_taxonomy(rid)
        if rid in exp:
            by_tax[t]["expected"].add(rid)
        if rid in ext:
            by_tax[t]["extracted"].add(rid)
    per_taxonomy = {}
    for t in sorted(by_tax):
        e, x = by_tax[t]["expected"], by_tax[t]["extracted"]
        m = e & x
        p, r, f = _prf(len(m), len(e), len(x))
        per_taxonomy[t] = {
            "expected": len(e),
            "extracted": len(x),
            "matched": len(m),
            "precision": _r(p),
            "recall": _r(r),
            "f1": _r(f),
        }

    r2c = load_risk_to_category() if risk_to_category is None else risk_to_category
    category: dict[str, dict[str, Any]] = {}
    if r2c:
        exp_c: dict[str, set[str]] = defaultdict(set)
        ext_c: dict[str, set[str]] = defaultdict(set)
        for rid in exp:
            for t, cats in r2c.get(rid, {}).items():
                exp_c[t] |= cats
        for rid in ext:
            for t, cats in r2c.get(rid, {}).items():
                ext_c[t] |= cats
        for t in sorted(set(exp_c) | set(ext_c)):
            e, x = exp_c.get(t, set()), ext_c.get(t, set())
            p, r, f = _prf(len(e & x), len(e), len(x))
            category[t] = {
                "expected": sorted(e),
                "matched": sorted(e & x),
                "missing": sorted(e - x),
                "spurious": sorted(x - e),
                "precision": _r(p),
                "recall": _r(r),
                "f1": _r(f),
            }
    return {
        "total_expected": len(exp),
        "total_extracted": len(ext),
        "matched": len(matched),
        "matched_ids": sorted(matched),
        "missing": missing,
        "spurious": spurious,
        "precision": round(precision, 3),
        "recall": round(recall, 3),
        "f1": round(f1, 3),
        "pass": recall >= min_recall and precision >= min_precision,
        "per_taxonomy": per_taxonomy,
        "category_eval": category,
    }


# ---- evidence: where a ground-truth quote sits in each language version -------------

_WS = re.compile(r"\s+")


def _norm(text: str) -> str:
    text = text.replace("&amp;", "&").replace("’", "'").replace("“", '"').replace("”", '"')
    text = re.sub(r"^\s*(?:#+|-\s+o|-|\*)\s+", "", text)  # Markdown heading / list markers
    return _WS.sub(" ", text).strip().lower()


def locate_evidence(quote: str, lines: Sequence[str], min_ratio: float = 0.75) -> int | None:
    """Index of the source line that holds an evidence quote, or None.

    Ground-truth quotes were taken from the PDF, so line breaks and bullets differ from the
    Markdown; matching is on normalised text: containment first, then the closest line.
    """
    # Abridged quotes ("AI can be used to ... deepfakes"): match on the longest fragment.
    q = max((_norm(part) for part in re.split(r"\.\.\.|…", quote)), key=len, default="")
    if len(q) < 12:
        return None
    norm_lines = [_norm(x) for x in lines]
    probe = q[:80]
    for i, line in enumerate(norm_lines):
        if probe in line or (len(line) >= 40 and line in q):
            return i
    best, best_i = 0.0, None
    for i, line in enumerate(norm_lines):
        if len(line) < 20:
            continue
        ratio = SequenceMatcher(None, probe, line[: len(probe) + 40]).ratio()
        if ratio > best:
            best, best_i = ratio, i
    return best_i if best >= min_ratio else None


# ---- the cross-lingual view ------------------------------------------------------


def classify_gold_risk(found: dict[str, float], reference: str, threshold: float = 0.5) -> str:
    """found: language -> share of that language's runs that found the risk."""
    hits = {lang: share >= threshold for lang, share in found.items()}
    if all(hits.values()):
        return "found in every language"
    if not any(hits.values()):
        return "missed in every language"
    if hits.get(reference):
        return "lost in translation"  # the reference finds it, at least one other language does not
    return "found only outside the reference"
