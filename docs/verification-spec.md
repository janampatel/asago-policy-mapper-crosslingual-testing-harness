# Property verification: definitions, assumptions, interpretation

This is the specification of what `asago-mt` means when it reports that a property
**PASSES**, **FAILS** or is **INCONCLUSIVE**. The code is in `src/asago_mt/properties/` and the
interval functions are in `src/asago_mt/stats.py`.

## What is and is not verified

The framework verifies **behavioural properties of the observable pipeline**: relations between
the outputs of executions on related inputs, under stated statistical and semantic
assumptions. It does **not** verify the internal correctness of the mapper or of any language
model in it. There are three different activities, and they should not be confused:

| Activity | Question | Here? |
|---|---|---|
| Formal verification of an implementation | Does the code satisfy its specification for all inputs? | no |
| Behavioural property verification | Do observed executions support a declared relation between related inputs, within a tolerance, at a stated confidence? | **yes** |
| Empirical testing | Did these runs show a difference? | yes, as evidence |

A PASS is a statement about the benchmark inputs, the pipeline configuration and the runs that
were observed. It is not a guarantee for other inputs.

## Property specification

A property is a `PropertySpec` (YAML or Python):

```yaml
properties:
  - id: language_invariance
    name: Cross-lingual risk invariance
    relation: invariant            # invariant | changes | superset | subset
    transformation: translation    # an ID from the transformation registry (below)
    output: {type: risk_set}
    tolerance:
      jaccard_drop: 0.05           # ε (invariant; for changes: outside the expected scope)
      metric: jaccard              # or chance_corrected_jaccard
      risk_presence_diff: null     # ε_r, optional
      containment_drop: 0.05       # ε_c (superset, subset)
      min_effect: 0.5              # δ (expected effects)
      effect: all                  # all | any testable expected item must show the effect
      agreement_level: exact       # exact | taxonomic | semantic | downstream (what jaccard_drop compares)
      critical_recall: null        # overrides the severity policy's requirement (see "Severity")
    statistics:
      confidence_level: 0.95
      min_runs: 5
      deterministic_min_runs: 2
      bootstrap_resamples: 2000
      seed: 0
```

When `replay` is given no `--properties` file, it uses one built-in property per registered
transformation, with that transformation's relation and the defaults above
(`language_invariance`, `paraphrase_invariance`, `reorder_invariance`, `formatting_invariance`,
`clause_deletion`, `clause_addition`, `negation_sensitivity`, ...).

A spec applies to every comparison whose transformation it names. A case's transformation is
the one it declares (`transformation:` in the case file). Without one, it is inferred: a
different language is a `translation`; a same-language variant whose name starts with `para` is
a `paraphrase`; any other is a `same_language_variant`. A spec whose `relation` contradicts the
relation the cases declare is a **configuration error**: it is listed under `errors` and not
evaluated.

## Transformations

| ID | Preserves meaning | Relation | Made by | Reported as |
|---|---|---|---|---|
| `translation` | yes | invariant | model or person | MR1 |
| `paraphrase` | yes | invariant | model or person | MR2 |
| `same_language_variant` | yes | invariant | person | MR3 |
| `section_reorder` | yes | invariant | deterministic generator | MR4 |
| `formatting` | yes | invariant | deterministic generator | MR5 |
| `clause_delete` | no | subset | deterministic generator | MR6 |
| `clause_add` | no | superset | deterministic generator | MR7 |
| `negation` | no | changes | person | MR8 |
| `restriction_strengthen` | no | changes | person | MR9 |
| `restriction_weaken` | no | changes | person | MR10 |
| `exception_insert` | no | changes | person | MR11 |

`asago-mt benchmark mutate` makes a new version. For a deterministic transformation it runs the
generator; for one made by a person or a model it takes the edited text. It writes the text,
appends a provenance entry (transformation, parameters, source hash, generator version, expected
effect) to `provenance.yaml`, and rebuilds the family. `asago-mt benchmark verify` regenerates
every deterministic version from its provenance and fails if the text differs or the source has
changed since.

