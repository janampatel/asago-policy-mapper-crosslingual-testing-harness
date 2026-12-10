"""Typed property specifications.

A *property* states an expected relation between the outputs of related
executions, for example "the risk set of a translated policy equals that of the
source policy, up to a tolerance". It names the relation (reusing the
benchmark's :data:`~asago_mt.schema.RelationKind`), the transformation that
relates the inputs, the observed output, the tolerance, and how much
statistical evidence a decision needs.

Specifications are data: they load from YAML (``properties: [...]``) and
serialise back unchanged, so a report records exactly what was checked.
"""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path
from typing import Literal

import yaml
from pydantic import Field, field_validator, model_validator

from asago_mt.schema import RelationKind, StrictModel
from asago_mt.transformations import REGISTRY, infer_transformation

AgreementMetric = Literal["jaccard", "chance_corrected_jaccard"]


class Verdict(StrEnum):
    """Outcome of a property decision.

    PASS: the evidence supports that the property holds within its tolerance.
    FAIL: the evidence supports a violation beyond the tolerance.
    INCONCLUSIVE: the evidence is insufficient to decide either way.
    """

    PASS = "PASS"
    FAIL = "FAIL"
    INCONCLUSIVE = "INCONCLUSIVE"


class OutputSpec(StrictModel):
    """What is compared between executions. Only final risk-ID sets for now."""

    type: Literal["risk_set"] = "risk_set"


class Tolerance(StrictModel):
    """How far the observed relation may deviate and still satisfy the property.

    ``jaccard_drop`` (ε): for an invariant property, the follow-up may agree with
    the source by at most ε less than reruns agree with themselves,
    ``J_cross >= J_rerun - ε``, measured with ``metric``.
    ``risk_presence_diff`` (ε_r): optionally, every risk's presence rate may
    differ by at most ε_r between the two versions, ``|p_A - p_B| <= ε_r``.
    ``critical_recall``: a hard requirement on the recall of critical risks; it
    needs severity metadata, which the catalogue does not provide yet, so a
    property that declares it cannot PASS until it can be evaluated.

    For ``superset`` / ``subset`` relations, ``containment_drop`` (ε_c): the contained
    version's risks may be retained in the containing version's runs at most ε_c less
    than its own reruns retain them, ``R_cross >= R_rerun - ε_c``. For expected effects
    (``superset``, ``subset``, ``changes``), ``min_effect`` (δ): each expected risk or
    group must change its presence rate by at least δ in the expected direction;
    ``effect`` says whether ``all`` testable expected items or ``any`` one must.
    For ``changes``, ``jaccard_drop`` applies to the risks outside the expected scope.

    ``agreement_level`` chooses what ``jaccard_drop`` compares: exact risk IDs (default), or a
    looser level (``taxonomic``, ``semantic``, ``group``, ``downstream``; see
    :mod:`asago_mt.properties.agreement`). The other levels are always reported as evidence.
    ``critical_recall`` defaults to the requirement of the case's severity policy when there is
    one; set here, it overrides it.
    """

    jaccard_drop: float | None = Field(default=0.05, ge=0, le=1)
    metric: AgreementMetric = "jaccard"
    agreement_level: Literal["exact", "taxonomic", "semantic", "group", "downstream"] = "exact"
    containment_drop: float | None = Field(default=0.05, ge=0, le=1)
    min_effect: float = Field(default=0.5, gt=0, le=1)
    effect: Literal["all", "any"] = "all"

    @model_validator(mode="after")
    def _level_metric(self) -> Tolerance:
        if self.agreement_level != "exact" and self.metric != "jaccard":
            raise ValueError("a looser agreement level is compared with its own (soft) Jaccard: use metric jaccard")
        return self

    risk_presence_diff: float | None = Field(default=None, ge=0, le=1)
    critical_recall: float | None = Field(default=None, ge=0, le=1)


