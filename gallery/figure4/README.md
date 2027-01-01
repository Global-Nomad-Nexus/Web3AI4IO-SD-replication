# Market entry, structure and dynamics

[Vector PDF](Web3AI4IO-Figure-4.pdf) · [Editable layout](Web3AI4IO-Figure-4.drawio) · [Public inputs](../../hub/dataset/products) · [Reconstruction guide](../../reproduce/token_age/README.md)

Panel a distinguishes direct inputs from context across five data layers. The registry supplies creation records for every product. Separately verified trades extend the token-age panel. The nine prediction-market linkage tables belong to the 42-table inventory.

| Panel | Observation dimension | Market question | Reading the evidence |
|---|---|---|---|
| b · Token-age panel | Individual evolution | Market entry | Among 210 sampled tokens, 151 had a purchase at creation and 84 traded outside the creation transaction on day one. Both occurred for 67 tokens, giving 168 distinct tokens. Each day covers a separate 24-hour interval. The 4,668-token metadata history is a separate Solana sample. |
| c · Temporal networks | Collective organisation | Market structure | All 367,373 launches form 167,136 weighted address–hour links. Each hourly series is scaled to its own peak. The Herfindahl–Hirschman index sums squared weekly address shares within each platform. Adjacent-day overlap averages six Jaccard indices. The last column measures the share of launches by addresses active on every date. |
| d · Calendar-event panel | Environmental change | Market dynamics | The panel covers 12,240 platform-minutes. The Base bridge notice uses 24 hours per side and the US inflation release uses 10. The minute containing the announcement starts the second window. Percentage changes compare launch counts and have a descriptive interpretation. |

## Rebuild offline

From the repository root, run the following commands with Python 3.12, Matplotlib 3.10.8 and ReportLab 4.4.10. The fonts and their licence are included. The first command checks the compact summary in [gallery.json](gallery.json). The second reads the data products and inventories, including the hourly series and concentration table. The last regenerates the vector PDF and the editable layout.

~~~bash
python3 reproduce/token_age/summarize.py
python3 gallery/figure4/measure.py
python3 gallery/figure4/gallery.py
~~~

The [coverage and timing diagnostics](../current/layouts/fig_coverage_gallery.drawio) appear in Appendix Figure A4.

## Reading the visual encodings

The matrix in panel a distinguishes inputs, contextual information and inapplicable cells. In the alluvial diagram in b, every sampled token follows one path. The colour at the right endpoint indicates whether a separate trade occurred on day one. Width counts tokens at both endpoints. The same token can appear in both the entry and exclusion columns of the adjacent table.

The profiles in c use the 168 raw hourly counts for each platform with the maximum set separately. Compare timing across rows. Compare absolute volumes in the table. The rings use a common denominator of all launches on the respective platform. In d the two sets of signed lollipops have one shared zero and the same scale, with raw launch counts immediately to the left.

Matplotlib constructs the paths and annular sectors. ReportLab preserves text and vector geometry in the PDF. Each flow, profile and ring segment is a separate diagrams.net stencil. Edit the text directly or regenerate the geometry from the inputs. The equivalent Space views are selectable under Figure 4 with the Paper view button.
