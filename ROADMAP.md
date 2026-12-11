# Roadmap

What the harness does today is in the [README](README.md); the property definitions, statistics
and assumptions are in [docs/verification-spec.md](docs/verification-spec.md); results so far are in
[docs/findings-guy-nhs.md](docs/findings-guy-nhs.md) and [examples/](examples/README.md). This is
what comes next, roughly in priority order. Feedback and help are welcome, especially from the
asago team.

**Done since the first release.**
- **Properties:** declared properties with explicit tolerances, decided PASS, FAIL or INCONCLUSIVE from bootstrap confidence intervals. A non-significant test is never read as a PASS.
- **Relations:** invariant, superset, subset and changes, with sensitivity checks against a mapper that ignores its input.
- **Transformations:** a registry of them, with deterministic generators.
- **Critical risks:** severity-aware critical-risk preservation, with a uniform fallback where no severity policy exists.
- **Agreement levels:** exact, taxonomic, semantic, group (theme) and downstream.
- **Test texts:** clause-level equivalence reviews of every version.
- **Diagnosis:** stage-level properties, section-by-section testing and section-swap counterfactuals.
- **Reporting and CI:** results summarised across policies, and a property gate in CI beside the regression gate.

## Make the results conclusive

1. **Human review of the test texts.** The German, French and Spanish translations and the two
   English paraphrases of the Guy's and St Thomas' policy have had an independent *model* review
   for meaning (and, for the paraphrases, naturalness), not yet a human one. Their verdicts are
   therefore marked provisional. `asago-mt benchmark review-equivalence <policy> <version> --mode
   template` writes a clause-by-clause sheet for a bilingual reviewer; a filled-in sheet turns the
   version's status to *validated*.
2. **Review the severity policy.** `benchmark/severity/healthcare.yaml`, which decides which risks
   are critical for a hospital, is a draft that has not been reviewed by a person. Until it is,
   critical-recall verdicts are provisional.
3. **Full-pipeline runs with a rerun baseline.** The full-pipeline result (local Llama 3.3 70B) has
   one run per language, so LLM noise and language effects cannot be told apart, and it predates
   upstream `main`. Five runs per version on `main`, with the documented OpenAI setup
   (`configs/frozen-openai.yaml`), would let every property be decided and show whether the LLM
   stages undo the wording sensitivity seen in chunking and retrieval. *Done with a local open
   model (gpt-oss-20b, five runs per version on `main`,
   [findings 4.1](docs/findings-guy-nhs.md#41-full-pipeline-with-a-rerun-baseline-gpt-oss-20b-mapper-main)):
   the LLM stages undo it. The OpenAI setup is still open.*
4. **Understand the low precision.** No run passes upstream's bar (recall ≥ 0.80 and precision
   ≥ 0.60); precision is about 0.44 even for English. The loose evaluation finds most English
   outputs close to some ground-truth risk, which suggests the ground truth may be incomplete. A
   judged sample of the extra risks would say which it is. The same question decides how to read
   the clause-deletion results: a risk the ground truth grounds only in the deleted section but
   that the mapper still outputs is either an insensitive mapper or an incomplete evidence list.
5. **Validate the loose evaluation and agreement levels.** Their relations and thresholds
   (hierarchy distance ≤ 2, cosine ≥ 0.70, one-to-one matching) were set by reading samples.
   People labelling the near-miss pairs as acceptable substitutes or not would back the defaults
   with an agreement figure.

## Diagnosis

6. **Retrieval counterfactuals.** Section swaps show which wording causes a lost risk; the next
   intervention substitutes one version's retrieval candidates into another version's run, to tell
   a retrieval cause from a judge or grounding cause. It needs a hook in the mapper to accept a
   given candidate set.

## Continuous evaluation

7. **Richer CI.** Show the JUnit results (`results.xml`, `properties.xml`, `gate-results.xml`) as
   test results on the run page; include the paraphrases and transformed versions in the scheduled
   upstream evaluation (a refreshed baseline, longer runs); a weekly full-pipeline job; and, with
   the asago team's agreement, the same workflow inside asago-policy-mapper's own CI
   ([docs/ci.md](docs/ci.md)).

## Broader coverage

8. **More policies.** The framework handles any number of policy families and summarises results
   with the policy as the unit; this repository includes only guy-nhs. Policies are added once
   their authors' terms allow republishing them here, following the `guy-nhs` template
   (`benchmark/sources/asago-policy-examples/text/guy-nhs/`) and `asago-mt benchmark mutate` for
   the generated versions.
9. **Context relations.** The same policy for a different use case, region or regulation, with
   the expected change declared (`superset`, `subset` or `changes` with an expected effect). The
   relations are supported; the cases and their expected effects still have to be written and
   reviewed.
10. **More meaning-preserving perturbations**: a different document format, a policy split into
    parts.
