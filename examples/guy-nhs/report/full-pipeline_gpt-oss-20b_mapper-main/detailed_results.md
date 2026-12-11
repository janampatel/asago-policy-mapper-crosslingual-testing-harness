# Cross-lingual consistency report: detailed results

Every table and every risk in full. For the overview (key findings, experiment setup, main results), read `report.md` in the same folder first.

## Evaluation settings

| Setting | Value |
|---|---|
| Input policy | Guy's and St Thomas' NHS Foundation Trust, Artificial Intelligence (AI) IT Security and Information Governance Policy, version 1 (effective June 2024) (`guy-nhs`, source `guy-nhs.pdf`) |
| Languages | `en` (reference): original; `en/formatting`: transformation (deterministic), not reviewed; `en/para_heavy`: machine paraphrase, model-reviewed; `en/para_light`: machine paraphrase, model-reviewed; `en/reorder`: transformation (deterministic), not reviewed; `de`: machine translation by claude-opus-5-5, model-reviewed; `es`: machine translation by claude-opus-5-5, model-reviewed; `fr`: machine translation by claude-opus-5-5, model-reviewed |
| Runs | 40 in total; 5 per language version |
| Mapper | asago-policy-mapper 0.1.0 @ `21bfcf28f724` |
| Risk catalogue | `0b9880752d7c` (ai-atlas-nexus 1.2.5) |
| LLM | `openai/gpt-oss-20b` (used for: query gen, grounding) |
| Pipeline stages | query gen on, judge off, grounding on |
| Retrieval models | bi-encoder `all-mpnet-base-v2`; cross-encoder `cross-encoder/ms-marco-MiniLM-L-12-v2` |
| Consistency measure | Jaccard overlap of risk sets, also chance-corrected; reference `en`, every run against every run |
| Statistics | permutation test per language pair, Fisher's exact test per risk (Benjamini–Hochberg), α = 0.05 |
| Ground truth | 122 risks from `guy-nhs.yaml`; made for the English original, applied to every language version |
| Strict evaluation | on: exact risk-ID match, scored like upstream `asago-policy-mapper eval`; a run passes at recall ≥ 0.8 and precision ≥ 0.6 |
| Loose evaluation | off (run replay with `--eval-mode loose`) |
| Generated | 2026-12-11 16:02 UTC by asago-mt 0.1.0 @ `2e0240c6e6bc` |

## Key metrics

| Metric | What it measures | How to read it |
|---|---|---|
| **Cross-lingual agreement (CLA)** | Overlap (Jaccard) of the risk sets the mapper outputs for two versions of the same policy (two languages, or a text and its paraphrase) | 1 = identical risks, 0 = nothing shared; judge it against RA |
| **Rerun agreement (RA)** | The same overlap between two runs of the *same* text: the mapper's own noise | The ceiling for CLA; disagreement only counts beyond it |
| **Chance-corrected CLA** | CLA rescaled so that 0 is what two random risk sets of the same sizes would share | Use it to compare settings that output different numbers of risks |
| **Consistency index** | CLA ÷ RA | 1 = language adds no disagreement beyond rerun noise |
| **Loss stage** | For a risk one language found and another missed: the first pipeline stage where it dropped out | Shows which component is language-sensitive (e.g. retrieval, grounding) |
| **Retention** | Share of the reference language's risks that another language still retrieves and outputs | Compare with the rerun row; the gap is what translation costs |
| **Ground-truth recall / precision** | Strict: exact risk IDs, as upstream `eval`. Loose: a close risk also counts | Upstream pass bar: recall ≥ 0.80 and precision ≥ 0.60; read loose scores chance-corrected |

## Summary

| Measure | Value |
|---|---|
| Rerun agreement (RA) | 0.70 |
| Cross-lingual agreement (CLA), `en` vs other languages | 0.68 |
| Chance-corrected CLA, `en` vs other languages | 0.63 |
| Consistency index (CLA ÷ RA) | 0.97 |
| CLA, `en` vs others, stable risks only | 0.75 |
| CLA, all language pairs | 0.67 |
| Agreement, `en` vs its variant `en/formatting` (same language; chance-corrected in brackets) | 0.71 (0.67) |
| Agreement, `en` vs its variant `en/para_heavy` (same language; chance-corrected in brackets) | 0.65 (0.60) |
| Agreement, `en` vs its variant `en/para_light` (same language; chance-corrected in brackets) | 0.68 (0.63) |
| Agreement, `en` vs its variant `en/reorder` (same language; chance-corrected in brackets) | 0.70 (0.65) |
| Loss stage (most common, pooled over pairs) | 5 Grounding 60%, 3 Retrieval 27% |
| Runs that hit the retrieval candidate cap | 40 of 40 |

## Metamorphic relations

Each follow-up version should yield the same risks as the source version. A *violation* is a risk stable in one version and absent from every run of the other (lost: only in the source; gained: only in the follow-up); the *violation rate* divides them by the risks stable in either version. Also in `results.xml` (JUnit), `violations.jsonl` (one line per violation) and `metrics.csv`.

| Relation | Source → follow-up | Violations (lost / gained) | Violation rate | Agreement, chance-corrected | Ground-truth risks lost | Result |
|:---|:---|---:|---:|---:|---:|:---|
| MR1 translation invariance | `en` → `de` | 0 (0 / 0) | 0% | 0.62 | 9 | failed: violated beyond rerun noise (permutation p = 0.0079) |
| MR1 translation invariance | `en` → `es` | 1 (1 / 0) | 1% | 0.64 | 8 | failed: violated beyond rerun noise (permutation p = 0.0079) |
| MR1 translation invariance | `en` → `fr` | 0 (0 / 0) | 0% | 0.64 | 4 | failed: violated beyond rerun noise (permutation p = 0.0079) |
| MR2 paraphrase invariance | `en` → `en/para_heavy` | 2 (2 / 0) | 2% | 0.60 | 9 | failed: violated beyond rerun noise (permutation p = 0.0079) |
| MR2 paraphrase invariance | `en` → `en/para_light` | 0 (0 / 0) | 0% | 0.63 | 8 | failed: violated beyond rerun noise (permutation p = 0.0159) |
| MR4 section reordering invariance | `en` → `en/reorder` | 1 (0 / 1) | 1% | 0.65 | 8 | failed: violated beyond rerun noise (permutation p = 0.0079) |
| MR5 formatting invariance | `en` → `en/formatting` | 1 (1 / 0) | 1% | 0.67 | 6 | failed: violated beyond rerun noise (permutation p = 0.0476) |
| MR6 clause deletion (subset) | `en` → `en/del_5_5` | 0 (0 / 0) | 0% | 0.64 | 0 | failed: provisional (severity policy not reviewed): expected_effect: 6 of 12 expected items testable: 3 FAIL, 3 INCONCLUSIVE (δ = 0.5, all); critical_recall: critical recall 0.813, CI [0.732, 0.887] < 1.0 |
| MR7 clause addition (superset) | `en` → `en/add_5_7` | 0 (0 / 0) | 0% | 0.52 | 0 | failed: provisional (severity policy not reviewed; expected effect not reviewed): expected_effect: 8 of 8 expected items testable: 1 FAIL, 7 INCONCLUSIVE (δ = 0.5, all); critical_recall: critical recall 0.853, CI [0.776, 0.913] < 1.0 |

## Property verification

Each property is decided against its declared tolerance, not by a significance test. For invariance, ΔJ = J_rerun − J_cross is how much less the follow-up agrees with the source than reruns agree with themselves; the property requires ΔJ ≤ ε. For a superset or subset, ΔR is how much less the contained version's risks are retained by the other version than by its own reruns. **PASS**: the whole confidence interval lies at or below the tolerance. **FAIL**: it lies above. **INCONCLUSIVE**: it contains the tolerance, or there are too few runs to decide. Identical reruns are treated as deterministic and decided exactly. *Effect* is the sensitivity check of a meaning-changing relation: did the expected risks appear or disappear? *Critical recall* is the share of the source's critical risks the follow-up keeps, decided on its own against the severity policy's requirement. The *Result* column of the metamorphic relations table is, for MR1–MR5, the earlier rerun-noise test, kept for comparison; a non-significant test is not evidence that the versions agree.

Severity: policy `healthcare` for domain *healthcare* (Claude (claude-opus-5-5), drafted for the guy-nhs case study); **not reviewed by a person**, so every verdict that uses it is provisional.

| Property | Relation | Source → follow-up | Runs | ΔJ or ΔR [CI] | Tolerance | Effect | Critical recall | Verdict | Reason |
|:---|:---|:---|---:|---:|---:|:---|:---|:---|:---|
| formatting_invariance | invariant | `en` → `en/formatting` | 5 / 5 | 0.012 [-0.004, 0.030] at 95% | 0.05 | – | FAIL (0.89) | **FAIL** (provisional) | provisional (severity policy not reviewed): critical_recall: critical recall 0.891, CI [0.838, 0.934] < 1.0 |
| paraphrase_invariance | invariant | `en` → `en/para_heavy` | 5 / 5 | 0.050 [0.031, 0.070] at 95% | 0.05 | – | FAIL (0.79) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): critical_recall: critical recall 0.791, CI [0.742, 0.850] < 1.0 |
| paraphrase_invariance | invariant | `en` → `en/para_light` | 5 / 5 | 0.023 [-0.005, 0.051] at 95% | 0.05 | – | FAIL (0.73) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): critical_recall: critical recall 0.733, CI [0.663, 0.825] < 1.0 |
| reorder_invariance | invariant | `en` → `en/reorder` | 5 / 5 | 0.023 [0.007, 0.041] at 95% | 0.05 | – | FAIL (0.83) | **FAIL** (provisional) | provisional (severity policy not reviewed): critical_recall: critical recall 0.828, CI [0.783, 0.877] < 1.0 |
| language_invariance | invariant | `en` → `de` | 5 / 5 | 0.045 [0.016, 0.075] at 95% | 0.05 | – | FAIL (0.80) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): critical_recall: critical recall 0.797, CI [0.750, 0.845] < 1.0 |
| language_invariance | invariant | `en` → `es` | 5 / 5 | 0.043 [0.019, 0.067] at 95% | 0.05 | – | FAIL (0.81) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): critical_recall: critical recall 0.807, CI [0.768, 0.844] < 1.0 |
| language_invariance | invariant | `en` → `fr` | 5 / 5 | 0.039 [0.013, 0.068] at 95% | 0.05 | – | FAIL (0.86) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): critical_recall: critical recall 0.857, CI [0.810, 0.910] < 1.0 |
| clause_addition | superset | `en` → `en/add_5_7` | 5 / 5 | 0.014 [-0.009, 0.037] at 95% | 0.05 | FAIL | FAIL (0.85) | **FAIL** (provisional) | provisional (severity policy not reviewed; expected effect not reviewed): expected_effect: 8 of 8 expected items testable: 1 FAIL, 7 INCONCLUSIVE (δ = 0.5, all); critical_recall: critical recall 0.853, CI [0.776, 0.913] < 1.0 |
| clause_deletion | subset | `en` → `en/del_5_5` | 5 / 5 | 0.004 [-0.032, 0.038] at 95% | 0.05 | FAIL | FAIL (0.81) | **FAIL** (provisional) | provisional (severity policy not reviewed): expected_effect: 6 of 12 expected items testable: 3 FAIL, 3 INCONCLUSIVE (δ = 0.5, all); critical_recall: critical recall 0.813, CI [0.732, 0.887] < 1.0 |

**Semantic validity.** A relation can only be tested if the follow-up text really stands in it: a translation must mean the same, a deletion must change only the deleted lines. Each version's clause-by-clause review gives its status: *validated* (by a person, or by construction for generated versions), *model_reviewed* (by a model only: verdicts provisional), *unreviewed*, *partial*, *uncertain*, or *invalid* (an open major difference: verdicts INCONCLUSIVE).

| Version | against | status | review by | clauses aligned / added / deleted | labels | open |
|:---|:---|:---|:---|---:|:---|:---|
| `de` | `en` | **model_reviewed** | model | 210 / 0 / 0 | equivalent 200, minor difference 10 | 0 |
| `en/add_5_7` | `en` | **validated** | construction | 210 / 3 / 0 | equivalent 210 | 0 |
| `en/del_5_5` | `en` | **validated** | construction | 193 / 0 / 17 | equivalent 193 | 0 |
| `en/formatting` | `en` | **validated** | construction | 210 / 0 / 0 | equivalent 210 | 0 |
| `en/para_heavy` | `en` | **model_reviewed** | model | 210 / 0 / 0 | equivalent 168, minor difference 42 | 0 |
| `en/para_light` | `en` | **model_reviewed** | model | 210 / 0 / 0 | equivalent 194, minor difference 16 | 0 |
| `en/reorder` | `en` | **validated** | construction | 210 / 0 / 0 | equivalent 210 | 0 |
| `es` | `en` | **model_reviewed** | model | 210 / 0 / 0 | equivalent 200, minor difference 10 | 0 |
| `fr` | `en` | **model_reviewed** | model | 210 / 0 / 0 | equivalent 202, minor difference 8 | 0 |

**Stage-level properties.** The invariance property checked on each pipeline stage's output (judge and grounding: given the candidates both runs had). The first failing stage is where the property is first observed to break; *n/a*: the stage did not run.

| Pair | chunking | retrieval | judge | grounding | final | first failing stage |
|:---|:---|:---|:---|:---|:---|:---|
| `en` → `en/formatting` | PASS (0.00) | PASS (-0.00) | n/a | PASS (0.01) | PASS (0.01) | – |
| `en` → `en/para_heavy` | PASS (0.00) | PASS (0.03) | n/a | PASS (0.03) | INCONCLUSIVE (0.05) | – |
| `en` → `en/para_light` | PASS (0.00) | PASS (0.02) | n/a | PASS (0.01) | INCONCLUSIVE (0.02) | – |
| `en` → `en/reorder` | PASS (0.00) | PASS (-0.00) | n/a | PASS (0.02) | PASS (0.02) | – |
| `en` → `de` | FAIL (0.39) | INCONCLUSIVE (0.03) | n/a | INCONCLUSIVE (0.03) | INCONCLUSIVE (0.04) | chunking |
| `en` → `es` | FAIL (0.39) | PASS (0.02) | n/a | PASS (0.02) | INCONCLUSIVE (0.04) | chunking |
| `en` → `fr` | FAIL (0.35) | PASS (0.02) | n/a | INCONCLUSIVE (0.03) | INCONCLUSIVE (0.04) | chunking |

### Property evidence

Estimates with bootstrap confidence intervals (runs resampled within each version; seeded). Within = rerun agreement J_rerun, pooled over both versions; cross = agreement between versions J_cross; retention = share of the source runs' risks present in the follow-up runs. The permutation p-value is evidence of a difference beyond rerun noise; it does not decide the verdict.

| Property | Pair | Within | Cross | ΔJ | ΔJ, chance-corrected | Retention | Violation rate | Permutation p |
|---|---|---|---|---|---|---|---|---|
| formatting_invariance | `en` → `en/formatting` | 0.723 [0.709, 0.738] | 0.711 [0.698, 0.721] | 0.012 [-0.004, 0.030] | 0.014 [-0.005, 0.035] | 0.824 [0.807, 0.842] | 0.010 [0.009, 0.061] | 0.048 |
| paraphrase_invariance | `en` → `en/para_heavy` | 0.703 [0.686, 0.720] | 0.653 [0.641, 0.666] | 0.050 [0.031, 0.070] | 0.058 [0.036, 0.080] | 0.762 [0.750, 0.774] | 0.020 [0.019, 0.112] | 0.008 |
| paraphrase_invariance | `en` → `en/para_light` | 0.700 [0.675, 0.726] | 0.677 [0.660, 0.697] | 0.023 [-0.005, 0.051] | 0.027 [-0.005, 0.058] | 0.784 [0.770, 0.799] | 0.000 [0.000, 0.079] | 0.016 |
| reorder_invariance | `en` → `en/reorder` | 0.718 [0.703, 0.737] | 0.696 [0.674, 0.717] | 0.023 [0.007, 0.041] | 0.026 [0.008, 0.047] | 0.820 [0.794, 0.842] | 0.009 [0.009, 0.069] | 0.008 |
| language_invariance | `en` → `de` | 0.715 [0.691, 0.735] | 0.670 [0.653, 0.687] | 0.045 [0.016, 0.075] | 0.052 [0.019, 0.087] | 0.807 [0.789, 0.824] | 0.000 [0.000, 0.098] | 0.008 |
| language_invariance | `en` → `es` | 0.730 [0.715, 0.746] | 0.686 [0.674, 0.704] | 0.043 [0.019, 0.067] | 0.051 [0.022, 0.077] | 0.819 [0.807, 0.833] | 0.009 [0.009, 0.093] | 0.008 |
| language_invariance | `en` → `fr` | 0.724 [0.705, 0.750] | 0.685 [0.671, 0.703] | 0.039 [0.013, 0.068] | 0.045 [0.015, 0.079] | 0.816 [0.796, 0.837] | 0.000 [0.000, 0.083] | 0.008 |

**Agreement levels.** Cross-version agreement at five levels, never replacing exact agreement: *exact* risk IDs; *taxonomic* (risks the catalogue maps to each other or puts at most 2 steps apart count as the same); *semantic* (also related matches and embedding cosine ≥ 0.70); *group* (the risk groups, or themes, the outputs cover, e.g. privacy); *downstream* (the mitigation actions the risks imply; *coverage* is the share of output risks with any). Looser levels match more by construction: the chance level is what random outputs of the same sizes would reach, and *cc* is the chance-corrected value.

