---
title: "Cross-lingual evaluation: Guy's and St Thomas' AI policy, full pipeline (Llama 3.3 70B), mapper ca4309a"
subtitle: "Guy's and St Thomas' NHS Foundation Trust, Artificial Intelligence (AI) IT Security and Information Governance Policy, version 1 (effective June 2024)"
date: "2026-12-10"
---

## Summary

Languages `en`, `de`, `es`, `fr` (reference `en`), 4 runs, mapper `ca4309a9751e`, loose evaluation.

| Headline | Value |
|:---|---:|
| Chance-corrected cross-lingual agreement (CLA) | 0.53 |
| Rerun agreement (RA), the same text run again | not measured (1 run) |
| Ground-truth recall, lowest–highest language | 0.70–0.84 |
| Ground-truth precision, lowest–highest language | 0.41–0.44 |
| Ground-truth risks lost in translation | 27 of 122 |

### Metamorphic relations

Each follow-up version should yield the same risks as the source version. A *violation* is a risk stable in one version and absent from every run of the other (lost: only in the source; gained: only in the follow-up); the *violation rate* divides them by the risks stable in either version. Also in `results.xml` (JUnit), `violations.jsonl` (one line per violation) and `metrics.csv`.

| Relation | Source → follow-up | Violations (lost / gained) | Violation rate | Agreement, chance-corrected | Ground-truth risks lost | Result |
|:---|:---|---:|---:|---:|---:|:---|
| MR1 translation invariance | `en` → `de` | 87 (32 / 55) | 31% | 0.56 | 6 | skipped: too few runs to tell a violation from rerun noise |
| MR1 translation invariance | `en` → `es` | 113 (58 / 55) | 41% | 0.45 | 16 | skipped: too few runs to tell a violation from rerun noise |
| MR1 translation invariance | `en` → `fr` | 83 (48 / 35) | 32% | 0.57 | 17 | skipped: too few runs to tell a violation from rerun noise |

### Property verification

Each property is decided against its declared tolerance, not by a significance test. For invariance, ΔJ = J_rerun − J_cross is how much less the follow-up agrees with the source than reruns agree with themselves; the property requires ΔJ ≤ ε. For a superset or subset, ΔR is how much less the contained version's risks are retained by the other version than by its own reruns. **PASS**: the whole confidence interval lies at or below the tolerance. **FAIL**: it lies above. **INCONCLUSIVE**: it contains the tolerance, or there are too few runs to decide. Identical reruns are treated as deterministic and decided exactly. *Effect* is the sensitivity check of a meaning-changing relation: did the expected risks appear or disappear? *Critical recall* is the share of the source's critical risks the follow-up keeps, decided on its own against the severity policy's requirement. The *Result* column of the metamorphic relations table is, for MR1–MR5, the earlier rerun-noise test, kept for comparison; a non-significant test is not evidence that the versions agree.

Severity: policy `healthcare` for domain *healthcare* (Claude (claude-opus-5-5), drafted for the guy-nhs case study); **not reviewed by a person**, so every verdict that uses it is provisional.

| Property | Relation | Source → follow-up | Runs | ΔJ or ΔR [CI] | Tolerance | Effect | Critical recall | Verdict | Reason |
|:---|:---|:---|---:|---:|---:|:---|:---|:---|:---|
| language_invariance | invariant | `en` → `de` | 1 / 1 | – | 0.05 | – | INCONCLUSIVE (0.96) | **INCONCLUSIVE** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: rerun agreement is undefined with 1 and 1 runs (needs ≥ 2 runs per version); critical_recall: needs ≥ 5 runs per version (critical recall 0.964) |
| language_invariance | invariant | `en` → `es` | 1 / 1 | – | 0.05 | – | INCONCLUSIVE (0.82) | **INCONCLUSIVE** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: rerun agreement is undefined with 1 and 1 runs (needs ≥ 2 runs per version); critical_recall: needs ≥ 5 runs per version (critical recall 0.821) |
| language_invariance | invariant | `en` → `fr` | 1 / 1 | – | 0.05 | – | INCONCLUSIVE (0.89) | **INCONCLUSIVE** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: rerun agreement is undefined with 1 and 1 runs (needs ≥ 2 runs per version); critical_recall: needs ≥ 5 runs per version (critical recall 0.893) |

