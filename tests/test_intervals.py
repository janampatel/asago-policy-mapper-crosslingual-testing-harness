"""Confidence intervals in ``stats``: bootstrap over runs, Wilson, Newcombe."""

from __future__ import annotations

import pytest

from asago_mt.stats import Interval, bootstrap_ci, newcombe_difference, wilson_interval


def _mean_of(values: list[float]):
    def stat(idx):
        (ix,) = idx
        return sum(values[i] for i in ix) / len(ix)

    return stat


# ---- Wilson -------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("k", "n", "lower", "upper"),
    [
        (5, 10, 0.2366, 0.7634),  # textbook value, z = 1.96
        (0, 5, 0.0, 0.4345),
        (5, 5, 0.5655, 1.0),
        (1, 4, 0.0456, 0.6994),
    ],
)
def test_wilson_known_values(k, n, lower, upper):
    ci = wilson_interval(k, n, 0.95)
    assert ci.estimate == pytest.approx(k / n)
    assert ci.lower == pytest.approx(lower, abs=1e-4)
    assert ci.upper == pytest.approx(upper, abs=1e-4)
    assert ci.confidence_level == 0.95 and ci.method == "Wilson score"


def test_wilson_no_runs_and_bad_input():
    assert wilson_interval(0, 0) == Interval(None, None, None, 0.95, "Wilson score", 0)
    with pytest.raises(ValueError):
        wilson_interval(3, 2)
    with pytest.raises(ValueError):
        wilson_interval(1, 2, confidence=1.0)


def test_wilson_widens_with_confidence():
    a, b = wilson_interval(3, 10, 0.80), wilson_interval(3, 10, 0.99)
    assert b.lower < a.lower < a.upper < b.upper


# ---- Newcombe -----------------------------------------------------------------------------------


def test_newcombe_matches_the_published_example():
    # Newcombe (1998), Statistics in Medicine 17:873, example (a): 56/70 - 48/80 → [0.0524, 0.3339].
    ci = newcombe_difference(56, 70, 48, 80)
    assert ci.estimate == pytest.approx(0.2)
    assert ci.lower == pytest.approx(0.0524, abs=1e-4)
    assert ci.upper == pytest.approx(0.3339, abs=1e-4)


def test_newcombe_extremes_and_symmetry():
    all_vs_none = newcombe_difference(5, 5, 0, 5)
    assert all_vs_none.estimate == 1.0 and all_vs_none.upper == 1.0 and 0 < all_vs_none.lower < 1
    flipped = newcombe_difference(0, 5, 5, 5)
    assert flipped.lower == pytest.approx(-all_vs_none.upper) and flipped.upper == pytest.approx(-all_vs_none.lower)
    same = newcombe_difference(2, 5, 2, 5)
    assert same.estimate == 0 and same.lower < 0 < same.upper
    assert newcombe_difference(0, 0, 1, 2).estimate is None


# ---- bootstrap ----------------------------------------------------------------------------------


def test_bootstrap_is_seeded():
    stat = _mean_of([0.1, 0.4, 0.5, 0.9, 0.3])
    a = bootstrap_ci([5], stat, seed=7)
    assert a == bootstrap_ci([5], stat, seed=7)
    assert a != bootstrap_ci([5], stat, seed=8)
    assert a.estimate == pytest.approx(0.44)
    assert a.lower < a.estimate < a.upper
    assert a.n_resamples == 2000


def test_bootstrap_of_constant_runs_has_zero_width():
    ci = bootstrap_ci([4], _mean_of([0.5] * 4))
    assert ci.estimate == ci.lower == ci.upper == pytest.approx(0.5)


def test_bootstrap_undefined_statistic():
    ci = bootstrap_ci([3], lambda idx: None)
    assert ci.estimate is None and ci.lower is None and ci.upper is None


def test_bootstrap_needs_enough_defined_resamples():
    # Defined only when the resample contains two distinct runs: with 2 runs that is half of them.
    def stat(idx):
        (ix,) = idx
        return 1.0 if len(set(ix)) > 1 else None

    assert bootstrap_ci([2], stat, min_valid=0.4).lower == 1.0
    assert bootstrap_ci([2], stat, min_valid=0.6).lower is None


def test_bootstrap_rejects_bad_settings():
    with pytest.raises(ValueError):
        bootstrap_ci([3], _mean_of([1, 2, 3]), confidence=0)
    with pytest.raises(ValueError):
        bootstrap_ci([3], _mean_of([1, 2, 3]), n_resamples=0)


def test_interval_as_dict_rounds():
    d = Interval(1 / 3, 0.1, 0.5, 0.95, "x").as_dict(nd=2)
    assert d == {
        "estimate": 0.33,
        "lower": 0.1,
        "upper": 0.5,
        "confidence_level": 0.95,
        "method": "x",
        "n_resamples": 0,
    }
