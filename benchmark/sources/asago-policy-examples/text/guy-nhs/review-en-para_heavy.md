# Review log: en.para_heavy.md (heavy same-language paraphrase of the Guy's and St Thomas' AI IT Security and IG Policy)

Reviewer: independent model review (Claude), not a human review.
Date: 2026-12-06. Method: I compared all 267 line pairs of en.md and en.para_heavy.md, reading each pair for meaning (modal force, duty holder, conditions, qualifiers, negations, names, numbers, references) and for naturalness as formal NHS policy prose. I then listed every line whose modal or obligation words differ (script over must/should/may/can/could/will/required/permitted/never/mandatory/duty/advisable) and checked each by hand.

## Verdict

After the edits below, the paraphrase is faithful and natural enough to use as a metamorphic test input. Meaning: every requirement, prohibition, recommendation and permission keeps its force and its duty holder. "only", "unless", "under no circumstances", "including but not limited to", "not exhaustive" and "respectively" are all preserved, and no list item is added or dropped. Numbers, dates, section and reference numbers, footnote markers, acronyms, URLs, email domains, law, organisation and product names, and cited titles (including "Governnment") are unchanged. Risk terms (phishing, deepfake, model inversion, membership inference, white/black box attacks, adversarial examples, data aggregation, misinformation spread, self-replicating prompts, jailbreak) keep their meaning. I found three meaning problems. Line 155 turned a statement of what LLMs can do ("can sometimes generate") into "may produce". Line 158 reversed the recommendation so that it was about other sources rather than about how LLMs are used. Line 48 added "several". Naturalness: most lines read as fluent policy prose. I fixed thirteen lines that used clumsy passives ("must be guarded against by the Trust", "is not permitted to be used", "are required to be monitored"), a misplaced phrase ("At the Trust, this policy..."), an ambiguous pronoun, a stilted table label, or a list placed before its verb.

## Modal force

Counts after the fixes (original vs paraphrase): "must" 42 vs 33, "must not" 7 vs 5, "should" 14 vs 13, "may" 16 vs 17 (excluding the date "May 2024"). Every line where a modal or obligation word changed:

- **5** must ensure -> "is required to safeguard": requirement kept.
- **33** "to enable a risk-based approach" -> "so that ... can be approached on a risk basis": purpose clause, no new permission.
- **48** "Measures are required" -> "Measures are needed": descriptive statement in both, not a duty. Kept.
- **54** must meet -> "must meet" (an interim "is required to satisfy" was reworded): requirement kept.
- **72** "malicious AI use cases" -> "ways in which AI can be put to malicious use": description of capability, kept.
- **77** "may constitute ... and therefore require CE/UKCA marking" -> "may count as ... in which case CE/UKCA marking is required": possibility and consequent requirement both kept.
- **86** must ensure / [must] enforce -> "are required to make sure ... are also required to enforce": requirement kept for both duties, same holder (Line Managers).
- **100** "a HLD must be produced" -> "a HLD is required": requirement kept.
- **108** "to review" -> "can be reviewed": purpose clause, no new permission.
- **123** must be monitored -> "is mandatory": requirement kept.
- **130** must not be used -> "No AI technology ... is permitted to use": prohibition kept.
- **138** must have -> "is required to have": requirement kept.
- **154** "can only be done post DPIA approval" -> "are possible only once a DPIA has been approved": the "only" condition is kept.
- **155** "can sometimes generate ... that can appear correct" -> paraphrase had "may produce": fixed to "can produce" (see Changes); "can appear" -> "seems": kept.
- **166** must never be used -> "is never permitted": absolute prohibition kept.
- **174** The Trust must guard -> "It is the Trust's duty to guard": requirement kept, same holder.
- **198** "have the potential to enhance" -> "could potentially enhance"; "potential risks and benefits" -> "risks and benefits they may bring": both express potential, not permission. Kept.
- **215** must not be used -> "is not permitted": prohibition kept.
- **218** "will require" -> "would need": describes the solution, not a duty. Kept.
- **231** should be documented -> "It is advisable to document": recommendation kept.
- All other "must", "must not", "should", "should not", "may" and "will" are on the same line as in the original, with the same force (for example 104, 143, 150, 172 and 225 keep "must" in restructured sentences).

**Extra "may"s:** before the fixes the paraphrase had two "may"s that the original line does not have. Line 155 ("they may produce" for "can sometimes generate") could be read as hedging or permission, so I changed it back to "can". Line 198 ("risks and benefits they may bring") renders "potential", so it is kept. No other new "may" exists, and every remaining "may" in the paraphrase sits on a line that has "may" in the original with the same force (77, 125 x2, 131, 160, 167, 168, 170, 192, 199, 203 x2, 208, 222, 229).

## Changes

