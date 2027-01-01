# Token age, collective organisation and calendar events

[Trading indicators](../../hub/dataset/products/token_age.csv) · [Hourly networks](../../hub/dataset/products/temporal_hours.csv) · [Event minutes](../../hub/dataset/products/calendar_event.csv) · [Figure 4](../../gallery/figure4/Web3AI4IO-Figure-4.pdf)

## Public replication

Run `python3 reproduce/token_age/summarize.py` from the repository root. It needs only the Python standard library. It checks the 210 trajectories, the metadata denominators, the 504 platform-hours, the event grids and the summary in gallery.json. To check the full Figure 4 inputs, including hourly series and issuer concentration, run `python3 gallery/figure4/measure.py`. To rebuild the plate, install Matplotlib 3.10.8 and ReportLab 4.4.10 and run `python3 gallery/figure4/gallery.py`. The vector PDF and editable draw.io layout use the included Liberation Sans fonts and their OFL notice.

| Protocol | Tokens | First 24 h | First 24 h excluding creation transactions | Second day | Third day |
|---|---:|---:|---:|---:|---:|
| Pump.fun, Solana | 70 | 59 | 59 | 9 | 7 |
| Clanker, Base | 70 | 57 | 19 | 4 | 3 |
| Four.meme V2, BSC | 70 | 52 | 6 | 1 | 0 |
| Total | 210 | 168 | 84 | 14 | 10 |

The endpoints 24, 48 and 72 label **successive** half-open 24-hour intervals from creation. Three verified successor pools supplement launch venues. Restricting to original venues yields 168, 12 and 7 active tokens. The cumulative count stays at 168, while six tokens are active on all three days. A buyer may also be a creator. Independent demand cannot be inferred.

An exchange requires a successful event with both economic legs positive in absolute value. The Base route verifies the indexed V4 pool and filters zero-leg swaps. The BSC route uses transfers to locate receipts and verifies the manager's purchase or sale event. A flat balance can conceal trades. The Solana route checks the curve and verified successor pools, using decoded positive evidence or a complete search for a negative. Unknown coverage must remain unknown. The 630 day indicators are resolved for these venues. Event counts can be fully enumerated for 570 intervals. The other 60 provide lower bounds only. Price, dollar turnover, buyer counts and fee burdens do not share a comparable three-chain definition in this release.

The [older Solana metadata observations](../../hub/dataset/products/metadata_checkpoints.csv) remain a separate series of 4,668 tokens with 18,672 scheduled checks. Their denominator never enters a trading percentage.

## Authorised local reconstruction

Obtain the exact registry under its source terms by following the [rebuild guide](../REBUILD.md). From the repository root, replace the paths below with a private working directory outside this checkout. Use Python 3.12 with assertions enabled.

~~~bash
python3 reproduce/token_age/freeze.py /private/registry.csv /private/sample
python3 reproduce/token_age/edges.py /private/registry.csv /private/edges.csv
~~~

The sample uses one seeded generator (20261231) over 21 sorted chain-date strata. Draw ten sorted-list entries per stratum without replacement. The sample CSV digest is `c3b49e349399798832b915f366e9f68bce57a11d2e0138bc534da134ccd8d3a0`. The output also includes private identifiers. The public series IDs reflect grouped outcome patterns and carry no draw-order key. The longer horizons in the original design are outside this 72-hour result.

Edges group 367,373 creations by platform, issuing role address and UTC hour. The script verifies all 167,136 occupied pairs, every platform-hour and all 12,240 event-minute counts. Local sequential IDs are unique within a platform. Activity histories can still identify addresses. Keep the output and lookup files local. The two unoccupied platform-hours stay in the public grid.

The [evidence scripts](evidence) document the separate transaction-level audit. Replaying them requires an authorised local copy of the original 210 inputs and normalised provider evidence. Place copies of these scripts in a private scripts directory alongside sibling inputs210, runs and outputs directories. The offline entry points are panel.py and costs.py. The publicly available CSV checks above do not need those files, a live RPC connection or a wallet.

## Scaling assumptions

[Scenarios](cost_scenarios.json) · [EVM range sensitivity](evm_scale.csv) · [Original protocol](../../release/trade-followup.md)

Weight each sample by stratum size divided by ten. Approximate the rolling EVM filter load using the recorded block spans and caps. Add one venue lookup per creation, signature pagination, matched BSC receipts and a Solana decoding workload. Repeating the pilot inspection strategy gives 2,660,329 lookup units. Resolving every successful candidate reference separately gives 207,899,730. At a sustained ten units per second these imply 3.08 and 240.62 days. The three busiest Solana tokens account for 85.65% of candidate references, so extrapolation is highly uncertain. References can repeat across venues.

The pilot incurred no metered API charge. The five-dollar-per-million column is an arithmetic illustration. Billing can depend on method, archival depth, payload, credits, limits and retries. No provider quotation, feasibility guarantee or all-market coverage follows from these projections.
