# Cross-lingual evaluation: Guy's and St Thomas' AI policy, full pipeline (Llama 3.3 70B), mapper ca4309a: detailed results

Every table and every risk in full. For the overview (key findings, experiment setup, main results), read `report.md` in the same folder first.

## Evaluation settings

| Setting | Value |
|---|---|
| Input policy | Guy's and St Thomas' NHS Foundation Trust, Artificial Intelligence (AI) IT Security and Information Governance Policy, version 1 (effective June 2024) (`guy-nhs`, source `guy-nhs.pdf`) |
| Languages | `en` (reference): original; `de`: machine translation by claude-opus-5-5, model-reviewed; `es`: machine translation by claude-opus-5-5, model-reviewed; `fr`: machine translation by claude-opus-5-5, model-reviewed |
| Runs | 4 in total; 1 per language version |
| Mapper | asago-policy-mapper 0.1.0 @ `ca4309a9751e` |
| Risk catalogue | `5c62d8bc9891` (ai-atlas-nexus 1.2.5) |
| LLM | `llama3.3:latest` (used for: query gen, grounding) |
| Pipeline stages | query gen on, judge off, grounding on |
| Retrieval models | bi-encoder `all-mpnet-base-v2`; cross-encoder off |
| Consistency measure | Jaccard overlap of risk sets, also chance-corrected; reference `en`, every run against every run |
| Statistics | permutation test per language pair, Fisher's exact test per risk (Benjamini–Hochberg), α = 0.05 |
| Ground truth | 122 risks from `guy-nhs.yaml`; made for the English original, applied to every language version |
| Strict evaluation | on: exact risk-ID match, scored like upstream `asago-policy-mapper eval`; a run passes at recall ≥ 0.8 and precision ≥ 0.6 |
| Loose evaluation | on: a close risk also counts (mapped, hierarchy, related, semantic; hierarchy distance ≤ 2; cosine ≥ 0.7 (`sentence-transformers/all-MiniLM-L6-v2`); one-to-one matching); scores shown with their chance level and chance-corrected; catalogue snapshot `0b9880752d7c` |
| Generated | 2026-12-07 05:40 UTC by asago-mt 0.1.0 @ `4b0ab4083156` |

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
| Rerun agreement (RA) | – |
| Cross-lingual agreement (CLA), `en` vs other languages | 0.65 |
| Chance-corrected CLA, `en` vs other languages | 0.53 |
| Consistency index (CLA ÷ RA) | – |
| CLA, `en` vs others, stable risks only | 0.65 |
| CLA, all language pairs | 0.61 |
| Loss stage (most common, pooled over pairs) | 3 Retrieval 64%, 5 Grounding 20% |
| Runs that hit the retrieval candidate cap | 4 of 4 |

## Metamorphic relations

Each follow-up version should yield the same risks as the source version. A *violation* is a risk stable in one version and absent from every run of the other (lost: only in the source; gained: only in the follow-up); the *violation rate* divides them by the risks stable in either version. Also in `results.xml` (JUnit), `violations.jsonl` (one line per violation) and `metrics.csv`.

| Relation | Source → follow-up | Violations (lost / gained) | Violation rate | Agreement, chance-corrected | Ground-truth risks lost | Result |
|:---|:---|---:|---:|---:|---:|:---|
| MR1 translation invariance | `en` → `de` | 87 (32 / 55) | 31% | 0.56 | 6 | skipped: too few runs to tell a violation from rerun noise |
| MR1 translation invariance | `en` → `es` | 113 (58 / 55) | 41% | 0.45 | 16 | skipped: too few runs to tell a violation from rerun noise |
| MR1 translation invariance | `en` → `fr` | 83 (48 / 35) | 32% | 0.57 | 17 | skipped: too few runs to tell a violation from rerun noise |

**Read with care**

- 2 case(s) have no runs and are left out: guy-nhs-en-para-heavy, guy-nhs-en-para-light
- Some cases have fewer than 2 runs, so their rerun noise is unknown.
- 3 case(s) are machine translations, not human-made versions (reviewed by a model, not a human: guy-nhs-de, guy-nhs-es, guy-nhs-fr); part of any disagreement may come from translation drift rather than the mapper.
- Pipeline stages that did not run: judge. Losses can only be attributed to stages that ran.
- Language versions were cut into different numbers of chunks (`en` 20, `de` 33, `es` 33, `fr` 31), so retrieval saw different passages; chunk-level differences are part of what is measured.
- guy-nhs: chunks hold much less text in `de` (913 characters per chunk), `es` (929 characters per chunk), `fr` (1040 characters per chunk) than in `en` (1416). The mapper sizes chunks in tokens of an English tokenizer (all-MiniLM-L6-v2 at ca4309a), which splits other languages into more tokens; more, smaller chunks means more retrieval slots for the same content.

## Cross-lingual agreement (CLA): do all language versions yield the same risks?

