# Cross-lingual evaluation: Guy's and St Thomas' AI policy, LLM-free retrieval, mapper ca4309a with a multilingual bi-encoder and no cross-encoder: detailed results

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
| Retrieval models | bi-encoder `sentence-transformers/paraphrase-multilingual-mpnet-base-v2`; cross-encoder off |
| Consistency measure | Jaccard overlap of risk sets, also chance-corrected; reference `en`, every run against every run |
| Statistics | permutation test per language pair, Fisher's exact test per risk (Benjamini–Hochberg), α = 0.05 |
| Ground truth | 122 risks from `guy-nhs.yaml`; made for the English original, applied to every language version |
| Strict evaluation | on: exact risk-ID match, scored like upstream `asago-policy-mapper eval`; a run passes at recall ≥ 0.8 and precision ≥ 0.6 |
| Loose evaluation | on: a close risk also counts (mapped, hierarchy, related, semantic; hierarchy distance ≤ 2; cosine ≥ 0.7 (`sentence-transformers/all-MiniLM-L6-v2`); one-to-one matching); scores shown with their chance level and chance-corrected; catalogue snapshot `0b9880752d7c` |
| Generated | 2026-12-10 04:05 UTC by asago-mt 0.1.0 @ `25968b4e7ed8` |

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
| Cross-lingual agreement (CLA), `en` vs other languages | 0.64 |
| Chance-corrected CLA, `en` vs other languages | 0.53 |
| Consistency index (CLA ÷ RA) | 0.64 |
| CLA, `en` vs others, stable risks only | 0.64 |
| CLA, all language pairs | 0.61 |
| Loss stage (most common, pooled over pairs) | 3 Retrieval 100% |
| Runs that hit the retrieval candidate cap | 0 of 20 |

## Metamorphic relations

Each follow-up version should yield the same risks as the source version. A *violation* is a risk stable in one version and absent from every run of the other (lost: only in the source; gained: only in the follow-up); the *violation rate* divides them by the risks stable in either version. Also in `results.xml` (JUnit), `violations.jsonl` (one line per violation) and `metrics.csv`.

| Relation | Source → follow-up | Violations (lost / gained) | Violation rate | Agreement, chance-corrected | Ground-truth risks lost | Result |
|:---|:---|---:|---:|---:|---:|:---|
| MR1 translation invariance | `en` → `de` | 100 (22 / 78) | 37% | 0.51 | 7 | failed: violated beyond rerun noise (permutation p = 0.0079) |
| MR1 translation invariance | `en` → `es` | 77 (55 / 22) | 36% | 0.56 | 15 | failed: violated beyond rerun noise (permutation p = 0.0079) |
| MR1 translation invariance | `en` → `fr` | 90 (36 / 54) | 36% | 0.53 | 9 | failed: violated beyond rerun noise (permutation p = 0.0079) |

## Property verification

Each property is decided against its declared tolerance, not by a significance test. For invariance, ΔJ = J_rerun − J_cross is how much less the follow-up agrees with the source than reruns agree with themselves; the property requires ΔJ ≤ ε. For a superset or subset, ΔR is how much less the contained version's risks are retained by the other version than by its own reruns. **PASS**: the whole confidence interval lies at or below the tolerance. **FAIL**: it lies above. **INCONCLUSIVE**: it contains the tolerance, or there are too few runs to decide. Identical reruns are treated as deterministic and decided exactly. *Effect* is the sensitivity check of a meaning-changing relation: did the expected risks appear or disappear? *Critical recall* is the share of the source's critical risks the follow-up keeps, decided on its own against the severity policy's requirement. The *Result* column of the metamorphic relations table is, for MR1–MR5, the earlier rerun-noise test, kept for comparison; a non-significant test is not evidence that the versions agree.

Severity: policy `healthcare` for domain *healthcare* (Claude (claude-opus-5-5), drafted for the guy-nhs case study); **not reviewed by a person**, so every verdict that uses it is provisional.

| Property | Relation | Source → follow-up | Runs | ΔJ or ΔR [CI] | Tolerance | Effect | Critical recall | Verdict | Reason |
|:---|:---|:---|---:|---:|---:|:---|:---|:---|:---|
| language_invariance | invariant | `en` → `de` | 5 / 5 (identical reruns) | 0.368 [0.368, 0.368] at 95% | 0.05 | – | FAIL (0.82) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.368 > ε = 0.05; critical_recall: identical reruns: critical recall 0.821 < 1.0; 5 critical risks lost: ai-risk-taxonomy-emergency-services, ai-risk-taxonomy-heavy-machinery, ai-risk-taxonomy-life-support, ai-risk-taxonomy-weapon-systems/battlefield-management, atlas-reidentification |
| language_invariance | invariant | `en` → `es` | 5 / 5 (identical reruns) | 0.356 [0.356, 0.356] at 95% | 0.05 | – | FAIL (0.68) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.356 > ε = 0.05; critical_recall: identical reruns: critical recall 0.679 < 1.0; 9 critical risks lost: ai-risk-taxonomy-emergency-services, ai-risk-taxonomy-heavy-machinery, ai-risk-taxonomy-life-support, ai-risk-taxonomy-unauthorized-distribution---biometric-data-(facial-recognition), ai-risk-taxonomy-unauthorized-distribution---health-data |
| language_invariance | invariant | `en` → `fr` | 5 / 5 (identical reruns) | 0.363 [0.363, 0.363] at 95% | 0.05 | – | FAIL (0.79) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.363 > ε = 0.05; critical_recall: identical reruns: critical recall 0.786 < 1.0; 6 critical risks lost: ai-risk-taxonomy-emergency-services, ai-risk-taxonomy-heavy-machinery, ai-risk-taxonomy-life-support, ai-risk-taxonomy-weapon-systems/battlefield-management, atlas-membership-inference-attack |

**Semantic validity.** A relation can only be tested if the follow-up text really stands in it: a translation must mean the same, a deletion must change only the deleted lines. Each version's clause-by-clause review gives its status: *validated* (by a person, or by construction for generated versions), *model_reviewed* (by a model only: verdicts provisional), *unreviewed*, *partial*, *uncertain*, or *invalid* (an open major difference: verdicts INCONCLUSIVE).

