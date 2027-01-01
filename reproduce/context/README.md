# Context for the three observation products

Run from the replication repository with Python 3.9 or newer. The builder reads the released dataset without changing it. It uses the standard library and no network access.

```sh
python3 reproduce/context/build_context.py --dataset hub/dataset --output context_tables
```

| Table | Join keys in addition to chain and platform | Rows | Context cutoff |
|---|---|---:|---|
| temporal_hours_context.csv | hour_utc | 504 | UTC hour start |
| calendar_event_context.csv | event, minute | 12,240 | Event-aligned UTC minute start |
| token_age_context.csv | series_id, age_h | 630 | 8 October 2026 00:00 UTC for everyone |

The first two tables link layer 1 outcomes to context. Token-age series deliberately share a pre-cohort baseline by chain. Their public identifiers do not reveal creation times, so this third table supports comparisons by chain and age only. Repeated macro values represent a shared observation. Do not sum them across rows.

## Timing and interpretation

- **Network activity.** Fields marked `retro` describe completed periods. They are unsuitable as verified real-time predictors. The previous Solana hour uses the supplied sample estimate and standard error. The previous Base day uses provider-defined network fees and transactions. Those measures differ in frequency and definition. BSC has no comparable eligible file. Blanks represent unavailable or inapplicable values.
- **Announcements.** The Base first notice is shared event context. It concerns bridge withdrawals and does not establish exposure. Local publication counts distinguish exact timestamps from dates. The separate date-only count uses a conservative two-day lag on nominal dates. The later Base resolution update enters the exact publication count at its own time.
- **Rule documents.** Only statements with a UTC document day ending strictly before the cutoff enter the documentary count. Dates do not reveal activation. The Four.meme timeline mixes kinds of dates and contributes to coverage only. Full corpus counts in `chain_scope.csv` are static metadata, including material outside the launch week.
- **Macroeconomic releases.** BLS embargo ends and CoinSpectrum archive captures must precede the cutoff strictly. The October CPI value first enters at minute +1, as does the Base notice. An archive capture establishes availability by that time. It does not identify the first publication. The archived releases may contain later corrections. CoinSpectrum supplies single global and cryptocurrency-category snapshots. Assets are BTC, ETH and SOL. These values do not measure the newly launched tokens.
- **Forecasting.** The builder checks the order of recorded clocks, without certifying real-time vintages. Never use outcomes, event-relative design labels, historical aggregates lacking publication timestamps or static corpus scope as contemporaneously known predictors.

## Sources and checks

Keep `sources.csv`, `fields.csv`, `qa.json` and the accompanying dataset source notices. The 19 input files are hash-checked against `metadata/rights_manifest.csv`. The builder validates the Solana sample against 12,000 selected block references, reconciles event clocks, checks unique keys and verifies strict earlier release and archive times. Three shared economic tables without publication timestamps are excluded from release-time joins. The two overlapping Solana rule views do not add statements to the master.

Credit the Web3AI4IO NatureSD research team and Solana public JSON-RPC for the historical estimates. Retain the source sampling design, population and uncertainty. For Base, the [growthepie](https://www.growthepie.com) data were filtered to the preceding UTC day. The CoinSpectrum global and asset snapshots retain both generation and archive times. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) applies to the included growthepie and CoinSpectrum observations as specified in the source register. The US Bureau of Labor Statistics supplies CUUR0000SA0 and LNS14000000 archival releases. See the fixed source revision and per-row links in the original dataset for the remaining attributions, report dates, source sections and version scopes. These companion tables inherit source-specific terms.

## Joining Polymarket by time and scope

Use Python 3.12 from the repository root. Both steps below run offline using only distributed tables and aggregate availability counts.

```bash
python3 reproduce/context/build_context.py --dataset hub/dataset --output /tmp/web3-context
python3 reproduce/context/merge.py /tmp/web3-context /tmp/web3-companions
diff -r /tmp/web3-companions hub/dataset/companions
```

The five source layers contain 33 tables. The [42-table crosswalk](../../hub/dataset/metadata/source_to_products.md) also covers nine prediction-market tables. To recalculate the counts from the separately obtained 379fa57b RegistryAndContext archive, run the command below with an authorised local copy.

```bash
python3 reproduce/context/link_context.py /path/to/RegistryAndContext.zip --summary /tmp/counts.json --aggregate-dir /tmp/coverage
```

For local price analysis only, append `--private-dir` followed by a fresh directory outside all repositories. This writes restricted data. Keep addresses, timestamps, token joins and prices private. Rebuild instructions and source terms appear in [the data card](../../hub/dataset/README.md). The local clock selects a completed bucket ending strictly before the anchor and at most 24 hours old, within the applicable window. The mapping rules were reviewed retrospectively. Information available in historical prices does not prove what users knew.

| Anchor | Candidates | Eligible | Public columns |
|---|---:|---:|---|
| Sampled creation | 2,660 | 2,595 | pm_platform_sample_candidate_pairs and pm_platform_sample_eligible_pairs are platform totals over 70 launches, repeated on each row. Count once per platform. |
| Hour start | 6,384 | 6,232 | pm_candidate_pairs and pm_eligible_pairs count mapped outcomes per platform-hour. |
| Minute start | 155,040 | 151,067 | Same fields per platform-minute, including minutes with zero launches. |

All 367,373 registry launches together yield 5,856,212 eligible pairs out of 6,156,902 candidates. Every candidate is a contextual relationship. None identifies a newly launched token with a traded outcome. The five shared expectations concern Fed decisions. A Pump.fun graduate listing on a major exchange is the only platform-specific outcome. These outcomes do not directly price either calendar event. Count distinct outcomes and time buckets before estimating uncertainty.
