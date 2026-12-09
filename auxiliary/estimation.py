"""Intent-to-treat regressions that mirror the Stata specification.

Stata (MainAnalysis_AERreplication.do, lines 339 and 1436):
    areg y assigntreat if <sample>, a(strata) robust

Python equivalent:
    smf.ols("y ~ assigntreat + C(strata)").fit(cov_type="HC1")

Absorbing the strata (`areg`) and adding strata dummies give the same
coefficient. Stata's `robust` option and statsmodels' `HC1` apply the same
small-sample correction, so the standard errors match too.
"""

import numpy as np
import statsmodels.formula.api as smf
from scipy import stats


def estimate_itt(df, outcome, firm_type):
    """ITT effect of being assigned to win the competition.

    Parameters
    ----------
    df : pandas.DataFrame
        Experimental sample from `build_analysis_sample`.
    outcome : str
        Outcome column, e.g. ``"operates_firm"``.
    firm_type : str
        ``"new"`` or ``"existing"``.

    Returns
    -------
    dict
        Coefficient, robust standard error, 95% confidence interval, p-value,
        control-group mean and number of observations.
    """
    sample = df[(df["firm_type"] == firm_type) & df[outcome].notna()]
    model = smf.ols(f"{outcome} ~ assigntreat + C(strata)", data=sample)
    result = model.fit(cov_type="HC1")
    ci_low, ci_high = result.conf_int().loc["assigntreat"]
    return {
        "group": firm_type,
        "outcome": outcome,
        "itt": result.params["assigntreat"],
        "se": result.bse["assigntreat"],
        "ci_low": ci_low,
        "ci_high": ci_high,
        "p_value": result.pvalues["assigntreat"],
        "control_mean": sample.loc[sample["assigntreat"] == 0, outcome].mean(),
        "n": int(result.nobs),
    }


def compare_groups(estimates, outcome):
    """Test whether the ITT differs between new and existing entrepreneurs.

    The two effects come from separate random samples, so their estimates are
    independent and the standard error of the difference is
    sqrt(se_new^2 + se_existing^2).
    """
    est = estimates.set_index(["group", "outcome"])
    new = est.loc[("new", outcome)]
    existing = est.loc[("existing", outcome)]
    difference = new["itt"] - existing["itt"]
    se = np.sqrt(new["se"] ** 2 + existing["se"] ** 2)
    z = difference / se
    return {
        "outcome": outcome,
        "difference_new_minus_existing": difference,
        "se": se,
        "ci_low": difference - 1.96 * se,
        "ci_high": difference + 1.96 * se,
        "z": z,
        "p_value": 2 * (1 - stats.norm.cdf(abs(z))),
    }