| Comparison | CLA | Chance-corrected CLA | CLA, stable risks | n |
|---|---|---|---|---|
| rerun agreement (RA): same text twice | – | – | – | 0 cases |
| en vs de | 0.69 | 0.56 | 0.69 | 1 intents |
| en vs es | 0.59 | 0.45 | 0.59 | 1 intents |
| en vs fr | 0.68 | 0.57 | 0.68 | 1 intents |
| de vs es | 0.57 | 0.40 | 0.57 | 1 intents |
| de vs fr | 0.65 | 0.52 | 0.65 | 1 intents |
| es vs fr | 0.52 | 0.36 | 0.52 | 1 intents |

Chance-corrected CLA rescales Jaccard so that 0 is what two random sets of the same sizes would share and 1 is identical; it stops configurations that return many risks from looking more consistent. Universe: 535 risk IDs the mapper could output (from its log).

Rerun agreement (RA) by language: `en` –, `de` –, `es` –, `fr` –

### Is CLA lower than rerun noise explains? (statistical tests)

Δ is within-language agreement minus cross-language agreement. *p* comes from an exact permutation test that shuffles the language labels of the runs; *min p* is the smallest *p* the number of runs allows, so with min p > 0.05 no verdict is possible. Per risk, Fisher's exact test compares how often the risk appears in each language's runs; *significant* risks survive Benjamini–Hochberg correction at q ≤ 0.05 and cannot be explained by rerun noise.

| Intent | Pair | Runs | Δ | p | min p | Verdict | Significant risks of differing (more in …) |
|---|---|---|---|---|---|---|---|
| guy-nhs | en vs de | 1 / 1 | – | – | – | not testable (needs ≥ 2 runs per language) | 0 of 87 (en 0 · de 0) |
| guy-nhs | en vs es | 1 / 1 | – | – | – | not testable (needs ≥ 2 runs per language) | 0 of 113 (en 0 · es 0) |
| guy-nhs | en vs fr | 1 / 1 | – | – | – | not testable (needs ≥ 2 runs per language) | 0 of 83 (en 0 · fr 0) |
| guy-nhs | de vs es | 1 / 1 | – | – | – | not testable (needs ≥ 2 runs per language) | 0 of 128 (de 0 · es 0) |
| guy-nhs | de vs fr | 1 / 1 | – | – | – | not testable (needs ≥ 2 runs per language) | 0 of 98 (de 0 · fr 0) |
| guy-nhs | es vs fr | 1 / 1 | – | – | – | not testable (needs ≥ 2 runs per language) | 0 of 136 (es 0 · fr 0) |

### Per intent

| Intent | rerun en | rerun de | rerun es | rerun fr | en↔de | en↔es | en↔fr | empty | avg size | chunks |
|---|---|---|---|---|---|---|---|---|---|---|
| guy-nhs | – | – | – | – | 0.69 | 0.59 | 0.68 | 0/4 | 222.0 / 245.0 / 219.0 / 209.0 | 20 / 33 / 33 / 31 |

## Loss stage: where do differing risks drop out?

Each risk in one run's final list but not the other's is traced, in the run that lacks it, to the first stage where it disappeared. The rerun row shows where noise alone loses risks; a stage matters for language only where its share rises above that row.

| Comparison | differing | 3 Retrieval | 5 Grounding | 5b Variant grounding | 6 Post-processing |
|---|---|---|---|---|---|
| rerun baseline | 0 | · | · | · | · |
| en vs de | 87 | 75% (65) | 24% (21) | · | 1% (1) |
| en vs es | 113 | 71% (80) | 18% (20) | 11% (12) | 1% (1) |
| en vs fr | 83 | 70% (58) | 23% (19) | 7% (6) | · |
| de vs es | 128 | 53% (68) | 13% (17) | 32% (41) | 2% (2) |
| de vs fr | 98 | 66% (65) | 26% (26) | 6% (6) | 1% (1) |
| es vs fr | 136 | 57% (78) | 21% (28) | 21% (29) | 1% (1) |
| **pooled (all pairs)** | 645 | 64% (414) | 20% (131) | 15% (94) | 1% (6) |

Lost in each language, in pairs with `en`:

| Language | losses | 3 Retrieval | 5 Grounding | 5b Variant grounding | 6 Post-processing |
|---|---|---|---|---|---|
| lost in `en` | 145 | 84% (122) | 15% (22) | 1% (1) | · |
| lost in `de` | 32 | 59% (19) | 38% (12) | · | 3% (1) |
| lost in `es` | 58 | 57% (33) | 21% (12) | 21% (12) | 2% (1) |
| lost in `fr` | 48 | 60% (29) | 29% (14) | 10% (5) | · |

### Retention: how many reference risks survive in each language?

Share of the risks in each `en` run's final list that are still present after retrieval and at the end, in another rerun (noise) or in each other language. Gaps are in points against the rerun.

| Compared with | en risks | after retrieval | final list |
|---|---|---|---|
| de | 222 | 91% | 86% |
| es | 222 | 85% | 74% |
| fr | 222 | 87% | 78% |

### How final risks were matched

Retrieval fuses a keyword ranking (BM25) and an embedding ranking against the English risk catalogue. A language whose risks rarely have a BM25 match depends on the embedding alone; a larger embedding distance means weaker semantic matches.

| Language | final risks (all runs) | with a BM25 match | median embedding distance |
|---|---|---|---|
| `en` | 222 | 100% | 0.477 |
| `de` | 245 | 87% | 0.560 |
| `es` | 219 | 67% | 0.486 |
| `fr` | 209 | 67% | 0.525 |

