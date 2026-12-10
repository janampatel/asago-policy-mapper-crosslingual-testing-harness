from __future__ import annotations

import shutil
from pathlib import Path

import pytest
import yaml

from asago_mt.benchmark import upstream_gold
from asago_mt.schema import BenchmarkError, invariant_families, load_cases, sha256_file

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "benchmark/cases/cross-lingual/asago-policy-examples"
EXAMPLES = ROOT / "benchmark/sources/asago-policy-examples"


def test_shipped_families_are_complete_and_valid():
    cases = load_cases(CASES)
    for fam in invariant_families(cases.values()):
        if all(cases[c].derived for c in fam):  # a meaning-changing version, related only to its source
            (cid,) = fam
            assert cases[cid].transformation is not None and cases[cid].transformation.source in cases
            continue
        assert len({cases[c].intent for c in fam}) == 1
        assert len({cases[c].version for c in fam}) == len(fam)  # one case per version
        assert "en" in {cases[c].version for c in fam}


def test_upstream_copies_match_their_manifest():
    manifest = yaml.safe_load((EXAMPLES / "manifest.yaml").read_text())
    for name, digest in manifest["originals"].items():
        assert sha256_file(EXAMPLES / "originals" / name) == digest, name
    for name, digest in manifest["ground_truth"].items():
        assert sha256_file(EXAMPLES / "ground_truth" / name) == digest, name


def _copy_bench(tmp_path: Path) -> Path:
    shutil.copytree(ROOT / "benchmark", tmp_path / "benchmark")
    return tmp_path / "benchmark/cases/cross-lingual/asago-policy-examples"


def test_hash_mismatch_is_rejected(tmp_path):
    cases_dir = _copy_bench(tmp_path)
    (tmp_path / "benchmark/sources/asago-policy-examples/text/guy-nhs/de.md").write_text("tampered\n")
    with pytest.raises(BenchmarkError, match="guy-nhs-de: text hash"):
        load_cases(cases_dir)


def test_one_way_relation_is_rejected(tmp_path):
    cases_dir = _copy_bench(tmp_path)
    p = cases_dir / "guy-nhs" / "guy-nhs-de.yaml"
    data = yaml.safe_load(p.read_text())
    del data["siblings"]["guy-nhs-en"]
    p.write_text(yaml.safe_dump(data))
    with pytest.raises(BenchmarkError, match="not declared back"):
        load_cases(cases_dir)


def test_missing_sibling_is_rejected(tmp_path):
    cases_dir = _copy_bench(tmp_path)
    (cases_dir / "guy-nhs" / "guy-nhs-fr.yaml").unlink()
    with pytest.raises(BenchmarkError, match="sibling 'guy-nhs-fr' does not exist"):
        load_cases(cases_dir)


def test_rebuilding_the_guy_nhs_family_reproduces_the_shipped_cases(tmp_path):
    from asago_mt.benchmark import build_policy_family

    out = tmp_path / "cases"
    build_policy_family(EXAMPLES, "guy-nhs", out)
    for p in sorted(out.glob("*.yaml")):
        rebuilt = yaml.safe_load(p.read_text())
        shipped = yaml.safe_load((CASES / "guy-nhs" / p.name).read_text())
        rebuilt["text"] = shipped["text"] = Path(shipped["text"]).name  # relative to a different directory
        if "source" in shipped["gold"]:
            rebuilt["gold"]["source"] = shipped["gold"]["source"] = Path(shipped["gold"]["source"]).name
        assert rebuilt == shipped, p.name
    assert len(list(out.glob("*.yaml"))) == len(list((CASES / "guy-nhs").glob("*.yaml")))


def test_each_family_has_its_own_directory():
    for p in CASES.rglob("*.yaml"):
        case = yaml.safe_load(p.read_text())
        assert p.parent.name == case["intent"], p


def test_shipped_translations_are_line_aligned():
    from asago_mt.benchmark import check_family_alignment

    for prov in EXAMPLES.glob("text/*/provenance.yaml"):
        for lang, problems in check_family_alignment(EXAMPLES, prov.parent.name).items():
            assert problems == [], (prov.parent.name, lang, problems[:5])


