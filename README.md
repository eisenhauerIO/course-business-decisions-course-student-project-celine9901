# Picking Winners or Creating Winners?
### From Causal Evidence to Early-Stage Capital Allocation

ECON 481A (Data Science for Economists), University of Washington, Autumn 2026 · Replication project with an independent extension

This project replicates key results from

> McKenzie, D. (2017). [Identifying and Spurring High-Growth Entrepreneurship: Experimental Evidence from a Business Plan Competition](https://doi.org/10.1257/aer.20151404). *American Economic Review*, 107(8), 2278-2307.

and uses them to ask a capital allocation question: **should a funder with a limited budget back the businesses with the best prospects, or the businesses where money makes the biggest difference?**

In Nigeria's YouWiN! business plan competition, 729 of 1,841 semifinalists were chosen by lottery to receive grants of almost US$50,000 on average. The lottery makes it possible to measure the causal effect of funding separately for people starting a new business and people expanding an existing one.

## Main results

**Replication.** All four target estimates (Table 2 and Table 3, column 3) are reproduced exactly from the original data: coefficient, robust standard error, control-group mean, and sample size, to three decimals.

| Outcome, three years later | New entrepreneurs | Existing entrepreneurs | Difference (p-value) |
|---|---|---|---|
| Operates a business | +37.3 pp (SE 2.4) | +19.5 pp (SE 3.1) | 17.8 pp (p < 0.001) |
| Has 10+ workers | +22.9 pp (SE 2.8) | +20.8 pp (SE 4.0) | 2.1 pp (p = 0.67) |

**Extension.** We compare three ways to spend a hypothetical $5M budget (100 slots at $50,000 each) and find:

- **Prospects and impact rank the groups in opposite order.** Existing entrepreneurs have better outcomes without funding and better total outcomes when funded. New entrepreneurs gain more *because of* the funding, on both outcomes.
- **For business survival**, funding only new entrepreneurs creates about 37 additional operating businesses per $5M, compared with about 20 for funding only existing entrepreneurs. This ranking holds in every simulation draw.
- **For growth to 10+ workers**, the two groups cannot be distinguished statistically. "All new" is best in about two-thirds of the draws, and a 9% cost difference would reverse the ranking. The evidence does not support a confident preference.

![Baseline vs. impact](figures/figure2_baseline_vs_impact.png)

## How the project follows the course decision loop

| Stage | In this project |
|---|---|
| Measure Impact | Potential outcomes, a selection-bias simulation adapted from the course lecture, and ITT estimation using the lottery |
| Evaluate Evidence | Balance, attrition, compliance, confidence intervals, and a formal test of the difference between groups |
| Allocate Resources | Budget allocation across new and existing entrepreneurs with uncertainty and cost sensitivity |
| Build Systems | Raw data → preparation → estimation → evaluation → allocation runs as one reproducible pipeline, tested in GitHub Actions |
| Improve Decisions | What the evidence does and does not justify, and how future funding rounds can keep learning |

## Repository structure

```
project.ipynb            Main notebook: the full analysis, top to bottom
auxiliary/
  data_prep.py           Builds outcomes and strata from the original data (mirrors the Stata do-file)
  estimation.py          ITT regressions (statsmodels) and the test for group differences
  simulation.py          Selection-bias simulation (reuses functions from the course's support.py)
  allocation.py          Capital allocation calculations and uncertainty draws
  plots.py               The four figures
data/                    Original replication data (CC BY 4.0), see data/README.md
figures/                 Figures and the replicated estimates, written by the notebook
tests/                   Unit tests, including a test that the published estimates are reproduced
environment.yml          Conda environment (from the course template)
.github/workflows/       GitHub Actions: ruff lint, unit tests, notebook execution
```

## Reproducing the results

```bash
conda env create -f environment.yml
conda activate projects-student-template
pytest tests/                     # unit tests and replication check
pytest --nbmake project.ipynb     # runs the notebook top to bottom
```

or open `project.ipynb` in Jupyter / VS Code and choose *Run All*. The same steps run automatically in GitHub Actions on every push and pull request.

## Scope and caveats

The study evaluates a government grant program, not venture capital. The results say nothing about investment returns, valuations, or exits. The allocation analysis is an evidence-informed framework for a hypothetical funder, not a proven optimal portfolio. Its assumptions are listed in Section 8 of the notebook.

## Acknowledgements and AI use

- Data and original Stata code: McKenzie (2017) replication package, https://doi.org/10.3886/E113101V1 (data CC BY 4.0, code BSD-3).
- `random_assignment` and `difference_in_means` are copied from the course's potential outcomes lecture (`support.py`, [eisenhauerIO/courses-business-decisions](https://github.com/eisenhauerIO/courses-business-decisions)). The repository setup follows [eisenhauerIO/projects-student-template](https://github.com/eisenhauerIO/projects-student-template).
- AI-assisted coding tools (Claude) were used to help write and check code and text. All results are produced by the code in this repository from the original data.
