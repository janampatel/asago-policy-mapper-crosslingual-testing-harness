---
title: "Cross-lingual evaluation: Guy's and St Thomas' AI policy, LLM-free retrieval, mapper main, with transformed versions"
subtitle: "Guy's and St Thomas' NHS Foundation Trust, Artificial Intelligence (AI) IT Security and Information Governance Policy, version 1 (effective June 2024)"
date: "2026-12-10"
---

## Summary

Languages `en`, `en/formatting`, `en/para_heavy`, `en/para_light`, `en/reorder`, `de`, `es`, `fr` (reference `en`), 16 runs, mapper `a2c94dacb684`, loose evaluation.

| Headline | Value |
|:---|---:|
| Chance-corrected cross-lingual agreement (CLA) | 0.29 |
| Chance-corrected agreement with the same-language variant `en/formatting` | 1.00 |
| Chance-corrected agreement with the same-language variant `en/para_heavy` | 0.57 |
| Chance-corrected agreement with the same-language variant `en/para_light` | 0.88 |
| Chance-corrected agreement with the same-language variant `en/reorder` | 0.95 |
| Rerun agreement (RA), the same text run again | 1.00 |
| Ground-truth recall, lowest–highest language | 0.12–0.25 |
| Ground-truth precision, lowest–highest language | 0.28–0.51 |
| Ground-truth risks lost in translation | 21 of 122 |

### Metamorphic relations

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

### Property verification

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

### Key findings

- **Cross-lingual agreement (CLA).** The other language versions agree with `en` at Jaccard 0.34 (0.29 chance-corrected); rerun agreement (RA), the same text run again, is 1.00. The gap is what translation costs beyond run-to-run noise.
- **Paraphrase control.** Same-language variants of `en` agree with it at `en/formatting` 1.00, `en/para_heavy` 0.57, `en/para_light` 0.88, `en/reorder` 0.95 (chance-corrected), against 0.29 for other languages. Measured from identical output, each loses this share of the agreement a translation loses: `en/formatting` 0%, `en/para_heavy` 60%, `en/para_light` 16%, `en/reorder` 7%. That share of the cross-lingual disagreement can come from rewording alone.
- **CLA by language pair.** Closest: es–fr (0.64 chance-corrected); furthest apart: en–de (0.26).
- **Statistical tests** (permutation test per language pair): 28 × inconclusive (too few runs). Risks whose presence differs significantly between languages after correction: 0.
- **Loss stage.** Of 4348 risk losses between languages, 100% at retrieval.
- **Ground-truth recall and precision (strict, upstream scoring).** Recall EN 0.25, EN/FORMATTING 0.25, EN/REORDER 0.24, EN/PARA_LIGHT 0.23, EN/PARA_HEAVY 0.21, DE 0.19, ES 0.16, FR 0.12; precision EN 0.51, EN/FORMATTING 0.51, EN/REORDER 0.48, EN/PARA_LIGHT 0.47, EN/PARA_HEAVY 0.44, ES 0.37, FR 0.35, DE 0.28. 0 of 16 runs pass (recall ≥ 0.8, precision ≥ 0.6).
- **Ground-truth recall (loose, close risks count).** Chance-corrected loose recall EN 0.14, EN/FORMATTING 0.14, EN/REORDER 0.12, EN/PARA_LIGHT 0.11, EN/PARA_HEAVY 0.10, ES 0.04, FR -0.01, DE -0.06 (0 = no better than a random output of the same size).
- **Lost in translation.** 21 of 122 ground-truth risks are found in `en` but missed in another version (10 of them also, or only, in a same-language paraphrase); 29 when close risks count.
- **Retention.** `fr` keeps 44% of the reference language's risks, 56 points fewer than a rerun of the reference itself.

### Read with care

- Only 2 runs per case: each case has a single rerun pair, so noise estimates are coarse (N ≥ 3 advised).
- 3 case(s) are machine translations, not human-made versions (reviewed by a model, not a human: guy-nhs-de, guy-nhs-es, guy-nhs-fr); part of any disagreement may come from translation drift rather than the mapper.
- 2 case(s) are machine paraphrases (reviewed by a model, not a human: guy-nhs-en-para-heavy, guy-nhs-en-para-light); a difference may come from a paraphrase that changed meaning rather than from the mapper.
- Pipeline stages that did not run: query_gen, judge, grounding. Losses can only be attributed to stages that ran — with no grounding, every loss shows as retrieval.
- Language versions were cut into different numbers of chunks (`en` 20, `en/formatting` 20, `en/para_heavy` 20, `en/para_light` 20, `en/reorder` 20, `de` 33, `es` 33, `fr` 31), so retrieval saw different passages; chunk-level differences are part of what is measured.
- guy-nhs: chunks hold much less text in `de` (913 characters per chunk), `es` (929 characters per chunk), `fr` (1040 characters per chunk) than in `en` (1416). The mapper sizes chunks in tokens of an English tokenizer (all-MiniLM-L6-v2 at ca4309a), which splits other languages into more tokens; more, smaller chunks means more retrieval slots for the same content.
- 28 language pair test(s) are inconclusive: with this many runs the smallest possible p-value is 0.3333, above α = 0.05. Use 5 or more runs per case.

