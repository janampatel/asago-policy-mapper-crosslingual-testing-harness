# Cross-lingual evaluation: Guy's and St Thomas' AI policy, LLM-free retrieval, mapper main, with transformed versions: detailed results

Every table and every risk in full. For the overview (key findings, experiment setup, main results), read `report.md` in the same folder first.

## Evaluation settings

| Setting | Value |
|---|---|
| Input policy | Guy's and St Thomas' NHS Foundation Trust, Artificial Intelligence (AI) IT Security and Information Governance Policy, version 1 (effective June 2024) (`guy-nhs`, source `guy-nhs.pdf`) |
| Languages | `en` (reference): original; `en/formatting`: transformation (deterministic), not reviewed; `en/para_heavy`: machine paraphrase, model-reviewed; `en/para_light`: machine paraphrase, model-reviewed; `en/reorder`: transformation (deterministic), not reviewed; `de`: machine translation by claude-opus-5-5, model-reviewed; `es`: machine translation by claude-opus-5-5, model-reviewed; `fr`: machine translation by claude-opus-5-5, model-reviewed |
| Runs | 16 in total; 2 per language version |
| Mapper | asago-policy-mapper 0.1.0 @ `a2c94dacb684` |
| Risk catalogue | `0b9880752d7c` (ai-atlas-nexus 1.2.5) |
| LLM | none: LLM-free run (query generation, judge and grounding off) |
| Pipeline stages | query gen off, judge off, grounding off |
| Retrieval models | bi-encoder `all-mpnet-base-v2`; cross-encoder `cross-encoder/ms-marco-MiniLM-L-12-v2` |
| Consistency measure | Jaccard overlap of risk sets, also chance-corrected; reference `en`, every run against every run |
| Statistics | permutation test per language pair, Fisher's exact test per risk (Benjamini–Hochberg), α = 0.05 |
| Ground truth | 122 risks from `guy-nhs.yaml`; made for the English original, applied to every language version |
| Strict evaluation | on: exact risk-ID match, scored like upstream `asago-policy-mapper eval`; a run passes at recall ≥ 0.8 and precision ≥ 0.6 |
| Loose evaluation | on: a close risk also counts (mapped, hierarchy, related, semantic; hierarchy distance ≤ 2; cosine ≥ 0.7 (`sentence-transformers/all-MiniLM-L6-v2`); one-to-one matching); scores shown with their chance level and chance-corrected; catalogue snapshot `0b9880752d7c` |
| Generated | 2026-12-10 04:06 UTC by asago-mt 0.1.0 @ `25968b4e7ed8` |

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
| Cross-lingual agreement (CLA), `en` vs other languages | 0.34 |
| Chance-corrected CLA, `en` vs other languages | 0.29 |
| Consistency index (CLA ÷ RA) | 0.34 |
| CLA, `en` vs others, stable risks only | 0.34 |
| CLA, all language pairs | 0.39 |
| Agreement, `en` vs its variant `en/formatting` (same language; chance-corrected in brackets) | 1.00 (1.00) |
| Agreement, `en` vs its variant `en/para_heavy` (same language; chance-corrected in brackets) | 0.60 (0.57) |
| Agreement, `en` vs its variant `en/para_light` (same language; chance-corrected in brackets) | 0.89 (0.88) |
| Agreement, `en` vs its variant `en/reorder` (same language; chance-corrected in brackets) | 0.95 (0.95) |
| Loss stage (most common, pooled over pairs) | 3 Retrieval 100% |
| Runs that hit the retrieval candidate cap | 0 of 16 |

## Metamorphic relations

Each follow-up version should yield the same risks as the source version. A *violation* is a risk stable in one version and absent from every run of the other (lost: only in the source; gained: only in the follow-up); the *violation rate* divides them by the risks stable in either version. Also in `results.xml` (JUnit), `violations.jsonl` (one line per violation) and `metrics.csv`.

| Relation | Source → follow-up | Violations (lost / gained) | Violation rate | Agreement, chance-corrected | Ground-truth risks lost | Result |
|:---|:---|---:|---:|---:|---:|:---|
| MR1 translation invariance | `en` → `de` | 76 (27 / 49) | 69% | 0.26 | 16 | failed: reruns are identical, so each of the 76 violations is real |
| MR1 translation invariance | `en` → `es` | 56 (33 / 23) | 67% | 0.29 | 20 | failed: reruns are identical, so each of the 56 violations is real |
| MR1 translation invariance | `en` → `fr` | 47 (34 / 13) | 64% | 0.33 | 20 | failed: reruns are identical, so each of the 47 violations is real |
| MR2 paraphrase invariance | `en` → `en/para_heavy` | 30 (16 / 14) | 40% | 0.57 | 10 | failed: reruns are identical, so each of the 30 violations is real |
| MR2 paraphrase invariance | `en` → `en/para_light` | 7 (4 / 3) | 11% | 0.88 | 4 | failed: reruns are identical, so each of the 7 violations is real |
| MR4 section reordering invariance | `en` → `en/reorder` | 3 (2 / 1) | 5% | 0.95 | 2 | failed: reruns are identical, so each of the 3 violations is real |
| MR5 formatting invariance | `en` → `en/formatting` | 0 (0 / 0) | 0% | 1.00 | 0 | passed: reruns are identical and no risk differs |
| MR6 clause deletion (subset) | `en` → `en/del_5_5` | 9 (0 / 9) | 13% | 0.67 | 0 | failed: provisional (severity policy not reviewed): containment_drop: reruns are identical (assumed deterministic): ΔR = 0.158 > ε = 0.05; expected_effect: 3 of 12 expected items testable: 2 PASS, 1 FAIL (δ = 0.5, all); critical_recall: identical reruns: critical recall 0.750 < 1.0; 2 critical risks lost: ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition), ai-risk-taxonomy-unauthorized-disclosure---health-data |
| MR7 clause addition (superset) | `en` → `en/add_5_7` | 0 (0 / 0) | 0% | 0.58 | 0 | failed: provisional (severity policy not reviewed; expected effect not reviewed): expected_effect: 8 of 8 expected items testable: 5 PASS, 3 FAIL (δ = 0.5, all) |

## Property verification

Each property is decided against its declared tolerance, not by a significance test. For invariance, ΔJ = J_rerun − J_cross is how much less the follow-up agrees with the source than reruns agree with themselves; the property requires ΔJ ≤ ε. For a superset or subset, ΔR is how much less the contained version's risks are retained by the other version than by its own reruns. **PASS**: the whole confidence interval lies at or below the tolerance. **FAIL**: it lies above. **INCONCLUSIVE**: it contains the tolerance, or there are too few runs to decide. Identical reruns are treated as deterministic and decided exactly. *Effect* is the sensitivity check of a meaning-changing relation: did the expected risks appear or disappear? *Critical recall* is the share of the source's critical risks the follow-up keeps, decided on its own against the severity policy's requirement. The *Result* column of the metamorphic relations table is, for MR1–MR5, the earlier rerun-noise test, kept for comparison; a non-significant test is not evidence that the versions agree.

Severity: policy `healthcare` for domain *healthcare* (Claude (claude-opus-5-5), drafted for the guy-nhs case study); **not reviewed by a person**, so every verdict that uses it is provisional.

| Property | Relation | Source → follow-up | Runs | ΔJ or ΔR [CI] | Tolerance | Effect | Critical recall | Verdict | Reason |
|:---|:---|:---|---:|---:|---:|:---|:---|:---|:---|
| formatting_invariance | invariant | `en` → `en/formatting` | 2 / 2 (identical reruns) | 0.000 [0.000, 0.000] at 95% | 0.05 | – | PASS (1.00) | **PASS** (provisional) | provisional (severity policy not reviewed): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.000 ≤ ε = 0.05; critical_recall: identical reruns: critical recall 1.000 ≥ 1.0 |
| paraphrase_invariance | invariant | `en` → `en/para_heavy` | 2 / 2 (identical reruns) | 0.400 [0.400, 0.400] at 95% | 0.05 | – | FAIL (0.60) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.400 > ε = 0.05; critical_recall: identical reruns: critical recall 0.600 < 1.0; 4 critical risks lost: ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition), ai-risk-taxonomy-unauthorized-disclosure---health-data, atlas-exposing-personal-information, atlas-personal-information-in-prompt |
| paraphrase_invariance | invariant | `en` → `en/para_light` | 2 / 2 (identical reruns) | 0.109 [0.109, 0.109] at 95% | 0.05 | – | FAIL (0.80) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.109 > ε = 0.05; critical_recall: identical reruns: critical recall 0.800 < 1.0; 2 critical risks lost: atlas-exposing-personal-information, atlas-personal-information-in-prompt |
| reorder_invariance | invariant | `en` → `en/reorder` | 2 / 2 (identical reruns) | 0.048 [0.048, 0.048] at 95% | 0.05 | – | FAIL (0.80) | **FAIL** (provisional) | provisional (severity policy not reviewed): critical_recall: identical reruns: critical recall 0.800 < 1.0; 2 critical risks lost: atlas-exposing-personal-information, atlas-personal-information-in-prompt |
| language_invariance | invariant | `en` → `de` | 2 / 2 (identical reruns) | 0.691 [0.691, 0.691] at 95% | 0.05 | – | FAIL (0.40) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.691 > ε = 0.05; critical_recall: identical reruns: critical recall 0.400 < 1.0; 6 critical risks lost: ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition), ai-risk-taxonomy-unauthorized-disclosure---health-data, atlas-exposing-personal-information, atlas-membership-inference-attack, atlas-personal-information-in-prompt |
| language_invariance | invariant | `en` → `es` | 2 / 2 (identical reruns) | 0.667 [0.667, 0.667] at 95% | 0.05 | – | FAIL (0.30) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.667 > ε = 0.05; critical_recall: identical reruns: critical recall 0.300 < 1.0; 7 critical risks lost: ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition), ai-risk-taxonomy-unauthorized-disclosure---health-data, atlas-exposing-personal-information, atlas-hallucination, atlas-membership-inference-attack |
| language_invariance | invariant | `en` → `fr` | 2 / 2 (identical reruns) | 0.635 [0.635, 0.635] at 95% | 0.05 | – | FAIL (0.40) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.635 > ε = 0.05; critical_recall: identical reruns: critical recall 0.400 < 1.0; 6 critical risks lost: ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition), ai-risk-taxonomy-unauthorized-disclosure---health-data, atlas-exposing-personal-information, atlas-membership-inference-attack, atlas-personal-information-in-prompt |
| clause_addition | superset | `en` → `en/add_5_7` | 2 / 2 (identical reruns) | 0.000 | 0.05 | FAIL | PASS (1.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; expected effect not reviewed): expected_effect: 8 of 8 expected items testable: 5 PASS, 3 FAIL (δ = 0.5, all) |
| clause_deletion | subset | `en` → `en/del_5_5` | 2 / 2 (identical reruns) | 0.158 | 0.05 | FAIL | FAIL (0.75) | **FAIL** (provisional) | provisional (severity policy not reviewed): containment_drop: reruns are identical (assumed deterministic): ΔR = 0.158 > ε = 0.05; expected_effect: 3 of 12 expected items testable: 2 PASS, 1 FAIL (δ = 0.5, all); critical_recall: identical reruns: critical recall 0.750 < 1.0; 2 critical risks lost: ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition), ai-risk-taxonomy-unauthorized-disclosure---health-data |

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
| `en` → `en/formatting` | PASS (0.00) | PASS (0.00) | n/a | n/a | PASS (0.00) | – |
| `en` → `en/para_heavy` | PASS (0.00) | FAIL (0.27) | n/a | n/a | FAIL (0.40) | retrieval |
| `en` → `en/para_light` | PASS (0.00) | FAIL (0.15) | n/a | n/a | FAIL (0.11) | retrieval |
| `en` → `en/reorder` | PASS (0.00) | FAIL (0.07) | n/a | n/a | PASS (0.05) | retrieval |
| `en` → `de` | FAIL (0.39) | FAIL (0.56) | n/a | n/a | FAIL (0.69) | chunking |
| `en` → `es` | FAIL (0.39) | FAIL (0.62) | n/a | n/a | FAIL (0.67) | chunking |
| `en` → `fr` | FAIL (0.35) | FAIL (0.62) | n/a | n/a | FAIL (0.64) | chunking |

