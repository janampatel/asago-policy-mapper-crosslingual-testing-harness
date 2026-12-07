from __future__ import annotations

import random

import pytest

from asago_mt.analysis import Analysis, Options
from asago_mt.schema import Case
from asago_mt.stats import bh_adjust, fisher_exact, language_permutation_test, min_fisher_p, risk_presence_tests
from tests.factory import make_trace


@pytest.mark.parametrize(
    ("a", "n1", "b", "n2", "expected"),
    [
        (5, 5, 0, 5, 2 / 252),  # all vs none with 5 runs each
        (3, 5, 1, 5, 0.5238095),  # scipy.stats.fisher_exact([[3, 2], [1, 4]])
        (2, 2, 0, 2, 1 / 3),
        (4, 5, 4, 5, 1.0),
        (0, 3, 0, 3, 1.0),
    ],
)
def test_fisher_exact_known_values(a, n1, b, n2, expected):
    assert fisher_exact(a, n1, b, n2) == pytest.approx(expected, rel=1e-6)


def test_fisher_is_symmetric():
    assert fisher_exact(1, 4, 4, 6) == pytest.approx(fisher_exact(4, 6, 1, 4))
    assert fisher_exact(1, 4, 4, 6) == pytest.approx(fisher_exact(3, 4, 2, 6))


def test_bh_adjust_matches_hand_computation():
    assert bh_adjust([0.01, 0.04, 0.03, 0.5]) == pytest.approx([0.04, 0.05333333, 0.05333333, 0.5])
    assert bh_adjust([]) == []
    q = bh_adjust([0.2, 0.001, 0.9])
    assert q[1] <= q[0] <= q[2] and max(q) <= 1


def _sets(spec: str, n: int) -> list[frozenset[str]]:
    return [frozenset(spec)] * n


def test_deterministic_difference_is_a_language_effect():
    res = language_permutation_test(_sets("abc", 5), _sets("ab", 5))
    assert res.exact and res.permutations == 252
    assert res.delta == pytest.approx(1 / 3)
    assert res.p_value == pytest.approx(2 / 252) == res.min_p


def test_two_runs_cannot_reach_significance():
    res = language_permutation_test(_sets("abc", 2), _sets("ab", 2))
    assert res.p_value == pytest.approx(1 / 3) and res.min_p == pytest.approx(1 / 3)


def test_exchangeable_noise_is_not_flagged():
    rng = random.Random(7)
    ps = []
    for _ in range(40):
        draw = lambda: frozenset(x for x in "abcdefgh" if rng.random() < 0.6)  # noqa: E731
        ps.append(language_permutation_test([draw() for _ in range(5)], [draw() for _ in range(5)]).p_value)
    # under the null, p-values are (roughly) uniform: few should fall below 0.05
    assert sum(p <= 0.05 for p in ps) <= 6


def test_sampled_permutations_are_seeded():
    a, b = _sets("abc", 9), _sets("ab", 9)  # C(18, 9) = 48620 > the limit below
    r1 = language_permutation_test(a, b, max_permutations=500, seed=3)
    r2 = language_permutation_test(a, b, max_permutations=500, seed=3)
    assert not r1.exact and r1.p_value == r2.p_value and r1.p_value is not None and r1.p_value < 0.01


def test_too_few_runs_is_not_testable():
    assert language_permutation_test(_sets("a", 1), _sets("a", 5)).p_value is None


def test_risk_presence_tests():
    a = [frozenset("ab"), frozenset("ab"), frozenset("ab")]
    b = [frozenset("a"), frozenset("ac"), frozenset("a")]
    tests = {t.risk_id: t for t in risk_presence_tests(a, b)}
    assert (tests["a"].present_a, tests["a"].present_b, tests["a"].p_value) == (3, 3, 1.0)
    assert (tests["b"].present_a, tests["b"].present_b) == (3, 0)
    assert tests["b"].p_value == pytest.approx(min_fisher_p(3, 3)) == pytest.approx(0.1)


def _analysis(runs_en: list[list[str]], runs_de: list[list[str]]) -> dict:
    cases = {
        f"X-{lang}": Case.model_validate(
            {
                "case": f"X-{lang}",
                "intent": "X",
                "context": {"language": lang},
                "text": "x.txt",
                "text_sha256": "0" * 64,
                "siblings": {f"X-{other}": "invariant"},
            }
        )
        for lang, other in (("en", "de"), ("de", "en"))
    }
    from asago_mt.adapters.policy_mapper import parse_trace

    runs = {
        cid: [parse_trace(make_trace(f), case_id=cid, run_id=f"{cid}#{k}") for k, f in enumerate(spec)]
        for cid, spec in (("X-en", runs_en), ("X-de", runs_de))
    }
    return Analysis(cases, runs, Options()).run()["statistics"]


def test_analysis_flags_a_risk_only_one_language_finds():
    st = _analysis([["a", "b", "c"]] * 5, [["a", "b"]] * 5)
    (pair,) = st["language_pairs"]
    assert pair["verdict"] == "language effect"
    assert pair["risks_significant"] == 1 and pair["risks_only_in"] == {"en": 1, "de": 0}
    assert [s["risk_id"] for s in st["significant_risks"]] == ["c"]
    (row,) = st["risk_matrix"]
    assert row["risk_id"] == "c" and row["presence"] == {"en": [5, 5], "de": [0, 5]}
    assert row["significant_pairs"] == ["en-de"]


def test_analysis_calls_identical_noisy_languages_consistent():
    runs = [["a", "b"], ["a", "b", "c"], ["a", "c"], ["a", "b", "c"], ["a", "b"]]
    st = _analysis(runs, list(reversed(runs)))
    (pair,) = st["language_pairs"]
    assert pair["verdict"] == "consistent within noise"
    assert pair["risks_significant"] == 0 and st["significant_risks"] == []
