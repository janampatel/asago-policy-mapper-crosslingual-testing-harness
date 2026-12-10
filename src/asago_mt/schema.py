"""Benchmark schema: intents, cases, gold labels and metamorphic sibling relations.

A *case* is one policy intent, expressed as one text, in one context. Cases that
differ in exactly one context dimension or one transformation are *siblings*,
linked by the expected relation between their outputs:

* ``invariant``: M(A) ≈ M(B) (declared the same way on both sides);
* ``superset``: ``A.siblings[B].kind == "superset"`` means M(A) ⊇ M(B), and B must
  declare ``subset`` back;
* ``subset``: the mirror image;
* ``changes``: an expected change confined to a declared scope (both sides say
  ``changes``; exactly one side, the follow-up, declares ``expected``).

A case made from another by a transformation records it in ``transformation``
(id, source case, parameters); its relation to the source may carry the
``expected`` effect: risks or catalogue groups that should appear or disappear.
"""

from __future__ import annotations

import hashlib
from collections.abc import Iterable
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

RelationKind = Literal["invariant", "changes", "superset", "subset"]

REVERSE: dict[str, str] = {"invariant": "invariant", "changes": "changes", "superset": "subset", "subset": "superset"}
"""The relation the other side must declare back."""


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Context(StrictModel):
    """Context vector c. Unknown future dimensions go in ``extra``."""

    language: str
    region: str | None = None
    regulation: str | None = None
    use_case: str | None = None
    extra: dict[str, str] = Field(default_factory=dict)


class Gold(StrictModel):
    """Expert labels for the audited subset.

    ``required`` risks must be present; ``acceptable`` risks may be present
    without counting as false positives. ``placeholder`` marks labels that are
    not yet expert-audited so reports never present them as ground truth.
    """

    required: list[str] = Field(default_factory=list)
    acceptable: list[str] = Field(default_factory=list)
    placeholder: bool = False
    note: str | None = None
    source: str | None = Field(
        default=None, description="Upstream ground-truth YAML (relative to the case file), for evidence quotes"
    )


class ExpectedEffect(StrictModel):
    """What a meaning-changing transformation should do to the follow-up's risks, relative to the source.

    ``present`` / ``absent``: risk IDs that should appear / disappear. ``groups_present`` /
    ``groups_absent``: catalogue risk groups of which some risk should appear / none should remain.
    ``basis`` says where the expectation comes from; ``reviewed`` whether a person checked it.
    ``match``: ``exact`` (default) counts only the named risk; ``taxonomic`` / ``semantic`` also
    count risks the catalogue puts close to it (see :mod:`asago_mt.properties.agreement`).
    """

    present: list[str] = Field(default_factory=list)
    absent: list[str] = Field(default_factory=list)
    groups_present: list[str] = Field(default_factory=list)
    groups_absent: list[str] = Field(default_factory=list)
    basis: str | None = None
    reviewed: bool = False
    match: Literal["exact", "taxonomic", "semantic"] = "exact"
    note: str | None = None

    @property
    def empty(self) -> bool:
        return not (self.present or self.absent or self.groups_present or self.groups_absent)


class Relation(StrictModel):
    kind: RelationKind
    note: str | None = None
    expected: ExpectedEffect | None = None


class TransformationRef(StrictModel):
    """How a case's text was derived from another case's (see :mod:`asago_mt.transformations`)."""

    id: str
    source: str = Field(description="Case ID of the source text")
    params: dict[str, Any] = Field(default_factory=dict)
    generator: str | None = Field(default=None, description="Generator and version, for deterministic ones")


class Case(StrictModel):
    case: str
    component: Literal["policy-mapper"] = "policy-mapper"
    intent: str
    context: Context
    variant: str | None = Field(
        default=None,
        pattern=r"^[a-z0-9_]+$",
        description="Same-language transformation of the text, e.g. para_light; None for the language version itself",
    )
    text: str = Field(description="Path to the policy text, relative to the case file")
    text_sha256: str
    gold: Gold | None = None
    siblings: dict[str, Relation] = Field(default_factory=dict)
    transformation: TransformationRef | None = None
    provenance: dict[str, str] = Field(default_factory=dict)

    # Set by the loader, not stored in YAML.
    path: Path | None = Field(default=None, exclude=True)

    @model_validator(mode="before")
    @classmethod
    def _short_relations(cls, data: object) -> object:
        # Allow `siblings: {guy-nhs-de: invariant}` as shorthand for {kind: invariant}.
        if isinstance(data, dict) and isinstance(data.get("siblings"), dict):
            data = dict(data)
            data["siblings"] = {k: ({"kind": v} if isinstance(v, str) else v) for k, v in data["siblings"].items()}
        return data

    @property
    def text_path(self) -> Path:
        base = self.path.parent if self.path else Path(".")
        return (base / self.text).resolve()

    @property
    def gold_source_path(self) -> Path | None:
        if self.gold is None or not self.gold.source:
            return None
        base = self.path.parent if self.path else Path(".")
        return (base / self.gold.source).resolve()

    @property
    def language(self) -> str:
        return self.context.language

    @property
    def derived(self) -> bool:
        """Made by a meaning-changing transformation, or related to its siblings only by
        meaning-changing relations. Such a case is never part of an invariant family."""
        if self.transformation is not None:
            from asago_mt.transformations import REGISTRY

            info = REGISTRY.get(self.transformation.id)
            if info is not None and not info.meaning_preserving:
                return True
        return bool(self.siblings) and all(r.kind != "invariant" for r in self.siblings.values())

    @property
    def version(self) -> str:
        """What the analysis compares: the language, plus the variant if any (``en/para_light``)."""
        return f"{self.language}/{self.variant}" if self.variant else self.language


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    """Hash of the exact bytes on disk (works for PDFs and text alike)."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sha256_text_file(path: Path) -> str:
    """Hash of a text file with CRLF line endings read as LF, so a Windows checkout matches."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