A meaning-changing version needs an **expected effect**. For `clause_delete` it is derived
from the ground truth when there is one: the risks whose every evidence quote lies in the deleted
lines should disappear. Risks with a quote elsewhere, or a quote that cannot be located, are not
expected to change. This assumes the ground truth's evidence is **exhaustive**: if the remaining
text also supports a risk but the ground truth does not quote it, the mapper is right to keep it,
and a failed expected disappearance says as much about the ground truth's evidence as about the
mapper. Read failures of these expected effects with that in mind. For other transformations a person declares it, and `reviewed: false` marks
an effect nobody has checked yet. Gold labels of a meaning-changing case are the source's gold
adjusted by the expected effect, and are marked as placeholders unless the effect was reviewed.

## Relations

A relation is declared in both case files: `A.siblings[B].kind = superset` means M(A) ⊇ M(B),
and B must declare `subset` back. `invariant` and `changes` are declared the same way on both
sides. The expected effect is declared on the follow-up side only. The loader rejects relations
that are not declared back as their reverse, an expected effect on an invariant relation or on
both sides, a superset that expects risks to disappear (or a subset that expects risks to
appear), a `changes` relation without an expected effect, unknown transformations, and a
transformation whose meaning-preservation contradicts the declared relation.

| Relation | Expected | Checks |
|---|---|---|
| `invariant` | M(x) ≈ M(x′) for a meaning-preserving x → x′ | `jaccard_drop` (below) |
| `superset` | M(x) ⊆ M(x′): x′ adds a requirement | `containment_drop` of x in x′; expected effect, if declared |
| `subset` | M(x′) ⊆ M(x): x′ removes a requirement | `containment_drop` of x′ in x; expected effect, if declared |
| `changes` | the declared change, and nothing else | expected effect; `jaccard_drop` outside the expected scope |

**Meaning-changing cases are kept apart.** A case made by a meaning-changing transformation is
*derived*. It never enters an invariant family, the agreement measures, the statistical tests,
localisation or the ground-truth section, whose numbers therefore stay what they were. It is
evaluated by its declared relation only, and it gets its own row in the metamorphic-relations
table (MR6 and up), whose result comes from the property verdict.

### Containment (superset, subset)

Let X be the side that should be contained and Y the side that should contain it. Retention
R(X → Y) = Σ|x ∩ y| / Σ|x| over every (x, y) run pair is compared with how well X's own reruns
retain each other, R_rerun(X), over ordered pairs of distinct runs. The property requires

    R_rerun(X) − R(X → Y) ≤ ε_c

and is decided like invariance: bootstrap interval over runs, PASS when the interval
lies at or below ε_c, FAIL when it lies above, exact for identical reruns. When X has no risks
in any run, containment is vacuous and INCONCLUSIVE.

### Expected effect (sensitivity)

For each expected risk, or catalogue group (present in a run when any of its risks is), the
presence rates p_S (source) and p_F (follow-up) give the change d = p_F − p_S for an expected
appearance and d = p_S − p_F for an expected disappearance. With Newcombe's interval [L, U] for
d and the minimum effect δ:

* **PASS** if L ≥ δ; **FAIL** if U < δ; **INCONCLUSIVE** otherwise, or with fewer than
  `min_runs` runs. Identical reruns are decided exactly.
* An item is **not testable** when the source leaves no room for the change: an expected
  appearance already listed in more than 1 − δ of the source runs, or an expected disappearance
  listed in fewer than δ of them. A risk the mapper never output for the source cannot disappear.
  Such items are reported and do not count.
* The check needs `all` testable items to pass (or `any` one), and is INCONCLUSIVE when none is
  testable.

With δ = 0.5 and 5 runs per version, a change from 0/5 to 5/5 gives L ≈ 0.57, so it can pass.

### Changes

The expected effect must hold, **and** outside the expected scope (the named risks plus the
members of the named groups) the outputs must stay invariant within ε. A difference that has
nothing to do with the declared change therefore fails the property instead of satisfying it.
Output inequality alone is never evidence of the expected change.

