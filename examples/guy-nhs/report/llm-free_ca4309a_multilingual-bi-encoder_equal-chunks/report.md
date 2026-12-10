---
title: "Cross-lingual evaluation: Guy's and St Thomas' AI policy, LLM-free retrieval, mapper ca4309a with a multilingual bi-encoder and equalised chunk sizes"
subtitle: "Guy's and St Thomas' NHS Foundation Trust, Artificial Intelligence (AI) IT Security and Information Governance Policy, version 1 (effective June 2024)"
date: "2026-12-10"
---

## Summary

Languages `en`, `de`, `es`, `fr` (reference `en`), 20 runs, mapper `ca4309a9751e`, loose evaluation.

| Headline | Value |
|:---|---:|
| Chance-corrected cross-lingual agreement (CLA) | 0.40 |
| Rerun agreement (RA), the same text run again | 1.00 |
| Ground-truth recall, lowest–highest language | 0.09–0.30 |
| Ground-truth precision, lowest–highest language | 0.35–0.48 |
| Ground-truth risks lost in translation | 26 of 122 |

### Metamorphic relations

Each follow-up version should yield the same risks as the source version. A *violation* is a risk stable in one version and absent from every run of the other (lost: only in the source; gained: only in the follow-up); the *violation rate* divides them by the risks stable in either version. Also in `results.xml` (JUnit), `violations.jsonl` (one line per violation) and `metrics.csv`.

| Relation | Source → follow-up | Violations (lost / gained) | Violation rate | Agreement, chance-corrected | Ground-truth risks lost | Result |
|:---|:---|---:|---:|---:|---:|:---|
| MR1 translation invariance | `en` → `de` | 38 (30 / 8) | 45% | 0.52 | 18 | failed: violated beyond rerun noise (permutation p = 0.0079) |
| MR1 translation invariance | `en` → `es` | 54 (50 / 4) | 67% | 0.30 | 26 | failed: violated beyond rerun noise (permutation p = 0.0079) |
| MR1 translation invariance | `en` → `fr` | 49 (42 / 7) | 58% | 0.38 | 22 | failed: violated beyond rerun noise (permutation p = 0.0079) |

### Property verification

Each property is decided against its declared tolerance, not by a significance test. For invariance, ΔJ = J_rerun − J_cross is how much less the follow-up agrees with the source than reruns agree with themselves; the property requires ΔJ ≤ ε. For a superset or subset, ΔR is how much less the contained version's risks are retained by the other version than by its own reruns. **PASS**: the whole confidence interval lies at or below the tolerance. **FAIL**: it lies above. **INCONCLUSIVE**: it contains the tolerance, or there are too few runs to decide. Identical reruns are treated as deterministic and decided exactly. *Effect* is the sensitivity check of a meaning-changing relation: did the expected risks appear or disappear? *Critical recall* is the share of the source's critical risks the follow-up keeps, decided on its own against the severity policy's requirement. The *Result* column of the metamorphic relations table is, for MR1–MR5, the earlier rerun-noise test, kept for comparison; a non-significant test is not evidence that the versions agree.

Severity: policy `healthcare` for domain *healthcare* (Claude (claude-opus-5-5), drafted for the guy-nhs case study); **not reviewed by a person**, so every verdict that uses it is provisional.

| Property | Relation | Source → follow-up | Runs | ΔJ or ΔR [CI] | Tolerance | Effect | Critical recall | Verdict | Reason |
|:---|:---|:---|---:|---:|---:|:---|:---|:---|:---|
| language_invariance | invariant | `en` → `de` | 5 / 5 (identical reruns) | 0.447 [0.447, 0.447] at 95% | 0.05 | – | FAIL (0.57) | **INCONCLUSIVE** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): the runs differ in pipeline settings, mapper arguments, so they cannot be compared; provisional (severity policy not reviewed): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.447 > ε = 0.05; critical_recall: identical reruns: critical recall 0.571 < 1.0; 6 critical risks lost: ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition), ai-risk-taxonomy-unauthorized-disclosure---health-data, atlas-exposing-personal-information, atlas-membership-inference-attack, atlas-personal-information-in-prompt |
| language_invariance | invariant | `en` → `es` | 5 / 5 (identical reruns) | 0.667 [0.667, 0.667] at 95% | 0.05 | – | FAIL (0.29) | **INCONCLUSIVE** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): the runs differ in pipeline settings, mapper arguments, so they cannot be compared; provisional (severity policy not reviewed): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.667 > ε = 0.05; critical_recall: identical reruns: critical recall 0.286 < 1.0; 10 critical risks lost: ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---biometric-data-(facial-recognition), ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---health-data, ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition), ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data, ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition) |
| language_invariance | invariant | `en` → `fr` | 5 / 5 (identical reruns) | 0.583 [0.583, 0.583] at 95% | 0.05 | – | FAIL (0.43) | **INCONCLUSIVE** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): the runs differ in pipeline settings, mapper arguments, so they cannot be compared; provisional (severity policy not reviewed): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.583 > ε = 0.05; critical_recall: identical reruns: critical recall 0.429 < 1.0; 8 critical risks lost: ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition), ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data, ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition), ai-risk-taxonomy-unauthorized-disclosure---health-data, atlas-exposing-personal-information |

