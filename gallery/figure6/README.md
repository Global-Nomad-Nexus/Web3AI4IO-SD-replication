# What could a platform change?

[Figure 6](../current/fig_inquiry_examples.pdf) · [Editable layout](../current/layouts/fig_inquiry_examples.drawio) · [Pilot audit](NOTES.md) · [Data](../../hub/dataset)

The figure takes three steps before evaluating a policy. Date the information, measure what changed, then ask which outcomes a platform could influence. A discovery feed provides a measurable decision. The number of launches that qualify can rise even as the share of opportunities allocated to a few addresses rises.

## Reproduce the figure

From the repository root use Python 3.12 with NumPy 2.3.5, PyMuPDF 1.26.6 and ReportLab 4.4.10. The figure uses the repository's bundled fonts and rendering modules. No wallet, credential or network connection is needed for the following commands.

```bash
python3 gallery/figure6/build.py /tmp/web3ai4io-fig6
python3 gallery/figure6/frontier.py
python3 gallery/figure6/continuation.py
python3 gallery/figure6/check_scores.py
```

The first command writes the plate, panels, layouts and calculated summaries. This script supersedes the Figure 6 layout in the earlier notebook. Its original cohort split remains available as a separate classroom exercise. The aggregate files here contain no address list or individual trade history.

| Panel | What to inspect | What the data support |
|---|---|---|
| a | [Event inputs](../../hub/dataset/products/calendar_event.csv) | Two dated disclosures and coverage of selected inputs. |
| b | [Statement vocabulary](rule_terms.json) | Count each selected term once per normalised rule statement. Size increases with the square root of the count. Colour aids reading. Dates run from January 2024 to October 2026, including later documentation. Terms suggest a mechanism. Verify versions and payments separately. |
| c | [Mapping catalogue](../../hub/dataset/metadata/table_catalogue.csv) | Five Fed rate outcomes contribute 15 of 38 chain links. No contract among the 28 mappings directly specifies either event in e. |
| d | [Forecast scores](forecast.json) | Autocorrelation uses all 168 hourly values of log(1 + launches). Fit AR(1) with an intercept on the first 96 hours, then refit each hour. Compare 72 one-step errors with persistence, the historical mean and a daily lag. Smaller MAE is better. See also the [day-two trading forecast](trade_forecast.json). |
| e | [Event estimates](fig6e.json) and [address diagnostics](issuer_windows.json) | Entry counts successful launches. Structure uses within-period address shares. The first hour compares with the same UTC interval one day earlier. To rebuild role aggregates locally use `python3 gallery/figure6/issuer_windows.py --registry PATH` with the authorised registry. |
| f | [Weekly frequency histogram](counts.json) and [results](frontier.json) | Each histogram maps launch count to address count. Rebuild with `python3 gallery/figure6/frontier.py --registry PATH --write-counts counts.json`. |

## A Pareto frontier for discovery

For address i with nᵢ launches, keep min(nᵢ, k) eligible for listing. The week and all launches stay fixed. Maximise the fraction eligible and minimise the sum of squared address shares among eligible launches. Search all 4,311 positive integer caps up to each platform maximum. Each plotted cap is efficient within this rule family. The 90% coverage target is illustrative. On Clanker, a cap of 483 retains 1,382 of 1,535 entries. The HHI falls from 0.19756 to 0.15408. Restricting eligibility to the two busiest roles is dominated by a cap of 106, which admits 874 rather than 873 entries with far less concentration.

Equal treatment of addresses can still disadvantage users of a shared service and can invite address splitting. To evaluate the policy, record assignment, actual impressions and subsequent trading for all eligible and ineligible launches. Test day-two trading alongside concentration of impressions. For bridge warnings, a separate experiment could give everyone identical critical information and vary only the option to defer launch. Track intended launches, delays and cross-chain substitution.

The supplementary small-order exercise uses [guide F05](fee_floor.json) as a scenario. The fee equals the larger of 1% of the order and the selected minimum. Four fixed orders illustrate the largest receipts compatible with a 2% ceiling for orders from 0.01 BNB. Bisection and a one-state bandit search the same discrete grid. The bandit explores uniformly with probability 0.2 and otherwise retains the best feasible action. The [trace](search.json) covers 101 seeds and 10,000 trials. [A separate comparison](NOTES.md) holds 13 observed quote amounts fixed. Neither exercise infers behavioural effects.