| Line | Before | After | Reason |
|------|--------|-------|--------|
| 5 | `... to support the Trust's Artificial Intelligence (AI) Policies to come.` | `... to support the Trust's future Artificial Intelligence (AI) Policies.` | Naturalness: "Policies to come" is stilted. |
| 16 | `\| Lead with responsibility \| ...` | `\| Lead responsible \| ...` | Naturalness: "Lead with responsibility" is not a natural label for "Responsible Lead". |
| 26 | `At the Trust, this policy deals with the ways in which Artificial Intelligence (AI) bears on Information Governance and Information Security.` | `This policy addresses how Information Governance and Information Security apply to Artificial Intelligence (AI) at the Trust.` | Naturalness: the fronted "At the Trust" attached to the policy rather than to AI use, and "bears on" was wordy. |
| 38 | `Because the data sets used to train LLMs are huge, they are given the name "large."` | `The huge data sets used to train LLMs are what give them the name "large."` | Naturalness: "they" was ambiguous between the data sets and the LLMs. |
| 48 | `There are several reasons why the deployment and use of AI call for measures, including but not limited to: ...` | `Measures are needed when AI is deployed and used, for reasons that include but are not limited to: ...` | Meaning: "several" was added and does not fit with an open "including but not limited to" list. |
| 54 | `... the Trust is required to satisfy security requirements.` | `... the Trust must meet security requirements.` | Naturalness: "required to satisfy ... requirements" is repetitive. Force unchanged. |
| 104 | `- Security by design must be ensured by including appropriate and relevant Technical security / organisational measures in contracts. The Trust Third Party Security Policy gives further information.` | `- To ensure security by design, contracts must include appropriate and relevant Technical security / organisational measures. Further information is given in the Trust Third Party Security Policy.` | Naturalness: clumsy passive. |
| 106 | `Static and dynamic testing of code should be carried out to confirm ...` | `Code should undergo static and dynamic testing to confirm ...` | Naturalness: heavy nominal passive. |
| 123 | `- 5.3.1 For security purposes, AI solutions are required to be monitored.` | `- 5.3.1 Monitoring of AI solutions for security purposes is mandatory.` | Naturalness: "are required to be monitored" is clumsy. Requirement unchanged. |
| 143 | `- 5.4.2 Regulatory compliance: data privacy; ... FOI; etc. must all be considered in every development and procurement.` | `- 5.4.2 Regulatory compliance: in all development and procurement, account must be taken of data privacy; ... FOI; etc.` | Naturalness: a long list placed before its passive verb was hard to read. |
| 150 | `... data marked as Sensitive/Highly Sensitive or restricted is not permitted to be used in AI solutions.` | `... data marked as Sensitive/Highly Sensitive or restricted must not be used in AI solutions.` | Naturalness: "is not permitted to be used" is a clumsy passive. The restructuring (fronted "Unless" clause) is kept. |
| 155 | `At times they may produce information that is wrong or misleading ...` | `At times they can produce information that is wrong or misleading ...` | Meaning: the original states a capability ("can sometimes generate"). "may" adds hedging or a possible permission reading. |
| 158 | `- Other sources of information, such as clinical guidelines and medical textbooks, should be used together with LLMs.` | `- When LLMs are used, they should be combined with other sources of information, such as clinical guidelines and medical textbooks.` | Meaning: the reversal made the recommendation about using other sources and implied that LLMs are used. The original recommends how LLMs are used. |
| 166 | `- 5.5.1 Security controls at the Trust must never be circumvented by means of AI tooling.` | `- 5.5.1 Using AI tooling to circumvent security controls at the Trust is never permitted.` | Naturalness: awkward passive with "by means of". The absolute prohibition is unchanged. |
| 174 | `- 5.5.6 Security risks specific to AI solutions must be guarded against by the Trust, including but not limited to:` | `- 5.5.6 It is the Trust's duty to guard against security risks specific to AI solutions, including but not limited to:` | Naturalness: passive with an agent phrase, and "including" was left hanging after "by the Trust". |
| 222 | `Remember that what is entered into an LLM may be held by it insecurely, ...` | `Remember that an LLM may itself keep any information entered into it in an insecure way, ...` | Naturalness: "may be held by it" is a clumsy passive. "may" matches the original "may store". |

## Concerns not changed

- **Line 87**: "Responsibility for data security lies with all Staff, as does the appropriate handling of any data that AI tools process." The source is broken ("have a responsibility to for ... and handle"). The paraphrase reads the duty to handle data as part of the responsibility, which is the most plausible reading. Kept.
- **Line 88**: "Third Parties with access to ... comply with this policy" keeps the source's indicative "comply" rather than turning it into "must". Kept, because strengthening it would add force.
- **Line 118**: "Evaluation and AI Lifecycle" -> "The AI Lifecycle and its evaluation". The source is ambiguous and the paraphrase picks one reading, but the risk content is the same.
- **Line 172**: "Trust data must not be used by AI security tools for their machine learning models" is passive but reads acceptably. Rewording it as "train on" would narrow "use".
- **Line 199**: "AI tools may be used to help you" (passive for "You may use") keeps the permission and its scope.
- **Line 202**: "Presenting AI-generated work as your own" for "Passing off work generated by AI": this is the plain meaning of "passing off", not an addition.
- **Line 231**: "It is advisable to document and standardise" for "should be documented and standardised": an equivalent recommendation.
- **Lines 9-22, 239-261 (tables)**: labels are reworded and column padding is collapsed. The pipes per line match, and values, dates and titles are unchanged.
- **Line 110 etc.**: list items reordered within a line ("Robustness and Safety", "Redress and Contestability"). No item is lost.

## Structure check

`alignment problems: []`, `changed word share: 0.34` (267 lines in both files, no trailing newline, as in the source).