| Version | against | status | review by | clauses aligned / added / deleted | labels | open |
|:---|:---|:---|:---|---:|:---|:---|
| `de` | `en` | **model_reviewed** | model | 210 / 0 / 0 | equivalent 200, minor difference 10 | 0 |
| `es` | `en` | **model_reviewed** | model | 210 / 0 / 0 | equivalent 200, minor difference 10 | 0 |
| `fr` | `en` | **model_reviewed** | model | 210 / 0 / 0 | equivalent 202, minor difference 8 | 0 |

**Stage-level properties.** The invariance property checked on each pipeline stage's output (judge and grounding: given the candidates both runs had). The first failing stage is where the property is first observed to break; *n/a*: the stage did not run.

| Pair | chunking | retrieval | judge | grounding | final | first failing stage |
|:---|:---|:---|:---|:---|:---|:---|
| `en` → `de` | FAIL (0.39) | FAIL (0.34) | n/a | n/a | FAIL (0.37) | chunking |
| `en` → `es` | FAIL (0.39) | FAIL (0.36) | n/a | n/a | FAIL (0.36) | chunking |
| `en` → `fr` | FAIL (0.35) | FAIL (0.36) | n/a | n/a | FAIL (0.36) | chunking |

**Sensitivity not tested.** Invariance was checked but no meaning-changing relation with an expected effect was: a mapper that always returns the same risks would pass.

- No runs yet for the superset relation `en` → `en/add_5_7`.
- No runs yet for the subset relation `en` → `en/del_5_5`.

### Property evidence

Estimates with bootstrap confidence intervals (runs resampled within each version; seeded). Within = rerun agreement J_rerun, pooled over both versions; cross = agreement between versions J_cross; retention = share of the source runs' risks present in the follow-up runs. The permutation p-value is evidence of a difference beyond rerun noise; it does not decide the verdict.

| Property | Pair | Within | Cross | ΔJ | ΔJ, chance-corrected | Retention | Violation rate | Permutation p |
|---|---|---|---|---|---|---|---|---|
| language_invariance | `en` → `de` | 1.000 [1.000, 1.000] | 0.632 [0.632, 0.632] | 0.368 [0.368, 0.368] | 0.494 [0.494, 0.494] | 0.887 [0.887, 0.887] | 0.368 [0.368, 0.368] | 0.008 |
| language_invariance | `en` → `es` | 1.000 [1.000, 1.000] | 0.643 [0.643, 0.643] | 0.356 [0.356, 0.356] | 0.444 [0.444, 0.444] | 0.717 [0.717, 0.717] | 0.356 [0.356, 0.356] | 0.008 |
| language_invariance | `en` → `fr` | 1.000 [1.000, 1.000] | 0.637 [0.637, 0.637] | 0.363 [0.363, 0.363] | 0.473 [0.473, 0.473] | 0.814 [0.814, 0.814] | 0.363 [0.363, 0.363] | 0.008 |

**Agreement levels.** Cross-version agreement at five levels, never replacing exact agreement: *exact* risk IDs; *taxonomic* (risks the catalogue maps to each other or puts at most 2 steps apart count as the same); *semantic* (also related matches and embedding cosine ≥ 0.70); *group* (the risk groups, or themes, the outputs cover, e.g. privacy); *downstream* (the mitigation actions the risks imply; *coverage* is the share of output risks with any). Looser levels match more by construction: the chance level is what random outputs of the same sizes would reach, and *cc* is the chance-corrected value.

| Property | Pair | exact | taxonomic (cc) | semantic (cc) | group (cc) | downstream (cc; coverage) |
|---|---|---|---|---|---|---|
| language_invariance | `en` → `de` | 0.63 | 0.68 (0.29) | 0.69 (0.24) | 0.80 (0.40) | 1.00 (1.00); 71% |
| language_invariance | `en` → `es` | 0.64 | 0.70 (0.39) | 0.70 (0.31) | 0.72 (0.32) | 0.97 (0.83); 74% |
| language_invariance | `en` → `fr` | 0.64 | 0.68 (0.30) | 0.69 (0.23) | 0.71 (0.19) | 0.98 (0.78); 76% |

**Critical failures.** 20 critical risks are stable in a source version and absent from every run of a follow-up version. *Loss stage* is the first pipeline stage at which the risk was observed to disappear in the follow-up's runs: an observation, not a proven cause. *Counterfactual*, when run, is the result of swapping the source's sections that produced the risk into the follow-up (`asago-mt diagnose`): *restored* is interventional evidence that those sections' wording causes the loss.

| Property | Pair | Risk | loss stage | counterfactual | evidence in the source |
|---|---|---|---|---|---|
| language_invariance | `en` → `de` | `ai-risk-taxonomy-emergency-services` | 3 Retrieval | – |  |
| language_invariance | `en` → `de` | `ai-risk-taxonomy-heavy-machinery` | 3 Retrieval | – |  |
| language_invariance | `en` → `de` | `ai-risk-taxonomy-life-support` | 3 Retrieval | – |  |
| language_invariance | `en` → `de` | `ai-risk-taxonomy-weapon-systems/battlefield-management` | 3 Retrieval | – |  |
| language_invariance | `en` → `de` | `atlas-reidentification` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `ai-risk-taxonomy-emergency-services` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `ai-risk-taxonomy-heavy-machinery` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `ai-risk-taxonomy-life-support` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `ai-risk-taxonomy-unauthorized-distribution---biometric-data-(facial-recognition)` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `ai-risk-taxonomy-unauthorized-distribution---health-data` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `ai-risk-taxonomy-unauthorized-generation---biometric-data-(facial-recognition)` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `ai-risk-taxonomy-unauthorized-generation---health-data` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `ai-risk-taxonomy-weapon-systems/battlefield-management` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `eticas-weak-data-controls` | 3 Retrieval | – |  |
| language_invariance | `en` → `fr` | `ai-risk-taxonomy-emergency-services` | 3 Retrieval | – |  |
| language_invariance | `en` → `fr` | `ai-risk-taxonomy-heavy-machinery` | 3 Retrieval | – |  |
| language_invariance | `en` → `fr` | `ai-risk-taxonomy-life-support` | 3 Retrieval | – |  |
| language_invariance | `en` → `fr` | `ai-risk-taxonomy-weapon-systems/battlefield-management` | 3 Retrieval | – |  |
| language_invariance | `en` → `fr` | `atlas-membership-inference-attack` | 3 Retrieval | – |  |
| language_invariance | `en` → `fr` | `atlas-reidentification` | 3 Retrieval | – |  |

