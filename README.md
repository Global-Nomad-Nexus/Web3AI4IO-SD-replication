# Token launches across three blockchain ecosystems

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/sunshineluyao/Web3AI4IO-SD-replication/blob/main/notebooks/reproduce_all_figures.ipynb)

**Reproduce all figures.** Run the [Colab notebook](notebooks/reproduce_all_figures.ipynb) or follow the [local instructions](gallery/current/README.md). The [figure index](gallery/FIGURES.md) covers 12 sheets and 54 components. [Figure 5a3](gallery/current/fig_reuse_gallery.pdf) compares weekly network membership with daily launch concentration across 367,373 launches. The notebook generates Appendix Figure A2 locally to inspect hourly activity, daily turnover and sensitivity to time resolution and rewiring. The [appendix roadmap](gallery/current/fig_inquiry_matrix.pdf) pairs five disciplines with five modes of scientific inquiry.

Replication code for *A five-layer data resource for token launches across three blockchain ecosystems*. The October 2026 creation cohort contains 367,373 launches on Pump.fun (Solana), Clanker (Base) and Four.meme V2 (BNB Smart Chain). The five layers connect launch records to market and network activity, dated news, platform rules and macroeconomic series. Each layer has its own observation dates. The pilot checks trades on a stratified sample. Complete histories for all launches require additional follow-up.

[Manuscript](https://github.com/sunshineluyao/WEB3AI4IO-SD-paper) · [Frozen source, 379fa57b](https://github.com/Global-Nomad-Nexus/Web3AI4IO-SD-Template/tree/379fa57b7a29d1a69693ab3b8d17f3943933acb8) · [Table inventory](release/table_manifest.csv) · [Variable dictionary](release/variable_dictionary.csv) · [Data governance and permissions](release/governance.md)

The [original 210-address protocol](release/trade-followup.md) specifies how to adjudicate venue links, first trades and observation gaps before choosing a follow-up route.

Read the [42-table rights register](release/rights_manifest.csv) and [dataset card](release/metadata/README.md) for the distinction between the paper inventory and the 19 tables eligible for this candidate distribution. The [release check](release/governance.md#file-level-review-and-reproducible-dry-run) can be repeated without Hugging Face credentials.

## Compare the three platforms offline

Run from the repository root. Both commands use the Python standard library and require no API keys. The first reads 21 counts derived from chain-qualified launch records. It calculates each platform’s share and the Herfindahl–Hirschman index, the sum of the squared shares across the three observed platforms. This is a measure of issuance concentration within the cohort. A conclusion about market power would also require a relevant market definition.

```sh
python3 reproduce/compare_issuance.py
python3 reproduce/plan_event_week.py 2026-10-14 2026-10-16
```

The second command reads the [frozen scope and coverage receipt](validation/creation_coverage.csv). It marks three completed chain-days on 14 October for reuse and flags the six later chain-days for acquisition and verification. Under the same creation definition, a researcher can cache accepted days and query overlapping windows incrementally. For a new protocol version or changed factory address, verify the scope again. This command plans issuance coverage. Rule versions, economic release vintages and trading follow-up carry separate evidence requirements.

| Workload | What can be measured |
| --- | --- |
| Historical collection | The [archived formal invocation](validation/collection-invocation.json) records 437 network requests, 7,900 RPC elements and 4,682 seconds. These figures describe that invocation only. |
| Reader’s comparison | After a clone, the concentration calculation reads one 574-byte CSV locally. |
| Repeat event window | The planner reports the chain-days that still require acquisition. Query volume and elapsed time for a future window can be measured once those dates are acquired. |

## Restore the 15 core and 27 ecosystem tables

Use Python 3.11 or newer for the reader tools. Provide a writable volume with space for multiple gigabytes. The first command downloads the selected, checksum-pinned dependencies from the historical source and reuses verified cached files on subsequent runs. The second assembles the published CSVs into a new output directory, restoring split files and the creation-events alias. Existing output directories are preserved.

```sh
python3 reproduce/fetch_inputs.py --cache work/source --scope all
python3 reproduce/tables.py restore --source work/source --out work/tables --scope all
```

For the four original manuscript panels only, use `--scope panels` in both commands. To regenerate the ecosystem tables from their 493 archived inputs and compare the results with the frozen CSVs, run the following after fetching the ecosystem scope. Inspect `verification.json` for byte equality and the original field-level comparison. The command returns a nonzero exit status when any table misses its declared criterion, after writing all output files.

```sh
python3 reproduce/tables.py rebuild-ecosystem --source work/source --out work/eco-rebuilt
```

For **independent reconstruction**, follow the [native input replay and PDF verification procedure](reproduce/REBUILD.md). It pins the 1.89 GB evidence capsule and separates values derived from it from six preserved market input tables.

## Verification relative to the frozen release

| Evidence | Independent result |
| --- | --- |
| [15 core CSVs](validation/core-rebuild.json) | Eight distinct tables are regenerated, one file aliases the creation table, and six market tables are preserved inputs. All 15 match the frozen reference in rows, schema, bytes and SHA-256. |
| [27 ecosystem CSVs](validation/ecosystem-rebuild.json) | Of 27 rebuilt tables, 25 are byte-identical and the Solana hourly RPC estimate passes its original numeric tolerance. One BNB/USDC hourly log return differs in its last digit under the published exact-match rule. |
| [Four original manuscript panels](validation/paper-panels.json) | The 74 derived counts and timing statistics agree with the original PDF marks within 0.01 point. The original PDFs are pinned separately in the audit instructions. |

## Recalculate the four empirical figure panels

Set up the pinned plotting dependency in a virtual environment. The script derives the figure values from the restored or independently reconstructed core tables and the frozen mapping review. It compares 74 values to the figure reference and writes four new PDFs.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r reproduce/requirements-figures.txt
python reproduce/panels.py --core work/tables/core --source work/source --out work/panels
```

The [six-panel reuse gallery](gallery/README.md) gives readers three worked applications and three designs requiring additional evidence. The observed panels use the release as supplied. The prediction, causal and policy-learning examples identify follow-up, credible comparisons and policy support that a future dataset would need.

