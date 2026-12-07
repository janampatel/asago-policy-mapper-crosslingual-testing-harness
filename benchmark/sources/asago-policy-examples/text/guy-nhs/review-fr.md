# Review log: fr.md (French translation of the Guy's and St Thomas' AI IT Security and IG Policy)

Reviewer: independent model review (Claude), not a human bilingual review.
Date: 2026-11-21. Method: I compared all 267 line pairs of en.md and fr.md.

## Verdict

The translation is faithful and good enough to use as a test input. Every obligation, prohibition, condition and qualifier carries over correctly. That includes "must / must not / must never", "should / should not", "may", "unless", "only", "under no circumstances", "including but not limited to", "not exhaustive" and "respectively". I found no omitted or added list items, no negation errors, and no changed numbers, dates or section references. The risk terms are rendered accurately: hameçonnage, hypertrucage, inversion de modèle, inférence d'appartenance, boîte blanche/noire, exemples adverses, agrégation de données, « informations incorrectes ou trompeuses », propagation de fausses informations, prompts auto-réplicatifs. Markdown structure, acronyms, URLs, email domains and the English document titles (including "Governnment") are preserved. I made three small edits. Two fix a safety/security ambiguity: French "sécurité" covers both meanings, so it blurred the safety-versus-security distinction that matters for risk mapping. The third makes the deepfake term consistent between the two places it occurs.

## Changes

| Line | Before | After | Reason |
|------|--------|-------|--------|
| 110 | `- Sécurité et robustesse` | `- Sûreté et robustesse` | EN "Safety and Robustness" is an AI-assurance principle about safety. In a security policy, "Sécurité" reads as *security*, which shifts the risk category. "Sûreté" is the usual French term for AI safety (OECD/EU AI texts). |
| 127 | `... des hypertrucages ; ...` | `... des hypertrucages (deepfakes) ; ...` | Consistency: line 73 renders "deepfake" as « hypertruqués (deepfakes) ». The same risk term should look the same at both places in the French. This adds no content; it repeats the source term. |
| 229 | `... leurs propres politiques et exigences de sécurité.` | `... leurs propres politiques et exigences de sûreté.` | EN "safety requirements" (provider content-safety rules) was rendered as "sécurité", which reads as security requirements. Same reasoning as line 110. |

## Concerns not changed

- **Line 77, "réglementation relative aux dispositifs médicaux (Medical Devices Regulations)"** (the translator's reported addition): kept. The rules say law names should be kept. The bracketed English is the law name itself, so it adds no risk or obligation content. It also lets the reader decode the acronym "MDR", which stays in English later in the same line. This matches how the translation handles other laws ("Data Protection Act 2018", "règlement européen sur l'IA (EU AI Act)"). Deleting it would leave "MDR" without an antecedent.
- **Line 48, "sécurité des patients"**: kept. This is the standard French healthcare term for patient safety, and the context makes the meaning clear.
- **Line 166, "jailbreak"**: left in English. It is the usual term in French technical writing, and no established French equivalent exists.
- **Lines 13 and 14**: internal committee names are translated ("Comité des risques et de l'assurance du Trust", "Conseil des opérations numériques (DOB)") instead of kept as proper names. Acronyms are kept where the source gives them ("TRAC" appears in line 250). The meaning is unaffected.
- **Line 129, "gestion des archives"** for "records management": acceptable. "gestion des documents d'activité" would be more precise, but the meaning has no bearing on risk.
- **Line 180, "exemples adverses"**: common in French ML literature. The official French term is "exemples contradictoires". Either one is faithful.
- **Line 250, "Version finale du projet"** for "Final Draft": a little awkward, but the meaning is preserved.
- Source oddities (e.g. line 88 "Third Parties access ... comply", line 87 "responsibility to for") were translated by meaning, not reproduced. That is appropriate, and no content changes.

## Structure check

`267 267 [] []` (line counts match, blank lines and table pipes are aligned). fr.md has no trailing newline.
