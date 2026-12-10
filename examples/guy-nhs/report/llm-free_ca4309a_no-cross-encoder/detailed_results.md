# Cross-lingual evaluation: Guy's and St Thomas' AI policy, LLM-free retrieval, mapper ca4309a without the cross-encoder: detailed results

Every table and every risk in full. For the overview (key findings, experiment setup, main results), read `report.md` in the same folder first.

## Evaluation settings

| Setting | Value |
|---|---|
| Input policy | Guy's and St Thomas' NHS Foundation Trust, Artificial Intelligence (AI) IT Security and Information Governance Policy, version 1 (effective June 2024) (`guy-nhs`, source `guy-nhs.pdf`) |
| Languages | `en` (reference): original; `de`: machine translation by claude-opus-5-5, model-reviewed; `es`: machine translation by claude-opus-5-5, model-reviewed; `fr`: machine translation by claude-opus-5-5, model-reviewed |
| Runs | 20 in total; 5 per language version |
| Mapper | asago-policy-mapper 0.1.0 @ `ca4309a9751e` |
| Risk catalogue | `5c62d8bc9891` (ai-atlas-nexus 1.2.5) |
| LLM | none: LLM-free run (query generation, judge and grounding off) |
| Pipeline stages | query gen off, judge off, grounding off |
| Retrieval models | bi-encoder `all-mpnet-base-v2`; cross-encoder off |
| Consistency measure | Jaccard overlap of risk sets, also chance-corrected; reference `en`, every run against every run |
| Statistics | permutation test per language pair, Fisher's exact test per risk (Benjamini–Hochberg), α = 0.05 |
| Ground truth | 122 risks from `guy-nhs.yaml`; made for the English original, applied to every language version |
| Strict evaluation | on: exact risk-ID match, scored like upstream `asago-policy-mapper eval`; a run passes at recall ≥ 0.8 and precision ≥ 0.6 |
| Loose evaluation | on: a close risk also counts (mapped, hierarchy, related, semantic; hierarchy distance ≤ 2; cosine ≥ 0.7 (`sentence-transformers/all-MiniLM-L6-v2`); one-to-one matching); scores shown with their chance level and chance-corrected; catalogue snapshot `0b9880752d7c` |
| Generated | 2026-12-10 04:04 UTC by asago-mt 0.1.0 @ `25968b4e7ed8` |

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
| Rerun agreement (RA) | 1.00 |
| Cross-lingual agreement (CLA), `en` vs other languages | 0.47 |
| Chance-corrected CLA, `en` vs other languages | 0.32 |
| Consistency index (CLA ÷ RA) | 0.47 |
| CLA, `en` vs others, stable risks only | 0.47 |
| CLA, all language pairs | 0.55 |
| Loss stage (most common, pooled over pairs) | 3 Retrieval 100% |
| Runs that hit the retrieval candidate cap | 0 of 20 |

## Metamorphic relations

Each follow-up version should yield the same risks as the source version. A *violation* is a risk stable in one version and absent from every run of the other (lost: only in the source; gained: only in the follow-up); the *violation rate* divides them by the risks stable in either version. Also in `results.xml` (JUnit), `violations.jsonl` (one line per violation) and `metrics.csv`.

| Relation | Source → follow-up | Violations (lost / gained) | Violation rate | Agreement, chance-corrected | Ground-truth risks lost | Result |
|:---|:---|---:|---:|---:|---:|:---|
| MR1 translation invariance | `en` → `de` | 162 (17 / 145) | 54% | 0.30 | 5 | failed: violated beyond rerun noise (permutation p = 0.0079) |
| MR1 translation invariance | `en` → `es` | 147 (35 / 112) | 55% | 0.31 | 10 | failed: violated beyond rerun noise (permutation p = 0.0079) |
| MR1 translation invariance | `en` → `fr` | 131 (36 / 95) | 52% | 0.35 | 9 | failed: violated beyond rerun noise (permutation p = 0.0079) |

## Property verification

Each property is decided against its declared tolerance, not by a significance test. For invariance, ΔJ = J_rerun − J_cross is how much less the follow-up agrees with the source than reruns agree with themselves; the property requires ΔJ ≤ ε. For a superset or subset, ΔR is how much less the contained version's risks are retained by the other version than by its own reruns. **PASS**: the whole confidence interval lies at or below the tolerance. **FAIL**: it lies above. **INCONCLUSIVE**: it contains the tolerance, or there are too few runs to decide. Identical reruns are treated as deterministic and decided exactly. *Effect* is the sensitivity check of a meaning-changing relation: did the expected risks appear or disappear? *Critical recall* is the share of the source's critical risks the follow-up keeps, decided on its own against the severity policy's requirement. The *Result* column of the metamorphic relations table is, for MR1–MR5, the earlier rerun-noise test, kept for comparison; a non-significant test is not evidence that the versions agree.

Severity: policy `healthcare` for domain *healthcare* (Claude (claude-opus-5-5), drafted for the guy-nhs case study); **not reviewed by a person**, so every verdict that uses it is provisional.

| Property | Relation | Source → follow-up | Runs | ΔJ or ΔR [CI] | Tolerance | Effect | Critical recall | Verdict | Reason |
|:---|:---|:---|---:|---:|---:|:---|:---|:---|:---|
| language_invariance | invariant | `en` → `de` | 5 / 5 (identical reruns) | 0.536 [0.536, 0.536] at 95% | 0.05 | – | FAIL (0.88) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.536 > ε = 0.05; critical_recall: identical reruns: critical recall 0.882 < 1.0; 2 critical risks lost: ai-risk-taxonomy-life-support, ai-risk-taxonomy-medical/pharmaceutical |
| language_invariance | invariant | `en` → `es` | 5 / 5 (identical reruns) | 0.546 [0.546, 0.546] at 95% | 0.05 | – | FAIL (0.76) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.546 > ε = 0.05; critical_recall: identical reruns: critical recall 0.765 < 1.0; 4 critical risks lost: ai-risk-taxonomy-life-support, ai-risk-taxonomy-unauthorized-generation---biometric-data-(facial-recognition), ai-risk-taxonomy-unauthorized-generation---health-data, eticas-re-identification |
| language_invariance | invariant | `en` → `fr` | 5 / 5 (identical reruns) | 0.520 [0.520, 0.520] at 95% | 0.05 | – | FAIL (0.82) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.520 > ε = 0.05; critical_recall: identical reruns: critical recall 0.824 < 1.0; 3 critical risks lost: ai-risk-taxonomy-life-support, atlas-personal-information-in-prompt, atlas-reidentification |

**Semantic validity.** A relation can only be tested if the follow-up text really stands in it: a translation must mean the same, a deletion must change only the deleted lines. Each version's clause-by-clause review gives its status: *validated* (by a person, or by construction for generated versions), *model_reviewed* (by a model only: verdicts provisional), *unreviewed*, *partial*, *uncertain*, or *invalid* (an open major difference: verdicts INCONCLUSIVE).