@pytest.mark.parametrize(
    ("translation", "problem"),
    [
        ("# T\n\n- 1.2 eins\n| a | b |\nx", None),
        ("# T\n- 1.2 eins\n\n| a | b |\nx", "blank in one version only"),
        ("## T\n\n- 1.2 eins\n| a | b |\nx", "heading level differs"),
        ("# T\n\n1.2 eins\n| a | b |\nx", "list marker differs"),
        ("# T\n\n- 1.3 eins\n| a | b |\nx", "section numbers differ"),
        ("# T\n\n- 1.2 eins\n| a b |\nx", "table columns differ"),
        ("# T\n\n- 1.2 eins\n| a | b |", "line count differs"),
    ],
)
def test_check_alignment_catches_each_kind_of_drift(translation, problem):
    from asago_mt.benchmark import check_alignment

    problems = check_alignment("# T\n\n- 1.2 one\n| a | b |\ny", translation)
    if problem is None:
        assert problems == []
    else:
        assert any(problem in p for p in problems), problems


def test_guy_nhs_family_is_the_reviewed_focus_case():
    cases = load_cases(CASES / "guy-nhs")
    assert sorted(cases) == [
        "guy-nhs-de",
        "guy-nhs-en",
        "guy-nhs-en-add-5-7",
        "guy-nhs-en-del-5-5",
        "guy-nhs-en-formatting",
        "guy-nhs-en-para-heavy",
        "guy-nhs-en-para-light",
        "guy-nhs-en-reorder",
        "guy-nhs-es",
        "guy-nhs-fr",
    ]
    transformed = {cid: cases.pop(cid) for cid in list(cases) if cases[cid].transformation is not None}
    assert {cid: (c.transformation.id, c.siblings[c.transformation.source].kind) for cid, c in transformed.items()} == {
        "guy-nhs-en-reorder": ("section_reorder", "invariant"),
        "guy-nhs-en-formatting": ("formatting", "invariant"),
        "guy-nhs-en-del-5-5": ("clause_delete", "subset"),
        "guy-nhs-en-add-5-7": ("clause_add", "superset"),
    }
    deleted = transformed["guy-nhs-en-del-5-5"].siblings["guy-nhs-en"].expected
    assert deleted is not None and deleted.reviewed and len(deleted.absent) == 12  # from the audited ground truth
    added = transformed["guy-nhs-en-add-5-7"].siblings["guy-nhs-en"].expected
    assert added is not None and not added.reviewed and added.present  # hand-written: flagged for review
    assert transformed["guy-nhs-en-add-5-7"].gold.placeholder  # so it is never presented as ground truth
    gold = upstream_gold(EXAMPLES / "ground_truth/guy-nhs.yaml")
    assert len(gold) == 122
    text_dir = EXAMPLES / "text/guy-nhs"
    prov = yaml.safe_load((text_dir / "provenance.yaml").read_text())
    assert "Page 9 of 13" in prov["known_gaps"]  # the upstream PDF lacks its appendices
    for c in cases.values():
        assert c.gold is not None and c.gold.required == gold
        if c.variant:  # a paraphrase of the English original, reviewed for meaning and naturalness
            assert c.language == "en" and c.provenance["translation"] == "none"
            assert c.provenance["paraphrase"] == "machine" and c.provenance["strength"] in ("light", "heavy")
            assert "independent model review" in c.provenance["reviewed"]
            assert "naturalness" in c.provenance["reviewed"]
            assert (text_dir / c.provenance["review_log"]).is_file()
        elif c.language == "en":
            assert c.provenance["translation"] == "none"
            assert (text_dir / prov["versions"]["en"]["raw_output"]).is_file()
        else:
            assert c.provenance["translation"] == "machine"
            assert "independent model review" in c.provenance["reviewed"]
            assert (text_dir / c.provenance["review_log"]).is_file()
    # the cleaned English keeps every word of the raw conversion; only page-break placeholders, the
    # list markers of 4 continuation lines (rejoined sentences) and "&amp;" encoding are gone
    from collections import Counter

    raw = Counter((text_dir / "en.docling.md").read_text().replace("&amp;", "&").split())
    clean = Counter((text_dir / "en.md").read_text().replace("## Footnotes", "").split())
    assert raw - clean == Counter({"<!--": 9, "image": 9, "-->": 9, "-": 4})
    assert clean - raw == Counter()


# ---- same-language variants (paraphrases) -------------------------------------------------------

SRC = "## 1 Scope\n\nThe Trust must protect patient data.\n\n- Staff should report incidents.\n"
LIGHT = "## 1 Scope\n\nThe Trust must safeguard patient information.\n\n- Employees should report any incidents.\n"
HEAVY = "## 1 Coverage\n\nPatient data must be protected by the Trust.\n\n- Incidents should be reported by staff.\n"


