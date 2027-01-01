# Figures 5e and A2 | From an issuance burst to a recurring group

The first plate asks whether the same addresses issue in shared hours. The second checks how this description depends on the clock. A large daily share can reflect a burst by an address that never returns.

## Observations and interpretation

All 367,373 successful creations in the seven UTC days starting 8 October 2026 contribute. Each platform uses its native creator role. On Pump.fun this is the recorded creator argument, on Clanker it is tokenAdmin and on Four.meme it is TokenCreate.creator. The 100,111 address–platform pairs do not count distinct people or firms. No cross-chain linkage is assumed.

Build a separate simple bipartite graph per platform with a node for each recorded address and for each active hour. Connect the pair once if the address issued in that hour, irrespective of the number of launches. The three graphs contain 167,136 distinct address–hour edges over 502 active platform–hours. Both empty Clanker hours remain visible in the 168-hour display.

NetworkX core_number and k_core give the deepest nonempty induced subgraph of minimum degree k. This is the symmetric (k,k) special case of bipartite core decomposition. An independent queue-based pruning pass verifies membership at k and emptiness at k+1. The procedure can return several components. We use the word core for this operational classification alone. Neither statistical evidence for a classical block core–periphery model nor relationships between people, common control, trading, risk or coordination follow. Raw k is sensitive to platform size, role definitions and bin width.

For display only, combine addresses with identical membership status and active dates. The 249 circles and 21 date squares carry 827 group–date links. Circle area is proportional to log(1 + addresses). Membership is computed before grouping. Geometry within the inner and outer regions is for readability. The underlying SVG has one selectable path for each link. The seven-day address totals, all 217 unstratified presence patterns, and daily HHI match the prior aggregate files.

Each weekly core contributes all launches of its addresses, including those outside the retained subgraph's hours. Share bars use all launches on the same date and platform. Herfindahl–Hirschman index (HHI) points are 10,000 times the sum of squared shares across all active addresses that day. The line panels have distinct vertical scales and a common zero. Read the labels for comparisons. End-of-week classification is retrospective and would leak future information into a within-week forecast.

The second plate shows all hourly presences of weekly core addresses. Rows follow lexicographic order of the binary activity sequence with earlier activity first. A separate estimate fits the deepest core to each date and platform from scratch. The ribbons indicate the number of shared addresses on adjacent dates. They do not trace longer paths. The visible number of daily core members can change discontinuously when the maximum k changes. In the time-bin check, 30, 60 and 120 minute bins start at UTC midnight.

## Descriptive reference networks

At each of three bin widths, two sets of 99 runs start from each observed network. Each double-edge proposal swaps hour endpoints only if the two new binary edges are absent, preserving both degree sequences. In one variant the second edge must belong to the same date as the first. This also preserves the active-hour count per address per day. A rejected proposal leaves the graph unchanged. The reported extrema use 20 proposals per observed edge. The CSV files also record an intermediate checkpoint after five proposals per edge. The rewired graphs have no token weights. Each run verifies row and column margins. The independent C++ routine also reproduces the three observed k values and core counts. No formal p-value, independent uniform draws, or mixing guarantee is claimed.

## Reproduce

From the folder containing source/ and derived/ follow the main build instructions. With the verified inputs in cache/ run

    python source/temporal/rebuild.py cache/registry.csv derived
    python source/build.py exports

Python 3.12, NetworkX 3.4.2, NumPy 2.3.5, PyMuPDF 1.26.6, Inkscape 1.4, Liberation Sans and GNU C++17 with OpenMP were used. The program checks the original digest, assigns temporary integers within platforms and clears the minute cache afterwards. It writes sample.json and six swap files to source/temporal. Only local reconstruction writes detailed activity grids. Different C++ standard libraries may map random numbers differently, changing range endpoints.

The exports/network folder contains both panels, an HTML explorer, SVGs and diagrams.net layouts, daily.csv, sensitivity.csv, comparison.csv, six swap files and [field definitions](dictionary.csv). The designs use 23 movable objects across two nested boards. Run design.py, timing.py, assemble.py and explorer.py here to generate the same files under art/ for editing. The design sources are in network-figure-manifest.json. The small address_day_edges table remains available for the rank example only. It never enters the algorithm.

Keep the cache, reconstructed inputs and detailed activity grids private until disclosure and source rights have been checked. An unusual pattern can be matched to public records even when no address is printed.

## How to compare platforms

At the same bin width, count each active address once. The share left after pruning at a fixed threshold of two measures the breadth of recurring activity. The share left at each platform’s deepest threshold answers a different question about membership at its own maximum. Hours stay out of both denominators.

For relative depth divide the observed maximum by the mean maximum of 99 rewired versions of that platform at the same width. The weekly comparison preserves both degree sequences. The within-day comparison also keeps each address’s daily activity totals in occupied bins. A ratio of 1 indicates the reference mean. This project adapts the logic of a random baseline to maximum core depth. It does not measure the rich-club coefficient. Inspect each width separately. For Four.meme the weekly ratio falls from 1.381 at 30 minutes to 1.003 at two hours.

Use the 20-proposal checkpoint for reporting and the 5-proposal checkpoint for sensitivity. They share seeds. These finite comparisons provide a benchmark without a mixing guarantee or a significance test.

## Method references

- Dorogovtsev, Goltsev and Mendes, 2006. [Relative size of a k-core](https://doi.org/10.1103/PhysRevLett.96.040601).
- Colizza et al., 2006. [Normalisation using a degree-preserving reference for rich-club ordering](https://doi.org/10.1038/nphys209).

- Alvarez-Hamelin, Dall’Asta, Barrat and Vespignani, 2005. [Large scale networks fingerprinting and visualization using the k-core decomposition](https://papers.nips.cc/paper_files/paper/2005/hash/b19aa25ff58940d974234b48391b9549-Abstract.html).
- [NetworkX k-core](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.core.k_core.html) and [bipartite cores](https://networkx.org/documentation/stable/auto_examples/algorithms/plot_bipartite_motif_abcore.html).
- Gionis et al., 2007. [Assessing data mining results via swap randomization](https://doi.org/10.1145/1297332.1297338).
- Borgatti and Everett, 2000. [Models of core/periphery structures](https://doi.org/10.1016/S0378-8733(99)00019-2). This is a distinct statistical model.

