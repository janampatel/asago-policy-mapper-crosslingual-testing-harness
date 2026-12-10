"""Property verification inside the analysis, the replay CLI and the reports.

Includes a regression test on the real Guy's and St Thomas' NHS runs (LLM-free,
mapper ca4309a defaults): ``tests/fixtures/guy-nhs-ir-final-sets.json`` holds the
final risk set of each of those runs, and the checked-in example report made
from them is the reference for every number the earlier analysis produced.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from asago_mt.adapters.policy_mapper import parse_trace
from asago_mt.analysis import Analysis, Options
from asago_mt.cli import app
from asago_mt.properties import PropertySpec, default_properties
from asago_mt.report import render_markdown
from asago_mt.schema import Case, load_cases
from asago_mt.summary_report import render_summary
from tests.factory import make_trace
from tests.test_replay import _write_bench

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = Path(__file__).parent / "fixtures" / "guy-nhs-ir-final-sets.json"
EXAMPLE = ROOT / "examples" / "guy-nhs" / "report" / "llm-free_ca4309a_defaults" / "report.json"
GUY_CASES = ROOT / "benchmark" / "cases" / "cross-lingual" / "asago-policy-examples" / "guy-nhs"


def _cases(versions: list[tuple[str, str | None]]) -> dict[str, Case]:
    ids = [f"X-{lang}" + (f"-{v}" if v else "") for lang, v in versions]
    out = {}
    for cid, (lang, variant) in zip(ids, versions, strict=True):
        out[cid] = Case.model_validate(
            {
                "case": cid,
                "intent": "X",
                "context": {"language": lang},
                "variant": variant,
                "text": "x.txt",
                "text_sha256": "0" * 64,
                "siblings": {o: "invariant" for o in ids if o != cid},
            }
        )
    return out


def _run(spec: dict[str, list[str]], cases: dict[str, Case], **opts) -> dict:
    runs = {
        cid: [parse_trace(make_trace(f), case_id=cid, run_id=f"{cid}#{k}") for k, f in enumerate(sets)]
        for cid, sets in spec.items()
    }
    return Analysis(cases, runs, Options(**opts)).run()


NOISY = [["a", "b"], ["a", "b", "c"], ["a", "c"], ["a", "b", "c"], ["a", "b"]]


def test_analysis_reports_properties_alongside_the_legacy_result():
    cases = _cases([("en", None), ("de", None)])
    r = _run({"X-en": NOISY, "X-de": list(reversed(NOISY))}, cases)
    # The earlier rerun-noise test is unchanged...
    (mr,) = r["metamorphic_relations"]
    assert mr["status"] == "pass" and mr["verdict"] == "consistent within noise"
    # ...but the property decision does not read "not significant" as "holds".
    (res,) = r["properties"]["results"]
    assert res["property_id"] == "language_invariance"
    assert (res["source"], res["follow_up"], res["runs"]) == ("en", "de", [5, 5])
    assert res["verdict"] == "INCONCLUSIVE"
    assert mr["property_id"] == "language_invariance" and mr["property_verdict"] == "INCONCLUSIVE"
    perm = res["evidence"]["permutation_test"]
    assert perm["p_value"] == 1.0 and perm["result"] == "consistent within noise"
    assert r["properties"]["summary"] == {"PASS": 0, "FAIL": 0, "INCONCLUSIVE": 1}
    assert [s["id"] for s in r["properties"]["specs"]][:2] == ["language_invariance", "paraphrase_invariance"]
    assert {"property_id": "paraphrase_invariance", "reason": "no paraphrase comparison has runs"} in r["properties"][
        "not_applicable"
    ]
    assert r["properties"]["errors"] == [] and r["properties"]["missing_runs"] == []
    # Only invariance was checked: the report says sensitivity was not.
    cov = r["properties"]["coverage"]["X"]
    assert cov["invariance_results"] == 1 and cov["sensitivity_results"] == 0
    assert "always returns the same risks" in cov["warning"]
    json.dumps(r)  # serialisable


def test_specs_are_matched_by_transformation():
    cases = _cases([("en", None), ("de", None), ("en", "para_light")])
    same = [["a", "b"]] * 2
    r = _run({"X-en": same, "X-de": [["a", "c"]] * 2, "X-en-para_light": same}, cases)
    got = {(x["property_id"], x["follow_up"]): x["verdict"] for x in r["properties"]["results"]}
    assert got == {("language_invariance", "de"): "FAIL", ("paraphrase_invariance", "en/para_light"): "PASS"}
    assert r["properties"]["errors"] == []
    assert {m["follow_up"]: m["property_verdict"] for m in r["metamorphic_relations"]} == {
        "de": "FAIL",
        "en/para_light": "PASS",
    }


def test_custom_specs_and_relation_mismatch():
    cases = _cases([("en", None), ("de", None)])
    loose = default_properties()[0].model_copy(update={"id": "loose"})
    loose.tolerance.jaccard_drop = 0.9
    superset = PropertySpec(id="more", name="More", relation="superset", transformation="translation")
    r = _run({"X-en": [["a", "b"]] * 2, "X-de": [["a", "c"]] * 2}, cases, properties=(loose, superset))
    (res,) = r["properties"]["results"]
    assert res["property_id"] == "loose" and res["verdict"] == "PASS"
    # A spec whose relation contradicts the cases' declared relation is a configuration error.
    (err,) = r["properties"]["errors"]
    assert err["property_id"] == "more" and "expects a superset relation" in err["reason"]


def test_reports_render_the_property_sections():
    cases = _cases([("en", None), ("de", None)])
    r = _run({"X-en": NOISY, "X-de": list(reversed(NOISY))}, cases)
    detailed = render_markdown(r, title="T", missing=[])
    summary = render_summary(r)
    for md in (detailed, summary):
        assert "Property verification" in md and "**INCONCLUSIVE**" in md
    assert "### Property evidence" in detailed and "Risk presence" in detailed


def test_render_tolerates_reports_without_properties():
    cases = _cases([("en", None), ("de", None)])
    r = _run({"X-en": NOISY, "X-de": NOISY}, cases)
    r.pop("properties")
    assert "Property verification" not in render_summary(r)
    assert "Property verification" not in render_markdown(r, title="T", missing=[])


# ---- replay CLI ---------------------------------------------------------------------------------


def _replay(tmp_path, *extra: str):
    cases_dir, runs_dir = _write_bench(tmp_path)
    out = tmp_path / "out"
    args = ["replay", "--runs", str(runs_dir), "--cases", str(cases_dir), "--out", str(out), *extra]
    return CliRunner().invoke(app, args), out


def test_replay_writes_properties(tmp_path):
    res, out = _replay(tmp_path)
    assert res.exit_code == 0, res.output
    report = json.loads((out / "report.json").read_text())
    verdicts = {(x["intent"], x["follow_up"]): x["verdict"] for x in report["properties"]["results"]}
    # X: es reruns are identical but en's are not → too few runs; Y: identical reruns, disjoint → FAIL.
    assert verdicts == {("X", "es"): "INCONCLUSIVE", ("Y", "es"): "FAIL"}
    assert "Property verification" in (out / "report.md").read_text()


def test_replay_with_a_properties_file(tmp_path):
    f = tmp_path / "props.yaml"
    f.write_text(
        yaml.safe_dump(
            {
                "properties": [
                    {
                        "id": "lenient",
                        "name": "Lenient",
                        "relation": "invariant",
                        "transformation": "translation",
                        "tolerance": {"jaccard_drop": 1.0},
                    }
                ]
            }
        )
    )
    res, out = _replay(tmp_path, "--properties", str(f))
    assert res.exit_code == 0, res.output
    report = json.loads((out / "report.json").read_text())
    assert [s["id"] for s in report["properties"]["specs"]] == ["lenient"]
    assert {x["intent"]: x["verdict"] for x in report["properties"]["results"]}["Y"] == "PASS"


def test_replay_rejects_a_bad_properties_file(tmp_path):
    f = tmp_path / "props.yaml"
    f.write_text("properties: [{id: x}]\n")
    res, out = _replay(tmp_path, "--properties", str(f))
    # A usage error (exit 2) before any analysis; the message itself is styled by the terminal,
    # so it is not matched here.
    assert res.exit_code == 2
    assert not (out / "report.json").exists()


def test_replay_with_a_uniform_severity_fallback(tmp_path):
    for d in ("default", "uniform"):
        (tmp_path / d).mkdir()
    res, out = _replay(tmp_path / "default")
    assert json.loads((out / "report.json").read_text())["properties"]["severity_policies"] == {}
    res, out = _replay(tmp_path / "uniform", "--severity-fallback", "uniform")
    assert res.exit_code == 0, res.output
    props = json.loads((out / "report.json").read_text())["properties"]
    assert props["severity_policies"]["*"]["applies_to"] == ["(none)"]  # these cases name no domain
    assert all(x["evidence"]["severity"]["policy"]["uniform"] for x in props["results"])
    # The verdicts are those without any severity information.
    assert {(x["intent"], x["verdict"]) for x in props["results"]} == {("X", "INCONCLUSIVE"), ("Y", "FAIL")}
    md = (out / "report.md").read_text()
    assert "every risk is treated equally" in md and "n/a (uniform)" in md


def test_replay_rejects_an_unknown_severity_fallback(tmp_path):
    res, out = _replay(tmp_path, "--severity-fallback", "maybe")
    assert res.exit_code == 2 and not (out / "report.json").exists()


# ---- Guy's NHS regression -----------------------------------------------------------------------


@pytest.fixture(scope="module")
def guy_nhs() -> tuple[dict, dict]:
    data = json.loads(FIXTURE.read_text())
    cases = {cid: c for cid, c in load_cases(GUY_CASES, verify_text=False).items() if cid in data["cases"]}
    runs = {}
    for cid, d in data["cases"].items():
        runs[cid] = []
        for run_id, k in zip(d["run_ids"], d["run_set"], strict=True):
            t = parse_trace(make_trace(d["sets"][k]), case_id=cid, run_id=run_id)
            t.record = {"indexed_risks": data["universe"]}
            runs[cid].append(t)
    return Analysis(cases, runs, Options()).run(), json.loads(EXAMPLE.read_text())


def test_guy_nhs_earlier_results_are_reproduced(guy_nhs):
    now, example = guy_nhs
    assert now["consistency"] == example["consistency"]
    assert now["statistics"] == example["statistics"]
    assert now["outputs"] == example["outputs"]
    for m in now["metamorphic_relations"]:
        m = {k: v for k, v in m.items() if k not in ("property_id", "property_verdict", "gold_lost")}
        (old,) = [o for o in example["metamorphic_relations"] if o["follow_up"] == m["follow_up"]]
        old = {k: v for k, v in old.items() if k not in ("property_id", "property_verdict", "gold_lost")}
        assert m == old  # gold needs the upstream ground truth


def test_guy_nhs_language_invariance_fails(guy_nhs):
    now, example = guy_nhs
    results = now["properties"]["results"]
    assert [(x["follow_up"], x["verdict"]) for x in results] == [("de", "FAIL"), ("es", "FAIL"), ("fr", "FAIL")]
    deltas = {tuple(t["languages"]): t["delta"] for t in example["statistics"]["language_pairs"]}
    for x in results:
        assert x["deterministic"] and x["runs"] == [5, 5]
        check = x["checks"][0]
        # ΔJ is the permutation test's Δ; deterministic reruns give a zero-width interval.
        assert check["estimate"] == pytest.approx(deltas[("en", x["follow_up"])], abs=1e-3)
        assert check["lower"] == check["upper"] == check["estimate"]
        assert x["evidence"]["within"]["estimate"] == 1.0
    assert now["properties"]["summary"] == {"PASS": 0, "FAIL": 3, "INCONCLUSIVE": 0}
