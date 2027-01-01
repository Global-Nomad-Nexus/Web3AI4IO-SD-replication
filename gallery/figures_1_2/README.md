# How an asset comes to market

[Figure 1](figure1.drawio) aligns an IPO, an ICO and a token launch platform at the first trade. [Figure 2](figure2.drawio) follows a standard SOL-paired Pump.fun launch from creation to trading and possible graduation, shows the participants in each payment, and locates that mechanism among the three studied platforms. Open either file with diagrams.net to select, move or resize the sections. The shared headings and legends are separate layers. All vectors are embedded for offline use.

## Reproduce the components

From the replication repository root, using Python 3.11 or newer:

```sh
python -m pip install PyMuPDF==1.26.6
python gallery/figures_1_2/build.py --out work/figures_1_2
```

Only the package installation requires a connection. All figure sources and the 21 frozen daily counts are included in this repository. The command exports the 11 individual components as SVG and PDF, writes both diagrams.net boards, and assembles the full native-vector PDFs using the positions read back from those boards. Open the [individual SVGs](panels/) directly to inspect a panel. Each source is the authors' original single-figure artwork as embedded in the 31-page reference manuscript. Their SHA-256 checksums are pinned in the builder. The viewport coordinates are recorded in original PDF points.

| Component | What can be reproduced |
| --- | --- |
| Figure 1a–c | The roles, required steps and payment destinations are an authored synthesis of the studies and protocol documents identified in the manuscript. The 44 days printed in the ICO row is a result reported by Howell, Niessner and Yermack. The output preserves the comparative diagram and its original legend. |
| Figure 2a, c and d | The protocol example, fee schedule and graduation path refer to the documented SOL-paired example in the manuscript. The graduation rate, concentration and survey findings printed in the panels are attributed to the cited studies. The indicated traders are illustrative roles. |
| Figure 2b | Recalculate the entire fee-free bonding curve. Let `q` be net purchases in millions of tokens. With 1,073 million virtual tokens and 30 virtual SOL at creation, relative marginal price equals `(1073 / (1073 − q))²`. The amount of SOL collected on the curve equals `30q / (1073 − q)`. The output `figure2-b-curve.csv` gives the curve through sell-out at 793.1 million tokens. The builder compares its predicted vertical positions with all 38 vertices of the line in the figure. |
| Figure 2e | Sum [daily creations](../daily_creations.csv) by platform over 8–14 October 2026 UTC to produce `figure2-e-launch-counts.csv`. The three totals are 330,061 Pump.fun creations, 35,777 Four.meme creations and 1,535 Clanker creations. Running a pricing formula does not generate these observed counts. The rules beside them are documentary annotations. |

The [verification receipt](verification.json) records both numeric checks and the visual comparison between each reassembled PDF and the source artwork at 144 dpi. The fields distinguish counts, theoretical prices and documentary graphics. The actual distribution rights for data tables are maintained in the study-level release register.

To render the boards through the pinned diagrams.net renderer, use the repository's [vector exporter](../export_drawio.py) and Inkscape. Set `--expected-panels 5` for Figure 1 and `--expected-panels 6` for Figure 2. The native-PDF and diagram exports serve different editing workflows; antialiasing and page bounds can differ by renderer.
