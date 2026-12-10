"""Agreement levels: exact, taxonomic, semantic, group, downstream; chance levels; decisions at a looser level."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from asago_mt.catalogue_graph import CatalogueGraph
from asago_mt.properties import Tolerance, default_properties
from asago_mt.properties.agreement import AgreementLevels
from asago_mt.properties.evidence import TwoGroups, level_evidence
from asago_mt.properties.relations import evaluate_relation
from asago_mt.schema import ExpectedEffect

HEALTH = "ai-risk-taxonomy-unauthorized-disclosure---health-data"
PII = "ai-risk-taxonomy-unauthorized-disclosure---pii-(personal-identifiable-information)"  # 2 steps from HEALTH
CREDO, MIT = "credo-risk-001", "mit-ai-risk-subdomain-7.5"  # SKOS close match
ABUSE, ANIMAL = "ai-risk-taxonomy-abuse", "ai-risk-taxonomy-animal-abuse"  # embedding-similar only
HALL = "atlas-hallucination"  # unrelated to all of the above
# Same privacy group as HEALTH but a variant of another parent: 4 steps apart, so only the group level matches.
ATTACK = "ai-risk-taxonomy-model-attacks-(membership-inference,-model-inversion)---demographic-data"


@pytest.fixture(scope="module")
def levels() -> AgreementLevels:
    mit = {HEALTH: frozenset({"a1", "a2"}), PII: frozenset({"a1", "a2"}), HALL: frozenset({"a3"})}
    return AgreementLevels(CatalogueGraph.load(), mit)


def f(*xs: str) -> frozenset[str]:
    return frozenset(xs)


def test_levels_by_hand(levels):
    assert levels.similarity("exact", f(HEALTH), f(PII)) == 0
    assert levels.similarity("taxonomic", f(HEALTH), f(PII)) == 1  # siblings in the hierarchy
    assert levels.similarity("taxonomic", f(CREDO), f(MIT)) == 1  # SKOS mapping
    assert levels.similarity("taxonomic", f(ABUSE), f(ANIMAL)) == 0
    assert levels.similarity("semantic", f(ABUSE), f(ANIMAL)) == 1  # embedding similarity
    assert levels.similarity("semantic", f(HALL), f(CREDO)) == 0
    # One-to-one: two variants on one side cannot both match a single risk on the other.
    assert levels.similarity("taxonomic", f(HEALTH, PII), f(PII)) == pytest.approx(1 / 2)
    assert levels.similarity("taxonomic", f(), f()) == 1.0
    # Downstream: same controls despite different risks.
    assert levels.similarity("downstream", f(HEALTH), f(PII)) == 1
    assert levels.similarity("downstream", f(HEALTH), f(HALL)) == 0
    assert levels.coverage([f(HEALTH, CREDO)]) == 0.5


def test_soft_jaccard_is_symmetric(levels):
    a, b = f(HEALTH, CREDO, HALL), f(PII, MIT)
    for level in ("taxonomic", "semantic"):
        assert levels.similarity(level, a, b) == levels.similarity(level, b, a)


def test_chance_levels(levels):
    assert levels.chance("exact", 5, 5) is None
    c = levels.chance("taxonomic", 20, 20)
    assert c is not None and 0 <= c < 1
    assert c == levels.chance("taxonomic", 20, 20)  # cached and seeded
    again = AgreementLevels(levels.graph, levels.mitigations).chance("taxonomic", 20, 20)
    assert again == c
    assert levels.chance("semantic", 20, 20) >= c  # looser matching, higher chance
    assert levels.chance("downstream", 2, 2) is not None  # drawn from risks with known mitigations


def test_level_evidence(levels):
    g = TwoGroups([f(HEALTH)] * 2, [f(PII)] * 2, levels=levels)
    ev = level_evidence(g, confidence=0.95, n_resamples=200, seed=0)
    assert list(ev) == ["exact", "taxonomic", "semantic", "group", "downstream"]
    assert ev["exact"]["cross"]["estimate"] == 0 and ev["taxonomic"]["cross"]["estimate"] == 1
    assert "cross_chance_corrected" in ev["taxonomic"] and ev["downstream"]["coverage"] == 1.0
    assert level_evidence(TwoGroups([f(HEALTH)], [f(PII)]), confidence=0.95, n_resamples=10, seed=0) == {}


def test_invariance_can_be_decided_at_a_looser_level(levels):
    exact = default_properties()[0]
    loose = exact.model_copy(update={"tolerance": exact.tolerance.model_copy(update={"agreement_level": "taxonomic"})})
    a, b = [f(HEALTH, HALL)] * 2, [f(PII, HALL)] * 2
    assert evaluate_relation(exact, a, b, levels=levels)["verdict"] == "FAIL"
    r = evaluate_relation(loose, a, b, levels=levels)
    assert r["verdict"] == "PASS" and "taxonomic agreement" in r["checks"][0]["statistic"]
    assert r["evidence"]["agreement_levels"]["exact"]["cross"]["estimate"] == pytest.approx(
        1 / 3, abs=1e-4
    )  # still shown
    no_catalogue = evaluate_relation(loose, a, b)
    assert no_catalogue["verdict"] == "INCONCLUSIVE" and "needs the risk catalogue" in no_catalogue["reason"]


def test_looser_levels_use_their_own_jaccard():
    with pytest.raises(ValidationError, match="use metric jaccard"):
        Tolerance(agreement_level="semantic", metric="chance_corrected_jaccard")


def test_expected_effects_can_match_close_risks(levels):
    (add,) = [p for p in default_properties() if p.transformation == "clause_add"]
    # The parent risk is expected; the mapper outputs one of its variants.
    parent = "ai-risk-taxonomy-unauthorized-disclosure"
    exact = ExpectedEffect(present=[parent])
    taxonomic = ExpectedEffect(present=[parent], match="taxonomic")
    a, b = [f(HALL)] * 2, [f(HALL, HEALTH)] * 2
    assert evaluate_relation(add, a, b, expected=exact, levels=levels)["verdict"] == "FAIL"
    assert evaluate_relation(add, a, b, expected=taxonomic, levels=levels)["verdict"] == "PASS"
    with pytest.raises(ValueError, match="needs the risk catalogue"):
        evaluate_relation(add, a, b, expected=taxonomic)


# ---- group (theme) level -------------------------------------------------------------------------


def test_group_level_matches_risks_of_one_theme(levels):
    for level in ("exact", "taxonomic", "semantic"):
        assert levels.similarity(level, f(HEALTH), f(ATTACK)) == 0
    assert levels.similarity("group", f(HEALTH), f(ATTACK)) == 1  # both privacy
    assert levels.similarity("group", f(HEALTH), f(HALL)) == 0
    # Set-based: two privacy risks on one side and one on the other cover the same theme.
    assert levels.similarity("group", f(HEALTH, PII), f(ATTACK)) == 1
    assert levels.similarity("group", f(HEALTH, HALL), f(ATTACK)) == pytest.approx(1 / 2)
    assert levels.similarity("group", f(), f()) == 1.0
    assert levels.similarity("group", f(HEALTH, ATTACK), f(PII)) == levels.similarity(
        "group", f(PII), f(HEALTH, ATTACK)
    )


def test_groups_of_risks(levels):
    g = levels.groups(f(HEALTH, PII, ATTACK, HALL))
    assert g == {
        "group:ai-risk-taxonomy-privacy-violations/sensitive-data-combinations",
        "group:ibm-risk-atlas-robustness",
    }
    assert levels.groups(f("not-in-the-catalogue")) == {"risk:not-in-the-catalogue"}  # stands for itself
    assert levels.groups(f()) == frozenset()


def test_group_chance_level(levels):
    c = levels.chance("group", 20, 20)
    assert c is not None and 0 < c < 1
    assert c == AgreementLevels(levels.graph, levels.mitigations).chance("group", 20, 20)  # seeded
    assert levels.chance("group", 0, 0) is None


def test_invariance_can_be_decided_at_the_group_level(levels):
    exact = default_properties()[0]

    def at(level):
        return exact.model_copy(update={"tolerance": exact.tolerance.model_copy(update={"agreement_level": level})})

    a, b = [f(HEALTH, HALL)] * 2, [f(ATTACK, HALL)] * 2
    assert evaluate_relation(at("taxonomic"), a, b, levels=levels)["verdict"] == "FAIL"
    r = evaluate_relation(at("group"), a, b, levels=levels)
    assert r["verdict"] == "PASS" and "group agreement" in r["checks"][0]["statistic"]
    assert r["evidence"]["agreement_levels"]["group"]["cross"]["estimate"] == 1
    # A lost theme still fails at the group level.
    assert evaluate_relation(at("group"), a, [f(HALL)] * 2, levels=levels)["verdict"] == "FAIL"
    # Too few noisy runs: inconclusive at the group level as at any other.
    noisy = [f(HEALTH, HALL), f(HALL)]
    assert evaluate_relation(at("group"), noisy, [f(ATTACK, HALL)] * 2, levels=levels)["verdict"] == "INCONCLUSIVE"
    assert Tolerance(agreement_level="group").agreement_level == "group"
    with pytest.raises(ValidationError):
        Tolerance(agreement_level="theme")
