"""Severity policies: how serious each risk is, in a given application domain.

The risk catalogue (AI Atlas Nexus) records no per-risk severity: its ontology has a
``hasSeverity`` slot that no risk fills, and the mapper outputs none. Severity is also
context-dependent (disclosing health data is critical for a hospital, less so elsewhere). So
severity is supplied by a *policy* per domain, kept in ``benchmark/severity/<domain>.yaml`` and
selected by a case's ``context.extra["domain"]``:

.. code-block:: yaml

    id: healthcare
    domain: healthcare
    description: ...
    weights: {critical: 4, high: 3, medium: 2, low: 1, unrated: 1}
    requirements: {critical_recall: 1.0}
    provenance: {author: ..., basis: ..., date: ..., reviewed: false, reviewer: null}
    groups: {<catalogue group id>: critical | high | medium | low}
    variants: {<variant suffix>: ...}   # e.g. health-data: every "<parent>---health-data"
    risks: {<risk id>: ...}             # overrides

A risk's level is looked up by its exact ID, then (for a variant ``parent---variant``) its
variant suffix, then its catalogue group; otherwise it is *unrated*. An entry under ``risks``
applies to that exact ID only, never to the variants of a parent it names. A policy nobody has reviewed is
still applied, but every verdict that depends on it is marked provisional.

When no policy covers a case's domain, the analysis can fall back on :func:`uniform_policy`
(``asago-mt replay --severity-fallback uniform``): every risk weighs the same and none is singled
out as critical or high, so the severity-weighted metrics reduce to plain recall and Jaccard and
the critical-recall check does not apply. Preservation of all risks is then left to the property's
own tolerance (ΔJ for invariance, ΔR for containment), which allows for rerun noise.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import yaml
from pydantic import Field, model_validator

from asago_mt.schema import StrictModel

Level = Literal["critical", "high", "medium", "low"]
LEVELS: tuple[str, ...] = ("critical", "high", "medium", "low")
VARIANT_SEP = "---"


class SeverityProvenance(StrictModel):
    author: str
    basis: str
    date: str | None = None
    reviewed: bool = False
    reviewer: str | None = None
    note: str | None = None


class Requirements(StrictModel):
    critical_recall: float = Field(default=1.0, ge=0, le=1)


class SeverityPolicy(StrictModel):
    id: str = Field(pattern=r"^[a-z0-9_-]+$")
    domain: str
    description: str = ""
    weights: dict[str, float] = Field(
        default_factory=lambda: {"critical": 4.0, "high": 3.0, "medium": 2.0, "low": 1.0, "unrated": 1.0}
    )
    requirements: Requirements = Field(default_factory=Requirements)
    provenance: SeverityProvenance
    groups: dict[str, Level] = Field(default_factory=dict)
    variants: dict[str, Level] = Field(default_factory=dict)
    risks: dict[str, Level] = Field(default_factory=dict)
    uniform: bool = False  # every risk treated equally: no levels, one weight

    @model_validator(mode="after")
    def _weights(self) -> SeverityPolicy:
        if self.uniform and (self.groups or self.variants or self.risks):
            raise ValueError("a uniform policy rates no groups, variants or risks")
        missing = [k for k in (*LEVELS, "unrated") if k not in self.weights]
        if missing:
            raise ValueError(f"weights missing for {missing}")
        if any(w < 0 for w in self.weights.values()):
            raise ValueError("weights must not be negative")
        return self

    @property
    def reviewed(self) -> bool:
        return self.provenance.reviewed


UNIFORM_KEY = "*"  # the key of the uniform fallback in a report's ``severity_policies``


def uniform_policy() -> SeverityPolicy:
    """The fallback for a case whose domain has no severity policy: every risk treated equally."""
    return SeverityPolicy(
        id="uniform",
        domain=UNIFORM_KEY,
        description="No severity information: every risk weighs the same and none is singled out as critical.",
        weights={level: 1.0 for level in (*LEVELS, "unrated")},
        provenance=SeverityProvenance(
            author="asago-mt",
            basis="fallback (--severity-fallback uniform) for cases whose domain has no severity policy",
            # Nothing to review: it rates no risk, so verdicts that use it are not provisional.
            reviewed=True,
        ),
        uniform=True,
    )


def load_policy(path: Path) -> SeverityPolicy:
    return SeverityPolicy.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))


def load_policies(directory: Path | None) -> dict[str, SeverityPolicy]:
    """Every policy in a directory, keyed by domain (one per domain)."""
    out: dict[str, SeverityPolicy] = {}
    if directory is None or not directory.is_dir():
        return out
    for p in sorted(directory.glob("*.yaml")):
        pol = load_policy(p)
        if pol.domain in out:
            raise ValueError(f"two severity policies for domain {pol.domain!r} ({out[pol.domain].id}, {pol.id})")
        out[pol.domain] = pol
    return out


@dataclass
class Severity:
    """A policy bound to a way of finding a risk's catalogue group."""

    policy: SeverityPolicy
    group_of: Callable[[str], str | None] = lambda rid: None

    def level(self, rid: str) -> str | None:
        """``critical`` / ``high`` / ``medium`` / ``low``, or None when the policy does not rate it."""
        p = self.policy
        if p.uniform:
            return None
        if rid in p.risks:
            return p.risks[rid]
        if VARIANT_SEP in rid:
            variant = rid.split(VARIANT_SEP, 1)[1]
            if variant in p.variants:
                return p.variants[variant]
        group = self.group_of(rid)
        if group is not None and group in p.groups:
            return p.groups[group]
        return None

    def weight(self, rid: str) -> float:
        return self.policy.weights[self.level(rid) or "unrated"]

    def at_least(self, rid: str, level: str) -> bool:
        lv = self.level(rid)
        return lv is not None and LEVELS.index(lv) <= LEVELS.index(level)

    def describe(self) -> dict[str, object]:
        p = self.policy
        return {
            "id": p.id,
            "domain": p.domain,
            "reviewed": p.reviewed,
            "author": p.provenance.author,
            "basis": p.provenance.basis,
            "weights": p.weights,
            "requirements": p.requirements.model_dump(),
            "rated_groups": len(p.groups),
            "rated_variants": len(p.variants),
            "rated_risks": len(p.risks),
            "uniform": p.uniform,
        }
