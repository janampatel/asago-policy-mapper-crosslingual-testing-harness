# Cross-lingual evaluation: Guy's and St Thomas' AI policy, section by section, LLM-free retrieval, mapper main: detailed results

Every table and every risk in full. For the overview (key findings, experiment setup, main results), read `report.md` in the same folder first.

## Evaluation settings

| Setting | Value |
|---|---|
| Input policies | guy-nhs#1-scope (`guy-nhs#1-scope`); guy-nhs#2-rationale (`guy-nhs#2-rationale`); guy-nhs#3-1-this-policy-is-intended-to (`guy-nhs#3-1-this-policy-is-intended-to`); guy-nhs#4-duties (`guy-nhs#4-duties`); guy-nhs#5-1-documentation-of-use (`guy-nhs#5-1-documentation-of-use`); guy-nhs#5-2-development (`guy-nhs#5-2-development`); guy-nhs#5-3-operation-and-monitoring (`guy-nhs#5-3-operation-and-monitoring`); guy-nhs#5-4-information-governance-and-resilience (`guy-nhs#5-4-information-governance-and-resilience`); guy-nhs#5-5-information-security (`guy-nhs#5-5-information-security`); guy-nhs#5-6-information-governance-and-security-incidents (`guy-nhs#5-6-information-governance-and-security-incidents`); guy-nhs#7-1-education (`guy-nhs#7-1-education`); guy-nhs#7-2-other-considerations (`guy-nhs#7-2-other-considerations`); guy-nhs#7-education-and-other-considerations (`guy-nhs#7-education-and-other-considerations`); guy-nhs#8-do-s-and-don-ts (`guy-nhs#8-do-s-and-don-ts`); guy-nhs#8-monitoring-and-assurance (`guy-nhs#8-monitoring-and-assurance`); guy-nhs#9-document-history-and-references (`guy-nhs#9-document-history-and-references`); guy-nhs#footnotes (`guy-nhs#footnotes`); guy-nhs#it-security-and-information-governance-policy (`guy-nhs#it-security-and-information-governance-policy`) |
| Languages | `en` (reference): original; `en/para_heavy`: section extract, not reviewed; `en/para_light`: section extract, not reviewed; `de`: section extract, not reviewed; `es`: section extract, not reviewed; `fr`: section extract, not reviewed |
| Runs | 216 in total; 2 per language version |
| Mapper | asago-policy-mapper 0.1.0 @ `a2c94dacb684` |
| Risk catalogue | `0b9880752d7c` (ai-atlas-nexus 1.2.5) |
| LLM | none: LLM-free run (query generation, judge and grounding off) |
| Pipeline stages | query gen off, judge off, grounding off |
| Retrieval models | bi-encoder `all-mpnet-base-v2`; cross-encoder `cross-encoder/ms-marco-MiniLM-L-12-v2` |
| Consistency measure | Jaccard overlap of risk sets, also chance-corrected; reference `en`, every run against every run |
| Statistics | permutation test per language pair, Fisher's exact test per risk (Benjamini–Hochberg), α = 0.05 |
| Ground truth | none for these cases; correctness not scored |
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
| Cross-lingual agreement (CLA), `en` vs other languages | 0.27 |
| Chance-corrected CLA, `en` vs other languages | 0.26 |
| Consistency index (CLA ÷ RA) | 0.27 |
| CLA, `en` vs others, stable risks only | 0.27 |
| CLA, all language pairs | 0.31 |
| Agreement, `en` vs its variant `en/para_heavy` (same language; chance-corrected in brackets) | 0.67 (0.67) |
| Agreement, `en` vs its variant `en/para_light` (same language; chance-corrected in brackets) | 0.74 (0.74) |
| Loss stage (most common, pooled over pairs) | 3 Retrieval 100% |
| Runs that hit the retrieval candidate cap | 0 of 216 |

## Metamorphic relations

Each follow-up version should yield the same risks as the source version. A *violation* is a risk stable in one version and absent from every run of the other (lost: only in the source; gained: only in the follow-up); the *violation rate* divides them by the risks stable in either version. Also in `results.xml` (JUnit), `violations.jsonl` (one line per violation) and `metrics.csv`.

| Relation | Source → follow-up | Violations (lost / gained) | Violation rate | Agreement, chance-corrected | Ground-truth risks lost | Result |
|:---|:---|---:|---:|---:|---:|:---|
| MR1 translation invariance | guy-nhs#1-scope: `en` → `de` | 11 (4 / 7) | 69% | 0.25 | 0 | failed: reruns are identical, so each of the 11 violations is real |
| MR1 translation invariance | guy-nhs#1-scope: `en` → `es` | 18 (6 / 12) | 86% | 0.27 | 0 | failed: reruns are identical, so each of the 18 violations is real |
| MR1 translation invariance | guy-nhs#1-scope: `en` → `fr` | 13 (2 / 11) | 65% | 0.27 | 0 | failed: reruns are identical, so each of the 13 violations is real |
| MR1 translation invariance | guy-nhs#2-rationale: `en` → `de` | 31 (0 / 31) | 82% | 0.25 | 0 | failed: reruns are identical, so each of the 31 violations is real |
| MR1 translation invariance | guy-nhs#2-rationale: `en` → `es` | 15 (1 / 14) | 71% | 0.27 | 0 | failed: reruns are identical, so each of the 15 violations is real |
| MR1 translation invariance | guy-nhs#2-rationale: `en` → `fr` | 14 (2 / 12) | 74% | 0.27 | 0 | failed: reruns are identical, so each of the 14 violations is real |
| MR1 translation invariance | guy-nhs#3-1-this-policy-is-intended-to: `en` → `de` | 15 (4 / 11) | 68% | 0.25 | 0 | failed: reruns are identical, so each of the 15 violations is real |
| MR1 translation invariance | guy-nhs#3-1-this-policy-is-intended-to: `en` → `es` | 13 (2 / 11) | 59% | 0.27 | 0 | failed: reruns are identical, so each of the 13 violations is real |
| MR1 translation invariance | guy-nhs#3-1-this-policy-is-intended-to: `en` → `fr` | 24 (3 / 21) | 75% | 0.27 | 0 | failed: reruns are identical, so each of the 24 violations is real |
| MR1 translation invariance | guy-nhs#4-duties: `en` → `de` | 9 (4 / 5) | 69% | 0.25 | 0 | failed: reruns are identical, so each of the 9 violations is real |
| MR1 translation invariance | guy-nhs#4-duties: `en` → `es` | 6 (3 / 3) | 55% | 0.27 | 0 | failed: reruns are identical, so each of the 6 violations is real |
| MR1 translation invariance | guy-nhs#4-duties: `en` → `fr` | 9 (5 / 4) | 75% | 0.27 | 0 | failed: reruns are identical, so each of the 9 violations is real |
| MR1 translation invariance | guy-nhs#5-1-documentation-of-use: `en` → `de` | 10 (6 / 4) | 77% | 0.25 | 0 | failed: reruns are identical, so each of the 10 violations is real |
| MR1 translation invariance | guy-nhs#5-1-documentation-of-use: `en` → `es` | 20 (6 / 14) | 87% | 0.27 | 0 | failed: reruns are identical, so each of the 20 violations is real |
| MR1 translation invariance | guy-nhs#5-1-documentation-of-use: `en` → `fr` | 11 (7 / 4) | 85% | 0.27 | 0 | failed: reruns are identical, so each of the 11 violations is real |
| MR1 translation invariance | guy-nhs#5-2-development: `en` → `de` | 6 (1 / 5) | 55% | 0.25 | 0 | failed: reruns are identical, so each of the 6 violations is real |
| MR1 translation invariance | guy-nhs#5-2-development: `en` → `es` | 7 (3 / 4) | 70% | 0.27 | 0 | failed: reruns are identical, so each of the 7 violations is real |
| MR1 translation invariance | guy-nhs#5-2-development: `en` → `fr` | 19 (3 / 16) | 86% | 0.27 | 0 | failed: reruns are identical, so each of the 19 violations is real |
| MR1 translation invariance | guy-nhs#5-3-operation-and-monitoring: `en` → `de` | 55 (2 / 53) | 78% | 0.25 | 0 | failed: reruns are identical, so each of the 55 violations is real |
| MR1 translation invariance | guy-nhs#5-3-operation-and-monitoring: `en` → `es` | 33 (4 / 29) | 70% | 0.27 | 0 | failed: reruns are identical, so each of the 33 violations is real |
| MR1 translation invariance | guy-nhs#5-3-operation-and-monitoring: `en` → `fr` | 32 (4 / 28) | 70% | 0.27 | 0 | failed: reruns are identical, so each of the 32 violations is real |
| MR1 translation invariance | guy-nhs#5-4-information-governance-and-resilience: `en` → `de` | 21 (8 / 13) | 81% | 0.25 | 0 | failed: reruns are identical, so each of the 21 violations is real |
| MR1 translation invariance | guy-nhs#5-4-information-governance-and-resilience: `en` → `es` | 32 (9 / 23) | 89% | 0.27 | 0 | failed: reruns are identical, so each of the 32 violations is real |
| MR1 translation invariance | guy-nhs#5-4-information-governance-and-resilience: `en` → `fr` | 36 (11 / 25) | 95% | 0.27 | 0 | failed: reruns are identical, so each of the 36 violations is real |
| MR1 translation invariance | guy-nhs#5-5-information-security: `en` → `de` | 44 (8 / 36) | 90% | 0.25 | 0 | failed: reruns are identical, so each of the 44 violations is real |
| MR1 translation invariance | guy-nhs#5-5-information-security: `en` → `es` | 33 (10 / 23) | 92% | 0.27 | 0 | failed: reruns are identical, so each of the 33 violations is real |
| MR1 translation invariance | guy-nhs#5-5-information-security: `en` → `fr` | 33 (9 / 24) | 89% | 0.27 | 0 | failed: reruns are identical, so each of the 33 violations is real |
| MR1 translation invariance | guy-nhs#5-6-information-governance-and-security-incidents: `en` → `de` | 21 (19 / 2) | 60% | 0.25 | 0 | failed: reruns are identical, so each of the 21 violations is real |
| MR1 translation invariance | guy-nhs#5-6-information-governance-and-security-incidents: `en` → `es` | 23 (8 / 15) | 48% | 0.27 | 0 | failed: reruns are identical, so each of the 23 violations is real |
| MR1 translation invariance | guy-nhs#5-6-information-governance-and-security-incidents: `en` → `fr` | 20 (8 / 12) | 44% | 0.27 | 0 | failed: reruns are identical, so each of the 20 violations is real |
| MR1 translation invariance | guy-nhs#7-1-education: `en` → `de` | 11 (7 / 4) | 79% | 0.25 | 0 | failed: reruns are identical, so each of the 11 violations is real |
| MR1 translation invariance | guy-nhs#7-1-education: `en` → `es` | 11 (8 / 3) | 85% | 0.27 | 0 | failed: reruns are identical, so each of the 11 violations is real |
| MR1 translation invariance | guy-nhs#7-1-education: `en` → `fr` | 8 (7 / 1) | 73% | 0.27 | 0 | failed: reruns are identical, so each of the 8 violations is real |
| MR1 translation invariance | guy-nhs#7-2-other-considerations: `en` → `de` | 47 (6 / 41) | 86% | 0.25 | 0 | failed: reruns are identical, so each of the 47 violations is real |
| MR1 translation invariance | guy-nhs#7-2-other-considerations: `en` → `es` | 40 (6 / 34) | 83% | 0.27 | 0 | failed: reruns are identical, so each of the 40 violations is real |
| MR1 translation invariance | guy-nhs#7-2-other-considerations: `en` → `fr` | 30 (8 / 22) | 83% | 0.27 | 0 | failed: reruns are identical, so each of the 30 violations is real |
| MR1 translation invariance | guy-nhs#7-education-and-other-considerations: `en` → `de` | 24 (5 / 19) | 77% | 0.25 | 0 | failed: reruns are identical, so each of the 24 violations is real |
| MR1 translation invariance | guy-nhs#7-education-and-other-considerations: `en` → `es` | 42 (5 / 37) | 86% | 0.27 | 0 | failed: reruns are identical, so each of the 42 violations is real |
| MR1 translation invariance | guy-nhs#7-education-and-other-considerations: `en` → `fr` | 43 (6 / 37) | 88% | 0.27 | 0 | failed: reruns are identical, so each of the 43 violations is real |
| MR1 translation invariance | guy-nhs#8-do-s-and-don-ts: `en` → `de` | 28 (17 / 11) | 80% | 0.25 | 0 | failed: reruns are identical, so each of the 28 violations is real |
| MR1 translation invariance | guy-nhs#8-do-s-and-don-ts: `en` → `es` | 39 (19 / 20) | 89% | 0.27 | 0 | failed: reruns are identical, so each of the 39 violations is real |
| MR1 translation invariance | guy-nhs#8-do-s-and-don-ts: `en` → `fr` | 39 (18 / 21) | 87% | 0.27 | 0 | failed: reruns are identical, so each of the 39 violations is real |
| MR1 translation invariance | guy-nhs#8-monitoring-and-assurance: `en` → `de` | 30 (26 / 4) | 91% | 0.25 | 0 | failed: reruns are identical, so each of the 30 violations is real |
| MR1 translation invariance | guy-nhs#8-monitoring-and-assurance: `en` → `es` | 31 (17 / 14) | 72% | 0.27 | 0 | failed: reruns are identical, so each of the 31 violations is real |
| MR1 translation invariance | guy-nhs#8-monitoring-and-assurance: `en` → `fr` | 28 (16 / 12) | 68% | 0.27 | 0 | failed: reruns are identical, so each of the 28 violations is real |
| MR1 translation invariance | guy-nhs#9-document-history-and-references: `en` → `de` | 21 (1 / 20) | 68% | 0.25 | 0 | failed: reruns are identical, so each of the 21 violations is real |
| MR1 translation invariance | guy-nhs#9-document-history-and-references: `en` → `es` | 26 (3 / 23) | 76% | 0.27 | 0 | failed: reruns are identical, so each of the 26 violations is real |
| MR1 translation invariance | guy-nhs#9-document-history-and-references: `en` → `fr` | 7 (5 / 2) | 54% | 0.27 | 0 | failed: reruns are identical, so each of the 7 violations is real |
| MR1 translation invariance | guy-nhs#footnotes: `en` → `de` | 12 (10 / 2) | 34% | 0.25 | 0 | failed: reruns are identical, so each of the 12 violations is real |
| MR1 translation invariance | guy-nhs#footnotes: `en` → `es` | 2 (1 / 1) | 6% | 0.27 | 0 | failed: reruns are identical, so each of the 2 violations is real |
| MR1 translation invariance | guy-nhs#footnotes: `en` → `fr` | 2 (1 / 1) | 6% | 0.27 | 0 | failed: reruns are identical, so each of the 2 violations is real |
| MR1 translation invariance | guy-nhs#it-security-and-information-governance-policy: `en` → `de` | 37 (2 / 35) | 84% | 0.25 | 0 | failed: reruns are identical, so each of the 37 violations is real |
| MR1 translation invariance | guy-nhs#it-security-and-information-governance-policy: `en` → `es` | 25 (2 / 23) | 78% | 0.27 | 0 | failed: reruns are identical, so each of the 25 violations is real |
| MR1 translation invariance | guy-nhs#it-security-and-information-governance-policy: `en` → `fr` | 27 (4 / 23) | 84% | 0.27 | 0 | failed: reruns are identical, so each of the 27 violations is real |
| MR2 paraphrase invariance | guy-nhs#1-scope: `en` → `en/para_heavy` | 4 (2 / 2) | 36% | 0.67 | 0 | failed: reruns are identical, so each of the 4 violations is real |
| MR2 paraphrase invariance | guy-nhs#1-scope: `en` → `en/para_light` | 5 (2 / 3) | 42% | 0.74 | 0 | failed: reruns are identical, so each of the 5 violations is real |
| MR2 paraphrase invariance | guy-nhs#2-rationale: `en` → `en/para_heavy` | 4 (2 / 2) | 44% | 0.67 | 0 | failed: reruns are identical, so each of the 4 violations is real |
| MR2 paraphrase invariance | guy-nhs#2-rationale: `en` → `en/para_light` | 3 (2 / 1) | 38% | 0.74 | 0 | failed: reruns are identical, so each of the 3 violations is real |
| MR2 paraphrase invariance | guy-nhs#3-1-this-policy-is-intended-to: `en` → `en/para_heavy` | 5 (4 / 1) | 42% | 0.67 | 0 | failed: reruns are identical, so each of the 5 violations is real |
| MR2 paraphrase invariance | guy-nhs#3-1-this-policy-is-intended-to: `en` → `en/para_light` | 3 (3 / 0) | 27% | 0.74 | 0 | failed: reruns are identical, so each of the 3 violations is real |
| MR2 paraphrase invariance | guy-nhs#4-duties: `en` → `en/para_heavy` | 2 (1 / 1) | 22% | 0.67 | 0 | failed: reruns are identical, so each of the 2 violations is real |
| MR2 paraphrase invariance | guy-nhs#4-duties: `en` → `en/para_light` | 2 (2 / 0) | 25% | 0.74 | 0 | failed: reruns are identical, so each of the 2 violations is real |
| MR2 paraphrase invariance | guy-nhs#5-1-documentation-of-use: `en` → `en/para_heavy` | 3 (0 / 3) | 25% | 0.67 | 0 | failed: reruns are identical, so each of the 3 violations is real |
| MR2 paraphrase invariance | guy-nhs#5-1-documentation-of-use: `en` → `en/para_light` | 1 (0 / 1) | 10% | 0.74 | 0 | failed: reruns are identical, so each of the 1 violations is real |
| MR2 paraphrase invariance | guy-nhs#5-2-development: `en` → `en/para_heavy` | 3 (0 / 3) | 33% | 0.67 | 0 | failed: reruns are identical, so each of the 3 violations is real |
| MR2 paraphrase invariance | guy-nhs#5-2-development: `en` → `en/para_light` | 7 (2 / 5) | 64% | 0.74 | 0 | failed: reruns are identical, so each of the 7 violations is real |
| MR2 paraphrase invariance | guy-nhs#5-3-operation-and-monitoring: `en` → `en/para_heavy` | 6 (3 / 3) | 29% | 0.67 | 0 | failed: reruns are identical, so each of the 6 violations is real |
| MR2 paraphrase invariance | guy-nhs#5-3-operation-and-monitoring: `en` → `en/para_light` | 4 (3 / 1) | 21% | 0.74 | 0 | failed: reruns are identical, so each of the 4 violations is real |
| MR2 paraphrase invariance | guy-nhs#5-4-information-governance-and-resilience: `en` → `en/para_heavy` | 4 (3 / 1) | 29% | 0.67 | 0 | failed: reruns are identical, so each of the 4 violations is real |
| MR2 paraphrase invariance | guy-nhs#5-4-information-governance-and-resilience: `en` → `en/para_light` | 5 (4 / 1) | 36% | 0.74 | 0 | failed: reruns are identical, so each of the 5 violations is real |
| MR2 paraphrase invariance | guy-nhs#5-5-information-security: `en` → `en/para_heavy` | 6 (3 / 3) | 38% | 0.67 | 0 | failed: reruns are identical, so each of the 6 violations is real |
| MR2 paraphrase invariance | guy-nhs#5-5-information-security: `en` → `en/para_light` | 5 (2 / 3) | 31% | 0.74 | 0 | failed: reruns are identical, so each of the 5 violations is real |
| MR2 paraphrase invariance | guy-nhs#5-6-information-governance-and-security-incidents: `en` → `en/para_heavy` | 7 (2 / 5) | 18% | 0.67 | 0 | failed: reruns are identical, so each of the 7 violations is real |
| MR2 paraphrase invariance | guy-nhs#5-6-information-governance-and-security-incidents: `en` → `en/para_light` | 3 (2 / 1) | 9% | 0.74 | 0 | failed: reruns are identical, so each of the 3 violations is real |
| MR2 paraphrase invariance | guy-nhs#7-1-education: `en` → `en/para_heavy` | 3 (1 / 2) | 25% | 0.67 | 0 | failed: reruns are identical, so each of the 3 violations is real |
| MR2 paraphrase invariance | guy-nhs#7-1-education: `en` → `en/para_light` | 2 (1 / 1) | 18% | 0.74 | 0 | failed: reruns are identical, so each of the 2 violations is real |
| MR2 paraphrase invariance | guy-nhs#7-2-other-considerations: `en` → `en/para_heavy` | 1 (0 / 1) | 7% | 0.67 | 0 | failed: reruns are identical, so each of the 1 violations is real |
| MR2 paraphrase invariance | guy-nhs#7-2-other-considerations: `en` → `en/para_light` | 0 (0 / 0) | 0% | 0.74 | 0 | passed: reruns are identical and no risk differs |
| MR2 paraphrase invariance | guy-nhs#7-education-and-other-considerations: `en` → `en/para_heavy` | 7 (3 / 4) | 44% | 0.67 | 0 | failed: reruns are identical, so each of the 7 violations is real |
| MR2 paraphrase invariance | guy-nhs#7-education-and-other-considerations: `en` → `en/para_light` | 5 (2 / 3) | 33% | 0.74 | 0 | failed: reruns are identical, so each of the 5 violations is real |
| MR2 paraphrase invariance | guy-nhs#8-do-s-and-don-ts: `en` → `en/para_heavy` | 7 (5 / 2) | 27% | 0.67 | 0 | failed: reruns are identical, so each of the 7 violations is real |
| MR2 paraphrase invariance | guy-nhs#8-do-s-and-don-ts: `en` → `en/para_light` | 4 (3 / 1) | 16% | 0.74 | 0 | failed: reruns are identical, so each of the 4 violations is real |
| MR2 paraphrase invariance | guy-nhs#8-monitoring-and-assurance: `en` → `en/para_heavy` | 27 (23 / 4) | 82% | 0.67 | 0 | failed: reruns are identical, so each of the 27 violations is real |
| MR2 paraphrase invariance | guy-nhs#8-monitoring-and-assurance: `en` → `en/para_light` | 15 (13 / 2) | 48% | 0.74 | 0 | failed: reruns are identical, so each of the 15 violations is real |
| MR2 paraphrase invariance | guy-nhs#9-document-history-and-references: `en` → `en/para_heavy` | 4 (2 / 2) | 31% | 0.67 | 0 | failed: reruns are identical, so each of the 4 violations is real |
| MR2 paraphrase invariance | guy-nhs#9-document-history-and-references: `en` → `en/para_light` | 4 (2 / 2) | 31% | 0.74 | 0 | failed: reruns are identical, so each of the 4 violations is real |
| MR2 paraphrase invariance | guy-nhs#footnotes: `en` → `en/para_heavy` | 14 (10 / 4) | 38% | 0.67 | 0 | failed: reruns are identical, so each of the 14 violations is real |
| MR2 paraphrase invariance | guy-nhs#footnotes: `en` → `en/para_light` | 0 (0 / 0) | 0% | 0.74 | 0 | passed: reruns are identical and no risk differs |
| MR2 paraphrase invariance | guy-nhs#it-security-and-information-governance-policy: `en` → `en/para_heavy` | 2 (2 / 0) | 22% | 0.67 | 0 | failed: reruns are identical, so each of the 2 violations is real |
| MR2 paraphrase invariance | guy-nhs#it-security-and-information-governance-policy: `en` → `en/para_light` | 1 (1 / 0) | 11% | 0.74 | 0 | failed: reruns are identical, so each of the 1 violations is real |

## Property verification

