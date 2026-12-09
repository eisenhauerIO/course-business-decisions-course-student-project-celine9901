# Data

The three `.dta` files in this folder are copied **unchanged** from the official replication package:

> McKenzie, David. 2017. *Replication data for: Identifying and Spurring High-Growth Entrepreneurship: Experimental Evidence from a Business Plan Competition.* Nashville, TN: American Economic Association [publisher]. Ann Arbor, MI: Inter-university Consortium for Political and Social Research [distributor]. https://doi.org/10.3886/E113101V1

**License.** The package's `LICENSE.txt` states that data are licensed under the [Creative Commons Attribution 4.0 International License](https://creativecommons.org/licenses/by/4.0/) (copyright 2017 American Economic Association), which allows redistribution with attribution. No changes were made to the files; all variable construction happens in `auxiliary/data_prep.py`.

| File | Contents used in this project |
|---|---|
| `BaselineandFirstFollowup.dta` | Lottery assignment (`assigntreat`), experimental sample flag, firm type, region, sex, baseline covariates, grant amounts paid |
| `ThirdFollowup.dta` | Third follow-up survey answers used to build "operates a business" and "has 10+ workers" |
| `ExtraVarsNeeded.dta` | Whether the grant was actually received (`actualtreat`) |

The other files in the replication package (second and fourth follow-ups, website checks, p-values for q-value calculations) are not needed for the results in this project and are not included.

**To download the full package yourself:** sign in at the DOI link above (free openICPSR account) and download the project. The data are also listed in the World Bank Microdata Library, catalog 2329.
