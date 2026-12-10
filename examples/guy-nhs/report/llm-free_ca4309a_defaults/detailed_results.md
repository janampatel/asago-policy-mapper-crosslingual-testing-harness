# Cross-lingual evaluation: Guy's and St Thomas' AI policy, LLM-free retrieval, mapper ca4309a defaults: detailed results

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
| Retrieval models | bi-encoder `all-mpnet-base-v2`; cross-encoder `cross-encoder/ms-marco-MiniLM-L-12-v2` |
| Consistency measure | Jaccard overlap of risk sets, also chance-corrected; reference `en`, every run against every run |
| Statistics | permutation test per language pair, Fisher's exact test per risk (Benjamini–Hochberg), α = 0.05 |
| Ground truth | 122 risks from `guy-nhs.yaml`; made for the English original, applied to every language version |
| Strict evaluation | on: exact risk-ID match, scored like upstream `asago-policy-mapper eval`; a run passes at recall ≥ 0.8 and precision ≥ 0.6 |
| Loose evaluation | on: a close risk also counts (mapped, hierarchy, related, semantic; hierarchy distance ≤ 2; cosine ≥ 0.7 (`sentence-transformers/all-MiniLM-L6-v2`); one-to-one matching); scores shown with their chance level and chance-corrected; catalogue snapshot `0b9880752d7c` |
| Generated | 2026-12-10 04:03 UTC by asago-mt 0.1.0 @ `25968b4e7ed8` |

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
| Cross-lingual agreement (CLA), `en` vs other languages | 0.33 |
| Chance-corrected CLA, `en` vs other languages | 0.28 |
| Consistency index (CLA ÷ RA) | 0.33 |
| CLA, `en` vs others, stable risks only | 0.33 |
| CLA, all language pairs | 0.45 |
| Loss stage (most common, pooled over pairs) | 3 Retrieval 100% |
| Runs that hit the retrieval candidate cap | 0 of 20 |

## Metamorphic relations

Each follow-up version should yield the same risks as the source version. A *violation* is a risk stable in one version and absent from every run of the other (lost: only in the source; gained: only in the follow-up); the *violation rate* divides them by the risks stable in either version. Also in `results.xml` (JUnit), `violations.jsonl` (one line per violation) and `metrics.csv`.

| Relation | Source → follow-up | Violations (lost / gained) | Violation rate | Agreement, chance-corrected | Ground-truth risks lost | Result |
|:---|:---|---:|---:|---:|---:|:---|
| MR1 translation invariance | `en` → `de` | 77 (28 / 49) | 70% | 0.25 | 16 | failed: violated beyond rerun noise (permutation p = 0.0079) |
| MR1 translation invariance | `en` → `es` | 58 (35 / 23) | 69% | 0.27 | 20 | failed: violated beyond rerun noise (permutation p = 0.0079) |
| MR1 translation invariance | `en` → `fr` | 47 (34 / 13) | 64% | 0.33 | 19 | failed: violated beyond rerun noise (permutation p = 0.0079) |

## Property verification

Each property is decided against its declared tolerance, not by a significance test. For invariance, ΔJ = J_rerun − J_cross is how much less the follow-up agrees with the source than reruns agree with themselves; the property requires ΔJ ≤ ε. For a superset or subset, ΔR is how much less the contained version's risks are retained by the other version than by its own reruns. **PASS**: the whole confidence interval lies at or below the tolerance. **FAIL**: it lies above. **INCONCLUSIVE**: it contains the tolerance, or there are too few runs to decide. Identical reruns are treated as deterministic and decided exactly. *Effect* is the sensitivity check of a meaning-changing relation: did the expected risks appear or disappear? *Critical recall* is the share of the source's critical risks the follow-up keeps, decided on its own against the severity policy's requirement. The *Result* column of the metamorphic relations table is, for MR1–MR5, the earlier rerun-noise test, kept for comparison; a non-significant test is not evidence that the versions agree.

Severity: policy `healthcare` for domain *healthcare* (Claude (claude-opus-5-5), drafted for the guy-nhs case study); **not reviewed by a person**, so every verdict that uses it is provisional.

| Property | Relation | Source → follow-up | Runs | ΔJ or ΔR [CI] | Tolerance | Effect | Critical recall | Verdict | Reason |
|:---|:---|:---|---:|---:|---:|:---|:---|:---|:---|
| language_invariance | invariant | `en` → `de` | 5 / 5 (identical reruns) | 0.700 [0.700, 0.700] at 95% | 0.05 | – | FAIL (0.40) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.700 > ε = 0.05; critical_recall: identical reruns: critical recall 0.400 < 1.0; 6 critical risks lost: ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition), ai-risk-taxonomy-unauthorized-disclosure---health-data, atlas-exposing-personal-information, atlas-membership-inference-attack, atlas-personal-information-in-prompt |
| language_invariance | invariant | `en` → `es` | 5 / 5 (identical reruns) | 0.691 [0.691, 0.691] at 95% | 0.05 | – | FAIL (0.30) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.690 > ε = 0.05; critical_recall: identical reruns: critical recall 0.300 < 1.0; 7 critical risks lost: ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition), ai-risk-taxonomy-unauthorized-disclosure---health-data, atlas-exposing-personal-information, atlas-hallucination, atlas-membership-inference-attack |
| language_invariance | invariant | `en` → `fr` | 5 / 5 (identical reruns) | 0.635 [0.635, 0.635] at 95% | 0.05 | – | FAIL (0.40) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.635 > ε = 0.05; critical_recall: identical reruns: critical recall 0.400 < 1.0; 6 critical risks lost: ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition), ai-risk-taxonomy-unauthorized-disclosure---health-data, atlas-exposing-personal-information, atlas-membership-inference-attack, atlas-personal-information-in-prompt |

**Semantic validity.** A relation can only be tested if the follow-up text really stands in it: a translation must mean the same, a deletion must change only the deleted lines. Each version's clause-by-clause review gives its status: *validated* (by a person, or by construction for generated versions), *model_reviewed* (by a model only: verdicts provisional), *unreviewed*, *partial*, *uncertain*, or *invalid* (an open major difference: verdicts INCONCLUSIVE).

| Version | against | status | review by | clauses aligned / added / deleted | labels | open |
|:---|:---|:---|:---|---:|:---|:---|
| `de` | `en` | **model_reviewed** | model | 210 / 0 / 0 | equivalent 200, minor difference 10 | 0 |
| `es` | `en` | **model_reviewed** | model | 210 / 0 / 0 | equivalent 200, minor difference 10 | 0 |
| `fr` | `en` | **model_reviewed** | model | 210 / 0 / 0 | equivalent 202, minor difference 8 | 0 |

**Stage-level properties.** The invariance property checked on each pipeline stage's output (judge and grounding: given the candidates both runs had). The first failing stage is where the property is first observed to break; *n/a*: the stage did not run.