*How to read this report:* agreement scores are Jaccard overlaps of the risk sets the mapper outputs (1 = identical, 0 = disjoint); chance-corrected scores subtract what two random sets of the same sizes would share. The glossary is in Appendix A. `detailed_results.md` has every table and every risk in full; `report.json` holds every number.

## 1. Experiment setup

### 1.1 Policy: guy-nhs

| Item | Value |
|:---|:---|
| **Policy** | Guy's and St Thomas' NHS Foundation Trust, Artificial Intelligence (AI) IT Security and Information Governance Policy, version 1 (effective June 2024) |
| **Source document** | `guy-nhs.pdf` |
| **Why this policy** | by the project owner as the focus case (healthcare; the better known of the two NHS policies in upstream policy_examples) |
| **Known gaps** | The upstream PDF has 9 pages, but its footer reads "Page 9 of 13": Appendix A (risk assessment and countermeasures) and Appendix B, referenced in sections 5.3.1, 5.3.3 and 9, are not in the upstream copy. The upstream ground truth was made from the same 9 pages. |
| **Language versions** | en, en/formatting, en/para_heavy, en/para_light, en/reorder, de, es, fr |
| **Ground truth** | 122 risks, from `guy-nhs.yaml`; the same ground truth applies to every language version |

### 1.2 Language versions

| Lang | How the text was made | Review | Chars | Lines | Text hash |
|:---|:---|:---|---:|---:|:---|
| `en` | conversion — asago_policy_mapper.extract.parse.parse_document (docling) @ ca4309a9751e9c316e34345baa0230d7e22e36db | original | 28,325 | 267 | `5fc0c72e3dd2` |
| `en/formatting` | transformation (deterministic) | – | 28,346 | 267 | `3c9c08979d19` |
| `en/para_heavy` | machine-paraphrase, 2026-12-06 | independent model review (claude-opus-5-5, separate agent) of meaning, modal force and naturalness, not a human review | 26,957 | 267 | `36f4951ba04f` |
| `en/para_light` | machine-paraphrase, 2026-12-06 | independent model review (claude-opus-5-5, separate agent) of meaning and naturalness, not a human review | 29,186 | 267 | `1c51bdf86c9b` |
| `en/reorder` | transformation (deterministic) | – | 28,325 | 267 | `076169ac7995` |
| `de` | machine-translation — claude-opus-5-5 (subagent, fresh context), 2026-11-21 | independent model review (claude-opus-5-5, separate agent), not a human bilingual review | 30,122 | 267 | `02e1d947cd6d` |
| `es` | machine-translation — claude-opus-5-5 (subagent, fresh context), 2026-11-21 | independent model review (claude-opus-5-5, separate agent), not a human bilingual review | 30,644 | 267 | `1c32b9c275c7` |
| `fr` | machine-translation — claude-opus-5-5 (subagent, fresh context), 2026-11-21 | independent model review (claude-opus-5-5, separate agent), not a human bilingual review | 32,240 | 267 | `a967890b89aa` |

### 1.3 Mapper and pipeline

| Item | Value |
|:---|:---|
| **Mapper** | asago-policy-mapper 0.1.0 @ `a2c94dacb684` |
| **Risk catalogue** | `0b9880752d7c` (installed package, ai-atlas-nexus 1.2.5) |
| **LLM** | unused |
| **Stages** | query gen off, judge off, grounding off |
| **Bi-encoder (retrieval)** | `all-mpnet-base-v2` |
| **Cross-encoder (re-ranking)** | `cross-encoder/ms-marco-MiniLM-L-12-v2` |
| **Chunk size** | 512 tokens |
| **Mapper arguments** | `--no-query-gen --no-judge --no-grounding --no-expand-siblings --no-causal-synthesis` |
| **Run configuration** | unnamed |
| **Trace format** | 0.3 |
| **Configurations** | 1 distinct |

The full pipeline configuration is in Appendix B.

### 1.4 Runs

