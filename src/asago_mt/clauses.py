"""Clauses of a policy text and their alignment between a source and a follow-up version.

A *clause* is a non-blank line of the Markdown policy text: a heading, a list item, a paragraph
or a table row. Its ID is its 1-based line number (``L57``), and it records the section heading
it falls under. Policy texts in this benchmark are written so that this is meaningful:
translations and paraphrases are line-for-line (``benchmark verify`` enforces it), and the
deterministic transformations record which source line every follow-up line came from.

:func:`align` pairs the clauses of two versions: ``aligned`` (a source clause and its
counterpart), ``deleted`` (a source clause with none) and ``added`` (a follow-up clause with
none).
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal

_HEADING = re.compile(r"^#+\s+(.*\S)\s*$")
_BULLET = re.compile(r"^\s*([-*+]|\d+\.)\s")

Kind = Literal["heading", "bullet", "table", "paragraph"]


@dataclass(frozen=True)
class Clause:
    id: str
    line: int  # 1-based
    text: str
    kind: Kind
    section: str | None


def _lines(text: str) -> list[str]:
    return text.split("\n")[:-1] if text.endswith("\n") else text.split("\n")


def _kind(line: str) -> Kind:
    if _HEADING.match(line):
        return "heading"
    if line.lstrip().startswith("|"):
        return "table"
    if _BULLET.match(line):
        return "bullet"
    return "paragraph"


def clauses(text: str) -> list[Clause]:
    """Every non-blank line as a clause, with the heading it falls under."""
    out: list[Clause] = []
    section: str | None = None
    for n, line in enumerate(_lines(text), start=1):
        if not line.strip():
            continue
        if m := _HEADING.match(line):
            section = m.group(1)
        out.append(Clause(f"L{n}", n, line, _kind(line), section))
    return out


@dataclass(frozen=True)
class AlignedPair:
    status: Literal["aligned", "deleted", "added"]
    source: Clause | None
    follow: Clause | None

    @property
    def id(self) -> str:
        """The follow-up clause's ID, or the source's for a deleted clause."""
        return self.follow.id if self.follow is not None else f"deleted:{self.source.id}"  # type: ignore[union-attr]


class AlignmentError(ValueError):
    pass


def align(source: str, follow: str, line_map: Sequence[int | None] | None = None) -> list[AlignedPair]:
    """Pair the clauses of two versions.

    ``line_map[i]`` is the 0-based source line of follow-up line ``i`` (None: added). Without
    one, the versions must be line-for-line, as translations and paraphrases are here.
    """
    src_lines, fol_lines = _lines(source), _lines(follow)
    if line_map is None:
        if len(src_lines) != len(fol_lines):
            raise AlignmentError(
                f"versions are not line-aligned ({len(src_lines)} vs {len(fol_lines)} lines) and no line map was given"
            )
        line_map = list(range(len(fol_lines)))
    if len(line_map) != len(fol_lines):
        raise AlignmentError(f"line map has {len(line_map)} entries for {len(fol_lines)} lines")
    src = {c.line: c for c in clauses(source)}
    fol = {c.line: c for c in clauses(follow)}
    pairs: list[AlignedPair] = []
    used: set[int] = set()
    for i, j in enumerate(line_map):
        fc = fol.get(i + 1)
        sc = src.get(j + 1) if j is not None else None
        if j is not None:
            used.add(j + 1)
        if fc is None and sc is None:
            continue
        if fc is not None and sc is not None:
            pairs.append(AlignedPair("aligned", sc, fc))
        elif fc is not None:
            pairs.append(AlignedPair("added", None, fc))
        else:  # a blank follow-up line where the source has text: the clause was dropped
            pairs.append(AlignedPair("deleted", sc, None))
    for line, sc in sorted(src.items()):
        if line not in used:
            pairs.append(AlignedPair("deleted", sc, None))
    return pairs
