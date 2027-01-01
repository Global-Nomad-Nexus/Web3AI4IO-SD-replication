# Publication figures 3–5

Open a diagrams.net master to move, resize or replace any panel. The linked archives contain a PDF and SVG for each named panel. The PDFs preserve the authors’ native shaded graphics and embedded fonts. The SVGs provide movable and zoomable components in diagrams.net. Some SVG renderers approximate the original network’s soft shading with embedded image effects.

| Figure | Editable master | Download all panels | What the panels preserve or add |
|---|---|---|---|
| 3 · Address activity | [fig_address_activity.drawio](../fig_address_activity.drawio) | [figure3_panels.zip](figure3_panels.zip) | a Address network, b activity by token age and c comparison across tokens retain the authors’ artwork. In d, follow one wallet’s purchase, sale and transfers and the pool’s payment to the fee recipient. Arrows encode direction. |
| 4 · Launches and coverage | [fig_coverage_gallery.drawio](../fig_coverage_gallery.drawio) | [figure4_panels.zip](figure4_panels.zip) | a Creation evidence and linkage scopes, b launches per platform-day, c reviewed prediction-market outcomes, d checkpoint delays and e checkpoint collection states. Panels b–e preserve the authors’ four original October charts. |
| 5 · Research uses | [fig_reuse_gallery.drawio](../fig_reuse_gallery.drawio) | [figure5_panels.zip](figure5_panels.zip) | a1 Event calendar and a2 issuance concentration, b fee language, c scope memberships, d prediction calibration, e difference in differences and f policy design. The first four components use frozen records. Panels d and e use labelled synthetic examples, and f diagrams a research design. |

## Generate each panel and the three plates

Use Python 3.12 and Inkscape. The package pins the Python versions tested with this release. Run from the repository root.

```sh
python -m pip install -r gallery/artwork/requirements.txt
python gallery/artwork/build_gallery_assets.py --out work/plates
```

The build produces 16 PDFs and 16 SVGs in `work/plates/panels`, four additional numerical redraws in `work/plates/numeric_redraw`, three complete PDF figures and three drawings. Rebuilding from the public checkout uses local inputs. Each print PDF reads panel coordinates from its diagrams.net drawing and inserts the associated native PDF panel. The companion validation verifies the original figure streams, every original numerical chart’s axis and legend text, and a pixel-for-pixel comparison of Figure 3a–c at 144 dpi. The receipt is written to `work/plates/validation.json`.

The frozen aggregates for Figures 4b–e contain 74 keyed quantities in [paper_panel_values.csv](../../validation/paper_panel_values.csv). The numerical redraws use [panels.py](../../reproduce/panels.py) and render the charts from this table while the article edition retains the original artwork. Rebuilding the 74 quantities from underlying records follows the instructions in the [repository README](../../README.md). Figure 4a uses [the five-layer linkage diagram](data_structure.py). Figure 5 follows the local event calendar, scope mapping, platform counts and stated synthetic examples described in [the gallery guide](../README.md).

## Artwork, tools and accessibility

For Figure 3d, the [typed, directed graph](draw_address_inset.py) preserves the names and direction of five payment edges in the source illustration. NetworkX checks who pays whom before drawing. The labels identify each role even in grayscale. Teal denotes a purchase payment, blue denotes sale proceeds, violet denotes a wallet transfer and orange denotes a fee. The two wallet and coin symbols are from [Lucide 0.468.0](https://github.com/lucide-icons/lucide/tree/0.468.0/icons), with [Lucide’s ISC notice](icons/LICENSE-LUCIDE) and [the Feather MIT notice](icons/LICENSE-FEATHER). The original role illustrations and new Figure 5 icons suggest depth through layering. Ribbon widths, coordinates and quantitative axes retain their planar scales.

The authors’ [five single-figure PDF inputs](authored/) retain the drawings used in the reference manuscript. A PDF drawing stream identifies each input independently of the surrounding paper. In Figure 4, the whitespace beneath original axes is trimmed to fit the four plots at a shared physical width. All original labels remain within the panels. Figure 5 keeps the original October data windows and distinguishes the planned December follow-up by its dashed line and open marker.

For a graphical export from the pinned diagrams.net engine, use [export_drawio.py](../export_drawio.py). Install Python Playwright and its Chromium dependency for this additional route. Inkscape renders the resulting inline SVG as a sibling PDF.

```sh
python -m pip install playwright
python -m playwright install chromium
python gallery/export_drawio.py gallery/fig_address_activity.drawio --expected-panels 4 --out work/editor/figure3.svg
python gallery/export_drawio.py gallery/fig_coverage_gallery.drawio --expected-panels 5 --out work/editor/figure4.svg
python gallery/export_drawio.py gallery/fig_reuse_gallery.drawio --expected-panels 7 --out work/editor/figure5.svg
```

For the original address network, the native-PDF route reproduces the original shading and vector objects most faithfully. The diagrams.net export is a separate check on placement of all named panels.