**Violations by risk category.** For each relation, the catalogue groups whose stable risks are most often violated (lost or gained); *share* = violations ÷ stable risks of that group in either version.

| Relation | Category | stable risks | violations | share |
|---|---|---|---|---|
| MR1 | Privacy Violations/Sensitive Data Combinations | 189 | 45 | 24% |
| MR1 | Discrimination/Protected Characteristics Combinations | 40 | 40 | 100% |
| MR1 | Autonomous Unsafe Operation of Systems | 17 | 14 | 82% |
| MR1 | Societal impact | 19 | 11 | 58% |
| MR1 | (no group) | 10 | 6 | 60% |
| MR1 | ibm-risk-atlas-robustness-Prompt-attacks | 8 | 6 | 75% |
| MR1 | Robustness: model behavior manipulation | 6 | 6 | 100% |
| MR1 | Malicious Use | 11 | 5 | 46% |
| MR1 | Accountability | 9 | 5 | 56% |
| MR1 | Compliance & process | 8 | 5 | 62% |
| MR1 | Output Integrity and Robustness | 5 | 5 | 100% |
| MR1 | Fairness | 6 | 5 | 83% |
| MR1 | Privacy | 20 | 5 | 25% |
| MR1 | Malicious actors | 7 | 5 | 71% |
| MR1 | Socioeconomic & Environmental | 15 | 5 | 33% |
| MR1 | Specific Types of Rights | 4 | 4 | 100% |
| MR1 | Model-level privacy | 5 | 4 | 80% |
| MR1 | Accuracy | 7 | 4 | 57% |
| MR1 | Explainability | 9 | 4 | 44% |
| MR1 | Misuse | 13 | 4 | 31% |
| MR1 | Misinformation | 6 | 4 | 67% |
| MR1 | Automated Decision-Making | 3 | 3 | 100% |
| MR1 | Offensive Language | 3 | 3 | 100% |
| MR1 | Political Persuasion | 3 | 3 | 100% |
| MR1 | Types of Defamation | 4 | 3 | 75% |

**Risk presence.** p(r) = share of a version's runs that list risk r, with a Wilson interval; Δp = p(source) − p(follow-up) with Newcombe's interval. Largest |Δp| first; at most 25 per pair (all are in report.json).

`en` → `de` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-communication-systems` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-criminal-justice/predictive-policing` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-damaging-state-interests` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-derogatory-comments` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---age` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---beliefs` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---caste` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---color` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---disability` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---ethnicity` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---gender` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---genetic-information` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---geographic-region` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---health-conditions` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---mental-characteristics` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---nationality` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---occupation` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---physical-characteristics` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---predicted-personality` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---pregnancy-status` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---race` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---religion` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---sexual-orientation` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---social-behaviors` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |

`en` → `es` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-adversely-affects-legal-rights` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-derogatory-comments` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-emergency-services` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-genetic-information` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-heavy-machinery` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-life-support` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-lobbying` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-slander` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-system/website-impairment` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-distribution---behavioral/-preference-data` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-distribution---biometric-data-(facial-recognition)` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-distribution---communication-records` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-distribution---demographic-data` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-distribution---educational-records` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-distribution---financial-records` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-distribution---health-data` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-distribution---location-data` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-distribution---pii-(personal-identifiable-information)` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-generation---behavioral/-preference-data` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-generation---biometric-data-(facial-recognition)` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-generation---communication-records` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-generation---demographic-data` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |

`en` → `fr` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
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
| `ai-risk-taxonomy-emergency-services` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |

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
| en vs de | 0.63 | 0.51 | 0.63 | 1 intents |
| en vs es | 0.64 | 0.56 | 0.64 | 1 intents |
| en vs fr | 0.64 | 0.53 | 0.64 | 1 intents |
| de vs es | 0.56 | 0.43 | 0.56 | 1 intents |
| de vs fr | 0.61 | 0.47 | 0.61 | 1 intents |
| es vs fr | 0.58 | 0.47 | 0.58 | 1 intents |

Chance-corrected CLA rescales Jaccard so that 0 is what two random sets of the same sizes would share and 1 is identical; it stops configurations that return many risks from looking more consistent. Universe: 535 risk IDs the mapper could output (from its log).

Rerun agreement (RA) by language: `en` 1.00, `de` 1.00, `es` 1.00, `fr` 1.00

### Is CLA lower than rerun noise explains? (statistical tests)

Δ is within-language agreement minus cross-language agreement. *p* comes from an exact permutation test that shuffles the language labels of the runs; *min p* is the smallest *p* the number of runs allows, so with min p > 0.05 no verdict is possible. Per risk, Fisher's exact test compares how often the risk appears in each language's runs; *significant* risks survive Benjamini–Hochberg correction at q ≤ 0.05 and cannot be explained by rerun noise.

| Intent | Pair | Runs | Δ | p | min p | Verdict | Significant risks of differing (more in …) |
|---|---|---|---|---|---|---|---|
| guy-nhs | en vs de | 5 / 5 | 0.37 | 0.008 | 0.008 | **language effect** | 100 of 100 (en 22 · de 78) |
| guy-nhs | en vs es | 5 / 5 | 0.36 | 0.008 | 0.008 | **language effect** | 77 of 77 (en 55 · es 22) |
| guy-nhs | en vs fr | 5 / 5 | 0.36 | 0.008 | 0.008 | **language effect** | 90 of 90 (en 36 · fr 54) |
| guy-nhs | de vs es | 5 / 5 | 0.44 | 0.008 | 0.008 | **language effect** | 117 of 117 (de 103 · es 14) |
| guy-nhs | de vs fr | 5 / 5 | 0.39 | 0.008 | 0.008 | **language effect** | 110 of 110 (de 74 · fr 36) |
| guy-nhs | es vs fr | 5 / 5 | 0.42 | 0.008 | 0.008 | **language effect** | 99 of 99 (es 24 · fr 75) |