class BenchmarkError(ValueError):
    pass


def load_cases(case_dir: Path, *, verify_text: bool = True) -> dict[str, Case]:
    """Load every ``*.yaml`` case under ``case_dir`` and check references.

    Fails on duplicate case IDs, siblings that do not exist, relations not
    declared back as their reverse (invariant ↔ invariant, superset ↔ subset,
    changes ↔ changes), misplaced or contradictory expected effects, unknown
    transformations, and (with ``verify_text``) texts whose hash no longer matches.
    """
    from asago_mt.transformations import REGISTRY  # local: transformations imports this module

    cases: dict[str, Case] = {}
    for p in sorted(case_dir.rglob("*.yaml")):
        data = yaml.safe_load(p.read_text(encoding="utf-8"))
        case = Case.model_validate(data)
        case.path = p
        if case.case in cases:
            raise BenchmarkError(f"duplicate case id {case.case!r} in {p}")
        cases[case.case] = case
    if not cases:
        raise BenchmarkError(f"no cases found under {case_dir}")

    problems: list[str] = []
    for c in cases.values():
        for sib, rel in c.siblings.items():
            other = cases.get(sib)
            if other is None:
                problems.append(f"{c.case}: sibling {sib!r} does not exist")
            elif other.siblings.get(c.case) is None:
                problems.append(f"{c.case}: relation to {sib} is not declared back")
            elif rel.kind == "invariant" and other.siblings[c.case].kind != "invariant":
                problems.append(f"{c.case}: invariant relation to {sib} is not symmetric")
            elif other.siblings[c.case].kind != REVERSE[rel.kind]:
                problems.append(
                    f"{c.case}: {rel.kind} relation to {sib} must be declared back as {REVERSE[rel.kind]}, "
                    f"not {other.siblings[c.case].kind}"
                )
            else:
                back = other.siblings[c.case]
                if rel.expected is not None:
                    if rel.kind == "invariant":
                        problems.append(f"{c.case}: an invariant relation to {sib} cannot declare an expected effect")
                    elif back.expected is not None:
                        problems.append(f"{c.case}: expected effect declared on both sides of the relation to {sib}")
                    elif rel.kind == "superset" and (rel.expected.absent or rel.expected.groups_absent):
                        problems.append(f"{c.case}: a superset of {sib} cannot expect risks to disappear")
                    elif rel.kind == "subset" and (rel.expected.present or rel.expected.groups_present):
                        problems.append(f"{c.case}: a subset of {sib} cannot expect risks to appear")
                elif rel.kind == "changes" and back.expected is None and c.case < sib:
                    problems.append(f"{c.case}: the changes relation with {sib} declares no expected effect")
        t = c.transformation
        if t is not None:
            if t.id not in REGISTRY:
                problems.append(f"{c.case}: unknown transformation {t.id!r}")
            if t.source not in cases:
                problems.append(f"{c.case}: transformation source {t.source!r} does not exist")
            elif t.source not in c.siblings:
                problems.append(f"{c.case}: transformation source {t.source} is not declared as a sibling")
            elif REGISTRY.get(t.id) is not None:
                info = REGISTRY[t.id]
                kind = c.siblings[t.source].kind
                if info.meaning_preserving and kind != "invariant":
                    problems.append(
                        f"{c.case}: {t.id} preserves meaning, so its relation to the source must be invariant"
                    )
                if not info.meaning_preserving and kind == "invariant":
                    problems.append(
                        f"{c.case}: {t.id} changes meaning, so its relation to the source cannot be invariant"
                    )
        if verify_text:
            if not c.text_path.is_file():
                problems.append(f"{c.case}: text file {c.text_path} is missing")
            elif sha256_text_file(c.text_path) != c.text_sha256:
                problems.append(f"{c.case}: text hash does not match {c.text_path}")
    if problems:
        raise BenchmarkError("invalid benchmark:\n  " + "\n  ".join(problems))
    return cases


def invariant_families(cases: Iterable[Case]) -> list[list[str]]:
    """Connected components of the ``invariant`` sibling graph, each sorted."""
    by_id = {c.case: c for c in cases}
    seen: set[str] = set()
    families: list[list[str]] = []
    for cid in sorted(by_id):
        if cid in seen:
            continue
        stack, comp = [cid], []
        seen.add(cid)
        while stack:
            cur = stack.pop()
            comp.append(cur)
            for sib, rel in by_id[cur].siblings.items():
                if rel.kind == "invariant" and sib in by_id and sib not in seen:
                    seen.add(sib)
                    stack.append(sib)
        families.append(sorted(comp))
    return families