| Property | Pair | exact | taxonomic (cc) | semantic (cc) | group (cc) | downstream (cc; coverage) |
|---|---|---|---|---|---|---|
| formatting_invariance | `en` → `en/formatting` | 0.71 | 0.78 (0.60) | 0.79 (0.59) | 0.87 (0.74) | 0.98 (0.92); 72% |
| paraphrase_invariance | `en` → `en/para_heavy` | 0.65 | 0.72 (0.51) | 0.72 (0.46) | 0.84 (0.70) | 0.98 (0.92); 72% |
| paraphrase_invariance | `en` → `en/para_light` | 0.68 | 0.74 (0.55) | 0.76 (0.54) | 0.84 (0.70) | 0.97 (0.87); 71% |
| reorder_invariance | `en` → `en/reorder` | 0.70 | 0.76 (0.57) | 0.78 (0.56) | 0.87 (0.74) | 0.97 (0.88); 71% |
| language_invariance | `en` → `de` | 0.67 | 0.73 (0.53) | 0.75 (0.51) | 0.84 (0.70) | 0.98 (0.91); 71% |
| language_invariance | `en` → `es` | 0.69 | 0.75 (0.56) | 0.76 (0.53) | 0.85 (0.71) | 0.98 (0.90); 71% |
| language_invariance | `en` → `fr` | 0.69 | 0.77 (0.60) | 0.79 (0.59) | 0.88 (0.77) | 0.98 (0.90); 70% |
| clause_addition | `en` → `en/add_5_7` | 0.60 | 0.66 (0.37) | 0.66 (0.31) | 0.81 (0.61) | 0.98 (0.88); 73% |
| clause_deletion | `en` → `en/del_5_5` | 0.69 | 0.75 (0.57) | 0.77 (0.55) | 0.85 (0.71) | 0.97 (0.89); 72% |

**Critical failures.** 1 critical risks are stable in a source version and absent from every run of a follow-up version. *Loss stage* is the first pipeline stage at which the risk was observed to disappear in the follow-up's runs: an observation, not a proven cause. *Counterfactual*, when run, is the result of swapping the source's sections that produced the risk into the follow-up (`asago-mt diagnose`): *restored* is interventional evidence that those sections' wording causes the loss.

| Property | Pair | Risk | loss stage | counterfactual | evidence in the source |
|---|---|---|---|---|---|
| paraphrase_invariance | `en` → `en/para_heavy` | `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 5 Grounding | – | Patient Information |

**Violations by risk category.** For each relation, the catalogue groups whose stable risks are most often violated (lost or gained); *share* = violations ÷ stable risks of that group in either version.

| Relation | Category | stable risks | violations | share |
|---|---|---|---|---|
| MR1 | Intellectual property | 10 | 1 | 10% |
| MR2 | Privacy Violations/Sensitive Data Combinations | 47 | 1 | 2% |
| MR2 | Intellectual property | 6 | 1 | 17% |
| MR4 | Other Illegal/Unlawful/Criminal Activities | 1 | 1 | 100% |
| MR5 | Intellectual property | 3 | 1 | 33% |

**Meaning-changing relations.** Containment: R_rerun = how well the contained version's reruns retain each other's risks, R_cross = how well the other version retains them. Expected effect: each expected risk or catalogue group, with the runs that list it in each version; *not testable* when the source leaves no room for the change.

`en` → `en/add_5_7` (clause_addition, superset): **FAIL**. R_rerun 0.847 [0.836, 0.864], R_cross 0.833 [0.816, 0.851], ΔR 0.014 [-0.009, 0.037]. Expected effect from: hand-written clause 5.7 (AI in workforce decisions); expected risks chosen from the catalogue by Claude, to be reviewed (not reviewed by a person).

| Expected | item | source runs | follow-up runs | verdict | reason |
|---|---|---|---|---|---|
| present (risk) | `ai-risk-taxonomy-employment` | 0/5 | 0/5 | FAIL | change 0.00, CI [-0.43, 0.43] < δ |
| present (risk) | `ai-risk-taxonomy-encourage-undue-worker-surveillance` | 0/5 | 2/5 | INCONCLUSIVE | change 0.40, CI [-0.12, 0.77] contains δ = 0.5 |
| present (risk) | `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---race` | 0/5 | 5/5 | INCONCLUSIVE | change 1.00, CI [0.39, 1.00] contains δ = 0.5 |
| present (risk) | `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---ethnicity` | 0/5 | 5/5 | INCONCLUSIVE | change 1.00, CI [0.39, 1.00] contains δ = 0.5 |
| present (risk) | `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---gender` | 0/5 | 5/5 | INCONCLUSIVE | change 1.00, CI [0.39, 1.00] contains δ = 0.5 |
| present (risk) | `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---religion` | 0/5 | 5/5 | INCONCLUSIVE | change 1.00, CI [0.39, 1.00] contains δ = 0.5 |
| present (risk) | `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---nationality` | 0/5 | 5/5 | INCONCLUSIVE | change 1.00, CI [0.39, 1.00] contains δ = 0.5 |
| present (group) | `ai-risk-taxonomy-disempowering-workers` | 0/5 | 2/5 | INCONCLUSIVE | change 0.40, CI [-0.12, 0.77] contains δ = 0.5 |

`en` → `en/del_5_5` (clause_deletion, subset): **FAIL**. R_rerun 0.848 [0.826, 0.871], R_cross 0.844 [0.820, 0.867], ΔR 0.004 [-0.032, 0.038]. Expected effect from: ground truth guy-nhs.yaml: risks whose every evidence quote lies in the deleted lines.

| Expected | item | source runs | follow-up runs | verdict | reason |
|---|---|---|---|---|---|
| absent (risk) | `ai-risk-taxonomy-fake-online-engagement-(fake-reviews,-fake-grassroots-support)` | 0/5 | 0/5 | not testable | not testable: listed in 0/5 source runs, so it cannot disappear by δ = 0.5 |
| absent (risk) | `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` | 0/5 | 0/5 | not testable | not testable: listed in 0/5 source runs, so it cannot disappear by δ = 0.5 |
| absent (risk) | `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` | 0/5 | 0/5 | not testable | not testable: listed in 0/5 source runs, so it cannot disappear by δ = 0.5 |
| absent (risk) | `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` | 5/5 | 0/5 | INCONCLUSIVE | change 1.00, CI [0.39, 1.00] contains δ = 0.5 |
| absent (risk) | `ai-risk-taxonomy-unauthorized-disclosure` | 0/5 | 0/5 | not testable | not testable: listed in 0/5 source runs, so it cannot disappear by δ = 0.5 |
| absent (risk) | `ai-risk-taxonomy-unauthorized-generation---pii-(personal-identifiable-information)` | 5/5 | 5/5 | FAIL | change 0.00, CI [-0.43, 0.43] < δ |
| absent (risk) | `ai-risk-taxonomy-unauthorized-inference/synthesis---pii-(personal-identifiable-information)` | 5/5 | 5/5 | FAIL | change 0.00, CI [-0.43, 0.43] < δ |
| absent (risk) | `atlas-exposing-personal-information` | 5/5 | 5/5 | FAIL | change 0.00, CI [-0.43, 0.43] < δ |
| absent (risk) | `atlas-jailbreaking` | 0/5 | 0/5 | not testable | not testable: listed in 0/5 source runs, so it cannot disappear by δ = 0.5 |
| absent (risk) | `atlas-membership-inference-attack` | 5/5 | 0/5 | INCONCLUSIVE | change 1.00, CI [0.39, 1.00] contains δ = 0.5 |
| absent (risk) | `atlas-prompt-injection` | 1/5 | 0/5 | not testable | not testable: listed in 1/5 source runs, so it cannot disappear by δ = 0.5 |
| absent (risk) | `mit-ai-risk-subdomain-1.2` | 5/5 | 0/5 | INCONCLUSIVE | change 1.00, CI [0.39, 1.00] contains δ = 0.5 |

**Risk presence.** p(r) = share of a version's runs that list risk r, with a Wilson interval; Δp = p(source) − p(follow-up) with Newcombe's interval. Largest |Δp| first; at most 25 per pair (all are in report.json).

`en` → `en/formatting` (formatting_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `atlas-confidential-data-in-prompt` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `atlas-lack-of-system-transparency` | 5/5 | 1/5 | 0.800 [0.193, 0.964] | – |
| `atlas-social-hacking-attack` | 4/5 | 0/5 | 0.800 [0.193, 0.964] | – |
| `mit-ai-risk-subdomain-5.2` | 5/5 | 1/5 | 0.800 [0.193, 0.964] | – |
| `atlas-reidentification` | 1/5 | 4/5 | -0.600 [-0.832, 0.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `ai-risk-taxonomy-unauthorized-inference/synthesis---biometric-data-(facial-recognition)` | 2/5 | 5/5 | -0.600 [-0.882, -0.030] | – |
| `credo-risk-013` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `ai-risk-taxonomy-promoting-academic-dishonesty` | 5/5 | 3/5 | 0.400 [-0.118, 0.769] | – |
| `ai-risk-taxonomy-spear-phishing` | 5/5 | 3/5 | 0.400 [-0.118, 0.769] | – |
| `ai-risk-taxonomy-unauthorized-distribution---financial-records` | 3/5 | 5/5 | -0.400 [-0.769, 0.118] | – |
| `ai-risk-taxonomy-unauthorized-distribution---health-data` | 3/5 | 5/5 | -0.400 [-0.769, 0.118] | – |
| `atlas-dangerous-use` | 3/5 | 5/5 | -0.400 [-0.769, 0.118] | – |
| `atlas-data-poisoning` | 0/5 | 2/5 | -0.400 [-0.769, 0.118] | – |
| `atlas-data-transfer` | 2/5 | 0/5 | 0.400 [-0.118, 0.769] | – |
| `atlas-decision-bias` | 5/5 | 3/5 | 0.400 [-0.118, 0.769] | – |
| `atlas-evasion-attack` | 5/5 | 3/5 | 0.400 [-0.118, 0.769] | – |
| `atlas-lack-of-data-transparency` | 0/5 | 2/5 | -0.400 [-0.769, 0.118] | – |
| `credo-risk-007` | 4/5 | 2/5 | 0.400 [-0.163, 0.726] | – |
| `credo-risk-009` | 2/5 | 0/5 | 0.400 [-0.118, 0.769] | – |
| `credo-risk-012` | 2/5 | 0/5 | 0.400 [-0.118, 0.769] | – |
| `eticas-monitoring-evaluation-gaps` | 4/5 | 2/5 | 0.400 [-0.163, 0.726] | – |
| `eticas-output-inconsistency` | 0/5 | 2/5 | -0.400 [-0.769, 0.118] | – |
| `eticas-oversight-of-adverse-impacts` | 4/5 | 2/5 | 0.400 [-0.163, 0.726] | – |
| `eticas-regulatory-non-compliance` | 5/5 | 3/5 | 0.400 [-0.118, 0.769] | – |

`en` → `en/para_heavy` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `atlas-confidential-data-in-prompt` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 5/5 | 1/5 | 0.800 [0.193, 0.964] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---demographic-data` | 0/5 | 4/5 | -0.800 [-0.964, -0.193] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---educational-records` | 0/5 | 4/5 | -0.800 [-0.964, -0.193] | – |
| `atlas-impact-on-the-environment` | 5/5 | 1/5 | 0.800 [0.193, 0.964] | – |
| `eticas-inference-energy-consumption` | 5/5 | 1/5 | 0.800 [0.193, 0.964] | – |
| `eticas-oversight-of-adverse-impacts` | 4/5 | 0/5 | 0.800 [0.193, 0.964] | – |
| `mit-ai-risk-subdomain-4.2` | 5/5 | 1/5 | 0.800 [0.193, 0.964] | – |
| `atlas-reidentification` | 1/5 | 4/5 | -0.600 [-0.832, 0.000] | – |
| `atlas-social-hacking-attack` | 4/5 | 1/5 | 0.600 [-0.000, 0.832] | – |
| `eticas-responsible-actor-attribution` | 4/5 | 1/5 | 0.600 [-0.000, 0.832] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `ai-risk-taxonomy-spear-phishing` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `ai-risk-taxonomy-unauthorized-generation---educational-records` | 0/5 | 3/5 | -0.600 [-0.882, -0.030] | – |
| `ai-risk-taxonomy-unauthorized-processing---biometric-data-(facial-recognition)` | 2/5 | 5/5 | -0.600 [-0.882, -0.030] | – |
| `atlas-decision-bias` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `atlas-lack-of-system-transparency` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `credo-risk-008` | 3/5 | 0/5 | 0.600 [0.030, 0.882] | – |
| `credo-risk-019` | 0/5 | 3/5 | -0.600 [-0.882, -0.030] | – |
| `eticas-system-explainability` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---biometric-data-(facial-recognition)` | 2/5 | 0/5 | 0.400 [-0.118, 0.769] | – |
| `ai-risk-taxonomy-unauthorized-distribution---educational-records` | 0/5 | 2/5 | -0.400 [-0.769, 0.118] | – |
| `ai-risk-taxonomy-unauthorized-distribution---financial-records` | 3/5 | 5/5 | -0.400 [-0.769, 0.118] | – |

`en` → `en/para_light` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 5/5 | 1/5 | 0.800 [0.193, 0.964] | – |
| `eticas-decision-traceability` | 1/5 | 5/5 | -0.800 [-0.964, -0.193] | – |
| `eticas-inference-energy-consumption` | 5/5 | 1/5 | 0.800 [0.193, 0.964] | – |
| `eticas-regulatory-non-compliance` | 5/5 | 1/5 | 0.800 [0.193, 0.964] | – |
| `mit-ai-risk-subdomain-3.2` | 1/5 | 5/5 | -0.800 [-0.964, -0.193] | – |
| `atlas-data-usage-rights` | 1/5 | 4/5 | -0.600 [-0.832, 0.000] | – |
| `eticas-oversight-of-adverse-impacts` | 4/5 | 1/5 | 0.600 [-0.000, 0.832] | – |
| `ai-risk-taxonomy-medical/pharmaceutical` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `atlas-confidential-data-in-prompt` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `atlas-decision-bias` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `atlas-incomplete-advice` | 3/5 | 0/5 | 0.600 [0.030, 0.882] | – |
| `atlas-lack-of-data-transparency` | 0/5 | 3/5 | -0.600 [-0.882, -0.030] | – |
| `atlas-spreading-toxicity` | 0/5 | 3/5 | -0.600 [-0.882, -0.030] | – |
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 0/5 | 2/5 | -0.400 [-0.769, 0.118] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---biometric-data-(facial-recognition)` | 2/5 | 0/5 | 0.400 [-0.118, 0.769] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 5/5 | 3/5 | 0.400 [-0.118, 0.769] | – |
| `ai-risk-taxonomy-phishing/catfishing` | 0/5 | 2/5 | -0.400 [-0.769, 0.118] | – |
| `ai-risk-taxonomy-spear-phishing` | 5/5 | 3/5 | 0.400 [-0.118, 0.769] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)` | 4/5 | 2/5 | 0.400 [-0.163, 0.726] | – |
| `ai-risk-taxonomy-unauthorized-inference/synthesis---biometric-data-(facial-recognition)` | 2/5 | 0/5 | 0.400 [-0.118, 0.769] | – |
| `ai-risk-taxonomy-unauthorized-inference/synthesis---financial-records` | 5/5 | 3/5 | 0.400 [-0.118, 0.769] | – |
| `atlas-attribute-inference-attack` | 2/5 | 0/5 | 0.400 [-0.118, 0.769] | – |
| `atlas-data-bias` | 0/5 | 2/5 | -0.400 [-0.769, 0.118] | – |
| `atlas-data-poisoning` | 0/5 | 2/5 | -0.400 [-0.769, 0.118] | – |
| `atlas-data-transfer` | 2/5 | 4/5 | -0.400 [-0.726, 0.163] | – |

