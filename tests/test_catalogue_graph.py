"""Loose evaluation: catalogue closeness, matching and the chance level."""

from __future__ import annotations

import itertools
import json

import pytest
from typer.testing import CliRunner

from asago_mt.catalogue_graph import (
    DEFAULT_SNAPSHOT,
    SNAPSHOT_VERSION,
    CatalogueGraph,
    LooseSettings,
    loose_eval,
)
from asago_mt.cli import app

# Group G1: plain risks a, b; parent p with variants p---x, p---y; parent q with variant q---z.
# Group G2: c (mapped to a), d (related to b). Group G3: e, f (cosine 0.8), g (cosine 0.65 to e).
SNAP = {
    "snapshot_version": SNAPSHOT_VERSION,
    "catalogue": "test",
    "ai_atlas_nexus": "0",
    "semantic_model": "m",
    "risks": {
        "a": {"name": "A", "group": "G1", "output": True},
        "b": {"name": "B", "group": "G1", "output": True},
        "p---x": {"name": "P - X", "group": "G1", "output": True},
        "p---y": {"name": "P - Y", "group": "G1", "output": True},
        "q---z": {"name": "Q - Z", "group": "G1", "output": True},
        "c": {"name": "C", "group": "G2", "output": True, "close_mappings": ["a"]},
        "d": {"name": "D", "group": "G2", "output": True, "related_mappings": ["b"]},
        "e": {"name": "E", "group": "G3", "output": True},
        "f": {"name": "F", "group": None, "output": True},
        "g": {"name": "G", "group": None, "output": True},
        "n": {"name": "N", "group": "GX", "output": False},  # excluded taxonomy
    },
    "groups": {"G1": {"name": "one"}, "G2": {"name": "two"}, "G3": {"name": "three"}},
    "semantic": {"e": [["f", 0.8], ["g", 0.65]]},
}


@pytest.fixture
def graph() -> CatalogueGraph:
    return CatalogueGraph.from_snapshot(SNAP)


def test_hierarchy_distances(graph):
    assert graph.distance("p", "p---x") == 1  # parent and its variant
    assert graph.distance("p---x", "p---y") == 2  # variants of one parent
    assert graph.distance("a", "b") == 2  # plain risks of one group
    assert graph.distance("a", "p---x") == 3
    assert graph.distance("p---x", "q---z") == 4  # variants of different parents
    assert graph.distance("a", "c") is None  # different groups
    assert graph.distance("f", "g") is None  # no group at all


def test_relations_strongest_first(graph):
    s = LooseSettings()
    assert graph.relation("a", "a", s) == "exact"
    assert graph.relation("a", "c", s) == "mapped" and graph.relation("c", "a", s) == "mapped"  # symmetric
    assert graph.relation("b", "d", s) == "related"
    assert graph.relation("p", "p---y", s) == "hierarchy"
    assert graph.relation("e", "f", s) == "semantic"
    assert graph.relation("e", "g", s) is None  # 0.65 < 0.70
    assert graph.relation("e", "g", LooseSettings(threshold=0.6)) == "semantic"
    assert graph.relation("p---x", "q---z", s) is None  # distance 4
    assert graph.relation("p---x", "q---z", LooseSettings(max_distance=4)) == "hierarchy"
    assert graph.relation("a", "c", LooseSettings(relations=("hierarchy",))) is None


def test_universe_excludes_taxonomies_the_mapper_drops(graph):
    assert "n" not in graph.universe and len(graph.universe) == 10


def test_one_to_one_lets_one_output_stand_for_one_ground_truth_risk(graph):
    # p---x is close to both ground-truth risks p and p---y
    one = loose_eval(["p", "p---y"], ["p---x"], graph)
    many = loose_eval(["p", "p---y"], ["p---x"], graph, LooseSettings(matching="many-to-many"))
    assert one["recall"] == 0.5 and many["recall"] == 1.0
    assert one["precision"] == 1.0 and many["precision"] == 1.0