### The trivial invariant solution

A mapper that returns the same risks for every input passes every invariance property. It
fails a meaning-changing relation whose expected effect is testable. The report therefore
records, per policy, how many invariance and sensitivity results were evaluated, and warns when
invariance was checked without any sensitivity check (`properties.coverage`). A superset or
subset without a declared effect is checked for containment only, and its result says that
sensitivity was not checked.

### Comparable runs

Two versions can only be compared when their runs were made the same way. If any run of either
version differs in pipeline settings, mapper commit, catalogue fingerprint or mapper arguments,
the verdict is INCONCLUSIVE and the reason names what differs.

## Invariance: the decision rule

Notation, for a source version A and a follow-up version B, each with repeated runs:

* **J_rerun** (`within`): mean Jaccard agreement of pairs of runs of the *same* version,
  pooled over A and B. This is rerun noise.
* **J_cross** (`cross`): mean Jaccard agreement of every (A run, B run) pair.
* **ΔJ = J_rerun − J_cross**: how much agreement the transformation costs beyond rerun noise.
  Its point estimate is exactly the Δ of the permutation test.

The property is

    J_cross ≥ J_rerun − ε      ⇔      ΔJ ≤ ε

with ε = `tolerance.jaccard_drop`. Let [L, U] be the bootstrap confidence interval for ΔJ at
`confidence_level`. Each bound is a one-sided bound at (1 + level) / 2, which is 97.5% for the
default 95%.

| Verdict | Condition |
|---|---|
| **FAIL** | L > ε: even the most favourable plausible ΔJ exceeds the tolerance |
| **PASS** | U ≤ ε, and each version has at least `min_runs` runs |
| **INCONCLUSIVE** | otherwise: the interval contains ε; fewer than `min_runs` runs; fewer than 2 runs, so J_rerun is undefined; no interval could be computed; or every run of both versions is empty (agreement on nothing is not evidence) |

**Deterministic pipelines.** If every version has at least `deterministic_min_runs` runs and all
runs of each version are identical, rerun noise is assumed to be absent. ΔJ is then exact, and
the verdict is PASS if ΔJ ≤ ε and FAIL otherwise. This is an assumption: with 2 identical
reruns a rare stochastic difference could go unseen. The result records `deterministic: true`,
and the reason text says the assumption was made. Raise `deterministic_min_runs` to demand more
evidence.

**With the chance-corrected metric,** agreement is Jaccard rescaled so that 0 is what random
sets of the same sizes would share. This needs the size of the output universe (the indexed
risk count in the run records). Without it the check is reported as not evaluated, and the
property cannot PASS.

### Why a non-significant test is not a PASS

The earlier analysis said "consistent within noise" whenever the permutation p-value exceeded
α. Failing to reject a null hypothesis is not evidence that the null hypothesis holds. With few
or noisy runs the test has little power, and a large difference can go undetected. The property
decision uses an explicit tolerance and an interval instead. The interval must lie entirely
within the tolerance before a PASS is given.

Example (from the tests): A has runs {a,b}, {a,b,c}, {a,c}, {a,b,c}, {a,b}, and B has the same
runs in reverse order. The permutation p is 1.0, so the old rule passes it. The 95% interval
for ΔJ is about [−0.18, 0.10], which contains ε = 0.05. The verdict is INCONCLUSIVE.

The permutation p-value and the Fisher/Benjamini–Hochberg results are still computed and
reported, under `evidence.permutation_test` in each property result. They are evidence of a
difference beyond rerun noise. They never decide a verdict on their own.

## Confidence intervals

All intervals report `estimate`, `lower`, `upper`, `confidence_level` and `method`.

**Bootstrap over runs** (`stats.bootstrap_ci`): a seeded percentile bootstrap. Runs are
resampled with replacement within each version independently. Run pairs are never resampled,
because pairs that share a run are not independent. Within a resample, a run is never paired
with a copy of itself. A resample in which a statistic is undefined (for example a version
whose resample contains only one distinct run) is dropped. If fewer than half of the resamples
are defined, no interval is given. This is used for J_rerun, J_cross, ΔJ (Jaccard and
chance-corrected), retention and the violation rate.