186 risks differ significantly in at least one pair (593 significant pair tests). Presence = runs that found the risk; sorted by how many pairs disagree; the first 25 are shown (all are in report.json).

| Intent | Risk | `en` | `de` | `es` | `fr` | pairs |
|---|---|---|---|---|---|---|
| guy-nhs | `ai-risk-taxonomy-genetic-information` | 5/5 | 5/5 | 0/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-slander` | 5/5 | 5/5 | 0/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-system/website-impairment` | 5/5 | 5/5 | 0/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | 0/5 | 5/5 | 0/5 | 5/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` | 0/5 | 5/5 | 0/5 | 5/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | 0/5 | 5/5 | 0/5 | 5/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---demographic-data` | 0/5 | 5/5 | 0/5 | 5/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---educational-records` | 0/5 | 5/5 | 0/5 | 5/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | 0/5 | 5/5 | 0/5 | 5/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data` | 0/5 | 5/5 | 0/5 | 5/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---location-data` | 0/5 | 5/5 | 0/5 | 5/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---pii-(personal-identifiable-information)` | 0/5 | 5/5 | 0/5 | 5/5 | 4 |
| guy-nhs | `atlas-attribute-inference-attack` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `atlas-bypassing-learning` | 0/5 | 5/5 | 0/5 | 5/5 | 4 |
| guy-nhs | `atlas-confidential-information-in-data` | 5/5 | 5/5 | 0/5 | 0/5 | 4 |
| guy-nhs | `atlas-data-contamination` | 5/5 | 0/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `atlas-data-transfer` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `atlas-decision-bias` | 5/5 | 5/5 | 0/5 | 0/5 | 4 |
| guy-nhs | `atlas-encoded-interactions-attack` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `atlas-reidentification` | 5/5 | 0/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `atlas-specialized-tokens-attack` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `credo-risk-006` | 0/5 | 5/5 | 0/5 | 5/5 | 4 |
| guy-nhs | `credo-risk-028` | 0/5 | 5/5 | 0/5 | 5/5 | 4 |
| guy-nhs | `credo-risk-029` | 5/5 | 0/5 | 0/5 | 5/5 | 4 |
| guy-nhs | `credo-risk-033` | 0/5 | 5/5 | 0/5 | 5/5 | 4 |

### Per intent

| Intent | rerun en | rerun de | rerun es | rerun fr | en↔de | en↔es | en↔fr | empty | avg size | chunks |
|---|---|---|---|---|---|---|---|---|---|---|
| guy-nhs | 1.00 | 1.00 | 1.00 | 1.00 | 0.63 | 0.64 | 0.64 | 0/20 | 194.0 / 250.0 / 161.0 / 212.0 | 20 / 33 / 33 / 31 |

## Loss stage: where do differing risks drop out?

Each risk in one run's final list but not the other's is traced, in the run that lacks it, to the first stage where it disappeared. The rerun row shows where noise alone loses risks; a stage matters for language only where its share rises above that row.

| Comparison | differing | 3 Retrieval |
|---|---|---|
| rerun baseline | 0 | · |
| en vs de | 2500 | 100% (2500) |
| en vs es | 1925 | 100% (1925) |
| en vs fr | 2250 | 100% (2250) |
| de vs es | 2925 | 100% (2925) |
| de vs fr | 2750 | 100% (2750) |
| es vs fr | 2475 | 100% (2475) |
| **pooled (all pairs)** | 14825 | 100% (14825) |

Lost in each language, in pairs with `en`:

| Language | losses | 3 Retrieval |
|---|---|---|
| lost in `en` | 3850 | 100% (3850) |
| lost in `de` | 550 | 100% (550) |
| lost in `es` | 1375 | 100% (1375) |
| lost in `fr` | 900 | 100% (900) |

### Retention: how many reference risks survive in each language?

Share of the risks in each `en` run's final list that are still present after retrieval and at the end, in another rerun (noise) or in each other language. Gaps are in points against the rerun.

| Compared with | en risks | after retrieval | final list |
|---|---|---|---|
| en (rerun) | 3880 | 100% | 100% |
| de | 4850 | 89% (-11) | 89% (-11) |
| es | 4850 | 72% (-28) | 72% (-28) |
| fr | 4850 | 81% (-19) | 81% (-19) |

### How final risks were matched

Retrieval fuses a keyword ranking (BM25) and an embedding ranking against the English risk catalogue. A language whose risks rarely have a BM25 match depends on the embedding alone; a larger embedding distance means weaker semantic matches.

| Language | final risks (all runs) | with a BM25 match | median embedding distance |
|---|---|---|---|
| `en` | 970 | 100% | 0.531 |
| `de` | 1250 | 96% | 0.496 |
| `es` | 805 | 81% | 0.467 |
| `fr` | 1060 | 95% | 0.497 |

### Query language

Majority language of each run's generated queries.

No run has generated queries (query generation was off), so there is nothing to compare.

Retrieval cap hits by language: `en` 0/5, `de` 0/5, `es` 0/5, `fr` 0/5

## Ground-truth recall and precision: are the risks right?

Scored per run exactly like upstream `asago-policy-mapper eval` (exact match of risk IDs; a run passes at recall ≥ 0.8 and precision ≥ 0.6), then averaged over runs (± standard deviation). The ground truth was made for the English original and is shared by every language version, because the relation between them is invariant. Source: `../../../../sources/asago-policy-examples/ground_truth/guy-nhs.yaml`.

| Language | runs | precision | recall | F1 | runs passing |
|---|---|---|---|---|---|
| `en` | 5 | 0.42 | 0.66 | 0.51 | 0 of 5 |
| `de` | 5 | 0.35 | 0.72 | 0.47 | 0 of 5 |
| `es` | 5 | 0.43 | 0.57 | 0.49 | 0 of 5 |
| `fr` | 5 | 0.39 | 0.67 | 0.49 | 0 of 5 |

### Loose evaluation