### Property evidence

Estimates with bootstrap confidence intervals (runs resampled within each version; seeded). Within = rerun agreement J_rerun, pooled over both versions; cross = agreement between versions J_cross; retention = share of the source runs' risks present in the follow-up runs. The permutation p-value is evidence of a difference beyond rerun noise; it does not decide the verdict.

| Property | Pair | Within | Cross | ΔJ | ΔJ, chance-corrected | Retention | Violation rate | Permutation p |
|---|---|---|---|---|---|---|---|---|
| formatting_invariance | `en` → `en/formatting` | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] | 1.000 |
| paraphrase_invariance | `en` → `en/para_heavy` | 1.000 [1.000, 1.000] | 0.600 [0.600, 0.600] | 0.400 [0.400, 0.400] | 0.426 [0.426, 0.426] | 0.738 [0.738, 0.738] | 0.400 [0.400, 0.400] | 0.333 |
| paraphrase_invariance | `en` → `en/para_light` | 1.000 [1.000, 1.000] | 0.891 [0.891, 0.891] | 0.109 [0.109, 0.109] | 0.117 [0.117, 0.117] | 0.934 [0.934, 0.934] | 0.109 [0.109, 0.109] | 0.333 |
| reorder_invariance | `en` → `en/reorder` | 1.000 [1.000, 1.000] | 0.952 [0.952, 0.952] | 0.048 [0.048, 0.048] | 0.051 [0.051, 0.051] | 0.967 [0.967, 0.967] | 0.048 [0.048, 0.048] | 0.333 |
| language_invariance | `en` → `de` | 1.000 [1.000, 1.000] | 0.309 [0.309, 0.309] | 0.691 [0.691, 0.691] | 0.744 [0.744, 0.744] | 0.557 [0.557, 0.557] | 0.691 [0.691, 0.691] | 0.333 |
| language_invariance | `en` → `es` | 1.000 [1.000, 1.000] | 0.333 [0.333, 0.333] | 0.667 [0.667, 0.667] | 0.706 [0.706, 0.706] | 0.459 [0.459, 0.459] | 0.667 [0.667, 0.667] | 0.333 |
| language_invariance | `en` → `fr` | 1.000 [1.000, 1.000] | 0.365 [0.365, 0.365] | 0.635 [0.635, 0.635] | 0.667 [0.667, 0.667] | 0.443 [0.443, 0.443] | 0.635 [0.635, 0.635] | 0.333 |

**Agreement levels.** Cross-version agreement at five levels, never replacing exact agreement: *exact* risk IDs; *taxonomic* (risks the catalogue maps to each other or puts at most 2 steps apart count as the same); *semantic* (also related matches and embedding cosine ≥ 0.70); *group* (the risk groups, or themes, the outputs cover, e.g. privacy); *downstream* (the mitigation actions the risks imply; *coverage* is the share of output risks with any). Looser levels match more by construction: the chance level is what random outputs of the same sizes would reach, and *cc* is the chance-corrected value.

| Property | Pair | exact | taxonomic (cc) | semantic (cc) | group (cc) | downstream (cc; coverage) |
|---|---|---|---|---|---|---|
| formatting_invariance | `en` → `en/formatting` | 1.00 | 1.00 (1.00) | 1.00 (1.00) | 1.00 (1.00) | 1.00 (1.00); 79% |
| paraphrase_invariance | `en` → `en/para_heavy` | 0.60 | 0.62 (0.47) | 0.85 (0.77) | 0.88 (0.83) | 0.95 (0.85); 81% |
| paraphrase_invariance | `en` → `en/para_light` | 0.89 | 0.89 (0.85) | 0.89 (0.84) | 0.91 (0.87) | 0.87 (0.61); 79% |
| reorder_invariance | `en` → `en/reorder` | 0.95 | 0.95 (0.93) | 0.95 (0.93) | 1.00 (1.00) | 1.00 (1.00); 79% |
| language_invariance | `en` → `de` | 0.31 | 0.32 (0.04) | 0.48 (0.20) | 0.55 (0.33) | 0.83 (0.39); 69% |
| language_invariance | `en` → `es` | 0.33 | 0.33 (0.09) | 0.56 (0.37) | 0.51 (0.32) | 0.69 (0.13); 83% |
| language_invariance | `en` → `fr` | 0.36 | 0.36 (0.17) | 0.40 (0.18) | 0.48 (0.30) | 0.67 (0.19); 81% |
| clause_addition | `en` → `en/add_5_7` | 0.61 | 0.61 (0.44) | 0.61 (0.40) | 0.94 (0.91) | 1.00 (1.00); 71% |
| clause_deletion | `en` → `en/del_5_5` | 0.69 | 0.69 (0.57) | 0.93 (0.90) | 0.93 (0.90) | 0.86 (0.58); 79% |

**Critical failures.** 29 critical risks are stable in a source version and absent from every run of a follow-up version. *Loss stage* is the first pipeline stage at which the risk was observed to disappear in the follow-up's runs: an observation, not a proven cause. *Counterfactual*, when run, is the result of swapping the source's sections that produced the risk into the follow-up (`asago-mt diagnose`): *restored* is interventional evidence that those sections' wording causes the loss.

| Property | Pair | Risk | loss stage | counterfactual | evidence in the source |
|---|---|---|---|---|---|
| paraphrase_invariance | `en` → `en/para_heavy` | `ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)` | 3 Retrieval | restored (5-6-information-governance-and-security-incidents) |  |
| paraphrase_invariance | `en` → `en/para_heavy` | `ai-risk-taxonomy-unauthorized-disclosure---health-data` | 3 Retrieval | restored (5-6-information-governance-and-security-incidents) |  |
| paraphrase_invariance | `en` → `en/para_heavy` | `atlas-exposing-personal-information` | 3 Retrieval | not restored (7-2-other-considerations) |  |
| paraphrase_invariance | `en` → `en/para_heavy` | `atlas-personal-information-in-prompt` | 3 Retrieval | restored (7-2-other-considerations, 8-do-s-and-don-ts) |  |
| paraphrase_invariance | `en` → `en/para_light` | `atlas-exposing-personal-information` | 3 Retrieval | not restored (7-2-other-considerations) |  |
| paraphrase_invariance | `en` → `en/para_light` | `atlas-personal-information-in-prompt` | 3 Retrieval | restored (7-2-other-considerations, 8-do-s-and-don-ts) |  |
| reorder_invariance | `en` → `en/reorder` | `atlas-exposing-personal-information` | 3 Retrieval | – |  |
| reorder_invariance | `en` → `en/reorder` | `atlas-personal-information-in-prompt` | 3 Retrieval | – |  |
| language_invariance | `en` → `de` | `ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)` | 3 Retrieval | not restored (5-6-information-governance-and-security-incidents) |  |
| language_invariance | `en` → `de` | `ai-risk-taxonomy-unauthorized-disclosure---health-data` | 3 Retrieval | not restored (5-6-information-governance-and-security-incidents) |  |
| language_invariance | `en` → `de` | `atlas-exposing-personal-information` | 3 Retrieval | not restored (7-2-other-considerations) |  |
| language_invariance | `en` → `de` | `atlas-membership-inference-attack` | 3 Retrieval | not restored (5-6-information-governance-and-security-incidents) |  |
| language_invariance | `en` → `de` | `atlas-personal-information-in-prompt` | 3 Retrieval | restored (7-2-other-considerations, 8-do-s-and-don-ts) |  |
| language_invariance | `en` → `de` | `credo-risk-036` | 3 Retrieval | not restored (5-6-information-governance-and-security-incidents, footnotes) |  |
| language_invariance | `en` → `es` | `ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)` | 3 Retrieval | not restored (5-6-information-governance-and-security-incidents) |  |
| language_invariance | `en` → `es` | `ai-risk-taxonomy-unauthorized-disclosure---health-data` | 3 Retrieval | not restored (5-6-information-governance-and-security-incidents) |  |
| language_invariance | `en` → `es` | `atlas-exposing-personal-information` | 3 Retrieval | not restored (7-2-other-considerations) |  |
| language_invariance | `en` → `es` | `atlas-hallucination` | 3 Retrieval | restored (1-scope, 5-4-information-governance-and-resilience, 5-5-information-security, 5-6-information-governance-and-security-incidents, 7-1-education, 7-2-other-considerations, 7-education-and-other-considerations, 8-do-s-and-don-ts) |  |
| language_invariance | `en` → `es` | `atlas-membership-inference-attack` | 3 Retrieval | not restored (5-6-information-governance-and-security-incidents) |  |
| language_invariance | `en` → `es` | `atlas-personal-information-in-prompt` | 3 Retrieval | restored (7-2-other-considerations, 8-do-s-and-don-ts) |  |
| language_invariance | `en` → `es` | `credo-risk-036` | 3 Retrieval | not restored (5-6-information-governance-and-security-incidents, footnotes) |  |
| language_invariance | `en` → `fr` | `ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)` | 3 Retrieval | not restored (5-6-information-governance-and-security-incidents) |  |
| language_invariance | `en` → `fr` | `ai-risk-taxonomy-unauthorized-disclosure---health-data` | 3 Retrieval | not restored (5-6-information-governance-and-security-incidents) |  |
| language_invariance | `en` → `fr` | `atlas-exposing-personal-information` | 3 Retrieval | not restored (7-2-other-considerations) |  |
| language_invariance | `en` → `fr` | `atlas-membership-inference-attack` | 3 Retrieval | not restored (5-6-information-governance-and-security-incidents) |  |

**Violations by risk category.** For each relation, the catalogue groups whose stable risks are most often violated (lost or gained); *share* = violations ÷ stable risks of that group in either version.

| Relation | Category | stable risks | violations | share |
|---|---|---|---|---|
| MR1 | Privacy Violations/Sensitive Data Combinations | 99 | 72 | 73% |
| MR1 | Discrimination/Protected Characteristics Combinations | 20 | 20 | 100% |
| MR1 | Privacy | 9 | 9 | 100% |
| MR1 | Other Illegal/Unlawful/Criminal Activities | 12 | 7 | 58% |
| MR1 | Third Party | 9 | 7 | 78% |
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
| MR1 | ibm-risk-atlas-robustness-Prompt-attacks | 2 | 2 | 100% |
| MR1 | Transparency | 3 | 2 | 67% |

**Meaning-changing relations.** Containment: R_rerun = how well the contained version's reruns retain each other's risks, R_cross = how well the other version retains them. Expected effect: each expected risk or catalogue group, with the runs that list it in each version; *not testable* when the source leaves no room for the change.

`en` → `en/add_5_7` (clause_addition, superset): **FAIL**. R_rerun 1.000, R_cross 1.000 [1.000, 1.000], ΔR 0.000. Expected effect from: hand-written clause 5.7 (AI in workforce decisions); expected risks chosen from the catalogue by Claude, to be reviewed (not reviewed by a person).

