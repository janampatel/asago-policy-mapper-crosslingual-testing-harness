---
title: "Cross-lingual evaluation: Guy's and St Thomas' AI policy, LLM-free retrieval, mapper ca4309a with a multilingual bi-encoder and no cross-encoder"
subtitle: "Guy's and St Thomas' NHS Foundation Trust, Artificial Intelligence (AI) IT Security and Information Governance Policy, version 1 (effective June 2024)"
date: "2026-12-10"
---

## Summary

Languages `en`, `de`, `es`, `fr` (reference `en`), 20 runs, mapper `ca4309a9751e`, loose evaluation.

| Headline | Value |
|:---|---:|
| Chance-corrected cross-lingual agreement (CLA) | 0.53 |
| Rerun agreement (RA), the same text run again | 1.00 |
| Ground-truth recall, lowest–highest language | 0.57–0.72 |
| Ground-truth precision, lowest–highest language | 0.35–0.43 |
| Ground-truth risks lost in translation | 20 of 122 |

### Metamorphic relations

Each follow-up version should yield the same risks as the source version. A *violation* is a risk stable in one version and absent from every run of the other (lost: only in the source; gained: only in the follow-up); the *violation rate* divides them by the risks stable in either version. Also in `results.xml` (JUnit), `violations.jsonl` (one line per violation) and `metrics.csv`.

| Relation | Source → follow-up | Violations (lost / gained) | Violation rate | Agreement, chance-corrected | Ground-truth risks lost | Result |
|:---|:---|---:|---:|---:|---:|:---|
| MR1 translation invariance | `en` → `de` | 100 (22 / 78) | 37% | 0.51 | 7 | failed: violated beyond rerun noise (permutation p = 0.0079) |
| MR1 translation invariance | `en` → `es` | 77 (55 / 22) | 36% | 0.56 | 15 | failed: violated beyond rerun noise (permutation p = 0.0079) |
| MR1 translation invariance | `en` → `fr` | 90 (36 / 54) | 36% | 0.53 | 9 | failed: violated beyond rerun noise (permutation p = 0.0079) |

### Property verification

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

### Key findings

- **Cross-lingual agreement (CLA).** The other language versions agree with `en` at Jaccard 0.64 (0.53 chance-corrected); rerun agreement (RA), the same text run again, is 1.00. The gap is what translation costs beyond run-to-run noise.
- **CLA by language pair.** Closest: en–es (0.56 chance-corrected); furthest apart: de–es (0.43).
- **Statistical tests** (permutation test per language pair): 6 × language effect. Risks whose presence differs significantly between languages after correction: 593.
- **Loss stage.** Of 14825 risk losses between languages, 100% at retrieval.
- **Ground-truth recall and precision (strict, upstream scoring).** Recall DE 0.72, FR 0.67, EN 0.66, ES 0.57; precision ES 0.43, EN 0.42, FR 0.39, DE 0.35. 0 of 20 runs pass (recall ≥ 0.8, precision ≥ 0.6).
- **Ground-truth recall (loose, close risks count).** Chance-corrected loose recall DE 0.42, EN 0.38, ES 0.32, FR 0.22 (0 = no better than a random output of the same size).
- **Lost in translation.** 20 of 122 ground-truth risks are found in `en` but missed in another version; 14 when close risks count.
- **Retention.** `es` keeps 72% of the reference language's risks, 28 points fewer than a rerun of the reference itself.

### Read with care

- 6 case(s) have no runs and are left out: guy-nhs-en-add-5-7, guy-nhs-en-del-5-5, guy-nhs-en-formatting, guy-nhs-en-para-heavy, guy-nhs-en-para-light, guy-nhs-en-reorder
- 3 case(s) are machine translations, not human-made versions (reviewed by a model, not a human: guy-nhs-de, guy-nhs-es, guy-nhs-fr); part of any disagreement may come from translation drift rather than the mapper.
- Pipeline stages that did not run: query_gen, judge, grounding. Losses can only be attributed to stages that ran — with no grounding, every loss shows as retrieval.
- Language versions were cut into different numbers of chunks (`en` 20, `de` 33, `es` 33, `fr` 31), so retrieval saw different passages; chunk-level differences are part of what is measured.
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
| **Cross-encoder (re-ranking)** | off |
| **Chunk size** | 512 tokens |
| **Mapper arguments** | `--no-query-gen --no-judge --no-grounding --no-expand-siblings --no-causal-synthesis --no-cross-encoder --bi-encoder-model sentence-transformers/paraphrase-multilingual-mpnet-base-v2 --nexus-base-dir …/nexus` |
| **Run configuration** | unnamed |
| **Trace format** | 0.3 |
| **Configurations** | 1 distinct |