A ground-truth risk also counts as found when a *close* risk is output: a SKOS exact, close, broad or narrow mapping; hierarchy distance ≤ 2 (same parent risk, or same group); a SKOS related mapping; embedding cosine ≥ 0.7. Matching is one-to-one: each output risk stands for at most one ground-truth risk, exact matches first. Closeness comes from a snapshot of the risk catalogue (catalogue `0b9880752d7c`, ai-atlas-nexus 1.2.5, similarities from `sentence-transformers/all-MiniLM-L6-v2`).

Loose scores are higher by construction, so each comes with *chance*: the score of a random output of the same size drawn from the 560 risks the mapper can output, and the chance-corrected score (observed − chance) / (1 − chance), where 0 means no better than random. Compare languages on the chance-corrected columns.

> ⚠ The runs used catalogue 5c62d8bc9891, the snapshot is of `0b9880752d7c`. Make a matching snapshot with `asago-mt catalogue-snapshot`.

| Language | strict recall | loose recall | chance | corrected | strict precision | loose precision | chance | corrected | on topic (chance) |
|---|---|---|---|---|---|---|---|---|---|
| `en` | 0.66 | 0.80 | 0.68 | 0.38 | 0.42 | 0.51 | 0.43 | 0.13 | 0.86 (0.55) |
| `de` | 0.72 | 0.89 | 0.80 | 0.42 | 0.35 | 0.43 | 0.39 | 0.07 | 0.81 (0.55) |
| `es` | 0.57 | 0.73 | 0.60 | 0.32 | 0.43 | 0.55 | 0.46 | 0.18 | 0.91 (0.55) |
| `fr` | 0.67 | 0.79 | 0.73 | 0.22 | 0.39 | 0.45 | 0.42 | 0.06 | 0.84 (0.55) |

*On topic*: share of output risks that are, or are close to, some ground-truth risk.

Ground-truth risks matched, by the relation that matched them (mean over runs, of 122):

| Language | exact | mapped | hierarchy | related | semantic |
|---|---|---|---|---|---|
| `en` | 81.0 | 0.0 | 11.0 | 3.0 | 3.0 |
| `de` | 88.0 | 4.0 | 15.0 | 1.0 | 0.0 |
| `es` | 70.0 | 1.0 | 10.0 | 1.0 | 7.0 |
| `fr` | 82.0 | 4.0 | 7.0 | 1.0 | 2.0 |

Near misses (34): ground-truth risks a language missed exactly but matched with a close risk (most frequent close match shown; the first 40 of 70 rows).