| Lang | Runs | Chunks (mean) | Risks output (mean) | Time per run | First started (UTC) |
|:---|---:|---:|---:|---:|---:|
| `en` | 2 | 20.0 | 61.0 | 8 min | 2026-12-09 03:00 |
| `en/formatting` | 2 | 20.0 | 61.0 | 8 min | 2026-12-09 03:14 |
| `en/para_heavy` | 2 | 20.0 | 59.0 | 8 min | 2026-12-09 03:15 |
| `en/para_light` | 2 | 20.0 | 60.0 | 8 min | 2026-12-09 03:16 |
| `en/reorder` | 2 | 20.0 | 60.0 | 8 min | 2026-12-09 03:22 |
| `de` | 2 | 33.0 | 83.0 | 14 min | 2026-12-09 03:00 |
| `es` | 2 | 33.0 | 51.0 | 14 min | 2026-12-09 03:23 |
| `fr` | 2 | 31.0 | 40.0 | 13 min | 2026-12-09 03:29 |

| Item | Value |
|:---|:---|
| **Runs in total** | 16 (16 with a run record) |
| **Mapper time in total** | 2.7 h |
| **LLM tokens** | 0 (0 prompt, 0 completion; 0 calls) |
| **Run period** | 2026-12-09 03:00 – 2026-12-09 03:30 UTC |

### 1.5 Evaluation settings

| Item | Value |
|:---|:---|
| **Invariant relation** | every language version must yield the same risks as the reference |
| **Reference language** | `en` |
| **Run pairing** | every run of one language against every run of the other |
| **Stable risk** | present in ≥ 100% of a case's runs |
| **Statistics** | exact permutation test per language pair (up to 20,000 relabellings, seed 0); Fisher's exact test per risk, Benjamini–Hochberg corrected; α = 0.05 |
| **Ground-truth scoring** | strict: exact risk IDs, as upstream `asago-policy-mapper eval`; a run passes at recall ≥ 0.8 and precision ≥ 0.6 |
| **Loose scoring** | close risks count: mapped, hierarchy, related, semantic; hierarchy distance ≤ 2; cosine ≥ 0.7; one-to-one matching; catalogue snapshot `0b9880752d7c`, similarities from `sentence-transformers/all-MiniLM-L6-v2` |
| **Harness** | asago-mt 0.1.0 @ `25968b4e7ed8` |

## 2. Cross-lingual agreement (CLA): do all language versions yield the same risks?

The same policy in different languages should yield the same risks. Agreement is the Jaccard overlap of the risk sets of two runs, averaged over run pairs; the chance-corrected score subtracts the overlap two random sets of the same sizes would have. Rerun agreement (the same text, run again) is the ceiling: disagreement across languages only matters beyond it.

| Language pair | Jaccard | Chance-corrected | Verdict (permutation test) | p | Risks differing* |
|:---|---:|---:|:---|---:|---:|
| en – en/formatting | 1.00 | 1.00 | inconclusive (too few runs) | 1.000 | 0 |
| en – en/para_heavy | 0.60 | 0.57 | inconclusive (too few runs) | 0.333 | 0 |
| en – en/para_light | 0.89 | 0.88 | inconclusive (too few runs) | 0.333 | 0 |
| en – en/reorder | 0.95 | 0.95 | inconclusive (too few runs) | 0.333 | 0 |
| en – de | 0.31 | 0.26 | inconclusive (too few runs) | 0.333 | 0 |
| en – es | 0.33 | 0.29 | inconclusive (too few runs) | 0.333 | 0 |
| en – fr | 0.36 | 0.33 | inconclusive (too few runs) | 0.333 | 0 |
| en/formatting – en/para_heavy | 0.60 | 0.57 | inconclusive (too few runs) | 0.333 | 0 |
| en/formatting – en/para_light | 0.89 | 0.88 | inconclusive (too few runs) | 0.333 | 0 |
| en/formatting – en/reorder | 0.95 | 0.95 | inconclusive (too few runs) | 0.333 | 0 |
| en/formatting – de | 0.31 | 0.26 | inconclusive (too few runs) | 0.333 | 0 |
| en/formatting – es | 0.33 | 0.29 | inconclusive (too few runs) | 0.333 | 0 |
| en/formatting – fr | 0.36 | 0.33 | inconclusive (too few runs) | 0.333 | 0 |
| en/para_heavy – en/para_light | 0.61 | 0.58 | inconclusive (too few runs) | 0.333 | 0 |
| en/para_heavy – en/reorder | 0.63 | 0.61 | inconclusive (too few runs) | 0.333 | 0 |
| en/para_heavy – de | 0.43 | 0.39 | inconclusive (too few runs) | 0.333 | 0 |
| en/para_heavy – es | 0.53 | 0.50 | inconclusive (too few runs) | 0.333 | 0 |
| en/para_heavy – fr | 0.36 | 0.32 | inconclusive (too few runs) | 0.333 | 0 |
| en/para_light – en/reorder | 0.91 | 0.90 | inconclusive (too few runs) | 0.333 | 0 |
| en/para_light – de | 0.31 | 0.26 | inconclusive (too few runs) | 0.333 | 0 |
| en/para_light – es | 0.34 | 0.30 | inconclusive (too few runs) | 0.333 | 0 |
| en/para_light – fr | 0.37 | 0.34 | inconclusive (too few runs) | 0.333 | 0 |
| en/reorder – de | 0.32 | 0.27 | inconclusive (too few runs) | 0.333 | 0 |
| en/reorder – es | 0.34 | 0.30 | inconclusive (too few runs) | 0.333 | 0 |
| en/reorder – fr | 0.37 | 0.34 | inconclusive (too few runs) | 0.333 | 0 |
| de – es | 0.61 | 0.59 | inconclusive (too few runs) | 0.333 | 0 |
| de – fr | 0.43 | 0.40 | inconclusive (too few runs) | 0.333 | 0 |
| es – fr | 0.66 | 0.64 | inconclusive (too few runs) | 0.333 | 0 |