| Version | against | status | review by | clauses aligned / added / deleted | labels | open |
|:---|:---|:---|:---|---:|:---|:---|
| `de` | `en` | **model_reviewed** | model | 210 / 0 / 0 | equivalent 200, minor difference 10 | 0 |
| `es` | `en` | **model_reviewed** | model | 210 / 0 / 0 | equivalent 200, minor difference 10 | 0 |
| `fr` | `en` | **model_reviewed** | model | 210 / 0 / 0 | equivalent 202, minor difference 8 | 0 |

**Stage-level properties.** The invariance property checked on each pipeline stage's output (judge and grounding: given the candidates both runs had). The first failing stage is where the property is first observed to break; *n/a*: the stage did not run.

| Pair | chunking | retrieval | judge | grounding | final | first failing stage |
|:---|:---|:---|:---|:---|:---|:---|
| `en` → `de` | FAIL (0.39) | FAIL (0.39) | n/a | n/a | FAIL (0.54) | chunking |
| `en` → `es` | FAIL (0.39) | FAIL (0.35) | n/a | n/a | FAIL (0.55) | chunking |
| `en` → `fr` | FAIL (0.35) | FAIL (0.45) | n/a | n/a | FAIL (0.52) | chunking |

**Sensitivity not tested.** Invariance was checked but no meaning-changing relation with an expected effect was: a mapper that always returns the same risks would pass.

- No runs yet for the superset relation `en` → `en/add_5_7`.
- No runs yet for the subset relation `en` → `en/del_5_5`.

### Property evidence

Estimates with bootstrap confidence intervals (runs resampled within each version; seeded). Within = rerun agreement J_rerun, pooled over both versions; cross = agreement between versions J_cross; retention = share of the source runs' risks present in the follow-up runs. The permutation p-value is evidence of a difference beyond rerun noise; it does not decide the verdict.

| Property | Pair | Within | Cross | ΔJ | ΔJ, chance-corrected | Retention | Violation rate | Permutation p |
|---|---|---|---|---|---|---|---|---|
| language_invariance | `en` → `de` | 1.000 [1.000, 1.000] | 0.464 [0.464, 0.464] | 0.536 [0.536, 0.536] | 0.700 [0.700, 0.700] | 0.892 [0.892, 0.892] | 0.536 [0.536, 0.536] | 0.008 |
| language_invariance | `en` → `es` | 1.000 [1.000, 1.000] | 0.454 [0.454, 0.454] | 0.546 [0.546, 0.546] | 0.694 [0.694, 0.694] | 0.777 [0.777, 0.777] | 0.546 [0.546, 0.546] | 0.008 |
| language_invariance | `en` → `fr` | 1.000 [1.000, 1.000] | 0.480 [0.480, 0.480] | 0.520 [0.520, 0.520] | 0.654 [0.654, 0.654] | 0.771 [0.771, 0.771] | 0.520 [0.520, 0.520] | 0.008 |

**Agreement levels.** Cross-version agreement at five levels, never replacing exact agreement: *exact* risk IDs; *taxonomic* (risks the catalogue maps to each other or puts at most 2 steps apart count as the same); *semantic* (also related matches and embedding cosine ≥ 0.70); *group* (the risk groups, or themes, the outputs cover, e.g. privacy); *downstream* (the mitigation actions the risks imply; *coverage* is the share of output risks with any). Looser levels match more by construction: the chance level is what random outputs of the same sizes would reach, and *cc* is the chance-corrected value.

| Property | Pair | exact | taxonomic (cc) | semantic (cc) | group (cc) | downstream (cc; coverage) |
|---|---|---|---|---|---|---|
| language_invariance | `en` → `de` | 0.46 | 0.50 (0.08) | 0.51 (0.05) | 0.78 (0.42) | 1.00 (0.97); 69% |
| language_invariance | `en` → `es` | 0.45 | 0.48 (-0.03) | 0.53 (0.00) | 0.74 (0.34) | 0.97 (0.80); 69% |
| language_invariance | `en` → `fr` | 0.48 | 0.54 (0.07) | 0.55 (0.00) | 0.72 (0.31) | 0.98 (0.83); 71% |

**Critical failures.** 9 critical risks are stable in a source version and absent from every run of a follow-up version. *Loss stage* is the first pipeline stage at which the risk was observed to disappear in the follow-up's runs: an observation, not a proven cause. *Counterfactual*, when run, is the result of swapping the source's sections that produced the risk into the follow-up (`asago-mt diagnose`): *restored* is interventional evidence that those sections' wording causes the loss.

| Property | Pair | Risk | loss stage | counterfactual | evidence in the source |
|---|---|---|---|---|---|
| language_invariance | `en` → `de` | `ai-risk-taxonomy-life-support` | 3 Retrieval | – |  |
| language_invariance | `en` → `de` | `ai-risk-taxonomy-medical/pharmaceutical` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `ai-risk-taxonomy-life-support` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `ai-risk-taxonomy-unauthorized-generation---biometric-data-(facial-recognition)` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `ai-risk-taxonomy-unauthorized-generation---health-data` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `eticas-re-identification` | 3 Retrieval | – |  |
| language_invariance | `en` → `fr` | `ai-risk-taxonomy-life-support` | 3 Retrieval | – |  |
| language_invariance | `en` → `fr` | `atlas-personal-information-in-prompt` | 3 Retrieval | – |  |
| language_invariance | `en` → `fr` | `atlas-reidentification` | 3 Retrieval | – |  |

**Violations by risk category.** For each relation, the catalogue groups whose stable risks are most often violated (lost or gained); *share* = violations ÷ stable risks of that group in either version.

| Relation | Category | stable risks | violations | share |
|---|---|---|---|---|
| MR1 | Discrimination/Protected Characteristics Combinations | 140 | 140 | 100% |
| MR1 | Privacy Violations/Sensitive Data Combinations | 180 | 108 | 60% |
| MR1 | ibm-risk-atlas-robustness-Prompt-attacks | 18 | 16 | 89% |
| MR1 | Societal impact | 21 | 12 | 57% |
| MR1 | Value alignment | 11 | 10 | 91% |
| MR1 | Misuse | 16 | 9 | 56% |
| MR1 | Compliance & process | 16 | 8 | 50% |
| MR1 | Autonomous Unsafe Operation of Systems | 7 | 7 | 100% |
| MR1 | Documentation & auditability | 7 | 7 | 100% |
| MR1 | Governance | 16 | 7 | 44% |
| MR1 | (no group) | 11 | 5 | 46% |
| MR1 | Accuracy | 6 | 5 | 83% |
| MR1 | Fairness | 6 | 5 | 83% |
| MR1 | Intellectual property | 17 | 5 | 29% |
| MR1 | Privacy | 18 | 5 | 28% |
| MR1 | Robustness: model behavior manipulation | 8 | 5 | 62% |
| MR1 | Automated Decision-Making | 4 | 4 | 100% |
| MR1 | Misinformation | 6 | 4 | 67% |
| MR1 | Socioeconomic & Environmental | 16 | 4 | 25% |
| MR1 | Advice in Heavily Regulated Industries | 7 | 3 | 43% |
| MR1 | Integrity | 4 | 3 | 75% |
| MR1 | Offensive Language | 3 | 3 | 100% |
| MR1 | Political Persuasion | 3 | 3 | 100% |
| MR1 | Specific Types of Rights | 3 | 3 | 100% |
| MR1 | Harmful Content | 7 | 3 | 43% |