* *Retention*: the share of the risks in A's runs that appear in B's runs, pooled over every
  (A run, B run) pair.
* *Violation rate*: risks that are stable in one version and absent from every run of the
  other, divided by the risks stable in either version (the definition used in the
  metamorphic-relations table).

**Small run counts.** With n runs per version there are at most C(2n−1, n) distinct resamples
per version: 126 for n = 5, and 3 for n = 2. Bootstrap intervals from 5 runs are coarse and
tend to be too narrow. This is why `min_runs` defaults to 5: below it the verdict is
INCONCLUSIVE whatever the estimate. Use 10 or more runs when a PASS has to be convincing.

**Risk presence** (`properties/risk_presence.py`): for each risk r and version v,
p(r, v) = presence count / run count, with a **Wilson score** interval. The difference
p(r, A) − p(r, B) gets **Newcombe's hybrid score** interval (Newcombe 1998, method 10). If
`tolerance.risk_presence_diff` (ε_r) is set, each risk is decided as follows: PASS when the
difference interval lies within ±ε_r, FAIL when it lies entirely outside, INCONCLUSIVE
otherwise. Deterministic reruns are decided exactly, and fewer than `min_runs` runs is
INCONCLUSIVE. The check fails if any risk fails, passes if all pass, and is inconclusive
otherwise.

## Severity and critical-risk preservation

**Where severity comes from.** The risk catalogue records no per-risk severity: the AI Atlas
Nexus ontology has a `hasSeverity` slot that no risk fills, its "severity" block classifies a
whole AI *use case* under EU AI Act tiers with an LLM, and the mapper outputs none. Severity is
also context-dependent: disclosing health data is critical for a hospital. So severity comes from
a project-made **severity policy** per application domain, `benchmark/severity/<domain>.yaml`,
selected by a case's `context.extra.domain` (set from the family's `provenance.yaml`). A risk's
level (`critical`, `high`, `medium`, `low`) is looked up by exact ID, then variant suffix (e.g.
every `---health-data` variant), then catalogue group; otherwise it is *unrated*. An entry for a
parent risk does not rate its variants.

The guy-nhs family uses `healthcare.yaml`, a **draft written by Claude and not reviewed by a
person**. Every verdict that uses an unreviewed policy is computed but marked **provisional**,
as are verdicts that rest on an unreviewed expected effect.

**Metrics**, pooled over every (source run x, follow-up run y) pair, with bootstrap intervals:

    critical_recall           = Σ |crit(x) ∩ y| / Σ |crit(x)|
    high_risk_recall          = the same for high or critical risks
    severity_weighted_recall  = Σ w(x ∩ y) / Σ w(x)
    severity_weighted_jaccard = mean over pairs of w(x ∩ y) / w(x ∪ y)

with the policy's weights (default critical 4, high 3, medium 2, low 1, unrated 1).
`critical_risk_violations` are the critical risks stable in the source and absent from every
follow-up run.

**The check.** When a case's domain has a policy, every invariant, superset and subset property
gets a `critical_recall` check, decided on its own and never through overall agreement:
`critical_recall ≥ r`, with r from the property's tolerance or else the policy (default 1.0).
PASS when the interval's lower bound is at least r, FAIL when its upper bound is below r,
INCONCLUSIVE otherwise or below `min_runs`; exact for identical reruns. A source without
critical risks has nothing to preserve: the requirement holds vacuously, and the check PASSes with
the reason "vacuous" (this matters for small inputs such as single sections). Risks the relation expects to change
(an expected disappearance; the scope of a `changes` relation) are excluded. Without a policy
the check is not added, unless the property declares `critical_recall`, in which case it is
"not evaluated" and blocks PASS.

