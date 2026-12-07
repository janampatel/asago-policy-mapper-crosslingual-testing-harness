"""Command line: build and verify the benchmark, replay recorded runs into a report."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from asago_mt.analysis import Analysis, Options
from asago_mt.benchmark import build_policy_family, check_family_alignment, version_file, write_examples_manifest
from asago_mt.catalogue_graph import (
    DEFAULT_MAX_DISTANCE,
    DEFAULT_SEMANTIC_THRESHOLD,
    MATCHINGS,
    RELATIONS,
    LooseSettings,
    make_snapshot,
)
from asago_mt.gate import Tolerances, compare, load_json, make_baseline, render
from asago_mt.report import render_markdown
from asago_mt.runner import RunConfig, RunnerError, execute, plan
from asago_mt.runs import load_runs
from asago_mt.schema import BenchmarkError, invariant_families, load_cases

app = typer.Typer(no_args_is_help=True, add_completion=False, help=__doc__)
bench = typer.Typer(no_args_is_help=True, help="Build and check benchmark cases.")
app.add_typer(bench, name="benchmark")

EXAMPLES_ROOT = Path("benchmark/sources/asago-policy-examples")
DEFAULT_CASES = Path("benchmark/cases/cross-lingual/asago-policy-examples")


@bench.command("examples-manifest")
def bench_examples_manifest(
    commit: Annotated[str, typer.Option(help="Upstream commit the files were copied from")],
    root: Annotated[Path, typer.Option(help="Policy examples root")] = EXAMPLES_ROOT,
) -> None:
    """Hash the copied upstream policy examples and ground-truth files into a manifest."""
    m = write_examples_manifest(root, commit)
    typer.echo(f"manifest: {len(m['originals'])} policies, {len(m['ground_truth'])} ground-truth files")


@bench.command("build-policy-family")
def bench_build_policy_family(
    name: Annotated[str, typer.Argument(help="Policy name, e.g. guy-nhs")],
    root: Annotated[Path, typer.Option(help="Policy examples root")] = EXAMPLES_ROOT,
    cases: Annotated[Path, typer.Option(help="Family directories go here: <cases>/<name>/")] = DEFAULT_CASES,
) -> None:
    """Write cases for every language version in <root>/text/<name>/ into <cases>/<name>/, with upstream gold."""
    out = cases / name
    stale = [p for p in out.glob(f"{name}-*.yaml")] if out.is_dir() else []
    for p in stale:  # a language version may have been dropped; rebuild the family from scratch
        p.unlink()
    written = build_policy_family(root, name, out)
    typer.echo(f"wrote {len(written)} cases to {out}: {', '.join(c.case for c in written)}")


@bench.command("verify")
def bench_verify(
    cases: Annotated[Path, typer.Option(help="Case directory")] = DEFAULT_CASES,
    root: Annotated[Path, typer.Option(help="Policy examples root (for translation alignment)")] = EXAMPLES_ROOT,
) -> None:
    """Check every case loads, siblings exist, text hashes match, and translations/paraphrases pass their checks."""
    try:
        loaded = load_cases(cases)
    except BenchmarkError as e:
        typer.echo(str(e), err=True)
        raise typer.Exit(1) from e
    fams = invariant_families(loaded.values())
    problems = []
    for intent in sorted({c.intent for c in loaded.values()}):
        if (root / "text" / intent / "provenance.yaml").is_file():
            for key, probs in check_family_alignment(root, intent).items():
                problems += [f"{intent}/{version_file(key)}: {p}" for p in probs]
    if problems:
        typer.echo("translations or paraphrases fail their checks:\n  " + "\n  ".join(problems[:40]), err=True)
        raise typer.Exit(1)
    typer.echo(f"ok: {len(loaded)} cases in {len(fams)} invariant families; translations and paraphrases line-aligned")


@app.command(context_settings={"allow_extra_args": True, "ignore_unknown_options": True})
def run(
    ctx: typer.Context,
    mapper: Annotated[Path, typer.Option(help="Path to the asago-policy-mapper executable")],
    catalogue: Annotated[
        Path | None,
        typer.Option(
            help="ai-atlas-nexus checkout, passed as --nexus-base-dir (needed by mapper ca4309a); "
            "omit it when the mapper reads the catalogue from its installed package (upstream main)"
        ),
    ] = None,
    cases: Annotated[Path, typer.Option(help="Case directory")] = DEFAULT_CASES,
    out: Annotated[Path, typer.Option(help="Runs directory: <out>/<case_id>/run-<k>/")] = Path("runs/latest"),
    config: Annotated[Path | None, typer.Option(help="Frozen configuration YAML (args, env, pins, pricing)")] = None,
    runs: Annotated[int | None, typer.Option(help="Runs per case (default: the config's, else 3)")] = None,
    case: Annotated[list[str] | None, typer.Option(help="Only these case IDs (repeatable)")] = None,
    jobs: Annotated[int, typer.Option("--jobs", "-j", help="Mapper processes in parallel")] = 2,
    retries: Annotated[int, typer.Option(help="Extra attempts for a failed run")] = 2,
    retry_delay: Annotated[float, typer.Option(help="Seconds before the first retry (doubles each time)")] = 10.0,
    timeout: Annotated[float | None, typer.Option(help="Seconds before one attempt is killed")] = None,
    mapper_repo: Annotated[
        Path | None, typer.Option(help="Mapper git checkout (default: three levels above the executable)")
    ] = None,
    force: Annotated[bool, typer.Option(help="Redo runs whose recorded cache key differs")] = False,
    strict_pins: Annotated[
        bool, typer.Option(help="Refuse to run when mapper/catalogue differ from the config's pins")
    ] = True,
    dry_run: Annotated[bool, typer.Option(help="Show what would run, then stop")] = False,
    set_env: Annotated[
        list[str] | None, typer.Option(help="KEY=VALUE for the mapper's environment, overriding the config")
    ] = None,
) -> None:
    """Run the mapper N times per case, recording mapper commit, catalogue fingerprint, tokens and cost.

    Arguments after `--` are passed to `asago-policy-mapper extract` (after the config's extract_args).
    Runs already made with the same inputs are reused; runs made differently are an error.
    """
    extra = list(ctx.args)
    if extra[:1] == ["--"]:
        extra = extra[1:]
    try:
        cfg = RunConfig.load(config) if config else None
        loaded = load_cases(cases)
        if case:
            unknown = sorted(set(case) - set(loaded))
            if unknown:
                raise RunnerError(f"unknown case IDs: {', '.join(unknown)}")
            loaded = {cid: c for cid, c in loaded.items() if cid in case}
        n = runs or (cfg.runs_per_case if cfg and cfg.runs_per_case else 3)
        overrides = {}
        for kv in set_env or []:
            key, sep, value = kv.partition("=")
            if not sep or not key:
                raise RunnerError(f"--set-env expects KEY=VALUE, got {kv!r}")
            overrides[key] = value
        batch = plan(
            loaded,
            mapper_exe=mapper,
            catalogue_dir=catalogue,
            out=out,
            runs=n,
            extra_args=extra,
            config=cfg,
            mapper_repo=mapper_repo,
            force=force,
            strict_pins=strict_pins,
            set_env=overrides,
        )
    except (RunnerError, BenchmarkError) as e:
        typer.echo(f"error: {e}", err=True)
        raise typer.Exit(2) from e
    for w in batch.warnings:
        typer.echo(f"warning: {w}", err=True)
    counts = {s: sum(1 for j in batch.jobs if j.status == s) for s in ("run", "cached", "conflict", "busy")}
    m, c = batch.mapper, batch.catalogue
    typer.echo(
        f"{len(batch.jobs)} runs ({len(loaded)} cases × {n}): {counts['run']} to run, {counts['cached']} cached, "
        f"{counts['conflict']} conflicting, {counts['busy']} busy elsewhere · mapper {str(m['commit'])[:12]} "
        + (
            f"· catalogue {str(c['commit'])[:12]} ({c['files']} files)"
            if c.get("base_dir")
            else f"· catalogue: installed ai-atlas-nexus {(c.get('package') or {}).get('version')} ({c['files']} files)"
        )
    )
    if dry_run:
        for j in batch.jobs:
            typer.echo(f"  {j.status:8} {j.case_id}/run-{j.run}  {j.detail}")
        return
    try:
        summary = execute(batch, jobs=jobs, retries=retries, retry_delay=retry_delay, timeout=timeout, echo=typer.echo)
    except RunnerError as e:
        typer.echo(f"error: {e}", err=True)
        raise typer.Exit(2) from e
    tok = summary["token_usage"].get("total_tokens")
    cost = f" · cost {summary['cost']:.4f} {summary['currency']}" if summary["cost"] is not None else ""
    typer.echo(
        f"done: {summary['ok']}/{summary['planned']} ok ({summary['ran']} ran, {summary['cached']} cached)"
        + (f" · {tok} tokens" if tok else "")
        + cost
        + (f" · FAILED: {', '.join(summary['failed'])}" if summary["failed"] else "")
    )
    if summary["failed"]:
        raise typer.Exit(1)


@app.command()
def replay(
    runs: Annotated[Path, typer.Option(help="Runs directory: <runs>/<case_id>/<run>/risk-extraction.json")] = Path(
        "runs"
    ),
    index: Annotated[Path | None, typer.Option(help="YAML mapping case_id -> trace paths (any layout)")] = None,
    cases: Annotated[Path, typer.Option(help="Case directory")] = DEFAULT_CASES,
    out: Annotated[Path, typer.Option(help="Directory for report.md, detailed_results.md and report.json")] = Path(
        "reports/latest"
    ),
    reference: Annotated[str, typer.Option(help="Reference language for reporting")] = "en",
    languages: Annotated[str | None, typer.Option(help="Comma-separated language order, e.g. en,de,fr,es")] = None,
    pairing: Annotated[str, typer.Option(help="Cross-language run pairing: all | index")] = "all",
    empty: Annotated[str, typer.Option(help="Score for two empty outputs: one | zero | skip")] = "one",
    stable_threshold: Annotated[float, typer.Option(help="Share of runs a risk must appear in to be stable")] = 1.0,
    max_examples: Annotated[int, typer.Option(help="Rows in the per-risk tables and explained losses to print")] = 25,
    alpha: Annotated[float, typer.Option(help="Significance level for the statistical verdicts")] = 0.05,
    permutations: Annotated[
        int, typer.Option(help="Enumerate every relabelling up to this many, else sample this many")
    ] = 20000,
    seed: Annotated[int, typer.Option(help="Seed for sampled permutations")] = 0,
    gold_min_recall: Annotated[float, typer.Option(help="Ground-truth pass threshold (upstream eval default)")] = 0.80,
    gold_min_precision: Annotated[
        float, typer.Option(help="Ground-truth pass threshold (upstream eval default)")
    ] = 0.60,
    eval_mode: Annotated[
        str,
        typer.Option(help="Ground-truth scoring: strict (exact risk IDs, as upstream) | loose (also close risks)"),
    ] = "strict",
    loose_relations: Annotated[
        str, typer.Option(help=f"Loose mode: what makes two risks close, any of {','.join(RELATIONS)}")
    ] = ",".join(RELATIONS),
    max_distance: Annotated[
        int, typer.Option(help="Loose mode: largest hierarchy distance that counts as close")
    ] = DEFAULT_MAX_DISTANCE,
    semantic_threshold: Annotated[
        float, typer.Option(help="Loose mode: smallest embedding cosine that counts as close")
    ] = DEFAULT_SEMANTIC_THRESHOLD,
    matching: Annotated[
        str, typer.Option(help=f"Loose mode: {' | '.join(MATCHINGS)} (how output risks pair with ground truth)")
    ] = "one-to-one",
    catalogue_graph: Annotated[
        Path | None, typer.Option(help="Loose mode: catalogue snapshot (default: the bundled one)")
    ] = None,
    title: Annotated[str, typer.Option(help="Report title")] = "Cross-lingual consistency report",
) -> None:
    """Analyse recorded runs: report.md, detailed_results.md, report.json and exports. No LLM calls."""
    if eval_mode not in ("strict", "loose"):
        raise typer.BadParameter("eval-mode must be 'strict' or 'loose'")
    loose = None
    if eval_mode == "loose":
        try:
            loose = LooseSettings(
                relations=tuple(r.strip() for r in loose_relations.split(",") if r.strip()),
                max_distance=max_distance,
                threshold=semantic_threshold,
                matching=matching,
                seed=seed,
            )
        except ValueError as e:
            raise typer.BadParameter(str(e)) from e
    if pairing not in ("all", "index"):
        raise typer.BadParameter("pairing must be 'all' or 'index'")
    if empty not in ("one", "zero", "skip"):
        raise typer.BadParameter("empty must be 'one', 'zero' or 'skip'")
    loaded = load_cases(cases)
    runset = load_runs(runs, sorted(loaded), index=index)
    if not runset.runs:
        typer.echo(f"no runs found for any case (looked in {index or runs})", err=True)
        raise typer.Exit(1)
    with_runs = {cid: c for cid, c in loaded.items() if cid in runset.runs}
    opts = Options(
        reference=reference,
        languages=tuple(languages.split(",")) if languages else (),
        pairing=pairing,  # type: ignore[arg-type]
        empty=empty,  # type: ignore[arg-type]
        stable_threshold=stable_threshold,
        max_examples=max_examples,
        alpha=alpha,
        max_permutations=permutations,
        seed=seed,
        gold_min_recall=gold_min_recall,
        gold_min_precision=gold_min_precision,
        loose=loose,
        catalogue_graph=catalogue_graph,
    )
    result = Analysis(with_runs, runset.runs, opts).run()
    result["inventory"]["missing_cases"] = runset.missing_cases
    result["inventory"]["unknown_run_dirs"] = runset.unknown_dirs
    result["options"]["title"] = title
    result["options"]["max_examples"] = max_examples
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), "utf-8")
    _write_markdown(result, out, title=title, max_examples=max_examples)
    cons = result["consistency"]
    typer.echo(
        f"rerun {cons['rerun']['mean']} · {reference} vs others {cons['cross_lingual']['reference_vs_others']} · "
        f"index {cons['consistency_index']} → {out / 'report.md'}"
    )


REPORT_MD = "report.md"  # the overview: read first, pass on, convert to PDF
DETAILED_MD = "detailed_results.md"  # the full analysis


def _write_markdown(result: dict, out: Path, *, title: str, max_examples: int) -> None:
    from asago_mt.summary_report import write_summary

    write_summary(result, out / REPORT_MD, title=title, max_rows=max_examples)
    missing = (result.get("inventory") or {}).get("missing_cases") or []
    md = render_markdown(result, title=title, missing=missing, max_examples=max_examples)
    (out / DETAILED_MD).write_text(md, "utf-8")
    from asago_mt.exports import write_exports

    write_exports(result, out)


@app.command("render")
def render_cmd(
    report: Annotated[Path, typer.Argument(help="A report.json written by replay")],
    out: Annotated[Path | None, typer.Option(help="Directory to write to (default: next to the JSON)")] = None,
    title: Annotated[str | None, typer.Option(help="Report title (default: the one replay used)")] = None,
    max_rows: Annotated[int | None, typer.Option(help="Rows in the per-risk tables (default: replay's)")] = None,
) -> None:
    """Write report.md, detailed_results.md and the exports again from an existing report.json."""
    result = load_json(report)
    opts = result.get("options") or {}
    target = out or report.parent
    target.mkdir(parents=True, exist_ok=True)
    _write_markdown(
        result,
        target,
        title=title or opts.get("title") or "Cross-lingual consistency report",
        max_examples=max_rows or opts.get("max_examples") or 25,
    )
    typer.echo(f"→ {target / REPORT_MD}, {target / DETAILED_MD}, results.xml, violations.jsonl, metrics.csv")


@app.command("catalogue-snapshot")
def catalogue_snapshot(
    mapper: Annotated[Path, typer.Option(help="The mapper executable; its Python environment is used")],
    out: Annotated[Path, typer.Option(help="Where to write the snapshot JSON")],
    model: Annotated[
        str, typer.Option(help="Sentence-transformers model for semantic closeness ('' for none)")
    ] = "sentence-transformers/all-MiniLM-L6-v2",
    top_k: Annotated[int, typer.Option(help="Most similar risks kept per risk")] = 25,
    min_cosine: Annotated[float, typer.Option(help="Smallest cosine kept (loose mode can only use higher)")] = 0.6,
) -> None:
    """Snapshot the risk catalogue graph (groups, mappings, similarities) for loose evaluation."""
    from asago_mt.runner import catalogue_fingerprint, catalogue_id, installed_packages

    fp = catalogue_fingerprint(None, installed_packages(mapper))
    data = make_snapshot(mapper, model=model, top_k=top_k, min_cosine=min_cosine, catalogue_id=catalogue_id(fp))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), "utf-8")
    n_out = sum(1 for v in data["risks"].values() if v.get("output", True))
    typer.echo(
        f"{len(data['risks'])} risks ({n_out} the mapper can output), {len(data['groups'])} groups, "
        f"similarities for {len(data['semantic'])}; catalogue {data['catalogue']} → {out}"
    )


@app.command()
def gate(
    report: Annotated[Path, typer.Argument(help="report.json written by `asago-mt replay`")],
    baseline: Annotated[Path, typer.Option(help="Baseline JSON to compare with (or to write)")],
    write_baseline: Annotated[
        bool, typer.Option("--write-baseline", help="Write the baseline from this report instead of comparing")
    ] = False,
    note: Annotated[str, typer.Option(help="With --write-baseline: what this baseline is")] = "",
    agreement_tolerance: Annotated[float, typer.Option(help="Allowed drop in chance-corrected agreement")] = 0.05,
    recall_tolerance: Annotated[float, typer.Option(help="Allowed drop in ground-truth recall per language")] = 0.05,
    precision_tolerance: Annotated[
        float, typer.Option(help="Allowed drop in ground-truth precision per language")
    ] = 0.05,
    summary: Annotated[Path | None, typer.Option(help="Also append the Markdown summary to this file")] = None,
    warn_only: Annotated[bool, typer.Option(help="Report regressions but exit 0")] = False,
    junit: Annotated[Path | None, typer.Option(help="Also write the checks as JUnit XML to this file")] = None,
) -> None:
    """Compare a report with a stored baseline; exit 1 on a regression. Prints a Markdown summary."""
    data = load_json(report)
    if write_baseline:
        baseline.parent.mkdir(parents=True, exist_ok=True)
        baseline.write_text(json.dumps(make_baseline(data, note=note), indent=2, ensure_ascii=False) + "\n", "utf-8")
        typer.echo(f"wrote baseline {baseline}")
        return
    base = load_json(baseline)
    res = compare(data, base, Tolerances(agreement_tolerance, recall_tolerance, precision_tolerance))
    md = render(res, report=data, baseline=base)
    typer.echo(md)
    if summary is not None:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(md + "\n")
    if junit is not None:
        from asago_mt.gate import junit_xml

        junit.write_text(junit_xml(res, baseline=base), encoding="utf-8")
    if not res.passed and not warn_only:
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
