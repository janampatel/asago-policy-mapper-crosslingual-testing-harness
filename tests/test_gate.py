from __future__ import annotations

import copy
import json

import pytest
from typer.testing import CliRunner

from asago_mt.cli import app
from asago_mt.gate import Tolerances, compare, make_baseline, render


def _report(cc=0.5, recall_de=0.6, stable_de=("a", "b"), config=None, catalogues=("cat1",), rerun=1.0):
    return {
        "options": {"reference": "en"},
        "inventory": {
            "languages": ["en", "de"],
            "runs_per_case": {"X-en": 2, "X-de": 2},
            "config": config or {"bi_encoder_model": "m"},
            "provenance": {"mapper_commits": ["abc123"], "catalogues": list(catalogues)},
        },
        "consistency": {
            "rerun": {"mean": rerun},
            "cross_lingual": {
                "reference_vs_others": cc + 0.1,
                "reference_vs_others_chance_corrected": cc,
                "pairs": {"en-de": {"chance_corrected_mean": cc}},
            },
        },
        "gold": {
            "by_language": {
                "en": {"recall": 0.8, "precision": 0.5, "f1": 0.6},
                "de": {"recall": recall_de, "precision": 0.5, "f1": 0.55},
            },
            "risks": [{"verdict": "found in every language"}],
        },
        "outputs": {"X-en": {"stable": ["a", "b", "c"]}, "X-de": {"stable": list(stable_de)}},
    }


def test_identical_report_passes():
    base = make_baseline(_report(), note="n")
    res = compare(_report(), base)
    assert res.passed and not res.risk_changes and not res.notes
    assert "✅" in render(res, report=_report(), baseline=base)


def test_drop_beyond_tolerance_fails_and_within_passes():
    base = make_baseline(_report())
    assert not compare(_report(cc=0.44), base).passed
    assert compare(_report(cc=0.46), base).passed
    res = compare(_report(recall_de=0.5), base)
    assert [c.name for c in res.checks if c.status == "FAIL"] == ["`de` ground-truth recall"]
    assert compare(_report(recall_de=0.5), base, Tolerances(recall=0.2)).passed


def test_improvement_and_changes_are_reported_but_do_not_fail():
    base = make_baseline(_report())
    res = compare(
        _report(cc=0.7, stable_de=("a", "b", "z"), config={"bi_encoder_model": "n"}, catalogues=["cat2"]), base
    )
    assert res.passed
    assert res.risk_changes == {"X-de": {"added": ["z"], "removed": []}}
    notes = " ".join(res.notes)
    assert "refresh the baseline" in notes and "`bi_encoder_model`" in notes and "catalogue differs" in notes


def test_missing_cases_and_metrics_fail():
    base = make_baseline(_report())
    r = _report()
    del r["outputs"]["X-de"]
    del r["gold"]["by_language"]["de"]
    res = compare(r, base)
    assert not res.passed
    assert any("without runs now: X-de" in p for p in res.problems)
    assert any("`de` ground-truth recall: not in the new report" in p for p in res.problems)


def test_new_rerun_noise_is_noted():
    base = make_baseline(_report())
    assert any("non-determinism" in n for n in compare(_report(rerun=0.8), base).notes)


def test_unknown_baseline_format_fails():
    base = make_baseline(_report())
    base["baseline_version"] = 99
    assert not compare(_report(), base).passed


@pytest.mark.parametrize(("cc", "code"), [(0.5, 0), (0.3, 1)])
def test_cli_writes_baseline_compares_and_appends_summary(tmp_path, cc, code):
    rep, base, summary = tmp_path / "report.json", tmp_path / "b" / "base.json", tmp_path / "summary.md"
    rep.write_text(json.dumps(_report()))
    cli = CliRunner()
    assert cli.invoke(app, ["gate", str(rep), "--baseline", str(base), "--write-baseline"]).exit_code == 0
    rep.write_text(json.dumps(_report(cc=cc)))
    res = cli.invoke(app, ["gate", str(rep), "--baseline", str(base), "--summary", str(summary)])
    assert res.exit_code == code, res.output
    assert summary.read_text().startswith("## ")
    warn = cli.invoke(app, ["gate", str(rep), "--baseline", str(base), "--warn-only"])
    assert warn.exit_code == 0


def test_baseline_does_not_alias_the_report():
    r = _report()
    base = make_baseline(r)
    r2 = copy.deepcopy(r)
    r2["outputs"]["X-en"]["stable"].append("new")
    assert base["stable_risks"]["X-en"] == ["a", "b", "c"]


def _with_loose(report, de_cc):
    r = copy.deepcopy(report)
    for lang, cc in (("en", 0.5), ("de", de_cc)):
        r["gold"]["by_language"][lang]["loose"] = {"recall_chance_corrected": cc}
    return r


def test_loose_recall_is_gated_only_when_both_have_it():
    base = make_baseline(_with_loose(_report(), 0.4))
    assert compare(_with_loose(_report(), 0.37), base).passed
    res = compare(_with_loose(_report(), 0.3), base)
    assert [c.name for c in res.checks if c.status == "FAIL"] == ["`de` loose recall, chance-corrected"]
    res = compare(_report(), base)  # strict-only report against a loose baseline
    assert res.passed and any("--eval-mode loose" in n for n in res.notes)
    assert compare(_with_loose(_report(), 0.1), make_baseline(_report())).passed  # strict baseline


def test_gate_writes_junit(tmp_path):
    import xml.etree.ElementTree as ET

    rep, base, junit = tmp_path / "report.json", tmp_path / "base.json", tmp_path / "gate.xml"
    rep.write_text(json.dumps(_report(recall_de=0.5)))
    base.write_text(json.dumps(make_baseline(_report())))
    res = CliRunner().invoke(app, ["gate", str(rep), "--baseline", str(base), "--junit", str(junit)])
    assert res.exit_code == 1
    root = ET.parse(junit).getroot()
    failed = [tc.get("name") for tc in root.iter("testcase") if tc.find("failure") is not None]
    assert failed == ["de ground-truth recall"]
    assert root.get("tests") == str(len(list(root.iter("testcase"))))