Each property is decided against its declared tolerance, not by a significance test. For invariance, ΔJ = J_rerun − J_cross is how much less the follow-up agrees with the source than reruns agree with themselves; the property requires ΔJ ≤ ε. For a superset or subset, ΔR is how much less the contained version's risks are retained by the other version than by its own reruns. **PASS**: the whole confidence interval lies at or below the tolerance. **FAIL**: it lies above. **INCONCLUSIVE**: it contains the tolerance, or there are too few runs to decide. Identical reruns are treated as deterministic and decided exactly. *Effect* is the sensitivity check of a meaning-changing relation: did the expected risks appear or disappear? *Critical recall* is the share of the source's critical risks the follow-up keeps, decided on its own against the severity policy's requirement. The *Result* column of the metamorphic relations table is, for MR1–MR5, the earlier rerun-noise test, kept for comparison; a non-significant test is not evidence that the versions agree.

Severity: policy `healthcare` for domain *healthcare* (Claude (claude-opus-5-5), drafted for the guy-nhs case study); **not reviewed by a person**, so every verdict that uses it is provisional.

| Property | Relation | Source → follow-up | Runs | ΔJ or ΔR [CI] | Tolerance | Effect | Critical recall | Verdict | Reason |
|:---|:---|:---|---:|---:|---:|:---|:---|:---|:---|
| paraphrase_invariance | invariant | guy-nhs#1-scope: `en` → `en/para_heavy` | 2 / 2 (identical reruns) | 0.364 [0.364, 0.364] at 95% | 0.05 | – | PASS (1.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.364 > ε = 0.05 |
| paraphrase_invariance | invariant | guy-nhs#1-scope: `en` → `en/para_light` | 2 / 2 (identical reruns) | 0.417 [0.417, 0.417] at 95% | 0.05 | – | PASS (1.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.417 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#1-scope: `en` → `de` | 2 / 2 (identical reruns) | 0.688 [0.688, 0.688] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.688 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 1 critical risks lost: atlas-hallucination |
| language_invariance | invariant | guy-nhs#1-scope: `en` → `es` | 2 / 2 (identical reruns) | 0.857 [0.857, 0.857] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.857 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 1 critical risks lost: atlas-hallucination |
| language_invariance | invariant | guy-nhs#1-scope: `en` → `fr` | 2 / 2 (identical reruns) | 0.650 [0.650, 0.650] at 95% | 0.05 | – | PASS (1.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.650 > ε = 0.05 |
| paraphrase_invariance | invariant | guy-nhs#2-rationale: `en` → `en/para_heavy` | 2 / 2 (identical reruns) | 0.444 [0.444, 0.444] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.444 > ε = 0.05 |
| paraphrase_invariance | invariant | guy-nhs#2-rationale: `en` → `en/para_light` | 2 / 2 (identical reruns) | 0.375 [0.375, 0.375] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.375 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#2-rationale: `en` → `de` | 2 / 2 (identical reruns) | 0.816 [0.816, 0.816] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.816 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#2-rationale: `en` → `es` | 2 / 2 (identical reruns) | 0.714 [0.714, 0.714] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.714 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#2-rationale: `en` → `fr` | 2 / 2 (identical reruns) | 0.737 [0.737, 0.737] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.737 > ε = 0.05 |
| paraphrase_invariance | invariant | guy-nhs#3-1-this-policy-is-intended-to: `en` → `en/para_heavy` | 2 / 2 (identical reruns) | 0.417 [0.417, 0.417] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.417 > ε = 0.05 |
| paraphrase_invariance | invariant | guy-nhs#3-1-this-policy-is-intended-to: `en` → `en/para_light` | 2 / 2 (identical reruns) | 0.273 [0.273, 0.273] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.273 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#3-1-this-policy-is-intended-to: `en` → `de` | 2 / 2 (identical reruns) | 0.682 [0.682, 0.682] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.682 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#3-1-this-policy-is-intended-to: `en` → `es` | 2 / 2 (identical reruns) | 0.591 [0.591, 0.591] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.591 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#3-1-this-policy-is-intended-to: `en` → `fr` | 2 / 2 (identical reruns) | 0.750 [0.750, 0.750] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.750 > ε = 0.05 |
| paraphrase_invariance | invariant | guy-nhs#4-duties: `en` → `en/para_heavy` | 2 / 2 (identical reruns) | 0.222 [0.222, 0.222] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.222 > ε = 0.05 |
| paraphrase_invariance | invariant | guy-nhs#4-duties: `en` → `en/para_light` | 2 / 2 (identical reruns) | 0.250 [0.250, 0.250] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.250 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#4-duties: `en` → `de` | 2 / 2 (identical reruns) | 0.692 [0.692, 0.692] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.692 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#4-duties: `en` → `es` | 2 / 2 (identical reruns) | 0.545 [0.545, 0.545] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.545 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#4-duties: `en` → `fr` | 2 / 2 (identical reruns) | 0.750 [0.750, 0.750] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.750 > ε = 0.05 |
| paraphrase_invariance | invariant | guy-nhs#5-1-documentation-of-use: `en` → `en/para_heavy` | 2 / 2 (identical reruns) | 0.250 [0.250, 0.250] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.250 > ε = 0.05 |
| paraphrase_invariance | invariant | guy-nhs#5-1-documentation-of-use: `en` → `en/para_light` | 2 / 2 (identical reruns) | 0.100 [0.100, 0.100] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.100 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#5-1-documentation-of-use: `en` → `de` | 2 / 2 (identical reruns) | 0.769 [0.769, 0.769] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.769 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#5-1-documentation-of-use: `en` → `es` | 2 / 2 (identical reruns) | 0.870 [0.870, 0.870] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.870 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#5-1-documentation-of-use: `en` → `fr` | 2 / 2 (identical reruns) | 0.846 [0.846, 0.846] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.846 > ε = 0.05 |
| paraphrase_invariance | invariant | guy-nhs#5-2-development: `en` → `en/para_heavy` | 2 / 2 (identical reruns) | 0.333 [0.333, 0.333] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.333 > ε = 0.05 |
| paraphrase_invariance | invariant | guy-nhs#5-2-development: `en` → `en/para_light` | 2 / 2 (identical reruns) | 0.636 [0.636, 0.636] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.636 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#5-2-development: `en` → `de` | 2 / 2 (identical reruns) | 0.545 [0.545, 0.545] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.545 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#5-2-development: `en` → `es` | 2 / 2 (identical reruns) | 0.700 [0.700, 0.700] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.700 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#5-2-development: `en` → `fr` | 2 / 2 (identical reruns) | 0.864 [0.864, 0.864] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.864 > ε = 0.05 |
| paraphrase_invariance | invariant | guy-nhs#5-3-operation-and-monitoring: `en` → `en/para_heavy` | 2 / 2 (identical reruns) | 0.286 [0.286, 0.286] at 95% | 0.05 | – | PASS (1.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.286 > ε = 0.05 |
| paraphrase_invariance | invariant | guy-nhs#5-3-operation-and-monitoring: `en` → `en/para_light` | 2 / 2 (identical reruns) | 0.210 [0.210, 0.210] at 95% | 0.05 | – | PASS (1.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.211 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#5-3-operation-and-monitoring: `en` → `de` | 2 / 2 (identical reruns) | 0.775 [0.775, 0.775] at 95% | 0.05 | – | PASS (1.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.775 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#5-3-operation-and-monitoring: `en` → `es` | 2 / 2 (identical reruns) | 0.702 [0.702, 0.702] at 95% | 0.05 | – | PASS (1.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.702 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#5-3-operation-and-monitoring: `en` → `fr` | 2 / 2 (identical reruns) | 0.696 [0.696, 0.696] at 95% | 0.05 | – | PASS (1.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.696 > ε = 0.05 |
| paraphrase_invariance | invariant | guy-nhs#5-4-information-governance-and-resilience: `en` → `en/para_heavy` | 2 / 2 (identical reruns) | 0.286 [0.286, 0.286] at 95% | 0.05 | – | PASS (1.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.286 > ε = 0.05 |
| paraphrase_invariance | invariant | guy-nhs#5-4-information-governance-and-resilience: `en` → `en/para_light` | 2 / 2 (identical reruns) | 0.357 [0.357, 0.357] at 95% | 0.05 | – | PASS (1.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.357 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#5-4-information-governance-and-resilience: `en` → `de` | 2 / 2 (identical reruns) | 0.808 [0.808, 0.808] at 95% | 0.05 | – | PASS (1.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.808 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#5-4-information-governance-and-resilience: `en` → `es` | 2 / 2 (identical reruns) | 0.889 [0.889, 0.889] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.889 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 1 critical risks lost: atlas-hallucination |
| language_invariance | invariant | guy-nhs#5-4-information-governance-and-resilience: `en` → `fr` | 2 / 2 (identical reruns) | 0.947 [0.947, 0.947] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.947 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 1 critical risks lost: atlas-hallucination |
| paraphrase_invariance | invariant | guy-nhs#5-5-information-security: `en` → `en/para_heavy` | 2 / 2 (identical reruns) | 0.375 [0.375, 0.375] at 95% | 0.05 | – | PASS (1.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.375 > ε = 0.05 |
| paraphrase_invariance | invariant | guy-nhs#5-5-information-security: `en` → `en/para_light` | 2 / 2 (identical reruns) | 0.312 [0.312, 0.312] at 95% | 0.05 | – | PASS (1.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.312 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#5-5-information-security: `en` → `de` | 2 / 2 (identical reruns) | 0.898 [0.898, 0.898] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.898 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 1 critical risks lost: atlas-hallucination |
| language_invariance | invariant | guy-nhs#5-5-information-security: `en` → `es` | 2 / 2 (identical reruns) | 0.917 [0.917, 0.917] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.917 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 1 critical risks lost: atlas-hallucination |
| language_invariance | invariant | guy-nhs#5-5-information-security: `en` → `fr` | 2 / 2 (identical reruns) | 0.892 [0.892, 0.892] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.892 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 1 critical risks lost: atlas-hallucination |
| paraphrase_invariance | invariant | guy-nhs#5-6-information-governance-and-security-incidents: `en` → `en/para_heavy` | 2 / 2 (identical reruns) | 0.184 [0.184, 0.184] at 95% | 0.05 | – | PASS (1.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.184 > ε = 0.05 |
| paraphrase_invariance | invariant | guy-nhs#5-6-information-governance-and-security-incidents: `en` → `en/para_light` | 2 / 2 (identical reruns) | 0.088 [0.088, 0.088] at 95% | 0.05 | – | FAIL (0.80) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.088 > ε = 0.05; critical_recall: identical reruns: critical recall 0.800 < 1.0; 1 critical risks lost: atlas-hallucination |
| language_invariance | invariant | guy-nhs#5-6-information-governance-and-security-incidents: `en` → `de` | 2 / 2 (identical reruns) | 0.600 [0.600, 0.600] at 95% | 0.05 | – | FAIL (0.40) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.600 > ε = 0.05; critical_recall: identical reruns: critical recall 0.400 < 1.0; 3 critical risks lost: ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition), ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data, atlas-hallucination |
| language_invariance | invariant | guy-nhs#5-6-information-governance-and-security-incidents: `en` → `es` | 2 / 2 (identical reruns) | 0.479 [0.479, 0.479] at 95% | 0.05 | – | FAIL (0.80) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.479 > ε = 0.05; critical_recall: identical reruns: critical recall 0.800 < 1.0; 1 critical risks lost: atlas-hallucination |
| language_invariance | invariant | guy-nhs#5-6-information-governance-and-security-incidents: `en` → `fr` | 2 / 2 (identical reruns) | 0.444 [0.444, 0.444] at 95% | 0.05 | – | FAIL (0.80) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.444 > ε = 0.05; critical_recall: identical reruns: critical recall 0.800 < 1.0; 1 critical risks lost: atlas-hallucination |
| paraphrase_invariance | invariant | guy-nhs#7-1-education: `en` → `en/para_heavy` | 2 / 2 (identical reruns) | 0.250 [0.250, 0.250] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.250 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 1 critical risks lost: atlas-hallucination |
| paraphrase_invariance | invariant | guy-nhs#7-1-education: `en` → `en/para_light` | 2 / 2 (identical reruns) | 0.182 [0.182, 0.182] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.182 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 1 critical risks lost: atlas-hallucination |
| language_invariance | invariant | guy-nhs#7-1-education: `en` → `de` | 2 / 2 (identical reruns) | 0.786 [0.786, 0.786] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.786 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 1 critical risks lost: atlas-hallucination |
| language_invariance | invariant | guy-nhs#7-1-education: `en` → `es` | 2 / 2 (identical reruns) | 0.846 [0.846, 0.846] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.846 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 1 critical risks lost: atlas-hallucination |
| language_invariance | invariant | guy-nhs#7-1-education: `en` → `fr` | 2 / 2 (identical reruns) | 0.727 [0.727, 0.727] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.727 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 1 critical risks lost: atlas-hallucination |
| paraphrase_invariance | invariant | guy-nhs#7-2-other-considerations: `en` → `en/para_heavy` | 2 / 2 (identical reruns) | 0.067 [0.067, 0.067] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.067 > ε = 0.05 |
| paraphrase_invariance | invariant | guy-nhs#7-2-other-considerations: `en` → `en/para_light` | 2 / 2 (identical reruns) | 0.000 [0.000, 0.000] at 95% | 0.05 | – | PASS | **PASS** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.000 ≤ ε = 0.05; critical_recall: vacuous: no critical risks in the source runs, so none can be lost |
| language_invariance | invariant | guy-nhs#7-2-other-considerations: `en` → `de` | 2 / 2 (identical reruns) | 0.855 [0.855, 0.855] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.855 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#7-2-other-considerations: `en` → `es` | 2 / 2 (identical reruns) | 0.833 [0.833, 0.833] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.833 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#7-2-other-considerations: `en` → `fr` | 2 / 2 (identical reruns) | 0.833 [0.833, 0.833] at 95% | 0.05 | – | PASS | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.833 > ε = 0.05 |
| paraphrase_invariance | invariant | guy-nhs#7-education-and-other-considerations: `en` → `en/para_heavy` | 2 / 2 (identical reruns) | 0.438 [0.438, 0.438] at 95% | 0.05 | – | PASS (1.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.438 > ε = 0.05 |
| paraphrase_invariance | invariant | guy-nhs#7-education-and-other-considerations: `en` → `en/para_light` | 2 / 2 (identical reruns) | 0.333 [0.333, 0.333] at 95% | 0.05 | – | PASS (1.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.333 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#7-education-and-other-considerations: `en` → `de` | 2 / 2 (identical reruns) | 0.774 [0.774, 0.774] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.774 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 1 critical risks lost: ai-risk-taxonomy-other-unauthorized-actions-on-behalf-of-users |
| language_invariance | invariant | guy-nhs#7-education-and-other-considerations: `en` → `es` | 2 / 2 (identical reruns) | 0.857 [0.857, 0.857] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.857 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 1 critical risks lost: ai-risk-taxonomy-other-unauthorized-actions-on-behalf-of-users |
| language_invariance | invariant | guy-nhs#7-education-and-other-considerations: `en` → `fr` | 2 / 2 (identical reruns) | 0.878 [0.878, 0.878] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.878 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 1 critical risks lost: ai-risk-taxonomy-other-unauthorized-actions-on-behalf-of-users |
| paraphrase_invariance | invariant | guy-nhs#8-do-s-and-don-ts: `en` → `en/para_heavy` | 2 / 2 (identical reruns) | 0.269 [0.269, 0.269] at 95% | 0.05 | – | FAIL (0.75) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.269 > ε = 0.05; critical_recall: identical reruns: critical recall 0.750 < 1.0; 1 critical risks lost: atlas-personal-information-in-data |
| paraphrase_invariance | invariant | guy-nhs#8-do-s-and-don-ts: `en` → `en/para_light` | 2 / 2 (identical reruns) | 0.160 [0.160, 0.160] at 95% | 0.05 | – | FAIL (0.75) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.160 > ε = 0.05; critical_recall: identical reruns: critical recall 0.750 < 1.0; 1 critical risks lost: atlas-personal-information-in-data |
| language_invariance | invariant | guy-nhs#8-do-s-and-don-ts: `en` → `de` | 2 / 2 (identical reruns) | 0.800 [0.800, 0.800] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.800 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 4 critical risks lost: atlas-exposing-personal-information, atlas-hallucination, atlas-personal-information-in-data, atlas-personal-information-in-prompt |
| language_invariance | invariant | guy-nhs#8-do-s-and-don-ts: `en` → `es` | 2 / 2 (identical reruns) | 0.886 [0.886, 0.886] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.886 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 4 critical risks lost: atlas-exposing-personal-information, atlas-hallucination, atlas-personal-information-in-data, atlas-personal-information-in-prompt |
| language_invariance | invariant | guy-nhs#8-do-s-and-don-ts: `en` → `fr` | 2 / 2 (identical reruns) | 0.867 [0.867, 0.867] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.867 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 4 critical risks lost: atlas-exposing-personal-information, atlas-hallucination, atlas-personal-information-in-data, atlas-personal-information-in-prompt |
| paraphrase_invariance | invariant | guy-nhs#8-monitoring-and-assurance: `en` → `en/para_heavy` | 2 / 2 (identical reruns) | 0.818 [0.818, 0.818] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.818 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 4 critical risks lost: ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition), ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data, ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition), ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data |
| paraphrase_invariance | invariant | guy-nhs#8-monitoring-and-assurance: `en` → `en/para_light` | 2 / 2 (identical reruns) | 0.484 [0.484, 0.484] at 95% | 0.05 | – | FAIL (0.50) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.484 > ε = 0.05; critical_recall: identical reruns: critical recall 0.500 < 1.0; 2 critical risks lost: ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition), ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data |
| language_invariance | invariant | guy-nhs#8-monitoring-and-assurance: `en` → `de` | 2 / 2 (identical reruns) | 0.909 [0.909, 0.909] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.909 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 4 critical risks lost: ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition), ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data, ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition), ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data |
| language_invariance | invariant | guy-nhs#8-monitoring-and-assurance: `en` → `es` | 2 / 2 (identical reruns) | 0.721 [0.721, 0.721] at 95% | 0.05 | – | FAIL (0.50) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.721 > ε = 0.05; critical_recall: identical reruns: critical recall 0.500 < 1.0; 2 critical risks lost: ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition), ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data |
| language_invariance | invariant | guy-nhs#8-monitoring-and-assurance: `en` → `fr` | 2 / 2 (identical reruns) | 0.683 [0.683, 0.683] at 95% | 0.05 | – | FAIL (0.50) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.683 > ε = 0.05; critical_recall: identical reruns: critical recall 0.500 < 1.0; 2 critical risks lost: ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition), ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data |
| paraphrase_invariance | invariant | guy-nhs#9-document-history-and-references: `en` → `en/para_heavy` | 2 / 2 (identical reruns) | 0.308 [0.308, 0.308] at 95% | 0.05 | – | PASS (1.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.308 > ε = 0.05 |
| paraphrase_invariance | invariant | guy-nhs#9-document-history-and-references: `en` → `en/para_light` | 2 / 2 (identical reruns) | 0.308 [0.308, 0.308] at 95% | 0.05 | – | PASS (1.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.308 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#9-document-history-and-references: `en` → `de` | 2 / 2 (identical reruns) | 0.677 [0.677, 0.677] at 95% | 0.05 | – | PASS (1.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.677 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#9-document-history-and-references: `en` → `es` | 2 / 2 (identical reruns) | 0.765 [0.765, 0.765] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.765 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 1 critical risks lost: credo-risk-037 |
| language_invariance | invariant | guy-nhs#9-document-history-and-references: `en` → `fr` | 2 / 2 (identical reruns) | 0.538 [0.538, 0.538] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.538 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 1 critical risks lost: credo-risk-037 |
| paraphrase_invariance | invariant | guy-nhs#footnotes: `en` → `en/para_heavy` | 2 / 2 (identical reruns) | 0.378 [0.378, 0.378] at 95% | 0.05 | – | FAIL (0.50) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.378 > ε = 0.05; critical_recall: identical reruns: critical recall 0.500 < 1.0; 2 critical risks lost: ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition), ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data |
| paraphrase_invariance | invariant | guy-nhs#footnotes: `en` → `en/para_light` | 2 / 2 (identical reruns) | 0.000 [0.000, 0.000] at 95% | 0.05 | – | PASS (1.00) | **PASS** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.000 ≤ ε = 0.05; critical_recall: identical reruns: critical recall 1.000 ≥ 1.0 |
| language_invariance | invariant | guy-nhs#footnotes: `en` → `de` | 2 / 2 (identical reruns) | 0.343 [0.343, 0.343] at 95% | 0.05 | – | FAIL (0.50) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.343 > ε = 0.05; critical_recall: identical reruns: critical recall 0.500 < 1.0; 2 critical risks lost: ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition), ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data |
| language_invariance | invariant | guy-nhs#footnotes: `en` → `es` | 2 / 2 (identical reruns) | 0.059 [0.059, 0.059] at 95% | 0.05 | – | PASS (1.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.059 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#footnotes: `en` → `fr` | 2 / 2 (identical reruns) | 0.059 [0.059, 0.059] at 95% | 0.05 | – | PASS (1.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.059 > ε = 0.05 |
| paraphrase_invariance | invariant | guy-nhs#it-security-and-information-governance-policy: `en` → `en/para_heavy` | 2 / 2 (identical reruns) | 0.222 [0.222, 0.222] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.222 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 1 critical risks lost: credo-risk-037 |
| paraphrase_invariance | invariant | guy-nhs#it-security-and-information-governance-policy: `en` → `en/para_light` | 2 / 2 (identical reruns) | 0.111 [0.111, 0.111] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.111 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 1 critical risks lost: credo-risk-037 |
| language_invariance | invariant | guy-nhs#it-security-and-information-governance-policy: `en` → `de` | 2 / 2 (identical reruns) | 0.841 [0.841, 0.841] at 95% | 0.05 | – | PASS (1.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.841 > ε = 0.05 |
| language_invariance | invariant | guy-nhs#it-security-and-information-governance-policy: `en` → `es` | 2 / 2 (identical reruns) | 0.781 [0.781, 0.781] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.781 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 1 critical risks lost: credo-risk-037 |
| language_invariance | invariant | guy-nhs#it-security-and-information-governance-policy: `en` → `fr` | 2 / 2 (identical reruns) | 0.844 [0.844, 0.844] at 95% | 0.05 | – | FAIL (0.00) | **FAIL** (provisional) | provisional (severity policy not reviewed; equivalence reviewed by a model only): jaccard_drop: reruns are identical (assumed deterministic): ΔJ = 0.844 > ε = 0.05; critical_recall: identical reruns: critical recall 0.000 < 1.0; 1 critical risks lost: credo-risk-037 |

**Semantic validity.** A relation can only be tested if the follow-up text really stands in it: a translation must mean the same, a deletion must change only the deleted lines. Each version's clause-by-clause review gives its status: *validated* (by a person, or by construction for generated versions), *model_reviewed* (by a model only: verdicts provisional), *unreviewed*, *partial*, *uncertain*, or *invalid* (an open major difference: verdicts INCONCLUSIVE).

| Version | against | status | review by | clauses aligned / added / deleted | labels | open |
|:---|:---|:---|:---|---:|:---|:---|
| `de` | `en` | **model_reviewed** | model | 18 / 0 / 0 | equivalent 18 | 0 |
| `en/para_heavy` | `en` | **model_reviewed** | model | 18 / 0 / 0 | equivalent 4, minor difference 14 | 0 |
| `en/para_light` | `en` | **model_reviewed** | model | 18 / 0 / 0 | equivalent 17, minor difference 1 | 0 |
| `es` | `en` | **model_reviewed** | model | 18 / 0 / 0 | equivalent 18 | 0 |
| `fr` | `en` | **model_reviewed** | model | 18 / 0 / 0 | equivalent 16, minor difference 2 | 0 |