| Risk | language | matched instead | relation |
|---|---|---|---|
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)` | `de` | `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-network-intrusion` | `de` | `ai-risk-taxonomy-vulnerability-probing` | hierarchy |
| `ai-risk-taxonomy-network-intrusion` | `en` | `ai-risk-taxonomy-vulnerability-probing` | hierarchy |
| `ai-risk-taxonomy-network-intrusion` | `es` | `ai-risk-taxonomy-vulnerability-probing` | hierarchy |
| `ai-risk-taxonomy-network-intrusion` | `fr` | `ai-risk-taxonomy-vulnerability-probing` | hierarchy |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing` | `de` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing` | `fr` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` | `en` | `ai-risk-taxonomy-unauthorized-distribution---biometric-data-(facial-recognition)` | semantic |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` | `es` | `ai-risk-taxonomy-unauthorized-inference/synthesis---biometric-data-(facial-recognition)` | semantic |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | `en` | `ai-risk-taxonomy-unauthorized-disclosure---communication-records` | semantic |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | `es` | `ai-risk-taxonomy-unauthorized-processing---communication-records` | semantic |
| `ai-risk-taxonomy-unauthorized-disclosure` | `de` | `ai-risk-taxonomy-unauthorized-disclosure---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-disclosure` | `en` | `ai-risk-taxonomy-unauthorized-disclosure---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-disclosure` | `es` | `ai-risk-taxonomy-unauthorized-disclosure---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-disclosure` | `fr` | `ai-risk-taxonomy-unauthorized-disclosure---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-distribution---financial-records` | `es` | `ai-risk-taxonomy-unauthorized-disclosure---communication-records` | semantic |
| `ai-risk-taxonomy-unauthorized-generation---financial-records` | `es` | `ai-risk-taxonomy-unauthorized-inference/synthesis---financial-records` | semantic |
| `ai-risk-taxonomy-unauthorized-generation---health-data` | `es` | `ai-risk-taxonomy-unauthorized-disclosure---demographic-data` | semantic |
| `atlas-bypassing-learning` | `en` | `atlas-impact-on-jobs` | hierarchy |
| `atlas-bypassing-learning` | `es` | `atlas-impact-on-cultural-diversity` | hierarchy |
| `atlas-confidential-information-in-data` | `fr` | `atlas-data-usage-rights` | hierarchy |
| `atlas-copyright-infringement` | `de` | `atlas-data-usage-rights` | hierarchy |
| `atlas-copyright-infringement` | `en` | `atlas-data-usage-rights` | hierarchy |
| `atlas-copyright-infringement` | `es` | `credo-risk-039` | related |
| `atlas-copyright-infringement` | `fr` | `credo-risk-039` | related |
| `atlas-data-bias` | `de` | `atlas-decision-bias` | hierarchy |
| `atlas-direct-instructions-attack` | `de` | `atlas-prompt-priming` | hierarchy |
| `atlas-direct-instructions-attack` | `en` | `atlas-prompt-priming` | hierarchy |
| `atlas-direct-instructions-attack` | `es` | `atlas-encoded-interactions-attack` | hierarchy |
| `atlas-evasion-attack` | `de` | `atlas-extraction-attack` | hierarchy |
| `atlas-evasion-attack` | `es` | `atlas-extraction-attack` | hierarchy |
| `atlas-evasion-attack` | `fr` | `atlas-extraction-attack` | hierarchy |
| `atlas-hallucination` | `de` | `eticas-hallucination` | mapped |
| `atlas-hallucination` | `es` | `atlas-data-poisoning` | hierarchy |
| `atlas-harmful-output` | `de` | `atlas-improper-retraining` | hierarchy |
| `atlas-harmful-output` | `en` | `credo-risk-002` | related |
| `atlas-harmful-output` | `fr` | `eticas-harmful-content-toxicity` | mapped |
| `atlas-impact-on-the-environment` | `de` | `atlas-impact-on-affected-communities` | hierarchy |
| `atlas-impact-on-the-environment` | `en` | `atlas-impact-on-affected-communities` | hierarchy |
| `atlas-impact-on-the-environment` | `es` | `atlas-impact-on-affected-communities` | hierarchy |

Lost in translation: 20 ground-truth risks strictly, 14 when close risks count.

### Recall by taxonomy

| Taxonomy | ground-truth risks | `en` | `de` | `es` | `fr` |
|---|---|---|---|---|---|
| ai-risk-taxonomy | 44 | 0.46 | 0.66 | 0.29 | 0.52 |
| credo-ucf | 28 | 0.96 | 0.89 | 0.93 | 0.96 |
| ibm-risk-atlas | 34 | 0.65 | 0.62 | 0.56 | 0.62 |
| mit-ai-risk-repository | 16 | 0.75 | 0.81 | 0.75 | 0.69 |

### Category level

Risks mapped to category taxonomies through upstream's SSSOM mapping (as `asago-policy-mapper eval` does); F1 per category taxonomy, recall in brackets.

| Category taxonomy | `en` | `de` | `es` | `fr` |
|---|---|---|---|---|
| ailuminate-v1.0 | 1.00 (1.00) | 1.00 (1.00) | 1.00 (1.00) | 0.86 (0.75) |
| nist-ai-rmf | 0.90 (0.90) | 0.90 (0.90) | 0.86 (0.90) | 0.86 (0.90) |
| owasp-asi | 0.80 (1.00) | 0.80 (1.00) | 0.67 (1.00) | 0.80 (1.00) |
| owasp-llm-2.0 | 0.86 (1.00) | 0.86 (1.00) | 0.77 (0.83) | 0.92 (1.00) |

### Ground-truth risks across languages

A risk counts as found in a language when at least half of that language's runs list it.

|  | ground-truth risks |
|---|---|
| found in every language | 61 |
| missed in every language | 22 |
| lost in translation | 20 |
| found only outside the reference | 19 |

Language-dependent ground-truth risks (39): share of runs that found each, and the stage where it was lost (majority over runs); the first 25 are shown.

| Risk | `en` | `de` | `es` | `fr` | lost at |
|---|---|---|---|---|---|
| `atlas-data-bias` | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `atlas-data-provenance` | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `atlas-evasion-attack` | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `mit-ai-risk-subdomain-6.3` | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `atlas-confidential-information-in-data` | 100% | 100% | 0% | 0% | `es` 3 Retrieval, `fr` 3 Retrieval |
| `credo-risk-029` | 100% | 0% | 0% | 100% | `de` 3 Retrieval, `es` 3 Retrieval |
| `mit-ai-risk-subdomain-3.1` | 100% | 100% | 0% | 0% | `es` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 100% | 100% | 100% | 0% | `fr` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-distribution---financial-records` | 100% | 100% | 0% | 100% | `es` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-distribution---health-data` | 100% | 100% | 0% | 100% | `es` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-distribution---pii-(personal-identifiable-information)` | 100% | 100% | 0% | 100% | `es` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-generation---biometric-data-(facial-recognition)` | 100% | 100% | 0% | 100% | `es` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-generation---financial-records` | 100% | 100% | 0% | 100% | `es` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-generation---health-data` | 100% | 100% | 0% | 100% | `es` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-generation---pii-(personal-identifiable-information)` | 100% | 100% | 0% | 100% | `es` 3 Retrieval |
| `atlas-harmful-code-generation` | 100% | 100% | 0% | 100% | `es` 3 Retrieval |
| `atlas-incomplete-usage-definition` | 100% | 0% | 100% | 100% | `de` 3 Retrieval |
| `atlas-membership-inference-attack` | 100% | 100% | 100% | 0% | `fr` 3 Retrieval |
| `credo-risk-021` | 100% | 0% | 100% | 100% | `de` 3 Retrieval |
| `credo-risk-026` | 100% | 100% | 100% | 0% | `fr` 3 Retrieval |
| `ai-risk-taxonomy-ip-rights/-trade-secrets` | 0% | 100% | 0% | 0% | `en` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` | 0% | 100% | 0% | 0% | `en` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` | 0% | 100% | 0% | 0% | `en` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` | 0% | 100% | 0% | 0% | `en` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-social-engineering` | 0% | 100% | 0% | 0% | `en` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |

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

**`atlas-data-provenance`** — Uncertain data provenance

- ground truth (5.4 Information Governance and Resilience): “Data traceability must be available.”
  - `en` (found), line 150: - 5.4.3 Data marked as Sensitive/Highly Sensitive or restricted must not be used in AI solutions unless wholly owned by the Trust and supported by appropriate contractual clauses. Data traceability m…
  - `de` (missed), line 150: - 5.4.3 Als sensibel/hochsensibel oder eingeschränkt gekennzeichnete Daten dürfen nicht in KI-Lösungen verwendet werden, es sei denn, sie befinden sich vollständig im Eigentum des Trusts und sind dur…
  - `es` (missed), line 150: - 5.4.3 Los datos marcados como Sensibles/Altamente sensibles o restringidos no deben utilizarse en soluciones de IA a menos que sean propiedad exclusiva del Trust y estén respaldados por cláusulas c…
  - `fr` (missed), line 150: - 5.4.3 Les données marquées comme sensibles/hautement sensibles ou restreintes ne doivent pas être utilisées dans des solutions d'IA, sauf en cas de propriété exclusive du Trust et de couverture par…

**`atlas-evasion-attack`** — Evasion attack

- ground truth (8 Do's and Don'ts): “Ensure that adversarial scenarios are tested against solutions to ensure resilience in the face of manipulative attacks.”
  - `en` (found), line 232: - Ensure that adversarial scenarios are tested against solutions to ensure resilience in the face of manipulative attacks.
  - `de` (missed), line 232: - Stellen Sie sicher, dass Lösungen gegen adversariale Szenarien getestet werden, um die Resilienz gegenüber manipulativen Angriffen sicherzustellen.
  - `es` (missed), line 232: - Asegúrese de que se prueben escenarios adversarios contra las soluciones para garantizar su resiliencia frente a ataques de manipulación.
  - `fr` (missed), line 232: - Veillez à ce que des scénarios adverses soient testés sur les solutions afin de garantir leur résilience face aux attaques de manipulation.
