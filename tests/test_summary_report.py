"""report.md (the overview): written by replay, complete, and convertible (plain pipe tables)."""

from __future__ import annotations

import json
import re

import yaml
from typer.testing import CliRunner

from asago_mt.cli import app
from asago_mt.summary_report import _table, key_findings
from tests.test_replay import _write_bench


def _replay(tmp_path, *extra):
    cases_dir, runs_dir = _write_bench(tmp_path)
    out = tmp_path / "out"
    args = ["replay", "--runs", str(runs_dir), "--cases", str(cases_dir), "--out", str(out), *extra]
    res = CliRunner().invoke(app, args)
    assert res.exit_code == 0, res.output
    return out


def test_replay_writes_a_summary_with_every_section(tmp_path):
    out = _replay(tmp_path, "--title", 'Tiny "benchmark"')
    md = (out / "report.md").read_text()
    front = md.split("---\n")[1]
    assert yaml.safe_load(front)["title"] == 'Tiny "benchmark"'
    for heading in (
        "## Summary",
        "### Key findings",
        "## 1. Experiment setup",
        "### 1.2 Language versions",
        "### 1.5 Evaluation settings",
        "## 2. Cross-lingual agreement (CLA)",
        "## 3. Loss stage",
        "## 4. Ground-truth recall and precision",
        "## Appendix A. Glossary",
        "## Appendix B. Pipeline configuration",
        "## Appendix C. Scores of every run",
    ):
        assert heading in md, heading


def test_tables_are_plain_and_well_formed(tmp_path):
    md = (_replay(tmp_path) / "report.md").read_text()
    assert "<br" not in md and "<table" not in md and "![" not in md
    lines = md.split("\n")
    for i, line in enumerate(lines):
        if re.match(r"^\|[:-]", line):  # a header rule: header above, same column count
            cols = line.count("|")
            assert lines[i - 1].count("|") - lines[i - 1].count("\\|") == cols
            j = i + 1
            while j < len(lines) and lines[j].startswith("|"):
                assert lines[j].count("|") - lines[j].count("\\|") == cols, lines[j]
                j += 1
            assert j == len(lines) or lines[j] == ""  # a blank line closes every table


def test_replay_writes_both_markdown_files_and_render_rebuilds_them(tmp_path):
    out = _replay(tmp_path, "--title", "Tiny")
    report, detailed = (out / "report.md").read_text(), (out / "detailed_results.md").read_text()
    assert "`detailed_results.md`" in report and "`report.md`" in detailed
    assert not (out / "summary.md").exists()
    (out / "report.md").unlink()
    (out / "detailed_results.md").unlink()
    res = CliRunner().invoke(app, ["render", str(out / "report.json")])
    assert res.exit_code == 0, res.output
    assert (out / "report.md").read_text() == report  # same title and rows as replay used
    assert (out / "detailed_results.md").read_text() == detailed


def test_report_json_describes_the_experiment(tmp_path):
    out = _replay(tmp_path)
    exp = json.loads((out / "report.json").read_text())["experiment"]
    assert exp["generated"] and exp["harness"]["version"]
    assert set(exp["cases"]) == {"X-en", "X-es", "Y-en", "Y-es"}
    assert exp["cases"]["X-en"]["runs"] == 2 and exp["cases"]["X-en"]["characters"] == len("text of X-en\n")
    assert exp["policies"]["X"]["ground_truth"]["risks"] == 1
    assert exp["evaluation"]["mode"] == "strict" and exp["evaluation"]["reference"] == "en"


def test_key_findings_come_from_the_numbers(tmp_path):
    out = _replay(tmp_path)
    r = json.loads((out / "report.json").read_text())
    findings = " ".join(key_findings(r))
    # rerun 0.875 and en vs others 0.333 (see test_replay)
    assert "0.33" in findings and "0.88" in findings
    assert "Loss stage" in findings and "Ground-truth recall and precision (strict" in findings


def test_cells_cannot_break_a_table():
    lines = _table(["a", "b"], [["x | y", "two\nlines"]])
    assert lines[2] == "| x \\| y | two lines |"
