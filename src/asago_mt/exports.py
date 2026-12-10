"""Machine-readable exports of a report, in the formats tools expect.

Written next to ``report.md`` by ``replay`` and ``render``, from ``report.json`` alone:

* ``results.xml``: JUnit XML. One ``<testsuite>`` per metamorphic relation (MR1 translation
  invariance, MR2 paraphrase invariance), one ``<testcase>`` per source → follow-up version, so CI
  systems show the relations as passed, failed or skipped tests.
* ``violations.jsonl``: one JSON object per violation, a risk stable in one version and absent
  from every run of the other, with where it was lost and whether it is in the ground truth.
* ``metrics.csv``: every headline number in long ("tidy") form, one row per scope and metric,
  for spreadsheets, pandas or LaTeX tables.
* ``properties.xml``: JUnit XML of the property verdicts. One ``<testsuite>`` per property, one
  ``<testcase>`` per comparison: FAIL is a failure, INCONCLUSIVE skipped, PASS passed.
* ``verification.json``: the verification report in a compact, versioned form: what was evaluated
  (mapper, catalogue, benchmark, runs), every property verdict with its main evidence, semantic
  validity, severity policy, counterfactual summary. For scripts and dashboards.
"""

from __future__ import annotations

import csv
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

RESULTS_XML = "results.xml"
PROPERTIES_XML = "properties.xml"
VERIFICATION_JSON = "verification.json"
VERIFICATION_VERSION = 1
VIOLATIONS_JSONL = "violations.jsonl"
METRICS_CSV = "metrics.csv"


def _mr_cases(result: dict[str, Any]) -> list[dict[str, Any]]:
    return list(result.get("metamorphic_relations") or [])


# ---- JUnit ---------------------------------------------------------------------------------------


def junit_xml(result: dict[str, Any]) -> str:
    """The metamorphic relations as JUnit XML."""
    mrs = _mr_cases(result)
    exp = result.get("experiment") or {}
    root = ET.Element("testsuites", name="asago-mt metamorphic relations")
    props = ET.SubElement(root, "properties")
    runs = exp.get("runs") or {}
    for name, value in (
        ("generated", exp.get("generated")),
        ("reference", (result.get("options") or {}).get("reference")),
        ("mapper_commits", ", ".join(str(m.get("commit")) for m in runs.get("mappers") or [])),
        ("catalogues", ", ".join(str(c.get("id")) for c in runs.get("catalogues") or [])),
        ("eval_mode", (exp.get("evaluation") or {}).get("mode")),
        ("violation", "a risk stable in one version and absent from every run of the other"),
    ):
        if value:
            ET.SubElement(props, "property", name=name, value=str(value))

    totals = {"tests": 0, "failures": 0, "skipped": 0}
    for mr_id in sorted({m["id"] for m in mrs}):
        cases = [m for m in mrs if m["id"] == mr_id]
        suite = ET.SubElement(root, "testsuite", name=f"{mr_id} {cases[0]['relation']}")
        counts = {"tests": len(cases), "failures": 0, "skipped": 0}
        for m in cases:
            tc = ET.SubElement(
                suite,
                "testcase",
                classname=f"asago_mt.{mr_id}.{m['intent']}",
                name=f"{m['source']} -> {m['follow_up']}",
            )
            detail = (
                f"{m['violations']} violations ({len(m['lost'])} lost, {len(m['gained'])} gained) of "
                f"{m['stable_union']} stable risks, violation rate {m['violation_rate']}; "
                f"chance-corrected agreement {m['agreement_chance_corrected']}; "
                f"ground-truth risks lost {len(m['gold_lost'])}; runs {m['runs'][0]} vs {m['runs'][1]}"
            )
            if m["status"] == "fail":
                counts["failures"] += 1
                el = ET.SubElement(tc, "failure", message=m["reason"], type="MetamorphicViolation")
                el.text = detail
            elif m["status"] == "skipped":
                counts["skipped"] += 1
                ET.SubElement(tc, "skipped", message=f"{m['reason']}. {detail}")
            else:
                ET.SubElement(tc, "system-out").text = f"{m['reason']}. {detail}"
        for k, v in counts.items():
            suite.set(k, str(v))
            totals[k] += v
        suite.set("errors", "0")
    for k, v in totals.items():
        root.set(k, str(v))
    root.set("errors", "0")
    ET.indent(root)
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n"


# ---- violations ----------------------------------------------------------------------------------


