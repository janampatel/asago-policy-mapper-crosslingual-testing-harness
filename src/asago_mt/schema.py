"""Benchmark schema: intents, cases, gold labels and metamorphic sibling relations.

A *case* is one policy intent, expressed as one text, in one context. Cases that
differ in exactly one context dimension are *siblings*, linked by the expected
change (Δ) between their outputs. Milestone 1 only uses the ``invariant``
relation (Δ = none), which is what cross-lingual testing needs; the other
relation kinds are reserved so later context dimensions fit the same files.
"""

from __future__ import annotations

import hashlib
from collections.abc import Iterable
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

RelationKind = Literal["invariant", "changes", "superset", "subset"]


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


class Relation(StrictModel):
    kind: RelationKind
    note: str | None = None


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
    def version(self) -> str:
        """What the analysis compares: the language, plus the variant if any (``en/para_light``)."""
        return f"{self.language}/{self.variant}" if self.variant else self.language


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    """Hash of the exact bytes on disk (works for PDFs and text alike)."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


class BenchmarkError(ValueError):
    pass


def load_cases(case_dir: Path, *, verify_text: bool = True) -> dict[str, Case]:
    """Load every ``*.yaml`` case under ``case_dir`` and check references.

    Fails on duplicate case IDs, siblings that do not exist, asymmetric
    relations, and (with ``verify_text``) texts whose hash no longer matches.
    """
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
        if verify_text:
            if not c.text_path.is_file():
                problems.append(f"{c.case}: text file {c.text_path} is missing")
            elif sha256_file(c.text_path) != c.text_sha256:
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
