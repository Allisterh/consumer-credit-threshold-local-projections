# Credit, Spending, and the Debt-Burden Threshold

> **Status:** in progress. All hypotheses (H1–H3) are tested; the robustness table and final figures are done, and the research note is next.

## Question

Does household credit sustain real consumer spending, and does that support break down once debt-service burdens pass a measurable level? If so, which borrowers reach that limit first?

## Thesis

Credit growth raises real spending in the short run, but the effect weakens and delinquency sensitivity rises beyond a debt-service threshold. Because borrower groups cross that threshold at different times, aggregate measures understate household fragility.

## Hypotheses

| | Hypothesis | Main test | Status |
| --- | --- | --- | --- |
| H1 | Credit growth raises real spending in the short run, and the effect fades over a measurable horizon | Local projections and a VAR, with a supply instrument | **Refuted on aggregate data** |
| H2 | Past a debt-service threshold, extra credit yields diminishing returns on spending and rising delinquency | Threshold regression on the national debt-service ratio | **Refuted:** no threshold separable from the 2008 crisis |
| H2b | Credit's effect worsens as households get more indebted (added after H2) | State panel: 50 states and DC, 2004–2025, compared within each year | **Supported for delinquency, not for spending** |
| H3 | Stress builds in some borrower groups before others, so aggregates understate fragility (reworded after H2 found no threshold) | Lead-lag tests and parallel analysis by age and neighborhood income | **Partially supported by the pre-set rule, weak in substance** |
| H3b | Delinquency moves more in some groups than others for the same common movement (added after H3) | Lowest- versus highest-income zip codes, compared with the middle | **Supported in percentage points, not in percent terms** |

The tests, kill conditions and robustness checks were fixed in [`spec/main_spec.yaml`](spec/main_spec.yaml) and tagged `spec-frozen` before any hypothesis was estimated. Every later change is logged there as a dated amendment that says whether it was written before the analysis was run. Checks added after seeing a result are labelled post-hoc and cannot change a verdict.

## Findings

### H1: no aggregate effect of credit on spending

Using aggregate US data, there is no significant change in real consumer spending after a credit shock at any horizon up to five years. That holds in both models, on 2006–2026 data and on a longer sample back to 1970, with and without the savings rate. This result is consistent with the mixed US evidence on credit and aggregate spending, and with effects that differ across households and can cancel out when averaged. The aggregate data cannot tell these apart, so H2 and H3 will test the second reading. 

Cumulative change in real spending (100 × log points) after a one-standard-deviation credit shock, with 90% bands:

| | Quarter 1 | Quarter 4 | Quarter 20 |
| --- | --- | --- | --- |
| Local projections, 2006–2026 | 0.29 (0.01 to 0.57) | 0.39 (−0.13 to 0.91) | −0.76 (−1.67 to 0.14) |
| VAR, 2006–2026 | 0.10 (−0.05 to 0.21) | 0.07 (−0.14 to 0.23) | −0.08 (−0.18 to 0.08) |
| Local projections, 1970–2026 | −0.03 (−0.09 to 0.03) | 0.00 (−0.12 to 0.12) | −0.08 (−0.44 to 0.27) |
| VAR, 1970–2026 | −0.05 (−0.12 to 0.03) | 0.06 (−0.08 to 0.23) | 0.10 (−0.06 to 0.25) |

The tests use a 5% level, and no horizon's 95% band excludes zero in either model, which is the pre-set kill condition. The quarter-1 local projection clears zero only at 90% (p = 0.09) and disappears with 2 or 6 lags, or without the pandemic quarters.

What else was checked:

