"""The report of one evaluation, in Markdown (``report.json`` → ``report.md``).

``report.md`` is the overview to read first or pass on; ``detailed_results.md`` (``report.py``)
holds every detail. ``report.md`` is written to convert cleanly to PDF or Word
(e.g. ``pandoc report.md -o report.pdf``): a YAML
title block, numbered sections, and plain pipe tables only (no HTML, no images).

1. **Summary**: headline numbers, key findings written from the numbers, and caveats.
2. **Experiment setup**: the policy and how each language version was made, the mapper and its
   pipeline settings, the runs, and the evaluation settings.
3. **Results**: consistency across languages, where differing risks were lost, correctness
   against the ground truth (strict and, if computed, loose).
4. **Appendices**: glossary of the measures, the full pipeline configuration, per-run scores.

Everything comes from ``report.json``; nothing is recomputed here.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from pathlib import Path
from typing import Any

# ---- formatting ---------------------------------------------------------------------------------


def _cell(x: Any) -> str:
    """One table cell: no line breaks or pipes, which would break a pipe table."""
    return " ".join(str(x).split()).replace("|", "\\|")


def _table(header: Sequence[str], rows: Sequence[Sequence[Any]], align: str = "") -> list[str]:
    """A pipe table; ``align`` gives one of l/r per column (default: first left, rest right)."""
    align = align or "l" + "r" * (len(header) - 1)
    rule = ["---:" if a == "r" else ":---" for a in align]
    out = ["| " + " | ".join(_cell(h) for h in header) + " |", "|" + "|".join(rule) + "|"]
    out += ["| " + " | ".join(_cell(c) for c in row) + " |" for row in rows]
    return out + [""]


def _kv(pairs: Sequence[tuple[str, Any]]) -> list[str]:
    rows = [[f"**{k}**", v] for k, v in pairs if v not in (None, "", [], {})]
    return _table(["Item", "Value"], rows, "ll")


def _f(x: Any, nd: int = 2) -> str:
    if x is None:
        return "–"
    if isinstance(x, bool):
        return "yes" if x else "no"
    if isinstance(x, float):
        return f"{x:.{nd}f}"
    return str(x)


def _raw(x: Any) -> str:
    """A setting exactly as recorded (no rounding)."""
    return "–" if x is None else ("yes" if x is True else "no" if x is False else str(x))


def _pm(m: Any, sd: Any) -> str:
    return _f(m) if sd is None else f"{_f(m)} ± {_f(sd)}"


def _pct(x: Any) -> str:
    return "–" if x is None else f"{100 * x:.0f}%"


def _short(sha: Any) -> str:
    return str(sha)[:12] if sha else "–"


def _secs(x: Any) -> str:
    if x is None:
        return "–"
    x = float(x)
    if x < 90:
        return f"{x:.0f} s"
    if x < 5400:
        return f"{x / 60:.0f} min"
    return f"{x / 3600:.1f} h"


def _stage(labels: dict[str, str], key: str | None) -> str:
    return labels.get(key, key).split(" ", 1)[-1].lower() if key else "?"


def _yaml_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


# ---- findings written from the numbers ----------------------------------------------------------


def _lang_list(xs: Sequence[tuple[str, float]], nd: int = 2) -> str:
    return ", ".join(f"{lang.upper()} {v:.{nd}f}" for lang, v in xs)


def key_findings(r: dict[str, Any]) -> list[str]:
    out: list[str] = []
    cons = r["consistency"]
    cross, rerun = cons["cross_lingual"], cons["rerun"]
    ref = r["options"]["reference"]
    rvo, rvo_cc = cross.get("reference_vs_others"), cross.get("reference_vs_others_chance_corrected")
    if rvo is not None:
        s = f"**Cross-lingual agreement (CLA).** The other language versions agree with `{ref}` at Jaccard {rvo:.2f}"
        if rvo_cc is not None:
            s += f" ({rvo_cc:.2f} chance-corrected)"
        if rerun.get("mean") is not None:
            s += f"; rerun agreement (RA), the same text run again, is {rerun['mean']:.2f}."
            if rerun["mean"] - rvo > 0.05:
                s += " The gap is what translation costs beyond run-to-run noise."
        else:
            s += "; rerun agreement was not measured (one run per language), so noise cannot be separated out."
        out.append(s)
    variants = {v: p.get("chance_corrected_mean") for v, p in (cross.get("reference_vs_variants") or {}).items()}
    variants = {v: x for v, x in variants.items() if x is not None}
    if variants and rvo_cc is not None:
        vals = ", ".join(f"`{v}` {x:.2f}" for v, x in variants.items())
        msg = (
            f"**Paraphrase control.** Same-language variants of `{ref}` agree with it at {vals} "
            f"(chance-corrected), against {rvo_cc:.2f} for other languages."
        )
        if rvo_cc < 1.0:
            # Of the agreement a translation loses (from 1.0 = identical), how much does a paraphrase lose too?
            ratios = ", ".join(f"`{v}` {max(0.0, 1.0 - x) / (1.0 - rvo_cc):.0%}" for v, x in variants.items())
            msg += (
                " Measured from identical output, each loses this share of the agreement a translation loses: "
                f"{ratios}. That share of the cross-lingual disagreement can come from rewording alone."
            )
        out.append(msg)
    pairs = cross.get("pairs") or {}
    cc_pairs = [  # language pairs only; same-language variants have their own finding
        (k, v.get("chance_corrected_mean"))
        for k, v in pairs.items()
        if v.get("chance_corrected_mean") is not None
        and v["languages"][0].split("/")[0] != v["languages"][1].split("/")[0]
    ]
    if cc_pairs:
        lo = min(cc_pairs, key=lambda kv: kv[1])
        hi = max(cc_pairs, key=lambda kv: kv[1])
        out.append(
            f"**CLA by language pair.** Closest: {hi[0].replace('-', '–')} ({hi[1]:.2f} chance-corrected); "
            f"furthest apart: {lo[0].replace('-', '–')} ({lo[1]:.2f})."
        )
    lp = (r.get("statistics") or {}).get("language_pairs") or []
    if lp:
        verdicts: dict[str, int] = {}
        for x in lp:
            verdicts[x["verdict"]] = verdicts.get(x["verdict"], 0) + 1
        parts = [f"{n} × {v}" for v, n in sorted(verdicts.items(), key=lambda kv: -kv[1])]
        sig = sum(x.get("risks_significant") or 0 for x in lp)
        out.append(
            f"**Statistical tests** (permutation test per language pair): {'; '.join(parts)}. "
            f"Risks whose presence differs significantly between languages after correction: {sig}."
        )
    att = ((r.get("localisation") or {}).get("stage_attribution") or {}).get("pooled") or {}
    if att.get("total"):
        labels = r.get("stage_labels") or {}
        top = sorted(att["shares"].items(), key=lambda kv: -kv[1])[:3]
        out.append(
            f"**Loss stage.** Of {att['total']} risk losses between languages, "
            + ", ".join(f"{_pct(v)} at {_stage(labels, k)}" for k, v in top)
            + "."
        )
    gold = r.get("gold") or {}
    by = gold.get("by_language") or {}
    if by:
        rec = sorted(((lang, v["recall"]) for lang, v in by.items()), key=lambda kv: -kv[1])
        prec = sorted(((lang, v["precision"]) for lang, v in by.items()), key=lambda kv: -kv[1])
        th = gold.get("thresholds") or {}
        passes = sum(v["passes"] for v in by.values())
        runs = sum(v["runs"] for v in by.values())
        out.append(
            "**Ground-truth recall and precision (strict, upstream scoring).** "
            f"Recall {_lang_list(rec)}; precision {_lang_list(prec)}. "
            f"{passes} of {runs} runs pass (recall ≥ {th.get('recall')}, precision ≥ {th.get('precision')})."
        )
        loose = [(lang, v["loose"].get("recall_chance_corrected")) for lang, v in by.items() if v.get("loose")]
        loose = [(lang, x) for lang, x in loose if x is not None]
        if loose:
            loose.sort(key=lambda kv: -kv[1])
            out.append(
                "**Ground-truth recall (loose, close risks count).** Chance-corrected loose recall "
                f"{_lang_list(loose)} (0 = no better than a random output of the same size)."
            )
        risks = gold.get("risks") or []
        lost = sum(1 for g in risks if g["verdict"] == "lost in translation")
        if risks:
            s = (
                f"**Lost in translation.** {lost} of {len(risks)} ground-truth risks are found in `{ref}` "
                "but missed in another version"
            )
            var_versions = list(cross.get("reference_vs_variants") or {})
            if var_versions:
                in_para = sum(
                    1
                    for g in risks
                    if (g["found"].get(ref) or 0) >= 0.5 and any((g["found"].get(v) or 0) < 0.5 for v in var_versions)
                )
                s += f" ({in_para} of them also, or only, in a same-language paraphrase)"
            if any("loose_verdict" in g for g in risks):
                lost_l = sum(1 for g in risks if g.get("loose_verdict") == "lost in translation")
                s += f"; {lost_l} when close risks count"
            out.append(s + ".")
    ret = (r.get("localisation") or {}).get("retention") or {}
    gaps = [(k, v.get("final_gap_points")) for k, v in ret.items() if v.get("final_gap_points") is not None]
    if gaps:
        worst = min(gaps, key=lambda kv: kv[1])
        out.append(
            f"**Retention.** `{worst[0]}` keeps {_pct(ret[worst[0]]['final'])} of the reference language's risks, "
            f"{abs(worst[1]):.0f} points fewer than a rerun of the reference itself."
        )
    return out


def _warnings_plain(r: dict[str, Any]) -> list[str]:
    from asago_mt.report import _warnings

    missing = (r.get("inventory") or {}).get("missing_cases") or []
    out = []
    for w in _warnings(r, missing):
        w = re.sub(r"^[-*>\s]+", "", w.strip()).replace("⚠", "").strip()
        if w:
            out.append(w)
    return out


# ---- sections -----------------------------------------------------------------------------------


_STATUS = {"pass": "passed", "fail": "failed", "skipped": "skipped"}


def relations_table(r: dict[str, Any], heading: str = "###") -> list[str]:
    """The metamorphic relations in standard testing terms: one row per source → follow-up version."""
    mrs = r.get("metamorphic_relations") or []
    if not mrs:
        return []
    multi = len({m["intent"] for m in mrs}) > 1
    rows = []
    for m in mrs:
        rows.append(
            [
                f"{m['id']} {m['relation']}",
                (f"{m['intent']}: " if multi else "") + f"`{m['source']}` → `{m['follow_up']}`",
                f"{m['violations']} ({len(m['lost'])} / {len(m['gained'])})",
                f"{100 * m['violation_rate']:.0f}%",
                _f(m["agreement_chance_corrected"]),
                len(m["gold_lost"]),
                f"{_STATUS.get(m['status'], m['status'])}: {m['reason']}",
            ]
        )
    md = [
        f"{heading} Metamorphic relations",
        "",
        "Each follow-up version should yield the same risks as the source version. A *violation* is a risk "
        "stable in one version and absent from every run of the other (lost: only in the source; gained: only "
        "in the follow-up); the *violation rate* divides them by the risks stable in either version. Also in "
        "`results.xml` (JUnit), `violations.jsonl` (one line per violation) and `metrics.csv`.",
        "",
    ]
    md += _table(
        [
            "Relation",
            "Source → follow-up",
            "Violations (lost / gained)",
            "Violation rate",
            "Agreement, chance-corrected",
            "Ground-truth risks lost",
            "Result",
        ],
        rows,
        "llrrrrl",
    )
    return md


def _ci(e: dict[str, Any] | None) -> str:
    """``estimate [lower, upper]`` of an interval dict from ``report.json``."""
    if not e or e.get("estimate") is None:
        return "–"
    if e.get("lower") is None:
        return _f(e["estimate"], 3)
    return f"{_f(e['estimate'], 3)} [{_f(e['lower'], 3)}, {_f(e['upper'], 3)}]"


def _main_check(x: dict[str, Any]) -> dict[str, Any] | None:
    """The check whose interval the table shows: agreement drop, else containment drop, else outside scope."""
    for name in ("jaccard_drop", "containment_drop", "outside_scope_invariance"):
        found: dict[str, Any] | None = next((c for c in x["checks"] if c["check"] == name), None)
        if found is not None:
            return found
    return None


def _stage_cell(stages: list[dict[str, Any]], name: str) -> str:
    st: dict[str, Any] = next((s for s in stages if s["stage"] == name), {})
    if not st:
        return "–"
    if st.get("applicable") and st.get("verdict"):
        return f"{st['verdict']} ({_f(st.get('estimate'), 2)})"
    return "n/a"


def properties_table(r: dict[str, Any], heading: str = "###") -> list[str]:
    """The declared properties and their verdicts: one row per (property, source → follow-up)."""
    props = r.get("properties") or {}
    results = props.get("results") or []
    if not results and not props.get("errors"):
        return []
    multi = len({x["intent"] for x in results}) > 1
    rows = []
    for x in results:
        main = _main_check(x)
        level = (main or {}).get("confidence_level")
        effect = next((c for c in x["checks"] if c["check"] == "expected_effect"), None)
        crit = next((c for c in x["checks"] if c["check"] == "critical_recall"), None)
        crit_cell = "–"
        if (((x.get("evidence") or {}).get("severity") or {}).get("policy") or {}).get("uniform"):
            crit_cell = "n/a (uniform)"
        if crit is not None:
            crit_cell = (crit.get("verdict") or "not evaluated") + (
                f" ({_f(crit.get('estimate'), 2)})" if crit.get("estimate") is not None else ""
            )
        rows.append(
            [
                x["property_id"],
                x.get("relation", "invariant"),
                (f"{x['intent']}: " if multi else "") + f"`{x['source']}` → `{x['follow_up']}`",
                f"{x['runs'][0]} / {x['runs'][1]}" + (" (identical reruns)" if x["deterministic"] else ""),
                (_ci(main) + (f" at {level:.0%}" if level and main and main.get("lower") is not None else ""))
                if main
                else "–",
                _f((main or {}).get("tolerance")),
                (effect or {}).get("verdict")
                or ("not checked" if x.get("relation", "invariant") != "invariant" else "–"),
                crit_cell,
                f"**{x['verdict']}**" + (" (provisional)" if x.get("provisional") else ""),
                x["reason"],
            ]
        )
    md = [
        f"{heading} Property verification",
        "",
        "Each property is decided against its declared tolerance, not by a significance test. For invariance, "
        "ΔJ = J_rerun − J_cross is how much less the follow-up agrees with the source than reruns agree with "
        "themselves; the property requires ΔJ ≤ ε. For a superset or subset, ΔR is how much less the contained "
        "version's risks are retained by the other version than by its own reruns. **PASS**: the whole "
        "confidence interval lies at or below the tolerance. **FAIL**: it lies above. **INCONCLUSIVE**: it "
        "contains the tolerance, or there are too few runs to decide. Identical reruns are treated as "
        "deterministic and decided exactly. *Effect* is the sensitivity check of a meaning-changing relation: did "
        "the expected risks appear or disappear? *Critical recall* is the share of the source's critical risks "
        "the follow-up keeps, decided on its own against the severity policy's requirement. The *Result* column "
        "of the metamorphic relations table is, for MR1–MR5, the earlier rerun-noise test, kept for comparison; "
        "a non-significant test is not evidence that the versions agree.",
        "",
    ]
    for domain, pol in (props.get("severity_policies") or {}).items():
        if pol.get("uniform"):
            md += [
                f"Severity: no policy for {', '.join(f'*{d}*' for d in pol.get('applies_to') or [])}; every risk "
                "is treated equally (uniform fallback), so critical recall is not checked there and risk "
                "preservation rests on ΔJ / ΔR alone.",
                "",
            ]
            continue
        md += [
            f"Severity: policy `{pol['id']}` for domain *{domain}* ({pol['author']})"
            + (
                "."
                if pol["reviewed"]
                else "; **not reviewed by a person**, so every verdict that uses it is provisional."
            ),
            "",
        ]
    if rows:
        md += _table(
            [
                "Property",
                "Relation",
                "Source → follow-up",
                "Runs",
                "ΔJ or ΔR [CI]",
                "Tolerance",
                "Effect",
                "Critical recall",
                "Verdict",
                "Reason",
            ],
            rows,
            "lllrrrllll",
        )
    sv = props.get("semantic_validity") or {}
    if sv:
        md += [
            "**Semantic validity.** A relation can only be tested if the follow-up text really stands in it: a "
            "translation must mean the same, a deletion must change only the deleted lines. Each version's "
            "clause-by-clause review gives its status: *validated* (by a person, or by construction for generated "
            "versions), *model_reviewed* (by a model only: verdicts provisional), *unreviewed*, *partial*, "
            "*uncertain*, or *invalid* (an open major difference: verdicts INCONCLUSIVE).",
            "",
        ]
        md += _table(
            ["Version", "against", "status", "review by", "clauses aligned / added / deleted", "labels", "open"],
            [
                [
                    f"`{ver}`",
                    f"`{v.get('source')}`",
                    f"**{v['status']}**" + (" (stale)" if v.get("stale") else ""),
                    v.get("reviewer_kind") or "–",
                    f"{v.get('aligned', '–')} / {v.get('added', '–')} / {v.get('deleted', '–')}",
                    ", ".join(f"{k.replace('_', ' ')} {n}" for k, n in (v.get("counts") or {}).items()) or "–",
                    len(v.get("open") or []),
                ]
                for ver, v in sv.items()
            ],
            "llllrll",
        )
    across = props.get("across_policies") or {}
    if across:
        n_pol = max(a["policies"] for a in across.values())
        md += [
            f"**Across policies.** {n_pol} policies; each property is summarised per policy first (a policy "
            "FAILs if any of its comparisons does; its statistic is the mean over them), then across policies. "
            "The interval resamples policies, not runs or versions.",
            "",
        ]
        md += _table(
            ["Property", "Relation", "Policies", "PASS / FAIL / INCONCLUSIVE", "mean ΔJ or ΔR [CI]", "sd", "range"],
            [
                [
                    prop,
                    a["relation"],
                    a["policies"],
                    f"{a['verdicts']['PASS']} / {a['verdicts']['FAIL']} / {a['verdicts']['INCONCLUSIVE']}",
                    _ci(a["mean"]),
                    _f(a["sd"], 3),
                    f"{_f(a['min'], 3)} – {_f(a['max'], 3)}",
                ]
                for prop, a in across.items()
            ],
            "llrlrrl",
        )
        policies = sorted({p["policy"] for a in across.values() for p in a["per_policy"]})
        cell = {(prop, p["policy"]): p for prop, a in across.items() for p in a["per_policy"]}
        md += _table(
            ["Property", *policies],
            [
                [prop]
                + [
                    f"{c['verdict']} ({_f(c['statistic'], 2)})" if (c := cell.get((prop, pol))) else "–"
                    for pol in policies
                ]
                for prop in across
            ],
            "l" * (len(policies) + 1),
        )
    staged = [x for x in results if x.get("stages")]
    if staged:
        names = ("chunking", "retrieval", "judge", "grounding", "final")
        md += [
            "**Stage-level properties.** The invariance property checked on each pipeline stage's output (judge and "
            "grounding: given the candidates both runs had). The first failing stage is where the property is first "
            "observed to break; *n/a*: the stage did not run.",
            "",
        ]
        md += _table(
            ["Pair", *names, "first failing stage"],
            [
                [f"`{x['source']}` → `{x['follow_up']}`"]
                + [_stage_cell(x["stages"], n) for n in names]
                + [x.get("first_failing_stage") or "–"]
                for x in staged
            ],
            "l" + "l" * (len(names) + 1),
        )
    for cov in (props.get("coverage") or {}).values():
        if cov.get("warning"):
            md += [f"**Sensitivity not tested.** {cov['warning'][0].upper()}{cov['warning'][1:]}.", ""]
    for x in results:
        for n in x.get("notes") or []:
            md += [f"- `{x['property_id']}` `{x['source']}` → `{x['follow_up']}`: {n}."]
    for e in props.get("errors") or []:
        md += [
            f"- Not evaluated, configuration error: {e.get('property_id') or e['follow_up_case']} "
            f"(`{e['source']}` → `{e['follow_up']}`): {e['reason']}."
        ]
    for e in props.get("missing_runs") or []:
        md += [f"- No runs yet for the {e['relation']} relation `{e['source']}` → `{e['follow_up']}`."]
    if md[-1] != "":
        md += [""]
    return md


def _summary(r: dict[str, Any]) -> list[str]:
    exp = r.get("experiment") or {}
    inv = r["inventory"]
    cons = r["consistency"]
    cross = cons["cross_lingual"]
    gold = r.get("gold") or {}
    by = gold.get("by_language") or {}

    rows = [
        ["Chance-corrected cross-lingual agreement (CLA)", _f(cross.get("reference_vs_others_chance_corrected"))],
        *[
            [f"Chance-corrected agreement with the same-language variant `{v}`", _f(p["chance_corrected_mean"])]
            for v, p in (cross.get("reference_vs_variants") or {}).items()
        ],
        [
            "Rerun agreement (RA), the same text run again",
            _f(cons["rerun"]["mean"]) if cons["rerun"].get("mean") is not None else "not measured (1 run)",
        ],
    ]
    if by:
        rec = [v["recall"] for v in by.values()]
        prec = [v["precision"] for v in by.values()]
        rows.append(["Ground-truth recall, lowest–highest language", f"{min(rec):.2f}–{max(rec):.2f}"])
        rows.append(["Ground-truth precision, lowest–highest language", f"{min(prec):.2f}–{max(prec):.2f}"])
        risks = gold.get("risks") or []
        if risks:
            lost = sum(1 for g in risks if g["verdict"] == "lost in translation")
            rows.append(["Ground-truth risks lost in translation", f"{lost} of {len(risks)}"])
    runs = exp.get("runs") or {}
    md = ["## Summary", ""]
    md += [
        f"Languages {', '.join(f'`{x}`' for x in inv['languages'])} (reference `{r['options']['reference']}`), "
        f"{inv['runs']} runs"
        + (
            ", mapper " + ", ".join(f"`{_short(m['commit'])}`" for m in runs.get("mappers") or [])
            if runs.get("mappers")
            else ""
        )
        + f", {(exp.get('evaluation') or {}).get('mode', 'strict')} evaluation.",
        "",
    ]
    md += _table(["Headline", "Value"], rows)
    md += relations_table(r)
    md += properties_table(r)
    md += ["### Key findings", ""]
    md += [f"- {x}" for x in key_findings(r)] + [""]
    warns = _warnings_plain(r)
    if warns:
        md += ["### Read with care", ""] + [f"- {w}" for w in warns] + [""]
    md += [
        "*How to read this report:* agreement scores are Jaccard overlaps of the risk sets the mapper outputs "
        "(1 = identical, 0 = disjoint); chance-corrected scores subtract what two random sets of the same sizes "
        "would share. The glossary is in Appendix A. `detailed_results.md` has every table and every risk in full; "
        "`report.json` holds every number.",
        "",
    ]
    return md


def _setup(r: dict[str, Any]) -> list[str]:
    exp = r.get("experiment") or {}
    inv = r["inventory"]
    md = ["## 1. Experiment setup", ""]

    for intent, p in (exp.get("policies") or {}).items():
        gt = p.get("ground_truth") or {}
        md += [f"### 1.1 Policy: {intent}", ""]
        md += _kv(
            [
                ("Policy", p.get("title")),
                ("Source document", f"`{p['document']}`" if p.get("document") else None),
                ("Why this policy", p.get("picked")),
                ("Known gaps", p.get("known_gaps")),
                ("Language versions", ", ".join(p.get("languages") or [])),
                (
                    "Ground truth",
                    f"{gt['risks']} risks"
                    + (" (placeholder labels)" if gt.get("placeholder") else "")
                    + (f", from `{Path(gt['source']).name}`" if gt.get("source") else "")
                    + "; the same ground truth applies to every language version"
                    if gt
                    else None,
                ),
            ]
        )

    cases = exp.get("cases") or {}
    order = {lang: i for i, lang in enumerate(inv["languages"])}
    ordered = sorted(cases.values(), key=lambda c: (order.get(c["language"], 99), c["language"]))
    if cases:
        md += ["### 1.2 Language versions", ""]
        rows = []
        for c in ordered:
            made = c.get("method") or "–"
            if c.get("translator"):
                made += f" — {c['translator']}"
            if c.get("date"):
                made += f", {c['date']}"
            rows.append(
                [
                    f"`{c['language']}`",
                    made,
                    c.get("reviewed") or ("original" if c.get("method") == "conversion" else "–"),
                    f"{c['characters']:,}",
                    c["lines"],
                    f"`{c['text_sha256']}`",
                ]
            )
        md += _table(["Lang", "How the text was made", "Review", "Chars", "Lines", "Text hash"], rows, "lllrrl")

    md += ["### 1.3 Mapper and pipeline", ""]
    runs = exp.get("runs") or {}
    cfg = inv.get("config") or {}
    stages = inv.get("stages_run") or {}
    prov = inv.get("provenance") or {}

    def cat_txt(c: dict[str, Any]) -> str:
        extra = [x for x in (c.get("source"), f"ai-atlas-nexus {c.get('ai_atlas_nexus')}") if x and "None" not in x]
        return f"`{c['id']}`" + (f" ({', '.join(extra)})" if extra else "")

    md += _kv(
        [
            (
                "Mapper",
                "; ".join(
                    f"asago-policy-mapper {m['version']} @ `{_short(m['commit'])}`"
                    + (" (uncommitted changes)" if m.get("dirty") else "")
                    for m in runs.get("mappers") or []
                ),
            ),
            ("Risk catalogue", "; ".join(cat_txt(c) for c in runs.get("catalogues") or [])),
            ("LLM", ", ".join(inv.get("models") or [])),
            ("Stages", ", ".join(f"{k.replace('_', ' ')} {'on' if v else 'off'}" for k, v in stages.items())),
            ("Bi-encoder (retrieval)", f"`{cfg['bi_encoder_model']}`" if cfg.get("bi_encoder_model") else None),
            (
                "Cross-encoder (re-ranking)",
                (f"`{cfg.get('cross_encoder_model')}`" if cfg.get("use_cross_encoder") else "off")
                if "use_cross_encoder" in cfg
                else None,
            ),
            ("Chunk size", f"{cfg['chunk_max_tokens']} tokens" if cfg.get("chunk_max_tokens") else None),
            ("Mapper arguments", "; ".join(f"`{a}`" for a in runs.get("mapper_args") or [] if a)),
            ("Environment overrides", "; ".join(f"`{e}`" for e in runs.get("env") or [])),
            ("Run configuration", ", ".join(runs.get("config_names") or [])),
            ("Trace format", ", ".join(runs.get("trace_versions") or [])),
            (
                "Configurations",
                f"{inv.get('configurations')} distinct"
                + (
                    f"; differing in {', '.join(f'`{k}`' for k in inv['config_differences'])}"
                    if inv.get("config_differences")
                    else ""
                ),
            ),
        ]
    )
    md += ["The full pipeline configuration is in Appendix B.", ""]

    md += ["### 1.4 Runs", ""]
    if cases:
        rows = [
            [
                f"`{c['language']}`",
                c["runs"],
                _f(c.get("chunks_mean"), 1),
                _f(c.get("final_risks_mean"), 1),
                _secs(c.get("seconds_mean")),
                (c.get("started") or "–")[:16].replace("T", " "),
            ]
            for c in ordered
        ]
        md += _table(
            ["Lang", "Runs", "Chunks (mean)", "Risks output (mean)", "Time per run", "First started (UTC)"], rows
        )
    tok = prov.get("token_usage") or {}
    md += _kv(
        [
            ("Runs in total", f"{runs.get('total', inv['runs'])} ({runs.get('with_record', 0)} with a run record)"),
            ("Mapper time in total", _secs(prov.get("seconds")) if prov.get("seconds") else None),
            (
                "LLM tokens",
                f"{tok.get('total_tokens', 0):,} ({tok.get('prompt_tokens', 0):,} prompt, "
                f"{tok.get('completion_tokens', 0):,} completion; {tok.get('calls', 0):,} calls)"
                if tok
                else None,
            ),
            ("Cost", f"{prov['cost']:.2f} {prov.get('currency') or ''}" if prov.get("cost") is not None else None),
            (
                "Run period",
                f"{(runs.get('first_started') or '')[:16].replace('T', ' ')} – "
                f"{(runs.get('last_started') or '')[:16].replace('T', ' ')} UTC"
                if runs.get("first_started")
                else None,
            ),
        ]
    )

    ev = exp.get("evaluation") or {}
    gold = r.get("gold") or {}
    loose = ev.get("loose") or {}
    lsnap = (gold.get("loose") or {}).get("snapshot") or {}
    harness = exp.get("harness") or {}
    th = ev.get("gold_thresholds") or {}
    md += ["### 1.5 Evaluation settings", ""]
    md += _kv(
        [
            ("Invariant relation", "every language version must yield the same risks as the reference"),
            ("Reference language", f"`{ev.get('reference', r['options']['reference'])}`"),
            (
                "Run pairing",
                {
                    "all": "every run of one language against every run of the other",
                    "index": "run k against run k",
                }.get(str(ev.get("pairing")), ev.get("pairing")),
            ),
            (
                "Stable risk",
                f"present in ≥ {_pct(ev.get('stable_threshold'))} of a case's runs" if ev else None,
            ),
            (
                "Statistics",
                f"exact permutation test per language pair (up to {ev.get('max_permutations'):,} relabellings, "
                f"seed {ev.get('seed')}); Fisher's exact test per risk, Benjamini–Hochberg corrected; "
                f"α = {ev.get('alpha')}"
                if ev
                else None,
            ),
            (
                "Ground-truth scoring",
                "strict: exact risk IDs, as upstream `asago-policy-mapper eval`; a run passes at recall ≥ "
                f"{th.get('recall')} and precision ≥ {th.get('precision')}"
                if ev and gold
                else None,
            ),
            (
                "Loose scoring",
                (
                    f"close risks count: {', '.join(loose.get('relations', []))}"
                    + (f"; hierarchy distance ≤ {loose['max_distance']}" if "max_distance" in loose else "")
                    + (f"; cosine ≥ {loose['semantic_threshold']}" if "semantic_threshold" in loose else "")
                    + f"; {loose.get('matching')} matching; catalogue snapshot `{lsnap.get('catalogue')}`"
                    + (f", similarities from `{lsnap['semantic_model']}`" if lsnap.get("semantic_model") else "")
                )
                if loose
                else "not computed (strict only)",
            ),
            (
                "Harness",
                f"asago-mt {harness.get('version') or '?'}"
                + (f" @ `{_short(harness.get('commit'))}`" if harness.get("commit") else "")
                + (" (uncommitted changes)" if harness.get("dirty") else ""),
            ),
        ]
    )
    return md


def _consistency(r: dict[str, Any]) -> list[str]:
    cons = r["consistency"]
    cross, rerun = cons["cross_lingual"], cons["rerun"]
    ref = r["options"]["reference"]
    langs = r["inventory"]["languages"]
    md = [
        "## 2. Cross-lingual agreement (CLA): do all language versions yield the same risks?",
        "",
        "The same policy in different languages should yield the same risks. Agreement is the Jaccard overlap of "
        "the risk sets of two runs, averaged over run pairs; the chance-corrected score subtracts the overlap two "
        "random sets of the same sizes would have. Rerun agreement (the same text, run again) is the ceiling: "
        "disagreement across languages only matters beyond it.",
        "",
    ]
    pairs = cross.get("pairs") or {}
    stats = {tuple(x["languages"]): x for x in (r.get("statistics") or {}).get("language_pairs") or []}
    rows = []
    for k, v in pairs.items():
        st = stats.get(tuple(v["languages"])) or {}
        rows.append(
            [
                k.replace("-", " – "),
                _f(v.get("mean")),
                _f(v.get("chance_corrected_mean")),
                st.get("verdict", "–"),
                _f(st.get("p_value"), 3),
                st.get("risks_significant", "–"),
            ]
        )
    md += _table(
        ["Language pair", "Jaccard", "Chance-corrected", "Verdict (permutation test)", "p", "Risks differing*"],
        rows,
        "lrrlrr",
    )
    md += [
        "\\* Risks whose presence differs significantly between the two languages (Fisher's exact test, "
        "Benjamini–Hochberg corrected). Verdicts need ≥ 2 runs per language; with 5 runs the smallest possible "
        "p is 0.008.",
        "",
        "### 2.1 CLA against rerun agreement (RA)",
        "",
    ]
    md += _table(
        ["", "Jaccard", "Chance-corrected"],
        [
            ["Rerun (same text, run again)", _f(rerun.get("mean")), _f(rerun.get("chance_corrected_mean"))],
            [
                f"`{ref}` vs every other language",
                _f(cross.get("reference_vs_others")),
                _f(cross.get("reference_vs_others_chance_corrected")),
            ],
            ["All language pairs", _f(cross.get("all_pairs")), "–"],
            [f"Stable sets, `{ref}` vs others", _f(cross.get("reference_vs_others_stable")), "–"],
            *[
                [f"`{ref}` vs its variant `{v}` (same language)", _f(p["mean"]), _f(p["chance_corrected_mean"])]
                for v, p in (cross.get("reference_vs_variants") or {}).items()
            ],
        ],
    )
    pi = (r.get("per_intent") or [{}])[0]
    if pi:
        by_lang = rerun.get("by_language") or {}
        rows = [
            [
                f"`{lang}`",
                _f(by_lang.get(lang)),
                _f((pi.get("vs_reference") or {}).get(lang)) if lang != ref else "(reference)",
                _f((pi.get("size") or {}).get(lang), 1),
                _f((pi.get("chunks") or {}).get(lang), 1),
                _f((pi.get("chars_per_chunk") or {}).get(lang), 0),
                (pi.get("empty") or {}).get(lang, "–"),
            ]
            for lang in langs
        ]
        md += ["### 2.2 Per language", ""]
        md += _table(
            [
                "Lang",
                "Rerun agreement",
                f"Agreement with `{ref}`",
                "Risks output",
                "Chunks",
                "Chars / chunk",
                "Empty runs",
            ],
            rows,
        )
    return md


def _losses(r: dict[str, Any]) -> list[str]:
    loc = r.get("localisation") or {}
    att = loc.get("stage_attribution") or {}
    labels = r.get("stage_labels") or {}
    langs = r["inventory"]["languages"]
    md = [
        "## 3. Loss stage: where do differing risks drop out?",
        "",
        "For every risk one language version output and another did not, the trace of the run that missed it shows "
        "the first pipeline stage where it dropped out. Counts pool every ordered pair of runs.",
        "",
    ]
    lost_in = att.get("lost_in") or {}
    stages = [s for s in labels if any((lost_in.get(lang) or {}).get("counts", {}).get(s) for lang in lost_in)]
    if lost_in and stages:
        cats = [lang for lang in langs if lang in lost_in]
        shares = (att.get("pooled") or {}).get("shares", {})
        rows = [
            [labels[s]] + [lost_in[lang]["counts"].get(s, 0) for lang in cats] + [_pct(shares.get(s))] for s in stages
        ]
        rows.append(["**Total**"] + [f"**{lost_in[lang]['total']}**" for lang in cats] + ["100%"])
        md += _table(["Stage"] + [f"Lost in `{c}`" for c in cats] + ["Share"], rows)
        rb = (att.get("rerun_baseline") or {}).get("total")
        if rb is not None:
            md += [f"For comparison, losses between reruns of the same text: {rb}.", ""]
    ret = loc.get("retention") or {}
    if ret:
        md += ["### 3.1 Retention: how many reference risks survive in each language?", ""]
        md += _table(
            ["Compared with", "Reference risks", "Still retrieved", "Still output", "Gap (points)"],
            [
                [
                    k,
                    v.get("reference_risks", "–"),
                    _pct(v.get("after_retrieval")),
                    _pct(v.get("final")),
                    _f(v.get("final_gap_points"), 0) if v.get("final_gap_points") is not None else "–",
                ]
                for k, v in ret.items()
            ],
        )
        md += [
            "Share of the risks the reference language output that the other language still retrieves and finally "
            "outputs; the rerun row is the reference against itself.",
            "",
        ]
    sig = loc.get("retrieval_signals") or {}
    if sig:
        md += ["### 3.2 Retrieval signals", ""]
        md += _table(
            ["Lang", "Risks output", "Found by keyword search (BM25)", "Median embedding distance"],
            [
                [
                    f"`{lang}`",
                    v.get("final_risks", "–"),
                    _pct(v.get("bm25_match_share")),
                    _f(v.get("median_embedding_distance")),
                ]
                for lang, v in sig.items()
            ],
        )
        md += [
            "Keyword search and the English embedding model work best on English text: a lower BM25 share or a larger "
            "distance in another language points at retrieval as the language-sensitive step.",
            "",
        ]
    ql = (loc.get("query_language") or {}).get("by_language") or {}
    if any(v for v in ql.values() if v and set(v) != {"none"}):
        md += ["### 3.3 Language of the generated search queries", ""]
        md += _table(
            ["Lang", "Runs by query language"],
            [[f"`{lang}`", ", ".join(f"{k}: {n}" for k, n in v.items())] for lang, v in ql.items()],
            "ll",
        )
    return md


_REL_TEXT = {
    "mapped": "a SKOS exact, close, broad or narrow mapping",
    "hierarchy": "at most {max_distance} steps apart in the hierarchy (group → parent risk → variant)",
    "related": "a SKOS related mapping",
    "semantic": "embedding cosine ≥ {semantic_threshold}",
}


def _correctness(r: dict[str, Any], max_rows: int) -> list[str]:
    gold = r.get("gold") or {}
    by = gold.get("by_language") or {}
    if not by:
        return []
    langs = list(by)
    th = gold.get("thresholds") or {}
    md = [
        "## 4. Ground-truth recall and precision: are the risks right?",
        "",
        "Each run is scored like upstream `asago-policy-mapper eval`: a ground-truth risk counts as found only if "
        f"the same risk ID is output (strict). A run passes at recall ≥ {th.get('recall')} and precision ≥ "
        f"{th.get('precision')}. The ground truth was made for the English original and holds for every language "
        "version.",
        "",
    ]
    md += _table(
        ["Lang", "Runs", "Recall", "Precision", "F1", "Runs passing"],
        [
            [
                f"`{lang}`",
                v["runs"],
                _pm(v["recall"], v.get("recall_sd")),
                _pm(v["precision"], v.get("precision_sd")),
                _pm(v["f1"], v.get("f1_sd")),
                f"{v['passes']} of {v['runs']}",
            ]
            for lang, v in by.items()
        ],
    )

    loose_by = {lang: v["loose"] for lang, v in by.items() if v.get("loose")}
    linfo = gold.get("loose") or {}
    if loose_by:
        st = linfo.get("settings") or {}
        md += [
            "### 4.1 Loose evaluation: close risks count",
            "",
            "A ground-truth risk also counts as found when a close risk is output; close means "
            + "; ".join(_REL_TEXT[x].format(**st) for x in st.get("relations", []) if x in _REL_TEXT)
            + f". Matching is {st.get('matching')}. Loose scores are high by construction, so each is shown with its "
            "chance level (a random output of the same size) and chance-corrected: 0 means no better than random, "
            "1 perfect.",
            "",
        ]
        if linfo.get("catalogue_mismatch"):
            md += [
                f"> **Catalogue mismatch:** the runs used catalogue {', '.join(linfo.get('run_catalogues') or [])}; "
                f"the snapshot is of `{(linfo.get('snapshot') or {}).get('catalogue')}`. Risk IDs may differ.",
                "",
            ]
        md += _table(
            [
                "Lang",
                "Strict recall",
                "Loose recall",
                "Chance",
                "Corrected",
                "Strict prec.",
                "Loose prec.",
                "Chance",
                "Corrected",
            ],
            [
                [
                    f"`{lang}`",
                    _f(by[lang]["recall"]),
                    _f(lo["recall"]),
                    _f(lo["chance"]["recall"]),
                    _f(lo.get("recall_chance_corrected")),
                    _f(by[lang]["precision"]),
                    _f(lo["precision"]),
                    _f(lo["chance"]["precision"]),
                    _f(lo.get("precision_chance_corrected")),
                ]
                for lang, lo in loose_by.items()
            ],
        )
        rels = ["exact", *st.get("relations", [])]
        md += [
            "Ground-truth risks matched, by the relation that matched them (mean over runs, of "
            f"{next(iter(loose_by.values())).get('expected')}):",
            "",
        ]
        md += _table(
            ["Lang", *rels],
            [[f"`{lang}`"] + [_f(lo["by_relation"].get(x), 1) for x in rels] for lang, lo in loose_by.items()],
        )

    taxes = sorted({t for v in by.values() for t in v.get("recall_by_taxonomy") or {}})
    if taxes:
        expected = {t: max((v.get("expected_by_taxonomy") or {}).get(t, 0) for v in by.values()) for t in taxes}
        md += ["### 4.2 Strict recall by taxonomy", ""]
        md += _table(
            ["Taxonomy", "Risks"] + [f"`{lang}`" for lang in langs],
            [[t, expected[t]] + [_f(by[lang]["recall_by_taxonomy"].get(t)) for lang in langs] for t in taxes],
        )
    cats = sorted({t for v in by.values() for t in v.get("category_f1") or {}})
    if cats:
        md += [
            "### 4.3 Category level",
            "",
            "Risks mapped to category taxonomies (NIST AI RMF, OWASP, AILuminate) through upstream's SSSOM mapping, "
            "as `asago-policy-mapper eval` does: F1, recall in brackets.",
            "",
        ]
        md += _table(
            ["Category taxonomy"] + [f"`{lang}`" for lang in langs],
            [
                [t]
                + [f"{_f(by[lang]['category_f1'].get(t))} ({_f(by[lang]['category_recall'].get(t))})" for lang in langs]
                for t in cats
            ],
        )

    risks = gold.get("risks") or []
    if risks:
        counts: dict[str, int] = {}
        lcounts: dict[str, int] = {}
        has_loose = any("loose_verdict" in g for g in risks)
        for g in risks:
            counts[g["verdict"]] = counts.get(g["verdict"], 0) + 1
            if has_loose:
                lcounts[g["loose_verdict"]] = lcounts.get(g["loose_verdict"], 0) + 1
        verdicts = sorted(set(counts) | set(lcounts), key=lambda v: (-counts.get(v, 0), v))
        md += [
            "### 4.4 Ground-truth risks across languages",
            "",
            "A risk counts as found in a language when at least half of that language's runs output it.",
            "",
        ]
        md += _table(
            ["Verdict", "Strict"] + (["Loose"] if has_loose else []),
            [[v, counts.get(v, 0)] + ([lcounts.get(v, 0)] if has_loose else []) for v in verdicts],
        )
        labels = r.get("stage_labels") or {}
        lost = [g for g in risks if g["verdict"] in ("lost in translation", "found only outside the reference")]
        lost.sort(
            key=lambda g: (g["verdict"] != "lost in translation", -sum(1 for v in g["found"].values() if v < 0.5))
        )
        if lost:
            md += [
                f"Language-dependent ground-truth risks ({len(lost)}"
                + (f"; the first {max_rows} shown" if len(lost) > max_rows else "")
                + "): share of runs that found each, and the stage where it was lost.",
                "",
            ]
            md += _table(
                ["Risk"] + [f"`{lang}`" for lang in langs] + ["Lost at"],
                [
                    [f"`{g['risk_id']}`" + (f" ({g['name']})" if g.get("name") else "")]
                    + [_pct(g["found"].get(lang)) for lang in langs]
                    + [", ".join(f"{lang}: {_stage(labels, s)}" for lang, s in (g.get("lost") or {}).items())]
                    for g in lost[:max_rows]
                ],
                "l" + "r" * len(langs) + "l",
            )
        near = [
            (g, lang, m)
            for g in risks
            for lang, m in (g.get("close_matches") or {}).items()
            if (g["found"].get(lang) or 0) < 0.5 <= (g.get("loose_found", {}).get(lang) or 0)
        ]
        if near:
            md += [
                f"Near misses ({len(near)} risk–language pairs"
                + (f"; the first {max_rows} shown" if len(near) > max_rows else "")
                + "): missed exactly, but a close risk was output instead.",
                "",
            ]
            md += _table(
                ["Ground-truth risk", "Lang", "Output instead", "Relation"],
                [
                    [f"`{g['risk_id']}`", f"`{lang}`", f"`{m['risk_id']}`", m["relation"]]
                    for g, lang, m in near[:max_rows]
                ],
                "llll",
            )
    return md


GLOSSARY = [
    (
        "Cross-lingual agreement (CLA)",
        "Jaccard overlap |A ∩ B| / |A ∪ B| of the risk sets of two versions of a policy "
        "(languages or paraphrases); 1 identical, 0 disjoint.",
    ),
    (
        "Chance-corrected",
        "(observed − chance) / (1 − chance), where chance is the expected score of random outputs of the same size "
        "from the risks the mapper can output. 0 = no better than random.",
    ),
    ("Rerun agreement (RA)", "The same overlap between repeated runs of the same text: the noise floor for CLA."),
    ("Consistency index", "CLA ÷ RA; 1 = language adds no disagreement beyond rerun noise."),
    ("Retention", "Share of the reference language's risks another language still retrieves and outputs."),
    ("Stable set", "Risks present in at least the stable-threshold share of a case's runs."),
    (
        "Permutation test",
        "Per language pair: is within-language agreement higher than cross-language agreement beyond what "
        "relabelling runs at random gives? Needs at least 2 runs per language.",
    ),
    ("Fisher's exact test", "Per risk: is its presence (e.g. 5/5 vs 0/5 runs) different between two languages?"),
    ("Benjamini–Hochberg", "Correction for testing many risks at once (false discovery rate)."),
    ("Loss stage", "First pipeline stage where a risk one language kept dropped out in the other."),
    (
        "Strict recall / precision",
        "Upstream `eval`: share of ground-truth risks output / share of output risks in the ground truth.",
    ),
    (
        "Loose recall / precision",
        "As strict, but a close risk (catalogue mapping, hierarchy, related, embedding similarity) also counts.",
    ),
    ("Near miss", "A ground-truth risk a language missed exactly but matched with a close risk."),
    ("Lost in translation", "A ground-truth risk found in the reference language but not in another."),
]


def _appendix(r: dict[str, Any], max_rows: int) -> list[str]:
    md = ["## Appendix A. Glossary", ""]
    md += _table(["Term", "Meaning"], [[f"**{k}**", v] for k, v in GLOSSARY], "ll")
    cfg = r["inventory"].get("config") or {}
    if cfg:
        md += ["## Appendix B. Pipeline configuration (from the traces)", ""]
        md += _table(["Setting", "Value"], [[f"`{k}`", _raw(v)] for k, v in sorted(cfg.items())], "ll")
    per_run = (r.get("gold") or {}).get("per_run") or {}
    if per_run:
        rows = []
        for evals in per_run.values():
            for e in evals:
                lo = e.get("loose") or {}
                rows.append(
                    [
                        f"`{e['run']}`",
                        e.get("total_extracted", "–"),
                        _f(e.get("recall")),
                        _f(e.get("precision")),
                        _f(e.get("f1")),
                        "yes" if e.get("pass") else "no",
                        _f(lo.get("recall")) if lo else "–",
                        _f(lo.get("recall_chance_corrected")) if lo else "–",
                    ]
                )
        md += ["## Appendix C. Scores of every run", ""]
        md += _table(
            ["Run", "Risks", "Recall", "Precision", "F1", "Passes", "Loose recall", "Corrected"],
            rows[: max(max_rows * 4, 60)],
        )
    return md


# ---- document -----------------------------------------------------------------------------------


def render_summary(result: dict[str, Any], *, title: str = "Cross-lingual evaluation", max_rows: int = 25) -> str:
    """The Markdown summary of ``result`` (the content of ``report.json``)."""
    exp = result.get("experiment") or {}
    pols = exp.get("policies") or {}
    subtitle = "; ".join(p.get("title") or k for k, p in pols.items())
    date = (exp.get("generated") or "")[:10]
    md = ["---", f"title: {_yaml_str(title)}"]
    if subtitle:
        md.append(f"subtitle: {_yaml_str(subtitle)}")
    if date:
        md.append(f"date: {_yaml_str(date)}")
    md += ["---", ""]
    md += _summary(result)
    md += _setup(result)
    md += _consistency(result)
    md += _losses(result)
    md += _correctness(result, max_rows)
    md += _appendix(result, max_rows)
    return "\n".join(md).rstrip() + "\n"


def write_summary(
    result: dict[str, Any], out: Path, *, title: str = "Cross-lingual evaluation", max_rows: int = 25
) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_summary(result, title=title, max_rows=max_rows), encoding="utf-8")
    return out
