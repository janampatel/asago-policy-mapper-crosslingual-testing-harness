# Running the cross-lingual eval on every asago-policy-mapper commit

This repository evaluates new commits of [asago-policy-mapper](https://github.com/asago-ai/asago-policy-mapper)
on its own (option B), without any change to the asago repository. The same pieces can later
move into asago's CI (option A, at the end).

## What runs

`.github/workflows/upstream-eval.yml`, tier A (retrieval only, no API key):

1. Resolves the newest commit of the mapper's `main`, or a ref given by hand, and skips commits
   already evaluated against the current baseline.
2. Checks out the mapper at that commit and installs it with `uv sync --frozen`. The risk catalogue
   comes from the installed `ai-atlas-nexus` package, which the runner fingerprints.
3. Runs the `guy-nhs` family in LLM-free mode: one run per language, all four in parallel. This mode
   is deterministic (reruns are identical), so one run per language is enough.
4. Replays the runs into a report (`asago-mt replay`) and compares it with
   `baselines/guy-nhs-ir.json` (`asago-mt gate`). The comparison goes to the run's summary page,
   and the report, the runs and the comparison (also as JUnit, `gate-results.xml`, next to the report's own `results.xml`) are uploaded as an artifact for 30 days. The report
   also has the loose evaluation (close risks count, with chance levels); the gate checks the
   strict scores, and checks loose recall too once the baseline is made from a loose report.
5. If a scheduled run regresses, it opens an issue (one per mapper commit).

Triggers: daily at 05:23 UTC, by hand (**Actions → Upstream cross-lingual eval → Run workflow**,
with a ref and an optional *force*), and on pull requests labelled `upstream-eval`.

## The gate

`asago-mt gate report.json --baseline baselines/guy-nhs-ir.json` fails (exit 1) when any of these
falls more than its tolerance below the baseline:

| Check | Default tolerance | Option |
|---|---|---|
| chance-corrected agreement, `en` vs others and every language pair | 0.05 | `--agreement-tolerance` |
| ground-truth recall per language (upstream `eval` scoring) | 0.05 | `--recall-tolerance` |
| ground-truth precision per language | 0.05 | `--precision-tolerance` |

It also fails when a baseline case has no runs. It reports, without failing:
- improvements beyond tolerance, as a hint to refresh the baseline;
- a changed pipeline configuration or risk catalogue;
- rerun noise that the baseline did not have;
- for each language, the risks added to or removed from the stable set.

`--warn-only` reports without failing.

## The property gate

The regression gate above asks whether a new mapper got *worse than a stored baseline*. The
**property gate** (`asago-mt gate-property`) asks whether it satisfies the *declared behavioural
properties*. A mapper can pass one and fail the other, so they are separate commands
(`asago-mt gate-regression` is the regression gate under its explicit name).

A gate file (`benchmark/gates/*.yaml`) lists hard requirements per property (`PASS`, or `not-FAIL`;
`"*"` matches every property), whether a provisional verdict may meet them, and optionally a
**verdict baseline** for a ratchet: the gate fails when any (property, policy, follow-up) verdict
gets worse than in the baseline (PASS → INCONCLUSIVE → FAIL), and lists improvements so the
baseline can be refreshed with `--write-baseline`. It writes Markdown and JUnit.

| Where | Gate file | Fails the job? |
|---|---|---|
| `ci.yml`, every PR | `benchmark/gates/guy-nhs.yaml` on the committed guy-nhs example with transformed versions: formatting invariance must PASS; no verdict may be worse than `baselines/guy-nhs-properties.json` | yes |
| `upstream-eval.yml`, scheduled | `benchmark/gates/upstream-eval.yaml`: lists every comparison, flags FAILs | no (informational: one run per language, so most verdicts are INCONCLUSIVE) |

Refresh the verdict baseline after regenerating the example on purpose:

```bash
uv run asago-mt gate-property examples/guy-nhs/report/llm-free_mapper-main_transformations/report.json \
  --require benchmark/gates/guy-nhs.yaml --write-baseline baselines/guy-nhs-properties.json \
  --note "what changed"
```

Every `replay` also writes `properties.xml` (JUnit, one test case per property comparison) and
`verification.json` (the compact, versioned verification report) next to `report.md`.

## Updating the baseline

A baseline records what "good" looks like for one mapper commit. When a mapper change is intended
to change the outputs (a new embedding model, a catalogue update), refresh the baseline on purpose
in a pull request:

```bash
CASES=benchmark/cases/cross-lingual/asago-policy-examples/guy-nhs
uv run asago-mt run --mapper ../mapper-main/.venv/bin/asago-policy-mapper --mapper-repo ../mapper-main \
  --cases $CASES --runs 2 --out runs/baseline -j 8 -- \
  --no-query-gen --no-judge --no-grounding --no-expand-siblings --no-causal-synthesis
uv run asago-mt replay --runs runs/baseline --cases $CASES --out reports/baseline
uv run asago-mt gate reports/baseline/report.json --baseline baselines/guy-nhs-ir.json \
  --write-baseline --note "asago-policy-mapper main @ <short sha>, <date>"
```

Two runs per language rather than one, so the baseline also records that reruns agree. Changing
the baseline file also changes the "already evaluated" key, so the next run evaluates again.

## Cost and runtime

GitHub-hosted runners are free for public repositories. The first hosted run (mapper `a2c94da`)
took **63 minutes**: 1.5 minutes to install, 59 minutes for the four mapper runs in parallel
(English 37 minutes, German, Spanish and French 58–59 each) and under a minute for the report and
gate. Its results were identical to a baseline made on a different machine, so the evaluation is
reproducible across machines.

Keep this workflow on GitHub-hosted runners. A self-hosted runner on a public repository is a
security risk, because a workflow run started from a pull request could execute code on that
machine.

## Tier B (full pipeline) and option A (inside asago's CI)

- **Tier B:** the same workflow with `--config configs/frozen-openai.yaml --runs 5` and the API keys
  as repository secrets, scheduled weekly or on a release tag. Five runs per language give the
  permutation and Fisher tests enough power (minimum p ≈ 0.008). It costs about 20 M tokens per
  evaluation, going by the local Llama runs, so it should not run per commit.
- **Option A:** asago adds a workflow to their repository that checks this harness out at a
  pinned tag, runs the same steps on `push` to `main` (and on pull requests with a label), and
  writes the gate summary to the job page. They pin every action to a SHA, and this repository
  does the same, so the workflow fits their conventions. This needs their agreement, and ideally
  human-reviewed translations first.
