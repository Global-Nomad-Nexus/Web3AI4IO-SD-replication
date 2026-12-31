# Six ways to study market formation

Open `explore.html` in a browser to change the launch date and inspect what information was public at a chosen instant. The reader, the [full vector gallery](fig_reuse_gallery.svg) and their inputs work offline. Both the pooled and daily indices count successful creations on Pump.fun, Clanker and Four.meme V2. The reader needs no Python, account or API key.

| Panel | What researchers can read or design |
|---|---|
| A1 · Event calendar | The shared creation cohort covers 8–14 October 2026 UTC. A Base bridge notice became public on 9 October at 13:48:04.839 UTC and applied to that bridge’s withdrawals. The September US CPI became public on 14 October at 12:30 UTC and provided a common macroeconomic reference. A record's scope and publication time do not establish individual exposure. Each calendar row gives its own observation or source-selection window. |
| A2 · Issuance concentration | For platform counts nₚ, calculate HHI = Σₚ(nₚ/Σnₚ)². Daily values use that day's denominator. The dashed pooled HHI of 0.817 uses all 367,373 creations. The index describes the three named venues and their protocol versions. |
| B · Fee language | In each platform’s Layer 4 statement table count a statement once when it contains the whole word *fee* or *fees*, case-insensitive. The three curated tables give 25/70, 15/29 and 4/22. Differences may reflect documentation and curation as well as the rules themselves. Fee amounts require other evidence. |
| C · Context network | Each reviewed prediction-market mapping links a scope to its applicable chains. Edge width increases with mapping count. Of 28 mappings, 22 concern one chain, one concerns one platform and five concern all three chains, giving 38 chain memberships. BSC denotes BNB Smart Chain. Edges describe contextual applicability. |
| D · Prediction design | Lock features at creation. A positive day-30 label requires a verified swap at token age [29, 30) days. A zero requires complete coverage of eligible curves and pools throughout that interval. Keep missing histories unknown and reserve later cohorts for evaluation. |
| E · Causal design | Fix a panel of pre-existing pools and define exposure using records from before the first public bridge notice. Collect pre- and post-event activity in exposed and comparison pools, assess pre-event trends, concurrent shocks and spillovers, and evaluate the counterfactual before estimating a difference in differences. The diagram defines the contrast. |
| F · Policy design | An admissible fee is an action. Liquidity and recent order flow are possible states. A candidate reward is negative execution cost for a fixed order size. Estimation requires dated feasible actions, fills, comparable orders and adequate historical policy variation or a validated simulator. |

## Rebuild the gallery and reader

From the repository root, run the following commands. Rendering uses Python 3.11+ and Matplotlib (tested with 3.10.8). The reader generation uses only the Python standard library.

```bash
python gallery/render_gallery.py --out-dir figures
python gallery/build_reader.py
```

The first command produces vector PDF and SVG and raster PNG views of the gallery and of A1 at larger scale. Open `figures/fig_reuse_gallery.pdf` for print. The second command rebuilds `gallery/explore.html` from local evidence and the HTML template.

## Audit the compact inputs

Restore the two sets of frozen tables at reference revision `379fa57b7a29d1a69693ab3b8d17f3943933acb8` using the instructions in [the repository README](../README.md). Supply the directory containing the two uncompressed core tables and the directory containing the restored ecosystem CSVs, respectively.

```bash
python gallery/prepare_gallery.py --core /path/to/processed --ecosystem /path/to/ecosystem --daily rebuilt-daily.csv --out rebuilt-summary.json
cmp rebuilt-daily.csv gallery/daily_creations.csv
cmp rebuilt-summary.json gallery/gallery_data.json
python gallery/verify_panel.py /path/to/processed/registry.csv
```

The extractor checks SHA-256 hashes for the registry, prediction-market mapping, three rule master tables, Base news facts and BLS initial-release data. It verifies 367,373 unique tokens and dates the two public records independently of the calendar. The verifier accepts a CSV or CSV.GZ. Within the 48-hour interval [8 October 13:48, 10 October 13:48) UTC, it checks six counts from the registry. The entire minute of the first Base notice belongs to the second 24 hours for this descriptive count. The six cells contain 110,871 launches. There are 8,640 possible platform-minutes across the verified registry window. An observed minute can have zero creations. Trade outcomes require separate evidence of coverage.

The calendar lists half-open UTC boundaries, display dates and a source for each row in `calendar_inputs.csv`. News selection intervals document which dates the curators searched. Macroeconomic observation months, publication timestamps and the protocol versions in force have different meanings. [Frozen source revision](https://github.com/Global-Nomad-Nexus/Web3AI4IO-SD-Template/tree/379fa57b7a29d1a69693ab3b8d17f3943933acb8) · [Base status notice](https://status.base.org/incidents/3sryt3zgjxxk) · [US Bureau of Labor Statistics first release](https://www.bls.gov/news.release/archives/cpi_10142026.htm)