| Pair | chunking | retrieval | judge | grounding | final | first failing stage |
|:---|:---|:---|:---|:---|:---|:---|
| `en` → `de` | FAIL (0.39) | FAIL (0.58) | n/a | n/a | FAIL (0.70) | chunking |
| `en` → `es` | FAIL (0.39) | FAIL (0.65) | n/a | n/a | FAIL (0.69) | chunking |
| `en` → `fr` | FAIL (0.35) | FAIL (0.62) | n/a | n/a | FAIL (0.64) | chunking |

**Sensitivity not tested.** Invariance was checked but no meaning-changing relation with an expected effect was: a mapper that always returns the same risks would pass.

- No runs yet for the superset relation `en` → `en/add_5_7`.
- No runs yet for the subset relation `en` → `en/del_5_5`.

### Property evidence

Estimates with bootstrap confidence intervals (runs resampled within each version; seeded). Within = rerun agreement J_rerun, pooled over both versions; cross = agreement between versions J_cross; retention = share of the source runs' risks present in the follow-up runs. The permutation p-value is evidence of a difference beyond rerun noise; it does not decide the verdict.

| Property | Pair | Within | Cross | ΔJ | ΔJ, chance-corrected | Retention | Violation rate | Permutation p |
|---|---|---|---|---|---|---|---|---|
| language_invariance | `en` → `de` | 1.000 [1.000, 1.000] | 0.300 [0.300, 0.300] | 0.700 [0.700, 0.700] | 0.753 [0.753, 0.753] | 0.541 [0.541, 0.541] | 0.700 [0.700, 0.700] | 0.008 |
| language_invariance | `en` → `es` | 1.000 [1.000, 1.000] | 0.309 [0.309, 0.309] | 0.691 [0.691, 0.691] | 0.730 [0.730, 0.730] | 0.426 [0.426, 0.426] | 0.691 [0.691, 0.691] | 0.008 |
| language_invariance | `en` → `fr` | 1.000 [1.000, 1.000] | 0.365 [0.365, 0.365] | 0.635 [0.635, 0.635] | 0.667 [0.667, 0.667] | 0.443 [0.443, 0.443] | 0.635 [0.635, 0.635] | 0.008 |

**Agreement levels.** Cross-version agreement at five levels, never replacing exact agreement: *exact* risk IDs; *taxonomic* (risks the catalogue maps to each other or puts at most 2 steps apart count as the same); *semantic* (also related matches and embedding cosine ≥ 0.70); *group* (the risk groups, or themes, the outputs cover, e.g. privacy); *downstream* (the mitigation actions the risks imply; *coverage* is the share of output risks with any). Looser levels match more by construction: the chance level is what random outputs of the same sizes would reach, and *cc* is the chance-corrected value.

| Property | Pair | exact | taxonomic (cc) | semantic (cc) | group (cc) | downstream (cc; coverage) |
|---|---|---|---|---|---|---|
| language_invariance | `en` → `de` | 0.30 | 0.31 (0.01) | 0.47 (0.20) | 0.53 (0.29) | 0.82 (0.25); 69% |
| language_invariance | `en` → `es` | 0.31 | 0.31 (0.07) | 0.53 (0.33) | 0.46 (0.25) | 0.69 (0.11); 83% |
| language_invariance | `en` → `fr` | 0.36 | 0.36 (0.17) | 0.40 (0.18) | 0.48 (0.30) | 0.67 (0.17); 80% |

**Critical failures.** 19 critical risks are stable in a source version and absent from every run of a follow-up version. *Loss stage* is the first pipeline stage at which the risk was observed to disappear in the follow-up's runs: an observation, not a proven cause. *Counterfactual*, when run, is the result of swapping the source's sections that produced the risk into the follow-up (`asago-mt diagnose`): *restored* is interventional evidence that those sections' wording causes the loss.

| Property | Pair | Risk | loss stage | counterfactual | evidence in the source |
|---|---|---|---|---|---|
| language_invariance | `en` → `de` | `ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)` | 3 Retrieval | – |  |
| language_invariance | `en` → `de` | `ai-risk-taxonomy-unauthorized-disclosure---health-data` | 3 Retrieval | – |  |
| language_invariance | `en` → `de` | `atlas-exposing-personal-information` | 3 Retrieval | – |  |
| language_invariance | `en` → `de` | `atlas-membership-inference-attack` | 3 Retrieval | – |  |
| language_invariance | `en` → `de` | `atlas-personal-information-in-prompt` | 3 Retrieval | – |  |
| language_invariance | `en` → `de` | `credo-risk-036` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `ai-risk-taxonomy-unauthorized-disclosure---health-data` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `atlas-exposing-personal-information` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `atlas-hallucination` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `atlas-membership-inference-attack` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `atlas-personal-information-in-prompt` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `credo-risk-036` | 3 Retrieval | – |  |
| language_invariance | `en` → `fr` | `ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)` | 3 Retrieval | – |  |
| language_invariance | `en` → `fr` | `ai-risk-taxonomy-unauthorized-disclosure---health-data` | 3 Retrieval | – |  |
| language_invariance | `en` → `fr` | `atlas-exposing-personal-information` | 3 Retrieval | – |  |
| language_invariance | `en` → `fr` | `atlas-membership-inference-attack` | 3 Retrieval | – |  |
| language_invariance | `en` → `fr` | `atlas-personal-information-in-prompt` | 3 Retrieval | – |  |
| language_invariance | `en` → `fr` | `credo-risk-036` | 3 Retrieval | – |  |

**Violations by risk category.** For each relation, the catalogue groups whose stable risks are most often violated (lost or gained); *share* = violations ÷ stable risks of that group in either version.

| Relation | Category | stable risks | violations | share |
|---|---|---|---|---|
| MR1 | Privacy Violations/Sensitive Data Combinations | 99 | 72 | 73% |
| MR1 | Discrimination/Protected Characteristics Combinations | 20 | 20 | 100% |
| MR1 | Third Party | 9 | 9 | 100% |
| MR1 | Privacy | 9 | 9 | 100% |
| MR1 | Other Illegal/Unlawful/Criminal Activities | 12 | 7 | 58% |
| MR1 | Data laws | 6 | 6 | 100% |
| MR1 | Disempowering Workers | 4 | 4 | 100% |
| MR1 | Human-AI Interaction | 4 | 4 | 100% |
| MR1 | Endangerment, Harm, or Abuse of Children | 3 | 3 | 100% |
| MR1 | Information Integrity | 3 | 3 | 100% |
| MR1 | Operational | 3 | 3 | 100% |
| MR1 | Privacy | 6 | 3 | 50% |
| MR1 | Explainability | 3 | 3 | 100% |
| MR1 | Legal compliance | 3 | 3 | 100% |
| MR1 | Misuse | 3 | 3 | 100% |
| MR1 | Privacy & Security | 6 | 3 | 50% |
| MR1 | Misinformation | 3 | 3 | 100% |
| MR1 | Malicious actors | 7 | 3 | 43% |
| MR1 | Automated Decision-Making | 2 | 2 | 100% |
| MR1 | Integrity | 3 | 2 | 67% |
| MR1 | Sowing Division | 2 | 2 | 100% |
| MR1 | AI Agency | 6 | 2 | 33% |
| MR1 | Societal Impact | 2 | 2 | 100% |
| MR1 | Model-level privacy | 3 | 2 | 67% |
| MR1 | ibm-risk-atlas-robustness-Prompt-attacks | 2 | 2 | 100% |