- **Is the shock clean?** Yes. It cannot be predicted from earlier spending, banks' lending standards, or card delinquency (placebo, joint p = 0.89).
- **A causal estimate.** Banks' card lending standards (Senior Loan Officer Survey) were the planned instrument for credit supply. They track credit growth on their own, but add almost nothing once credit growth's own recent past is controlled for (first-stage F below 1 at every lag). No reliable causal estimate is possible with them. Under the pre-set rule the recursive estimates above are the main result.
- **Savings rate.** Adding it to the model changes nothing. An exploratory test found larger responses at quarters 2–4 when the previous quarter's savings rate was below its median (p = 0.04 at quarter 2), but the sign reverses at quarters 8–12. It also does not survive a correction for testing several horizons, so it is reported as suggestive only.
- **Unit roots.** Spending, income, prices and credit are I(1) with no evidence of cointegration, so the models use growth rates ([`docs/DATA_NOTES.md`](docs/DATA_NOTES.md)). 

Tables: `outputs/tables/h1_*.csv`.

### H2: no national debt-service threshold

The pre-registered test finds no threshold in the national debt-service ratio, for delinquency (bootstrap p = 0.43) or spending (p = 0.56). The splits that appear in the robustness checks each isolate an episode, the 2005–2009 run-up and crisis or the 2009–2013 deleveraging, rather than a burden level, and most point the opposite way to H2. In national data, high debt service and the crisis are the same quarters, so a national test can't tell them apart. The regime-split projections planned as H2's second step were skipped, as recorded in the spec, because the threshold they needed was rejected.

### H2b: across states, the same borrowing is riskier where debt is higher

H2b compares states in the same year, removing the national cycle and the crisis. Across 50 states and D.C. from 2004 to 2025, states where households owe more relative to their income have a larger rise in delinquency when credit grows. The effect grows steadily with debt. Above a debt-to-income level of about 1.15, the same credit growth goes with more than twice the rise in delinquency. That level is the highest the test could choose, so it is a rough marker, not a precise tipping point. Credit's support for spending, on the other hand, does not change with debt. In stretched states, borrowing still lifts spending. Its cost shows up later in missed payments. A check run afterwards finds the link is stronger still in the following year. 

![Chart of the change in delinquency that goes with 10% credit growth, by state debt-to-income. It rises steadily with debt, and is 0.32 points below a debt-to-income level of 1.15 and 0.76 points above it.](outputs/figures/fig8_credit_effect_by_debt.png)

| State panel, state and year fixed effects, errors clustered by state | Estimate | p |
| --- | --- | --- |
| Delinquency: change in credit's effect per unit of debt-to-income | 0.092 | < 0.001 |
| Delinquency: threshold in debt-to-income (bootstrap) | 1.15 | < 0.001 |
| Delinquency: credit's effect below vs above the threshold | 0.032 vs 0.076 | < 0.001 |
| Spending: change in credit's effect per unit of debt-to-income | 0.017 | 0.61 |

The rules, written into the spec before the panel was estimated, required p ≤ 0.025 for the interaction or p ≤ 0.05 for the threshold in the delinquency equation.

Checks run after the main result was seen, so labelled post-hoc. The delinquency interaction stays significant in every one:

| Check | Interaction | p |
| --- | --- | --- |
| Without 2007–2012 | 0.058 | 0.006 |
| Without CA, NV, AZ, FL (the housing-boom states) | 0.060 | < 0.001 |
| Without HI and UT (most often above the threshold) | 0.097 | < 0.001 |
| Next year's delinquency instead of this year's | 0.215 | < 0.001 |
| Controlling for state house price growth | 0.080 | < 0.001 |
| … and letting credit's effect vary with house prices | 0.082 | < 0.001 |

Rise in delinquency that goes with 10% credit growth, in percentage points (post-hoc; p-values in brackets):

| Debt-to-income | Same 12 months | Next 12 months | Next 12 months, without 2007–2012 |
| --- | --- | --- | --- |
| 0.70 | 0.15 (0.16) | 0.22 (0.17) | 0.25 (0.06) |
| 0.92 (average) | 0.36 (0.001) | 0.70 (< 0.001) | 0.48 (< 0.001) |
| 1.15 (threshold) | 0.57 (< 0.001) | 1.19 (< 0.001) | 0.72 (< 0.001) |
| 1.40 | 0.79 (< 0.001) | 1.73 (< 0.001) | 0.98 (< 0.001) |

