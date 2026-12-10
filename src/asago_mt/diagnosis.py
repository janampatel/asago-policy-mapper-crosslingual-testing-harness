"""Counterfactual diagnosis by section swap: does a translated section cause a lost risk?

The analysis observes *where* a lost risk disappears (the first pipeline stage, from the
traces) and *which* source sections produced it (from chunk attribution). Neither is a cause.
A counterfactual intervention changes one thing and runs the mapper again:

    follow-up version with section U replaced by the source version's section U

If a risk the follow-up lost comes back in every run of that hybrid document, the follow-up's
version of U is a cause of the loss: everything else, including the rest of the follow-up text,
the mapper and its configuration, was the same. If it does not come back, U's wording alone
does not explain the loss (the rest of the document, chunking or context matter too).

:func:`plan` writes one hybrid document and case per (follow-up version, set of source sections
that produced the lost risks); the runner runs them like any case; :func:`evaluate` reads those
runs and states, per lost risk, whether it was restored.
"""

from __future__ import annotations

import hashlib
from collections import defaultdict
from pathlib import Path
from typing import Any

import yaml

from asago_mt.adapters.policy_mapper import RunTrace
from asago_mt.schema import Case, sha256_text
from asago_mt.sections import attribute, swap


def _aligned(a: str, b: str) -> bool:
    """Same number of lines and headings on the same lines: sections can be swapped."""
    import re

    la, lb = a.split("\n"), b.split("\n")
    head = re.compile(r"^#+\s")
    return len(la) == len(lb) and all(bool(head.match(x)) == bool(head.match(y)) for x, y in zip(la, lb, strict=True))


def plan(
    report: dict[str, Any],
    cases: dict[str, Case],
    runs: dict[str, list[RunTrace]],
    out_dir: Path,
    *,
    risks: str = "critical",
) -> list[dict[str, Any]]:
    """Write the section-swap documents and cases for the lost risks of a report.

    ``risks``: ``critical`` (the report's critical failures) or ``all`` (every risk stable in the
    source and absent from every follow-up run, from the metamorphic relations). Only follow-up
    versions line-aligned with their source can be swapped; the others are skipped.
    """
    by_version = {c.version: cid for cid, c in cases.items()}
    lost: list[tuple[str, str, str]] = []  # (source version, follow-up version, risk)
    if risks == "critical":
        for f in (report.get("properties") or {}).get("critical_failures") or []:
            lost.append((f["source"], f["follow_up"], f["risk_id"]))
    else:
        for m in report.get("metamorphic_relations") or []:
            lost += [(m["source"], m["follow_up"], r) for r in m.get("lost") or []]
    texts = {cid: c.text_path.read_text(encoding="utf-8") for cid, c in cases.items()}
    groups: dict[tuple[str, str, frozenset[str]], list[str]] = defaultdict(list)
    skipped: list[dict[str, Any]] = []
    for src_v, fol_v, rid in sorted(set(lost)):
        src_c, fol_c = by_version.get(src_v), by_version.get(fol_v)
        if src_c is None or fol_c is None or not runs.get(src_c):
            continue
        if not _aligned(texts[src_c], texts[fol_c]):
            skipped.append({"follow_up": fol_v, "risk_id": rid, "reason": "sections not line-aligned with the source"})
            continue
        units: set[str] = set()
        for r in runs[src_c]:
            units |= attribute(r, texts[src_c], texts[src_c]).get(rid, set())
        if not units:
            skipped.append({"follow_up": fol_v, "risk_id": rid, "reason": "no source section accepted it"})
            continue
        groups[(src_c, fol_c, frozenset(units))].append(rid)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "text").mkdir(exist_ok=True)
    (out_dir / "cases").mkdir(exist_ok=True)
    interventions: list[dict[str, Any]] = []
    for (src_c, fol_c, unit_set), rids in sorted(groups.items(), key=lambda kv: (kv[0][1], sorted(kv[0][2]))):
        hybrid = swap(texts[fol_c], texts[src_c], unit_set)
        tag = hashlib.sha256("|".join(sorted(unit_set)).encode()).hexdigest()[:8]
        cid = f"{fol_c}--swap-{tag}"
        path = out_dir / "text" / f"{cid}.md"
        path.write_text(hybrid, encoding="utf-8")
        fol = cases[fol_c]
        case = {
            "case": cid,
            "intent": cid,
            "context": {"language": fol.language, "extra": {"document": f"{fol.intent} section swap"}},
            "text": f"../text/{cid}.md",
            "text_sha256": sha256_text(hybrid),
            "provenance": {
                "method": "section swap (counterfactual)",
                "target": fol_c,
                "donor": src_c,
                "units": ", ".join(sorted(unit_set)),
            },
        }
        (out_dir / "cases" / f"{cid}.yaml").write_text(yaml.safe_dump(case, sort_keys=False, allow_unicode=True))
        interventions.append(
            {
                "case": cid,
                "intent": fol.intent,
                "source_case": src_c,
                "follow_up_case": fol_c,
                "source": cases[src_c].version,
                "follow_up": fol.version,
                "units": sorted(unit_set),
                "risks": sorted(set(rids)),
                "text_sha256": sha256_text(hybrid),
            }
        )
    (out_dir / "plan.yaml").write_text(
        yaml.safe_dump({"interventions": interventions, "skipped": skipped}, sort_keys=False, allow_unicode=True)
    )
    return interventions


