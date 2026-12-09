"""Checks that the simulated potential outcomes are internally consistent."""

import numpy as np

from auxiliary.simulation import (
    difference_in_means,
    random_assignment,
    select_top,
    simulate_businesses,
)


def test_probabilities_are_valid():
    df = simulate_businesses(5_000, np.random.default_rng(42))
    assert df["p0"].between(0, 1).all()
    assert df["p1"].between(0, 1).all()
    assert (df["p1"] >= df["p0"]).all()


def test_individual_effects_are_zero_or_one():
    df = simulate_businesses(5_000, np.random.default_rng(42))
    effects = df["Y1"] - df["Y0"]
    assert set(effects.unique()) <= {0, 1}


def test_assignment_sizes():
    rng = np.random.default_rng(42)
    assert random_assignment(100, 30, rng).sum() == 30
    assert select_top(np.arange(100), 30).sum() == 30
    assert select_top(np.arange(100), 30)[-30:].all()


def test_difference_in_means_with_constant_effect():
    y0 = np.zeros(10)
    y1 = np.ones(10)
    d = np.array([True] * 5 + [False] * 5)
    assert difference_in_means(y1, y0, d) == 1.0


def test_random_assignment_is_unbiased_on_average():
    rng = np.random.default_rng(42)
    df = simulate_businesses(2_000, rng)
    true_ate = (df["Y1"] - df["Y0"]).mean()
    estimates = [
        difference_in_means(
            df["Y1"].values, df["Y0"].values, random_assignment(2_000, 600, rng)
        )
        for _ in range(500)
    ]
    assert abs(np.mean(estimates) - true_ate) < 0.01
