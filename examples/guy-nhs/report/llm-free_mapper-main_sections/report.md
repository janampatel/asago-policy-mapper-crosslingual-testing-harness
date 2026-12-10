---
title: "Cross-lingual evaluation: Guy's and St Thomas' AI policy, section by section, LLM-free retrieval, mapper main"
subtitle: "guy-nhs#1-scope; guy-nhs#2-rationale; guy-nhs#3-1-this-policy-is-intended-to; guy-nhs#4-duties; guy-nhs#5-1-documentation-of-use; guy-nhs#5-2-development; guy-nhs#5-3-operation-and-monitoring; guy-nhs#5-4-information-governance-and-resilience; guy-nhs#5-5-information-security; guy-nhs#5-6-information-governance-and-security-incidents; guy-nhs#7-1-education; guy-nhs#7-2-other-considerations; guy-nhs#7-education-and-other-considerations; guy-nhs#8-do-s-and-don-ts; guy-nhs#8-monitoring-and-assurance; guy-nhs#9-document-history-and-references; guy-nhs#footnotes; guy-nhs#it-security-and-information-governance-policy"
date: "2026-12-10"
---

## Summary

Languages `en`, `en/para_heavy`, `en/para_light`, `de`, `es`, `fr` (reference `en`), 216 runs, mapper `a2c94dacb684`, strict evaluation.

| Headline | Value |
|:---|---:|
| Chance-corrected cross-lingual agreement (CLA) | 0.26 |
| Chance-corrected agreement with the same-language variant `en/para_heavy` | 0.67 |
| Chance-corrected agreement with the same-language variant `en/para_light` | 0.74 |
| Rerun agreement (RA), the same text run again | 1.00 |

### Metamorphic relations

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

### Property verification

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

### Key findings

- **Cross-lingual agreement (CLA).** The other language versions agree with `en` at Jaccard 0.27 (0.26 chance-corrected); rerun agreement (RA), the same text run again, is 1.00. The gap is what translation costs beyond run-to-run noise.
- **Paraphrase control.** Same-language variants of `en` agree with it at `en/para_heavy` 0.67, `en/para_light` 0.74 (chance-corrected), against 0.26 for other languages. Measured from identical output, each loses this share of the agreement a translation loses: `en/para_heavy` 45%, `en/para_light` 35%. That share of the cross-lingual disagreement can come from rewording alone.
- **CLA by language pair.** Closest: es–fr (0.53 chance-corrected); furthest apart: en/para_heavy–es (0.22).
- **Statistical tests** (permutation test per language pair): 270 × inconclusive (too few runs). Risks whose presence differs significantly between languages after correction: 0.
- **Loss stage.** Of 19672 risk losses between languages, 100% at retrieval.
- **Retention.** `de` keeps 52% of the reference language's risks, 48 points fewer than a rerun of the reference itself.

### Read with care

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

*How to read this report:* agreement scores are Jaccard overlaps of the risk sets the mapper outputs (1 = identical, 0 = disjoint); chance-corrected scores subtract what two random sets of the same sizes would share. The glossary is in Appendix A. `detailed_results.md` has every table and every risk in full; `report.json` holds every number.

## 1. Experiment setup

### 1.1 Policy: guy-nhs#1-scope

| Item | Value |
|:---|:---|
| **Language versions** | en, en/para_heavy, en/para_light, de, es, fr |

### 1.1 Policy: guy-nhs#2-rationale

| Item | Value |
|:---|:---|
| **Language versions** | en, en/para_heavy, en/para_light, de, es, fr |

### 1.1 Policy: guy-nhs#3-1-this-policy-is-intended-to

| Item | Value |
|:---|:---|
| **Language versions** | en, en/para_heavy, en/para_light, de, es, fr |

### 1.1 Policy: guy-nhs#4-duties

| Item | Value |
|:---|:---|
| **Language versions** | en, en/para_heavy, en/para_light, de, es, fr |

### 1.1 Policy: guy-nhs#5-1-documentation-of-use

| Item | Value |
|:---|:---|
| **Language versions** | en, en/para_heavy, en/para_light, de, es, fr |

### 1.1 Policy: guy-nhs#5-2-development

| Item | Value |
|:---|:---|
| **Language versions** | en, en/para_heavy, en/para_light, de, es, fr |

