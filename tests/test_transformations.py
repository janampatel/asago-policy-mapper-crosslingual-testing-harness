"""Transformation registry and deterministic generators."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from asago_mt.transformations import REGISTRY, get, infer_transformation
from asago_mt.transformations import generators as g

ROOT = Path(__file__).resolve().parents[1]
GUY = ROOT / "benchmark/sources/asago-policy-examples"

DOC = """## 1 Scope

The Trust must protect patient data.

- Staff should report incidents.
- Managers must approve tools.

## 2 Rules

- 2.1 Do not share passwords.

## 3 Training

Staff must complete training.
"""


# ---- registry -----------------------------------------------------------------------------------


def test_registry_is_consistent():
    assert len({t.mr_id for t in REGISTRY.values()}) == len(REGISTRY)
    for t in REGISTRY.values():
        assert (t.relation == "invariant") == t.meaning_preserving, t.id
    assert [t.mr_id for t in list(REGISTRY.values())[:3]] == ["MR1", "MR2", "MR3"]  # unchanged from before
    assert get("clause_delete").relation == "subset" and get("clause_add").relation == "superset"
    with pytest.raises(KeyError, match="unknown transformation"):
        get("summarise")


@pytest.mark.parametrize(
    ("source", "follow", "expected"),
    [
        ("en", "de", "translation"),
        ("en", "en/para_light", "paraphrase"),
        ("en", "en/reorder", "same_language_variant"),
    ],
)
def test_infer_transformation(source, follow, expected):
    assert infer_transformation(source, follow) == expected


# ---- generators ---------------------------------------------------------------------------------


def test_heading_lookup_needs_exactly_one_match():
    lines = DOC.split("\n")
    assert g.heading_index(lines, "2 Rules") == 7
    assert g.block_range(lines, "2 Rules") == (7, 11)
    assert g.block_range(lines, "1 Scope", "3 Training") == (0, 11)
    with pytest.raises(g.TransformError, match="matches 0 lines"):
        g.heading_index(lines, "9 Missing")
    with pytest.raises(g.TransformError, match="matches 2 lines"):
        g.heading_index((DOC + "## 2 Rules\n").split("\n"), "2 Rules")
    with pytest.raises(g.TransformError, match="does not come after"):
        g.block_range(lines, "3 Training", "1 Scope")


def test_section_reorder_moves_a_block_and_keeps_every_word():
    r = g.section_reorder(DOC, start="3 Training", before="2 Rules")
    assert r.text.index("## 3 Training") < r.text.index("## 2 Rules")
    assert sorted(g.words(r.text)) == sorted(g.words(DOC))
    assert r.text.endswith("\n") and r.params == {"start": "3 Training", "end": None, "before": "2 Rules"}
    assert r.generator.startswith("asago_mt.transformations.section_reorder")
    assert g.section_reorder(DOC, start="3 Training", before="2 Rules").text == r.text  # deterministic
    with pytest.raises(g.TransformError, match="inside the moved block"):
        g.section_reorder(DOC, start="1 Scope", end="3 Training", before="2 Rules")


def test_formatting_changes_markup_only():
    r = g.formatting(DOC, bullet="*", heading_level=3, blank_lines=2)
    assert "### 1 Scope" in r.text and "* Staff should" in r.text and "- " not in r.text
    assert "\n\n\n### 2 Rules" in r.text
    assert g.words(r.text) == g.words(DOC)
    assert g.formatting(DOC, bullet=None).text == DOC
    with pytest.raises(g.TransformError):
        g.formatting(DOC, bullet="#")
    with pytest.raises(g.TransformError):
        g.formatting(DOC, heading_level=9)


def test_clause_delete_and_add():
    d = g.clause_delete(DOC, start="2 Rules")
    assert "passwords" not in d.text and "## 3 Training" in d.text
    assert d.notes["deleted_lines"] == [7, 11]
    a = g.clause_add(DOC, clause="## 2.5 AI\n\n- Staff must not use AI to monitor colleagues.", before="3 Training")
    assert a.text.index("## 2.5 AI") < a.text.index("## 3 Training")
    assert a.params["clause"].startswith("## 2.5 AI")  # recorded, so the version can be regenerated
    assert a.text.replace("## 2.5 AI\n\n- Staff must not use AI to monitor colleagues.\n\n", "") == DOC


def test_expected_absent_from_ground_truth(tmp_path):
    gt = tmp_path / "gt.yaml"
    gt.write_text(
        yaml.safe_dump(
            {
                "risks": [
                    {"id": "pw", "evidence": [{"text": "Do not share passwords."}]},
                    {"id": "both", "evidence": [{"text": "Do not share passwords."}, {"text": "protect patient data"}]},
                    {"id": "ghost", "evidence": [{"text": "a quote that is nowhere in the text at all"}]},
                ]
            }
        )
    )
    lines = DOC.split("\n")
    lo, hi = g.block_range(lines, "2 Rules")
    effect, breakdown = g.expected_absent_from_ground_truth(gt, DOC, (lo, hi))
    assert effect.absent == ["pw"] and effect.reviewed and "every evidence quote" in (effect.basis or "")
    assert breakdown == {"absent": ["pw"], "kept": ["both"], "unlocated": ["ghost"]}


def test_guy_nhs_section_5_5_deletion_expects_12_risks_to_disappear():
    text = (GUY / "text/guy-nhs/en.md").read_text()
    r = g.clause_delete(text, start="5.5 Information Security")
    effect, b = g.expected_absent_from_ground_truth(
        GUY / "ground_truth/guy-nhs.yaml", text, tuple(r.notes["deleted_lines"])
    )
    assert len(b["absent"]) == 12 and len(b["kept"]) == 105 and len(b["unlocated"]) == 5
    assert "atlas-jailbreaking" in effect.absent and "atlas-prompt-injection" in effect.absent
