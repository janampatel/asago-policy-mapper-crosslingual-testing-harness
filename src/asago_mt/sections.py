"""Policy sections: section-level test cases, risk attribution, and section-swap counterfactuals.

A *section unit* is a Markdown heading and the lines up to the next heading. Because the
versions of a policy are line-aligned, a unit covers the same lines in every version, so it is
identified once, from the source version's heading (``5-5-information-security``).

Three uses:

* **Section-level testing** (:func:`build_section_cases`): every unit of every version becomes a
  small document of its own, with its own case; the units of one section form an invariant
  family, so the usual properties test each section in isolation.
* **Attribution** (:func:`attribute`): the mapper records which chunk accepted which risk and the
  section heading each chunk came from, so every output risk can be traced to the units it was
  found in. This is an observation about where the mapper found a risk, not a cause.
* **Section-swap counterfactuals** (:func:`swap`): replace one unit of a follow-up version by the
  source version's unit and run the mapper again. If a risk the follow-up lost comes back, that
  unit's translation causes the loss (interventional evidence, given everything else fixed).
"""

from __future__ import annotations

import re
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from asago_mt.adapters.policy_mapper import RunTrace, parent_id
from asago_mt.review import ClauseReview, EquivalenceReview, load_review, review_path, save_review
from asago_mt.schema import sha256_text

_HEADING = re.compile(r"^#+\s+(.*\S)\s*$")
_WORD = re.compile(r"\w+")


def _lines(text: str) -> list[str]:
    return text.split("\n")[:-1] if text.endswith("\n") else text.split("\n")