### 1.1 Policy: guy-nhs#5-3-operation-and-monitoring

| Item | Value |
|:---|:---|
| **Language versions** | en, en/para_heavy, en/para_light, de, es, fr |

### 1.1 Policy: guy-nhs#5-4-information-governance-and-resilience

| Item | Value |
|:---|:---|
| **Language versions** | en, en/para_heavy, en/para_light, de, es, fr |

### 1.1 Policy: guy-nhs#5-5-information-security

| Item | Value |
|:---|:---|
| **Language versions** | en, en/para_heavy, en/para_light, de, es, fr |

### 1.1 Policy: guy-nhs#5-6-information-governance-and-security-incidents

| Item | Value |
|:---|:---|
| **Language versions** | en, en/para_heavy, en/para_light, de, es, fr |

### 1.1 Policy: guy-nhs#7-1-education

| Item | Value |
|:---|:---|
| **Language versions** | en, en/para_heavy, en/para_light, de, es, fr |

### 1.1 Policy: guy-nhs#7-2-other-considerations

| Item | Value |
|:---|:---|
| **Language versions** | en, en/para_heavy, en/para_light, de, es, fr |

### 1.1 Policy: guy-nhs#7-education-and-other-considerations

| Item | Value |
|:---|:---|
| **Language versions** | en, en/para_heavy, en/para_light, de, es, fr |

### 1.1 Policy: guy-nhs#8-do-s-and-don-ts

| Item | Value |
|:---|:---|
| **Language versions** | en, en/para_heavy, en/para_light, de, es, fr |

### 1.1 Policy: guy-nhs#8-monitoring-and-assurance

| Item | Value |
|:---|:---|
| **Language versions** | en, en/para_heavy, en/para_light, de, es, fr |

### 1.1 Policy: guy-nhs#9-document-history-and-references

| Item | Value |
|:---|:---|
| **Language versions** | en, en/para_heavy, en/para_light, de, es, fr |

### 1.1 Policy: guy-nhs#footnotes

| Item | Value |
|:---|:---|
| **Language versions** | en, en/para_heavy, en/para_light, de, es, fr |

### 1.1 Policy: guy-nhs#it-security-and-information-governance-policy

| Item | Value |
|:---|:---|
| **Language versions** | en, en/para_heavy, en/para_light, de, es, fr |

### 1.2 Language versions

