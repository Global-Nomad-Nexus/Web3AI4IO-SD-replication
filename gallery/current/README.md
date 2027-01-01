# Five disciplines, two time origins and temporal networks

[Open in Colab](https://colab.research.google.com/github/sunshineluyao/Web3AI4IO-SD-replication/blob/main/notebooks/reproduce_all_figures.ipynb) or start from the repository root in a Python 3.12 environment.

Install Inkscape, fontconfig, Liberation Sans and GNU C++17 with OpenMP first. On Ubuntu, install the packages inkscape, fontconfig, fonts-liberation and g++. The Colab notebook installs missing packages.

~~~sh
cd gallery/current
python -m pip install -r requirements-figures.txt
python source/restore_views.py cache
python source/two_clocks.py cache derived
python source/check_views.py
python source/view_dictionary.py
python source/temporal/rebuild.py cache/registry.csv derived
python source/build.py exports
~~~

The first data step retrieves exactly 11 checksum-pinned shards for the registry and metadata coverage at 379fa57b (104,558,501 compressed bytes). Allow at least 2 GB for the local cache. Use --offline after the cache is populated. The remaining steps do not call a blockchain endpoint. Only missing files are requested. A checksum mismatch stops the run.

The builder writes twelve sheets and 54 SVG/PDF components. Figures 5 and A1 each span two sheets. Under exports/network, two additional diagrams.net boards provide 23 movable objects. Open [Figure 5a1–a3](fig_reuse_gallery.pdf), [Figure 5b–f](fig_inquiry_examples.pdf), the [roadmap](fig_inquiry_matrix.pdf) or the [complete index](../FIGURES.md).

## What to compare

Weekly issuance shares can conceal a short burst. For each platform Figure 5a3 groups all addresses by active dates and membership in the deepest address–hour core. Bars include every launch by those members. The HHI counts all active addresses that day. End-of-week membership uses future observations relative to any earlier forecast.

Recreate Appendix Fig. A2 locally from the registry. Follow weekly members through 168 hours and independently find the core each day. Vary bin width and compare two sets of degree-preserving swaps. [Read the methods and references](source/temporal/README.md) or [inspect the fields](source/temporal/dictionary.csv). The small rank table is kept for the earlier example.

## Evidence and access

The registry and metadata have reconstruction-only status in the [rights register](../../release/rights_manifest.csv). This folder distributes scripts, plot assets and summary inputs. Reconstructed tables are local. Do not add the local cache or link addresses to individuals. The plotting inputs preserve aggregate validation results and the pilot split, with no live collection. The notebook verifies the seven-day comparison, the 24 concentration profiles, event bins and metadata age counts. It does not independently recover complete transaction histories or estimate a treatment effect. The full 15 + 27 inventory and the figure views have separate denominators.

Keep source/temporal/sample.json, the cache, swap outputs and exports in a local workspace. Rare hourly patterns may link back to an address. A role alone cannot establish ownership or interaction between addresses.
