"""Cross-lingual consistency analysis over replayed mapper traces.

Answers the two Part 1 research questions without labels:

* cross-lingual agreement (CLA) - do language versions of one AI policy yield the
  same risks, compared against the mapper's own rerun agreement?
* loss stage - for each differing risk, at which stage did the run that
  lacks it lose it?

Gold labels are optional; when present they add per-language correctness.
"""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from typing import Any, Literal

from asago_mt.adapters.policy_mapper import RunTrace, parent_id
from asago_mt.catalogue_graph import DEFAULT_SNAPSHOT, CatalogueGraph, LooseSettings, loose_eval
from asago_mt.gold_eval import GroundTruth, classify_gold_risk, evaluate_run, locate_evidence
from asago_mt.localise import PIPELINE_ORDER, Loss, Stage, locate_loss
from asago_mt.metrics import (
    EmptyPolicy,
    Pairing,
    chance_corrected_jaccard,
    cross_pairs,
    jaccard,
    mean,
    ratio,
    stable_set,
    stdev,
    within_pairs,
)
from asago_mt.properties import PropertySpec, default_properties
from asago_mt.properties.aggregate import across_policies
from asago_mt.properties.agreement import AgreementLevels
from asago_mt.properties.relations import add_provisional, evaluate_relation
from asago_mt.properties.stages import evaluate_stages
from asago_mt.querylang import query_language
from asago_mt.review import PROVISIONAL_REASON, load_review, review_path, validity
from asago_mt.schema import Case, ExpectedEffect, invariant_families
from asago_mt.severity import UNIFORM_KEY, Severity, SeverityPolicy, load_policies, uniform_policy
from asago_mt.stats import bh_adjust, language_permutation_test, min_fisher_p, risk_presence_tests
from asago_mt.transformations import REGISTRY, infer_transformation


@dataclass
class Options:
    reference: str = "en"
    languages: tuple[str, ...] = ()
    pairing: Pairing = "all"
    empty: EmptyPolicy = "one"
    stable_threshold: float = 1.0
    max_examples: int = 25
    alpha: float = 0.05
    max_permutations: int = 20000
    seed: int = 0
    gold_min_recall: float = 0.80  # upstream `asago-policy-mapper eval` pass thresholds
    gold_min_precision: float = 0.60
    loose: LooseSettings | None = None  # also score in loose mode (close risks count)
    catalogue_graph: Path | None = None  # catalogue snapshot for loose mode (default: the bundled one)
    properties: tuple[PropertySpec, ...] | None = None  # properties to verify (default: the built-in ones)
    severity_dir: Path | None = None  # severity policies, <domain>.yaml (none: no severity checks)
    # A case whose domain has no policy: "none" (no severity evidence) or "uniform" (every risk equal).
    severity_fallback: Literal["none", "uniform"] = "none"
    semantic_validity: bool = True  # read each follow-up's equivalence review; act on its status
    agreement_levels: bool = True  # report taxonomic / semantic / group / downstream agreement too


def _r(x: float | None, nd: int = 3) -> float | None:
    return None if x is None else round(x, nd)


def _portable(arg: str) -> str:
    """A mapper argument fit to publish: an absolute path becomes ``…/<last part>``, so a report never
    records a directory of the machine it ran on (the run records keep the full path)."""
    import os

    if arg.startswith("/"):
        return "…/" + os.path.basename(os.path.normpath(arg))
    return arg


def _loose_agg(ls: list[dict[str, Any]]) -> dict[str, Any]:
    """Mean (± sd) of loose scores over runs, with the chance level and chance-corrected scores."""

    def m(xs: list[float | None]) -> float | None:
        vals = [x for x in xs if x is not None]
        return _r(sum(vals) / len(vals)) if vals else None

    out: dict[str, Any] = {}
    for k in ("recall", "precision", "f1", "on_topic"):
        out[k] = _r(mean(e[k] for e in ls))
        out[f"{k}_sd"] = _r(stdev(e[k] for e in ls))
    out["chance"] = {k: m([e["chance"][k] for e in ls]) for k in ("recall", "precision", "on_topic")}
    for k in ("recall", "precision", "on_topic"):
        out[f"{k}_chance_corrected"] = m([e[f"{k}_chance_corrected"] for e in ls])
    rels = list(ls[0]["by_relation"])
    out["by_relation"] = {r: _r(mean(e["by_relation"][r] for e in ls), 1) for r in rels}
    out["expected"] = ls[0]["expected"]
    return out


def _stage_counts(losses: list[Loss]) -> dict[str, Any]:
    c = Counter(loss.stage.value for loss in losses)
    total = sum(c.values())
    return {
        "total": total,
        "counts": {s.value: c.get(s.value, 0) for s in PIPELINE_ORDER if c.get(s.value)},
        "shares": {s.value: _r(ratio(c.get(s.value, 0), total)) for s in PIPELINE_ORDER if c.get(s.value)},
    }


def _loss_dict(loss: Loss) -> dict[str, Any]:
    return {
        "risk_id": loss.risk_id,
        "stage": loss.stage.value,
        "reason": loss.reason,
        "kept_by": loss.kept_by,
        "lost_by": loss.lost_by,
        "details": loss.details,
    }