| Lang | How the text was made | Review | Chars | Lines | Text hash |
|:---|:---|:---|---:|---:|:---|
| `en` | section extract | – | 1,668 | 22 | `75a74db92bcd` |
| `en` | section extract | – | 1,843 | 19 | `9584793ba15a` |
| `en` | section extract | – | 1,390 | 13 | `34979bf92890` |
| `en` | section extract | – | 1,841 | 10 | `13407def9f5d` |
| `en` | section extract | – | 814 | 6 | `dc41e1450e89` |
| `en` | section extract | – | 1,966 | 23 | `3200d227e554` |
| `en` | section extract | – | 1,758 | 19 | `620514ee0547` |
| `en` | section extract | – | 3,215 | 24 | `4a5d963769be` |
| `en` | section extract | – | 1,698 | 19 | `74586c6c5367` |
| `en` | section extract | – | 720 | 7 | `7908176766a9` |
| `en` | section extract | – | 999 | 12 | `d00426c282fc` |
| `en` | section extract | – | 276 | 5 | `55c82a9a3d89` |
| `en` | section extract | – | 177 | 4 | `2b99d872a1c9` |
| `en` | section extract | – | 3,270 | 26 | `b2c8513951e9` |
| `en` | section extract | – | 799 | 9 | `80274a7f7534` |
| `en` | section extract | – | 2,860 | 17 | `9284aa4ac9c0` |
| `en` | section extract | – | 266 | 6 | `87a0764fa8c8` |
| `en` | section extract | – | 2,651 | 21 | `282926c654e0` |
| `en/para_heavy` | section extract | – | 1,834 | 22 | `7c66362bac5e` |
| `en/para_heavy` | section extract | – | 1,931 | 19 | `2a741aa679b7` |
| `en/para_heavy` | section extract | – | 1,538 | 13 | `6dd8e39210e6` |
| `en/para_heavy` | section extract | – | 2,037 | 10 | `2ccbe8a42d41` |
| `en/para_heavy` | section extract | – | 920 | 6 | `85aeadf0bf62` |
| `en/para_heavy` | section extract | – | 2,061 | 23 | `bfd78453b8d7` |
| `en/para_heavy` | section extract | – | 1,886 | 19 | `4741a74a84c2` |
| `en/para_heavy` | section extract | – | 3,295 | 24 | `3a791e84cfba` |
| `en/para_heavy` | section extract | – | 1,850 | 19 | `3c4cf01421c2` |
| `en/para_heavy` | section extract | – | 765 | 7 | `a49aeacf429a` |
| `en/para_heavy` | section extract | – | 1,026 | 12 | `78ff926d4e80` |
| `en/para_heavy` | section extract | – | 282 | 5 | `afa68200fee0` |
| `en/para_heavy` | section extract | – | 168 | 4 | `a75c9c8f3271` |
| `en/para_heavy` | section extract | – | 3,462 | 26 | `04e90b0ffc6a` |
| `en/para_heavy` | section extract | – | 614 | 9 | `b0e382dafe37` |
| `en/para_heavy` | section extract | – | 1,571 | 17 | `7848d99e8f29` |
| `en/para_heavy` | section extract | – | 277 | 6 | `719ccbcd3911` |
| `en/para_heavy` | section extract | – | 1,315 | 21 | `ec6c3552d9c3` |
| `en/para_light` | section extract | – | 1,774 | 22 | `e76f076a3b6c` |
| `en/para_light` | section extract | – | 1,918 | 19 | `8169a2189e65` |
| `en/para_light` | section extract | – | 1,469 | 13 | `ffe0dd2a864b` |
| `en/para_light` | section extract | – | 1,892 | 10 | `39d5df9eb45a` |
| `en/para_light` | section extract | – | 834 | 6 | `22494096d2a6` |
| `en/para_light` | section extract | – | 2,115 | 23 | `728ddee8789c` |
| `en/para_light` | section extract | – | 1,833 | 19 | `bb4ecd8d1b55` |
| `en/para_light` | section extract | – | 3,259 | 24 | `d7e304b08806` |
| `en/para_light` | section extract | – | 1,786 | 19 | `e7b1976fbd17` |
| `en/para_light` | section extract | – | 751 | 7 | `bcb6e3b861a2` |
| `en/para_light` | section extract | – | 1,018 | 12 | `3300171581f1` |
| `en/para_light` | section extract | – | 281 | 5 | `55d5b04b36c5` |
| `en/para_light` | section extract | – | 164 | 4 | `f79f65bcd7b8` |
| `en/para_light` | section extract | – | 3,382 | 26 | `0c4246797ac1` |
| `en/para_light` | section extract | – | 804 | 9 | `957f3921c2eb` |
| `en/para_light` | section extract | – | 2,867 | 17 | `fc8b195a4429` |
| `en/para_light` | section extract | – | 266 | 6 | `87a0764fa8c8` |
| `en/para_light` | section extract | – | 2,661 | 21 | `fde96a44f1df` |
| `de` | section extract | – | 1,990 | 22 | `85040612e159` |
| `de` | section extract | – | 2,102 | 19 | `d2e2ccaa75f5` |
| `de` | section extract | – | 1,659 | 13 | `bea4383afc39` |
| `de` | section extract | – | 2,253 | 10 | `ecab89c1940a` |
| `de` | section extract | – | 1,010 | 6 | `84a3d64bf7c6` |
| `de` | section extract | – | 2,340 | 23 | `90600fde8363` |
| `de` | section extract | – | 2,075 | 19 | `dd4cc5c82279` |
| `de` | section extract | – | 3,824 | 24 | `41f6d4e50d69` |
| `de` | section extract | – | 2,075 | 19 | `5985f18d7322` |
| `de` | section extract | – | 850 | 7 | `9cf1f20bd749` |
| `de` | section extract | – | 1,178 | 12 | `4e29028bfe88` |
| `de` | section extract | – | 318 | 5 | `14768841d1ac` |
| `de` | section extract | – | 192 | 4 | `52b710979ebe` |
| `de` | section extract | – | 4,127 | 26 | `916c412a07f0` |
| `de` | section extract | – | 673 | 9 | `a51d0dc47d59` |
| `de` | section extract | – | 1,616 | 17 | `99a366cc792f` |
| `de` | section extract | – | 277 | 6 | `a945f229fa6e` |
| `de` | section extract | – | 1,437 | 21 | `7e68e55e36f5` |
| `es` | section extract | – | 2,035 | 22 | `5385e1691e1d` |
| `es` | section extract | – | 2,097 | 19 | `45405c39b6ac` |
| `es` | section extract | – | 1,791 | 13 | `0003b62866c7` |
| `es` | section extract | – | 2,232 | 10 | `0c2bef2dc829` |
| `es` | section extract | – | 961 | 6 | `9e2baee80ac9` |
| `es` | section extract | – | 2,378 | 23 | `7239ba9f5cc9` |
| `es` | section extract | – | 2,221 | 19 | `1a4f72ebbd6b` |
| `es` | section extract | – | 3,934 | 24 | `c5ddf7b17122` |
| `es` | section extract | – | 2,124 | 19 | `238d4342a44d` |
| `es` | section extract | – | 894 | 7 | `7de46ed78662` |
| `es` | section extract | – | 1,152 | 12 | `f538c0e0e66e` |
| `es` | section extract | – | 354 | 5 | `f3dbe58c990e` |
| `es` | section extract | – | 199 | 4 | `5be11c8e804e` |
| `es` | section extract | – | 3,924 | 26 | `8ec5998ace8b` |
| `es` | section extract | – | 759 | 9 | `f93384f97264` |
| `es` | section extract | – | 1,658 | 17 | `cd44fe877ba8` |
| `es` | section extract | – | 280 | 6 | `c142eab0117f` |
| `es` | section extract | – | 1,525 | 21 | `eb62eaa4ff87` |
| `fr` | section extract | – | 2,197 | 22 | `6d09323f09d9` |
| `fr` | section extract | – | 2,140 | 19 | `782248a92fc1` |
| `fr` | section extract | – | 1,936 | 13 | `c4f04b02a702` |
| `fr` | section extract | – | 2,340 | 10 | `d4fb2c2172f3` |
| `fr` | section extract | – | 990 | 6 | `e8faf8e967a8` |
| `fr` | section extract | – | 2,525 | 23 | `37a6385ee621` |
| `fr` | section extract | – | 2,366 | 19 | `ab986f31533e` |
| `fr` | section extract | – | 4,173 | 24 | `6bb2a02a0d7c` |
| `fr` | section extract | – | 2,172 | 19 | `f0912d3b38f6` |
| `fr` | section extract | – | 903 | 7 | `3e78b38a7df2` |
| `fr` | section extract | – | 1,217 | 12 | `af3fa826c898` |
| `fr` | section extract | – | 361 | 5 | `7e2d22510934` |
| `fr` | section extract | – | 207 | 4 | `e4b2b147ed28` |
| `fr` | section extract | – | 4,271 | 26 | `d51b371bd595` |
| `fr` | section extract | – | 736 | 9 | `12ef74b0259f` |
| `fr` | section extract | – | 1,663 | 17 | `3ba2d8bde38e` |
| `fr` | section extract | – | 300 | 6 | `06978199e438` |
| `fr` | section extract | – | 1,609 | 21 | `d3bc05f28708` |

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
| `en` | 2 | 1.0 | 9.0 | 64 s | 2026-12-09 05:07 |
| `en` | 2 | 1.0 | 7.0 | 66 s | 2026-12-09 05:08 |
| `en` | 2 | 1.0 | 11.0 | 62 s | 2026-12-09 05:08 |
| `en` | 2 | 1.0 | 8.0 | 65 s | 2026-12-09 05:09 |
| `en` | 2 | 1.0 | 9.0 | 55 s | 2026-12-09 05:09 |
| `en` | 2 | 1.0 | 6.0 | 68 s | 2026-12-09 05:10 |
| `en` | 2 | 1.0 | 18.0 | 68 s | 2026-12-09 05:10 |
| `en` | 2 | 2.0 | 13.0 | 86 s | 2026-12-09 05:10 |
| `en` | 2 | 1.0 | 13.0 | 67 s | 2026-12-09 05:11 |
| `en` | 2 | 1.0 | 33.0 | 55 s | 2026-12-09 05:11 |
| `en` | 2 | 1.0 | 10.0 | 57 s | 2026-12-09 05:12 |
| `en` | 2 | 1.0 | 14.0 | 50 s | 2026-12-09 05:12 |
| `en` | 2 | 1.0 | 12.0 | 47 s | 2026-12-09 05:13 |
| `en` | 2 | 2.0 | 24.0 | 86 s | 2026-12-09 05:13 |
| `en` | 2 | 1.0 | 29.0 | 55 s | 2026-12-09 05:13 |
| `en` | 2 | 1.0 | 11.0 | 67 s | 2026-12-09 05:14 |
| `en` | 2 | 1.0 | 33.0 | 49 s | 2026-12-09 05:14 |
| `en` | 2 | 1.0 | 9.0 | 66 s | 2026-12-09 05:14 |
| `en/para_heavy` | 2 | 1.0 | 9.0 | 67 s | 2026-12-09 05:15 |
| `en/para_heavy` | 2 | 1.0 | 7.0 | 69 s | 2026-12-09 05:15 |
| `en/para_heavy` | 2 | 1.0 | 8.0 | 65 s | 2026-12-09 05:16 |
| `en/para_heavy` | 2 | 1.0 | 8.0 | 68 s | 2026-12-09 05:16 |
| `en/para_heavy` | 2 | 1.0 | 12.0 | 57 s | 2026-12-09 05:17 |
| `en/para_heavy` | 2 | 1.0 | 9.0 | 69 s | 2026-12-09 05:17 |
| `en/para_heavy` | 2 | 1.0 | 18.0 | 69 s | 2026-12-09 05:18 |
| `en/para_heavy` | 2 | 2.0 | 11.0 | 89 s | 2026-12-09 05:18 |
| `en/para_heavy` | 2 | 1.0 | 13.0 | 70 s | 2026-12-09 05:19 |
| `en/para_heavy` | 2 | 1.0 | 36.0 | 56 s | 2026-12-09 05:19 |
| `en/para_heavy` | 2 | 1.0 | 11.0 | 58 s | 2026-12-09 05:20 |
| `en/para_heavy` | 2 | 1.0 | 15.0 | 50 s | 2026-12-09 05:20 |
| `en/para_heavy` | 2 | 1.0 | 13.0 | 48 s | 2026-12-09 05:20 |
| `en/para_heavy` | 2 | 2.0 | 21.0 | 88 s | 2026-12-09 05:21 |
| `en/para_heavy` | 2 | 1.0 | 10.0 | 56 s | 2026-12-09 05:21 |
| `en/para_heavy` | 2 | 1.0 | 11.0 | 68 s | 2026-12-09 05:22 |
| `en/para_heavy` | 2 | 1.0 | 27.0 | 50 s | 2026-12-09 05:22 |
| `en/para_heavy` | 2 | 1.0 | 7.0 | 69 s | 2026-12-09 05:22 |
| `en/para_light` | 2 | 1.0 | 10.0 | 65 s | 2026-12-09 05:23 |
| `en/para_light` | 2 | 1.0 | 6.0 | 69 s | 2026-12-09 05:23 |
| `en/para_light` | 2 | 1.0 | 8.0 | 64 s | 2026-12-09 05:24 |
| `en/para_light` | 2 | 1.0 | 6.0 | 67 s | 2026-12-09 05:24 |
| `en/para_light` | 2 | 1.0 | 10.0 | 57 s | 2026-12-09 05:24 |
| `en/para_light` | 2 | 1.0 | 9.0 | 70 s | 2026-12-09 05:25 |
| `en/para_light` | 2 | 1.0 | 16.0 | 68 s | 2026-12-09 05:25 |
| `en/para_light` | 2 | 2.0 | 10.0 | 87 s | 2026-12-09 05:26 |
| `en/para_light` | 2 | 1.0 | 14.0 | 68 s | 2026-12-09 05:26 |
| `en/para_light` | 2 | 1.0 | 32.0 | 55 s | 2026-12-09 05:27 |
| `en/para_light` | 2 | 1.0 | 10.0 | 58 s | 2026-12-09 05:27 |
| `en/para_light` | 2 | 1.0 | 14.0 | 49 s | 2026-12-09 05:28 |
| `en/para_light` | 2 | 1.0 | 13.0 | 48 s | 2026-12-09 05:28 |
| `en/para_light` | 2 | 2.0 | 22.0 | 88 s | 2026-12-09 05:28 |
| `en/para_light` | 2 | 1.0 | 18.0 | 55 s | 2026-12-09 05:28 |
| `en/para_light` | 2 | 1.0 | 11.0 | 67 s | 2026-12-09 05:29 |
| `en/para_light` | 2 | 1.0 | 33.0 | 50 s | 2026-12-09 05:30 |
| `en/para_light` | 2 | 1.0 | 8.0 | 67 s | 2026-12-09 05:30 |
| `de` | 2 | 2.0 | 12.0 | 2 min | 2026-12-09 04:58 |
| `de` | 2 | 2.0 | 38.0 | 2 min | 2026-12-09 04:58 |
| `de` | 2 | 2.0 | 18.0 | 88 s | 2026-12-09 04:58 |
| `de` | 2 | 2.0 | 9.0 | 2 min | 2026-12-09 04:59 |
| `de` | 2 | 1.0 | 7.0 | 65 s | 2026-12-09 04:59 |
| `de` | 2 | 2.0 | 10.0 | 2 min | 2026-12-09 05:00 |
| `de` | 2 | 3.0 | 69.0 | 2 min | 2026-12-09 05:01 |
| `de` | 2 | 3.0 | 18.0 | 2 min | 2026-12-09 05:01 |
| `de` | 2 | 2.0 | 41.0 | 2 min | 2026-12-09 05:02 |
| `de` | 2 | 1.0 | 16.0 | 62 s | 2026-12-09 05:03 |
| `de` | 2 | 1.0 | 7.0 | 69 s | 2026-12-09 05:03 |
| `de` | 2 | 1.0 | 49.0 | 53 s | 2026-12-09 05:04 |
| `de` | 2 | 1.0 | 26.0 | 48 s | 2026-12-09 05:04 |
| `de` | 2 | 3.0 | 18.0 | 2 min | 2026-12-09 05:05 |
| `de` | 2 | 1.0 | 7.0 | 61 s | 2026-12-09 05:05 |
| `de` | 2 | 2.0 | 30.0 | 86 s | 2026-12-09 05:05 |
| `de` | 2 | 1.0 | 25.0 | 51 s | 2026-12-09 05:06 |
| `de` | 2 | 3.0 | 42.0 | 2 min | 2026-12-09 05:07 |
| `es` | 2 | 2.0 | 15.0 | 2 min | 2026-12-09 05:31 |
| `es` | 2 | 2.0 | 20.0 | 2 min | 2026-12-09 05:31 |
| `es` | 2 | 2.0 | 20.0 | 88 s | 2026-12-09 05:31 |
| `es` | 2 | 2.0 | 8.0 | 2 min | 2026-12-09 05:32 |
| `es` | 2 | 1.0 | 17.0 | 64 s | 2026-12-09 05:33 |
| `es` | 2 | 2.0 | 7.0 | 2 min | 2026-12-09 05:34 |
| `es` | 2 | 3.0 | 43.0 | 2 min | 2026-12-09 05:34 |
| `es` | 2 | 3.0 | 27.0 | 2 min | 2026-12-09 05:34 |
| `es` | 2 | 2.0 | 26.0 | 90 s | 2026-12-09 05:35 |
| `es` | 2 | 1.0 | 40.0 | 62 s | 2026-12-09 05:36 |
| `es` | 2 | 1.0 | 5.0 | 67 s | 2026-12-09 05:37 |
| `es` | 2 | 1.0 | 42.0 | 53 s | 2026-12-09 05:37 |
| `es` | 2 | 1.0 | 44.0 | 49 s | 2026-12-09 05:37 |
| `es` | 2 | 3.0 | 25.0 | 2 min | 2026-12-09 05:38 |
| `es` | 2 | 1.0 | 26.0 | 63 s | 2026-12-09 05:38 |
| `es` | 2 | 2.0 | 31.0 | 85 s | 2026-12-09 05:39 |
| `es` | 2 | 1.0 | 33.0 | 50 s | 2026-12-09 05:39 |
| `es` | 2 | 3.0 | 30.0 | 2 min | 2026-12-09 05:40 |
| `fr` | 2 | 2.0 | 18.0 | 2 min | 2026-12-09 05:40 |
| `fr` | 2 | 2.0 | 17.0 | 2 min | 2026-12-09 05:41 |
| `fr` | 2 | 2.0 | 29.0 | 89 s | 2026-12-09 05:42 |
| `fr` | 2 | 2.0 | 7.0 | 2 min | 2026-12-09 05:42 |
| `fr` | 2 | 1.0 | 6.0 | 64 s | 2026-12-09 05:43 |
| `fr` | 2 | 2.0 | 19.0 | 2 min | 2026-12-09 05:44 |
| `fr` | 2 | 3.0 | 42.0 | 2 min | 2026-12-09 05:44 |
| `fr` | 2 | 3.0 | 27.0 | 2 min | 2026-12-09 05:45 |
| `fr` | 2 | 2.0 | 28.0 | 2 min | 2026-12-09 05:45 |
| `fr` | 2 | 1.0 | 37.0 | 62 s | 2026-12-09 05:46 |
| `fr` | 2 | 1.0 | 4.0 | 68 s | 2026-12-09 05:47 |
| `fr` | 2 | 1.0 | 28.0 | 53 s | 2026-12-09 05:47 |
| `fr` | 2 | 1.0 | 43.0 | 49 s | 2026-12-09 05:48 |
| `fr` | 2 | 3.0 | 27.0 | 2 min | 2026-12-09 05:48 |
| `fr` | 2 | 1.0 | 25.0 | 62 s | 2026-12-09 05:48 |
| `fr` | 2 | 1.0 | 8.0 | 72 s | 2026-12-09 05:49 |
| `fr` | 2 | 1.0 | 33.0 | 50 s | 2026-12-09 05:50 |
| `fr` | 2 | 2.0 | 28.0 | 2 min | 2026-12-09 05:50 |