def _family(tmp_path: Path, light: str = LIGHT, heavy: str = HEAVY) -> Path:
    import yaml

    d = tmp_path / "text" / "pol"
    d.mkdir(parents=True)
    (d / "en.md").write_text(SRC)
    (d / "en.para_light.md").write_text(light)
    (d / "en.para_heavy.md").write_text(heavy)
    para = {"method": "machine-paraphrase", "source": "en.md", "reviewed": "independent model review"}
    prov = {
        "title": "A policy",
        "versions": {
            "en": {"method": "conversion"},
            "en/para_light": {**para, "strength": "light"},
            "en/para_heavy": {**para, "strength": "heavy"},
        },
    }
    (d / "provenance.yaml").write_text(yaml.safe_dump(prov))
    return tmp_path


def test_paraphrase_versions_become_cases_with_a_variant(tmp_path):
    from asago_mt.benchmark import build_policy_family
    from asago_mt.schema import load_cases

    root = _family(tmp_path)
    build_policy_family(root, "pol", tmp_path / "cases")
    cases = load_cases(tmp_path / "cases")
    assert set(cases) == {"pol-en", "pol-en-para-light", "pol-en-para-heavy"}
    light = cases["pol-en-para-light"]
    assert (light.language, light.variant, light.version) == ("en", "para_light", "en/para_light")
    assert light.provenance["paraphrase"] == "machine" and light.provenance["translation"] == "none"
    assert cases["pol-en"].version == "en" and set(light.siblings) == {"pol-en", "pol-en-para-heavy"}


def test_paraphrases_must_be_aligned_and_change_enough(tmp_path):
    from asago_mt.benchmark import changed_word_share, check_family_alignment

    assert changed_word_share(SRC, SRC) == 0.0
    assert changed_word_share(SRC, HEAVY) > changed_word_share(SRC, LIGHT) > 0.15
    assert check_family_alignment(_family(tmp_path / "ok"), "pol") == {"en/para_light": [], "en/para_heavy": []}

    probs = check_family_alignment(_family(tmp_path / "same", light=SRC), "pol")
    assert any("words changed" in p for p in probs["en/para_light"])  # a copy is not a paraphrase

    probs = check_family_alignment(_family(tmp_path / "flip", light=HEAVY, heavy=LIGHT), "pol")
    assert any("more than the light one" in p for p in probs["en/para_heavy"])

    probs = check_family_alignment(_family(tmp_path / "lines", light=LIGHT + "extra line\n"), "pol")
    assert probs["en/para_light"] == ["line count differs: 6 vs 7"]


def test_analysis_compares_versions_and_keeps_query_languages_real():
    from asago_mt.adapters.policy_mapper import parse_trace
    from asago_mt.analysis import Analysis, Options
    from asago_mt.schema import Case, Context
    from tests.factory import make_trace

    def case(cid: str, lang: str, variant: str | None, sibs: list[str]) -> Case:
        return Case(
            case=cid,
            intent="pol",
            context=Context(language=lang),
            variant=variant,
            text="x.md",
            text_sha256="0" * 64,
            siblings={s: {"kind": "invariant"} for s in sibs},
        )

    ids = {"pol-en": ("en", None), "pol-en-para-light": ("en", "para_light"), "pol-de": ("de", None)}
    cases = {cid: case(cid, lang, var, [o for o in ids if o != cid]) for cid, (lang, var) in ids.items()}
    q = ["risk of biased training data", "human oversight of AI systems"]
    runs = {
        cid: [
            parse_trace(make_trace(["a", "b"] if cid != "pol-de" else ["a"], queries=q), case_id=cid, run_id=f"{cid}#1")
        ]
        for cid in cases
    }
    a = Analysis(cases, runs, Options())
    assert a.languages == ["en", "en/para_light", "de"]  # variants of the reference come right after it
    assert a.families == {"pol": {"en": "pol-en", "en/para_light": "pol-en-para-light", "de": "pol-de"}}
    cross = a.cross_agreement()
    pairs = cross["pairs"]
    assert pairs["en-en/para_light"]["mean"] == 1.0 and pairs["en-de"]["mean"] == 0.5
    # "en vs others" means other languages; the paraphrase is reported on its own
    assert cross["reference_vs_others"] == 0.5
    assert cross["reference_vs_variants"]["en/para_light"]["mean"] == 1.0
    assert a.query_languages()["by_language"]["en/para_light"] == {"en": 1}