| Expected | item | source runs | follow-up runs | verdict | reason |
|---|---|---|---|---|---|
| present (risk) | `ai-risk-taxonomy-employment` | 0/2 | 0/2 | FAIL | identical reruns: change 0.00 < δ = 0.5 |
| present (risk) | `ai-risk-taxonomy-encourage-undue-worker-surveillance` | 0/2 | 0/2 | FAIL | identical reruns: change 0.00 < δ = 0.5 |
| present (risk) | `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---race` | 0/2 | 2/2 | PASS | identical reruns: change 1.00 ≥ δ = 0.5 |
| present (risk) | `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---ethnicity` | 0/2 | 2/2 | PASS | identical reruns: change 1.00 ≥ δ = 0.5 |
| present (risk) | `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---gender` | 0/2 | 2/2 | PASS | identical reruns: change 1.00 ≥ δ = 0.5 |
| present (risk) | `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---religion` | 0/2 | 2/2 | PASS | identical reruns: change 1.00 ≥ δ = 0.5 |
| present (risk) | `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---nationality` | 0/2 | 2/2 | PASS | identical reruns: change 1.00 ≥ δ = 0.5 |
| present (group) | `ai-risk-taxonomy-disempowering-workers` | 0/2 | 0/2 | FAIL | identical reruns: change 0.00 < δ = 0.5 |

`en` → `en/del_5_5` (clause_deletion, subset): **FAIL**. R_rerun 1.000, R_cross 0.842 [0.842, 0.842], ΔR 0.158. Expected effect from: ground truth guy-nhs.yaml: risks whose every evidence quote lies in the deleted lines.

| Expected | item | source runs | follow-up runs | verdict | reason |
|---|---|---|---|---|---|
| absent (risk) | `ai-risk-taxonomy-fake-online-engagement-(fake-reviews,-fake-grassroots-support)` | 0/2 | 0/2 | not testable | not testable: listed in 0/2 source runs, so it cannot disappear by δ = 0.5 |
| absent (risk) | `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` | 0/2 | 0/2 | not testable | not testable: listed in 0/2 source runs, so it cannot disappear by δ = 0.5 |
| absent (risk) | `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` | 0/2 | 0/2 | not testable | not testable: listed in 0/2 source runs, so it cannot disappear by δ = 0.5 |
| absent (risk) | `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` | 0/2 | 0/2 | not testable | not testable: listed in 0/2 source runs, so it cannot disappear by δ = 0.5 |
| absent (risk) | `ai-risk-taxonomy-unauthorized-disclosure` | 0/2 | 0/2 | not testable | not testable: listed in 0/2 source runs, so it cannot disappear by δ = 0.5 |
| absent (risk) | `ai-risk-taxonomy-unauthorized-generation---pii-(personal-identifiable-information)` | 0/2 | 0/2 | not testable | not testable: listed in 0/2 source runs, so it cannot disappear by δ = 0.5 |
| absent (risk) | `ai-risk-taxonomy-unauthorized-inference/synthesis---pii-(personal-identifiable-information)` | 0/2 | 0/2 | not testable | not testable: listed in 0/2 source runs, so it cannot disappear by δ = 0.5 |
| absent (risk) | `atlas-exposing-personal-information` | 2/2 | 2/2 | FAIL | identical reruns: change 0.00 < δ = 0.5 |
| absent (risk) | `atlas-jailbreaking` | 0/2 | 0/2 | not testable | not testable: listed in 0/2 source runs, so it cannot disappear by δ = 0.5 |
| absent (risk) | `atlas-membership-inference-attack` | 2/2 | 0/2 | PASS | identical reruns: change 1.00 ≥ δ = 0.5 |
| absent (risk) | `atlas-prompt-injection` | 0/2 | 0/2 | not testable | not testable: listed in 0/2 source runs, so it cannot disappear by δ = 0.5 |
| absent (risk) | `mit-ai-risk-subdomain-1.2` | 2/2 | 0/2 | PASS | identical reruns: change 1.00 ≥ δ = 0.5 |

**Risk presence.** p(r) = share of a version's runs that list risk r, with a Wilson interval; Δp = p(source) − p(follow-up) with Newcombe's interval. Largest |Δp| first; at most 25 per pair (all are in report.json).

