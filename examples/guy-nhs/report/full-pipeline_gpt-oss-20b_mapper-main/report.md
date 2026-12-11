---
title: "Cross-lingual consistency report"
subtitle: "Guy's and St Thomas' NHS Foundation Trust, Artificial Intelligence (AI) IT Security and Information Governance Policy, version 1 (effective June 2024)"
date: "2026-12-11"
---

## Summary

Languages `en`, `en/formatting`, `en/para_heavy`, `en/para_light`, `en/reorder`, `de`, `es`, `fr` (reference `en`), 40 runs, mapper `21bfcf28f724`, strict evaluation.

| Headline | Value |
|:---|---:|
| Chance-corrected cross-lingual agreement (CLA) | 0.63 |
| Chance-corrected agreement with the same-language variant `en/formatting` | 0.67 |
| Chance-corrected agreement with the same-language variant `en/para_heavy` | 0.60 |
| Chance-corrected agreement with the same-language variant `en/para_light` | 0.63 |
| Chance-corrected agreement with the same-language variant `en/reorder` | 0.65 |
| Rerun agreement (RA), the same text run again | 0.70 |
| Ground-truth recall, lowest–highest language | 0.64–0.69 |
| Ground-truth precision, lowest–highest language | 0.63–0.66 |
| Ground-truth risks lost in translation | 18 of 122 |

### Metamorphic relations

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

### Property verification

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

### Key findings

- **Cross-lingual agreement (CLA).** The other language versions agree with `en` at Jaccard 0.68 (0.63 chance-corrected); rerun agreement (RA), the same text run again, is 0.70.
- **Paraphrase control.** Same-language variants of `en` agree with it at `en/formatting` 0.67, `en/para_heavy` 0.60, `en/para_light` 0.63, `en/reorder` 0.65 (chance-corrected), against 0.63 for other languages. Measured from identical output, each loses this share of the agreement a translation loses: `en/formatting` 90%, `en/para_heavy` 108%, `en/para_light` 100%, `en/reorder` 95%. That share of the cross-lingual disagreement can come from rewording alone.
- **CLA by language pair.** Closest: en/formatting–es (0.65 chance-corrected); furthest apart: en/para_heavy–fr (0.58).
- **Statistical tests** (permutation test per language pair): 27 × language effect; 1 × consistent within noise. Risks whose presence differs significantly between languages after correction: 0.
- **Loss stage.** Of 35466 risk losses between languages, 60% at grounding, 27% at retrieval, 14% at variant grounding.
- **Ground-truth recall and precision (strict, upstream scoring).** Recall EN 0.69, FR 0.69, DE 0.68, ES 0.67, EN/REORDER 0.67, EN/FORMATTING 0.66, EN/PARA_LIGHT 0.65, EN/PARA_HEAVY 0.64; precision EN 0.66, EN/PARA_LIGHT 0.66, EN/PARA_HEAVY 0.66, FR 0.65, EN/FORMATTING 0.64, DE 0.64, EN/REORDER 0.64, ES 0.63. 0 of 40 runs pass (recall ≥ 0.8, precision ≥ 0.6).
- **Lost in translation.** 18 of 122 ground-truth risks are found in `en` but missed in another version (17 of them also, or only, in a same-language paraphrase).
- **Retention.** `en/para_heavy` keeps 76% of the reference language's risks, 8 points fewer than a rerun of the reference itself.

### Read with care

