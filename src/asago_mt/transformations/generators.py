"""Deterministic text transformations on Markdown policy texts.

Every generator is a pure function of the source text and its parameters, so a
follow-up text can be regenerated and checked from its recorded provenance. Each also
returns ``notes["line_map"]``: for every line of the follow-up text, the index of the
source line it came from, or None for a line it added (for clause alignment).
Sections are addressed by heading text (``"5.5 Information Security"`` matches
the line ``## 5.5 Information Security``); a heading must match exactly one line.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

from asago_mt.gold_eval import GroundTruth, locate_evidence
from asago_mt.schema import ExpectedEffect
from asago_mt.transformations.base import TransformResult

GENERATOR_VERSION = "1"
_HEADING = re.compile(r"^(#+)\s+(.*\S)\s*$")
_BULLET = re.compile(r"^(\s*)([-*+])(\s+)")
_WORD = re.compile(r"\w+")


class TransformError(ValueError):
    pass


def _split(text: str) -> tuple[list[str], bool]:
    return text.split("\n")[:-1] if text.endswith("\n") else text.split("\n"), text.endswith("\n")


def _join(lines: Sequence[str], trailing_newline: bool) -> str:
    return "\n".join(lines) + ("\n" if trailing_newline else "")


def _finish(lines: list[str], line_map: Sequence[int | None], trailing_newline: bool) -> tuple[str, list[int | None]]:
    """Join the output lines. Without a trailing newline, a trailing blank line would read as one
    (``"a\n"``), so trailing blank lines are dropped, and their map entries with them."""
    lines, out_map = list(lines), list(line_map)
    if not trailing_newline:
        while lines and not lines[-1].strip():
            lines.pop()
            out_map.pop()
    return _join(lines, trailing_newline), out_map


def heading_index(lines: Sequence[str], heading: str) -> int:
    """Index of the one heading line whose text is ``heading``."""
    hits = [i for i, line in enumerate(lines) if (m := _HEADING.match(line)) and m.group(2) == heading.strip()]
    if len(hits) != 1:
        raise TransformError(f"heading {heading!r} matches {len(hits)} lines, needs exactly one")
    return hits[0]


def block_range(lines: Sequence[str], start: str, end: str | None = None) -> tuple[int, int]:
    """Line range [i, j) from heading ``start`` up to heading ``end`` (exclusive) or the next heading."""
    i = heading_index(lines, start)
    if end is not None:
        j = heading_index(lines, end)
        if j <= i:
            raise TransformError(f"heading {end!r} does not come after {start!r}")
    else:
        j = next((k for k in range(i + 1, len(lines)) if _HEADING.match(lines[k])), len(lines))
    return i, j


def words(text: str) -> list[str]:
    """The word sequence, ignoring markup: two texts with equal words differ only in formatting."""
    return _WORD.findall(text)


def section_reorder(text: str, *, start: str, before: str, end: str | None = None) -> TransformResult:
    """Move the block of sections [``start``, ``end``) to just before heading ``before``."""
    lines, nl = _split(text)
    i, j = block_range(lines, start, end)
    k = heading_index(lines, before)
    if i <= k < j:
        raise TransformError(f"heading {before!r} lies inside the moved block")
    block = lines[i:j]
    rest = lines[:i] + lines[j:]
    idx = list(range(len(lines)))
    rest_idx = idx[:i] + idx[j:]
    k = heading_index(rest, before)
    out = rest[:k] + block + rest[k:]
    new, line_map = _finish(out, list(rest_idx[:k] + idx[i:j] + rest_idx[k:]), nl)
    if sorted(words(new)) != sorted(words(text)):  # pragma: no cover - guards the implementation
        raise TransformError("reordering changed the words")
    return TransformResult(
        new,
        {"start": start, "end": end, "before": before},
        f"asago_mt.transformations.section_reorder v{GENERATOR_VERSION}",
        notes={"moved_lines": j - i, "line_map": line_map},
    )


def formatting(
    text: str, *, bullet: str | None = "*", heading_level: int | None = None, blank_lines: int | None = None
) -> TransformResult:
    """Change Markdown markup only: bullet marker, heading level, blank lines between blocks."""
    if bullet is not None and bullet not in "-*+":
        raise TransformError("bullet must be one of - * +")
    if heading_level is not None and not 1 <= heading_level <= 6:
        raise TransformError("heading_level must be between 1 and 6")
    lines, nl = _split(text)
    out: list[str] = []
    line_map: list[int | None] = list(range(len(lines)))
    for line in lines:
        if heading_level is not None and (m := _HEADING.match(line)):
            line = "#" * heading_level + " " + m.group(2)
        elif bullet is not None:
            line = _BULLET.sub(lambda m: f"{m.group(1)}{bullet}{m.group(3)}", line, count=1)
        out.append(line)
    if blank_lines is not None:
        squeezed: list[str] = []
        smap: list[int | None] = []
        for n, line in enumerate(out):
            if line.strip():
                if squeezed and not squeezed[-1].strip():
                    while squeezed and not squeezed[-1].strip():
                        squeezed.pop()
                        smap.pop()
                    squeezed += [""] * blank_lines
                    smap += [None] * blank_lines
                squeezed.append(line)
                smap.append(n)
            elif squeezed:
                squeezed.append("")
                smap.append(n)
        while squeezed and not squeezed[-1].strip():
            squeezed.pop()
            smap.pop()
        out, line_map = squeezed, smap
    new, line_map = _finish(out, line_map, nl)
    if words(new) != words(text):
        raise TransformError("formatting changed the words")
    return TransformResult(
        new,
        {"bullet": bullet, "heading_level": heading_level, "blank_lines": blank_lines},
        f"asago_mt.transformations.formatting v{GENERATOR_VERSION}",
        notes={"line_map": line_map},
    )


def clause_delete(text: str, *, start: str, end: str | None = None) -> TransformResult:
    """Delete the block of sections [``start``, ``end``)."""
    lines, nl = _split(text)
    i, j = block_range(lines, start, end)
    new, line_map = _finish(lines[:i] + lines[j:], list(range(i)) + list(range(j, len(lines))), nl)
    return TransformResult(
        new,
        {"start": start, "end": end},
        f"asago_mt.transformations.clause_delete v{GENERATOR_VERSION}",
        notes={"deleted_lines": [i, j], "line_map": line_map},
    )


def clause_add(text: str, *, clause: str, before: str) -> TransformResult:
    """Insert ``clause`` (one or more Markdown lines) just before heading ``before``."""
    lines, nl = _split(text)
    k = heading_index(lines, before)
    add = clause.strip("\n").split("\n") + [""]
    new, line_map = _finish(
        lines[:k] + add + lines[k:], list(range(k)) + [None] * len(add) + list(range(k, len(lines))), nl
    )
    return TransformResult(
        new,
        {"before": before, "clause": clause.strip("\n")},
        f"asago_mt.transformations.clause_add v{GENERATOR_VERSION}",
        notes={"inserted_lines": [k, k + len(add)], "line_map": line_map},
    )


def expected_absent_from_ground_truth(
    ground_truth: Path, source_text: str, deleted: tuple[int, int]
) -> tuple[ExpectedEffect, dict[str, list[str]]]:
    """Risks whose every evidence quote lies in the deleted lines: they should disappear.

    Risks with any quote outside the deleted lines, or a quote that cannot be located in the
    source text, are not expected to change (conservative). Returns the effect and a breakdown.
    """
    gt = GroundTruth.load(ground_truth)
    lines, _ = _split(source_text)
    lo, hi = deleted
    absent, kept, unlocated = [], [], []
    for rid, r in sorted(gt.risks.items()):
        where = [locate_evidence(e.get("text", ""), lines) for e in r["evidence"]]
        if not where or any(w is None for w in where):
            unlocated.append(rid)
        elif all(lo <= w < hi for w in where if w is not None):
            absent.append(rid)
        else:
            kept.append(rid)
    effect = ExpectedEffect(
        absent=absent,
        basis=f"ground truth {ground_truth.name}: risks whose every evidence quote lies in the deleted lines",
        reviewed=True,
    )
    return effect, {"absent": absent, "kept": kept, "unlocated": unlocated}


GENERATORS: dict[str, Callable[..., TransformResult]] = {
    "section_reorder": section_reorder,
    "formatting": formatting,
    "clause_delete": clause_delete,
    "clause_add": clause_add,
}


def apply(transformation: str, source: str, params: dict[str, Any]) -> TransformResult:
    """Run the deterministic generator ``transformation`` with recorded ``params``."""
    fn = GENERATORS.get(transformation)
    if fn is None:
        raise TransformError(f"{transformation} has no deterministic generator")
    return fn(source, **params)
