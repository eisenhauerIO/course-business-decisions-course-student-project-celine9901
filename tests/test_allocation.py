"""Checks the allocation arithmetic on a small made-up example."""

import numpy as np
import pandas as pd
import pytest

from auxiliary.allocation import (
    allocation_table,
    break_even_cost_ratio,
    draw_incremental_outcomes,
)

TOY = pd.DataFrame(
    {
        "group": ["new", "existing"],
        "outcome": ["operating", "operating"],
        "itt": [0.4, 0.2],
        "se": [0.02, 0.02],
        "control_mean": [0.5, 0.8],
    }
)
SHARES = {"All new": 1.0, "Half and half": 0.5, "All existing": 0.0}


def test_allocation_table_arithmetic():
    table = allocation_table(
        TOY, budget=1_000_000, cost_per_slot=10_000, shares_new=SHARES
    )
    row = table.set_index("strategy").loc["Half and half"]
    assert row["n_new"] == 50 and row["n_existing"] == 50
    assert row["incremental"] == pytest.approx(50 * 0.4 + 50 * 0.2)
    assert row["baseline"] == pytest.approx(50 * 0.5 + 50 * 0.8)
    assert row["total"] == pytest.approx(row["baseline"] + row["incremental"])
    assert row["cost_per_incremental"] == pytest.approx(1_000_000 / 30)


def test_draws_center_on_point_estimates():
    draws = draw_incremental_outcomes(
        TOY, 1_000_000, 10_000, SHARES, np.random.default_rng(42), n_draws=20_000
    )
    mean_all_new = draws.query("strategy == 'All new'")["incremental"].mean()
    assert mean_all_new == pytest.approx(40, abs=0.1)


def test_break_even_cost_ratio():
    assert break_even_cost_ratio(TOY, "operating") == pytest.approx(0.5)