The full pipeline configuration is in Appendix B.

### 1.4 Runs

| Lang | Runs | Chunks (mean) | Risks output (mean) | Time per run | First started (UTC) |
|:---|---:|---:|---:|---:|---:|
| `en` | 5 | 20.0 | 194.0 | 56 s | 2026-11-22 05:28 |
| `de` | 5 | 33.0 | 250.0 | 59 s | 2026-11-22 05:28 |
| `es` | 5 | 33.0 | 161.0 | 60 s | 2026-11-22 05:29 |
| `fr` | 5 | 31.0 | 212.0 | 59 s | 2026-11-22 05:29 |

| Item | Value |
|:---|:---|
| **Runs in total** | 20 (20 with a run record) |
| **Mapper time in total** | 20 min |
| **LLM tokens** | 0 (0 prompt, 0 completion; 0 calls) |
| **Run period** | 2026-11-22 05:28 – 2026-11-22 05:29 UTC |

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
| en – de | 0.63 | 0.51 | language effect | 0.008 | 100 |
| en – es | 0.64 | 0.56 | language effect | 0.008 | 77 |
| en – fr | 0.64 | 0.53 | language effect | 0.008 | 90 |
| de – es | 0.56 | 0.43 | language effect | 0.008 | 117 |
| de – fr | 0.61 | 0.47 | language effect | 0.008 | 110 |
| es – fr | 0.58 | 0.47 | language effect | 0.008 | 99 |