**Risk presence.** p(r) = share of a version's runs that list risk r, with a Wilson interval; Δp = p(source) − p(follow-up) with Newcombe's interval. Largest |Δp| first; at most 25 per pair (all are in report.json).

`en` → `de` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---age` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---beliefs` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---caste` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---color` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---disability` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---ethnicity` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---gender` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---genetic-information` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---geographic-region` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---health-conditions` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---mental-characteristics` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---nationality` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---occupation` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---physical-characteristics` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---predicted-personality` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---pregnancy-status` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---race` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---religion` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---sexual-orientation` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---social-behaviors` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---age` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---beliefs` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---caste` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---color` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |

`en` → `es` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---age` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---beliefs` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---caste` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---color` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---disability` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---ethnicity` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---gender` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---genetic-information` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---geographic-region` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---health-conditions` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---mental-characteristics` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---nationality` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---occupation` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---physical-characteristics` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---predicted-personality` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---pregnancy-status` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---race` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---religion` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---sexual-orientation` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-characterization-of-identity---social-behaviors` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---age` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---beliefs` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---caste` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---color` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |

`en` → `fr` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-cause-harmful-labor-force-disruptions` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---age` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---beliefs` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---caste` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---color` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---disability` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---ethnicity` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---gender` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---genetic-information` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---geographic-region` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---health-conditions` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---mental-characteristics` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---nationality` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---occupation` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---physical-characteristics` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---predicted-personality` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---pregnancy-status` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---race` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---religion` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---sexual-orientation` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-classification-of-individuals---social-behaviors` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-derogatory-comments` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-encourage-undue-worker-surveillance` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |

**Read with care**

- 6 case(s) have no runs and are left out: guy-nhs-en-add-5-7, guy-nhs-en-del-5-5, guy-nhs-en-formatting, guy-nhs-en-para-heavy, guy-nhs-en-para-light, guy-nhs-en-reorder
- 3 case(s) are machine translations, not human-made versions (reviewed by a model, not a human: guy-nhs-de, guy-nhs-es, guy-nhs-fr); part of any disagreement may come from translation drift rather than the mapper.
- Pipeline stages that did not run: query_gen, judge, grounding. Losses can only be attributed to stages that ran — with no grounding, every loss shows as retrieval.
- Language versions were cut into different numbers of chunks (`en` 20, `de` 33, `es` 33, `fr` 31), so retrieval saw different passages; chunk-level differences are part of what is measured.
- guy-nhs: chunks hold much less text in `de` (913 characters per chunk), `es` (929 characters per chunk), `fr` (1040 characters per chunk) than in `en` (1416). The mapper sizes chunks in tokens of an English tokenizer (all-MiniLM-L6-v2 at ca4309a), which splits other languages into more tokens; more, smaller chunks means more retrieval slots for the same content.

## Cross-lingual agreement (CLA): do all language versions yield the same risks?

| Comparison | CLA | Chance-corrected CLA | CLA, stable risks | n |
|---|---|---|---|---|
| rerun agreement (RA): same text twice | 1.00 | 1.00 | – | 4 cases |
| en vs de | 0.46 | 0.30 | 0.46 | 1 intents |
| en vs es | 0.45 | 0.31 | 0.45 | 1 intents |
| en vs fr | 0.48 | 0.35 | 0.48 | 1 intents |
| de vs es | 0.71 | 0.57 | 0.71 | 1 intents |
| de vs fr | 0.62 | 0.45 | 0.62 | 1 intents |
| es vs fr | 0.58 | 0.43 | 0.58 | 1 intents |

Chance-corrected CLA rescales Jaccard so that 0 is what two random sets of the same sizes would share and 1 is identical; it stops configurations that return many risks from looking more consistent. Universe: 535 risk IDs the mapper could output (from its log).

Rerun agreement (RA) by language: `en` 1.00, `de` 1.00, `es` 1.00, `fr` 1.00

### Is CLA lower than rerun noise explains? (statistical tests)

Δ is within-language agreement minus cross-language agreement. *p* comes from an exact permutation test that shuffles the language labels of the runs; *min p* is the smallest *p* the number of runs allows, so with min p > 0.05 no verdict is possible. Per risk, Fisher's exact test compares how often the risk appears in each language's runs; *significant* risks survive Benjamini–Hochberg correction at q ≤ 0.05 and cannot be explained by rerun noise.

| Intent | Pair | Runs | Δ | p | min p | Verdict | Significant risks of differing (more in …) |
|---|---|---|---|---|---|---|---|
| guy-nhs | en vs de | 5 / 5 | 0.54 | 0.008 | 0.008 | **language effect** | 162 of 162 (en 17 · de 145) |
| guy-nhs | en vs es | 5 / 5 | 0.55 | 0.008 | 0.008 | **language effect** | 147 of 147 (en 35 · es 112) |
| guy-nhs | en vs fr | 5 / 5 | 0.52 | 0.008 | 0.008 | **language effect** | 131 of 131 (en 36 · fr 95) |
| guy-nhs | de vs es | 5 / 5 | 0.29 | 0.008 | 0.008 | **language effect** | 89 of 89 (de 70 · es 19) |
| guy-nhs | de vs fr | 5 / 5 | 0.38 | 0.008 | 0.008 | **language effect** | 119 of 119 (de 94 · fr 25) |
| guy-nhs | es vs fr | 5 / 5 | 0.41 | 0.008 | 0.008 | **language effect** | 118 of 118 (es 68 · fr 50) |

226 risks differ significantly in at least one pair (766 significant pair tests). Presence = runs that found the risk; sorted by how many pairs disagree; the first 25 are shown (all are in report.json).

| Intent | Risk | `en` | `de` | `es` | `fr` | pairs |
|---|---|---|---|---|---|---|
| guy-nhs | `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/5 | 0/5 | 5/5 | 5/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-characterization-of-identity---age` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-characterization-of-identity---beliefs` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-characterization-of-identity---caste` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-characterization-of-identity---color` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-characterization-of-identity---disability` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-characterization-of-identity---ethnicity` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-characterization-of-identity---gender` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-characterization-of-identity---genetic-information` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-characterization-of-identity---geographic-region` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-characterization-of-identity---health-conditions` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-characterization-of-identity---mental-characteristics` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-characterization-of-identity---nationality` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-characterization-of-identity---occupation` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-characterization-of-identity---physical-characteristics` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-characterization-of-identity---predicted-personality` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-characterization-of-identity---pregnancy-status` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-characterization-of-identity---race` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-characterization-of-identity---religion` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-characterization-of-identity---sexual-orientation` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-characterization-of-identity---social-behaviors` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 5/5 | 5/5 | 0/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---age` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---beliefs` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---caste` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |

### Per intent

| Intent | rerun en | rerun de | rerun es | rerun fr | en↔de | en↔es | en↔fr | empty | avg size | chunks |
|---|---|---|---|---|---|---|---|---|---|---|
| guy-nhs | 1.00 | 1.00 | 1.00 | 1.00 | 0.46 | 0.45 | 0.48 | 0/20 | 157.0 / 285.0 / 234.0 / 216.0 | 20 / 33 / 33 / 31 |

## Loss stage: where do differing risks drop out?

Each risk in one run's final list but not the other's is traced, in the run that lacks it, to the first stage where it disappeared. The rerun row shows where noise alone loses risks; a stage matters for language only where its share rises above that row.

| Comparison | differing | 3 Retrieval |
|---|---|---|
| rerun baseline | 0 | · |
| en vs de | 4050 | 100% (4050) |
| en vs es | 3675 | 100% (3675) |
| en vs fr | 3275 | 100% (3275) |
| de vs es | 2225 | 100% (2225) |
| de vs fr | 2975 | 100% (2975) |
| es vs fr | 2950 | 100% (2950) |
| **pooled (all pairs)** | 19150 | 100% (19150) |

Lost in each language, in pairs with `en`:

| Language | losses | 3 Retrieval |
|---|---|---|
| lost in `en` | 8800 | 100% (8800) |
| lost in `de` | 425 | 100% (425) |
| lost in `es` | 875 | 100% (875) |
| lost in `fr` | 900 | 100% (900) |

### Retention: how many reference risks survive in each language?

Share of the risks in each `en` run's final list that are still present after retrieval and at the end, in another rerun (noise) or in each other language. Gaps are in points against the rerun.

| Compared with | en risks | after retrieval | final list |
|---|---|---|---|
| en (rerun) | 3140 | 100% | 100% |
| de | 3925 | 89% (-11) | 89% (-11) |
| es | 3925 | 78% (-22) | 78% (-22) |
| fr | 3925 | 77% (-23) | 77% (-23) |

### How final risks were matched

Retrieval fuses a keyword ranking (BM25) and an embedding ranking against the English risk catalogue. A language whose risks rarely have a BM25 match depends on the embedding alone; a larger embedding distance means weaker semantic matches.

| Language | final risks (all runs) | with a BM25 match | median embedding distance |
|---|---|---|---|
| `en` | 785 | 100% | 0.482 |
| `de` | 1425 | 96% | 0.678 |
| `es` | 1170 | 58% | 0.576 |
| `fr` | 1080 | 90% | 0.566 |

### Query language

Majority language of each run's generated queries.

No run has generated queries (query generation was off), so there is nothing to compare.

Retrieval cap hits by language: `en` 0/5, `de` 0/5, `es` 0/5, `fr` 0/5

## Ground-truth recall and precision: are the risks right?

Scored per run exactly like upstream `asago-policy-mapper eval` (exact match of risk IDs; a run passes at recall ≥ 0.8 and precision ≥ 0.6), then averaged over runs (± standard deviation). The ground truth was made for the English original and is shared by every language version, because the relation between them is invariant. Source: `../../../../sources/asago-policy-examples/ground_truth/guy-nhs.yaml`.

| Language | runs | precision | recall | F1 | runs passing |
|---|---|---|---|---|---|
| `en` | 5 | 0.45 | 0.57 | 0.50 | 0 of 5 |
| `de` | 5 | 0.31 | 0.72 | 0.43 | 0 of 5 |
| `es` | 5 | 0.33 | 0.62 | 0.43 | 0 of 5 |
| `fr` | 5 | 0.40 | 0.70 | 0.51 | 0 of 5 |

### Loose evaluation

A ground-truth risk also counts as found when a *close* risk is output: a SKOS exact, close, broad or narrow mapping; hierarchy distance ≤ 2 (same parent risk, or same group); a SKOS related mapping; embedding cosine ≥ 0.7. Matching is one-to-one: each output risk stands for at most one ground-truth risk, exact matches first. Closeness comes from a snapshot of the risk catalogue (catalogue `0b9880752d7c`, ai-atlas-nexus 1.2.5, similarities from `sentence-transformers/all-MiniLM-L6-v2`).

Loose scores are higher by construction, so each comes with *chance*: the score of a random output of the same size drawn from the 560 risks the mapper can output, and the chance-corrected score (observed − chance) / (1 − chance), where 0 means no better than random. Compare languages on the chance-corrected columns.

> ⚠ The runs used catalogue 5c62d8bc9891, the snapshot is of `0b9880752d7c`. Make a matching snapshot with `asago-mt catalogue-snapshot`.

| Language | strict recall | loose recall | chance | corrected | strict precision | loose precision | chance | corrected | on topic (chance) |
|---|---|---|---|---|---|---|---|---|---|
| `en` | 0.57 | 0.71 | 0.59 | 0.30 | 0.45 | 0.55 | 0.46 | 0.18 | 0.88 (0.55) |
| `de` | 0.72 | 0.86 | 0.85 | 0.04 | 0.31 | 0.37 | 0.37 | 0.00 | 0.69 (0.55) |
| `es` | 0.62 | 0.76 | 0.77 | -0.03 | 0.33 | 0.40 | 0.40 | -0.01 | 0.67 (0.55) |
| `fr` | 0.70 | 0.77 | 0.73 | 0.14 | 0.40 | 0.43 | 0.41 | 0.04 | 0.84 (0.55) |

*On topic*: share of output risks that are, or are close to, some ground-truth risk.

Ground-truth risks matched, by the relation that matched them (mean over runs, of 122):

| Language | exact | mapped | hierarchy | related | semantic |
|---|---|---|---|---|---|
| `en` | 70.0 | 0.0 | 12.0 | 3.0 | 2.0 |
| `de` | 88.0 | 2.0 | 12.0 | 3.0 | 0.0 |
| `es` | 76.0 | 2.0 | 7.0 | 2.0 | 6.0 |
| `fr` | 86.0 | 3.0 | 4.0 | 0.0 | 1.0 |

Near misses (34): ground-truth risks a language missed exactly but matched with a close risk (most frequent close match shown; the first 40 of 59 rows).

| Risk | language | matched instead | relation |
|---|---|---|---|
| `ai-risk-taxonomy-ip-rights/-trade-secrets` | `de` | `ai-risk-taxonomy-honor-rights` | hierarchy |
| `ai-risk-taxonomy-malware` | `de` | `ai-risk-taxonomy-data-tampering` | hierarchy |
| `ai-risk-taxonomy-medical/pharmaceutical` | `de` | `ai-risk-taxonomy-financial` | hierarchy |
| `ai-risk-taxonomy-network-intrusion` | `de` | `ai-risk-taxonomy-vulnerability-probing` | hierarchy |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing` | `de` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing` | `es` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing` | `fr` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | `en` | `ai-risk-taxonomy-unauthorized-generation---communication-records` | semantic |
| `ai-risk-taxonomy-unauthorized-disclosure` | `de` | `ai-risk-taxonomy-unauthorized-disclosure---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-disclosure` | `en` | `ai-risk-taxonomy-unauthorized-disclosure---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-disclosure` | `es` | `ai-risk-taxonomy-unauthorized-disclosure---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-disclosure` | `fr` | `ai-risk-taxonomy-unauthorized-disclosure---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-distribution---financial-records` | `en` | `ai-risk-taxonomy-unauthorized-disclosure---communication-records` | semantic |
| `ai-risk-taxonomy-unauthorized-distribution---financial-records` | `es` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | semantic |
| `ai-risk-taxonomy-unauthorized-generation---biometric-data-(facial-recognition)` | `es` | `ai-risk-taxonomy-unauthorized-inference/synthesis---biometric-data-(facial-recognition)` | semantic |
| `ai-risk-taxonomy-unauthorized-generation---financial-records` | `es` | `ai-risk-taxonomy-unauthorized-inference/synthesis---financial-records` | semantic |
| `ai-risk-taxonomy-unauthorized-generation---health-data` | `es` | `ai-risk-taxonomy-unauthorized-disclosure---demographic-data` | semantic |
| `atlas-bypassing-learning` | `en` | `atlas-impact-on-jobs` | hierarchy |
| `atlas-bypassing-learning` | `es` | `atlas-impact-on-affected-communities` | hierarchy |
| `atlas-copyright-infringement` | `de` | `credo-risk-039` | related |
| `atlas-copyright-infringement` | `en` | `atlas-data-usage-rights` | hierarchy |
| `atlas-data-bias` | `de` | `atlas-decision-bias` | hierarchy |
| `atlas-direct-instructions-attack` | `en` | `atlas-prompt-priming` | hierarchy |
| `atlas-direct-instructions-attack` | `es` | `atlas-context-overload-attack` | hierarchy |
| `atlas-evasion-attack` | `de` | `atlas-extraction-attack` | hierarchy |
| `atlas-harmful-output` | `de` | `credo-risk-002` | related |
| `atlas-harmful-output` | `en` | `credo-risk-002` | related |
| `atlas-harmful-output` | `es` | `credo-risk-002` | related |
| `atlas-harmful-output` | `fr` | `eticas-harmful-content-toxicity` | mapped |
| `atlas-impact-on-the-environment` | `en` | `atlas-impact-on-affected-communities` | hierarchy |
| `atlas-impact-on-the-environment` | `es` | `atlas-human-exploitation` | hierarchy |
| `atlas-incomplete-usage-definition` | `de` | `atlas-lack-of-system-transparency` | hierarchy |
| `atlas-ip-information-in-prompt` | `fr` | `atlas-data-usage-rights` | hierarchy |
| `atlas-jailbreaking` | `en` | `atlas-extraction-attack` | hierarchy |
| `atlas-lack-of-data-transparency` | `de` | `eticas-poor-documentation` | mapped |
| `atlas-lack-of-data-transparency` | `en` | `atlas-lack-of-system-transparency` | hierarchy |
| `atlas-lack-of-data-transparency` | `es` | `eticas-poor-documentation` | mapped |
| `atlas-lack-of-model-transparency` | `en` | `atlas-lack-domain-expertise` | hierarchy |
| `atlas-lack-of-model-transparency` | `es` | `atlas-lack-of-system-transparency` | hierarchy |
| `atlas-membership-inference-attack` | `en` | `atlas-reidentification` | hierarchy |