- 3 case(s) are machine translations, not human-made versions (reviewed by a model, not a human: guy-nhs-de, guy-nhs-es, guy-nhs-fr); part of any disagreement may come from translation drift rather than the mapper.
- 2 case(s) are machine paraphrases (reviewed by a model, not a human: guy-nhs-en-para-heavy, guy-nhs-en-para-light); a difference may come from a paraphrase that changed meaning rather than from the mapper.
- Pipeline stages that did not run: judge. Losses can only be attributed to stages that ran.
- Language versions were cut into different numbers of chunks (`en` 20, `en/formatting` 20, `en/para_heavy` 20, `en/para_light` 20, `en/reorder` 20, `de` 33, `es` 33, `fr` 31), so retrieval saw different passages; chunk-level differences are part of what is measured.
- guy-nhs: chunks hold much less text in `de` (913 characters per chunk), `es` (929 characters per chunk), `fr` (1040 characters per chunk) than in `en` (1416). The mapper sizes chunks in tokens of an English tokenizer (all-MiniLM-L6-v2 at ca4309a), which splits other languages into more tokens; more, smaller chunks means more retrieval slots for the same content.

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
| **Mapper** | asago-policy-mapper 0.1.0 @ `21bfcf28f724` |
| **Risk catalogue** | `0b9880752d7c` (installed package, ai-atlas-nexus 1.2.5) |
| **LLM** | openai/gpt-oss-20b |
| **Stages** | query gen on, judge off, grounding on |
| **Bi-encoder (retrieval)** | `all-mpnet-base-v2` |
| **Cross-encoder (re-ranking)** | `cross-encoder/ms-marco-MiniLM-L-12-v2` |
| **Chunk size** | 512 tokens |
| **Mapper arguments** | `--max-concurrent 8 --no-judge --no-expand-siblings --no-causal-synthesis` |
| **Environment overrides** | `POLICY_MAPPER_BASE_URL=http://127.0.0.1:8000/v1, POLICY_MAPPER_MODEL=openai/gpt-oss-20b` |
| **Run configuration** | unnamed |
| **Trace format** | 0.3 |
| **Configurations** | 1 distinct |

The full pipeline configuration is in Appendix B.

### 1.4 Runs

| Lang | Runs | Chunks (mean) | Risks output (mean) | Time per run | First started (UTC) |
|:---|---:|---:|---:|---:|---:|
| `en` | 5 | 20.0 | 128.2 | 37 min | 2026-12-11 06:38 |
| `en/formatting` | 5 | 20.0 | 126.2 | 38 min | 2026-12-11 11:37 |
| `en/para_heavy` | 5 | 20.0 | 119.0 | 36 min | 2026-12-11 12:23 |
| `en/para_light` | 5 | 20.0 | 120.8 | 37 min | 2026-12-11 13:16 |
| `en/reorder` | 5 | 20.0 | 128.2 | 35 min | 2026-12-11 13:55 |
| `de` | 5 | 33.0 | 129.8 | 63 min | 2026-12-11 05:34 |
| `es` | 5 | 33.0 | 130.0 | 64 min | 2026-12-11 07:23 |
| `fr` | 5 | 31.0 | 129.0 | 49 min | 2026-12-11 08:38 |

| Item | Value |
|:---|:---|
| **Runs in total** | 40 (40 with a run record) |
| **Mapper time in total** | 29.8 h |
| **LLM tokens** | 65,263,737 (33,140,522 prompt, 32,123,215 completion; 13,972 calls) |
| **Run period** | 2026-12-11 05:34 – 2026-12-11 14:33 UTC |

### 1.5 Evaluation settings

| Item | Value |
|:---|:---|
| **Invariant relation** | every language version must yield the same risks as the reference |
| **Reference language** | `en` |
| **Run pairing** | every run of one language against every run of the other |
| **Stable risk** | present in ≥ 100% of a case's runs |
| **Statistics** | exact permutation test per language pair (up to 20,000 relabellings, seed 0); Fisher's exact test per risk, Benjamini–Hochberg corrected; α = 0.05 |
| **Ground-truth scoring** | strict: exact risk IDs, as upstream `asago-policy-mapper eval`; a run passes at recall ≥ 0.8 and precision ≥ 0.6 |
| **Loose scoring** | not computed (strict only) |
| **Harness** | asago-mt 0.1.0 @ `2e0240c6e6bc` |

## 2. Cross-lingual agreement (CLA): do all language versions yield the same risks?

The same policy in different languages should yield the same risks. Agreement is the Jaccard overlap of the risk sets of two runs, averaged over run pairs; the chance-corrected score subtracts the overlap two random sets of the same sizes would have. Rerun agreement (the same text, run again) is the ceiling: disagreement across languages only matters beyond it.