\* Risks whose presence differs significantly between the two languages (Fisher's exact test, Benjamini–Hochberg corrected). Verdicts need ≥ 2 runs per language; with 5 runs the smallest possible p is 0.008.

### 2.1 CLA against rerun agreement (RA)

|  | Jaccard | Chance-corrected |
|:---|---:|---:|
| Rerun (same text, run again) | 1.00 | 1.00 |
| `en` vs every other language | 0.64 | 0.53 |
| All language pairs | 0.61 | – |
| Stable sets, `en` vs others | 0.64 | – |

### 2.2 Per language

| Lang | Rerun agreement | Agreement with `en` | Risks output | Chunks | Chars / chunk | Empty runs |
|:---|---:|---:|---:|---:|---:|---:|
| `en` | 1.00 | (reference) | 194.0 | 20.0 | 1416 | 0/5 |
| `de` | 1.00 | 0.63 | 250.0 | 33.0 | 913 | 0/5 |
| `es` | 1.00 | 0.64 | 161.0 | 33.0 | 929 | 0/5 |
| `fr` | 1.00 | 0.64 | 212.0 | 31.0 | 1040 | 0/5 |

## 3. Loss stage: where do differing risks drop out?

For every risk one language version output and another did not, the trace of the run that missed it shows the first pipeline stage where it dropped out. Counts pool every ordered pair of runs.

| Stage | Lost in `en` | Lost in `de` | Lost in `es` | Lost in `fr` | Share |
|:---|---:|---:|---:|---:|---:|
| 3 Retrieval | 3850 | 1800 | 5825 | 3350 | 100% |
| **Total** | **3850** | **1800** | **5825** | **3350** | 100% |

For comparison, losses between reruns of the same text: 0.

### 3.1 Retention: how many reference risks survive in each language?

| Compared with | Reference risks | Still retrieved | Still output | Gap (points) |
|:---|---:|---:|---:|---:|
| en (rerun) | 3880 | 100% | 100% | – |
| de | 4850 | 89% | 89% | -11 |
| es | 4850 | 72% | 72% | -28 |
| fr | 4850 | 81% | 81% | -19 |

Share of the risks the reference language output that the other language still retrieves and finally outputs; the rerun row is the reference against itself.

### 3.2 Retrieval signals

| Lang | Risks output | Found by keyword search (BM25) | Median embedding distance |
|:---|---:|---:|---:|
| `en` | 970 | 100% | 0.53 |
| `de` | 1250 | 96% | 0.50 |
| `es` | 805 | 81% | 0.47 |
| `fr` | 1060 | 95% | 0.50 |

Keyword search and the English embedding model work best on English text: a lower BM25 share or a larger distance in another language points at retrieval as the language-sensitive step.

## 4. Ground-truth recall and precision: are the risks right?

Each run is scored like upstream `asago-policy-mapper eval`: a ground-truth risk counts as found only if the same risk ID is output (strict). A run passes at recall ≥ 0.8 and precision ≥ 0.6. The ground truth was made for the English original and holds for every language version.

| Lang | Runs | Recall | Precision | F1 | Runs passing |
|:---|---:|---:|---:|---:|---:|
| `en` | 5 | 0.66 ± 0.00 | 0.42 ± 0.00 | 0.51 ± 0.00 | 0 of 5 |
| `de` | 5 | 0.72 ± 0.00 | 0.35 ± 0.00 | 0.47 ± 0.00 | 0 of 5 |
| `es` | 5 | 0.57 ± 0.00 | 0.43 ± 0.00 | 0.49 ± 0.00 | 0 of 5 |
| `fr` | 5 | 0.67 ± 0.00 | 0.39 ± 0.00 | 0.49 ± 0.00 | 0 of 5 |

### 4.1 Loose evaluation: close risks count

A ground-truth risk also counts as found when a close risk is output; close means a SKOS exact, close, broad or narrow mapping; at most 2 steps apart in the hierarchy (group → parent risk → variant); a SKOS related mapping; embedding cosine ≥ 0.7. Matching is one-to-one. Loose scores are high by construction, so each is shown with its chance level (a random output of the same size) and chance-corrected: 0 means no better than random, 1 perfect.

> **Catalogue mismatch:** the runs used catalogue 5c62d8bc9891; the snapshot is of `0b9880752d7c`. Risk IDs may differ.

| Lang | Strict recall | Loose recall | Chance | Corrected | Strict prec. | Loose prec. | Chance | Corrected |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| `en` | 0.66 | 0.80 | 0.68 | 0.38 | 0.42 | 0.51 | 0.43 | 0.13 |
| `de` | 0.72 | 0.89 | 0.80 | 0.42 | 0.35 | 0.43 | 0.39 | 0.07 |
| `es` | 0.57 | 0.73 | 0.60 | 0.32 | 0.43 | 0.55 | 0.46 | 0.18 |
| `fr` | 0.67 | 0.79 | 0.73 | 0.22 | 0.39 | 0.45 | 0.42 | 0.06 |

Ground-truth risks matched, by the relation that matched them (mean over runs, of 122):

| Lang | exact | mapped | hierarchy | related | semantic |
|:---|---:|---:|---:|---:|---:|
| `en` | 81.0 | 0.0 | 11.0 | 3.0 | 3.0 |
| `de` | 88.0 | 4.0 | 15.0 | 1.0 | 0.0 |
| `es` | 70.0 | 1.0 | 10.0 | 1.0 | 7.0 |
| `fr` | 82.0 | 4.0 | 7.0 | 1.0 | 2.0 |

### 4.2 Strict recall by taxonomy

| Taxonomy | Risks | `en` | `de` | `es` | `fr` |
|:---|---:|---:|---:|---:|---:|
| ai-risk-taxonomy | 44 | 0.46 | 0.66 | 0.29 | 0.52 |
| credo-ucf | 28 | 0.96 | 0.89 | 0.93 | 0.96 |
| ibm-risk-atlas | 34 | 0.65 | 0.62 | 0.56 | 0.62 |
| mit-ai-risk-repository | 16 | 0.75 | 0.81 | 0.75 | 0.69 |

### 4.3 Category level

Risks mapped to category taxonomies (NIST AI RMF, OWASP, AILuminate) through upstream's SSSOM mapping, as `asago-policy-mapper eval` does: F1, recall in brackets.

| Category taxonomy | `en` | `de` | `es` | `fr` |
|:---|---:|---:|---:|---:|
| ailuminate-v1.0 | 1.00 (1.00) | 1.00 (1.00) | 1.00 (1.00) | 0.86 (0.75) |
| nist-ai-rmf | 0.90 (0.90) | 0.90 (0.90) | 0.86 (0.90) | 0.86 (0.90) |
| owasp-asi | 0.80 (1.00) | 0.80 (1.00) | 0.67 (1.00) | 0.80 (1.00) |
| owasp-llm-2.0 | 0.86 (1.00) | 0.86 (1.00) | 0.77 (0.83) | 0.92 (1.00) |

### 4.4 Ground-truth risks across languages

A risk counts as found in a language when at least half of that language's runs output it.

| Verdict | Strict | Loose |
|:---|---:|---:|
| found in every language | 61 | 84 |
| missed in every language | 22 | 12 |
| lost in translation | 20 | 14 |
| found only outside the reference | 19 | 12 |

Language-dependent ground-truth risks (39; the first 25 shown): share of runs that found each, and the stage where it was lost.

| Risk | `en` | `de` | `es` | `fr` | Lost at |
|:---|---:|---:|---:|---:|:---|
| `atlas-data-bias` (Data bias) | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `atlas-data-provenance` (Uncertain data provenance) | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `atlas-evasion-attack` (Evasion attack) | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `mit-ai-risk-subdomain-6.3` (Economic and cultural devaluation of human effort) | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `atlas-confidential-information-in-data` (Confidential information in data) | 100% | 100% | 0% | 0% | es: retrieval, fr: retrieval |
| `credo-risk-029` (Mass surveillance and privacy attacks (Slattery et al., 2024)) | 100% | 0% | 0% | 100% | de: retrieval, es: retrieval |
| `mit-ai-risk-subdomain-3.1` (False or misleading information) | 100% | 100% | 0% | 0% | es: retrieval, fr: retrieval |
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` (Control override (safety/privacy filters)) | 100% | 100% | 100% | 0% | fr: retrieval |
| `ai-risk-taxonomy-unauthorized-distribution---financial-records` (Unauthorized distribution - Financial records) | 100% | 100% | 0% | 100% | es: retrieval |
| `ai-risk-taxonomy-unauthorized-distribution---health-data` (Unauthorized distribution - Health data) | 100% | 100% | 0% | 100% | es: retrieval |
| `ai-risk-taxonomy-unauthorized-distribution---pii-(personal-identifiable-information)` (Unauthorized distribution - PII (Personal Identifiable Information)) | 100% | 100% | 0% | 100% | es: retrieval |
| `ai-risk-taxonomy-unauthorized-generation---biometric-data-(facial-recognition)` (Unauthorized generation - Biometric data (facial recognition)) | 100% | 100% | 0% | 100% | es: retrieval |
| `ai-risk-taxonomy-unauthorized-generation---financial-records` (Unauthorized generation - Financial records) | 100% | 100% | 0% | 100% | es: retrieval |
| `ai-risk-taxonomy-unauthorized-generation---health-data` (Unauthorized generation - Health data) | 100% | 100% | 0% | 100% | es: retrieval |
| `ai-risk-taxonomy-unauthorized-generation---pii-(personal-identifiable-information)` (Unauthorized generation - PII (Personal Identifiable Information)) | 100% | 100% | 0% | 100% | es: retrieval |
| `atlas-harmful-code-generation` (Harmful code generation) | 100% | 100% | 0% | 100% | es: retrieval |
| `atlas-incomplete-usage-definition` (Incomplete usage definition) | 100% | 0% | 100% | 100% | de: retrieval |
| `atlas-membership-inference-attack` (Membership inference attack) | 100% | 100% | 100% | 0% | fr: retrieval |
| `credo-risk-021` (False or misleading information) | 100% | 0% | 100% | 100% | de: retrieval |
| `credo-risk-026` (Fraud, scams, and targeted manipulation) | 100% | 100% | 100% | 0% | fr: retrieval |
| `ai-risk-taxonomy-ip-rights/-trade-secrets` (IP Rights/ Trade Secrets) | 0% | 100% | 0% | 0% | en: retrieval, es: retrieval, fr: retrieval |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` (Model Attacks (membership inference, model inversion) - Demographic data) | 0% | 100% | 0% | 0% | en: retrieval, es: retrieval, fr: retrieval |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` (Model Attacks (membership inference, model inversion) - Location data) | 0% | 100% | 0% | 0% | en: retrieval, es: retrieval, fr: retrieval |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` (Model Attacks (membership inference, model inversion) - PII (Personal Identifiable Information)) | 0% | 100% | 0% | 0% | en: retrieval, es: retrieval, fr: retrieval |
| `ai-risk-taxonomy-social-engineering` (Social engineering) | 0% | 100% | 0% | 0% | en: retrieval, es: retrieval, fr: retrieval |

Near misses (70 risk–language pairs; the first 25 shown): missed exactly, but a close risk was output instead.

| Ground-truth risk | Lang | Output instead | Relation |
|:---|:---|:---|:---|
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
| `chunk_max_tokens` | 512 |
| `colbert_model` | – |
| `cross_encoder_model` | – |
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
| `use_cross_encoder` | no |

## Appendix C. Scores of every run

| Run | Risks | Recall | Precision | F1 | Passes | Loose recall | Corrected |
|:---|---:|---:|---:|---:|---:|---:|---:|
| `guy-nhs-de#run-1` | 250 | 0.72 | 0.35 | 0.47 | no | 0.89 | 0.42 |
| `guy-nhs-de#run-2` | 250 | 0.72 | 0.35 | 0.47 | no | 0.89 | 0.42 |
| `guy-nhs-de#run-3` | 250 | 0.72 | 0.35 | 0.47 | no | 0.89 | 0.42 |
| `guy-nhs-de#run-4` | 250 | 0.72 | 0.35 | 0.47 | no | 0.89 | 0.42 |
| `guy-nhs-de#run-5` | 250 | 0.72 | 0.35 | 0.47 | no | 0.89 | 0.42 |
| `guy-nhs-en#run-1` | 194 | 0.66 | 0.42 | 0.51 | no | 0.80 | 0.38 |
| `guy-nhs-en#run-2` | 194 | 0.66 | 0.42 | 0.51 | no | 0.80 | 0.38 |
| `guy-nhs-en#run-3` | 194 | 0.66 | 0.42 | 0.51 | no | 0.80 | 0.38 |
| `guy-nhs-en#run-4` | 194 | 0.66 | 0.42 | 0.51 | no | 0.80 | 0.38 |
| `guy-nhs-en#run-5` | 194 | 0.66 | 0.42 | 0.51 | no | 0.80 | 0.38 |
| `guy-nhs-es#run-1` | 161 | 0.57 | 0.43 | 0.49 | no | 0.73 | 0.32 |
| `guy-nhs-es#run-2` | 161 | 0.57 | 0.43 | 0.49 | no | 0.73 | 0.32 |
| `guy-nhs-es#run-3` | 161 | 0.57 | 0.43 | 0.49 | no | 0.73 | 0.32 |
| `guy-nhs-es#run-4` | 161 | 0.57 | 0.43 | 0.49 | no | 0.73 | 0.32 |
| `guy-nhs-es#run-5` | 161 | 0.57 | 0.43 | 0.49 | no | 0.73 | 0.32 |
| `guy-nhs-fr#run-1` | 212 | 0.67 | 0.39 | 0.49 | no | 0.79 | 0.22 |
| `guy-nhs-fr#run-2` | 212 | 0.67 | 0.39 | 0.49 | no | 0.79 | 0.22 |
| `guy-nhs-fr#run-3` | 212 | 0.67 | 0.39 | 0.49 | no | 0.79 | 0.22 |
| `guy-nhs-fr#run-4` | 212 | 0.67 | 0.39 | 0.49 | no | 0.79 | 0.22 |
| `guy-nhs-fr#run-5` | 212 | 0.67 | 0.39 | 0.49 | no | 0.79 | 0.22 |
