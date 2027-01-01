# Five disciplines, two time origins and temporal networks

[Open in Colab](https://colab.research.google.com/github/sunshineluyao/Web3AI4IO-SD-replication/blob/main/notebooks/reproduce_all_figures.ipynb) or start from the repository root in a Python 3.12 environment.

```sh
cd gallery/current
python -m pip install -r requirements-figures.txt
python source/restore_views.py cache
python source/two_clocks.py cache derived
python source/check_views.py
python source/view_dictionary.py
python source/build.py exports
```

The first data step retrieves exactly 11 checksum-pinned shards for the registry and metadata coverage at 379fa57b (104,558,501 compressed bytes). Allow at least 1 GB for the local cache. Use --offline after the cache is populated. The remaining steps do not call a blockchain endpoint. Only missing files are requested. A checksum mismatch stops the run.

The builder places the ten plates under exports/plates and writes 56 SVG and PDF components, ten diagrams.net layouts and a 25-question CSV. To inspect the current figures without a download of the source tables, open [Figure 5](fig_reuse_gallery.pdf) or [Figure A1c,d](fig_inquiry_matrix.pdf). See the [complete index](../FIGURES.md).

## What to compare

A date node represents one UTC date on one platform. An edge records at least one launch performed by an address in that platform's recorded role. Its width indicates a count class. The two addresses with the most launches over the completed week occupy ranks A and B. Their ranks are descriptive and cannot be used as predictors earlier in the same week.

The weekly_presence view tabulates seven-day activity patterns. For each adjacent pair of dates, sum addresses present on both, then divide by the number present on either. Average the six ratios. To measure persistent issuance, divide launches from the seven-day group by all launches. These full-cohort quantities are reported alongside the selected ranks. Address roles need not map to different people. The diagram does not measure transfers, ownership or control.

## Evidence and access

The registry and metadata have reconstruction-only status in the [rights register](../../release/rights_manifest.csv). This folder distributes scripts, plot assets and summary inputs. Reconstructed tables are local. Do not add the local cache or link addresses to individuals. The plotting inputs preserve aggregate validation results and the pilot split, with no live collection. The notebook verifies the seven-day comparison, the 24 concentration profiles, event bins and metadata age counts. It does not independently recover complete transaction histories or estimate a treatment effect. The full 15 + 27 inventory and the figure views have separate denominators.