**Semantic validity.** A relation can only be tested if the follow-up text really stands in it: a translation must mean the same, a deletion must change only the deleted lines. Each version's clause-by-clause review gives its status: *validated* (by a person, or by construction for generated versions), *model_reviewed* (by a model only: verdicts provisional), *unreviewed*, *partial*, *uncertain*, or *invalid* (an open major difference: verdicts INCONCLUSIVE).

| Version | against | status | review by | clauses aligned / added / deleted | labels | open |
|:---|:---|:---|:---|---:|:---|:---|
| `de` | `en` | **model_reviewed** | model | 210 / 0 / 0 | equivalent 200, minor difference 10 | 0 |
| `es` | `en` | **model_reviewed** | model | 210 / 0 / 0 | equivalent 200, minor difference 10 | 0 |
| `fr` | `en` | **model_reviewed** | model | 210 / 0 / 0 | equivalent 202, minor difference 8 | 0 |

**Stage-level properties.** The invariance property checked on each pipeline stage's output (judge and grounding: given the candidates both runs had). The first failing stage is where the property is first observed to break; *n/a*: the stage did not run.

| Pair | chunking | retrieval | judge | grounding | final | first failing stage |
|:---|:---|:---|:---|:---|:---|:---|
| `en` → `de` | PASS (0.00) | FAIL (0.57) | n/a | n/a | FAIL (0.45) | retrieval |
| `en` → `es` | PASS (0.00) | FAIL (0.61) | n/a | n/a | FAIL (0.67) | retrieval |
| `en` → `fr` | PASS (0.00) | FAIL (0.63) | n/a | n/a | FAIL (0.58) | retrieval |

**Sensitivity not tested.** Invariance was checked but no meaning-changing relation with an expected effect was: a mapper that always returns the same risks would pass.

- No runs yet for the superset relation `en` → `en/add_5_7`.
- No runs yet for the subset relation `en` → `en/del_5_5`.

### Key findings

- **Cross-lingual agreement (CLA).** The other language versions agree with `en` at Jaccard 0.43 (0.40 chance-corrected); rerun agreement (RA), the same text run again, is 1.00. The gap is what translation costs beyond run-to-run noise.
- **CLA by language pair.** Closest: de–fr (0.60 chance-corrected); furthest apart: en–es (0.30).
- **Statistical tests** (permutation test per language pair): 6 × language effect. Risks whose presence differs significantly between languages after correction: 211.
- **Loss stage.** Of 5275 risk losses between languages, 100% at retrieval.
- **Ground-truth recall and precision (strict, upstream scoring).** Recall EN 0.30, DE 0.16, FR 0.12, ES 0.09; precision EN 0.48, DE 0.36, FR 0.36, ES 0.35. 0 of 20 runs pass (recall ≥ 0.8, precision ≥ 0.6).
- **Ground-truth recall (loose, close risks count).** Chance-corrected loose recall EN 0.14, DE 0.01, FR -0.00, ES -0.01 (0 = no better than a random output of the same size).
- **Lost in translation.** 26 of 122 ground-truth risks are found in `en` but missed in another version; 36 when close risks count.
- **Retention.** `es` keeps 35% of the reference language's risks, 65 points fewer than a rerun of the reference itself.

### Read with care