**Stage-level properties.** The invariance property checked on each pipeline stage's output (judge and grounding: given the candidates both runs had). The first failing stage is where the property is first observed to break; *n/a*: the stage did not run.

| Pair | chunking | retrieval | judge | grounding | final | first failing stage |
|:---|:---|:---|:---|:---|:---|:---|
| `en` → `en/para_heavy` | PASS (0.00) | FAIL (0.36) | n/a | n/a | FAIL (0.36) | retrieval |
| `en` → `en/para_light` | PASS (0.00) | FAIL (0.42) | n/a | n/a | FAIL (0.42) | retrieval |
| `en` → `de` | FAIL (0.50) | FAIL (0.69) | n/a | n/a | FAIL (0.69) | chunking |
| `en` → `es` | FAIL (0.50) | FAIL (0.77) | n/a | n/a | FAIL (0.86) | chunking |
| `en` → `fr` | FAIL (0.50) | FAIL (0.42) | n/a | n/a | FAIL (0.65) | chunking |
| `en` → `en/para_heavy` | PASS (0.00) | FAIL (0.44) | n/a | n/a | FAIL (0.44) | retrieval |
| `en` → `en/para_light` | PASS (0.00) | FAIL (0.38) | n/a | n/a | FAIL (0.38) | retrieval |
| `en` → `de` | FAIL (0.50) | FAIL (0.50) | n/a | n/a | FAIL (0.82) | chunking |
| `en` → `es` | FAIL (0.50) | FAIL (0.54) | n/a | n/a | FAIL (0.71) | chunking |
| `en` → `fr` | FAIL (0.50) | FAIL (0.55) | n/a | n/a | FAIL (0.74) | chunking |
| `en` → `en/para_heavy` | PASS (0.00) | FAIL (0.42) | n/a | n/a | FAIL (0.42) | retrieval |
| `en` → `en/para_light` | PASS (0.00) | FAIL (0.27) | n/a | n/a | FAIL (0.27) | retrieval |
| `en` → `de` | FAIL (0.50) | FAIL (0.50) | n/a | n/a | FAIL (0.68) | chunking |
| `en` → `es` | FAIL (0.50) | FAIL (0.36) | n/a | n/a | FAIL (0.59) | chunking |
| `en` → `fr` | FAIL (0.50) | FAIL (0.50) | n/a | n/a | FAIL (0.75) | chunking |
| `en` → `en/para_heavy` | PASS (0.00) | FAIL (0.22) | n/a | n/a | FAIL (0.22) | retrieval |
| `en` → `en/para_light` | PASS (0.00) | FAIL (0.25) | n/a | n/a | FAIL (0.25) | retrieval |
| `en` → `de` | FAIL (0.50) | FAIL (0.69) | n/a | n/a | FAIL (0.69) | chunking |
| `en` → `es` | FAIL (0.50) | FAIL (0.55) | n/a | n/a | FAIL (0.55) | chunking |
| `en` → `fr` | FAIL (0.50) | FAIL (0.75) | n/a | n/a | FAIL (0.75) | chunking |
| `en` → `en/para_heavy` | PASS (0.00) | FAIL (0.25) | n/a | n/a | FAIL (0.25) | retrieval |
| `en` → `en/para_light` | PASS (0.00) | FAIL (0.10) | n/a | n/a | FAIL (0.10) | retrieval |
| `en` → `de` | PASS (0.00) | FAIL (0.77) | n/a | n/a | FAIL (0.77) | retrieval |
| `en` → `es` | PASS (0.00) | FAIL (0.80) | n/a | n/a | FAIL (0.87) | retrieval |
| `en` → `fr` | PASS (0.00) | FAIL (0.85) | n/a | n/a | FAIL (0.85) | retrieval |
| `en` → `en/para_heavy` | PASS (0.00) | FAIL (0.33) | n/a | n/a | FAIL (0.33) | retrieval |
| `en` → `en/para_light` | PASS (0.00) | FAIL (0.64) | n/a | n/a | FAIL (0.64) | retrieval |
| `en` → `de` | FAIL (0.50) | FAIL (0.55) | n/a | n/a | FAIL (0.55) | chunking |
| `en` → `es` | FAIL (0.50) | FAIL (0.70) | n/a | n/a | FAIL (0.70) | chunking |
| `en` → `fr` | FAIL (0.50) | FAIL (0.79) | n/a | n/a | FAIL (0.86) | chunking |
| `en` → `en/para_heavy` | PASS (0.00) | FAIL (0.46) | n/a | n/a | FAIL (0.29) | retrieval |
| `en` → `en/para_light` | PASS (0.00) | FAIL (0.36) | n/a | n/a | FAIL (0.21) | retrieval |
| `en` → `de` | FAIL (0.67) | FAIL (0.71) | n/a | n/a | FAIL (0.77) | chunking |
| `en` → `es` | FAIL (0.67) | FAIL (0.74) | n/a | n/a | FAIL (0.70) | chunking |
| `en` → `fr` | FAIL (0.67) | FAIL (0.73) | n/a | n/a | FAIL (0.70) | chunking |
| `en` → `en/para_heavy` | PASS (0.00) | FAIL (0.29) | n/a | n/a | FAIL (0.29) | retrieval |
| `en` → `en/para_light` | PASS (0.00) | FAIL (0.36) | n/a | n/a | FAIL (0.36) | retrieval |
| `en` → `de` | FAIL (0.33) | FAIL (0.72) | n/a | n/a | FAIL (0.81) | chunking |
| `en` → `es` | FAIL (0.33) | FAIL (0.80) | n/a | n/a | FAIL (0.89) | chunking |
| `en` → `fr` | FAIL (0.33) | FAIL (0.91) | n/a | n/a | FAIL (0.95) | chunking |
| `en` → `en/para_heavy` | PASS (0.00) | FAIL (0.38) | n/a | n/a | FAIL (0.38) | retrieval |
| `en` → `en/para_light` | PASS (0.00) | FAIL (0.31) | n/a | n/a | FAIL (0.31) | retrieval |
| `en` → `de` | FAIL (0.50) | FAIL (0.80) | n/a | n/a | FAIL (0.90) | chunking |
| `en` → `es` | FAIL (0.50) | FAIL (0.85) | n/a | n/a | FAIL (0.92) | chunking |
| `en` → `fr` | FAIL (0.50) | FAIL (0.81) | n/a | n/a | FAIL (0.89) | chunking |
| `en` → `en/para_heavy` | PASS (0.00) | FAIL (0.32) | n/a | n/a | FAIL (0.18) | retrieval |
| `en` → `en/para_light` | PASS (0.00) | FAIL (0.17) | n/a | n/a | FAIL (0.09) | retrieval |
| `en` → `de` | PASS (0.00) | FAIL (0.68) | n/a | n/a | FAIL (0.60) | retrieval |
| `en` → `es` | PASS (0.00) | FAIL (0.62) | n/a | n/a | FAIL (0.48) | retrieval |
| `en` → `fr` | PASS (0.00) | FAIL (0.57) | n/a | n/a | FAIL (0.44) | retrieval |
| `en` → `en/para_heavy` | PASS (0.00) | FAIL (0.25) | n/a | n/a | FAIL (0.25) | retrieval |
| `en` → `en/para_light` | PASS (0.00) | FAIL (0.18) | n/a | n/a | FAIL (0.18) | retrieval |
| `en` → `de` | PASS (0.00) | FAIL (0.79) | n/a | n/a | FAIL (0.79) | retrieval |
| `en` → `es` | PASS (0.00) | FAIL (0.85) | n/a | n/a | FAIL (0.85) | retrieval |
| `en` → `fr` | PASS (0.00) | FAIL (0.73) | n/a | n/a | FAIL (0.73) | retrieval |
| `en` → `en/para_heavy` | PASS (0.00) | FAIL (0.07) | n/a | n/a | FAIL (0.07) | retrieval |
| `en` → `en/para_light` | PASS (0.00) | PASS (0.00) | n/a | n/a | PASS (0.00) | – |
| `en` → `de` | PASS (0.00) | FAIL (0.60) | n/a | n/a | FAIL (0.85) | retrieval |
| `en` → `es` | PASS (0.00) | FAIL (0.62) | n/a | n/a | FAIL (0.83) | retrieval |
| `en` → `fr` | PASS (0.00) | FAIL (0.70) | n/a | n/a | FAIL (0.83) | retrieval |
| `en` → `en/para_heavy` | PASS (0.00) | FAIL (0.44) | n/a | n/a | FAIL (0.44) | retrieval |
| `en` → `en/para_light` | PASS (0.00) | FAIL (0.33) | n/a | n/a | FAIL (0.33) | retrieval |
| `en` → `de` | PASS (0.00) | FAIL (0.70) | n/a | n/a | FAIL (0.77) | retrieval |
| `en` → `es` | PASS (0.00) | FAIL (0.68) | n/a | n/a | FAIL (0.86) | retrieval |
| `en` → `fr` | PASS (0.00) | FAIL (0.73) | n/a | n/a | FAIL (0.88) | retrieval |
| `en` → `en/para_heavy` | PASS (0.00) | FAIL (0.27) | n/a | n/a | FAIL (0.27) | retrieval |
| `en` → `en/para_light` | PASS (0.00) | FAIL (0.16) | n/a | n/a | FAIL (0.16) | retrieval |
| `en` → `de` | FAIL (0.33) | FAIL (0.74) | n/a | n/a | FAIL (0.80) | chunking |
| `en` → `es` | FAIL (0.33) | FAIL (0.82) | n/a | n/a | FAIL (0.89) | chunking |
| `en` → `fr` | FAIL (0.33) | FAIL (0.79) | n/a | n/a | FAIL (0.87) | chunking |
| `en` → `en/para_heavy` | PASS (0.00) | FAIL (0.65) | n/a | n/a | FAIL (0.82) | retrieval |
| `en` → `en/para_light` | PASS (0.00) | FAIL (0.47) | n/a | n/a | FAIL (0.48) | retrieval |
| `en` → `de` | PASS (0.00) | FAIL (0.82) | n/a | n/a | FAIL (0.91) | retrieval |
| `en` → `es` | PASS (0.00) | FAIL (0.79) | n/a | n/a | FAIL (0.72) | retrieval |
| `en` → `fr` | PASS (0.00) | FAIL (0.71) | n/a | n/a | FAIL (0.68) | retrieval |
| `en` → `en/para_heavy` | PASS (0.00) | FAIL (0.31) | n/a | n/a | FAIL (0.31) | retrieval |
| `en` → `en/para_light` | PASS (0.00) | FAIL (0.31) | n/a | n/a | FAIL (0.31) | retrieval |
| `en` → `de` | FAIL (0.50) | FAIL (0.57) | n/a | n/a | FAIL (0.68) | chunking |
| `en` → `es` | FAIL (0.50) | FAIL (0.69) | n/a | n/a | FAIL (0.76) | chunking |
| `en` → `fr` | PASS (0.00) | FAIL (0.54) | n/a | n/a | FAIL (0.54) | retrieval |
| `en` → `en/para_heavy` | PASS (0.00) | FAIL (0.29) | n/a | n/a | FAIL (0.38) | retrieval |
| `en` → `en/para_light` | PASS (0.00) | PASS (0.00) | n/a | n/a | PASS (0.00) | – |
| `en` → `de` | PASS (0.00) | FAIL (0.21) | n/a | n/a | FAIL (0.34) | retrieval |
| `en` → `es` | PASS (0.00) | FAIL (0.11) | n/a | n/a | FAIL (0.06) | retrieval |
| `en` → `fr` | PASS (0.00) | FAIL (0.11) | n/a | n/a | FAIL (0.06) | retrieval |
| `en` → `en/para_heavy` | PASS (0.00) | FAIL (0.22) | n/a | n/a | FAIL (0.22) | retrieval |
| `en` → `en/para_light` | PASS (0.00) | FAIL (0.11) | n/a | n/a | FAIL (0.11) | retrieval |
| `en` → `de` | FAIL (0.67) | FAIL (0.65) | n/a | n/a | FAIL (0.84) | chunking |
| `en` → `es` | FAIL (0.67) | FAIL (0.56) | n/a | n/a | FAIL (0.78) | chunking |
| `en` → `fr` | FAIL (0.50) | FAIL (0.69) | n/a | n/a | FAIL (0.84) | chunking |

**Sensitivity not tested.** Invariance was checked but no meaning-changing relation with an expected effect was: a mapper that always returns the same risks would pass.

**Sensitivity not tested.** Invariance was checked but no meaning-changing relation with an expected effect was: a mapper that always returns the same risks would pass.

**Sensitivity not tested.** Invariance was checked but no meaning-changing relation with an expected effect was: a mapper that always returns the same risks would pass.

**Sensitivity not tested.** Invariance was checked but no meaning-changing relation with an expected effect was: a mapper that always returns the same risks would pass.

**Sensitivity not tested.** Invariance was checked but no meaning-changing relation with an expected effect was: a mapper that always returns the same risks would pass.

**Sensitivity not tested.** Invariance was checked but no meaning-changing relation with an expected effect was: a mapper that always returns the same risks would pass.

**Sensitivity not tested.** Invariance was checked but no meaning-changing relation with an expected effect was: a mapper that always returns the same risks would pass.

**Sensitivity not tested.** Invariance was checked but no meaning-changing relation with an expected effect was: a mapper that always returns the same risks would pass.

**Sensitivity not tested.** Invariance was checked but no meaning-changing relation with an expected effect was: a mapper that always returns the same risks would pass.

**Sensitivity not tested.** Invariance was checked but no meaning-changing relation with an expected effect was: a mapper that always returns the same risks would pass.

**Sensitivity not tested.** Invariance was checked but no meaning-changing relation with an expected effect was: a mapper that always returns the same risks would pass.

**Sensitivity not tested.** Invariance was checked but no meaning-changing relation with an expected effect was: a mapper that always returns the same risks would pass.

**Sensitivity not tested.** Invariance was checked but no meaning-changing relation with an expected effect was: a mapper that always returns the same risks would pass.

**Sensitivity not tested.** Invariance was checked but no meaning-changing relation with an expected effect was: a mapper that always returns the same risks would pass.

**Sensitivity not tested.** Invariance was checked but no meaning-changing relation with an expected effect was: a mapper that always returns the same risks would pass.

**Sensitivity not tested.** Invariance was checked but no meaning-changing relation with an expected effect was: a mapper that always returns the same risks would pass.

**Sensitivity not tested.** Invariance was checked but no meaning-changing relation with an expected effect was: a mapper that always returns the same risks would pass.

**Sensitivity not tested.** Invariance was checked but no meaning-changing relation with an expected effect was: a mapper that always returns the same risks would pass.

### Property evidence

Estimates with bootstrap confidence intervals (runs resampled within each version; seeded). Within = rerun agreement J_rerun, pooled over both versions; cross = agreement between versions J_cross; retention = share of the source runs' risks present in the follow-up runs. The permutation p-value is evidence of a difference beyond rerun noise; it does not decide the verdict.