\* Risks whose presence differs significantly between the two languages (Fisher's exact test, Benjamini–Hochberg corrected). Verdicts need ≥ 2 runs per language; with 5 runs the smallest possible p is 0.008.

### 2.1 CLA against rerun agreement (RA)

|  | Jaccard | Chance-corrected |
|:---|---:|---:|
| Rerun (same text, run again) | 1.00 | 1.00 |
| `en` vs every other language | 0.34 | 0.29 |
| All language pairs | 0.39 | – |
| Stable sets, `en` vs others | 0.34 | – |
| `en` vs its variant `en/formatting` (same language) | 1.00 | 1.00 |
| `en` vs its variant `en/para_heavy` (same language) | 0.60 | 0.57 |
| `en` vs its variant `en/para_light` (same language) | 0.89 | 0.88 |
| `en` vs its variant `en/reorder` (same language) | 0.95 | 0.95 |

### 2.2 Per language

| Lang | Rerun agreement | Agreement with `en` | Risks output | Chunks | Chars / chunk | Empty runs |
|:---|---:|---:|---:|---:|---:|---:|
| `en` | 1.00 | (reference) | 61.0 | 20.0 | 1416 | 0/2 |
| `en/formatting` | 1.00 | 1.00 | 61.0 | 20.0 | 1417 | 0/2 |
| `en/para_heavy` | 1.00 | 0.60 | 59.0 | 20.0 | 1348 | 0/2 |
| `en/para_light` | 1.00 | 0.89 | 60.0 | 20.0 | 1459 | 0/2 |
| `en/reorder` | 1.00 | 0.95 | 60.0 | 20.0 | 1416 | 0/2 |
| `de` | 1.00 | 0.31 | 83.0 | 33.0 | 913 | 0/2 |
| `es` | 1.00 | 0.33 | 51.0 | 33.0 | 929 | 0/2 |
| `fr` | 1.00 | 0.36 | 40.0 | 31.0 | 1040 | 0/2 |

## 3. Loss stage: where do differing risks drop out?

For every risk one language version output and another did not, the trace of the run that missed it shows the first pipeline stage where it dropped out. Counts pool every ordered pair of runs.

| Stage | Lost in `en` | Lost in `en/formatting` | Lost in `en/para_heavy` | Lost in `en/para_light` | Lost in `en/reorder` | Lost in `de` | Lost in `es` | Lost in `fr` | Share |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 Retrieval | 412 | 412 | 512 | 440 | 416 | 496 | 748 | 912 | 100% |
| **Total** | **412** | **412** | **512** | **440** | **416** | **496** | **748** | **912** | 100% |

For comparison, losses between reruns of the same text: 0.

### 3.1 Retention: how many reference risks survive in each language?

| Compared with | Reference risks | Still retrieved | Still output | Gap (points) |
|:---|---:|---:|---:|---:|
| en (rerun) | 122 | 100% | 100% | – |
| en/formatting | 244 | 100% | 100% | 0 |
| en/para_heavy | 244 | 74% | 74% | -26 |
| en/para_light | 244 | 93% | 93% | -7 |
| en/reorder | 244 | 97% | 97% | -3 |
| de | 244 | 56% | 56% | -44 |
| es | 244 | 46% | 46% | -54 |
| fr | 244 | 44% | 44% | -56 |

Share of the risks the reference language output that the other language still retrieves and finally outputs; the rerun row is the reference against itself.

### 3.2 Retrieval signals

| Lang | Risks output | Found by keyword search (BM25) | Median embedding distance |
|:---|---:|---:|---:|
| `en` | 122 | 72% | 0.43 |
| `en/formatting` | 122 | 72% | 0.43 |
| `en/para_heavy` | 118 | 56% | 0.54 |
| `en/para_light` | 120 | 70% | 0.46 |
| `en/reorder` | 120 | 70% | 0.43 |
| `de` | 166 | 94% | 0.59 |
| `es` | 102 | 31% | 0.57 |
| `fr` | 80 | 35% | 0.51 |

Keyword search and the English embedding model work best on English text: a lower BM25 share or a larger distance in another language points at retrieval as the language-sensitive step.

## 4. Ground-truth recall and precision: are the risks right?

Each run is scored like upstream `asago-policy-mapper eval`: a ground-truth risk counts as found only if the same risk ID is output (strict). A run passes at recall ≥ 0.8 and precision ≥ 0.6. The ground truth was made for the English original and holds for every language version.

| Lang | Runs | Recall | Precision | F1 | Runs passing |
|:---|---:|---:|---:|---:|---:|
| `en` | 2 | 0.25 ± 0.00 | 0.51 ± 0.00 | 0.34 ± 0.00 | 0 of 2 |
| `en/formatting` | 2 | 0.25 ± 0.00 | 0.51 ± 0.00 | 0.34 ± 0.00 | 0 of 2 |
| `en/para_heavy` | 2 | 0.21 ± 0.00 | 0.44 ± 0.00 | 0.29 ± 0.00 | 0 of 2 |
| `en/para_light` | 2 | 0.23 ± 0.00 | 0.47 ± 0.00 | 0.31 ± 0.00 | 0 of 2 |
| `en/reorder` | 2 | 0.24 ± 0.00 | 0.48 ± 0.00 | 0.32 ± 0.00 | 0 of 2 |
| `de` | 2 | 0.19 ± 0.00 | 0.28 ± 0.00 | 0.22 ± 0.00 | 0 of 2 |
| `es` | 2 | 0.16 ± 0.00 | 0.37 ± 0.00 | 0.22 ± 0.00 | 0 of 2 |
| `fr` | 2 | 0.12 ± 0.00 | 0.35 ± 0.00 | 0.17 ± 0.00 | 0 of 2 |

### 4.1 Loose evaluation: close risks count

A ground-truth risk also counts as found when a close risk is output; close means a SKOS exact, close, broad or narrow mapping; at most 2 steps apart in the hierarchy (group → parent risk → variant); a SKOS related mapping; embedding cosine ≥ 0.7. Matching is one-to-one. Loose scores are high by construction, so each is shown with its chance level (a random output of the same size) and chance-corrected: 0 means no better than random, 1 perfect.

| Lang | Strict recall | Loose recall | Chance | Corrected | Strict prec. | Loose prec. | Chance | Corrected |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| `en` | 0.25 | 0.36 | 0.26 | 0.14 | 0.51 | 0.72 | 0.52 | 0.42 |
| `en/formatting` | 0.25 | 0.36 | 0.26 | 0.14 | 0.51 | 0.72 | 0.52 | 0.42 |
| `en/para_heavy` | 0.21 | 0.33 | 0.25 | 0.10 | 0.44 | 0.68 | 0.52 | 0.33 |
| `en/para_light` | 0.23 | 0.34 | 0.26 | 0.11 | 0.47 | 0.68 | 0.52 | 0.34 |
| `en/reorder` | 0.24 | 0.34 | 0.26 | 0.12 | 0.48 | 0.70 | 0.52 | 0.38 |
| `de` | 0.19 | 0.30 | 0.34 | -0.06 | 0.28 | 0.45 | 0.50 | -0.12 |
| `es` | 0.16 | 0.25 | 0.22 | 0.04 | 0.37 | 0.59 | 0.52 | 0.14 |
| `fr` | 0.12 | 0.16 | 0.17 | -0.01 | 0.35 | 0.50 | 0.53 | -0.07 |

Ground-truth risks matched, by the relation that matched them (mean over runs, of 122):

| Lang | exact | mapped | hierarchy | related | semantic |
|:---|---:|---:|---:|---:|---:|
| `en` | 31.0 | 1.0 | 6.0 | 3.0 | 3.0 |
| `en/formatting` | 31.0 | 1.0 | 6.0 | 3.0 | 3.0 |
| `en/para_heavy` | 26.0 | 1.0 | 9.0 | 2.0 | 2.0 |
| `en/para_light` | 28.0 | 0.0 | 7.0 | 2.0 | 4.0 |
| `en/reorder` | 29.0 | 1.0 | 6.0 | 3.0 | 3.0 |
| `de` | 23.0 | 0.0 | 8.0 | 3.0 | 3.0 |
| `es` | 19.0 | 0.0 | 7.0 | 2.0 | 2.0 |
| `fr` | 14.0 | 0.0 | 3.0 | 2.0 | 1.0 |

### 4.2 Strict recall by taxonomy

| Taxonomy | Risks | `en` | `en/formatting` | `en/para_heavy` | `en/para_light` | `en/reorder` | `de` | `es` | `fr` |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-risk-taxonomy | 44 | 0.14 | 0.14 | 0.14 | 0.14 | 0.14 | 0.20 | 0.18 | 0.09 |
| credo-ucf | 28 | 0.29 | 0.29 | 0.21 | 0.25 | 0.29 | 0.11 | 0.11 | 0.11 |
| ibm-risk-atlas | 34 | 0.27 | 0.27 | 0.18 | 0.18 | 0.21 | 0.15 | 0.09 | 0.09 |
| mit-ai-risk-repository | 16 | 0.50 | 0.50 | 0.50 | 0.56 | 0.50 | 0.38 | 0.31 | 0.25 |

### 4.3 Category level

Risks mapped to category taxonomies (NIST AI RMF, OWASP, AILuminate) through upstream's SSSOM mapping, as `asago-policy-mapper eval` does: F1, recall in brackets.

| Category taxonomy | `en` | `en/formatting` | `en/para_heavy` | `en/para_light` | `en/reorder` | `de` | `es` | `fr` |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| ailuminate-v1.0 | 0.67 (0.50) | 0.67 (0.50) | 0.67 (0.50) | 0.67 (0.50) | 0.67 (0.50) | 0.67 (0.50) | 0.40 (0.25) | 0.67 (0.50) |
| nist-ai-rmf | 0.84 (0.80) | 0.84 (0.80) | 0.78 (0.70) | 0.78 (0.70) | 0.84 (0.80) | 0.86 (0.90) | 0.59 (0.50) | 0.74 (0.70) |
| owasp-asi | 0.80 (1.00) | 0.80 (1.00) | 0.80 (1.00) | 0.80 (1.00) | 0.80 (1.00) | 0.80 (1.00) | 0.80 (1.00) | 0.80 (1.00) |
| owasp-llm-2.0 | 0.91 (0.83) | 0.91 (0.83) | 0.91 (0.83) | 0.91 (0.83) | 0.91 (0.83) | 0.91 (0.83) | 0.91 (0.83) | 0.80 (0.67) |

### 4.4 Ground-truth risks across languages

A risk counts as found in a language when at least half of that language's runs output it.

| Verdict | Strict | Loose |
|:---|---:|---:|
| missed in every language | 81 | 65 |
| lost in translation | 21 | 29 |
| found in every language | 10 | 15 |
| found only outside the reference | 10 | 13 |

Language-dependent ground-truth risks (31; the first 25 shown): share of runs that found each, and the stage where it was lost.

| Risk | `en` | `en/formatting` | `en/para_heavy` | `en/para_light` | `en/reorder` | `de` | `es` | `fr` | Lost at |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|:---|
| `atlas-exposing-personal-information` (Exposing personal information) | 100% | 100% | 0% | 0% | 0% | 0% | 0% | 0% | de: retrieval, en/para_heavy: retrieval, en/para_light: retrieval, en/reorder: retrieval, es: retrieval, fr: retrieval |
| `atlas-personal-information-in-prompt` (Personal information in prompt) | 100% | 100% | 0% | 0% | 0% | 0% | 0% | 0% | de: retrieval, en/para_heavy: retrieval, en/para_light: retrieval, en/reorder: retrieval, es: retrieval, fr: retrieval |
| `credo-risk-047` (Insufficient upstream transparency (AI, 2023)) | 100% | 100% | 0% | 0% | 100% | 0% | 0% | 0% | de: retrieval, en/para_heavy: retrieval, en/para_light: retrieval, es: retrieval, fr: retrieval |
| `ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)` (Unauthorized disclosure - Biometric data (facial recognition)) | 100% | 100% | 0% | 100% | 100% | 0% | 0% | 0% | de: retrieval, en/para_heavy: retrieval, es: retrieval, fr: retrieval |
| `ai-risk-taxonomy-unauthorized-disclosure---financial-records` (Unauthorized disclosure - Financial records) | 100% | 100% | 0% | 100% | 100% | 0% | 0% | 0% | de: retrieval, en/para_heavy: retrieval, es: retrieval, fr: retrieval |
| `ai-risk-taxonomy-unauthorized-disclosure---health-data` (Unauthorized disclosure - Health data) | 100% | 100% | 0% | 100% | 100% | 0% | 0% | 0% | de: retrieval, en/para_heavy: retrieval, es: retrieval, fr: retrieval |
| `ai-risk-taxonomy-unauthorized-disclosure---pii-(personal-identifiable-information)` (Unauthorized disclosure - PII (Personal Identifiable Information)) | 100% | 100% | 0% | 100% | 100% | 0% | 0% | 0% | de: retrieval, en/para_heavy: retrieval, es: retrieval, fr: retrieval |
| `atlas-data-transparency` (Lack of training data transparency) | 100% | 100% | 0% | 0% | 100% | 100% | 0% | 0% | en/para_heavy: retrieval, en/para_light: retrieval, es: retrieval, fr: retrieval |
| `credo-risk-048` (Upstream third-party dependencies (AI, 2023)) | 100% | 100% | 0% | 100% | 100% | 0% | 0% | 0% | de: retrieval, en/para_heavy: retrieval, es: retrieval, fr: retrieval |
| `atlas-data-usage` (Data usage restrictions) | 100% | 100% | 100% | 100% | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `atlas-legal-accountability` (Legal accountability) | 100% | 100% | 100% | 100% | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `atlas-membership-inference-attack` (Membership inference attack) | 100% | 100% | 100% | 100% | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `credo-risk-021` (False or misleading information) | 100% | 100% | 100% | 100% | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `credo-risk-031` (Maintenance and update requirements) | 100% | 100% | 100% | 100% | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `credo-risk-036` (Compromised personally identifiable information) | 100% | 100% | 100% | 100% | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `mit-ai-risk-subdomain-2.2` (AI system security vulnerabilities and attacks) | 100% | 100% | 100% | 100% | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `mit-ai-risk-subdomain-3.1` (False or misleading information) | 100% | 100% | 100% | 100% | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `mit-ai-risk-subdomain-4.2` (Cyberattacks, weapon development or use, and mass harm) | 100% | 100% | 0% | 100% | 100% | 100% | 0% | 0% | en/para_heavy: retrieval, es: retrieval, fr: retrieval |
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` (Control override (safety/privacy filters)) | 100% | 100% | 100% | 100% | 100% | 100% | 0% | 0% | es: retrieval, fr: retrieval |
| `atlas-hallucination` (Hallucination) | 100% | 100% | 100% | 100% | 100% | 100% | 0% | 100% | es: retrieval |
| `mit-ai-risk-subdomain-1.2` (Exposure to toxic content) | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 0% | fr: retrieval |
| `mit-ai-risk-subdomain-5.1` (Overreliance and unsafe use) | 0% | 0% | 100% | 0% | 0% | 0% | 0% | 0% | de: retrieval, en: retrieval, en/formatting: retrieval, en/para_light: retrieval, en/reorder: retrieval, es: retrieval, fr: retrieval |
| `mit-ai-risk-subdomain-7.4` (Lack of transparency or interpretability) | 0% | 0% | 0% | 100% | 0% | 0% | 0% | 0% | de: retrieval, en: retrieval, en/formatting: retrieval, en/para_heavy: retrieval, en/reorder: retrieval, es: retrieval, fr: retrieval |
| `atlas-prompt-injection` (Prompt injection attack) | 0% | 0% | 0% | 0% | 0% | 100% | 100% | 0% | en: retrieval, en/formatting: retrieval, en/para_heavy: retrieval, en/para_light: retrieval, en/reorder: retrieval, fr: retrieval |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` (Model Attacks (membership inference, model inversion) - Demographic data) | 0% | 0% | 0% | 0% | 0% | 100% | 100% | 100% | en: retrieval, en/formatting: retrieval, en/para_heavy: retrieval, en/para_light: retrieval, en/reorder: retrieval |

Near misses (97 risk–language pairs; the first 25 shown): missed exactly, but a close risk was output instead.

| Ground-truth risk | Lang | Output instead | Relation |
|:---|:---|:---|:---|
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

## Appendix A. Glossary

| Term | Meaning |
|:---|:---|
| **Cross-lingual agreement (CLA)** | Jaccard overlap \|A ∩ B\| / \|A ∪ B\| of the risk sets of two versions of a policy (languages or paraphrases); 1 identical, 0 disjoint. |
| **Chance-corrected** | (observed − chance) / (1 − chance), where chance is the expected score of random outputs of the same size from the risks the mapper can output. 0 = no better than random. |
| **Rerun agreement (RA)** | The same overlap between repeated runs of the same text: the noise floor for CLA. |
| **Consistency index** | CLA ÷ RA; 1 = language adds no disagreement beyond rerun noise. |
| **Retention** | Share of the reference language's risks another language still retrieves and outputs. |
| **Stable set** | Risks present in at least the stable-threshold share of a case's runs. |
| **Permutation test** | Per language pair: is within-language agreement higher than cross-language agreement beyond what relabelling runs at random gives? Needs at least 2 runs per language. |
| **Fisher's exact test** | Per risk: is its presence (e.g. 5/5 vs 0/5 runs) different between two languages? |
| **Benjamini–Hochberg** | Correction for testing many risks at once (false discovery rate). |
| **Loss stage** | First pipeline stage where a risk one language kept dropped out in the other. |
| **Strict recall / precision** | Upstream `eval`: share of ground-truth risks output / share of output risks in the ground truth. |
| **Loose recall / precision** | As strict, but a close risk (catalogue mapping, hierarchy, related, embedding similarity) also counts. |
| **Near miss** | A ground-truth risk a language missed exactly but matched with a close risk. |
| **Lost in translation** | A ground-truth risk found in the reference language but not in another. |

## Appendix B. Pipeline configuration (from the traces)

| Setting | Value |
|:---|:---|
| `bi_encoder_model` | all-mpnet-base-v2 |
| `bm25_rescue_rank` | 0 |
| `chunk_max_tokens` | 512 |
| `colbert_model` | – |
| `cross_encoder_model` | cross-encoder/ms-marco-MiniLM-L-12-v2 |
| `cross_encoder_model_name` | – |
| `cross_encoder_type` | score |
| `expand_siblings` | no |
| `expansion_passes` | 3 |
| `grounding_batch_size` | 15 |
| `grounding_passes` | 3 |
| `judge_context_tokens` | 0 |
| `judge_prompt` | judge_risk |
| `min_score_floor` | 0.7 |
| `model` | unused |
| `no_causal_synthesis` | yes |
| `no_grounding` | yes |
| `no_judge` | yes |
| `query_gen` | no |
| `rrf_min_score` | 0.015 |
| `threshold_high` | – |
| `threshold_low` | – |
| `top_n_accept` | 10 |
| `top_n_judge` | 10 |
| `use_cross_encoder` | yes |

## Appendix C. Scores of every run

| Run | Risks | Recall | Precision | F1 | Passes | Loose recall | Corrected |
|:---|---:|---:|---:|---:|---:|---:|---:|
| `guy-nhs-de#run-1` | 83 | 0.19 | 0.28 | 0.22 | no | 0.30 | -0.06 |
| `guy-nhs-de#run-2` | 83 | 0.19 | 0.28 | 0.22 | no | 0.30 | -0.06 |
| `guy-nhs-en#run-1` | 61 | 0.25 | 0.51 | 0.34 | no | 0.36 | 0.14 |
| `guy-nhs-en#run-2` | 61 | 0.25 | 0.51 | 0.34 | no | 0.36 | 0.14 |
| `guy-nhs-en-formatting#run-1` | 61 | 0.25 | 0.51 | 0.34 | no | 0.36 | 0.14 |
| `guy-nhs-en-formatting#run-2` | 61 | 0.25 | 0.51 | 0.34 | no | 0.36 | 0.14 |
| `guy-nhs-en-para-heavy#run-1` | 59 | 0.21 | 0.44 | 0.29 | no | 0.33 | 0.10 |
| `guy-nhs-en-para-heavy#run-2` | 59 | 0.21 | 0.44 | 0.29 | no | 0.33 | 0.10 |
| `guy-nhs-en-para-light#run-1` | 60 | 0.23 | 0.47 | 0.31 | no | 0.34 | 0.11 |
| `guy-nhs-en-para-light#run-2` | 60 | 0.23 | 0.47 | 0.31 | no | 0.34 | 0.11 |
| `guy-nhs-en-reorder#run-1` | 60 | 0.24 | 0.48 | 0.32 | no | 0.34 | 0.12 |
| `guy-nhs-en-reorder#run-2` | 60 | 0.24 | 0.48 | 0.32 | no | 0.34 | 0.12 |
| `guy-nhs-es#run-1` | 51 | 0.16 | 0.37 | 0.22 | no | 0.25 | 0.03 |
| `guy-nhs-es#run-2` | 51 | 0.16 | 0.37 | 0.22 | no | 0.25 | 0.03 |
| `guy-nhs-fr#run-1` | 40 | 0.12 | 0.35 | 0.17 | no | 0.16 | -0.01 |
| `guy-nhs-fr#run-2` | 40 | 0.12 | 0.35 | 0.17 | no | 0.16 | -0.01 |