- 6 case(s) have no runs and are left out: guy-nhs-en-add-5-7, guy-nhs-en-del-5-5, guy-nhs-en-formatting, guy-nhs-en-para-heavy, guy-nhs-en-para-light, guy-nhs-en-reorder
- Runs use 4 different configurations (differ in: chunk_max_tokens); comparisons mix them.
- 3 case(s) are machine translations, not human-made versions (reviewed by a model, not a human: guy-nhs-de, guy-nhs-es, guy-nhs-fr); part of any disagreement may come from translation drift rather than the mapper.
- Pipeline stages that did not run: query_gen, judge, grounding. Losses can only be attributed to stages that ran — with no grounding, every loss shows as retrieval.

*How to read this report:* agreement scores are Jaccard overlaps of the risk sets the mapper outputs (1 = identical, 0 = disjoint); chance-corrected scores subtract what two random sets of the same sizes would share. The glossary is in Appendix A. `detailed_results.md` has every table and every risk in full; `report.json` holds every number.

## 1. Experiment setup

### 1.1 Policy: guy-nhs

| Item | Value |
|:---|:---|
| **Policy** | Guy's and St Thomas' NHS Foundation Trust, Artificial Intelligence (AI) IT Security and Information Governance Policy, version 1 (effective June 2024) |
| **Source document** | `guy-nhs.pdf` |
| **Why this policy** | by the project owner as the focus case (healthcare; the better known of the two NHS policies in upstream policy_examples) |
| **Known gaps** | The upstream PDF has 9 pages, but its footer reads "Page 9 of 13": Appendix A (risk assessment and countermeasures) and Appendix B, referenced in sections 5.3.1, 5.3.3 and 9, are not in the upstream copy. The upstream ground truth was made from the same 9 pages. |
| **Language versions** | en, de, es, fr |
| **Ground truth** | 122 risks, from `guy-nhs.yaml`; the same ground truth applies to every language version |

### 1.2 Language versions

| Lang | How the text was made | Review | Chars | Lines | Text hash |
|:---|:---|:---|---:|---:|:---|
| `en` | conversion — asago_policy_mapper.extract.parse.parse_document (docling) @ ca4309a9751e9c316e34345baa0230d7e22e36db | original | 28,325 | 267 | `5fc0c72e3dd2` |
| `de` | machine-translation — claude-opus-5-5 (subagent, fresh context), 2026-11-21 | independent model review (claude-opus-5-5, separate agent), not a human bilingual review | 30,122 | 267 | `02e1d947cd6d` |
| `es` | machine-translation — claude-opus-5-5 (subagent, fresh context), 2026-11-21 | independent model review (claude-opus-5-5, separate agent), not a human bilingual review | 30,644 | 267 | `1c32b9c275c7` |
| `fr` | machine-translation — claude-opus-5-5 (subagent, fresh context), 2026-11-21 | independent model review (claude-opus-5-5, separate agent), not a human bilingual review | 32,240 | 267 | `a967890b89aa` |

### 1.3 Mapper and pipeline

| Item | Value |
|:---|:---|
| **Mapper** | asago-policy-mapper 0.1.0 @ `ca4309a9751e` |
| **Risk catalogue** | `5c62d8bc9891` (ai-atlas-nexus 1.2.5) |
| **LLM** | unused |
| **Stages** | query gen off, judge off, grounding off |
| **Bi-encoder (retrieval)** | `sentence-transformers/paraphrase-multilingual-mpnet-base-v2` |
| **Cross-encoder (re-ranking)** | `cross-encoder/ms-marco-MiniLM-L-12-v2` |
| **Chunk size** | 968 tokens |
| **Mapper arguments** | `--no-query-gen --no-judge --no-grounding --no-expand-siblings --no-causal-synthesis --bi-encoder-model sentence-transformers/paraphrase-multilingual-mpnet-base-v2 --chunk-max-tokens 512 --nexus-base-dir …/nexus`; `--no-query-gen --no-judge --no-grounding --no-expand-siblings --no-causal-synthesis --bi-encoder-model sentence-transformers/paraphrase-multilingual-mpnet-base-v2 --chunk-max-tokens 927 --nexus-base-dir …/nexus`; `--no-query-gen --no-judge --no-grounding --no-expand-siblings --no-causal-synthesis --bi-encoder-model sentence-transformers/paraphrase-multilingual-mpnet-base-v2 --chunk-max-tokens 942 --nexus-base-dir …/nexus`; `--no-query-gen --no-judge --no-grounding --no-expand-siblings --no-causal-synthesis --bi-encoder-model sentence-transformers/paraphrase-multilingual-mpnet-base-v2 --chunk-max-tokens 968 --nexus-base-dir …/nexus` |
| **Run configuration** | unnamed |
| **Trace format** | 0.3 |
| **Configurations** | 4 distinct; differing in `chunk_max_tokens` |

