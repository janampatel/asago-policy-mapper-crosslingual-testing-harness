"""The ground-truth eval must score exactly like upstream `asago-policy-mapper eval`."""

from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path

import pytest
import yaml

from asago_mt.gold_eval import (
    SSSOM_PATH,
    GroundTruth,
    classify_gold_risk,
    evaluate_run,
    load_risk_to_category,
    locate_evidence,
    sanitise,
)
from tests.factory import make_trace
from tests.upstream_schema.eval_ca4309a import evaluate_extraction as upstream_evaluate

ROOT = Path(__file__).resolve().parents[1]
GT = ROOT / "benchmark/sources/asago-policy-examples/ground_truth/guy-nhs.yaml"


def test_vendored_sssom_is_the_pinned_upstream_file():
    assert hashlib.sha256(SSSOM_PATH.read_bytes()).hexdigest() == (
        "58b785f28970360563f62eaebee364541bb25053b1df88b19ce34309e0423acb"
    )
    r2c = load_risk_to_category()
    assert len(r2c) > 100
    assert {t for cats in r2c.values() for t in cats} <= {
        "nist-ai-rmf",
        "owasp-llm-2.0",
        "ailuminate-v1.0",
        "owasp-asi",
    }


def _ours(gt_ids, trace: dict) -> dict:
    extracted = [r["risk_id"] for r in trace["risks"]]
    tax = {sanitise(r["risk_id"]): r["taxonomy"] for r in trace["risks"] if r.get("taxonomy")}
    return evaluate_run(gt_ids, extracted, taxonomy_of=tax)


def _comparable(e: dict) -> dict:
    keys = ("total_expected", "total_extracted", "matched", "matched_ids", "missing", "spurious")
    out = {k: e[k] for k in keys + ("precision", "recall", "f1", "pass")}
    out["per_taxonomy"] = {
        t: {k: v[k] for k in ("expected", "extracted", "matched", "precision", "recall", "f1")}
        for t, v in e["per_taxonomy"].items()
    }
    out["category_eval"] = {
        t: {k: v[k] for k in ("expected", "matched", "missing", "spurious", "precision", "recall", "f1")}
        for t, v in e["category_eval"].items()
    }
    return out


@pytest.mark.parametrize("seed", range(8))
def test_matches_upstream_eval_on_random_extractions(tmp_path, seed):
    rng = random.Random(seed)
    gt = GroundTruth.load(GT)
    universe = sorted(gt.ids) + sorted(load_risk_to_category())[:150] + ["atlas-made-up", "nist-made-up"]
    extracted = rng.sample(universe, rng.randint(0, 120))
    if extracted and seed % 2:
        extracted[0] = extracted[0] + " Name appended by a malformed catalogue entry"
    trace = make_trace(extracted)
    for r in trace["risks"]:
        r["taxonomy"] = rng.choice(["", "ibm-risk-atlas", "ai-risk-taxonomy"])
    path = tmp_path / "risk-extraction.json"
    path.write_text(json.dumps(trace))

    upstream = upstream_evaluate(GT, path, sssom_path=SSSOM_PATH)
    assert _comparable(_ours(gt.ids, trace)) == _comparable(upstream)


def test_matches_upstream_on_a_risk_ids_style_ground_truth(tmp_path):
    gt_path = tmp_path / "gt.yaml"
    gt_path.write_text(yaml.safe_dump({"risk_ids": ["atlas-data-bias", "atlas-hallucination extra words"]}))
    trace = make_trace(["atlas-data-bias", "atlas-toxic-output"])
    path = tmp_path / "t.json"
    path.write_text(json.dumps(trace))
    gt = GroundTruth.load(gt_path)
    assert gt.ids == {"atlas-data-bias", "atlas-hallucination"}
    assert _comparable(_ours(gt.ids, trace)) == _comparable(upstream_evaluate(gt_path, path, sssom_path=SSSOM_PATH))


def test_pass_thresholds_and_acceptable():
    e = evaluate_run(["a", "b", "c", "d", "e"], ["a", "b", "c", "d", "x"], risk_to_category={})
    assert (e["recall"], e["precision"], e["pass"]) == (0.8, 0.8, True)
    assert not evaluate_run(["a", "b"], ["a"], risk_to_category={})["pass"]  # recall 0.5
    # an acceptable extra is not a false positive
    e = evaluate_run(["a"], ["a", "ok", "bad"], acceptable=["ok"], risk_to_category={})
    assert e["spurious"] == ["bad"] and e["precision"] == pytest.approx(0.667) and e["recall"] == 1.0
    assert evaluate_run(["a"], [], risk_to_category={})["precision"] == 0.0  # upstream: 0.0, not undefined


def test_locate_evidence_tolerates_pdf_formatting():
    lines = [
        "## 5.5 Information Security",
        "- 5.5.1 AI tooling must never be used to circumvent security controls at the Trust. (For example hacking)",
        "- Model inversion attacks",
        "- Membership inference attacks",
    ]
    assert locate_evidence("AI tooling must never be used to circumvent\nsecurity controls at the Trust.", lines) == 1
    assert locate_evidence("Membership inference attacks", lines) == 3
    assert locate_evidence("Something that is not in the policy at all, anywhere.", lines) is None
    assert locate_evidence("short", lines) is None


def test_ground_truth_evidence_of_the_focus_case_is_found_in_its_text():
    gt = GroundTruth.load(GT)
    lines = (ROOT / "benchmark/sources/asago-policy-examples/text/guy-nhs/en.md").read_text().split("\n")
    quotes = [ev["text"] for r in gt.risks.values() for ev in r["evidence"]]
    found = sum(locate_evidence(q, lines) is not None for q in quotes)
    assert found / len(quotes) >= 0.9, f"only {found} of {len(quotes)} evidence quotes located"


@pytest.mark.parametrize(
    ("found", "verdict"),
    [
        ({"en": 1.0, "de": 0.8}, "found in every language"),
        ({"en": 0.0, "de": 0.2}, "missed in every language"),
        ({"en": 1.0, "de": 0.0}, "lost in translation"),
        ({"en": 0.4, "de": 1.0}, "found only outside the reference"),
    ],
)
def test_classify_gold_risk(found, verdict):
    assert classify_gold_risk(found, "en") == verdict