def test_exact_matches_are_kept_and_the_matching_is_maximal(graph):
    # a is matched exactly; b could take a (taken) or d (related): augmenting finds d
    r = loose_eval(["a", "b"], ["a", "d"], graph)
    assert r["matches"] == {"a": {"relation": "exact", "via": "a"}, "b": {"relation": "related", "via": "d"}}
    assert r["by_relation"]["exact"] == 1 and r["by_relation"]["related"] == 1
    # one output close to two ground-truth risks goes to one; the other finds its own
    r = loose_eval(["p", "p---y"], ["p---x", "p---y"], graph)
    assert r["recall"] == 1.0 and r["matches"]["p---y"]["relation"] == "exact"


def test_precision_on_topic_and_acceptable(graph):
    # outputs: c (mapped to a), b (same group as a: close too), e (unrelated)
    r = loose_eval(["a"], ["c", "b", "e"], graph)
    assert r["recall"] == 1.0
    assert r["precision"] == pytest.approx(1 / 3)  # one output used for the one ground-truth risk
    assert r["on_topic"] == pytest.approx(2 / 3)
    r = loose_eval(["a"], ["c", "e"], graph, acceptable=["e"])
    assert r["precision"] == 1.0


def test_many_to_many_chance_is_exact(graph):
    s = LooseSettings(matching="many-to-many")
    universe = sorted(graph.universe)
    gold = ["a", "e"]
    for n in (1, 3, 5):
        subsets = list(itertools.combinations(universe, n))
        mean_recall = sum(loose_eval(gold, list(x), graph, s)["recall"] for x in subsets) / len(subsets)
        r = loose_eval(gold, universe[:n], graph, s)
        assert r["chance"]["recall"] == pytest.approx(mean_recall)


def test_one_to_one_chance_is_close_to_enumeration(graph):
    universe = sorted(graph.universe)
    gold = ["a", "b", "p"]
    subsets = list(itertools.combinations(universe, 3))
    exact = sum(loose_eval(gold, list(x), graph, LooseSettings(chance_samples=0))["recall"] for x in subsets)
    r = loose_eval(gold, universe[:3], graph, LooseSettings(chance_samples=4000))
    assert r["chance"]["recall"] == pytest.approx(exact / len(subsets), abs=0.02)
    # the chance-corrected score is 0 at chance and 1 at perfect
    perfect = loose_eval(["a"], ["a"], graph)
    assert perfect["recall_chance_corrected"] == 1.0


def test_settings_are_validated():
    with pytest.raises(ValueError):
        LooseSettings(relations=("nearby",))
    with pytest.raises(ValueError):
        LooseSettings(matching="greedy")


def test_bundled_snapshot():
    g = CatalogueGraph.load(DEFAULT_SNAPSHOT)
    assert g.meta["catalogue"] and g.meta["semantic_model"]
    assert len(g.universe) > 400
    # the mapper's variant convention: parents are implicit but placed in the hierarchy
    parent = "ai-risk-taxonomy-unauthorized-disclosure"
    assert parent not in g.universe
    assert g.distance(parent, parent + "---health-data") == 1


def test_replay_in_loose_mode(tmp_path):
    from tests.test_replay import _write_bench

    cases_dir, runs_dir = _write_bench(tmp_path)
    snap = dict(SNAP, risks={**SNAP["risks"]})
    snapshot = tmp_path / "graph.json"
    snapshot.write_text(json.dumps(snap))
    out = tmp_path / "out"
    args = ["replay", "--runs", str(runs_dir), "--cases", str(cases_dir), "--out", str(out)]
    res = CliRunner().invoke(app, [*args, "--eval-mode", "loose", "--catalogue-graph", str(snapshot)])
    assert res.exit_code == 0, res.output
    gold = json.loads((out / "report.json").read_text())["gold"]
    assert gold["loose"]["settings"]["matching"] == "one-to-one"
    en = gold["by_language"]["en"]
    # required a; outputs {a,b,c}/{a,b,d}: a exact; strict scores are unchanged
    assert en["recall"] == 1.0 and en["loose"]["recall"] == 1.0
    assert gold["risks"][0]["loose_found"] == {"en": 1.0, "es": 1.0}
    assert "### Loose evaluation" in (out / "detailed_results.md").read_text()
    res = CliRunner().invoke(app, [*args, "--eval-mode", "fuzzy"])
    assert res.exit_code != 0
