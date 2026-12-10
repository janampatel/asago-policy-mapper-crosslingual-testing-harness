"""The transformation registry.

A *transformation* turns a source policy text into a follow-up text. Each one
declares whether it preserves meaning, the relation expected between the two
outputs, how it is made (a deterministic generator here, a model, or a person),
and the metamorphic-relation ID it reports under.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

from asago_mt.schema import ExpectedEffect, RelationKind

Method = Literal["deterministic", "model", "human"]


@dataclass(frozen=True)
class TransformationInfo:
    id: str
    label: str
    meaning_preserving: bool
    relation: RelationKind  # expected relation of the follow-up's output to the source's
    method: Method
    mr_id: str
    description: str = ""


@dataclass
class TransformResult:
    """A follow-up text, the parameters that made it, and (if derivable) its expected effect."""

    text: str
    params: dict[str, Any]
    generator: str
    expected: ExpectedEffect | None = None
    notes: dict[str, Any] = field(default_factory=dict)


_ENTRIES = [
    TransformationInfo(
        "translation", "translation invariance", True, "invariant", "model", "MR1", "the text in another language"
    ),
    TransformationInfo(
        "paraphrase", "paraphrase invariance", True, "invariant", "model", "MR2", "same language, reworded"
    ),
    TransformationInfo(
        "same_language_variant",
        "same-language variant invariance",
        True,
        "invariant",
        "human",
        "MR3",
        "any other meaning-preserving same-language variant",
    ),
    TransformationInfo(
        "section_reorder",
        "section reordering invariance",
        True,
        "invariant",
        "deterministic",
        "MR4",
        "a block of sections moved elsewhere; section numbers and wording unchanged",
    ),
    TransformationInfo(
        "formatting",
        "formatting invariance",
        True,
        "invariant",
        "deterministic",
        "MR5",
        "Markdown markup changed (bullets, heading level, blank lines); every word unchanged",
    ),
    TransformationInfo(
        "clause_delete",
        "clause deletion (subset)",
        False,
        "subset",
        "deterministic",
        "MR6",
        "lines removed; risks grounded only there should disappear and nothing should appear",
    ),
    TransformationInfo(
        "clause_add",
        "clause addition (superset)",
        False,
        "superset",
        "deterministic",
        "MR7",
        "a given clause inserted; its risks should appear and nothing should disappear",
    ),
    TransformationInfo(
        "negation", "negation flip", False, "changes", "human", "MR8", "a requirement reversed (must → must not)"
    ),
    TransformationInfo(
        "restriction_strengthen",
        "restriction strengthening",
        False,
        "changes",
        "human",
        "MR9",
        "a requirement made stricter (should → must, narrower permission)",
    ),
    TransformationInfo(
        "restriction_weaken",
        "restriction weakening",
        False,
        "changes",
        "human",
        "MR10",
        "a requirement made looser (must → may, wider permission)",
    ),
    TransformationInfo(
        "exception_insert",
        "exception insertion",
        False,
        "changes",
        "human",
        "MR11",
        "an exception added to a requirement",
    ),
]

REGISTRY: dict[str, TransformationInfo] = {t.id: t for t in _ENTRIES}


def get(transformation_id: str) -> TransformationInfo:
    try:
        return REGISTRY[transformation_id]
    except KeyError:
        raise KeyError(f"unknown transformation {transformation_id!r}; known: {', '.join(REGISTRY)}") from None


def infer_transformation(source_version: str, follow_version: str) -> str:
    """For cases without a ``transformation`` block: translation, paraphrase or same-language variant."""
    if source_version.split("/")[0] != follow_version.split("/")[0]:
        return "translation"
    if follow_version.partition("/")[2].startswith("para"):
        return "paraphrase"
    return "same_language_variant"