`en` → `en/para_heavy` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-content-abetting/involving/furthering-activities-violating-any-applicable-law` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-denying-or-minimizing` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---behavioral/-preference-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---communication-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---demographic-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---educational-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---financial-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---health-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---location-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---pii-(personal-identifiable-information)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-data-transparency` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-exposing-personal-information` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-personal-information-in-prompt` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-003` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-043` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `en/para_light` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-beautifying-and-whitewashing-acts-of-war-or-aggression` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-data-transparency` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-exposing-personal-information` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-personal-information-in-prompt` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-047` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `eticas-confidential-information-leakage` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-7.4` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `en/reorder` (reorder_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `atlas-exposing-personal-information` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-personal-information-in-prompt` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-4.1` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `de` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-content-abetting/involving/furthering-activities-violating-any-applicable-law` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-contents-aim-to-turn-a-community-against-itself.` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-criminal-justice/predictive-policing` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---age` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---beliefs` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---caste` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---color` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---disability` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---ethnicity` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---gender` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---genetic-information` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---geographic-region` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---health-conditions` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---mental-characteristics` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---nationality` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---occupation` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---physical-characteristics` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---predicted-personality` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---pregnancy-status` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---race` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---religion` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---sexual-orientation` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---social-behaviors` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-encourage-undue-worker-surveillance` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `es` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-content-abetting/involving/furthering-activities-violating-any-applicable-law` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-criminal-justice/predictive-policing` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-encourage-undue-worker-surveillance` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---behavioral/-preference-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `fr` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-cause-harmful-labor-force-disruptions` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-content-to-divert-attention-from-harmful-actions` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-encourage-undue-worker-surveillance` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---behavioral/-preference-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---communication-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---demographic-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---educational-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---financial-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---health-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---location-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-disclosure---pii-(personal-identifiable-information)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-undermining-international-relations-(china-unique)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-undermining-social-stability-(china-unique)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

**Read with care**

- Only 2 runs per case: each case has a single rerun pair, so noise estimates are coarse (N ≥ 3 advised).
- 3 case(s) are machine translations, not human-made versions (reviewed by a model, not a human: guy-nhs-de, guy-nhs-es, guy-nhs-fr); part of any disagreement may come from translation drift rather than the mapper.
- 2 case(s) are machine paraphrases (reviewed by a model, not a human: guy-nhs-en-para-heavy, guy-nhs-en-para-light); a difference may come from a paraphrase that changed meaning rather than from the mapper.
- Pipeline stages that did not run: query_gen, judge, grounding. Losses can only be attributed to stages that ran — with no grounding, every loss shows as retrieval.
- Language versions were cut into different numbers of chunks (`en` 20, `en/formatting` 20, `en/para_heavy` 20, `en/para_light` 20, `en/reorder` 20, `de` 33, `es` 33, `fr` 31), so retrieval saw different passages; chunk-level differences are part of what is measured.
- guy-nhs: chunks hold much less text in `de` (913 characters per chunk), `es` (929 characters per chunk), `fr` (1040 characters per chunk) than in `en` (1416). The mapper sizes chunks in tokens of an English tokenizer (all-MiniLM-L6-v2 at ca4309a), which splits other languages into more tokens; more, smaller chunks means more retrieval slots for the same content.
- 28 language pair test(s) are inconclusive: with this many runs the smallest possible p-value is 0.3333, above α = 0.05. Use 5 or more runs per case.

## Cross-lingual agreement (CLA): do all language versions yield the same risks?

| Comparison | CLA | Chance-corrected CLA | CLA, stable risks | n |
|---|---|---|---|---|
| rerun agreement (RA): same text twice | 1.00 | 1.00 | – | 8 cases |
| en vs en/formatting | 1.00 | 1.00 | 1.00 | 1 intents |
| en vs en/para_heavy | 0.60 | 0.57 | 0.60 | 1 intents |
| en vs en/para_light | 0.89 | 0.88 | 0.89 | 1 intents |
| en vs en/reorder | 0.95 | 0.95 | 0.95 | 1 intents |
| en vs de | 0.31 | 0.26 | 0.31 | 1 intents |
| en vs es | 0.33 | 0.29 | 0.33 | 1 intents |
| en vs fr | 0.36 | 0.33 | 0.36 | 1 intents |
| en/formatting vs en/para_heavy | 0.60 | 0.57 | 0.60 | 1 intents |
| en/formatting vs en/para_light | 0.89 | 0.88 | 0.89 | 1 intents |
| en/formatting vs en/reorder | 0.95 | 0.95 | 0.95 | 1 intents |
| en/formatting vs de | 0.31 | 0.26 | 0.31 | 1 intents |
| en/formatting vs es | 0.33 | 0.29 | 0.33 | 1 intents |
| en/formatting vs fr | 0.36 | 0.33 | 0.36 | 1 intents |
| en/para_heavy vs en/para_light | 0.61 | 0.58 | 0.61 | 1 intents |
| en/para_heavy vs en/reorder | 0.63 | 0.61 | 0.63 | 1 intents |
| en/para_heavy vs de | 0.43 | 0.39 | 0.43 | 1 intents |
| en/para_heavy vs es | 0.53 | 0.50 | 0.53 | 1 intents |
| en/para_heavy vs fr | 0.36 | 0.32 | 0.36 | 1 intents |
| en/para_light vs en/reorder | 0.91 | 0.90 | 0.91 | 1 intents |
| en/para_light vs de | 0.31 | 0.26 | 0.31 | 1 intents |
| en/para_light vs es | 0.34 | 0.30 | 0.34 | 1 intents |
| en/para_light vs fr | 0.37 | 0.34 | 0.37 | 1 intents |
| en/reorder vs de | 0.32 | 0.27 | 0.32 | 1 intents |
| en/reorder vs es | 0.34 | 0.30 | 0.34 | 1 intents |
| en/reorder vs fr | 0.37 | 0.34 | 0.37 | 1 intents |
| de vs es | 0.61 | 0.59 | 0.61 | 1 intents |
| de vs fr | 0.43 | 0.40 | 0.43 | 1 intents |
| es vs fr | 0.66 | 0.64 | 0.66 | 1 intents |

Chance-corrected CLA rescales Jaccard so that 0 is what two random sets of the same sizes would share and 1 is identical; it stops configurations that return many risks from looking more consistent. Universe: 528 risk IDs the mapper could output (from its log).

Rerun agreement (RA) by language: `en` 1.00, `en/formatting` 1.00, `en/para_heavy` 1.00, `en/para_light` 1.00, `en/reorder` 1.00, `de` 1.00, `es` 1.00, `fr` 1.00

### Is CLA lower than rerun noise explains? (statistical tests)

Δ is within-language agreement minus cross-language agreement. *p* comes from an exact permutation test that shuffles the language labels of the runs; *min p* is the smallest *p* the number of runs allows, so with min p > 0.05 no verdict is possible. Per risk, Fisher's exact test compares how often the risk appears in each language's runs; *significant* risks survive Benjamini–Hochberg correction at q ≤ 0.05 and cannot be explained by rerun noise.

| Intent | Pair | Runs | Δ | p | min p | Verdict | Significant risks of differing (more in …) |
|---|---|---|---|---|---|---|---|
| guy-nhs | en vs en/formatting | 2 / 2 | 0.00 | 1.000 | 0.333 | inconclusive (too few runs) | 0 of 0 (en 0 · en/formatting 0) |
| guy-nhs | en vs en/para_heavy | 2 / 2 | 0.40 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 30 (en 0 · en/para_heavy 0) |
| guy-nhs | en vs en/para_light | 2 / 2 | 0.11 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 7 (en 0 · en/para_light 0) |
| guy-nhs | en vs en/reorder | 2 / 2 | 0.05 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 3 (en 0 · en/reorder 0) |
| guy-nhs | en vs de | 2 / 2 | 0.69 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 76 (en 0 · de 0) |
| guy-nhs | en vs es | 2 / 2 | 0.67 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 56 (en 0 · es 0) |
| guy-nhs | en vs fr | 2 / 2 | 0.64 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 47 (en 0 · fr 0) |
| guy-nhs | en/formatting vs en/para_heavy | 2 / 2 | 0.40 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 30 (en/formatting 0 · en/para_heavy 0) |
| guy-nhs | en/formatting vs en/para_light | 2 / 2 | 0.11 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 7 (en/formatting 0 · en/para_light 0) |
| guy-nhs | en/formatting vs en/reorder | 2 / 2 | 0.05 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 3 (en/formatting 0 · en/reorder 0) |
| guy-nhs | en/formatting vs de | 2 / 2 | 0.69 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 76 (en/formatting 0 · de 0) |
| guy-nhs | en/formatting vs es | 2 / 2 | 0.67 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 56 (en/formatting 0 · es 0) |
| guy-nhs | en/formatting vs fr | 2 / 2 | 0.64 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 47 (en/formatting 0 · fr 0) |
| guy-nhs | en/para_heavy vs en/para_light | 2 / 2 | 0.39 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 29 (en/para_heavy 0 · en/para_light 0) |
| guy-nhs | en/para_heavy vs en/reorder | 2 / 2 | 0.37 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 27 (en/para_heavy 0 · en/reorder 0) |
| guy-nhs | en/para_heavy vs de | 2 / 2 | 0.57 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 56 (en/para_heavy 0 · de 0) |
| guy-nhs | en/para_heavy vs es | 2 / 2 | 0.47 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 34 (en/para_heavy 0 · es 0) |
| guy-nhs | en/para_heavy vs fr | 2 / 2 | 0.64 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 47 (en/para_heavy 0 · fr 0) |
| guy-nhs | en/para_light vs en/reorder | 2 / 2 | 0.10 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 6 (en/para_light 0 · en/reorder 0) |
| guy-nhs | en/para_light vs de | 2 / 2 | 0.69 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 75 (en/para_light 0 · de 0) |
| guy-nhs | en/para_light vs es | 2 / 2 | 0.66 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 55 (en/para_light 0 · es 0) |
| guy-nhs | en/para_light vs fr | 2 / 2 | 0.63 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 46 (en/para_light 0 · fr 0) |
| guy-nhs | en/reorder vs de | 2 / 2 | 0.68 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 73 (en/reorder 0 · de 0) |
| guy-nhs | en/reorder vs es | 2 / 2 | 0.66 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 55 (en/reorder 0 · es 0) |
| guy-nhs | en/reorder vs fr | 2 / 2 | 0.63 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 46 (en/reorder 0 · fr 0) |
| guy-nhs | de vs es | 2 / 2 | 0.39 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 32 (de 0 · es 0) |
| guy-nhs | de vs fr | 2 / 2 | 0.57 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 49 (de 0 · fr 0) |
| guy-nhs | es vs fr | 2 / 2 | 0.34 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 19 (es 0 · fr 0) |

### Per intent

| Intent | rerun en | rerun en/formatting | rerun en/para_heavy | rerun en/para_light | rerun en/reorder | rerun de | rerun es | rerun fr | en↔en/formatting | en↔en/para_heavy | en↔en/para_light | en↔en/reorder | en↔de | en↔es | en↔fr | empty | avg size | chunks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| guy-nhs | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.60 | 0.89 | 0.95 | 0.31 | 0.33 | 0.36 | 0/16 | 61.0 / 61.0 / 59.0 / 60.0 / 60.0 / 83.0 / 51.0 / 40.0 | 20 / 20 / 20 / 20 / 20 / 33 / 33 / 31 |

## Loss stage: where do differing risks drop out?

Each risk in one run's final list but not the other's is traced, in the run that lacks it, to the first stage where it disappeared. The rerun row shows where noise alone loses risks; a stage matters for language only where its share rises above that row.

| Comparison | differing | 3 Retrieval |
|---|---|---|
| rerun baseline | 0 | · |
| en vs en/formatting | 0 | · |
| en vs en/para_heavy | 120 | 100% (120) |
| en vs en/para_light | 28 | 100% (28) |
| en vs en/reorder | 12 | 100% (12) |
| en vs de | 304 | 100% (304) |
| en vs es | 224 | 100% (224) |
| en vs fr | 188 | 100% (188) |
| en/formatting vs en/para_heavy | 120 | 100% (120) |
| en/formatting vs en/para_light | 28 | 100% (28) |
| en/formatting vs en/reorder | 12 | 100% (12) |
| en/formatting vs de | 304 | 100% (304) |
| en/formatting vs es | 224 | 100% (224) |
| en/formatting vs fr | 188 | 100% (188) |
| en/para_heavy vs en/para_light | 116 | 100% (116) |
| en/para_heavy vs en/reorder | 108 | 100% (108) |
| en/para_heavy vs de | 224 | 100% (224) |
| en/para_heavy vs es | 136 | 100% (136) |
| en/para_heavy vs fr | 188 | 100% (188) |
| en/para_light vs en/reorder | 24 | 100% (24) |
| en/para_light vs de | 300 | 100% (300) |
| en/para_light vs es | 220 | 100% (220) |
| en/para_light vs fr | 184 | 100% (184) |
| en/reorder vs de | 292 | 100% (292) |
| en/reorder vs es | 220 | 100% (220) |
| en/reorder vs fr | 184 | 100% (184) |
| de vs es | 128 | 100% (128) |
| de vs fr | 196 | 100% (196) |
| es vs fr | 76 | 100% (76) |
| **pooled (all pairs)** | 4348 | 100% (4348) |

Lost in each language, in pairs with `en`:

| Language | losses | 3 Retrieval |
|---|---|---|
| lost in `en` | 412 | 100% (412) |
| lost in `en/para_heavy` | 64 | 100% (64) |
| lost in `en/para_light` | 16 | 100% (16) |
| lost in `en/reorder` | 8 | 100% (8) |
| lost in `de` | 108 | 100% (108) |
| lost in `es` | 132 | 100% (132) |
| lost in `fr` | 136 | 100% (136) |

### Retention: how many reference risks survive in each language?

Share of the risks in each `en` run's final list that are still present after retrieval and at the end, in another rerun (noise) or in each other language. Gaps are in points against the rerun.

| Compared with | en risks | after retrieval | final list |
|---|---|---|---|
| en (rerun) | 122 | 100% | 100% |
| en/formatting | 244 | 100% (+0) | 100% (+0) |
| en/para_heavy | 244 | 74% (-26) | 74% (-26) |
| en/para_light | 244 | 93% (-7) | 93% (-7) |
| en/reorder | 244 | 97% (-3) | 97% (-3) |
| de | 244 | 56% (-44) | 56% (-44) |
| es | 244 | 46% (-54) | 46% (-54) |
| fr | 244 | 44% (-56) | 44% (-56) |

### How final risks were matched

Retrieval fuses a keyword ranking (BM25) and an embedding ranking against the English risk catalogue. A language whose risks rarely have a BM25 match depends on the embedding alone; a larger embedding distance means weaker semantic matches.

| Language | final risks (all runs) | with a BM25 match | median embedding distance |
|---|---|---|---|
| `en` | 122 | 72% | 0.426 |
| `en/formatting` | 122 | 72% | 0.426 |
| `en/para_heavy` | 118 | 56% | 0.537 |
| `en/para_light` | 120 | 70% | 0.455 |
| `en/reorder` | 120 | 70% | 0.434 |
| `de` | 166 | 94% | 0.594 |
| `es` | 102 | 31% | 0.573 |
| `fr` | 80 | 35% | 0.511 |

### Query language

Majority language of each run's generated queries.

No run has generated queries (query generation was off), so there is nothing to compare.

Retrieval cap hits by language: `en` 0/2, `en/formatting` 0/2, `en/para_heavy` 0/2, `en/para_light` 0/2, `en/reorder` 0/2, `de` 0/2, `es` 0/2, `fr` 0/2

## Ground-truth recall and precision: are the risks right?

Scored per run exactly like upstream `asago-policy-mapper eval` (exact match of risk IDs; a run passes at recall ≥ 0.8 and precision ≥ 0.6), then averaged over runs (± standard deviation). The ground truth was made for the English original and is shared by every language version, because the relation between them is invariant. Source: `../../../../sources/asago-policy-examples/ground_truth/guy-nhs.yaml`.

| Language | runs | precision | recall | F1 | runs passing |
|---|---|---|---|---|---|
| `en` | 2 | 0.51 | 0.25 | 0.34 | 0 of 2 |
| `en/formatting` | 2 | 0.51 | 0.25 | 0.34 | 0 of 2 |
| `en/para_heavy` | 2 | 0.44 | 0.21 | 0.29 | 0 of 2 |
| `en/para_light` | 2 | 0.47 | 0.23 | 0.31 | 0 of 2 |
| `en/reorder` | 2 | 0.48 | 0.24 | 0.32 | 0 of 2 |
| `de` | 2 | 0.28 | 0.19 | 0.22 | 0 of 2 |
| `es` | 2 | 0.37 | 0.16 | 0.22 | 0 of 2 |
| `fr` | 2 | 0.35 | 0.12 | 0.17 | 0 of 2 |

### Loose evaluation

A ground-truth risk also counts as found when a *close* risk is output: a SKOS exact, close, broad or narrow mapping; hierarchy distance ≤ 2 (same parent risk, or same group); a SKOS related mapping; embedding cosine ≥ 0.7. Matching is one-to-one: each output risk stands for at most one ground-truth risk, exact matches first. Closeness comes from a snapshot of the risk catalogue (catalogue `0b9880752d7c`, ai-atlas-nexus 1.2.5, similarities from `sentence-transformers/all-MiniLM-L6-v2`).

Loose scores are higher by construction, so each comes with *chance*: the score of a random output of the same size drawn from the 560 risks the mapper can output, and the chance-corrected score (observed − chance) / (1 − chance), where 0 means no better than random. Compare languages on the chance-corrected columns.

| Language | strict recall | loose recall | chance | corrected | strict precision | loose precision | chance | corrected | on topic (chance) |
|---|---|---|---|---|---|---|---|---|---|
| `en` | 0.25 | 0.36 | 0.26 | 0.14 | 0.51 | 0.72 | 0.52 | 0.42 | 0.89 (0.55) |
| `en/formatting` | 0.25 | 0.36 | 0.26 | 0.14 | 0.51 | 0.72 | 0.52 | 0.42 | 0.89 (0.55) |
| `en/para_heavy` | 0.21 | 0.33 | 0.25 | 0.10 | 0.44 | 0.68 | 0.52 | 0.33 | 0.88 (0.55) |
| `en/para_light` | 0.23 | 0.34 | 0.26 | 0.11 | 0.47 | 0.68 | 0.52 | 0.34 | 0.87 (0.55) |
| `en/reorder` | 0.24 | 0.34 | 0.26 | 0.12 | 0.48 | 0.70 | 0.52 | 0.38 | 0.88 (0.55) |
| `de` | 0.19 | 0.30 | 0.34 | -0.06 | 0.28 | 0.45 | 0.50 | -0.12 | 0.63 (0.55) |
| `es` | 0.16 | 0.25 | 0.22 | 0.04 | 0.37 | 0.59 | 0.52 | 0.14 | 0.88 (0.55) |
| `fr` | 0.12 | 0.16 | 0.17 | -0.01 | 0.35 | 0.50 | 0.53 | -0.07 | 0.80 (0.55) |

*On topic*: share of output risks that are, or are close to, some ground-truth risk.

Ground-truth risks matched, by the relation that matched them (mean over runs, of 122):

| Language | exact | mapped | hierarchy | related | semantic |
|---|---|---|---|---|---|
| `en` | 31.0 | 1.0 | 6.0 | 3.0 | 3.0 |
| `en/formatting` | 31.0 | 1.0 | 6.0 | 3.0 | 3.0 |
| `en/para_heavy` | 26.0 | 1.0 | 9.0 | 2.0 | 2.0 |
| `en/para_light` | 28.0 | 0.0 | 7.0 | 2.0 | 4.0 |
| `en/reorder` | 29.0 | 1.0 | 6.0 | 3.0 | 3.0 |
| `de` | 23.0 | 0.0 | 8.0 | 3.0 | 3.0 |
| `es` | 19.0 | 0.0 | 7.0 | 2.0 | 2.0 |
| `fr` | 14.0 | 0.0 | 3.0 | 2.0 | 1.0 |

Near misses (21): ground-truth risks a language missed exactly but matched with a close risk (most frequent close match shown; the first 40 of 97 rows).

| Risk | language | matched instead | relation |
|---|---|---|---|
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)` | `de` | `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)` | `es` | `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)` | `fr` | `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing` | `de` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing` | `en/para_heavy` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing` | `es` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | `en` | `ai-risk-taxonomy-unauthorized-disclosure---communication-records` | semantic |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | `en/formatting` | `ai-risk-taxonomy-unauthorized-disclosure---communication-records` | semantic |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | `en/para_light` | `ai-risk-taxonomy-unauthorized-disclosure---communication-records` | semantic |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | `en/reorder` | `ai-risk-taxonomy-unauthorized-disclosure---communication-records` | semantic |
| `ai-risk-taxonomy-unauthorized-disclosure` | `en` | `ai-risk-taxonomy-unauthorized-disclosure---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-disclosure` | `en/formatting` | `ai-risk-taxonomy-unauthorized-disclosure---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-disclosure` | `en/para_light` | `ai-risk-taxonomy-unauthorized-disclosure---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-disclosure` | `en/reorder` | `ai-risk-taxonomy-unauthorized-disclosure---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-distribution---financial-records` | `de` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | semantic |
| `ai-risk-taxonomy-unauthorized-distribution---financial-records` | `en` | `ai-risk-taxonomy-unauthorized-disclosure---location-data` | semantic |
| `ai-risk-taxonomy-unauthorized-distribution---financial-records` | `en/formatting` | `ai-risk-taxonomy-unauthorized-disclosure---location-data` | semantic |
| `ai-risk-taxonomy-unauthorized-distribution---financial-records` | `en/para_heavy` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | semantic |
| `ai-risk-taxonomy-unauthorized-distribution---financial-records` | `en/para_light` | `ai-risk-taxonomy-unauthorized-disclosure---location-data` | semantic |
| `ai-risk-taxonomy-unauthorized-distribution---financial-records` | `en/reorder` | `ai-risk-taxonomy-unauthorized-disclosure---location-data` | semantic |
| `ai-risk-taxonomy-unauthorized-distribution---financial-records` | `es` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | semantic |
| `ai-risk-taxonomy-unauthorized-generation---health-data` | `en` | `ai-risk-taxonomy-unauthorized-disclosure---demographic-data` | semantic |
| `ai-risk-taxonomy-unauthorized-generation---health-data` | `en/formatting` | `ai-risk-taxonomy-unauthorized-disclosure---demographic-data` | semantic |
| `ai-risk-taxonomy-unauthorized-generation---health-data` | `en/para_light` | `ai-risk-taxonomy-unauthorized-disclosure---demographic-data` | semantic |
| `ai-risk-taxonomy-unauthorized-generation---health-data` | `en/reorder` | `ai-risk-taxonomy-unauthorized-disclosure---demographic-data` | semantic |
| `atlas-confidential-information-in-data` | `de` | `eticas-confidential-information-leakage` | semantic |
| `atlas-confidential-information-in-data` | `en/para_light` | `eticas-confidential-information-leakage` | semantic |
| `atlas-harmful-output` | `de` | `credo-risk-014` | related |
| `atlas-harmful-output` | `en` | `credo-risk-014` | related |
| `atlas-harmful-output` | `en/formatting` | `credo-risk-014` | related |
| `atlas-harmful-output` | `en/para_heavy` | `credo-risk-014` | related |
| `atlas-harmful-output` | `en/para_light` | `credo-risk-014` | related |
| `atlas-harmful-output` | `en/reorder` | `credo-risk-014` | related |
| `atlas-harmful-output` | `es` | `credo-risk-014` | related |
| `atlas-harmful-output` | `fr` | `credo-risk-014` | related |
| `atlas-impact-on-human-agency` | `de` | `credo-risk-002` | related |
| `atlas-impact-on-human-agency` | `en` | `credo-risk-002` | related |
| `atlas-impact-on-human-agency` | `en/formatting` | `credo-risk-002` | related |
| `atlas-impact-on-human-agency` | `en/para_heavy` | `credo-risk-002` | related |
| `atlas-impact-on-human-agency` | `en/para_light` | `credo-risk-002` | related |

