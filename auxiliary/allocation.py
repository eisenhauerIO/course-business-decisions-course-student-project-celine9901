"""Hypothetical capital allocation based on the replicated treatment effects.

All functions take an `estimates` DataFrame produced by the replication code,
with one row per (group, outcome) pair and the columns ``group``, ``outcome``,
``itt``, ``se`` and ``control_mean``. No coefficient is typed in by hand.
"""

import numpy as np
import pandas as pd


def allocation_table(estimates, budget, cost_per_slot, shares_new):
    """Expected outcomes for each allocation strategy (point estimates).

    For every strategy and outcome the table reports three quantities per
    funding budget:

    - baseline: outcomes the selected entrepreneurs would reach without funding
      (number of slots times the control-group mean),
    - incremental: additional outcomes caused by funding
      (number of slots times the treatment effect),
    - total: baseline plus incremental.

    Parameters
    ----------
    estimates : pandas.DataFrame
        Replication results (see module docstring).
    budget : float
        Total budget in US dollars.
    cost_per_slot : float
        Cost of funding one entrepreneur in US dollars.
    shares_new : dict
        Strategy name -> share of slots given to new entrepreneurs.

    Returns
    -------
    pandas.DataFrame
        One row per strategy and outcome.
    """
    n_slots = int(budget // cost_per_slot)
    est = estimates.set_index(["group", "outcome"])
    rows = []
    for strategy, share_new in shares_new.items():
        n_new = round(n_slots * share_new)
        n_existing = n_slots - n_new
        for outcome in est.index.get_level_values("outcome").unique():
            new = est.loc[("new", outcome)]
            existing = est.loc[("existing", outcome)]
            baseline = (
                n_new * new["control_mean"] + n_existing * existing["control_mean"]
            )
            incremental = n_new * new["itt"] + n_existing * existing["itt"]
            rows.append(
                {
                    "strategy": strategy,
                    "outcome": outcome,
                    "n_new": n_new,
                    "n_existing": n_existing,
                    "baseline": baseline,
                    "incremental": incremental,
                    "total": baseline + incremental,
                    "cost_per_incremental": budget / incremental,
                }
            )
    return pd.DataFrame(rows)


def draw_incremental_outcomes(
    estimates, budget, cost_per_slot, shares_new, rng, n_draws=10_000
):
    """Simulate uncertainty in incremental outcomes for each strategy.

    The treatment effects of new and existing entrepreneurs are estimated on
    separate, independent samples. We therefore draw each effect from a normal
    distribution centered at its estimate with its standard error, and
    recompute the incremental outcomes of every strategy for each draw.

    Returns
    -------
    pandas.DataFrame
        Columns ``draw``, ``strategy``, ``outcome``, ``incremental``.
    """
    n_slots = int(budget // cost_per_slot)
    est = estimates.set_index(["group", "outcome"])
    frames = []
    for outcome in est.index.get_level_values("outcome").unique():
        new = est.loc[("new", outcome)]
        existing = est.loc[("existing", outcome)]
        draws_new = rng.normal(new["itt"], new["se"], n_draws)
        draws_existing = rng.normal(existing["itt"], existing["se"], n_draws)
        for strategy, share_new in shares_new.items():
            n_new = round(n_slots * share_new)
            n_existing = n_slots - n_new
            frames.append(
                pd.DataFrame(
                    {
                        "draw": np.arange(n_draws),
                        "strategy": strategy,
                        "outcome": outcome,
                        "incremental": n_new * draws_new + n_existing * draws_existing,
                    }
                )
            )
    return pd.concat(frames, ignore_index=True)


def break_even_cost_ratio(estimates, outcome):
    """Cost of an existing-firm slot, relative to a new-firm slot, at which both groups are equally cost-effective.

    Funding existing entrepreneurs yields more incremental outcomes per dollar
    than funding new entrepreneurs only if their relative cost is below this ratio.
    """
    est = estimates.set_index(["group", "outcome"])
    return est.loc[("existing", outcome), "itt"] / est.loc[("new", outcome), "itt"]
