"""End-to-end replay on a tiny hand-computed benchmark.

Two intents (X, Y) × two languages (en, es) × two runs each.

X  en#1 {a,b,c}  en#2 {a,b,d}    es#1 {a,b}  es#2 {a,b}
   (all retrieve a,b,c,d; es grounding rejects c and d; en queries/es queries in English)
Y  en#1 {p}      en#2 {p}        es#1 {q}    es#2 {q}
   (en retrieves p,q and grounding rejects q; es only retrieves q; es queries in Spanish)

Expected values are worked out in the comments next to each assertion.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from asago_mt.cli import app
from asago_mt.runs import load_runs
from asago_mt.schema import sha256_text
from tests.factory import make_trace

EN_Q = ["risk of biased training data", "human oversight of AI systems"]
ES_Q = ["riesgo de sesgo en los datos de entrenamiento", "supervisión humana de los sistemas de IA"]

RUNS = {
    "X-en": [
        make_trace(["a", "b", "c"], retrieved=["a", "b", "c", "d"], queries=EN_Q),
        make_trace(["a", "b", "d"], retrieved=["a", "b", "c", "d"], queries=EN_Q),
    ],
    "X-es": [make_trace(["a", "b"], retrieved=["a", "b", "c", "d"], queries=EN_Q) for _ in range(2)],
    "Y-en": [make_trace(["p"], retrieved=["p", "q"], queries=EN_Q) for _ in range(2)],
    "Y-es": [make_trace(["q"], retrieved=["q"], queries=ES_Q) for _ in range(2)],
}


def _write_bench(root: Path) -> tuple[Path, Path]:
    cases_dir, runs_dir = root / "cases", root / "runs"
    cases_dir.mkdir()
    for intent in ("X", "Y"):
        for lang, other in (("en", "es"), ("es", "en")):
            cid = f"{intent}-{lang}"
            text = f"text of {cid}\n"
            (cases_dir / f"{cid}.txt").write_text(text)
            case = {
                "case": cid,
                "intent": intent,
                "context": {"language": lang},
                "text": f"{cid}.txt",
                "text_sha256": sha256_text(text),
                "siblings": {f"{intent}-{other}": "invariant"},
            }
            if intent == "X":
                case["gold"] = {"required": ["a"], "acceptable": ["b"], "placeholder": True}
            (cases_dir / f"{cid}.yaml").write_text(yaml.safe_dump(case))
            for k, data in enumerate(RUNS[cid], start=1):
                d = runs_dir / cid / f"run-{k}"
                d.mkdir(parents=True)
                (d / "risk-extraction.json").write_text(json.dumps(data))
    return cases_dir, runs_dir


@pytest.fixture
def report(tmp_path):
    cases_dir, runs_dir = _write_bench(tmp_path)
    out = tmp_path / "out"
    res = CliRunner().invoke(app, ["replay", "--runs", str(runs_dir), "--cases", str(cases_dir), "--out", str(out)])
    assert res.exit_code == 0, res.output
    return json.loads((out / "report.json").read_text()), (out / "detailed_results.md").read_text()


def test_consistency_numbers(report):
    r, _ = report
    cons = r["consistency"]
    # rerun: X-en 2/4=.5, X-es 1, Y-en 1, Y-es 1 -> .875
    assert cons["rerun"]["mean"] == 0.875
    # cross en-es: X all four pairs 2/3; Y all pairs 0 -> (.667 + 0) / 2
    assert cons["cross_lingual"]["pairs"]["en-es"]["mean"] == pytest.approx(0.333, abs=1e-3)
    # stable sets: X {a,b} vs {a,b} = 1; Y {p} vs {q} = 0
    assert cons["cross_lingual"]["reference_vs_others_stable"] == 0.5
    assert cons["consistency_index"] == pytest.approx(0.333 / 0.875, abs=2e-3)


def test_stage_attribution(report):
    att = report[0]["localisation"]["stage_attribution"]
    # X: c and d lost in es at grounding (4 pairs); Y: p never retrieved in es (4), q rejected in en (4)
    assert att["pooled"]["counts"] == {"retrieval": 4, "grounding": 8}
    assert att["lost_in"]["es"]["counts"] == {"retrieval": 4, "grounding": 4}
    assert att["lost_in"]["en"]["counts"] == {"grounding": 4}
    # reruns: X-en #1 vs #2 differ in c and d, both rejected at grounding
    assert att["rerun_baseline"]["counts"] == {"grounding": 2}


def test_retention(report):
    ret = report[0]["localisation"]["retention"]
    assert ret["en (rerun)"] == {"reference_risks": 8, "after_retrieval": 1.0, "final": 0.75}
    assert ret["es"]["after_retrieval"] == 0.75 and ret["es"]["final"] == 0.5
    assert ret["es"]["final_gap_points"] == -25.0


def test_query_language(report):
    ql = report[0]["localisation"]["query_language"]
    assert ql["by_language"]["es"] == {"en": 2, "es": 2}
    agree = ql["agreement_with_reference"]
    assert agree["reference_language"] == {"mean": 0.667, "runs": 2}
    assert agree["source_language"] == {"mean": 0.0, "runs": 2}


def test_consistent_losses_are_explained(report):
    losses = report[0]["consistent_losses"]
    got = {(v["intent"], v["risk_id"], v["kept_in"], v["lost_in"], v["stage"]) for v in losses}
    assert got == {("Y", "p", "en", "es", "retrieval"), ("Y", "q", "es", "en", "grounding")}
    p = next(v for v in losses if v["risk_id"] == "p")
    assert p["losses"][0]["details"]["queries"] == ES_Q
    assert p["losses"][0]["details"]["kept_evidence"] == ["evidence for p"]


def test_gold_subset(report):
    gold = report[0]["gold"]
    assert gold["placeholder_labels"] is True
    en, es = gold["by_language"]["en"], gold["by_language"]["es"]
    # X-en runs: {a,b,c} and {a,b,d}; required a, acceptable b -> precision 2/3, recall 1
    assert (en["recall"], en["precision"], en["runs"]) == (1.0, 0.667, 2)
    assert (es["recall"], es["precision"], es["passes"]) == (1.0, 1.0, 2)
    assert en["passes"] == 2  # recall 1.0 >= 0.8 and precision 0.667 >= 0.6
    assert gold["method"].startswith("upstream asago-policy-mapper eval")
    assert [r["verdict"] for r in gold["risks"]] == ["found in every language"]
    assert len(gold["per_run"]["X-en"]) == 2 and gold["per_run"]["X-en"][0]["matched_ids"] == ["a"]


def test_markdown_has_every_section(report):
    _, md = report
    for heading in (
        "## Key metrics",
        "## Summary",
        "## Cross-lingual agreement (CLA)",
        "### Is CLA lower than rerun noise explains?",
        "### Per intent",
        "## Loss stage",
        "### Retention",
        "### Query language",
        "## Ground-truth recall and precision",
        "## Consistent losses",
        "## Configuration",
    ):
        assert heading in md
    assert "Placeholder labels" in md
    assert "Y · `p`" in md
    assert "inconclusive (too few runs)" in md  # the mini benchmark has 2 runs per case


def test_index_layout_matches_default_layout(tmp_path):
    cases_dir, runs_dir = _write_bench(tmp_path)
    index = {cid: [f"runs/{cid}/run-{k}" for k in (1, 2)] for cid in RUNS}
    (tmp_path / "index.yaml").write_text(yaml.safe_dump(index))
    a = load_runs(runs_dir, sorted(RUNS))
    b = load_runs(Path("unused"), sorted(RUNS), index=tmp_path / "index.yaml")
    assert {k: [r.final_ids for r in v] for k, v in a.runs.items()} == {
        k: [r.final_ids for r in v] for k, v in b.runs.items()
    }


def test_missing_runs_are_reported(tmp_path):
    cases_dir, runs_dir = _write_bench(tmp_path)
    import shutil

    shutil.rmtree(runs_dir / "Y-es")
    out = tmp_path / "out"
    res = CliRunner().invoke(app, ["replay", "--runs", str(runs_dir), "--cases", str(cases_dir), "--out", str(out)])
    assert res.exit_code == 0, res.output
    assert "1 case(s) have no runs" in (out / "detailed_results.md").read_text()


def test_retrieval_signals(report):
    data, md = report
    sig = data["localisation"]["retrieval_signals"]
    assert set(sig) == {"en", "es"}
    # the factory gives every final risk bm25_rank 1 and embedding distance 0.2
    assert sig["en"]["bm25_match_share"] == 1.0 and sig["en"]["median_embedding_distance"] == 0.2
    assert sig["en"]["final_risks"] == 3 + 3 + 1 + 1  # X-en runs have 3 risks each, Y-en runs 1
    assert "### How final risks were matched" in md


def test_mapper_log_gives_the_universe_but_not_a_run_record(tmp_path):
    cases_dir, runs_dir = _write_bench(tmp_path)
    for log_dir in runs_dir.glob("*/run-*"):
        (log_dir / "mapper.log").write_text("INFO index: Local bi-encoder index built: 20 risks, m (1s)\n")
    out = tmp_path / "out"
    res = CliRunner().invoke(app, ["replay", "--runs", str(runs_dir), "--cases", str(cases_dir), "--out", str(out)])
    assert res.exit_code == 0, res.output
    data = json.loads((out / "report.json").read_text())
    prov = data["inventory"]["provenance"]
    assert prov["runs_with_record"] == 0 and prov["runs_without_record"] == 8
    cross = data["consistency"]["cross_lingual"]
    assert cross["output_universe"] == [20]
    assert cross["reference_vs_others_chance_corrected"] is not None
    assert cross["reference_vs_others_chance_corrected"] < cross["reference_vs_others"]


def test_report_opens_with_the_evaluation_settings(report):
    _, md = report
    lines = md.split("\n")
    assert lines[0].endswith(": detailed results") and "`report.md`" in lines[2]
    assert lines[4] == "## Evaluation settings"
    table = "\n".join(lines[6:24])
    for row in ("| Input policies |", "| Languages |", "| Runs |", "| LLM |", "| Strict evaluation |"):
        assert row in table, row
    assert "| Loose evaluation | off" in table  # replay without --eval-mode loose
    assert "`en` (reference)" in table and "2 per language version" in table
