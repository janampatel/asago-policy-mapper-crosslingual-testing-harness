"""Metamorphic relations and the machine-readable exports (JUnit XML, JSON Lines, CSV).

Uses the tiny benchmark of test_replay (reference en, follow-up es):

X  en#1 {a,b,c}  en#2 {a,b,d}    es#1 {a,b}  es#2 {a,b}
Y  en#1 {p}      en#2 {p}        es#1 {q}    es#2 {q}
"""

from __future__ import annotations

import csv
import io
import json
import xml.etree.ElementTree as ET

import pytest
from typer.testing import CliRunner

from asago_mt.cli import app
from tests.test_replay import _write_bench


@pytest.fixture
def out(tmp_path):
    cases_dir, runs_dir = _write_bench(tmp_path)
    out = tmp_path / "out"
    res = CliRunner().invoke(app, ["replay", "--runs", str(runs_dir), "--cases", str(cases_dir), "--out", str(out)])
    assert res.exit_code == 0, res.output
    return out


def _mrs(out):
    return {m["intent"]: m for m in json.loads((out / "report.json").read_text())["metamorphic_relations"]}


def test_relations_count_violations_and_give_a_verdict(out):
    mrs = _mrs(out)
    x, y = mrs["X"], mrs["Y"]
    assert (x["id"], x["relation"], x["source"], x["follow_up"]) == ("MR1", "translation invariance", "en", "es")
    # X: stable en {a,b}, es {a,b}: c and d are not stable in en, so they are noise, not violations
    assert (x["lost"], x["gained"], x["violations"]) == ([], [], 0)
    # en reruns differ and 2 runs cannot reach significance: not decidable
    assert x["status"] == "skipped"
    # Y: p only in en, q only in es, and every rerun is identical: both violations are certain
    assert (y["lost"], y["gained"], y["violation_rate"], y["status"]) == (["p"], ["q"], 1.0, "fail")
    assert "reruns are identical" in y["reason"]
    assert x["gold_lost"] == []  # gold "a" is found in both


def test_junit_xml_has_one_testcase_per_relation_and_follow_up(out):
    root = ET.parse(out / "results.xml").getroot()
    assert root.tag == "testsuites" and root.get("tests") == "2" and root.get("failures") == "1"
    suite = root.find("testsuite")
    assert suite is not None and suite.get("name") == "MR1 translation invariance"
    cases = {tc.get("classname"): tc for tc in suite.findall("testcase")}
    assert set(cases) == {"asago_mt.MR1.X", "asago_mt.MR1.Y"}
    assert cases["asago_mt.MR1.Y"].find("failure") is not None
    assert cases["asago_mt.MR1.X"].find("skipped") is not None
    assert cases["asago_mt.MR1.Y"].get("name") == "en -> es"


def test_violations_jsonl_lists_each_violation_with_its_stage(out):
    lines = [json.loads(line) for line in (out / "violations.jsonl").read_text().splitlines()]
    assert {(v["risk_id"], v["direction"]) for v in lines} == {("p", "lost"), ("q", "gained")}
    p = next(v for v in lines if v["risk_id"] == "p")
    # p is never retrieved in es (see test_replay): lost at retrieval
    assert (p["kept_in"], p["missing_in"], p["stage"], p["kept_runs"]) == ("en", "es", "retrieval", "2/2")
    q = next(v for v in lines if v["risk_id"] == "q")
    assert (q["kept_in"], q["missing_in"], q["stage"]) == ("es", "en", "grounding")
    assert p["in_ground_truth"] is False and p["relation"] == "MR1"


def test_metrics_csv_is_tidy(out):
    rows = list(csv.DictReader(io.StringIO((out / "metrics.csv").read_text())))
    assert list(rows[0]) == ["scope", "intent", "a", "b", "metric", "value"]
    got = {(r["scope"], r["intent"], r["a"], r["b"], r["metric"]): r["value"] for r in rows}
    assert got[("overall", "", "", "", "rerun_agreement")] == "0.875"
    assert got[("pair", "", "en", "es", "agreement")] == "0.333"
    assert got[("version", "", "en", "", "strict_recall")] == "1.0"
    assert got[("relation:MR1", "Y", "en", "es", "violations")] == "2"
    assert got[("relation:MR1", "Y", "en", "es", "passed")] == "0"


def test_reports_show_the_relations_table(out):
    for name in ("report.md", "detailed_results.md"):
        md = (out / name).read_text()
        assert "Metamorphic relations" in md and "MR1 translation invariance" in md
        assert "| failed: reruns are identical" in md or "failed: reruns are identical" in md


def test_render_rewrites_the_exports(out):
    for name in ("results.xml", "violations.jsonl", "metrics.csv"):
        (out / name).unlink()
    res = CliRunner().invoke(app, ["render", str(out / "report.json")])
    assert res.exit_code == 0, res.output
    assert all((out / n).is_file() for n in ("results.xml", "violations.jsonl", "metrics.csv"))


def test_relation_ids_by_kind_of_follow_up():
    from asago_mt.analysis import Analysis

    assert Analysis.relation_of("en", "de") == ("MR1", "translation invariance")
    assert Analysis.relation_of("en", "en/para_heavy") == ("MR2", "paraphrase invariance")
    assert Analysis.relation_of("en", "en/reordered") == ("MR3", "same-language variant invariance")


def test_reports_never_record_local_absolute_paths():
    from asago_mt.analysis import _portable

    assert _portable("/home/someone/projects/x/../nexus") == "…/nexus"
    assert _portable("--nexus-base-dir") == "--nexus-base-dir"
    assert _portable("../mapper/.venv") == "../mapper/.venv"