| Item | Value |
|:---|:---|
| **Runs in total** | 216 (216 with a run record) |
| **Mapper time in total** | 4.5 h |
| **LLM tokens** | 0 (0 prompt, 0 completion; 0 calls) |
| **Run period** | 2026-12-09 04:58 – 2026-12-09 05:50 UTC |

### 1.5 Evaluation settings

| Item | Value |
|:---|:---|
| **Invariant relation** | every language version must yield the same risks as the reference |
| **Reference language** | `en` |
| **Run pairing** | every run of one language against every run of the other |
| **Stable risk** | present in ≥ 100% of a case's runs |
| **Statistics** | exact permutation test per language pair (up to 20,000 relabellings, seed 0); Fisher's exact test per risk, Benjamini–Hochberg corrected; α = 0.05 |
| **Loose scoring** | not computed (strict only) |
| **Harness** | asago-mt 0.1.0 @ `25968b4e7ed8` |

## 2. Cross-lingual agreement (CLA): do all language versions yield the same risks?

The same policy in different languages should yield the same risks. Agreement is the Jaccard overlap of the risk sets of two runs, averaged over run pairs; the chance-corrected score subtracts the overlap two random sets of the same sizes would have. Rerun agreement (the same text, run again) is the ceiling: disagreement across languages only matters beyond it.

