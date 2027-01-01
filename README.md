<picture>
  <source media="(max-width: 720px)" srcset="docs/hero-mobile.svg">
  <img src="docs/hero.svg" width="100%" alt="Web3AI4IO covers 367,373 launches across three blockchains. Five layers support the token-age panel, temporal networks and calendar-event panel. Five disciplines and five modes of inquiry illustrate interdisciplinary measurement, offline replication and disclosure governance.">
</picture>

<p align="center">
  <a href="https://colab.research.google.com/github/sunshineluyao/Web3AI4IO-SD-replication/blob/main/notebooks/reproduce_all_figures.ipynb"><img height="36" alt="Open in Colab" src="docs/button-colab.svg"></a>
  <a href="docs/REPRODUCE.md"><img height="36" alt="Reproduce" src="docs/button-run.svg"></a>
  <a href="gallery/FIGURES.md"><img height="36" alt="Figure gallery" src="docs/button-figures.svg"></a>
  <a href="release/governance.md"><img height="36" alt="Data governance" src="docs/button-rights.svg"></a>
</p>

# A cross-chain dataset and open framework for interdisciplinary scientific inquiry into token launch platforms

**How might programmable rules shape market entry, structure and dynamics?**

[Five routes into the data](hub/README.md) · [Data card](hub/dataset/README.md) · [Teaching explorer](hub/space) · [Figure 4](gallery/figure4) · [Offline checks](reproduce/token_age)

Five layers connect each launch to its token information, economic context, public reports, platform rules and macroeconomic environment. Two panels and temporal networks let researchers change the unit of analysis. The [table guide](hub/dataset/metadata/source_to_products.md) traces all 33 layer tables and nine Polymarket linkage tables to their roles. [Context companions](reproduce/context) add information available at defined times and identify retrospective measures.

| Observation dimension | Data product | What to try |
|---|---|---|
| Individual evolution | [Token-age panel](hub/dataset/products/token_age.csv) | Follow 210 tokens on three chains for 72 hours. Excluding the launch transaction reduces first-day activity from 168 tokens to 84. The [4,668-token metadata history](hub/dataset/products/metadata_checkpoints.csv) has a separate denominator. |
| Collective organisation | [Temporal networks](hub/dataset/products/temporal_hours.csv) | Compare 167,136 address–hour links with the 367,373 launches they represent. [Rebuild the network locally](reproduce/token_age/README.md). |
| Environmental change | [Calendar-event panel](hub/dataset/products/calendar_event.csv) | Compare 12,240 minute counts around a bridge notice and an inflation announcement. |

