from __future__ import annotations

import pytest

from asago_mt.metrics import cross_pairs, jaccard, mean, stable_set, within_pairs
from asago_mt.querylang import query_language


def test_jaccard():
    assert jaccard({"a", "b"}, {"b", "c"}) == pytest.approx(1 / 3)
    assert jaccard({"a"}, set()) == 0.0


@pytest.mark.parametrize(("policy", "expected"), [("one", 1.0), ("zero", 0.0), ("skip", None)])
def test_jaccard_empty_policy(policy, expected):
    assert jaccard(set(), set(), policy) == expected


def test_mean_skips_none():
    assert mean([1.0, None, 0.0]) == 0.5
    assert mean([None]) is None


def test_pairs():
    assert within_pairs([1, 2, 3]) == [(1, 2), (1, 3), (2, 3)]
    assert cross_pairs([1, 2], [3, 4]) == [(1, 3), (1, 4), (2, 3), (2, 4)]
    assert cross_pairs([1, 2], [3, 4], "index") == [(1, 3), (2, 4)]


def test_stable_set():
    runs = [frozenset("abc"), frozenset("ab"), frozenset("a")]
    assert stable_set(runs) == {"a"}
    assert stable_set(runs, 0.6) == {"a", "b"}
    assert stable_set([]) == frozenset()


def test_query_language_majority():
    langs = ("en", "de", "fr", "es")
    assert query_language(["automation bias over-reliance", "human oversight of AI systems"], langs) == "en"
    assert query_language(["sesgo de automatización y dependencia excesiva"], langs) == "es"
    assert query_language([], langs) is None


def test_chance_corrected_jaccard():
    from asago_mt.metrics import chance_corrected_jaccard, chance_jaccard

    assert chance_jaccard(10, 10, 100) == pytest.approx(1 / 19)  # E[∩] = 1, union 19
    assert chance_corrected_jaccard("abc", "abc", 100) == pytest.approx(1.0)
    # sets exactly as similar as chance -> 0; disjoint sets fall below 0
    assert chance_corrected_jaccard(["a"], ["b"], 2) == pytest.approx((0 - 1 / 3) / (1 - 1 / 3))
    assert chance_corrected_jaccard("ab", "cd", None) is None
    assert chance_corrected_jaccard("", "", 100) is None


def test_output_universe_from_mapper_log(tmp_path):
    from asago_mt.runs import indexed_risks_from_log

    log = tmp_path / "mapper.log"
    log.write_text(
        "INFO index: Collapsed 132 variant risks into 11 parent groups (414 index entries)\n"
        "INFO index: Local bi-encoder index built: 414 risks, all-mpnet-base-v2 (35.2s)\n"
    )
    assert indexed_risks_from_log(log) == 414 - 11 + 132
    log.write_text("nothing useful\n")
    assert indexed_risks_from_log(log) is None
    assert indexed_risks_from_log(tmp_path / "missing.log") is None