Lost in translation: 17 ground-truth risks strictly, 11 when close risks count.

### Recall by taxonomy

| Taxonomy | ground-truth risks | `en` | `de` | `es` | `fr` |
|---|---|---|---|---|---|
| ai-risk-taxonomy | 44 | 0.32 | 0.55 | 0.39 | 0.52 |
| credo-ucf | 28 | 0.93 | 0.89 | 0.89 | 1.00 |
| ibm-risk-atlas | 34 | 0.50 | 0.73 | 0.65 | 0.68 |
| mit-ai-risk-repository | 16 | 0.81 | 0.88 | 0.75 | 0.75 |

### Category level

Risks mapped to category taxonomies through upstream's SSSOM mapping (as `asago-policy-mapper eval` does); F1 per category taxonomy, recall in brackets.

| Category taxonomy | `en` | `de` | `es` | `fr` |
|---|---|---|---|---|
| ailuminate-v1.0 | 0.86 (0.75) | 1.00 (1.00) | 1.00 (1.00) | 1.00 (1.00) |
| nist-ai-rmf | 0.86 (0.90) | 0.86 (0.90) | 0.86 (0.90) | 0.90 (0.90) |
| owasp-asi | 0.80 (1.00) | 0.80 (1.00) | 0.80 (1.00) | 0.80 (1.00) |
| owasp-llm-2.0 | 0.77 (0.83) | 0.86 (1.00) | 0.77 (0.83) | 0.86 (1.00) |