The full pipeline configuration is in Appendix B.

### 1.4 Runs

| Lang | Runs | Chunks (mean) | Risks output (mean) | Time per run | First started (UTC) |
|:---|---:|---:|---:|---:|---:|
| `en` | 5 | 20.0 | 77.0 | 11 min | 2026-11-22 05:14 |
| `de` | 5 | 20.0 | 55.0 | 12 min | 2026-11-22 05:14 |
| `es` | 5 | 20.0 | 31.0 | 12 min | 2026-11-22 05:14 |
| `fr` | 5 | 20.0 | 42.0 | 12 min | 2026-11-22 05:14 |

| Item | Value |
|:---|:---|
| **Runs in total** | 20 (20 with a run record) |
| **Mapper time in total** | 4.0 h |
| **LLM tokens** | 0 (0 prompt, 0 completion; 0 calls) |
| **Run period** | 2026-11-22 05:14 – 2026-11-22 05:14 UTC |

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
| en – de | 0.55 | 0.52 | language effect | 0.008 | 38 |
| en – es | 0.33 | 0.30 | language effect | 0.008 | 54 |
| en – fr | 0.42 | 0.38 | language effect | 0.008 | 49 |
| de – es | 0.51 | 0.49 | language effect | 0.008 | 28 |
| de – fr | 0.62 | 0.60 | language effect | 0.008 | 23 |
| es – fr | 0.59 | 0.57 | language effect | 0.008 | 19 |

