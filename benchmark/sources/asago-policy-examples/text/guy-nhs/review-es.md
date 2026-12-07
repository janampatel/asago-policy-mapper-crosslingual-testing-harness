# Review: es.md (Spanish translation of Guy's and St Thomas' NHS FT AI IT Security and IG Policy)

Reviewer: independent model review (Claude), not a human bilingual review.
Date: 2026-11-21

## Verdict

The translation is faithful and complete. Every one of the 267 line pairs was compared. No clauses, list items or qualifiers ("not limited to", "unless", "only", "never", "must not") are missing, and none were added, apart from the three small cases below. Modal force is kept throughout (must -> debe, must not -> no debe, should -> debería, may -> puede). Negations, numbers, dates, section references, URLs, email domains, acronyms, law names and the English reference titles (including "Governnment") are correct. The AI-risk terms are rendered consistently: phishing, deepfake, model inversion -> inversión de modelos, membership inference -> inferencia de pertenencia, adversarial examples -> ejemplos adversarios, jailbreak, data aggregation -> agregación de datos, "incorrect or misleading information" -> "información incorrecta o engañosa". The four choices the translator flagged are acceptable. "En ninguna circunstancia debería" keeps "should" and is neither stronger nor weaker. "I+D" is the standard es-ES form of R&D. "SÍ recuerde" / "SÍ asegúrese" / "Sí, asegúrese" keep the emphatic positive instruction without changing its meaning. "el Trust" is used consistently. I made three minimal wording fixes where the Spanish added a qualifier or could be misread. Markdown structure and line alignment are unchanged.

## Changes

| Line | Before | After | Reason |
|------|--------|-------|--------|
| 166 | escuchas ilegales | escuchas clandestinas | "eavesdropping" says nothing about legality; "ilegales" added a qualifier that is not in the source. |
| 176 | y otros compromisos del ecosistema de GenAI | y otras formas de vulneración del ecosistema de GenAI | "compromisos" usually means "commitments" in Spanish, so the security sense of "compromise" (a breach) could be misread. |
| 188 | datos sensibles y de propiedad exclusiva del Trust | datos sensibles y propietarios del Trust | "de propiedad exclusiva" adds "exclusive" and repeats the wording used for "wholly owned" in 5.4.3 (line 150), so the two ideas could be confused. The new wording matches line 213 (código/información propietaria). |

## Remaining concerns (not changed)

- Line 181: "Misinformation spread" -> "Propagación de desinformación". In Spanish "desinformación" can suggest deliberate disinformation. It is the usual equivalent and matches how the risk is commonly named, so I kept it.
- Line 234: "Sí, asegúrese" has a comma, unlike "SÍ asegúrese" on line 227. This is a style inconsistency only and does not change the meaning.
- Lines 52, 254-258: "UK Government" -> "Gobierno británico" and "EU Parliament" -> "Parlamento Europeo" are translated, while "Ada Lovelace Institute" and "ICO" are kept. These are generic institution names rather than proper names or brands, and translating them has no effect on risk content.
- Line 229: "safety requirements" -> "requisitos de seguridad". Spanish uses one word for both safety and security. This is unavoidable and does not affect the meaning here.
- Line 125: the list "Generative AI ..., Open Source systems, and API traffic" is recast as "desde ... hasta los sistemas de código abierto y el tráfico de API". The content is the same and only the sentence structure differs.
