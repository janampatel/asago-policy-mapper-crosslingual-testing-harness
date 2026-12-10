"""The property gate, the regression-gate alias, and the property exports."""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET

import pytest
from typer.testing import CliRunner

from asago_mt.cli import app
from asago_mt.exports import properties_xml, verification_json, write_exports
from asago_mt.property_gate import GateSpec, check, junit, make_baseline, render


def _res(prop, follow, verdict, provisional=(), intent="P"):
    return {
        "property_id": prop,
        "intent": intent,
        "source": "en",
        "follow_up": follow,
        "relation": "invariant",
        "transformation": "translation",
        "runs": [2, 2],
        "verdict": verdict,
        "reason": f"{verdict} because",
        "provisional": list(provisional),
        "checks": [{"check": "jaccard_drop", "verdict": verdict, "estimate": 0.1, "tolerance": 0.05}],
    }


REPORT = {
    "properties": {
        "results": [
            _res("formatting_invariance", "en/formatting", "PASS"),
            _res("language_invariance", "de", "FAIL"),
            _res("paraphrase_invariance", "en/para", "INCONCLUSIVE", ["equivalence reviewed by a model only"]),
        ],
        "summary": {"PASS": 1, "FAIL": 1, "INCONCLUSIVE": 1},
    }
}


def test_requirements():
    ok = check(REPORT, GateSpec(require={"formatting_invariance": "PASS"}))
    assert ok.passed and len(ok.findings) == 1
    bad = check(REPORT, GateSpec(require={"*": "not-FAIL"}))
    assert not bad.passed and [f.key.split(" | ")[0] for f in bad.findings if not f.ok] == ["language_invariance"]
    # A specific requirement wins over the wildcard.
    mixed = check(
        REPORT, GateSpec(require={"*": "PASS", "language_invariance": "not-FAIL", "paraphrase_*": "not-FAIL"})
    )
    assert {f.key.split(" | ")[0]: f.ok for f in mixed.findings} == {
        "formatting_invariance": True,
        "language_invariance": False,
        "paraphrase_invariance": True,
    }


def test_provisional_policy():
    spec = GateSpec(require={"paraphrase_invariance": "not-FAIL"}, provisional="fail")
    res = check(REPORT, spec)
    assert not res.passed and "provisional" in res.findings[0].reason
    assert check(REPORT, GateSpec(require={"paraphrase_invariance": "not-FAIL"})).passed


def test_ratchet():
    base = make_baseline(REPORT)
    assert check(REPORT, GateSpec(), base).passed
    worse = json.loads(json.dumps(REPORT))
    worse["properties"]["results"][0]["verdict"] = "INCONCLUSIVE"
    worse["properties"]["results"][1]["verdict"] = "PASS"
    del worse["properties"]["results"][2]
    res = check(worse, GateSpec(), base)
    assert not res.passed
    assert [(a, b) for _, a, b in res.worse] == [("PASS", "INCONCLUSIVE")]
    assert [(a, b) for _, a, b in res.better] == [("FAIL", "PASS")]
    assert len(res.missing) == 1
    md = render(res)
    assert "got worse" in md and "Improved" in md and "not in this report" in md
    root = ET.fromstring(junit(res))
    assert int(root.find("testsuite").get("failures")) == 2  # one worse, one missing


def test_problems():
    assert check({}, GateSpec()).problems == ["the report has no property results (made by an older harness?)"]
    errs = {"properties": {"results": [], "errors": [{"property_id": "x", "reason": "relation mismatch"}]}}
    assert not check(errs, GateSpec()).passed
    assert check(REPORT, GateSpec(), {"baseline_version": 99}).problems


def test_cli_gate_property(tmp_path):
    rep = tmp_path / "report.json"
    rep.write_text(json.dumps(REPORT))
    gate = tmp_path / "gate.yaml"
    gate.write_text("require:\n  formatting_invariance: PASS\nbaseline: base.json\n")
    run = CliRunner().invoke
    res = run(app, ["gate-property", str(rep), "--require", str(gate), "--write-baseline", str(tmp_path / "base.json")])
    assert res.exit_code == 0 and (tmp_path / "base.json").is_file()
    res = run(
        app,
        [
            "gate-property",
            str(rep),
            "--require",
            str(gate),
            "--junit",
            str(tmp_path / "g.xml"),
            "--summary",
            str(tmp_path / "s.md"),
        ],
    )
    assert res.exit_code == 0, res.output
    assert "passed" in (tmp_path / "s.md").read_text() and (tmp_path / "g.xml").is_file()
    gate.write_text("require:\n  '*': PASS\n")
    assert run(app, ["gate-property", str(rep), "--require", str(gate)]).exit_code == 1


def test_gate_regression_is_the_regression_gate():
    # The same function under its explicit name (help text is styled by the terminal, so not matched).
    from asago_mt import cli

    names = {c.name: c.callback for c in cli.app.registered_commands}
    assert names["gate-regression"] is cli.gate
    assert CliRunner().invoke(app, ["gate-regression", "--help"]).exit_code == 0


def test_property_exports(tmp_path):
    root = ET.fromstring(properties_xml(REPORT))
    suites = {s.get("name"): s for s in root}
    assert suites["language_invariance"].get("failures") == "1"
    assert suites["paraphrase_invariance"].get("skipped") == "1"
    assert suites["formatting_invariance"].find("testcase").get("name") == "en -> en/formatting"
    doc = json.loads(verification_json(REPORT))
    assert doc["verification_version"] == 1 and doc["summary"] == {"PASS": 1, "FAIL": 1, "INCONCLUSIVE": 1}
    assert doc["properties"][2]["provisional"] == ["equivalence reviewed by a model only"]
    assert doc["properties"][0]["checks"]["jaccard_drop"]["estimate"] == 0.1
    assert "not a formal verification" in doc["statement"]
    # Older reports without properties get no property exports.
    written = {p.name for p in write_exports({"metamorphic_relations": []}, tmp_path / "old")}
    assert "properties.xml" not in written and "verification.json" not in written


@pytest.mark.parametrize("name", ["properties.xml", "verification.json"])
def test_replay_writes_the_property_exports(tmp_path, name):
    from tests.test_replay import _write_bench

    cases_dir, runs_dir = _write_bench(tmp_path)
    out = tmp_path / "out"
    res = CliRunner().invoke(app, ["replay", "--runs", str(runs_dir), "--cases", str(cases_dir), "--out", str(out)])
    assert res.exit_code == 0, res.output
    assert (out / name).is_file()


def test_the_committed_gate_passes_on_the_committed_example():
    from pathlib import Path

    from asago_mt.property_gate import load_baseline, load_spec

    root = Path(__file__).resolve().parents[1]
    gate = root / "benchmark/gates/guy-nhs.yaml"
    spec = load_spec(gate)
    report = json.loads((root / "examples/guy-nhs/report/llm-free_mapper-main_transformations/report.json").read_text())
    res = check(report, spec, load_baseline(gate.parent / spec.baseline))
    assert res.passed, render(res)
    assert len(res.findings) == 1  # formatting invariance