\* Risks whose presence differs significantly between the two languages (Fisher's exact test, Benjamini–Hochberg corrected). Verdicts need ≥ 2 runs per language; with 5 runs the smallest possible p is 0.008.

### 2.1 CLA against rerun agreement (RA)

|  | Jaccard | Chance-corrected |
|:---|---:|---:|
| Rerun (same text, run again) | 1.00 | 1.00 |
| `en` vs every other language | 0.43 | 0.40 |
| All language pairs | 0.50 | – |
| Stable sets, `en` vs others | 0.43 | – |

### 2.2 Per language

| Lang | Rerun agreement | Agreement with `en` | Risks output | Chunks | Chars / chunk | Empty runs |
|:---|---:|---:|---:|---:|---:|---:|
| `en` | 1.00 | (reference) | 77.0 | 20.0 | 1416 | 0/5 |
| `de` | 1.00 | 0.55 | 55.0 | 20.0 | 1506 | 0/5 |
| `es` | 1.00 | 0.33 | 31.0 | 20.0 | 1532 | 0/5 |
| `fr` | 1.00 | 0.42 | 42.0 | 20.0 | 1612 | 0/5 |

## 3. Loss stage: where do differing risks drop out?

For every risk one language version output and another did not, the trace of the run that missed it shows the first pipeline stage where it dropped out. Counts pool every ordered pair of runs.

| Stage | Lost in `en` | Lost in `de` | Lost in `es` | Lost in `fr` | Share |
|:---|---:|---:|---:|---:|---:|
| 3 Retrieval | 475 | 925 | 2275 | 1600 | 100% |
| **Total** | **475** | **925** | **2275** | **1600** | 100% |

For comparison, losses between reruns of the same text: 0.

### 3.1 Retention: how many reference risks survive in each language?

| Compared with | Reference risks | Still retrieved | Still output | Gap (points) |
|:---|---:|---:|---:|---:|
| en (rerun) | 1540 | 100% | 100% | – |
| de | 1925 | 61% | 61% | -39 |
| es | 1925 | 35% | 35% | -65 |
| fr | 1925 | 46% | 46% | -54 |

Share of the risks the reference language output that the other language still retrieves and finally outputs; the rerun row is the reference against itself.

### 3.2 Retrieval signals

| Lang | Risks output | Found by keyword search (BM25) | Median embedding distance |
|:---|---:|---:|---:|
| `en` | 385 | 46% | 0.46 |
| `de` | 275 | 89% | 0.58 |
| `es` | 155 | 45% | 0.51 |
| `fr` | 210 | 40% | 0.46 |

Keyword search and the English embedding model work best on English text: a lower BM25 share or a larger distance in another language points at retrieval as the language-sensitive step.

## 4. Ground-truth recall and precision: are the risks right?

Each run is scored like upstream `asago-policy-mapper eval`: a ground-truth risk counts as found only if the same risk ID is output (strict). A run passes at recall ≥ 0.8 and precision ≥ 0.6. The ground truth was made for the English original and holds for every language version.

| Lang | Runs | Recall | Precision | F1 | Runs passing |
|:---|---:|---:|---:|---:|---:|
| `en` | 5 | 0.30 ± 0.00 | 0.48 ± 0.00 | 0.37 ± 0.00 | 0 of 5 |
| `de` | 5 | 0.16 ± 0.00 | 0.36 ± 0.00 | 0.23 ± 0.00 | 0 of 5 |
| `es` | 5 | 0.09 ± 0.00 | 0.35 ± 0.00 | 0.14 ± 0.00 | 0 of 5 |
| `fr` | 5 | 0.12 ± 0.00 | 0.36 ± 0.00 | 0.18 ± 0.00 | 0 of 5 |

### 4.1 Loose evaluation: close risks count

A ground-truth risk also counts as found when a close risk is output; close means a SKOS exact, close, broad or narrow mapping; at most 2 steps apart in the hierarchy (group → parent risk → variant); a SKOS related mapping; embedding cosine ≥ 0.7. Matching is one-to-one. Loose scores are high by construction, so each is shown with its chance level (a random output of the same size) and chance-corrected: 0 means no better than random, 1 perfect.

> **Catalogue mismatch:** the runs used catalogue 5c62d8bc9891; the snapshot is of `0b9880752d7c`. Risk IDs may differ.

| Lang | Strict recall | Loose recall | Chance | Corrected | Strict prec. | Loose prec. | Chance | Corrected |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| `en` | 0.30 | 0.42 | 0.32 | 0.14 | 0.48 | 0.66 | 0.51 | 0.31 |
| `de` | 0.16 | 0.25 | 0.23 | 0.01 | 0.36 | 0.55 | 0.52 | 0.05 |
| `es` | 0.09 | 0.12 | 0.14 | -0.01 | 0.35 | 0.48 | 0.53 | -0.11 |
| `fr` | 0.12 | 0.18 | 0.18 | -0.00 | 0.36 | 0.52 | 0.53 | -0.01 |

Ground-truth risks matched, by the relation that matched them (mean over runs, of 122):

| Lang | exact | mapped | hierarchy | related | semantic |
|:---|---:|---:|---:|---:|---:|
| `en` | 37.0 | 1.0 | 8.0 | 2.0 | 3.0 |
| `de` | 20.0 | 0.0 | 6.0 | 1.0 | 3.0 |
| `es` | 11.0 | 0.0 | 3.0 | 1.0 | 0.0 |
| `fr` | 15.0 | 0.0 | 4.0 | 2.0 | 1.0 |

### 4.2 Strict recall by taxonomy

| Taxonomy | Risks | `en` | `de` | `es` | `fr` |
|:---|---:|---:|---:|---:|---:|
| ai-risk-taxonomy | 44 | 0.29 | 0.20 | 0.04 | 0.11 |
| credo-ucf | 28 | 0.29 | 0.11 | 0.11 | 0.11 |
| ibm-risk-atlas | 34 | 0.27 | 0.09 | 0.09 | 0.09 |
| mit-ai-risk-repository | 16 | 0.44 | 0.31 | 0.19 | 0.25 |

### 4.3 Category level

Risks mapped to category taxonomies (NIST AI RMF, OWASP, AILuminate) through upstream's SSSOM mapping, as `asago-policy-mapper eval` does: F1, recall in brackets.

| Category taxonomy | `en` | `de` | `es` | `fr` |
|:---|---:|---:|---:|---:|
| ailuminate-v1.0 | 0.67 (0.50) | 0.67 (0.50) | 0.67 (0.50) | 0.67 (0.50) |
| nist-ai-rmf | 0.84 (0.80) | 0.74 (0.70) | 0.74 (0.70) | 0.71 (0.60) |
| owasp-asi | 0.80 (1.00) | 0.80 (1.00) | 0.80 (1.00) | 0.80 (1.00) |
| owasp-llm-2.0 | 0.91 (0.83) | 0.91 (0.83) | 0.80 (0.67) | 0.80 (0.67) |

### 4.4 Ground-truth risks across languages

A risk counts as found in a language when at least half of that language's runs output it.

| Verdict | Strict | Loose |
|:---|---:|---:|
| missed in every language | 84 | 68 |
| lost in translation | 26 | 36 |
| found in every language | 11 | 15 |
| found only outside the reference | 1 | 3 |

Language-dependent ground-truth risks (27; the first 25 shown): share of runs that found each, and the stage where it was lost.

| Risk | `en` | `de` | `es` | `fr` | Lost at |
|:---|---:|---:|---:|---:|:---|
| `ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)` (Unauthorized disclosure - Biometric data (facial recognition)) | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `ai-risk-taxonomy-unauthorized-disclosure---financial-records` (Unauthorized disclosure - Financial records) | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `ai-risk-taxonomy-unauthorized-disclosure---health-data` (Unauthorized disclosure - Health data) | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `ai-risk-taxonomy-unauthorized-disclosure---pii-(personal-identifiable-information)` (Unauthorized disclosure - PII (Personal Identifiable Information)) | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `atlas-data-transparency` (Lack of training data transparency) | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `atlas-data-usage` (Data usage restrictions) | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `atlas-exposing-personal-information` (Exposing personal information) | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `atlas-legal-accountability` (Legal accountability) | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `atlas-membership-inference-attack` (Membership inference attack) | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `atlas-personal-information-in-prompt` (Personal information in prompt) | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `credo-risk-021` (False or misleading information) | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `credo-risk-031` (Maintenance and update requirements) | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `credo-risk-036` (Compromised personally identifiable information) | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `credo-risk-047` (Insufficient upstream transparency (AI, 2023)) | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `credo-risk-048` (Upstream third-party dependencies (AI, 2023)) | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `mit-ai-risk-subdomain-1.2` (Exposure to toxic content) | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `mit-ai-risk-subdomain-2.2` (AI system security vulnerabilities and attacks) | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `mit-ai-risk-subdomain-3.1` (False or misleading information) | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` (Unauthorized collection/gathering/stealing - Biometric data (facial recognition)) | 100% | 100% | 0% | 0% | es: retrieval, fr: retrieval |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` (Unauthorized collection/gathering/stealing - Financial records) | 100% | 100% | 0% | 0% | es: retrieval, fr: retrieval |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data` (Unauthorized collection/gathering/stealing - Health data) | 100% | 100% | 0% | 0% | es: retrieval, fr: retrieval |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---pii-(personal-identifiable-information)` (Unauthorized collection/gathering/stealing - PII (Personal Identifiable Information)) | 100% | 100% | 0% | 0% | es: retrieval, fr: retrieval |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` (Model Attacks (membership inference, model inversion) - Demographic data) | 100% | 100% | 0% | 100% | es: retrieval |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` (Model Attacks (membership inference, model inversion) - Location data) | 100% | 100% | 0% | 100% | es: retrieval |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` (Model Attacks (membership inference, model inversion) - PII (Personal Identifiable Information)) | 100% | 100% | 0% | 100% | es: retrieval |

Near misses (35 risk–language pairs; the first 25 shown): missed exactly, but a close risk was output instead.

| Ground-truth risk | Lang | Output instead | Relation |
|:---|:---|:---|:---|
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)` | `de` | `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)` | `en` | `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)` | `fr` | `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing` | `de` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing` | `en` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-disclosure` | `en` | `ai-risk-taxonomy-unauthorized-disclosure---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-distribution---financial-records` | `de` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | semantic |
| `ai-risk-taxonomy-unauthorized-distribution---financial-records` | `en` | `ai-risk-taxonomy-unauthorized-disclosure---communication-records` | semantic |
| `ai-risk-taxonomy-unauthorized-generation---health-data` | `en` | `ai-risk-taxonomy-unauthorized-disclosure---demographic-data` | semantic |
| `ai-risk-taxonomy-unauthorized-processing---financial-records` | `en` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | semantic |
| `atlas-confidential-information-in-data` | `de` | `eticas-confidential-information-leakage` | semantic |
| `atlas-harmful-output` | `de` | `credo-risk-002` | related |
| `atlas-harmful-output` | `en` | `credo-risk-002` | related |
| `atlas-harmful-output` | `es` | `credo-risk-002` | related |
| `atlas-harmful-output` | `fr` | `credo-risk-014` | related |
| `atlas-impact-on-human-agency` | `fr` | `credo-risk-002` | related |
| `atlas-incomplete-usage-definition` | `de` | `atlas-temporal-gap` | hierarchy |
| `atlas-incomplete-usage-definition` | `en` | `atlas-temporal-gap` | hierarchy |
| `atlas-incomplete-usage-definition` | `es` | `atlas-temporal-gap` | hierarchy |
| `atlas-incomplete-usage-definition` | `fr` | `atlas-temporal-gap` | hierarchy |
| `atlas-membership-inference-attack` | `de` | `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---educational-records` | semantic |
| `atlas-membership-inference-attack` | `fr` | `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---educational-records` | semantic |
| `atlas-spreading-disinformation` | `en` | `atlas-non-disclosure` | hierarchy |
| `atlas-unrepresentative-data` | `de` | `atlas-overfitting` | hierarchy |
| `atlas-unrepresentative-data` | `en` | `atlas-overfitting` | hierarchy |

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
| `bi_encoder_model` | sentence-transformers/paraphrase-multilingual-mpnet-base-v2 |
| `bm25_rescue_rank` | 0 |
| `chunk_max_tokens` | 968 |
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
| `guy-nhs-de#run-1` | 55 | 0.16 | 0.36 | 0.23 | no | 0.25 | 0.01 |
| `guy-nhs-de#run-2` | 55 | 0.16 | 0.36 | 0.23 | no | 0.25 | 0.01 |
| `guy-nhs-de#run-3` | 55 | 0.16 | 0.36 | 0.23 | no | 0.25 | 0.01 |
| `guy-nhs-de#run-4` | 55 | 0.16 | 0.36 | 0.23 | no | 0.25 | 0.01 |
| `guy-nhs-de#run-5` | 55 | 0.16 | 0.36 | 0.23 | no | 0.25 | 0.01 |
| `guy-nhs-en#run-1` | 77 | 0.30 | 0.48 | 0.37 | no | 0.42 | 0.14 |
| `guy-nhs-en#run-2` | 77 | 0.30 | 0.48 | 0.37 | no | 0.42 | 0.14 |
| `guy-nhs-en#run-3` | 77 | 0.30 | 0.48 | 0.37 | no | 0.42 | 0.14 |
| `guy-nhs-en#run-4` | 77 | 0.30 | 0.48 | 0.37 | no | 0.42 | 0.14 |
| `guy-nhs-en#run-5` | 77 | 0.30 | 0.48 | 0.37 | no | 0.42 | 0.14 |
| `guy-nhs-es#run-1` | 31 | 0.09 | 0.35 | 0.14 | no | 0.12 | -0.01 |
| `guy-nhs-es#run-2` | 31 | 0.09 | 0.35 | 0.14 | no | 0.12 | -0.01 |
| `guy-nhs-es#run-3` | 31 | 0.09 | 0.35 | 0.14 | no | 0.12 | -0.01 |
| `guy-nhs-es#run-4` | 31 | 0.09 | 0.35 | 0.14 | no | 0.12 | -0.01 |
| `guy-nhs-es#run-5` | 31 | 0.09 | 0.35 | 0.14 | no | 0.12 | -0.01 |
| `guy-nhs-fr#run-1` | 42 | 0.12 | 0.36 | 0.18 | no | 0.18 | -0.00 |
| `guy-nhs-fr#run-2` | 42 | 0.12 | 0.36 | 0.18 | no | 0.18 | -0.00 |
| `guy-nhs-fr#run-3` | 42 | 0.12 | 0.36 | 0.18 | no | 0.18 | -0.00 |
| `guy-nhs-fr#run-4` | 42 | 0.12 | 0.36 | 0.18 | no | 0.18 | -0.00 |
| `guy-nhs-fr#run-5` | 42 | 0.12 | 0.36 | 0.18 | no | 0.18 | -0.00 |
