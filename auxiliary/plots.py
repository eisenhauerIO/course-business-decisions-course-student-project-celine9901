"""The four figures used in the notebook."""

import matplotlib.pyplot as plt
import numpy as np

NEW_COLOR = "#257de0"
EXISTING_COLOR = "#f47230"
NEUTRAL_COLOR = "#8c8c8c"
TEXT_COLOR = "#191919"
GROUP_COLORS = {"new": NEW_COLOR, "existing": EXISTING_COLOR}
GROUP_LABELS = {"new": "New entrepreneurs", "existing": "Existing entrepreneurs"}
OUTCOME_LABELS = {
    "operates_firm": "Operates a business",
    "ten_plus_workers": "Has 10+ workers",
}


def _style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#e6e6e6", linewidth=0.8)
    ax.set_axisbelow(True)


def plot_selection_bias(random_estimates, naive_estimate, true_ate, true_att):
    """Figure 1: naive (selected) vs randomized estimates against the true effects."""
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.hist(
        random_estimates * 100,
        bins=30,
        color=NEW_COLOR,
        alpha=0.6,
        edgecolor="white",
        label="Random assignment (1,000 draws)",
    )
    ax.axvline(true_ate * 100, color=TEXT_COLOR, linestyle="--", linewidth=2)
    ax.axvline(true_att * 100, color=NEUTRAL_COLOR, linestyle=":", linewidth=2)
    ax.axvline(naive_estimate * 100, color=EXISTING_COLOR, linewidth=3)
    top = ax.get_ylim()[1]
    ax.text(true_ate * 100, top * 0.97, f" True ATE\n {true_ate:.1%}", va="top")
    ax.text(
        true_att * 100,
        top * 0.97,
        f" True ATT\n (funded firms)\n {true_att:.1%}",
        va="top",
        ha="left",
    )
    ax.text(
        naive_estimate * 100,
        top * 0.97,
        f"Naive estimate \n(fund top 30%) \n{naive_estimate:.1%} ",
        va="top",
        ha="right",
    )
    ax.set_xlabel("Estimated effect of funding on survival (percentage points)")
    ax.set_ylabel("Number of simulated experiments")
    ax.set_title("Figure 1. Picking winners biases the naive comparison (simulated)")
    ax.legend(loc="center", bbox_to_anchor=(0.75, 0.55), frameon=False)
    _style(ax)
    fig.tight_layout()
    return fig


def plot_baseline_vs_impact(estimates):
    """Figure 2: control-group mean (prospects) vs ITT (impact of funding)."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), sharey=False)
    groups = ["new", "existing"]
    x = np.arange(len(groups))
    width = 0.38
    for ax, outcome in zip(axes, OUTCOME_LABELS):
        rows = estimates.set_index(["outcome", "group"]).loc[outcome].loc[groups]
        bars1 = ax.bar(
            x - width / 2,
            rows["control_mean"] * 100,
            width,
            color=NEUTRAL_COLOR,
            label="Without funding (control-group mean)",
        )
        bars2 = ax.bar(
            x + width / 2,
            rows["itt"] * 100,
            width,
            color=[GROUP_COLORS[g] for g in groups],
            label="Added by funding (ITT estimate)",
        )
        ax.bar_label(bars1, fmt="%.1f", padding=2, fontsize=9)
        ax.bar_label(bars2, fmt="%.1f", padding=2, fontsize=9)
        ax.set_xticks(x, [GROUP_LABELS[g] for g in groups])
        ax.set_title(OUTCOME_LABELS[outcome])
        ax.set_ylabel("Percent / percentage points")
        ax.set_ylim(0, ax.get_ylim()[1] * 1.3)
        _style(ax)
    axes[0].legend(frameon=False, loc="upper left", fontsize=9)
    fig.suptitle(
        "Figure 2. Better prospects (gray) do not mean a bigger response to funding (color)"
    )
    fig.tight_layout()
    return fig


def plot_treatment_effects(estimates):
    """Figure 3: ITT estimates with 95% confidence intervals."""
    fig, ax = plt.subplots(figsize=(8, 4.5))
    offsets = {"new": -0.12, "existing": 0.12}
    for i, outcome in enumerate(OUTCOME_LABELS):
        for group, offset in offsets.items():
            row = estimates.set_index(["outcome", "group"]).loc[(outcome, group)]
            ax.errorbar(
                i + offset,
                row["itt"] * 100,
                yerr=[
                    [(row["itt"] - row["ci_low"]) * 100],
                    [(row["ci_high"] - row["itt"]) * 100],
                ],
                fmt="o",
                markersize=8,
                capsize=4,
                linewidth=2,
                color=GROUP_COLORS[group],
                label=GROUP_LABELS[group] if i == 0 else None,
            )
            ax.annotate(
                f"{row['itt'] * 100:.1f}",
                (i + offset, row["itt"] * 100),
                xytext=(8, 0),
                textcoords="offset points",
                va="center",
                fontsize=9,
            )
    ax.axhline(0, color=TEXT_COLOR, linewidth=0.8)
    ax.set_xticks(range(len(OUTCOME_LABELS)), OUTCOME_LABELS.values())
    ax.set_xlim(-0.5, len(OUTCOME_LABELS) - 0.5)
    ax.set_ylabel("ITT effect (percentage points)")
    ax.set_title("Figure 3. Replicated treatment effects with 95% confidence intervals")
    ax.legend(frameon=False)
    _style(ax)
    fig.tight_layout()
    return fig


def plot_allocation(draws, strategies):
    """Figure 4: additional outcomes per budget with 95% uncertainty intervals."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    colors = [NEW_COLOR, NEUTRAL_COLOR, EXISTING_COLOR]
    for ax, outcome in zip(axes, OUTCOME_LABELS):
        subset = draws[draws["outcome"] == outcome]
        means, lows, highs = [], [], []
        for strategy in strategies:
            values = subset.loc[subset["strategy"] == strategy, "incremental"]
            means.append(values.mean())
            lows.append(values.quantile(0.025))
            highs.append(values.quantile(0.975))
        means, lows, highs = map(np.array, (means, lows, highs))
        x = np.arange(len(strategies))
        bars = ax.bar(x, means, color=colors, width=0.6)
        ax.errorbar(
            x,
            means,
            yerr=[means - lows, highs - means],
            fmt="none",
            color=TEXT_COLOR,
            capsize=5,
            linewidth=1.5,
        )
        ax.bar_label(bars, fmt="%.1f", label_type="center", color="white")
        ax.set_xticks(x, strategies)
        ax.set_title(OUTCOME_LABELS[outcome])
        ax.set_ylabel("Additional firms per 100 funded")
        _style(ax)
    fig.suptitle(
        "Figure 4. Additional outcomes from a $5M budget (bars: 95% uncertainty interval)"
    )
    fig.tight_layout()
    return fig
