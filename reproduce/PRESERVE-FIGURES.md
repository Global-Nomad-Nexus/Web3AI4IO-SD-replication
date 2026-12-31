# Reproduce the inherited figures and tables

The author-supplied 31-page `output.pdf` is the visual reference for this edition. Its six numbered figures contain eight native PDF drawings. A ninth drawing is original Table 3, a worked example linking one launch to five data layers and prediction markets. The article preserves the original 22 tables in 25 parts, including the continuations of Tables 8, 11 and 19. The reference file's SHA-256 and the expected drawing fingerprints are in the [figure manifest](author_version/author-figure-forms.json) and [table manifest](../validation/author-tables.json).

The earlier GitHub manuscripts document the September Solana pilot and October cohort at different stages. The [historical manifest](../validation/figure-lineage.json) records the exact Git blobs of six earlier artwork files. The two historical sources are the [September pilot manuscript](https://github.com/sunshineluyao/WEB3AI4IO-SD-paper/tree/ea4d3eb11dcc4984fe88d8ee87e2262d675486bb) and the [October-cohort manuscript](https://github.com/sunshineluyao/WEB3AI4IO-SD-paper/tree/6ceeaa1f81430abc0053a6218b5be658e7bbc0fe).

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

The [compiled edition receipt](../validation/author-layout.json) gives source and revised page numbers for all original figures, tables and continuations. To regenerate it with the full audit, append `--summary validation/author-layout.json` to the command above.

For the current source, the JSON receipt includes these checks.

| Check | Evidence in the compiled article |
|---|---|
| Five main figures and three main tables | Numbered captions are counted up to the bibliography. Appendix captions have a separate sequence. |
| Author figures 1–6 | Original Figures 1–3 retain their numbers. All four empirical panels from original Figures 4 and 5 must appear together on the single page bearing the new Figure 4 caption. The full original Figure 6 roadmap must appear in the appendix. |
| The comparison and worked example | The verifier locates the main Table 1 header, reads each cell by its row and column, and compares the 80 printed values with the [author comparison matrix](../validation/author_version/comparison_matrix.csv). The merged main Table 2 is identified separately. The exact original Table 3 drawing must appear on the same page as its archived caption. |
| All 22 original tables | Each archived plate and its retained native drawings must be invoked by a printed page. The [table checker](author_tables.py) returns separate source and revised page numbers for all 25 parts. |
| Earlier Git artwork and inventories | Six original assets are checked against their Git blobs. Five inherited LaTeX table environments remain byte-identical, even when moved between sections. Two approved replacements carry a separate status. All 42 printed filenames and row counts are verified. |

The unchanged command also recognizes the earlier edition without the author-table archive and applies its original six-asset, seven-table-environment checks. Independently, the [numerical reconstruction](REBUILD.md) compares 74 empirical values with the four original panel geometries. PDF preservation and data reconstruction answer different questions. The frozen data check covers 15 core plus 27 ecosystem tables. The author edition also describes a 15-plus-31 product inventory with six one-second Parquet files. The presence of its original illustrations and printed examples verifies what that edition contained.

For figure-only reproduction and editable panel assets, see the [gallery](../gallery/README.md). If you have the author reference PDF, the following optional commands extract the vector material used for the original figure panels and the table archive.

```sh
python reproduce/author_version/author_figure_forms.py extract /path/to/output.pdf --out work/author-forms
python reproduce/author_tables.py extract /path/to/output.pdf --out work/author-tables.pdf --manifest work/author-tables.json
```

## Compare a later observation window

1. Restore the pinned source and rebuild the October results into a new baseline directory using [the published instructions](REBUILD.md). Retain that run's input identifiers and numerical audit. Run the preservation check on the baseline manuscript.
2. Store a later event week in a separate dated directory. Record exact chain and protocol scope, UTC inclusion boundaries, observation units, eligibility rules, and each denominator. Keep incomplete coverage unknown. A different checkpoint age, mapping rule, or entry definition changes the comparison.
3. Generate later charts into their own output directory. The published four-panel verifier expects frozen October values. For a genuine extension, independently recount each chain-day, recompute source eligibility by topic, and compare checkpoint counts and timing quantiles against the **new** tables. The pilot figures remain historical. The verification of the original four panels continues to use the original reference.
4. Show separately labelled baseline and extension panels with the same units, axes, statistic and population definitions. Accompany each panel with the data date, scope, denominator and observed or proposed status. An uncollected cutoff belongs on the planning timeline until its source records and coverage pass validation.