"Same 12 months" runs from one fourth quarter to the next for both credit and delinquency, so it cannot show which came first. "Next 12 months" is the change in delinquency over the year after that.

These are associations: credit growth is not instrumented. The threshold mixes two "per capita" bases (NY Fed balances per consumer with a credit file, BEA income per resident), so 1.15 ranks states rather than measuring a literal debt-to-income ratio. Nationally, the same interaction with the debt-service ratio does not survive detrending ([`docs/DATA_NOTES.md`](docs/DATA_NOTES.md)).

Tables: `outputs/tables/h2_*.csv`, `outputs/tables/h2b_*.csv`.

### H3: borrower groups mostly move together

H3 assesses whether credit card delinquency rises in some age or income groups before others. By the pre-set rule, it is partially supported, but the evidence is weak. Three of ten groups pass the lead test, and the three aren't convincing. The larger pattern is that groups move together. One common pattern accounts for 66% of the variation across age groups and 95% across income groups, and nothing beyond it exceeds noise. 

| Groups passing the lead test (Holm-adjusted p ≤ 0.05) | p, main test (first differences) | p, robustness (levels) | Why it is weak |
| --- | --- | --- | --- |
| Ages 30–39 | 0.007 | 0.013 | The direction flips in levels |
| Income quartile 3 | 0.036 | 0.073 | Not significant in levels |
| Income quartile 4 (highest) | < 0.001 | 1.00 | Wrong sign: its increases are followed by decreases elsewhere |

The rule did not require a lead to be positive, which it should have. The verdict stands as the rule gives it, but the quartile 4 result is not evidence of an early warning. Auto loans, credit cards, mortgages and home equity lines were tested the same way as a secondary check, and none leads the others.

### H3b: the income gap widens in points, not in percent

H3b looks at the size of changes in delinquency instead of timing. When card delinquency in middle-income zip codes rises by one percentage point, it rises by about 1.28 points in the lowest-income quarter of zip codes and 0.66 in the highest. The gap widens when delinquency rises everywhere, and the average understates the rise in low-income areas. A check run afterwards shows that this reflects a higher starting point: average delinquency is 7.9% in the lowest-income areas and 3.4% in the highest. Percentage-wise, the difference between them is not significant. Low-income areas carry more delinquency at all times, but there is no evidence that they are more sensitive in proportion. 

![Two charts of credit card delinquency by zip-code income, 2016 to 2026. The gap between the lowest- and highest-income areas ranges from 2.8 to 6.3 points, while the lowest-income rate stays between about 2.1 and 2.8 times the highest-income rate.](outputs/figures/fig9_income_gap.png)

| Response to the same movement in the reference groups | Lower-income or younger | Higher-income or older | Difference | p |
| --- | --- | --- | --- | --- |
| Lowest vs highest income quartile, points (main) | 1.28 | 0.66 | 0.62 | < 0.001 |
| Lowest vs highest income quartile, percent (post-hoc) | 0.85 | 1.04 | −0.19 | 0.16 |
| Ages 18–29 vs 60–69, points | 0.72 | 0.55 | 0.17 | 0.34 |
| Ages 18–29 vs 60–69, percent (post-hoc) | 0.57 | 0.77 | −0.20 | 0.23 |

The reference groups are income quartiles 2 and 3, and ages 30–59. The H3b rule was written before the test was run but committed to this repository afterwards, so the commit history cannot confirm the order.

Tables: `outputs/tables/h3_*.csv`, `outputs/tables/h3b_*.csv`.

### Robustness