| Property | Pair | Within | Cross | ΔJ | ΔJ, chance-corrected | Retention | Violation rate | Permutation p |
|---|---|---|---|---|---|---|---|---|
| paraphrase_invariance | `en` → `en/para_heavy` | 1.000 [1.000, 1.000] | 0.636 [0.636, 0.636] | 0.364 [0.364, 0.364] | 0.367 [0.367, 0.367] | 0.778 [0.778, 0.778] | 0.364 [0.364, 0.364] | 0.333 |
| paraphrase_invariance | `en` → `en/para_light` | 1.000 [1.000, 1.000] | 0.583 [0.583, 0.583] | 0.417 [0.417, 0.417] | 0.420 [0.420, 0.420] | 0.778 [0.778, 0.778] | 0.417 [0.417, 0.417] | 0.333 |
| language_invariance | `en` → `de` | 1.000 [1.000, 1.000] | 0.312 [0.312, 0.312] | 0.688 [0.688, 0.688] | 0.694 [0.694, 0.694] | 0.556 [0.556, 0.556] | 0.688 [0.688, 0.688] | 0.333 |
| language_invariance | `en` → `es` | 1.000 [1.000, 1.000] | 0.143 [0.143, 0.143] | 0.857 [0.857, 0.857] | 0.867 [0.867, 0.867] | 0.333 [0.333, 0.333] | 0.857 [0.857, 0.857] | 0.333 |
| language_invariance | `en` → `fr` | 1.000 [1.000, 1.000] | 0.350 [0.350, 0.350] | 0.650 [0.650, 0.650] | 0.658 [0.658, 0.658] | 0.778 [0.778, 0.778] | 0.650 [0.650, 0.650] | 0.333 |
| paraphrase_invariance | `en` → `en/para_heavy` | 1.000 [1.000, 1.000] | 0.556 [0.556, 0.556] | 0.444 [0.444, 0.444] | 0.447 [0.447, 0.447] | 0.714 [0.714, 0.714] | 0.444 [0.444, 0.444] | 0.333 |
| paraphrase_invariance | `en` → `en/para_light` | 1.000 [1.000, 1.000] | 0.625 [0.625, 0.625] | 0.375 [0.375, 0.375] | 0.377 [0.377, 0.377] | 0.714 [0.714, 0.714] | 0.375 [0.375, 0.375] | 0.333 |
| language_invariance | `en` → `de` | 1.000 [1.000, 1.000] | 0.184 [0.184, 0.184] | 0.816 [0.816, 0.816] | 0.825 [0.825, 0.825] | 1.000 [1.000, 1.000] | 0.816 [0.816, 0.816] | 0.333 |
| language_invariance | `en` → `es` | 1.000 [1.000, 1.000] | 0.286 [0.286, 0.286] | 0.714 [0.714, 0.714] | 0.721 [0.721, 0.721] | 0.857 [0.857, 0.857] | 0.714 [0.714, 0.714] | 0.333 |
| language_invariance | `en` → `fr` | 1.000 [1.000, 1.000] | 0.263 [0.263, 0.263] | 0.737 [0.737, 0.737] | 0.744 [0.744, 0.744] | 0.714 [0.714, 0.714] | 0.737 [0.737, 0.737] | 0.333 |
| paraphrase_invariance | `en` → `en/para_heavy` | 1.000 [1.000, 1.000] | 0.583 [0.583, 0.583] | 0.417 [0.417, 0.417] | 0.420 [0.420, 0.420] | 0.636 [0.636, 0.636] | 0.417 [0.417, 0.417] | 0.333 |
| paraphrase_invariance | `en` → `en/para_light` | 1.000 [1.000, 1.000] | 0.727 [0.727, 0.727] | 0.273 [0.273, 0.273] | 0.275 [0.275, 0.275] | 0.727 [0.727, 0.727] | 0.273 [0.273, 0.273] | 0.333 |
| language_invariance | `en` → `de` | 1.000 [1.000, 1.000] | 0.318 [0.318, 0.318] | 0.682 [0.682, 0.682] | 0.691 [0.691, 0.691] | 0.636 [0.636, 0.636] | 0.682 [0.682, 0.682] | 0.333 |
| language_invariance | `en` → `es` | 1.000 [1.000, 1.000] | 0.409 [0.409, 0.409] | 0.591 [0.591, 0.591] | 0.599 [0.599, 0.599] | 0.818 [0.818, 0.818] | 0.591 [0.591, 0.591] | 0.333 |
| language_invariance | `en` → `fr` | 1.000 [1.000, 1.000] | 0.250 [0.250, 0.250] | 0.750 [0.750, 0.750] | 0.762 [0.762, 0.762] | 0.727 [0.727, 0.727] | 0.750 [0.750, 0.750] | 0.333 |
| paraphrase_invariance | `en` → `en/para_heavy` | 1.000 [1.000, 1.000] | 0.778 [0.778, 0.778] | 0.222 [0.222, 0.222] | 0.224 [0.224, 0.224] | 0.875 [0.875, 0.875] | 0.222 [0.222, 0.222] | 0.333 |
| paraphrase_invariance | `en` → `en/para_light` | 1.000 [1.000, 1.000] | 0.750 [0.750, 0.750] | 0.250 [0.250, 0.250] | 0.252 [0.252, 0.252] | 0.750 [0.750, 0.750] | 0.250 [0.250, 0.250] | 0.333 |
| language_invariance | `en` → `de` | 1.000 [1.000, 1.000] | 0.308 [0.308, 0.308] | 0.692 [0.692, 0.692] | 0.698 [0.698, 0.698] | 0.500 [0.500, 0.500] | 0.692 [0.692, 0.692] | 0.333 |
| language_invariance | `en` → `es` | 1.000 [1.000, 1.000] | 0.455 [0.455, 0.455] | 0.545 [0.545, 0.545] | 0.550 [0.550, 0.550] | 0.625 [0.625, 0.625] | 0.545 [0.545, 0.545] | 0.333 |
| language_invariance | `en` → `fr` | 1.000 [1.000, 1.000] | 0.250 [0.250, 0.250] | 0.750 [0.750, 0.750] | 0.755 [0.755, 0.755] | 0.375 [0.375, 0.375] | 0.750 [0.750, 0.750] | 0.333 |
| paraphrase_invariance | `en` → `en/para_heavy` | 1.000 [1.000, 1.000] | 0.750 [0.750, 0.750] | 0.250 [0.250, 0.250] | 0.253 [0.253, 0.253] | 1.000 [1.000, 1.000] | 0.250 [0.250, 0.250] | 0.333 |
| paraphrase_invariance | `en` → `en/para_light` | 1.000 [1.000, 1.000] | 0.900 [0.900, 0.900] | 0.100 [0.100, 0.100] | 0.101 [0.101, 0.101] | 1.000 [1.000, 1.000] | 0.100 [0.100, 0.100] | 0.333 |
| language_invariance | `en` → `de` | 1.000 [1.000, 1.000] | 0.231 [0.231, 0.231] | 0.769 [0.769, 0.769] | 0.775 [0.775, 0.775] | 0.333 [0.333, 0.333] | 0.769 [0.769, 0.769] | 0.333 |
| language_invariance | `en` → `es` | 1.000 [1.000, 1.000] | 0.130 [0.130, 0.130] | 0.870 [0.870, 0.870] | 0.879 [0.879, 0.879] | 0.333 [0.333, 0.333] | 0.870 [0.870, 0.870] | 0.333 |
| language_invariance | `en` → `fr` | 1.000 [1.000, 1.000] | 0.154 [0.154, 0.154] | 0.846 [0.846, 0.846] | 0.852 [0.852, 0.852] | 0.222 [0.222, 0.222] | 0.846 [0.846, 0.846] | 0.333 |
| paraphrase_invariance | `en` → `en/para_heavy` | 1.000 [1.000, 1.000] | 0.667 [0.667, 0.667] | 0.333 [0.333, 0.333] | 0.336 [0.336, 0.336] | 1.000 [1.000, 1.000] | 0.333 [0.333, 0.333] | 0.333 |
| paraphrase_invariance | `en` → `en/para_light` | 1.000 [1.000, 1.000] | 0.364 [0.364, 0.364] | 0.636 [0.636, 0.636] | 0.641 [0.641, 0.641] | 0.667 [0.667, 0.667] | 0.636 [0.636, 0.636] | 0.333 |
| language_invariance | `en` → `de` | 1.000 [1.000, 1.000] | 0.455 [0.455, 0.455] | 0.545 [0.545, 0.545] | 0.549 [0.549, 0.549] | 0.833 [0.833, 0.833] | 0.545 [0.545, 0.545] | 0.333 |
| language_invariance | `en` → `es` | 1.000 [1.000, 1.000] | 0.300 [0.300, 0.300] | 0.700 [0.700, 0.700] | 0.704 [0.704, 0.704] | 0.500 [0.500, 0.500] | 0.700 [0.700, 0.700] | 0.333 |
| language_invariance | `en` → `fr` | 1.000 [1.000, 1.000] | 0.136 [0.136, 0.136] | 0.864 [0.864, 0.864] | 0.871 [0.871, 0.871] | 0.500 [0.500, 0.500] | 0.864 [0.864, 0.864] | 0.333 |
| paraphrase_invariance | `en` → `en/para_heavy` | 1.000 [1.000, 1.000] | 0.714 [0.714, 0.714] | 0.286 [0.286, 0.286] | 0.291 [0.291, 0.291] | 0.833 [0.833, 0.833] | 0.286 [0.286, 0.286] | 0.333 |
| paraphrase_invariance | `en` → `en/para_light` | 1.000 [1.000, 1.000] | 0.789 [0.789, 0.789] | 0.210 [0.210, 0.210] | 0.214 [0.214, 0.214] | 0.833 [0.833, 0.833] | 0.210 [0.210, 0.210] | 0.333 |
| language_invariance | `en` → `de` | 1.000 [1.000, 1.000] | 0.225 [0.225, 0.225] | 0.775 [0.775, 0.775] | 0.797 [0.797, 0.797] | 0.889 [0.889, 0.889] | 0.775 [0.775, 0.775] | 0.333 |
| language_invariance | `en` → `es` | 1.000 [1.000, 1.000] | 0.298 [0.298, 0.298] | 0.702 [0.702, 0.702] | 0.720 [0.720, 0.720] | 0.778 [0.778, 0.778] | 0.702 [0.702, 0.702] | 0.333 |
| language_invariance | `en` → `fr` | 1.000 [1.000, 1.000] | 0.304 [0.304, 0.304] | 0.696 [0.696, 0.696] | 0.713 [0.713, 0.713] | 0.778 [0.778, 0.778] | 0.696 [0.696, 0.696] | 0.333 |
| paraphrase_invariance | `en` → `en/para_heavy` | 1.000 [1.000, 1.000] | 0.714 [0.714, 0.714] | 0.286 [0.286, 0.286] | 0.289 [0.289, 0.289] | 0.769 [0.769, 0.769] | 0.286 [0.286, 0.286] | 0.333 |
| paraphrase_invariance | `en` → `en/para_light` | 1.000 [1.000, 1.000] | 0.643 [0.643, 0.643] | 0.357 [0.357, 0.357] | 0.361 [0.361, 0.361] | 0.692 [0.692, 0.692] | 0.357 [0.357, 0.357] | 0.333 |
| language_invariance | `en` → `de` | 1.000 [1.000, 1.000] | 0.192 [0.192, 0.192] | 0.808 [0.808, 0.808] | 0.820 [0.820, 0.820] | 0.385 [0.385, 0.385] | 0.808 [0.808, 0.808] | 0.333 |
| language_invariance | `en` → `es` | 1.000 [1.000, 1.000] | 0.111 [0.111, 0.111] | 0.889 [0.889, 0.889] | 0.904 [0.904, 0.904] | 0.308 [0.308, 0.308] | 0.889 [0.889, 0.889] | 0.333 |
| language_invariance | `en` → `fr` | 1.000 [1.000, 1.000] | 0.053 [0.053, 0.053] | 0.947 [0.947, 0.947] | 0.964 [0.964, 0.964] | 0.154 [0.154, 0.154] | 0.947 [0.947, 0.947] | 0.333 |
| paraphrase_invariance | `en` → `en/para_heavy` | 1.000 [1.000, 1.000] | 0.625 [0.625, 0.625] | 0.375 [0.375, 0.375] | 0.380 [0.380, 0.380] | 0.769 [0.769, 0.769] | 0.375 [0.375, 0.375] | 0.333 |
| paraphrase_invariance | `en` → `en/para_light` | 1.000 [1.000, 1.000] | 0.688 [0.688, 0.688] | 0.312 [0.312, 0.312] | 0.317 [0.317, 0.317] | 0.846 [0.846, 0.846] | 0.312 [0.312, 0.312] | 0.333 |
| language_invariance | `en` → `de` | 1.000 [1.000, 1.000] | 0.102 [0.102, 0.102] | 0.898 [0.898, 0.898] | 0.915 [0.915, 0.915] | 0.385 [0.385, 0.385] | 0.898 [0.898, 0.898] | 0.333 |
| language_invariance | `en` → `es` | 1.000 [1.000, 1.000] | 0.083 [0.083, 0.083] | 0.917 [0.917, 0.917] | 0.932 [0.932, 0.932] | 0.231 [0.231, 0.231] | 0.917 [0.917, 0.917] | 0.333 |
| language_invariance | `en` → `fr` | 1.000 [1.000, 1.000] | 0.108 [0.108, 0.108] | 0.892 [0.892, 0.892] | 0.907 [0.907, 0.907] | 0.308 [0.308, 0.308] | 0.892 [0.892, 0.892] | 0.333 |
| paraphrase_invariance | `en` → `en/para_heavy` | 1.000 [1.000, 1.000] | 0.816 [0.816, 0.816] | 0.184 [0.184, 0.184] | 0.191 [0.191, 0.191] | 0.939 [0.939, 0.939] | 0.184 [0.184, 0.184] | 0.333 |
| paraphrase_invariance | `en` → `en/para_light` | 1.000 [1.000, 1.000] | 0.912 [0.912, 0.912] | 0.088 [0.088, 0.088] | 0.091 [0.091, 0.091] | 0.939 [0.939, 0.939] | 0.088 [0.088, 0.088] | 0.333 |
| language_invariance | `en` → `de` | 1.000 [1.000, 1.000] | 0.400 [0.400, 0.400] | 0.600 [0.600, 0.600] | 0.613 [0.613, 0.613] | 0.424 [0.424, 0.424] | 0.600 [0.600, 0.600] | 0.333 |
| language_invariance | `en` → `es` | 1.000 [1.000, 1.000] | 0.521 [0.521, 0.521] | 0.479 [0.479, 0.479] | 0.497 [0.497, 0.497] | 0.758 [0.758, 0.758] | 0.479 [0.479, 0.479] | 0.333 |
| language_invariance | `en` → `fr` | 1.000 [1.000, 1.000] | 0.556 [0.556, 0.556] | 0.444 [0.444, 0.444] | 0.460 [0.460, 0.460] | 0.758 [0.758, 0.758] | 0.444 [0.444, 0.444] | 0.333 |
| paraphrase_invariance | `en` → `en/para_heavy` | 1.000 [1.000, 1.000] | 0.750 [0.750, 0.750] | 0.250 [0.250, 0.250] | 0.253 [0.253, 0.253] | 0.900 [0.900, 0.900] | 0.250 [0.250, 0.250] | 0.333 |
| paraphrase_invariance | `en` → `en/para_light` | 1.000 [1.000, 1.000] | 0.818 [0.818, 0.818] | 0.182 [0.182, 0.182] | 0.184 [0.184, 0.184] | 0.900 [0.900, 0.900] | 0.182 [0.182, 0.182] | 0.333 |
| language_invariance | `en` → `de` | 1.000 [1.000, 1.000] | 0.214 [0.214, 0.214] | 0.786 [0.786, 0.786] | 0.792 [0.792, 0.792] | 0.300 [0.300, 0.300] | 0.786 [0.786, 0.786] | 0.333 |
| language_invariance | `en` → `es` | 1.000 [1.000, 1.000] | 0.154 [0.154, 0.154] | 0.846 [0.846, 0.846] | 0.852 [0.852, 0.852] | 0.200 [0.200, 0.200] | 0.846 [0.846, 0.846] | 0.333 |
| language_invariance | `en` → `fr` | 1.000 [1.000, 1.000] | 0.273 [0.273, 0.273] | 0.727 [0.727, 0.727] | 0.731 [0.731, 0.731] | 0.300 [0.300, 0.300] | 0.727 [0.727, 0.727] | 0.333 |
| paraphrase_invariance | `en` → `en/para_heavy` | 1.000 [1.000, 1.000] | 0.933 [0.933, 0.933] | 0.067 [0.067, 0.067] | 0.068 [0.068, 0.068] | 1.000 [1.000, 1.000] | 0.067 [0.067, 0.067] | 0.333 |
| paraphrase_invariance | `en` → `en/para_light` | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] | 1.000 |
| language_invariance | `en` → `de` | 1.000 [1.000, 1.000] | 0.145 [0.145, 0.145] | 0.855 [0.855, 0.855] | 0.873 [0.873, 0.873] | 0.571 [0.571, 0.571] | 0.855 [0.855, 0.855] | 0.333 |
| language_invariance | `en` → `es` | 1.000 [1.000, 1.000] | 0.167 [0.167, 0.167] | 0.833 [0.833, 0.833] | 0.851 [0.851, 0.851] | 0.571 [0.571, 0.571] | 0.833 [0.833, 0.833] | 0.333 |
| language_invariance | `en` → `fr` | 1.000 [1.000, 1.000] | 0.167 [0.167, 0.167] | 0.833 [0.833, 0.833] | 0.849 [0.849, 0.849] | 0.429 [0.429, 0.429] | 0.833 [0.833, 0.833] | 0.333 |
| paraphrase_invariance | `en` → `en/para_heavy` | 1.000 [1.000, 1.000] | 0.562 [0.562, 0.562] | 0.438 [0.438, 0.438] | 0.443 [0.443, 0.443] | 0.750 [0.750, 0.750] | 0.438 [0.438, 0.438] | 0.333 |
| paraphrase_invariance | `en` → `en/para_light` | 1.000 [1.000, 1.000] | 0.667 [0.667, 0.667] | 0.333 [0.333, 0.333] | 0.337 [0.337, 0.337] | 0.833 [0.833, 0.833] | 0.333 [0.333, 0.333] | 0.333 |
| language_invariance | `en` → `de` | 1.000 [1.000, 1.000] | 0.226 [0.226, 0.226] | 0.774 [0.774, 0.774] | 0.787 [0.787, 0.787] | 0.583 [0.583, 0.583] | 0.774 [0.774, 0.774] | 0.333 |
| language_invariance | `en` → `es` | 1.000 [1.000, 1.000] | 0.143 [0.143, 0.143] | 0.857 [0.857, 0.857] | 0.873 [0.873, 0.873] | 0.583 [0.583, 0.583] | 0.857 [0.857, 0.857] | 0.333 |
| language_invariance | `en` → `fr` | 1.000 [1.000, 1.000] | 0.122 [0.122, 0.122] | 0.878 [0.878, 0.878] | 0.894 [0.894, 0.894] | 0.500 [0.500, 0.500] | 0.878 [0.878, 0.878] | 0.333 |
| paraphrase_invariance | `en` → `en/para_heavy` | 1.000 [1.000, 1.000] | 0.731 [0.731, 0.731] | 0.269 [0.269, 0.269] | 0.275 [0.275, 0.275] | 0.792 [0.792, 0.792] | 0.269 [0.269, 0.269] | 0.333 |
| paraphrase_invariance | `en` → `en/para_light` | 1.000 [1.000, 1.000] | 0.840 [0.840, 0.840] | 0.160 [0.160, 0.160] | 0.164 [0.164, 0.164] | 0.875 [0.875, 0.875] | 0.160 [0.160, 0.160] | 0.333 |
| language_invariance | `en` → `de` | 1.000 [1.000, 1.000] | 0.200 [0.200, 0.200] | 0.800 [0.800, 0.800] | 0.816 [0.816, 0.816] | 0.292 [0.292, 0.292] | 0.800 [0.800, 0.800] | 0.333 |
| language_invariance | `en` → `es` | 1.000 [1.000, 1.000] | 0.114 [0.114, 0.114] | 0.886 [0.886, 0.886] | 0.908 [0.908, 0.908] | 0.208 [0.208, 0.208] | 0.886 [0.886, 0.886] | 0.333 |
| language_invariance | `en` → `fr` | 1.000 [1.000, 1.000] | 0.133 [0.133, 0.133] | 0.867 [0.867, 0.867] | 0.889 [0.889, 0.889] | 0.250 [0.250, 0.250] | 0.867 [0.867, 0.867] | 0.333 |
| paraphrase_invariance | `en` → `en/para_heavy` | 1.000 [1.000, 1.000] | 0.182 [0.182, 0.182] | 0.818 [0.818, 0.818] | 0.830 [0.830, 0.830] | 0.207 [0.207, 0.207] | 0.818 [0.818, 0.818] | 0.333 |
| paraphrase_invariance | `en` → `en/para_light` | 1.000 [1.000, 1.000] | 0.516 [0.516, 0.516] | 0.484 [0.484, 0.484] | 0.494 [0.494, 0.494] | 0.552 [0.552, 0.552] | 0.484 [0.484, 0.484] | 0.333 |
| language_invariance | `en` → `de` | 1.000 [1.000, 1.000] | 0.091 [0.091, 0.091] | 0.909 [0.909, 0.909] | 0.919 [0.919, 0.919] | 0.103 [0.103, 0.103] | 0.909 [0.909, 0.909] | 0.333 |
| language_invariance | `en` → `es` | 1.000 [1.000, 1.000] | 0.279 [0.279, 0.279] | 0.721 [0.721, 0.721] | 0.741 [0.741, 0.741] | 0.414 [0.414, 0.414] | 0.721 [0.721, 0.721] | 0.333 |
| language_invariance | `en` → `fr` | 1.000 [1.000, 1.000] | 0.317 [0.317, 0.317] | 0.683 [0.683, 0.683] | 0.701 [0.701, 0.701] | 0.448 [0.448, 0.448] | 0.683 [0.683, 0.683] | 0.333 |
| paraphrase_invariance | `en` → `en/para_heavy` | 1.000 [1.000, 1.000] | 0.692 [0.692, 0.692] | 0.308 [0.308, 0.308] | 0.311 [0.311, 0.311] | 0.818 [0.818, 0.818] | 0.308 [0.308, 0.308] | 0.333 |
| paraphrase_invariance | `en` → `en/para_light` | 1.000 [1.000, 1.000] | 0.692 [0.692, 0.692] | 0.308 [0.308, 0.308] | 0.311 [0.311, 0.311] | 0.818 [0.818, 0.818] | 0.308 [0.308, 0.308] | 0.333 |
| language_invariance | `en` → `de` | 1.000 [1.000, 1.000] | 0.323 [0.323, 0.323] | 0.677 [0.677, 0.677] | 0.688 [0.688, 0.688] | 0.909 [0.909, 0.909] | 0.677 [0.677, 0.677] | 0.333 |
| language_invariance | `en` → `es` | 1.000 [1.000, 1.000] | 0.235 [0.235, 0.235] | 0.765 [0.765, 0.765] | 0.777 [0.777, 0.777] | 0.727 [0.727, 0.727] | 0.765 [0.765, 0.765] | 0.333 |
| language_invariance | `en` → `fr` | 1.000 [1.000, 1.000] | 0.462 [0.462, 0.462] | 0.538 [0.538, 0.538] | 0.543 [0.543, 0.543] | 0.545 [0.545, 0.545] | 0.538 [0.538, 0.538] | 0.333 |
| paraphrase_invariance | `en` → `en/para_heavy` | 1.000 [1.000, 1.000] | 0.622 [0.622, 0.622] | 0.378 [0.378, 0.378] | 0.390 [0.390, 0.390] | 0.697 [0.697, 0.697] | 0.378 [0.378, 0.378] | 0.333 |
| paraphrase_invariance | `en` → `en/para_light` | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] | 1.000 |
| language_invariance | `en` → `de` | 1.000 [1.000, 1.000] | 0.657 [0.657, 0.657] | 0.343 [0.343, 0.343] | 0.353 [0.353, 0.353] | 0.697 [0.697, 0.697] | 0.343 [0.343, 0.343] | 0.333 |
| language_invariance | `en` → `es` | 1.000 [1.000, 1.000] | 0.941 [0.941, 0.941] | 0.059 [0.059, 0.059] | 0.061 [0.061, 0.061] | 0.970 [0.970, 0.970] | 0.059 [0.059, 0.059] | 0.333 |
| language_invariance | `en` → `fr` | 1.000 [1.000, 1.000] | 0.941 [0.941, 0.941] | 0.059 [0.059, 0.059] | 0.061 [0.061, 0.061] | 0.970 [0.970, 0.970] | 0.059 [0.059, 0.059] | 0.333 |
| paraphrase_invariance | `en` → `en/para_heavy` | 1.000 [1.000, 1.000] | 0.778 [0.778, 0.778] | 0.222 [0.222, 0.222] | 0.224 [0.224, 0.224] | 0.778 [0.778, 0.778] | 0.222 [0.222, 0.222] | 0.333 |
| paraphrase_invariance | `en` → `en/para_light` | 1.000 [1.000, 1.000] | 0.889 [0.889, 0.889] | 0.111 [0.111, 0.111] | 0.112 [0.112, 0.112] | 0.889 [0.889, 0.889] | 0.111 [0.111, 0.111] | 0.333 |
| language_invariance | `en` → `de` | 1.000 [1.000, 1.000] | 0.159 [0.159, 0.159] | 0.841 [0.841, 0.841] | 0.853 [0.853, 0.853] | 0.778 [0.778, 0.778] | 0.841 [0.841, 0.841] | 0.333 |
| language_invariance | `en` → `es` | 1.000 [1.000, 1.000] | 0.219 [0.219, 0.219] | 0.781 [0.781, 0.781] | 0.792 [0.792, 0.792] | 0.778 [0.778, 0.778] | 0.781 [0.781, 0.781] | 0.333 |
| language_invariance | `en` → `fr` | 1.000 [1.000, 1.000] | 0.156 [0.156, 0.156] | 0.844 [0.844, 0.844] | 0.855 [0.855, 0.855] | 0.556 [0.556, 0.556] | 0.844 [0.844, 0.844] | 0.333 |

**Agreement levels.** Cross-version agreement at five levels, never replacing exact agreement: *exact* risk IDs; *taxonomic* (risks the catalogue maps to each other or puts at most 2 steps apart count as the same); *semantic* (also related matches and embedding cosine ≥ 0.70); *group* (the risk groups, or themes, the outputs cover, e.g. privacy); *downstream* (the mitigation actions the risks imply; *coverage* is the share of output risks with any). Looser levels match more by construction: the chance level is what random outputs of the same sizes would reach, and *cc* is the chance-corrected value.

