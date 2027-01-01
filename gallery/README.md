# Explore the data through the figures

**Current edition** · [Figure guide](FIGURES.md) · [Rebuild the figures](current/README.md) · [Interdisciplinary measurement](current/fig_reuse_gallery.pdf) · [Five modes of inquiry](current/fig_inquiry_examples.pdf)

The [new Figure 4](figure4) maps five layers to two panels and temporal networks. The previous coverage gallery remains in Appendix Figure A4. [Explore Figures 1–6](../hub/space) as a bilingual teaching resource. Figure 5 separates five disciplinary views. Figure 6 presents the event calendar, two explanations, a pilot forecast, an event comparison and a policy design. For current results and interpretation use the links above.

<details>
<summary>Earlier teaching gallery and previous figure numbering</summary>

This earlier edition preserves the original teaching examples. Its numbering and prospective outcomes predate the trading pilot. Consult the current guide for the manuscript.

Figures 3 and 4 and the six-part Figure 5 have individually downloadable panels, diagrams.net masters and independent plotting instructions. [Publication artwork](artwork/README.md)

Open `explore.html` in a browser to change the launch date and inspect what information was public at a chosen instant. The reader, the [full vector gallery](fig_reuse_gallery.svg) and their inputs work offline. Both the pooled and daily indices count successful creations on Pump.fun, Clanker and Four.meme V2. The reader needs no Python, account or API key.

| Panel | What researchers can read or design |
|---|---|
| A1 · Event calendar | The shared creation cohort covers 8–14 October 2026 UTC. A Base bridge notice became public on 9 October at 13:48:04.839 UTC and applied to that bridge’s withdrawals. The September US CPI became public on 14 October at 12:30 UTC and provided a common macroeconomic reference. A record's scope and publication time do not establish individual exposure. Each calendar row gives its own observation or source-selection window. The open 31 December 2026 marker is a proposed follow-up cutoff. The dashed leader carries no observed records. Each source would restart at its own first missing date. The paper cohort ends on 14 October. Trading labels use token age from individual launches. All 27 paths and their heterogeneous frozen dates are listed in [frozen_ecosystem_coverage.csv](frozen_ecosystem_coverage.csv) and in the offline reader. Date definitions follow the pinned [ecosystem source inventory](https://github.com/Global-Nomad-Nexus/Web3AI4IO-SD-Template/blob/379fa57b7a29d1a69693ab3b8d17f3943933acb8/ecosystem-context/metadata/inventory.csv). |
| A2 · Issuance concentration | For platform counts nₚ, calculate HHI = Σₚ(nₚ/Σnₚ)². Daily values use that day's denominator. The dashed pooled HHI of 0.817 uses all 367,373 creations. The index describes the three named venues and their protocol versions. |
| B · Fee language | In each platform’s Layer 4 statement table count a statement once when it contains the whole word *fee* or *fees*, case-insensitive. The three curated tables give 25/70, 15/29 and 4/22. Differences may reflect documentation and curation as well as the rules themselves. Fee amounts require other evidence. |
| C · Context network | Each Sankey ribbon counts contextual memberships, with the same width per membership at both ends. Of 28 mappings, 22 concern one chain, one concerns one platform and five concern all three chains, giving 38 chain memberships. The left nodes represent 22 chain memberships, one platform membership and 15 shared memberships. The right nodes total 17 for Solana, six for Base and 15 for BNB Smart Chain. Edges describe contextual applicability. |
| D · Prediction design | The reliability plot uses 100 synthetic token labels to illustrate comparing launch-time probabilities against held-out activity rates. Each bin holds 20 teaching examples. The dashed diagonal denotes perfect calibration. No model was fitted to the historical launches. For a substantive application, lock features at creation. A positive day-30 label requires a verified swap at token age [29, 30) days. A zero requires complete coverage of eligible curves and pools throughout that interval. Keep missing histories unknown and reserve later cohorts for evaluation. |
| E · Causal design | Fix a panel of pre-existing pools and define exposure using records from before the first public bridge notice. Collect pre- and post-event activity in exposed and comparison pools, assess pre-event trends, concurrent shocks and spillovers, and evaluate the counterfactual before estimating a difference in differences. The synthetic two-group drawing has event time zero, three pre-event periods and one post-event period. The dashed segment carries the comparison group’s one-unit change onto the exposed baseline of eight. The distance from nine to six illustrates a difference in differences of minus three trades per pool-hour. These values illustrate the counterfactual construction. The bridge notice supplies event context for the research design only. |
| F · Policy design | The closed loop connects the fee policy’s action to the market and returns the next state and reward to the policy. An admissible fee is an action. Liquidity and recent order flow are possible states. A candidate reward is negative execution cost for a fixed order size. Estimation requires dated feasible actions, fills, comparable orders and adequate historical policy variation or a validated simulator. |

## Rebuild the gallery and reader

From the repository root, run the following commands. Rendering uses Python 3.11+ and Matplotlib (tested with 3.10.8). The reader generation uses only the Python standard library.

```bash
python gallery/render_gallery.py --out-dir figures
python gallery/build_reader.py
```

The first command produces a vector PDF, editable SVG and PNG for each chart in `figures/panels/`, as well as a standalone calendar and a composition proof. The editable diagrams.net master arranges these seven components into one six-panel gallery (A contains A1 and A2). The archived teaching values for D and E are explicit in [illustrative_examples.json](illustrative_examples.json). The marks and dimensional source icons are authored with Matplotlib vector paths. Their geometry does not alter chart axes or ribbon widths. The second command rebuilds `gallery/explore.html` from local evidence and the HTML template.

## Assemble Figure 5 in draw.io

Open [fig_reuse_gallery.drawio](fig_reuse_gallery.drawio) in draw.io to move and align the panel groups. Each group embeds the full vector chart. Change the data or the marks in its Matplotlib source, then regenerate the panel and reassemble. The editable page and the article use the same lettering, units and geometry. Shallow layers distinguish semantic icons and policy feedback. Probability, time and ribbon width remain on flat quantitative scales.

To reproduce the print file, install Inkscape and Playwright for Python. Use `python -m playwright install chromium` or pass `--chromium /path/to/chromium` for an existing local installation. The exporter verifies the pinned draw.io renderer, runs it locally, and flattens the nested vector groups for print. Only the public renderer assets are retrieved. The diagram is processed on the local computer.

```sh
python gallery/assemble_drawio.py --panels figures/panels --out figures/fig_reuse_gallery.drawio
python gallery/export_drawio.py figures/fig_reuse_gallery.drawio --out figures/fig_reuse_gallery.svg
```

The article's four original October panels are pinned to the original data and PDF coordinates. The two earlier Solana displays retain their September pilot denominators. For a later event week, first reproduce the original figures from the fixed snapshot. Show the new observations in separate, dated panels with their own source revision, time coverage and denominators. A change in the measurement definition or follow-up schedule requires an explicit caption before comparing the two.

The [preservation check](../reproduce/PRESERVE-FIGURES.md) locates the authors’ original six figures and 22 tables, checks the 80 published comparison cells and reconciles the 42 inventory row counts in the compiled paper.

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


</details>
