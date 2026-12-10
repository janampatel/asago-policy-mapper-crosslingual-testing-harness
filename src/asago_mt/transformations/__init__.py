"""Transformations that relate a source policy text to a follow-up text.

``REGISTRY`` describes every known transformation; ``generators`` implements
the deterministic ones. See ``docs/verification-spec.md``.
"""

from asago_mt.transformations.base import (
    REGISTRY,
    TransformationInfo,
    TransformResult,
    get,
    infer_transformation,
)

__all__ = ["REGISTRY", "TransformResult", "TransformationInfo", "get", "infer_transformation"]