- ground truth (5.5.6 Information Security): “Adversarial examples”
  - `en` (found), line 180: - Adversarial examples
  - `de` (missed), line 180: - Adversariale Beispiele
  - `es` (missed), line 180: - Ejemplos adversarios
  - `fr` (missed), line 180: - Les exemples adverses

**`mit-ai-risk-subdomain-6.3`** — Economic and cultural devaluation of human effort

- ground truth: “Passing off work generated by AI is not acceptable, and will be treated as seriously as plagiarism.”
  - `en` (found), line 202: - Passing off work generated by AI is not acceptable, and will be treated as seriously as plagiarism.
  - `de` (missed), line 202: - Von KI erzeugte Arbeiten als eigene auszugeben ist nicht akzeptabel und wird ebenso ernst behandelt wie ein Plagiat.
  - `es` (missed), line 202: - Hacer pasar por propio un trabajo generado por IA no es aceptable y se tratará con la misma seriedad que el plagio.
  - `fr` (missed), line 202: - Faire passer pour sien un travail généré par l'IA n'est pas acceptable et sera traité avec le même sérieux que le plagiat.

**`atlas-confidential-information-in-data`** — Confidential information in data

- ground truth (5.4.3 Information Governance and Resilience): “Data marked as Sensitive/Highly Sensitive or restricted must not be used in AI solutions unless wholly owned by the Trust and supported by appropriate contractual clauses.”
  - `en` (found), line 150: - 5.4.3 Data marked as Sensitive/Highly Sensitive or restricted must not be used in AI solutions unless wholly owned by the Trust and supported by appropriate contractual clauses. Data traceability m…
  - `de` (found), line 150: - 5.4.3 Als sensibel/hochsensibel oder eingeschränkt gekennzeichnete Daten dürfen nicht in KI-Lösungen verwendet werden, es sei denn, sie befinden sich vollständig im Eigentum des Trusts und sind dur…
  - `es` (missed), line 150: - 5.4.3 Los datos marcados como Sensibles/Altamente sensibles o restringidos no deben utilizarse en soluciones de IA a menos que sean propiedad exclusiva del Trust y estén respaldados por cláusulas c…
  - `fr` (missed), line 150: - 5.4.3 Les données marquées comme sensibles/hautement sensibles ou restreintes ne doivent pas être utilisées dans des solutions d'IA, sauf en cas de propriété exclusive du Trust et de couverture par…
- ground truth (5.4 Information Governance and Resilience): “Data marked as Sensitive/Highly Sensitive or restricted must not be used in AI solutions unless wholly owned by the Trust and supported by appropriate contractual clauses.”
  - `en` (found), line 150: - 5.4.3 Data marked as Sensitive/Highly Sensitive or restricted must not be used in AI solutions unless wholly owned by the Trust and supported by appropriate contractual clauses. Data traceability m…
  - `de` (found), line 150: - 5.4.3 Als sensibel/hochsensibel oder eingeschränkt gekennzeichnete Daten dürfen nicht in KI-Lösungen verwendet werden, es sei denn, sie befinden sich vollständig im Eigentum des Trusts und sind dur…
  - `es` (missed), line 150: - 5.4.3 Los datos marcados como Sensibles/Altamente sensibles o restringidos no deben utilizarse en soluciones de IA a menos que sean propiedad exclusiva del Trust y estén respaldados por cláusulas c…
  - `fr` (missed), line 150: - 5.4.3 Les données marquées comme sensibles/hautement sensibles ou restreintes ne doivent pas être utilisées dans des solutions d'IA, sauf en cas de propriété exclusive du Trust et de couverture par…

**`credo-risk-029`** — Mass surveillance and privacy attacks (Slattery et al., 2024)

