# Reproduce a comparison, a figure or the tables

[Reading guide](../README.md) · [Seven stages](WORKFLOW.md) · [Measurement definitions](MEASUREMENTS.md) · [Data governance](../release/governance.md)

**Start with a fresh copy.** Use a CPU. A local check takes one small CSV per comparison. The full plotting route restores two archived inputs. The independent table audit requires a separate evidence package. Keep caches outside any public release.

~~~sh
git clone --depth 1 https://github.com/sunshineluyao/Web3AI4IO-SD-replication.git
cd Web3AI4IO-SD-replication
~~~

For the six main figures and the appendix, use [Colab](https://colab.research.google.com/github/sunshineluyao/Web3AI4IO-SD-replication/blob/main/notebooks/reproduce_all_figures.ipynb) or [run the same steps locally](../gallery/current/README.md). The notebook uses the two input tables and saved plot data, including the trade pilot. It regenerates the figures without collecting new trades. The [figure guide](../gallery/FIGURES.md) links to editable layouts.

## Compare the three platforms offline

Run from the repository root. The three checks use the Python standard library and require no API keys. The first reads 21 counts derived from chain-qualified launch records. It calculates each platform’s share and the Herfindahl–Hirschman index, the sum of the squared shares across the three observed platforms. This is a measure of issuance concentration within the cohort. A conclusion about market power would also require a relevant market definition.

```sh
python3 reproduce/compare_issuance.py
python3 reproduce/check_network.py
python3 reproduce/plan_event_week.py 2026-10-14 2026-10-16
```

The second command recalculates fractions and ratios from the reviewed aggregate table. Expect hourly ratios of 0.916, 0.900 and 1.260 in platform order. To recompute the networks and the 1,782 rewired graphs, use the [full figure route](../gallery/current/README.md).

The third command reads the [frozen scope and coverage receipt](../validation/creation_coverage.csv). It marks three completed chain-days on 14 October for reuse and flags the six later chain-days for acquisition and verification. Under the same creation definition, a researcher can cache accepted days and query overlapping windows incrementally. For a new protocol version or changed factory address, verify the scope again. This command plans issuance coverage. Rule versions, economic release vintages and trading follow-up carry separate evidence requirements.

| Workload | What can be measured |
| --- | --- |
| Historical collection | The [archived formal invocation](../validation/collection-invocation.json) records 437 network requests, 7,900 RPC elements and 4,682 seconds. These figures describe that invocation only. |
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

For **independent reconstruction**, follow the [native input replay and PDF verification procedure](../reproduce/REBUILD.md). It pins the 1.89 GB evidence capsule and separates values derived from it from six preserved market input tables.

## Verification relative to the frozen release

| Evidence | Independent result |
| --- | --- |
| [15 core CSVs](../validation/core-rebuild.json) | Eight distinct tables are regenerated, one file aliases the creation table, and six market tables are preserved inputs. All 15 match the frozen reference in rows, schema, bytes and SHA-256. |
| [27 ecosystem CSVs](../validation/ecosystem-rebuild.json) | Of 27 rebuilt tables, 25 are byte-identical and the Solana hourly RPC estimate passes its original numeric tolerance. One BNB/USDC hourly log return differs in its last digit under the published exact-match rule. |
| [Four original manuscript panels](../validation/paper-panels.json) | The 74 derived counts and timing statistics agree with the original PDF marks within 0.01 point. The original PDFs are pinned separately in the audit instructions. |

## Recalculate the four empirical figure panels

Set up the pinned plotting dependency in a virtual environment. The script derives the figure values from the restored or independently reconstructed core tables and the frozen mapping review. It compares 74 values to the figure reference and writes four new PDFs.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r reproduce/requirements-figures.txt
python reproduce/panels.py --core work/tables/core --source work/source --out work/panels
```