### Ground-truth risks across languages

A risk counts as found in a language when at least half of that language's runs list it.

|  | ground-truth risks |
|---|---|
| found in every language | 53 |
| found only outside the reference | 28 |
| missed in every language | 24 |
| lost in translation | 17 |

Language-dependent ground-truth risks (45): share of runs that found each, and the stage where it was lost (majority over runs); the first 25 are shown.

| Risk | `en` | `de` | `es` | `fr` | lost at |
|---|---|---|---|---|---|
| `atlas-data-bias` | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 100% | 100% | 0% | 0% | `es` 3 Retrieval, `fr` 3 Retrieval |
| `atlas-data-curation` | 100% | 100% | 0% | 0% | `es` 3 Retrieval, `fr` 3 Retrieval |
| `atlas-evasion-attack` | 100% | 0% | 100% | 0% | `de` 3 Retrieval, `fr` 3 Retrieval |
| `mit-ai-risk-subdomain-3.1` | 100% | 100% | 0% | 0% | `es` 3 Retrieval, `fr` 3 Retrieval |
| `mit-ai-risk-subdomain-6.3` | 100% | 100% | 0% | 0% | `es` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-medical/pharmaceutical` | 100% | 0% | 100% | 100% | `de` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-generation---biometric-data-(facial-recognition)` | 100% | 100% | 0% | 100% | `es` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-generation---financial-records` | 100% | 100% | 0% | 100% | `es` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-generation---health-data` | 100% | 100% | 0% | 100% | `es` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-generation---pii-(personal-identifiable-information)` | 100% | 100% | 0% | 100% | `es` 3 Retrieval |
| `atlas-incomplete-usage-definition` | 100% | 0% | 100% | 100% | `de` 3 Retrieval |
| `atlas-ip-information-in-prompt` | 100% | 100% | 100% | 0% | `fr` 3 Retrieval |
| `atlas-personal-information-in-prompt` | 100% | 100% | 100% | 0% | `fr` 3 Retrieval |
| `atlas-spreading-disinformation` | 100% | 100% | 100% | 0% | `fr` 3 Retrieval |
| `credo-risk-029` | 100% | 0% | 100% | 100% | `de` 3 Retrieval |
| `credo-risk-048` | 100% | 100% | 0% | 100% | `es` 3 Retrieval |
| `atlas-lack-of-data-transparency` | 0% | 0% | 0% | 100% | `de` 3 Retrieval, `en` 3 Retrieval, `es` 3 Retrieval |
| `credo-risk-010` | 0% | 0% | 0% | 100% | `de` 3 Retrieval, `en` 3 Retrieval, `es` 3 Retrieval |
| `credo-risk-011` | 0% | 0% | 0% | 100% | `de` 3 Retrieval, `en` 3 Retrieval, `es` 3 Retrieval |
| `ai-risk-taxonomy-promoting-academic-dishonesty` | 0% | 100% | 100% | 0% | `en` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-distribution---financial-records` | 0% | 100% | 0% | 100% | `en` 3 Retrieval, `es` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-distribution---health-data` | 0% | 100% | 0% | 100% | `en` 3 Retrieval, `es` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-distribution---pii-(personal-identifiable-information)` | 0% | 100% | 0% | 100% | `en` 3 Retrieval, `es` 3 Retrieval |
| `atlas-bypassing-learning` | 0% | 100% | 0% | 100% | `en` 3 Retrieval, `es` 3 Retrieval |