Open the [standalone HTML](https://raw.githubusercontent.com/sunshineluyao/Web3AI4IO-SD-replication/main/hub/space/index.html) after saving it locally. Replay 168 hours of issuance, switch to issuing addresses and open any of [six interactive figures](hub/README.md#six-figures-as-a-teaching-sequence) in English or Chinese. Choose **3D & data** for tables and CSV exports. [Hugging Face dataset](https://huggingface.co/datasets/zlysunshine/web3ai4io-sd) and [Space](https://huggingface.co/spaces/zlysunshine/web3ai4io-explorer) are personal staging targets with restricted access. Use the GitHub files for public replication.

**A marketplace helps a seller find buyers. A launch platform lets a creator start a market.** When starting a market becomes easier, how widely is the opportunity used, and who keeps coming back?

The hourly profiles scale to each chain’s own peak. The numbers beside them give weekly totals. In the three product charts, each dot represents one token in the pilot, the bars show the share of launches by addresses active every day, and the final chart compares ten hours on either side of the US CPI release. Pump.fun rose 53.9% relative to the preceding ten hours, yet fell 10.9% against the same hours a day earlier. The choice of baseline matters. [Inspect the observations](hub/dataset/products) · [Rebuild both covers](docs/build_hero.py) · [Phone view](docs/hero-mobile.svg)

**Contents** &nbsp; [Reading guide](#reading-guide) · [Reproduce](#reproduce) · [Figure gallery](#figure-gallery) · [Data governance](#data-governance) · [Cite](#cite)

## Reading guide

The cohort includes **367,373 successful creations** on Pump.fun on Solana, Clanker on Base and Four.meme V2 on BNB Smart Chain during 8–14 October 2026 UTC. It includes launches even when later trading is unknown. Five layers connect each creation to market conditions, public reports, platform rules and the wider economy. Source windows differ.

| Start with a question | What to open | What to look for |
|---|---|---|
| Who can start a market? | [Figures 1–3](gallery/FIGURES.md) | Protocol rules, native creation records and evidence of a trade |
| What could someone know at launch? | [Two observation clocks](docs/WORKFLOW.md) | Compare tokens at the same age or compare platforms around the same public event |
| Is access widely exercised? | [Measurement glossary](docs/MEASUREMENTS.md) | Concentration, repeat participation, visibility, market risk and network structure |
| What can my field investigate? | [Five disciplines × five modes of inquiry](gallery/current/fig_inquiry_matrix.pdf) | Observed measures, open questions and the evidence needed for each design |
| Which series can I combine? | [42 tables](release/table_manifest.csv) · [511 source fields](release/variable_dictionary.csv) | Units, frequency, observation periods, identifiers and missingness |

## Reproduce

Run `python3 reproduce/token_age/summarize.py` to check all three dimensions from the distributed CSVs. [Rebuild Figure 4](gallery/figure4) separately. Use the [Figure 6 scripts](gallery/figure6) for the rule vocabulary, forecast tests, event comparisons and Pareto frontier. The archived Colab notebook retains the earlier examples and the detailed coverage plate in Appendix Figure A4.

Choose how much of the evidence you want to rebuild. No wallet or API key is needed for these archived comparisons.

| Goal | First step | Expected result |
|---|---|---|
| Check two comparisons offline | Run the commands below after cloning | Platform concentration of 0.816688 and nine comparisons of network breadth and depth |
| Redraw the figures | [Run all cells in Colab](https://colab.research.google.com/github/sunshineluyao/Web3AI4IO-SD-replication/blob/main/notebooks/reproduce_all_figures.ipynb) or [run locally](gallery/current/README.md) | Two archived tables, saved figure inputs, 10 derived views, 12 vector sheets and 57 components. First data download is about 105 MB |
| Restore all source tables | [Reconstruction guide](docs/REPRODUCE.md) | 15 core and 27 ecosystem CSVs from the frozen edition |
| Audit the evidence independently | [Native replay and original panel checks](reproduce/REBUILD.md) | A 1.89 GB evidence archive, six preserved inputs and 74 original chart values |
| Study a later event | [Plan a new week](docs/WORKFLOW.md#another-event-week) | Identify verified dates to reuse and the gaps needing acquisition |

~~~bash
git clone --depth 1 https://github.com/sunshineluyao/Web3AI4IO-SD-replication.git
cd Web3AI4IO-SD-replication
python3 reproduce/compare_issuance.py
python3 reproduce/check_network.py
python3 reproduce/plan_event_week.py 2026-10-14 2026-10-16
~~~

The quick check verifies aggregate calculations. The [notebook](notebooks/reproduce_all_figures.ipynb) reconstructs the address networks from the launch registry and repeats both rewiring comparisons at three resolutions.

<details>
<summary>Watch the three offline checks or read the steps</summary>

![Three steps. Count entries, compare the hourly two-core, then plan the next event window.](docs/walkthrough.gif)

The first command counts creations. The second checks the fractions retained under a common network rule. The last identifies three reusable and six missing chain-days. [Text walkthrough](docs/REPRODUCE.md)

</details>

**Verification status.** All 42 row counts matched. Forty files were byte-identical, one Solana estimate passed its declared tolerance and one BNB return differed by the last digit under an exact comparison. [Inspect the exceptions](docs/REPRODUCE.md#verification-relative-to-the-frozen-release).

## Figure gallery

| [1 · Routes to market](docs/figure-1.png) | [2 · Token lifecycle](docs/figure-2.png) | [3 · Evidence of exchange](docs/figure-3.png) |
|---|---|---|
| [![Issuance mechanisms](docs/figure-1.png)](docs/figure-1.png) | [![Trading venues at launch and migration](docs/figure-2.png)](docs/figure-2.png) | [![Payment, fee and transfer edges](docs/figure-3.png)](docs/figure-3.png) |

| [4 · Five layers and three dimensions](gallery/figure4/Web3AI4IO-Figure-4.pdf) | [5 · Five disciplinary views](gallery/current/fig_reuse_gallery.pdf) | [6 · Five modes of inquiry](gallery/current/fig_inquiry_examples.pdf) |
|---|---|---|
| [![Five data layers, trading by age, hourly participation and event counts](docs/product-gallery.png)](gallery/figure4/Web3AI4IO-Figure-4.pdf) | [![Issuance, volatility and three temporal networks](docs/figure-5.png)](gallery/current/fig_reuse_gallery.pdf) | [![Measurement, explanation, prediction, causal inference and optimisation](docs/figure-6.png)](gallery/current/fig_inquiry_examples.pdf) |

[Editable draw.io layouts and appendix guides](gallery/FIGURES.md) · [Network results](gallery/current/comparison.csv) · [How to interpret k](gallery/current/source/temporal/README.md)

A launch records a successful token creation. The separate [210-launch pilot](reproduce/token_age) checks trades at creation and in three consecutive 24-hour windows. The two event windows compare issuance, address concentration and first-hour changes. In the policy simulation, weekly listing caps trade coverage against concentration. The calculations hold actual launches fixed. See the [worked examples](gallery/figure6) for limits on causal and welfare claims.

## Data governance

The [rights register](release/rights_manifest.csv) applies to the 15 + 27 edition at [379fa57b](https://github.com/Global-Nomad-Nexus/Web3AI4IO-SD-Template/tree/379fa57b7a29d1a69693ab3b8d17f3943933acb8). The earlier 15 + 31 inventory included six one-second Parquet products and uses different groupings. Keep those editions separate.

- **Distribution.** Seven source tables and twelve research derivatives are eligible under their stated terms. Six require narrower derivatives and review. Seventeen use code and documentation only. The [MIT licence](LICENSE) covers repository code. Data rights follow the source. The [paper edition](hub/dataset) contains the distribution files. The [release log](https://github.com/sunshineluyao/Web3AI4IO-SD-replication/actions/workflows/publish-hub.yml) records separate Hub deployments.
- **Responsible use.** An address records a protocol role. Avoid identity inference, cross-service profiling or claims about common control. Keep fine-grained histories private. Review applicable community authority and rights before extending the dataset.
- **Information quality.** Keep publication, reference and retrieval dates distinct. Unknown coverage is missing evidence. An interval has zero activity only when its coverage is established.

[Data card](hub/dataset/README.md) · [Croissant](hub/dataset/croissant.json) · [Responsible AI metadata](hub/dataset/metadata/rai.json) · [Rights review](release/rights_review.md) · [Verification without upload](release/governance.md#file-level-review-and-reproducible-dry-run)

## Cite

Shilin Ou, Yutian Wang, Luyao Zhang, Xuewen Yu, Lingfang Li and Lin William Cong. *A cross-chain dataset and open framework for interdisciplinary scientific inquiry into token launch platforms*. Research software and documentation for a Data Descriptor manuscript. Cite the [source revision](https://github.com/Global-Nomad-Nexus/Web3AI4IO-SD-Template/tree/379fa57b7a29d1a69693ab3b8d17f3943933acb8) and the code commit you ran. [Report a reproducibility issue](https://github.com/sunshineluyao/Web3AI4IO-SD-replication/issues).

