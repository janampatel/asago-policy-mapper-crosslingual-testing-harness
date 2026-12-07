"""Regression gate: compare a new report with a stored baseline (for CI).

A *baseline* is a small JSON file written from a trusted ``report.json``
(``asago-mt gate --write-baseline``). It keeps the headline metrics, the
stable risk set of every case, and what produced them (mapper commit,
catalogue fingerprint, pipeline configuration).

The gate fails when a metric falls further below the baseline than its
tolerance allows:

* chance-corrected cross-lingual agreement (reference vs others, and per pair);
* ground-truth recall and precision per language (upstream ``eval`` scoring);
* chance-corrected loose recall per language, when baseline and report both have loose scores.

It also reports, without failing: improvements large enough that the baseline
should be refreshed, rerun noise that was not there before, a changed pipeline
configuration, and per language the risks added to or removed from the stable
set. Missing cases fail the gate, because the comparison would be incomplete.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

BASELINE_VERSION = 1


@dataclass
class Tolerances:
    agreement: float = 0.05
    recall: float = 0.05
    precision: float = 0.05


def _metrics(report: dict[str, Any]) -> dict[str, Any]:
    cons = report["consistency"]
    cross = cons["cross_lingual"]
    gold = report.get("gold") or {}
    risks = gold.get("risks") or []
    return {
        "reference_vs_others": cross.get("reference_vs_others"),
        "reference_vs_others_chance_corrected": cross.get("reference_vs_others_chance_corrected"),
        "pairs_chance_corrected": {k: v.get("chance_corrected_mean") for k, v in cross["pairs"].items()},
        "rerun": cons["rerun"].get("mean"),
        "recall": {lang: v["recall"] for lang, v in (gold.get("by_language") or {}).items()},
        "precision": {lang: v["precision"] for lang, v in (gold.get("by_language") or {}).items()},
        "f1": {lang: v["f1"] for lang, v in (gold.get("by_language") or {}).items()},
        "loose_recall_chance_corrected": {
            lang: v["loose"]["recall_chance_corrected"]
            for lang, v in (gold.get("by_language") or {}).items()
            if v.get("loose")
        },
        "gold_verdicts": {v: sum(1 for g in risks if g["verdict"] == v) for v in sorted({g["verdict"] for g in risks})},
    }


def make_baseline(report: dict[str, Any], *, note: str = "") -> dict[str, Any]:
    inv = report["inventory"]
    prov = inv.get("provenance") or {}
    return {
        "baseline_version": BASELINE_VERSION,
        "created": datetime.now(UTC).isoformat(timespec="seconds"),
        "note": note,
        "reference": report["options"]["reference"],
        "languages": inv["languages"],
        "runs_per_case": inv["runs_per_case"],
        "mapper_commits": prov.get("mapper_commits") or [],
        "catalogues": prov.get("catalogues") or [],
        "config": inv.get("config") or {},
        "metrics": _metrics(report),
        "stable_risks": {cid: o["stable"] for cid, o in (report.get("outputs") or {}).items()},
    }


@dataclass
class Check:
    name: str
    baseline: float | None
    current: float | None
    tolerance: float
    status: str = "ok"  # ok | FAIL | improved | missing

    @property
    def delta(self) -> float | None:
        if self.baseline is None or self.current is None:
            return None
        return self.current - self.baseline


@dataclass
class GateResult:
    checks: list[Check] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)  # fail the gate
    notes: list[str] = field(default_factory=list)  # do not fail
    risk_changes: dict[str, dict[str, list[str]]] = field(default_factory=dict)

    @property
    def passed(self) -> bool:
        return not self.problems and not any(c.status == "FAIL" for c in self.checks)


def _check(name: str, base: float | None, cur: float | None, tol: float) -> Check:
    c = Check(name, base, cur, tol)
    if base is None:
        c.status = "ok"  # nothing to compare against
    elif cur is None:
        c.status = "missing"
    elif cur < base - tol - 1e-9:
        c.status = "FAIL"
    elif cur > base + tol + 1e-9:
        c.status = "improved"
    return c


def compare(report: dict[str, Any], baseline: dict[str, Any], tol: Tolerances | None = None) -> GateResult:
    tol = tol or Tolerances()
    res = GateResult()
    if baseline.get("baseline_version") != BASELINE_VERSION:
        res.problems.append(f"baseline format {baseline.get('baseline_version')} is not supported")
        return res
    cur, base = _metrics(report), baseline["metrics"]

    ref = baseline["reference"]
    res.checks.append(
        _check(
            f"`{ref}` vs others, chance-corrected agreement",
            base.get("reference_vs_others_chance_corrected"),
            cur.get("reference_vs_others_chance_corrected"),
            tol.agreement,
        )
    )
    for pair, b in (base.get("pairs_chance_corrected") or {}).items():
        res.checks.append(
            _check(
                f"{pair.replace('-', ' vs ')}, chance-corrected",
                b,
                cur["pairs_chance_corrected"].get(pair),
                tol.agreement,
            )
        )
    for lang, b in (base.get("recall") or {}).items():
        res.checks.append(_check(f"`{lang}` ground-truth recall", b, cur["recall"].get(lang), tol.recall))
    for lang, b in (base.get("precision") or {}).items():
        res.checks.append(_check(f"`{lang}` ground-truth precision", b, cur["precision"].get(lang), tol.precision))

    base_loose, cur_loose = base.get("loose_recall_chance_corrected") or {}, cur["loose_recall_chance_corrected"]
    if base_loose and cur_loose:
        for lang, b in base_loose.items():
            res.checks.append(_check(f"`{lang}` loose recall, chance-corrected", b, cur_loose.get(lang), tol.recall))
    elif base_loose:
        res.notes.append("The baseline has loose-mode scores but this report does not (replay with --eval-mode loose).")

    for c in res.checks:
        if c.status == "missing":
            res.problems.append(f"{c.name}: not in the new report")

    cur_cases = set((report.get("outputs") or {}).keys())
    missing = sorted(set(baseline.get("stable_risks") or {}) - cur_cases)
    if missing:
        res.problems.append(f"cases in the baseline but without runs now: {', '.join(missing)}")

    b_rerun, c_rerun = base.get("rerun"), cur.get("rerun")
    if b_rerun is not None and c_rerun is not None and c_rerun < b_rerun - tol.agreement:
        res.notes.append(
            f"Rerun agreement fell from {b_rerun:.2f} to {c_rerun:.2f}: runs of the same input now differ "
            "(non-determinism), so single-run comparisons are less reliable."
        )
    if b_rerun is not None and c_rerun is None:
        res.notes.append("This report has one run per case, so rerun agreement could not be checked.")

    b_cfg, c_cfg = baseline.get("config") or {}, (report["inventory"].get("config") or {})
    changed = sorted(k for k in set(b_cfg) | set(c_cfg) if b_cfg.get(k) != c_cfg.get(k))
    if changed:
        res.notes.append(
            "Pipeline configuration differs from the baseline in: "
            + ", ".join(f"`{k}`" for k in changed)
            + ". Differences may come from the configuration, not from the code."
        )
    prov = report["inventory"].get("provenance") or {}
    if prov.get("catalogues") and baseline.get("catalogues") and prov["catalogues"] != baseline["catalogues"]:
        res.notes.append(
            f"Risk catalogue differs from the baseline ({', '.join(baseline['catalogues'])} → "
            f"{', '.join(prov['catalogues'])}); risk IDs may have been added, removed or renamed."
        )

    for cid, base_set in sorted((baseline.get("stable_risks") or {}).items()):
        now = set((report.get("outputs") or {}).get(cid, {}).get("stable") or [])
        added, removed = sorted(now - set(base_set)), sorted(set(base_set) - now)
        if added or removed:
            res.risk_changes[cid] = {"added": added, "removed": removed}

    improved = [c.name for c in res.checks if c.status == "improved"]
    if improved:
        res.notes.append(
            "Better than the baseline beyond tolerance: "
            + "; ".join(improved)
            + ". If this change is intended, refresh the baseline so later regressions are measured from here."
        )
    return res


def _f(x: float | None) -> str:
    return "–" if x is None else f"{x:.3f}"


def render(res: GateResult, *, report: dict[str, Any], baseline: dict[str, Any], max_risks: int = 15) -> str:
    prov = report["inventory"].get("provenance") or {}
    head = "✅ Cross-lingual gate passed" if res.passed else "❌ Cross-lingual gate failed"
    md = [f"## {head}", ""]
    md += [
        f"Mapper {', '.join(c[:12] for c in prov.get('mapper_commits') or []) or 'unknown'} compared with the "
        f"baseline from mapper {', '.join(c[:12] for c in baseline.get('mapper_commits') or []) or 'unknown'}"
        + (f" ({baseline['note']})" if baseline.get("note") else "")
        + ".",
        "",
    ]
    for p in res.problems:
        md.append(f"- **{p}**")
    if res.problems:
        md.append("")
    md += ["| Check | baseline | now | Δ | tolerance | status |", "|---|---|---|---|---|---|"]
    for c in res.checks:
        d = c.delta
        status = {"FAIL": "❌ regression", "improved": "⬆ improved", "missing": "❓ missing"}.get(c.status, "✓")
        md.append(
            f"| {c.name} | {_f(c.baseline)} | {_f(c.current)} | {'–' if d is None else f'{d:+.3f}'} | "
            f"−{c.tolerance:.2f} | {status} |"
        )
    md.append("")
    if res.notes:
        md += [f"- {n}" for n in res.notes] + [""]
    if res.risk_changes:
        md += ["### Stable risks changed since the baseline", ""]
        for cid, ch in res.risk_changes.items():
            parts = []
            if ch["added"]:
                parts.append(
                    f"+{len(ch['added'])}: "
                    + ", ".join(f"`{r}`" for r in ch["added"][:max_risks])
                    + (" …" if len(ch["added"]) > max_risks else "")
                )
            if ch["removed"]:
                parts.append(
                    f"−{len(ch['removed'])}: "
                    + ", ".join(f"`{r}`" for r in ch["removed"][:max_risks])
                    + (" …" if len(ch["removed"]) > max_risks else "")
                )
            md.append(f"- **{cid}** " + "; ".join(parts))
        md.append("")
    else:
        md += ["Stable risk sets are identical to the baseline for every case.", ""]
    return "\n".join(md)


def junit_xml(res: GateResult, *, baseline: dict[str, Any]) -> str:
    """The gate's checks as JUnit XML: one test case per check, plus one for completeness."""
    import xml.etree.ElementTree as ET

    root = ET.Element("testsuites", name="asago-mt gate")
    suite = ET.SubElement(root, "testsuite", name="regression gate against the baseline")
    props = ET.SubElement(suite, "properties")
    ET.SubElement(props, "property", name="baseline_note", value=str(baseline.get("note") or ""))
    failures = 0
    for c in res.checks:
        tc = ET.SubElement(suite, "testcase", classname="asago_mt.gate", name=c.name.replace("`", ""))
        d = c.delta
        text = f"baseline {_f(c.baseline)}, now {_f(c.current)}, delta {'–' if d is None else f'{d:+.3f}'}, "
        text += f"tolerance -{c.tolerance:.2f}"
        if c.status in ("FAIL", "missing"):
            failures += 1
            el = ET.SubElement(tc, "failure", message="regression" if c.status == "FAIL" else "missing in the report")
            el.text = text
        else:
            ET.SubElement(tc, "system-out").text = text + ("; improved" if c.status == "improved" else "")
    tc = ET.SubElement(suite, "testcase", classname="asago_mt.gate", name="every baseline case has runs")
    case_problems = [p for p in res.problems if "without runs" in p or "format" in p]
    if case_problems:
        failures += 1
        ET.SubElement(tc, "failure", message="; ".join(case_problems))
    n = len(res.checks) + 1
    for el in (root, suite):
        el.set("tests", str(n))
        el.set("failures", str(failures))
        el.set("errors", "0")
        el.set("skipped", "0")
    ET.indent(root)
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n"


def load_json(path: Path) -> dict[str, Any]:
    return dict(json.loads(path.read_text(encoding="utf-8")))