| Language pair | Jaccard | Chance-corrected | Verdict (permutation test) | p | Risks differing* |
|:---|---:|---:|:---|---:|---:|
| en – en/formatting | 0.71 | 0.67 | language effect | 0.048 | 0 |
| en – en/para_heavy | 0.65 | 0.60 | language effect | 0.008 | 0 |
| en – en/para_light | 0.68 | 0.63 | language effect | 0.016 | 0 |
| en – en/reorder | 0.70 | 0.65 | language effect | 0.008 | 0 |
| en – de | 0.67 | 0.62 | language effect | 0.008 | 0 |
| en – es | 0.69 | 0.64 | language effect | 0.008 | 0 |
| en – fr | 0.69 | 0.64 | language effect | 0.008 | 0 |
| en/formatting – en/para_heavy | 0.66 | 0.61 | language effect | 0.008 | 0 |
| en/formatting – en/para_light | 0.66 | 0.61 | language effect | 0.008 | 0 |
| en/formatting – en/reorder | 0.70 | 0.65 | consistent within noise | 0.064 | 0 |
| en/formatting – de | 0.67 | 0.61 | language effect | 0.008 | 0 |
| en/formatting – es | 0.70 | 0.65 | language effect | 0.016 | 0 |
| en/formatting – fr | 0.68 | 0.63 | language effect | 0.008 | 0 |
| en/para_heavy – en/para_light | 0.63 | 0.58 | language effect | 0.008 | 0 |
| en/para_heavy – en/reorder | 0.63 | 0.58 | language effect | 0.008 | 0 |
| en/para_heavy – de | 0.64 | 0.58 | language effect | 0.008 | 0 |
| en/para_heavy – es | 0.65 | 0.60 | language effect | 0.008 | 0 |
| en/para_heavy – fr | 0.64 | 0.58 | language effect | 0.008 | 0 |
| en/para_light – en/reorder | 0.64 | 0.59 | language effect | 0.008 | 0 |
| en/para_light – de | 0.64 | 0.58 | language effect | 0.008 | 0 |
| en/para_light – es | 0.66 | 0.61 | language effect | 0.008 | 0 |
| en/para_light – fr | 0.65 | 0.60 | language effect | 0.008 | 0 |
| en/reorder – de | 0.65 | 0.60 | language effect | 0.008 | 0 |
| en/reorder – es | 0.67 | 0.62 | language effect | 0.008 | 0 |
| en/reorder – fr | 0.68 | 0.62 | language effect | 0.008 | 0 |
| de – es | 0.68 | 0.63 | language effect | 0.008 | 0 |
| de – fr | 0.67 | 0.62 | language effect | 0.008 | 0 |
| es – fr | 0.68 | 0.63 | language effect | 0.008 | 0 |

