# Reproduce and edit the figures

[Open the figure notebook in Google Colab](https://colab.research.google.com/github/sunshineluyao/Web3AI4IO-SD-replication/blob/main/notebooks/reproduce_all_figures.ipynb) or open [the same notebook](../notebooks/reproduce_all_figures.ipynb) in Jupyter. Its default run builds five article figures and three appendix figures on a CPU. After setup the builders read the local checkout. Each layout embeds independently exported SVG components and records their placement. The print build places the corresponding vector PDFs at those coordinates. Open the linked .drawio file in diagrams.net to move a panel.

| Figure and research question | Editable layout | Components and evidence |
| --- | --- | --- |
| 1. How does a launch platform change entry? | [Issuance mechanisms](figures_1_2/figure1.drawio) | Three documentary lanes compare an IPO, ICO and platform launch against a shared header and legend. |
| 2. What happens between issuance and external trading? | [Token lifecycle](figures_1_2/figure2.drawio) | Five stages and a legend. The notebook recalculates the theoretical price curve and the three observed platform totals. |
| 3. Which addresses exchange value? | [Address activity](fig_address_activity.drawio) | Three original components preserve the network and activity measures. A new inset follows five directed payment edges. |
| 4. What enters the cohort and what can be followed? | [Coverage gallery](fig_coverage_gallery.drawio) | The five-layer structure anchors four empirical panels from original Figures 4 and 5. A numerical redraw uses 74 archived quantities. The optional raw replay derives them from underlying records. |
| 5. What kinds of inquiry can these observations support? | [Usage Notes gallery](fig_reuse_gallery.drawio) | A1–A2, B and C use frozen records. D and E illustrate prediction calibration and difference in differences with synthetic observations. F specifies the state, action and reward in a proposed policy evaluation. |
| A1. Which other evidence would seven questions need? | [Research roadmap](appendix/fig6_research_roadmap.drawio) | The original Figure 6 matrix preserves the authors’ distinction between available and additional evidence. |
| A2. How were observations scheduled in the pilot? | [Pilot data relations](appendix/fig2_six_table_relations.drawio) | The historical six-table schema is reproduced as an authored diagram. |
| A3. What was actually observed in the pilot? | [Pilot coverage](appendix/fig3_overview.drawio) | Three original panels use candidate, scheduled-check and observed-response denominators respectively. |

Every panel has a separate SVG and PDF in the notebook output. The four empirical redraws sit alongside the preserved article panels. The [mechanism guide](figures_1_2/README.md), [figure 3–5 panel guide](artwork/README.md), [usage guide](README.md) and [appendix source guide](artwork/appendix-figures.md) identify each input and explain how to change it. The [figure and table crosswalk](../validation/author-layout.json) gives the original and new PDF page for each item. To compare the compiled manuscript with the authors’ reference PDF, follow the [preservation check](../reproduce/PRESERVE-FIGURES.md).

## Graphic conventions

In the new address inset, the arrows track money. Teal denotes a buy payment, blue sale proceeds, violet a wallet transfer and orange a fee. Text labels give the same information in grayscale. The shape and direction of an edge identify the participants and the recipient. Existing chains and categories in the authors’ original charts retain their original legends. Synthetic examples in the usage gallery are labelled in the panels.

The figure builders use Matplotlib for quantitative plots, NetworkX for directed roles and payments, and PyMuPDF to place and audit original vector artwork. The [Lucide wallet and coin artwork and licences](artwork/icons/) are included with the inset. Layered icons convey depth. Values, periods, ribbon widths and reference lines can be read on flat axes.

## Data editions

The numerical audit uses source revision `379fa57b`, with **15 core and 27 ecosystem tables**. The authors’ expanded inventory describes **15 core and 31 ecosystem tables**. The latter ecosystem component comprises 25 CSVs and six one-second Parquet products. Cite the source edition used for a frequency claim. The presence of the expanded inventory in the original appendix verifies its documentation. File-level replay and redistribution decisions in this repository apply to the frozen 42-table inventory.


## Student figure sources

Two earlier resources accompany the data history. Shilin Ou’s [five-panel release gallery and source CSVs](https://github.com/Global-Nomad-Nexus/Web3AI4IO-SD-Template/tree/379fa57b7a29d1a69693ab3b8d17f3943933acb8/pilots/shilin_v2/reproduction/p4_sealed/figures) use the October cohort to describe issuance, coverage, mappings, metadata and dated context. Yutian Wang’s [D1–D2 diagrams and F1–F5 figures](https://github.com/Global-Nomad-Nexus/Web3AI4IO-SD-Template/tree/379fa57b7a29d1a69693ab3b8d17f3943933acb8/pilots/claire-threechain-v1/figures) describe the 14 September five-minute three-chain pilot. The pilot has its own sample, event rules and denominators.