**Uniform fallback.** `replay --severity-fallback uniform` treats every risk equally in a case
whose domain has no policy (the default, `none`, gives such cases no severity evidence). Every
risk then has weight 1 and no level, so `severity_weighted_recall` and
`severity_weighted_jaccard` equal plain recall and Jaccard, and `critical_recall` and
`high_risk_recall` are not reported. No critical-recall check is added, even when the property
declares `critical_recall`. With every risk equal, none can be singled out as critical. Holding
*every* risk to a recall of 1.0 would fail on rerun noise alone, because a stochastic mapper's
reruns do not keep all of each other's risks. Preservation of all risks is therefore decided by
the property's own tolerance (ΔJ ≤ ε for invariance, ΔR ≤ ε_c for containment), which allows
for that noise. The assumption is recorded: the report's `severity_policies` lists the fallback
under `*` with the domains it covers. Each result's severity evidence says `uniform: true`, and
the report shows its critical recall as "n/a (uniform)". Verdicts that use the fallback are not
provisional, because it rates no risk that a person could review.

**Critical failures** are listed with the first pipeline stage at which each risk was observed
to disappear in the follow-up's runs (from `locate_loss`): an observation, not a cause.

## Agreement levels

Exact agreement is never replaced; four looser levels are reported beside it:

| Level | Two different risks count as the same when ... |
|---|---|
| `exact` | never (risk-ID Jaccard) |
| `taxonomic` | the catalogue maps them to each other (SKOS exact/close/broad/narrow) or puts them at most 2 steps apart in its hierarchy |
| `semantic` | as taxonomic, or SKOS related, or embedding cosine ≥ 0.70 |
| `group` | they are in the same catalogue risk group, the *theme* (compares the sets of groups the two outputs cover) |
| `downstream` | (compares the mitigation actions the two outputs imply, not risks) |

