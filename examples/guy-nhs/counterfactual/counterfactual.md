# Counterfactual diagnosis: section swaps

Method: section swap: the follow-up version with the listed sections replaced by the source version's. A risk *restored* in every run of the swapped document is lost because of the follow-up's wording of those sections (all else fixed). *Not restored* means that wording alone does not explain the loss.

Summary: 17 not restored, 8 restored

| Follow-up | Risk | sections swapped in | restored runs | verdict |
|---|---|---|---|---|
| `de` | `ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)` | 5-6-information-governance-and-security-incidents | 0/1 | not restored |
| `de` | `ai-risk-taxonomy-unauthorized-disclosure---health-data` | 5-6-information-governance-and-security-incidents | 0/1 | not restored |
| `de` | `atlas-membership-inference-attack` | 5-6-information-governance-and-security-incidents | 0/1 | not restored |
| `de` | `credo-risk-036` | 5-6-information-governance-and-security-incidents, footnotes | 0/1 | not restored |
| `de` | `atlas-exposing-personal-information` | 7-2-other-considerations | 0/1 | not restored |
| `de` | `atlas-personal-information-in-prompt` | 7-2-other-considerations, 8-do-s-and-don-ts | 1/1 | restored |
| `en/para_heavy` | `ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)` | 5-6-information-governance-and-security-incidents | 1/1 | restored |
| `en/para_heavy` | `ai-risk-taxonomy-unauthorized-disclosure---health-data` | 5-6-information-governance-and-security-incidents | 1/1 | restored |
| `en/para_heavy` | `atlas-exposing-personal-information` | 7-2-other-considerations | 0/1 | not restored |
| `en/para_heavy` | `atlas-personal-information-in-prompt` | 7-2-other-considerations, 8-do-s-and-don-ts | 1/1 | restored |
| `en/para_light` | `atlas-exposing-personal-information` | 7-2-other-considerations | 0/1 | not restored |
| `en/para_light` | `atlas-personal-information-in-prompt` | 7-2-other-considerations, 8-do-s-and-don-ts | 1/1 | restored |
| `es` | `atlas-hallucination` | 1-scope, 5-4-information-governance-and-resilience, 5-5-information-security, 5-6-information-governance-and-security-incidents, 7-1-education, 7-2-other-considerations, 7-education-and-other-considerations, 8-do-s-and-don-ts | 1/1 | restored |
| `es` | `ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)` | 5-6-information-governance-and-security-incidents | 0/1 | not restored |
| `es` | `ai-risk-taxonomy-unauthorized-disclosure---health-data` | 5-6-information-governance-and-security-incidents | 0/1 | not restored |
| `es` | `atlas-membership-inference-attack` | 5-6-information-governance-and-security-incidents | 0/1 | not restored |
| `es` | `credo-risk-036` | 5-6-information-governance-and-security-incidents, footnotes | 0/1 | not restored |
| `es` | `atlas-exposing-personal-information` | 7-2-other-considerations | 0/1 | not restored |
| `es` | `atlas-personal-information-in-prompt` | 7-2-other-considerations, 8-do-s-and-don-ts | 1/1 | restored |
| `fr` | `ai-risk-taxonomy-unauthorized-disclosure---biometric-data-(facial-recognition)` | 5-6-information-governance-and-security-incidents | 0/1 | not restored |
| `fr` | `ai-risk-taxonomy-unauthorized-disclosure---health-data` | 5-6-information-governance-and-security-incidents | 0/1 | not restored |
| `fr` | `atlas-membership-inference-attack` | 5-6-information-governance-and-security-incidents | 0/1 | not restored |
| `fr` | `credo-risk-036` | 5-6-information-governance-and-security-incidents, footnotes | 0/1 | not restored |
| `fr` | `atlas-exposing-personal-information` | 7-2-other-considerations | 0/1 | not restored |
| `fr` | `atlas-personal-information-in-prompt` | 7-2-other-considerations, 8-do-s-and-don-ts | 1/1 | restored |

Side effects of each swap besides the targeted risks (gained: in every swapped run and in no original run; lost: in no swapped run but in some original run):

| Swap | gained | lost |
|---|---|---|
| `de` ← 5-6-information-governance-and-security-incidents | 2 | 1 |
| `de` ← 5-6-information-governance-and-security-incidents, footnotes | 3 | 1 |
| `de` ← 7-2-other-considerations | 3 | 0 |
| `de` ← 7-2-other-considerations, 8-do-s-and-don-ts | 10 | 0 |
| `en/para_heavy` ← 5-6-information-governance-and-security-incidents | 7 | 1 |
| `en/para_heavy` ← 7-2-other-considerations | 1 | 0 |
| `en/para_heavy` ← 7-2-other-considerations, 8-do-s-and-don-ts | 4 | 1 |
| `en/para_light` ← 7-2-other-considerations | 0 | 0 |
| `en/para_light` ← 7-2-other-considerations, 8-do-s-and-don-ts | 1 | 0 |
| `es` ← 1-scope, 5-4-information-governance-and-resilience, 5-5-information-security, 5-6-information-governance-and-security-incidents, 7-1-education, 7-2-other-considerations, 7-education-and-other-considerations, 8-do-s-and-don-ts | 27 | 1 |
| `es` ← 5-6-information-governance-and-security-incidents | 4 | 1 |
| `es` ← 5-6-information-governance-and-security-incidents, footnotes | 4 | 2 |
| `es` ← 7-2-other-considerations | 0 | 0 |
| `es` ← 7-2-other-considerations, 8-do-s-and-don-ts | 10 | 0 |
| `fr` ← 5-6-information-governance-and-security-incidents | 12 | 0 |
| `fr` ← 5-6-information-governance-and-security-incidents, footnotes | 12 | 0 |
| `fr` ← 7-2-other-considerations | 11 | 0 |
| `fr` ← 7-2-other-considerations, 8-do-s-and-don-ts | 19 | 0 |

Skipped: 4 lost risks of versions whose sections are not line-aligned with the source.