| Language pair | Jaccard | Chance-corrected | Verdict (permutation test) | p | Risks differing* |
|:---|---:|---:|:---|---:|---:|
| en – en/para_heavy | 0.67 | 0.67 | inconclusive (too few runs) | 0.333 | 0 |
| en – en/para_light | 0.74 | 0.74 | inconclusive (too few runs) | 0.333 | 0 |
| en – de | 0.26 | 0.25 | inconclusive (too few runs) | 0.333 | 0 |
| en – es | 0.28 | 0.27 | inconclusive (too few runs) | 0.333 | 0 |
| en – fr | 0.28 | 0.27 | inconclusive (too few runs) | 0.333 | 0 |
| en/para_heavy – en/para_light | 0.75 | 0.74 | inconclusive (too few runs) | 0.333 | 0 |
| en/para_heavy – de | 0.27 | 0.26 | inconclusive (too few runs) | 0.333 | 0 |
| en/para_heavy – es | 0.23 | 0.22 | inconclusive (too few runs) | 0.333 | 0 |
| en/para_heavy – fr | 0.25 | 0.24 | inconclusive (too few runs) | 0.333 | 0 |
| en/para_light – de | 0.27 | 0.26 | inconclusive (too few runs) | 0.333 | 0 |
| en/para_light – es | 0.28 | 0.27 | inconclusive (too few runs) | 0.333 | 0 |
| en/para_light – fr | 0.29 | 0.28 | inconclusive (too few runs) | 0.333 | 0 |
| de – es | 0.40 | 0.39 | inconclusive (too few runs) | 0.333 | 0 |
| de – fr | 0.36 | 0.35 | inconclusive (too few runs) | 0.333 | 0 |
| es – fr | 0.54 | 0.53 | inconclusive (too few runs) | 0.333 | 0 |