class StatisticalSpec(StrictModel):
    """How much evidence a decision needs.

    ``confidence_level`` is the two-sided level of every reported interval.
    ``min_runs`` is the fewest runs per version for a non-deterministic decision;
    below it the verdict is INCONCLUSIVE whatever the estimate.
    ``deterministic_min_runs`` is the fewest identical reruns per version after
    which the versions are treated as deterministic and decided exactly.
    """

    confidence_level: float = Field(default=0.95, gt=0.5, lt=1)
    min_runs: int = Field(default=5, ge=2)
    deterministic_min_runs: int = Field(default=2, ge=2)
    bootstrap_resamples: int = Field(default=2000, ge=100)
    seed: int = 0


class PropertySpec(StrictModel):
    id: str = Field(pattern=r"^[a-z0-9_]+$")
    name: str
    description: str = ""
    relation: RelationKind
    transformation: str = Field(description="A transformation ID from asago_mt.transformations.REGISTRY")
    output: OutputSpec = Field(default_factory=OutputSpec)
    tolerance: Tolerance = Field(default_factory=Tolerance)
    statistics: StatisticalSpec = Field(default_factory=StatisticalSpec)

    @field_validator("transformation")
    @classmethod
    def _known(cls, v: str) -> str:
        if v not in REGISTRY:
            raise ValueError(f"unknown transformation {v!r}; known: {', '.join(REGISTRY)}")
        return v


class PropertySet(StrictModel):
    properties: list[PropertySpec]


DEFAULT_PROPERTIES: tuple[PropertySpec, ...] = (
    PropertySpec(
        id="language_invariance",
        name="Cross-lingual risk invariance",
        description="A translation of the policy yields the same risks as the source version, "
        "up to the tolerance, relative to the mapper's own rerun agreement.",
        relation="invariant",
        transformation="translation",
    ),
    PropertySpec(
        id="paraphrase_invariance",
        name="Paraphrase risk invariance",
        description="A same-language paraphrase of the policy yields the same risks as the source version, "
        "up to the tolerance, relative to the mapper's own rerun agreement.",
        relation="invariant",
        transformation="paraphrase",
    ),
)


_DEFAULT_IDS = {
    "translation": "language_invariance",
    "paraphrase": "paraphrase_invariance",
    "same_language_variant": "variant_invariance",
    "section_reorder": "reorder_invariance",
    "formatting": "formatting_invariance",
    "clause_delete": "clause_deletion",
    "clause_add": "clause_addition",
    "negation": "negation_sensitivity",
    "restriction_strengthen": "strengthening_sensitivity",
    "restriction_weaken": "weakening_sensitivity",
    "exception_insert": "exception_sensitivity",
}

DEFAULT_PROPERTIES = DEFAULT_PROPERTIES + tuple(
    PropertySpec(
        id=_DEFAULT_IDS[t.id],
        name=t.label[0].upper() + t.label[1:],
        description=f"{t.description}; expected relation: {t.relation}.",
        relation=t.relation,
        transformation=t.id,
    )
    for t in REGISTRY.values()
    if t.id not in ("translation", "paraphrase")
)


def default_properties() -> list[PropertySpec]:
    """One property per registered transformation, with its expected relation and default tolerances."""
    return [p.model_copy(deep=True) for p in DEFAULT_PROPERTIES]


def load_properties(path: Path) -> list[PropertySpec]:
    """Load ``properties: [...]`` from a YAML file; property IDs must be unique."""
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    specs = PropertySet.model_validate(data).properties
    seen: set[str] = set()
    for s in specs:
        if s.id in seen:
            raise ValueError(f"duplicate property id {s.id!r} in {path}")
        seen.add(s.id)
    return specs


def transformation_of(source: str, follow_up: str) -> str:
    """The transformation inferred between two versions (``en``, ``de``, ``en/para_light``, ...)."""
    return infer_transformation(source, follow_up)