All the checks are in the table below, though none can change a verdict. H2b's delinquency result is the most stable, holding in all six state-panel checks, though not in detrended national data. H1's null holds in most checks, but not all. H2's finding of no threshold is less settled than its main test suggests, as half of the delinquency checks do find one. They disagree on where it is and usually on its direction, so they don't point to one burden level. H3's leads don't survive the switch to levels. 

The checks that disagree most:

- **H1, before and after 2015.** Credit shocks before 2015 are followed by higher spending one quarter later (0.62, p = 0.002), and shocks from 2015 on are not (−0.01). The gap is significant in quarters 1–4. The earlier period is only 34 quarters and includes the financial crisis, and the full model ending in 2019 shows no such response (−0.02 in quarter 1).
- **H1, total credit.** With total instead of revolving credit, the local projections show a positive response in quarters 4 and 5 (0.53 and 0.49, p = 0.048 and 0.035). The VAR does not.
- **H2, delinquency.** Eight of 16 checks find a threshold at the 10% level. Six have the opposite sign to H2. The two with the expected sign use loans 30+ days late (threshold 15.04) and six lags of the outcome (12.94). In the 30+ check, every quarter above the threshold falls in 2005–2009, the same run-up and crisis that limits the main test.

With this many tests, a few would disagree by chance alone, and many share the same data, so they are not independent evidence.

<details>
<summary><b>Full table: all 61 checks</b></summary>

