"""Render an analysis result as detailed_results.md: every table and every risk in full."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from asago_mt.localise import PIPELINE_ORDER


def _f(x: float | None, nd: int = 2) -> str:
    return "–" if x is None else f"{x:.{nd}f}"


def _pct(x: float | None) -> str:
    return "–" if x is None else f"{100 * x:.0f}%"


def _table(header: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    lines += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(lines)


def _trim(text: str, n: int = 220) -> str:
    text = " ".join(text.split())
    return text if len(text) <= n else text[: n - 1] + "…"


def _stage_row(name: str, block: dict[str, Any], stages: list[str]) -> list[str]:
    shares, counts = block.get("shares", {}), block.get("counts", {})
    return [name, str(block.get("total", 0))] + [
        f"{_pct(shares.get(s))} ({counts.get(s, 0)})" if counts.get(s) else "·" for s in stages
    ]


def _warnings(result: dict[str, Any], missing: list[str]) -> list[str]:
    inv = result["inventory"]
    cons = result["consistency"]
    out = []
    if missing:
        out.append(f"{len(missing)} case(s) have no runs and are left out: {', '.join(missing[:12])}")
    if inv["configurations"] > 1:
        keys = ", ".join(inv["config_differences"]) or "unknown keys"
        out.append(
            f"Runs use {inv['configurations']} different configurations (differ in: {keys}); comparisons mix them."
        )
    per_case = inv["runs_per_case"].values()
    if per_case and min(per_case) < 2:
        out.append("Some cases have fewer than 2 runs, so their rerun noise is unknown.")
    elif per_case and max(per_case) < 3:
        out.append(
            "Only 2 runs per case: each case has a single rerun pair, so noise estimates are coarse (N ≥ 3 advised)."
        )
    empty = cons["rerun"]["empty_pairs"] + cons["cross_lingual"]["empty_pairs"]
    if empty:
        policy = result["options"]["empty_pair_policy"]
        out.append(f"{empty} compared pair(s) had two empty outputs (scored with policy `{policy}`).")
    for row in result["per_intent"]:
        if row["all_empty_warning"]:
            out.append(f"{row['intent']}: {row['empty_total']} outputs are empty; consistency there means nothing.")
    mt = inv.get("machine_translated") or []
    if mt:
        review = inv.get("translation_review") or {}
        model_rev = [c for c in mt if "model" in str(review.get(c, "")).lower()]
        human_rev = [c for c in mt if "human" in str(review.get(c, "")).lower() and c not in model_rev]
        unrev = [c for c in mt if c not in model_rev and c not in human_rev]
        parts = []
        if unrev:
            parts.append(f"unreviewed: {', '.join(unrev)}")
        if model_rev:
            parts.append(f"reviewed by a model, not a human: {', '.join(model_rev)}")
        if human_rev:
            parts.append(f"human-reviewed: {', '.join(human_rev)}")
        out.append(
            f"{len(mt)} case(s) are machine translations, not human-made versions ({'; '.join(parts)}); "
            "part of any disagreement may come from translation drift rather than the mapper."
        )
    mp = inv.get("machine_paraphrased") or []
    if mp:
        review = inv.get("paraphrase_review") or {}
        model_rev = [c for c in mp if "model" in str(review.get(c, "")).lower()]
        parts = [f"reviewed by a model, not a human: {', '.join(model_rev)}"] if model_rev else []
        rest = [c for c in mp if c not in model_rev]
        if rest:
            parts.append(f"other review: {', '.join(rest)}")
        out.append(
            f"{len(mp)} case(s) are machine paraphrases ({'; '.join(parts)}); a difference may come from a "
            "paraphrase that changed meaning rather than from the mapper."
        )
    off = [s for s, on in (inv.get("stages_run") or {}).items() if not on]
    if off:
        out.append(
            "Pipeline stages that did not run: " + ", ".join(off) + ". Losses can only be attributed to stages "
            "that ran" + (" — with no grounding, every loss shows as retrieval." if "grounding" in off else ".")
        )
    chunk_counts = {
        lang: n for row in result["per_intent"] for lang, n in row.get("chunks", {}).items() if n is not None
    }
    if len(set(chunk_counts.values())) > 1:
        out.append(
            "Language versions were cut into different numbers of chunks ("
            + ", ".join(f"`{k}` {v:g}" for k, v in chunk_counts.items())
            + "), so retrieval saw different passages; chunk-level differences are part of what is measured."
        )
    ref = result["options"]["reference"]
    for row in result["per_intent"]:
        cpc = row.get("chars_per_chunk") or {}
        if ref in cpc:
            dense = {lang: v for lang, v in cpc.items() if lang != ref and v < 0.8 * cpc[ref]}
            if dense:
                out.append(
                    f"{row['intent']}: chunks hold much less text in "
                    + ", ".join(f"`{lang}` ({v} characters per chunk)" for lang, v in dense.items())
                    + f" than in `{ref}` ({cpc[ref]}). The mapper sizes chunks in tokens of an English tokenizer "
                    "(all-MiniLM-L6-v2 at ca4309a), which splits other languages into more tokens; more, smaller "
                    "chunks means more retrieval slots for the same content."
                )
    st = result.get("statistics") or {}
    inconclusive = [t for t in st.get("language_pairs", []) if t["verdict"].startswith("inconclusive")]
    if inconclusive:
        out.append(
            f"{len(inconclusive)} language pair test(s) are inconclusive: with this many runs the smallest possible "
            f"p-value is {inconclusive[0]['min_p']}, above α = {st['alpha']}. Use 5 or more runs per case."
        )
    prov = inv.get("provenance") or {}
    if prov.get("runs_without_record"):
        out.append(
            f"{prov['runs_without_record']} run(s) have no run record (made outside `asago-mt run`), so the "
            "risk catalogue they used is not recorded; it is assumed fixed by the mapper commit."
        )
    if len(prov.get("catalogues") or []) > 1:
        out.append(
            f"Runs used {len(prov['catalogues'])} different risk catalogues ({', '.join(prov['catalogues'])}); "
            "comparisons mix them."
        )
    if len(prov.get("mapper_commits") or []) > 1:
        out.append(f"Runs come from {len(prov['mapper_commits'])} mapper commits; comparisons mix them.")
    gold = result.get("gold")
    if gold and gold["placeholder_labels"]:
        out.append(
            "Gold labels include placeholders that are not expert-audited; correctness numbers are illustrative."
        )
    return out


def _p(x: float | None) -> str:
    if x is None:
        return "–"
    return "<0.001" if x < 0.001 else f"{x:.3f}"


def _statistics_section(result: dict[str, Any], max_examples: int) -> list[str]:
    st = result.get("statistics")
    if not st or not st["language_pairs"]:
        return []
    alpha = st["alpha"]
    md = [
        "### Is CLA lower than rerun noise explains? (statistical tests)",
        "",
        "Δ is within-language agreement minus cross-language agreement. *p* comes from an exact permutation "
        "test that shuffles the language labels of the runs; *min p* is the smallest *p* the number of runs "
        f"allows, so with min p > {alpha} no verdict is possible. Per risk, Fisher's exact test compares how "
        "often the risk appears in each language's runs; *significant* risks survive Benjamini–Hochberg "
        f"correction at q ≤ {alpha} and cannot be explained by rerun noise.",
        "",
    ]
    rows = []
    for t in st["language_pairs"]:
        la, lb = t["languages"]
        only = t["risks_only_in"]
        rows.append(
            [
                t["intent"],
                f"{la} vs {lb}",
                f"{t['runs'][0]} / {t['runs'][1]}",
                _f(t["delta"]),
                _p(t["p_value"]),
                _p(t["min_p"]),
                f"**{t['verdict']}**" if t["verdict"] == "language effect" else t["verdict"],
                f"{t['risks_significant']} of {t['risks_differing']} ({la} {only[la]} · {lb} {only[lb]})",
            ]
        )
    md += [
        _table(
            ["Intent", "Pair", "Runs", "Δ", "p", "min p", "Verdict", "Significant risks of differing (more in …)"],
            rows,
        ),
        "",
    ]
    matrix = st.get("risk_matrix") or []
    if matrix:
        langs = list(matrix[0]["presence"])
        md += [
            f"{len(matrix)} risks differ significantly in at least one pair "
            f"({len(st['significant_risks'])} significant pair tests). Presence = runs that found the risk; "
            "sorted by how many pairs disagree"
            + (
                f"; the first {max_examples} are shown (all are in report.json)." if len(matrix) > max_examples else "."
            ),
            "",
        ]
        md += [
            _table(
                ["Intent", "Risk"] + [f"`{lang}`" for lang in langs] + ["pairs"],
                [
                    [m["intent"], f"`{m['risk_id']}`"]
                    + [f"{m['presence'][lang][0]}/{m['presence'][lang][1]}" for lang in langs]
                    + [str(len(m["significant_pairs"]))]
                    for m in matrix[:max_examples]
                ],
            ),
            "",
        ]
    return md


def _pm(mean_: float | None, sd: float | None) -> str:
    return _f(mean_) + (f" ± {sd:.2f}" if sd else "")


_RELATION_TEXT = {
    "mapped": "a SKOS exact, close, broad or narrow mapping",
    "hierarchy": "hierarchy distance ≤ {max_distance} (same parent risk, or same group)",
    "related": "a SKOS related mapping",
    "semantic": "embedding cosine ≥ {semantic_threshold}",
}


def _loose_section(gold: dict[str, Any], langs: list[str], ref: str, max_rows: int = 40) -> list[str]:
    info = gold.get("loose")
    if not info:
        return []
    st, snap = info["settings"], info["snapshot"]
    rel_text = "; ".join(_RELATION_TEXT[r].format(**st) for r in st["relations"])
    md = [
        "### Loose evaluation",
        "",
        f"A ground-truth risk also counts as found when a *close* risk is output: {rel_text}. "
        + (
            "Matching is one-to-one: each output risk stands for at most one ground-truth risk, exact matches first. "
            if st["matching"] == "one-to-one"
            else "Matching is many-to-many: one output risk can account for several ground-truth risks. "
        )
        + f"Closeness comes from a snapshot of the risk catalogue (catalogue `{snap['catalogue']}`, ai-atlas-nexus "
        f"{snap['ai_atlas_nexus']}"
        + (f", similarities from `{snap['semantic_model']}`" if snap.get("semantic_model") else "")
        + ").",
        "",
        "Loose scores are higher by construction, so each comes with *chance*: the score of a random output of "
        f"the same size drawn from the {snap['universe']} risks the mapper can output, and the chance-corrected "
        "score (observed − chance) / (1 − chance), where 0 means no better than random. Compare languages on "
        "the chance-corrected columns.",
        "",
    ]
    if info.get("catalogue_mismatch"):
        md += [
            f"> ⚠ The runs used catalogue {', '.join(info['run_catalogues'])}, the snapshot is of "
            f"`{snap['catalogue']}`. Make a matching snapshot with `asago-mt catalogue-snapshot`.",
            "",
        ]
    rows = []
    for lang in langs:
        v = gold["by_language"][lang]
        lo = v.get("loose")
        if not lo:
            continue
        rows.append(
            [
                f"`{lang}`",
                _f(v["recall"]),
                _pm(lo["recall"], lo["recall_sd"]),
                _f(lo["chance"]["recall"]),
                _f(lo["recall_chance_corrected"]),
                _f(v["precision"]),
                _pm(lo["precision"], lo["precision_sd"]),
                _f(lo["chance"]["precision"]),
                _f(lo["precision_chance_corrected"]),
                f"{_f(lo['on_topic'])} ({_f(lo['chance']['on_topic'])})",
            ]
        )
    md += [
        _table(
            [
                "Language",
                "strict recall",
                "loose recall",
                "chance",
                "corrected",
                "strict precision",
                "loose precision",
                "chance",
                "corrected",
                "on topic (chance)",
            ],
            rows,
        ),
        "",
        "*On topic*: share of output risks that are, or are close to, some ground-truth risk.",
        "",
    ]
    rels = ["exact", *st["relations"]]
    rel_rows = []
    for lang in langs:
        lo = gold["by_language"][lang].get("loose")
        if lo:
            rel_rows.append([f"`{lang}`"] + [_f(lo["by_relation"].get(r), 1) for r in rels])
    md += [
        f"Ground-truth risks matched, by the relation that matched them (mean over runs, of "
        f"{gold['by_language'][langs[0]]['loose']['expected']}):",
        "",
        _table(["Language", *rels], rel_rows),
        "",
    ]
    risks = gold.get("risks") or []
    near = [
        g
        for g in risks
        if g.get("close_matches")
        and any((g["found"].get(lang) or 0) < 0.5 <= (g["loose_found"].get(lang) or 0) for lang in langs)
    ]
    if near:
        near_rows = [
            [f"`{g['risk_id']}`", f"`{lang}`", f"`{m['risk_id']}`", m["relation"]]
            for g in near
            for lang, m in g["close_matches"].items()
            if (g["found"].get(lang) or 0) < 0.5 <= (g["loose_found"].get(lang) or 0)
        ]
        md += [
            f"Near misses ({len(near)}): ground-truth risks a language missed exactly but matched with a close risk "
            "(most frequent close match shown"
            + (f"; the first {max_rows} of {len(near_rows)} rows)." if len(near_rows) > max_rows else ")."),
            "",
            _table(["Risk", "language", "matched instead", "relation"], near_rows[:max_rows]),
            "",
        ]
        strict_lost = sum(1 for g in risks if g["verdict"] == "lost in translation")
        loose_lost = sum(1 for g in risks if g.get("loose_verdict") == "lost in translation")
        md += [
            f"Lost in translation: {strict_lost} ground-truth risks strictly, {loose_lost} when close risks count.",
            "",
        ]
    return md


def _gold_section(result: dict[str, Any], max_examples: int) -> list[str]:
    gold = result.get("gold")
    if not gold:
        return []
    ref = result["options"]["reference"]
    langs = list(gold["by_language"])
    th = gold["thresholds"]
    md = ["## Ground-truth recall and precision: are the risks right?", ""]
    if gold["placeholder_labels"]:
        md += ["> Placeholder labels: not expert-audited.", ""]
    md += [
        "Scored per run exactly like upstream `asago-policy-mapper eval` (exact match of risk IDs; a run "
        f"passes at recall ≥ {th['recall']} and precision ≥ {th['precision']}), then averaged over runs "
        "(± standard deviation). The ground truth was made for the English original and is shared by every "
        "language version, because the relation between them is invariant."
        + (f" Source: {', '.join(f'`{s}`' for s in gold['sources'])}." if gold["sources"] else ""),
        "",
    ]
    rows = []
    for lang, v in gold["by_language"].items():
        rows.append(
            [
                f"`{lang}`",
                str(v["runs"]),
                _pm(v["precision"], v["precision_sd"]),
                _pm(v["recall"], v["recall_sd"]),
                _pm(v["f1"], v["f1_sd"]),
                f"{v['passes']} of {v['runs']}",
            ]
        )
    md += [_table(["Language", "runs", "precision", "recall", "F1", "runs passing"], rows), ""]
    md += _loose_section(gold, langs, ref, max_rows=max(40, max_examples))

    taxes = sorted({t for v in gold["by_language"].values() for t in v["recall_by_taxonomy"]})
    if taxes:
        expected = {t: max(v["expected_by_taxonomy"].get(t, 0) for v in gold["by_language"].values()) for t in taxes}
        md += ["### Recall by taxonomy", ""]
        md += [
            _table(
                ["Taxonomy", "ground-truth risks"] + [f"`{lang}`" for lang in langs],
                [
                    [t, str(expected[t])]
                    + [_f(gold["by_language"][lang]["recall_by_taxonomy"].get(t)) for lang in langs]
                    for t in taxes
                ],
            ),
            "",
        ]
    cats = sorted({t for v in gold["by_language"].values() for t in v["category_f1"]})
    if cats:
        md += [
            "### Category level",
            "",
            "Risks mapped to category taxonomies through upstream's SSSOM mapping (as `asago-policy-mapper eval` "
            "does); F1 per category taxonomy, recall in brackets.",
            "",
            _table(
                ["Category taxonomy"] + [f"`{lang}`" for lang in langs],
                [
                    [t]
                    + [
                        f"{_f(gold['by_language'][lang]['category_f1'].get(t))} "
                        f"({_f(gold['by_language'][lang]['category_recall'].get(t))})"
                        for lang in langs
                    ]
                    for t in cats
                ],
            ),
            "",
        ]

    risks = gold.get("risks") or []
    if risks:
        counts: dict[str, int] = {}
        for g in risks:
            counts[g["verdict"]] = counts.get(g["verdict"], 0) + 1
        md += [
            "### Ground-truth risks across languages",
            "",
            "A risk counts as found in a language when at least half of that language's runs list it.",
            "",
            _table(
                ["", "ground-truth risks"],
                [[k, str(v)] for k, v in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))],
            ),
            "",
        ]
        lost = [g for g in risks if g["verdict"] in ("lost in translation", "found only outside the reference")]
        lost.sort(
            key=lambda g: (g["verdict"] != "lost in translation", -sum(1 for v in g["found"].values() if v < 0.5))
        )
        if lost:
            labels = result["stage_labels"]
            md += [
                f"Language-dependent ground-truth risks ({len(lost)}): share of runs that found each, and the stage "
                "where it was lost (majority over runs)"
                + (f"; the first {max_examples} are shown." if len(lost) > max_examples else "."),
                "",
                _table(
                    ["Risk"] + [f"`{lang}`" for lang in langs] + ["lost at"],
                    [
                        [f"`{g['risk_id']}`"]
                        + [_pct(g["found"].get(lang)) for lang in langs]
                        + [
                            ", ".join(
                                f"`{lang}` {labels.get(st, st) if st else '?'}"
                                for lang, st in g.get("lost", {}).items()
                            )
                        ]
                        for g in lost[:max_examples]
                    ],
                ),
                "",
            ]
            shown = [g for g in lost if g.get("evidence")][: min(10, max_examples)]
            if shown:
                md += [
                    "#### Ground-truth evidence for these risks, in every language",
                    "",
                    f"The quote is from the ground truth; the lines are the matching line of each language version "
                    f"(versions are line-aligned with `{ref}`).",
                    "",
                ]
                for g in shown:
                    md += [f"**`{g['risk_id']}`**" + (f" — {g['name']}" if g["name"] else ""), ""]
                    for ev in g["evidence"][:2]:
                        sec = f" ({ev['section']})" if ev.get("section") else ""
                        md.append(f"- ground truth{sec}: “{_trim(ev['quote'], 200)}”")
                        for lang, text in (ev.get("aligned") or {}).items():
                            found = g["found"].get(lang)
                            mark = "found" if found is not None and found >= 0.5 else "missed"
                            md.append(f"  - `{lang}` ({mark}), line {ev['line']}: {_trim(text, 200)}")
                    md.append("")
    return md


def _llm_text(inv: dict[str, Any]) -> str:
    stages = inv.get("stages_run") or {}
    llm_stages = [k.replace("_", " ") for k, v in stages.items() if v]
    models = [m for m in inv.get("models") or [] if m and m not in ("unused", "unknown")]
    if stages and not llm_stages:
        return "none: LLM-free run (query generation, judge and grounding off)"
    return (", ".join(f"`{m}`" for m in models) or "unknown") + (
        f" (used for: {', '.join(llm_stages)})" if llm_stages else ""
    )


def settings_rows(result: dict[str, Any]) -> list[list[str]]:
    """The evaluation settings at a glance: what went in, what ran, and how it was scored."""
    inv = result["inventory"]
    exp = result.get("experiment") or {}
    runs = exp.get("runs") or {}
    gold = result.get("gold") or {}
    cfg = inv.get("config") or {}
    ref = result["options"]["reference"]
    rows: list[list[str]] = []

    pols = exp.get("policies") or {}
    if pols:
        rows.append(
            [
                "Input policies" if len(pols) > 1 else "Input policy",
                "; ".join(
                    f"{p.get('title') or k} (`{k}`" + (f", source `{p['document']}`" if p.get("document") else "") + ")"
                    for k, p in pols.items()
                ),
            ]
        )
    else:
        rows.append(["Input policies", ", ".join(f"`{i}`" for i in inv.get("intents") or [])])

    cases = exp.get("cases") or {}
    by_lang: dict[str, str] = {}
    for c in cases.values():
        lang = c["language"]
        if c.get("method") == "conversion" or lang == ref:
            how = "original"
        elif c.get("method"):
            how = c["method"].replace("-", " ")
            if c.get("translator"):
                how += f" by {c['translator'].split(' (')[0]}"
            reviewed = (c.get("reviewed") or "").lower()
            how += (
                ", human-reviewed"
                if "human" in reviewed and "not a human" not in reviewed
                else ", model-reviewed"
                if reviewed
                else ", not reviewed"
            )
        else:
            how = "–"
        by_lang.setdefault(lang, how)
    langs = inv["languages"]
    rows.append(
        [
            "Languages",
            "; ".join(
                f"`{lang}`"
                + (" (reference)" if lang == ref else "")
                + (f": {by_lang[lang]}" if lang in by_lang else "")
                for lang in langs
            ),
        ]
    )
    per_case = inv.get("runs_per_case") or {}
    counts = sorted(set(per_case.values()))
    rows.append(
        [
            "Runs",
            f"{inv['runs']} in total; "
            + (f"{counts[0]}" if len(counts) == 1 else f"{counts[0]}–{counts[-1]}")
            + " per language version",
        ]
    )
    mappers = runs.get("mappers") or []
    if mappers:
        rows.append(
            [
                "Mapper",
                "; ".join(
                    f"asago-policy-mapper {m['version']} @ `{str(m['commit'])[:12]}`"
                    + (" (uncommitted changes)" if m.get("dirty") else "")
                    for m in mappers
                ),
            ]
        )
    cats = runs.get("catalogues") or []
    if cats:
        rows.append(
            [
                "Risk catalogue",
                "; ".join(
                    f"`{c['id']}`"
                    + (
                        f" (ai-atlas-nexus {c['ai_atlas_nexus']})"
                        if c.get("ai_atlas_nexus") not in (None, "None")
                        else ""
                    )
                    for c in cats
                ),
            ]
        )
    rows.append(["LLM", _llm_text(inv)])
    stages = inv.get("stages_run") or {}
    if stages:
        on_off = ", ".join(f"{k.replace('_', ' ')} {'on' if v else 'off'}" for k, v in stages.items())
        rows.append(["Pipeline stages", on_off])
    if cfg.get("bi_encoder_model") or "use_cross_encoder" in cfg:
        rows.append(
            [
                "Retrieval models",
                f"bi-encoder `{cfg.get('bi_encoder_model')}`; cross-encoder "
                + (f"`{cfg.get('cross_encoder_model')}`" if cfg.get("use_cross_encoder") else "off"),
            ]
        )
    rows.append(
        [
            "Consistency measure",
            f"Jaccard overlap of risk sets, also chance-corrected; reference `{ref}`, "
            + ("every run against every run" if result["options"].get("pairing") == "all" else "run k against run k"),
        ]
    )
    rows.append(
        [
            "Statistics",
            f"permutation test per language pair, Fisher's exact test per risk (Benjamini–Hochberg), "
            f"α = {result['options'].get('alpha')}",
        ]
    )
    if gold:
        gt = next((p.get("ground_truth") for p in pols.values() if p.get("ground_truth")), None) or {}
        th = gold.get("thresholds") or {}
        if gt:
            rows.append(
                [
                    "Ground truth",
                    f"{gt.get('risks')} risk{'s' if gt.get('risks') != 1 else ''}"
                    + (f" from `{Path(gt['source']).name}`" if gt.get("source") else "")
                    + "; made for the English original, applied to every language version",
                ]
            )
        rows.append(
            [
                "Strict evaluation",
                "on: exact risk-ID match, scored like upstream `asago-policy-mapper eval`; a run passes at "
                f"recall ≥ {th.get('recall')} and precision ≥ {th.get('precision')}",
            ]
        )
        lo = gold.get("loose")
        if lo:
            st = lo.get("settings") or {}
            snap = lo.get("snapshot") or {}
            parts = [", ".join(st.get("relations") or [])]
            if "max_distance" in st:
                parts.append(f"hierarchy distance ≤ {st['max_distance']}")
            if "semantic_threshold" in st:
                model = f" (`{snap['semantic_model']}`)" if snap.get("semantic_model") else ""
                parts.append(f"cosine ≥ {st['semantic_threshold']}{model}")
            parts.append(f"{st.get('matching')} matching")
            rows.append(
                [
                    "Loose evaluation",
                    "on: a close risk also counts (" + "; ".join(parts) + "); scores shown with their chance level "
                    f"and chance-corrected; catalogue snapshot `{snap.get('catalogue')}`",
                ]
            )
        else:
            rows.append(["Loose evaluation", "off (run replay with `--eval-mode loose`)"])
    else:
        rows.append(["Ground truth", "none for these cases; correctness not scored"])
    harness = exp.get("harness") or {}
    if exp.get("generated"):
        rows.append(
            [
                "Generated",
                f"{exp['generated'][:16].replace('T', ' ')} UTC by asago-mt {harness.get('version') or '?'}"
                + (f" @ `{str(harness['commit'])[:12]}`" if harness.get("commit") else "")
                + (" (uncommitted changes)" if harness.get("dirty") else ""),
            ]
        )
    return rows


KEY_METRICS = [
    [
        "**Cross-lingual agreement (CLA)**",
        "Overlap (Jaccard) of the risk sets the mapper outputs for two versions of the same policy "
        "(two languages, or a text and its paraphrase)",
        "1 = identical risks, 0 = nothing shared; judge it against RA",
    ],
    [
        "**Rerun agreement (RA)**",
        "The same overlap between two runs of the *same* text: the mapper's own noise",
        "The ceiling for CLA; disagreement only counts beyond it",
    ],
    [
        "**Chance-corrected CLA**",
        "CLA rescaled so that 0 is what two random risk sets of the same sizes would share",
        "Use it to compare settings that output different numbers of risks",
    ],
    [
        "**Consistency index**",
        "CLA ÷ RA",
        "1 = language adds no disagreement beyond rerun noise",
    ],
    [
        "**Loss stage**",
        "For a risk one language found and another missed: the first pipeline stage where it dropped out",
        "Shows which component is language-sensitive (e.g. retrieval, grounding)",
    ],
    [
        "**Retention**",
        "Share of the reference language's risks that another language still retrieves and outputs",
        "Compare with the rerun row; the gap is what translation costs",
    ],
    [
        "**Ground-truth recall / precision**",
        "Strict: exact risk IDs, as upstream `eval`. Loose: a close risk also counts",
        "Upstream pass bar: recall ≥ 0.80 and precision ≥ 0.60; read loose scores chance-corrected",
    ],
]


def _level_cell(block: dict[str, Any]) -> str:
    """``observed (chance-corrected)`` for one agreement level."""
    return f"{_f(block['cross']['estimate'])} ({_f(block.get('cross_chance_corrected'))})"


def counterfactual_markdown(result: dict[str, Any]) -> str:
    """counterfactual.md: what each section swap did to the lost risks."""
    md = [
        "# Counterfactual diagnosis: section swaps",
        "",
        f"Method: {result['method']}. A risk *restored* in every run of the swapped document is lost because of "
        "the follow-up's wording of those sections (all else fixed). *Not restored* means that wording alone does "
        "not explain the loss.",
        "",
        "Summary: " + ", ".join(f"{n} {k}" for k, n in sorted((result.get("summary") or {}).items())),
        "",
        _table(
            ["Follow-up", "Risk", "sections swapped in", "restored runs", "verdict"],
            [
                [
                    f"`{r['follow_up']}`",
                    f"`{r['risk_id']}`",
                    ", ".join(r["units"]),
                    f"{r['restored_runs']}/{r['runs']}",
                    r["verdict"],
                ]
                for r in result.get("results") or []
            ],
        ),
        "",
    ]
    side = [iv for iv in result.get("interventions") or [] if iv.get("side_effects")]
    if side:
        md += [
            "Side effects of each swap besides the targeted risks (gained: in every swapped run and in no original "
            "run; lost: in no swapped run but in some original run):",
            "",
            _table(
                ["Swap", "gained", "lost"],
                [
                    [
                        f"`{iv['follow_up']}` ← {', '.join(iv['units'])}",
                        str(len(iv["side_effects"]["gained"])),
                        str(len(iv["side_effects"]["lost"])),
                    ]
                    for iv in side
                ],
            ),
            "",
        ]
    skipped = result.get("skipped") or []
    if skipped:
        md += [
            f"Skipped: {len(skipped)} lost risks of versions whose sections are not line-aligned with the source.",
            "",
        ]
    return "\n".join(md)


def _property_evidence_section(result: dict[str, Any], max_examples: int) -> list[str]:
    """Every property's evidence with confidence intervals, and the risks whose presence differs most."""
    from asago_mt.summary_report import _ci

    results = (result.get("properties") or {}).get("results") or []
    if not results:
        return []
    md = [
        "### Property evidence",
        "",
        "Estimates with bootstrap confidence intervals (runs resampled within each version; seeded). "
        "Within = rerun agreement J_rerun, pooled over both versions; cross = agreement between versions "
        "J_cross; retention = share of the source runs' risks present in the follow-up runs. The permutation "
        "p-value is evidence of a difference beyond rerun noise; it does not decide the verdict.",
        "",
    ]
    rows = []
    for x in results:
        if x.get("relation", "invariant") != "invariant":
            continue
        e = x["evidence"]
        perm = e.get("permutation_test") or {}
        rows.append(
            [
                x["property_id"],
                f"`{x['source']}` → `{x['follow_up']}`",
                _ci(e["within"]),
                _ci(e["cross"]),
                _ci(e["delta"]),
                _ci(e["chance_corrected_delta"]),
                _ci(e["retention"]),
                _ci(e["violation_rate"]),
                _p(perm.get("p_value")),
            ]
        )
    md += [
        _table(
            [
                "Property",
                "Pair",
                "Within",
                "Cross",
                "ΔJ",
                "ΔJ, chance-corrected",
                "Retention",
                "Violation rate",
                "Permutation p",
            ],
            rows,
        ),
        "",
    ]
    with_levels = [x for x in results if (x.get("evidence") or {}).get("agreement_levels")]
    if with_levels:
        md += [
            "**Agreement levels.** Cross-version agreement at five levels, never replacing exact agreement: "
            "*exact* risk IDs; *taxonomic* (risks the catalogue maps to each other or puts at most 2 steps apart "
            "count as the same); *semantic* (also related matches and embedding cosine ≥ 0.70); *group* (the risk "
            "groups, or themes, the outputs cover, e.g. privacy); *downstream* (the "
            "mitigation actions the risks imply; *coverage* is the share of output risks with any). Looser "
            "levels match more by construction: the chance level is what random outputs of the same sizes "
            "would reach, and *cc* is the chance-corrected value.",
            "",
            _table(
                [
                    "Property",
                    "Pair",
                    "exact",
                    "taxonomic (cc)",
                    "semantic (cc)",
                    "group (cc)",
                    "downstream (cc; coverage)",
                ],
                [
                    [
                        x["property_id"],
                        f"`{x['source']}` → `{x['follow_up']}`",
                        _f(lv["exact"]["cross"]["estimate"]),
                        _level_cell(lv["taxonomic"]),
                        _level_cell(lv["semantic"]),
                        _level_cell(lv["group"]) if "group" in lv else "–",
                        _level_cell(lv["downstream"]) + f"; {_pct(lv['downstream'].get('coverage'))}",
                    ]
                    for x in with_levels
                    if (lv := x["evidence"]["agreement_levels"])
                ],
            ),
            "",
        ]
    failures = (result.get("properties") or {}).get("critical_failures") or []
    if failures:
        md += [
            f"**Critical failures.** {len(failures)} critical risks are stable in a source version and absent from "
            "every run of a follow-up version. *Loss stage* is the first pipeline stage at which the risk was "
            "observed to disappear in the follow-up's runs: an observation, not a proven cause. *Counterfactual*, "
            "when run, is the result of swapping the source's sections that produced the risk into the follow-up "
            "(`asago-mt diagnose`): *restored* is interventional evidence that those sections' wording "
            "causes the loss.",
            "",
            _table(
                ["Property", "Pair", "Risk", "loss stage", "counterfactual", "evidence in the source"],
                [
                    [
                        f["property_id"],
                        f"`{f['source']}` → `{f['follow_up']}`",
                        f"`{f['risk_id']}`",
                        (result.get("stage_labels") or {}).get(f["observed_loss_stage"], f["observed_loss_stage"]),
                        (
                            f"{f['counterfactual']['verdict']} ({', '.join(f['counterfactual']['units'])})"
                            if f.get("counterfactual")
                            else "–"
                        ),
                        _trim(f["evidence_quote"], 140),
                    ]
                    for f in failures[:max_examples]
                ],
            ),
            "",
        ]
    by_cat = (result.get("properties") or {}).get("by_category") or []
    if by_cat:
        top = [c for c in by_cat if c["violations"]][:max_examples]
        md += [
            "**Violations by risk category.** For each relation, the catalogue groups whose stable risks are most "
            "often violated (lost or gained); *share* = violations ÷ stable risks of that group in either version.",
            "",
            _table(
                ["Relation", "Category", "stable risks", "violations", "share"],
                [
                    [
                        c["relation"],
                        c["category_name"],
                        str(c["risks"]),
                        str(c["violations"]),
                        _pct(c["violation_rate"]),
                    ]
                    for c in top
                ],
            ),
            "",
        ]
    sections = (result.get("properties") or {}).get("by_section") or []
    if sections:
        follows = sorted({r["follow_up"] for r in sections})
        cell = {(r["section"], r["follow_up"]): r for r in sections}
        md += [
            "**Section-level properties.** Each section of the policy run on its own: the property verdict per "
            "section and follow-up version, with ΔJ (and critical recall when a severity policy applies).",
            "",
            _table(
                ["Section"] + [f"`{f}`" for f in follows],
                [
                    [sec]
                    + [
                        (
                            f"{c['verdict']} ({_f(c['delta'])}"
                            + (f"; crit {_f(c['critical_recall'])}" if c.get("critical_recall") is not None else "")
                            + ")"
                        )
                        if (c := cell.get((sec, f)))
                        else "–"
                        for f in follows
                    ]
                    for sec in dict.fromkeys(r["section"] for r in sections)
                ],
            ),
            "",
        ]
    derived = [x for x in results if x.get("relation", "invariant") != "invariant"]
    if derived:
        md += [
            "**Meaning-changing relations.** Containment: R_rerun = how well the contained version's reruns "
            "retain each other's risks, R_cross = how well the other version retains them. Expected effect: "
            "each expected risk or catalogue group, with the runs that list it in each version; *not testable* "
            "when the source leaves no room for the change.",
            "",
        ]
        for x in derived:
            e = x["evidence"]
            md += [
                f"`{x['source']}` → `{x['follow_up']}` ({x['property_id']}, {x['relation']}): **{x['verdict']}**. "
                + (
                    f"R_rerun {_ci(e.get('containment_rerun'))}, R_cross {_ci(e.get('containment_cross'))}, "
                    f"ΔR {_ci(e.get('containment_drop'))}. "
                    if "containment_drop" in e
                    else ""
                )
                + (f"Expected effect from: {x['expected_basis']}" if x.get("expected_basis") else "")
                + ("" if x.get("expected_reviewed") in (None, True) else " (not reviewed by a person)")
                + ".",
                "",
            ]
            if x.get("expected_effect"):
                md += [
                    _table(
                        ["Expected", "item", "source runs", "follow-up runs", "verdict", "reason"],
                        [
                            [
                                f"{d['expected']} ({d['kind']})",
                                f"`{d['item']}`",
                                f"{d['source'][0]}/{d['source'][1]}",
                                f"{d['follow_up'][0]}/{d['follow_up'][1]}",
                                d["verdict"] or "not testable",
                                d["reason"],
                            ]
                            for d in x["expected_effect"][:max_examples]
                        ],
                    ),
                    "",
                ]
    md += [
        "**Risk presence.** p(r) = share of a version's runs that list risk r, with a Wilson interval; "
        "Δp = p(source) − p(follow-up) with Newcombe's interval. Largest |Δp| first"
        + (f"; at most {max_examples} per pair (all are in report.json)." if max_examples else "."),
        "",
    ]
    for x in results:
        if "risk_presence" not in x:
            continue
        rp = [d for d in x["risk_presence"] if (d["difference"]["estimate"] or 0) != 0][:max_examples]
        if not rp:
            continue
        md += [f"`{x['source']}` → `{x['follow_up']}` ({x['property_id']}):", ""]
        md += [
            _table(
                ["Risk", "source", "follow-up", "Δp [CI]", "verdict"],
                [
                    [
                        f"`{d['risk_id']}`",
                        f"{d['source'][0]}/{d['source'][1]}",
                        f"{d['follow_up'][0]}/{d['follow_up'][1]}",
                        _ci(d["difference"]),
                        d["verdict"] or "–",
                    ]
                    for d in rp
                ],
            ),
            "",
        ]
    return md