class Analysis:
    def __init__(self, cases: dict[str, Case], runs: dict[str, list[RunTrace]], options: Options):
        # Cases made by a meaning-changing transformation (``derived``) are kept apart: they are
        # evaluated by their declared relation only and never enter the invariant analysis
        # (agreement, statistics, localisation, ground truth), whose numbers stay as they were.
        self.all_cases = cases
        self.all_runs = {cid: sorted(rs, key=lambda r: r.run_id) for cid, rs in runs.items()}
        self.cases = {cid: c for cid, c in cases.items() if not c.derived}
        self.runs = {cid: rs for cid, rs in self.all_runs.items() if cid in self.cases}
        self.derived_cases = {cid: c for cid, c in cases.items() if c.derived}
        self.opt = options
        self.families = self._families()
        # The comparison axis is the *version*: a language, or a language plus a same-language
        # variant such as a paraphrase (``en/para_light``). Variants of the reference language
        # are listed right after it.
        langs = {c.version for c in self.cases.values()}
        if options.languages:
            self.languages = [lang for lang in options.languages if lang in langs]
        else:
            ref_lang = options.reference.split("/")[0]
            rest = sorted(langs - {options.reference}, key=lambda v: (v.split("/")[0] != ref_lang, v))
            self.languages = [options.reference] + rest
        self.languages = [lang for lang in self.languages if lang in langs]
        self._loose: dict[tuple[str, str], dict[str, Any]] = {}  # (case, run) -> loose_eval result
        self._graph: CatalogueGraph | None = None
        self._levels_cache: AgreementLevels | None = None
        self._policies_cache: dict[str, SeverityPolicy] | None = None
        self._validity_cache: dict[tuple[str, str], dict[str, Any]] = {}

    # ---- structure ---------------------------------------------------------

    def _families(self) -> dict[str, dict[str, str]]:
        """intent -> {language: case_id}, for invariant families with runs."""
        fams: dict[str, dict[str, str]] = {}
        for comp in invariant_families(self.cases.values()):
            by_lang: dict[str, str] = {}
            for cid in comp:
                c = self.cases[cid]
                if c.version in by_lang:
                    raise ValueError(
                        f"family {comp} has two cases of version {c.version!r}; the analysis needs one per version"
                    )
                by_lang[c.version] = cid
            intent = self.cases[comp[0]].intent
            if intent in fams:
                raise ValueError(
                    f"intent {intent!r} has two separate invariant families ({sorted(fams[intent].values())} and "
                    f"{comp}); link them by invariant relations or give them different intents"
                )
            fams[intent] = by_lang
        return dict(sorted(fams.items()))

    def _lang_pairs(self) -> list[tuple[str, str]]:
        return list(combinations(self.languages, 2))

    def _runs_of(self, intent: str, lang: str) -> list[RunTrace]:
        cid = self.families.get(intent, {}).get(lang)
        return self.runs.get(cid, []) if cid else []

    # ---- inventory and comparability ---------------------------------------

    def inventory(self) -> dict[str, Any]:
        n_runs = {cid: len(self.runs.get(cid, [])) for cid in sorted(self.cases)}
        configs: dict[str, list[str]] = defaultdict(list)
        cfg_values: dict[str, dict[str, Any]] = {}
        for rs in self.runs.values():
            for r in rs:
                cfg = r.comparable_config()
                key = repr(sorted(cfg.items()))
                configs[key].append(r.run_id)
                cfg_values[key] = cfg
        differing: dict[str, list[Any]] = {}
        if len(configs) > 1:
            all_keys = set().union(*(c.keys() for c in cfg_values.values()))
            for k in sorted(all_keys):
                vals = {repr(c.get(k)) for c in cfg_values.values()}
                if len(vals) > 1:
                    differing[k] = sorted(vals)
        reference_cfg = next(iter(cfg_values.values()), {})
        all_runs = [r for rs in self.runs.values() for r in rs]
        stages_run = {
            "query_gen": any(r.query_gen_enabled for r in all_runs),
            "judge": any(r.config.get("use_cross_encoder") and not r.config.get("no_judge") for r in all_runs),
            "grounding": any(r.grounding_enabled for r in all_runs),
        }
        return {
            "machine_translated": sorted(
                cid for cid, c in self.cases.items() if c.provenance.get("translation") == "machine"
            ),
            "translation_review": {
                cid: c.provenance.get("reviewed", "no")
                for cid, c in sorted(self.cases.items())
                if c.provenance.get("translation") == "machine"
            },
            "machine_paraphrased": sorted(
                cid for cid, c in self.cases.items() if c.provenance.get("paraphrase") == "machine"
            ),
            "paraphrase_review": {
                cid: c.provenance.get("reviewed", "no")
                for cid, c in sorted(self.cases.items())
                if c.provenance.get("paraphrase") == "machine"
            },
            "stages_run": stages_run,
            "cases": len(self.cases),
            "cases_with_runs": sum(1 for n in n_runs.values() if n),
            "runs": sum(n_runs.values()),
            "runs_per_case": n_runs,
            "intents": list(self.families),
            "languages": self.languages,
            "reference_language": self.opt.reference,
            "models": sorted({str(r.model) for rs in self.runs.values() for r in rs}),
            "configurations": len(configs),
            "config_differences": differing,
            "config": reference_cfg,
            "provenance": self._provenance(all_runs),
        }

    @staticmethod
    def _provenance(all_runs: list[RunTrace]) -> dict[str, Any]:
        """What the runner's run records say about mapper, catalogue and cost (absent for older runs)."""
        recs = [r.record for r in all_runs if r.record.get("record_version")]
        tokens: Counter[str] = Counter()
        for r in all_runs:
            for k, v in r.token_usage.items():
                if isinstance(v, int | float):
                    tokens[k] += int(v)
        costs = [rec.get("cost") for rec in recs]
        currencies = sorted({str(rec["currency"]) for rec in recs if rec.get("currency")})
        return {
            "runs_with_record": len(recs),
            "runs_without_record": len(all_runs) - len(recs),
            "mapper_commits": sorted({str((rec.get("mapper") or {}).get("commit")) for rec in recs}),
            "catalogues": sorted({str((rec.get("catalogue") or {}).get("id")) for rec in recs}),
            "catalogue_commits": sorted({str((rec.get("catalogue") or {}).get("commit")) for rec in recs}),
            "token_usage": dict(sorted(tokens.items())),
            "cost": round(sum(c for c in costs if c is not None), 6)
            if recs and len(recs) == len(all_runs) and None not in costs
            else None,
            "currency": currencies[0] if len(currencies) == 1 else None,
            "seconds": round(sum(float(rec.get("seconds") or 0) for rec in recs), 1),
        }

    # ---- cross-lingual agreement --------------------------------------------------

    def rerun_agreement(self) -> dict[str, Any]:
        per_case: dict[str, float | None] = {}
        empty_pairs = 0
        for cid, rs in self.runs.items():
            vals = []
            for a, b in within_pairs(rs):
                if not a.final and not b.final:
                    empty_pairs += 1
                vals.append(jaccard(a.final_ids, b.final_ids, self.opt.empty))
            per_case[cid] = mean(vals)
        by_lang = {
            lang: _r(mean(v for cid, v in per_case.items() if self.cases[cid].version == lang))
            for lang in self.languages
        }
        cc_case: dict[str, float | None] = {}
        for cid, rs in self.runs.items():
            universe = self._universe(rs)
            cc_case[cid] = mean(
                chance_corrected_jaccard(a.final_ids, b.final_ids, universe) for a, b in within_pairs(rs)
            )
        return {
            "mean": _r(mean(per_case.values())),
            "chance_corrected_mean": _r(mean(cc_case.values())),
            "stdev": _r(stdev(per_case.values())),
            "n_cases": sum(1 for v in per_case.values() if v is not None),
            "by_language": by_lang,
            "per_case": {k: _r(v) for k, v in sorted(per_case.items())},
            "empty_pairs": empty_pairs,
        }

    def _universe(self, runs: list[RunTrace]) -> int | None:
        sizes = {int(n) for r in runs if (n := r.record.get("indexed_risks")) is not None}
        return next(iter(sizes)) if len(sizes) == 1 else None

    def cross_agreement(self) -> dict[str, Any]:
        pairs: dict[str, dict[str, Any]] = {}
        empty_pairs = 0
        for la, lb in self._lang_pairs():
            per_intent: dict[str, float | None] = {}
            per_intent_stable: dict[str, float | None] = {}
            per_intent_cc: dict[str, float | None] = {}
            for intent in self.families:
                ra, rb = self._runs_of(intent, la), self._runs_of(intent, lb)
                if not ra or not rb:
                    continue
                vals = []
                universe = self._universe(ra + rb)
                cc = []
                for a, b in cross_pairs(ra, rb, self.opt.pairing):
                    if not a.final and not b.final:
                        empty_pairs += 1
                    vals.append(jaccard(a.final_ids, b.final_ids, self.opt.empty))
                    cc.append(chance_corrected_jaccard(a.final_ids, b.final_ids, universe))
                per_intent[intent] = mean(vals)
                per_intent_cc[intent] = mean(cc)
                sa = stable_set([r.final_ids for r in ra], self.opt.stable_threshold)
                sb = stable_set([r.final_ids for r in rb], self.opt.stable_threshold)
                per_intent_stable[intent] = jaccard(sa, sb, self.opt.empty)
            pairs[f"{la}-{lb}"] = {
                "languages": [la, lb],
                "mean": _r(mean(per_intent.values())),
                "stdev": _r(stdev(per_intent.values())),
                "stable_mean": _r(mean(per_intent_stable.values())),
                "chance_corrected_mean": _r(mean(per_intent_cc.values())),
                "n_intents": len(per_intent),
                "per_intent": {k: _r(v) for k, v in per_intent.items()},
            }
        ref = self.opt.reference

        def base(v: str) -> str:
            return v.split("/")[0]

        # "Others" are other LANGUAGES; same-language variants (paraphrases) of the reference are
        # reported apart, so the cross-lingual number keeps its meaning and they can be compared.
        ref_pairs = [
            p for p in pairs.values() if ref in p["languages"] and base(p["languages"][0]) != base(p["languages"][1])
        ]
        variant_pairs = [
            p for p in pairs.values() if ref in p["languages"] and base(p["languages"][0]) == base(p["languages"][1])
        ]
        lingual = [p for p in pairs.values() if base(p["languages"][0]) != base(p["languages"][1])]
        return {
            "pairs": pairs,
            "reference_vs_others": _r(mean(p["mean"] for p in ref_pairs)),
            "reference_vs_others_stable": _r(mean(p["stable_mean"] for p in ref_pairs)),
            "reference_vs_others_chance_corrected": _r(mean(p["chance_corrected_mean"] for p in ref_pairs)),
            "reference_vs_variants": {
                p["languages"][1] if p["languages"][0] == ref else p["languages"][0]: {
                    "mean": p["mean"],
                    "chance_corrected_mean": p["chance_corrected_mean"],
                    "stable_mean": p["stable_mean"],
                }
                for p in variant_pairs
            },
            "output_universe": sorted(
                {r.record.get("indexed_risks") for rs in self.runs.values() for r in rs} - {None}
            ),
            "all_pairs": _r(mean(p["mean"] for p in lingual)),
            "empty_pairs": empty_pairs,
        }

    def per_intent(self) -> list[dict[str, Any]]:
        rows = []
        ref = self.opt.reference
        for intent in self.families:
            row: dict[str, Any] = {
                "intent": intent,
                "rerun": {},
                "vs_reference": {},
                "empty": {},
                "size": {},
                "chunks": {},
                "chars_per_chunk": {},
            }
            ref_runs = self._runs_of(intent, ref)
            for lang in self.languages:
                rs = self._runs_of(intent, lang)
                if not rs:
                    continue
                row["rerun"][lang] = _r(
                    mean(jaccard(a.final_ids, b.final_ids, self.opt.empty) for a, b in within_pairs(rs))
                )
                row["empty"][lang] = f"{sum(1 for r in rs if not r.final)}/{len(rs)}"
                row["size"][lang] = _r(mean(len(r.final) for r in rs), 1)
                row["chunks"][lang] = _r(mean(r.n_chunks for r in rs), 1)
                cid = self.families[intent][lang]
                n_chars = self._text_chars(cid)
                if n_chars is not None and row["chunks"][lang]:
                    row["chars_per_chunk"][lang] = round(n_chars / row["chunks"][lang])
                if lang != ref and ref_runs:
                    row["vs_reference"][lang] = _r(
                        mean(
                            jaccard(a.final_ids, b.final_ids, self.opt.empty)
                            for a, b in cross_pairs(ref_runs, rs, self.opt.pairing)
                        )
                    )
            n_runs = sum(len(self._runs_of(intent, lang)) for lang in self.languages)
            n_empty = sum(1 for lang in self.languages for r in self._runs_of(intent, lang) if not r.final)
            row["all_empty_warning"] = n_runs > 0 and n_empty >= math.ceil(0.75 * n_runs)
            row["empty_total"] = f"{n_empty}/{n_runs}"
            rows.append(row)
        return rows

    # ---- statistics: is CLA lower than rerun noise explains? ------------

    def statistics(self) -> dict[str, Any]:
        """Permutation test per (intent, language pair); Fisher test per risk with BH correction."""
        alpha = self.opt.alpha
        tests: list[dict[str, Any]] = []
        risk_rows: list[dict[str, Any]] = []
        for intent in self.families:
            for la, lb in self._lang_pairs():
                ra = [r.final_ids for r in self._runs_of(intent, la)]
                rb = [r.final_ids for r in self._runs_of(intent, lb)]
                if not ra or not rb:
                    continue
                perm = language_permutation_test(
                    ra, rb, empty=self.opt.empty, max_permutations=self.opt.max_permutations, seed=self.opt.seed
                )
                if perm.p_value is None or perm.min_p is None:
                    verdict = "not testable (needs ≥ 2 runs per language)"
                elif perm.p_value <= alpha:
                    verdict = "language effect"
                elif perm.min_p > alpha:
                    verdict = "inconclusive (too few runs)"
                else:
                    verdict = "consistent within noise"
                risks = risk_presence_tests(ra, rb)
                tests.append(
                    {
                        "intent": intent,
                        "languages": [la, lb],
                        "runs": [len(ra), len(rb)],
                        "within": _r(perm.within),
                        "cross": _r(perm.cross),
                        "delta": _r(perm.delta),
                        "p_value": _r(perm.p_value, 4),
                        "min_p": _r(perm.min_p, 4),
                        "permutations": perm.permutations,
                        "exact": perm.exact,
                        "verdict": verdict,
                        "risks_compared": len(risks),
                        "min_risk_p": _r(min_fisher_p(len(ra), len(rb)), 4),
                    }
                )
                for rt in risks:
                    risk_rows.append(
                        {
                            "intent": intent,
                            "languages": [la, lb],
                            "risk_id": rt.risk_id,
                            "present": [rt.present_a, rt.present_b],
                            "runs": [rt.runs_a, rt.runs_b],
                            "p": rt.p_value,
                        }
                    )
        qs = bh_adjust([row["p"] for row in risk_rows])
        for row, q in zip(risk_rows, qs, strict=True):
            row["q"] = q
        for pair in tests:
            key = (pair["intent"], tuple(pair["languages"]))
            mine = [row for row in risk_rows if (row["intent"], tuple(row["languages"])) == key]
            differing = [
                row for row in mine if row["present"][0] / row["runs"][0] != row["present"][1] / row["runs"][1]
            ]
            sig = [row for row in mine if row["q"] <= alpha]
            pair["risks_differing"] = len(differing)
            pair["risks_significant"] = len(sig)
            pair["risks_only_in"] = {
                pair["languages"][0]: sum(1 for row in sig if row["present"][0] > row["present"][1]),
                pair["languages"][1]: sum(1 for row in sig if row["present"][1] > row["present"][0]),
            }
        significant = sorted(
            ({**row, "p": _r(row["p"], 4), "q": _r(row["q"], 4)} for row in risk_rows if row["q"] <= alpha),
            key=lambda row: (row["q"], row["intent"], row["languages"], row["risk_id"]),
        )
        # One row per risk that differs significantly in at least one pair: presence in every language.
        matrix: list[dict[str, Any]] = []
        for intent in self.families:
            sig_pairs: dict[str, list[str]] = defaultdict(list)
            for row in significant:
                if row["intent"] == intent:
                    sig_pairs[row["risk_id"]].append("-".join(row["languages"]))
            presence = {
                lang: [r.final_ids for r in self._runs_of(intent, lang)]
                for lang in self.languages
                if self._runs_of(intent, lang)
            }
            for rid, pairs_ in sig_pairs.items():
                matrix.append(
                    {
                        "intent": intent,
                        "risk_id": rid,
                        "presence": {lang: [sum(rid in s for s in sets), len(sets)] for lang, sets in presence.items()},
                        "significant_pairs": sorted(pairs_),
                    }
                )
        matrix.sort(key=lambda m: (-len(m["significant_pairs"]), m["intent"], m["risk_id"]))
        return {
            "alpha": alpha,
            "correction": "Benjamini-Hochberg over every (intent, language pair, risk) test",
            "risk_matrix": matrix,
            "language_pairs": tests,
            "significant_risks": significant,
            "risk_tests": len(risk_rows),
        }

    def retrieval_signals(self) -> dict[str, Any]:
        """How the final risks were matched, per language: BM25 hits and embedding distance.

        Hybrid retrieval fuses a lexical (BM25) and a semantic (embedding) ranking against an
        English risk catalogue; a language whose final risks rarely have a BM25 match relies on
        the embedding alone.
        """
        out: dict[str, Any] = {}
        for lang in self.languages:
            risks = [
                fr
                for intent in self.families
                for r in self._runs_of(intent, lang)
                for fr in r.final.values()
                if fr.accepted_by != "expansion"
            ]
            if not risks:
                continue
            dists = sorted(fr.embedding_distance for fr in risks if fr.embedding_distance is not None)
            out[lang] = {
                "final_risks": len(risks),
                "bm25_match_share": _r(ratio(sum(1 for fr in risks if fr.bm25_rank), len(risks))),
                "median_embedding_distance": _r(dists[len(dists) // 2]) if dists else None,
            }
        return out

    def _text_chars(self, cid: str) -> int | None:
        try:
            return len(self.cases[cid].text_path.read_text(encoding="utf-8"))
        except OSError:
            return None

    # ---- loss stage (localisation) -------------------------------------------------

    def _pair_losses(self, a_runs: list[RunTrace], b_runs: list[RunTrace], within: bool) -> list[Loss]:
        pairs = within_pairs(a_runs) if within else cross_pairs(a_runs, b_runs, self.opt.pairing)
        out: list[Loss] = []
        for a, b in pairs:
            for rid in sorted(a.final_ids - b.final_ids):
                out.append(locate_loss(rid, kept=a, lost=b))
            for rid in sorted(b.final_ids - a.final_ids):
                out.append(locate_loss(rid, kept=b, lost=a))
        return out

    def stage_attribution(self) -> dict[str, Any]:
        by_pair: dict[str, Any] = {}
        pooled: list[Loss] = []
        lost_in: dict[str, list[Loss]] = defaultdict(list)
        lost_in_vs_ref: dict[str, list[Loss]] = defaultdict(list)
        case_lang = {cid: c.version for cid, c in self.cases.items()}
        for la, lb in self._lang_pairs():
            losses: list[Loss] = []
            for intent in self.families:
                losses += self._pair_losses(self._runs_of(intent, la), self._runs_of(intent, lb), within=False)
            for loss in losses:
                lang = case_lang[loss.lost_by.split("#", 1)[0]]
                lost_in[lang].append(loss)
                if self.opt.reference in (la, lb):
                    lost_in_vs_ref[lang].append(loss)
            by_pair[f"{la}-{lb}"] = _stage_counts(losses)
            pooled += losses
        rerun: list[Loss] = []
        for intent in self.families:
            for lang in self.languages:
                rs = self._runs_of(intent, lang)
                rerun += self._pair_losses(rs, rs, within=True)
        return {
            "pooled": _stage_counts(pooled),
            "by_pair": by_pair,
            "lost_in": {lang: _stage_counts(lost_in[lang]) for lang in self.languages if lost_in.get(lang)},
            "lost_in_vs_reference": {
                lang: _stage_counts(lost_in_vs_ref[lang]) for lang in self.languages if lost_in_vs_ref.get(lang)
            },
            "rerun_baseline": _stage_counts(rerun),
        }

    def retention(self) -> dict[str, Any]:
        """Share of a reference run's final risks still present after retrieval and at the end.

        Compared against another rerun of the reference language (noise) and
        against each other language: the carry-forward curve of Part 1.
        """
        ref = self.opt.reference
        tallies: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0])  # [total, after_retrieval, final]

        def tally(key: str, r: RunTrace, other: RunTrace) -> None:
            t = tallies[key]
            for rid in r.final_ids:
                t[0] += 1
                t[1] += parent_id(rid) in other.retrieved or rid in other.final
                t[2] += rid in other.final

        for intent in self.families:
            ref_runs = self._runs_of(intent, ref)
            for a, b in within_pairs(ref_runs):
                tally(f"{ref} (rerun)", a, b)
                tally(f"{ref} (rerun)", b, a)
            for lang in self.languages:
                if lang == ref:
                    continue
                for a, b in cross_pairs(ref_runs, self._runs_of(intent, lang), self.opt.pairing):
                    tally(lang, a, b)
        out: dict[str, dict[str, Any]] = {}
        for key, (total, retr, fin) in tallies.items():
            out[key] = {
                "reference_risks": total,
                "after_retrieval": _r(ratio(retr, total)),
                "final": _r(ratio(fin, total)),
            }
        noise = out.get(f"{ref} (rerun)")
        if noise:
            for key, v in out.items():
                if key == f"{ref} (rerun)":
                    continue
                for stage in ("after_retrieval", "final"):
                    if v[stage] is not None and noise[stage] is not None:
                        v[f"{stage}_gap_points"] = round(100 * (v[stage] - noise[stage]), 1)
        return out

    def retrieval_cap(self) -> dict[str, Any]:
        rs = [r for runs in self.runs.values() for r in runs]
        by_lang = {
            lang: f"{sum(1 for r in rs if r.cap_hit and self.cases[r.case_id].version == lang)}/"
            f"{sum(1 for r in rs if self.cases[r.case_id].version == lang)}"
            for lang in self.languages
        }
        return {"runs_hitting_cap": sum(1 for r in rs if r.cap_hit), "runs": len(rs), "by_language": by_lang}

    def query_languages(self) -> dict[str, Any]:
        """Which language each run's queries were written in, and whether it matters."""
        ref = self.opt.reference
        langs = tuple(dict.fromkeys(v.split("/")[0] for v in self.languages))  # real languages only
        per_lang: dict[str, Counter[str]] = defaultdict(Counter)
        agreement: dict[str, list[float | None]] = defaultdict(list)
        runs_detail: dict[str, str | None] = {}
        for intent in self.families:
            ref_runs = self._runs_of(intent, ref)
            for lang in self.languages:
                for k, r in enumerate(self._runs_of(intent, lang)):
                    ql = query_language(r.queries, langs)
                    runs_detail[r.run_id] = ql
                    per_lang[lang][ql or "none"] += 1
                    base, ref_base = lang.split("/")[0], ref.split("/")[0]
                    if base == ref_base or not ref_runs or ql is None:
                        continue
                    group = "source_language" if ql == base else ("reference_language" if ql == ref_base else "other")
                    if self.opt.pairing == "all":
                        pair_runs = ref_runs
                    else:
                        pair_runs = ref_runs[k : k + 1]
                    if pair_runs:
                        agreement[group].append(
                            mean(jaccard(r.final_ids, o.final_ids, self.opt.empty) for o in pair_runs)
                        )
        return {
            "by_language": {lang: dict(per_lang[lang]) for lang in self.languages},
            "agreement_with_reference": {
                g: {"mean": _r(mean(v)), "runs": len(v)} for g, v in sorted(agreement.items())
            },
            "per_run": runs_detail,
        }

    # ---- violations with explanations --------------------------------------

    def consistent_losses(self) -> list[dict[str, Any]]:
        """Risks stable in one language but absent from every run of a sibling.

        These are the clearest cross-lingual failures: rerun noise cannot
        explain them. Each comes with a per-run localisation in the language
        that lost it.
        """
        out: list[dict[str, Any]] = []
        for intent in self.families:
            for la in self.languages:
                ra = self._runs_of(intent, la)
                if len(ra) < 1:
                    continue
                stable = stable_set([r.final_ids for r in ra], self.opt.stable_threshold)
                for lb in self.languages:
                    if lb == la:
                        continue
                    rb = self._runs_of(intent, lb)
                    if not rb:
                        continue
                    seen_b = set().union(*(r.final_ids for r in rb))
                    for rid in sorted(stable - seen_b):
                        kept = next(r for r in ra if rid in r.final)
                        losses = [locate_loss(rid, kept=kept, lost=r) for r in rb]
                        stages = Counter(loss.stage.value for loss in losses)
                        out.append(
                            {
                                "intent": intent,
                                "risk_id": rid,
                                "risk_name": kept.final[rid].name,
                                "kept_in": la,
                                "kept_runs": f"{sum(1 for r in ra if rid in r.final)}/{len(ra)}",
                                "lost_in": lb,
                                "lost_runs": f"{len(rb)}/{len(rb)}",
                                "stage": stages.most_common(1)[0][0],
                                "stages": dict(stages),
                                "losses": [_loss_dict(loss) for loss in losses],
                            }
                        )
        order = {s.value: i for i, s in enumerate(PIPELINE_ORDER)}
        out.sort(key=lambda v: (v["intent"], order[v["stage"]], v["kept_in"], v["lost_in"], v["risk_id"]))
        return out

    # ---- optional gold -----------------------------------------------------

    def _ground_truth(self, case: Case) -> GroundTruth | None:
        if case.gold is None:
            return None
        src = case.gold_source_path
        if src is not None and src.is_file():
            gt = GroundTruth.load(src)
            if set(gt.ids) == {r.split(" ")[0] for r in case.gold.required}:
                return gt
        return GroundTruth.from_ids(case.gold.required)

    def gold(self) -> dict[str, Any] | None:
        """Score every run against the ground truth exactly like upstream ``asago-policy-mapper eval``,
        then compare the languages risk by risk."""
        labelled = {cid: c for cid, c in self.cases.items() if c.gold is not None and self.runs.get(cid)}
        if not labelled:
            return None
        o = self.opt
        per_run: dict[str, list[dict[str, Any]]] = {}
        by_lang: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for cid, c in sorted(labelled.items()):
            assert c.gold is not None
            gt = self._ground_truth(c)
            assert gt is not None
            evals = []
            for r in self.runs[cid]:
                e = evaluate_run(
                    gt.ids,
                    r.final_ids,
                    acceptable=c.gold.acceptable,
                    taxonomy_of={rid: fr.taxonomy for rid, fr in r.final.items() if fr.taxonomy},
                    min_recall=o.gold_min_recall,
                    min_precision=o.gold_min_precision,
                )
                if o.loose is not None:
                    le = loose_eval(gt.ids, r.final_ids, self.graph, o.loose, acceptable=c.gold.acceptable)
                    self._loose[(cid, r.run_id)] = le
                    e["loose"] = {k: v for k, v in le.items() if k != "matches"}
                evals.append({"run": r.run_id, **e})
            per_run[cid] = evals
            by_lang[c.version] += evals

        def agg(evals: list[dict[str, Any]]) -> dict[str, Any]:
            out: dict[str, Any] = {"runs": len(evals), "passes": sum(e["pass"] for e in evals)}
            for k in ("precision", "recall", "f1"):
                out[k] = _r(mean(e[k] for e in evals))
                out[f"{k}_sd"] = _r(stdev(e[k] for e in evals))
            out["empty_runs"] = sum(1 for e in evals if e["total_extracted"] == 0)
            taxes = sorted({t for e in evals for t, v in e["per_taxonomy"].items() if v["expected"]})
            out["recall_by_taxonomy"] = {
                t: _r(mean(e["per_taxonomy"].get(t, {}).get("recall") or 0.0 for e in evals)) for t in taxes
            }
            out["expected_by_taxonomy"] = {
                t: max(e["per_taxonomy"].get(t, {}).get("expected", 0) for e in evals) for t in taxes
            }
            cats = sorted({t for e in evals for t in e["category_eval"]})
            out["category_f1"] = {t: _r(mean(e["category_eval"].get(t, {}).get("f1") for e in evals)) for t in cats}
            out["category_recall"] = {
                t: _r(mean(e["category_eval"].get(t, {}).get("recall") for e in evals)) for t in cats
            }
            if all("loose" in e for e in evals):
                out["loose"] = _loose_agg([e["loose"] for e in evals])
            return out

        return {
            "method": (
                "upstream asago-policy-mapper eval (evals/eval.py @ ca4309a): exact match of sanitised risk IDs; "
                f"a run passes at recall >= {o.gold_min_recall} and precision >= {o.gold_min_precision}"
            ),
            "placeholder_labels": any(c.gold.placeholder for c in labelled.values() if c.gold),
            "sources": sorted({str(c.gold.source) for c in labelled.values() if c.gold and c.gold.source}),
            "thresholds": {"recall": o.gold_min_recall, "precision": o.gold_min_precision},
            "by_language": {lang: agg(by_lang[lang]) for lang in self.languages if by_lang.get(lang)},
            "per_run": per_run,
            "risks": self._gold_risks(labelled),
            **({"loose": self._loose_info()} if o.loose is not None else {}),
        }

    @property
    def graph(self) -> CatalogueGraph:
        if self._graph is None:
            self._graph = CatalogueGraph.load(self.opt.catalogue_graph or DEFAULT_SNAPSHOT)
        return self._graph

    def _loose_info(self) -> dict[str, Any]:
        assert self.opt.loose is not None
        meta = self.graph.meta
        run_catalogues = sorted(
            {str((r.record.get("catalogue") or {}).get("id")) for rs in self.runs.values() for r in rs if r.record}
        )
        snap = meta.get("catalogue")
        return {
            "settings": self.opt.loose.describe(),
            "snapshot": {
                # never an absolute path of this machine: "bundled" or the path as given on the command line
                "path": str(self.opt.catalogue_graph) if self.opt.catalogue_graph else "bundled (asago_mt/data)",
                "catalogue": snap,
                "ai_atlas_nexus": meta.get("ai_atlas_nexus"),
                "semantic_model": meta.get("semantic_model"),
                "universe": len(self.graph.universe),
            },
            "run_catalogues": run_catalogues,
            "catalogue_mismatch": bool(snap and run_catalogues and run_catalogues != [snap]),
        }

    def _gold_risks(self, labelled: dict[str, Case]) -> list[dict[str, Any]]:
        """Per ground-truth risk: share of runs that found it in each language, and why it was lost."""
        ref = self.opt.reference
        out: list[dict[str, Any]] = []
        for intent, by_lang in self.families.items():
            cids = {lang: cid for lang, cid in by_lang.items() if cid in labelled}
            if not cids:
                continue
            gts = {lang: self._ground_truth(self.cases[cid]) for lang, cid in cids.items()}
            ref_gt = gts.get(ref) or next(iter(gts.values()))
            assert ref_gt is not None
            lines = {lang: self._text_lines(cids[lang]) for lang in self.languages if lang in cids}
            aligned = len({len(v) for v in lines.values() if v is not None}) == 1
            for rid in sorted(ref_gt.ids):
                found = {
                    lang: sum(rid in r.final_ids for r in self.runs[cid]) / len(self.runs[cid])
                    for lang, cid in cids.items()
                }
                verdict = classify_gold_risk(found, ref)
                row: dict[str, Any] = {
                    "intent": intent,
                    "risk_id": rid,
                    "name": ref_gt.risks[rid].get("name", ""),
                    "found": {k: _r(v) for k, v in found.items()},
                    "verdict": verdict,
                }
                if self.opt.loose is not None:
                    row.update(self._loose_risk(rid, cids, ref))
                if verdict in ("lost in translation", "found only outside the reference"):
                    keepers = [lang for lang, share in found.items() if share >= 0.5]
                    losers = [lang for lang, share in found.items() if share < 0.5]
                    kept_run = next(r for r in self.runs[cids[keepers[0]]] if rid in r.final_ids)
                    row["lost"] = {}
                    for lang in losers:
                        stages = Counter(
                            locate_loss(rid, kept=kept_run, lost=r).stage.value
                            for r in self.runs[cids[lang]]
                            if rid not in r.final_ids
                        )
                        row["lost"][lang] = stages.most_common(1)[0][0] if stages else None
                    row["evidence"] = self._evidence(ref_gt.risks[rid].get("evidence") or [], lines, aligned, ref)
                out.append(row)
        return out

    def _loose_risk(self, rid: str, cids: dict[str, str], ref: str) -> dict[str, Any]:
        """Per language: share of runs that found the risk or a close one, and the close risk
        most often matched instead."""
        found: dict[str, float] = {}
        via: dict[str, dict[str, Any]] = {}
        for lang, cid in cids.items():
            ms = [self._loose[(cid, r.run_id)]["matches"].get(rid) for r in self.runs[cid]]
            found[lang] = sum(m is not None for m in ms) / len(ms)
            close = Counter((m["via"], m["relation"]) for m in ms if m is not None and m["relation"] != "exact")
            if close:
                (x, rel), k = close.most_common(1)[0]
                via[lang] = {"risk_id": x, "relation": rel, "runs": k}
        return {
            "loose_found": {k: _r(v) for k, v in found.items()},
            "loose_verdict": classify_gold_risk(found, ref),
            "close_matches": via,
        }

    def _text_lines(self, cid: str) -> list[str] | None:
        try:
            return self.cases[cid].text_path.read_text(encoding="utf-8").split("\n")
        except OSError:
            return None

    @staticmethod
    def _evidence(
        evidence: list[dict[str, Any]], lines: dict[str, list[str] | None], aligned: bool, ref: str
    ) -> list[dict[str, Any]]:
        """The ground truth's evidence quotes, located in the reference text and, if the language
        versions are line-aligned, the same line in every other language."""
        out = []
        ref_lines = lines.get(ref)
        for ev in evidence[:3]:
            item: dict[str, Any] = {"section": ev.get("section"), "quote": ev.get("text", "")}
            idx = locate_evidence(item["quote"], ref_lines) if ref_lines else None
            if idx is not None:
                item["line"] = idx + 1
                if aligned:
                    item["aligned"] = {lang: ls[idx].strip() for lang, ls in lines.items() if ls is not None}
            out.append(item)
        return out

    # ---- experiment description (for the PDF summary) ------------------------

    def experiment(self) -> dict[str, Any]:
        """Everything needed to describe the experiment: harness, policies, language versions and
        how they were made, how the mapper was run, and the evaluation settings."""
        import importlib.metadata
        from datetime import UTC, datetime

        import yaml

        from asago_mt.runner import git_state

        try:
            harness_version: str | None = importlib.metadata.version("asago-mt")
        except importlib.metadata.PackageNotFoundError:
            harness_version = None
        harness_git = git_state(Path(__file__).resolve().parents[2])

        policies: dict[str, Any] = {}
        for intent, by_lang in self.families.items():
            first = self.cases[next(iter(by_lang.values()))]
            info: dict[str, Any] = {"languages": [lang for lang in self.languages if lang in by_lang]}
            prov_file = first.text_path.parent / "provenance.yaml"
            if prov_file.is_file():
                try:
                    pv = yaml.safe_load(prov_file.read_text(encoding="utf-8")) or {}
                except yaml.YAMLError:
                    pv = {}
                for k in ("title", "document", "picked", "known_gaps"):
                    if pv.get(k):
                        info[k] = " ".join(str(pv[k]).split())
            gt = self._ground_truth(first) if first.gold is not None else None
            if gt is not None:
                info["ground_truth"] = {
                    "source": str(first.gold.source) if first.gold and first.gold.source else None,
                    "risks": len(gt.ids),
                    "placeholder": bool(first.gold and first.gold.placeholder),
                }
            policies[intent] = info

        cases: dict[str, Any] = {}
        for cid, c in sorted(self.cases.items()):
            try:
                text = c.text_path.read_text(encoding="utf-8")
            except OSError:
                text = ""
            pv = c.provenance
            runs = self.runs.get(cid) or []
            recs = [r.record for r in runs if r.record]
            secs = [float(rec["seconds"]) for rec in recs if rec.get("seconds") is not None]
            cases[cid] = {
                "intent": c.intent,
                "language": c.version,
                "base_language": c.language,
                "variant": c.variant,
                "characters": len(text),
                "lines": text.count("\n") + 1 if text else 0,
                "text_sha256": c.text_sha256[:12],
                "method": pv.get("method"),
                "translator": pv.get("translator") or pv.get("tool"),
                "locale": pv.get("locale"),
                "date": pv.get("date"),
                "reviewed": pv.get("reviewed"),
                "runs": len(runs),
                "final_risks_mean": _r(mean(len(r.final) for r in runs), 1) if runs else None,
                "chunks_mean": _r(mean(r.n_chunks for r in runs), 1) if runs else None,
                "seconds_mean": _r(mean(secs), 1) if secs else None,
                "started": min((str(rec["started"]) for rec in recs if rec.get("started")), default=None),
            }

        recs = [r.record for rs in self.runs.values() for r in rs if r.record]
        args = sorted({" ".join(_portable(a) for a in rec.get("args") or []) for rec in recs})
        envs = sorted({", ".join(f"{k}={v}" for k, v in sorted((rec.get("env") or {}).items())) for rec in recs})
        mappers = sorted(
            {
                (
                    str((rec.get("mapper") or {}).get("commit")),
                    str((rec.get("mapper") or {}).get("version")),
                    bool((rec.get("mapper") or {}).get("dirty")),
                )
                for rec in recs
            }
        )
        catalogues = sorted(
            {
                (
                    str((rec.get("catalogue") or {}).get("id")),
                    str((rec.get("catalogue") or {}).get("source")),
                    str(((rec.get("catalogue") or {}).get("package") or {}).get("version")),
                )
                for rec in recs
            }
        )
        started = sorted(rec["started"] for rec in recs if rec.get("started"))
        return {
            "generated": datetime.now(UTC).isoformat(timespec="seconds"),
            "harness": {"version": harness_version, **harness_git},
            "policies": policies,
            "cases": cases,
            "runs": {
                "total": sum(len(rs) for rs in self.runs.values()),
                "with_record": len(recs),
                "mapper_args": args,
                "env": [e for e in envs if e],
                "config_names": sorted({str(rec.get("config")) for rec in recs if rec.get("config")}),
                "mappers": [{"commit": c, "version": v, "dirty": d} for c, v, d in mappers],
                "catalogues": [{"id": i, "source": src, "ai_atlas_nexus": v} for i, src, v in catalogues],
                "first_started": started[0] if started else None,
                "last_started": started[-1] if started else None,
                "trace_versions": sorted({str(rec.get("trace_version")) for rec in recs if rec.get("trace_version")}),
            },
            "evaluation": {
                "reference": self.opt.reference,
                "languages": self.languages,
                "pairing": self.opt.pairing,
                "empty_pair_policy": self.opt.empty,
                "stable_threshold": self.opt.stable_threshold,
                "alpha": self.opt.alpha,
                "max_permutations": self.opt.max_permutations,
                "seed": self.opt.seed,
                "gold_thresholds": {"recall": self.opt.gold_min_recall, "precision": self.opt.gold_min_precision},
                "mode": "loose" if self.opt.loose is not None else "strict",
                "loose": self.opt.loose.describe() if self.opt.loose is not None else None,
            },
        }

    # ---- metamorphic relations (standard testing vocabulary) ----------------

    @staticmethod
    def relation_of(source: str, follow_up: str, transformation: str | None = None) -> tuple[str, str]:
        """(MR id, name) for a follow-up version of ``source``: from the registry entry of its
        transformation, or of the one inferred from the two versions."""
        info = REGISTRY[transformation or infer_transformation(source, follow_up)]
        return info.mr_id, info.label

    def transformation_of_case(self, cid: str, source_version: str) -> str:
        """A case's declared transformation, else the one inferred from the versions."""
        c = self.all_cases[cid]
        if c.transformation is not None:
            return c.transformation.id
        return infer_transformation(source_version, c.version)

    def metamorphic_relations(self, cross: dict[str, Any], statistics: dict[str, Any]) -> list[dict[str, Any]]:
        """One record per (intent, follow-up version): the relation "the follow-up version yields the
        same risks as the source (reference) version", how often it is violated, and a verdict.

        A *violation* is a risk that is stable in one version and absent from every run of the other
        (noise cannot explain it). The *violation rate* divides the violations by the risks stable in
        either version. ``status`` is ``fail`` when the permutation test finds a language effect, or
        when both versions rerun identically (deterministic) and there is any violation; ``pass``
        when the test finds the versions consistent within noise, or deterministic runs show no
        violation; else ``skipped`` (too few runs to tell a violation from noise).
        """
        ref = self.opt.reference
        verdicts = {(t["intent"], frozenset(t["languages"])): t for t in statistics.get("language_pairs") or []}
        out: list[dict[str, Any]] = []
        for intent, by_version in self.families.items():
            ra = self._runs_of(intent, ref)
            if not ra or ref not in by_version:
                continue
            gold_ids = set()
            ref_case = self.cases[by_version[ref]]
            if ref_case.gold is not None:
                gt = self._ground_truth(ref_case)
                gold_ids = set(gt.ids) if gt is not None else set()
            for follow in self.languages:
                if follow == ref or follow not in by_version:
                    continue
                rb = self._runs_of(intent, follow)
                if not rb:
                    continue
                sa = stable_set([r.final_ids for r in ra], self.opt.stable_threshold)
                sb = stable_set([r.final_ids for r in rb], self.opt.stable_threshold)
                seen_a = set().union(*(r.final_ids for r in ra))
                seen_b = set().union(*(r.final_ids for r in rb))
                lost, gained = sorted(sa - seen_b), sorted(sb - seen_a)
                union = sa | sb
                n_viol = len(lost) + len(gained)
                rate = n_viol / len(union) if union else 0.0
                pair = cross["pairs"].get(f"{ref}-{follow}") or cross["pairs"].get(f"{follow}-{ref}") or {}
                test = verdicts.get((intent, frozenset((ref, follow)))) or {}
                verdict = test.get("verdict")

                def deterministic(rs: list[RunTrace]) -> bool:
                    return len(rs) >= 2 and all(a.final_ids == b.final_ids for a, b in within_pairs(rs))

                if verdict == "language effect":
                    status, reason = "fail", f"violated beyond rerun noise (permutation p = {test.get('p_value')})"
                elif verdict == "consistent within noise":
                    status, reason = "pass", "consistent within rerun noise"
                elif deterministic(ra) and deterministic(rb):
                    status = "fail" if n_viol else "pass"
                    reason = (
                        f"reruns are identical, so each of the {n_viol} violations is real"
                        if n_viol
                        else "reruns are identical and no risk differs"
                    )
                else:
                    status, reason = "skipped", "too few runs to tell a violation from rerun noise"

                def share(rs: list[RunTrace], rid: str) -> float:
                    return sum(rid in r.final_ids for r in rs) / len(rs)

                gold_lost = sorted(g for g in gold_ids if share(ra, g) >= 0.5 > share(rb, g))
                mr_id, mr_name = self.relation_of(ref, follow, self.transformation_of_case(by_version[follow], ref))
                out.append(
                    {
                        "id": mr_id,
                        "relation": mr_name,
                        "intent": intent,
                        "source": ref,
                        "follow_up": follow,
                        "source_case": by_version[ref],
                        "follow_up_case": by_version[follow],
                        "runs": [len(ra), len(rb)],
                        "lost": lost,
                        "gained": gained,
                        "violations": n_viol,
                        "stable_union": len(union),
                        "violation_rate": _r(rate),
                        "agreement": pair.get("mean"),
                        "agreement_chance_corrected": pair.get("chance_corrected_mean"),
                        "verdict": verdict,
                        "p_value": test.get("p_value"),
                        "gold_lost": gold_lost,
                        "status": status,
                        "reason": reason,
                    }
                )
        out.sort(key=lambda m: (m["id"], m["intent"], self.languages.index(m["follow_up"])))
        return out

    # ---- property verification (tolerance-based PASS / FAIL / INCONCLUSIVE) ------------------

    def relation_edges(self) -> list[dict[str, Any]]:
        """Every comparison a property can be checked on.

        Invariant: the reference version against each other version of each invariant family.
        Declared relations: every non-invariant sibling relation, once, oriented from the source
        to the follow-up (the case whose ``transformation`` names the other as its source, else
        the side that declares the expected effect).
        """
        ref = self.opt.reference
        edges: list[dict[str, Any]] = []
        for intent, by_version in self.families.items():
            if ref not in by_version:
                continue
            for follow in self.languages:
                if follow == ref or follow not in by_version:
                    continue
                edges.append(
                    {
                        "intent": intent,
                        "source": ref,
                        "follow_up": follow,
                        "source_case": by_version[ref],
                        "follow_up_case": by_version[follow],
                        "relation": "invariant",
                        "transformation": self.transformation_of_case(by_version[follow], ref),
                        "expected": None,
                    }
                )
        seen: set[frozenset[str]] = set()
        for cid, c in sorted(self.all_cases.items()):
            for sib, rel in sorted(c.siblings.items()):
                if rel.kind == "invariant" or sib not in self.all_cases or frozenset((cid, sib)) in seen:
                    continue
                seen.add(frozenset((cid, sib)))
                other = self.all_cases[sib]
                if c.transformation is not None and c.transformation.source == sib:
                    follow, source = cid, sib
                elif other.transformation is not None and other.transformation.source == cid:
                    follow, source = sib, cid
                elif rel.expected is None and other.siblings[cid].expected is not None:
                    follow, source = sib, cid
                else:
                    follow, source = cid, sib
                fc = self.all_cases[follow]
                frel = fc.siblings[source]
                edges.append(
                    {
                        "intent": fc.intent,
                        "source": self.all_cases[source].version,
                        "follow_up": fc.version,
                        "source_case": source,
                        "follow_up_case": follow,
                        "relation": frel.kind,
                        "transformation": fc.transformation.id if fc.transformation else None,
                        "expected": frel.expected,
                    }
                )
        return edges

    @staticmethod
    def _config_key(r: RunTrace) -> dict[str, str]:
        """What must be equal for two runs to be comparable: pipeline settings, mapper, catalogue, arguments."""
        basis = (r.record or {}).get("cache_basis") or {}
        return {
            "pipeline settings": repr(sorted(r.comparable_config().items())),
            "mapper commit": repr(basis.get("mapper_commit")),
            "catalogue": repr(basis.get("catalogue")),
            "mapper arguments": repr(basis.get("args")),
        }

    def _levels(self) -> AgreementLevels | None:
        """Agreement levels over the bundled (or given) catalogue, with every run's mitigations."""
        if not self.opt.agreement_levels:
            return None
        if self._levels_cache is None:
            mit: dict[str, set[str]] = defaultdict(set)
            for rs in self.all_runs.values():
                for r in rs:
                    for rid, fr in r.final.items():
                        mit[rid] |= set(fr.mitigations)
            self._levels_cache = AgreementLevels(
                self.graph, {k: frozenset(v) for k, v in mit.items()}, seed=self.opt.seed
            )
        return self._levels_cache

    def _policies(self) -> dict[str, SeverityPolicy]:
        if self._policies_cache is None:
            self._policies_cache = load_policies(self.opt.severity_dir)
        return self._policies_cache

    def _severity_for(self, cid: str) -> Severity | None:
        domain = self.all_cases[cid].context.extra.get("domain")
        policy = self._policies().get(domain) if domain else None
        if policy is None and self.opt.severity_fallback == "uniform":
            policy = uniform_policy()
        return Severity(policy, self.graph.group_of) if policy is not None else None

    def _severity_summary(self) -> dict[str, dict[str, Any]]:
        """The severity policies used, by domain; the uniform fallback, if used, under ``*``."""
        policies = self._policies()
        domains = {c.context.extra.get("domain") for c in self.all_cases.values()}
        out: dict[str, dict[str, Any]] = {d: Severity(p).describe() for d, p in policies.items() if d in domains}
        uncovered = sorted(str(d) if d else "(none)" for d in domains if d not in policies)
        if uncovered and self.opt.severity_fallback == "uniform":
            out[UNIFORM_KEY] = Severity(uniform_policy()).describe() | {"applies_to": uncovered}
        return out

    def semantic_validity(self, source_cid: str, follow_cid: str) -> dict[str, Any]:
        """Is the follow-up text really in the declared relation to the source? From its review."""
        key = (source_cid, follow_cid)
        if key in self._validity_cache:
            return self._validity_cache[key]
        src_case, fol_case = self.all_cases[source_cid], self.all_cases[follow_cid]
        out: dict[str, Any]
        if not src_case.text_path.is_file() or not fol_case.text_path.is_file():
            out = {"status": "unreviewed", "stale": False, "note": "texts not available"}
        else:
            from asago_mt.clauses import AlignmentError, align
            from asago_mt.transformations import REGISTRY as TREG
            from asago_mt.transformations.generators import apply as generate

            source = src_case.text_path.read_text(encoding="utf-8")
            follow = fol_case.text_path.read_text(encoding="utf-8")
            t = fol_case.transformation
            try:
                line_map = None
                if t is not None and t.source == source_cid and TREG[t.id].method == "deterministic":
                    line_map = generate(t.id, source, dict(t.params)).notes["line_map"]
                pairs = align(source, follow, line_map)
                review = load_review(review_path(fol_case.text_path))
                out = validity(review, source, follow, pairs)
                out["review_file"] = review_path(fol_case.text_path).name if review is not None else None
            except (AlignmentError, ValueError, KeyError) as e:
                out = {"status": "unreviewed", "stale": False, "note": f"cannot align or read the review: {e}"}
        out["version"] = fol_case.version
        out["source"] = src_case.version
        self._validity_cache[key] = out
        return out

    def category_violations(self, mrs: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Violations of each metamorphic relation, grouped by the risks' catalogue group.

        Per relation and group: how many risks of the group are stable in either version, how
        many of them are violations (lost or gained), and the share. A high share in one group
        shows which kind of risk a transformation tends to lose.
        """
        rows: dict[tuple[str, str], dict[str, Any]] = {}
        for m in mrs:
            ra = self.all_runs.get(m["source_case"]) or []
            rb = self.all_runs.get(m["follow_up_case"]) or []
            if not ra or not rb:
                continue
            sa = stable_set([r.final_ids for r in ra], self.opt.stable_threshold)
            sb = stable_set([r.final_ids for r in rb], self.opt.stable_threshold)
            violated = set(m["lost"]) | set(m["gained"])
            for rid in sa | sb:
                group = self.graph.group_of(rid) or "(no group)"
                key = (m["id"], group)
                row = rows.setdefault(
                    key,
                    {
                        "relation": m["id"],
                        "relation_name": m["relation"],
                        "category": group,
                        "category_name": (self.graph.groups.get(group) or {}).get("name") or group,
                        "risks": 0,
                        "violations": 0,
                    },
                )
                row["risks"] += 1
                row["violations"] += rid in violated
        out = []
        for row in rows.values():
            row["violation_rate"] = _r(row["violations"] / row["risks"]) if row["risks"] else None
            out.append(row)
        out.sort(key=lambda r: (int(r["relation"][2:]), -r["violations"], r["category"]))
        return out

    def by_section(self, results: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Section-level runs (cases cut from one section of a policy): one row per section and follow-up."""
        rows = []
        for res in results:
            section = self.all_cases[res["follow_up_case"]].context.extra.get("section")
            if section is None or res["relation"] != "invariant":
                continue
            final: dict[str, Any] = next((c for c in res["checks"] if c["check"] == "jaccard_drop"), {})
            crit: dict[str, Any] = next((c for c in res["checks"] if c["check"] == "critical_recall"), {})
            rows.append(
                {
                    "section": section,
                    "intent": res["intent"],
                    "follow_up": res["follow_up"],
                    "property_id": res["property_id"],
                    "verdict": res["verdict"],
                    "delta": final.get("estimate"),
                    "critical_recall": crit.get("estimate"),
                    "first_failing_stage": res.get("first_failing_stage"),
                }
            )
        return rows

    def critical_failures(self, results: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Critical risks stable in the source and absent from every follow-up run, with the first
        pipeline stage at which each was observed to disappear (an observation, not a cause)."""
        rows: list[dict[str, Any]] = []
        for res in results:
            sev = (res.get("evidence") or {}).get("severity") or {}
            for rid in sev.get("critical_risk_violations") or []:
                ra = self.all_runs[res["source_case"]]
                rb = self.all_runs[res["follow_up_case"]]
                kept = next(r for r in ra if rid in r.final)
                stages = Counter(locate_loss(rid, kept=kept, lost=r).stage.value for r in rb)
                rows.append(
                    {
                        "property_id": res["property_id"],
                        "intent": res["intent"],
                        "source": res["source"],
                        "follow_up": res["follow_up"],
                        "risk_id": rid,
                        "risk_name": kept.final[rid].name,
                        "observed_loss_stage": stages.most_common(1)[0][0],
                        "stages": dict(stages),
                        "evidence_quote": (kept.final[rid].quotes or [""])[0],
                    }
                )
        return rows

    def _members(self, expected: ExpectedEffect | None) -> Any:
        if expected is None or not (expected.groups_present or expected.groups_absent):
            return lambda g: frozenset()
        return self.graph.group_members

    def verify_properties(self, statistics: dict[str, Any]) -> dict[str, Any]:
        """Evaluate every property spec on each comparison whose transformation it names.

        The permutation test and the Fisher/BH counts are attached to invariant results as
        evidence; they do not decide. A spec whose relation contradicts the relation the cases
        declare is a configuration error and is not evaluated.
        """
        specs = list(self.opt.properties) if self.opt.properties is not None else default_properties()
        by_t: dict[str, list[PropertySpec]] = defaultdict(list)
        for spec in specs:
            by_t[spec.transformation].append(spec)
        tests = {(t["intent"], frozenset(t["languages"])): t for t in statistics.get("language_pairs") or []}
        results: list[dict[str, Any]] = []
        errors: list[dict[str, Any]] = []
        missing_runs: list[dict[str, Any]] = []
        used: set[str] = set()
        for e in self.relation_edges():
            ra, rb = self.all_runs.get(e["source_case"]) or [], self.all_runs.get(e["follow_up_case"]) or []
            where = {k: e[k] for k in ("intent", "source", "follow_up", "source_case", "follow_up_case")}
            if not ra or not rb:
                if e["relation"] != "invariant":
                    missing_runs.append({**where, "relation": e["relation"], "transformation": e["transformation"]})
                continue
            if e["transformation"] is None:
                errors.append({**where, "reason": f"the {e['relation']} relation declares no transformation"})
                continue
            for spec in by_t.get(e["transformation"], []):
                used.add(spec.id)
                if spec.relation != e["relation"]:
                    errors.append(
                        {
                            **where,
                            "property_id": spec.id,
                            "reason": f"the property expects a {spec.relation} relation but the cases declare "
                            f"{e['relation']}",
                        }
                    )
                    continue
                res = evaluate_relation(
                    spec,
                    [r.final_ids for r in ra],
                    [r.final_ids for r in rb],
                    expected=e["expected"],
                    members=self._members(e["expected"]),
                    universe=self._universe(ra + rb),
                    empty=self.opt.empty,
                    stable_threshold=self.opt.stable_threshold,
                    severity=self._severity_for(e["source_case"]),
                    levels=self._levels(),
                )
                keys = [self._config_key(r) for r in ra + rb]
                differing = [k for k in keys[0] if len({key[k] for key in keys}) > 1]
                if differing:
                    res["verdict"] = "INCONCLUSIVE"
                    res["reason"] = (
                        f"the runs differ in {', '.join(differing)}, so they cannot be compared; " + res["reason"]
                    )
                if self.opt.semantic_validity:
                    sv = self.semantic_validity(e["source_case"], e["follow_up_case"])
                    res["semantic_validity"] = {
                        k: sv.get(k) for k in ("status", "reviewer_kind", "stale", "counts", "open") if k in sv
                    }
                    if sv["status"] == "invalid":
                        n = sum(1 for i in sv.get("open") or [] if i["label"] == "major_difference")
                        res["verdict"] = "INCONCLUSIVE"
                        res["reason"] = (
                            f"the follow-up text differs in meaning where the relation needs it not to ({n} clauses "
                            "with open major differences), so the relation cannot be tested; " + res["reason"]
                        )
                    elif sv["status"] in PROVISIONAL_REASON:
                        add_provisional(res, [PROVISIONAL_REASON[sv["status"]]])
                if e["relation"] == "invariant":
                    final = next((c for c in res["checks"] if c["check"] == "jaccard_drop"), None)
                    ta, tb = self.all_cases[e["source_case"]].text_path, self.all_cases[e["follow_up_case"]].text_path
                    st = evaluate_stages(
                        spec,
                        ra,
                        rb,
                        final,
                        text_a=ta.read_text(encoding="utf-8") if ta.is_file() else None,
                        text_b=tb.read_text(encoding="utf-8") if tb.is_file() else None,
                    )
                    res["stages"] = st["stages"]
                    res["first_failing_stage"] = st["first_failing_stage"]
                    test = tests.get((e["intent"], frozenset((e["source"], e["follow_up"])))) or {}
                    res["evidence"]["permutation_test"] = {
                        "delta": test.get("delta"),
                        "p_value": test.get("p_value"),
                        "min_p": test.get("min_p"),
                        "result": test.get("verdict"),
                        "risks_significant": test.get("risks_significant"),
                        "risks_differing": test.get("risks_differing"),
                    }
                mr_id, mr_name = self.relation_of(e["source"], e["follow_up"], e["transformation"])
                results.append(
                    {
                        "property_id": spec.id,
                        "name": spec.name,
                        "mr_id": mr_id,
                        **where,
                        **{k: v for k, v in res.items() if k != "property_id"},
                    }
                )
        not_applicable = [
            {"property_id": s.id, "reason": f"no {s.transformation} comparison has runs"}
            for s in specs
            if s.id not in used
        ]
        coverage: dict[str, Any] = {}
        for intent in sorted({r["intent"] for r in results}):
            mine = [r for r in results if r["intent"] == intent]
            inv = sum(1 for r in mine if r["relation"] == "invariant")
            sens = sum(1 for r in mine if r["sensitivity_checked"])
            coverage[intent] = {
                "invariance_results": inv,
                "sensitivity_results": sens,
                "warning": (
                    "invariance was checked but no meaning-changing relation with an expected effect was: "
                    "a mapper that always returns the same risks would pass"
                )
                if inv and not sens
                else None,
            }
        counts = {v: sum(1 for r in results if r["verdict"] == v) for v in ("PASS", "FAIL", "INCONCLUSIVE")}
        return {
            "specs": [s.model_dump(mode="json") for s in specs],
            "results": results,
            "errors": errors,
            "missing_runs": missing_runs,
            "not_applicable": not_applicable,
            "coverage": coverage,
            "severity_policies": self._severity_summary(),
            "critical_failures": self.critical_failures(results),
            "semantic_validity": {
                v["version"]: {k: x for k, x in v.items() if k != "version"}
                for (_, fcid), v in sorted(self._validity_cache.items())
            },
            "provisional": sum(1 for r in results if r.get("provisional")),
            "summary": counts,
        }

    def derived_relations(self, properties: dict[str, Any]) -> list[dict[str, Any]]:
        """Metamorphic-relation rows for the declared (non-invariant) relations.

        A *violation* is a risk that breaks the relation and that noise cannot explain: for a
        superset, a risk stable in the source and absent from every follow-up run; for a subset,
        the reverse; for changes, either, outside the expected scope. The result comes from the
        property verdict (no earlier rule exists for these relations).
        """
        rows: list[dict[str, Any]] = []
        status_of = {"PASS": "pass", "FAIL": "fail", "INCONCLUSIVE": "skipped"}
        for res in properties["results"]:
            if res["relation"] == "invariant":
                continue
            ra, rb = self.all_runs[res["source_case"]], self.all_runs[res["follow_up_case"]]
            scope: frozenset[str] = frozenset()
            if res["relation"] == "changes":
                exp = self.all_cases[res["follow_up_case"]].siblings[res["source_case"]].expected
                from asago_mt.properties.relations import scope_of

                scope = scope_of(exp, self._members(exp)) if exp else frozenset()
            sa = stable_set([r.final_ids - scope for r in ra], self.opt.stable_threshold)
            sb = stable_set([r.final_ids - scope for r in rb], self.opt.stable_threshold)
            seen_a = set().union(*(r.final_ids for r in ra))
            seen_b = set().union(*(r.final_ids for r in rb))
            lost = sorted(sa - seen_b) if res["relation"] in ("superset", "changes") else []
            gained = sorted(sb - seen_a) if res["relation"] in ("subset", "changes") else []
            union = sa | sb
            universe = self._universe(ra + rb)
            pairs = cross_pairs(ra, rb, self.opt.pairing)
            rows.append(
                {
                    "id": res["mr_id"],
                    "relation": REGISTRY[res["transformation"]].label,
                    "intent": res["intent"],
                    "source": res["source"],
                    "follow_up": res["follow_up"],
                    "source_case": res["source_case"],
                    "follow_up_case": res["follow_up_case"],
                    "runs": res["runs"],
                    "lost": lost,
                    "gained": gained,
                    "violations": len(lost) + len(gained),
                    "stable_union": len(union),
                    "violation_rate": _r((len(lost) + len(gained)) / len(union) if union else 0.0),
                    "agreement": _r(mean(jaccard(a.final_ids, b.final_ids, self.opt.empty) for a, b in pairs)),
                    "agreement_chance_corrected": _r(
                        mean(chance_corrected_jaccard(a.final_ids, b.final_ids, universe) for a, b in pairs)
                    ),
                    "verdict": None,
                    "p_value": None,
                    "gold_lost": [],
                    "status": status_of[res["verdict"]],
                    "reason": res["reason"],
                    "property_id": res["property_id"],
                    "property_verdict": res["verdict"],
                }
            )
        return rows

    # ---- everything --------------------------------------------------------

    def run(self) -> dict[str, Any]:
        rerun = self.rerun_agreement()
        cross = self.cross_agreement()
        ratio_ = (
            _r(cross["reference_vs_others"] / rerun["mean"])
            if cross["reference_vs_others"] is not None and rerun["mean"]
            else None
        )
        statistics = self.statistics()
        losses = self.consistent_losses()
        mrs = self.metamorphic_relations(cross, statistics)
        properties = self.verify_properties(statistics)
        by_pair: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        for res in properties["results"]:
            if res["relation"] == "invariant":
                by_pair[(res["intent"], res["follow_up"])].append(res)
        for m in mrs:
            mine = by_pair.get((m["intent"], m["follow_up"])) or []
            m["property_id"] = mine[0]["property_id"] if len(mine) == 1 else None
            m["property_verdict"] = mine[0]["verdict"] if len(mine) == 1 else None
        mrs = sorted(mrs + self.derived_relations(properties), key=lambda m: int(m["id"][2:]))
        properties["by_category"] = self.category_violations(mrs) if self.opt.agreement_levels else []
        properties["by_section"] = self.by_section(properties["results"])
        whole = [r for r in properties["results"] if "section" not in self.all_cases[r["follow_up_case"]].context.extra]
        properties["across_policies"] = (
            across_policies(whole, seed=self.opt.seed) if len({r["intent"] for r in whole}) > 1 else {}
        )
        return {
            "options": {
                "reference": self.opt.reference,
                "pairing": self.opt.pairing,
                "empty_pair_policy": self.opt.empty,
                "stable_threshold": self.opt.stable_threshold,
                "alpha": self.opt.alpha,
                "max_permutations": self.opt.max_permutations,
                "seed": self.opt.seed,
            },
            "experiment": self.experiment(),
            "inventory": {
                **self.inventory(),
                "derived_cases": {cid: len(self.all_runs.get(cid, [])) for cid in sorted(self.derived_cases)},
            },
            "consistency": {
                "rerun": rerun,
                "cross_lingual": cross,
                "consistency_index": ratio_,
            },
            "statistics": statistics,
            "metamorphic_relations": mrs,
            "properties": properties,
            "per_intent": self.per_intent(),
            "outputs": {
                cid: {
                    "runs": len(rs),
                    "stable": sorted(stable_set([r.final_ids for r in rs], self.opt.stable_threshold)),
                    "any_run": len(set().union(*(r.final_ids for r in rs))),
                }
                for cid, rs in sorted(self.runs.items())
            },
            "localisation": {
                "stage_attribution": self.stage_attribution(),
                "retention": self.retention(),
                "retrieval_cap": self.retrieval_cap(),
                "retrieval_signals": self.retrieval_signals(),
                "query_language": self.query_languages(),
            },
            "consistent_losses": losses,
            "gold": self.gold(),
            "stage_labels": {s.value: s.label for s in Stage},
        }