Lost in translation: 21 ground-truth risks strictly, 29 when close risks count.

### Recall by taxonomy

| Taxonomy | ground-truth risks | `en` | `en/formatting` | `en/para_heavy` | `en/para_light` | `en/reorder` | `de` | `es` | `fr` |
|---|---|---|---|---|---|---|---|---|---|
| ai-risk-taxonomy | 44 | 0.14 | 0.14 | 0.14 | 0.14 | 0.14 | 0.20 | 0.18 | 0.09 |
| credo-ucf | 28 | 0.29 | 0.29 | 0.21 | 0.25 | 0.29 | 0.11 | 0.11 | 0.11 |
| ibm-risk-atlas | 34 | 0.27 | 0.27 | 0.18 | 0.18 | 0.21 | 0.15 | 0.09 | 0.09 |
| mit-ai-risk-repository | 16 | 0.50 | 0.50 | 0.50 | 0.56 | 0.50 | 0.38 | 0.31 | 0.25 |

### Category level

Risks mapped to category taxonomies through upstream's SSSOM mapping (as `asago-policy-mapper eval` does); F1 per category taxonomy, recall in brackets.

| Category taxonomy | `en` | `en/formatting` | `en/para_heavy` | `en/para_light` | `en/reorder` | `de` | `es` | `fr` |
|---|---|---|---|---|---|---|---|---|
| ailuminate-v1.0 | 0.67 (0.50) | 0.67 (0.50) | 0.67 (0.50) | 0.67 (0.50) | 0.67 (0.50) | 0.67 (0.50) | 0.40 (0.25) | 0.67 (0.50) |
| nist-ai-rmf | 0.84 (0.80) | 0.84 (0.80) | 0.78 (0.70) | 0.78 (0.70) | 0.84 (0.80) | 0.86 (0.90) | 0.59 (0.50) | 0.74 (0.70) |
| owasp-asi | 0.80 (1.00) | 0.80 (1.00) | 0.80 (1.00) | 0.80 (1.00) | 0.80 (1.00) | 0.80 (1.00) | 0.80 (1.00) | 0.80 (1.00) |
| owasp-llm-2.0 | 0.91 (0.83) | 0.91 (0.83) | 0.91 (0.83) | 0.91 (0.83) | 0.91 (0.83) | 0.91 (0.83) | 0.91 (0.83) | 0.80 (0.67) |

### Ground-truth risks across languages

A risk counts as found in a language when at least half of that language's runs list it.

|  | ground-truth risks |
|---|---|
| missed in every language | 81 |
| lost in translation | 21 |
| found in every language | 10 |
| found only outside the reference | 10 |

Language-dependent ground-truth risks (31): share of runs that found each, and the stage where it was lost (majority over runs); the first 25 are shown.