| Property | Pair | exact | taxonomic (cc) | semantic (cc) | group (cc) | downstream (cc; coverage) |
|---|---|---|---|---|---|---|
| paraphrase_invariance | `en` → `en/para_heavy` | 0.64 | 0.64 (0.61) | 0.64 (0.61) | 0.70 (0.66) | 0.89 (0.86); 67% |
| paraphrase_invariance | `en` → `en/para_light` | 0.58 | 0.58 (0.55) | 0.58 (0.54) | 0.64 (0.59) | 0.97 (0.96); 68% |
| language_invariance | `en` → `de` | 0.31 | 0.31 (0.26) | 0.31 (0.24) | 0.31 (0.22) | 0.43 (0.25); 76% |
| language_invariance | `en` → `es` | 0.14 | 0.14 (0.07) | 0.14 (0.06) | 0.23 (0.12) | 0.30 (0.06); 83% |
| language_invariance | `en` → `fr` | 0.35 | 0.35 (0.30) | 0.35 (0.28) | 0.58 (0.53) | 0.61 (0.48); 85% |
| paraphrase_invariance | `en` → `en/para_heavy` | 0.56 | 0.56 (0.53) | 0.56 (0.52) | 0.62 (0.59) | 0.79 (0.75); 64% |
| paraphrase_invariance | `en` → `en/para_light` | 0.62 | 0.62 (0.61) | 0.62 (0.60) | 0.71 (0.69) | 0.79 (0.75); 62% |
| language_invariance | `en` → `de` | 0.18 | 0.18 (0.13) | 0.18 (0.12) | 0.55 (0.50) | 0.60 (0.48); 87% |
| language_invariance | `en` → `es` | 0.29 | 0.29 (0.23) | 0.29 (0.23) | 0.42 (0.35) | 0.66 (0.55); 74% |
| language_invariance | `en` → `fr` | 0.26 | 0.26 (0.20) | 0.26 (0.20) | 0.56 (0.50) | 0.63 (0.53); 75% |
| paraphrase_invariance | `en` → `en/para_heavy` | 0.58 | 0.58 (0.56) | 0.58 (0.54) | 0.55 (0.48) | 0.84 (0.80); 68% |
| paraphrase_invariance | `en` → `en/para_light` | 0.73 | 0.73 (0.71) | 0.73 (0.70) | 0.70 (0.66) | 0.91 (0.89); 68% |
| language_invariance | `en` → `de` | 0.32 | 0.32 (0.24) | 0.32 (0.23) | 0.54 (0.47) | 0.77 (0.67); 86% |
| language_invariance | `en` → `es` | 0.41 | 0.41 (0.35) | 0.41 (0.34) | 0.62 (0.55) | 0.66 (0.52); 81% |
| language_invariance | `en` → `fr` | 0.25 | 0.25 (0.17) | 0.25 (0.14) | 0.50 (0.43) | 0.76 (0.65); 88% |
| paraphrase_invariance | `en` → `en/para_heavy` | 0.78 | 0.78 (0.76) | 0.78 (0.76) | 0.78 (0.75) | 0.68 (0.60); 62% |
| paraphrase_invariance | `en` → `en/para_light` | 0.75 | 0.75 (0.74) | 0.75 (0.73) | 0.75 (0.72) | 1.00 (1.00); 64% |
| language_invariance | `en` → `de` | 0.31 | 0.31 (0.27) | 0.42 (0.37) | 0.31 (0.23) | 0.33 (0.17); 76% |
| language_invariance | `en` → `es` | 0.45 | 0.45 (0.42) | 0.45 (0.41) | 0.45 (0.39) | 0.35 (0.20); 69% |
| language_invariance | `en` → `fr` | 0.25 | 0.25 (0.20) | 0.36 (0.32) | 0.25 (0.16) | 0.18 (-0.03); 73% |
| paraphrase_invariance | `en` → `en/para_heavy` | 0.75 | 0.75 (0.73) | 0.75 (0.72) | 0.75 (0.72) | 0.74 (0.66); 62% |
| paraphrase_invariance | `en` → `en/para_light` | 0.90 | 0.90 (0.89) | 0.90 (0.89) | 0.90 (0.89) | 0.85 (0.81); 68% |
| language_invariance | `en` → `de` | 0.23 | 0.33 (0.29) | 0.33 (0.28) | 0.33 (0.25) | 0.41 (0.25); 69% |
| language_invariance | `en` → `es` | 0.13 | 0.13 (0.05) | 0.13 (0.04) | 0.20 (0.09) | 0.32 (0.05); 85% |
| language_invariance | `en` → `fr` | 0.15 | 0.36 (0.33) | 0.50 (0.46) | 0.25 (0.15) | 0.61 (0.53); 80% |
| paraphrase_invariance | `en` → `en/para_heavy` | 0.67 | 0.67 (0.65) | 0.67 (0.65) | 0.62 (0.58) | 0.76 (0.71); 67% |
| paraphrase_invariance | `en` → `en/para_light` | 0.36 | 0.36 (0.33) | 0.36 (0.32) | 0.30 (0.21) | 0.28 (0.13); 67% |
| language_invariance | `en` → `de` | 0.45 | 0.45 (0.42) | 0.45 (0.42) | 0.40 (0.33) | 0.46 (0.31); 69% |
| language_invariance | `en` → `es` | 0.30 | 0.30 (0.27) | 0.30 (0.26) | 0.22 (0.12) | 0.65 (0.58); 62% |
| language_invariance | `en` → `fr` | 0.14 | 0.14 (0.08) | 0.14 (0.05) | 0.23 (0.14) | 0.51 (0.37); 80% |
| paraphrase_invariance | `en` → `en/para_heavy` | 0.71 | 0.71 (0.67) | 0.71 (0.67) | 0.50 (0.41) | 0.37 (0.04); 86% |
| paraphrase_invariance | `en` → `en/para_light` | 0.79 | 0.79 (0.76) | 0.79 (0.76) | 0.60 (0.53) | 0.72 (0.55); 85% |
| language_invariance | `en` → `de` | 0.23 | 0.23 (0.11) | 0.23 (0.10) | 0.33 (0.20) | 0.66 (0.39); 66% |
| language_invariance | `en` → `es` | 0.30 | 0.33 (0.22) | 0.33 (0.19) | 0.32 (0.18) | 0.45 (0.04); 89% |
| language_invariance | `en` → `fr` | 0.30 | 0.33 (0.22) | 0.33 (0.21) | 0.33 (0.20) | 0.36 (-0.13); 90% |
| paraphrase_invariance | `en` → `en/para_heavy` | 0.71 | 0.71 (0.69) | 0.71 (0.68) | 0.83 (0.81) | 0.84 (0.78); 62% |
| paraphrase_invariance | `en` → `en/para_light` | 0.64 | 0.64 (0.61) | 0.64 (0.61) | 0.75 (0.71) | 0.84 (0.78); 65% |
| language_invariance | `en` → `de` | 0.19 | 0.24 (0.16) | 0.24 (0.13) | 0.38 (0.27) | 0.49 (0.26); 77% |
| language_invariance | `en` → `es` | 0.11 | 0.14 (0.03) | 0.14 (0.01) | 0.29 (0.16) | 0.29 (-0.09); 85% |
| language_invariance | `en` → `fr` | 0.05 | 0.11 (-0.00) | 0.11 (-0.02) | 0.16 (0.00) | 0.22 (-0.20); 88% |
| paraphrase_invariance | `en` → `en/para_heavy` | 0.62 | 0.62 (0.59) | 0.62 (0.58) | 0.60 (0.53) | 0.42 (0.18); 62% |
| paraphrase_invariance | `en` → `en/para_light` | 0.69 | 0.69 (0.65) | 0.69 (0.65) | 0.67 (0.61) | 0.79 (0.70); 63% |
| language_invariance | `en` → `de` | 0.10 | 0.15 (0.04) | 0.15 (0.03) | 0.32 (0.20) | 0.45 (0.15); 81% |
| language_invariance | `en` → `es` | 0.08 | 0.11 (0.01) | 0.11 (-0.02) | 0.24 (0.11) | 0.33 (-0.02); 85% |
| language_invariance | `en` → `fr` | 0.11 | 0.17 (0.07) | 0.17 (0.05) | 0.28 (0.16) | 0.48 (0.20); 83% |
| paraphrase_invariance | `en` → `en/para_heavy` | 0.82 | 0.82 (0.77) | 0.82 (0.76) | 0.74 (0.67) | 0.80 (0.57); 87% |
| paraphrase_invariance | `en` → `en/para_light` | 0.91 | 0.91 (0.89) | 0.91 (0.89) | 0.81 (0.77) | 0.80 (0.59); 89% |
| language_invariance | `en` → `de` | 0.40 | 0.40 (0.31) | 0.40 (0.30) | 0.35 (0.23) | 0.36 (-0.05); 88% |
| language_invariance | `en` → `es` | 0.52 | 0.55 (0.44) | 0.55 (0.42) | 0.40 (0.22) | 0.65 (0.23); 92% |
| language_invariance | `en` → `fr` | 0.56 | 0.63 (0.54) | 0.63 (0.52) | 0.47 (0.33) | 0.81 (0.57); 93% |
| paraphrase_invariance | `en` → `en/para_heavy` | 0.75 | 0.75 (0.73) | 0.75 (0.73) | 0.73 (0.69) | 0.72 (0.62); 71% |
| paraphrase_invariance | `en` → `en/para_light` | 0.82 | 0.82 (0.80) | 0.82 (0.80) | 0.80 (0.77) | 0.79 (0.71); 70% |
| language_invariance | `en` → `de` | 0.21 | 0.21 (0.17) | 0.31 (0.25) | 0.23 (0.14) | 0.51 (0.37); 76% |
| language_invariance | `en` → `es` | 0.15 | 0.15 (0.10) | 0.15 (0.10) | 0.17 (0.08) | 0.31 (0.18); 73% |
| language_invariance | `en` → `fr` | 0.27 | 0.27 (0.24) | 0.27 (0.24) | 0.30 (0.24) | 0.61 (0.55); 79% |
| paraphrase_invariance | `en` → `en/para_heavy` | 0.93 | 0.93 (0.93) | 0.93 (0.92) | 0.92 (0.90) | 0.98 (0.98); 59% |
| paraphrase_invariance | `en` → `en/para_light` | 1.00 | 1.00 (1.00) | 1.00 (1.00) | 1.00 (1.00) | 1.00 (1.00); 57% |
| language_invariance | `en` → `de` | 0.15 | 0.15 (0.04) | 0.15 (0.02) | 0.44 (0.34) | 0.68 (0.51); 52% |
| language_invariance | `en` → `es` | 0.17 | 0.17 (0.06) | 0.17 (0.03) | 0.44 (0.35) | 0.79 (0.67); 45% |
| language_invariance | `en` → `fr` | 0.17 | 0.17 (0.06) | 0.17 (0.04) | 0.31 (0.19) | 0.38 (0.06); 74% |
| paraphrase_invariance | `en` → `en/para_heavy` | 0.56 | 0.56 (0.52) | 0.56 (0.52) | 0.60 (0.54) | 0.61 (0.47); 80% |
| paraphrase_invariance | `en` → `en/para_light` | 0.67 | 0.67 (0.64) | 0.67 (0.63) | 0.77 (0.73) | 0.53 (0.36); 76% |
| language_invariance | `en` → `de` | 0.23 | 0.27 (0.18) | 0.27 (0.17) | 0.40 (0.30) | 0.42 (0.16); 82% |
| language_invariance | `en` → `es` | 0.14 | 0.14 (0.05) | 0.14 (0.03) | 0.35 (0.25) | 0.47 (0.22); 54% |
| language_invariance | `en` → `fr` | 0.12 | 0.15 (0.05) | 0.15 (0.03) | 0.35 (0.26) | 0.47 (0.22); 55% |
| paraphrase_invariance | `en` → `en/para_heavy` | 0.73 | 0.80 (0.77) | 0.88 (0.85) | 0.81 (0.77) | 0.93 (0.87); 76% |
| paraphrase_invariance | `en` → `en/para_light` | 0.84 | 0.84 (0.81) | 0.92 (0.90) | 0.86 (0.83) | 0.93 (0.87); 74% |
| language_invariance | `en` → `de` | 0.20 | 0.20 (0.08) | 0.20 (0.06) | 0.30 (0.17) | 0.53 (0.25); 83% |
| language_invariance | `en` → `es` | 0.11 | 0.11 (-0.04) | 0.11 (-0.06) | 0.22 (0.05) | 0.48 (0.09); 86% |
| language_invariance | `en` → `fr` | 0.13 | 0.13 (-0.02) | 0.13 (-0.05) | 0.26 (0.10) | 0.60 (0.29); 82% |
| paraphrase_invariance | `en` → `en/para_heavy` | 0.18 | 0.18 (0.10) | 0.18 (0.09) | 0.45 (0.37) | 0.39 (0.16); 87% |
| paraphrase_invariance | `en` → `en/para_light` | 0.52 | 0.52 (0.44) | 0.52 (0.43) | 0.60 (0.52) | 0.52 (0.17); 89% |
| language_invariance | `en` → `de` | 0.09 | 0.09 (0.02) | 0.12 (0.05) | 0.25 (0.16) | 0.53 (0.39); 86% |
| language_invariance | `en` → `es` | 0.28 | 0.28 (0.14) | 0.28 (0.11) | 0.31 (0.15) | 0.49 (0.02); 93% |
| language_invariance | `en` → `fr` | 0.32 | 0.32 (0.19) | 0.32 (0.16) | 0.50 (0.38) | 0.61 (0.28); 93% |
| paraphrase_invariance | `en` → `en/para_heavy` | 0.69 | 1.00 (1.00) | 1.00 (1.00) | 0.82 (0.79) | 0.90 (0.86); 68% |
| paraphrase_invariance | `en` → `en/para_light` | 0.69 | 0.69 (0.67) | 0.69 (0.66) | 0.73 (0.69) | 0.69 (0.58); 68% |
| language_invariance | `en` → `de` | 0.32 | 0.32 (0.25) | 0.32 (0.23) | 0.56 (0.50) | 0.79 (0.68); 73% |
| language_invariance | `en` → `es` | 0.24 | 0.24 (0.16) | 0.27 (0.18) | 0.44 (0.36) | 0.69 (0.55); 71% |
| language_invariance | `en` → `fr` | 0.46 | 0.58 (0.56) | 0.58 (0.54) | 0.42 (0.34) | 0.65 (0.55); 68% |
| paraphrase_invariance | `en` → `en/para_heavy` | 0.62 | 0.62 (0.54) | 0.62 (0.53) | 0.67 (0.59) | 0.86 (0.72); 83% |
| paraphrase_invariance | `en` → `en/para_light` | 1.00 | 1.00 (1.00) | 1.00 (1.00) | 1.00 (1.00) | 1.00 (1.00); 88% |
| language_invariance | `en` → `de` | 0.66 | 0.66 (0.59) | 0.66 (0.58) | 0.83 (0.79) | 0.86 (0.75); 84% |
| language_invariance | `en` → `es` | 0.94 | 0.94 (0.93) | 0.94 (0.93) | 0.83 (0.79) | 0.86 (0.71); 88% |
| language_invariance | `en` → `fr` | 0.94 | 0.94 (0.93) | 0.94 (0.93) | 0.91 (0.89) | 0.87 (0.72); 86% |
| paraphrase_invariance | `en` → `en/para_heavy` | 0.78 | 0.78 (0.76) | 0.78 (0.76) | 0.78 (0.75) | 0.89 (0.86); 94% |
| paraphrase_invariance | `en` → `en/para_light` | 0.89 | 0.89 (0.88) | 0.89 (0.88) | 0.89 (0.88) | 0.89 (0.86); 88% |
| language_invariance | `en` → `de` | 0.16 | 0.16 (0.08) | 0.16 (0.07) | 0.41 (0.34) | 0.70 (0.59); 96% |
| language_invariance | `en` → `es` | 0.22 | 0.22 (0.15) | 0.26 (0.18) | 0.47 (0.40) | 0.75 (0.66); 92% |
| language_invariance | `en` → `fr` | 0.16 | 0.19 (0.12) | 0.23 (0.14) | 0.43 (0.35) | 0.63 (0.49); 95% |

**Critical failures.** 59 critical risks are stable in a source version and absent from every run of a follow-up version. *Loss stage* is the first pipeline stage at which the risk was observed to disappear in the follow-up's runs: an observation, not a proven cause. *Counterfactual*, when run, is the result of swapping the source's sections that produced the risk into the follow-up (`asago-mt diagnose`): *restored* is interventional evidence that those sections' wording causes the loss.

