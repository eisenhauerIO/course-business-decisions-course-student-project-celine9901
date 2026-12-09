"""The replication must reproduce McKenzie (2017), Tables 2 and 3, column 3."""

import pytest

from auxiliary.data_prep import build_analysis_sample
from auxiliary.estimation import estimate_itt

# (outcome, firm type): (coefficient, standard error, control mean, N) from the paper
PUBLISHED = {
    ("operates_firm", "new"): (0.373, 0.024, 0.540, 1085),
    ("operates_firm", "existing"): (0.195, 0.031, 0.759, 477),
    ("ten_plus_workers", "new"): (0.229, 0.028, 0.114, 1044),
    ("ten_plus_workers", "existing"): (0.208, 0.040, 0.170, 461),
}


@pytest.fixture(scope="module")
def sample():
    return build_analysis_sample("data")


def test_experimental_sample_size(sample):
    assert len(sample) == 1841
    assert sample["assigntreat"].sum() == 729


@pytest.mark.parametrize("key", list(PUBLISHED))
def test_matches_published_estimates(sample, key):
    outcome, firm_type = key
    coefficient, se, control_mean, n = PUBLISHED[key]
    result = estimate_itt(sample, outcome, firm_type)
    assert round(result["itt"], 3) == coefficient
    assert round(result["se"], 3) == se
    assert round(result["control_mean"], 3) == control_mean
    assert result["n"] == n