def violations(result: dict[str, Any]) -> list[dict[str, Any]]:
    """One record per violation of a metamorphic relation."""
    losses = result.get("consistent_losses") or []
    by_key = {(v["intent"], v["risk_id"], v["kept_in"], v["lost_in"]): v for v in losses}
    gold_risks = {g["risk_id"]: g for g in (result.get("gold") or {}).get("risks") or []}
    labels = result.get("stage_labels") or {}
    out: list[dict[str, Any]] = []
    for m in _mr_cases(result):
        for direction, rids, kept, lost in (
            ("lost", m["lost"], m["source"], m["follow_up"]),
            ("gained", m["gained"], m["follow_up"], m["source"]),
        ):
            for rid in rids:
                loss = by_key.get((m["intent"], rid, kept, lost)) or {}
                g = gold_risks.get(rid)
                out.append(
                    {
                        "relation": m["id"],
                        "relation_name": m["relation"],
                        "intent": m["intent"],
                        "source": m["source"],
                        "follow_up": m["follow_up"],
                        "source_case": m["source_case"],
                        "follow_up_case": m["follow_up_case"],
                        "risk_id": rid,
                        "risk_name": loss.get("risk_name"),
                        "direction": direction,  # lost: in the source only; gained: in the follow-up only
                        "kept_in": kept,
                        "kept_runs": loss.get("kept_runs"),
                        "missing_in": lost,
                        "missing_runs": loss.get("lost_runs"),
                        "stage": loss.get("stage"),
                        "stage_label": labels.get(loss.get("stage") or "", None),
                        "stages": loss.get("stages"),
                        "in_ground_truth": g is not None,
                        "ground_truth_verdict": g.get("verdict") if g else None,
                    }
                )
    return out


def violations_jsonl(result: dict[str, Any]) -> str:
    return "".join(json.dumps(v, ensure_ascii=False) + "\n" for v in violations(result))


# ---- metrics -------------------------------------------------------------------------------------

METRICS_HEADER = ["scope", "intent", "a", "b", "metric", "value"]


def metrics_rows(result: dict[str, Any]) -> list[list[Any]]:
    """Every headline number as (scope, intent, a, b, metric, value); empty fields where n/a."""
    rows: list[list[Any]] = []
    cons = result.get("consistency") or {}
    cross = cons.get("cross_lingual") or {}
    rerun = cons.get("rerun") or {}
    ref = (result.get("options") or {}).get("reference")

    def add(scope: str, metric: str, value: Any, a: str = "", b: str = "", intent: str = "") -> None:
        if value is not None and not isinstance(value, (dict, list)):
            rows.append([scope, intent, a, b, metric, value])

    add("overall", "rerun_agreement", rerun.get("mean"))
    add("overall", "rerun_agreement_chance_corrected", rerun.get("chance_corrected_mean"))
    add("overall", "reference_vs_other_languages", cross.get("reference_vs_others"), a=ref or "")
    add(
        "overall",
        "reference_vs_other_languages_chance_corrected",
        cross.get("reference_vs_others_chance_corrected"),
        a=ref or "",
    )
    add("overall", "consistency_index", cons.get("consistency_index"))
    add("overall", "all_language_pairs", cross.get("all_pairs"))

    for v, val in (rerun.get("by_language") or {}).items():
        add("version", "rerun_agreement", val, a=v)
    for row in result.get("per_intent") or []:
        per_version = (("risks_output_mean", "size"), ("chunks_mean", "chunks"), ("chars_per_chunk", "chars_per_chunk"))
        for metric, key in per_version:
            for v, val in (row.get(key) or {}).items():
                add("version", metric, val, a=v, intent=row["intent"])
    gold = result.get("gold") or {}
    for v, g in (gold.get("by_language") or {}).items():
        for metric in ("recall", "precision", "f1", "passes", "runs"):
            add("version", f"strict_{metric}", g.get(metric), a=v)
        lo = g.get("loose") or {}
        loose_metrics = (
            "recall",
            "precision",
            "f1",
            "on_topic",
            "recall_chance_corrected",
            "precision_chance_corrected",
        )
        for metric in loose_metrics:
            add("version", f"loose_{metric}", lo.get(metric), a=v)
        for metric in ("recall", "precision"):
            add("version", f"loose_{metric}_chance_level", (lo.get("chance") or {}).get(metric), a=v)
    for v, sig in ((result.get("localisation") or {}).get("retrieval_signals") or {}).items():
        add("version", "bm25_match_share", sig.get("bm25_match_share"), a=v)
        add("version", "median_embedding_distance", sig.get("median_embedding_distance"), a=v)

    for p in (cross.get("pairs") or {}).values():
        a, b = p["languages"]
        add("pair", "agreement", p.get("mean"), a=a, b=b)
        add("pair", "agreement_chance_corrected", p.get("chance_corrected_mean"), a=a, b=b)
        add("pair", "agreement_stable_sets", p.get("stable_mean"), a=a, b=b)
    for t in (result.get("statistics") or {}).get("language_pairs") or []:
        a, b = t["languages"]
        add("pair", "permutation_p_value", t.get("p_value"), a=a, b=b, intent=t["intent"])
        add("pair", "risks_differing_significantly", t.get("risks_significant"), a=a, b=b, intent=t["intent"])

    for m in _mr_cases(result):
        scope = f"relation:{m['id']}"
        for metric, value in (
            ("violations", m["violations"]),
            ("violations_lost", len(m["lost"])),
            ("violations_gained", len(m["gained"])),
            ("violation_rate", m["violation_rate"]),
            ("ground_truth_risks_lost", len(m["gold_lost"])),
            ("passed", {"pass": 1, "fail": 0}.get(m["status"])),
        ):
            add(scope, metric, value, a=m["source"], b=m["follow_up"], intent=m["intent"])

    shares = ((result.get("localisation") or {}).get("stage_attribution") or {}).get("pooled", {}).get("shares") or {}
    for stage, val in shares.items():
        add("loss_stage", f"share_{stage}", val)
    return rows