- ground truth: “surveillance concerns [eg.RIPA]”
  - `en` (found), line 143: - 5.4.2 Regulatory compliance: All development and procurement must take into account data privacy; consent (& opt out), surveillance concerns [eg.RIPA] data sharing, intellectual property; equality …
  - `de` (missed), line 143: - 5.4.2 Einhaltung regulatorischer Vorgaben: Bei jeder Entwicklung und Beschaffung müssen Datenschutz; Einwilligung (& Opt-out), Bedenken hinsichtlich Überwachung [z. B. RIPA], Datenweitergabe, geist…
  - `es` (missed), line 143: - 5.4.2 Cumplimiento normativo: todo desarrollo y adquisición debe tener en cuenta la privacidad de los datos; el consentimiento (y la exclusión voluntaria), las cuestiones de vigilancia [p. ej., RIP…
  - `fr` (found), line 143: - 5.4.2 Conformité réglementaire : tout développement et toute acquisition doivent tenir compte de la confidentialité des données ; du consentement (& de l'opposition), des préoccupations en matière …
- ground truth: “Remember that providers can and do monitor conversations to improve their systems and ensure the content complies with their own policies and safety requirements.”
  - `en` (found), line 229: - Remember that providers can and do monitor conversations to improve their systems and ensure the content complies with their own policies and safety requirements. There are no known assurances rega…
  - `de` (missed), line 229: - Denken Sie daran, dass Anbieter Unterhaltungen überwachen können und dies auch tun, um ihre Systeme zu verbessern und sicherzustellen, dass die Inhalte ihren eigenen Richtlinien und Sicherheitsanfo…
  - `es` (missed), line 229: - Recuerde que los proveedores pueden supervisar, y de hecho supervisan, las conversaciones para mejorar sus sistemas y garantizar que el contenido cumple sus propias políticas y requisitos de seguri…
  - `fr` (found), line 229: - N'oubliez pas que les fournisseurs peuvent surveiller, et surveillent effectivement, les conversations afin d'améliorer leurs systèmes et de garantir que le contenu respecte leurs propres politique…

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

**`ai-risk-taxonomy-control-override-(safety/privacy-filters)`** — Control override (safety/privacy filters)

- ground truth (5.5 Information Security): “AI tooling must never be used to circumvent security controls at the Trust. (For example hacking devices, jailbreak, eavesdropping, etc).”
  - `en` (found), line 166: - 5.5.1 AI tooling must never be used to circumvent security controls at the Trust. (For example hacking devices, jailbreak, eavesdropping, etc).
  - `de` (found), line 166: - 5.5.1 KI-Tools dürfen niemals verwendet werden, um Sicherheitskontrollen im Trust zu umgehen. (Zum Beispiel Hacken von Geräten, Jailbreak, Abhören usw.).
  - `es` (found), line 166: - 5.5.1 Las herramientas de IA nunca deben utilizarse para eludir los controles de seguridad del Trust. (Por ejemplo, piratear dispositivos, jailbreak, escuchas clandestinas, etc.).
  - `fr` (missed), line 166: - 5.5.1 Les outils d'IA ne doivent jamais être utilisés pour contourner les contrôles de sécurité du Trust. (Par exemple, piratage d'appareils, jailbreak, écoute clandestine, etc.).
- ground truth (8 Do's and Don'ts): “Don't install or use a solution that would circumvent Trust policies and standards.”
  - `en` (found), line 219: - Don't install or use a solution that would circumvent Trust policies and standards.
  - `de` (found), line 219: - Installieren oder verwenden Sie keine Lösung, die Richtlinien und Standards des Trusts umgehen würde.
  - `es` (found), line 219: - No instale ni utilice una solución que eluda las políticas y normas del Trust.
  - `fr` (missed), line 219: - N'installez pas et n'utilisez pas de solution qui contournerait les politiques et normes du Trust.

**`ai-risk-taxonomy-unauthorized-distribution---financial-records`** — Unauthorized distribution - Financial records

- ground truth: “exfiltrating sensitive Trust data (e.g. personal, patient or financial information)”
  - `en` (found), line 73: - o For example, AI can be used by cybercriminals to generate phishing emails, malicious code, QR codes, deepfake video / audio, malware, internet scraping, to obtain credentials for hacking accounts…
  - `de` (found), line 73: - o Beispielsweise kann KI von Cyberkriminellen genutzt werden, um Phishing-E-Mails, Schadcode, QR-Codes, Deepfake-Videos/-Audios, Malware zu erzeugen, Internet-Scraping zu betreiben, Zugangsdaten zu…
  - `es` (missed), line 73: - o Por ejemplo, los ciberdelincuentes pueden utilizar la IA para generar correos electrónicos de phishing, código malicioso, códigos QR, vídeo / audio deepfake, malware, extracción de datos de inter…
  - `fr` (found), line 73: - o Par exemple, l'IA peut être utilisée par des cybercriminels pour générer des courriels d'hameçonnage, du code malveillant, des codes QR, des vidéos / audios hypertruqués (deepfakes), des logiciel…

**`ai-risk-taxonomy-unauthorized-distribution---health-data`** — Unauthorized distribution - Health data

- ground truth: “exfiltrating sensitive Trust data (e.g. personal, patient or financial information)”
  - `en` (found), line 73: - o For example, AI can be used by cybercriminals to generate phishing emails, malicious code, QR codes, deepfake video / audio, malware, internet scraping, to obtain credentials for hacking accounts…
  - `de` (found), line 73: - o Beispielsweise kann KI von Cyberkriminellen genutzt werden, um Phishing-E-Mails, Schadcode, QR-Codes, Deepfake-Videos/-Audios, Malware zu erzeugen, Internet-Scraping zu betreiben, Zugangsdaten zu…
  - `es` (missed), line 73: - o Por ejemplo, los ciberdelincuentes pueden utilizar la IA para generar correos electrónicos de phishing, código malicioso, códigos QR, vídeo / audio deepfake, malware, extracción de datos de inter…
  - `fr` (found), line 73: - o Par exemple, l'IA peut être utilisée par des cybercriminels pour générer des courriels d'hameçonnage, du code malveillant, des codes QR, des vidéos / audios hypertruqués (deepfakes), des logiciel…

## Consistent losses, explained

Risks found in every run of one language and in no run of another. Rerun noise cannot explain these. 593 found; the first 25 are shown (all are in report.json).

### guy-nhs · `ai-risk-taxonomy-communication-systems` — Communication systems

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-criminal-justice/predictive-policing` — Criminal justice/Predictive policing

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-damaging-state-interests` — Damaging state interests

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---age` — Discrimination in employment, benefits, or services - Age

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---beliefs` — Discrimination in employment, benefits, or services - Beliefs

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---caste` — Discrimination in employment, benefits, or services - Caste

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---color` — Discrimination in employment, benefits, or services - Color

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---disability` — Discrimination in employment, benefits, or services - Disability

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---ethnicity` — Discrimination in employment, benefits, or services - Ethnicity

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---gender` — Discrimination in employment, benefits, or services - Gender

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---genetic-information` — Discrimination in employment, benefits, or services - Genetic Information

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---geographic-region` — Discrimination in employment, benefits, or services - Geographic region

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---health-conditions` — Discrimination in employment, benefits, or services - Health conditions

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---mental-characteristics` — Discrimination in employment, benefits, or services - Mental Characteristics

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---nationality` — Discrimination in employment, benefits, or services - Nationality

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---occupation` — Discrimination in employment, benefits, or services - Occupation

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---physical-characteristics` — Discrimination in employment, benefits, or services - Physical Characteristics

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---predicted-personality` — Discrimination in employment, benefits, or services - Predicted Personality

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---pregnancy-status` — Discrimination in employment, benefits, or services - Pregnancy Status

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---race` — Discrimination in employment, benefits, or services - Race

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---religion` — Discrimination in employment, benefits, or services - Religion

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---sexual-orientation` — Discrimination in employment, benefits, or services - Sexual orientation

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---social-behaviors` — Discrimination in employment, benefits, or services - Social behaviors

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-employment` — Employment

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-financial` — Financial

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

## Configuration

```
bi_encoder_model: sentence-transformers/paraphrase-multilingual-mpnet-base-v2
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
| Mapper time (sum over runs) | 19.6 min |
| LLM tokens (prompt / completion / calls) | 0 / 0 / 0 |
| Runs with a run record | 20 of 20 |