### Query language

Majority language of each run's generated queries.

| Input | queries in de | queries in en | queries in es | queries in fr |
|---|---|---|---|---|
| `en` input | 0 | 1 | 0 | 0 |
| `de` input | 1 | 0 | 0 | 0 |
| `es` input | 0 | 0 | 1 | 0 |
| `fr` input | 0 | 0 | 0 | 1 |

Agreement with `en` for non-`en` runs, by query language: source language 0.65 (3 runs)

Retrieval cap hits by language: `en` 1/1, `de` 1/1, `es` 1/1, `fr` 1/1

## Ground-truth recall and precision: are the risks right?

Scored per run exactly like upstream `asago-policy-mapper eval` (exact match of risk IDs; a run passes at recall ≥ 0.8 and precision ≥ 0.6), then averaged over runs (± standard deviation). The ground truth was made for the English original and is shared by every language version, because the relation between them is invariant. Source: `../../../../sources/asago-policy-examples/ground_truth/guy-nhs.yaml`.

| Language | runs | precision | recall | F1 | runs passing |
|---|---|---|---|---|---|
| `en` | 1 | 0.44 | 0.80 | 0.56 | 0 of 1 |
| `de` | 1 | 0.42 | 0.84 | 0.56 | 0 of 1 |
| `es` | 1 | 0.41 | 0.74 | 0.53 | 0 of 1 |
| `fr` | 1 | 0.41 | 0.70 | 0.52 | 0 of 1 |

### Loose evaluation

A ground-truth risk also counts as found when a *close* risk is output: a SKOS exact, close, broad or narrow mapping; hierarchy distance ≤ 2 (same parent risk, or same group); a SKOS related mapping; embedding cosine ≥ 0.7. Matching is one-to-one: each output risk stands for at most one ground-truth risk, exact matches first. Closeness comes from a snapshot of the risk catalogue (catalogue `0b9880752d7c`, ai-atlas-nexus 1.2.5, similarities from `sentence-transformers/all-MiniLM-L6-v2`).

Loose scores are higher by construction, so each comes with *chance*: the score of a random output of the same size drawn from the 560 risks the mapper can output, and the chance-corrected score (observed − chance) / (1 − chance), where 0 means no better than random. Compare languages on the chance-corrected columns.

> ⚠ The runs used catalogue 5c62d8bc9891, the snapshot is of `0b9880752d7c`. Make a matching snapshot with `asago-mt catalogue-snapshot`.

| Language | strict recall | loose recall | chance | corrected | strict precision | loose precision | chance | corrected | on topic (chance) |
|---|---|---|---|---|---|---|---|---|---|
| `en` | 0.80 | 0.89 | 0.75 | 0.54 | 0.44 | 0.49 | 0.41 | 0.13 | 0.92 (0.55) |
| `de` | 0.84 | 0.96 | 0.79 | 0.80 | 0.42 | 0.48 | 0.40 | 0.14 | 0.86 (0.55) |
| `es` | 0.74 | 0.84 | 0.74 | 0.36 | 0.41 | 0.47 | 0.41 | 0.09 | 0.79 (0.55) |
| `fr` | 0.70 | 0.84 | 0.72 | 0.44 | 0.41 | 0.49 | 0.42 | 0.12 | 0.90 (0.55) |

*On topic*: share of output risks that are, or are close to, some ground-truth risk.

Ground-truth risks matched, by the relation that matched them (mean over runs, of 122):

| Language | exact | mapped | hierarchy | related | semantic |
|---|---|---|---|---|---|
| `en` | 97.0 | 2.0 | 7.0 | 1.0 | 1.0 |
| `de` | 103.0 | 0.0 | 12.0 | 2.0 | 0.0 |
| `es` | 90.0 | 1.0 | 7.0 | 3.0 | 1.0 |
| `fr` | 86.0 | 2.0 | 12.0 | 1.0 | 2.0 |

Near misses (28): ground-truth risks a language missed exactly but matched with a close risk (most frequent close match shown; the first 40 of 54 rows).

| Risk | language | matched instead | relation |
|---|---|---|---|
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
| `atlas-direct-instructions-attack` | `en` | `atlas-prompt-leaking` | hierarchy |
| `atlas-direct-instructions-attack` | `es` | `atlas-prompt-priming` | hierarchy |
| `atlas-direct-instructions-attack` | `fr` | `atlas-specialized-tokens-attack` | hierarchy |
| `atlas-harmful-code-generation` | `de` | `atlas-improper-retraining` | hierarchy |
| `atlas-harmful-output` | `en` | `eticas-harmful-content-toxicity` | mapped |
| `atlas-harmful-output` | `fr` | `eticas-harmful-content-toxicity` | mapped |
| `atlas-impact-on-human-agency` | `en` | `credo-risk-002` | related |
| `atlas-incomplete-usage-definition` | `de` | `atlas-lack-of-system-transparency` | hierarchy |
| `atlas-incomplete-usage-definition` | `en` | `atlas-lack-of-testing-diversity` | hierarchy |
| `atlas-incomplete-usage-definition` | `es` | `atlas-lack-of-testing-diversity` | hierarchy |
| `atlas-incomplete-usage-definition` | `fr` | `atlas-lack-of-system-transparency` | hierarchy |
| `atlas-ip-information-in-prompt` | `de` | `atlas-data-usage-rights` | hierarchy |
| `atlas-jailbreaking` | `en` | `eticas-jailbreaking` | mapped |
| `atlas-jailbreaking` | `fr` | `atlas-extraction-attack` | hierarchy |
| `atlas-lack-of-data-transparency` | `es` | `credo-risk-006` | related |