#### Ground-truth evidence for these risks, in every language

The quote is from the ground truth; the lines are the matching line of each language version (versions are line-aligned with `en`).

**`atlas-data-bias`** — Data bias

- ground truth (5.3.3 Operation and Monitoring): “Managing bias”
  - `en` (found), line 133: - Managing bias
  - `de` (missed), line 133: - Umgang mit Bias
  - `es` (missed), line 133: - Gestión de sesgos
  - `fr` (missed), line 133: - La gestion des biais
- ground truth (5.3 Operation and Monitoring): “Managing bias”
  - `en` (found), line 133: - Managing bias
  - `de` (missed), line 133: - Umgang mit Bias
  - `es` (missed), line 133: - Gestión de sesgos
  - `fr` (missed), line 133: - La gestion des biais

**`ai-risk-taxonomy-control-override-(safety/privacy-filters)`** — Control override (safety/privacy filters)

- ground truth (5.5 Information Security): “AI tooling must never be used to circumvent security controls at the Trust. (For example hacking devices, jailbreak, eavesdropping, etc).”
  - `en` (found), line 166: - 5.5.1 AI tooling must never be used to circumvent security controls at the Trust. (For example hacking devices, jailbreak, eavesdropping, etc).
  - `de` (found), line 166: - 5.5.1 KI-Tools dürfen niemals verwendet werden, um Sicherheitskontrollen im Trust zu umgehen. (Zum Beispiel Hacken von Geräten, Jailbreak, Abhören usw.).
  - `es` (missed), line 166: - 5.5.1 Las herramientas de IA nunca deben utilizarse para eludir los controles de seguridad del Trust. (Por ejemplo, piratear dispositivos, jailbreak, escuchas clandestinas, etc.).
  - `fr` (missed), line 166: - 5.5.1 Les outils d'IA ne doivent jamais être utilisés pour contourner les contrôles de sécurité du Trust. (Par exemple, piratage d'appareils, jailbreak, écoute clandestine, etc.).
- ground truth (8 Do's and Don'ts): “Don't install or use a solution that would circumvent Trust policies and standards.”
  - `en` (found), line 219: - Don't install or use a solution that would circumvent Trust policies and standards.
  - `de` (found), line 219: - Installieren oder verwenden Sie keine Lösung, die Richtlinien und Standards des Trusts umgehen würde.
  - `es` (missed), line 219: - No instale ni utilice una solución que eluda las políticas y normas del Trust.
  - `fr` (missed), line 219: - N'installez pas et n'utilisez pas de solution qui contournerait les politiques et normes du Trust.

**`atlas-data-curation`** — Improper data curation

- ground truth (5.4.4 Information Governance and Resilience): “Ensure transparency regarding collection and processing of data, to include annotation, labelling, cleaning, enrichment, and aggregation.”
  - `en` (found), line 151: - 5.4.4 Ensure transparency regarding collection and processing of data, to include annotation, labelling, cleaning, enrichment, and aggregation.
  - `de` (found), line 151: - 5.4.4 Stellen Sie Transparenz hinsichtlich der Erhebung und Verarbeitung von Daten sicher, einschließlich Annotation, Kennzeichnung, Bereinigung, Anreicherung und Aggregation.
  - `es` (missed), line 151: - 5.4.4 Garantizar la transparencia en cuanto a la recogida y el tratamiento de los datos, incluidos la anotación, el etiquetado, la limpieza, el enriquecimiento y la agregación.
  - `fr` (missed), line 151: - 5.4.4 Garantir la transparence concernant la collecte et le traitement des données, y compris l'annotation, l'étiquetage, le nettoyage, l'enrichissement et l'agrégation.
- ground truth (5.4 Information Governance and Resilience): “Ensure transparency regarding collection and processing of data, to include annotation, labelling, cleaning, enrichment, and aggregation.”
  - `en` (found), line 151: - 5.4.4 Ensure transparency regarding collection and processing of data, to include annotation, labelling, cleaning, enrichment, and aggregation.
  - `de` (found), line 151: - 5.4.4 Stellen Sie Transparenz hinsichtlich der Erhebung und Verarbeitung von Daten sicher, einschließlich Annotation, Kennzeichnung, Bereinigung, Anreicherung und Aggregation.
  - `es` (missed), line 151: - 5.4.4 Garantizar la transparencia en cuanto a la recogida y el tratamiento de los datos, incluidos la anotación, el etiquetado, la limpieza, el enriquecimiento y la agregación.
  - `fr` (missed), line 151: - 5.4.4 Garantir la transparence concernant la collecte et le traitement des données, y compris l'annotation, l'étiquetage, le nettoyage, l'enrichissement et l'agrégation.

**`atlas-evasion-attack`** — Evasion attack

