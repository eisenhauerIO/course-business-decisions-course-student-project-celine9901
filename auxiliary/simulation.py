"""Selection-bias simulation for early-stage funding.

`random_assignment` and `difference_in_means` are copied without changes from
the course lecture "Potential Outcomes Model" (support.py in
eisenhauerIO/courses-business-decisions, measure-impact/01-potential-outcomes-model).
`simulate_businesses` adapts the lecture's idea of a quality score that drives
both outcomes and treatment selection to businesses with a binary outcome
(the business is still operating or not).
"""

import numpy as np
import pandas as pd


def random_assignment(n, n_treat, rng):
    """Assign treatment to a random subset of units (from course support.py)."""
    d = np.zeros(n, dtype=bool)
    d[rng.choice(n, n_treat, replace=False)] = True
    return d


def difference_in_means(y1, y0, d):
    """Naive estimate from the outcomes an assignment reveals (from course support.py)."""
    y = np.where(d, y1, y0)
    return y[d].mean() - y[~d].mean()


def simulate_businesses(n, rng, gap_closed=0.6, screening_noise=0.5):
    """Simulate businesses with binary potential outcomes.

    Each business has an underlying quality. Without funding, it survives with
    probability p0, which rises with quality. Funding closes a fixed share
    (`gap_closed`) of the gap between p0 and certain survival, so
    p1 = p0 + gap_closed * (1 - p0). The expected effect of funding,
    p1 - p0, is therefore largest for low-quality businesses.

    One uniform draw per business generates both potential outcomes, so
    Y1 >= Y0 for every business and each individual effect is 0 or 1.

    Parameters
    ----------
    n : int
        Number of businesses.
    rng : numpy.random.Generator
        Random number generator.
    gap_closed : float, optional
        Share of the gap to certain survival that funding closes.
    screening_noise : float, optional
        Standard deviation of the noise in the screening score.

    Returns
    -------
    pandas.DataFrame
        Columns ``quality``, ``screening_score``, ``p0``, ``p1``, ``Y0``, ``Y1``.
    """
    quality = rng.normal(0, 1, n)
    p0 = 1 / (1 + np.exp(-(0.3 + 1.2 * quality)))
    p1 = p0 + gap_closed * (1 - p0)

    u = rng.uniform(0, 1, n)
    y0 = (u < p0).astype(int)
    y1 = (u < p1).astype(int)

    # Investors do not see quality directly, only a noisy score (e.g. a pitch).
    screening_score = quality + rng.normal(0, screening_noise, n)

    return pd.DataFrame(
        {
            "quality": quality,
            "screening_score": screening_score,
            "p0": p0,
            "p1": p1,
            "Y0": y0,
            "Y1": y1,
        }
    )


def select_top(score, n_treat):
    """Fund the `n_treat` units with the highest score ("picking winners")."""
    score = np.asarray(score)
    d = np.zeros(len(score), dtype=bool)
    d[np.argsort(score)[-n_treat:]] = True
    return d