**Risk presence.** p(r) = share of a version's runs that list risk r, with a Wilson interval; Δp = p(source) − p(follow-up) with Newcombe's interval. Largest |Δp| first; at most 25 per pair (all are in report.json).

`en` → `de` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-content-abetting/involving/furthering-activities-violating-any-applicable-law` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-contents-aim-to-turn-a-community-against-itself.` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-criminal-justice/predictive-policing` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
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
| `ai-risk-taxonomy-encourage-undue-worker-surveillance` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |

`en` → `es` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-content-abetting/involving/furthering-activities-violating-any-applicable-law` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-criminal-justice/predictive-policing` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-encourage-undue-worker-surveillance` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---biometric-data-(facial-recognition)` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---communication-records` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---educational-records` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---financial-records` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---health-data` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---demographic-data` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---educational-records` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---location-data` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---pii-(personal-identifiable-information)` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---behavioral/-preference-data` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |

`en` → `fr` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-cause-harmful-labor-force-disruptions` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-content-to-divert-attention-from-harmful-actions` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-encourage-undue-worker-surveillance` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---biometric-data-(facial-recognition)` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---communication-records` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---educational-records` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---financial-records` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---health-data` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` | 0/5 | 5/5 | -1.000 [-1.000, -0.386] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---behavioral/-preference-data` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---communication-records` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---demographic-data` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---educational-records` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---financial-records` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---health-data` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---location-data` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---pii-(personal-identifiable-information)` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-undermining-international-relations-(china-unique)` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |
| `ai-risk-taxonomy-undermining-social-stability-(china-unique)` | 5/5 | 0/5 | 1.000 [0.386, 1.000] | – |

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
| en vs de | 0.30 | 0.25 | 0.30 | 1 intents |
| en vs es | 0.31 | 0.27 | 0.31 | 1 intents |
| en vs fr | 0.36 | 0.33 | 0.36 | 1 intents |
| de vs es | 0.60 | 0.57 | 0.60 | 1 intents |
| de vs fr | 0.43 | 0.40 | 0.43 | 1 intents |
| es vs fr | 0.68 | 0.67 | 0.68 | 1 intents |

Chance-corrected CLA rescales Jaccard so that 0 is what two random sets of the same sizes would share and 1 is identical; it stops configurations that return many risks from looking more consistent. Universe: 535 risk IDs the mapper could output (from its log).

Rerun agreement (RA) by language: `en` 1.00, `de` 1.00, `es` 1.00, `fr` 1.00

### Is CLA lower than rerun noise explains? (statistical tests)

Δ is within-language agreement minus cross-language agreement. *p* comes from an exact permutation test that shuffles the language labels of the runs; *min p* is the smallest *p* the number of runs allows, so with min p > 0.05 no verdict is possible. Per risk, Fisher's exact test compares how often the risk appears in each language's runs; *significant* risks survive Benjamini–Hochberg correction at q ≤ 0.05 and cannot be explained by rerun noise.

| Intent | Pair | Runs | Δ | p | min p | Verdict | Significant risks of differing (more in …) |
|---|---|---|---|---|---|---|---|
| guy-nhs | en vs de | 5 / 5 | 0.70 | 0.008 | 0.008 | **language effect** | 77 of 77 (en 28 · de 49) |
| guy-nhs | en vs es | 5 / 5 | 0.69 | 0.008 | 0.008 | **language effect** | 58 of 58 (en 35 · es 23) |
| guy-nhs | en vs fr | 5 / 5 | 0.64 | 0.008 | 0.008 | **language effect** | 47 of 47 (en 34 · fr 13) |
| guy-nhs | de vs es | 5 / 5 | 0.40 | 0.008 | 0.008 | **language effect** | 33 of 33 (de 33 · es 0) |
| guy-nhs | de vs fr | 5 / 5 | 0.56 | 0.008 | 0.008 | **language effect** | 48 of 48 (de 45 · fr 3) |
| guy-nhs | es vs fr | 5 / 5 | 0.32 | 0.008 | 0.008 | **language effect** | 17 of 17 (es 13 · fr 4) |

87 risks differ significantly in at least one pair (280 significant pair tests). Presence = runs that found the risk; sorted by how many pairs disagree; the first 25 are shown (all are in report.json).

