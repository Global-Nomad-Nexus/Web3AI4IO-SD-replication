# Appendix research roadmap and pilot figures

The research roadmap reproduces seven questions in five fields from the authors' pre-revision manuscript. Filled markers identify resources used in that edition and open markers identify additional observations. The two September Solana pilot figures preserve the historical schema and the earlier observation cohort. The overview's first panel counts candidate events in ten-minute bins, the second uses 1,248 scheduled candidates at each checkpoint, and the third uses 3,216 observed responses. These are pilot denominators.

From the repository root, run the command below using the same PyMuPDF environment as the main-figure workflow.

```sh
python gallery/artwork/assemble_appendix.py --out work/appendix-figures
```

The five source-exact panel exports are `research-roadmap`, `pilot-relations`, `pilot-a`, `pilot-b` and `pilot-c` in `work/appendix-figures/panels/`. Each has vector PDF and SVG versions. Their three draw.io masters and print PDFs are in `work/appendix-figures/`. A 216 dpi whole-figure comparison includes the boundaries between panels. To export after moving or resizing a panel, use the edited draw.io geometry with its original PDF panel assets.

```sh
python gallery/artwork/assemble_empirical.py --diagram work/appendix-figures/fig3_overview.drawio --inputs work/appendix-figures/panels --out work/pilot-overview-edited.pdf
```

The sources are the authors' three selected standalone vector figures. The two pilot files match the historic manuscript revision `ea4d3eb11dcc4984fe88d8ee87e2262d675486bb`. The roadmap retains the original Figure 6 drawing from the 31-page author manuscript (page 13; reference PDF SHA-256 `ce571516fb4740f086d05a4ac2bb9448d479847fd691f9da5238cc995f41def4`). This workflow reproduces published artwork. It does not recollect observations. No private-repository credentials, network services or Hugging Face token are required after the public code and Python dependency have been installed.