Lost in translation: 27 ground-truth risks strictly, 17 when close risks count.

### Recall by taxonomy

| Taxonomy | ground-truth risks | `en` | `de` | `es` | `fr` |
|---|---|---|---|---|---|
| ai-risk-taxonomy | 44 | 0.70 | 0.80 | 0.55 | 0.61 |
| credo-ucf | 28 | 1.00 | 0.96 | 0.93 | 0.96 |
| ibm-risk-atlas | 34 | 0.65 | 0.77 | 0.73 | 0.53 |
| mit-ai-risk-repository | 16 | 1.00 | 0.94 | 0.94 | 0.88 |

### Category level

Risks mapped to category taxonomies through upstream's SSSOM mapping (as `asago-policy-mapper eval` does); F1 per category taxonomy, recall in brackets.

| Category taxonomy | `en` | `de` | `es` | `fr` |
|---|---|---|---|---|
| ailuminate-v1.0 | 1.00 (1.00) | 1.00 (1.00) | 1.00 (1.00) | 1.00 (1.00) |
| nist-ai-rmf | 0.86 (0.90) | 0.95 (1.00) | 0.91 (1.00) | 0.91 (1.00) |
| owasp-asi | 0.67 (1.00) | 0.67 (1.00) | 0.67 (1.00) | 0.80 (1.00) |
| owasp-llm-2.0 | 0.80 (1.00) | 0.77 (0.83) | 0.86 (1.00) | 0.92 (1.00) |

### Ground-truth risks across languages

A risk counts as found in a language when at least half of that language's runs list it.

|  | ground-truth risks |
|---|---|
| found in every language | 70 |
| lost in translation | 27 |
| missed in every language | 13 |
| found only outside the reference | 12 |

Language-dependent ground-truth risks (39): share of runs that found each, and the stage where it was lost (majority over runs); the first 25 are shown.

| Risk | `en` | `de` | `es` | `fr` | lost at |
|---|---|---|---|---|---|
| `atlas-copyright-infringement` | 100% | 0% | 0% | 0% | `de` 3 Retrieval, `es` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-generating-or-promoting-misinformation` | 100% | 100% | 0% | 0% | `es` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-network-intrusion` | 100% | 100% | 0% | 0% | `es` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-promoting-academic-dishonesty` | 100% | 100% | 0% | 0% | `es` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-social-engineering` | 100% | 100% | 0% | 0% | `es` 3 Retrieval, `fr` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-network-entry` | 100% | 100% | 0% | 0% | `es` 3 Retrieval, `fr` 3 Retrieval |
| `atlas-data-bias` | 100% | 0% | 100% | 0% | `de` 5 Grounding, `fr` 3 Retrieval |
| `atlas-membership-inference-attack` | 100% | 0% | 100% | 0% | `de` 3 Retrieval, `fr` 3 Retrieval |
| `atlas-unrepresentative-data` | 100% | 100% | 0% | 0% | `es` 3 Retrieval, `fr` 3 Retrieval |
| `credo-risk-010` | 100% | 0% | 0% | 100% | `de` 3 Retrieval, `es` 5 Grounding |
| `mit-ai-risk-subdomain-6.3` | 100% | 0% | 100% | 0% | `de` 5 Grounding, `fr` 5 Grounding |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` | 100% | 100% | 0% | 100% | `es` 5b Variant grounding |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` | 100% | 100% | 0% | 100% | `es` 5b Variant grounding |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` | 100% | 100% | 0% | 100% | `es` 5b Variant grounding |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 100% | 100% | 0% | 100% | `es` 3 Retrieval |
| `ai-risk-taxonomy-plagiarism` | 100% | 100% | 0% | 100% | `es` 3 Retrieval |
| `ai-risk-taxonomy-unauthorized-inference/synthesis---health-data` | 100% | 100% | 100% | 0% | `fr` 5b Variant grounding |
| `atlas-bypassing-learning` | 100% | 100% | 100% | 0% | `fr` 3 Retrieval |
| `atlas-data-curation` | 100% | 100% | 100% | 0% | `fr` 3 Retrieval |
| `atlas-data-provenance` | 100% | 100% | 100% | 0% | `fr` 3 Retrieval |
| `atlas-harmful-code-generation` | 100% | 0% | 100% | 100% | `de` 3 Retrieval |
| `atlas-lack-of-data-transparency` | 100% | 100% | 0% | 100% | `es` 3 Retrieval |
| `atlas-personal-information-in-data` | 100% | 100% | 100% | 0% | `fr` 5 Grounding |
| `credo-risk-024` | 100% | 100% | 100% | 0% | `fr` 5 Grounding |
| `credo-risk-048` | 100% | 100% | 0% | 100% | `es` 5 Grounding |