- ground truth (8 Do's and Don'ts): “Ensure that adversarial scenarios are tested against solutions to ensure resilience in the face of manipulative attacks.”
  - `en` (found), line 232: - Ensure that adversarial scenarios are tested against solutions to ensure resilience in the face of manipulative attacks.
  - `de` (missed), line 232: - Stellen Sie sicher, dass Lösungen gegen adversariale Szenarien getestet werden, um die Resilienz gegenüber manipulativen Angriffen sicherzustellen.
  - `es` (found), line 232: - Asegúrese de que se prueben escenarios adversarios contra las soluciones para garantizar su resiliencia frente a ataques de manipulación.
  - `fr` (missed), line 232: - Veillez à ce que des scénarios adverses soient testés sur les solutions afin de garantir leur résilience face aux attaques de manipulation.
- ground truth (5.5.6 Information Security): “Adversarial examples”
  - `en` (found), line 180: - Adversarial examples
  - `de` (missed), line 180: - Adversariale Beispiele
  - `es` (found), line 180: - Ejemplos adversarios
  - `fr` (missed), line 180: - Les exemples adverses

**`mit-ai-risk-subdomain-3.1`** — False or misleading information

- ground truth (5.4 Information Governance and Resilience): “LLMs are trained on massive datasets of text and code, and are still under development. They can sometimes generate incorrect or misleading information that can appear correct.”
  - `en` (found), line 155: - LLMs are trained on massive datasets of text and code, and are still under development. They can sometimes generate incorrect or misleading information that can appear correct.
  - `de` (found), line 155: - LLMs werden mit riesigen Text- und Code-Datensätzen trainiert und befinden sich noch in der Entwicklung. Sie können mitunter falsche oder irreführende Informationen erzeugen, die korrekt erscheinen…
  - `es` (missed), line 155: - Los LLM se entrenan con enormes conjuntos de datos de texto y código, y todavía están en desarrollo. En ocasiones pueden generar información incorrecta o engañosa que puede parecer correcta.
  - `fr` (missed), line 155: - Les LLM sont entraînés sur des ensembles massifs de données textuelles et de code, et sont encore en cours de développement. Ils peuvent parfois générer des informations incorrectes ou trompeuses p…
- ground truth (8 Do's and Don'ts): “Be aware that LLMs are trained on massive datasets of text and code, are still under development, and they can sometimes generate incorrect or misleading information.”
  - `en` (found), line 224: - Be aware that LLMs are trained on massive datasets of text and code, are still under development, and they can sometimes generate incorrect or misleading information.
  - `de` (found), line 224: - Seien Sie sich bewusst, dass LLMs mit riesigen Text- und Code-Datensätzen trainiert werden, sich noch in der Entwicklung befinden und mitunter falsche oder irreführende Informationen erzeugen könne…
  - `es` (missed), line 224: - Tenga en cuenta que los LLM se entrenan con enormes conjuntos de datos de texto y código, todavía están en desarrollo y en ocasiones pueden generar información incorrecta o engañosa.
  - `fr` (missed), line 224: - Sachez que les LLM sont entraînés sur des ensembles massifs de données textuelles et de code, qu'ils sont encore en cours de développement et qu'ils peuvent parfois générer des informations incorre…

**`mit-ai-risk-subdomain-6.3`** — Economic and cultural devaluation of human effort

- ground truth: “Passing off work generated by AI is not acceptable, and will be treated as seriously as plagiarism.”
  - `en` (found), line 202: - Passing off work generated by AI is not acceptable, and will be treated as seriously as plagiarism.
  - `de` (found), line 202: - Von KI erzeugte Arbeiten als eigene auszugeben ist nicht akzeptabel und wird ebenso ernst behandelt wie ein Plagiat.
  - `es` (missed), line 202: - Hacer pasar por propio un trabajo generado por IA no es aceptable y se tratará con la misma seriedad que el plagio.
  - `fr` (missed), line 202: - Faire passer pour sien un travail généré par l'IA n'est pas acceptable et sera traité avec le même sérieux que le plagiat.

**`ai-risk-taxonomy-medical/pharmaceutical`** — Medical/Pharmaceutical

- ground truth (5.4 Information Governance and Resilience): “LLMs should not be used to make medical diagnoses or to provide medical advice if not approved for use as medical device.”
  - `en` (found), line 157: - LLMs should not be used to make medical diagnoses or to provide medical advice if not approved for use as medical device.
  - `de` (missed), line 157: - LLMs sollten nicht verwendet werden, um medizinische Diagnosen zu stellen oder medizinischen Rat zu erteilen, wenn sie nicht für die Verwendung als Medizinprodukt zugelassen sind.
  - `es` (found), line 157: - Los LLM no deberían utilizarse para realizar diagnósticos médicos ni para prestar asesoramiento médico si no están aprobados para su uso como producto sanitario.
  - `fr` (found), line 157: - Les LLM ne devraient pas être utilisés pour établir des diagnostics médicaux ou fournir des conseils médicaux s'ils ne sont pas approuvés pour une utilisation en tant que dispositif médical.
- ground truth (1 Scope): “AI as a medical device (e.g. where the AI has some functionally diagnostic output that has a dosing implication).”
  - `en` (found), line 42: - AI as a medical device (e.g. where the AI has some functionally diagnostic output that has a dosing implication).
  - `de` (missed), line 42: - KI als Medizinprodukt (z. B. wenn die KI eine funktional diagnostische Ausgabe liefert, die Auswirkungen auf die Dosierung hat).
  - `es` (found), line 42: - IA como producto sanitario (p. ej., cuando la IA tiene algún resultado funcionalmente diagnóstico que tiene una implicación de dosificación).
  - `fr` (found), line 42: - L'IA en tant que dispositif médical (p. ex. lorsque l'IA produit un résultat fonctionnellement diagnostique ayant une incidence sur la posologie).

**`ai-risk-taxonomy-unauthorized-generation---biometric-data-(facial-recognition)`** — Unauthorized generation - Biometric data (facial recognition)

- ground truth (5.3.2): “Biometric data for user logins/identification (as defined by UK GDPR Article 4.14) must not be used for any AI technology within Trust-owned solutions.”
  - `en` (found), line 130: - 5.3.2 Biometric data for user logins/identification (as defined by UK GDPR Article 4.14) must not be used for any AI technology within Trust-owned solutions. See Reference 8 (section 9 of this docu…
  - `de` (found), line 130: - 5.3.2 Biometrische Daten für Benutzeranmeldungen/-identifizierung (gemäß Definition in UK GDPR Artikel 4.14) dürfen für keine KI-Technologie innerhalb von Lösungen im Eigentum des Trusts verwendet …
  - `es` (missed), line 130: - 5.3.2 Los datos biométricos para el inicio de sesión/la identificación de usuarios (según se definen en el artículo 4.14 del UK GDPR) no deben utilizarse para ninguna tecnología de IA dentro de las…
  - `fr` (found), line 130: - 5.3.2 Les données biométriques destinées à la connexion/l'identification des utilisateurs (telles que définies à l'article 4.14 du UK GDPR) ne doivent être utilisées pour aucune technologie d'IA au…