| Hypothesis | Check | When it was set | Result | Versus the main result |
| --- | --- | --- | --- | --- |
| H1 | Without the pandemic quarters | Pre-registered | LP Q4: −0.08, VAR Q4: −0.06. Significant quarters: LP none (estimable to Q15); VAR none | Same |
| H1 | Sample ends in 2019 | Pre-registered | VAR Q4: −0.19. Significant quarters: LP none (estimable to Q3); VAR none | Same |
| H1 | Credit ordered before spending | Pre-registered | LP Q4: 0.39, VAR Q4: 0.13. Significant quarters: LP none; VAR none | Same |
| H1 | Consumer debt-service ratio | Pre-registered | LP Q4: 0.57, VAR Q4: 0.01. Significant quarters: LP none; VAR none | Same |
| H1 | Durables spending | Pre-registered | LP Q4: 0.35, VAR Q4: −0.28. Significant quarters: LP Q17 (+); VAR none | **Differs** |
| H1 | Total instead of revolving credit | Pre-registered | LP Q4: 0.53, VAR Q4: 0.08. Significant quarters: LP Q4 (+), Q5 (+); VAR none | **Differs** |
| H1 | 2 lags | Pre-registered | LP Q4: 0.28, VAR Q4: −0.03. Significant quarters: LP none; VAR none | Same |
| H1 | 6 lags | Pre-registered | LP Q4: 0.24, VAR Q4: 0.05. Significant quarters: LP none (estimable to Q13); VAR none | Same |
| H1 | Shocks before versus from 2015 | Pre-registered | Smallest p for a difference (Q1–Q4, Q20) is < 0.001, at Q1 (0.62 before, −0.01 after) | **Differs** |
| H1 | Sample from 1970, no debt-service ratio | Amendment | LP Q4: 0.00, VAR Q4: 0.06. Significant quarters: LP none; VAR none | Same |
| H1 | Savings rate added | Amendment | LP Q4: 0.33, VAR Q4: 0.04. Significant quarters: LP none; VAR none | Same |
| H1 | Low versus high savings rate (exploratory) | Amendment | Largest gap in Q1–Q4 is at Q2: 0.54 (p = 0.036, 0.14 after correcting for four horizons) | Same |
| H1 | Lending standards as an instrument | Pre-registered | Largest first-stage F is 0.92, against a usual minimum of 10 | **Not informative** |
| H1 | Placebo: earlier data predict the shock | Amendment | Joint p = 0.89 | Passes |
| H2, delinquency | Detrended burden | Pre-registered | Threshold −0.50, bootstrap p = 0.038; difference in credit's effect −0.084 (p = 0.013) | **Differs: opposite sign** |
| H2, delinquency | Without 2007Q4–2012Q4 | Pre-registered | Difference in credit's effect 0.027 (p = 0.54) | Same |
| H2, delinquency | 10% trimming | Pre-registered | Threshold 15.25, bootstrap p = 0.009; difference in credit's effect −0.047 (p = 0.098) | **Differs: opposite sign** |
| H2, delinquency | 20% trimming | Pre-registered | Threshold 14.90, bootstrap p = 0.66; difference in credit's effect −0.012 (p = 0.69) | Same |
| H2, delinquency | Detrended burden, burn-in 8 | Amendment | Threshold −0.50, bootstrap p = 0.18; difference in credit's effect −0.073 (p = 0.035) | Same |
| H2, delinquency | Detrended burden, burn-in 16 | Amendment | Threshold −0.38, bootstrap p = 0.002; difference in credit's effect −0.091 (p = 0.008) | **Differs: opposite sign** |
| H2, delinquency | Without the pandemic quarters | Pre-registered | Threshold 15.14, bootstrap p = 0.49; difference in credit's effect 0.036 (p = 0.53) | Same |
| H2, delinquency | Sample ends in 2019 | Pre-registered | Threshold 15.25, bootstrap p = 0.032; difference in credit's effect −0.049 (p = 0.15) | **Differs: opposite sign** |
| H2, delinquency | Consumer debt-service ratio | Pre-registered | Threshold 6.79, bootstrap p = 0.13; difference in credit's effect −0.041 (p = 0.10) | Same |
| H2, delinquency | Total instead of revolving credit | Pre-registered | Threshold 15.03, bootstrap p = 0.42; difference in credit's effect 0.077 (p = 0.26) | Same |
| H2, delinquency | 2 lags of the outcome | Pre-registered | Threshold 15.03, bootstrap p = 0.47; difference in credit's effect 0.029 (p = 0.55) | Same |
| H2, delinquency | 6 lags of the outcome | Pre-registered | Threshold 12.94, bootstrap p = 0.030; difference in credit's effect 0.080 (p = 0.012) | **Differs: expected sign** |
| H2, delinquency | Before 2015 only | Pre-registered | Threshold 15.25, bootstrap p = 0.059; difference in credit's effect −0.050 (p = 0.15) | **Differs: opposite sign** |
| H2, delinquency | From 2015 only | Pre-registered | Threshold 11.11, bootstrap p = 0.034; difference in credit's effect −0.032 (p = 0.022) | **Differs: opposite sign** |
| H2, delinquency | 30+ days late instead of 90+ | Pre-registered | Threshold 15.04, bootstrap p = 0.024; difference in credit's effect 0.087 (p = 0.016) | **Differs: expected sign** |
| H2, delinquency | Split at the median burden | Pre-registered | Difference in credit's effect 0.021 (p = 0.34) | Same |
| H2, spending | Detrended burden | Pre-registered | Threshold 0.89, bootstrap p = 0.069; difference in credit's effect 0.325 (p = 0.015) | **Differs: opposite sign** |
| H2, spending | Without 2007Q4–2012Q4 | Pre-registered | Difference in credit's effect −0.126 (p = 0.23) | Same |
| H2, spending | 10% trimming | Pre-registered | Threshold 10.57, bootstrap p = 0.45; difference in credit's effect −0.616 (p = 0.18) | Same |
| H2, spending | 20% trimming | Pre-registered | Threshold 13.58, bootstrap p = 0.41; difference in credit's effect −0.162 (p = 0.038) | Same |
| H2, spending | Detrended burden, burn-in 8 | Amendment | Threshold 0.89, bootstrap p = 0.061; difference in credit's effect 0.323 (p = 0.016) | **Differs: opposite sign** |
| H2, spending | Detrended burden, burn-in 16 | Amendment | Threshold 0.89, bootstrap p = 0.094; difference in credit's effect 0.335 (p = 0.022) | **Differs: opposite sign** |
| H2, spending | Without the pandemic quarters | Pre-registered | Threshold 11.65, bootstrap p = 0.42; difference in credit's effect 0.099 (p = 0.18) | Same |
| H2, spending | Sample ends in 2019 | Pre-registered | Threshold 13.58, bootstrap p = 0.48; difference in credit's effect −0.154 (p = 0.002) | Same |
| H2, spending | Consumer debt-service ratio | Pre-registered | Threshold 6.01, bootstrap p = 0.51; difference in credit's effect −0.162 (p = 0.038) | Same |
| H2, spending | Total instead of revolving credit | Pre-registered | Threshold 11.65, bootstrap p = 0.36; difference in credit's effect −0.131 (p = 0.28) | Same |
| H2, spending | 2 lags of the outcome | Pre-registered | Threshold 13.58, bootstrap p = 0.55; difference in credit's effect −0.158 (p = 0.039) | Same |
| H2, spending | 6 lags of the outcome | Pre-registered | Threshold 11.65, bootstrap p = 0.007; difference in credit's effect 0.065 (p = 0.33) | **Differs: opposite sign** |
| H2, spending | Before 2015 only | Pre-registered | Threshold 13.58, bootstrap p = 0.38; difference in credit's effect −0.176 (p = 0.011) | Same |
| H2, spending | From 2015 only | Pre-registered | Threshold 11.23, bootstrap p = 0.15; difference in credit's effect 0.536 (p = 0.003) | Same |
| H2, spending | Durables spending | Pre-registered | Threshold 14.07, bootstrap p = 0.26; difference in credit's effect −0.295 (p = 0.59) | Same |
| H2, spending | Split at the median burden | Pre-registered | Difference in credit's effect −0.115 (p = 0.27) | Same |
| H2b, delinquency | National data, debt-service ratio | Pre-registered | Interaction at Q4 0.101 (p < 0.001) | Same |
| H2b, spending | National data, debt-service ratio | Pre-registered | Interaction at Q4 0.238 (p = 0.001) | Same |
| H2b, delinquency | National data, detrended ratio | Pre-registered | Interaction at Q4 −0.067 (p = 0.21) | **Differs: does not hold** |
| H2b, spending | National data, detrended ratio | Pre-registered | Interaction at Q4 0.169 (p = 0.22) | Same |
| H2b, delinquency | Without 2007–2012 | Post-hoc | Interaction 0.058 (p = 0.006) | Same |
| H2b, delinquency | Without CA, NV, AZ, FL | Post-hoc | Interaction 0.060 (p < 0.001) | Same |
| H2b, delinquency | Without HI, UT | Post-hoc | Interaction 0.097 (p < 0.001) | Same |
| H2b, delinquency | Next year's delinquency | Post-hoc | Interaction 0.215 (p < 0.001) | Same |
| H2b, delinquency | Controlling for house price growth | Post-hoc | Interaction 0.080 (p < 0.001) | Same |
| H2b, delinquency | House price growth and its interaction with credit | Post-hoc | Interaction 0.082 (p < 0.001) | Same |
| H3 | Levels instead of first differences | Pre-registered | Leading groups: 30–39 (−). No second common pattern | **0 of 3 main leads kept with the same sign** |
| H3 | Loan types instead of borrower groups | Pre-registered | No type leads (smallest p = 0.17) | Same |
| H3b | Lowest vs highest income, in percent | Post-hoc | 0.85 vs 1.04, difference −0.19 (p = 0.16) | **Differs: no significant gap** |
| H3b | Ages 18–29 vs 60–69, in percent | Post-hoc | 0.57 vs 0.77, difference −0.20 (p = 0.23) | **Differs: no significant gap** |
| H3b | Ages 18–29 vs 60–69, in points | Amendment | 0.72 vs 0.55, difference 0.17 (p = 0.34) | **Differs: no significant gap** |