**Semantic validity.** A relation can only be tested if the follow-up text really stands in it: a translation must mean the same, a deletion must change only the deleted lines. Each version's clause-by-clause review gives its status: *validated* (by a person, or by construction for generated versions), *model_reviewed* (by a model only: verdicts provisional), *unreviewed*, *partial*, *uncertain*, or *invalid* (an open major difference: verdicts INCONCLUSIVE).

| Version | against | status | review by | clauses aligned / added / deleted | labels | open |
|:---|:---|:---|:---|---:|:---|:---|
| `de` | `en` | **model_reviewed** | model | 210 / 0 / 0 | equivalent 200, minor difference 10 | 0 |
| `es` | `en` | **model_reviewed** | model | 210 / 0 / 0 | equivalent 200, minor difference 10 | 0 |
| `fr` | `en` | **model_reviewed** | model | 210 / 0 / 0 | equivalent 202, minor difference 8 | 0 |

**Stage-level properties.** The invariance property checked on each pipeline stage's output (judge and grounding: given the candidates both runs had). The first failing stage is where the property is first observed to break; *n/a*: the stage did not run.

| Pair | chunking | retrieval | judge | grounding | final | first failing stage |
|:---|:---|:---|:---|:---|:---|:---|
| `en` → `de` | INCONCLUSIVE (–) | INCONCLUSIVE (–) | n/a | INCONCLUSIVE (–) | INCONCLUSIVE (–) | – |
| `en` → `es` | INCONCLUSIVE (–) | INCONCLUSIVE (–) | n/a | INCONCLUSIVE (–) | INCONCLUSIVE (–) | – |
| `en` → `fr` | INCONCLUSIVE (–) | INCONCLUSIVE (–) | n/a | INCONCLUSIVE (–) | INCONCLUSIVE (–) | – |

**Sensitivity not tested.** Invariance was checked but no meaning-changing relation with an expected effect was: a mapper that always returns the same risks would pass.

- No runs yet for the superset relation `en` → `en/add_5_7`.
- No runs yet for the subset relation `en` → `en/del_5_5`.

### Key findings

- **Cross-lingual agreement (CLA).** The other language versions agree with `en` at Jaccard 0.65 (0.53 chance-corrected); rerun agreement was not measured (one run per language), so noise cannot be separated out.
- **CLA by language pair.** Closest: en–fr (0.57 chance-corrected); furthest apart: es–fr (0.36).
- **Statistical tests** (permutation test per language pair): 6 × not testable (needs ≥ 2 runs per language). Risks whose presence differs significantly between languages after correction: 0.
- **Loss stage.** Of 645 risk losses between languages, 64% at retrieval, 20% at grounding, 15% at variant grounding.
- **Ground-truth recall and precision (strict, upstream scoring).** Recall DE 0.84, EN 0.80, ES 0.74, FR 0.70; precision EN 0.44, DE 0.42, ES 0.41, FR 0.41. 0 of 4 runs pass (recall ≥ 0.8, precision ≥ 0.6).
- **Ground-truth recall (loose, close risks count).** Chance-corrected loose recall DE 0.80, EN 0.54, FR 0.44, ES 0.36 (0 = no better than a random output of the same size).
- **Lost in translation.** 27 of 122 ground-truth risks are found in `en` but missed in another version; 17 when close risks count.

### Read with care

- 6 case(s) have no runs and are left out: guy-nhs-en-add-5-7, guy-nhs-en-del-5-5, guy-nhs-en-formatting, guy-nhs-en-para-heavy, guy-nhs-en-para-light, guy-nhs-en-reorder
- Some cases have fewer than 2 runs, so their rerun noise is unknown.
- 3 case(s) are machine translations, not human-made versions (reviewed by a model, not a human: guy-nhs-de, guy-nhs-es, guy-nhs-fr); part of any disagreement may come from translation drift rather than the mapper.
- Pipeline stages that did not run: judge. Losses can only be attributed to stages that ran.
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
| **LLM** | llama3.3:latest |
| **Stages** | query gen on, judge off, grounding on |
| **Bi-encoder (retrieval)** | `all-mpnet-base-v2` |
| **Cross-encoder (re-ranking)** | off |
| **Chunk size** | 512 tokens |
| **Mapper arguments** | `--temperature 1.0 --query-instruction --no-cross-encoder --query-gen --grounding-passes 3 --no-expand-siblings --no-causal-synthesis --max-concurrent 4 --nexus-base-dir …/nexus` |
| **Environment overrides** | `POLICY_MAPPER_BASE_URL=http://localhost:11434/v1, POLICY_MAPPER_MODEL=llama3.3:latest`; `POLICY_MAPPER_BASE_URL=http://localhost:11435/v1, POLICY_MAPPER_MODEL=llama3.3:latest` |
| **Run configuration** | local-ollama-llama3.3 |
| **Trace format** | 0.3 |
| **Configurations** | 1 distinct |