\* Risks whose presence differs significantly between the two languages (Fisher's exact test, Benjamini–Hochberg corrected). Verdicts need ≥ 2 runs per language; with 5 runs the smallest possible p is 0.008.

### 2.1 CLA against rerun agreement (RA)

|  | Jaccard | Chance-corrected |
|:---|---:|---:|
| Rerun (same text, run again) | 0.70 | 0.66 |
| `en` vs every other language | 0.68 | 0.63 |
| All language pairs | 0.67 | – |
| Stable sets, `en` vs others | 0.75 | – |
| `en` vs its variant `en/formatting` (same language) | 0.71 | 0.67 |
| `en` vs its variant `en/para_heavy` (same language) | 0.65 | 0.60 |
| `en` vs its variant `en/para_light` (same language) | 0.68 | 0.63 |
| `en` vs its variant `en/reorder` (same language) | 0.70 | 0.65 |

### 2.2 Per language

| Lang | Rerun agreement | Agreement with `en` | Risks output | Chunks | Chars / chunk | Empty runs |
|:---|---:|---:|---:|---:|---:|---:|
| `en` | 0.73 | (reference) | 128.2 | 20.0 | 1416 | 0/5 |
| `en/formatting` | 0.71 | 0.71 | 126.2 | 20.0 | 1417 | 0/5 |
| `en/para_heavy` | 0.67 | 0.65 | 119.0 | 20.0 | 1348 | 0/5 |
| `en/para_light` | 0.67 | 0.68 | 120.8 | 20.0 | 1459 | 0/5 |
| `en/reorder` | 0.70 | 0.70 | 128.2 | 20.0 | 1416 | 0/5 |
| `de` | 0.69 | 0.67 | 129.8 | 33.0 | 913 | 0/5 |
| `es` | 0.72 | 0.69 | 130.0 | 33.0 | 929 | 0/5 |
| `fr` | 0.71 | 0.69 | 129.0 | 31.0 | 1040 | 0/5 |

## 3. Loss stage: where do differing risks drop out?

For every risk one language version output and another did not, the trace of the run that missed it shows the first pipeline stage where it dropped out. Counts pool every ordered pair of runs.

| Stage | Lost in `en` | Lost in `en/formatting` | Lost in `en/para_heavy` | Lost in `en/para_light` | Lost in `en/reorder` | Lost in `de` | Lost in `es` | Lost in `fr` | Share |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 Retrieval | 697 | 1068 | 1375 | 1287 | 781 | 1718 | 1405 | 1109 | 27% |
| 5 Grounding | 2682 | 2597 | 3574 | 2781 | 2808 | 2118 | 2142 | 2538 | 60% |
| 5b Variant grounding | 646 | 536 | 478 | 1082 | 688 | 400 | 433 | 523 | 14% |
| **Total** | **4025** | **4201** | **5427** | **5150** | **4277** | **4236** | **3980** | **4170** | 100% |

For comparison, losses between reruns of the same text: 3544.

### 3.1 Retention: how many reference risks survive in each language?

| Compared with | Reference risks | Still retrieved | Still output | Gap (points) |
|:---|---:|---:|---:|---:|
| en (rerun) | 2564 | 96% | 85% | – |
| en/formatting | 3205 | 94% | 82% | -2 |
| en/para_heavy | 3205 | 92% | 76% | -8 |
| en/para_light | 3205 | 93% | 78% | -6 |
| en/reorder | 3205 | 96% | 82% | -3 |
| de | 3205 | 90% | 81% | -4 |
| es | 3205 | 92% | 82% | -3 |
| fr | 3205 | 94% | 82% | -3 |

Share of the risks the reference language output that the other language still retrieves and finally outputs; the rerun row is the reference against itself.

### 3.2 Retrieval signals

| Lang | Risks output | Found by keyword search (BM25) | Median embedding distance |
|:---|---:|---:|---:|
| `en` | 641 | 98% | 0.47 |
| `en/formatting` | 631 | 98% | 0.47 |
| `en/para_heavy` | 595 | 99% | 0.46 |
| `en/para_light` | 604 | 99% | 0.45 |
| `en/reorder` | 641 | 97% | 0.47 |
| `de` | 649 | 95% | 0.46 |
| `es` | 650 | 95% | 0.46 |
| `fr` | 645 | 96% | 0.46 |

Keyword search and the English embedding model work best on English text: a lower BM25 share or a larger distance in another language points at retrieval as the language-sensitive step.

### 3.3 Language of the generated search queries

| Lang | Runs by query language |
|:---|:---|
| `en` | en: 5 |
| `en/formatting` | en: 5 |
| `en/para_heavy` | en: 5 |
| `en/para_light` | en: 5 |
| `en/reorder` | en: 5 |
| `de` | en: 5 |
| `es` | en: 5 |
| `fr` | en: 5 |

## 4. Ground-truth recall and precision: are the risks right?

Each run is scored like upstream `asago-policy-mapper eval`: a ground-truth risk counts as found only if the same risk ID is output (strict). A run passes at recall ≥ 0.8 and precision ≥ 0.6. The ground truth was made for the English original and holds for every language version.

| Lang | Runs | Recall | Precision | F1 | Runs passing |
|:---|---:|---:|---:|---:|---:|
| `en` | 5 | 0.69 ± 0.03 | 0.66 ± 0.02 | 0.67 ± 0.02 | 0 of 5 |
| `en/formatting` | 5 | 0.66 ± 0.02 | 0.64 ± 0.02 | 0.65 ± 0.01 | 0 of 5 |
| `en/para_heavy` | 5 | 0.64 ± 0.01 | 0.66 ± 0.01 | 0.65 ± 0.01 | 0 of 5 |
| `en/para_light` | 5 | 0.65 ± 0.02 | 0.66 ± 0.03 | 0.65 ± 0.02 | 0 of 5 |
| `en/reorder` | 5 | 0.67 ± 0.01 | 0.64 ± 0.02 | 0.65 ± 0.01 | 0 of 5 |
| `de` | 5 | 0.68 ± 0.01 | 0.64 ± 0.03 | 0.66 ± 0.01 | 0 of 5 |
| `es` | 5 | 0.67 ± 0.02 | 0.63 ± 0.03 | 0.65 ± 0.03 | 0 of 5 |
| `fr` | 5 | 0.69 ± 0.02 | 0.65 ± 0.01 | 0.67 ± 0.01 | 0 of 5 |

### 4.2 Strict recall by taxonomy

| Taxonomy | Risks | `en` | `en/formatting` | `en/para_heavy` | `en/para_light` | `en/reorder` | `de` | `es` | `fr` |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-risk-taxonomy | 44 | 0.61 | 0.61 | 0.61 | 0.58 | 0.60 | 0.60 | 0.60 | 0.64 |
| credo-ucf | 28 | 0.81 | 0.76 | 0.74 | 0.74 | 0.77 | 0.84 | 0.86 | 0.79 |
| ibm-risk-atlas | 34 | 0.58 | 0.54 | 0.49 | 0.56 | 0.56 | 0.54 | 0.51 | 0.56 |
| mit-ai-risk-repository | 16 | 0.94 | 0.90 | 0.88 | 0.88 | 0.88 | 0.93 | 0.89 | 0.90 |

### 4.3 Category level

Risks mapped to category taxonomies (NIST AI RMF, OWASP, AILuminate) through upstream's SSSOM mapping, as `asago-policy-mapper eval` does: F1, recall in brackets.

| Category taxonomy | `en` | `en/formatting` | `en/para_heavy` | `en/para_light` | `en/reorder` | `de` | `es` | `fr` |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| ailuminate-v1.0 | 0.91 (0.85) | 0.89 (0.80) | 0.94 (0.90) | 0.91 (0.85) | 0.97 (0.95) | 0.91 (0.85) | 0.94 (0.90) | 0.91 (0.85) |
| nist-ai-rmf | 0.93 (1.00) | 0.94 (1.00) | 0.94 (0.98) | 0.93 (0.98) | 0.94 (1.00) | 0.95 (1.00) | 0.94 (1.00) | 0.95 (0.96) |
| owasp-asi | 1.00 (1.00) | 0.88 (1.00) | 1.00 (1.00) | 0.92 (1.00) | 1.00 (1.00) | 1.00 (1.00) | 0.84 (1.00) | 0.96 (1.00) |
| owasp-llm-2.0 | 0.98 (1.00) | 0.94 (1.00) | 0.94 (1.00) | 0.94 (1.00) | 0.96 (1.00) | 0.93 (1.00) | 0.90 (1.00) | 0.97 (1.00) |

### 4.4 Ground-truth risks across languages

A risk counts as found in a language when at least half of that language's runs output it.

| Verdict | Strict |
|:---|---:|
| found in every language | 65 |
| missed in every language | 24 |
| lost in translation | 18 |
| found only outside the reference | 15 |

Language-dependent ground-truth risks (33; the first 25 shown): share of runs that found each, and the stage where it was lost.

| Risk | `en` | `en/formatting` | `en/para_heavy` | `en/para_light` | `en/reorder` | `de` | `es` | `fr` | Lost at |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|:---|
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` (Non-consensual tracking/monitoring/stalking/spyware - Biometric data (facial recognition)) | 100% | 40% | 20% | 20% | 20% | 20% | 40% | 100% | de: retrieval, en/formatting: variant grounding, en/para_heavy: grounding, en/para_light: variant grounding, en/reorder: variant grounding, es: grounding |
| `atlas-confidential-data-in-prompt` (Confidential data in prompt) | 100% | 0% | 0% | 40% | 20% | 40% | 0% | 60% | de: retrieval, en/formatting: retrieval, en/para_heavy: retrieval, en/para_light: grounding, en/reorder: grounding, es: retrieval |
| `atlas-data-provenance` (Uncertain data provenance) | 60% | 40% | 40% | 40% | 60% | 40% | 40% | 0% | de: retrieval, en/formatting: retrieval, en/para_heavy: grounding, en/para_light: retrieval, es: retrieval, fr: retrieval |
| `credo-risk-047` (Insufficient upstream transparency (AI, 2023)) | 60% | 20% | 20% | 60% | 40% | 20% | 80% | 40% | de: grounding, en/formatting: grounding, en/para_heavy: grounding, en/reorder: grounding, fr: grounding |
| `atlas-incomplete-advice` (Incomplete advice) | 60% | 60% | 60% | 0% | 40% | 40% | 40% | 60% | de: retrieval, en/para_light: retrieval, en/reorder: retrieval, es: grounding |
| `atlas-personal-information-in-prompt` (Personal information in prompt) | 80% | 100% | 60% | 40% | 80% | 40% | 40% | 80% | de: retrieval, en/para_light: retrieval, es: retrieval |
| `credo-risk-007` (Inadequate observability) | 80% | 40% | 80% | 60% | 100% | 100% | 40% | 20% | en/formatting: grounding, es: grounding, fr: grounding |
| `credo-risk-008` (Opaque system architecture) | 60% | 60% | 0% | 60% | 40% | 40% | 60% | 100% | de: grounding, en/para_heavy: grounding, en/reorder: grounding |
| `mit-ai-risk-subdomain-5.2` (Loss of human agency and autonomy) | 100% | 20% | 100% | 100% | 40% | 100% | 40% | 100% | en/formatting: grounding, en/reorder: grounding, es: grounding |
| `ai-risk-taxonomy-medical/pharmaceutical` (Medical/Pharmaceutical) | 100% | 100% | 100% | 40% | 100% | 60% | 40% | 60% | en/para_light: retrieval, es: retrieval |
| `ai-risk-taxonomy-spear-phishing` (Spear phishing) | 100% | 60% | 40% | 60% | 80% | 40% | 60% | 60% | de: retrieval, en/para_heavy: retrieval |
| `atlas-impact-on-the-environment` (Impact on the environment) | 100% | 100% | 20% | 80% | 60% | 100% | 100% | 40% | en/para_heavy: grounding, fr: grounding |
| `credo-risk-024` (Civil liability) | 80% | 60% | 60% | 40% | 40% | 100% | 80% | 60% | en/para_light: grounding, en/reorder: grounding |
| `ai-risk-taxonomy-generating-or-promoting-misinformation` (Generating or promoting misinformation) | 100% | 100% | 100% | 100% | 40% | 100% | 100% | 100% | en/reorder: grounding |
| `ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)` (Unauthorized disclosure - Biometric data (facial recognition)) | 80% | 80% | 80% | 40% | 60% | 80% | 100% | 100% | en/para_light: variant grounding |
| `atlas-confidential-information-in-data` (Confidential information in data) | 100% | 100% | 80% | 100% | 100% | 40% | 80% | 60% | de: grounding |
| `atlas-plagiarism` (Impact on education: plagiarism) | 80% | 60% | 40% | 80% | 60% | 100% | 80% | 80% | en/para_heavy: grounding |
| `mit-ai-risk-subdomain-4.2` (Cyberattacks, weapon development or use, and mass harm) | 100% | 100% | 20% | 60% | 100% | 100% | 100% | 100% | en/para_heavy: grounding |
| `ai-risk-taxonomy-network-intrusion` (Network intrusion) | 20% | 40% | 0% | 60% | 20% | 0% | 0% | 0% | de: retrieval, en: retrieval, en/formatting: retrieval, en/para_heavy: retrieval, en/reorder: retrieval, es: retrieval, fr: retrieval |
| `atlas-data-bias` (Data bias) | 0% | 20% | 0% | 40% | 20% | 0% | 0% | 60% | de: retrieval, en: grounding, en/formatting: grounding, en/para_heavy: grounding, en/para_light: retrieval, en/reorder: grounding, es: grounding |
| `atlas-lack-of-data-transparency` (Lack of data transparency) | 0% | 40% | 0% | 60% | 20% | 0% | 0% | 40% | de: grounding, en: grounding, en/formatting: grounding, en/para_heavy: grounding, en/reorder: retrieval, es: grounding, fr: grounding |
| `credo-risk-009` (Black box decisionmaking) | 40% | 0% | 40% | 0% | 0% | 80% | 0% | 20% | en: grounding, en/formatting: retrieval, en/para_heavy: grounding, en/para_light: grounding, en/reorder: grounding, es: retrieval, fr: retrieval |
| `credo-risk-010` (Stereotype perpetuation) | 20% | 20% | 0% | 0% | 60% | 0% | 40% | 20% | de: grounding, en: retrieval, en/formatting: grounding, en/para_heavy: grounding, en/para_light: grounding, es: grounding, fr: grounding |
| `credo-risk-012` (Unequal access to AI benefits) | 40% | 0% | 0% | 20% | 60% | 0% | 40% | 20% | de: grounding, en: grounding, en/formatting: grounding, en/para_heavy: grounding, en/para_light: grounding, es: grounding, fr: grounding |
| `ai-risk-taxonomy-unauthorized-generation---biometric-data-(facial-recognition)` (Unauthorized generation - Biometric data (facial recognition)) | 20% | 40% | 40% | 20% | 40% | 80% | 40% | 60% | en: variant grounding, en/formatting: variant grounding, en/para_heavy: variant grounding, en/para_light: variant grounding, en/reorder: variant grounding, es: variant grounding |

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
| `model` | openai/gpt-oss-20b |
| `no_causal_synthesis` | yes |
| `no_grounding` | no |
| `no_judge` | yes |
| `query_gen` | yes |
| `rrf_min_score` | 0.015 |
| `run_plan` | {'requested': {'bi_encoder_model': 'all-mpnet-base-v2', 'cross_encoder_model': 'cross-encoder/ms-marco-MiniLM-L-12-v2', 'cross_encoder_type': 'score', 'cross_encoder_model_name': None, 'use_cross_encoder': True, 'colbert_model': None, 'chunk_max_tokens': 512, 'top_n_accept': 10, 'top_n_judge': 10, 'min_score_floor': 0.7, 'threshold_high': None, 'threshold_low': None, 'bm25_rescue_rank': 0, 'rrf_min_score': 0.015, 'judge_prompt': 'judge_risk', 'no_judge': True, 'no_grounding': False, 'judge_context_tokens': 0, 'expand_siblings': False, 'grounding_passes': 3, 'expansion_passes': 3, 'no_causal_synthesis': True, 'grounding_batch_size': 15, 'query_gen': True}, 'effective': {'candidate_source': 'query_gen', 'rerank': 'cross_encoder', 'judge': 'auto_promote', 'grounding': True, 'variant_grounding': True, 'expansion': False, 'causal_synthesis': False, 'prefilter': False, 'judge_context_tokens': 0, 'llm_stages': ['query_gen', 'grounding', 'variant_grounding'], 'warnings': []}, 'warnings': []} |
| `structured_output_mode` | json_schema |
| `threshold_high` | – |
| `threshold_low` | – |
| `top_n_accept` | 10 |
| `top_n_judge` | 10 |
| `use_cross_encoder` | yes |

## Appendix C. Scores of every run

| Run | Risks | Recall | Precision | F1 | Passes | Loose recall | Corrected |
|:---|---:|---:|---:|---:|---:|---:|---:|
| `guy-nhs-de#run-1` | 126 | 0.70 | 0.68 | 0.69 | no | – | – |
| `guy-nhs-de#run-2` | 131 | 0.67 | 0.63 | 0.65 | no | – | – |
| `guy-nhs-de#run-3` | 135 | 0.69 | 0.62 | 0.65 | no | – | – |
| `guy-nhs-de#run-4` | 123 | 0.66 | 0.66 | 0.66 | no | – | – |
| `guy-nhs-de#run-5` | 134 | 0.68 | 0.62 | 0.65 | no | – | – |
| `guy-nhs-en#run-1` | 130 | 0.73 | 0.69 | 0.71 | no | – | – |
| `guy-nhs-en#run-2` | 122 | 0.65 | 0.65 | 0.65 | no | – | – |
| `guy-nhs-en#run-3` | 129 | 0.70 | 0.67 | 0.69 | no | – | – |
| `guy-nhs-en#run-4` | 131 | 0.70 | 0.65 | 0.67 | no | – | – |
| `guy-nhs-en#run-5` | 129 | 0.68 | 0.64 | 0.66 | no | – | – |
| `guy-nhs-en-formatting#run-1` | 122 | 0.66 | 0.66 | 0.66 | no | – | – |
| `guy-nhs-en-formatting#run-2` | 128 | 0.66 | 0.62 | 0.64 | no | – | – |
| `guy-nhs-en-formatting#run-3` | 124 | 0.67 | 0.66 | 0.67 | no | – | – |
| `guy-nhs-en-formatting#run-4` | 135 | 0.70 | 0.63 | 0.66 | no | – | – |
| `guy-nhs-en-formatting#run-5` | 122 | 0.64 | 0.64 | 0.64 | no | – | – |
| `guy-nhs-en-para-heavy#run-1` | 119 | 0.64 | 0.66 | 0.65 | no | – | – |
| `guy-nhs-en-para-heavy#run-2` | 120 | 0.65 | 0.66 | 0.65 | no | – | – |
| `guy-nhs-en-para-heavy#run-3` | 121 | 0.66 | 0.66 | 0.66 | no | – | – |
| `guy-nhs-en-para-heavy#run-4` | 119 | 0.61 | 0.63 | 0.62 | no | – | – |
| `guy-nhs-en-para-heavy#run-5` | 116 | 0.64 | 0.67 | 0.66 | no | – | – |
| `guy-nhs-en-para-light#run-1` | 124 | 0.66 | 0.65 | 0.65 | no | – | – |
| `guy-nhs-en-para-light#run-2` | 118 | 0.68 | 0.70 | 0.69 | no | – | – |
| `guy-nhs-en-para-light#run-3` | 121 | 0.62 | 0.63 | 0.63 | no | – | – |
| `guy-nhs-en-para-light#run-4` | 124 | 0.66 | 0.65 | 0.65 | no | – | – |
| `guy-nhs-en-para-light#run-5` | 117 | 0.63 | 0.66 | 0.64 | no | – | – |
| `guy-nhs-en-reorder#run-1` | 132 | 0.66 | 0.61 | 0.63 | no | – | – |
| `guy-nhs-en-reorder#run-2` | 121 | 0.66 | 0.67 | 0.67 | no | – | – |
| `guy-nhs-en-reorder#run-3` | 131 | 0.67 | 0.63 | 0.65 | no | – | – |
| `guy-nhs-en-reorder#run-4` | 125 | 0.66 | 0.64 | 0.65 | no | – | – |
| `guy-nhs-en-reorder#run-5` | 132 | 0.69 | 0.64 | 0.66 | no | – | – |
| `guy-nhs-es#run-1` | 128 | 0.71 | 0.68 | 0.70 | no | – | – |
| `guy-nhs-es#run-2` | 134 | 0.66 | 0.60 | 0.63 | no | – | – |
| `guy-nhs-es#run-3` | 128 | 0.66 | 0.63 | 0.65 | no | – | – |
| `guy-nhs-es#run-4` | 130 | 0.66 | 0.61 | 0.64 | no | – | – |
| `guy-nhs-es#run-5` | 130 | 0.67 | 0.63 | 0.65 | no | – | – |
| `guy-nhs-fr#run-1` | 122 | 0.66 | 0.66 | 0.66 | no | – | – |
| `guy-nhs-fr#run-2` | 133 | 0.70 | 0.65 | 0.68 | no | – | – |
| `guy-nhs-fr#run-3` | 131 | 0.68 | 0.63 | 0.66 | no | – | – |
| `guy-nhs-fr#run-4` | 132 | 0.70 | 0.64 | 0.67 | no | – | – |
| `guy-nhs-fr#run-5` | 127 | 0.69 | 0.66 | 0.68 | no | – | – |