</details>

"Same" and "Differs" are assigned by fixed rules in `src/models/robustness.py`. For H1, "Differs" means any quarter's 95% band excludes zero in either model; Q4 is the cumulative response after four quarters. For H2, it means a threshold with bootstrap p ≤ 0.10. Pre-registered checks were named in the frozen spec; the details of those run last were fixed in the amendment of 2026-12-28, before they were run. Local projections are read only where at least 10 degrees of freedom remain. The debt recursion planned as an H2 cross-check was not run, because it needs the threshold that H2 did not find.

Tables: `outputs/tables/robustness*.csv`.

## Reproduce

Requires Python 3.11+ and a free [FRED API key](https://fred.stlouisfed.org/docs/api/api_key.html).

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt         # exact versions used: requirements.lock
cp .env.example .env                    # then add your FRED API key
make test                               # check the setup
make data                               # download and clean (writes data/raw/MANIFEST.json)
make diagnostics                        # unit-root and cointegration tests
make h1                                 # every H1 estimate and check above
make h2                                 # national threshold test
python -m src.fetch --source states     # state data for H2b (also part of make data)
python -m src.clean.states
python -m src.models.h2b                # national interaction, state panel, post-hoc checks
make h3                                 # lead tests and parallel analysis by group
python -m src.models.h3 --h3b           # size test by income and age, with the post-hoc percent check
make robustness                         # remaining checks and the combined table (after the models above)
make figures                            # descriptive charts and the two result charts
```

Run `make help` to list every target. Downloads are tied to the date in `data/raw/MANIFEST.json`; FRED and the NY Fed revise past data, so a later download can move the numbers slightly.

## Repository layout

```
├── Makefile              # pipeline entry point
├── spec/main_spec.yaml   # main specification, frozen before estimation; amendments logged
├── config/sources.yaml   # every data series and where it comes from
├── data/raw/             # downloads, never edited by hand
├── data/processed/       # cleaned analysis data
├── src/
│   ├── fetch/            # FRED, NY Fed quarterly report, NY Fed income file
│   ├── clean/            # quarterly aggregation, deflating, NY Fed tables, data checks
│   ├── models/           # diagnostics, local projections, VAR, IV, threshold, state panel, group tests
│   └── figures/
├── docs/DATA_NOTES.md    # every cleaning choice and known data limit
├── tests/                # unit tests on simulated data with known answers, and data checks
├── note/                 # research note and theory note (Quarto)
└── outputs/              # figures and tables
```

## Data

FRED (BEA, Federal Reserve Board, BLS series), the New York Fed's *Quarterly Report on Household Debt and Credit*, and the New York Fed's chart data on credit card delinquency by zip-code income quartile. Every cleaning choice, series treatment and known limitation is documented in [`docs/DATA_NOTES.md`](docs/DATA_NOTES.md).

## Limits

There is no public quarterly spending data by age or income group, so H1 and H2 are aggregate, and H3 tests group delinquency rather than group spending. The debt-service ratio starts in 2005, so the financial crisis dominates the H2 sample. State data are annual and come as debt-to-income rather than debt service; H2b uses them to compare states within each year.

The group results cover credit cards only, because no usable public series tracks auto loan delinquency by income. Income data start in 2016, so they span 43 quarters and roughly one credit cycle, including the pandemic. They describe zip codes, not households. All the New York Fed delinquency flows are four-quarter moving sums, which blurs timing and makes short leads hard to detect.

## Future work

Instrumenting state credit growth; Bayesian VAR; long-history threshold on the Fed's older debt-service series (1980–2024); delinquency-at-risk quantile models; broader income data.

## Background

This project tests and extends the argument in [my article on household debt](https://www.ibisworld.com/blog/record-debt-levels-for-americans/1/1126/).
