"""Semantic-equivalence reviews: is a follow-up version really what its relation claims?

A metamorphic relation is only meaningful if the follow-up text stands in the declared relation
to the source: a translation must mean the same, a deletion must change only the deleted lines.
A *review* records that per clause, next to the texts (``text/<policy>/review/<version>.yaml``):

.. code-block:: yaml

    version: de
    source_version: en
    reviewer: independent model review (Claude)
    reviewer_kind: model          # human | model | construction
    date: "2026-11-21"
    method: compared all 267 line pairs
    coverage: all                 # all: unlisted aligned clauses are equivalent; partial: they are unreviewed
    source_sha256: ...            # the texts reviewed; a review of other texts is stale
    follow_sha256: ...
    log: review-de.md
    notes: [...]
    entries:
      - {clause: L110, label: minor_difference, evidence: "...", resolution: null, reviewer: null}

Labels: ``equivalent``, ``minor_difference`` (meaning kept, wording differs), ``major_difference``
(meaning changed), ``uncertain``. A major difference or an uncertain clause with a
``resolution`` no longer counts as open.

:func:`validity` turns a review into a status for the version:

* ``invalid``: an open major difference (the relation's premise does not hold);
* ``uncertain``: an open uncertain clause;
* ``partial``: some aligned clauses are not labelled yet;
* ``validated``: every aligned clause is settled, by a person or by construction;
* ``model_reviewed``: every aligned clause is settled, but only by a model;
* ``unreviewed``: no review, or a review of other texts (stale).
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Sequence
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import Field

from asago_mt.clauses import AlignedPair, align, clauses
from asago_mt.schema import StrictModel, sha256_text

Label = Literal["equivalent", "minor_difference", "major_difference", "uncertain"]
ReviewerKind = Literal["human", "model", "construction"]
LABELS: tuple[str, ...] = ("equivalent", "minor_difference", "major_difference", "uncertain")


class ClauseReview(StrictModel):
    clause: str = Field(pattern=r"^L\d+$", description="Follow-up clause ID")
    label: Label | None = None  # None: not labelled yet (a template entry)
    evidence: str | None = None
    resolution: str | None = None
    reviewer: str | None = None
    source_text: str | None = None  # templates show both texts to the reviewer
    follow_text: str | None = None


class EquivalenceReview(StrictModel):
    version: str
    source_version: str
    reviewer: str
    reviewer_kind: ReviewerKind
    date: str | None = None
    method: str | None = None
    coverage: Literal["all", "partial"] = "partial"
    source_sha256: str
    follow_sha256: str
    log: str | None = None
    notes: list[str] = Field(default_factory=list)
    entries: list[ClauseReview] = Field(default_factory=list)


def review_path(text_path: Path) -> Path:
    """``text/<policy>/de.md`` → ``text/<policy>/review/de.yaml``."""
    return text_path.parent / "review" / (text_path.stem + ".yaml")


def load_review(path: Path) -> EquivalenceReview | None:
    if not path.is_file():
        return None
    return EquivalenceReview.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))


def save_review(review: EquivalenceReview, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = review.model_dump(mode="json", exclude_none=True)
    for e in data["entries"]:
        e.setdefault("label", None)  # keep the slot visible in templates
    header = f"# Semantic-equivalence review of {review.version} against {review.source_version}.\n"
    path.write_text(header + yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=100), "utf-8")
    return path


# ---- making reviews -----------------------------------------------------------------------------


def template(
    version: str, source_version: str, source: str, follow: str, pairs: Sequence[AlignedPair]
) -> EquivalenceReview:
    """A review to fill in: every aligned clause pair with both texts and no label yet."""
    return EquivalenceReview(
        version=version,
        source_version=source_version,
        reviewer="",
        reviewer_kind="human",
        coverage="partial",
        method="label each aligned clause pair; set coverage: all once every clause is labelled",
        source_sha256=sha256_text(source),
        follow_sha256=sha256_text(follow),
        entries=[
            ClauseReview(clause=p.follow.id, source_text=p.source.text, follow_text=p.follow.text)
            for p in pairs
            if p.status == "aligned" and p.source is not None and p.follow is not None
        ],
    )


_WORD = re.compile(r"\w+")


def construct(
    version: str, source_version: str, source: str, follow: str, pairs: Sequence[AlignedPair], generator: str
) -> EquivalenceReview:
    """A review by construction, for deterministic transformations.

    Every aligned clause pair with the same words is equivalent by construction; any other
    aligned pair is listed as uncertain (it should not happen). Added and deleted clauses are
    the transformation's intended change, which its expected effect describes.
    """
    entries = [
        ClauseReview(clause=p.follow.id, label="uncertain", evidence="aligned by the generator but the words differ")
        for p in pairs
        if p.status == "aligned"
        and p.source is not None
        and p.follow is not None
        and _WORD.findall(p.source.text) != _WORD.findall(p.follow.text)
    ]
    n_added = sum(1 for p in pairs if p.status == "added")
    n_deleted = sum(1 for p in pairs if p.status == "deleted")
    return EquivalenceReview(
        version=version,
        source_version=source_version,
        reviewer=generator,
        reviewer_kind="construction",
        coverage="all",
        method=(
            "generated: every aligned clause keeps its source clause's words"
            + (f"; {n_deleted} clauses deleted and {n_added} added on purpose" if n_added or n_deleted else "")
        ),
        source_sha256=sha256_text(source),
        follow_sha256=sha256_text(follow),
        entries=entries,
    )


_CONCERN_SECTION = re.compile(r"^## (Remaining concerns|Concerns not changed)", re.IGNORECASE)
_LINES_REF = re.compile(r"\bLines?\s+(\d+(?:\s*[-–]\s*\d+)?(?:\s*(?:,|/|and)\s*\d+(?:\s*[-–]\s*\d+)?)*)")


def _line_numbers(ref: str) -> list[int]:
    out: list[int] = []
    for part in re.split(r"\s*(?:,|/|and)\s*", ref):
        if m := re.fullmatch(r"(\d+)\s*[-–]\s*(\d+)", part.strip()):
            out += list(range(int(m.group(1)), int(m.group(2)) + 1))
        elif part.strip().isdigit():
            out.append(int(part.strip()))
    return out


def import_log(
    version: str, source_version: str, source: str, follow: str, log_path: Path, reviewer_kind: ReviewerKind = "model"
) -> EquivalenceReview:
    """Turn a free-text review log into a structured review.

    The logs record a whole-document comparison ("I compared all 267 line pairs") and list
    the concerns the reviewer left unchanged, judging them meaning-preserving. Each concern that
    names lines becomes a ``minor_difference`` entry per line, citing the log; the others are
    kept as notes. Coverage is ``all``: unlisted clauses were judged equivalent.
    """
    text = log_path.read_text(encoding="utf-8")
    lines = text.split("\n")
    reviewer = next((ln.split(":", 1)[1].strip() for ln in lines if ln.startswith("Reviewer:")), "unknown")
    date_m = re.search(r"Date:\s*(\d{4}-\d{2}-\d{2})", text)
    valid = {c.id for c in clauses(follow)}
    entries: dict[str, ClauseReview] = {}
    notes: list[str] = []
    in_concerns = False
    for ln in lines:
        if ln.startswith("## "):
            in_concerns = bool(_CONCERN_SECTION.match(ln))
            continue
        item = re.sub(r"^\s*(?:\d+\.|-)\s+", "", ln).strip() if in_concerns else ""
        if not item or not re.match(r"^\s*(?:\d+\.|-)\s+", ln):
            continue
        evidence = re.sub(r"\*\*", "", item)
        nums = [n for m in _LINES_REF.finditer(item) for n in _line_numbers(m.group(1))]
        ids = [f"L{n}" for n in nums if f"L{n}" in valid]
        if not ids:
            notes.append(evidence)
            continue
        for cid in ids:
            if cid in entries:
                entries[cid].evidence = f"{entries[cid].evidence} | {evidence}"
            else:
                entries[cid] = ClauseReview(clause=cid, label="minor_difference", evidence=evidence)
    return EquivalenceReview(
        version=version,
        source_version=source_version,
        reviewer=reviewer,
        reviewer_kind=reviewer_kind,
        date=date_m.group(1) if date_m else None,
        method=f"imported from {log_path.name}: the reviewer compared every line pair; concerns left unchanged "
        "(judged meaning-preserving) are minor differences, every other clause equivalent",
        coverage="all",
        source_sha256=sha256_text(source),
        follow_sha256=sha256_text(follow),
        log=log_path.name,
        notes=notes,
        entries=sorted(entries.values(), key=lambda e: int(e.clause[1:])),
    )


# ---- validity -----------------------------------------------------------------------------------


def validity(
    review: EquivalenceReview | None, source: str, follow: str, pairs: Sequence[AlignedPair] | None = None
) -> dict[str, Any]:
    """The semantic-validity status of a follow-up version (see the module docstring)."""
    if pairs is None:
        pairs = align(source, follow)
    aligned = [p for p in pairs if p.status == "aligned"]
    base: dict[str, Any] = {
        "aligned": len(aligned),
        "added": sum(1 for p in pairs if p.status == "added"),
        "deleted": sum(1 for p in pairs if p.status == "deleted"),
    }
    if review is None:
        return {**base, "status": "unreviewed", "stale": False, "reviewer": None, "reviewer_kind": None}
    stale = review.source_sha256 != sha256_text(source) or review.follow_sha256 != sha256_text(follow)
    who = {"reviewer": review.reviewer, "reviewer_kind": review.reviewer_kind, "coverage": review.coverage}
    if stale:
        return {**base, **who, "status": "unreviewed", "stale": True}
    by_clause = {e.clause: e for e in review.entries}
    unknown = sorted(set(by_clause) - {p.follow.id for p in pairs if p.follow is not None}, key=lambda c: int(c[1:]))
    counts: Counter[str] = Counter()
    open_issues = []
    for p in aligned:
        assert p.follow is not None
        e = by_clause.get(p.follow.id)
        label = e.label if e is not None and e.label else ("equivalent" if review.coverage == "all" else "unlabelled")
        counts[label] += 1
        if e is not None and label in ("major_difference", "uncertain") and not e.resolution:
            open_issues.append({"clause": e.clause, "label": label, "evidence": e.evidence})
    if any(i["label"] == "major_difference" for i in open_issues):
        status = "invalid"
    elif open_issues:
        status = "uncertain"
    elif counts.get("unlabelled"):
        status = "partial"
    elif review.reviewer_kind in ("human", "construction"):
        status = "validated"
    else:
        status = "model_reviewed"
    return {
        **base,
        **who,
        "status": status,
        "stale": False,
        "counts": {k: counts.get(k, 0) for k in (*LABELS, "unlabelled") if counts.get(k)},
        "open": open_issues,
        "unknown_clauses": unknown,
    }


PROVISIONAL_REASON = {
    "model_reviewed": "equivalence reviewed by a model only",
    "unreviewed": "equivalence not reviewed",
    "partial": "equivalence review incomplete",
    "uncertain": "uncertain clauses in the equivalence review",
}
