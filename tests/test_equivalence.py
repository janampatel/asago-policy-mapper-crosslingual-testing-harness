"""Clauses, alignment, semantic-equivalence reviews and their effect on verdicts."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from asago_mt.adapters.policy_mapper import parse_trace
from asago_mt.analysis import Analysis, Options
from asago_mt.benchmark import MutateError, check_reviews, make_review, mutate_policy, version_alignment
from asago_mt.clauses import AlignmentError, align, clauses
from asago_mt.cli import app
from asago_mt.review import (
    ClauseReview,
    EquivalenceReview,
    construct,
    import_log,
    load_review,
    review_path,
    save_review,
    template,
    validity,
)
from asago_mt.schema import Case, sha256_text
from asago_mt.transformations import generators as g
from tests.factory import make_trace

ROOT = Path(__file__).resolve().parents[1]
GUY = ROOT / "benchmark/sources/asago-policy-examples/text/guy-nhs"

EN = """## 1 Scope

The Trust must protect patient data.

- Staff should report incidents.
| a | b |

## 2 Rules

- 2.1 Do not share passwords.
"""
DE = """## 1 Geltungsbereich

Der Trust muss Patientendaten schützen.

- Mitarbeitende sollten Vorfälle melden.
| a | b |

## 2 Regeln

- 2.1 Teilen Sie keine Passwörter.
"""


# ---- clauses and alignment ----------------------------------------------------------------------


def test_clauses():
    cs = clauses(EN)
    assert [c.id for c in cs] == ["L1", "L3", "L5", "L6", "L8", "L10"]
    assert [c.kind for c in cs] == ["heading", "paragraph", "bullet", "table", "heading", "bullet"]
    assert cs[2].section == "1 Scope" and cs[5].section == "2 Rules"


def test_line_aligned_versions():
    pairs = align(EN, DE)
    assert [p.status for p in pairs] == ["aligned"] * 6
    assert pairs[1].source.text.startswith("The Trust") and pairs[1].follow.text.startswith("Der Trust")
    with pytest.raises(AlignmentError, match="not line-aligned"):
        align(EN, DE + "extra\n")


@pytest.mark.parametrize(
    ("make", "added", "deleted"),
    [
        (lambda t: g.clause_delete(t, start="2 Rules"), 0, 2),
        (lambda t: g.clause_add(t, clause="## 1.5 AI\n\n- Use AI with care.", before="2 Rules"), 2, 0),
        (lambda t: g.section_reorder(t, start="2 Rules", before="1 Scope"), 0, 0),
        (lambda t: g.formatting(t, bullet="*", heading_level=3, blank_lines=2), 0, 0),
    ],
)
def test_generators_align_through_their_line_map(make, added, deleted):
    r = make(EN)
    pairs = align(EN, r.text, r.notes["line_map"])
    assert sum(p.status == "added" for p in pairs) == added
    assert sum(p.status == "deleted" for p in pairs) == deleted
    for p in pairs:
        if p.status == "aligned":
            assert g.words(p.source.text) == g.words(p.follow.text)


def test_a_line_emptied_in_the_follow_up_counts_as_deleted():
    pairs = align("a\nb\n", "a\n\n")
    assert [p.status for p in pairs] == ["aligned", "deleted"] and pairs[1].id == "deleted:L2"


# ---- reviews ------------------------------------------------------------------------------------


def _review(**over) -> EquivalenceReview:
    base = {
        "version": "de",
        "source_version": "en",
        "reviewer": "R",
        "reviewer_kind": "human",
        "coverage": "all",
        "source_sha256": sha256_text(EN),
        "follow_sha256": sha256_text(DE),
    }
    return EquivalenceReview.model_validate(base | over)


@pytest.mark.parametrize(
    ("over", "status"),
    [
        ({}, "validated"),
        ({"reviewer_kind": "model"}, "model_reviewed"),
        ({"reviewer_kind": "construction"}, "validated"),
        ({"entries": [{"clause": "L3", "label": "minor_difference"}]}, "validated"),
        ({"entries": [{"clause": "L3", "label": "major_difference", "evidence": "must → may"}]}, "invalid"),
        ({"entries": [{"clause": "L3", "label": "major_difference", "resolution": "fixed upstream"}]}, "validated"),
        ({"entries": [{"clause": "L5", "label": "uncertain"}]}, "uncertain"),
        ({"coverage": "partial", "entries": [{"clause": "L3", "label": "equivalent"}]}, "partial"),
        ({"source_sha256": "0" * 64}, "unreviewed"),
    ],
)
def test_validity_statuses(over, status):
    v = validity(_review(**over), EN, DE)
    assert v["status"] == status
    assert v["stale"] == ("source_sha256" in over)


def test_validity_details():
    assert validity(None, EN, DE)["status"] == "unreviewed"
    v = validity(
        _review(entries=[{"clause": "L3", "label": "major_difference", "evidence": "x"}, {"clause": "L99"}]), EN, DE
    )
    assert v["counts"] == {"equivalent": 5, "major_difference": 1}
    assert v["open"] == [{"clause": "L3", "label": "major_difference", "evidence": "x"}]
    assert v["unknown_clauses"] == ["L99"]


def test_template_and_construct():
    t = template("de", "en", EN, DE, align(EN, DE))
    assert t.coverage == "partial" and len(t.entries) == 6 and t.entries[1].follow_text.startswith("Der Trust")
    assert validity(t, EN, DE)["status"] == "partial"
    r = g.formatting(EN, bullet="*")
    c = construct("en/fmt", "en", EN, r.text, align(EN, r.text, r.notes["line_map"]), r.generator)
    assert c.reviewer_kind == "construction" and c.entries == []
    assert validity(c, EN, r.text, align(EN, r.text, r.notes["line_map"]))["status"] == "validated"
    # A generator that changed words on an aligned line would be caught.
    bad = construct("x", "en", EN, DE, align(EN, DE), "test")
    assert {e.label for e in bad.entries} == {"uncertain"}


def test_import_log(tmp_path):
    log = tmp_path / "review-de.md"
    log.write_text(
        """# Review log
