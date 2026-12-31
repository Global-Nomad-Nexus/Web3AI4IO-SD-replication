# Reproduce the inherited figures and tables

The manuscript retains a September Solana pilot and a separate October three-platform cohort. The [source manifest](../validation/figure-lineage.json) records the exact Git blob for each original PDF. The two historical sources are the [September pilot manuscript](https://github.com/sunshineluyao/WEB3AI4IO-SD-paper/tree/ea4d3eb11dcc4984fe88d8ee87e2262d675486bb) and the [October-cohort manuscript](https://github.com/sunshineluyao/WEB3AI4IO-SD-paper/tree/6ceeaa1f81430abc0053a6218b5be658e7bbc0fe).

| Source asset | What the original figure represents |
|---|---|
| Pilot · `fig2_six_table_relations.pdf` | A schema diagram of the six historical tables. One launch can schedule several observations, requests and responses. Its marks describe keys and cardinalities. No empirical rate is calculated. |
| Pilot · `fig3_overview.pdf` | The September pilot contains 1,248 **candidate** events. Panel a bins candidates by time. Panel b counts their states at T0, T24 and T60. Panel c counts fields among the 3,216 parsed responses across checkpoints. The historical figure and its caption are preserved archival evidence. |
| Cohort · `fig2_creation_activity.pdf` | Daily successful creations per chain across the seven UTC days of 8–14 October, counting each of the 367,373 chain-qualified token identities once. The 21 plotted counts are the three chains by seven days. |
| Cohort · `fig3_market_coverage.pdf` | For each discovery topic, count reviewed outcomes, outcomes with price observations and outcomes eligible for linking. The 120 detailed outcomes and their relationship to topics and reviewed mappings define the universe. An outcome can be discovered under more than one topic. |
| Cohort · `fig4_checkpoint_timing.pdf` | Delay between scheduled and observed completion for the 16,736 checkpoints with a JSON response. Each timing distribution uses responses observed at its own checkpoint. T0, T24, T48 and T72 are the October schedules. |
| Cohort · `fig5_metadata_coverage.pdf` | At each of four October checkpoints the denominator is all 4,668 planned records. The sections count observed JSON, request failures and parse/evidence failures, including very small categories. |

## Verify a compiled manuscript

The existing PDF audit environment includes PyMuPDF. From the replication root, run the following against the manuscript source checkout and its pdfLaTeX output.

```sh
python reproduce/verify_preserved_material.py --paper /path/to/paper --pdf /path/to/main.pdf > preservation.json
```

A successful exit requires six exact Git blobs and six corresponding original page-drawing streams invoked as forms in the compiled PDF. The output lists page numbers, so a reader can open each image to inspect its placement and legibility. It also checks the seven inherited LaTeX table environments byte for byte, locates their printed captions and reads back all 42 filename–row-count pairs from the two printed inventory tables. Font substitution, clipping or layout require visual review. Equality of the original drawing stream is a test for this pdfLaTeX build; an exporter that redraws the figure can require a separate geometry check. The existing [four-panel numerical audit](REBUILD.md) addresses measured values independently of embedding and checks 74 values against the original PDF positions.

## Compare a later observation window

1. Restore the pinned source and rebuild the October results into a new baseline directory using [the published instructions](REBUILD.md). Retain that run's input identifiers and numerical audit. Run the preservation check on the baseline manuscript.
2. Store a later event week in a separate dated directory. Record exact chain and protocol scope, UTC inclusion boundaries, observation units, eligibility rules, and each denominator. Keep incomplete coverage unknown. A different checkpoint age, mapping rule, or entry definition changes the comparison.
3. Generate later charts into their own output directory. The published four-panel verifier expects frozen October values. For a genuine extension, independently recount each chain-day, recompute source eligibility by topic, and compare checkpoint counts and timing quantiles against the **new** tables. The pilot figures remain historical. The verification of the original four panels continues to use the original reference.
4. Show separately labelled baseline and extension panels with the same units, axes, statistic and population definitions. Accompany each panel with the data date, scope, denominator and observed or proposed status. An uncollected cutoff belongs on the planning timeline until its source records and coverage pass validation.
