# Review log: de.md (German translation of en.md, Guy's and St Thomas' AI IT Security and IG Policy)

Reviewer: independent model review (Claude), not a human bilingual review.
Date: 2026-11-21

## Verdict

I compared all 267 line pairs of en.md and de.md one by one. The German translation is faithful in content and I found no errors that called for an edit. Every obligation, prohibition and recommendation keeps its modal force: must/muss, must not/darf nicht or dürfen keine, should/sollte, may split into dürfen or kann. Qualifiers survive ("including but not limited to", "unless", "only", "never", "not exhaustive", "if not approved"). Negations are correct. Every risk statement is fully present: phishing, deepfakes, credential theft, exfiltration, data aggregation, inadvertent disclosure of personal data through outputs, self-replicating prompts/worms, model inversion, membership inference, white/black box attacks, adversarial examples, misinformation, "incorrect or misleading information that can appear correct", storage in non-UK-GDPR countries, provider monitoring of conversations, and over-reliance (human verification, fact-checking). These risk terms are translated with the usual German technical equivalents and used the same way throughout. Section numbers, references, dates, URLs, email domains, acronyms, product and organisation names, and English document titles (including "Governnment") are kept. I checked the flagged choices ("UNBEDINGT" for DO, present tense for "will", "Unter keinen Umständen sollten", F&E, the SIRO role translation with committee names kept in English) and they are acceptable (see concerns below). Structure is intact: 267/267 lines, blank lines aligned, pipe counts equal, list and heading markers equal, numeric tokens equal per line, no trailing newline.

## Changes

| Line | Before | After | Reason |
|------|--------|-------|--------|
| - | - | - | No changes made. No line had a content error (omission, addition, modal shift, negation error, wrong term, wrong number or reference). |

## Remaining concerns (not changed)

1. **Lines 221, 227, 234, "DO …" → "UNBEDINGT".** The English capitalised "DO" is an emphatic imperative, and the German "Denken Sie UNBEDINGT daran" / "Stellen Sie UNBEDINGT sicher" matches that emphasis without turning a recommendation into a new legal obligation. The bare English imperatives are directive already. One small mismatch: line 234 has a lowercase "Do ensure" in English but uppercase "UNBEDINGT" in German. That adds a little typographic emphasis. The meaning is unchanged, so I left it.
2. **Line 110, "Safety and Robustness" → "Sicherheit und Robustheit".** German "Sicherheit" covers both safety and security, so a tool could read this item as a security principle. This is the standard German rendering and the context (UK AI-assurance principles) makes it clear. Adding "(Safety)" would be content the source lacks, so I left it. The same applies to "safety of patients" on line 48, where the context settles it.
3. **Line 59, "General Data Protection Regulations (UK-GDPR)" → "Datenschutz-Grundverordnung (UK-GDPR)".** This translates a law name, which strictly departs from the keep-law-names rule. The acronym UK-GDPR is kept and the German name is the established equivalent, so meaning is preserved. Line 61 ("Vorschriften zu Netz- und Informationssystemen (NIS)") is similar.
4. **Line 229, "information you post" → "veröffentlichten Informationen".** This echoes the "public website" analogy on line 228. "Eingegebenen" would be more neutral, but the risk meaning (data exposure to the provider's staff) is unchanged.
5. **Line 160, "NHS value sharing frameworks" → "Value-Sharing-Rahmenwerke des NHS".** English is partly kept inside a German compound. It is understandable and not a meaning error.
6. **Line 135, "Robot accounts" → "Roboterkonten".** A literal rendering ("Bot-Konten" would be more idiomatic). It is not meaning-changing.
7. **Line 220, "correct due diligence" → "erforderliche Sorgfaltsprüfung".** A slight nuance shift (correct vs required). The prohibition itself is intact.
