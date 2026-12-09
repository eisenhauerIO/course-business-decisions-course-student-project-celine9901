"""Build the analysis sample from the original McKenzie (2017) data files.

Every step follows `MainAnalysis_AERreplication.do` from the official
replication package (openICPSR 113101). Line numbers in the comments refer
to that file.
"""

import numpy as np
import pandas as pd

BASELINE_COLUMNS = [
    "uid",
    "group",
    "experimentalsample",
    "assigntreat",
    "existing",
    "region",
    "sex",
    "age",
    "marital_status",
    "university",
    "have_internet",
    "totalmark",
    "totalmarks",
    "fa_totalawardpaid",
]
ROUND3_COLUMNS = [
    "uid",
    "t_sc",
    "t_operate",
    "t_a3",
    "t_ef3_1",
    "t_ef3_2",
    "t_ef3_5",
    "t_a4",
]


def load_raw_data(data_dir):
    """Merge baseline, third follow-up and extra variables on `uid` (lines 17-26)."""
    baseline = pd.read_stata(
        f"{data_dir}/BaselineandFirstFollowup.dta", convert_categoricals=False
    )[BASELINE_COLUMNS]
    round3 = pd.read_stata(f"{data_dir}/ThirdFollowup.dta", convert_categoricals=False)[
        ROUND3_COLUMNS
    ]
    extra = pd.read_stata(
        f"{data_dir}/ExtraVarsNeeded.dta", convert_categoricals=False
    )[["uid", "actualtreat"]]
    return baseline.merge(round3, on="uid", how="outer").merge(
        extra, on="uid", how="left"
    )


def construct_operates_firm(df):
    """Operates a firm at the third follow-up (lines 291-296).

    The main survey question is used first. If it is missing, answers from
    shorter follow-up questions fill the gap.
    """
    operates = pd.Series(np.nan, index=df.index)
    operates[df["t_sc"].notna()] = (df["t_sc"] == 1).astype(float)
    operates[operates.isna() & (df["t_operate"] == 1)] = 1
    operates[operates.isna() & (df["t_operate"] == 2)] = 0
    operates[operates.isna() & (df["t_a3"] == 1)] = 1
    operates[operates.isna() & (df["t_a3"] == 2)] = 0
    return operates


def construct_total_employment(df, operates):
    """Total workers including the owner at the third follow-up (lines 1016-1036, 1183-1186)."""
    wage_workers = df["t_ef3_1"].where(~df["t_ef3_1"].isin([998, 999]))
    wage_workers[operates == 0] = 0

    casual_workers = df["t_ef3_2"].copy()
    casual_workers[casual_workers == 999] = 0
    casual_workers[operates == 0] = 0

    total = operates + wage_workers + casual_workers
    total[operates == 0] = 0
    fill = total.isna() & (df["t_ef3_5"] < 998) & (operates == 1)
    total[fill] = df.loc[fill, "t_ef3_5"] + 1
    fill = total.isna() & (df["t_a4"] < 998)
    total[fill] = df.loc[fill, "t_a4"]
    return total


def build_analysis_sample(data_dir):
    """Return the experimental sample with outcomes, strata and covariates.

    Columns created here:
    - ``operates_firm``: 1 if the applicant operates a business (Table 2 outcome)
    - ``ten_plus_workers``: 1 if the business has 10+ workers (Table 3 outcome)
    - ``strata``: randomization strata = region x existing x gender (line 311)
    - ``female``, ``married``: rebuilt as in lines 157-160
    """
    df = load_raw_data(data_dir)

    df["operates_firm"] = construct_operates_firm(df)
    total_employment = construct_total_employment(df, df["operates_firm"])
    df["total_employment"] = total_employment
    df["ten_plus_workers"] = (total_employment >= 10).astype(float)
    df.loc[total_employment.isna(), "ten_plus_workers"] = np.nan

    # Lines 157-160: the original file drops `female` and rebuilds it from `sex`.
    df["female"] = (df["sex"] == "Female").astype(int)
    df["married"] = (df["marital_status"] == 1).astype(float)
    df.loc[df["marital_status"].isna(), "married"] = np.nan

    # Line 311: egen strata=group(region existing female)
    df["strata"] = df.groupby(["region", "existing", "female"]).ngroup()

    experimental = df[df["experimentalsample"] == 1].copy()
    experimental["firm_type"] = np.where(
        experimental["existing"] == 1, "existing", "new"
    )
    return experimental.reset_index(drop=True)