Platform order below is Clanker, Pump.fun and Four.meme.
## Timing and scope

* Base Status, *Base Mainnet proposals halted*, 9 October 2026 at 13:48:04.839 UTC. This first notice concerns potential delays to Mainnet bridge withdrawals. BASE-NEWS-007 records resumption at 14:21:49.930 and resolution at 19:15:21.597. Its publication field dates that resolution. The first notice does not date the onset of failure. The analysis concerns new launches. It cannot identify trading responses by incumbent pools.
* US Bureau of Labor Statistics, *Consumer Price Index: September 2026*, 14 October at 12:30 UTC. All three chains share this release. Descriptive changes over ten hours each side are −4.90%, +53.95%, −8.12%, respectively. No untreated series is identified for this event.
* Each relative hour contains 60 consecutive calendar-event rows and begins at minute :48 or :30. The first post hour includes the announcement minute. Dropping minute zero and the first pre minute preserves 1,439 minutes per side and gives equal DiD +15.78. All 198 fully covered UTC platform-hours reconcile to temporal_hours.csv (141 bridge, 57 CPI). Event-relative hours are not interchangeable with UTC clock hours.

## Estimation

For platform i and bin t, use Y_it = 100 × count_it / mean_pre(count_i). Every analysis window is normalized separately. Let F, A, B denote these indexed series. All changes are index-point differences, with an equal average across post bins. None is interpreted as a causal effect.

1. Equal-weight DiD is post-minus-pre mean of g = F − (A + B)/2. Replacing the average by each comparison alone gives the two pairwise results. Report the indexed change separately from a raw count DiD.
2. Fit g_t = a + b t + error over the pre bins only. Subtract b × (mean_post(t) − mean_pre(t)) from equal-weight DiD. The hourly slope is +1.2054 points and the centers differ by 24 hours. This extrapolation relies on a particularly strong assumption given one observed pre-day.
3. Synthetic DiD uses intercepts in both weight fits. Over the pre bins, minimize the mean squared residual of F − a − wA − (1−w)B plus ζ²[w² + (1−w)²], with 0 ≤ w ≤ 1. Set ζ to the fourth root of the post-bin count times the pooled sample standard deviation of pre-bin first differences for the two comparisons. The hourly weights are 0.40782 and 0.59218.
4. Fit nonnegative pre-bin weights λ summing to one and a common intercept c by minimizing the sum over donors i of (mean_post(Y_i) − c − Σ_pre λ_t Y_it)². With two donors this reduces to matching their post-mean difference with a weighted pre-mean difference. Among minimizers take the minimum Euclidean norm. This tie-break is important because the pre-bin weights are underidentified. Hourly 1 / Σ λ² is 20.76. This exact match of the comparison difference does not establish good fit to the focal series.
5. Set h = F − wA − (1−w)B. The synthetic DiD contrast is mean_post(h) − Σ_pre λ_t h_t. Reweighting platforms alone gives +14.04. Reweighting both platforms and time gives +8.02. Bin widths of three and six hours give +6.98 and +1.34. Six-hour paths in the JSON are descriptive averages of the hourly analysis, separate from the six-hour refit.

## Diagnostics

Use the first 18 pre-hours to scale series and fit platform weights, then assess the last six pre-hours using contemporaneous comparison observations. The root mean squared errors are 43.95 for the synthetic platform mix, 45.61 for equal weights and 31.97 for a constant 100. This is held-out comparative fit, not an ex ante forecast. The pseudo-post SDID uses comparison values during the holdout to choose its time weights. Its +9.34 points are on a shorter horizon than the main analysis.

For a matched-horizon check, use 12 h per side both at the public notice and at a placebo cutoff 12 h earlier, entirely before the notice. Equal-weight, detrended and synthetic contrasts are +10.99, −4.33, +19.41 at the notice and +22.34, +100.62, +13.66 at the placebo. The windows overlap. This is a fragility check without a reference distribution, p-values or confidence intervals. A design aimed at identification needs documented prior exposure, credible comparison units, longer pre-event history and tests for spillovers or concurrent shocks.
