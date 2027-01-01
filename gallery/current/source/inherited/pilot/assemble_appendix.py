"""Recreate the three archived appendix diagrams and their five selectable panel assets."""
import argparse
import hashlib
import json
from pathlib import Path

import pymupdf as pdf

from assemble_empirical import export, layout, render_panel

HERE = Path(__file__).resolve().parent
SHA256 = {
    "fig6_research_roadmap": "8c632478f5e176b61ea6a8b2d295110b3c37f8a9610c9658b023f649b09be053",
    "fig2_six_table_relations": "e32f550d63e6b95f0a3a2297b02cc0ab307522a3aa4d56a8fc8fc8b8c4478b36",
    "fig3_overview": "172865a74100963938a94775b6115b9893d827f0afa28dc69a8741032a77f12f",
}
PANELS = {
    "fig6_research_roadmap": ["research-roadmap"],
    "fig2_six_table_relations": ["pilot-relations"],
    "fig3_overview": ["pilot-a", "pilot-b", "pilot-c"],
}

def verify_pixels(target, inputs, stem):
    with pdf.open(target) as figure, pdf.open(inputs / (stem + ".pdf")) as original:
        if figure[0].rect != original[0].rect:
            raise ValueError(f"Dimensions changed: {stem}")
        # Validate whole print geometry, including the seams between the panels.
        actual = figure[0].get_pixmap(matrix=pdf.Matrix(3, 3))
        source = original[0].get_pixmap(matrix=pdf.Matrix(3, 3))
        a,b = actual.samples,source.samples
        delta = 0 if a==b else max(abs(x-y) for x,y in zip(a,b))
        if delta > 2:
            raise ValueError(f"Rendering changed: {stem}, {delta}/255")
        label = {"fig6_research_roadmap": "Research question", "fig2_six_table_relations": "coverage_ledger",
                 "fig3_overview": "3,216"}[stem]
        if label.casefold() not in figure[0].get_text().casefold():
            raise ValueError(f"Missing expected panel text: {stem}")
        return delta

def assemble(inputs, out):
    panels = out / "panels"
    panels.mkdir(parents=True, exist_ok=True)
    receipt = {}
    for stem,names in PANELS.items():
        source = inputs / (stem + ".pdf")
        if hashlib.sha256(source.read_bytes()).hexdigest() != SHA256[stem]:
            raise ValueError(f"Unexpected authored artwork: {source}")
        with pdf.open(source) as figure:
            _, _, width, height = figure[0].rect
        if len(names) == 1:
            boxes = [(0,0,width,height)]
        else:
            # The two seams fall in unprinted space between a and b/c and between b and c.
            boxes = [(0,0,width,115), (0,115,248,height), (248,115,width,height)]
        positions = []
        for name, (x0,y0,x1,y1) in zip(names,boxes):
            box = (x0,y0,x1,y1)
            render_panel(panels/(name+".pdf"),source,box,x1-x0)
            positions.append((name,x0,y0,x1-x0,y1-y0))
        diagram = out/(stem+".drawio")
        layout(panels, (width,height), positions, diagram)
        target = out/(stem+".pdf")
        export(diagram,panels,target)
        receipt[stem] = {"source_sha256":SHA256[stem],"panel_ids":names,
                         "max_channel_difference_216dpi":verify_pixels(target,inputs,stem)}
    (out/"appendix-figure-receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
    return receipt

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs",type=Path,default=HERE/"authored")
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    print(json.dumps(assemble(args.inputs,args.out),indent=2))