def evaluate(
    plan_data: dict[str, Any], runs: dict[str, list[RunTrace]], follow_runs: dict[str, list[RunTrace]]
) -> dict[str, Any]:
    """For each intervention and lost risk: restored in every hybrid run, in some, or in none.

    ``runs``: the hybrid runs, by intervention case. ``follow_runs``: the original follow-up's
    runs, by case, to report side effects (risks the swap added or removed besides the target).
    """
    results: list[dict[str, Any]] = []
    for iv in plan_data.get("interventions") or []:
        rs = runs.get(iv["case"]) or []
        base = follow_runs.get(iv["follow_up_case"]) or []
        base_any = frozenset().union(*(r.final_ids for r in base)) if base else frozenset()
        hyb_all = frozenset.intersection(*(r.final_ids for r in rs)) if rs else frozenset()
        hyb_any = frozenset().union(*(r.final_ids for r in rs)) if rs else frozenset()
        for rid in iv["risks"]:
            k = sum(rid in r.final_ids for r in rs)
            if not rs:
                verdict, reason = "not run", "the intervention has no runs yet"
            elif k == len(rs):
                verdict = "restored"
                reason = (
                    f"swapping in the {iv['source']} text of {', '.join(iv['units'])} brings it back in every run: "
                    f"the {iv['follow_up']} wording of that text causes the loss"
                )
            elif k:
                verdict, reason = "partly restored", f"back in {k} of {len(rs)} runs"
            else:
                verdict = "not restored"
                reason = (
                    f"still absent after swapping in the {iv['source']} text of {', '.join(iv['units'])}: "
                    "that wording alone does not explain the loss"
                )
            results.append(
                {
                    "case": iv["case"],
                    "intent": iv["intent"],
                    "source": iv["source"],
                    "follow_up": iv["follow_up"],
                    "risk_id": rid,
                    "units": iv["units"],
                    "runs": len(rs),
                    "restored_runs": k,
                    "verdict": verdict,
                    "reason": reason,
                }
            )
        if rs:
            iv["side_effects"] = {
                "gained": sorted(hyb_all - base_any - set(iv["risks"])),
                "lost": sorted(base_any - hyb_any),
            }
    counts: dict[str, int] = defaultdict(int)
    for r in results:
        counts[r["verdict"]] += 1
    return {
        "method": "section swap: the follow-up version with the listed sections replaced by the source version's",
        "results": results,
        "interventions": plan_data.get("interventions") or [],
        "skipped": plan_data.get("skipped") or [],
        "summary": dict(counts),
    }