def metrics_csv(result: dict[str, Any]) -> str:
    import io

    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(METRICS_HEADER)
    w.writerows(metrics_rows(result))
    return buf.getvalue()


def properties_xml(result: dict[str, Any]) -> str:
    """JUnit XML of the property verdicts (FAIL: failure; INCONCLUSIVE: skipped)."""
    root = ET.Element("testsuites", name="asago-mt properties")
    results = (result.get("properties") or {}).get("results") or []
    for prop in sorted({r["property_id"] for r in results}):
        suite = ET.SubElement(root, "testsuite", name=prop)
        counts = {"tests": 0, "failures": 0, "skipped": 0}
        for r in (x for x in results if x["property_id"] == prop):
            counts["tests"] += 1
            tc = ET.SubElement(
                suite,
                "testcase",
                classname=f"asago_mt.properties.{prop}.{r['intent']}",
                name=f"{r['source']} -> {r['follow_up']}",
            )
            if r["verdict"] == "FAIL":
                counts["failures"] += 1
                ET.SubElement(tc, "failure", message="property violated", type="PropertyFAIL").text = r["reason"]
            elif r["verdict"] == "INCONCLUSIVE":
                counts["skipped"] += 1
                ET.SubElement(tc, "skipped", message=r["reason"][:500])
            else:
                ET.SubElement(tc, "system-out").text = r["reason"]
        for k, v in counts.items():
            suite.set(k, str(v))
    return ET.tostring(root, encoding="unicode")


def verification_json(result: dict[str, Any]) -> str:
    """The compact verification report (see the module docstring)."""
    props = result.get("properties") or {}
    inv = result.get("inventory") or {}
    prov = inv.get("provenance") or {}

    def summary(r: dict[str, Any]) -> dict[str, Any]:
        checks = {
            c["check"]: {k: c.get(k) for k in ("verdict", "estimate", "lower", "upper", "tolerance") if k in c}
            for c in r.get("checks") or []
        }
        out: dict[str, Any] = {
            "property": r["property_id"],
            "relation": r.get("relation"),
            "transformation": r.get("transformation"),
            "policy": r["intent"],
            "source": r["source"],
            "follow_up": r["follow_up"],
            "runs": r.get("runs"),
            "verdict": r["verdict"],
            "provisional": r.get("provisional") or [],
            "checks": checks,
        }
        if r.get("semantic_validity"):
            out["semantic_validity"] = r["semantic_validity"].get("status")
        if r.get("first_failing_stage") is not None or r.get("stages"):
            out["first_failing_stage"] = r.get("first_failing_stage")
        return out

    doc = {
        "verification_version": VERIFICATION_VERSION,
        "title": (result.get("options") or {}).get("title"),
        "generated": (result.get("experiment") or {}).get("generated"),
        "harness": (result.get("experiment") or {}).get("harness"),
        "evaluated": {
            "mapper_commits": prov.get("mapper_commits") or [],
            "catalogues": prov.get("catalogues") or [],
            "cases": sorted(inv.get("runs_per_case") or {}),
            "derived_cases": sorted(inv.get("derived_cases") or {}),
            "runs": sum((inv.get("runs_per_case") or {}).values()) + sum((inv.get("derived_cases") or {}).values()),
            "configuration": inv.get("config") or {},
        },
        "summary": props.get("summary") or {},
        "provisional": props.get("provisional"),
        "properties": [summary(r) for r in props.get("results") or []],
        "errors": props.get("errors") or [],
        "coverage": props.get("coverage") or {},
        "across_policies": {
            k: {x: v[x] for x in ("relation", "policies", "verdicts", "mean", "sd")}
            for k, v in (props.get("across_policies") or {}).items()
        },
        "semantic_validity": {k: v.get("status") for k, v in (props.get("semantic_validity") or {}).items()},
        "severity_policies": props.get("severity_policies") or {},
        "critical_failures": len(props.get("critical_failures") or []),
        "counterfactual": props.get("counterfactual"),
        "statement": (
            "Behavioural properties of the observed pipeline, verified under the stated statistical and "
            "semantic assumptions (see docs/verification-spec.md). This is not a formal verification of the "
            "mapper or of any language model in it."
        ),
    }
    return json.dumps(doc, indent=2, ensure_ascii=False)


def write_exports(result: dict[str, Any], out: Path) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    files = {
        RESULTS_XML: junit_xml(result),
        VIOLATIONS_JSONL: violations_jsonl(result),
        METRICS_CSV: metrics_csv(result),
    }
    if result.get("properties"):
        files[PROPERTIES_XML] = properties_xml(result)
        files[VERIFICATION_JSON] = verification_json(result)
    for name, text in files.items():
        (out / name).write_text(text, encoding="utf-8")
    return [out / n for n in files]
