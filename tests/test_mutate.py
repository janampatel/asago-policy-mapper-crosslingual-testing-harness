"""Making transformed versions of a policy: ``mutate_policy``, the family builder, and the CLI."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from asago_mt.benchmark import (
    MutateError,
    build_policy_family,
    check_transformed_versions,
    mutate_policy,
    regenerate,
)
from asago_mt.cli import app
from asago_mt.schema import ExpectedEffect, load_cases

EN = """## 1 Scope

The Trust must protect patient data.

## 2 Rules

- 2.1 Do not share passwords.

## 3 Training

- Staff must complete training.
"""
PROV = """# Provenance, with a comment that must survive.
document: pol.pdf
versions:
  en:
    method: conversion
    note: >-
      folded text
      that must survive
"""


def _root(tmp_path: Path, with_gt: bool = True) -> Path:
    d = tmp_path / "text" / "pol"
    d.mkdir(parents=True)
    (d / "en.md").write_text(EN)
    (d / "provenance.yaml").write_text(PROV)
    if with_gt:
        (tmp_path / "ground_truth").mkdir()
        (tmp_path / "ground_truth" / "pol.yaml").write_text(
            yaml.safe_dump(
                {
                    "risks": [
                        {"id": "pw", "evidence": [{"text": "Do not share passwords."}]},
                        {"id": "data", "evidence": [{"text": "The Trust must protect patient data."}]},
                    ]
                }
            )
        )
    return tmp_path


def test_clause_delete_records_provenance_and_derives_the_expected_effect(tmp_path):
    root = _root(tmp_path)
    out, info = mutate_policy(
        root, "pol", source="en", transformation="clause_delete", variant="del_2", params={"start": "2 Rules"}
    )
    assert out.name == "en.del_2.md" and "passwords" not in out.read_text()
    prov_text = (root / "text/pol/provenance.yaml").read_text()
    assert prov_text.startswith(PROV)  # appended, nothing above rewritten
    entry = yaml.safe_load(prov_text)["versions"]["en/del_2"]
    assert entry["transformation"]["id"] == "clause_delete" and entry["relation"] == "subset"
    assert entry["expected"]["absent"] == ["pw"] and entry["expected"]["reviewed"] is True
    assert info["breakdown"] == {"absent": ["pw"], "kept": ["data"], "unlocated": []}
    assert regenerate(root, "pol", "en/del_2") == out.read_text()
    assert check_transformed_versions(root, "pol") == {}


def test_the_family_gets_directed_relations_and_derived_gold(tmp_path):
    root = _root(tmp_path)
    mutate_policy(
        root, "pol", source="en", transformation="clause_delete", variant="del_2", params={"start": "2 Rules"}
    )
    mutate_policy(
        root,
        "pol",
        source="en",
        transformation="formatting",
        variant="fmt",
        params={"bullet": "*", "heading_level": 3},
    )
    cases_dir = tmp_path / "cases"
    build_policy_family(root, "pol", cases_dir)
    cases = load_cases(cases_dir)
    en, fmt, dele = cases["pol-en"], cases["pol-en-fmt"], cases["pol-en-del-2"]
    assert en.siblings["pol-en-fmt"].kind == "invariant" and en.siblings["pol-en-del-2"].kind == "superset"
    assert fmt.siblings == {"pol-en": fmt.siblings["pol-en"]} and fmt.transformation.id == "formatting"
    assert not fmt.derived and dele.derived
    assert dele.siblings["pol-en"].kind == "subset" and dele.siblings["pol-en"].expected.absent == ["pw"]
    assert en.gold.required == ["data", "pw"] and dele.gold.required == ["data"]
    assert not dele.gold.placeholder and dele.gold.source is None
    raw = yaml.safe_load((cases_dir / "pol-en-del-2.yaml").read_text())
    assert raw["siblings"]["pol-en"]["expected"] == {
        "absent": ["pw"],
        "basis": "ground truth pol.yaml: risks whose every evidence quote lies in the deleted lines",
        "reviewed": True,
    }


def test_hand_made_versions_and_unreviewed_effects(tmp_path):
    root = _root(tmp_path)
    edited = EN.replace("must protect", "need not protect")
    mutate_policy(
        root,
        "pol",
        source="en",
        transformation="negation",
        variant="neg",
        params={"clause": "1"},
        edited_text=edited,
        expected=ExpectedEffect(absent=["data"], basis="reviewer", reviewed=False),
    )
    assert regenerate(root, "pol", "en/neg") is None  # made by a person: nothing to regenerate
    build_policy_family(root, "pol", tmp_path / "cases")
    neg = load_cases(tmp_path / "cases")["pol-en-neg"]
    assert neg.siblings["pol-en"].kind == "changes" and neg.gold.placeholder


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"transformation": "summarise", "variant": "x"}, "unknown transformation"),
        ({"transformation": "formatting", "variant": "Bad-Name"}, r"\[a-z0-9_\]"),
        ({"transformation": "formatting", "variant": "x", "source": "de"}, "no version 'de'"),
        ({"transformation": "clause_add", "variant": "x", "params": {"before": "2 Rules"}}, "needs the clause"),
        ({"transformation": "negation", "variant": "x"}, "give the edited text"),
        (
            {"transformation": "clause_add", "variant": "x", "params": {"before": "2 Rules"}, "clause": "## 9 New"},
            "declare the expected effect",
        ),
        ({"transformation": "formatting", "variant": "x", "params": {"bullet": "-"}}, "did not change"),
    ],
)
def test_mutate_errors(tmp_path, kwargs, message):
    root = _root(tmp_path)
    args = {"source": "en", "params": {}} | kwargs
    with pytest.raises(MutateError, match=message):
        mutate_policy(root, "pol", **args)


def test_existing_version_and_tampering_are_caught(tmp_path):
    root = _root(tmp_path)
    mutate_policy(root, "pol", source="en", transformation="formatting", variant="fmt", params={"bullet": "*"})
    with pytest.raises(MutateError, match="already exists"):
        mutate_policy(root, "pol", source="en", transformation="formatting", variant="fmt", params={"bullet": "+"})
    (root / "text/pol/en.fmt.md").write_text(EN.replace("Staff", "Everyone"))
    assert check_transformed_versions(root, "pol") == {
        "en/fmt": ["text differs from what its recorded transformation generates"]
    }
    (root / "text/pol/en.md").write_text(EN + "\nmore\n")
    assert check_transformed_versions(root, "pol") == {"en/fmt": ["source en changed since this version was made"]}


def test_cli_mutate(tmp_path):
    root = _root(tmp_path)
    clause = tmp_path / "clause.md"
    clause.write_text("## 2.5 AI\n\n- Staff must not use AI to monitor colleagues.\n")
    expected = tmp_path / "expected.yaml"
    expected.write_text("present: [surveillance]\nbasis: test\n")
    res = CliRunner().invoke(
        app,
        [
            "benchmark",
            "mutate",
            "pol",
            "--transformation",
            "clause_add",
            "--variant",
            "add_ai",
            "--param",
            "before=3 Training",
            "--clause-file",
            str(clause),
            "--expected-file",
            str(expected),
            "--root",
            str(root),
            "--cases",
            str(tmp_path / "cases"),
        ],
    )
    assert res.exit_code == 0, res.output
    assert "version en/add_ai; rebuilt 2 cases" in res.output
    add = load_cases(tmp_path / "cases" / "pol")["pol-en-add-ai"]
    assert add.siblings["pol-en"].kind == "superset" and add.siblings["pol-en"].expected.present == ["surveillance"]
    bad = CliRunner().invoke(
        app, ["benchmark", "mutate", "pol", "--transformation", "nope", "--variant", "x", "--root", str(root)]
    )
    assert bad.exit_code == 1


def test_shipped_guy_nhs_versions_are_reproducible():
    root = Path(__file__).resolve().parents[1] / "benchmark/sources/asago-policy-examples"
    assert check_transformed_versions(root, "guy-nhs") == {}
    for key in ("en/reorder", "en/formatting", "en/del_5_5", "en/add_5_7"):
        assert regenerate(root, "guy-nhs", key) is not None