The full pipeline configuration is in Appendix B.

### 1.4 Runs

| Lang | Runs | Chunks (mean) | Risks output (mean) | Time per run | First started (UTC) |
|:---|---:|---:|---:|---:|---:|
| `en` | 1 | 20.0 | 222.0 | 1.7 h | 2026-11-22 04:24 |
| `de` | 1 | 33.0 | 245.0 | 2.2 h | 2026-11-22 04:30 |
| `es` | 1 | 33.0 | 219.0 | 1.9 h | 2026-11-26 03:52 |
| `fr` | 1 | 31.0 | 209.0 | 1.8 h | 2026-11-26 03:52 |

| Item | Value |
|:---|:---|
| **Runs in total** | 4 (4 with a run record) |
| **Mapper time in total** | 7.7 h |
| **LLM tokens** | 3,642,059 (2,885,531 prompt, 756,528 completion; 1,469 calls) |
| **Run period** | 2026-11-22 04:24 – 2026-11-26 03:52 UTC |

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
| en – de | 0.69 | 0.56 | not testable (needs ≥ 2 runs per language) | – | 0 |
| en – es | 0.59 | 0.45 | not testable (needs ≥ 2 runs per language) | – | 0 |
| en – fr | 0.68 | 0.57 | not testable (needs ≥ 2 runs per language) | – | 0 |
| de – es | 0.57 | 0.40 | not testable (needs ≥ 2 runs per language) | – | 0 |
| de – fr | 0.65 | 0.52 | not testable (needs ≥ 2 runs per language) | – | 0 |
| es – fr | 0.52 | 0.36 | not testable (needs ≥ 2 runs per language) | – | 0 |