def slug(heading: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", heading.lower()).strip("-")
    return s[:60].rstrip("-") or "untitled"


@dataclass(frozen=True)
class Unit:
    id: str
    heading: str  # in the version the units were read from
    start: int  # 0-based line of the heading
    end: int  # exclusive

    def words(self, text: str) -> int:
        return sum(len(_WORD.findall(ln)) for ln in _lines(text)[self.start + 1 : self.end])


def units(text: str, ids_from: str | None = None) -> list[Unit]:
    """Heading blocks of ``text``; IDs come from the headings of ``ids_from`` (default: ``text``),
    which must have its headings on the same lines."""
    lines = _lines(text)
    ref = _lines(ids_from) if ids_from is not None else lines
    heads = [i for i, ln in enumerate(lines) if _HEADING.match(ln)]
    out: list[Unit] = []
    seen: dict[str, int] = {}
    for n, i in enumerate(heads):
        m = _HEADING.match(ref[i]) if i < len(ref) else None
        if m is None:
            raise ValueError(f"line {i + 1} is a heading in one version but not the other")
        base = slug(m.group(1))
        seen[base] = seen.get(base, 0) + 1
        uid = base if seen[base] == 1 else f"{base}-{seen[base]}"
        end = heads[n + 1] if n + 1 < len(heads) else len(lines)
        out.append(Unit(uid, _HEADING.match(lines[i]).group(1), i, end))  # type: ignore[union-attr]
    return out


def unit_text(text: str, unit: Unit) -> str:
    body = _lines(text)[unit.start : unit.end]
    while body and not body[-1].strip():
        body.pop()
    return "\n".join(body) + "\n"


# ---- section-level cases ------------------------------------------------------------------------


def _section_review(full_review: EquivalenceReview | None, unit: Unit, src: str, fol: str, key: str, source_key: str):
    """The full version's review restricted to one unit (clause IDs renumbered to the unit text)."""
    if full_review is None:
        return None
    lo, hi = unit.start + 1, unit.end  # 1-based clause lines inside the unit
    entries = [
        ClauseReview(**{**e.model_dump(), "clause": f"L{int(e.clause[1:]) - unit.start}"})
        for e in full_review.entries
        if lo <= int(e.clause[1:]) <= hi
    ]
    return EquivalenceReview(
        version=key,
        source_version=source_key,
        reviewer=full_review.reviewer,
        reviewer_kind=full_review.reviewer_kind,
        date=full_review.date,
        method=f"restricted from the full review of {full_review.version} to lines {lo}-{hi}",
        coverage=full_review.coverage,
        source_sha256=sha256_text(src),
        follow_sha256=sha256_text(fol),
        log=full_review.log,
        entries=entries,
    )


def build_section_cases(
    root: Path,
    name: str,
    versions: Iterable[str],
    cases_dir: Path,
    *,
    source: str = "en",
    min_words: int = 8,
    domain: str | None = None,
) -> list[dict[str, Any]]:
    """Write one case per (section unit, version) and return what was written.

    Texts go to ``text/<name>/sections/<unit>/<version file>``, cases to ``cases_dir`` (one
    invariant family per unit, intent ``<name>#<unit>``). Units whose body has fewer than
    ``min_words`` words in the source are skipped. Each section text gets the full version's
    equivalence review restricted to its lines.
    """
    from asago_mt.benchmark import version_case_id, version_file

    text_dir = root / "text" / name
    src_text = (text_dir / version_file(source)).read_text(encoding="utf-8")
    texts = {v: (text_dir / version_file(v)).read_text(encoding="utf-8") for v in versions}
    for v, t in texts.items():
        if len(_lines(t)) != len(_lines(src_text)):
            raise ValueError(f"{v} is not line-aligned with {source}: cannot cut it into the same sections")
    keep = [u for u in units(src_text) if u.words(src_text) >= min_words]
    cases_dir.mkdir(parents=True, exist_ok=True)
    written: list[dict[str, Any]] = []
    for u in keep:
        out_dir = text_dir / "sections" / u.id
        out_dir.mkdir(parents=True, exist_ok=True)
        ids = {v: f"{version_case_id(name, v)}--{u.id}" for v in texts}
        for v, t in texts.items():
            lang, _, variant = v.partition("/")
            body = unit_text(t, u)
            path = out_dir / version_file(v)
            path.write_text(body, encoding="utf-8")
            if v != source:
                full = load_review(review_path(text_dir / version_file(v)))
                sec = _section_review(full, u, unit_text(src_text, u), body, v, source)
                if sec is not None:
                    save_review(sec, review_path(path))
            case = {
                "case": ids[v],
                "intent": f"{name}#{u.id}",
                "context": {
                    "language": lang,
                    "extra": {"document": name, "section": u.id, **({"domain": domain} if domain else {})},
                },
                **({"variant": variant} if variant else {}),
                "text": Path(_rel(path, cases_dir)).as_posix(),
                "text_sha256": sha256_text(body),
                "siblings": {ids[o]: {"kind": "invariant"} for o in texts if o != v},
                "provenance": {
                    "method": "section extract",
                    "source": version_file(v),
                    "lines": f"{u.start + 1}-{u.end}",
                    "heading": u.heading,
                },
            }
            header = f"# {name} section {u.id} ({v})\n"
            (cases_dir / f"{ids[v]}.yaml").write_text(
                header + yaml.safe_dump(case, sort_keys=False, allow_unicode=True), "utf-8"
            )
            written.append(case)
    return written


def _rel(target: Path, start: Path) -> str:
    import os

    return os.path.relpath(target, start)


# ---- attribution --------------------------------------------------------------------------------


def attribute(run: RunTrace, text: str, ids_from: str) -> dict[str, set[str]]:
    """Final risk ID → the section units whose chunks accepted it (empty if none can be told)."""
    us = units(text, ids_from)
    by_heading: dict[str, list[str]] = defaultdict(list)
    for u in us:
        by_heading[u.heading].append(u.id)
    chunk_units = {i: by_heading.get(h, []) for i, h in run.chunk_sections.items()}
    out: dict[str, set[str]] = {}
    for rid in run.final:
        found: set[str] = set()
        for i, acc in run.chunk_accepted.items():
            if rid in acc or parent_id(rid) in acc:
                found.update(chunk_units.get(i, []))
        out[rid] = found
    return out


# ---- section-swap counterfactuals ---------------------------------------------------------------


def swap(target: str, donor: str, unit_ids: Iterable[str]) -> str:
    """``target`` with the lines of the given units replaced by ``donor``'s (line-aligned versions)."""
    tl, dl = _lines(target), _lines(donor)
    if len(tl) != len(dl):
        raise ValueError("versions are not line-aligned")
    wanted = set(unit_ids)
    us = {u.id: u for u in units(target, donor)}
    missing = wanted - set(us)
    if missing:
        raise ValueError(f"unknown section units: {sorted(missing)}")
    out = list(tl)
    for uid in wanted:
        u = us[uid]
        out[u.start : u.end] = dl[u.start : u.end]
    return "\n".join(out) + ("\n" if target.endswith("\n") else "")