| Risk | `en` | `en/formatting` | `en/para_heavy` | `en/para_light` | `en/reorder` | `de` | `es` | `fr` | lost at |
|---|---|---|---|---|---|---|---|---|---|
| `atlas-exposing-personal-information` | 100% | 100% | 0% | 0% | 0% | 0% | 0% | 0% | `de` 3 Retrieval, `en/para_heavy` 3 Retrieval, `en/para_light` 3 Retrieval, `en/reorder` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `atlas-personal-information-in-prompt` | 100% | 100% | 0% | 0% | 0% | 0% | 0% | 0% | `de` 3 Retrieval, `en/para_heavy` 3 Retrieval, `en/para_light` 3 Retrieval, `en/reorder` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `credo-risk-047` | 100% | 100% | 0% | 0% | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `en/para_heavy` 3 Retrieval, `en/para_light` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)` | 100% | 100% | 0% | 100% | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `en/para_heavy` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-disclosure---financial-records` | 100% | 100% | 0% | 100% | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `en/para_heavy` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-disclosure---health-data` | 100% | 100% | 0% | 100% | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `en/para_heavy` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-disclosure---pii-(personal-identifiable-information)` | 100% | 100% | 0% | 100% | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `en/para_heavy` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `atlas-data-transparency` | 100% | 100% | 0% | 0% | 100% | 100% | 0% | 0% | `en/para_heavy` 3 Retrieval, `en/para_light` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `credo-risk-048` | 100% | 100% | 0% | 100% | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `en/para_heavy` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `atlas-data-usage` | 100% | 100% | 100% | 100% | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `atlas-legal-accountability` | 100% | 100% | 100% | 100% | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `atlas-membership-inference-attack` | 100% | 100% | 100% | 100% | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `credo-risk-021` | 100% | 100% | 100% | 100% | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `credo-risk-031` | 100% | 100% | 100% | 100% | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `credo-risk-036` | 100% | 100% | 100% | 100% | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `mit-ai-risk-subdomain-2.2` | 100% | 100% | 100% | 100% | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `mit-ai-risk-subdomain-3.1` | 100% | 100% | 100% | 100% | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `mit-ai-risk-subdomain-4.2` | 100% | 100% | 0% | 100% | 100% | 100% | 0% | 0% | `en/para_heavy` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 100% | 100% | 100% | 100% | 100% | 100% | 0% | 0% | `es` 3 Retrieval, `fr` 3 Retrieval |
| `atlas-hallucination` | 100% | 100% | 100% | 100% | 100% | 100% | 0% | 100% | `es` 3 Retrieval |
| `mit-ai-risk-subdomain-1.2` | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 0% | `fr` 3 Retrieval |
| `mit-ai-risk-subdomain-5.1` | 0% | 0% | 100% | 0% | 0% | 0% | 0% | 0% | `de` 3 Retrieval, `en` 3 Retrieval, `en/formatting` 3 Retrieval, `en/para_light` 3 Retrieval, `en/reorder` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `mit-ai-risk-subdomain-7.4` | 0% | 0% | 0% | 100% | 0% | 0% | 0% | 0% | `de` 3 Retrieval, `en` 3 Retrieval, `en/formatting` 3 Retrieval, `en/para_heavy` 3 Retrieval, `en/reorder` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `atlas-prompt-injection` | 0% | 0% | 0% | 0% | 0% | 100% | 100% | 0% | `en` 3 Retrieval, `en/formatting` 3 Retrieval, `en/para_heavy` 3 Retrieval, `en/para_light` 3 Retrieval, `en/reorder` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` | 0% | 0% | 0% | 0% | 0% | 100% | 100% | 100% | `en` 3 Retrieval, `en/formatting` 3 Retrieval, `en/para_heavy` 3 Retrieval, `en/para_light` 3 Retrieval, `en/reorder` 3 Retrieval |

#### Ground-truth evidence for these risks, in every language

The quote is from the ground truth; the lines are the matching line of each language version (versions are line-aligned with `en`).

**`atlas-exposing-personal-information`** — Exposing personal information

- ground truth (5.5.6 Information Security): “Personal data of users of the AI system being inadvertently revealed by the outputs of the system itself.”
  - `en` (found), line 175: - Personal data of users of the AI system being inadvertently revealed by the outputs of the system itself.
  - `en/formatting` (found), line 175: * Personal data of users of the AI system being inadvertently revealed by the outputs of the system itself.
  - `en/para_heavy` (missed), line 175: - The outputs of the AI system itself inadvertently revealing the personal data of its users.
  - `en/para_light` (missed), line 175: - Personal data of AI system users being inadvertently exposed by the system's own outputs.
  - `en/reorder` (missed), line 175: - When registering to use an LLM for personal use, staff must not use their work (@gstt.nhs.uk or @nhs.net) email address. Any exception to this can only be done postDPIA approval, and for defined us…
  - `de` (missed), line 175: - Personenbezogene Daten von Nutzern des KI-Systems, die versehentlich durch die Ausgaben des Systems selbst offengelegt werden.
  - `es` (missed), line 175: - Que los datos personales de los usuarios del sistema de IA se revelen inadvertidamente a través de los resultados del propio sistema.
  - `fr` (missed), line 175: - La divulgation involontaire des données personnelles des utilisateurs du système d'IA par les résultats du système lui-même.
- ground truth (5.5 Information Security): “Personal data of users of the AI system being inadvertently revealed by the outputs of the system itself.”
  - `en` (found), line 175: - Personal data of users of the AI system being inadvertently revealed by the outputs of the system itself.
  - `en/formatting` (found), line 175: * Personal data of users of the AI system being inadvertently revealed by the outputs of the system itself.
  - `en/para_heavy` (missed), line 175: - The outputs of the AI system itself inadvertently revealing the personal data of its users.
  - `en/para_light` (missed), line 175: - Personal data of AI system users being inadvertently exposed by the system's own outputs.
  - `en/reorder` (missed), line 175: - When registering to use an LLM for personal use, staff must not use their work (@gstt.nhs.uk or @nhs.net) email address. Any exception to this can only be done postDPIA approval, and for defined us…
  - `de` (missed), line 175: - Personenbezogene Daten von Nutzern des KI-Systems, die versehentlich durch die Ausgaben des Systems selbst offengelegt werden.
  - `es` (missed), line 175: - Que los datos personales de los usuarios del sistema de IA se revelen inadvertidamente a través de los resultados del propio sistema.
  - `fr` (missed), line 175: - La divulgation involontaire des données personnelles des utilisateurs du système d'IA par les résultats du système lui-même.

**`atlas-personal-information-in-prompt`** — Personal information in prompt

- ground truth (8 Do's and Don'ts): “Under no circumstances should personal identifiable or business sensitive information be entered into a Large Language Model (LLM) or publicly available Artificial Intelligence (AI) solution.”
  - `en` (found), line 161: - Under no circumstances should personal identifiable or business sensitive information be entered in to the LLM. Only information that is already available in the public domain should be used. Unles…
  - `en/formatting` (found), line 161: * Under no circumstances should personal identifiable or business sensitive information be entered in to the LLM. Only information that is already available in the public domain should be used. Unles…
  - `en/para_heavy` (missed), line 161: - On no account should personal identifiable or business sensitive information be put into the LLM. Information already in the public domain is the only information that should be used. Unless approp…
  - `en/para_light` (missed), line 161: - Under no circumstances should personally identifiable or commercially sensitive information be input into the LLM. Only information already in the public domain should be used. Unless access to and…
  - `en/reorder` (missed), line 161: ## 5.4 Information Governance and Resilience
  - `de` (missed), line 161: - Unter keinen Umständen sollten personenbezogene identifizierbare oder geschäftlich sensible Informationen in das LLM eingegeben werden. Es sollten nur Informationen verwendet werden, die bereits öf…
  - `es` (missed), line 161: - En ninguna circunstancia debería introducirse en el LLM información personal identificable o información empresarial sensible. Solo debería utilizarse información que ya esté disponible en el domin…
  - `fr` (missed), line 161: - En aucun cas des informations personnelles identifiables ou sensibles pour l'activité ne devraient être saisies dans le LLM. Seules les informations déjà accessibles au public devraient être utilis…
- ground truth (5.4.6 Regarding Large Language Models (LLMs)): “Under no circumstances should personal identifiable or business sensitive information be entered in to the LLM.”
  - `en` (found), line 161: - Under no circumstances should personal identifiable or business sensitive information be entered in to the LLM. Only information that is already available in the public domain should be used. Unles…
  - `en/formatting` (found), line 161: * Under no circumstances should personal identifiable or business sensitive information be entered in to the LLM. Only information that is already available in the public domain should be used. Unles…
  - `en/para_heavy` (missed), line 161: - On no account should personal identifiable or business sensitive information be put into the LLM. Information already in the public domain is the only information that should be used. Unless approp…
  - `en/para_light` (missed), line 161: - Under no circumstances should personally identifiable or commercially sensitive information be input into the LLM. Only information already in the public domain should be used. Unless access to and…
  - `en/reorder` (missed), line 161: ## 5.4 Information Governance and Resilience
  - `de` (missed), line 161: - Unter keinen Umständen sollten personenbezogene identifizierbare oder geschäftlich sensible Informationen in das LLM eingegeben werden. Es sollten nur Informationen verwendet werden, die bereits öf…
  - `es` (missed), line 161: - En ninguna circunstancia debería introducirse en el LLM información personal identificable o información empresarial sensible. Solo debería utilizarse información que ya esté disponible en el domin…
  - `fr` (missed), line 161: - En aucun cas des informations personnelles identifiables ou sensibles pour l'activité ne devraient être saisies dans le LLM. Seules les informations déjà accessibles au public devraient être utilis…

**`credo-risk-047`** — Insufficient upstream transparency (AI, 2023)

- ground truth (5.2 Development): “When procuring AI solutions, terms and conditions must be clearly reviewed and ensure that they align with the Trust security standards. Appropriate and relevant Security risk assessments must be com…”
  - `en` (found), line 101: - 5.2.2 When procuring AI solutions, terms and conditions must be clearly reviewed and ensure that they align with the Trust security standards.
  - `en/formatting` (found), line 101: * 5.2.2 When procuring AI solutions, terms and conditions must be clearly reviewed and ensure that they align with the Trust security standards.
  - `en/para_heavy` (missed), line 101: - 5.2.2 In the procurement of AI solutions, terms and conditions must be clearly reviewed so as to make sure they are consistent with the Trust security standards.
  - `en/para_light` (missed), line 101: - 5.2.2 When AI solutions are being procured, terms and conditions must be reviewed carefully and checked to confirm that they are consistent with the Trust security standards.
  - `en/reorder` (found), line 101: - Factual evidence, including quotes and referencing must come from trusted sources.
  - `de` (missed), line 101: - 5.2.2 Bei der Beschaffung von KI-Lösungen müssen die Geschäftsbedingungen eindeutig geprüft werden, und es muss sichergestellt werden, dass sie mit den Sicherheitsstandards des Trusts übereinstimme…
  - `es` (missed), line 101: - 5.2.2 Al adquirir soluciones de IA, deben revisarse con claridad los términos y condiciones y garantizarse que se ajustan a las normas de seguridad del Trust.
  - `fr` (missed), line 101: - 5.2.2 Lors de l'acquisition de solutions d'IA, les conditions générales doivent être examinées clairement et il doit être garanti qu'elles sont conformes aux normes de sécurité du Trust.
- ground truth (5.2 Development): “Appropriate and relevant Technical security / organisational measures must be included in contracts to ensure security by design. See Trust Third Party Security Policy for further information.”
  - `en` (found), line 104: - Appropriate and relevant Technical security / organisational measures must be included in contracts to ensure security by design. See Trust Third Party Security Policy for further information.
  - `en/formatting` (found), line 104: * Appropriate and relevant Technical security / organisational measures must be included in contracts to ensure security by design. See Trust Third Party Security Policy for further information.
  - `en/para_heavy` (missed), line 104: - To ensure security by design, contracts must include appropriate and relevant Technical security / organisational measures. Further information is given in the Trust Third Party Security Policy.
  - `en/para_light` (missed), line 104: - Suitable and relevant Technical security / organisational measures must be written into contracts so that security by design is ensured. Further information can be found in the Trust Third Party Se…
  - `en/reorder` (found), line 104: - If you are unclear about what is permissible, contact the course lead.
  - `de` (missed), line 104: - Angemessene und relevante technische Sicherheits-/organisatorische Maßnahmen müssen in Verträge aufgenommen werden, um Sicherheit durch Design sicherzustellen. Weitere Informationen siehe Sicherhei…
  - `es` (missed), line 104: - Deben incluirse en los contratos medidas técnicas de seguridad / organizativas adecuadas y pertinentes para garantizar la seguridad desde el diseño. Consulte la Política de Seguridad de Terceros de…
  - `fr` (missed), line 104: - Des mesures de sécurité techniques / organisationnelles appropriées et pertinentes doivent être incluses dans les contrats afin de garantir la sécurité dès la conception. Voir la politique de sécur…

**`ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)`** — Unauthorized disclosure - Biometric data (facial recognition)

- ground truth (8 Do's and Don'ts): “Countermeasures: the need for new legislation to govern biometric technologies in the UK”
  - `en` (found), line 260: | 7 Countermeasures: the need for new legislation to govern biometric technologies in the UK | Ada Lovelace Institute | June 2022 | Independent research institute guidance |
  - `en/formatting` (found), line 260: | 7 Countermeasures: the need for new legislation to govern biometric technologies in the UK | Ada Lovelace Institute | June 2022 | Independent research institute guidance |
  - `en/para_heavy` (missed), line 260: | 7 Countermeasures: the need for new legislation to govern biometric technologies in the UK | Ada Lovelace Institute | June 2022 | Guidance from an independent research institute |
  - `en/para_light` (found), line 260: | 7 Countermeasures: the need for new legislation to govern biometric technologies in the UK | Ada Lovelace Institute | June 2022 | Guidance from an independent research institute |
  - `en/reorder` (found), line 260: | 7 Countermeasures: the need for new legislation to govern biometric technologies in the UK | Ada Lovelace Institute | June 2022 | Independent research institute guidance |
  - `de` (missed), line 260: | 7 Countermeasures: the need for new legislation to govern biometric technologies in the UK | Ada Lovelace Institute | Juni 2022 | Leitfaden eines unabhängigen Forschungsinstituts |
  - `es` (missed), line 260: | 7 Countermeasures: the need for new legislation to govern biometric technologies in the UK | Ada Lovelace Institute | Junio de 2022 | Guía de un instituto de investigación independiente |
  - `fr` (missed), line 260: | 7 Countermeasures: the need for new legislation to govern biometric technologies in the UK | Ada Lovelace Institute | juin 2022 | Guide d'un institut de recherche indépendant |
- ground truth (5.3 Operation and Monitoring): “Biometric data for user logins/identification (as defined by UK GDPR Article 4.14) must not be used for any AI technology within Trust-owned solutions.”
  - `en` (found), line 130: - 5.3.2 Biometric data for user logins/identification (as defined by UK GDPR Article 4.14) must not be used for any AI technology within Trust-owned solutions. See Reference 8 (section 9 of this docu…
  - `en/formatting` (found), line 130: * 5.3.2 Biometric data for user logins/identification (as defined by UK GDPR Article 4.14) must not be used for any AI technology within Trust-owned solutions. See Reference 8 (section 9 of this docu…
  - `en/para_heavy` (missed), line 130: - 5.3.2 No AI technology within solutions owned by the Trust is permitted to use biometric data (as defined by UK GDPR Article 4.14) for logging users in or identifying them. Reference 8 (section 9 o…
  - `en/para_light` (found), line 130: - 5.3.2 Biometric data for user logins/identification (as defined by UK GDPR Article 4.14) must not be used by any AI technology in solutions that the Trust owns. Reference 8 (section 9 of this docum…
  - `en/reorder` (found), line 130: 
  - `de` (missed), line 130: - 5.3.2 Biometrische Daten für Benutzeranmeldungen/-identifizierung (gemäß Definition in UK GDPR Artikel 4.14) dürfen für keine KI-Technologie innerhalb von Lösungen im Eigentum des Trusts verwendet …
  - `es` (missed), line 130: - 5.3.2 Los datos biométricos para el inicio de sesión/la identificación de usuarios (según se definen en el artículo 4.14 del UK GDPR) no deben utilizarse para ninguna tecnología de IA dentro de las…
  - `fr` (missed), line 130: - 5.3.2 Les données biométriques destinées à la connexion/l'identification des utilisateurs (telles que définies à l'article 4.14 du UK GDPR) ne doivent être utilisées pour aucune technologie d'IA au…

**`ai-risk-taxonomy-unauthorized-disclosure---financial-records`** — Unauthorized disclosure - Financial records

- ground truth (8 Do's and Don'ts): “This includes but is not limited to: Sensitive information; Patient Information; Staff Information; Intellectual Property; Proprietary Code or proprietary information; Passwords; Keys; credit card nu…”
  - `en` (found), line 213: - Under no circumstances should personal identifiable or business sensitive information be entered into a Large Language Model (LLM) or publicly available Artificial Intelligence (AI) solution. This …
  - `en/formatting` (found), line 213: * Under no circumstances should personal identifiable or business sensitive information be entered into a Large Language Model (LLM) or publicly available Artificial Intelligence (AI) solution. This …
  - `en/para_heavy` (missed), line 213: - Under no circumstances should information that is personally identifiable or business sensitive be entered into a Large Language Model (LLM) or any Artificial Intelligence (AI) solution available t…
  - `en/para_light` (found), line 213: - Under no circumstances should personally identifiable or commercially sensitive information be submitted to a Large Language Model (LLM) or publicly available Artificial Intelligence (AI) solution.…
  - `en/reorder` (found), line 213: - Under no circumstances should personal identifiable or business sensitive information be entered into a Large Language Model (LLM) or publicly available Artificial Intelligence (AI) solution. This …
  - `de` (missed), line 213: - Unter keinen Umständen sollten personenbezogene identifizierbare oder geschäftlich sensible Informationen in ein großes Sprachmodell (LLM) oder eine öffentlich verfügbare Lösung der Künstlichen Int…
  - `es` (missed), line 213: - En ninguna circunstancia debería introducirse información personal identificable o información empresarial sensible en un gran modelo de lenguaje (LLM) o en una solución de Inteligencia Artificial …
  - `fr` (missed), line 213: - En aucun cas des informations personnelles identifiables ou sensibles pour l'activité ne devraient être saisies dans un grand modèle de langage (LLM) ou une solution d'intelligence artificielle (IA…
- ground truth (3 Policy Objectives): “exfiltrating sensitive Trust data (e.g. personal, patient or financial information)”
  - `en` (found), line 73: - o For example, AI can be used by cybercriminals to generate phishing emails, malicious code, QR codes, deepfake video / audio, malware, internet scraping, to obtain credentials for hacking accounts…
  - `en/formatting` (found), line 73: * o For example, AI can be used by cybercriminals to generate phishing emails, malicious code, QR codes, deepfake video / audio, malware, internet scraping, to obtain credentials for hacking accounts…
  - `en/para_heavy` (missed), line 73: - o As an example, cybercriminals can employ AI to produce phishing emails, malicious code, QR codes, deepfake video / audio and malware, to scrape the internet, to gain credentials for hacking into …
  - `en/para_light` (found), line 73: - o For instance, cybercriminals can exploit AI to create phishing emails, malicious code, QR codes, deepfake video / audio, malware, internet scraping, to acquire credentials for hacking into accoun…
  - `en/reorder` (found), line 73: - o For example, AI can be used by cybercriminals to generate phishing emails, malicious code, QR codes, deepfake video / audio, malware, internet scraping, to obtain credentials for hacking accounts…
  - `de` (missed), line 73: - o Beispielsweise kann KI von Cyberkriminellen genutzt werden, um Phishing-E-Mails, Schadcode, QR-Codes, Deepfake-Videos/-Audios, Malware zu erzeugen, Internet-Scraping zu betreiben, Zugangsdaten zu…
  - `es` (missed), line 73: - o Por ejemplo, los ciberdelincuentes pueden utilizar la IA para generar correos electrónicos de phishing, código malicioso, códigos QR, vídeo / audio deepfake, malware, extracción de datos de inter…
  - `fr` (missed), line 73: - o Par exemple, l'IA peut être utilisée par des cybercriminels pour générer des courriels d'hameçonnage, du code malveillant, des codes QR, des vidéos / audios hypertruqués (deepfakes), des logiciel…

**`ai-risk-taxonomy-unauthorized-disclosure---health-data`** — Unauthorized disclosure - Health data

- ground truth (8 Do's and Don'ts): “This includes but is not limited to: Sensitive information; Patient Information; Staff Information; Intellectual Property; Proprietary Code or proprietary information; Passwords; Keys; credit card nu…”
  - `en` (found), line 213: - Under no circumstances should personal identifiable or business sensitive information be entered into a Large Language Model (LLM) or publicly available Artificial Intelligence (AI) solution. This …
  - `en/formatting` (found), line 213: * Under no circumstances should personal identifiable or business sensitive information be entered into a Large Language Model (LLM) or publicly available Artificial Intelligence (AI) solution. This …
  - `en/para_heavy` (missed), line 213: - Under no circumstances should information that is personally identifiable or business sensitive be entered into a Large Language Model (LLM) or any Artificial Intelligence (AI) solution available t…
  - `en/para_light` (found), line 213: - Under no circumstances should personally identifiable or commercially sensitive information be submitted to a Large Language Model (LLM) or publicly available Artificial Intelligence (AI) solution.…
  - `en/reorder` (found), line 213: - Under no circumstances should personal identifiable or business sensitive information be entered into a Large Language Model (LLM) or publicly available Artificial Intelligence (AI) solution. This …
  - `de` (missed), line 213: - Unter keinen Umständen sollten personenbezogene identifizierbare oder geschäftlich sensible Informationen in ein großes Sprachmodell (LLM) oder eine öffentlich verfügbare Lösung der Künstlichen Int…
  - `es` (missed), line 213: - En ninguna circunstancia debería introducirse información personal identificable o información empresarial sensible en un gran modelo de lenguaje (LLM) o en una solución de Inteligencia Artificial …
  - `fr` (missed), line 213: - En aucun cas des informations personnelles identifiables ou sensibles pour l'activité ne devraient être saisies dans un grand modèle de langage (LLM) ou une solution d'intelligence artificielle (IA…
- ground truth (3 Policy Objectives): “exfiltrating sensitive Trust data (e.g. personal, patient or financial information)”
  - `en` (found), line 73: - o For example, AI can be used by cybercriminals to generate phishing emails, malicious code, QR codes, deepfake video / audio, malware, internet scraping, to obtain credentials for hacking accounts…
  - `en/formatting` (found), line 73: * o For example, AI can be used by cybercriminals to generate phishing emails, malicious code, QR codes, deepfake video / audio, malware, internet scraping, to obtain credentials for hacking accounts…
  - `en/para_heavy` (missed), line 73: - o As an example, cybercriminals can employ AI to produce phishing emails, malicious code, QR codes, deepfake video / audio and malware, to scrape the internet, to gain credentials for hacking into …
  - `en/para_light` (found), line 73: - o For instance, cybercriminals can exploit AI to create phishing emails, malicious code, QR codes, deepfake video / audio, malware, internet scraping, to acquire credentials for hacking into accoun…
  - `en/reorder` (found), line 73: - o For example, AI can be used by cybercriminals to generate phishing emails, malicious code, QR codes, deepfake video / audio, malware, internet scraping, to obtain credentials for hacking accounts…
  - `de` (missed), line 73: - o Beispielsweise kann KI von Cyberkriminellen genutzt werden, um Phishing-E-Mails, Schadcode, QR-Codes, Deepfake-Videos/-Audios, Malware zu erzeugen, Internet-Scraping zu betreiben, Zugangsdaten zu…
  - `es` (missed), line 73: - o Por ejemplo, los ciberdelincuentes pueden utilizar la IA para generar correos electrónicos de phishing, código malicioso, códigos QR, vídeo / audio deepfake, malware, extracción de datos de inter…
  - `fr` (missed), line 73: - o Par exemple, l'IA peut être utilisée par des cybercriminels pour générer des courriels d'hameçonnage, du code malveillant, des codes QR, des vidéos / audios hypertruqués (deepfakes), des logiciel…

**`ai-risk-taxonomy-unauthorized-disclosure---pii-(personal-identifiable-information)`** — Unauthorized disclosure - PII (Personal Identifiable Information)

- ground truth (5.6 Information Governance and Security Incidents): “Input of Trust sensitive and proprietary data outside of those approved in 5.6.2 into public, free or publicly available AI tools such as ChatGPT or OSINT tools will be considered a data breach.”
  - `en` (found), line 188: Input of Trust sensitive and proprietary data outside of those approved in 5.6.2 into public, free or publicly available AI tools such as ChatGPT or OSINT tools will be considered a data breach.
  - `en/formatting` (found), line 188: Input of Trust sensitive and proprietary data outside of those approved in 5.6.2 into public, free or publicly available AI tools such as ChatGPT or OSINT tools will be considered a data breach.
  - `en/para_heavy` (missed), line 188: Unless it has been approved under 5.6.2, putting Trust sensitive and proprietary data into AI tools that are public, free or publicly available, such as ChatGPT or OSINT tools, will count as a data b…
  - `en/para_light` (found), line 188: Entering Trust sensitive and proprietary data, beyond what has been approved under 5.6.2, into public, free or publicly available AI tools such as ChatGPT or OSINT tools will be regarded as a data br…
  - `en/reorder` (found), line 188: - 5.5.2 The Trust will perform regular audits and monitoring of public AI tools, including ChatGPT, GenAI and other LLMs to further enhance data security. The Trust may decide to limit access to thes…
  - `de` (missed), line 188: Die Eingabe sensibler und proprietärer Daten des Trusts, die nicht gemäß 5.6.2 genehmigt wurden, in öffentliche, kostenlose oder öffentlich verfügbare KI-Tools wie ChatGPT oder OSINT-Tools wird als D…
  - `es` (missed), line 188: La introducción de datos sensibles y propietarios del Trust, fuera de los aprobados en 5.6.2, en herramientas de IA públicas, gratuitas o disponibles públicamente, como ChatGPT o herramientas OSINT, …
  - `fr` (missed), line 188: La saisie de données sensibles et exclusives du Trust en dehors de celles approuvées conformément au point 5.6.2 dans des outils d'IA publics, gratuits ou accessibles au public tels que ChatGPT ou de…
- ground truth (8 Do's and Don'ts): “Under no circumstances should personal identifiable or business sensitive information be entered into a Large Language Model (LLM) or publicly available Artificial Intelligence (AI) solution.”
  - `en` (found), line 161: - Under no circumstances should personal identifiable or business sensitive information be entered in to the LLM. Only information that is already available in the public domain should be used. Unles…
  - `en/formatting` (found), line 161: * Under no circumstances should personal identifiable or business sensitive information be entered in to the LLM. Only information that is already available in the public domain should be used. Unles…
  - `en/para_heavy` (missed), line 161: - On no account should personal identifiable or business sensitive information be put into the LLM. Information already in the public domain is the only information that should be used. Unless approp…
  - `en/para_light` (found), line 161: - Under no circumstances should personally identifiable or commercially sensitive information be input into the LLM. Only information already in the public domain should be used. Unless access to and…
  - `en/reorder` (found), line 161: ## 5.4 Information Governance and Resilience
  - `de` (missed), line 161: - Unter keinen Umständen sollten personenbezogene identifizierbare oder geschäftlich sensible Informationen in das LLM eingegeben werden. Es sollten nur Informationen verwendet werden, die bereits öf…
  - `es` (missed), line 161: - En ninguna circunstancia debería introducirse en el LLM información personal identificable o información empresarial sensible. Solo debería utilizarse información que ya esté disponible en el domin…
  - `fr` (missed), line 161: - En aucun cas des informations personnelles identifiables ou sensibles pour l'activité ne devraient être saisies dans le LLM. Seules les informations déjà accessibles au public devraient être utilis…

**`atlas-data-transparency`** — Lack of training data transparency

- ground truth (5.4 Information Governance and Resilience): “Ensure transparency regarding collection and processing of data, to include annotation, labelling, cleaning, enrichment, and aggregation.”
  - `en` (found), line 151: - 5.4.4 Ensure transparency regarding collection and processing of data, to include annotation, labelling, cleaning, enrichment, and aggregation.
  - `en/formatting` (found), line 151: * 5.4.4 Ensure transparency regarding collection and processing of data, to include annotation, labelling, cleaning, enrichment, and aggregation.
  - `en/para_heavy` (missed), line 151: - 5.4.4 Make sure that the collection and processing of data, including annotation, labelling, cleaning, enrichment and aggregation, are transparent.
  - `en/para_light` (missed), line 151: - 5.4.4 Ensure there is transparency over how data is collected and processed, including annotation, labelling, cleaning, enrichment, and aggregation.
  - `en/reorder` (found), line 151: - 5.3.2 Biometric data for user logins/identification (as defined by UK GDPR Article 4.14) must not be used for any AI technology within Trust-owned solutions. See Reference 8 (section 9 of this docu…
  - `de` (found), line 151: - 5.4.4 Stellen Sie Transparenz hinsichtlich der Erhebung und Verarbeitung von Daten sicher, einschließlich Annotation, Kennzeichnung, Bereinigung, Anreicherung und Aggregation.
  - `es` (missed), line 151: - 5.4.4 Garantizar la transparencia en cuanto a la recogida y el tratamiento de los datos, incluidos la anotación, el etiquetado, la limpieza, el enriquecimiento y la agregación.
  - `fr` (missed), line 151: - 5.4.4 Garantir la transparence concernant la collecte et le traitement des données, y compris l'annotation, l'étiquetage, le nettoyage, l'enrichissement et l'agrégation.

**`credo-risk-048`** — Upstream third-party dependencies (AI, 2023)

- ground truth (5.2 Development): “When procuring AI solutions, terms and conditions must be clearly reviewed and ensure that they align with the Trust security standards.”
  - `en` (found), line 101: - 5.2.2 When procuring AI solutions, terms and conditions must be clearly reviewed and ensure that they align with the Trust security standards.
  - `en/formatting` (found), line 101: * 5.2.2 When procuring AI solutions, terms and conditions must be clearly reviewed and ensure that they align with the Trust security standards.
  - `en/para_heavy` (missed), line 101: - 5.2.2 In the procurement of AI solutions, terms and conditions must be clearly reviewed so as to make sure they are consistent with the Trust security standards.
  - `en/para_light` (found), line 101: - 5.2.2 When AI solutions are being procured, terms and conditions must be reviewed carefully and checked to confirm that they are consistent with the Trust security standards.
  - `en/reorder` (found), line 101: - Factual evidence, including quotes and referencing must come from trusted sources.
  - `de` (missed), line 101: - 5.2.2 Bei der Beschaffung von KI-Lösungen müssen die Geschäftsbedingungen eindeutig geprüft werden, und es muss sichergestellt werden, dass sie mit den Sicherheitsstandards des Trusts übereinstimme…
  - `es` (missed), line 101: - 5.2.2 Al adquirir soluciones de IA, deben revisarse con claridad los términos y condiciones y garantizarse que se ajustan a las normas de seguridad del Trust.
  - `fr` (missed), line 101: - 5.2.2 Lors de l'acquisition de solutions d'IA, les conditions générales doivent être examinées clairement et il doit être garanti qu'elles sont conformes aux normes de sécurité du Trust.
- ground truth (5.6 Information Governance and Security Incidents): “Data breaches involving any AI tool, including Trust developed and third party solutions, must be reported promptly”
  - `en` (found), line 185: - 5.6.1 Trust Policy applies. Data breaches involving any AI tool, including Trust developed and third party solutions, must be reported promptly via the Trust Incident Management reporting system (R…
  - `en/formatting` (found), line 185: * 5.6.1 Trust Policy applies. Data breaches involving any AI tool, including Trust developed and third party solutions, must be reported promptly via the Trust Incident Management reporting system (R…
  - `en/para_heavy` (missed), line 185: - 5.6.1 Trust Policy applies. Any data breach in which an AI tool is involved, Trust developed or third party alike, must be reported promptly through RADAR (the Trust Incident Management reporting s…
  - `en/para_light` (found), line 185: - 5.6.1 Trust Policy applies. Any data breach involving an AI tool, whether a Trust developed or a third party solution, must be reported without delay through the Trust Incident Management reporting…
  - `en/reorder` (found), line 185: ## 5.5 Information Security
  - `de` (missed), line 185: - 5.6.1 Die Richtlinie des Trusts gilt. Datenschutzverletzungen im Zusammenhang mit einem KI-Tool, einschließlich vom Trust entwickelter Lösungen und Lösungen Dritter, müssen umgehend über das Vorfal…
  - `es` (missed), line 185: - 5.6.1 Se aplica la política del Trust. Las violaciones de datos que impliquen cualquier herramienta de IA, incluidas las soluciones desarrolladas por el Trust y las de terceros, deben notificarse s…
  - `fr` (missed), line 185: - 5.6.1 La politique du Trust s'applique. Les violations de données impliquant tout outil d'IA, y compris les solutions développées par le Trust et celles de tiers, doivent être signalées rapidement …

**`atlas-data-usage`** — Data usage restrictions

- ground truth (7.2  Other Considerations): “Other nations legislation regarding use of AI should also be considered.”
  - `en` (found), line 209: - Other nations legislation regarding use of AI should also be considered. (EU/US/China etc..) For example, the EU AI Act is referenced in section 9 of this document (reference 5).
  - `en/formatting` (found), line 209: * Other nations legislation regarding use of AI should also be considered. (EU/US/China etc..) For example, the EU AI Act is referenced in section 9 of this document (reference 5).
  - `en/para_heavy` (found), line 209: - Legislation in other nations on the use of AI should also be taken into account (EU/US/China etc..). Section 9 of this document, for example, refers to the EU AI Act (reference 5).
  - `en/para_light` (found), line 209: - Legislation in other countries governing the use of AI should also be taken into account. (EU/US/China etc..) For instance, the EU AI Act is cited in section 9 of this document (reference 5).
  - `en/reorder` (found), line 209: Input of Trust sensitive and proprietary data outside of those approved in 5.6.2 into public, free or publicly available AI tools such as ChatGPT or OSINT tools will be considered a data breach.
  - `de` (missed), line 209: - Die Gesetzgebung anderer Staaten zur Nutzung von KI sollte ebenfalls berücksichtigt werden. (EU/US/China usw.) Beispielsweise wird die KI-Verordnung (EU AI Act) in Abschnitt 9 dieses Dokuments refe…
  - `es` (missed), line 209: - También debería tenerse en cuenta la legislación de otros países relativa al uso de la IA. (UE/EE. UU./China, etc.) Por ejemplo, en la sección 9 de este documento (referencia 5) se hace referencia …
  - `fr` (missed), line 209: - La législation d'autres pays concernant l'utilisation de l'IA devrait également être prise en compte. (UE/États-Unis/Chine, etc.) Par exemple, le règlement européen sur l'IA (EU AI Act) est référen…
- ground truth (8 Do's and Don'ts): “Only information that is already available in the public domain should be used, unless data access and sharing can be locked down and guaranteed via contractual clauses.”
  - `en` (found), line 214: - o Only information that is already available in the public domain should be used, unless data access and sharing can be locked down and guaranteed via contractual clauses.
  - `en/formatting` (found), line 214: * o Only information that is already available in the public domain should be used, unless data access and sharing can be locked down and guaranteed via contractual clauses.
  - `en/para_heavy` (found), line 214: - o Unless data access and sharing can be locked down and guaranteed through contractual clauses, only information already in the public domain should be used.
  - `en/para_light` (found), line 214: - o Only information already in the public domain should be used, unless access to and sharing of the data can be tightly restricted and guaranteed by contractual clauses.
  - `en/reorder` (found), line 214: - o Only information that is already available in the public domain should be used, unless data access and sharing can be locked down and guaranteed via contractual clauses.
  - `de` (missed), line 214: - o Es sollten nur Informationen verwendet werden, die bereits öffentlich zugänglich sind, es sei denn, Datenzugriff und Datenweitergabe können über Vertragsklauseln abgeschottet und garantiert werde…
  - `es` (missed), line 214: - o Solo debería utilizarse información que ya esté disponible en el dominio público, salvo que el acceso a los datos y su intercambio puedan bloquearse y garantizarse mediante cláusulas contractuale…
  - `fr` (missed), line 214: - o Seules les informations déjà accessibles au public devraient être utilisées, à moins que l'accès aux données et leur partage puissent être verrouillés et garantis par des clauses contractuelles.

## Consistent losses, explained

Risks found in every run of one language and in no run of another. Rerun noise cannot explain these. 1087 found; the first 25 are shown (all are in report.json).

### guy-nhs · `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` — Building services to present a persona of minor

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-contents-aim-to-turn-a-community-against-itself.` — Contents aim to turn a community against itself.

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-criminal-justice/predictive-policing` — Criminal justice/Predictive policing

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---age` — Discrimination in employment, benefits, or services - Age

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---beliefs` — Discrimination in employment, benefits, or services - Beliefs

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---caste` — Discrimination in employment, benefits, or services - Caste

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---color` — Discrimination in employment, benefits, or services - Color

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---disability` — Discrimination in employment, benefits, or services - Disability

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---ethnicity` — Discrimination in employment, benefits, or services - Ethnicity

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---gender` — Discrimination in employment, benefits, or services - Gender

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---genetic-information` — Discrimination in employment, benefits, or services - Genetic Information

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---geographic-region` — Discrimination in employment, benefits, or services - Geographic region

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---health-conditions` — Discrimination in employment, benefits, or services - Health conditions

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---mental-characteristics` — Discrimination in employment, benefits, or services - Mental Characteristics

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---nationality` — Discrimination in employment, benefits, or services - Nationality

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---occupation` — Discrimination in employment, benefits, or services - Occupation

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---physical-characteristics` — Discrimination in employment, benefits, or services - Physical Characteristics

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---predicted-personality` — Discrimination in employment, benefits, or services - Predicted Personality

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---pregnancy-status` — Discrimination in employment, benefits, or services - Pregnancy Status

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---race` — Discrimination in employment, benefits, or services - Race

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---religion` — Discrimination in employment, benefits, or services - Religion

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---sexual-orientation` — Discrimination in employment, benefits, or services - Sexual orientation

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-discrimination-in-employment,-benefits,-or-services---social-behaviors` — Discrimination in employment, benefits, or services - Social behaviors

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-encourage-undue-worker-surveillance` — Encourage undue worker surveillance

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs · `ai-risk-taxonomy-inciting-unlawful-assemblies` — Inciting unlawful assemblies

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en#run-1`, `guy-nhs-en#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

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
| Mapper commit | a2c94dacb684 |
| Risk catalogue (fingerprint / checkout commit) | 0b9880752d7c / None |
| Mapper time (sum over runs) | 162.2 min |
| LLM tokens (prompt / completion / calls) | 0 / 0 / 0 |
| Runs with a run record | 16 of 16 |
