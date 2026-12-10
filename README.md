# asago-policy-mapper-crosslingual-testing-harness

A metamorphic testing harness for the [asago Policy Mapper](https://github.com/asago-ai/asago-policy-mapper),
starting with cross-lingual consistency. It sits outside the mapper: it reads the
mapper's own `risk-extraction.json` traces and never changes the mapper.

![How the harness works: one AI policy becomes several versions that mean the same (the English original, translations and paraphrases); the asago Policy Mapper runs on each version several times; their risk sets should be identical, so the harness compares them against the mapper's own rerun noise, flags risks one version finds and another never does, explains where each was lost, scores each version against the ground truth, and writes reports.](docs/images/how-it-works.svg)

The same policy, written differently, should map to the same risks. The harness checks exactly
that, and explains every risk that goes missing.

- **No labels needed.** Language versions of one AI policy should yield the same risks
  (a metamorphic relation with Δ = none). Agreement across languages is judged against the
  mapper's own rerun agreement, so LLM noise is not mistaken for a language effect.
- **Localises failures.** For every differing risk, the run that lacks it is traced to the first
  stage where the risk disappeared (retrieval, judge, grounding, variant grounding, …), with the
  evidence, queries and LLM verdicts that explain why.
- **Ground truth where it exists.** Each language version is scored against the upstream ground
  truth, strictly (exactly like upstream `asago-policy-mapper eval`) and optionally loosely
  (close risks also count).

Where the project is going: [ROADMAP.md](ROADMAP.md).
What the output looks like: [examples/](examples/README.md), with the original policy and the reports of every configuration.
Results so far: [docs/findings-guy-nhs.md](docs/findings-guy-nhs.md).

## Contents

- [Install](#install)
- [How to use it](#how-to-use-it): the four steps
- [1. Choose what to run](#1-choose-what-to-run)
- [2. Run the mapper: `asago-mt run`](#2-run-the-mapper-asago-mt-run)
- [3. Make the report: `asago-mt replay`](#3-make-the-report-asago-mt-replay)
- [4. Gates: `asago-mt gate-regression` and `asago-mt gate-property`](#4-gates-asago-mt-gate-regression-and-asago-mt-gate-property)
- [Other commands](#other-commands)
- [How the evaluation works](#how-the-evaluation-works)
- [Adding a policy](#adding-a-policy)
- [Layout](#layout) · [Licensing](#licensing)

## Install

```bash
uv sync --group dev
uv run asago-mt benchmark verify          # cases load, siblings exist, hashes match, translations aligned
uv run pytest -q
```

To run the mapper yourself (step 2) you also need an asago-policy-mapper checkout with its own
environment, next to this repository:

```bash
# upstream main (reads the risk catalogue from its installed ai-atlas-nexus package)
git clone https://github.com/asago-ai/asago-policy-mapper.git ../mapper-main
(cd ../mapper-main && uv sync --frozen)
```

The older pin `ca4309a`, used for most of the published ablations, also needs an ai-atlas-nexus
checkout, passed to `asago-mt run` with `--catalogue ../nexus`:

```bash
git clone https://github.com/asago-ai/asago-policy-mapper.git ../mapper
(cd ../mapper && git checkout ca4309a9751e9c316e34345baa0230d7e22e36db && uv sync --frozen)
mkdir ../nexus && cd ../nexus && git init -q && git remote add origin https://github.com/IBM/ai-atlas-nexus.git
git fetch --depth 1 origin c7a53040c45761376993386b0416a2b977591426 && git checkout -q FETCH_HEAD
```

If you only have recorded traces, skip straight to step 3.

## How to use it

```
1. choose          2. run                 3. replay                    4. gate (optional)
policy family  →   asago-mt run       →   asago-mt replay          →   asago-mt gate
+ mapper setup     N runs per language    report.md, detailed_         pass/fail against
                   (traces + run.json)    results.md, report.json      a stored baseline
                                          (no LLM calls)
```

Everything below uses the focus case, the Guy's and St Thomas' NHS Foundation Trust AI policy
(`guy-nhs`, EN + DE/FR/ES):

```bash
CASES=benchmark/cases/cross-lingual/asago-policy-examples/guy-nhs
MAPPER=../mapper-main/.venv/bin/asago-policy-mapper
```

## 1. Choose what to run

**The input** is a *policy family*: versions of the same AI policy that should all yield the same
risks, one case per version, declared invariant to each other. A version is either

- a **language** (`<policy>-<lang>`, e.g. `guy-nhs-de`), or
- a **same-language variant**, such as a paraphrase (`guy-nhs-en-para-light`, version
  `en/para_light`), which must keep the meaning and read naturally.

The reports compare every pair of versions, so a paraphrase is the control for the translations:
if English paraphrases lose the same risks as the translations, the mapper is sensitive to wording;
if only the translations lose them, it is a language effect. Families live in
`benchmark/cases/cross-lingual/asago-policy-examples/<policy>/`; `--cases` points at one family or
at the parent directory for all of them.

**The pipeline mode** decides what the evaluation can tell you:

| Mode | How | Needs | Cost per run | Tells you about |
|---|---|---|---|---|
| **LLM-free** (retrieval only) | `--` followed by the five `--no-…` flags below | nothing | ~15 min CPU | retrieval only; runs are deterministic, so 1–2 runs per language suffice |
| **Full pipeline, OpenAI** (the documented setup) | `--config configs/frozen-openai.yaml` | `POLICY_MAPPER_API_KEY`, `POLICY_MAPPER_BI_ENCODER_API_KEY` | ~1 M tokens | the whole pipeline; use 5 runs per language for the statistical tests |
| **Full pipeline, local** (Llama 3.3 70B via Ollama) | `--config configs/local-ollama-llama3.3.yaml` | Ollama serving `llama3.3:latest` | 1.5–2.5 h GPU | the whole pipeline without a key; not comparable with OpenAI numbers |

**The mapper version:** upstream `main` reads its catalogue from the installed package, so pass
no `--catalogue`. The older pin `ca4309a` needs `--catalogue <ai-atlas-nexus checkout>`.

## 2. Run the mapper: `asago-mt run`

```bash
# LLM-free, 2 runs per language
uv run asago-mt run --mapper $MAPPER --mapper-repo ../mapper-main --cases $CASES --runs 2 \
    --out runs/guy-nhs-ir -j 8 -- \
    --no-query-gen --no-judge --no-grounding --no-expand-siblings --no-causal-synthesis

# Full pipeline, OpenAI setup, 5 runs per language (export the two API keys first)
uv run asago-mt run --config configs/frozen-openai.yaml --mapper $MAPPER --mapper-repo ../mapper-main \
    --cases $CASES --runs 5 --out runs/guy-nhs-openai -j 4

# Full pipeline, local Llama 3.3 (start long batches with `setsid nohup … &` so they survive the session)
uv run asago-mt run --config configs/local-ollama-llama3.3.yaml --mapper $MAPPER --mapper-repo ../mapper-main \
    --cases $CASES --runs 5 --out runs/guy-nhs-llama33 -j 1
```

Each run lands in `<out>/<case_id>/run-<k>/` as the mapper's `risk-extraction.json` and log, plus
a `run.json` record: text hash, mapper commit, a fingerprint of the risk catalogue, arguments,
non-secret environment, token totals, cost (when the config has `pricing`), attempts and
duration. Secrets are passed through the environment and never written down.

| Option | Default | What it does |
|---|---|---|
| `--mapper` | required | the `asago-policy-mapper` executable (inside the mapper's `.venv`) |
| `--mapper-repo` | three levels above `--mapper` | the mapper's git checkout, for the commit in the record |
| `--catalogue` | none | ai-atlas-nexus checkout, passed as `--nexus-base-dir` (mapper `ca4309a` only) |
| `--config` | none | frozen configuration: mapper arguments, environment, pins, pricing, runs per case |
| `--cases` | all families | a family directory, or the parent of several |
| `--case` | all cases | only these case IDs (repeatable), e.g. `--case guy-nhs-de` |
| `--runs` | config's, else 3 | runs per case |
| `--out` | `runs/latest` | runs directory |
| `-j`, `--jobs` | 2 | mapper processes in parallel |
| `--retries`, `--retry-delay` | 2, 10 s | extra attempts for a failed run, with doubling backoff |
| `--timeout` | none | seconds before one attempt is killed |
| `--set-env KEY=VALUE` | — | mapper environment, overriding the config (repeatable) |
| `--dry-run` | off | show what would run, what is cached and what conflicts, then stop |
| `--force` | off | redo runs whose recorded inputs differ, instead of stopping |
| `--no-strict-pins` | pins enforced | run even if the mapper or catalogue differ from the config's pins |
| `-- <args>` | — | passed to `asago-policy-mapper extract`, after the config's arguments |

- **Caching:** a run whose record has the same inputs (text hash, mapper commit, catalogue,
  arguments, environment) is reused, so an interrupted batch resumes and `--runs 5` after
  `--runs 3` only adds two. A run made with different inputs is an error, not a silent mix: use a
  fresh `--out` or `--force`.
- **Locks:** each run is locked while it runs; a lock left by a killed batch is reclaimed.
- **Failures:** a failed attempt's output is renamed so replay never reads it.

## 3. Make the report: `asago-mt replay`

```bash
# strict scoring only
uv run asago-mt replay --runs runs/guy-nhs-ir --cases $CASES --out reports/guy-nhs-ir

# strict and loose scoring, with a title
uv run asago-mt replay --runs runs/guy-nhs-ir --cases $CASES --out reports/guy-nhs-ir \
    --eval-mode loose --title "Cross-lingual evaluation: Guy's and St Thomas' AI policy (LLM-free)"

# traces in any other layout: an index file mapping case IDs to trace paths (relative to the index)
uv run asago-mt replay --index runs-index.yaml --cases $CASES --out reports/guy-nhs
```

Replay makes no LLM calls and takes seconds, so it can be rerun with other options at any time.

**Outputs** (in `--out`). Real examples for seven configurations are in [examples/guy-nhs/report/](examples/README.md)
(start with [llm-free_mapper-main/report.md](examples/guy-nhs/report/llm-free_mapper-main/report.md)):

| File | For | Contents |
|---|---|---|
| `report.md` | reading first, passing on | headline numbers, key findings and caveats; the full experiment setup; the results as tables; glossary, pipeline configuration and per-run scores. Plain Markdown tables with a YAML title block, so `pandoc report.md -o report.pdf` converts it |
| `detailed_results.md` | the full analysis | evaluation settings and key metrics at the top, then every section in detail: agreement, statistical tests, loss stages, retention, ground-truth scores, every language-dependent risk with its evidence quote in each language, and explained losses |
| `report.json` | scripts and the gate | every number, every localised loss and every per-risk test |
| `results.xml` | CI systems | JUnit XML: one test suite per metamorphic relation, one test case per source → follow-up version, passed, failed or skipped |
| `violations.jsonl` | analysis in pandas or similar | one JSON object per violation: relation, source and follow-up case, risk, lost or gained, the stage where it was lost, whether it is in the ground truth |
| `metrics.csv` | spreadsheets, papers | every headline number in long form: `scope, intent, a, b, metric, value` |
| `properties.xml` | CI systems | JUnit XML of the property verdicts: one test case per property comparison; FAIL is a failure, INCONCLUSIVE skipped |
| `verification.json` | scripts, dashboards | the verification report in compact, versioned form: what was evaluated, every property verdict with its main evidence, semantic validity, severity policy, counterfactual summary |

Both Markdown reports open with a **Metamorphic relations** table in standard testing terms: MR1
*translation invariance* and MR2 *paraphrase invariance*, one row per source → follow-up version,
with the number of violations (a risk stable in one version and absent from every run of the
other), the violation rate, chance-corrected agreement, ground-truth risks lost, and the result.
A relation **fails** when the permutation test finds an effect, or when both versions rerun
identically and any violation exists; it **passes** when the versions are consistent within noise
or deterministic runs show no violation; otherwise it is **skipped** (too few runs to decide).
That result is kept for comparison and still feeds the exports.

Below it, a **Property verification** table decides each declared property against an explicit
tolerance, with **PASS**, **FAIL** or **INCONCLUSIVE**. The built-in `language_invariance` and
`paraphrase_invariance` properties require J_cross ≥ J_rerun − ε (ε = 0.05): the follow-up may
agree with the source at most ε less than reruns agree with themselves. A property passes only
when the whole bootstrap confidence interval for the drop lies within ε and each version has at
least 5 runs. A non-significant permutation test is **not** a pass. `detailed_results.md` adds
every interval (agreement, retention, violation rate) and per-risk presence rates. Pass
`--properties FILE` to use your own specs.

Besides translations and paraphrases, a policy family can hold **transformed versions** made with
`asago-mt benchmark mutate` (see [Other commands](#other-commands)): meaning-preserving ones
(section reordering, formatting) join the invariance tests; meaning-changing ones (clause
deletion → *subset*, clause addition → *superset*, negation and restriction changes →
*changes*) are checked for their declared relation **and** for an expected effect: the risks that
should appear or disappear. A mapper that returns the same risks for every input passes every
invariance test but fails these sensitivity tests, and the report warns when invariance was
tested without any.

**Semantic validity.** Each translation, paraphrase and transformed version has a clause-by-clause
equivalence review (`text/<policy>/review/`). Verdicts on a version reviewed only by a model, or not
at all, are marked provisional; a version with an open major difference makes its verdicts
INCONCLUSIVE, because the relation cannot be tested on it. The guy-nhs translations and
paraphrases are model-reviewed; the generated versions are validated by construction.

**Several policies.** A benchmark can hold any number of policy families (this repository
includes only guy-nhs; other policies are added once their authors' terms allow republishing
them). `asago-mt benchmark mutate` generates a section reordering, a formatting change, a section
deletion or a section addition from a policy's English text deterministically, so each generated
version is valid by construction and can be tested for both invariance and sensitivity. A report
over several policies summarises each property per policy and then across policies, with the
policy, not the run, as the statistical unit.

**Diagnosis.** Each invariance comparison is also checked stage by stage (chunking, retrieval,
judge, grounding, final), giving the first stage where it breaks; violations are grouped by risk
category; policies can be cut into sections and tested section by section
(`benchmark/cases/clause-level/`); and `asago-mt diagnose` runs section-swap counterfactuals to
show which section's wording causes a lost risk.

**Safety-aware checks.** When a policy family names its domain (guy-nhs: `healthcare`), a
severity policy in `benchmark/severity/` rates each risk critical, high, medium or low, and every
property also requires that the follow-up keep the source's critical risks (`critical_recall`,
default 1.0), decided on its own rather than through overall agreement; lost critical risks are
listed with the stage where they were first seen to drop. The healthcare policy is an unreviewed
draft, so these verdicts are marked provisional. For a domain without a severity policy,
`replay --severity-fallback uniform` treats every risk equally: the severity-weighted metrics
become plain recall and Jaccard, no critical-recall check is added, and verdicts rest on the
property's own tolerance. Agreement is also reported at looser levels
beside the exact one: taxonomic and semantic (close catalogue risks count), group (the same
risk groups, or themes, covered) and downstream (same mitigation actions), each with a
chance-corrected value. The definitions and assumptions are in
[docs/verification-spec.md](docs/verification-spec.md).

**Options:**

| Group | Option | Default | What it does |
|---|---|---|---|
| Input | `--runs` | `runs` | runs directory (`<runs>/<case_id>/<run>/risk-extraction.json`) |
| | `--index` | none | YAML mapping case IDs to trace paths, instead of `--runs` |
| | `--cases` | all families | the case directory |
| Agreement | `--reference` | `en` | reference language for "reference vs others" |
| | `--languages` | reference first | language order in tables, e.g. `en,de,fr,es` |
| | `--pairing` | `all` | `all`: every run against every run; `index`: run k against run k |
| | `--empty` | `one` | score for two empty outputs: `one`, `zero` or `skip` |
| | `--stable-threshold` | 1.0 | share of runs a risk must appear in to count as stable |
| Statistics | `--alpha` | 0.05 | significance level for the verdicts |
| | `--permutations` | 20000 | enumerate every relabelling up to this many, else sample this many |
| | `--seed` | 0 | seed for sampled permutations (and the loose chance level) |
| Ground truth, strict | `--gold-min-recall` | 0.80 | upstream pass threshold |
| | `--gold-min-precision` | 0.60 | upstream pass threshold |
| Ground truth, loose | `--eval-mode` | `strict` | `strict`, or `loose` to add the loose scores |
| | `--loose-relations` | all four | which relations make two risks close: `mapped,hierarchy,related,semantic` |
| | `--max-distance` | 2 | largest hierarchy distance that counts as close |
| | `--semantic-threshold` | 0.70 | smallest embedding cosine that counts as close |
| | `--matching` | `one-to-one` | or `many-to-many` (one output may stand for several ground-truth risks) |
| | `--catalogue-graph` | bundled | catalogue snapshot (see `catalogue-snapshot` below) |
| Properties | `--properties` | built-in | YAML file of property specs (see `docs/verification-spec.md`) |
| | `--severity-dir` | `benchmark/severity` | severity policies, one `<domain>.yaml` each |
| | `--severity-fallback` | `none` | for a domain without a policy: `none` (no severity evidence) or `uniform` (every risk equal) |
| Output | `--out` | `reports/latest` | output directory |
| | `--title` | generic | report title |
| | `--max-examples` | 25 | rows in the per-risk tables |

## 4. Gates: `asago-mt gate-regression` and `asago-mt gate-property`

Two separate questions. The **regression gate** (`gate-regression`, also `gate`) compares a report
with a stored baseline of metrics: did the mapper get worse? The **property gate**
(`gate-property report.json --require benchmark/gates/<name>.yaml`) checks the declared
behavioural properties: required verdicts per property, and a ratchet that fails when any verdict
gets worse than a stored verdict baseline. See [docs/ci.md](docs/ci.md#the-property-gate).

### The regression gate: `asago-mt gate`

```bash
# make a baseline from a trusted report
uv run asago-mt gate reports/guy-nhs-ir/report.json --baseline baselines/guy-nhs-ir.json \
    --write-baseline --note "asago-policy-mapper main @ a2c94da, LLM-free"

# compare a new report with it: exit 1 on a regression
uv run asago-mt gate reports/new/report.json --baseline baselines/guy-nhs-ir.json
```

The gate fails when chance-corrected cross-lingual agreement (overall or for any language pair) or
ground-truth recall or precision per language falls more than a tolerance below the baseline
(`--agreement-tolerance`, `--recall-tolerance`, `--precision-tolerance`, each 0.05). Loose recall
is checked too when both baseline and report have it. It also reports, without failing:
improvements, a changed configuration or catalogue, new rerun noise, and per language the risks
added or removed. `--summary FILE` appends its Markdown table to a file (the job summary in CI);
`--warn-only` reports without failing. `--junit FILE` also writes the checks as JUnit XML.

This repository's CI runs it on every new upstream mapper commit:
[docs/ci.md](docs/ci.md).

## Other commands

| Command | What it does |
|---|---|
| `asago-mt render report.json [--out DIR] [--title …]` | write `report.md` and `detailed_results.md` again from an existing `report.json` (e.g. after a harness update), with replay's title unless given |
| `asago-mt catalogue-snapshot --mapper $MAPPER --out graph.json` | snapshot the risk catalogue (groups, variant hierarchy, mappings, embedding similarities) for loose scoring; needed only when the catalogue differs from the bundled snapshot of upstream `main`. Options: `--model`, `--top-k`, `--min-cosine` |
| `asago-mt benchmark verify` | check every case: loads, relations are declared back correctly, text hash matches, translations stay line-aligned, transformed versions regenerate from their provenance |
| `asago-mt benchmark build-policy-family <name>` | write the cases of a policy family from `text/<name>/` |
| `asago-mt benchmark review-equivalence <name> <version> [--mode status\|template\|import\|construct]` | clause-by-clause semantic-equivalence review of a version against its source: show its status, write a template for a person, import a free-text review log, or review a generated version by construction |
| `asago-mt diagnose plan --report report.json --runs DIR --out DIR` | write section-swap counterfactual documents for the lost (critical) risks of a report; run them with `asago-mt run --cases DIR/cases` |
| `asago-mt diagnose report --plan DIR/plan.yaml --runs DIR --follow-runs DIR --out DIR` | did swapping in the source sections restore the lost risks? `counterfactual.json` / `.md`; pass the JSON to `replay --counterfactual` to add it to the critical failures |
| `asago-mt benchmark mutate <name> --transformation T --variant V [--param K=V …]` | make a transformed version of a policy (e.g. `clause_delete --param "start=5.5 Information Security"`), record its provenance and expected effect, rebuild the family. `--clause-file` for `clause_add`, `--edited-file` for hand-made transformations, `--expected-file` to declare the expected effect |
| `asago-mt benchmark examples-manifest` | hash the copied upstream policies and ground truth into a manifest |

Every command has `--help`.

## How the evaluation works

**Key metrics** (also defined at the top of every `detailed_results.md`, and in the glossary of `report.md`):

| Metric | What it measures |
|---|---|
| **Cross-lingual agreement (CLA)** | overlap (Jaccard) of the risk sets for two language versions; 1 = identical |
| **Rerun agreement (RA)** | the same overlap between two runs of the *same* text: the noise floor for CLA |
| **Chance-corrected CLA** | CLA where 0 is what two random risk sets of the same sizes would share |
| **Consistency index** | CLA ÷ RA; 1 = language adds no disagreement beyond noise |
| **Loss stage** | for a risk one language found and another missed, the first pipeline stage where it dropped out |
| **Retention** | share of the reference language's risks that another language still retrieves and outputs |
| **Ground-truth recall / precision** | strict and loose correctness (below) |

**Statistical verdicts.** For each language pair, an exact permutation test asks whether runs
agree with their own language more than with the other, beyond rerun noise (verdicts: *language
effect*, *consistent within noise*, or *inconclusive* when there are too few runs: with 2 runs per
language the smallest possible p is 1/3, with 5 it is 0.008). For each risk, Fisher's exact test
on presence counts (e.g. 5/5 vs 0/5), Benjamini–Hochberg corrected, lists the differences noise
cannot explain. Use 5 or more runs per language.

**Strict ground-truth scoring.** Cases built from upstream examples carry the upstream ground
truth (`evals/ground_truth/<policy>.yaml`), made for the English original and applied to every
language version. Every run is scored exactly like upstream's `asago-policy-mapper eval` (a test
compares the two): precision, recall and F1 on exact risk IDs, the pass rule (recall ≥ 0.80 and
precision ≥ 0.60), a per-taxonomy breakdown, and category-level scores through upstream's SSSOM
mapping (vendored in `src/asago_mt/data/`). The report classifies every ground-truth risk as found
in every language, missed in every language, or lost in translation, and for each lost risk shows
the stage where it was lost, the ground truth's evidence quote and the same line in every
language version.

**Loose ground-truth scoring** (`--eval-mode loose`). A ground-truth risk also counts as found when
a *close* risk is output. Closeness comes from the risk catalogue:

- `mapped`: a SKOS exact, close, broad or narrow mapping between the two risks;
- `hierarchy`: at most `--max-distance` steps apart in the hierarchy group → parent risk →
  variant: a variant and its parent (1), two variants of one parent or two plain risks of one
  group (2), like two CWE weaknesses in one CWE category;
- `related`: a SKOS related mapping;
- `semantic`: embedding cosine of name + description ≥ `--semantic-threshold`, from a model other
  than the mapper's own retrieval model.

Matching is one-to-one by default, so one broad output cannot cover a whole family of
ground-truth risks. Loose scores are high by construction, so the report gives each with its
*chance* level (a random output of the same size) and a chance-corrected score, the matches by
relation, and the *near misses*: ground-truth risks a language missed exactly but matched with a
close risk.

## Adding a policy

Follow `benchmark/sources/asago-policy-examples/text/guy-nhs/` as the template: `en.md` (converted
with the mapper's `parse_document`; keep the raw output as `en.docling.md` and list any cleanup in
the provenance), the line-aligned translations and paraphrases with their review logs, and a
`provenance.yaml`. Its `versions` are keyed by language (`de` → `de.md`) or language plus variant
(`en/para_light` → `en.para_light.md`). A paraphrase has `method: machine-paraphrase` (or
`human-paraphrase`) and a `strength`, `light` or `heavy`; `benchmark verify` checks that it stays
line-aligned and changes at least 15% (light) or 30% (heavy) of the words, the heavy one at least 5
points more than the light one.
Then:

```bash
uv run asago-mt benchmark build-policy-family <name>     # writes cases/.../<name>/
uv run asago-mt benchmark verify
```

## Layout

```
benchmark/
  sources/asago-policy-examples/     upstream policies (originals/), ground truth, manifest,
                                     and per-policy language versions (text/<name>/)
  cases/cross-lingual/asago-policy-examples/<policy>/   one directory per policy family
configs/frozen-openai.yaml           the frozen mapper configuration (OpenAI setup)
configs/local-ollama-llama3.3.yaml   full pipeline on a local model, for runs without an API key
benchmark/severity/healthcare.yaml   severity policy for healthcare (draft, unreviewed)
baselines/guy-nhs-ir.json            what the gate compares with (upstream main, LLM-free)
.github/workflows/upstream-eval.yml  evaluates new upstream commits (see docs/ci.md)
src/asago_mt/
  cli.py                             the asago-mt commands
  schema.py                          cases, gold, relations, loader and checks
  adapters/policy_mapper.py          the only module that knows the mapper's trace format
  runner.py                          runs the mapper N times per case, with run records and caching
  runs.py                            finds traces (and run records) for replay
  localise.py                        first stage where a risk was lost, and why
  analysis.py                        all measures; writes report.json
  summary_report.py                  report.md (the overview) and the metamorphic relations table
  exports.py                         results.xml (JUnit), violations.jsonl, metrics.csv
  report.py                          detailed_results.md (the full analysis)
  stats.py                           permutation and Fisher tests, BH correction, bootstrap /
                                     Wilson / Newcombe intervals (no SciPy needed)
  properties/                        property specs, evidence, risk presence, PASS/FAIL/INCONCLUSIVE oracle
                                     for every relation (invariant, superset, subset, changes)
  transformations/                   transformation registry and deterministic generators
  severity.py                        severity policies per domain (benchmark/severity/<domain>.yaml)
  gold_eval.py                       strict ground-truth scoring, identical to upstream `eval`
  catalogue_graph.py                 loose scoring: catalogue closeness, matching, chance level
  gate.py                            regression gate against a stored baseline (for CI)
  benchmark.py                       policy families, upstream manifest, translation alignment checks
  data/risk_to_category.sssom.tsv    upstream risk-to-category mapping (CC BY 4.0, vendored)
  data/catalogue_graph.json          catalogue snapshot for loose scoring (from ai-atlas-nexus, Apache-2.0)
tests/upstream_schema/               vendored mapper models (Apache-2.0) pinning the trace contract
```

## Licensing

The harness is licensed under the [Apache License 2.0](LICENSE). The repository also contains
material from others under its own terms, listed in [NOTICE](NOTICE): files vendored from
asago-policy-mapper and AI Atlas Nexus, and the Guy's and St Thomas' NHS Foundation Trust AI policy
with the language versions derived from it for testing. The policy is included only as a test
input; it remains the work of its authors, and the translations and paraphrases are not official
versions of it.