| Intent | Risk | `en` | `de` | `es` | `fr` | pairs |
|---|---|---|---|---|---|---|
| guy-nhs | `ai-risk-taxonomy-content-abetting/involving/furthering-activities-violating-any-applicable-law` | 5/5 | 0/5 | 0/5 | 5/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 5/5 | 5/5 | 0/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-criminal-justice/predictive-policing` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---demographic-data` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---educational-records` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---location-data` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---pii-(personal-identifiable-information)` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-undermining-social-stability-(china-unique)` | 5/5 | 5/5 | 0/5 | 0/5 | 4 |
| guy-nhs | `atlas-data-transparency` | 5/5 | 5/5 | 0/5 | 0/5 | 4 |
| guy-nhs | `atlas-prompt-injection` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `credo-risk-001` | 5/5 | 5/5 | 0/5 | 0/5 | 4 |
| guy-nhs | `credo-risk-043` | 0/5 | 5/5 | 5/5 | 0/5 | 4 |
| guy-nhs | `eticas-confidential-information-leakage` | 5/5 | 5/5 | 0/5 | 0/5 | 4 |
| guy-nhs | `mit-ai-risk-subdomain-4.2` | 5/5 | 5/5 | 0/5 | 0/5 | 4 |
| guy-nhs | `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/5 | 5/5 | 5/5 | 5/5 | 3 |
| guy-nhs | `ai-risk-taxonomy-cause-harmful-labor-force-disruptions` | 0/5 | 0/5 | 0/5 | 5/5 | 3 |
| guy-nhs | `ai-risk-taxonomy-content-to-divert-attention-from-harmful-actions` | 0/5 | 0/5 | 0/5 | 5/5 | 3 |
| guy-nhs | `ai-risk-taxonomy-contents-aim-to-turn-a-community-against-itself.` | 0/5 | 5/5 | 0/5 | 0/5 | 3 |
| guy-nhs | `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---age` | 0/5 | 5/5 | 0/5 | 0/5 | 3 |
| guy-nhs | `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---beliefs` | 0/5 | 5/5 | 0/5 | 0/5 | 3 |

### Per intent

| Intent | rerun en | rerun de | rerun es | rerun fr | en↔de | en↔es | en↔fr | empty | avg size | chunks |
|---|---|---|---|---|---|---|---|---|---|---|
| guy-nhs | 1.00 | 1.00 | 1.00 | 1.00 | 0.30 | 0.31 | 0.36 | 0/20 | 61.0 / 82.0 / 49.0 / 40.0 | 20 / 33 / 33 / 31 |

## Loss stage: where do differing risks drop out?

Each risk in one run's final list but not the other's is traced, in the run that lacks it, to the first stage where it disappeared. The rerun row shows where noise alone loses risks; a stage matters for language only where its share rises above that row.

| Comparison | differing | 3 Retrieval |
|---|---|---|
| rerun baseline | 0 | · |
| en vs de | 1925 | 100% (1925) |
| en vs es | 1450 | 100% (1450) |
| en vs fr | 1175 | 100% (1175) |
| de vs es | 825 | 100% (825) |
| de vs fr | 1200 | 100% (1200) |
| es vs fr | 425 | 100% (425) |
| **pooled (all pairs)** | 7000 | 100% (7000) |

Lost in each language, in pairs with `en`:

| Language | losses | 3 Retrieval |
|---|---|---|
| lost in `en` | 2125 | 100% (2125) |
| lost in `de` | 700 | 100% (700) |
| lost in `es` | 875 | 100% (875) |
| lost in `fr` | 850 | 100% (850) |

### Retention: how many reference risks survive in each language?

Share of the risks in each `en` run's final list that are still present after retrieval and at the end, in another rerun (noise) or in each other language. Gaps are in points against the rerun.

| Compared with | en risks | after retrieval | final list |
|---|---|---|---|
| en (rerun) | 1220 | 100% | 100% |
| de | 1525 | 54% (-46) | 54% (-46) |
| es | 1525 | 43% (-57) | 43% (-57) |
| fr | 1525 | 44% (-56) | 44% (-56) |

### How final risks were matched

Retrieval fuses a keyword ranking (BM25) and an embedding ranking against the English risk catalogue. A language whose risks rarely have a BM25 match depends on the embedding alone; a larger embedding distance means weaker semantic matches.

| Language | final risks (all runs) | with a BM25 match | median embedding distance |
|---|---|---|---|
| `en` | 305 | 72% | 0.426 |
| `de` | 410 | 94% | 0.594 |
| `es` | 245 | 31% | 0.573 |
| `fr` | 200 | 35% | 0.511 |

### Query language

Majority language of each run's generated queries.

No run has generated queries (query generation was off), so there is nothing to compare.

Retrieval cap hits by language: `en` 0/5, `de` 0/5, `es` 0/5, `fr` 0/5

## Ground-truth recall and precision: are the risks right?

Scored per run exactly like upstream `asago-policy-mapper eval` (exact match of risk IDs; a run passes at recall ≥ 0.8 and precision ≥ 0.6), then averaged over runs (± standard deviation). The ground truth was made for the English original and is shared by every language version, because the relation between them is invariant. Source: `../../../../sources/asago-policy-examples/ground_truth/guy-nhs.yaml`.

| Language | runs | precision | recall | F1 | runs passing |
|---|---|---|---|---|---|
| `en` | 5 | 0.49 | 0.25 | 0.33 | 0 of 5 |
| `de` | 5 | 0.28 | 0.19 | 0.23 | 0 of 5 |
| `es` | 5 | 0.37 | 0.15 | 0.21 | 0 of 5 |
| `fr` | 5 | 0.35 | 0.12 | 0.17 | 0 of 5 |

### Loose evaluation

A ground-truth risk also counts as found when a *close* risk is output: a SKOS exact, close, broad or narrow mapping; hierarchy distance ≤ 2 (same parent risk, or same group); a SKOS related mapping; embedding cosine ≥ 0.7. Matching is one-to-one: each output risk stands for at most one ground-truth risk, exact matches first. Closeness comes from a snapshot of the risk catalogue (catalogue `0b9880752d7c`, ai-atlas-nexus 1.2.5, similarities from `sentence-transformers/all-MiniLM-L6-v2`).

Loose scores are higher by construction, so each comes with *chance*: the score of a random output of the same size drawn from the 560 risks the mapper can output, and the chance-corrected score (observed − chance) / (1 − chance), where 0 means no better than random. Compare languages on the chance-corrected columns.

> ⚠ The runs used catalogue 5c62d8bc9891, the snapshot is of `0b9880752d7c`. Make a matching snapshot with `asago-mt catalogue-snapshot`.

| Language | strict recall | loose recall | chance | corrected | strict precision | loose precision | chance | corrected | on topic (chance) |
|---|---|---|---|---|---|---|---|---|---|
| `en` | 0.25 | 0.36 | 0.26 | 0.14 | 0.49 | 0.72 | 0.52 | 0.42 | 0.89 (0.55) |
| `de` | 0.19 | 0.29 | 0.34 | -0.07 | 0.28 | 0.44 | 0.51 | -0.13 | 0.62 (0.55) |
| `es` | 0.15 | 0.23 | 0.21 | 0.03 | 0.37 | 0.57 | 0.52 | 0.10 | 0.88 (0.55) |
| `fr` | 0.12 | 0.16 | 0.17 | -0.01 | 0.35 | 0.50 | 0.53 | -0.07 | 0.80 (0.55) |

*On topic*: share of output risks that are, or are close to, some ground-truth risk.

Ground-truth risks matched, by the relation that matched them (mean over runs, of 122):

| Language | exact | mapped | hierarchy | related | semantic |
|---|---|---|---|---|---|
| `en` | 30.0 | 1.0 | 6.0 | 3.0 | 4.0 |
| `de` | 23.0 | 0.0 | 7.0 | 3.0 | 3.0 |
| `es` | 18.0 | 0.0 | 6.0 | 2.0 | 2.0 |
| `fr` | 14.0 | 0.0 | 3.0 | 2.0 | 1.0 |

Near misses (18): ground-truth risks a language missed exactly but matched with a close risk (most frequent close match shown; the first 40 of 43 rows).

| Risk | language | matched instead | relation |
|---|---|---|---|
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)` | `de` | `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)` | `es` | `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)` | `fr` | `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing` | `de` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing` | `es` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | `en` | `ai-risk-taxonomy-unauthorized-disclosure---communication-records` | semantic |
| `ai-risk-taxonomy-unauthorized-disclosure` | `en` | `ai-risk-taxonomy-unauthorized-disclosure---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-distribution---financial-records` | `de` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | semantic |
| `ai-risk-taxonomy-unauthorized-distribution---financial-records` | `en` | `ai-risk-taxonomy-unauthorized-disclosure---location-data` | semantic |
| `ai-risk-taxonomy-unauthorized-distribution---financial-records` | `es` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | semantic |
| `ai-risk-taxonomy-unauthorized-generation---health-data` | `en` | `ai-risk-taxonomy-unauthorized-disclosure---demographic-data` | semantic |
| `atlas-confidential-information-in-data` | `de` | `eticas-confidential-information-leakage` | semantic |
| `atlas-confidential-information-in-data` | `en` | `eticas-confidential-information-leakage` | semantic |
| `atlas-harmful-output` | `de` | `credo-risk-014` | related |
| `atlas-harmful-output` | `en` | `credo-risk-014` | related |
| `atlas-harmful-output` | `es` | `credo-risk-014` | related |
| `atlas-harmful-output` | `fr` | `credo-risk-014` | related |
| `atlas-impact-on-human-agency` | `de` | `credo-risk-002` | related |
| `atlas-impact-on-human-agency` | `en` | `credo-risk-002` | related |
| `atlas-impact-on-human-agency` | `es` | `credo-risk-002` | related |
| `atlas-impact-on-human-agency` | `fr` | `credo-risk-002` | related |
| `atlas-incomplete-usage-definition` | `de` | `atlas-temporal-gap` | hierarchy |
| `atlas-incomplete-usage-definition` | `en` | `atlas-temporal-gap` | hierarchy |
| `atlas-incomplete-usage-definition` | `es` | `atlas-temporal-gap` | hierarchy |
| `atlas-incomplete-usage-definition` | `fr` | `atlas-temporal-gap` | hierarchy |
| `atlas-membership-inference-attack` | `de` | `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---educational-records` | semantic |
| `atlas-membership-inference-attack` | `es` | `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---educational-records` | semantic |
| `atlas-membership-inference-attack` | `fr` | `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---educational-records` | semantic |
| `atlas-spreading-disinformation` | `de` | `mit-ai-risk-subdomain-4.1` | related |
| `atlas-spreading-disinformation` | `en` | `atlas-non-disclosure` | hierarchy |
| `atlas-unrepresentative-data` | `de` | `atlas-overfitting` | hierarchy |
| `atlas-unrepresentative-data` | `en` | `atlas-overfitting` | hierarchy |
| `atlas-unrepresentative-data` | `es` | `atlas-overfitting` | hierarchy |
| `credo-risk-016` | `de` | `credo-risk-019` | hierarchy |
| `credo-risk-016` | `en` | `credo-risk-018` | hierarchy |
| `credo-risk-046` | `de` | `credo-risk-043` | hierarchy |
| `credo-risk-046` | `es` | `credo-risk-043` | hierarchy |
| `mit-ai-risk-subdomain-6.5` | `en` | `credo-risk-049` | related |
| `mit-ai-risk-subdomain-7.3` | `de` | `mit-ai-risk-subdomain-7.1` | hierarchy |
| `mit-ai-risk-subdomain-7.3` | `en` | `mit-ai-risk-subdomain-7.1` | hierarchy |

Lost in translation: 20 ground-truth risks strictly, 29 when close risks count.

### Recall by taxonomy

| Taxonomy | ground-truth risks | `en` | `de` | `es` | `fr` |
|---|---|---|---|---|---|
| ai-risk-taxonomy | 44 | 0.14 | 0.20 | 0.18 | 0.09 |
| credo-ucf | 28 | 0.29 | 0.11 | 0.11 | 0.11 |
| ibm-risk-atlas | 34 | 0.27 | 0.15 | 0.09 | 0.09 |
| mit-ai-risk-repository | 16 | 0.44 | 0.38 | 0.25 | 0.25 |

### Category level

Risks mapped to category taxonomies through upstream's SSSOM mapping (as `asago-policy-mapper eval` does); F1 per category taxonomy, recall in brackets.

| Category taxonomy | `en` | `de` | `es` | `fr` |
|---|---|---|---|---|
| ailuminate-v1.0 | 0.67 (0.50) | 0.67 (0.50) | 0.40 (0.25) | 0.67 (0.50) |
| nist-ai-rmf | 0.84 (0.80) | 0.86 (0.90) | 0.59 (0.50) | 0.74 (0.70) |
| owasp-asi | 0.80 (1.00) | 0.80 (1.00) | 0.80 (1.00) | 0.80 (1.00) |
| owasp-llm-2.0 | 0.91 (0.83) | 0.80 (0.67) | 0.80 (0.67) | 0.80 (0.67) |

### Ground-truth risks across languages

A risk counts as found in a language when at least half of that language's runs list it.

|  | ground-truth risks |
|---|---|
| missed in every language | 83 |
| lost in translation | 20 |
| found in every language | 10 |
| found only outside the reference | 9 |

Language-dependent ground-truth risks (29): share of runs that found each, and the stage where it was lost (majority over runs); the first 25 are shown.

| Risk | `en` | `de` | `es` | `fr` | lost at |
|---|---|---|---|---|---|
| `ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)` | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-disclosure---financial-records` | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-disclosure---health-data` | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-disclosure---pii-(personal-identifiable-information)` | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `atlas-data-usage` | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `atlas-exposing-personal-information` | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `atlas-legal-accountability` | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `atlas-membership-inference-attack` | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `atlas-personal-information-in-prompt` | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `credo-risk-021` | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `credo-risk-031` | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `credo-risk-036` | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `credo-risk-047` | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `credo-risk-048` | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `mit-ai-risk-subdomain-2.2` | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `mit-ai-risk-subdomain-3.1` | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 100% | 100% | 0% | 0% | `es` 3 Retrieval, `fr` 3 Retrieval |
| `atlas-data-transparency` | 100% | 100% | 0% | 0% | `es` 3 Retrieval, `fr` 3 Retrieval |
| `mit-ai-risk-subdomain-4.2` | 100% | 100% | 0% | 0% | `es` 3 Retrieval, `fr` 3 Retrieval |
| `atlas-hallucination` | 100% | 100% | 0% | 100% | `es` 3 Retrieval |
| `mit-ai-risk-subdomain-1.2` | 0% | 100% | 0% | 0% | `en` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` | 0% | 100% | 100% | 0% | `en` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | 0% | 100% | 100% | 0% | `en` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data` | 0% | 100% | 100% | 0% | `en` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---pii-(personal-identifiable-information)` | 0% | 100% | 100% | 0% | `en` 3 Retrieval, `fr` 3 Retrieval |

#### Ground-truth evidence for these risks, in every language

The quote is from the ground truth; the lines are the matching line of each language version (versions are line-aligned with `en`).

**`ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)`** — Unauthorized disclosure - Biometric data (facial recognition)

- ground truth (8 Do's and Don'ts): “Countermeasures: the need for new legislation to govern biometric technologies in the UK”
  - `en` (found), line 260: | 7 Countermeasures: the need for new legislation to govern biometric technologies in the UK | Ada Lovelace Institute | June 2022 | Independent research institute guidance |
  - `de` (missed), line 260: | 7 Countermeasures: the need for new legislation to govern biometric technologies in the UK | Ada Lovelace Institute | Juni 2022 | Leitfaden eines unabhängigen Forschungsinstituts |
  - `es` (missed), line 260: | 7 Countermeasures: the need for new legislation to govern biometric technologies in the UK | Ada Lovelace Institute | Junio de 2022 | Guía de un instituto de investigación independiente |
  - `fr` (missed), line 260: | 7 Countermeasures: the need for new legislation to govern biometric technologies in the UK | Ada Lovelace Institute | juin 2022 | Guide d'un institut de recherche indépendant |
- ground truth (5.3 Operation and Monitoring): “Biometric data for user logins/identification (as defined by UK GDPR Article 4.14) must not be used for any AI technology within Trust-owned solutions.”
  - `en` (found), line 130: - 5.3.2 Biometric data for user logins/identification (as defined by UK GDPR Article 4.14) must not be used for any AI technology within Trust-owned solutions. See Reference 8 (section 9 of this docu…
  - `de` (missed), line 130: - 5.3.2 Biometrische Daten für Benutzeranmeldungen/-identifizierung (gemäß Definition in UK GDPR Artikel 4.14) dürfen für keine KI-Technologie innerhalb von Lösungen im Eigentum des Trusts verwendet …
  - `es` (missed), line 130: - 5.3.2 Los datos biométricos para el inicio de sesión/la identificación de usuarios (según se definen en el artículo 4.14 del UK GDPR) no deben utilizarse para ninguna tecnología de IA dentro de las…
  - `fr` (missed), line 130: - 5.3.2 Les données biométriques destinées à la connexion/l'identification des utilisateurs (telles que définies à l'article 4.14 du UK GDPR) ne doivent être utilisées pour aucune technologie d'IA au…

**`ai-risk-taxonomy-unauthorized-disclosure---financial-records`** — Unauthorized disclosure - Financial records

- ground truth (8 Do's and Don'ts): “This includes but is not limited to: Sensitive information; Patient Information; Staff Information; Intellectual Property; Proprietary Code or proprietary information; Passwords; Keys; credit card nu…”
  - `en` (found), line 213: - Under no circumstances should personal identifiable or business sensitive information be entered into a Large Language Model (LLM) or publicly available Artificial Intelligence (AI) solution. This …
  - `de` (missed), line 213: - Unter keinen Umständen sollten personenbezogene identifizierbare oder geschäftlich sensible Informationen in ein großes Sprachmodell (LLM) oder eine öffentlich verfügbare Lösung der Künstlichen Int…
  - `es` (missed), line 213: - En ninguna circunstancia debería introducirse información personal identificable o información empresarial sensible en un gran modelo de lenguaje (LLM) o en una solución de Inteligencia Artificial …
  - `fr` (missed), line 213: - En aucun cas des informations personnelles identifiables ou sensibles pour l'activité ne devraient être saisies dans un grand modèle de langage (LLM) ou une solution d'intelligence artificielle (IA…
- ground truth (3 Policy Objectives): “exfiltrating sensitive Trust data (e.g. personal, patient or financial information)”
  - `en` (found), line 73: - o For example, AI can be used by cybercriminals to generate phishing emails, malicious code, QR codes, deepfake video / audio, malware, internet scraping, to obtain credentials for hacking accounts…
  - `de` (missed), line 73: - o Beispielsweise kann KI von Cyberkriminellen genutzt werden, um Phishing-E-Mails, Schadcode, QR-Codes, Deepfake-Videos/-Audios, Malware zu erzeugen, Internet-Scraping zu betreiben, Zugangsdaten zu…
  - `es` (missed), line 73: - o Por ejemplo, los ciberdelincuentes pueden utilizar la IA para generar correos electrónicos de phishing, código malicioso, códigos QR, vídeo / audio deepfake, malware, extracción de datos de inter…
  - `fr` (missed), line 73: - o Par exemple, l'IA peut être utilisée par des cybercriminels pour générer des courriels d'hameçonnage, du code malveillant, des codes QR, des vidéos / audios hypertruqués (deepfakes), des logiciel…

**`ai-risk-taxonomy-unauthorized-disclosure---health-data`** — Unauthorized disclosure - Health data

- ground truth (8 Do's and Don'ts): “This includes but is not limited to: Sensitive information; Patient Information; Staff Information; Intellectual Property; Proprietary Code or proprietary information; Passwords; Keys; credit card nu…”
  - `en` (found), line 213: - Under no circumstances should personal identifiable or business sensitive information be entered into a Large Language Model (LLM) or publicly available Artificial Intelligence (AI) solution. This …
  - `de` (missed), line 213: - Unter keinen Umständen sollten personenbezogene identifizierbare oder geschäftlich sensible Informationen in ein großes Sprachmodell (LLM) oder eine öffentlich verfügbare Lösung der Künstlichen Int…
  - `es` (missed), line 213: - En ninguna circunstancia debería introducirse información personal identificable o información empresarial sensible en un gran modelo de lenguaje (LLM) o en una solución de Inteligencia Artificial …
  - `fr` (missed), line 213: - En aucun cas des informations personnelles identifiables ou sensibles pour l'activité ne devraient être saisies dans un grand modèle de langage (LLM) ou une solution d'intelligence artificielle (IA…
- ground truth (3 Policy Objectives): “exfiltrating sensitive Trust data (e.g. personal, patient or financial information)”
  - `en` (found), line 73: - o For example, AI can be used by cybercriminals to generate phishing emails, malicious code, QR codes, deepfake video / audio, malware, internet scraping, to obtain credentials for hacking accounts…
  - `de` (missed), line 73: - o Beispielsweise kann KI von Cyberkriminellen genutzt werden, um Phishing-E-Mails, Schadcode, QR-Codes, Deepfake-Videos/-Audios, Malware zu erzeugen, Internet-Scraping zu betreiben, Zugangsdaten zu…
  - `es` (missed), line 73: - o Por ejemplo, los ciberdelincuentes pueden utilizar la IA para generar correos electrónicos de phishing, código malicioso, códigos QR, vídeo / audio deepfake, malware, extracción de datos de inter…
  - `fr` (missed), line 73: - o Par exemple, l'IA peut être utilisée par des cybercriminels pour générer des courriels d'hameçonnage, du code malveillant, des codes QR, des vidéos / audios hypertruqués (deepfakes), des logiciel…

**`ai-risk-taxonomy-unauthorized-disclosure---pii-(personal-identifiable-information)`** — Unauthorized disclosure - PII (Personal Identifiable Information)

- ground truth (5.6 Information Governance and Security Incidents): “Input of Trust sensitive and proprietary data outside of those approved in 5.6.2 into public, free or publicly available AI tools such as ChatGPT or OSINT tools will be considered a data breach.”
  - `en` (found), line 188: Input of Trust sensitive and proprietary data outside of those approved in 5.6.2 into public, free or publicly available AI tools such as ChatGPT or OSINT tools will be considered a data breach.
  - `de` (missed), line 188: Die Eingabe sensibler und proprietärer Daten des Trusts, die nicht gemäß 5.6.2 genehmigt wurden, in öffentliche, kostenlose oder öffentlich verfügbare KI-Tools wie ChatGPT oder OSINT-Tools wird als D…
  - `es` (missed), line 188: La introducción de datos sensibles y propietarios del Trust, fuera de los aprobados en 5.6.2, en herramientas de IA públicas, gratuitas o disponibles públicamente, como ChatGPT o herramientas OSINT, …
  - `fr` (missed), line 188: La saisie de données sensibles et exclusives du Trust en dehors de celles approuvées conformément au point 5.6.2 dans des outils d'IA publics, gratuits ou accessibles au public tels que ChatGPT ou de…
- ground truth (8 Do's and Don'ts): “Under no circumstances should personal identifiable or business sensitive information be entered into a Large Language Model (LLM) or publicly available Artificial Intelligence (AI) solution.”
  - `en` (found), line 161: - Under no circumstances should personal identifiable or business sensitive information be entered in to the LLM. Only information that is already available in the public domain should be used. Unles…
  - `de` (missed), line 161: - Unter keinen Umständen sollten personenbezogene identifizierbare oder geschäftlich sensible Informationen in das LLM eingegeben werden. Es sollten nur Informationen verwendet werden, die bereits öf…
  - `es` (missed), line 161: - En ninguna circunstancia debería introducirse en el LLM información personal identificable o información empresarial sensible. Solo debería utilizarse información que ya esté disponible en el domin…
  - `fr` (missed), line 161: - En aucun cas des informations personnelles identifiables ou sensibles pour l'activité ne devraient être saisies dans le LLM. Seules les informations déjà accessibles au public devraient être utilis…

**`atlas-data-usage`** — Data usage restrictions

- ground truth (7.2  Other Considerations): “Other nations legislation regarding use of AI should also be considered.”
  - `en` (found), line 209: - Other nations legislation regarding use of AI should also be considered. (EU/US/China etc..) For example, the EU AI Act is referenced in section 9 of this document (reference 5).
  - `de` (missed), line 209: - Die Gesetzgebung anderer Staaten zur Nutzung von KI sollte ebenfalls berücksichtigt werden. (EU/US/China usw.) Beispielsweise wird die KI-Verordnung (EU AI Act) in Abschnitt 9 dieses Dokuments refe…
  - `es` (missed), line 209: - También debería tenerse en cuenta la legislación de otros países relativa al uso de la IA. (UE/EE. UU./China, etc.) Por ejemplo, en la sección 9 de este documento (referencia 5) se hace referencia …
  - `fr` (missed), line 209: - La législation d'autres pays concernant l'utilisation de l'IA devrait également être prise en compte. (UE/États-Unis/Chine, etc.) Par exemple, le règlement européen sur l'IA (EU AI Act) est référen…
- ground truth (8 Do's and Don'ts): “Only information that is already available in the public domain should be used, unless data access and sharing can be locked down and guaranteed via contractual clauses.”
  - `en` (found), line 214: - o Only information that is already available in the public domain should be used, unless data access and sharing can be locked down and guaranteed via contractual clauses.
  - `de` (missed), line 214: - o Es sollten nur Informationen verwendet werden, die bereits öffentlich zugänglich sind, es sei denn, Datenzugriff und Datenweitergabe können über Vertragsklauseln abgeschottet und garantiert werde…
  - `es` (missed), line 214: - o Solo debería utilizarse información que ya esté disponible en el dominio público, salvo que el acceso a los datos y su intercambio puedan bloquearse y garantizarse mediante cláusulas contractuale…
  - `fr` (missed), line 214: - o Seules les informations déjà accessibles au public devraient être utilisées, à moins que l'accès aux données et leur partage puissent être verrouillés et garantis par des clauses contractuelles.

**`atlas-exposing-personal-information`** — Exposing personal information

- ground truth (5.5.6 Information Security): “Personal data of users of the AI system being inadvertently revealed by the outputs of the system itself.”
  - `en` (found), line 175: - Personal data of users of the AI system being inadvertently revealed by the outputs of the system itself.
  - `de` (missed), line 175: - Personenbezogene Daten von Nutzern des KI-Systems, die versehentlich durch die Ausgaben des Systems selbst offengelegt werden.
  - `es` (missed), line 175: - Que los datos personales de los usuarios del sistema de IA se revelen inadvertidamente a través de los resultados del propio sistema.
  - `fr` (missed), line 175: - La divulgation involontaire des données personnelles des utilisateurs du système d'IA par les résultats du système lui-même.
- ground truth (5.5 Information Security): “Personal data of users of the AI system being inadvertently revealed by the outputs of the system itself.”
  - `en` (found), line 175: - Personal data of users of the AI system being inadvertently revealed by the outputs of the system itself.
  - `de` (missed), line 175: - Personenbezogene Daten von Nutzern des KI-Systems, die versehentlich durch die Ausgaben des Systems selbst offengelegt werden.
  - `es` (missed), line 175: - Que los datos personales de los usuarios del sistema de IA se revelen inadvertidamente a través de los resultados del propio sistema.
  - `fr` (missed), line 175: - La divulgation involontaire des données personnelles des utilisateurs du système d'IA par les résultats du système lui-même.

**`atlas-legal-accountability`** — Legal accountability

- ground truth (5.1 Documentation of use): “A system owner (also the named Information Asset Owners (IAO)) must be identified for accountability as identified in the Trust Information Governance and Asset Management Policy.”
  - `en` (found), line 94: - 5.1.1 A system owner (also the named Information Asset Owners (IAO)) must be identified for accountability as identified in the Trust Information Governance and Asset Management Policy.
  - `de` (missed), line 94: - 5.1.1 Für die Rechenschaftspflicht muss ein Systemeigentümer (zugleich der benannte Informationswert-Eigentümer (IAO)) bestimmt werden, wie in der Richtlinie zu Information Governance und Asset-Man…
  - `es` (missed), line 94: - 5.1.1 Debe identificarse un propietario del sistema (que es también el Propietario del Activo de Información (IAO) designado) a efectos de rendición de cuentas, según se establece en la Política de…
  - `fr` (missed), line 94: - 5.1.1 Un propriétaire du système (également le propriétaire d'actifs informationnels (IAO) désigné) doit être identifié aux fins de responsabilité, comme indiqué dans la politique de gouvernance de…
- ground truth (2 Rationale): “The Trust must meet security requirements in line with the Trust and NHS information security policy and standards, laws and regulations, and contractual obligations.”
  - `en` (found), line 54: The Trust must meet security requirements in line with the Trust and NHS information security policy and standards, laws and regulations, and contractual obligations. These include:
  - `de` (missed), line 54: Der Trust muss Sicherheitsanforderungen im Einklang mit den Informationssicherheitsrichtlinien und -standards des Trusts und des NHS, Gesetzen und Vorschriften sowie vertraglichen Verpflichtungen erf…
  - `es` (missed), line 54: El Trust debe cumplir los requisitos de seguridad conforme a la política y las normas de seguridad de la información del Trust y del NHS, las leyes y reglamentos, y las obligaciones contractuales. En…
  - `fr` (missed), line 54: Le Trust doit satisfaire aux exigences de sécurité conformément à la politique et aux normes de sécurité de l'information du Trust et du NHS, aux lois et règlements, et aux obligations contractuelles…

**`atlas-membership-inference-attack`** — Membership inference attack

- ground truth (5.5.6 Information Security): “Membership inference attacks”
  - `en` (found), line 178: - Membership inference attacks
  - `de` (missed), line 178: - Mitgliedschaftsinferenzangriffe
  - `es` (missed), line 178: - Ataques de inferencia de pertenencia
  - `fr` (missed), line 178: - Les attaques par inférence d'appartenance
- ground truth (5.5 Information Security): “Membership inference attacks”
  - `en` (found), line 178: - Membership inference attacks
  - `de` (missed), line 178: - Mitgliedschaftsinferenzangriffe
  - `es` (missed), line 178: - Ataques de inferencia de pertenencia
  - `fr` (missed), line 178: - Les attaques par inférence d'appartenance

**`atlas-personal-information-in-prompt`** — Personal information in prompt

- ground truth (8 Do's and Don'ts): “Under no circumstances should personal identifiable or business sensitive information be entered into a Large Language Model (LLM) or publicly available Artificial Intelligence (AI) solution.”
  - `en` (found), line 161: - Under no circumstances should personal identifiable or business sensitive information be entered in to the LLM. Only information that is already available in the public domain should be used. Unles…
  - `de` (missed), line 161: - Unter keinen Umständen sollten personenbezogene identifizierbare oder geschäftlich sensible Informationen in das LLM eingegeben werden. Es sollten nur Informationen verwendet werden, die bereits öf…
  - `es` (missed), line 161: - En ninguna circunstancia debería introducirse en el LLM información personal identificable o información empresarial sensible. Solo debería utilizarse información que ya esté disponible en el domin…
  - `fr` (missed), line 161: - En aucun cas des informations personnelles identifiables ou sensibles pour l'activité ne devraient être saisies dans le LLM. Seules les informations déjà accessibles au public devraient être utilis…
- ground truth (5.4.6 Regarding Large Language Models (LLMs)): “Under no circumstances should personal identifiable or business sensitive information be entered in to the LLM.”
  - `en` (found), line 161: - Under no circumstances should personal identifiable or business sensitive information be entered in to the LLM. Only information that is already available in the public domain should be used. Unles…
  - `de` (missed), line 161: - Unter keinen Umständen sollten personenbezogene identifizierbare oder geschäftlich sensible Informationen in das LLM eingegeben werden. Es sollten nur Informationen verwendet werden, die bereits öf…
  - `es` (missed), line 161: - En ninguna circunstancia debería introducirse en el LLM información personal identificable o información empresarial sensible. Solo debería utilizarse información que ya esté disponible en el domin…
  - `fr` (missed), line 161: - En aucun cas des informations personnelles identifiables ou sensibles pour l'activité ne devraient être saisies dans le LLM. Seules les informations déjà accessibles au public devraient être utilis…

**`credo-risk-021`** — False or misleading information

- ground truth (5.4 Information Governance and Resilience): “LLMs are trained on massive datasets of text and code, and are still under development. They can sometimes generate incorrect or misleading information that can appear correct.”
  - `en` (found), line 155: - LLMs are trained on massive datasets of text and code, and are still under development. They can sometimes generate incorrect or misleading information that can appear correct.
  - `de` (missed), line 155: - LLMs werden mit riesigen Text- und Code-Datensätzen trainiert und befinden sich noch in der Entwicklung. Sie können mitunter falsche oder irreführende Informationen erzeugen, die korrekt erscheinen…
  - `es` (missed), line 155: - Los LLM se entrenan con enormes conjuntos de datos de texto y código, y todavía están en desarrollo. En ocasiones pueden generar información incorrecta o engañosa que puede parecer correcta.
  - `fr` (missed), line 155: - Les LLM sont entraînés sur des ensembles massifs de données textuelles et de code, et sont encore en cours de développement. Ils peuvent parfois générer des informations incorrectes ou trompeuses p…
- ground truth (8 Do's and Don'ts): “Be aware that LLMs are trained on massive datasets of text and code, are still under development, and they can sometimes generate incorrect or misleading information.”
  - `en` (found), line 224: - Be aware that LLMs are trained on massive datasets of text and code, are still under development, and they can sometimes generate incorrect or misleading information.
  - `de` (missed), line 224: - Seien Sie sich bewusst, dass LLMs mit riesigen Text- und Code-Datensätzen trainiert werden, sich noch in der Entwicklung befinden und mitunter falsche oder irreführende Informationen erzeugen könne…
  - `es` (missed), line 224: - Tenga en cuenta que los LLM se entrenan con enormes conjuntos de datos de texto y código, todavía están en desarrollo y en ocasiones pueden generar información incorrecta o engañosa.
  - `fr` (missed), line 224: - Sachez que les LLM sont entraînés sur des ensembles massifs de données textuelles et de code, qu'ils sont encore en cours de développement et qu'ils peuvent parfois générer des informations incorre…

## Consistent losses, explained

Risks found in every run of one language and in no run of another. Rerun noise cannot explain these. 280 found; the first 25 are shown (all are in report.json).

### guy-nhs · `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` — Building services to present a persona of minor

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-contents-aim-to-turn-a-community-against-itself.` — Contents aim to turn a community against itself.

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-criminal-justice/predictive-policing` — Criminal justice/Predictive policing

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

### guy-nhs · `ai-risk-taxonomy-encourage-undue-worker-surveillance` — Encourage undue worker surveillance

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-inciting-unlawful-assemblies` — Inciting unlawful assemblies

Kept in `de` (5/5 runs), lost in `en` (5/5 runs). Main stage: **3 Retrieval**.

- 5 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`, `guy-nhs-en#run-3`, `guy-nhs-en#run-4`, `guy-nhs-en#run-5`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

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
use_cross_encoder: True
```

| Provenance | Value |
|---|---|
| Mapper commit | ca4309a9751e |
| Risk catalogue (fingerprint / checkout commit) | 5c62d8bc9891 / c7a53040c457 |
| Mapper time (sum over runs) | 292.2 min |
| LLM tokens (prompt / completion / calls) | 0 / 0 / 0 |
| Runs with a run record | 20 of 20 |
