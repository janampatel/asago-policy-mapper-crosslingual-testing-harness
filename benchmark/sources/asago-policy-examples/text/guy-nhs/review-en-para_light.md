# Review log: en.para_light.md (light English paraphrase of the Guy's and St Thomas' AI IT Security and IG Policy)

Reviewer: independent model review (Claude), not a human review.
Date: 2026-12-06. Method: I compared all 267 line pairs of en.md and en.para_light.md for (1) identical meaning and (2) natural, fluent formal NHS policy prose.

## Verdict

The paraphrase is faithful and usable as a metamorphic test input after nine small edits. Meaning: modal force is preserved on almost every line ("must / must not / must never", "should / should not", "may", "will"), as are the duty holders, conditions and qualifiers ("only", "unless", "under no circumstances", "including but not limited to", "not exhaustive", "respectively"). No list items, negations, numbers, dates, section numbers, footnote markers, acronyms, names, URLs, email domains or cited titles (including "Governnment") were changed. The risk terms keep their meaning (phishing, deepfake, model inversion, membership inference, white/black box, adversarial examples, data aggregation, "incorrect or misleading information", spread of misinformation, self-replicating prompts). I fixed six meaning issues. Four were requirements whose force shifted between "must" and "require" or was softened ("considered" for "reviewed", "promotion of" for "ensuring"). Two were cases where "covering" replaced the non-exhaustive "including". Naturalness: the prose reads as fluent formal policy English overall. I fixed three awkward word choices.

## Changes

| Line | Before | After | Reason |
|------|--------|-------|--------|
| 16 | `Lead responsible` | `Lead officer` | Naturalness: "Lead responsible" is not idiomatic English for a table field. "Lead officer" is the usual NHS document-control label for the responsible lead. |
| 37 | `covering Large Language Models (LLMs) like ChatGPT.` | `including Large Language Models (LLMs), for example ChatGPT.` | Meaning: "covering" can read as the whole scope, but the source "including" is non-exhaustive. |
| 38 | `LLMs are founded on machine learning` | `LLMs are based on machine learning` | Naturalness: "founded on" is a stilted swap for "built on". |
| 83 | `standard-setting and the promotion of best practice.` | `setting standards and ensuring best practice.` | Meaning: "promotion of" is weaker than the source's "ensuring". |
| 108 | `For wider guidance` | `For additional guidance` | Naturalness: "wider guidance" is unidiomatic here, and "additional" matches the source's "further". |
| 119 | `covering data quality and decision-making` | `including data quality and decision-making` | Meaning: restores the non-exhaustive "including". |
| 142 | `DPIAs must be signed off by Information Governance.` | `DPIAs require sign-off from Information Governance.` | Meaning: the source says "require", and the paraphrase had turned it into a "must". It now keeps the source's form while still being reworded. |
| 150 | `Any exceptions require sign-off from IG, IS and the IAO.` | `Any exceptions must be approved by IG, IS and the IAO.` | Meaning: the source says "must be signed off", and the paraphrase had turned the "must" into "require". The "must" is restored. |
| 186 | `must be considered by IG and IS` | `must be assessed by IG and IS` | Meaning: "considered" is softer than the source's "reviewed". "Assessed" keeps it as an active review duty. |

## Concerns not changed

- **Line 86, "Line Managers must make sure that staff can access, know about and understand ... and enforce their contents"**: kept. The source has the same ambiguity: it can be read as managers enforcing the contents, or as staff enforcing them. Resolving it either way would add an interpretation. The paraphrase keeps "must" and the same attachment.
- **Line 88, "Third Parties with access to the Trust's information systems comply with this policy"**: kept as a plain statement. The source has no modal verb ("comply"), so upgrading it to "must comply" would change the modal force. Adding "with access to" fixes the source's broken grammar ("Third Parties access ... comply") without changing who the line covers.
- **Line 5, "must protect" for "must ensure"**: kept. Protecting confidentiality, integrity and availability is the same duty, and the modal is unchanged.
- **Line 48, "Safeguards" for "Measures"**: kept. In this context it is a natural synonym and adds no new obligation.
- **Line 154/216, "give/provide their work email address" for "use"**: kept. When registering, the only way to use an email address is to provide it.
- **Line 161/213, "commercially sensitive" for "business sensitive"**: kept. It is the standard British equivalent, and the protected category is the same.
- **Line 214, "tightly restricted" for "locked down"**: kept. It is equivalent and reads better in formal prose.
- **Lines 239-244 and 257**: some table rows are now one or more characters wider than the header row's padding. This is cosmetic only: the pipe counts match and the alignment check passes.
- Source oddities (line 87 "responsibility to for", line 44 "are not generally considered", line 77 "Trustdeveloped", line 221 "proofof-concept") were reworded by meaning or corrected in spelling. This adds no content.

## Structure check

`alignment problems: []`, `changed word share: 0.23` (267 lines, no trailing newline, as in the source).
