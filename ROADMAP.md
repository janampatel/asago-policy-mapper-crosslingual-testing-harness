# Roadmap

What the harness does today is in the [README](README.md); results so far are in
[docs/findings-guy-nhs.md](docs/findings-guy-nhs.md) and [examples/](examples/README.md). This is
what comes next, roughly in priority order. Feedback and help are welcome, especially from the
asago team.

## Make the results conclusive

1. **Human review of the test texts.** The German, French and Spanish translations and the two
   English paraphrases of the Guy's and St Thomas' policy have had an independent *model* review
   for meaning (and, for the paraphrases, naturalness), not yet a human one. A bilingual reviewer
   per language, and a native English reader for the paraphrases, would check them line by line,
   starting with the lines behind the ground-truth risks a version loses (`detailed_results.md`
   quotes them). Every report flags this until it is done.
2. **Full-pipeline runs with a rerun baseline.** The full-pipeline result (local Llama 3.3 70B) has
   one run per language, so LLM noise and language effects cannot be told apart, and it predates
   upstream `main`. Five runs per version on `main`, with the documented OpenAI setup
   (`configs/frozen-openai.yaml`) and including the paraphrases, would let the statistical tests
   give verdicts and show whether the LLM stages undo the wording sensitivity seen in retrieval.
3. **Understand the low precision.** No run passes upstream's bar (recall ≥ 0.80 and precision
   ≥ 0.60); precision is about 0.44 even for English. The loose evaluation finds most English
   outputs close to some ground-truth risk, which suggests the ground truth may be incomplete. A
   judged sample of the extra risks would say which it is.
4. **Validate the loose evaluation.** Its relations and thresholds (hierarchy distance ≤ 2, cosine
   ≥ 0.70, one-to-one matching) were set by reading samples. People labelling the near-miss pairs
   as acceptable substitutes or not would back the defaults with an agreement figure. First, a
   catalogue snapshot matching mapper `ca4309a` (`catalogue-snapshot` taking `--nexus-base-dir`).

## Continuous evaluation

5. **Richer CI.** The workflow evaluates every new upstream commit LLM-free against a baseline.
   Next: show the JUnit results (`results.xml`, `gate-results.xml`) as test results on the run
   page; include the two paraphrases (a refreshed baseline, longer runs); gate loose recall too; a
   weekly full-pipeline job; and, with the asago team's agreement, the same workflow inside
   asago-policy-mapper's own CI ([docs/ci.md](docs/ci.md)).
6. **Confidence intervals** for the headline numbers (bootstrap over runs), shown in `report.md`.

## Broader coverage

7. **More policies.** `rdash-nhs`, the second healthcare policy in upstream's examples, is next,
   following the `guy-nhs` template (`benchmark/sources/asago-policy-examples/text/guy-nhs/`).
   Policies are added once their authors' terms allow republishing them here.
8. **More meaning-preserving perturbations** on the paraphrase pattern: reordering independent
   sections, a different document format, a policy split into parts. Each is a new variant; the
   analysis already compares any number of versions.
9. **Context relations whose expected change is not "none"**: the same policy for a different use
   case, region or regulation. The case schema already has these fields and the `changes`,
   `superset` and `subset` relation kinds; the analysis handles `invariant` so far.