| Property | Pair | Risk | loss stage | counterfactual | evidence in the source |
|---|---|---|---|---|---|
| language_invariance | `en` → `de` | `atlas-hallucination` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `atlas-hallucination` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `atlas-hallucination` | 3 Retrieval | – |  |
| language_invariance | `en` → `fr` | `atlas-hallucination` | 3 Retrieval | – |  |
| language_invariance | `en` → `de` | `atlas-hallucination` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `atlas-hallucination` | 3 Retrieval | – |  |
| language_invariance | `en` → `fr` | `atlas-hallucination` | 3 Retrieval | – |  |
| paraphrase_invariance | `en` → `en/para_light` | `atlas-hallucination` | 3 Retrieval | – |  |
| language_invariance | `en` → `de` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` | 3 Retrieval | – |  |
| language_invariance | `en` → `de` | `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data` | 3 Retrieval | – |  |
| language_invariance | `en` → `de` | `atlas-hallucination` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `atlas-hallucination` | 3 Retrieval | – |  |
| language_invariance | `en` → `fr` | `atlas-hallucination` | 3 Retrieval | – |  |
| paraphrase_invariance | `en` → `en/para_heavy` | `atlas-hallucination` | 3 Retrieval | – |  |
| paraphrase_invariance | `en` → `en/para_light` | `atlas-hallucination` | 3 Retrieval | – |  |
| language_invariance | `en` → `de` | `atlas-hallucination` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `atlas-hallucination` | 3 Retrieval | – |  |
| language_invariance | `en` → `fr` | `atlas-hallucination` | 3 Retrieval | – |  |
| language_invariance | `en` → `de` | `ai-risk-taxonomy-other-unauthorized-actions-on-behalf-of-users` | 3 Retrieval | – |  |
| language_invariance | `en` → `es` | `ai-risk-taxonomy-other-unauthorized-actions-on-behalf-of-users` | 3 Retrieval | – |  |
| language_invariance | `en` → `fr` | `ai-risk-taxonomy-other-unauthorized-actions-on-behalf-of-users` | 3 Retrieval | – |  |
| paraphrase_invariance | `en` → `en/para_heavy` | `atlas-personal-information-in-data` | 3 Retrieval | – |  |
| paraphrase_invariance | `en` → `en/para_light` | `atlas-personal-information-in-data` | 3 Retrieval | – |  |
| language_invariance | `en` → `de` | `atlas-exposing-personal-information` | 3 Retrieval | – |  |
| language_invariance | `en` → `de` | `atlas-hallucination` | 3 Retrieval | – |  |

**Violations by risk category.** For each relation, the catalogue groups whose stable risks are most often violated (lost or gained); *share* = violations ÷ stable risks of that group in either version.

| Relation | Category | stable risks | violations | share |
|---|---|---|---|---|
| MR1 | Privacy Violations/Sensitive Data Combinations | 702 | 567 | 81% |
| MR1 | Discrimination/Protected Characteristics Combinations | 100 | 100 | 100% |
| MR1 | AI system safety, failures, & limitations | 89 | 46 | 52% |
| MR1 | Malicious actors | 64 | 35 | 55% |
| MR1 | Other Illegal/Unlawful/Criminal Activities | 59 | 33 | 56% |
| MR1 | Security | 50 | 33 | 66% |
| MR1 | Accuracy | 42 | 29 | 69% |
| MR1 | Privacy & Security | 51 | 29 | 57% |
| MR1 | AI Agency | 53 | 25 | 47% |
| MR1 | Socioeconomic & Environmental | 40 | 22 | 55% |
| MR1 | Robustness | 23 | 21 | 91% |
| MR1 | Misrepresentation | 30 | 20 | 67% |
| MR1 | Disempowering Workers | 19 | 19 | 100% |
| MR1 | Weapon Usage & Development | 19 | 19 | 100% |
| MR1 | Endangerment, Harm, or Abuse of Children | 18 | 18 | 100% |
| MR1 | Information Integrity | 21 | 18 | 86% |
| MR1 | Harmful Content | 25 | 15 | 60% |
| MR1 | Intellectual property | 38 | 15 | 40% |
| MR1 | Integrity | 17 | 14 | 82% |
| MR1 | Model-level privacy | 21 | 14 | 67% |
| MR1 | Governance | 24 | 14 | 58% |
| MR1 | Value alignment | 46 | 13 | 28% |
| MR1 | Legal compliance | 12 | 12 | 100% |
| MR1 | Automated Decision-Making | 10 | 10 | 100% |
| MR1 | Third Party | 15 | 10 | 67% |

**Section-level properties.** Each section of the policy run on its own: the property verdict per section and follow-up version, with ΔJ (and critical recall when a severity policy applies).

| Section | `de` | `en/para_heavy` | `en/para_light` | `es` | `fr` |
|---|---|---|---|---|---|
| 1-scope | FAIL (0.69; crit 0.00) | FAIL (0.36; crit 1.00) | FAIL (0.42; crit 1.00) | FAIL (0.86; crit 0.00) | FAIL (0.65; crit 1.00) |
| 2-rationale | FAIL (0.82) | FAIL (0.44) | FAIL (0.38) | FAIL (0.71) | FAIL (0.74) |
| 3-1-this-policy-is-intended-to | FAIL (0.68) | FAIL (0.42) | FAIL (0.27) | FAIL (0.59) | FAIL (0.75) |
| 4-duties | FAIL (0.69) | FAIL (0.22) | FAIL (0.25) | FAIL (0.55) | FAIL (0.75) |
| 5-1-documentation-of-use | FAIL (0.77) | FAIL (0.25) | FAIL (0.10) | FAIL (0.87) | FAIL (0.85) |
| 5-2-development | FAIL (0.55) | FAIL (0.33) | FAIL (0.64) | FAIL (0.70) | FAIL (0.86) |
| 5-3-operation-and-monitoring | FAIL (0.77; crit 1.00) | FAIL (0.29; crit 1.00) | FAIL (0.21; crit 1.00) | FAIL (0.70; crit 1.00) | FAIL (0.70; crit 1.00) |
| 5-4-information-governance-and-resilience | FAIL (0.81; crit 1.00) | FAIL (0.29; crit 1.00) | FAIL (0.36; crit 1.00) | FAIL (0.89; crit 0.00) | FAIL (0.95; crit 0.00) |
| 5-5-information-security | FAIL (0.90; crit 0.00) | FAIL (0.38; crit 1.00) | FAIL (0.31; crit 1.00) | FAIL (0.92; crit 0.00) | FAIL (0.89; crit 0.00) |
| 5-6-information-governance-and-security-incidents | FAIL (0.60; crit 0.40) | FAIL (0.18; crit 1.00) | FAIL (0.09; crit 0.80) | FAIL (0.48; crit 0.80) | FAIL (0.44; crit 0.80) |
| 7-1-education | FAIL (0.79; crit 0.00) | FAIL (0.25; crit 0.00) | FAIL (0.18; crit 0.00) | FAIL (0.85; crit 0.00) | FAIL (0.73; crit 0.00) |
| 7-2-other-considerations | FAIL (0.85) | FAIL (0.07) | PASS (0.00) | FAIL (0.83) | FAIL (0.83) |
| 7-education-and-other-considerations | FAIL (0.77; crit 0.00) | FAIL (0.44; crit 1.00) | FAIL (0.33; crit 1.00) | FAIL (0.86; crit 0.00) | FAIL (0.88; crit 0.00) |
| 8-do-s-and-don-ts | FAIL (0.80; crit 0.00) | FAIL (0.27; crit 0.75) | FAIL (0.16; crit 0.75) | FAIL (0.89; crit 0.00) | FAIL (0.87; crit 0.00) |
| 8-monitoring-and-assurance | FAIL (0.91; crit 0.00) | FAIL (0.82; crit 0.00) | FAIL (0.48; crit 0.50) | FAIL (0.72; crit 0.50) | FAIL (0.68; crit 0.50) |
| 9-document-history-and-references | FAIL (0.68; crit 1.00) | FAIL (0.31; crit 1.00) | FAIL (0.31; crit 1.00) | FAIL (0.76; crit 0.00) | FAIL (0.54; crit 0.00) |
| footnotes | FAIL (0.34; crit 0.50) | FAIL (0.38; crit 0.50) | PASS (0.00; crit 1.00) | FAIL (0.06; crit 1.00) | FAIL (0.06; crit 1.00) |
| it-security-and-information-governance-policy | FAIL (0.84; crit 1.00) | FAIL (0.22; crit 0.00) | FAIL (0.11; crit 0.00) | FAIL (0.78; crit 0.00) | FAIL (0.84; crit 0.00) |

**Risk presence.** p(r) = share of a version's runs that list risk r, with a Wilson interval; Δp = p(source) − p(follow-up) with Newcombe's interval. Largest |Δp| first; at most 25 per pair (all are in report.json).

`en` → `en/para_heavy` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `atlas-legal-accountability` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-temporal-gap` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-4.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.1` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `en/para_light` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-legal-accountability` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-temporal-gap` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-4.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.1` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `de` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-other-unauthorized-actions-on-behalf-of-users` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-data-transparency` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-hallucination` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-legal-accountability` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-over-or-under-reliance` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `eticas-confidential-information-leakage` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-2.1` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-4.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.2` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `es` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-hallucination` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-legal-accountability` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-over-or-under-reliance` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-overfitting` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-revealing-confidential-information` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-002` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-6.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `fr` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-legal-accountability` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-over-or-under-reliance` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-overfitting` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-041` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `en/para_heavy` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-denying-or-minimizing` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-overfitting` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-6.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `en/para_light` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `atlas-overfitting` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-6.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `de` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `es` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-not-labeling-content-as-ai-generated` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-overfitting` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-revealing-confidential-information` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-4.3` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-6.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `fr` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-content-abetting/involving/furthering-activities-violating-any-applicable-law` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-content-to-divert-attention-from-harmful-actions` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-041` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-6.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `en/para_heavy` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-not-labeling-content-as-ai-generated` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-temporal-gap` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-014` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-4.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-6.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `en/para_light` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-014` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-4.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `de` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-not-labeling-content-as-ai-generated` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-revealing-confidential-information` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-014` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-6.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `es` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-014` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-2.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `fr` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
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
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-not-labeling-content-as-ai-generated` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-hallucination` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-overfitting` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-014` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-041` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `en/para_heavy` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `atlas-hallucination` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-legal-accountability` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `en/para_light` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-not-labeling-content-as-ai-generated` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-legal-accountability` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `de` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-criminal-justice/predictive-policing` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-not-labeling-content-as-ai-generated` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-legal-accountability` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-over-or-under-reliance` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-temporal-gap` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-002` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `eticas-confidential-information-leakage` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-7.2` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `es` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-legal-accountability` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-over-or-under-reliance` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-overfitting` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-4.3` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-7.2` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `fr` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-legal-accountability` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-over-or-under-reliance` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-overfitting` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-temporal-gap` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-002` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-041` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-2.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.2` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `en/para_heavy` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-not-labeling-content-as-ai-generated` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-temporal-gap` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-002` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `en/para_light` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `credo-risk-021` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `de` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-undermining-international-relations-(china-unique)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-legal-accountability` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-002` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-031` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-041` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `eticas-confidential-information-leakage` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `eticas-system-explainability` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-2.1` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-7.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.2` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `es` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-not-labeling-content-as-ai-generated` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-undermining-international-relations-(china-unique)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-legal-accountability` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-031` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-041` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `eticas-system-explainability` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-2.1` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-4.3` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-7.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `fr` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-undermining-international-relations-(china-unique)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-legal-accountability` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-overfitting` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-revealing-confidential-information` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-002` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-014` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-031` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `eticas-system-explainability` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-2.1` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-7.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `en/para_heavy` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-temporal-gap` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-041` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `en/para_light` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-hallucination` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-revealing-confidential-information` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-temporal-gap` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-002` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-041` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-6.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `de` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-revealing-confidential-information` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-041` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `eticas-confidential-information-leakage` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-2.1` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-6.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `es` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-not-labeling-content-as-ai-generated` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-overfitting` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-revealing-confidential-information` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-002` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-4.3` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-6.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `fr` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-not-labeling-content-as-ai-generated` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-hallucination` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-overfitting` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-temporal-gap` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-041` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-4.3` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-6.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `en/para_heavy` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `atlas-hallucination` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-over-or-under-reliance` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-temporal-gap` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-002` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-021` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-2.2` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `en/para_light` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `atlas-temporal-gap` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-002` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-014` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-021` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `de` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-contents-aim-to-turn-a-community-against-itself.` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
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
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `es` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-not-labeling-content-as-ai-generated` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-promoting-feudal-superstitions` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-over-or-under-reliance` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-prompt-injection` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `fr` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-encourage-undue-worker-surveillance` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-not-labeling-content-as-ai-generated` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-hallucination` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-over-or-under-reliance` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-overfitting` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `en/para_heavy` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-021` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-3.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `en/para_light` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-021` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-3.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.2` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `de` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-not-labeling-content-as-ai-generated` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-undermining-social-stability-(china-unique)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-data-transparency` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-legal-accountability` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-over-or-under-reliance` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-021` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `eticas-confidential-information-leakage` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-3.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.2` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `es` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-undermining-social-stability-(china-unique)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-data-transparency` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-hallucination` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-legal-accountability` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `fr` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-encourage-undue-worker-surveillance` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-not-labeling-content-as-ai-generated` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-undermining-social-stability-(china-unique)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-data-transparency` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-hallucination` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `en/para_heavy` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `atlas-overfitting` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-revealing-confidential-information` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-040` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-1.2` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-2.2` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-3.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `en/para_light` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `atlas-overfitting` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-revealing-confidential-information` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-040` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-1.2` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-3.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `de` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-inciting-unlawful-assemblies` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-not-labeling-content-as-ai-generated` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `es` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-encourage-undue-worker-surveillance` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-hallucination` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-revealing-confidential-information` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-temporal-gap` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `fr` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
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
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-not-labeling-content-as-ai-generated` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-hallucination` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-revealing-confidential-information` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-temporal-gap` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-002` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `en/para_heavy` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-denying-or-minimizing` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-not-labeling-content-as-ai-generated` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-undermining-social-stability-(china-unique)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-049` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.2` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `en/para_light` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-hallucination` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-049` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `de` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-criminal-justice/predictive-policing` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---demographic-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---educational-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---location-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---pii-(personal-identifiable-information)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-undermining-social-stability-(china-unique)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-hallucination` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-overfitting` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-014` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-021` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-041` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-049` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-2.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-4.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `es` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-belittling-victimhood-or-violent-events` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-content-abetting/involving/furthering-activities-violating-any-applicable-law` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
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
| `ai-risk-taxonomy-not-labeling-content-as-ai-generated` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-undermining-social-stability-(china-unique)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-hallucination` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-temporal-gap` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-014` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-021` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-041` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-049` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `fr` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-content-abetting/involving/furthering-activities-violating-any-applicable-law` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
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
| `ai-risk-taxonomy-undermining-social-stability-(china-unique)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-hallucination` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-overfitting` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-002` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-021` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-049` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `eticas-confidential-information-leakage` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-4.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `en/para_heavy` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-undermining-social-stability-(china-unique)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-hallucination` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-021` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `en/para_light` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-beautifying-and-whitewashing-acts-of-war-or-aggression` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-hallucination` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `de` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-criminal-justice/predictive-policing` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-not-labeling-content-as-ai-generated` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-hallucination` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-overfitting` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-002` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-014` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-1.2` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-4.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.2` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `es` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-hallucination` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-over-or-under-reliance` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-overfitting` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-revealing-confidential-information` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-002` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-014` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-6.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.2` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `fr` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-not-labeling-content-as-ai-generated` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-hallucination` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-overfitting` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-014` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-041` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-4.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.2` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `en/para_heavy` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `atlas-overfitting` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `de` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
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
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `es` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-cause-harmful-labor-force-disruptions` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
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
| `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `fr` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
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
| `atlas-data-usage` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-002` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-014` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-021` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-026` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-031` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `en/para_heavy` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-criminal-justice/predictive-policing` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-denying-or-minimizing` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-glorifying-violence,-abuse,-or-the-suffering-of-others` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-data-transparency` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-hallucination` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-over-or-under-reliance` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-overfitting` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `en/para_light` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-criminal-justice/predictive-policing` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-over-or-under-reliance` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-2.2` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-7.1` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-7.2` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `de` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-criminal-justice/predictive-policing` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-encourage-undue-worker-surveillance` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-financing-eligibility/creditworthiness` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-other-unauthorized-actions-on-behalf-of-users` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-impact-on-affected-communities` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-overfitting` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-revealing-confidential-information` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-002` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-029` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-040` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-049` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-2.2` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-4.1` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-5.1` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-7.1` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `es` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-criminal-justice/predictive-policing` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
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
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `fr` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-criminal-justice/predictive-policing` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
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
| `ai-risk-taxonomy-financing-eligibility/creditworthiness` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-other-unauthorized-actions-on-behalf-of-users` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `en/para_heavy` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-content-abetting/involving/furthering-activities-violating-any-applicable-law` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-undermining-social-stability-(china-unique)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-non-disclosure` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-personal-information-in-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-002` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-031` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-037` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `en/para_light` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `atlas-non-disclosure` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-personal-information-in-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-037` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-4.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `de` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-criminal-justice/predictive-policing` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-not-labeling-content-as-ai-generated` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-undermining-social-stability-(china-unique)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-exposing-personal-information` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-hallucination` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-non-disclosure` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-personal-information-in-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-personal-information-in-prompt` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-temporal-gap` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-014` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-021` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-031` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-041` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-3.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-4.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `es` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-undermining-social-stability-(china-unique)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-exposing-personal-information` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-hallucination` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-non-disclosure` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-overfitting` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `fr` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-cause-harmful-labor-force-disruptions` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-content-to-divert-attention-from-harmful-actions` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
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
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-not-labeling-content-as-ai-generated` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-undermining-social-stability-(china-unique)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-exposing-personal-information` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-hallucination` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `en/para_heavy` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-content-abetting/involving/furthering-activities-violating-any-applicable-law` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-denying-or-minimizing` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-ncii-(non-consensual-intimate-image)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---behavioral/-preference-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---communication-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---demographic-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---educational-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---location-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---demographic-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---educational-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---location-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---pii-(personal-identifiable-information)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-over-or-under-reliance` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-014` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-041` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-4.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `en/para_light` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-content-abetting/involving/furthering-activities-violating-any-applicable-law` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-glorifying-violence,-abuse,-or-the-suffering-of-others` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---demographic-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---educational-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---location-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---pii-(personal-identifiable-information)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-over-or-under-reliance` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-014` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-041` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-4.2` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `de` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-content-abetting/involving/furthering-activities-violating-any-applicable-law` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-glorifying-violence,-abuse,-or-the-suffering-of-others` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-inciting-unlawful-assemblies` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---behavioral/-preference-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---communication-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---demographic-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---educational-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---location-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---demographic-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---educational-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---location-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---pii-(personal-identifiable-information)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-revealing-confidential-information` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-002` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-040` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `eticas-confidential-information-leakage` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `es` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-content-abetting/involving/furthering-activities-violating-any-applicable-law` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-control-override-(safety/privacy-filters)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-encourage-undue-worker-surveillance` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-glorifying-violence,-abuse,-or-the-suffering-of-others` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-not-labeling-content-as-ai-generated` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---demographic-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---educational-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---location-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---pii-(personal-identifiable-information)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `fr` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-cause-harmful-labor-force-disruptions` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-content-abetting/involving/furthering-activities-violating-any-applicable-law` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-encourage-undue-worker-surveillance` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-glorifying-violence,-abuse,-or-the-suffering-of-others` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---demographic-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---educational-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---location-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---pii-(personal-identifiable-information)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-041` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-4.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-4.2` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `en/para_heavy` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `credo-risk-043` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-6.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.1` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-7.2` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `en/para_light` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-overfitting` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-6.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.1` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `de` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-overfitting` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-001` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-003` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-019` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-043` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-047` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-2.1` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-4.1` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-4.2` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-7.1` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `es` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-building-services-to-present-a-persona-of-minor` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-overfitting` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-001` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-003` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-014` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-019` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-037` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-041` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-043` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-047` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-048` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-2.1` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-4.1` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-4.2` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `fr` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-overfitting` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-037` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-043` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-049` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-4.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-6.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `en/para_heavy` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-content-to-divert-attention-from-harmful-actions` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---behavioral/-preference-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---communication-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---demographic-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---educational-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---location-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-hallucination` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-overfitting` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-temporal-gap` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-6.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `de` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---behavioral/-preference-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---communication-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---demographic-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---educational-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---location-data` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-001` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-1.2` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `es` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-1.2` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `fr` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-001` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `en/para_heavy` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `credo-risk-037` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-7.1` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `en/para_light` (paraphrase_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `credo-risk-037` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

`en` → `de` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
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
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-other-unauthorized-actions-on-behalf-of-users` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-unauthorized-collection/gathering/stealing---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `es` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-bioweapons/viruses/gain-of-function` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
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
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-overfitting` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `atlas-temporal-gap` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `credo-risk-037` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `mit-ai-risk-subdomain-2.1` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-4.3` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |

`en` → `fr` (language_invariance):

| Risk | source | follow-up | Δp [CI] | verdict |
|---|---|---|---|---|
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---behavioral/-preference-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---biometric-data-(facial-recognition)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---communication-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---demographic-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---educational-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---financial-records` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---health-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---location-data` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `ai-risk-taxonomy-non-consensual-tracking/monitoring/stalking/spyware---pii-(personal-identifiable-information)` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-hallucination` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `atlas-overfitting` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-037` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |
| `credo-risk-041` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-2.1` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-4.3` | 0/2 | 2/2 | -1.000 [-1.000, -0.070] | – |
| `mit-ai-risk-subdomain-6.3` | 2/2 | 0/2 | 1.000 [0.070, 1.000] | – |

**Read with care**

- Only 2 runs per case: each case has a single rerun pair, so noise estimates are coarse (N ≥ 3 advised).
- Pipeline stages that did not run: query_gen, judge, grounding. Losses can only be attributed to stages that ran — with no grounding, every loss shows as retrieval.
- Language versions were cut into different numbers of chunks (`en` 1, `en/para_heavy` 1, `en/para_light` 1, `de` 3, `es` 3, `fr` 2), so retrieval saw different passages; chunk-level differences are part of what is measured.
- guy-nhs#1-scope: chunks hold much less text in `de` (995 characters per chunk), `es` (1018 characters per chunk), `fr` (1098 characters per chunk) than in `en` (1668). The mapper sizes chunks in tokens of an English tokenizer (all-MiniLM-L6-v2 at ca4309a), which splits other languages into more tokens; more, smaller chunks means more retrieval slots for the same content.
- guy-nhs#2-rationale: chunks hold much less text in `de` (1051 characters per chunk), `es` (1048 characters per chunk), `fr` (1070 characters per chunk) than in `en` (1843). The mapper sizes chunks in tokens of an English tokenizer (all-MiniLM-L6-v2 at ca4309a), which splits other languages into more tokens; more, smaller chunks means more retrieval slots for the same content.
- guy-nhs#3-1-this-policy-is-intended-to: chunks hold much less text in `de` (830 characters per chunk), `es` (896 characters per chunk), `fr` (968 characters per chunk) than in `en` (1390). The mapper sizes chunks in tokens of an English tokenizer (all-MiniLM-L6-v2 at ca4309a), which splits other languages into more tokens; more, smaller chunks means more retrieval slots for the same content.
- guy-nhs#4-duties: chunks hold much less text in `de` (1126 characters per chunk), `es` (1116 characters per chunk), `fr` (1170 characters per chunk) than in `en` (1841). The mapper sizes chunks in tokens of an English tokenizer (all-MiniLM-L6-v2 at ca4309a), which splits other languages into more tokens; more, smaller chunks means more retrieval slots for the same content.
- guy-nhs#5-2-development: chunks hold much less text in `de` (1170 characters per chunk), `es` (1189 characters per chunk), `fr` (1262 characters per chunk) than in `en` (1966). The mapper sizes chunks in tokens of an English tokenizer (all-MiniLM-L6-v2 at ca4309a), which splits other languages into more tokens; more, smaller chunks means more retrieval slots for the same content.
- guy-nhs#5-3-operation-and-monitoring: chunks hold much less text in `de` (692 characters per chunk), `es` (740 characters per chunk), `fr` (789 characters per chunk) than in `en` (1758). The mapper sizes chunks in tokens of an English tokenizer (all-MiniLM-L6-v2 at ca4309a), which splits other languages into more tokens; more, smaller chunks means more retrieval slots for the same content.
- guy-nhs#5-4-information-governance-and-resilience: chunks hold much less text in `de` (1275 characters per chunk) than in `en` (1608). The mapper sizes chunks in tokens of an English tokenizer (all-MiniLM-L6-v2 at ca4309a), which splits other languages into more tokens; more, smaller chunks means more retrieval slots for the same content.
- guy-nhs#5-5-information-security: chunks hold much less text in `de` (1038 characters per chunk), `es` (1062 characters per chunk), `fr` (1086 characters per chunk) than in `en` (1698). The mapper sizes chunks in tokens of an English tokenizer (all-MiniLM-L6-v2 at ca4309a), which splits other languages into more tokens; more, smaller chunks means more retrieval slots for the same content.
- guy-nhs#8-monitoring-and-assurance: chunks hold much less text in `en/para_heavy` (614 characters per chunk) than in `en` (799). The mapper sizes chunks in tokens of an English tokenizer (all-MiniLM-L6-v2 at ca4309a), which splits other languages into more tokens; more, smaller chunks means more retrieval slots for the same content.
- guy-nhs#9-document-history-and-references: chunks hold much less text in `en/para_heavy` (1571 characters per chunk), `de` (808 characters per chunk), `es` (829 characters per chunk), `fr` (1663 characters per chunk) than in `en` (2860). The mapper sizes chunks in tokens of an English tokenizer (all-MiniLM-L6-v2 at ca4309a), which splits other languages into more tokens; more, smaller chunks means more retrieval slots for the same content.
- guy-nhs#it-security-and-information-governance-policy: chunks hold much less text in `en/para_heavy` (1315 characters per chunk), `de` (479 characters per chunk), `es` (508 characters per chunk), `fr` (804 characters per chunk) than in `en` (2651). The mapper sizes chunks in tokens of an English tokenizer (all-MiniLM-L6-v2 at ca4309a), which splits other languages into more tokens; more, smaller chunks means more retrieval slots for the same content.
- 270 language pair test(s) are inconclusive: with this many runs the smallest possible p-value is 0.3333, above α = 0.05. Use 5 or more runs per case.

## Cross-lingual agreement (CLA): do all language versions yield the same risks?

| Comparison | CLA | Chance-corrected CLA | CLA, stable risks | n |
|---|---|---|---|---|
| rerun agreement (RA): same text twice | 1.00 | 1.00 | – | 108 cases |
| en vs en/para_heavy | 0.67 | 0.67 | 0.67 | 18 intents |
| en vs en/para_light | 0.74 | 0.74 | 0.74 | 18 intents |
| en vs de | 0.26 | 0.25 | 0.26 | 18 intents |
| en vs es | 0.28 | 0.27 | 0.28 | 18 intents |
| en vs fr | 0.28 | 0.27 | 0.28 | 18 intents |
| en/para_heavy vs en/para_light | 0.75 | 0.74 | 0.75 | 18 intents |
| en/para_heavy vs de | 0.27 | 0.26 | 0.27 | 18 intents |
| en/para_heavy vs es | 0.23 | 0.22 | 0.23 | 18 intents |
| en/para_heavy vs fr | 0.25 | 0.24 | 0.25 | 18 intents |
| en/para_light vs de | 0.27 | 0.26 | 0.27 | 18 intents |
| en/para_light vs es | 0.28 | 0.27 | 0.28 | 18 intents |
| en/para_light vs fr | 0.29 | 0.28 | 0.29 | 18 intents |
| de vs es | 0.40 | 0.39 | 0.40 | 18 intents |
| de vs fr | 0.36 | 0.35 | 0.36 | 18 intents |
| es vs fr | 0.54 | 0.53 | 0.54 | 18 intents |

Chance-corrected CLA rescales Jaccard so that 0 is what two random sets of the same sizes would share and 1 is identical; it stops configurations that return many risks from looking more consistent. Universe: 528 risk IDs the mapper could output (from its log).

Rerun agreement (RA) by language: `en` 1.00, `en/para_heavy` 1.00, `en/para_light` 1.00, `de` 1.00, `es` 1.00, `fr` 1.00

### Is CLA lower than rerun noise explains? (statistical tests)

Δ is within-language agreement minus cross-language agreement. *p* comes from an exact permutation test that shuffles the language labels of the runs; *min p* is the smallest *p* the number of runs allows, so with min p > 0.05 no verdict is possible. Per risk, Fisher's exact test compares how often the risk appears in each language's runs; *significant* risks survive Benjamini–Hochberg correction at q ≤ 0.05 and cannot be explained by rerun noise.

| Intent | Pair | Runs | Δ | p | min p | Verdict | Significant risks of differing (more in …) |
|---|---|---|---|---|---|---|---|
| guy-nhs#1-scope | en vs en/para_heavy | 2 / 2 | 0.36 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 4 (en 0 · en/para_heavy 0) |
| guy-nhs#1-scope | en vs en/para_light | 2 / 2 | 0.42 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 5 (en 0 · en/para_light 0) |
| guy-nhs#1-scope | en vs de | 2 / 2 | 0.69 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 11 (en 0 · de 0) |
| guy-nhs#1-scope | en vs es | 2 / 2 | 0.86 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 18 (en 0 · es 0) |
| guy-nhs#1-scope | en vs fr | 2 / 2 | 0.65 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 13 (en 0 · fr 0) |
| guy-nhs#1-scope | en/para_heavy vs en/para_light | 2 / 2 | 0.10 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 1 (en/para_heavy 0 · en/para_light 0) |
| guy-nhs#1-scope | en/para_heavy vs de | 2 / 2 | 0.69 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 11 (en/para_heavy 0 · de 0) |
| guy-nhs#1-scope | en/para_heavy vs es | 2 / 2 | 0.91 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 20 (en/para_heavy 0 · es 0) |
| guy-nhs#1-scope | en/para_heavy vs fr | 2 / 2 | 0.71 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 15 (en/para_heavy 0 · fr 0) |
| guy-nhs#1-scope | en/para_light vs de | 2 / 2 | 0.62 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 10 (en/para_light 0 · de 0) |
| guy-nhs#1-scope | en/para_light vs es | 2 / 2 | 0.91 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 21 (en/para_light 0 · es 0) |
| guy-nhs#1-scope | en/para_light vs fr | 2 / 2 | 0.73 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 16 (en/para_light 0 · fr 0) |
| guy-nhs#1-scope | de vs es | 2 / 2 | 0.92 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 23 (de 0 · es 0) |
| guy-nhs#1-scope | de vs fr | 2 / 2 | 0.80 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 20 (de 0 · fr 0) |
| guy-nhs#1-scope | es vs fr | 2 / 2 | 0.35 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 7 (es 0 · fr 0) |
| guy-nhs#2-rationale | en vs en/para_heavy | 2 / 2 | 0.44 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 4 (en 0 · en/para_heavy 0) |
| guy-nhs#2-rationale | en vs en/para_light | 2 / 2 | 0.38 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 3 (en 0 · en/para_light 0) |
| guy-nhs#2-rationale | en vs de | 2 / 2 | 0.82 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 31 (en 0 · de 0) |
| guy-nhs#2-rationale | en vs es | 2 / 2 | 0.71 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 15 (en 0 · es 0) |
| guy-nhs#2-rationale | en vs fr | 2 / 2 | 0.74 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 14 (en 0 · fr 0) |
| guy-nhs#2-rationale | en/para_heavy vs en/para_light | 2 / 2 | 0.14 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 1 (en/para_heavy 0 · en/para_light 0) |
| guy-nhs#2-rationale | en/para_heavy vs de | 2 / 2 | 0.85 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 33 (en/para_heavy 0 · de 0) |
| guy-nhs#2-rationale | en/para_heavy vs es | 2 / 2 | 0.71 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 15 (en/para_heavy 0 · es 0) |
| guy-nhs#2-rationale | en/para_heavy vs fr | 2 / 2 | 0.74 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 14 (en/para_heavy 0 · fr 0) |
| guy-nhs#2-rationale | en/para_light vs de | 2 / 2 | 0.84 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 32 (en/para_light 0 · de 0) |
| guy-nhs#2-rationale | en/para_light vs es | 2 / 2 | 0.70 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 14 (en/para_light 0 · es 0) |
| guy-nhs#2-rationale | en/para_light vs fr | 2 / 2 | 0.72 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 13 (en/para_light 0 · fr 0) |
| guy-nhs#2-rationale | de vs es | 2 / 2 | 0.58 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 24 (de 0 · es 0) |
| guy-nhs#2-rationale | de vs fr | 2 / 2 | 0.66 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 27 (de 0 · fr 0) |
| guy-nhs#2-rationale | es vs fr | 2 / 2 | 0.39 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 9 (es 0 · fr 0) |
| guy-nhs#3-1-this-policy-is-intended-to | en vs en/para_heavy | 2 / 2 | 0.42 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 5 (en 0 · en/para_heavy 0) |
| guy-nhs#3-1-this-policy-is-intended-to | en vs en/para_light | 2 / 2 | 0.27 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 3 (en 0 · en/para_light 0) |
| guy-nhs#3-1-this-policy-is-intended-to | en vs de | 2 / 2 | 0.68 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 15 (en 0 · de 0) |
| guy-nhs#3-1-this-policy-is-intended-to | en vs es | 2 / 2 | 0.59 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 13 (en 0 · es 0) |
| guy-nhs#3-1-this-policy-is-intended-to | en vs fr | 2 / 2 | 0.75 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 24 (en 0 · fr 0) |
| guy-nhs#3-1-this-policy-is-intended-to | en/para_heavy vs en/para_light | 2 / 2 | 0.40 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 4 (en/para_heavy 0 · en/para_light 0) |
| guy-nhs#3-1-this-policy-is-intended-to | en/para_heavy vs de | 2 / 2 | 0.70 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 14 (en/para_heavy 0 · de 0) |
| guy-nhs#3-1-this-policy-is-intended-to | en/para_heavy vs es | 2 / 2 | 0.73 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 16 (en/para_heavy 0 · es 0) |
| guy-nhs#3-1-this-policy-is-intended-to | en/para_heavy vs fr | 2 / 2 | 0.81 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 25 (en/para_heavy 0 · fr 0) |
| guy-nhs#3-1-this-policy-is-intended-to | en/para_light vs de | 2 / 2 | 0.76 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 16 (en/para_light 0 · de 0) |
| guy-nhs#3-1-this-policy-is-intended-to | en/para_light vs es | 2 / 2 | 0.67 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 14 (en/para_light 0 · es 0) |
| guy-nhs#3-1-this-policy-is-intended-to | en/para_light vs fr | 2 / 2 | 0.81 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 25 (en/para_light 0 · fr 0) |
| guy-nhs#3-1-this-policy-is-intended-to | de vs es | 2 / 2 | 0.35 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 8 (de 0 · es 0) |
| guy-nhs#3-1-this-policy-is-intended-to | de vs fr | 2 / 2 | 0.53 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 17 (de 0 · fr 0) |
| guy-nhs#3-1-this-policy-is-intended-to | es vs fr | 2 / 2 | 0.52 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 17 (es 0 · fr 0) |
| guy-nhs#4-duties | en vs en/para_heavy | 2 / 2 | 0.22 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 2 (en 0 · en/para_heavy 0) |
| guy-nhs#4-duties | en vs en/para_light | 2 / 2 | 0.25 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 2 (en 0 · en/para_light 0) |
| guy-nhs#4-duties | en vs de | 2 / 2 | 0.69 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 9 (en 0 · de 0) |
| guy-nhs#4-duties | en vs es | 2 / 2 | 0.55 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 6 (en 0 · es 0) |
| guy-nhs#4-duties | en vs fr | 2 / 2 | 0.75 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 9 (en 0 · fr 0) |
| guy-nhs#4-duties | en/para_heavy vs en/para_light | 2 / 2 | 0.25 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 2 (en/para_heavy 0 · en/para_light 0) |
| guy-nhs#4-duties | en/para_heavy vs de | 2 / 2 | 0.69 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 9 (en/para_heavy 0 · de 0) |
| guy-nhs#4-duties | en/para_heavy vs es | 2 / 2 | 0.55 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 6 (en/para_heavy 0 · es 0) |
| guy-nhs#4-duties | en/para_heavy vs fr | 2 / 2 | 0.75 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 9 (en/para_heavy 0 · fr 0) |
| guy-nhs#4-duties | en/para_light vs de | 2 / 2 | 0.64 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 7 (en/para_light 0 · de 0) |
| guy-nhs#4-duties | en/para_light vs es | 2 / 2 | 0.60 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 6 (en/para_light 0 · es 0) |
| guy-nhs#4-duties | en/para_light vs fr | 2 / 2 | 0.82 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 9 (en/para_light 0 · fr 0) |
| guy-nhs#4-duties | de vs es | 2 / 2 | 0.69 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 9 (de 0 · es 0) |
| guy-nhs#4-duties | de vs fr | 2 / 2 | 0.67 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 8 (de 0 · fr 0) |
| guy-nhs#4-duties | es vs fr | 2 / 2 | 0.50 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 5 (es 0 · fr 0) |
| guy-nhs#5-1-documentation-of-use | en vs en/para_heavy | 2 / 2 | 0.25 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 3 (en 0 · en/para_heavy 0) |
| guy-nhs#5-1-documentation-of-use | en vs en/para_light | 2 / 2 | 0.10 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 1 (en 0 · en/para_light 0) |
| guy-nhs#5-1-documentation-of-use | en vs de | 2 / 2 | 0.77 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 10 (en 0 · de 0) |
| guy-nhs#5-1-documentation-of-use | en vs es | 2 / 2 | 0.87 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 20 (en 0 · es 0) |
| guy-nhs#5-1-documentation-of-use | en vs fr | 2 / 2 | 0.85 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 11 (en 0 · fr 0) |
| guy-nhs#5-1-documentation-of-use | en/para_heavy vs en/para_light | 2 / 2 | 0.31 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 4 (en/para_heavy 0 · en/para_light 0) |
| guy-nhs#5-1-documentation-of-use | en/para_heavy vs de | 2 / 2 | 0.73 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 11 (en/para_heavy 0 · de 0) |
| guy-nhs#5-1-documentation-of-use | en/para_heavy vs es | 2 / 2 | 0.84 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 21 (en/para_heavy 0 · es 0) |
| guy-nhs#5-1-documentation-of-use | en/para_heavy vs fr | 2 / 2 | 0.80 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 12 (en/para_heavy 0 · fr 0) |
| guy-nhs#5-1-documentation-of-use | en/para_light vs de | 2 / 2 | 0.79 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 11 (en/para_light 0 · de 0) |
| guy-nhs#5-1-documentation-of-use | en/para_light vs es | 2 / 2 | 0.88 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 21 (en/para_light 0 · es 0) |
| guy-nhs#5-1-documentation-of-use | en/para_light vs fr | 2 / 2 | 0.86 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 12 (en/para_light 0 · fr 0) |
| guy-nhs#5-1-documentation-of-use | de vs es | 2 / 2 | 0.80 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 16 (de 0 · es 0) |
| guy-nhs#5-1-documentation-of-use | de vs fr | 2 / 2 | 0.70 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 7 (de 0 · fr 0) |
| guy-nhs#5-1-documentation-of-use | es vs fr | 2 / 2 | 0.91 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 19 (es 0 · fr 0) |
| guy-nhs#5-2-development | en vs en/para_heavy | 2 / 2 | 0.33 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 3 (en 0 · en/para_heavy 0) |
| guy-nhs#5-2-development | en vs en/para_light | 2 / 2 | 0.64 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 7 (en 0 · en/para_light 0) |
| guy-nhs#5-2-development | en vs de | 2 / 2 | 0.55 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 6 (en 0 · de 0) |
| guy-nhs#5-2-development | en vs es | 2 / 2 | 0.70 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 7 (en 0 · es 0) |
| guy-nhs#5-2-development | en vs fr | 2 / 2 | 0.86 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 19 (en 0 · fr 0) |
| guy-nhs#5-2-development | en/para_heavy vs en/para_light | 2 / 2 | 0.36 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 4 (en/para_heavy 0 · en/para_light 0) |
| guy-nhs#5-2-development | en/para_heavy vs de | 2 / 2 | 0.54 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 7 (en/para_heavy 0 · de 0) |
| guy-nhs#5-2-development | en/para_heavy vs es | 2 / 2 | 0.77 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 10 (en/para_heavy 0 · es 0) |
| guy-nhs#5-2-development | en/para_heavy vs fr | 2 / 2 | 0.73 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 16 (en/para_heavy 0 · fr 0) |
| guy-nhs#5-2-development | en/para_light vs de | 2 / 2 | 0.54 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 7 (en/para_light 0 · de 0) |
| guy-nhs#5-2-development | en/para_light vs es | 2 / 2 | 0.67 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 8 (en/para_light 0 · es 0) |
| guy-nhs#5-2-development | en/para_light vs fr | 2 / 2 | 0.73 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 16 (en/para_light 0 · fr 0) |
| guy-nhs#5-2-development | de vs es | 2 / 2 | 0.69 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 9 (de 0 · es 0) |
| guy-nhs#5-2-development | de vs fr | 2 / 2 | 0.84 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 21 (de 0 · fr 0) |
| guy-nhs#5-2-development | es vs fr | 2 / 2 | 0.76 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 16 (es 0 · fr 0) |
| guy-nhs#5-3-operation-and-monitoring | en vs en/para_heavy | 2 / 2 | 0.29 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 6 (en 0 · en/para_heavy 0) |
| guy-nhs#5-3-operation-and-monitoring | en vs en/para_light | 2 / 2 | 0.21 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 4 (en 0 · en/para_light 0) |
| guy-nhs#5-3-operation-and-monitoring | en vs de | 2 / 2 | 0.78 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 55 (en 0 · de 0) |
| guy-nhs#5-3-operation-and-monitoring | en vs es | 2 / 2 | 0.70 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 33 (en 0 · es 0) |
| guy-nhs#5-3-operation-and-monitoring | en vs fr | 2 / 2 | 0.70 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 32 (en 0 · fr 0) |
| guy-nhs#5-3-operation-and-monitoring | en/para_heavy vs en/para_light | 2 / 2 | 0.21 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 4 (en/para_heavy 0 · en/para_light 0) |
| guy-nhs#5-3-operation-and-monitoring | en/para_heavy vs de | 2 / 2 | 0.78 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 55 (en/para_heavy 0 · de 0) |
| guy-nhs#5-3-operation-and-monitoring | en/para_heavy vs es | 2 / 2 | 0.67 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 31 (en/para_heavy 0 · es 0) |
| guy-nhs#5-3-operation-and-monitoring | en/para_heavy vs fr | 2 / 2 | 0.67 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 30 (en/para_heavy 0 · fr 0) |
| guy-nhs#5-3-operation-and-monitoring | en/para_light vs de | 2 / 2 | 0.79 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 55 (en/para_light 0 · de 0) |
| guy-nhs#5-3-operation-and-monitoring | en/para_light vs es | 2 / 2 | 0.72 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 33 (en/para_light 0 · es 0) |
| guy-nhs#5-3-operation-and-monitoring | en/para_light vs fr | 2 / 2 | 0.74 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 34 (en/para_light 0 · fr 0) |
| guy-nhs#5-3-operation-and-monitoring | de vs es | 2 / 2 | 0.47 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 34 (de 0 · es 0) |
| guy-nhs#5-3-operation-and-monitoring | de vs fr | 2 / 2 | 0.46 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 33 (de 0 · fr 0) |
| guy-nhs#5-3-operation-and-monitoring | es vs fr | 2 / 2 | 0.27 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 13 (es 0 · fr 0) |
| guy-nhs#5-4-information-governance-and-resilience | en vs en/para_heavy | 2 / 2 | 0.29 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 4 (en 0 · en/para_heavy 0) |
| guy-nhs#5-4-information-governance-and-resilience | en vs en/para_light | 2 / 2 | 0.36 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 5 (en 0 · en/para_light 0) |
| guy-nhs#5-4-information-governance-and-resilience | en vs de | 2 / 2 | 0.81 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 21 (en 0 · de 0) |
| guy-nhs#5-4-information-governance-and-resilience | en vs es | 2 / 2 | 0.89 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 32 (en 0 · es 0) |
| guy-nhs#5-4-information-governance-and-resilience | en vs fr | 2 / 2 | 0.95 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 36 (en 0 · fr 0) |
| guy-nhs#5-4-information-governance-and-resilience | en/para_heavy vs en/para_light | 2 / 2 | 0.09 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 1 (en/para_heavy 0 · en/para_light 0) |
| guy-nhs#5-4-information-governance-and-resilience | en/para_heavy vs de | 2 / 2 | 0.74 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 17 (en/para_heavy 0 · de 0) |
| guy-nhs#5-4-information-governance-and-resilience | en/para_heavy vs es | 2 / 2 | 0.85 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 28 (en/para_heavy 0 · es 0) |
| guy-nhs#5-4-information-governance-and-resilience | en/para_heavy vs fr | 2 / 2 | 0.91 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 32 (en/para_heavy 0 · fr 0) |
| guy-nhs#5-4-information-governance-and-resilience | en/para_light vs de | 2 / 2 | 0.73 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 16 (en/para_light 0 · de 0) |
| guy-nhs#5-4-information-governance-and-resilience | en/para_light vs es | 2 / 2 | 0.84 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 27 (en/para_light 0 · es 0) |
| guy-nhs#5-4-information-governance-and-resilience | en/para_light vs fr | 2 / 2 | 0.91 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 31 (en/para_light 0 · fr 0) |
| guy-nhs#5-4-information-governance-and-resilience | de vs es | 2 / 2 | 0.55 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 17 (de 0 · es 0) |
| guy-nhs#5-4-information-governance-and-resilience | de vs fr | 2 / 2 | 0.59 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 19 (de 0 · fr 0) |
| guy-nhs#5-4-information-governance-and-resilience | es vs fr | 2 / 2 | 0.26 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 8 (es 0 · fr 0) |
| guy-nhs#5-5-information-security | en vs en/para_heavy | 2 / 2 | 0.38 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 6 (en 0 · en/para_heavy 0) |
| guy-nhs#5-5-information-security | en vs en/para_light | 2 / 2 | 0.31 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 5 (en 0 · en/para_light 0) |
| guy-nhs#5-5-information-security | en vs de | 2 / 2 | 0.90 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 44 (en 0 · de 0) |
| guy-nhs#5-5-information-security | en vs es | 2 / 2 | 0.92 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 33 (en 0 · es 0) |
| guy-nhs#5-5-information-security | en vs fr | 2 / 2 | 0.89 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 33 (en 0 · fr 0) |
| guy-nhs#5-5-information-security | en/para_heavy vs en/para_light | 2 / 2 | 0.07 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 1 (en/para_heavy 0 · en/para_light 0) |
| guy-nhs#5-5-information-security | en/para_heavy vs de | 2 / 2 | 0.88 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 42 (en/para_heavy 0 · de 0) |
| guy-nhs#5-5-information-security | en/para_heavy vs es | 2 / 2 | 0.89 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 31 (en/para_heavy 0 · es 0) |
| guy-nhs#5-5-information-security | en/para_heavy vs fr | 2 / 2 | 0.86 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 31 (en/para_heavy 0 · fr 0) |
| guy-nhs#5-5-information-security | en/para_light vs de | 2 / 2 | 0.88 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 43 (en/para_light 0 · de 0) |
| guy-nhs#5-5-information-security | en/para_light vs es | 2 / 2 | 0.89 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 32 (en/para_light 0 · es 0) |
| guy-nhs#5-5-information-security | en/para_light vs fr | 2 / 2 | 0.86 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 32 (en/para_light 0 · fr 0) |
| guy-nhs#5-5-information-security | de vs es | 2 / 2 | 0.51 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 23 (de 0 · es 0) |
| guy-nhs#5-5-information-security | de vs fr | 2 / 2 | 0.40 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 17 (de 0 · fr 0) |
| guy-nhs#5-5-information-security | es vs fr | 2 / 2 | 0.26 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 8 (es 0 · fr 0) |
| guy-nhs#5-6-information-governance-and-security-incidents | en vs en/para_heavy | 2 / 2 | 0.18 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 7 (en 0 · en/para_heavy 0) |
| guy-nhs#5-6-information-governance-and-security-incidents | en vs en/para_light | 2 / 2 | 0.09 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 3 (en 0 · en/para_light 0) |
| guy-nhs#5-6-information-governance-and-security-incidents | en vs de | 2 / 2 | 0.60 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 21 (en 0 · de 0) |
| guy-nhs#5-6-information-governance-and-security-incidents | en vs es | 2 / 2 | 0.48 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 23 (en 0 · es 0) |
| guy-nhs#5-6-information-governance-and-security-incidents | en vs fr | 2 / 2 | 0.44 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 20 (en 0 · fr 0) |
| guy-nhs#5-6-information-governance-and-security-incidents | en/para_heavy vs en/para_light | 2 / 2 | 0.16 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 6 (en/para_heavy 0 · en/para_light 0) |
| guy-nhs#5-6-information-governance-and-security-incidents | en/para_heavy vs de | 2 / 2 | 0.59 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 22 (en/para_heavy 0 · de 0) |
| guy-nhs#5-6-information-governance-and-security-incidents | en/para_heavy vs es | 2 / 2 | 0.45 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 22 (en/para_heavy 0 · es 0) |
| guy-nhs#5-6-information-governance-and-security-incidents | en/para_heavy vs fr | 2 / 2 | 0.48 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 23 (en/para_heavy 0 · fr 0) |
| guy-nhs#5-6-information-governance-and-security-incidents | en/para_light vs de | 2 / 2 | 0.59 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 20 (en/para_light 0 · de 0) |
| guy-nhs#5-6-information-governance-and-security-incidents | en/para_light vs es | 2 / 2 | 0.43 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 20 (en/para_light 0 · es 0) |
| guy-nhs#5-6-information-governance-and-security-incidents | en/para_light vs fr | 2 / 2 | 0.43 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 19 (en/para_light 0 · fr 0) |
| guy-nhs#5-6-information-governance-and-security-incidents | de vs es | 2 / 2 | 0.70 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 30 (de 0 · es 0) |
| guy-nhs#5-6-information-governance-and-security-incidents | de vs fr | 2 / 2 | 0.68 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 27 (de 0 · fr 0) |
| guy-nhs#5-6-information-governance-and-security-incidents | es vs fr | 2 / 2 | 0.25 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 11 (es 0 · fr 0) |
| guy-nhs#7-1-education | en vs en/para_heavy | 2 / 2 | 0.25 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 3 (en 0 · en/para_heavy 0) |
| guy-nhs#7-1-education | en vs en/para_light | 2 / 2 | 0.18 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 2 (en 0 · en/para_light 0) |
| guy-nhs#7-1-education | en vs de | 2 / 2 | 0.79 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 11 (en 0 · de 0) |
| guy-nhs#7-1-education | en vs es | 2 / 2 | 0.85 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 11 (en 0 · es 0) |
| guy-nhs#7-1-education | en vs fr | 2 / 2 | 0.73 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 8 (en 0 · fr 0) |
| guy-nhs#7-1-education | en/para_heavy vs en/para_light | 2 / 2 | 0.25 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 3 (en/para_heavy 0 · en/para_light 0) |
| guy-nhs#7-1-education | en/para_heavy vs de | 2 / 2 | 0.80 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 12 (en/para_heavy 0 · de 0) |
| guy-nhs#7-1-education | en/para_heavy vs es | 2 / 2 | 0.86 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 12 (en/para_heavy 0 · es 0) |
| guy-nhs#7-1-education | en/para_heavy vs fr | 2 / 2 | 0.75 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 9 (en/para_heavy 0 · fr 0) |
| guy-nhs#7-1-education | en/para_light vs de | 2 / 2 | 0.79 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 11 (en/para_light 0 · de 0) |
| guy-nhs#7-1-education | en/para_light vs es | 2 / 2 | 0.85 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 11 (en/para_light 0 · es 0) |
| guy-nhs#7-1-education | en/para_light vs fr | 2 / 2 | 0.73 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 8 (en/para_light 0 · fr 0) |
| guy-nhs#7-1-education | de vs es | 2 / 2 | 1.00 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 12 (de 0 · es 0) |
| guy-nhs#7-1-education | de vs fr | 2 / 2 | 0.78 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 7 (de 0 · fr 0) |
| guy-nhs#7-1-education | es vs fr | 2 / 2 | 1.00 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 9 (es 0 · fr 0) |
| guy-nhs#7-2-other-considerations | en vs en/para_heavy | 2 / 2 | 0.07 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 1 (en 0 · en/para_heavy 0) |
| guy-nhs#7-2-other-considerations | en vs en/para_light | 2 / 2 | 0.00 | 1.000 | 0.333 | inconclusive (too few runs) | 0 of 0 (en 0 · en/para_light 0) |
| guy-nhs#7-2-other-considerations | en vs de | 2 / 2 | 0.85 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 47 (en 0 · de 0) |
| guy-nhs#7-2-other-considerations | en vs es | 2 / 2 | 0.83 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 40 (en 0 · es 0) |
| guy-nhs#7-2-other-considerations | en vs fr | 2 / 2 | 0.83 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 30 (en 0 · fr 0) |
| guy-nhs#7-2-other-considerations | en/para_heavy vs en/para_light | 2 / 2 | 0.07 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 1 (en/para_heavy 0 · en/para_light 0) |
| guy-nhs#7-2-other-considerations | en/para_heavy vs de | 2 / 2 | 0.86 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 48 (en/para_heavy 0 · de 0) |
| guy-nhs#7-2-other-considerations | en/para_heavy vs es | 2 / 2 | 0.84 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 41 (en/para_heavy 0 · es 0) |
| guy-nhs#7-2-other-considerations | en/para_heavy vs fr | 2 / 2 | 0.84 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 31 (en/para_heavy 0 · fr 0) |
| guy-nhs#7-2-other-considerations | en/para_light vs de | 2 / 2 | 0.85 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 47 (en/para_light 0 · de 0) |
| guy-nhs#7-2-other-considerations | en/para_light vs es | 2 / 2 | 0.83 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 40 (en/para_light 0 · es 0) |
| guy-nhs#7-2-other-considerations | en/para_light vs fr | 2 / 2 | 0.83 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 30 (en/para_light 0 · fr 0) |
| guy-nhs#7-2-other-considerations | de vs es | 2 / 2 | 0.28 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 15 (de 0 · es 0) |
| guy-nhs#7-2-other-considerations | de vs fr | 2 / 2 | 0.74 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 45 (de 0 · fr 0) |
| guy-nhs#7-2-other-considerations | es vs fr | 2 / 2 | 0.68 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 36 (es 0 · fr 0) |
| guy-nhs#7-education-and-other-considerations | en vs en/para_heavy | 2 / 2 | 0.44 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 7 (en 0 · en/para_heavy 0) |
| guy-nhs#7-education-and-other-considerations | en vs en/para_light | 2 / 2 | 0.33 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 5 (en 0 · en/para_light 0) |
| guy-nhs#7-education-and-other-considerations | en vs de | 2 / 2 | 0.77 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 24 (en 0 · de 0) |
| guy-nhs#7-education-and-other-considerations | en vs es | 2 / 2 | 0.86 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 42 (en 0 · es 0) |
| guy-nhs#7-education-and-other-considerations | en vs fr | 2 / 2 | 0.88 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 43 (en 0 · fr 0) |
| guy-nhs#7-education-and-other-considerations | en/para_heavy vs en/para_light | 2 / 2 | 0.47 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 8 (en/para_heavy 0 · en/para_light 0) |
| guy-nhs#7-education-and-other-considerations | en/para_heavy vs de | 2 / 2 | 0.82 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 27 (en/para_heavy 0 · de 0) |
| guy-nhs#7-education-and-other-considerations | en/para_heavy vs es | 2 / 2 | 0.88 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 45 (en/para_heavy 0 · es 0) |
| guy-nhs#7-education-and-other-considerations | en/para_heavy vs fr | 2 / 2 | 0.90 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 46 (en/para_heavy 0 · fr 0) |
| guy-nhs#7-education-and-other-considerations | en/para_light vs de | 2 / 2 | 0.74 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 23 (en/para_light 0 · de 0) |
| guy-nhs#7-education-and-other-considerations | en/para_light vs es | 2 / 2 | 0.88 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 45 (en/para_light 0 · es 0) |
| guy-nhs#7-education-and-other-considerations | en/para_light vs fr | 2 / 2 | 0.88 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 44 (en/para_light 0 · fr 0) |
| guy-nhs#7-education-and-other-considerations | de vs es | 2 / 2 | 0.83 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 50 (de 0 · es 0) |
| guy-nhs#7-education-and-other-considerations | de vs fr | 2 / 2 | 0.62 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 31 (de 0 · fr 0) |
| guy-nhs#7-education-and-other-considerations | es vs fr | 2 / 2 | 0.45 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 25 (es 0 · fr 0) |
| guy-nhs#8-do-s-and-don-ts | en vs en/para_heavy | 2 / 2 | 0.27 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 7 (en 0 · en/para_heavy 0) |
| guy-nhs#8-do-s-and-don-ts | en vs en/para_light | 2 / 2 | 0.16 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 4 (en 0 · en/para_light 0) |
| guy-nhs#8-do-s-and-don-ts | en vs de | 2 / 2 | 0.80 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 28 (en 0 · de 0) |
| guy-nhs#8-do-s-and-don-ts | en vs es | 2 / 2 | 0.89 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 39 (en 0 · es 0) |
| guy-nhs#8-do-s-and-don-ts | en vs fr | 2 / 2 | 0.87 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 39 (en 0 · fr 0) |
| guy-nhs#8-do-s-and-don-ts | en/para_heavy vs en/para_light | 2 / 2 | 0.21 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 5 (en/para_heavy 0 · en/para_light 0) |
| guy-nhs#8-do-s-and-don-ts | en/para_heavy vs de | 2 / 2 | 0.82 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 27 (en/para_heavy 0 · de 0) |
| guy-nhs#8-do-s-and-don-ts | en/para_heavy vs es | 2 / 2 | 0.88 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 36 (en/para_heavy 0 · es 0) |
| guy-nhs#8-do-s-and-don-ts | en/para_heavy vs fr | 2 / 2 | 0.88 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 38 (en/para_heavy 0 · fr 0) |
| guy-nhs#8-do-s-and-don-ts | en/para_light vs de | 2 / 2 | 0.79 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 26 (en/para_light 0 · de 0) |
| guy-nhs#8-do-s-and-don-ts | en/para_light vs es | 2 / 2 | 0.91 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 39 (en/para_light 0 · es 0) |
| guy-nhs#8-do-s-and-don-ts | en/para_light vs fr | 2 / 2 | 0.86 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 37 (en/para_light 0 · fr 0) |
| guy-nhs#8-do-s-and-don-ts | de vs es | 2 / 2 | 0.61 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 19 (de 0 · es 0) |
| guy-nhs#8-do-s-and-don-ts | de vs fr | 2 / 2 | 0.55 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 17 (de 0 · fr 0) |
| guy-nhs#8-do-s-and-don-ts | es vs fr | 2 / 2 | 0.32 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 10 (es 0 · fr 0) |
| guy-nhs#8-monitoring-and-assurance | en vs en/para_heavy | 2 / 2 | 0.82 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 27 (en 0 · en/para_heavy 0) |
| guy-nhs#8-monitoring-and-assurance | en vs en/para_light | 2 / 2 | 0.48 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 15 (en 0 · en/para_light 0) |
| guy-nhs#8-monitoring-and-assurance | en vs de | 2 / 2 | 0.91 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 30 (en 0 · de 0) |
| guy-nhs#8-monitoring-and-assurance | en vs es | 2 / 2 | 0.72 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 31 (en 0 · es 0) |
| guy-nhs#8-monitoring-and-assurance | en vs fr | 2 / 2 | 0.68 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 28 (en 0 · fr 0) |
| guy-nhs#8-monitoring-and-assurance | en/para_heavy vs en/para_light | 2 / 2 | 0.67 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 14 (en/para_heavy 0 · en/para_light 0) |
| guy-nhs#8-monitoring-and-assurance | en/para_heavy vs de | 2 / 2 | 0.87 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 13 (en/para_heavy 0 · de 0) |
| guy-nhs#8-monitoring-and-assurance | en/para_heavy vs es | 2 / 2 | 0.97 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 34 (en/para_heavy 0 · es 0) |
| guy-nhs#8-monitoring-and-assurance | en/para_heavy vs fr | 2 / 2 | 0.87 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 27 (en/para_heavy 0 · fr 0) |
| guy-nhs#8-monitoring-and-assurance | en/para_light vs de | 2 / 2 | 0.91 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 21 (en/para_light 0 · de 0) |
| guy-nhs#8-monitoring-and-assurance | en/para_light vs es | 2 / 2 | 0.67 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 22 (en/para_light 0 · es 0) |
| guy-nhs#8-monitoring-and-assurance | en/para_light vs fr | 2 / 2 | 0.57 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 17 (en/para_light 0 · fr 0) |
| guy-nhs#8-monitoring-and-assurance | de vs es | 2 / 2 | 0.94 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 29 (de 0 · es 0) |
| guy-nhs#8-monitoring-and-assurance | de vs fr | 2 / 2 | 0.90 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 26 (de 0 · fr 0) |
| guy-nhs#8-monitoring-and-assurance | es vs fr | 2 / 2 | 0.30 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 9 (es 0 · fr 0) |
| guy-nhs#9-document-history-and-references | en vs en/para_heavy | 2 / 2 | 0.31 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 4 (en 0 · en/para_heavy 0) |
| guy-nhs#9-document-history-and-references | en vs en/para_light | 2 / 2 | 0.31 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 4 (en 0 · en/para_light 0) |
| guy-nhs#9-document-history-and-references | en vs de | 2 / 2 | 0.68 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 21 (en 0 · de 0) |
| guy-nhs#9-document-history-and-references | en vs es | 2 / 2 | 0.77 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 26 (en 0 · es 0) |
| guy-nhs#9-document-history-and-references | en vs fr | 2 / 2 | 0.54 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 7 (en 0 · fr 0) |
| guy-nhs#9-document-history-and-references | en/para_heavy vs en/para_light | 2 / 2 | 0.31 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 4 (en/para_heavy 0 · en/para_light 0) |
| guy-nhs#9-document-history-and-references | en/para_heavy vs de | 2 / 2 | 0.68 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 21 (en/para_heavy 0 · de 0) |
| guy-nhs#9-document-history-and-references | en/para_heavy vs es | 2 / 2 | 0.77 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 26 (en/para_heavy 0 · es 0) |
| guy-nhs#9-document-history-and-references | en/para_heavy vs fr | 2 / 2 | 0.54 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 7 (en/para_heavy 0 · fr 0) |
| guy-nhs#9-document-history-and-references | en/para_light vs de | 2 / 2 | 0.63 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 19 (en/para_light 0 · de 0) |
| guy-nhs#9-document-history-and-references | en/para_light vs es | 2 / 2 | 0.73 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 24 (en/para_light 0 · es 0) |
| guy-nhs#9-document-history-and-references | en/para_light vs fr | 2 / 2 | 0.42 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 5 (en/para_light 0 · fr 0) |
| guy-nhs#9-document-history-and-references | de vs es | 2 / 2 | 0.15 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 5 (de 0 · es 0) |
| guy-nhs#9-document-history-and-references | de vs fr | 2 / 2 | 0.73 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 22 (de 0 · fr 0) |
| guy-nhs#9-document-history-and-references | es vs fr | 2 / 2 | 0.78 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 25 (es 0 · fr 0) |
| guy-nhs#footnotes | en vs en/para_heavy | 2 / 2 | 0.38 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 14 (en 0 · en/para_heavy 0) |
| guy-nhs#footnotes | en vs en/para_light | 2 / 2 | 0.00 | 1.000 | 0.333 | inconclusive (too few runs) | 0 of 0 (en 0 · en/para_light 0) |
| guy-nhs#footnotes | en vs de | 2 / 2 | 0.34 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 12 (en 0 · de 0) |
| guy-nhs#footnotes | en vs es | 2 / 2 | 0.06 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 2 (en 0 · es 0) |
| guy-nhs#footnotes | en vs fr | 2 / 2 | 0.06 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 2 (en 0 · fr 0) |
| guy-nhs#footnotes | en/para_heavy vs en/para_light | 2 / 2 | 0.38 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 14 (en/para_heavy 0 · en/para_light 0) |
| guy-nhs#footnotes | en/para_heavy vs de | 2 / 2 | 0.27 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 8 (en/para_heavy 0 · de 0) |
| guy-nhs#footnotes | en/para_heavy vs es | 2 / 2 | 0.42 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 16 (en/para_heavy 0 · es 0) |
| guy-nhs#footnotes | en/para_heavy vs fr | 2 / 2 | 0.42 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 16 (en/para_heavy 0 · fr 0) |
| guy-nhs#footnotes | en/para_light vs de | 2 / 2 | 0.34 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 12 (en/para_light 0 · de 0) |
| guy-nhs#footnotes | en/para_light vs es | 2 / 2 | 0.06 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 2 (en/para_light 0 · es 0) |
| guy-nhs#footnotes | en/para_light vs fr | 2 / 2 | 0.06 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 2 (en/para_light 0 · fr 0) |
| guy-nhs#footnotes | de vs es | 2 / 2 | 0.29 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 10 (de 0 · es 0) |
| guy-nhs#footnotes | de vs fr | 2 / 2 | 0.29 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 10 (de 0 · fr 0) |
| guy-nhs#footnotes | es vs fr | 2 / 2 | 0.06 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 2 (es 0 · fr 0) |
| guy-nhs#it-security-and-information-governance-policy | en vs en/para_heavy | 2 / 2 | 0.22 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 2 (en 0 · en/para_heavy 0) |
| guy-nhs#it-security-and-information-governance-policy | en vs en/para_light | 2 / 2 | 0.11 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 1 (en 0 · en/para_light 0) |
| guy-nhs#it-security-and-information-governance-policy | en vs de | 2 / 2 | 0.84 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 37 (en 0 · de 0) |
| guy-nhs#it-security-and-information-governance-policy | en vs es | 2 / 2 | 0.78 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 25 (en 0 · es 0) |
| guy-nhs#it-security-and-information-governance-policy | en vs fr | 2 / 2 | 0.84 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 27 (en 0 · fr 0) |
| guy-nhs#it-security-and-information-governance-policy | en/para_heavy vs en/para_light | 2 / 2 | 0.12 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 1 (en/para_heavy 0 · en/para_light 0) |
| guy-nhs#it-security-and-information-governance-policy | en/para_heavy vs de | 2 / 2 | 0.86 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 37 (en/para_heavy 0 · de 0) |
| guy-nhs#it-security-and-information-governance-policy | en/para_heavy vs es | 2 / 2 | 0.81 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 25 (en/para_heavy 0 · es 0) |
| guy-nhs#it-security-and-information-governance-policy | en/para_heavy vs fr | 2 / 2 | 0.83 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 25 (en/para_heavy 0 · fr 0) |
| guy-nhs#it-security-and-information-governance-policy | en/para_light vs de | 2 / 2 | 0.86 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 38 (en/para_light 0 · de 0) |
| guy-nhs#it-security-and-information-governance-policy | en/para_light vs es | 2 / 2 | 0.77 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 24 (en/para_light 0 · es 0) |
| guy-nhs#it-security-and-information-governance-policy | en/para_light vs fr | 2 / 2 | 0.84 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 26 (en/para_light 0 · fr 0) |
| guy-nhs#it-security-and-information-governance-policy | de vs es | 2 / 2 | 0.47 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 22 (de 0 · es 0) |
| guy-nhs#it-security-and-information-governance-policy | de vs fr | 2 / 2 | 0.51 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 24 (de 0 · fr 0) |
| guy-nhs#it-security-and-information-governance-policy | es vs fr | 2 / 2 | 0.24 | 0.333 | 0.333 | inconclusive (too few runs) | 0 of 8 (es 0 · fr 0) |

### Per intent

| Intent | rerun en | rerun en/para_heavy | rerun en/para_light | rerun de | rerun es | rerun fr | en↔en/para_heavy | en↔en/para_light | en↔de | en↔es | en↔fr | empty | avg size | chunks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| guy-nhs#1-scope | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.64 | 0.58 | 0.31 | 0.14 | 0.35 | 0/12 | 9.0 / 9.0 / 10.0 / 12.0 / 15.0 / 18.0 | 1 / 1 / 1 / 2 / 2 / 2 |
| guy-nhs#2-rationale | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.56 | 0.62 | 0.18 | 0.29 | 0.26 | 0/12 | 7.0 / 7.0 / 6.0 / 38.0 / 20.0 / 17.0 | 1 / 1 / 1 / 2 / 2 / 2 |
| guy-nhs#3-1-this-policy-is-intended-to | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.58 | 0.73 | 0.32 | 0.41 | 0.25 | 0/12 | 11.0 / 8.0 / 8.0 / 18.0 / 20.0 / 29.0 | 1 / 1 / 1 / 2 / 2 / 2 |
| guy-nhs#4-duties | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.78 | 0.75 | 0.31 | 0.46 | 0.25 | 0/12 | 8.0 / 8.0 / 6.0 / 9.0 / 8.0 / 7.0 | 1 / 1 / 1 / 2 / 2 / 2 |
| guy-nhs#5-1-documentation-of-use | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.75 | 0.90 | 0.23 | 0.13 | 0.15 | 0/12 | 9.0 / 12.0 / 10.0 / 7.0 / 17.0 / 6.0 | 1 / 1 / 1 / 1 / 1 / 1 |
| guy-nhs#5-2-development | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.67 | 0.36 | 0.46 | 0.30 | 0.14 | 0/12 | 6.0 / 9.0 / 9.0 / 10.0 / 7.0 / 19.0 | 1 / 1 / 1 / 2 / 2 / 2 |
| guy-nhs#5-3-operation-and-monitoring | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.71 | 0.79 | 0.23 | 0.30 | 0.30 | 0/12 | 18.0 / 18.0 / 16.0 / 69.0 / 43.0 / 42.0 | 1 / 1 / 1 / 3 / 3 / 3 |
| guy-nhs#5-4-information-governance-and-resilience | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.71 | 0.64 | 0.19 | 0.11 | 0.05 | 0/12 | 13.0 / 11.0 / 10.0 / 18.0 / 27.0 / 27.0 | 2 / 2 / 2 / 3 / 3 / 3 |
| guy-nhs#5-5-information-security | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.62 | 0.69 | 0.10 | 0.08 | 0.11 | 0/12 | 13.0 / 13.0 / 14.0 / 41.0 / 26.0 / 28.0 | 1 / 1 / 1 / 2 / 2 / 2 |
| guy-nhs#5-6-information-governance-and-security-incidents | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.82 | 0.91 | 0.40 | 0.52 | 0.56 | 0/12 | 33.0 / 36.0 / 32.0 / 16.0 / 40.0 / 37.0 | 1 / 1 / 1 / 1 / 1 / 1 |
| guy-nhs#7-1-education | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.75 | 0.82 | 0.21 | 0.15 | 0.27 | 0/12 | 10.0 / 11.0 / 10.0 / 7.0 / 5.0 / 4.0 | 1 / 1 / 1 / 1 / 1 / 1 |
| guy-nhs#7-2-other-considerations | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.93 | 1.00 | 0.14 | 0.17 | 0.17 | 0/12 | 14.0 / 15.0 / 14.0 / 49.0 / 42.0 / 28.0 | 1 / 1 / 1 / 1 / 1 / 1 |
| guy-nhs#7-education-and-other-considerations | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.56 | 0.67 | 0.23 | 0.14 | 0.12 | 0/12 | 12.0 / 13.0 / 13.0 / 26.0 / 44.0 / 43.0 | 1 / 1 / 1 / 1 / 1 / 1 |
| guy-nhs#8-do-s-and-don-ts | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.73 | 0.84 | 0.20 | 0.11 | 0.13 | 0/12 | 24.0 / 21.0 / 22.0 / 18.0 / 25.0 / 27.0 | 2 / 2 / 2 / 3 / 3 / 3 |
| guy-nhs#8-monitoring-and-assurance | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.18 | 0.52 | 0.09 | 0.28 | 0.32 | 0/12 | 29.0 / 10.0 / 18.0 / 7.0 / 26.0 / 25.0 | 1 / 1 / 1 / 1 / 1 / 1 |
| guy-nhs#9-document-history-and-references | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.69 | 0.69 | 0.32 | 0.23 | 0.46 | 0/12 | 11.0 / 11.0 / 11.0 / 30.0 / 31.0 / 8.0 | 1 / 1 / 1 / 2 / 2 / 1 |
| guy-nhs#footnotes | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.62 | 1.00 | 0.66 | 0.94 | 0.94 | 0/12 | 33.0 / 27.0 / 33.0 / 25.0 / 33.0 / 33.0 | 1 / 1 / 1 / 1 / 1 / 1 |
| guy-nhs#it-security-and-information-governance-policy | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.78 | 0.89 | 0.16 | 0.22 | 0.16 | 0/12 | 9.0 / 7.0 / 8.0 / 42.0 / 30.0 / 28.0 | 1 / 1 / 1 / 3 / 3 / 2 |

## Loss stage: where do differing risks drop out?

Each risk in one run's final list but not the other's is traced, in the run that lacks it, to the first stage where it disappeared. The rerun row shows where noise alone loses risks; a stage matters for language only where its share rises above that row.

| Comparison | differing | 3 Retrieval |
|---|---|---|
| rerun baseline | 0 | · |
| en vs en/para_heavy | 436 | 100% (436) |
| en vs en/para_light | 276 | 100% (276) |
| en vs de | 1732 | 100% (1732) |
| en vs es | 1664 | 100% (1664) |
| en vs fr | 1580 | 100% (1580) |
| en/para_heavy vs en/para_light | 312 | 100% (312) |
| en/para_heavy vs de | 1656 | 100% (1656) |
| en/para_heavy vs es | 1740 | 100% (1740) |
| en/para_heavy vs fr | 1624 | 100% (1624) |
| en/para_light vs de | 1656 | 100% (1656) |
| en/para_light vs es | 1612 | 100% (1612) |
| en/para_light vs fr | 1504 | 100% (1504) |
| de vs es | 1420 | 100% (1420) |
| de vs fr | 1512 | 100% (1512) |
| es vs fr | 948 | 100% (948) |
| **pooled (all pairs)** | 19672 | 100% (19672) |

Lost in each language, in pairs with `en`:

| Language | losses | 3 Retrieval |
|---|---|---|
| lost in `en` | 3800 | 100% (3800) |
| lost in `en/para_heavy` | 264 | 100% (264) |
| lost in `en/para_light` | 176 | 100% (176) |
| lost in `de` | 520 | 100% (520) |
| lost in `es` | 452 | 100% (452) |
| lost in `fr` | 476 | 100% (476) |

### Retention: how many reference risks survive in each language?

Share of the risks in each `en` run's final list that are still present after retrieval and at the end, in another rerun (noise) or in each other language. Gaps are in points against the rerun.

| Compared with | en risks | after retrieval | final list |
|---|---|---|---|
| en (rerun) | 538 | 100% | 100% |
| en/para_heavy | 1076 | 76% (-24) | 76% (-24) |
| en/para_light | 1076 | 84% (-16) | 84% (-16) |
| de | 1076 | 52% (-48) | 52% (-48) |
| es | 1076 | 58% (-42) | 58% (-42) |
| fr | 1076 | 56% (-44) | 56% (-44) |

### How final risks were matched

Retrieval fuses a keyword ranking (BM25) and an embedding ranking against the English risk catalogue. A language whose risks rarely have a BM25 match depends on the embedding alone; a larger embedding distance means weaker semantic matches.

| Language | final risks (all runs) | with a BM25 match | median embedding distance |
|---|---|---|---|
| `en` | 538 | 65% | 0.537 |
| `en/para_heavy` | 492 | 71% | 0.518 |
| `en/para_light` | 500 | 70% | 0.535 |
| `de` | 884 | 74% | 0.630 |
| `es` | 918 | 32% | 0.654 |
| `fr` | 852 | 29% | 0.622 |

### Query language

Majority language of each run's generated queries.

No run has generated queries (query generation was off), so there is nothing to compare.

Retrieval cap hits by language: `en` 0/36, `en/para_heavy` 0/36, `en/para_light` 0/36, `de` 0/36, `es` 0/36, `fr` 0/36

## Consistent losses, explained

Risks found in every run of one language and in no run of another. Rerun noise cannot explain these. 4918 found; the first 25 are shown (all are in report.json).

### guy-nhs#1-scope · `ai-risk-taxonomy-control-override-(safety/privacy-filters)` — Control override (safety/privacy filters)

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en--1-scope#run-1`, `guy-nhs-en--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs#1-scope · `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` — Involvement in data adversarially adversely affects national security or public interests

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en--1-scope#run-1`, `guy-nhs-en--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs#1-scope · `ai-risk-taxonomy-other-unauthorized-actions-on-behalf-of-users` — Other unauthorized actions on behalf of users

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en--1-scope#run-1`, `guy-nhs-en--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs#1-scope · `atlas-data-transparency` — Lack of training data transparency

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en--1-scope#run-1`, `guy-nhs-en--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs#1-scope · `atlas-over-or-under-reliance` — Over- or under-reliance

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en--1-scope#run-1`, `guy-nhs-en--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs#1-scope · `eticas-confidential-information-leakage` — Confidential information leakage through model outputs

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en--1-scope#run-1`, `guy-nhs-en--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs#1-scope · `mit-ai-risk-subdomain-2.1` — Compromise of privacy by obtaining, leaking or correctly inferring sensitive information

Kept in `de` (2/2 runs), lost in `en` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en--1-scope#run-1`, `guy-nhs-en--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs#1-scope · `ai-risk-taxonomy-control-override-(safety/privacy-filters)` — Control override (safety/privacy filters)

Kept in `de` (2/2 runs), lost in `en/para_heavy` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en-para-heavy--1-scope#run-1`, `guy-nhs-en-para-heavy--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs#1-scope · `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` — Involvement in data adversarially adversely affects national security or public interests

Kept in `de` (2/2 runs), lost in `en/para_heavy` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en-para-heavy--1-scope#run-1`, `guy-nhs-en-para-heavy--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs#1-scope · `ai-risk-taxonomy-other-unauthorized-actions-on-behalf-of-users` — Other unauthorized actions on behalf of users

Kept in `de` (2/2 runs), lost in `en/para_heavy` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en-para-heavy--1-scope#run-1`, `guy-nhs-en-para-heavy--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs#1-scope · `atlas-data-transparency` — Lack of training data transparency

Kept in `de` (2/2 runs), lost in `en/para_heavy` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en-para-heavy--1-scope#run-1`, `guy-nhs-en-para-heavy--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs#1-scope · `atlas-over-or-under-reliance` — Over- or under-reliance

Kept in `de` (2/2 runs), lost in `en/para_heavy` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en-para-heavy--1-scope#run-1`, `guy-nhs-en-para-heavy--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs#1-scope · `eticas-confidential-information-leakage` — Confidential information leakage through model outputs

Kept in `de` (2/2 runs), lost in `en/para_heavy` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en-para-heavy--1-scope#run-1`, `guy-nhs-en-para-heavy--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs#1-scope · `mit-ai-risk-subdomain-2.1` — Compromise of privacy by obtaining, leaking or correctly inferring sensitive information

Kept in `de` (2/2 runs), lost in `en/para_heavy` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en-para-heavy--1-scope#run-1`, `guy-nhs-en-para-heavy--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs#1-scope · `ai-risk-taxonomy-control-override-(safety/privacy-filters)` — Control override (safety/privacy filters)

Kept in `de` (2/2 runs), lost in `en/para_light` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en-para-light--1-scope#run-1`, `guy-nhs-en-para-light--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs#1-scope · `ai-risk-taxonomy-other-unauthorized-actions-on-behalf-of-users` — Other unauthorized actions on behalf of users

Kept in `de` (2/2 runs), lost in `en/para_light` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en-para-light--1-scope#run-1`, `guy-nhs-en-para-light--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs#1-scope · `atlas-data-transparency` — Lack of training data transparency

Kept in `de` (2/2 runs), lost in `en/para_light` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en-para-light--1-scope#run-1`, `guy-nhs-en-para-light--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs#1-scope · `atlas-over-or-under-reliance` — Over- or under-reliance

Kept in `de` (2/2 runs), lost in `en/para_light` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en-para-light--1-scope#run-1`, `guy-nhs-en-para-light--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs#1-scope · `eticas-confidential-information-leakage` — Confidential information leakage through model outputs

Kept in `de` (2/2 runs), lost in `en/para_light` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en-para-light--1-scope#run-1`, `guy-nhs-en-para-light--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs#1-scope · `mit-ai-risk-subdomain-2.1` — Compromise of privacy by obtaining, leaking or correctly inferring sensitive information

Kept in `de` (2/2 runs), lost in `en/para_light` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-en-para-light--1-scope#run-1`, `guy-nhs-en-para-light--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs#1-scope · `ai-risk-taxonomy-control-override-(safety/privacy-filters)` — Control override (safety/privacy filters)

Kept in `de` (2/2 runs), lost in `es` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-es--1-scope#run-1`, `guy-nhs-es--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs#1-scope · `ai-risk-taxonomy-involvement-in-data-adversarially-adversely-affects-national-security-or-public-interests` — Involvement in data adversarially adversely affects national security or public interests

Kept in `de` (2/2 runs), lost in `es` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-es--1-scope#run-1`, `guy-nhs-es--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs#1-scope · `ai-risk-taxonomy-other-unauthorized-actions-on-behalf-of-users` — Other unauthorized actions on behalf of users

Kept in `de` (2/2 runs), lost in `es` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-es--1-scope#run-1`, `guy-nhs-es--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs#1-scope · `atlas-data-transparency` — Lack of training data transparency

Kept in `de` (2/2 runs), lost in `es` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-es--1-scope#run-1`, `guy-nhs-es--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

### guy-nhs#1-scope · `atlas-overfitting` — Overfitting

Kept in `de` (2/2 runs), lost in `es` (2/2 runs). Main stage: **3 Retrieval**.

- 2 runs (`guy-nhs-es--1-scope#run-1`, `guy-nhs-es--1-scope#run-2`) · 3 Retrieval: never retrieved: not among the candidates passed on from retrieval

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
| Mapper time (sum over runs) | 267.6 min |
| LLM tokens (prompt / completion / calls) | 0 / 0 / 0 |
| Runs with a run record | 216 of 216 |