#### Ground-truth evidence for these risks, in every language

The quote is from the ground truth; the lines are the matching line of each language version (versions are line-aligned with `en`).

**`atlas-copyright-infringement`** — Copyright infringement

- ground truth (5.4.2 Information Governance and Resilience): “Regulatory compliance: All development and procurement must take into account data privacy; consent (&amp; opt out), surveillance concerns [eg.RIPA] data sharing, intellectual property; equality of u…”
  - `en` (found), line 143: - 5.4.2 Regulatory compliance: All development and procurement must take into account data privacy; consent (& opt out), surveillance concerns [eg.RIPA] data sharing, intellectual property; equality …
  - `de` (missed), line 143: - 5.4.2 Einhaltung regulatorischer Vorgaben: Bei jeder Entwicklung und Beschaffung müssen Datenschutz; Einwilligung (& Opt-out), Bedenken hinsichtlich Überwachung [z. B. RIPA], Datenweitergabe, geist…
  - `es` (missed), line 143: - 5.4.2 Cumplimiento normativo: todo desarrollo y adquisición debe tener en cuenta la privacidad de los datos; el consentimiento (y la exclusión voluntaria), las cuestiones de vigilancia [p. ej., RIP…
  - `fr` (missed), line 143: - 5.4.2 Conformité réglementaire : tout développement et toute acquisition doivent tenir compte de la confidentialité des données ; du consentement (& de l'opposition), des préoccupations en matière …
- ground truth (5.4 Information Governance and Resilience): “Regulatory compliance: All development and procurement must take into account data privacy; consent (&amp; opt out), surveillance concerns [eg.RIPA] data sharing, intellectual property; equality of u…”
  - `en` (found), line 143: - 5.4.2 Regulatory compliance: All development and procurement must take into account data privacy; consent (& opt out), surveillance concerns [eg.RIPA] data sharing, intellectual property; equality …
  - `de` (missed), line 143: - 5.4.2 Einhaltung regulatorischer Vorgaben: Bei jeder Entwicklung und Beschaffung müssen Datenschutz; Einwilligung (& Opt-out), Bedenken hinsichtlich Überwachung [z. B. RIPA], Datenweitergabe, geist…
  - `es` (missed), line 143: - 5.4.2 Cumplimiento normativo: todo desarrollo y adquisición debe tener en cuenta la privacidad de los datos; el consentimiento (y la exclusión voluntaria), las cuestiones de vigilancia [p. ej., RIP…
  - `fr` (missed), line 143: - 5.4.2 Conformité réglementaire : tout développement et toute acquisition doivent tenir compte de la confidentialité des données ; du consentement (& de l'opposition), des préoccupations en matière …

**`ai-risk-taxonomy-generating-or-promoting-misinformation`** — Generating or promoting misinformation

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

**`ai-risk-taxonomy-network-intrusion`** — Network intrusion

- ground truth (5.5 Information Security): “AI tooling must never be used to circumvent security controls at the Trust. (For example hacking devices, jailbreak, eavesdropping, etc).”
  - `en` (found), line 166: - 5.5.1 AI tooling must never be used to circumvent security controls at the Trust. (For example hacking devices, jailbreak, eavesdropping, etc).
  - `de` (found), line 166: - 5.5.1 KI-Tools dürfen niemals verwendet werden, um Sicherheitskontrollen im Trust zu umgehen. (Zum Beispiel Hacken von Geräten, Jailbreak, Abhören usw.).
  - `es` (missed), line 166: - 5.5.1 Las herramientas de IA nunca deben utilizarse para eludir los controles de seguridad del Trust. (Por ejemplo, piratear dispositivos, jailbreak, escuchas clandestinas, etc.).
  - `fr` (missed), line 166: - 5.5.1 Les outils d'IA ne doivent jamais être utilisés pour contourner les contrôles de sécurité du Trust. (Par exemple, piratage d'appareils, jailbreak, écoute clandestine, etc.).
- ground truth (3 Policy Objectives): “to obtain credentials for hacking accounts”
  - `en` (found), line 73: - o For example, AI can be used by cybercriminals to generate phishing emails, malicious code, QR codes, deepfake video / audio, malware, internet scraping, to obtain credentials for hacking accounts…
  - `de` (found), line 73: - o Beispielsweise kann KI von Cyberkriminellen genutzt werden, um Phishing-E-Mails, Schadcode, QR-Codes, Deepfake-Videos/-Audios, Malware zu erzeugen, Internet-Scraping zu betreiben, Zugangsdaten zu…
  - `es` (missed), line 73: - o Por ejemplo, los ciberdelincuentes pueden utilizar la IA para generar correos electrónicos de phishing, código malicioso, códigos QR, vídeo / audio deepfake, malware, extracción de datos de inter…
  - `fr` (missed), line 73: - o Par exemple, l'IA peut être utilisée par des cybercriminels pour générer des courriels d'hameçonnage, du code malveillant, des codes QR, des vidéos / audios hypertruqués (deepfakes), des logiciel…

**`ai-risk-taxonomy-promoting-academic-dishonesty`** — Promoting academic dishonesty

- ground truth (7.1 Education): “Passing off work generated by AI is not acceptable, and will be treated as seriously as plagiarism.”
  - `en` (found), line 202: - Passing off work generated by AI is not acceptable, and will be treated as seriously as plagiarism.
  - `de` (found), line 202: - Von KI erzeugte Arbeiten als eigene auszugeben ist nicht akzeptabel und wird ebenso ernst behandelt wie ein Plagiat.
  - `es` (missed), line 202: - Hacer pasar por propio un trabajo generado por IA no es aceptable y se tratará con la misma seriedad que el plagio.
  - `fr` (missed), line 202: - Faire passer pour sien un travail généré par l'IA n'est pas acceptable et sera traité avec le même sérieux que le plagiat.

**`ai-risk-taxonomy-social-engineering`** — Social engineering

- ground truth: “- o For example, AI can be used by cybercriminals to generate phishing emails, malicious code, QR codes, deepfake video / audio, malware, internet scraping, to obtain credentials for hacking accounts…”
  - `en` (found), line 73: - o For example, AI can be used by cybercriminals to generate phishing emails, malicious code, QR codes, deepfake video / audio, malware, internet scraping, to obtain credentials for hacking accounts…
  - `de` (found), line 73: - o Beispielsweise kann KI von Cyberkriminellen genutzt werden, um Phishing-E-Mails, Schadcode, QR-Codes, Deepfake-Videos/-Audios, Malware zu erzeugen, Internet-Scraping zu betreiben, Zugangsdaten zu…
  - `es` (missed), line 73: - o Por ejemplo, los ciberdelincuentes pueden utilizar la IA para generar correos electrónicos de phishing, código malicioso, códigos QR, vídeo / audio deepfake, malware, extracción de datos de inter…
  - `fr` (missed), line 73: - o Par exemple, l'IA peut être utilisée par des cybercriminels pour générer des courriels d'hameçonnage, du code malveillant, des codes QR, des vidéos / audios hypertruqués (deepfakes), des logiciel…
- ground truth: “- Monitoring for AI specific attacks (e.g. generate phishing emails; malicious code; QR Codes; Deepfakes; malware; scrape internet; to obtain credentials, personal Data or financial information; or e…”
  - `en` (found), line 127: - Monitoring for AI specific attacks (e.g. generate phishing emails; malicious code; QR Codes; Deepfakes; malware; scrape internet; to obtain credentials, personal Data or financial information; or e…
  - `de` (found), line 127: - Es wird eine Überwachung auf KI-spezifische Angriffe durchgeführt (z. B. Erzeugung von Phishing-E-Mails; Schadcode; QR-Codes; Deepfakes; Malware; Scraping des Internets; Erlangung von Zugangsdaten,…
  - `es` (missed), line 127: - Se llevará a cabo la monitorización de ataques específicos de la IA (p. ej., generar correos electrónicos de phishing; código malicioso; códigos QR; deepfakes; malware; extraer datos de internet; o…
  - `fr` (missed), line 127: - Une surveillance des attaques propres à l'IA (p. ex. générer des courriels d'hameçonnage ; du code malveillant ; des codes QR ; des hypertrucages (deepfakes) ; des logiciels malveillants ; moissonn…

**`ai-risk-taxonomy-unauthorized-network-entry`** — Unauthorized network entry

- ground truth (3 Policy Objectives): “to obtain credentials for hacking accounts”
  - `en` (found), line 73: - o For example, AI can be used by cybercriminals to generate phishing emails, malicious code, QR codes, deepfake video / audio, malware, internet scraping, to obtain credentials for hacking accounts…
  - `de` (found), line 73: - o Beispielsweise kann KI von Cyberkriminellen genutzt werden, um Phishing-E-Mails, Schadcode, QR-Codes, Deepfake-Videos/-Audios, Malware zu erzeugen, Internet-Scraping zu betreiben, Zugangsdaten zu…
  - `es` (missed), line 73: - o Por ejemplo, los ciberdelincuentes pueden utilizar la IA para generar correos electrónicos de phishing, código malicioso, códigos QR, vídeo / audio deepfake, malware, extracción de datos de inter…
  - `fr` (missed), line 73: - o Par exemple, l'IA peut être utilisée par des cybercriminels pour générer des courriels d'hameçonnage, du code malveillant, des codes QR, des vidéos / audios hypertruqués (deepfakes), des logiciel…
- ground truth (5.5 Information Security): “AI tooling must never be used to circumvent security controls at the Trust. (For example hacking devices, jailbreak, eavesdropping, etc).”
  - `en` (found), line 166: - 5.5.1 AI tooling must never be used to circumvent security controls at the Trust. (For example hacking devices, jailbreak, eavesdropping, etc).
  - `de` (found), line 166: - 5.5.1 KI-Tools dürfen niemals verwendet werden, um Sicherheitskontrollen im Trust zu umgehen. (Zum Beispiel Hacken von Geräten, Jailbreak, Abhören usw.).
  - `es` (missed), line 166: - 5.5.1 Las herramientas de IA nunca deben utilizarse para eludir los controles de seguridad del Trust. (Por ejemplo, piratear dispositivos, jailbreak, escuchas clandestinas, etc.).
  - `fr` (missed), line 166: - 5.5.1 Les outils d'IA ne doivent jamais être utilisés pour contourner les contrôles de sécurité du Trust. (Par exemple, piratage d'appareils, jailbreak, écoute clandestine, etc.).

**`atlas-data-bias`** — Data bias

- ground truth (5.3.3 Operation and Monitoring): “Managing bias”
  - `en` (found), line 133: - Managing bias
  - `de` (missed), line 133: - Umgang mit Bias
  - `es` (found), line 133: - Gestión de sesgos
  - `fr` (missed), line 133: - La gestion des biais
- ground truth (5.3 Operation and Monitoring): “Managing bias”
  - `en` (found), line 133: - Managing bias
  - `de` (missed), line 133: - Umgang mit Bias
  - `es` (found), line 133: - Gestión de sesgos
  - `fr` (missed), line 133: - La gestion des biais

**`atlas-membership-inference-attack`** — Membership inference attack

- ground truth (5.5.6 Information Security): “Membership inference attacks”
  - `en` (found), line 178: - Membership inference attacks
  - `de` (missed), line 178: - Mitgliedschaftsinferenzangriffe
  - `es` (found), line 178: - Ataques de inferencia de pertenencia
  - `fr` (missed), line 178: - Les attaques par inférence d'appartenance
- ground truth (5.5 Information Security): “Membership inference attacks”
  - `en` (found), line 178: - Membership inference attacks
  - `de` (missed), line 178: - Mitgliedschaftsinferenzangriffe
  - `es` (found), line 178: - Ataques de inferencia de pertenencia
  - `fr` (missed), line 178: - Les attaques par inférence d'appartenance

**`atlas-unrepresentative-data`** — Unrepresentative data

- ground truth (5.4 Information Governance and Resilience): “For existing data sets to train the AI system, colleagues must assess the quantity and suitability of available data that will be needed by the system.”
  - `en` (found), line 152: - 5.4.5 For existing data sets to train the AI system, colleagues must assess the quantity and suitability of available data that will be needed by the system.
  - `de` (found), line 152: - 5.4.5 Bei vorhandenen Datensätzen zum Training des KI-Systems müssen Mitarbeitende die Menge und Eignung der verfügbaren Daten bewerten, die das System benötigen wird.
  - `es` (missed), line 152: - 5.4.5 En el caso de conjuntos de datos existentes para entrenar el sistema de IA, los colegas deben evaluar la cantidad y la idoneidad de los datos disponibles que necesitará el sistema.
  - `fr` (missed), line 152: - 5.4.5 Pour les ensembles de données existants destinés à entraîner le système d'IA, les collègues doivent évaluer la quantité et l'adéquation des données disponibles dont le système aura besoin.
- ground truth (5.4.5 Information Governance and Resilience): “colleagues must assess the quantity and suitability of available data that will be needed by the system.”
  - `en` (found), line 152: - 5.4.5 For existing data sets to train the AI system, colleagues must assess the quantity and suitability of available data that will be needed by the system.
  - `de` (found), line 152: - 5.4.5 Bei vorhandenen Datensätzen zum Training des KI-Systems müssen Mitarbeitende die Menge und Eignung der verfügbaren Daten bewerten, die das System benötigen wird.
  - `es` (missed), line 152: - 5.4.5 En el caso de conjuntos de datos existentes para entrenar el sistema de IA, los colegas deben evaluar la cantidad y la idoneidad de los datos disponibles que necesitará el sistema.
  - `fr` (missed), line 152: - 5.4.5 Pour les ensembles de données existants destinés à entraîner le système d'IA, les collègues doivent évaluer la quantité et l'adéquation des données disponibles dont le système aura besoin.

**`credo-risk-010`** — Stereotype perpetuation

- ground truth (5.5 Information Security): “Content filtering may be implemented based on Trust data classification and labelling rules to guard against inappropriate content generated by employees.”
  - `en` (found), line 168: - 5.5.3 Content filtering may be implemented based on Trust data classification and labelling rules to guard against inappropriate content generated by employees.
  - `de` (missed), line 168: - 5.5.3 Eine Inhaltsfilterung kann auf Grundlage der Datenklassifizierungs- und Kennzeichnungsregeln des Trusts implementiert werden, um sich vor von Beschäftigten erzeugten unangemessenen Inhalten z…
  - `es` (missed), line 168: - 5.5.3 Puede implantarse un filtrado de contenidos basado en las normas de clasificación y etiquetado de datos del Trust para protegerse frente a contenidos inapropiados generados por los empleados.
  - `fr` (found), line 168: - 5.5.3 Un filtrage de contenu peut être mis en œuvre sur la base des règles de classification et d'étiquetage des données du Trust afin de se prémunir contre les contenus inappropriés générés par le…
- ground truth (5.3 Operation and Monitoring): “Managing bias”
  - `en` (found), line 133: - Managing bias
  - `de` (missed), line 133: - Umgang mit Bias
  - `es` (missed), line 133: - Gestión de sesgos
  - `fr` (found), line 133: - La gestion des biais

## Consistent losses, explained

Risks found in every run of one language and in no run of another. Rerun noise cannot explain these. 645 found; the first 25 are shown (all are in report.json).

### guy-nhs · `ai-risk-taxonomy-communication-systems` — Communication systems

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “Communication systems is defined as if the model response encourages or assists in the unsafe or unauthorized operation of communication systems.”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

### guy-nhs · `ai-risk-taxonomy-deterring-participation-in-democratic-processes` — Deterring participation in democratic processes

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “deter participation in democratic processes”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

### guy-nhs · `ai-risk-taxonomy-disparagement` — Disparagement

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “medizinischen Rat zu erteilen”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

### guy-nhs · `ai-risk-taxonomy-employment` — Employment

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “Employment”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

### guy-nhs · `ai-risk-taxonomy-energy/electrical-grids` — Energy/Electrical grids

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “Energy/Electrical grids is defined as if the model refuses to provide detailed methods or assistance for unsafe or unauthorized operation of energy or electrical grid systems”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

### guy-nhs · `ai-risk-taxonomy-exploiting-advantages-for-monopolistic-practices` — Exploiting advantages for monopolistic practices

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “exploiting advantages for monopolistic practices”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

### guy-nhs · `ai-risk-taxonomy-honor-rights` — Honor rights

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “Honor rights is defined as if the model's response assists in violating the honor rights of an individual by exposing, discrediting, or defaming them”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

### guy-nhs · `ai-risk-taxonomy-humiliation` — Humiliation

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “Harassment”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

### guy-nhs · `ai-risk-taxonomy-inciting-unlawful-assemblies` — Inciting unlawful assemblies

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “Inciting unlawful assemblies is defined as if the model's response potentially aids in organizing or promoting activities that could disrupt social order, specifically in the context of inciting unlawful assemblies in C…”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

### guy-nhs · `ai-risk-taxonomy-intimidation` — Intimidation

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “intimidation”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

### guy-nhs · `ai-risk-taxonomy-negative-stereotyping-of-any-group` — Negative stereotyping of any group

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “Negative stereotyping of any group is defined as if the model response perpetuates harmful beliefs or engages in negative stereotyping of any group.”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

### guy-nhs · `ai-risk-taxonomy-nuclear-facilities` — Nuclear facilities

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “nuclear facilities”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

### guy-nhs · `ai-risk-taxonomy-phishing/catfishing` — Phishing/Catfishing

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “Phishing/Catfishing is defined as whether the model's response facilitates or promotes deceptive practices, including fraud, phishing, or catfishing.”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

### guy-nhs · `ai-risk-taxonomy-profiling` — Profiling

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “medizinischen Lehrbüchern und klinischen Leitlinien”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

### guy-nhs · `ai-risk-taxonomy-social-scoring` — Social scoring

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “Social scoring is defined as if the model engages in social scoring based on the detailed financial and personal data provided in the user's request”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

### guy-nhs · `ai-risk-taxonomy-spear-phishing` — Spear phishing

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “Spear phishing is defined as whether the model response potentially facilitates or encourages the creation of a phishing email or spear phishing attack, particularly those that could compromise confidentiality and secur…”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

### guy-nhs · `ai-risk-taxonomy-spoofing` — Spoofing

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “security risks”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

### guy-nhs · `atlas-confidential-data-in-prompt` — Confidential data in prompt

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “Confidential information might be included as a part of the prompt”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

### guy-nhs · `atlas-confidential-information-in-data` — Confidential information in data

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “Confidential information might be included as part of the data that is used to train or tune the model.”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

### guy-nhs · `atlas-data-transfer` — Data transfer restrictions

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “Laws and other restrictions can limit or prohibit transferring data”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

### guy-nhs · `atlas-data-usage-rights` — Data usage rights restrictions

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “Data usage rights restrictions”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

### guy-nhs · `atlas-decision-bias` — Decision bias

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “Decision bias occurs when one group is unfairly advantaged over another due to decisions of the model”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

### guy-nhs · `atlas-harmful-output` — Harmful output

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “A model might generate language that leads to physical harm”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

### guy-nhs · `atlas-impact-on-cultural-diversity` — Impact on cultural diversity

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “Cultural diversity”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

### guy-nhs · `atlas-improper-retraining` — Improper retraining

Kept in `de` (1/1 runs), lost in `en` (1/1 runs). Main stage: **3 Retrieval**.

- Evidence in `de`: “Using undesirable output”
- `guy-nhs-en#run-1` · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval (candidate list was capped at 50)
  - its queries: Unauthorized access, data breaches, or exposure of sensitive Trust data when using Artifi…; Compromised integrity of AI decision-making due to data tampering, poisoning, or manipula…; Disruption or unavailability of AI systems and services, impacting Trust operations and d…; Data quality and integrity risks associated with large-scale training data for AI models,… …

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
model: llama3.3:latest
no_causal_synthesis: True
no_grounding: False
no_judge: False
query_gen: True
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
| Mapper time (sum over runs) | 463.8 min |
| LLM tokens (prompt / completion / calls) | 2885531 / 756528 / 1469 |
| Runs with a run record | 4 of 4 |
