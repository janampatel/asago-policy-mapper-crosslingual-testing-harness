"""Sections, attribution, section-level cases, stage-level properties and section-swap counterfactuals."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from asago_mt.adapters.policy_mapper import parse_trace
from asago_mt.analysis import Analysis, Options
from asago_mt.cli import app
from asago_mt.diagnosis import evaluate, plan
from asago_mt.properties import default_properties
from asago_mt.properties.stages import evaluate_stages
from asago_mt.review import EquivalenceReview, load_review, review_path, save_review
from asago_mt.schema import load_cases, sha256_text
from asago_mt.sections import attribute, build_section_cases, slug, swap, units
from tests.factory import make_trace

EN = """## Title

## 1 Scope

The Trust must protect patient data in every system.

## 2 Rules

- 2.1 Do not share passwords with anybody at all.
- 2.2 Report every incident promptly.
"""
DE = """## Titel

## 1 Geltungsbereich

Der Trust muss Patientendaten in jedem System schützen.

## 2 Regeln

- 2.1 Teilen Sie Passwörter mit niemandem.
- 2.2 Melden Sie jeden Vorfall umgehend.
"""


def T(final, sections, case_id="c", run_id="r", **kw):
    return parse_trace(make_trace(final, chunks=sections, **kw), case_id=case_id, run_id=run_id)


# ---- sections -----------------------------------------------------------------------------------


def test_units_and_slugs():
    assert slug("5.5 Information Security") == "5-5-information-security" and slug("!!") == "untitled"
    en = units(EN)
    assert [u.id for u in en] == ["title", "1-scope", "2-rules"]
    de = units(DE, EN)
    assert [u.id for u in de] == ["title", "1-scope", "2-rules"] and de[1].heading == "1 Geltungsbereich"
    assert en[2].words(EN) == 16  # "2.1" is two words and unit_text(EN, en[1]).startswith("## 1 Scope\n\nThe Trust")
    assert [u.id for u in units("## A\n\nx\n\n## A\n\ny\n")] == ["a", "a-2"]
    with pytest.raises(ValueError, match="heading in one version"):
        units(DE, "x\n" + EN)


def test_attribution():
    run = T(["p---v", "q", "z"], [("1 Geltungsbereich", ["p"]), ("2 Regeln", ["q", "p"])])
    att = attribute(run, DE, EN)
    assert att == {"p---v": {"1-scope", "2-rules"}, "q": {"2-rules"}, "z": set()}


def test_swap():
    hybrid = swap(DE, EN, ["2-rules"])
    assert "Do not share passwords" in hybrid and "Geltungsbereich" in hybrid and "Regeln" not in hybrid
    assert swap(DE, EN, []) == DE
    with pytest.raises(ValueError, match="unknown section units"):
        swap(DE, EN, ["9-x"])
    with pytest.raises(ValueError, match="not line-aligned"):
        swap(DE, EN + "\nmore\n", ["1-scope"])


def test_build_section_cases(tmp_path):
    d = tmp_path / "text" / "pol"
    d.mkdir(parents=True)
    (d / "en.md").write_text(EN)
    (d / "de.md").write_text(DE)
    full = EquivalenceReview(
        version="de",
        source_version="en",
        reviewer="r",
        reviewer_kind="model",
        coverage="all",
        source_sha256=sha256_text(EN),
        follow_sha256=sha256_text(DE),
        entries=[{"clause": "L9", "label": "minor_difference"}],  # inside "2 Rules" (lines 7-10)
    )
    save_review(full, d / "review" / "de.yaml")
    written = build_section_cases(tmp_path, "pol", ["en", "de"], tmp_path / "cases", domain="healthcare")
    assert len(written) == 4  # "Title" has no body: skipped
    cases = load_cases(tmp_path / "cases")
    de = cases["pol-de--2-rules"]
    assert de.intent == "pol#2-rules" and de.context.extra == {
        "document": "pol",
        "section": "2-rules",
        "domain": "healthcare",
    }
    assert de.siblings["pol-en--2-rules"].kind == "invariant"
    sec = load_review(review_path(de.text_path))
    assert sec is not None and [e.clause for e in sec.entries] == [
        "L3"
    ]  # line 9 of the document, line 3 of the section
    with pytest.raises(ValueError, match="not line-aligned"):
        (d / "fr.md").write_text(EN + "x\n")
        build_section_cases(tmp_path, "pol", ["en", "fr"], tmp_path / "c2")


# ---- stage-level properties ---------------------------------------------------------------------

SPEC = default_properties()[0]


def test_stages_for_llm_free_runs():
    sec_en = [("1 Scope", ["a"]), ("2 Rules", ["b"])]
    sec_de = [("1 Geltungsbereich", ["a"]), ("1 Geltungsbereich", []), ("2 Regeln", ["c"])]
    llm_free = {"no_grounding": True, "no_judge": True}
    ra = [T(["a", "b"], sec_en, retrieved=["a", "b"], metadata=llm_free) for _ in range(2)]
    rb = [T(["a", "c"], sec_de, retrieved=["a", "c"], metadata=llm_free) for _ in range(2)]
    final = {"check": "jaccard_drop", "verdict": "FAIL", "estimate": 0.67, "statistic": "x"}
    st = evaluate_stages(SPEC, ra, rb, final, text_a=EN, text_b=DE)
    by = {s["stage"]: s for s in st["stages"]}
    assert by["chunking"]["verdict"] == "FAIL" and by["chunking"]["estimate"] == pytest.approx(1 - 2 / 3, abs=1e-4)
    assert by["retrieval"]["verdict"] == "FAIL"
    assert not by["judge"]["applicable"] and not by["grounding"]["applicable"]
    assert by["final"]["verdict"] == "FAIL" and st["first_failing_stage"] == "chunking"
    same = evaluate_stages(SPEC, ra, ra, final, text_a=EN, text_b=EN)
    assert {s["stage"]: s.get("verdict") for s in same["stages"]}["chunking"] == "PASS"
    no_text = evaluate_stages(SPEC, ra, rb, None)
    assert not no_text["stages"][0]["applicable"] and no_text["first_failing_stage"] == "retrieval"


def test_grounding_is_compared_given_the_same_candidates():
    # Both versions send a, b to grounding; grounding keeps a in both: agreement 1 on the common inputs.
    ra = [
        parse_trace(make_trace(["a"], retrieved=["a", "b"], grounded=["a"]), case_id="x", run_id=str(k))
        for k in range(2)
    ]
    rb = [
        parse_trace(make_trace(["a"], retrieved=["a", "b", "c"], grounded=["a"]), case_id="y", run_id=str(k))
        for k in range(2)
    ]
    by = {s["stage"]: s for s in evaluate_stages(SPEC, ra, rb, None)["stages"]}
    assert by["grounding"]["applicable"] and by["grounding"]["verdict"] == "PASS"
    assert by["retrieval"]["verdict"] == "FAIL"  # c is retrieved only in the follow-up


# ---- counterfactual plan and evaluation ---------------------------------------------------------


def _bench(tmp_path: Path):
    d = tmp_path / "bench"
    d.mkdir()
    for v, text in (("en", EN), ("de", DE)):
        (d / f"{v}.md").write_text(text)
        (d / f"X-{v}.yaml").write_text(
            yaml.safe_dump(
                {
                    "case": f"X-{v}",
                    "intent": "X",
                    "context": {"language": v},
                    "text": f"{v}.md",
                    "text_sha256": sha256_text(text),
                    "siblings": {f"X-{'de' if v == 'en' else 'en'}": "invariant"},
                }
            )
        )
    cases = load_cases(d)
    runs = {
        "X-en": [T(["a", "b"], [("1 Scope", ["a"]), ("2 Rules", ["b"])], "X-en", f"X-en#{k}") for k in range(2)],
        "X-de": [T(["a"], [("1 Geltungsbereich", ["a"]), ("2 Regeln", [])], "X-de", f"X-de#{k}") for k in range(2)],
    }
    report = {"properties": {"critical_failures": [{"source": "en", "follow_up": "de", "risk_id": "b"}]}}
    return cases, runs, report


def test_plan_and_evaluate(tmp_path):
    cases, runs, report = _bench(tmp_path)
    ivs = plan(report, cases, runs, tmp_path / "cf")
    (iv,) = ivs
    assert iv["units"] == ["2-rules"] and iv["risks"] == ["b"] and iv["follow_up"] == "de"
    hybrid = (tmp_path / "cf" / "text" / f"{iv['case']}.md").read_text()
    assert "Do not share passwords" in hybrid and "Geltungsbereich" in hybrid
    assert load_cases(tmp_path / "cf" / "cases")[iv["case"]].text_sha256 == sha256_text(hybrid)
    data = yaml.safe_load((tmp_path / "cf" / "plan.yaml").read_text())

    def runs_of(sets):
        return {iv["case"]: [T(s, [("x", [])]) for s in sets]}

    restored = evaluate(data, runs_of([["a", "b"], ["a", "b", "q"]]), runs)
    assert restored["results"][0]["verdict"] == "restored" and restored["summary"] == {"restored": 1}
    assert restored["interventions"][0]["side_effects"] == {"gained": [], "lost": []}
    assert evaluate(data, runs_of([["a"], ["a", "b"]]), runs)["results"][0]["verdict"] == "partly restored"
    assert evaluate(data, runs_of([["a"], ["a"]]), runs)["results"][0]["verdict"] == "not restored"
    assert evaluate(data, {}, runs)["results"][0]["verdict"] == "not run"


def test_plan_skips_versions_without_aligned_sections(tmp_path):
    cases, runs, report = _bench(tmp_path)
    cases["X-de"].text_path.write_text(DE.replace("## 2 Regeln", "2 Regeln"))
    assert plan(report, cases, runs, tmp_path / "cf") == []
    assert yaml.safe_load((tmp_path / "cf" / "plan.yaml").read_text())["skipped"][0]["reason"].startswith("sections")


# ---- analysis and CLI ---------------------------------------------------------------------------


def test_analysis_reports_stages_categories_and_sections(tmp_path):
    cases, runs, _ = _bench(tmp_path)
    for c in cases.values():
        c.context.extra["section"] = "whole"
    r = Analysis(cases, runs, Options()).run()
    (res,) = r["properties"]["results"]
    assert res["first_failing_stage"] in ("chunking", "retrieval", "final")
    assert [s["stage"] for s in res["stages"]] == ["chunking", "retrieval", "judge", "grounding", "final"]
    (row,) = r["properties"]["by_section"]
    assert row["section"] == "whole" and row["follow_up"] == "de"
    assert {c["violations"] for c in r["properties"]["by_category"]} <= {0, 1}


def test_cli_diagnose(tmp_path):
    cases, runs, report = _bench(tmp_path)
    rundir = tmp_path / "runs"
    for cid in ("X-en", "X-de"):
        for k in range(2):
            p = rundir / cid / f"run-{k + 1}"
            p.mkdir(parents=True)
            final = ["a", "b"] if cid == "X-en" else ["a"]
            secs = (
                [("1 Scope", ["a"]), ("2 Rules", ["b"])]
                if cid == "X-en"
                else [("1 Geltungsbereich", ["a"]), ("2 Regeln", [])]
            )
            (p / "risk-extraction.json").write_text(json.dumps(make_trace(final, chunks=secs)))
    rep = tmp_path / "report.json"
    rep.write_text(json.dumps(report))
    run = CliRunner().invoke
    res = run(
        app,
        [
            "diagnose",
            "plan",
            "--report",
            str(rep),
            "--runs",
            str(rundir),
            "--cases",
            str(tmp_path / "bench"),
            "--out",
            str(tmp_path / "cf"),
        ],
    )
    assert res.exit_code == 0, res.output
    (cf_case,) = load_cases(tmp_path / "cf" / "cases")
    p = tmp_path / "cfruns" / cf_case / "run-1"
    p.mkdir(parents=True)
    (p / "risk-extraction.json").write_text(json.dumps(make_trace(["a", "b"])))
    res = run(
        app,
        [
            "diagnose",
            "report",
            "--plan",
            str(tmp_path / "cf" / "plan.yaml"),
            "--runs",
            str(tmp_path / "cfruns"),
            "--follow-runs",
            str(rundir),
            "--cases",
            str(tmp_path / "bench"),
            "--out",
            str(tmp_path / "out"),
        ],
    )
    assert res.exit_code == 0, res.output
    out = json.loads((tmp_path / "out" / "counterfactual.json").read_text())
    assert out["summary"] == {"restored": 1}
    assert "restored" in (tmp_path / "out" / "counterfactual.md").read_text()


# ---- guy-nhs regression (real runs) -------------------------------------------------------------

FIX = Path(__file__).parent / "fixtures"
ROOT = Path(__file__).resolve().parents[1]
GUY_CASES = ROOT / "benchmark/cases/cross-lingual/asago-policy-examples/guy-nhs"
LLM_FREE = {"no_grounding": True, "no_judge": True}


def _m2_runs(with_stages: bool = False) -> dict:
    sets = json.loads((FIX / "guy-nhs-ir-m2-final-sets.json").read_text())
    stages = json.loads((FIX / "guy-nhs-ir-m2-stages.json").read_text())
    runs = {}
    for cid, d in sets["cases"].items():
        runs[cid] = []
        for run_id, k in zip(d["run_ids"], d["run_set"], strict=True):
            kw: dict = {"metadata": LLM_FREE}
            if with_stages:
                st = stages["cases"][cid]
                kw["retrieved"] = [stages["vocab"][i] for i in st["retrieved"]]
                kw["chunks"] = [(s, []) for s in st["chunk_sections"]]
            runs[cid].append(parse_trace(make_trace(d["sets"][k], **kw), case_id=cid, run_id=run_id))
    return runs


def test_guy_nhs_counterfactual_results():
    plan_data = yaml.safe_load((ROOT / "benchmark/counterfactual/guy-nhs/plan.yaml").read_text())
    fx = json.loads((FIX / "guy-nhs-counterfactual-final-sets.json").read_text())
    cf_runs = {
        cid: [
            parse_trace(make_trace([fx["vocab"][i] for i in s]), case_id=cid, run_id=f"{cid}#{k}")
            for k, s in enumerate(rs)
        ]
        for cid, rs in fx["cases"].items()
    }
    result = evaluate(plan_data, cf_runs, _m2_runs())
    assert result["summary"] == {"restored": 8, "not restored": 17}
    by = {(r["follow_up"], r["risk_id"]): r["verdict"] for r in result["results"]}
    versions = ("de", "es", "fr", "en/para_light", "en/para_heavy")
    # Wording: swapping in the English 7.2 + 8 restores this risk in every version.
    assert {by[(v, "atlas-personal-information-in-prompt")] for v in versions} == {"restored"}
    # Not wording: swapping in the English 7.2 restores this one nowhere (the reordering, with the
    # same text in another place, also loses it).
    assert {by[(v, "atlas-exposing-personal-information")] for v in versions} == {"not restored"}
    health = "ai-risk-taxonomy-unauthorized-disclosure---health-data"
    assert by[("en/para_heavy", health)] == "restored"
    assert {by[(v, health)] for v in ("de", "es", "fr")} == {"not restored"}


def test_guy_nhs_stages():
    cases = load_cases(GUY_CASES, verify_text=False)
    runs = _m2_runs(with_stages=True)
    text = {cid: c.text_path.read_text() for cid, c in cases.items()}
    first = {}
    for cid in (
        "guy-nhs-de",
        "guy-nhs-es",
        "guy-nhs-fr",
        "guy-nhs-en-para-light",
        "guy-nhs-en-para-heavy",
        "guy-nhs-en-reorder",
        "guy-nhs-en-formatting",
    ):
        st = evaluate_stages(SPEC, runs["guy-nhs-en"], runs[cid], None, text_a=text["guy-nhs-en"], text_b=text[cid])
        first[cases[cid].version] = st["first_failing_stage"]
    # Translations are cut into different chunks per section before retrieval diverges; same-language
    # versions are chunked alike and first diverge at retrieval; formatting changes nothing.
    assert first == {
        "de": "chunking",
        "es": "chunking",
        "fr": "chunking",
        "en/para_light": "retrieval",
        "en/para_heavy": "retrieval",
        "en/reorder": "retrieval",
        "en/formatting": None,
    }