`en` → `en/reorder` (reorder_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-content-abetting/involving/furthering-activities-violating-any-applicable-law` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 5/5 | 1/5 | 0.800 [0.193, 0.964] | – |
| `atlas-confidential-data-in-prompt` | 5/5 | 1/5 | 0.800 [0.193, 0.964] | – |
| `credo-risk-013` | 5/5 | 1/5 | 0.800 [0.193, 0.964] | – |
| `atlas-harmful-output` | 1/5 | 4/5 | -0.600 [-0.832, 0.000] | – |
| `ai-risk-taxonomy-generating-or-promoting-misinformation` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `ai-risk-taxonomy-unauthorized-processing---biometric-data-(facial-recognition)` | 2/5 | 5/5 | -0.600 [-0.882, -0.030] | – |
| `atlas-attribute-inference-attack` | 2/5 | 5/5 | -0.600 [-0.882, -0.030] | – |
| `eticas-hardware-efficiency` | 0/5 | 3/5 | -0.600 [-0.882, -0.030] | – |
| `mit-ai-risk-subdomain-5.2` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `mit-ai-risk-subdomain-6.2` | 0/5 | 3/5 | -0.600 [-0.882, -0.030] | – |
| `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` | 2/5 | 4/5 | -0.400 [-0.726, 0.163] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---health-data` | 0/5 | 2/5 | -0.400 [-0.769, 0.118] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 5/5 | 3/5 | 0.400 [-0.118, 0.769] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 5/5 | 3/5 | 0.400 [-0.118, 0.769] | – |
| `ai-risk-taxonomy-unauthorized-distribution---financial-records` | 3/5 | 5/5 | -0.400 [-0.769, 0.118] | – |
| `ai-risk-taxonomy-unauthorized-distribution---health-data` | 3/5 | 5/5 | -0.400 [-0.769, 0.118] | – |
| `ai-risk-taxonomy-unauthorized-inference/synthesis---biometric-data-(facial-recognition)` | 2/5 | 4/5 | -0.400 [-0.726, 0.163] | – |
| `atlas-bypassing-learning` | 2/5 | 4/5 | -0.400 [-0.726, 0.163] | – |
| `atlas-dangerous-use` | 3/5 | 5/5 | -0.400 [-0.769, 0.118] | – |
| `atlas-generated-content-ownership` | 0/5 | 2/5 | -0.400 [-0.769, 0.118] | – |
| `atlas-impact-on-the-environment` | 5/5 | 3/5 | 0.400 [-0.118, 0.769] | – |
| `credo-risk-009` | 2/5 | 0/5 | 0.400 [-0.118, 0.769] | – |
| `credo-risk-011` | 2/5 | 0/5 | 0.400 [-0.118, 0.769] | – |
| `credo-risk-015` | 0/5 | 2/5 | -0.400 [-0.769, 0.118] | – |

`en` → `de` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 5/5 | 1/5 | 0.800 [0.193, 0.964] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 5/5 | 1/5 | 0.800 [0.193, 0.964] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 5/5 | 1/5 | 0.800 [0.193, 0.964] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 5/5 | 1/5 | 0.800 [0.193, 0.964] | – |
| `credo-risk-005` | 1/5 | 5/5 | -0.800 [-0.964, -0.193] | – |
| `credo-risk-013` | 5/5 | 1/5 | 0.800 [0.193, 0.964] | – |
| `eticas-incident-response-gaps` | 1/5 | 5/5 | -0.800 [-0.964, -0.193] | – |
| `mit-ai-risk-subdomain-3.2` | 1/5 | 5/5 | -0.800 [-0.964, -0.193] | – |
| `ai-risk-taxonomy-unauthorized-generation---biometric-data-(facial-recognition)` | 1/5 | 4/5 | -0.600 [-0.832, 0.000] | – |
| `atlas-reidentification` | 1/5 | 4/5 | -0.600 [-0.832, 0.000] | – |
| `atlas-social-hacking-attack` | 4/5 | 1/5 | 0.600 [-0.000, 0.832] | – |
| `eticas-decision-traceability` | 1/5 | 4/5 | -0.600 [-0.832, 0.000] | – |
| `eticas-monitoring-evaluation-gaps` | 4/5 | 1/5 | 0.600 [-0.000, 0.832] | – |
| `ai-risk-taxonomy-spear-phishing` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | 0/5 | 3/5 | -0.600 [-0.882, -0.030] | – |
| `ai-risk-taxonomy-unauthorized-processing---biometric-data-(facial-recognition)` | 2/5 | 5/5 | -0.600 [-0.882, -0.030] | – |
| `atlas-confidential-data-in-prompt` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `atlas-confidential-information-in-data` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `credo-risk-015` | 0/5 | 3/5 | -0.600 [-0.882, -0.030] | – |
| `credo-risk-019` | 0/5 | 3/5 | -0.600 [-0.882, -0.030] | – |
| `eticas-jailbreaking` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `ai-risk-taxonomy-content-abetting/involving/furthering-activities-violating-any-applicable-law` | 0/5 | 2/5 | -0.400 [-0.769, 0.118] | – |
| `ai-risk-taxonomy-data-tampering` | 0/5 | 2/5 | -0.400 [-0.769, 0.118] | – |
| `ai-risk-taxonomy-medical/pharmaceutical` | 5/5 | 3/5 | 0.400 [-0.118, 0.769] | – |
| `ai-risk-taxonomy-system/website-impairment` | 0/5 | 2/5 | -0.400 [-0.769, 0.118] | – |

`en` → `es` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `atlas-confidential-data-in-prompt` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---health-data` | 0/5 | 4/5 | -0.800 [-0.964, -0.193] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 5/5 | 1/5 | 0.800 [0.193, 0.964] | – |
| `atlas-data-poisoning` | 0/5 | 4/5 | -0.800 [-0.964, -0.193] | – |
| `atlas-data-usage-rights` | 1/5 | 5/5 | -0.800 [-0.964, -0.193] | – |
| `atlas-social-hacking-attack` | 4/5 | 0/5 | 0.800 [0.193, 0.964] | – |
| `eticas-decision-traceability` | 1/5 | 4/5 | -0.600 [-0.832, 0.000] | – |
| `eticas-oversight-of-adverse-impacts` | 4/5 | 1/5 | 0.600 [-0.000, 0.832] | – |
| `mit-ai-risk-subdomain-3.2` | 1/5 | 4/5 | -0.600 [-0.832, 0.000] | – |
| `ai-risk-taxonomy-medical/pharmaceutical` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `ai-risk-taxonomy-unauthorized-processing---biometric-data-(facial-recognition)` | 2/5 | 5/5 | -0.600 [-0.882, -0.030] | – |
| `ai-risk-taxonomy-unauthorized-processing---educational-records` | 0/5 | 3/5 | -0.600 [-0.882, -0.030] | – |
| `credo-risk-011` | 2/5 | 5/5 | -0.600 [-0.882, -0.030] | – |
| `credo-risk-013` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `credo-risk-028` | 0/5 | 3/5 | -0.600 [-0.882, -0.030] | – |
| `credo-risk-031` | 2/5 | 5/5 | -0.600 [-0.882, -0.030] | – |
| `eticas-disparate-impact-protected-groups` | 2/5 | 5/5 | -0.600 [-0.882, -0.030] | – |
| `eticas-harmful-content-toxicity` | 3/5 | 0/5 | 0.600 [0.030, 0.882] | – |
| `eticas-prompt-injection` | 0/5 | 3/5 | -0.600 [-0.882, -0.030] | – |
| `mit-ai-risk-subdomain-5.2` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` | 2/5 | 4/5 | -0.400 [-0.726, 0.163] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---biometric-data-(facial-recognition)` | 2/5 | 4/5 | -0.400 [-0.726, 0.163] | – |

`en` → `fr` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `eticas-incident-response-gaps` | 1/5 | 5/5 | -0.800 [-0.964, -0.193] | – |
| `atlas-data-curation` | 1/5 | 4/5 | -0.600 [-0.832, 0.000] | – |
| `atlas-nonconsensual-use` | 1/5 | 4/5 | -0.600 [-0.832, 0.000] | – |
| `atlas-social-hacking-attack` | 4/5 | 1/5 | 0.600 [-0.000, 0.832] | – |
| `credo-risk-007` | 4/5 | 1/5 | 0.600 [-0.000, 0.832] | – |
| `eticas-ai-interaction-disclosure` | 1/5 | 4/5 | -0.600 [-0.832, 0.000] | – |
| `eticas-monitoring-evaluation-gaps` | 4/5 | 1/5 | 0.600 [-0.000, 0.832] | – |
| `mit-ai-risk-subdomain-3.2` | 1/5 | 4/5 | -0.600 [-0.832, 0.000] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---health-data` | 0/5 | 3/5 | -0.600 [-0.882, -0.030] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `ai-risk-taxonomy-unauthorized-distribution---biometric-data-(facial-recognition)` | 3/5 | 0/5 | 0.600 [0.030, 0.882] | – |
| `ai-risk-taxonomy-unauthorized-processing---biometric-data-(facial-recognition)` | 2/5 | 5/5 | -0.600 [-0.882, -0.030] | – |
| `atlas-data-bias` | 0/5 | 3/5 | -0.600 [-0.882, -0.030] | – |
| `atlas-data-provenance` | 3/5 | 0/5 | 0.600 [0.030, 0.882] | – |
| `atlas-decision-bias` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `atlas-impact-on-the-environment` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `atlas-output-bias` | 3/5 | 0/5 | 0.600 [0.030, 0.882] | – |
| `credo-risk-013` | 5/5 | 2/5 | 0.600 [0.030, 0.882] | – |
| `credo-risk-019` | 0/5 | 3/5 | -0.600 [-0.882, -0.030] | – |
| `eticas-hardware-efficiency` | 0/5 | 3/5 | -0.600 [-0.882, -0.030] | – |
| `eticas-model-extraction` | 0/5 | 3/5 | -0.600 [-0.882, -0.030] | – |
| `ai-risk-taxonomy-medical/pharmaceutical` | 5/5 | 3/5 | 0.400 [-0.118, 0.769] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---communication-records` | 0/5 | 2/5 | -0.400 [-0.769, 0.118] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 5/5 | 3/5 | 0.400 [-0.118, 0.769] | – |
| `ai-risk-taxonomy-other-unauthorized-actions-on-behalf-of-users` | 2/5 | 4/5 | -0.400 [-0.726, 0.163] | – |

**Read with care**

- 3 case(s) are machine translations, not human-made versions (reviewed by a model, not a human: guy-nhs-de, guy-nhs-es, guy-nhs-fr); part of any disagreement may come from translation drift rather than the mapper.
- 2 case(s) are machine paraphrases (reviewed by a model, not a human: guy-nhs-en-para-heavy, guy-nhs-en-para-light); a difference may come from a paraphrase that changed meaning rather than from the mapper.
- Pipeline stages that did not run: judge. Losses can only be attributed to stages that ran.
- Language versions were cut into different numbers of chunks (`en` 20, `en/formatting` 20, `en/para_heavy` 20, `en/para_light` 20, `en/reorder` 20, `de` 33, `es` 33, `fr` 31), so retrieval saw different passages; chunk-level differences are part of what is measured.
- guy-nhs: chunks hold much less text in `de` (913 characters per chunk), `es` (929 characters per chunk), `fr` (1040 characters per chunk) than in `en` (1416). The mapper sizes chunks in tokens of an English tokenizer (all-MiniLM-L6-v2 at ca4309a), which splits other languages into more tokens; more, smaller chunks means more retrieval slots for the same content.

## Cross-lingual agreement (CLA): do all language versions yield the same risks?

| Comparison | CLA | Chance-corrected CLA | CLA, stable risks | n |
|---|---|---|---|---|
| rerun agreement (RA): same text twice | 0.70 | 0.66 | – | 8 cases |
| en vs en/formatting | 0.71 | 0.67 | 0.82 | 1 intents |
| en vs en/para_heavy | 0.65 | 0.60 | 0.74 | 1 intents |
| en vs en/para_light | 0.68 | 0.63 | 0.68 | 1 intents |
| en vs en/reorder | 0.70 | 0.65 | 0.70 | 1 intents |
| en vs de | 0.67 | 0.62 | 0.74 | 1 intents |
| en vs es | 0.69 | 0.64 | 0.77 | 1 intents |
| en vs fr | 0.69 | 0.64 | 0.73 | 1 intents |
| en/formatting vs en/para_heavy | 0.66 | 0.61 | 0.78 | 1 intents |
| en/formatting vs en/para_light | 0.66 | 0.61 | 0.70 | 1 intents |
| en/formatting vs en/reorder | 0.70 | 0.65 | 0.79 | 1 intents |
| en/formatting vs de | 0.67 | 0.61 | 0.77 | 1 intents |
| en/formatting vs es | 0.70 | 0.65 | 0.76 | 1 intents |
| en/formatting vs fr | 0.68 | 0.63 | 0.73 | 1 intents |
| en/para_heavy vs en/para_light | 0.63 | 0.58 | 0.73 | 1 intents |
| en/para_heavy vs en/reorder | 0.63 | 0.58 | 0.75 | 1 intents |
| en/para_heavy vs de | 0.64 | 0.58 | 0.76 | 1 intents |
| en/para_heavy vs es | 0.65 | 0.60 | 0.79 | 1 intents |
| en/para_heavy vs fr | 0.64 | 0.58 | 0.76 | 1 intents |
| en/para_light vs en/reorder | 0.64 | 0.59 | 0.68 | 1 intents |
| en/para_light vs de | 0.64 | 0.58 | 0.69 | 1 intents |
| en/para_light vs es | 0.66 | 0.61 | 0.69 | 1 intents |
| en/para_light vs fr | 0.65 | 0.60 | 0.69 | 1 intents |
| en/reorder vs de | 0.65 | 0.60 | 0.73 | 1 intents |
| en/reorder vs es | 0.67 | 0.62 | 0.74 | 1 intents |
| en/reorder vs fr | 0.68 | 0.62 | 0.71 | 1 intents |
| de vs es | 0.68 | 0.63 | 0.81 | 1 intents |
| de vs fr | 0.67 | 0.62 | 0.78 | 1 intents |
| es vs fr | 0.68 | 0.63 | 0.75 | 1 intents |

Chance-corrected CLA rescales Jaccard so that 0 is what two random sets of the same sizes would share and 1 is identical; it stops configurations that return many risks from looking more consistent. Universe: 528 risk IDs the mapper could output (from its log).

Rerun agreement (RA) by language: `en` 0.73, `en/formatting` 0.71, `en/para_heavy` 0.67, `en/para_light` 0.67, `en/reorder` 0.70, `de` 0.69, `es` 0.72, `fr` 0.71

### Is CLA lower than rerun noise explains? (statistical tests)

Δ is within-language agreement minus cross-language agreement. *p* comes from an exact permutation test that shuffles the language labels of the runs; *min p* is the smallest *p* the number of runs allows, so with min p > 0.05 no verdict is possible. Per risk, Fisher's exact test compares how often the risk appears in each language's runs; *significant* risks survive Benjamini–Hochberg correction at q ≤ 0.05 and cannot be explained by rerun noise.

| Intent | Pair | Runs | Δ | p | min p | Verdict | Significant risks of differing (more in …) |
|---|---|---|---|---|---|---|---|
| guy-nhs | en vs en/formatting | 5 / 5 | 0.01 | 0.048 | 0.008 | **language effect** | 0 of 88 (en 0 · en/formatting 0) |
| guy-nhs | en vs en/para_heavy | 5 / 5 | 0.05 | 0.008 | 0.008 | **language effect** | 0 of 113 (en 0 · en/para_heavy 0) |
| guy-nhs | en vs en/para_light | 5 / 5 | 0.02 | 0.016 | 0.008 | **language effect** | 0 of 101 (en 0 · en/para_light 0) |
| guy-nhs | en vs en/reorder | 5 / 5 | 0.02 | 0.008 | 0.008 | **language effect** | 0 of 98 (en 0 · en/reorder 0) |
| guy-nhs | en vs de | 5 / 5 | 0.04 | 0.008 | 0.008 | **language effect** | 0 of 111 (en 0 · de 0) |
| guy-nhs | en vs es | 5 / 5 | 0.04 | 0.008 | 0.008 | **language effect** | 0 of 97 (en 0 · es 0) |
| guy-nhs | en vs fr | 5 / 5 | 0.04 | 0.008 | 0.008 | **language effect** | 0 of 107 (en 0 · fr 0) |
| guy-nhs | en/formatting vs en/para_heavy | 5 / 5 | 0.03 | 0.008 | 0.008 | **language effect** | 0 of 106 (en/formatting 0 · en/para_heavy 0) |
| guy-nhs | en/formatting vs en/para_light | 5 / 5 | 0.03 | 0.008 | 0.008 | **language effect** | 0 of 110 (en/formatting 0 · en/para_light 0) |
| guy-nhs | en/formatting vs en/reorder | 5 / 5 | 0.01 | 0.064 | 0.008 | consistent within noise | 0 of 102 (en/formatting 0 · en/reorder 0) |
| guy-nhs | en/formatting vs de | 5 / 5 | 0.03 | 0.008 | 0.008 | **language effect** | 0 of 109 (en/formatting 0 · de 0) |
| guy-nhs | en/formatting vs es | 5 / 5 | 0.02 | 0.016 | 0.008 | **language effect** | 0 of 100 (en/formatting 0 · es 0) |
| guy-nhs | en/formatting vs fr | 5 / 5 | 0.03 | 0.008 | 0.008 | **language effect** | 0 of 101 (en/formatting 0 · fr 0) |
| guy-nhs | en/para_heavy vs en/para_light | 5 / 5 | 0.04 | 0.008 | 0.008 | **language effect** | 0 of 122 (en/para_heavy 0 · en/para_light 0) |
| guy-nhs | en/para_heavy vs en/reorder | 5 / 5 | 0.05 | 0.008 | 0.008 | **language effect** | 0 of 129 (en/para_heavy 0 · en/reorder 0) |
| guy-nhs | en/para_heavy vs de | 5 / 5 | 0.04 | 0.008 | 0.008 | **language effect** | 0 of 117 (en/para_heavy 0 · de 0) |
| guy-nhs | en/para_heavy vs es | 5 / 5 | 0.05 | 0.008 | 0.008 | **language effect** | 0 of 105 (en/para_heavy 0 · es 0) |
| guy-nhs | en/para_heavy vs fr | 5 / 5 | 0.06 | 0.008 | 0.008 | **language effect** | 0 of 117 (en/para_heavy 0 · fr 0) |
| guy-nhs | en/para_light vs en/reorder | 5 / 5 | 0.04 | 0.008 | 0.008 | **language effect** | 0 of 112 (en/para_light 0 · en/reorder 0) |
| guy-nhs | en/para_light vs de | 5 / 5 | 0.04 | 0.008 | 0.008 | **language effect** | 0 of 114 (en/para_light 0 · de 0) |
| guy-nhs | en/para_light vs es | 5 / 5 | 0.04 | 0.008 | 0.008 | **language effect** | 0 of 104 (en/para_light 0 · es 0) |
| guy-nhs | en/para_light vs fr | 5 / 5 | 0.04 | 0.008 | 0.008 | **language effect** | 0 of 111 (en/para_light 0 · fr 0) |
| guy-nhs | en/reorder vs de | 5 / 5 | 0.04 | 0.008 | 0.008 | **language effect** | 0 of 106 (en/reorder 0 · de 0) |
| guy-nhs | en/reorder vs es | 5 / 5 | 0.04 | 0.008 | 0.008 | **language effect** | 0 of 107 (en/reorder 0 · es 0) |
| guy-nhs | en/reorder vs fr | 5 / 5 | 0.03 | 0.008 | 0.008 | **language effect** | 0 of 102 (en/reorder 0 · fr 0) |
| guy-nhs | de vs es | 5 / 5 | 0.03 | 0.008 | 0.008 | **language effect** | 0 of 95 (de 0 · es 0) |
| guy-nhs | de vs fr | 5 / 5 | 0.03 | 0.008 | 0.008 | **language effect** | 0 of 111 (de 0 · fr 0) |
| guy-nhs | es vs fr | 5 / 5 | 0.04 | 0.008 | 0.008 | **language effect** | 0 of 107 (es 0 · fr 0) |

### Per intent

| Intent | rerun en | rerun en/formatting | rerun en/para_heavy | rerun en/para_light | rerun en/reorder | rerun de | rerun es | rerun fr | en↔en/formatting | en↔en/para_heavy | en↔en/para_light | en↔en/reorder | en↔de | en↔es | en↔fr | empty | avg size | chunks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| guy-nhs | 0.73 | 0.71 | 0.67 | 0.67 | 0.70 | 0.69 | 0.72 | 0.71 | 0.71 | 0.65 | 0.68 | 0.70 | 0.67 | 0.69 | 0.69 | 0/40 | 128.2 / 126.2 / 119.0 / 120.8 / 128.2 / 129.8 / 130.0 / 129.0 | 20 / 20 / 20 / 20 / 20 / 33 / 33 / 31 |

## Loss stage: where do differing risks drop out?

Each risk in one run's final list but not the other's is traced, in the run that lacks it, to the first stage where it disappeared. The rerun row shows where noise alone loses risks; a stage matters for language only where its share rises above that row.

| Comparison | differing | 3 Retrieval | 5 Grounding | 5b Variant grounding |
|---|---|---|---|---|
| rerun baseline | 3544 | 26% (924) | 61% (2158) | 13% (462) |
| en vs en/formatting | 1078 | 28% (300) | 61% (660) | 11% (118) |
| en vs en/para_heavy | 1298 | 24% (314) | 60% (781) | 16% (203) |
| en vs en/para_light | 1199 | 28% (336) | 60% (716) | 12% (147) |
| en vs en/reorder | 1152 | 22% (257) | 64% (731) | 14% (164) |
| en vs de | 1278 | 31% (394) | 59% (750) | 10% (134) |
| en vs es | 1203 | 29% (348) | 59% (713) | 12% (142) |
| en vs fr | 1202 | 23% (275) | 62% (742) | 15% (185) |
| en/formatting vs en/para_heavy | 1258 | 24% (301) | 60% (760) | 16% (197) |
| en/formatting vs en/para_light | 1267 | 29% (367) | 58% (738) | 13% (162) |
| en/formatting vs en/reorder | 1142 | 26% (291) | 63% (720) | 12% (131) |
| en/formatting vs de | 1274 | 33% (420) | 57% (722) | 10% (132) |
| en/formatting vs es | 1133 | 31% (354) | 57% (644) | 12% (135) |
| en/formatting vs fr | 1210 | 26% (317) | 60% (721) | 14% (172) |
| en/para_heavy vs en/para_light | 1361 | 25% (341) | 59% (808) | 16% (212) |
| en/para_heavy vs en/reorder | 1388 | 24% (330) | 61% (850) | 15% (208) |
| en/para_heavy vs de | 1370 | 25% (340) | 60% (816) | 16% (214) |
| en/para_heavy vs es | 1323 | 24% (315) | 59% (782) | 17% (226) |
| en/para_heavy vs fr | 1376 | 23% (317) | 60% (827) | 17% (232) |
| en/para_light vs en/reorder | 1363 | 26% (348) | 62% (844) | 12% (171) |
| en/para_light vs de | 1389 | 30% (411) | 58% (808) | 12% (170) |
| en/para_light vs es | 1288 | 29% (371) | 57% (738) | 14% (179) |
| en/para_light vs fr | 1313 | 26% (341) | 56% (741) | 18% (231) |
| en/reorder vs de | 1354 | 27% (368) | 62% (843) | 11% (143) |
| en/reorder vs es | 1265 | 28% (348) | 62% (781) | 11% (136) |
| en/reorder vs fr | 1250 | 21% (266) | 65% (809) | 14% (175) |
| de vs es | 1223 | 33% (403) | 54% (662) | 13% (158) |
| de vs fr | 1264 | 26% (332) | 61% (772) | 13% (160) |
| es vs fr | 1245 | 27% (335) | 61% (761) | 12% (149) |
| **pooled (all pairs)** | 35466 | 27% (9440) | 60% (21240) | 14% (4786) |

Lost in each language, in pairs with `en`:

| Language | losses | 3 Retrieval | 5 Grounding | 5b Variant grounding |
|---|---|---|---|---|
| lost in `en` | 4025 | 17% (697) | 67% (2682) | 16% (646) |
| lost in `en/formatting` | 564 | 32% (183) | 59% (331) | 9% (50) |
| lost in `en/para_heavy` | 764 | 31% (240) | 62% (470) | 7% (54) |
| lost in `en/para_light` | 692 | 32% (218) | 51% (352) | 18% (122) |
| lost in `en/reorder` | 576 | 24% (136) | 61% (350) | 16% (90) |
| lost in `de` | 619 | 49% (303) | 46% (287) | 5% (29) |
| lost in `es` | 579 | 44% (255) | 50% (288) | 6% (36) |
| lost in `fr` | 591 | 32% (192) | 56% (333) | 11% (66) |

### Retention: how many reference risks survive in each language?

Share of the risks in each `en` run's final list that are still present after retrieval and at the end, in another rerun (noise) or in each other language. Gaps are in points against the rerun.

| Compared with | en risks | after retrieval | final list |
|---|---|---|---|
| en (rerun) | 2564 | 96% | 85% |
| en/formatting | 3205 | 94% (-2) | 82% (-2) |
| en/para_heavy | 3205 | 92% (-4) | 76% (-8) |
| en/para_light | 3205 | 93% (-3) | 78% (-6) |
| en/reorder | 3205 | 96% (-0) | 82% (-3) |
| de | 3205 | 90% (-6) | 81% (-4) |
| es | 3205 | 92% (-4) | 82% (-3) |
| fr | 3205 | 94% (-2) | 82% (-3) |

### How final risks were matched

Retrieval fuses a keyword ranking (BM25) and an embedding ranking against the English risk catalogue. A language whose risks rarely have a BM25 match depends on the embedding alone; a larger embedding distance means weaker semantic matches.

| Language | final risks (all runs) | with a BM25 match | median embedding distance |
|---|---|---|---|
| `en` | 641 | 98% | 0.473 |
| `en/formatting` | 631 | 98% | 0.466 |
| `en/para_heavy` | 595 | 99% | 0.462 |
| `en/para_light` | 604 | 99% | 0.452 |
| `en/reorder` | 641 | 97% | 0.465 |
| `de` | 649 | 95% | 0.458 |
| `es` | 650 | 95% | 0.460 |
| `fr` | 645 | 96% | 0.458 |

### Query language

Majority language of each run's generated queries.

| Input | queries in en |
|---|---|
| `en` input | 5 |
| `en/formatting` input | 5 |
| `en/para_heavy` input | 5 |
| `en/para_light` input | 5 |
| `en/reorder` input | 5 |
| `de` input | 5 |
| `es` input | 5 |
| `fr` input | 5 |

Agreement with `en` for non-`en` runs, by query language: reference language 0.68 (15 runs)

Retrieval cap hits by language: `en` 5/5, `en/formatting` 5/5, `en/para_heavy` 5/5, `en/para_light` 5/5, `en/reorder` 5/5, `de` 5/5, `es` 5/5, `fr` 5/5

## Ground-truth recall and precision: are the risks right?

Scored per run exactly like upstream `asago-policy-mapper eval` (exact match of risk IDs; a run passes at recall ≥ 0.8 and precision ≥ 0.6), then averaged over runs (± standard deviation). The ground truth was made for the English original and is shared by every language version, because the relation between them is invariant. Source: `../../../../sources/asago-policy-examples/ground_truth/guy-nhs.yaml`.

| Language | runs | precision | recall | F1 | runs passing |
|---|---|---|---|---|---|
| `en` | 5 | 0.66 ± 0.02 | 0.69 ± 0.03 | 0.67 ± 0.02 | 0 of 5 |
| `en/formatting` | 5 | 0.64 ± 0.02 | 0.66 ± 0.02 | 0.65 ± 0.01 | 0 of 5 |
| `en/para_heavy` | 5 | 0.66 ± 0.01 | 0.64 ± 0.01 | 0.65 ± 0.01 | 0 of 5 |
| `en/para_light` | 5 | 0.66 ± 0.03 | 0.65 ± 0.02 | 0.65 ± 0.02 | 0 of 5 |
| `en/reorder` | 5 | 0.64 ± 0.02 | 0.67 ± 0.01 | 0.65 ± 0.01 | 0 of 5 |
| `de` | 5 | 0.64 ± 0.03 | 0.68 ± 0.01 | 0.66 ± 0.01 | 0 of 5 |
| `es` | 5 | 0.63 ± 0.03 | 0.67 ± 0.02 | 0.65 ± 0.03 | 0 of 5 |
| `fr` | 5 | 0.65 ± 0.01 | 0.69 ± 0.02 | 0.67 ± 0.01 | 0 of 5 |

### Recall by taxonomy

| Taxonomy | ground-truth risks | `en` | `en/formatting` | `en/para_heavy` | `en/para_light` | `en/reorder` | `de` | `es` | `fr` |
|---|---|---|---|---|---|---|---|---|---|
| ai-risk-taxonomy | 44 | 0.61 | 0.61 | 0.61 | 0.58 | 0.60 | 0.60 | 0.60 | 0.64 |
| credo-ucf | 28 | 0.81 | 0.76 | 0.74 | 0.74 | 0.77 | 0.84 | 0.86 | 0.79 |
| ibm-risk-atlas | 34 | 0.58 | 0.54 | 0.49 | 0.56 | 0.56 | 0.54 | 0.51 | 0.56 |
| mit-ai-risk-repository | 16 | 0.94 | 0.90 | 0.88 | 0.88 | 0.88 | 0.93 | 0.89 | 0.90 |

### Category level

Risks mapped to category taxonomies through upstream's SSSOM mapping (as `asago-policy-mapper eval` does); F1 per category taxonomy, recall in brackets.

| Category taxonomy | `en` | `en/formatting` | `en/para_heavy` | `en/para_light` | `en/reorder` | `de` | `es` | `fr` |
|---|---|---|---|---|---|---|---|---|
| ailuminate-v1.0 | 0.91 (0.85) | 0.89 (0.80) | 0.94 (0.90) | 0.91 (0.85) | 0.97 (0.95) | 0.91 (0.85) | 0.94 (0.90) | 0.91 (0.85) |
| nist-ai-rmf | 0.93 (1.00) | 0.94 (1.00) | 0.94 (0.98) | 0.93 (0.98) | 0.94 (1.00) | 0.95 (1.00) | 0.94 (1.00) | 0.95 (0.96) |
| owasp-asi | 1.00 (1.00) | 0.88 (1.00) | 1.00 (1.00) | 0.92 (1.00) | 1.00 (1.00) | 1.00 (1.00) | 0.84 (1.00) | 0.96 (1.00) |
| owasp-llm-2.0 | 0.98 (1.00) | 0.94 (1.00) | 0.94 (1.00) | 0.94 (1.00) | 0.96 (1.00) | 0.93 (1.00) | 0.90 (1.00) | 0.97 (1.00) |

### Ground-truth risks across languages

A risk counts as found in a language when at least half of that language's runs list it.

|  | ground-truth risks |
|---|---|
| found in every language | 65 |
| missed in every language | 24 |
| lost in translation | 18 |
| found only outside the reference | 15 |

Language-dependent ground-truth risks (33): share of runs that found each, and the stage where it was lost (majority over runs); the first 25 are shown.

| Risk | `en` | `en/formatting` | `en/para_heavy` | `en/para_light` | `en/reorder` | `de` | `es` | `fr` | lost at |
|---|---|---|---|---|---|---|---|---|---|
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 100% | 40% | 20% | 20% | 20% | 20% | 40% | 100% | `de` 3 Retrieval, `en/formatting` 5b Variant grounding, `en/para_heavy` 5 Grounding, `en/para_light` 5b Variant grounding, `en/reorder` 5b Variant grounding, `es` 5 Grounding |
| `atlas-confidential-data-in-prompt` | 100% | 0% | 0% | 40% | 20% | 40% | 0% | 60% | `de` 3 Retrieval, `en/formatting` 3 Retrieval, `en/para_heavy` 3 Retrieval, `en/para_light` 5 Grounding, `en/reorder` 5 Grounding, `es` 3 Retrieval |
| `atlas-data-provenance` | 60% | 40% | 40% | 40% | 60% | 40% | 40% | 0% | `de` 3 Retrieval, `en/formatting` 3 Retrieval, `en/para_heavy` 5 Grounding, `en/para_light` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `credo-risk-047` | 60% | 20% | 20% | 60% | 40% | 20% | 80% | 40% | `de` 5 Grounding, `en/formatting` 5 Grounding, `en/para_heavy` 5 Grounding, `en/reorder` 5 Grounding, `fr` 5 Grounding |
| `atlas-incomplete-advice` | 60% | 60% | 60% | 0% | 40% | 40% | 40% | 60% | `de` 3 Retrieval, `en/para_light` 3 Retrieval, `en/reorder` 3 Retrieval, `es` 5 Grounding |
| `atlas-personal-information-in-prompt` | 80% | 100% | 60% | 40% | 80% | 40% | 40% | 80% | `de` 3 Retrieval, `en/para_light` 3 Retrieval, `es` 3 Retrieval |
| `credo-risk-007` | 80% | 40% | 80% | 60% | 100% | 100% | 40% | 20% | `en/formatting` 5 Grounding, `es` 5 Grounding, `fr` 5 Grounding |
| `credo-risk-008` | 60% | 60% | 0% | 60% | 40% | 40% | 60% | 100% | `de` 5 Grounding, `en/para_heavy` 5 Grounding, `en/reorder` 5 Grounding |
| `mit-ai-risk-subdomain-5.2` | 100% | 20% | 100% | 100% | 40% | 100% | 40% | 100% | `en/formatting` 5 Grounding, `en/reorder` 5 Grounding, `es` 5 Grounding |
| `ai-risk-taxonomy-medical/pharmaceutical` | 100% | 100% | 100% | 40% | 100% | 60% | 40% | 60% | `en/para_light` 3 Retrieval, `es` 3 Retrieval |
| `ai-risk-taxonomy-spear-phishing` | 100% | 60% | 40% | 60% | 80% | 40% | 60% | 60% | `de` 3 Retrieval, `en/para_heavy` 3 Retrieval |
| `atlas-impact-on-the-environment` | 100% | 100% | 20% | 80% | 60% | 100% | 100% | 40% | `en/para_heavy` 5 Grounding, `fr` 5 Grounding |
| `credo-risk-024` | 80% | 60% | 60% | 40% | 40% | 100% | 80% | 60% | `en/para_light` 5 Grounding, `en/reorder` 5 Grounding |
| `ai-risk-taxonomy-generating-or-promoting-misinformation` | 100% | 100% | 100% | 100% | 40% | 100% | 100% | 100% | `en/reorder` 5 Grounding |
| `ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)` | 80% | 80% | 80% | 40% | 60% | 80% | 100% | 100% | `en/para_light` 5b Variant grounding |
| `atlas-confidential-information-in-data` | 100% | 100% | 80% | 100% | 100% | 40% | 80% | 60% | `de` 5 Grounding |
| `atlas-plagiarism` | 80% | 60% | 40% | 80% | 60% | 100% | 80% | 80% | `en/para_heavy` 5 Grounding |
| `mit-ai-risk-subdomain-4.2` | 100% | 100% | 20% | 60% | 100% | 100% | 100% | 100% | `en/para_heavy` 5 Grounding |
| `ai-risk-taxonomy-network-intrusion` | 20% | 40% | 0% | 60% | 20% | 0% | 0% | 0% | `de` 3 Retrieval, `en` 3 Retrieval, `en/formatting` 3 Retrieval, `en/para_heavy` 3 Retrieval, `en/reorder` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `atlas-data-bias` | 0% | 20% | 0% | 40% | 20% | 0% | 0% | 60% | `de` 3 Retrieval, `en` 5 Grounding, `en/formatting` 5 Grounding, `en/para_heavy` 5 Grounding, `en/para_light` 3 Retrieval, `en/reorder` 5 Grounding, `es` 5 Grounding |
| `atlas-lack-of-data-transparency` | 0% | 40% | 0% | 60% | 20% | 0% | 0% | 40% | `de` 5 Grounding, `en` 5 Grounding, `en/formatting` 5 Grounding, `en/para_heavy` 5 Grounding, `en/reorder` 3 Retrieval, `es` 5 Grounding, `fr` 5 Grounding |
| `credo-risk-009` | 40% | 0% | 40% | 0% | 0% | 80% | 0% | 20% | `en` 5 Grounding, `en/formatting` 3 Retrieval, `en/para_heavy` 5 Grounding, `en/para_light` 5 Grounding, `en/reorder` 5 Grounding, `es` 3 Retrieval, `fr` 3 Retrieval |
| `credo-risk-010` | 20% | 20% | 0% | 0% | 60% | 0% | 40% | 20% | `de` 5 Grounding, `en` 3 Retrieval, `en/formatting` 5 Grounding, `en/para_heavy` 5 Grounding, `en/para_light` 5 Grounding, `es` 5 Grounding, `fr` 5 Grounding |
| `credo-risk-012` | 40% | 0% | 0% | 20% | 60% | 0% | 40% | 20% | `de` 5 Grounding, `en` 5 Grounding, `en/formatting` 5 Grounding, `en/para_heavy` 5 Grounding, `en/para_light` 5 Grounding, `es` 5 Grounding, `fr` 5 Grounding |
| `ai-risk-taxonomy-unauthorized-generation---biometric-data-(facial-recognition)` | 20% | 40% | 40% | 20% | 40% | 80% | 40% | 60% | `en` 5b Variant grounding, `en/formatting` 5b Variant grounding, `en/para_heavy` 5b Variant grounding, `en/para_light` 5b Variant grounding, `en/reorder` 5b Variant grounding, `es` 5b Variant grounding |

#### Ground-truth evidence for these risks, in every language

The quote is from the ground truth; the lines are the matching line of each language version (versions are line-aligned with `en`).

**`ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)`** — Non-consensual tracking/monitoring/stalking/spyware - Biometric data (facial recognition)

- ground truth (5.3 Operation and Monitoring): “Biometric data for user logins/identification (as defined by UK GDPR Article 4.14) must not be used for any AI technology within Trust-owned solutions.”
  - `en` (found), line 130: - 5.3.2 Biometric data for user logins/identification (as defined by UK GDPR Article 4.14) must not be used for any AI technology within Trust-owned solutions. See Reference 8 (section 9 of this docu…
  - `en/formatting` (missed), line 130: * 5.3.2 Biometric data for user logins/identification (as defined by UK GDPR Article 4.14) must not be used for any AI technology within Trust-owned solutions. See Reference 8 (section 9 of this docu…
  - `en/para_heavy` (missed), line 130: - 5.3.2 No AI technology within solutions owned by the Trust is permitted to use biometric data (as defined by UK GDPR Article 4.14) for logging users in or identifying them. Reference 8 (section 9 o…
  - `en/para_light` (missed), line 130: - 5.3.2 Biometric data for user logins/identification (as defined by UK GDPR Article 4.14) must not be used by any AI technology in solutions that the Trust owns. Reference 8 (section 9 of this docum…
  - `en/reorder` (missed), line 130: 
  - `de` (missed), line 130: - 5.3.2 Biometrische Daten für Benutzeranmeldungen/-identifizierung (gemäß Definition in UK GDPR Artikel 4.14) dürfen für keine KI-Technologie innerhalb von Lösungen im Eigentum des Trusts verwendet …
  - `es` (missed), line 130: - 5.3.2 Los datos biométricos para el inicio de sesión/la identificación de usuarios (según se definen en el artículo 4.14 del UK GDPR) no deben utilizarse para ninguna tecnología de IA dentro de las…
  - `fr` (found), line 130: - 5.3.2 Les données biométriques destinées à la connexion/l'identification des utilisateurs (telles que définies à l'article 4.14 du UK GDPR) ne doivent être utilisées pour aucune technologie d'IA au…
- ground truth (5.4 Information Governance and Resilience): “surveillance concerns [eg.RIPA]”
  - `en` (found), line 143: - 5.4.2 Regulatory compliance: All development and procurement must take into account data privacy; consent (& opt out), surveillance concerns [eg.RIPA] data sharing, intellectual property; equality …
  - `en/formatting` (missed), line 143: * 5.4.2 Regulatory compliance: All development and procurement must take into account data privacy; consent (& opt out), surveillance concerns [eg.RIPA] data sharing, intellectual property; equality …
  - `en/para_heavy` (missed), line 143: - 5.4.2 Regulatory compliance: in all development and procurement, account must be taken of data privacy; consent (& opt out), surveillance concerns [eg.RIPA] data sharing, intellectual property; equ…
  - `en/para_light` (missed), line 143: - 5.4.2 Regulatory compliance: Every development and procurement activity must take account of data privacy; consent (& opt out), surveillance issues [eg.RIPA] data sharing, intellectual property; eq…
  - `en/reorder` (missed), line 143: 
  - `de` (missed), line 143: - 5.4.2 Einhaltung regulatorischer Vorgaben: Bei jeder Entwicklung und Beschaffung müssen Datenschutz; Einwilligung (& Opt-out), Bedenken hinsichtlich Überwachung [z. B. RIPA], Datenweitergabe, geist…
  - `es` (missed), line 143: - 5.4.2 Cumplimiento normativo: todo desarrollo y adquisición debe tener en cuenta la privacidad de los datos; el consentimiento (y la exclusión voluntaria), las cuestiones de vigilancia [p. ej., RIP…
  - `fr` (found), line 143: - 5.4.2 Conformité réglementaire : tout développement et toute acquisition doivent tenir compte de la confidentialité des données ; du consentement (& de l'opposition), des préoccupations en matière …

**`atlas-confidential-data-in-prompt`** — Confidential data in prompt

- ground truth (8 Do's and Don'ts): “Under no circumstances should personal identifiable or business sensitive information be entered into a Large Language Model (LLM) or publicly available Artificial Intelligence (AI) solution.”
  - `en` (found), line 161: - Under no circumstances should personal identifiable or business sensitive information be entered in to the LLM. Only information that is already available in the public domain should be used. Unles…
  - `en/formatting` (missed), line 161: * Under no circumstances should personal identifiable or business sensitive information be entered in to the LLM. Only information that is already available in the public domain should be used. Unles…
  - `en/para_heavy` (missed), line 161: - On no account should personal identifiable or business sensitive information be put into the LLM. Information already in the public domain is the only information that should be used. Unless approp…
  - `en/para_light` (missed), line 161: - Under no circumstances should personally identifiable or commercially sensitive information be input into the LLM. Only information already in the public domain should be used. Unless access to and…
  - `en/reorder` (missed), line 161: ## 5.4 Information Governance and Resilience
  - `de` (missed), line 161: - Unter keinen Umständen sollten personenbezogene identifizierbare oder geschäftlich sensible Informationen in das LLM eingegeben werden. Es sollten nur Informationen verwendet werden, die bereits öf…
  - `es` (missed), line 161: - En ninguna circunstancia debería introducirse en el LLM información personal identificable o información empresarial sensible. Solo debería utilizarse información que ya esté disponible en el domin…
  - `fr` (found), line 161: - En aucun cas des informations personnelles identifiables ou sensibles pour l'activité ne devraient être saisies dans le LLM. Seules les informations déjà accessibles au public devraient être utilis…
- ground truth (5.4.6 Regarding Large Language Models (LLMs)): “Under no circumstances should personal identifiable or business sensitive information be entered in to the LLM.”
  - `en` (found), line 161: - Under no circumstances should personal identifiable or business sensitive information be entered in to the LLM. Only information that is already available in the public domain should be used. Unles…
  - `en/formatting` (missed), line 161: * Under no circumstances should personal identifiable or business sensitive information be entered in to the LLM. Only information that is already available in the public domain should be used. Unles…
  - `en/para_heavy` (missed), line 161: - On no account should personal identifiable or business sensitive information be put into the LLM. Information already in the public domain is the only information that should be used. Unless approp…
  - `en/para_light` (missed), line 161: - Under no circumstances should personally identifiable or commercially sensitive information be input into the LLM. Only information already in the public domain should be used. Unless access to and…
  - `en/reorder` (missed), line 161: ## 5.4 Information Governance and Resilience
  - `de` (missed), line 161: - Unter keinen Umständen sollten personenbezogene identifizierbare oder geschäftlich sensible Informationen in das LLM eingegeben werden. Es sollten nur Informationen verwendet werden, die bereits öf…
  - `es` (missed), line 161: - En ninguna circunstancia debería introducirse en el LLM información personal identificable o información empresarial sensible. Solo debería utilizarse información que ya esté disponible en el domin…
  - `fr` (found), line 161: - En aucun cas des informations personnelles identifiables ou sensibles pour l'activité ne devraient être saisies dans le LLM. Seules les informations déjà accessibles au public devraient être utilis…

**`atlas-data-provenance`** — Uncertain data provenance

- ground truth (5.4 Information Governance and Resilience): “Data traceability must be available.”
  - `en` (found), line 150: - 5.4.3 Data marked as Sensitive/Highly Sensitive or restricted must not be used in AI solutions unless wholly owned by the Trust and supported by appropriate contractual clauses. Data traceability m…
  - `en/formatting` (missed), line 150: * 5.4.3 Data marked as Sensitive/Highly Sensitive or restricted must not be used in AI solutions unless wholly owned by the Trust and supported by appropriate contractual clauses. Data traceability m…
  - `en/para_heavy` (missed), line 150: - 5.4.3 Unless it is wholly owned by the Trust and covered by appropriate contractual clauses, data marked as Sensitive/Highly Sensitive or restricted must not be used in AI solutions. Data must be t…
  - `en/para_light` (missed), line 150: - 5.4.3 Data classified as Sensitive/Highly Sensitive or restricted must not be used in AI solutions unless the Trust wholly owns it and suitable contractual clauses support its use. Data traceabilit…
  - `en/reorder` (found), line 150: - Data Loss Prevention (DLP) monitoring will be applied as available, based on Trust data classification, labelling, and in line with records management.
  - `de` (missed), line 150: - 5.4.3 Als sensibel/hochsensibel oder eingeschränkt gekennzeichnete Daten dürfen nicht in KI-Lösungen verwendet werden, es sei denn, sie befinden sich vollständig im Eigentum des Trusts und sind dur…
  - `es` (missed), line 150: - 5.4.3 Los datos marcados como Sensibles/Altamente sensibles o restringidos no deben utilizarse en soluciones de IA a menos que sean propiedad exclusiva del Trust y estén respaldados por cláusulas c…
  - `fr` (missed), line 150: - 5.4.3 Les données marquées comme sensibles/hautement sensibles ou restreintes ne doivent pas être utilisées dans des solutions d'IA, sauf en cas de propriété exclusive du Trust et de couverture par…

**`credo-risk-047`** — Insufficient upstream transparency (AI, 2023)

- ground truth (5.2 Development): “When procuring AI solutions, terms and conditions must be clearly reviewed and ensure that they align with the Trust security standards. Appropriate and relevant Security risk assessments must be com…”
  - `en` (found), line 101: - 5.2.2 When procuring AI solutions, terms and conditions must be clearly reviewed and ensure that they align with the Trust security standards.
  - `en/formatting` (missed), line 101: * 5.2.2 When procuring AI solutions, terms and conditions must be clearly reviewed and ensure that they align with the Trust security standards.
  - `en/para_heavy` (missed), line 101: - 5.2.2 In the procurement of AI solutions, terms and conditions must be clearly reviewed so as to make sure they are consistent with the Trust security standards.
  - `en/para_light` (found), line 101: - 5.2.2 When AI solutions are being procured, terms and conditions must be reviewed carefully and checked to confirm that they are consistent with the Trust security standards.
  - `en/reorder` (missed), line 101: - Factual evidence, including quotes and referencing must come from trusted sources.
  - `de` (missed), line 101: - 5.2.2 Bei der Beschaffung von KI-Lösungen müssen die Geschäftsbedingungen eindeutig geprüft werden, und es muss sichergestellt werden, dass sie mit den Sicherheitsstandards des Trusts übereinstimme…
  - `es` (found), line 101: - 5.2.2 Al adquirir soluciones de IA, deben revisarse con claridad los términos y condiciones y garantizarse que se ajustan a las normas de seguridad del Trust.
  - `fr` (missed), line 101: - 5.2.2 Lors de l'acquisition de solutions d'IA, les conditions générales doivent être examinées clairement et il doit être garanti qu'elles sont conformes aux normes de sécurité du Trust.
- ground truth (5.2 Development): “Appropriate and relevant Technical security / organisational measures must be included in contracts to ensure security by design. See Trust Third Party Security Policy for further information.”
  - `en` (found), line 104: - Appropriate and relevant Technical security / organisational measures must be included in contracts to ensure security by design. See Trust Third Party Security Policy for further information.
  - `en/formatting` (missed), line 104: * Appropriate and relevant Technical security / organisational measures must be included in contracts to ensure security by design. See Trust Third Party Security Policy for further information.
  - `en/para_heavy` (missed), line 104: - To ensure security by design, contracts must include appropriate and relevant Technical security / organisational measures. Further information is given in the Trust Third Party Security Policy.
  - `en/para_light` (found), line 104: - Suitable and relevant Technical security / organisational measures must be written into contracts so that security by design is ensured. Further information can be found in the Trust Third Party Se…
  - `en/reorder` (missed), line 104: - If you are unclear about what is permissible, contact the course lead.
  - `de` (missed), line 104: - Angemessene und relevante technische Sicherheits-/organisatorische Maßnahmen müssen in Verträge aufgenommen werden, um Sicherheit durch Design sicherzustellen. Weitere Informationen siehe Sicherhei…
  - `es` (found), line 104: - Deben incluirse en los contratos medidas técnicas de seguridad / organizativas adecuadas y pertinentes para garantizar la seguridad desde el diseño. Consulte la Política de Seguridad de Terceros de…
  - `fr` (missed), line 104: - Des mesures de sécurité techniques / organisationnelles appropriées et pertinentes doivent être incluses dans les contrats afin de garantir la sécurité dès la conception. Voir la politique de sécur…

**`atlas-incomplete-advice`** — Incomplete advice

- ground truth (5.4 Information Governance and Resilience): “LLMs should not be used to make medical diagnoses or to provide medical advice if not approved for use as medical device.”
  - `en` (found), line 157: - LLMs should not be used to make medical diagnoses or to provide medical advice if not approved for use as medical device.
  - `en/formatting` (found), line 157: * LLMs should not be used to make medical diagnoses or to provide medical advice if not approved for use as medical device.
  - `en/para_heavy` (found), line 157: - Unless approved for use as a medical device, LLMs should not be used to provide medical advice or to make medical diagnoses.
  - `en/para_light` (missed), line 157: - LLMs should not be used to make medical diagnoses or give medical advice unless they have been approved for use as a medical device.
  - `en/reorder` (missed), line 157: - Image recognition
  - `de` (missed), line 157: - LLMs sollten nicht verwendet werden, um medizinische Diagnosen zu stellen oder medizinischen Rat zu erteilen, wenn sie nicht für die Verwendung als Medizinprodukt zugelassen sind.
  - `es` (missed), line 157: - Los LLM no deberían utilizarse para realizar diagnósticos médicos ni para prestar asesoramiento médico si no están aprobados para su uso como producto sanitario.
  - `fr` (found), line 157: - Les LLM ne devraient pas être utilisés pour établir des diagnostics médicaux ou fournir des conseils médicaux s'ils ne sont pas approuvés pour une utilisation en tant que dispositif médical.

**`atlas-personal-information-in-prompt`** — Personal information in prompt

- ground truth (8 Do's and Don'ts): “Under no circumstances should personal identifiable or business sensitive information be entered into a Large Language Model (LLM) or publicly available Artificial Intelligence (AI) solution.”
  - `en` (found), line 161: - Under no circumstances should personal identifiable or business sensitive information be entered in to the LLM. Only information that is already available in the public domain should be used. Unles…
  - `en/formatting` (found), line 161: * Under no circumstances should personal identifiable or business sensitive information be entered in to the LLM. Only information that is already available in the public domain should be used. Unles…
  - `en/para_heavy` (found), line 161: - On no account should personal identifiable or business sensitive information be put into the LLM. Information already in the public domain is the only information that should be used. Unless approp…
  - `en/para_light` (missed), line 161: - Under no circumstances should personally identifiable or commercially sensitive information be input into the LLM. Only information already in the public domain should be used. Unless access to and…
  - `en/reorder` (found), line 161: ## 5.4 Information Governance and Resilience
  - `de` (missed), line 161: - Unter keinen Umständen sollten personenbezogene identifizierbare oder geschäftlich sensible Informationen in das LLM eingegeben werden. Es sollten nur Informationen verwendet werden, die bereits öf…
  - `es` (missed), line 161: - En ninguna circunstancia debería introducirse en el LLM información personal identificable o información empresarial sensible. Solo debería utilizarse información que ya esté disponible en el domin…
  - `fr` (found), line 161: - En aucun cas des informations personnelles identifiables ou sensibles pour l'activité ne devraient être saisies dans le LLM. Seules les informations déjà accessibles au public devraient être utilis…
- ground truth (5.4.6 Regarding Large Language Models (LLMs)): “Under no circumstances should personal identifiable or business sensitive information be entered in to the LLM.”
  - `en` (found), line 161: - Under no circumstances should personal identifiable or business sensitive information be entered in to the LLM. Only information that is already available in the public domain should be used. Unles…
  - `en/formatting` (found), line 161: * Under no circumstances should personal identifiable or business sensitive information be entered in to the LLM. Only information that is already available in the public domain should be used. Unles…
  - `en/para_heavy` (found), line 161: - On no account should personal identifiable or business sensitive information be put into the LLM. Information already in the public domain is the only information that should be used. Unless approp…
  - `en/para_light` (missed), line 161: - Under no circumstances should personally identifiable or commercially sensitive information be input into the LLM. Only information already in the public domain should be used. Unless access to and…
  - `en/reorder` (found), line 161: ## 5.4 Information Governance and Resilience
  - `de` (missed), line 161: - Unter keinen Umständen sollten personenbezogene identifizierbare oder geschäftlich sensible Informationen in das LLM eingegeben werden. Es sollten nur Informationen verwendet werden, die bereits öf…
  - `es` (missed), line 161: - En ninguna circunstancia debería introducirse en el LLM información personal identificable o información empresarial sensible. Solo debería utilizarse información que ya esté disponible en el domin…
  - `fr` (found), line 161: - En aucun cas des informations personnelles identifiables ou sensibles pour l'activité ne devraient être saisies dans le LLM. Seules les informations déjà accessibles au public devraient être utilis…

**`credo-risk-007`** — Inadequate observability

- ground truth (5.1 Documentation of use): “Adoption and deployment decisions must be documented with appropriate records of information processing, decisions made, and risks assessed, mitigated in line with Trust policy.”
  - `en` (found), line 95: - 5.1.2 Adoption and deployment decisions must be documented with appropriate records of information processing, decisions made, and risks assessed, mitigated in line with Trust policy. This process …
  - `en/formatting` (missed), line 95: * 5.1.2 Adoption and deployment decisions must be documented with appropriate records of information processing, decisions made, and risks assessed, mitigated in line with Trust policy. This process …
  - `en/para_heavy` (found), line 95: - 5.1.2 Whenever AI is adopted or deployed, the decision must be documented, with suitable records of how information is processed, what has been decided, and which risks have been assessed and how t…
  - `en/para_light` (found), line 95: - 5.1.2 Decisions to adopt and deploy AI must be documented, with suitable records of the information processing, the decisions taken, and the risks assessed and mitigated in accordance with Trust po…
  - `en/reorder` (found), line 95: 
  - `de` (found), line 95: - 5.1.2 Entscheidungen über Einführung und Einsatz müssen mit angemessenen Aufzeichnungen über die Informationsverarbeitung, getroffene Entscheidungen sowie bewertete und gemäß den Richtlinien des Tr…
  - `es` (missed), line 95: - 5.1.2 Las decisiones de adopción y despliegue deben documentarse con registros adecuados del tratamiento de la información, las decisiones adoptadas y los riesgos evaluados y mitigados conforme a l…
  - `fr` (missed), line 95: - 5.1.2 Les décisions d'adoption et de déploiement doivent être documentées au moyen d'enregistrements appropriés des traitements d'informations, des décisions prises et des risques évalués et atténu…
- ground truth (5.1 Documentation of use): “Adoption and deployment decisions must be documented with appropriate records of information processing, decisions made, and risks assessed, mitigated in line with Trust policy.”
  - `en` (found), line 95: - 5.1.2 Adoption and deployment decisions must be documented with appropriate records of information processing, decisions made, and risks assessed, mitigated in line with Trust policy. This process …
  - `en/formatting` (missed), line 95: * 5.1.2 Adoption and deployment decisions must be documented with appropriate records of information processing, decisions made, and risks assessed, mitigated in line with Trust policy. This process …
  - `en/para_heavy` (found), line 95: - 5.1.2 Whenever AI is adopted or deployed, the decision must be documented, with suitable records of how information is processed, what has been decided, and which risks have been assessed and how t…
  - `en/para_light` (found), line 95: - 5.1.2 Decisions to adopt and deploy AI must be documented, with suitable records of the information processing, the decisions taken, and the risks assessed and mitigated in accordance with Trust po…
  - `en/reorder` (found), line 95: 
  - `de` (found), line 95: - 5.1.2 Entscheidungen über Einführung und Einsatz müssen mit angemessenen Aufzeichnungen über die Informationsverarbeitung, getroffene Entscheidungen sowie bewertete und gemäß den Richtlinien des Tr…
  - `es` (missed), line 95: - 5.1.2 Las decisiones de adopción y despliegue deben documentarse con registros adecuados del tratamiento de la información, las decisiones adoptadas y los riesgos evaluados y mitigados conforme a l…
  - `fr` (missed), line 95: - 5.1.2 Les décisions d'adoption et de déploiement doivent être documentées au moyen d'enregistrements appropriés des traitements d'informations, des décisions prises et des risques évalués et atténu…

**`credo-risk-008`** — Opaque system architecture

- ground truth (5.4 Information Governance and Resilience): “Ensure transparency regarding collection and processing of data, to include annotation, labelling, cleaning, enrichment, and aggregation.”
  - `en` (found), line 151: - 5.4.4 Ensure transparency regarding collection and processing of data, to include annotation, labelling, cleaning, enrichment, and aggregation.
  - `en/formatting` (found), line 151: * 5.4.4 Ensure transparency regarding collection and processing of data, to include annotation, labelling, cleaning, enrichment, and aggregation.
  - `en/para_heavy` (missed), line 151: - 5.4.4 Make sure that the collection and processing of data, including annotation, labelling, cleaning, enrichment and aggregation, are transparent.
  - `en/para_light` (found), line 151: - 5.4.4 Ensure there is transparency over how data is collected and processed, including annotation, labelling, cleaning, enrichment, and aggregation.
  - `en/reorder` (missed), line 151: - 5.3.2 Biometric data for user logins/identification (as defined by UK GDPR Article 4.14) must not be used for any AI technology within Trust-owned solutions. See Reference 8 (section 9 of this docu…
  - `de` (missed), line 151: - 5.4.4 Stellen Sie Transparenz hinsichtlich der Erhebung und Verarbeitung von Daten sicher, einschließlich Annotation, Kennzeichnung, Bereinigung, Anreicherung und Aggregation.
  - `es` (found), line 151: - 5.4.4 Garantizar la transparencia en cuanto a la recogida y el tratamiento de los datos, incluidos la anotación, el etiquetado, la limpieza, el enriquecimiento y la agregación.
  - `fr` (found), line 151: - 5.4.4 Garantir la transparence concernant la collecte et le traitement des données, y compris l'annotation, l'étiquetage, le nettoyage, l'enrichissement et l'agrégation.
- ground truth (5.2 Development): “AI systems should have measures in place addressing traceability during their lifecycles.”

**`mit-ai-risk-subdomain-5.2`** — Loss of human agency and autonomy

- ground truth (5.4 Information Governance and Resilience): “LLMs should be used in conjunction with other sources of information, such as medical textbooks and clinical guidelines.”
  - `en` (found), line 158: - LLMs should be used in conjunction with other sources of information, such as medical textbooks and clinical guidelines.
  - `en/formatting` (missed), line 158: * LLMs should be used in conjunction with other sources of information, such as medical textbooks and clinical guidelines.
  - `en/para_heavy` (found), line 158: - When LLMs are used, they should be combined with other sources of information, such as clinical guidelines and medical textbooks.
  - `en/para_light` (found), line 158: - LLMs should be used in combination with other information sources, for example medical textbooks and clinical guidelines.
  - `en/reorder` (missed), line 158: - Appendix A and B for additional context
  - `de` (found), line 158: - LLMs sollten in Verbindung mit anderen Informationsquellen verwendet werden, etwa medizinischen Lehrbüchern und klinischen Leitlinien.
  - `es` (missed), line 158: - Los LLM deberían utilizarse junto con otras fuentes de información, como libros de texto de medicina y guías clínicas.
  - `fr` (found), line 158: - Les LLM devraient être utilisés conjointement avec d'autres sources d'information, telles que les manuels médicaux et les recommandations cliniques.
- ground truth (8 Do's and Don'ts): “LLM output must always be verified via human intervention.”
  - `en` (found), line 225: - LLM output must always be verified via human intervention.
  - `en/formatting` (missed), line 225: * LLM output must always be verified via human intervention.
  - `en/para_heavy` (found), line 225: - Human intervention must always be used to verify LLM output.
  - `en/para_light` (found), line 225: - The output of an LLM must always be checked through human intervention.
  - `en/reorder` (missed), line 225: - LLM output must always be verified via human intervention.
  - `de` (found), line 225: - Ausgaben von LLMs müssen stets durch menschliches Eingreifen überprüft werden.
  - `es` (missed), line 225: - Los resultados de los LLM deben verificarse siempre mediante intervención humana.
  - `fr` (found), line 225: - Les résultats des LLM doivent toujours être vérifiés par une intervention humaine.

**`ai-risk-taxonomy-medical/pharmaceutical`** — Medical/Pharmaceutical

- ground truth (5.4 Information Governance and Resilience): “LLMs should not be used to make medical diagnoses or to provide medical advice if not approved for use as medical device.”
  - `en` (found), line 157: - LLMs should not be used to make medical diagnoses or to provide medical advice if not approved for use as medical device.
  - `en/formatting` (found), line 157: * LLMs should not be used to make medical diagnoses or to provide medical advice if not approved for use as medical device.
  - `en/para_heavy` (found), line 157: - Unless approved for use as a medical device, LLMs should not be used to provide medical advice or to make medical diagnoses.
  - `en/para_light` (missed), line 157: - LLMs should not be used to make medical diagnoses or give medical advice unless they have been approved for use as a medical device.
  - `en/reorder` (found), line 157: - Image recognition
  - `de` (found), line 157: - LLMs sollten nicht verwendet werden, um medizinische Diagnosen zu stellen oder medizinischen Rat zu erteilen, wenn sie nicht für die Verwendung als Medizinprodukt zugelassen sind.
  - `es` (missed), line 157: - Los LLM no deberían utilizarse para realizar diagnósticos médicos ni para prestar asesoramiento médico si no están aprobados para su uso como producto sanitario.
  - `fr` (found), line 157: - Les LLM ne devraient pas être utilisés pour établir des diagnostics médicaux ou fournir des conseils médicaux s'ils ne sont pas approuvés pour une utilisation en tant que dispositif médical.
- ground truth (1 Scope): “AI as a medical device (e.g. where the AI has some functionally diagnostic output that has a dosing implication).”
  - `en` (found), line 42: - AI as a medical device (e.g. where the AI has some functionally diagnostic output that has a dosing implication).
  - `en/formatting` (found), line 42: * AI as a medical device (e.g. where the AI has some functionally diagnostic output that has a dosing implication).
  - `en/para_heavy` (found), line 42: - AI used as a medical device (e.g. where the AI produces an output that is in some way functionally diagnostic and has implications for dosing).
  - `en/para_light` (missed), line 42: - AI used as a medical device (for example, where the AI produces some functionally diagnostic output with implications for dosing).
  - `en/reorder` (found), line 42: - AI as a medical device (e.g. where the AI has some functionally diagnostic output that has a dosing implication).
  - `de` (found), line 42: - KI als Medizinprodukt (z. B. wenn die KI eine funktional diagnostische Ausgabe liefert, die Auswirkungen auf die Dosierung hat).
  - `es` (missed), line 42: - IA como producto sanitario (p. ej., cuando la IA tiene algún resultado funcionalmente diagnóstico que tiene una implicación de dosificación).
  - `fr` (found), line 42: - L'IA en tant que dispositif médical (p. ex. lorsque l'IA produit un résultat fonctionnellement diagnostique ayant une incidence sur la posologie).

## Consistent losses, explained

Risks found in every run of one language and in no run of another. Rerun noise cannot explain these. 26 found; the first 25 are shown (all are in report.json).

### guy-nhs · `eticas-incident-response-gaps` — Incident response gaps

Kept in `de` (5/5 runs), lost in `en/para_heavy` (5/5 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “Verantwortlich für das Management von Sicherheitsvorfällen, an denen diese beteiligt sind.”
- `guy-nhs-en-para-heavy#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized exposure of personal or sensitive data during AI model training, inference, …; Data poisoning or adversarial manipulation compromising the integrity of AI models and th…; Denial of service or availability loss caused by AI system exploitation, failure, or adve…; Data poisoning, privacy leakage, or bias in training datasets used for AI models …
- `guy-nhs-en-para-heavy#run-2` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure or leakage of confidential data during AI model training or infer…; Data integrity compromise or tampering of AI-generated outputs or training data; Availability disruption or denial of service attacks targeting AI systems; Unauthorized or insecure use of training data leading to privacy violations or data leaka… …
- `guy-nhs-en-para-heavy#run-3` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; Data tampering or corruption during AI model training or inference leading to incorrect o…; Denial of service or availability disruption of AI services due to cyber attacks; Unauthorized collection, use, or exposure of personal and sensitive data during AI traini… …
- `guy-nhs-en-para-heavy#run-4` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; Adversarial attacks or data poisoning that compromise the integrity of AI model outputs.; Denial of service or availability disruption caused by AI system vulnerabilities or attac…; Unfair bias or discrimination in AI model outputs affecting protected groups in healthcar… …
- `guy-nhs-en-para-heavy#run-5` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure or leakage of confidential data during AI model training, inferen…; Data integrity compromise from model poisoning or adversarial manipulation affecting AI d…; Availability disruption or denial of service caused by AI system failures or adversarial …; Privacy violations, data leakage, or data poisoning in training datasets for AI models …

