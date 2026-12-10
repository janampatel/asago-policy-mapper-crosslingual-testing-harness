"""Results across policies, with the policy as the statistical unit.

Runs are nested in versions, versions in policies. Reruns of one policy are not independent
policies, and neither are the several follow-up versions of one policy (de, fr, es). So each
property is first summarised *per policy*, and only then across policies:

* per policy: the verdict (FAIL if any of its comparisons fails; PASS only if all pass; else
  INCONCLUSIVE) and the mean of its comparisons' main statistic (ΔJ for invariance, ΔR for
  containment);
* across policies: how many policies PASS / FAIL / are INCONCLUSIVE, the mean of the per-policy
  statistics with a bootstrap interval that resamples *policies*, its standard deviation, and
  the range.

With few policies the interval is wide and the across-policy mean says little; the per-policy
table is the primary result. A mixed-effects model can replace this once there are many
policies.
"""

from __future__ import annotations

import math
from collections import defaultdict
from collections.abc import Sequence
from typing import Any

from asago_mt.stats import bootstrap_ci

_MAIN = ("jaccard_drop", "containment_drop", "outside_scope_invariance")


def _main_estimate(res: dict[str, Any]) -> float | None:
    for name in _MAIN:
        c = next((c for c in res["checks"] if c["check"] == name), None)
        if c is not None:
            est = c.get("estimate")
            return float(est) if est is not None else None
    return None


def _policy_verdict(verdicts: Sequence[str]) -> str:
    if "FAIL" in verdicts:
        return "FAIL"
    if verdicts and all(v == "PASS" for v in verdicts):
        return "PASS"
    return "INCONCLUSIVE"


def across_policies(
    results: Sequence[dict[str, Any]], *, confidence: float = 0.95, n_resamples: int = 2000, seed: int = 0
) -> dict[str, Any]:
    """Per property: per-policy summaries and the across-policy summary."""
    by_prop: dict[str, dict[str, list[dict[str, Any]]]] = defaultdict(lambda: defaultdict(list))
    for res in results:
        by_prop[res["property_id"]][res["intent"]].append(res)
    out: dict[str, Any] = {}
    for prop, by_policy in sorted(by_prop.items()):
        policies = []
        for intent, rs in sorted(by_policy.items()):
            ests = [e for r in rs if (e := _main_estimate(r)) is not None]
            policies.append(
                {
                    "policy": intent,
                    "comparisons": len(rs),
                    "follow_ups": [r["follow_up"] for r in rs],
                    "verdict": _policy_verdict([r["verdict"] for r in rs]),
                    "statistic": round(sum(ests) / len(ests), 4) if ests else None,
                    "relation": rs[0]["relation"],
                }
            )
        values = [p["statistic"] for p in policies if p["statistic"] is not None]
        n = len(values)

        def mean_of(idx: Sequence[Sequence[int]], vals: list[float] = values) -> float | None:
            (ix,) = idx
            return sum(vals[i] for i in ix) / len(ix) if ix else None

        interval = bootstrap_ci([n], mean_of, confidence=confidence, n_resamples=n_resamples, seed=seed) if n else None
        sd = math.sqrt(sum((v - sum(values) / n) ** 2 for v in values) / (n - 1)) if n > 1 else None
        counts = {v: sum(1 for p in policies if p["verdict"] == v) for v in ("PASS", "FAIL", "INCONCLUSIVE")}
        out[prop] = {
            "relation": policies[0]["relation"] if policies else None,
            "policies": len(policies),
            "verdicts": counts,
            "mean": interval.as_dict() if interval else None,
            "sd": round(sd, 4) if sd is not None else None,
            "min": round(min(values), 4) if values else None,
            "max": round(max(values), 4) if values else None,
            "per_policy": policies,
            "note": "too few policies for a meaningful across-policy interval" if n < 5 else None,
        }
    return out
