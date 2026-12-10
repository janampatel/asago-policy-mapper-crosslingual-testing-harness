"""Directed relations: loader validation, and evaluation inside the analysis and reports."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml

from asago_mt.adapters.policy_mapper import parse_trace
from asago_mt.analysis import Analysis, Options
from asago_mt.report import render_markdown
from asago_mt.schema import BenchmarkError, Case, load_cases
from asago_mt.summary_report import render_summary
from tests.factory import make_trace

# X-en is the source; X-de a translation; X-del drops risk x (subset); X-add adds z (superset).
BASE = {
    "X-en": {"language": "en", "siblings": {"X-de": "invariant", "X-del": "superset", "X-add": "subset"}},
    "X-de": {"language": "de", "siblings": {"X-en": "invariant"}},
    "X-del": {
        "language": "en",
        "variant": "del",
        "siblings": {"X-en": {"kind": "subset", "expected": {"absent": ["x"], "basis": "test", "reviewed": True}}},
        "transformation": {"id": "clause_delete", "source": "X-en", "params": {"start": "2 Rules"}},
    },
    "X-add": {
        "language": "en",
        "variant": "add",
        "siblings": {"X-en": {"kind": "superset", "expected": {"present": ["z"]}}},
        "transformation": {"id": "clause_add", "source": "X-en"},
    },
}


def _case(cid: str, spec: dict) -> dict:
    d = {
        "case": cid,
        "intent": "X",
        "context": {"language": spec["language"]},
        "text": "x.txt",
        "text_sha256": "0" * 64,
        "siblings": spec["siblings"],
    }
    for k in ("variant", "transformation"):
        if k in spec:
            d[k] = spec[k]
    return d


def _write(tmp_path: Path, specs: dict) -> Path:
    d = tmp_path / "cases"
    d.mkdir(parents=True)
    for cid, spec in specs.items():
        (d / f"{cid}.yaml").write_text(yaml.safe_dump(_case(cid, spec)))
    return d


def _load(tmp_path, specs=BASE):
    return load_cases(_write(tmp_path, specs), verify_text=False)


def _edit(cid: str, **changes) -> dict:
    specs = json.loads(json.dumps(BASE))
    specs[cid].update(changes)
    return specs


# ---- loader -------------------------------------------------------------------------------------


def test_directed_relations_load(tmp_path):
    cases = _load(tmp_path)
    assert cases["X-del"].derived and cases["X-add"].derived
    assert not cases["X-en"].derived and not cases["X-de"].derived
    assert cases["X-del"].siblings["X-en"].expected.absent == ["x"]


@pytest.mark.parametrize(
    ("specs", "message"),
    [
        (_edit("X-en", siblings={"X-de": "invariant", "X-del": "subset", "X-add": "subset"}), "declared back as"),
        (
            _edit("X-de", siblings={"X-en": {"kind": "invariant", "expected": {"present": ["q"]}}}),
            "invariant relation to X-en cannot declare an expected effect",
        ),
        (
            _edit("X-add", siblings={"X-en": {"kind": "superset", "expected": {"absent": ["a"]}}}),
            "cannot expect risks to disappear",
        ),
        (
            _edit("X-del", siblings={"X-en": {"kind": "subset", "expected": {"present": ["a"]}}}),
            "cannot expect risks to appear",
        ),
        (
            _edit("X-del", transformation={"id": "summarise", "source": "X-en"}),
            "unknown transformation 'summarise'",
        ),
        (
            _edit("X-del", transformation={"id": "clause_delete", "source": "X-de"}),
            "is not declared as a sibling",
        ),
        (
            _edit("X-add", transformation={"id": "formatting", "source": "X-en"}),
            "preserves meaning, so its relation to the source must be invariant",
        ),
    ],
)
def test_invalid_relations_are_rejected(tmp_path, specs, message):
    with pytest.raises(BenchmarkError, match=message):
        _load(tmp_path, specs)


def test_expected_effect_on_both_sides_is_rejected(tmp_path):
    specs = _edit("X-en", siblings={"X-de": "invariant", "X-del": "superset", "X-add": "subset"})
    specs["X-en"]["siblings"]["X-del"] = {"kind": "superset", "expected": {"present": ["q"]}}
    with pytest.raises(BenchmarkError, match="declared on both sides"):
        _load(tmp_path, specs)


def test_changes_needs_an_expected_effect(tmp_path):
    specs = {
        "A": {"language": "en", "siblings": {"B": "changes"}},
        "B": {"language": "en", "variant": "neg", "siblings": {"A": "changes"}},
    }
    with pytest.raises(BenchmarkError, match="declares no expected effect"):
        _load(tmp_path, specs)
    specs["B"]["siblings"]["A"] = {"kind": "changes", "expected": {"present": ["y"]}}
    assert _load(tmp_path / "ok", specs)["B"].derived


# ---- analysis -----------------------------------------------------------------------------------

RUNS = {
    "X-en": [["a", "b", "x"]] * 2,
    "X-de": [["a", "b", "x"]] * 2,
    "X-del": [["a", "b"]] * 2,
    "X-add": [["a", "b", "x", "z"]] * 2,
}


def _analyse(cases: dict[str, Case], runs: dict[str, list[list[str]]] = RUNS, **opts) -> dict:
    traces = {
        cid: [parse_trace(make_trace(sets), case_id=cid, run_id=f"{cid}#{k}") for k, sets in enumerate(rs)]
        for cid, rs in runs.items()
    }
    # As replay does: cases with runs, plus every meaning-changing case.
    chosen = {cid: c for cid, c in cases.items() if cid in runs or c.derived}
    return Analysis(chosen, traces, Options(**opts)).run()


def test_derived_cases_never_enter_the_invariant_analysis(tmp_path):
    cases = _load(tmp_path)
    full = _analyse(cases)
    only_invariant = _analyse(cases, {k: v for k, v in RUNS.items() if k in ("X-en", "X-de")})
    for key in ("consistency", "statistics", "per_intent", "consistent_losses"):
        assert full[key] == only_invariant[key], key
    assert full["inventory"]["languages"] == ["en", "de"]
    assert full["inventory"]["derived_cases"] == {"X-add": 2, "X-del": 2}


def test_declared_relations_are_verified(tmp_path):
    r = _analyse(_load(tmp_path))
    got = {(x["property_id"], x["relation"], x["follow_up"]): x["verdict"] for x in r["properties"]["results"]}
    assert got == {
        ("language_invariance", "invariant", "de"): "PASS",
        ("clause_deletion", "subset", "en/del"): "PASS",
        ("clause_addition", "superset", "en/add"): "PASS",
    }
    assert r["properties"]["coverage"]["X"] == {"invariance_results": 1, "sensitivity_results": 2, "warning": None}
    mrs = {m["id"]: m for m in r["metamorphic_relations"]}
    assert list(mrs) == ["MR1", "MR6", "MR7"]
    assert mrs["MR6"]["status"] == "pass" and mrs["MR6"]["property_verdict"] == "PASS"
    assert mrs["MR6"]["source_case"] == "X-en" and mrs["MR6"]["follow_up_case"] == "X-del"
    assert mrs["MR1"]["status"] == "pass"  # the earlier rule: identical reruns and no violation


def test_a_constant_mapper_fails_overall(tmp_path):
    constant = {cid: [["a", "b"]] * 2 for cid in RUNS}
    r = _analyse(_load(tmp_path), constant)
    got = {x["property_id"]: x["verdict"] for x in r["properties"]["results"]}
    # Invariance holds trivially; both sensitivity relations expose the constant output.
    assert got == {"language_invariance": "PASS", "clause_deletion": "INCONCLUSIVE", "clause_addition": "FAIL"}
    (deletion,) = [x for x in r["properties"]["results"] if x["property_id"] == "clause_deletion"]
    assert deletion["expected_effect"][0]["testable"] is False  # x was never output, so it cannot disappear
    assert r["properties"]["summary"]["FAIL"] == 1


def test_violations_of_a_declared_relation(tmp_path):
    runs = dict(RUNS, **{"X-add": [["a", "z"]] * 2})  # lost b and x
    r = _analyse(_load(tmp_path), runs)
    (mr7,) = [m for m in r["metamorphic_relations"] if m["id"] == "MR7"]
    assert mr7["status"] == "fail" and mr7["lost"] == ["b", "x"] and mr7["gained"] == []
    assert mr7["violations"] == 2


def test_runs_without_a_follow_up_and_config_mismatch(tmp_path):
    cases = _load(tmp_path)
    r = _analyse(cases, {k: v for k, v in RUNS.items() if k != "X-add"})
    assert [(m["follow_up_case"], m["relation"]) for m in r["properties"]["missing_runs"]] == [("X-add", "superset")]
    # Runs of different configurations cannot be compared.
    traces = {
        cid: [
            parse_trace(
                make_trace(s, metadata={"grounding_passes": 9} if cid == "X-del" else None),
                case_id=cid,
                run_id=f"{cid}#{k}",
            )
            for k, s in enumerate(rs)
        ]
        for cid, rs in RUNS.items()
    }
    res = Analysis(cases, traces, Options()).run()
    (deletion,) = [x for x in res["properties"]["results"] if x["property_id"] == "clause_deletion"]
    assert deletion["verdict"] == "INCONCLUSIVE" and "differ in pipeline settings" in deletion["reason"]


def test_relation_without_transformation_is_a_configuration_error(tmp_path):
    specs = {
        "A": {"language": "en", "siblings": {"B": "superset"}},
        "B": {"language": "en", "variant": "b", "siblings": {"A": "subset"}},
    }
    cases = _load(tmp_path, specs)
    r = _analyse(cases, {"A": [["a"]] * 2, "B": [["a"]] * 2})
    (err,) = r["properties"]["errors"]
    assert "declares no transformation" in err["reason"]


def test_two_unlinked_families_of_one_intent_are_rejected(tmp_path):
    specs = {
        "A": {"language": "en", "siblings": {"B": "invariant"}},
        "B": {"language": "de", "siblings": {"A": "invariant"}},
        "C": {"language": "fr", "siblings": {}},
    }
    cases = _load(tmp_path, specs)
    with pytest.raises(ValueError, match="two separate invariant families"):
        _analyse(cases, {"A": [["a"]], "B": [["a"]], "C": [["a"]]})


def test_reports_render_declared_relations(tmp_path):
    r = _analyse(_load(tmp_path))
    detailed = render_markdown(r, title="T", missing=[])
    summary = render_summary(r)
    for md in (detailed, summary):
        assert "| clause_deletion | subset |" in md and "MR7 clause addition (superset)" in md
    assert "Meaning-changing relations" in detailed and "| present (risk) | `z` |" in detailed
    assert "Sensitivity not tested" not in summary
    only = _analyse(_load(tmp_path / "b"), {k: v for k, v in RUNS.items() if k in ("X-en", "X-de")})
    assert "Sensitivity not tested" in render_summary(only)


# ---- guy-nhs regression (real runs) -------------------------------------------------------------

GUY_CASES = Path(__file__).resolve().parents[1] / "benchmark/cases/cross-lingual/asago-policy-examples/guy-nhs"
M2_FIXTURE = Path(__file__).parent / "fixtures" / "guy-nhs-ir-m2-final-sets.json"


def _guy_nhs_m2(**opts) -> dict:
    data = json.loads(M2_FIXTURE.read_text())
    mit = data["mitigations"]
    cases = load_cases(GUY_CASES, verify_text=False)
    traces = {}
    for cid, d in data["cases"].items():
        traces[cid] = []
        for run_id, k in zip(d["run_ids"], d["run_set"], strict=True):
            risks = d["sets"][k]
            t = parse_trace(
                make_trace(risks, mitigations={r: mit[r] for r in risks if r in mit}), case_id=cid, run_id=run_id
            )
            t.record = {"indexed_risks": data["universe"]}
            traces[cid].append(t)
    return Analysis(cases, traces, Options(**opts)).run()


@pytest.fixture(scope="module")
def guy_nhs_m2() -> dict:
    return _guy_nhs_m2()


@pytest.fixture(scope="module")
def guy_nhs_m3() -> dict:
    return _guy_nhs_m2(severity_dir=Path(__file__).resolve().parents[1] / "benchmark/severity")


def test_guy_nhs_m2_verdicts(guy_nhs_m2):
    got = {(x["property_id"], x["follow_up"]): x["verdict"] for x in guy_nhs_m2["properties"]["results"]}
    assert got == {
        ("language_invariance", "de"): "FAIL",
        ("language_invariance", "es"): "FAIL",
        ("language_invariance", "fr"): "FAIL",
        ("paraphrase_invariance", "en/para_light"): "FAIL",
        ("paraphrase_invariance", "en/para_heavy"): "FAIL",
        ("reorder_invariance", "en/reorder"): "PASS",
        ("formatting_invariance", "en/formatting"): "PASS",
        ("clause_deletion", "en/del_5_5"): "FAIL",
        ("clause_addition", "en/add_5_7"): "FAIL",
    }
    assert guy_nhs_m2["properties"]["coverage"]["guy-nhs"]["warning"] is None


def test_guy_nhs_m2_meaning_changing_details(guy_nhs_m2):
    res = {x["property_id"]: x for x in guy_nhs_m2["properties"]["results"]}
    # Deleting 5.5: 9 "unauthorized collection" variants appear that the full policy never yields.
    deletion = res["clause_deletion"]
    assert [c["verdict"] for c in deletion["checks"]] == ["FAIL", "FAIL"]
    effects = {d["item"]: d["verdict"] for d in deletion["expected_effect"]}
    assert sum(v is not None for v in effects.values()) == 3  # only 3 of the 12 were ever output
    assert effects["atlas-membership-inference-attack"] == "PASS" and effects["mit-ai-risk-subdomain-1.2"] == "PASS"
    assert effects["atlas-exposing-personal-information"] == "FAIL"
    (mr6,) = [m for m in guy_nhs_m2["metamorphic_relations"] if m["id"] == "MR6"]
    assert mr6["lost"] == [] and len(mr6["gained"]) == 9
    # Adding 5.7: nothing is lost; the discrimination risks appear, employment and worker surveillance do not.
    addition = res["clause_addition"]
    assert [c["verdict"] for c in addition["checks"]] == ["PASS", "FAIL"]
    added = {d["item"]: d["verdict"] for d in addition["expected_effect"]}
    assert added["ai-risk-taxonomy-employment"] == "FAIL"
    assert sum(v == "PASS" for v in added.values()) == 5


def test_guy_nhs_m2_language_numbers_match_the_earlier_run_set(guy_nhs_m2):
    # Same mapper commit as runs/guy-nhs-ir-main but one catalogue throughout: the same ΔJ.
    deltas = {
        x["follow_up"]: x["checks"][0]["estimate"]
        for x in guy_nhs_m2["properties"]["results"]
        if x["relation"] == "invariant"
    }
    assert deltas == {
        "de": 0.6909,
        "es": 0.6667,
        "fr": 0.6351,
        "en/para_light": 0.1094,
        "en/para_heavy": 0.4,
        "en/reorder": 0.0484,  # passes ε = 0.05 narrowly
        "en/formatting": 0.0,
    }


def test_guy_nhs_m3_critical_risk_preservation(guy_nhs_m3):
    res = {x["follow_up"]: x for x in guy_nhs_m3["properties"]["results"]}
    crit = {f: next(c for c in x["checks"] if c["check"] == "critical_recall") for f, x in res.items()}
    assert {f: (c["verdict"], c["estimate"]) for f, c in crit.items()} == {
        "en/formatting": ("PASS", 1.0),
        "en/reorder": ("FAIL", 0.8),
        "en/para_light": ("FAIL", 0.8),
        "en/para_heavy": ("FAIL", 0.6),
        "de": ("FAIL", 0.4),
        "es": ("FAIL", 0.3),
        "fr": ("FAIL", 0.4),
        "en/add_5_7": ("PASS", 1.0),
        "en/del_5_5": ("FAIL", 0.75),
    }
    # Section reordering passes on overall agreement (ΔJ 0.048 ≤ 0.05) but loses two critical risks.
    reorder = res["en/reorder"]
    assert next(c for c in reorder["checks"] if c["check"] == "jaccard_drop")["verdict"] == "PASS"
    assert reorder["verdict"] == "FAIL"
    assert reorder["evidence"]["severity"]["critical_risk_violations"] == [
        "atlas-exposing-personal-information",
        "atlas-personal-information-in-prompt",
    ]
    # The policy is a draft, so every verdict that uses it is provisional.
    assert guy_nhs_m3["properties"]["provisional"] == 9
    assert all(x["provisional"] for x in res.values())
    failures = guy_nhs_m3["properties"]["critical_failures"]
    assert len(failures) == 29 and {f["observed_loss_stage"] for f in failures} == {"retrieval"}


def test_guy_nhs_m3_agreement_levels(guy_nhs_m3):
    de = next(x for x in guy_nhs_m3["properties"]["results"] if x["follow_up"] == "de")
    lv = de["evidence"]["agreement_levels"]
    assert lv["exact"]["cross"]["estimate"] == pytest.approx(0.309, abs=1e-3)
    assert lv["downstream"]["cross"]["estimate"] == pytest.approx(0.825, abs=1e-3)
    # Most of the downstream overlap is what random outputs of the same sizes would share.
    assert lv["downstream"]["cross_chance_corrected"] < 0.5
    assert lv["taxonomic"]["cross_chance_corrected"] < lv["semantic"]["cross_chance_corrected"]


def test_guy_nhs_m3_does_not_change_the_m2_relation_results(guy_nhs_m2, guy_nhs_m3):
    # Severity adds a check; every other check keeps its verdict.
    def others(r):
        return {
            (x["property_id"], x["follow_up"], c["check"]): c["verdict"]
            for x in r["properties"]["results"]
            for c in x["checks"]
            if c["check"] != "critical_recall"
        }

    assert others(guy_nhs_m2) == others(guy_nhs_m3)


def test_guy_nhs_m4_semantic_validity(guy_nhs_m3):
    res = {x["follow_up"]: x for x in guy_nhs_m3["properties"]["results"]}
    status = {f: x["semantic_validity"]["status"] for f, x in res.items()}
    assert status == {
        "de": "model_reviewed",
        "es": "model_reviewed",
        "fr": "model_reviewed",
        "en/para_light": "model_reviewed",
        "en/para_heavy": "model_reviewed",
        "en/reorder": "validated",
        "en/formatting": "validated",
        "en/del_5_5": "validated",
        "en/add_5_7": "validated",
    }
    assert "equivalence reviewed by a model only" in res["de"]["provisional"]
    assert "equivalence reviewed by a model only" not in res["en/reorder"]["provisional"]
    # Semantic validity changes no verdict here: nothing is invalid.
    assert {f: x["verdict"] for f, x in res.items()}["en/formatting"] == "PASS"