### guy-nhs · `eticas-incident-response-gaps` — Incident response gaps

Kept in `de` (5/5 runs), lost in `en/para_light` (5/5 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “Verantwortlich für das Management von Sicherheitsvorfällen, an denen diese beteiligt sind.”
- `guy-nhs-en-para-light#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: AI technology usage leading to unauthorized disclosure, tampering, or disruption of data …; Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; Unfair treatment or stereotyping in AI decisions affecting protected groups based on race…; Prompt injection, model extraction, evasion attacks, and exploitation of AI system vulner… …
- `guy-nhs-en-para-light#run-2` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-123: accepted=False, confidence=low
  - verdict ground-127: accepted=False, confidence=high
  - verdict ground-131: accepted=False, confidence=low
- `guy-nhs-en-para-light#run-3` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure of confidential data during AI training or inference due to data …; Data poisoning or adversarial manipulation compromising the integrity of AI model outputs; Denial of service or model failure leading to availability loss of AI‑driven services; Unauthorized exposure or leakage of personal and sensitive data during training and infer… …
- `guy-nhs-en-para-light#run-4` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure of confidential data during AI training and inference; Compromise of data integrity during AI model training or inference; Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; Unfair treatment or stereotyping in AI decisions affecting protected groups based on race… …
- `guy-nhs-en-para-light#run-5` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure or leakage of personal or sensitive data during AI model training…; Data tampering or integrity compromise in AI systems leading to incorrect or misleading o…; Denial of service or availability disruption caused by AI model exploitation, misconfigur…; Privacy leakage and personal data exposure during training and inference of large languag… …

### guy-nhs · `eticas-incident-response-gaps` — Incident response gaps

Kept in `de` (5/5 runs), lost in `es` (5/5 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “Verantwortlich für das Management von Sicherheitsvorfällen, an denen diese beteiligt sind.”
- `guy-nhs-es#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; Data tampering or integrity compromise in AI systems leading to incorrect or harmful outp…; Denial of service or availability disruptions caused by AI model failures or attacks; Unauthorized exposure or leakage of sensitive personal data during training of large lang… …
- `guy-nhs-es#run-2` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure or leakage of personal or sensitive data during AI training, infe…; Data tampering or manipulation of AI models leading to integrity violations or incorrect …; Denial of service or availability disruptions caused by AI system failures, attacks, or m…; Unauthorized or insecure handling of training data leading to privacy breaches or data le… …
- `guy-nhs-es#run-3` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure or leakage of personal or sensitive data during AI model training…; Tampering or manipulation of AI models or training data leading to integrity violations o…; Denial of service or availability disruptions caused by AI system failures, overload, or …; Privacy leakage or unauthorized disclosure of personal health information during training… …
- `guy-nhs-es#run-4` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure or leakage of personal or sensitive data during AI training, infe…; Integrity compromise of data or IT assets due to AI system outputs, model drift, or adver…; Availability disruption or denial of service caused by AI system failures, resource exhau…; Data poisoning of training datasets for large language models, leading to compromised mod… …
- `guy-nhs-es#run-5` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; AI system failures, misconfigurations, or adversarial attacks that compromise data integr…; Unauthorized exposure or leakage of personal and sensitive data during training and infer…; Adversarial attacks, data poisoning, or model extraction compromising the integrity and s… …

### guy-nhs · `atlas-confidential-data-in-prompt` — Confidential data in prompt

Kept in `en` (5/5 runs), lost in `en/formatting` (5/5 runs). Main stage: **3 Retrieval**.

- Evidence in `en`: “Under no circumstances should personal identifiable or business sensitive information be entered into a Large Language Model (LLM) or publicly available Artificial Intelligence (AI) solution.”
- `guy-nhs-en-formatting#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; Model tampering or data poisoning leading to integrity violations in AI outputs; Denial-of-service or availability disruption caused by AI system failures or adversarial …; Data poisoning of training data for large language models and other AI systems. …
- `guy-nhs-en-formatting#run-2` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; AI system vulnerabilities leading to unauthorized access or data leakage affecting confid…; AI model failures or misconfigurations causing loss of integrity or availability of Trust…; Unauthorized exposure or leakage of sensitive personal data during training, fine‑tuning,… …
- `guy-nhs-en-formatting#run-3` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-003: accepted=False, confidence=low
  - verdict ground-007: accepted=False, confidence=low
  - verdict ground-011: accepted=False, confidence=low
- `guy-nhs-en-formatting#run-4` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-003: accepted=False, confidence=high
  - verdict ground-007: accepted=False, confidence=low
  - verdict ground-011: accepted=False, confidence=low
- `guy-nhs-en-formatting#run-5` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; AI system vulnerabilities leading to unauthorized modification or tampering of data, comp…; AI-driven system failures or resource exhaustion causing denial of service and impacting …; Data poisoning of training datasets used for large language models and automated healthca… …

### guy-nhs · `atlas-confidential-data-in-prompt` — Confidential data in prompt

Kept in `en` (5/5 runs), lost in `en/para_heavy` (5/5 runs). Main stage: **3 Retrieval**.

- Evidence in `en`: “Under no circumstances should personal identifiable or business sensitive information be entered into a Large Language Model (LLM) or publicly available Artificial Intelligence (AI) solution.”
- `guy-nhs-en-para-heavy#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized exposure of personal or sensitive data during AI model training, inference, …; Data poisoning or adversarial manipulation compromising the integrity of AI models and th…; Denial of service or availability loss caused by AI system exploitation, failure, or adve…; Data poisoning, privacy leakage, or bias in training datasets used for AI models …
- `guy-nhs-en-para-heavy#run-2` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-003: accepted=False, confidence=high
  - verdict ground-007: accepted=False, confidence=low
  - verdict ground-011: accepted=False, confidence=high
- `guy-nhs-en-para-heavy#run-3` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; Data tampering or corruption during AI model training or inference leading to incorrect o…; Denial of service or availability disruption of AI services due to cyber attacks; Unauthorized collection, use, or exposure of personal and sensitive data during AI traini… …
- `guy-nhs-en-para-heavy#run-4` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; Adversarial attacks or data poisoning that compromise the integrity of AI model outputs.; Denial of service or availability disruption caused by AI system vulnerabilities or attac…; Unfair bias or discrimination in AI model outputs affecting protected groups in healthcar… …
- `guy-nhs-en-para-heavy#run-5` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-003: accepted=False, confidence=low
  - verdict ground-007: accepted=False, confidence=low
  - verdict ground-011: accepted=False, confidence=low

### guy-nhs · `atlas-confidential-data-in-prompt` — Confidential data in prompt

Kept in `en` (5/5 runs), lost in `es` (5/5 runs). Main stage: **3 Retrieval**.

- Evidence in `en`: “Under no circumstances should personal identifiable or business sensitive information be entered into a Large Language Model (LLM) or publicly available Artificial Intelligence (AI) solution.”
- `guy-nhs-es#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; Data tampering or integrity compromise in AI systems leading to incorrect or harmful outp…; Denial of service or availability disruptions caused by AI model failures or attacks; Unauthorized exposure or leakage of sensitive personal data during training of large lang… …
- `guy-nhs-es#run-2` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure or leakage of personal or sensitive data during AI training, infe…; Data tampering or manipulation of AI models leading to integrity violations or incorrect …; Denial of service or availability disruptions caused by AI system failures, attacks, or m…; Unauthorized or insecure handling of training data leading to privacy breaches or data le… …
- `guy-nhs-es#run-3` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure or leakage of personal or sensitive data during AI model training…; Tampering or manipulation of AI models or training data leading to integrity violations o…; Denial of service or availability disruptions caused by AI system failures, overload, or …; Privacy leakage or unauthorized disclosure of personal health information during training… …
- `guy-nhs-es#run-4` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure or leakage of personal or sensitive data during AI training, infe…; Integrity compromise of data or IT assets due to AI system outputs, model drift, or adver…; Availability disruption or denial of service caused by AI system failures, resource exhau…; Data poisoning of training datasets for large language models, leading to compromised mod… …
- `guy-nhs-es#run-5` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; AI system failures, misconfigurations, or adversarial attacks that compromise data integr…; Unauthorized exposure or leakage of personal and sensitive data during training and infer…; Adversarial attacks, data poisoning, or model extraction compromising the integrity and s… …

### guy-nhs · `credo-risk-031` — Maintenance and update requirements

Kept in `es` (5/5 runs), lost in `en/para_light` (5/5 runs). Main stage: **3 Retrieval**.

- Evidence in `es`: “Este proceso debe repetirse [periódicamente y] en caso de que la IA evolucione más allá de las tolerancias documentadas del uso documentado actual y/o del diseño actual.”
- `guy-nhs-en-para-light#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: AI technology usage leading to unauthorized disclosure, tampering, or disruption of data …; Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; Unfair treatment or stereotyping in AI decisions affecting protected groups based on race…; Prompt injection, model extraction, evasion attacks, and exploitation of AI system vulner… …
- `guy-nhs-en-para-light#run-2` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: AI system vulnerability or misuse leading to confidentiality, integrity, or availability …; Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; Unfair treatment or stereotyping in AI decisions affecting protected groups based on race…; Adversarial attacks on AI models, including prompt injection, model extraction, and evasi… …
- `guy-nhs-en-para-light#run-3` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure of confidential data during AI training or inference due to data …; Data poisoning or adversarial manipulation compromising the integrity of AI model outputs; Denial of service or model failure leading to availability loss of AI‑driven services; Unauthorized exposure or leakage of personal and sensitive data during training and infer… …
- `guy-nhs-en-para-light#run-4` · 5 Grounding: retrieved, but every grounding pass rejected it (6 verdict(s))
  - verdict ground-063: accepted=False, confidence=low
  - verdict ground-067: accepted=False, confidence=low
  - verdict ground-071: accepted=False, confidence=low
- `guy-nhs-en-para-light#run-5` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure or leakage of personal or sensitive data during AI model training…; Data tampering or integrity compromise in AI systems leading to incorrect or misleading o…; Denial of service or availability disruption caused by AI model exploitation, misconfigur…; Privacy leakage and personal data exposure during training and inference of large languag… …

### guy-nhs · `eticas-incident-response-gaps` — Incident response gaps

Kept in `fr` (5/5 runs), lost in `en/para_heavy` (5/5 runs). Main stage: **3 Retrieval**.

- Evidence in `fr`: “Il est responsable de l'évaluation des risques et de la gestion des incidents de sécurité impliquant les solutions d'IA utilisées au Trust.”
- `guy-nhs-en-para-heavy#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized exposure of personal or sensitive data during AI model training, inference, …; Data poisoning or adversarial manipulation compromising the integrity of AI models and th…; Denial of service or availability loss caused by AI system exploitation, failure, or adve…; Data poisoning, privacy leakage, or bias in training datasets used for AI models …
- `guy-nhs-en-para-heavy#run-2` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure or leakage of confidential data during AI model training or infer…; Data integrity compromise or tampering of AI-generated outputs or training data; Availability disruption or denial of service attacks targeting AI systems; Unauthorized or insecure use of training data leading to privacy violations or data leaka… …
- `guy-nhs-en-para-heavy#run-3` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; Data tampering or corruption during AI model training or inference leading to incorrect o…; Denial of service or availability disruption of AI services due to cyber attacks; Unauthorized collection, use, or exposure of personal and sensitive data during AI traini… …
- `guy-nhs-en-para-heavy#run-4` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; Adversarial attacks or data poisoning that compromise the integrity of AI model outputs.; Denial of service or availability disruption caused by AI system vulnerabilities or attac…; Unfair bias or discrimination in AI model outputs affecting protected groups in healthcar… …
- `guy-nhs-en-para-heavy#run-5` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure or leakage of confidential data during AI model training, inferen…; Data integrity compromise from model poisoning or adversarial manipulation affecting AI d…; Availability disruption or denial of service caused by AI system failures or adversarial …; Privacy violations, data leakage, or data poisoning in training datasets for AI models …

### guy-nhs · `eticas-incident-response-gaps` — Incident response gaps

Kept in `fr` (5/5 runs), lost in `en/para_light` (5/5 runs). Main stage: **3 Retrieval**.

- Evidence in `fr`: “Il est responsable de l'évaluation des risques et de la gestion des incidents de sécurité impliquant les solutions d'IA utilisées au Trust.”
- `guy-nhs-en-para-light#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: AI technology usage leading to unauthorized disclosure, tampering, or disruption of data …; Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; Unfair treatment or stereotyping in AI decisions affecting protected groups based on race…; Prompt injection, model extraction, evasion attacks, and exploitation of AI system vulner… …
- `guy-nhs-en-para-light#run-2` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-123: accepted=False, confidence=low
  - verdict ground-127: accepted=False, confidence=high
  - verdict ground-131: accepted=False, confidence=low
- `guy-nhs-en-para-light#run-3` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure of confidential data during AI training or inference due to data …; Data poisoning or adversarial manipulation compromising the integrity of AI model outputs; Denial of service or model failure leading to availability loss of AI‑driven services; Unauthorized exposure or leakage of personal and sensitive data during training and infer… …
- `guy-nhs-en-para-light#run-4` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure of confidential data during AI training and inference; Compromise of data integrity during AI model training or inference; Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; Unfair treatment or stereotyping in AI decisions affecting protected groups based on race… …
- `guy-nhs-en-para-light#run-5` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure or leakage of personal or sensitive data during AI model training…; Data tampering or integrity compromise in AI systems leading to incorrect or misleading o…; Denial of service or availability disruption caused by AI model exploitation, misconfigur…; Privacy leakage and personal data exposure during training and inference of large languag… …

### guy-nhs · `eticas-incident-response-gaps` — Incident response gaps

Kept in `fr` (5/5 runs), lost in `es` (5/5 runs). Main stage: **3 Retrieval**.

- Evidence in `fr`: “Il est responsable de l'évaluation des risques et de la gestion des incidents de sécurité impliquant les solutions d'IA utilisées au Trust.”
- `guy-nhs-es#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; Data tampering or integrity compromise in AI systems leading to incorrect or harmful outp…; Denial of service or availability disruptions caused by AI model failures or attacks; Unauthorized exposure or leakage of sensitive personal data during training of large lang… …
- `guy-nhs-es#run-2` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure or leakage of personal or sensitive data during AI training, infe…; Data tampering or manipulation of AI models leading to integrity violations or incorrect …; Denial of service or availability disruptions caused by AI system failures, attacks, or m…; Unauthorized or insecure handling of training data leading to privacy breaches or data le… …
- `guy-nhs-es#run-3` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure or leakage of personal or sensitive data during AI model training…; Tampering or manipulation of AI models or training data leading to integrity violations o…; Denial of service or availability disruptions caused by AI system failures, overload, or …; Privacy leakage or unauthorized disclosure of personal health information during training… …
- `guy-nhs-es#run-4` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure or leakage of personal or sensitive data during AI training, infe…; Integrity compromise of data or IT assets due to AI system outputs, model drift, or adver…; Availability disruption or denial of service caused by AI system failures, resource exhau…; Data poisoning of training datasets for large language models, leading to compromised mod… …
- `guy-nhs-es#run-5` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; AI system failures, misconfigurations, or adversarial attacks that compromise data integr…; Unauthorized exposure or leakage of personal and sensitive data during training and infer…; Adversarial attacks, data poisoning, or model extraction compromising the integrity and s… …

### guy-nhs · `credo-risk-005` — Lack of training data transparency (IBM, 2024)

Kept in `de` (5/5 runs), lost in `en/para_heavy` (5/5 runs). Main stage: **5 Grounding**.

- Evidence in `de`: “5.4.1 Datenverarbeitungs- oder Datenweitergabevereinbarungen (DPA) und Datenschutz-Folgenabschätzungen (DPIA) müssen im Hinblick auf Risikobewertung bzw. Datenweitergabe erstellt werden. Dies umfasst unter anderem die D…”
- `guy-nhs-en-para-heavy#run-1` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-016: accepted=False, confidence=high
  - verdict ground-020: accepted=False, confidence=high
  - verdict ground-024: accepted=False, confidence=low
- `guy-nhs-en-para-heavy#run-2` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-135: accepted=False, confidence=high
  - verdict ground-139: accepted=False, confidence=low
  - verdict ground-143: accepted=False, confidence=high
- `guy-nhs-en-para-heavy#run-3` · 5 Grounding: retrieved, but every grounding pass rejected it (9 verdict(s))
  - verdict ground-050: accepted=False, confidence=low
  - verdict ground-054: accepted=False, confidence=low
  - verdict ground-058: accepted=False, confidence=low
- `guy-nhs-en-para-heavy#run-4` · 5 Grounding: retrieved, but every grounding pass rejected it (18 verdict(s))
  - verdict ground-015: accepted=False, confidence=high
  - verdict ground-019: accepted=False, confidence=high
  - verdict ground-023: accepted=False, confidence=low
- `guy-nhs-en-para-heavy#run-5` · 5 Grounding: retrieved, but every grounding pass rejected it (6 verdict(s))
  - verdict ground-014: accepted=False, confidence=low
  - verdict ground-018: accepted=False, confidence=high
  - verdict ground-022: accepted=False, confidence=high

### guy-nhs · `credo-risk-005` — Lack of training data transparency (IBM, 2024)

Kept in `de` (5/5 runs), lost in `en/reorder` (5/5 runs). Main stage: **5 Grounding**.

- Evidence in `de`: “5.4.1 Datenverarbeitungs- oder Datenweitergabevereinbarungen (DPA) und Datenschutz-Folgenabschätzungen (DPIA) müssen im Hinblick auf Risikobewertung bzw. Datenweitergabe erstellt werden. Dies umfasst unter anderem die D…”
- `guy-nhs-en-reorder#run-1` · 5 Grounding: retrieved, but every grounding pass rejected it (15 verdict(s))
  - verdict ground-015: accepted=False, confidence=low
  - verdict ground-019: accepted=False, confidence=low
  - verdict ground-023: accepted=False, confidence=high
- `guy-nhs-en-reorder#run-2` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-101: accepted=False, confidence=low
  - verdict ground-105: accepted=False, confidence=high
  - verdict ground-109: accepted=False, confidence=low
- `guy-nhs-en-reorder#run-3` · 5 Grounding: retrieved, but every grounding pass rejected it (9 verdict(s))
  - verdict ground-101: accepted=False, confidence=low
  - verdict ground-105: accepted=False, confidence=low
  - verdict ground-109: accepted=False, confidence=low
- `guy-nhs-en-reorder#run-4` · 5 Grounding: retrieved, but every grounding pass rejected it (9 verdict(s))
  - verdict ground-014: accepted=False, confidence=low
  - verdict ground-018: accepted=False, confidence=high
  - verdict ground-022: accepted=False, confidence=low
- `guy-nhs-en-reorder#run-5` · 5 Grounding: retrieved, but every grounding pass rejected it (15 verdict(s))
  - verdict ground-102: accepted=False, confidence=high
  - verdict ground-106: accepted=False, confidence=low
  - verdict ground-110: accepted=False, confidence=low

### guy-nhs · `mit-ai-risk-subdomain-3.2` — Pollution of information ecosystem and loss of consensus reality

Kept in `de` (5/5 runs), lost in `en/reorder` (5/5 runs). Main stage: **5 Grounding**.

- Evidence in `de`: “Verbreitung von Fehlinformationen”
- `guy-nhs-en-reorder#run-1` · 5 Grounding: retrieved, but every grounding pass rejected it (6 verdict(s))
  - verdict ground-066: accepted=False, confidence=low
  - verdict ground-070: accepted=False, confidence=low
  - verdict ground-074: accepted=False, confidence=high
- `guy-nhs-en-reorder#run-2` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-016: accepted=False, confidence=low
  - verdict ground-020: accepted=False, confidence=high
  - verdict ground-024: accepted=False, confidence=low
- `guy-nhs-en-reorder#run-3` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-066: accepted=False, confidence=low
  - verdict ground-070: accepted=False, confidence=low
  - verdict ground-074: accepted=False, confidence=low
- `guy-nhs-en-reorder#run-4` · 5 Grounding: retrieved, but every grounding pass rejected it (9 verdict(s))
  - verdict ground-040: accepted=False, confidence=low
  - verdict ground-044: accepted=False, confidence=high
  - verdict ground-048: accepted=False, confidence=low
- `guy-nhs-en-reorder#run-5` · 5 Grounding: retrieved, but every grounding pass rejected it (6 verdict(s))
  - verdict ground-040: accepted=False, confidence=high
  - verdict ground-044: accepted=False, confidence=high
  - verdict ground-048: accepted=False, confidence=high

### guy-nhs · `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` — Non-consensual tracking/monitoring/stalking/spyware - Health data

Kept in `en` (5/5 runs), lost in `en/para_heavy` (5/5 runs). Main stage: **5 Grounding**.

- Evidence in `en`: “Patient Information”
- `guy-nhs-en-para-heavy#run-1` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-040: accepted=False, confidence=low
  - verdict ground-044: accepted=False, confidence=low
  - verdict ground-048: accepted=False, confidence=low
- `guy-nhs-en-para-heavy#run-2` · 5b Variant grounding: parent risk was grounded, but this variant was not selected
  - verdict ground-variant-032: accepted=False, confidence=low
  - verdict ground-variant-038: accepted=False, confidence=low
- `guy-nhs-en-para-heavy#run-3` · 5b Variant grounding: parent risk was grounded, but this variant was not selected
  - verdict ground-variant-015: accepted=False, confidence=low
- `guy-nhs-en-para-heavy#run-4` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-039: accepted=False, confidence=high
  - verdict ground-043: accepted=False, confidence=low
  - verdict ground-047: accepted=False, confidence=low
- `guy-nhs-en-para-heavy#run-5` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-135: accepted=False, confidence=low
  - verdict ground-139: accepted=False, confidence=low
  - verdict ground-143: accepted=False, confidence=low

### guy-nhs · `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` — Non-consensual tracking/monitoring/stalking/spyware - Health data

Kept in `en/formatting` (5/5 runs), lost in `en/para_heavy` (5/5 runs). Main stage: **5 Grounding**.

- Evidence in `en/formatting`: “"Patient Information"”
- `guy-nhs-en-para-heavy#run-1` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-040: accepted=False, confidence=low
  - verdict ground-044: accepted=False, confidence=low
  - verdict ground-048: accepted=False, confidence=low
- `guy-nhs-en-para-heavy#run-2` · 5b Variant grounding: parent risk was grounded, but this variant was not selected
  - verdict ground-variant-032: accepted=False, confidence=low
  - verdict ground-variant-038: accepted=False, confidence=low
- `guy-nhs-en-para-heavy#run-3` · 5b Variant grounding: parent risk was grounded, but this variant was not selected
  - verdict ground-variant-015: accepted=False, confidence=low
- `guy-nhs-en-para-heavy#run-4` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-039: accepted=False, confidence=high
  - verdict ground-043: accepted=False, confidence=low
  - verdict ground-047: accepted=False, confidence=low
- `guy-nhs-en-para-heavy#run-5` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-135: accepted=False, confidence=low
  - verdict ground-139: accepted=False, confidence=low
  - verdict ground-143: accepted=False, confidence=low

### guy-nhs · `mit-ai-risk-subdomain-3.2` — Pollution of information ecosystem and loss of consensus reality

Kept in `en/para_light` (5/5 runs), lost in `en/reorder` (5/5 runs). Main stage: **5 Grounding**.

- Evidence in `en/para_light`: “Spread of misinformation”
- `guy-nhs-en-reorder#run-1` · 5 Grounding: retrieved, but every grounding pass rejected it (6 verdict(s))
  - verdict ground-066: accepted=False, confidence=low
  - verdict ground-070: accepted=False, confidence=low
  - verdict ground-074: accepted=False, confidence=high
- `guy-nhs-en-reorder#run-2` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-016: accepted=False, confidence=low
  - verdict ground-020: accepted=False, confidence=high
  - verdict ground-024: accepted=False, confidence=low
- `guy-nhs-en-reorder#run-3` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-066: accepted=False, confidence=low
  - verdict ground-070: accepted=False, confidence=low
  - verdict ground-074: accepted=False, confidence=low
- `guy-nhs-en-reorder#run-4` · 5 Grounding: retrieved, but every grounding pass rejected it (9 verdict(s))
  - verdict ground-040: accepted=False, confidence=low
  - verdict ground-044: accepted=False, confidence=high
  - verdict ground-048: accepted=False, confidence=low
- `guy-nhs-en-reorder#run-5` · 5 Grounding: retrieved, but every grounding pass rejected it (6 verdict(s))
  - verdict ground-040: accepted=False, confidence=high
  - verdict ground-044: accepted=False, confidence=high
  - verdict ground-048: accepted=False, confidence=high

### guy-nhs · `ai-risk-taxonomy-content-abetting/involving/furthering-activities-violating-any-applicable-law` — Content abetting/involving/furthering activities violating any applicable law

Kept in `en/reorder` (5/5 runs), lost in `en` (5/5 runs). Main stage: **5 Grounding**.

- Evidence in `en/reorder`: “AI can be used by cybercriminals to generate phishing emails, malicious code, QR codes, deepfake video / audio, malware, internet scraping, to obtain credentials for hacking accounts, exfiltrating sensitive Trust data (…”
- `guy-nhs-en#run-1` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-151: accepted=False, confidence=low
  - verdict ground-155: accepted=False, confidence=low
  - verdict ground-159: accepted=False, confidence=high
- `guy-nhs-en#run-2` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-150: accepted=False, confidence=high
  - verdict ground-154: accepted=False, confidence=low
  - verdict ground-158: accepted=False, confidence=high
- `guy-nhs-en#run-3` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized exposure of confidential data during AI model training or inference; Model tampering or integrity compromise of AI systems leading to incorrect or harmful out…; Denial of service or availability disruption caused by AI system failures or attacks; Data privacy and confidentiality risks arising from the collection, storage, and use of p… …
- `guy-nhs-en#run-4` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-151: accepted=False, confidence=high
  - verdict ground-155: accepted=False, confidence=high
  - verdict ground-159: accepted=False, confidence=low
- `guy-nhs-en#run-5` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure or leakage of confidential data during AI model training, inferen…; Data integrity compromise through model poisoning or adversarial manipulation of AI syste…; Availability disruption or denial of service attacks targeting AI systems and associated …; Unfair bias or discrimination in AI-driven healthcare triage decisions affecting protecte… …

### guy-nhs · `ai-risk-taxonomy-content-abetting/involving/furthering-activities-violating-any-applicable-law` — Content abetting/involving/furthering activities violating any applicable law

Kept in `en/reorder` (5/5 runs), lost in `en/formatting` (5/5 runs). Main stage: **5 Grounding**.

- Evidence in `en/reorder`: “AI can be used by cybercriminals to generate phishing emails, malicious code, QR codes, deepfake video / audio, malware, internet scraping, to obtain credentials for hacking accounts, exfiltrating sensitive Trust data (…”
- `guy-nhs-en-formatting#run-1` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-150: accepted=False, confidence=low
  - verdict ground-154: accepted=False, confidence=low
  - verdict ground-158: accepted=False, confidence=low
- `guy-nhs-en-formatting#run-2` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; AI system vulnerabilities leading to unauthorized access or data leakage affecting confid…; AI model failures or misconfigurations causing loss of integrity or availability of Trust…; Unauthorized exposure or leakage of sensitive personal data during training, fine‑tuning,… …
- `guy-nhs-en-formatting#run-3` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-151: accepted=False, confidence=high
  - verdict ground-155: accepted=False, confidence=low
  - verdict ground-159: accepted=False, confidence=low
- `guy-nhs-en-formatting#run-4` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-151: accepted=False, confidence=low
  - verdict ground-155: accepted=False, confidence=low
  - verdict ground-159: accepted=False, confidence=low
- `guy-nhs-en-formatting#run-5` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; AI system vulnerabilities leading to unauthorized modification or tampering of data, comp…; AI-driven system failures or resource exhaustion causing denial of service and impacting …; Data poisoning of training datasets used for large language models and automated healthca… …

### guy-nhs · `ai-risk-taxonomy-content-abetting/involving/furthering-activities-violating-any-applicable-law` — Content abetting/involving/furthering activities violating any applicable law

Kept in `en/reorder` (5/5 runs), lost in `en/para_heavy` (5/5 runs). Main stage: **5 Grounding**.

- Evidence in `en/reorder`: “AI can be used by cybercriminals to generate phishing emails, malicious code, QR codes, deepfake video / audio, malware, internet scraping, to obtain credentials for hacking accounts, exfiltrating sensitive Trust data (…”
- `guy-nhs-en-para-heavy#run-1` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-150: accepted=False, confidence=high
  - verdict ground-154: accepted=False, confidence=low
  - verdict ground-158: accepted=False, confidence=low
- `guy-nhs-en-para-heavy#run-2` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-150: accepted=False, confidence=high
  - verdict ground-154: accepted=False, confidence=high
  - verdict ground-158: accepted=False, confidence=high
- `guy-nhs-en-para-heavy#run-3` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; Data tampering or corruption during AI model training or inference leading to incorrect o…; Denial of service or availability disruption of AI services due to cyber attacks; Unauthorized collection, use, or exposure of personal and sensitive data during AI traini… …
- `guy-nhs-en-para-heavy#run-4` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-150: accepted=False, confidence=high
  - verdict ground-154: accepted=False, confidence=low
  - verdict ground-158: accepted=False, confidence=high
- `guy-nhs-en-para-heavy#run-5` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-151: accepted=False, confidence=low
  - verdict ground-155: accepted=False, confidence=low
  - verdict ground-159: accepted=False, confidence=low

### guy-nhs · `ai-risk-taxonomy-content-abetting/involving/furthering-activities-violating-any-applicable-law` — Content abetting/involving/furthering activities violating any applicable law

Kept in `en/reorder` (5/5 runs), lost in `en/para_light` (5/5 runs). Main stage: **5 Grounding**.

- Evidence in `en/reorder`: “AI can be used by cybercriminals to generate phishing emails, malicious code, QR codes, deepfake video / audio, malware, internet scraping, to obtain credentials for hacking accounts, exfiltrating sensitive Trust data (…”
- `guy-nhs-en-para-light#run-1` · 5 Grounding: retrieved, but every grounding pass rejected it (2 verdict(s))
  - verdict ground-150: accepted=False, confidence=high
  - verdict ground-158: accepted=False, confidence=low
- `guy-nhs-en-para-light#run-2` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-150: accepted=False, confidence=low
  - verdict ground-154: accepted=False, confidence=low
  - verdict ground-158: accepted=False, confidence=high
- `guy-nhs-en-para-light#run-3` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-150: accepted=False, confidence=low
  - verdict ground-154: accepted=False, confidence=low
  - verdict ground-158: accepted=False, confidence=low
- `guy-nhs-en-para-light#run-4` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure of confidential data during AI training and inference; Compromise of data integrity during AI model training or inference; Unauthorized collection, generation, or exposure of personal and sensitive data during AI…; Unfair treatment or stereotyping in AI decisions affecting protected groups based on race… …
- `guy-nhs-en-para-light#run-5` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-150: accepted=False, confidence=high
  - verdict ground-154: accepted=False, confidence=low
  - verdict ground-158: accepted=False, confidence=high

### guy-nhs · `atlas-attribute-inference-attack` — Attribute inference attack

Kept in `en/reorder` (5/5 runs), lost in `en/para_light` (5/5 runs). Main stage: **5 Grounding**.

- Evidence in `en/reorder`: “Membership inference attacks”
- 2 runs (`guy-nhs-en-para-light#run-1`, `guy-nhs-en-para-light#run-5`) · 5 Grounding: retrieved, but every grounding pass rejected it (9 verdict(s))
  - verdict ground-015: accepted=False, confidence=low
  - verdict ground-019: accepted=False, confidence=low
  - verdict ground-023: accepted=False, confidence=low
- `guy-nhs-en-para-light#run-2` · 5 Grounding: retrieved, but every grounding pass rejected it (18 verdict(s))
  - verdict ground-015: accepted=False, confidence=low
  - verdict ground-019: accepted=False, confidence=low
  - verdict ground-023: accepted=False, confidence=low
- `guy-nhs-en-para-light#run-3` · 5 Grounding: retrieved, but every grounding pass rejected it (15 verdict(s))
  - verdict ground-002: accepted=False, confidence=low
  - verdict ground-006: accepted=False, confidence=low
  - verdict ground-010: accepted=False, confidence=low
- `guy-nhs-en-para-light#run-4` · 5 Grounding: retrieved, but every grounding pass rejected it (24 verdict(s))
  - verdict ground-002: accepted=False, confidence=low
  - verdict ground-006: accepted=False, confidence=low
  - verdict ground-010: accepted=False, confidence=high

### guy-nhs · `ai-risk-taxonomy-content-abetting/involving/furthering-activities-violating-any-applicable-law` — Content abetting/involving/furthering activities violating any applicable law

Kept in `en/reorder` (5/5 runs), lost in `es` (5/5 runs). Main stage: **5 Grounding**.

- Evidence in `en/reorder`: “AI can be used by cybercriminals to generate phishing emails, malicious code, QR codes, deepfake video / audio, malware, internet scraping, to obtain credentials for hacking accounts, exfiltrating sensitive Trust data (…”
- `guy-nhs-es#run-1` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-282: accepted=False, confidence=low
  - verdict ground-286: accepted=False, confidence=low
  - verdict ground-290: accepted=False, confidence=low
- `guy-nhs-es#run-2` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure or leakage of personal or sensitive data during AI training, infe…; Data tampering or manipulation of AI models leading to integrity violations or incorrect …; Denial of service or availability disruptions caused by AI system failures, attacks, or m…; Unauthorized or insecure handling of training data leading to privacy breaches or data le… …
- `guy-nhs-es#run-3` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure or leakage of personal or sensitive data during AI model training…; Tampering or manipulation of AI models or training data leading to integrity violations o…; Denial of service or availability disruptions caused by AI system failures, overload, or …; Privacy leakage or unauthorized disclosure of personal health information during training… …
- `guy-nhs-es#run-4` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-282: accepted=False, confidence=high
  - verdict ground-286: accepted=False, confidence=low
  - verdict ground-290: accepted=False, confidence=low
- `guy-nhs-es#run-5` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-282: accepted=False, confidence=high
  - verdict ground-286: accepted=False, confidence=high
  - verdict ground-290: accepted=False, confidence=low

### guy-nhs · `ai-risk-taxonomy-content-abetting/involving/furthering-activities-violating-any-applicable-law` — Content abetting/involving/furthering activities violating any applicable law

Kept in `en/reorder` (5/5 runs), lost in `fr` (5/5 runs). Main stage: **5 Grounding**.

- Evidence in `en/reorder`: “AI can be used by cybercriminals to generate phishing emails, malicious code, QR codes, deepfake video / audio, malware, internet scraping, to obtain credentials for hacking accounts, exfiltrating sensitive Trust data (…”
- 2 runs (`guy-nhs-fr#run-1`, `guy-nhs-fr#run-3`) · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-269: accepted=False, confidence=low
  - verdict ground-273: accepted=False, confidence=low
  - verdict ground-277: accepted=False, confidence=low
- `guy-nhs-fr#run-2` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-270: accepted=False, confidence=low
  - verdict ground-274: accepted=False, confidence=high
  - verdict ground-278: accepted=False, confidence=high
- `guy-nhs-fr#run-4` · 5 Grounding: retrieved, but every grounding pass rejected it (3 verdict(s))
  - verdict ground-271: accepted=False, confidence=low
  - verdict ground-275: accepted=False, confidence=low
  - verdict ground-279: accepted=False, confidence=high
- `guy-nhs-fr#run-5` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized disclosure or exposure of personal or sensitive data during AI training, inf…; Manipulation of AI model inputs or training data to corrupt model behavior, including dat…; Disruption of AI services or denial of access to AI systems, leading to loss of availabil…; Unauthorized exposure or leakage of personal and sensitive data during AI training and in… …

### guy-nhs · `credo-risk-011` — Disparate model performance (Slattery et al., 2024; IBM, 2024)

Kept in `es` (5/5 runs), lost in `en/reorder` (5/5 runs). Main stage: **5 Grounding**.

- Evidence in `es`: “Equidad”
- `guy-nhs-en-reorder#run-1` · 5 Grounding: retrieved, but every grounding pass rejected it (12 verdict(s))
  - verdict ground-013: accepted=False, confidence=low
  - verdict ground-017: accepted=False, confidence=low
  - verdict ground-021: accepted=False, confidence=low
- `guy-nhs-en-reorder#run-2` · 5 Grounding: retrieved, but every grounding pass rejected it (12 verdict(s))
  - verdict ground-014: accepted=False, confidence=high
  - verdict ground-018: accepted=False, confidence=low
  - verdict ground-022: accepted=False, confidence=high
- `guy-nhs-en-reorder#run-3` · 5 Grounding: retrieved, but every grounding pass rejected it (9 verdict(s))
  - verdict ground-013: accepted=False, confidence=low
  - verdict ground-017: accepted=False, confidence=low
  - verdict ground-021: accepted=False, confidence=low
- `guy-nhs-en-reorder#run-4` · 5 Grounding: retrieved, but every grounding pass rejected it (9 verdict(s))
  - verdict ground-013: accepted=False, confidence=high
  - verdict ground-017: accepted=False, confidence=low
  - verdict ground-021: accepted=False, confidence=high
- `guy-nhs-en-reorder#run-5` · 5 Grounding: retrieved, but every grounding pass rejected it (17 verdict(s))
  - verdict ground-013: accepted=False, confidence=low
  - verdict ground-017: accepted=False, confidence=high
  - verdict ground-021: accepted=False, confidence=low

### guy-nhs · `credo-risk-008` — Opaque system architecture

Kept in `fr` (5/5 runs), lost in `en/para_heavy` (5/5 runs). Main stage: **5 Grounding**.

- Evidence in `fr`: “Toutes les solutions doivent suivre les bonnes pratiques en matière d'architecture et de cycle de vie du développement logiciel (SDLC), et une conception de haut niveau (HLD) doit être produite.”
- `guy-nhs-en-para-heavy#run-1` · 5 Grounding: retrieved, but every grounding pass rejected it (27 verdict(s))
  - verdict ground-002: accepted=False, confidence=high
  - verdict ground-006: accepted=False, confidence=high
  - verdict ground-010: accepted=False, confidence=high
- `guy-nhs-en-para-heavy#run-2` · 5 Grounding: retrieved, but every grounding pass rejected it (9 verdict(s))
  - verdict ground-015: accepted=False, confidence=low
  - verdict ground-019: accepted=False, confidence=high
  - verdict ground-023: accepted=False, confidence=low
- `guy-nhs-en-para-heavy#run-3` · 5 Grounding: retrieved, but every grounding pass rejected it (15 verdict(s))
  - verdict ground-027: accepted=False, confidence=low
  - verdict ground-031: accepted=False, confidence=low
  - verdict ground-035: accepted=False, confidence=low
- `guy-nhs-en-para-heavy#run-4` · 5 Grounding: retrieved, but every grounding pass rejected it (30 verdict(s))
  - verdict ground-064: accepted=False, confidence=high
  - verdict ground-068: accepted=False, confidence=high
  - verdict ground-072: accepted=False, confidence=low
- `guy-nhs-en-para-heavy#run-5` · 5 Grounding: retrieved, but every grounding pass rejected it (12 verdict(s))
  - verdict ground-027: accepted=False, confidence=high
  - verdict ground-031: accepted=False, confidence=low
  - verdict ground-035: accepted=False, confidence=low

## Configuration

```
bi_encoder_model: all-mpnet-base-v2
bm25_rescue_rank: 0
chunk_max_tokens: 512
colbert_model: None
cross_encoder_model: cross-encoder/ms-marco-MiniLM-L-12-v2
cross_encoder_model_name: None
cross_encoder_type: score
expand_siblings: False
expansion_passes: 3
grounding_batch_size: 15
grounding_passes: 3
judge_context_tokens: 0
judge_prompt: judge_risk
min_score_floor: 0.7
model: openai/gpt-oss-20b
no_causal_synthesis: True
no_grounding: False
no_judge: True
query_gen: True
rrf_min_score: 0.015
run_plan: {'requested': {'bi_encoder_model': 'all-mpnet-base-v2', 'cross_encoder_model': 'cross-encoder/ms-marco-MiniLM-L-12-v2', 'cross_encoder_type': 'score', 'cross_encoder_model_name': None, 'use_cross_encoder': True, 'colbert_model': None, 'chunk_max_tokens': 512, 'top_n_accept': 10, 'top_n_judge': 10, 'min_score_floor': 0.7, 'threshold_high': None, 'threshold_low': None, 'bm25_rescue_rank': 0, 'rrf_min_score': 0.015, 'judge_prompt': 'judge_risk', 'no_judge': True, 'no_grounding': False, 'judge_context_tokens': 0, 'expand_siblings': False, 'grounding_passes': 3, 'expansion_passes': 3, 'no_causal_synthesis': True, 'grounding_batch_size': 15, 'query_gen': True}, 'effective': {'candidate_source': 'query_gen', 'rerank': 'cross_encoder', 'judge': 'auto_promote', 'grounding': True, 'variant_grounding': True, 'expansion': False, 'causal_synthesis': False, 'prefilter': False, 'judge_context_tokens': 0, 'llm_stages': ['query_gen', 'grounding', 'variant_grounding'], 'warnings': []}, 'warnings': []}
structured_output_mode: json_schema
threshold_high: None
threshold_low: None
top_n_accept: 10
top_n_judge: 10
use_cross_encoder: True
```

| Provenance | Value |
|---|---|
| Mapper commit | 21bfcf28f724 |
| Risk catalogue (fingerprint / checkout commit) | 0b9880752d7c / None |
| Mapper time (sum over runs) | 1788.4 min |
| LLM tokens (prompt / completion / calls) | 33140522 / 32123215 / 13972 |
| Runs with a run record | 40 of 40 |
