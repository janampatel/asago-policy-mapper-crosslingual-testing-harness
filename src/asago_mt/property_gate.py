"""Property gate: does the mapper satisfy the declared behavioural properties?

This is separate from the regression gate (:mod:`asago_mt.gate`). The regression gate asks
whether a new mapper got *worse than a stored baseline*; the property gate asks whether it
satisfies the declared *properties*. A mapper can pass one and fail the other.

A gate file states the requirements:

.. code-block:: yaml

    require:                       # per property ID; "*" matches every property
      formatting_invariance: PASS  # every comparison of this property must PASS
      "*": not-FAIL                # nothing may FAIL (INCONCLUSIVE is allowed)
    provisional: allow             # allow | fail: may a requirement be met by a provisional verdict?
    baseline: ../baselines/guy-nhs-properties.json   # optional verdict ratchet (relative to the gate file)

The **verdict ratchet** compares each (property, policy, follow-up) verdict with a stored baseline
of verdicts and fails when one got worse (PASS → INCONCLUSIVE → FAIL); improvements are listed so
the baseline can be refreshed with ``--write-baseline``.
"""

from __future__ import annotations

import fnmatch
import json
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import Field

from asago_mt.schema import StrictModel

RANK = {"FAIL": 0, "INCONCLUSIVE": 1, "PASS": 2}
BASELINE_VERSION = 1

Requirement = Literal["PASS", "not-FAIL"]


class GateSpec(StrictModel):
    require: dict[str, Requirement] = Field(default_factory=dict)
    provisional: Literal["allow", "fail"] = "allow"
    baseline: str | None = None


def load_spec(path: Path) -> GateSpec:
    return GateSpec.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")) or {})


def _key(res: dict[str, Any]) -> str:
    return f"{res['property_id']} | {res['intent']} | {res['source']} -> {res['follow_up']}"


@dataclass
class Finding:
    key: str
    verdict: str
    requirement: str | None
    ok: bool
    reason: str
    provisional: list[str] = field(default_factory=list)


@dataclass
class PropertyGateResult:
    findings: list[Finding] = field(default_factory=list)
    worse: list[tuple[str, str, str]] = field(default_factory=list)  # key, baseline, now
    better: list[tuple[str, str, str]] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return not self.problems and not self.worse and not self.missing and all(f.ok for f in self.findings)


def make_baseline(report: dict[str, Any], *, note: str = "") -> dict[str, Any]:
    """The verdict of every property comparison in a report, for the ratchet."""
    results = (report.get("properties") or {}).get("results") or []
    return {
        "baseline_version": BASELINE_VERSION,
        "created": datetime.now(UTC).isoformat(timespec="seconds"),
        "note": note,
        "verdicts": {_key(r): r["verdict"] for r in sorted(results, key=_key)},
    }


def check(report: dict[str, Any], spec: GateSpec, baseline: dict[str, Any] | None = None) -> PropertyGateResult:
    out = PropertyGateResult()
    props = report.get("properties")
    if not props:
        out.problems.append("the report has no property results (made by an older harness?)")
        return out
    results = props.get("results") or []
    for res in results:
        req = None
        for pattern, r in spec.require.items():
            if pattern != "*" and fnmatch.fnmatch(res["property_id"], pattern):
                req = r
        if req is None:
            req = spec.require.get("*")
        if req is None:
            continue
        verdict = res["verdict"]
        prov = list(res.get("provisional") or [])
        met = verdict == "PASS" if req == "PASS" else verdict != "FAIL"
        if met and prov and spec.provisional == "fail":
            met, why = False, f"{verdict}, but provisional ({'; '.join(prov)})"
        else:
            why = verdict + (f" (provisional: {'; '.join(prov)})" if prov else "")
        out.findings.append(Finding(_key(res), verdict, req, met, why, prov))
    for err in props.get("errors") or []:
        out.problems.append(
            f"configuration error: {err.get('property_id') or err.get('follow_up_case')}: {err['reason']}"
        )
    if baseline is not None:
        if baseline.get("baseline_version") != BASELINE_VERSION:
            out.problems.append(f"property baseline format {baseline.get('baseline_version')} is not supported")
        else:
            now = {_key(r): r["verdict"] for r in results}
            for key, was in sorted((baseline.get("verdicts") or {}).items()):
                cur = now.get(key)
                if cur is None:
                    out.missing.append(key)
                elif RANK[cur] < RANK[was]:
                    out.worse.append((key, was, cur))
                elif RANK[cur] > RANK[was]:
                    out.better.append((key, was, cur))
    return out


def render(res: PropertyGateResult, *, title: str = "Property gate") -> str:
    md = [f"## {'✅' if res.passed else '❌'} {title} {'passed' if res.passed else 'failed'}", ""]
    md += [
        "Does the mapper satisfy the declared behavioural properties? (The regression gate, `asago-mt gate`, "
        "separately compares it with a stored baseline.)",
        "",
    ]
    for p in res.problems:
        md.append(f"- **Problem:** {p}")
    if res.problems:
        md.append("")
    if res.findings:
        md += ["| Comparison | requirement | verdict | |", "|---|---|---|---|"]
        for f in res.findings:
            md.append(f"| {f.key} | {f.requirement} | {f.reason} | {'✓' if f.ok else '❌'} |")
        md.append("")
    if res.worse:
        md += ["**Verdicts that got worse than the baseline:**", ""] + [
            f"- {k}: {a} → **{b}**" for k, a, b in res.worse
        ]
        md.append("")
    if res.missing:
        md += ["**In the baseline but not in this report:**", ""] + [f"- {k}" for k in res.missing] + [""]
    if res.better:
        md += ["Improved (refresh the baseline with `--write-baseline`):", ""] + [
            f"- {k}: {a} → {b}" for k, a, b in res.better
        ]
        md.append("")
    return "\n".join(md)


def junit(res: PropertyGateResult) -> str:
    root = ET.Element("testsuites", name="property-gate")
    suite = ET.SubElement(root, "testsuite", name="property requirements")
    n_fail = 0
    for f in res.findings:
        tc = ET.SubElement(suite, "testcase", classname="asago_mt.property_gate", name=f.key)
        if not f.ok:
            n_fail += 1
            ET.SubElement(tc, "failure", message=f"requires {f.requirement}").text = f.reason
        else:
            ET.SubElement(tc, "system-out").text = f.reason
    for key, was, cur in res.worse:
        n_fail += 1
        tc = ET.SubElement(suite, "testcase", classname="asago_mt.property_gate.ratchet", name=key)
        ET.SubElement(tc, "failure", message="verdict got worse").text = f"{was} -> {cur}"
    for p in res.problems + [f"missing: {k}" for k in res.missing]:
        n_fail += 1
        tc = ET.SubElement(suite, "testcase", classname="asago_mt.property_gate.problem", name=p[:80])
        ET.SubElement(tc, "failure", message="problem").text = p
    suite.set("tests", str(len(suite)))
    suite.set("failures", str(n_fail))
    return ET.tostring(root, encoding="unicode")


def load_baseline(path: Path) -> dict[str, Any]:
    data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return data
