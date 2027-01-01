# Rebuild the frozen dataset and check the four manuscript panels

All commands start at the repository root. The creation cohort and ecosystem reference revision is `379fa57b7a29d1a69693ab3b8d17f3943933acb8` of `Global-Nomad-Nexus/Web3AI4IO-SD-Template`. A lightweight reconstruction from released CSV shards is also available in the main README. The procedure below starts from the more detailed inputs.

## Creation cohort and historical context

On Linux, use Python 3.14.2 and the pinned ABI dependencies. Allow approximately 12 GB of free storage, including the 1.89 GB compressed capsule. Use a filesystem that supports hard links. The prepare command downloads the capsule from the tagged GitHub release and three checksum-locked files from the fixed commit. It accepts an already populated cache with matching checksums. The build command runs offline and requires a new output directory.

```bash
python3.14 -m venv .venv-core
.venv-core/bin/python -m pip install -r reproduce/requirements-core.txt
.venv-core/bin/python reproduce/rebuild_core.py prepare --source cache/native
.venv-core/bin/python reproduce/rebuild_core.py build --source cache/native --out build/native
```

The starting evidence comprises archived, normalized program instructions and event logs plus frozen historical summaries. The independent run derives eight distinct tables, exposes a ninth as the registry alias, and verifies all six frozen market inputs. The receipt checks SHA-256, row counts, column order, and byte lengths for all 15 CSVs. It also reports the upstream pipeline's integrity checks. No live provider account is needed. First trades, future pool activity, and historical HTTP response bodies are outside this reconstruction.

## Ecosystem tables

```bash
python reproduce/fetch_inputs.py --scope ecosystem --cache cache/ecosystem
python reproduce/tables.py rebuild-ecosystem --source cache/ecosystem --out build/ecosystem
```

The output contains 27 rebuilt tables and a machine-readable comparison. The command exits with status 1 when any table fails the published criterion. Preserve that exit status and consult `verification.json`. The BNB/USDC hourly price table differs in the last digit of one one-hour log return under an exact criterion. The Solana hourly RPC count table passes its published numeric criterion. The other 25 tables are byte-identical.

## Four published PDF panels

Use Python 3.12 in a separate environment for the vector-PDF audit. Obtain the four `fig2_`–`fig5_` PDFs from the manuscript's `figures/` directory (reference commit `6ceeaa1f81430abc0053a6218b5be658e7bbc0fe`). The script checks those file identities before comparing their vector geometry and labels with the fresh counts and quantiles. It also checks the fixed reviewer mapping decisions from the capsule.

```bash
python3.12 -m venv .venv-pdf
.venv-pdf/bin/python -m pip install -r reproduce/requirements-pdf-audit.txt
RUN=build/native/workspace/2026-10-27/registry_polymarket/p3/runs/formal_20261008_15_v6
.venv-pdf/bin/python reproduce/verify_panel_pdfs.py \
  --tables "$RUN/processed" --review-file "$RUN/configs/mapping_reviews.csv" \
  --paper-pdfs ../WEB3AI4IO-SD-paper/figures --source-stage 'rebuilt cohort and frozen market inputs' \
  --output build/paper-panels.json
```

The four panels contribute 21 daily counts, 21 market-outcome counts, 20 checkpoint timing statistics and 12 coverage segments. PDF geometry is evaluated within 0.01 point. The market coverage panel uses discovery-topic memberships for reviewed outcomes and price histories, and the adjudicated semantic category for eligible outcomes. These units may overlap. The appendix package's historical diagnostic figure is distinct from these four manuscript panels.
