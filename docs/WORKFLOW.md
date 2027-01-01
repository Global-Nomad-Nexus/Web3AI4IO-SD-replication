# From a creation record to a published comparison

[Reading guide](../README.md) · [Glossary](MEASUREMENTS.md) · [Reproduction commands](REPRODUCE.md)

**Does a market with many returning addresses depend on the same addresses throughout the week?** Start with all successful launches. Count active addresses on adjacent dates. Then weight the addresses that appeared every day by the launches they contributed.

| Stage | What to do | What to retain |
|---|---|---|
| 1 · Data source | Set the eligible protocol versions and UTC dates. Locate official documents and economic release calendars. | A source, scope and version for each observation |
| 2 · Query | Follow Solana mint-authority signatures into creation instructions. Read Clanker factory logs on Base. Use historical manager logs on BNB Smart Chain, checked against native records. | Evidence of covered ranges and gaps. These routes provide different evidence for the same creation criterion |
| 3 · Queried data | Save transaction order, receipt status and dated snapshots. For replication, recover the pinned files instead of requesting current observations. | Archived evidence and a record of what cannot be refetched |
| 4 · Process | Verify execution, remove duplicate events by native position, preserve failed checks and match scope and publication times. | A stable token identifier plus a separate key for each creation event |
| 5 · Processed data | Separate the registry, observations and context. Restore the [42 tables](../release/table_manifest.csv) or use just the two tables behind the ten views. | Typed fields and distinct time origins |
| 6 · Analyse | Compare overlap with issuance shares. Estimate a core from the full address-by-time graph before grouping for display. | [Participation](../gallery/current/participation.csv), [network comparisons](../gallery/current/comparison.csv) and the [glossary](MEASUREMENTS.md) |
| 7 · Output | Check source hashes, totals, units, missing values and interpretation. Inspect rights and disclosure risk. | Reviewed summaries, [figures and layouts](../gallery/FIGURES.md), manifests and recorded exceptions |

## Two clocks, different populations

| Clock | Zero and unit | Observed example | Extension requiring new evidence |
|---|---|---|---|
| Token age | Successful creation, with actual completion in seconds | 18,672 scheduled checks on 4,668 Pump.fun tokens | For first trade and survival, follow curves, pools and migrations with complete coverage |
| Calendar event | Publication minute, with counts by platform and minute | 8,640 platform-minutes around the bridge notice and 3,600 around the inflation release | For incumbent trading, select pools before exposure and follow those same markets on both sides |

The bridge notice concerned one withdrawal route. The US inflation release was a shared public signal. Compare launches in the same macroeconomic setting while preserving the difference in scope. Use the precise public time for information eligibility. An event minute can include launches that preceded publication.

## Pseudocode

~~~text
for each platform, version and interval:
    reuse verified records or log missing coverage
    count distinct committed creations irrespective of later success
    match information by first public time, version and scope
    index checks by token age and launches by event minute
    count launches per address and active UTC dates
    average intersection / union across six consecutive pairs of dates
    divide output of addresses active every day by all launches
    for each of 30, 60 and 120 minutes:
        connect each address once to each occupied time bin
        prune both sides at two, then find the deepest nonempty core
        compare maximum k with 99 degree-preserving runs per reference
    preserve unresolved observations and document exceptions
check totals and export only outputs that pass rights and disclosure review
~~~

Figure 5e uses the complete week retrospectively. Stop at the forecast date and recompute any features before predicting later observations. Figure 6d forecasts the pilot rate of trading at creation. The event paths and policy diagram illustrate designs that require additional evidence.

## Another event week

~~~sh
python3 reproduce/plan_event_week.py 2026-10-14 2026-10-16
~~~

This local planning command finds three reusable chain-days and six gaps. It does not query providers. Verify contract scope before reusing a date. Check new rule versions, releases and trading coverage separately. Record requests, bytes, wall time, retries and direct charges separately. The initial data download for plotting uses 104,558,501 compressed bytes. Replaying the cached comparison requires no live blockchain queries. A zero API bill alone establishes neither zero cost nor a carbon estimate.

## Rebuild the reading guide

In the repository root after the [figure run](../gallery/current/README.md), run `python docs/render.py gallery/current/exports` with Pillow, PyMuPDF and Liberation Sans and Mono fonts. The editable [desktop](hero.svg) and [mobile](hero-mobile.svg) charts read the three participation rows and the daily creation counts. The walkthrough runs the three read-only checks. [Return to the gallery](../README.md#figure-gallery).