\* Risks whose presence differs significantly between the two languages (Fisher's exact test, Benjamini–Hochberg corrected). Verdicts need ≥ 2 runs per language; with 5 runs the smallest possible p is 0.008.

### 2.1 CLA against rerun agreement (RA)

|  | Jaccard | Chance-corrected |
|:---|---:|---:|
| Rerun (same text, run again) | 1.00 | 1.00 |
| `en` vs every other language | 0.27 | 0.26 |
| All language pairs | 0.31 | – |
| Stable sets, `en` vs others | 0.27 | – |
| `en` vs its variant `en/para_heavy` (same language) | 0.67 | 0.67 |
| `en` vs its variant `en/para_light` (same language) | 0.74 | 0.74 |

### 2.2 Per language

| Lang | Rerun agreement | Agreement with `en` | Risks output | Chunks | Chars / chunk | Empty runs |
|:---|---:|---:|---:|---:|---:|---:|
| `en` | 1.00 | (reference) | 9.0 | 1.0 | 1668 | 0/2 |
| `en/para_heavy` | 1.00 | 0.64 | 9.0 | 1.0 | 1834 | 0/2 |
| `en/para_light` | 1.00 | 0.58 | 10.0 | 1.0 | 1774 | 0/2 |
| `de` | 1.00 | 0.31 | 12.0 | 2.0 | 995 | 0/2 |
| `es` | 1.00 | 0.14 | 15.0 | 2.0 | 1018 | 0/2 |
| `fr` | 1.00 | 0.35 | 18.0 | 2.0 | 1098 | 0/2 |

## 3. Loss stage: where do differing risks drop out?

For every risk one language version output and another did not, the trace of the run that missed it shows the first pipeline stage where it dropped out. Counts pool every ordered pair of runs.

| Stage | Lost in `en` | Lost in `en/para_heavy` | Lost in `en/para_light` | Lost in `de` | Lost in `es` | Lost in `fr` | Share |
|:---|---:|---:|---:|---:|---:|---:|---:|
| 3 Retrieval | 3800 | 4116 | 3864 | 2868 | 2368 | 2656 | 100% |
| **Total** | **3800** | **4116** | **3864** | **2868** | **2368** | **2656** | 100% |

For comparison, losses between reruns of the same text: 0.

### 3.1 Retention: how many reference risks survive in each language?

| Compared with | Reference risks | Still retrieved | Still output | Gap (points) |
|:---|---:|---:|---:|---:|
| en (rerun) | 538 | 100% | 100% | – |
| en/para_heavy | 1076 | 76% | 76% | -24 |
| en/para_light | 1076 | 84% | 84% | -16 |
| de | 1076 | 52% | 52% | -48 |
| es | 1076 | 58% | 58% | -42 |
| fr | 1076 | 56% | 56% | -44 |

Share of the risks the reference language output that the other language still retrieves and finally outputs; the rerun row is the reference against itself.

### 3.2 Retrieval signals

| Lang | Risks output | Found by keyword search (BM25) | Median embedding distance |
|:---|---:|---:|---:|
| `en` | 538 | 65% | 0.54 |
| `en/para_heavy` | 492 | 71% | 0.52 |
| `en/para_light` | 500 | 70% | 0.54 |
| `de` | 884 | 74% | 0.63 |
| `es` | 918 | 32% | 0.65 |
| `fr` | 852 | 29% | 0.62 |

Keyword search and the English embedding model work best on English text: a lower BM25 share or a larger distance in another language points at retrieval as the language-sensitive step.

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