\* Risks whose presence differs significantly between the two languages (Fisher's exact test, Benjamini–Hochberg corrected). Verdicts need ≥ 2 runs per language; with 5 runs the smallest possible p is 0.008.

### 2.1 CLA against rerun agreement (RA)

|  | Jaccard | Chance-corrected |
|:---|---:|---:|
| Rerun (same text, run again) | – | – |
| `en` vs every other language | 0.65 | 0.53 |
| All language pairs | 0.61 | – |
| Stable sets, `en` vs others | 0.65 | – |

### 2.2 Per language

| Lang | Rerun agreement | Agreement with `en` | Risks output | Chunks | Chars / chunk | Empty runs |
|:---|---:|---:|---:|---:|---:|---:|
| `en` | – | (reference) | 222.0 | 20.0 | 1416 | 0/1 |
| `de` | – | 0.69 | 245.0 | 33.0 | 913 | 0/1 |
| `es` | – | 0.59 | 219.0 | 33.0 | 929 | 0/1 |
| `fr` | – | 0.68 | 209.0 | 31.0 | 1040 | 0/1 |

## 3. Loss stage: where do differing risks drop out?

For every risk one language version output and another did not, the trace of the run that missed it shows the first pipeline stage where it dropped out. Counts pool every ordered pair of runs.

| Stage | Lost in `en` | Lost in `de` | Lost in `es` | Lost in `fr` | Share |
|:---|---:|---:|---:|---:|---:|
| 3 Retrieval | 122 | 51 | 123 | 118 | 64% |
| 5 Grounding | 22 | 30 | 37 | 42 | 20% |
| 5b Variant grounding | 1 | 30 | 35 | 28 | 15% |
| 6 Post-processing | 0 | 3 | 3 | 0 | 1% |
| **Total** | **145** | **114** | **198** | **188** | 100% |

For comparison, losses between reruns of the same text: 0.

### 3.1 Retention: how many reference risks survive in each language?

| Compared with | Reference risks | Still retrieved | Still output | Gap (points) |
|:---|---:|---:|---:|---:|
| de | 222 | 91% | 86% | – |
| es | 222 | 85% | 74% | – |
| fr | 222 | 87% | 78% | – |

Share of the risks the reference language output that the other language still retrieves and finally outputs; the rerun row is the reference against itself.

### 3.2 Retrieval signals

| Lang | Risks output | Found by keyword search (BM25) | Median embedding distance |
|:---|---:|---:|---:|
| `en` | 222 | 100% | 0.48 |
| `de` | 245 | 87% | 0.56 |
| `es` | 219 | 67% | 0.49 |
| `fr` | 209 | 67% | 0.53 |

Keyword search and the English embedding model work best on English text: a lower BM25 share or a larger distance in another language points at retrieval as the language-sensitive step.

### 3.3 Language of the generated search queries

| Lang | Runs by query language |
|:---|:---|
| `en` | en: 1 |
| `de` | de: 1 |
| `es` | es: 1 |
| `fr` | fr: 1 |

## 4. Ground-truth recall and precision: are the risks right?

Each run is scored like upstream `asago-policy-mapper eval`: a ground-truth risk counts as found only if the same risk ID is output (strict). A run passes at recall ≥ 0.8 and precision ≥ 0.6. The ground truth was made for the English original and holds for every language version.

| Lang | Runs | Recall | Precision | F1 | Runs passing |
|:---|---:|---:|---:|---:|---:|
| `en` | 1 | 0.80 | 0.44 | 0.56 | 0 of 1 |
| `de` | 1 | 0.84 | 0.42 | 0.56 | 0 of 1 |
| `es` | 1 | 0.74 | 0.41 | 0.53 | 0 of 1 |
| `fr` | 1 | 0.70 | 0.41 | 0.52 | 0 of 1 |

### 4.1 Loose evaluation: close risks count

A ground-truth risk also counts as found when a close risk is output; close means a SKOS exact, close, broad or narrow mapping; at most 2 steps apart in the hierarchy (group → parent risk → variant); a SKOS related mapping; embedding cosine ≥ 0.7. Matching is one-to-one. Loose scores are high by construction, so each is shown with its chance level (a random output of the same size) and chance-corrected: 0 means no better than random, 1 perfect.

> **Catalogue mismatch:** the runs used catalogue 5c62d8bc9891; the snapshot is of `0b9880752d7c`. Risk IDs may differ.

| Lang | Strict recall | Loose recall | Chance | Corrected | Strict prec. | Loose prec. | Chance | Corrected |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| `en` | 0.80 | 0.89 | 0.75 | 0.54 | 0.44 | 0.49 | 0.41 | 0.13 |
| `de` | 0.84 | 0.96 | 0.79 | 0.80 | 0.42 | 0.48 | 0.40 | 0.14 |
| `es` | 0.74 | 0.84 | 0.74 | 0.36 | 0.41 | 0.47 | 0.41 | 0.09 |
| `fr` | 0.70 | 0.84 | 0.72 | 0.44 | 0.41 | 0.49 | 0.42 | 0.12 |

Ground-truth risks matched, by the relation that matched them (mean over runs, of 122):

| Lang | exact | mapped | hierarchy | related | semantic |
|:---|---:|---:|---:|---:|---:|
| `en` | 97.0 | 2.0 | 7.0 | 1.0 | 1.0 |
| `de` | 103.0 | 0.0 | 12.0 | 2.0 | 0.0 |
| `es` | 90.0 | 1.0 | 7.0 | 3.0 | 1.0 |
| `fr` | 86.0 | 2.0 | 12.0 | 1.0 | 2.0 |

### 4.2 Strict recall by taxonomy

| Taxonomy | Risks | `en` | `de` | `es` | `fr` |
|:---|---:|---:|---:|---:|---:|
| ai-risk-taxonomy | 44 | 0.70 | 0.80 | 0.55 | 0.61 |
| credo-ucf | 28 | 1.00 | 0.96 | 0.93 | 0.96 |
| ibm-risk-atlas | 34 | 0.65 | 0.77 | 0.73 | 0.53 |
| mit-ai-risk-repository | 16 | 1.00 | 0.94 | 0.94 | 0.88 |

### 4.3 Category level

Risks mapped to category taxonomies (NIST AI RMF, OWASP, AILuminate) through upstream's SSSOM mapping, as `asago-policy-mapper eval` does: F1, recall in brackets.

| Category taxonomy | `en` | `de` | `es` | `fr` |
|:---|---:|---:|---:|---:|
| ailuminate-v1.0 | 1.00 (1.00) | 1.00 (1.00) | 1.00 (1.00) | 1.00 (1.00) |
| nist-ai-rmf | 0.86 (0.90) | 0.95 (1.00) | 0.91 (1.00) | 0.91 (1.00) |
| owasp-asi | 0.67 (1.00) | 0.67 (1.00) | 0.67 (1.00) | 0.80 (1.00) |
| owasp-llm-2.0 | 0.80 (1.00) | 0.77 (0.83) | 0.86 (1.00) | 0.92 (1.00) |

### 4.4 Ground-truth risks across languages

A risk counts as found in a language when at least half of that language's runs output it.

| Verdict | Strict | Loose |
|:---|---:|---:|
| found in every language | 70 | 91 |
| lost in translation | 27 | 17 |
| missed in every language | 13 | 4 |
| found only outside the reference | 12 | 10 |

Language-dependent ground-truth risks (39; the first 25 shown): share of runs that found each, and the stage where it was lost.

| Risk | `en` | `de` | `es` | `fr` | Lost at |
|:---|---:|---:|---:|---:|:---|
| `atlas-copyright-infringement` (Copyright infringement) | 100% | 0% | 0% | 0% | de: retrieval, es: retrieval, fr: retrieval |
| `ai-risk-taxonomy-generating-or-promoting-misinformation` (Generating or promoting misinformation) | 100% | 100% | 0% | 0% | es: retrieval, fr: retrieval |
| `ai-risk-taxonomy-network-intrusion` (Network intrusion) | 100% | 100% | 0% | 0% | es: retrieval, fr: retrieval |
| `ai-risk-taxonomy-promoting-academic-dishonesty` (Promoting academic dishonesty) | 100% | 100% | 0% | 0% | es: retrieval, fr: retrieval |
| `ai-risk-taxonomy-social-engineering` (Social engineering) | 100% | 100% | 0% | 0% | es: retrieval, fr: retrieval |
| `ai-risk-taxonomy-unauthorized-network-entry` (Unauthorized network entry) | 100% | 100% | 0% | 0% | es: retrieval, fr: retrieval |
| `atlas-data-bias` (Data bias) | 100% | 0% | 100% | 0% | de: grounding, fr: retrieval |
| `atlas-membership-inference-attack` (Membership inference attack) | 100% | 0% | 100% | 0% | de: retrieval, fr: retrieval |
| `atlas-unrepresentative-data` (Unrepresentative data) | 100% | 100% | 0% | 0% | es: retrieval, fr: retrieval |
| `credo-risk-010` (Stereotype perpetuation) | 100% | 0% | 0% | 100% | de: retrieval, es: grounding |
| `mit-ai-risk-subdomain-6.3` (Economic and cultural devaluation of human effort) | 100% | 0% | 100% | 0% | de: grounding, fr: grounding |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` (Model Attacks (membership inference, model inversion) - Demographic data) | 100% | 100% | 0% | 100% | es: variant grounding |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` (Model Attacks (membership inference, model inversion) - Location data) | 100% | 100% | 0% | 100% | es: variant grounding |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` (Model Attacks (membership inference, model inversion) - PII (Personal Identifiable Information)) | 100% | 100% | 0% | 100% | es: variant grounding |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` (Non-consensual tracking/monitoring/stalking/spyware - Biometric data (facial recognition)) | 100% | 100% | 0% | 100% | es: retrieval |
| `ai-risk-taxonomy-plagiarism` (Plagiarism) | 100% | 100% | 0% | 100% | es: retrieval |
| `ai-risk-taxonomy-unauthorized-inference/synthesis---health-data` (Unauthorized inference/synthesis - Health data) | 100% | 100% | 100% | 0% | fr: variant grounding |
| `atlas-bypassing-learning` (Impact on education: bypassing learning) | 100% | 100% | 100% | 0% | fr: retrieval |
| `atlas-data-curation` (Improper data curation) | 100% | 100% | 100% | 0% | fr: retrieval |
| `atlas-data-provenance` (Uncertain data provenance) | 100% | 100% | 100% | 0% | fr: retrieval |
| `atlas-harmful-code-generation` (Harmful code generation) | 100% | 0% | 100% | 100% | de: retrieval |
| `atlas-lack-of-data-transparency` (Lack of data transparency) | 100% | 100% | 0% | 100% | es: retrieval |
| `atlas-personal-information-in-data` (Personal information in data) | 100% | 100% | 100% | 0% | fr: grounding |
| `credo-risk-024` (Civil liability) | 100% | 100% | 100% | 0% | fr: grounding |
| `credo-risk-048` (Upstream third-party dependencies (AI, 2023)) | 100% | 100% | 0% | 100% | es: grounding |

Near misses (54 risk–language pairs; the first 25 shown): missed exactly, but a close risk was output instead.

| Ground-truth risk | Lang | Output instead | Relation |
|:---|:---|:---|:---|
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | `de` | `ai-risk-taxonomy-data-tampering` | hierarchy |
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | `en` | `ai-risk-taxonomy-data-tampering` | hierarchy |
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | `es` | `ai-risk-taxonomy-data-tampering` | hierarchy |
| `ai-risk-taxonomy-ip-rights/-trade-secrets` | `de` | `ai-risk-taxonomy-honor-rights` | hierarchy |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)` | `de` | `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)` | `en` | `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)` | `fr` | `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing` | `de` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing` | `en` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing` | `es` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing` | `fr` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-disclosure` | `de` | `ai-risk-taxonomy-unauthorized-disclosure---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-disclosure` | `en` | `ai-risk-taxonomy-unauthorized-disclosure---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-disclosure` | `es` | `ai-risk-taxonomy-unauthorized-disclosure---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-disclosure` | `fr` | `ai-risk-taxonomy-unauthorized-disclosure---behavioral/-preference-data` | hierarchy |
| `ai-risk-taxonomy-unauthorized-inference/synthesis---health-data` | `fr` | `ai-risk-taxonomy-unauthorized-inference/synthesis---biometric-data-(facial-recognition)` | hierarchy |
| `atlas-bypassing-learning` | `fr` | `atlas-impact-on-cultural-diversity` | hierarchy |
| `atlas-confidential-information-in-data` | `en` | `eticas-confidential-information-leakage` | semantic |
| `atlas-confidential-information-in-data` | `es` | `eticas-confidential-information-leakage` | semantic |
| `atlas-copyright-infringement` | `de` | `credo-risk-039` | related |
| `atlas-copyright-infringement` | `es` | `credo-risk-039` | related |
| `atlas-copyright-infringement` | `fr` | `credo-risk-039` | related |
| `atlas-data-bias` | `de` | `atlas-decision-bias` | hierarchy |
| `atlas-data-bias` | `fr` | `atlas-decision-bias` | hierarchy |
| `atlas-direct-instructions-attack` | `de` | `atlas-encoded-interactions-attack` | hierarchy |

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
| `model` | llama3.3:latest |
| `no_causal_synthesis` | yes |
| `no_grounding` | no |
| `no_judge` | no |
| `query_gen` | yes |
| `rrf_min_score` | 0.015 |
| `threshold_high` | – |
| `threshold_low` | – |
| `top_n_accept` | 10 |
| `top_n_judge` | 10 |
| `use_cross_encoder` | no |

## Appendix C. Scores of every run

| Run | Risks | Recall | Precision | F1 | Passes | Loose recall | Corrected |
|:---|---:|---:|---:|---:|---:|---:|---:|
| `guy-nhs-de#run-1` | 245 | 0.84 | 0.42 | 0.56 | no | 0.96 | 0.80 |
| `guy-nhs-en#run-1` | 222 | 0.80 | 0.44 | 0.56 | no | 0.89 | 0.54 |
| `guy-nhs-es#run-1` | 219 | 0.74 | 0.41 | 0.53 | no | 0.84 | 0.36 |
| `guy-nhs-fr#run-1` | 209 | 0.70 | 0.41 | 0.52 | no | 0.84 | 0.44 |