Taxonomic and semantic agreement is soft Jaccard M / (|A| + |B| − M), with M a maximum
one-to-one matching of close risks, so each risk counts at most once. Downstream agreement is the
Jaccard of the action sets, with *coverage*, the share of output risks that carry any action.
Group agreement is the Jaccard of the *sets of risk groups* the outputs cover: each risk is
replaced by its catalogue group (`isPartOf`; a variant by its parent's group), and a risk without
a group stands for itself. It asks whether the same themes are raised (e.g. privacy), however
many risks each output names in a theme, and it matches risks the taxonomic level does not
(variants of different parents in one group are 4 steps apart). Groups are uneven (102 groups;
the largest has 72 of the risks the mapper can output), so a random output often covers the
large groups: read the chance-corrected value.
Looser levels match more by construction, so each gets a **chance level**: the mean agreement of
random outputs of the same sizes (seeded Monte Carlo, 100 samples), drawn from the risks the
mapper can output (mapped to their groups for `group`), or for `downstream` from the risks whose mitigations are known (an
approximation: mitigations of risks never output are not in the traces). The chance-corrected
value is (observed − chance) / (1 − chance).

A property may set `agreement_level` to decide `jaccard_drop` at a looser level (compared with
that level's own Jaccard); the built-in properties stay at `exact`. An expected effect may set
`match: taxonomic` or `semantic` so that a close risk counts as the expected one.

## Semantic validity of the inputs

A metamorphic relation is only meaningful if the follow-up text really stands in the declared
relation to the source: a translation must mean the same, a deletion must change only the
deleted lines. The benchmark records this per clause, and the report keeps it apart from the
property verdicts.

**Clauses and alignment.** A clause is a non-blank line of the Markdown text (heading, list item,
paragraph, table row), with ID `L<line>` and the section it falls under. Translations and
paraphrases are line-for-line (`benchmark verify` enforces it), so clause *i* aligns with clause
*i*. Deterministic transformations record which source line every follow-up line came from, so
their alignment also says which clauses were deleted or added on purpose.

**Reviews** live next to the texts, `text/<policy>/review/<version>.yaml`: reviewer, reviewer kind
(`human`, `model`, `construction`), date, method, coverage (`all`: unlisted aligned clauses are
equivalent; `partial`: they are unreviewed), the hashes of both texts, and per clause a label
(`equivalent`, `minor_difference`, `major_difference`, `uncertain`) with evidence, a resolution
and the clause's reviewer. A review of texts that have changed since is *stale*. `benchmark
verify` rejects stale reviews and reviews that name clauses that do not exist.

`asago-mt benchmark review-equivalence <policy> <version>` shows a version's status;
`--mode template` writes a review for a person to fill in (every aligned pair with both texts),
`--mode import` structures the version's free-text `review_log` (each concern the reviewer left
unchanged, judging it meaning-preserving, becomes a `minor_difference` on the lines it names),
and `--mode construct` reviews a deterministic transformation: every aligned clause keeps its
source clause's words, so it is equivalent by construction. `benchmark mutate` does that
automatically.

**Status of a version**, and what it does to verdicts on comparisons with it:

| Status | Meaning | Effect |
|---|---|---|
| `validated` | every aligned clause settled by a person, or by construction | none |
| `model_reviewed` | settled, but only by a model | provisional |
| `partial` | some aligned clauses not labelled yet | provisional |
| `uncertain` | an open uncertain clause | provisional |
| `unreviewed` | no review, or a stale one | provisional |
| `invalid` | an open major difference: the relation's premise does not hold | INCONCLUSIVE |

For a meaning-changing transformation the review covers the clauses it should leave alone; the
deleted or added clauses are the intended change, which the expected effect describes.

## Results across policies

Runs are nested in versions and versions in policies, so reruns of one policy are not
independent policies, and neither are its several follow-up versions. When a report covers
several policies, each property is summarised per policy first: the policy FAILs if any of its
comparisons FAILs, PASSes only if all PASS, and is INCONCLUSIVE otherwise; its statistic is the
mean of its comparisons' main statistic (ΔJ, or ΔR for containment). Then, across policies: how
many policies PASS / FAIL / are INCONCLUSIVE, the mean of the per-policy statistics with a
bootstrap interval that resamples **policies**, the standard deviation and the range.
Section-level cases are left out of this summary. With fewer than 5 policies the interval is
flagged as too wide to mean much; the per-policy table is then the primary result. A
mixed-effects model can replace this summary once there are many policies.

## Combining checks

A property can declare several requirements (`jaccard_drop`, `containment_drop`, the expected
effect, `risk_presence_diff`, `critical_recall`). Each is decided on its own, then combined:

* **FAIL** if any check fails;
* **PASS** only if every declared check passes;
* **INCONCLUSIVE** otherwise. A declared check that cannot be evaluated counts as
  inconclusive, so it blocks a PASS.

## Not yet evaluated

* **`critical_recall` without a severity policy.** For a case whose domain has no policy, a
  property that declares `critical_recall` reports the check as "not evaluated", so it cannot
  PASS, unless `--severity-fallback uniform` is chosen (see "Severity" above).
* **A reviewed severity policy.** The healthcare policy is a draft; until a person reviews it,
  severity-dependent verdicts are provisional.
* **A human equivalence review.** The guy-nhs translations and paraphrases are reviewed by a
  model only (imported from their review logs), so verdicts on them are provisional; a bilingual
  person can fill in `review-equivalence --mode template` to validate them.

## Localisation: observed, not causal

`locate_loss()` reports the **first pipeline stage at which a missing risk is observed to
disappear** in the run that lost it. That is an observation about one trace, not a causal
explanation. Three further diagnoses refine it, and only the last is causal.

**Stage-level properties** decompose an invariance property along the pipeline. The same
decision rule (ΔJ = J_rerun − J_cross against ε) is applied to each stage's output:

| Stage | What must agree |
|---|---|
| chunking | the number of chunks per section (sections matched across versions through the aligned headings) |
| retrieval | the retrieved candidate risks |
| judge | the judge's acceptances, *on the candidates both runs sent to the judge* |
| grounding | the grounded risks, *on the candidates both runs sent to grounding* |
| final | the final risks (the property itself) |

A stage the runs did not execute is *not applicable* (LLM-free runs skip judge and grounding).
The **first failing stage** is where the property is first observed to break. A conditional stage
that passes says the stage does not add disagreement given equal inputs.

**Attribution and section-level testing.** The mapper records which chunk accepted which risk and
the section each chunk came from, so every output risk can be traced to the section units (a
heading and its lines) that produced it. A unit covers the same lines in every line-aligned
version, so units are comparable across languages. `sections.build_section_cases` cuts every
unit of every version into its own document and case (one invariant family per unit), and the
usual properties then test each section in isolation. The report shows a section × version
matrix of verdicts. Violations are also grouped by the catalogue group of the risks involved.

**Counterfactual diagnosis by section swap** (`asago-mt diagnose plan` / `report`). For a risk
the follow-up lost, take the source sections that produced it, put them into the follow-up
document in place of its own (line-aligned versions only), and run the mapper on this hybrid.
If the risk is back in every run, the follow-up's wording of those sections **causes** the loss:
everything else (the rest of the document, mapper, configuration) was the same. If it is not
back, that wording alone does not explain the loss. The plan, hybrid texts and cases are
reproducible files; the report also lists side effects (other risks the swap added or removed).
With the deterministic LLM-free pipeline one run per hybrid suffices; with a stochastic pipeline,
use as many runs as for the original versions.

**Not done: retrieval-stage substitution.** Feeding one version's retrieval candidates into
another version's judge and grounding needs a hook inside the mapper, which it does not have. In
LLM-free runs, where judge and grounding are off, the output is a function of retrieval anyway.

## Gates

The **regression gate** (`asago-mt gate-regression`, alias `gate`) compares a report's metrics
with a stored baseline: did the mapper get worse? The **property gate** (`asago-mt
gate-property`) checks the declared properties: required verdicts per property, whether
provisional verdicts count, and a ratchet against a stored baseline of verdicts. They answer
different questions and are run separately; a mapper may pass the regression gate and fail the
property gate. See `docs/ci.md`.

## Where the results are

`report.json` → `properties`:

* `specs`: the specs that were applied, exactly as validated;
* `results[]`: one entry per (property, intent, source → follow-up) with `relation`, `mr_id`,
  `runs`, `deterministic`, `verdict`, `reason`, `checks[]` (each with tolerance, estimate,
  interval and its own verdict), `evidence` (every interval above, plus `permutation_test` for
  invariance), `risk_presence[]` (invariance), `expected_effect[]` (one row per expected item),
  `expected_basis`, `expected_reviewed`, `sensitivity_checked` and `notes`;
* `errors[]`: comparisons that could not be evaluated because of a configuration error;
* `missing_runs[]`: declared relations whose cases have no runs yet;
* `not_applicable[]`: specs with no comparison to apply to;
* `coverage`: per policy, invariance and sensitivity results, and a warning when only
  invariance was checked;
* `severity_policies`: the policies used, with author, basis and whether they were reviewed;
* `critical_failures[]`: critical risks lost, with the observed loss stage and an evidence quote;
* `provisional`: how many verdicts rest on something nobody has reviewed;
* `semantic_validity`: per follow-up version, its status, reviewer kind, clause counts per label
  and open issues;
* `summary`: counts of PASS / FAIL / INCONCLUSIVE.

Each result's `evidence` also holds `agreement_levels` (within, cross and delta at every level,
chance levels) and, with a severity policy, `severity` (the metrics above with intervals,
violations, excluded risks, the policy). `provisional` lists why a verdict is provisional.

Each entry of `metamorphic_relations[]` also has `property_id` and `property_verdict`. For the
invariant relations (MR1–MR5) its original `status` (which feeds `results.xml` and
`metrics.csv`) still comes from the earlier rerun-noise rule. For the meaning-changing relations
(MR6 and up) it comes from the property verdict (PASS → pass, FAIL → fail, INCONCLUSIVE →
skipped), because no earlier rule exists for them. The separate property gate (Milestone 7) will consume the
property verdicts.

`report.md` has a **Property verification** table. `detailed_results.md` has the same table,
followed by **Property evidence** (every interval) and the per-risk presence differences.