def render_markdown(result: dict[str, Any], *, title: str, missing: list[str], max_examples: int = 25) -> str:
    inv = result["inventory"]
    cons = result["consistency"]
    loc = result["localisation"]
    labels = result["stage_labels"]
    ref = result["options"]["reference"]
    langs = inv["languages"]
    rerun, cross = cons["rerun"], cons["cross_lingual"]
    md: list[str] = [f"# {title}: detailed results", ""]
    md += [
        "Every table and every risk in full. For the overview (key findings, experiment setup, main results), "
        "read `report.md` in the same folder first.",
        "",
    ]

    md += ["## Evaluation settings", "", _table(["Setting", "Value"], settings_rows(result)), ""]
    md += ["## Key metrics", "", _table(["Metric", "What it measures", "How to read it"], KEY_METRICS), ""]

    # Headline
    att = loc["stage_attribution"]
    pooled = att["pooled"]
    top = sorted(pooled.get("shares", {}).items(), key=lambda kv: -(kv[1] or 0))[:2]
    cap = loc["retrieval_cap"]
    md += ["## Summary", ""]
    md += [
        _table(
            ["Measure", "Value"],
            [
                ["Rerun agreement (RA)", _f(rerun["mean"])],
                [f"Cross-lingual agreement (CLA), `{ref}` vs other languages", _f(cross["reference_vs_others"])],
                [
                    f"Chance-corrected CLA, `{ref}` vs other languages",
                    _f(cross.get("reference_vs_others_chance_corrected")),
                ],
                ["Consistency index (CLA ÷ RA)", _f(cons["consistency_index"])],
                [f"CLA, `{ref}` vs others, stable risks only", _f(cross["reference_vs_others_stable"])],
                ["CLA, all language pairs", _f(cross["all_pairs"])],
                *[
                    [
                        f"Agreement, `{ref}` vs its variant `{v}` (same language; chance-corrected in brackets)",
                        f"{_f(p['mean'])} ({_f(p['chance_corrected_mean'])})",
                    ]
                    for v, p in (cross.get("reference_vs_variants") or {}).items()
                ],
                [
                    "Loss stage (most common, pooled over pairs)",
                    ", ".join(f"{labels[s]} {_pct(v)}" for s, v in top) or "–",
                ],
                ["Runs that hit the retrieval candidate cap", f"{cap['runs_hitting_cap']} of {cap['runs']}"],
            ],
        ),
        "",
    ]
    from asago_mt.summary_report import properties_table, relations_table

    md += relations_table(result, heading="##")
    md += properties_table(result, heading="##")
    md += _property_evidence_section(result, max_examples)
    warns = _warnings(result, missing)
    if warns:
        md += ["**Read with care**", ""] + [f"- {w}" for w in warns] + [""]

    md += ["## Cross-lingual agreement (CLA): do all language versions yield the same risks?", ""]
    rows = [
        [
            "rerun agreement (RA): same text twice",
            _f(rerun["mean"]),
            _f(rerun.get("chance_corrected_mean")),
            "–",
            str(rerun["n_cases"]) + " cases",
        ]
    ]
    for name, p in cross["pairs"].items():
        rows.append(
            [
                name.replace("-", " vs "),
                _f(p["mean"]),
                _f(p.get("chance_corrected_mean")),
                _f(p["stable_mean"]),
                f"{p['n_intents']} intents",
            ]
        )
    md += [_table(["Comparison", "CLA", "Chance-corrected CLA", "CLA, stable risks", "n"], rows), ""]
    universe = cross.get("output_universe") or []
    md += [
        "Chance-corrected CLA rescales Jaccard so that 0 is what two random sets of the same sizes would "
        "share and 1 is identical; it stops configurations that return many risks from looking more consistent. "
        + (
            f"Universe: {', '.join(map(str, universe))} risk IDs the mapper could output (from its log)."
            if universe
            else "Not available: the mapper logs did not give the catalogue size."
        ),
        "",
    ]
    md += [
        "Rerun agreement (RA) by language: "
        + ", ".join(f"`{lang}` {_f(v)}" for lang, v in rerun["by_language"].items()),
        "",
    ]

    md += _statistics_section(result, max_examples)

    md += ["### Per intent", ""]
    others = [lang for lang in langs if lang != ref]
    header = (
        ["Intent"]
        + [f"rerun {lang}" for lang in langs]
        + [f"{ref}↔{lang}" for lang in others]
        + ["empty", "avg size", "chunks"]
    )
    rows = []
    for row in result["per_intent"]:
        rows.append(
            [row["intent"] + (" ⚠" if row["all_empty_warning"] else "")]
            + [_f(row["rerun"].get(lang)) for lang in langs]
            + [_f(row["vs_reference"].get(lang)) for lang in others]
            + [row["empty_total"], " / ".join(_f(row["size"].get(lang), 1) for lang in langs)]
            + [" / ".join(_f(row.get("chunks", {}).get(lang), 0) for lang in langs)]
        )
    md += [_table(header, rows), ""]

    stages = [
        s.value
        for s in PIPELINE_ORDER
        if any(s.value in b.get("counts", {}) for b in [att["pooled"], att["rerun_baseline"], *att["by_pair"].values()])
    ]
    md += ["## Loss stage: where do differing risks drop out?", ""]
    md += [
        "Each risk in one run's final list but not the other's is traced, in the run that lacks it, "
        "to the first stage where it disappeared. The rerun row shows where noise alone loses risks; "
        "a stage matters for language only where its share rises above that row.",
        "",
    ]
    rows = [_stage_row("rerun baseline", att["rerun_baseline"], stages)]
    rows += [_stage_row(k.replace("-", " vs "), v, stages) for k, v in att["by_pair"].items()]
    rows.append(_stage_row("**pooled (all pairs)**", att["pooled"], stages))
    md += [_table(["Comparison", "differing"] + [labels[s] for s in stages], rows), ""]

    if att["lost_in_vs_reference"]:
        md += [f"Lost in each language, in pairs with `{ref}`:", ""]
        rows = [_stage_row(f"lost in `{lang}`", b, stages) for lang, b in att["lost_in_vs_reference"].items()]
        md += [_table(["Language", "losses"] + [labels[s] for s in stages], rows), ""]

    ret = loc["retention"]
    if ret:
        md += [
            "### Retention: how many reference risks survive in each language?",
            "",
            f"Share of the risks in each `{ref}` run's final list that are still present after retrieval and at the "
            "end, in another rerun (noise) or in each other language. Gaps are in points against the rerun.",
            "",
        ]
        rows = []
        for key, v in ret.items():
            gap_r = v.get("after_retrieval_gap_points")
            gap_f = v.get("final_gap_points")
            rows.append(
                [
                    key,
                    str(v["reference_risks"]),
                    _pct(v["after_retrieval"]) + (f" ({gap_r:+.0f})" if gap_r is not None else ""),
                    _pct(v["final"]) + (f" ({gap_f:+.0f})" if gap_f is not None else ""),
                ]
            )
        md += [_table(["Compared with", f"{ref} risks", "after retrieval", "final list"], rows), ""]

    ql = loc["query_language"]
    sig = loc.get("retrieval_signals") or {}
    if sig:
        md += [
            "### How final risks were matched",
            "",
            "Retrieval fuses a keyword ranking (BM25) and an embedding ranking against the English risk "
            "catalogue. A language whose risks rarely have a BM25 match depends on the embedding alone; a larger "
            "embedding distance means weaker semantic matches.",
            "",
            _table(
                ["Language", "final risks (all runs)", "with a BM25 match", "median embedding distance"],
                [
                    [
                        f"`{lang}`",
                        str(v["final_risks"]),
                        _pct(v["bm25_match_share"]),
                        _f(v["median_embedding_distance"], 3),
                    ]
                    for lang, v in sig.items()
                ],
            ),
            "",
        ]
    md += ["### Query language", "", "Majority language of each run's generated queries.", ""]
    qlangs = sorted({q for d in ql["by_language"].values() for q in d})
    if not qlangs or qlangs == ["none"]:
        md += ["No run has generated queries (query generation was off), so there is nothing to compare.", ""]
    else:
        rows = [[f"`{lang}` input"] + [str(ql["by_language"][lang].get(q, 0)) for q in qlangs] for lang in langs]
        md += [_table(["Input"] + [f"queries in {q}" for q in qlangs], rows), ""]
    if ql["agreement_with_reference"]:
        md += [
            f"Agreement with `{ref}` for non-`{ref}` runs, by query language: "
            + ", ".join(
                f"{g.replace('_', ' ')} {_f(v['mean'])} ({v['runs']} runs)"
                for g, v in ql["agreement_with_reference"].items()
            ),
            "",
        ]
    md += [
        "Retrieval cap hits by language: " + ", ".join(f"`{lang}` {v}" for lang, v in cap["by_language"].items()),
        "",
    ]

    md += _gold_section(result, max_examples)

    losses = result["consistent_losses"]
    md += ["## Consistent losses, explained", ""]
    md += [
        "Risks found in every run of one language and in no run of another. Rerun noise cannot explain these. "
        f"{len(losses)} found"
        + (f"; the first {max_examples} are shown (all are in report.json)." if len(losses) > max_examples else "."),
        "",
    ]
    for v in losses[:max_examples]:
        md += [
            f"### {v['intent']} · `{v['risk_id']}`" + (f" — {v['risk_name']}" if v["risk_name"] else ""),
            "",
            f"Kept in `{v['kept_in']}` ({v['kept_runs']} runs), lost in `{v['lost_in']}` ({v['lost_runs']} runs). "
            f"Main stage: **{labels[v['stage']]}**.",
            "",
        ]
        ev = v["losses"][0]["details"].get("kept_evidence") or []
        if ev:
            md += [f"- Evidence in `{v['kept_in']}`: “{_trim(ev[0])}”"]
        # Runs whose explanation is identical are listed together.
        groups: dict[tuple[str, ...], list[str]] = {}
        for loss in v["losses"]:
            d = loss["details"]
            body = [f"{labels[loss['stage']]}: {loss['reason']}"]
            if loss["stage"] == "retrieval":
                q = d.get("queries") or []
                if q:
                    body.append(
                        f"  - its queries: {'; '.join(_trim(x, 90) for x in q[:4])}" + (" …" if len(q) > 4 else "")
                    )
            for vd in (d.get("verdicts") or [])[:3]:
                bits = [f"accepted={vd['accepted']}"]
                if vd.get("confidence"):
                    bits.append(f"confidence={vd['confidence']}")
                if vd.get("justification"):
                    bits.append(f"“{_trim(vd['justification'], 160)}”")
                body.append(f"  - verdict {vd['call']}: " + ", ".join(bits))
            groups.setdefault(tuple(body), []).append(loss["lost_by"])
        for lines, runs in groups.items():
            who = f"`{runs[0]}`" if len(runs) == 1 else f"{len(runs)} runs ({', '.join(f'`{x}`' for x in runs)})"
            md.append(f"- {who} · {lines[0]}")
            md += list(lines[1:])
        md.append("")

    md += ["## Configuration", "", "```"]
    md += [f"{k}: {v}" for k, v in sorted(inv["config"].items())]
    md += ["```", ""]
    prov = inv.get("provenance") or {}
    rows = []
    if prov.get("runs_with_record"):
        rows += [
            ["Mapper commit", ", ".join(c[:12] for c in prov["mapper_commits"])],
            [
                "Risk catalogue (fingerprint / checkout commit)",
                ", ".join(prov["catalogues"]) + " / " + ", ".join(c[:12] for c in prov["catalogue_commits"]),
            ],
            ["Mapper time (sum over runs)", f"{prov['seconds'] / 60:.1f} min"],
        ]
    tok = prov.get("token_usage") or {}
    if tok:
        rows.append(
            [
                "LLM tokens (prompt / completion / calls)",
                " / ".join(str(tok.get(k, "–")) for k in ("prompt_tokens", "completion_tokens", "calls")),
            ]
        )
    if prov.get("cost") is not None:
        rows.append(["Cost", f"{prov['cost']:.4f} {prov.get('currency') or ''}".strip()])
    rows.append(["Runs with a run record", f"{prov.get('runs_with_record', 0)} of {inv['runs']}"])
    md += [_table(["Provenance", "Value"], rows), ""]
    return "\n".join(md)
