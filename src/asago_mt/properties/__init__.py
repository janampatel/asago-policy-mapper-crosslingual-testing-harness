"""Property-driven verification: specifications, evidence and the property oracle.

See ``docs/verification-spec.md`` for the definitions and assumptions.
"""

from asago_mt.properties.oracle import Check, combine, decide_invariant, evaluate_invariant
from asago_mt.properties.risk_presence import RiskDifference, RiskPresence, risk_differences, risk_presence
from asago_mt.properties.spec import (
    DEFAULT_PROPERTIES,
    OutputSpec,
    PropertySet,
    PropertySpec,
    StatisticalSpec,
    Tolerance,
    Verdict,
    default_properties,
    load_properties,
    transformation_of,
)

__all__ = [
    "DEFAULT_PROPERTIES",
    "Check",
    "OutputSpec",
    "PropertySet",
    "PropertySpec",
    "RiskDifference",
    "RiskPresence",
    "StatisticalSpec",
    "Tolerance",
    "Verdict",
    "combine",
    "decide_invariant",
    "default_properties",
    "evaluate_invariant",
    "load_properties",
    "risk_differences",
    "risk_presence",
    "transformation_of",
]