Reviewer: model review (test).
Date: 2026-11-21

## Changes

1. **Line 3**: fixed a typo.

## Remaining concerns (not changed)

1. **Line 3, "protect" → "schützen".** Fine.
2. **Lines 5-6 and 8**: wording.
3. **Line 10/3**: also fine.
4. A note without a line.
5. **Line 400**: out of range.
"""
    )
    r = import_log("de", "en", EN, DE, log)
    assert r.reviewer == "model review (test)." and r.date == "2026-11-21" and r.reviewer_kind == "model"
    assert [e.clause for e in r.entries] == ["L3", "L5", "L6", "L8", "L10"]
    assert all(e.label == "minor_difference" for e in r.entries)
    assert "fixed a typo" not in (r.entries[0].evidence or "")  # only the concerns section is read
    assert "|" in (r.entries[0].evidence or "")  # line 3 is cited by two concerns
    assert r.notes == ["A note without a line.", "Line 400: out of range."]
    assert validity(r, EN, DE)["status"] == "model_reviewed"


def test_save_and_load_round_trip(tmp_path):
    r = _review(entries=[ClauseReview(clause="L3", label="minor_difference", evidence="e")])
    path = save_review(r, tmp_path / "review" / "de.yaml")
    assert load_review(path) == r and load_review(tmp_path / "missing.yaml") is None
    assert review_path(tmp_path / "en.para_light.md") == tmp_path / "review" / "en.para_light.yaml"


# ---- benchmark integration ----------------------------------------------------------------------


def _root(tmp_path: Path) -> Path:
    d = tmp_path / "text" / "pol"
    d.mkdir(parents=True)
    (d / "en.md").write_text(EN)
    (d / "de.md").write_text(DE)
    (d / "review-de.md").write_text("Reviewer: model.\n\n## Concerns not changed\n\n- **Line 3**: ok.\n")
    (d / "provenance.yaml").write_text(
        "versions:\n  en:\n    method: conversion\n"
        "  de:\n    method: machine-translation\n    source: en.md\n    review_log: review-de.md\n"
    )
    return tmp_path


def test_make_review_and_check(tmp_path):
    root = _root(tmp_path)
    with pytest.raises(MutateError, match="original"):
        make_review(root, "pol", "en", "import")
    path = make_review(root, "pol", "de", "import")
    assert path.name == "de.yaml" and load_review(path).entries[0].clause == "L3"
    assert make_review(root, "pol", "de", "template").name == "de.template.yaml"
    with pytest.raises(MutateError, match="not made by a deterministic generator"):
        make_review(root, "pol", "de", "construct")
    assert check_reviews(root, "pol") == {}
    (root / "text/pol/de.md").write_text(DE.replace("schützen", "sichern"))
    assert check_reviews(root, "pol") == {"de": ["review is stale: a text changed since it was reviewed"]}


def test_mutate_writes_a_construction_review(tmp_path):
    root = _root(tmp_path)
    mutate_policy(root, "pol", source="en", transformation="formatting", variant="fmt", params={"bullet": "*"})
    review = load_review(root / "text/pol/review/en.fmt.yaml")
    assert review is not None and review.reviewer_kind == "construction"
    source_key, *_ = version_alignment(root, "pol", "en/fmt")
    assert source_key == "en" and check_reviews(root, "pol") == {}


def test_cli_review_equivalence(tmp_path):
    root = _root(tmp_path)
    run = CliRunner().invoke
    res = run(app, ["benchmark", "review-equivalence", "pol", "de", "--root", str(root)])
    assert res.exit_code == 0 and "unreviewed" in res.output
    res = run(app, ["benchmark", "review-equivalence", "pol", "de", "--mode", "import", "--root", str(root)])
    assert res.exit_code == 0 and "model_reviewed" in res.output and "minor_difference 1" in res.output
    res = run(app, ["benchmark", "review-equivalence", "pol", "en", "--mode", "import", "--root", str(root)])
    assert res.exit_code == 1


# ---- effect on verdicts -------------------------------------------------------------------------


def _analysis(tmp_path: Path, review: EquivalenceReview | None) -> dict:
    d = tmp_path / "t"
    d.mkdir(parents=True)
    (d / "en.md").write_text(EN)
    (d / "de.md").write_text(DE)
    if review is not None:
        save_review(review, d / "review" / "de.yaml")
    cases = {}
    for lang, other in (("en", "de"), ("de", "en")):
        c = Case.model_validate(
            {
                "case": f"X-{lang}",
                "intent": "X",
                "context": {"language": lang},
                "text": f"{lang}.md",
                "text_sha256": sha256_text(EN if lang == "en" else DE),
                "siblings": {f"X-{other}": "invariant"},
            }
        )
        c.path = d / f"X-{lang}.yaml"
        cases[c.case] = c
    runs = {
        cid: [parse_trace(make_trace(["a", "b"]), case_id=cid, run_id=f"{cid}#{k}") for k in range(2)] for cid in cases
    }
    (res,) = Analysis(cases, runs, Options()).run()["properties"]["results"]
    return res


def test_an_invalid_translation_makes_the_verdict_inconclusive(tmp_path):
    res = _analysis(
        tmp_path, _review(entries=[{"clause": "L3", "label": "major_difference", "evidence": "must → may"}])
    )
    assert res["verdict"] == "INCONCLUSIVE" and "differs in meaning" in res["reason"]
    assert res["semantic_validity"]["status"] == "invalid"


def test_review_status_and_provisional(tmp_path):
    human = _analysis(tmp_path / "a", _review())
    assert human["verdict"] == "PASS" and human["provisional"] == []
    model = _analysis(tmp_path / "b", _review(reviewer_kind="model"))
    assert model["verdict"] == "PASS" and model["provisional"] == ["equivalence reviewed by a model only"]
    none = _analysis(tmp_path / "c", None)
    assert none["provisional"] == ["equivalence not reviewed"]


# ---- the shipped guy-nhs reviews ----------------------------------------------------------------


def test_guy_nhs_reviews():
    root = ROOT / "benchmark/sources/asago-policy-examples"
    assert check_reviews(root, "guy-nhs") == {}
    expected = {
        "de": ("model", 10),
        "fr": ("model", 8),
        "es": ("model", 10),
        "en.para_light": ("model", 16),
        "en.para_heavy": ("model", 42),
        "en.reorder": ("construction", 0),
        "en.formatting": ("construction", 0),
        "en.del_5_5": ("construction", 0),
        "en.add_5_7": ("construction", 0),
    }
    for stem, (kind, minor) in expected.items():
        r = load_review(GUY / "review" / f"{stem}.yaml")
        assert r is not None and r.reviewer_kind == kind, stem
        assert sum(e.label == "minor_difference" for e in r.entries) == minor, stem
    assert yaml.safe_load((GUY / "review" / "de.yaml").read_text())["log"] == "review-de.md"