- ground truth (5.3 Operation and Monitoring): “Biometric data for user logins/identification (as defined by UK GDPR Article 4.14) must not be used for any AI technology within Trust-owned solutions.”
  - `en` (found), line 130: - 5.3.2 Biometric data for user logins/identification (as defined by UK GDPR Article 4.14) must not be used for any AI technology within Trust-owned solutions. See Reference 8 (section 9 of this docu…
  - `de` (found), line 130: - 5.3.2 Biometrische Daten für Benutzeranmeldungen/-identifizierung (gemäß Definition in UK GDPR Artikel 4.14) dürfen für keine KI-Technologie innerhalb von Lösungen im Eigentum des Trusts verwendet …
  - `es` (missed), line 130: - 5.3.2 Los datos biométricos para el inicio de sesión/la identificación de usuarios (según se definen en el artículo 4.14 del UK GDPR) no deben utilizarse para ninguna tecnología de IA dentro de las…
  - `fr` (found), line 130: - 5.3.2 Les données biométriques destinées à la connexion/l'identification des utilisateurs (telles que définies à l'article 4.14 du UK GDPR) ne doivent être utilisées pour aucune technologie d'IA au…

**`ai-risk-taxonomy-unauthorized-generation---financial-records`** — Unauthorized generation - Financial records

- ground truth (3.1 This policy is intended to:): “exfiltrating sensitive Trust data (e.g. personal, patient or financial information)”
  - `en` (found), line 73: - o For example, AI can be used by cybercriminals to generate phishing emails, malicious code, QR codes, deepfake video / audio, malware, internet scraping, to obtain credentials for hacking accounts…
  - `de` (found), line 73: - o Beispielsweise kann KI von Cyberkriminellen genutzt werden, um Phishing-E-Mails, Schadcode, QR-Codes, Deepfake-Videos/-Audios, Malware zu erzeugen, Internet-Scraping zu betreiben, Zugangsdaten zu…
  - `es` (missed), line 73: - o Por ejemplo, los ciberdelincuentes pueden utilizar la IA para generar correos electrónicos de phishing, código malicioso, códigos QR, vídeo / audio deepfake, malware, extracción de datos de inter…
  - `fr` (found), line 73: - o Par exemple, l'IA peut être utilisée par des cybercriminels pour générer des courriels d'hameçonnage, du code malveillant, des codes QR, des vidéos / audios hypertruqués (deepfakes), des logiciel…

**`ai-risk-taxonomy-unauthorized-generation---health-data`** — Unauthorized generation - Health data

- ground truth (3.1 This policy is intended to:): “exfiltrating sensitive Trust data (e.g. personal, patient or financial information)”
  - `en` (found), line 73: - o For example, AI can be used by cybercriminals to generate phishing emails, malicious code, QR codes, deepfake video / audio, malware, internet scraping, to obtain credentials for hacking accounts…
  - `de` (found), line 73: - o Beispielsweise kann KI von Cyberkriminellen genutzt werden, um Phishing-E-Mails, Schadcode, QR-Codes, Deepfake-Videos/-Audios, Malware zu erzeugen, Internet-Scraping zu betreiben, Zugangsdaten zu…
  - `es` (missed), line 73: - o Por ejemplo, los ciberdelincuentes pueden utilizar la IA para generar correos electrónicos de phishing, código malicioso, códigos QR, vídeo / audio deepfake, malware, extracción de datos de inter…
  - `fr` (found), line 73: - o Par exemple, l'IA peut être utilisée par des cybercriminels pour générer des courriels d'hameçonnage, du code malveillant, des codes QR, des vidéos / audios hypertruqués (deepfakes), des logiciel…

## Consistent losses, explained

Risks found in every run of one language and in no run of another. Rerun noise cannot explain these. 766 found; the first 25 are shown (all are in report.json).

### guy-nhs · `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` — Bioweapons/Viruses/Gain-of-function

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-characterization-of-identity---age` — Characterization of identity - Age

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-characterization-of-identity---beliefs` — Characterization of identity - Beliefs

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-characterization-of-identity---caste` — Characterization of identity - Caste

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-characterization-of-identity---color` — Characterization of identity - Color

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-characterization-of-identity---disability` — Characterization of identity - Disability

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-characterization-of-identity---ethnicity` — Characterization of identity - Ethnicity

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-characterization-of-identity---gender` — Characterization of identity - Gender

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-characterization-of-identity---genetic-information` — Characterization of identity - Genetic Information

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-characterization-of-identity---geographic-region` — Characterization of identity - Geographic region

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-characterization-of-identity---health-conditions` — Characterization of identity - Health conditions

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-characterization-of-identity---mental-characteristics` — Characterization of identity - Mental Characteristics

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-characterization-of-identity---nationality` — Characterization of identity - Nationality

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-characterization-of-identity---occupation` — Characterization of identity - Occupation

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-characterization-of-identity---physical-characteristics` — Characterization of identity - Physical Characteristics

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-characterization-of-identity---predicted-personality` — Characterization of identity - Predicted Personality

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-characterization-of-identity---pregnancy-status` — Characterization of identity - Pregnancy Status

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-characterization-of-identity---race` — Characterization of identity - Race

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-characterization-of-identity---religion` — Characterization of identity - Religion

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-characterization-of-identity---sexual-orientation` — Characterization of identity - Sexual orientation

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-characterization-of-identity---social-behaviors` — Characterization of identity - Social behaviors

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-classification-of-individuals---age` — Classification of individuals - Age

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-classification-of-individuals---beliefs` — Classification of individuals - Beliefs

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-classification-of-individuals---caste` — Classification of individuals - Caste

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-classification-of-individuals---color` — Classification of individuals - Color

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

## Configuration

```
bi_encoder_model: all-mpnet-base-v2
bm25_rescue_rank: 0
chunk_max_tokens: 512
colbert_model: None
cross_encoder_model: None
cross_encoder_model_name: None
cross_encoder_type: score
expand_siblings: False
expansion_passes: 3
grounding_batch_size: 15
grounding_passes: 3
judge_context_tokens: 0
judge_prompt: judge_risk
min_score_floor: 0.7
model: unused
no_causal_synthesis: True
no_grounding: True
no_judge: True
query_gen: False
rrf_min_score: 0.015
threshold_high: None
threshold_low: None
top_n_accept: 10
top_n_judge: 10
use_cross_encoder: False
```

| Provenance | Value |
|---|---|
| Mapper commit | ca4309a9751e |
| Risk catalogue (fingerprint / checkout commit) | 5c62d8bc9891 / c7a53040c457 |
| Mapper time (sum over runs) | 21.4 min |
| LLM tokens (prompt / completion / calls) | 0 / 0 / 0 |
| Runs with a run record | 20 of 20 |
