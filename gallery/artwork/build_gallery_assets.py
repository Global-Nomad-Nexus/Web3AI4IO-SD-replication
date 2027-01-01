"""Build all Figure 3–5 panels and their separately editable diagrams.net layouts."""
import argparse
import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pymupdf as pdf

from assemble_empirical import compose, export
from draw_address_inset import render as render_inset
from verify_plates import check

HERE=Path(__file__).resolve().parent
GALLERY=HERE.parent
REPO=GALLERY.parent


def numeric_redraw(out, values_path):
    sys.path.insert(0,str(REPO/"reproduce"))
    from panels import PANELS, draw
    with values_path.open(encoding="utf8",newline="") as source:
        rows=list(csv.DictReader(source))
    values={}
    for row in rows:
        value=row["value"]
        key=tuple(row[k] for k in ("panel","series","statistic"))
        if key in values:
            raise ValueError(f"Duplicate audit record: {key}")
        values[key]=int(value) if value.isdigit() else float(value)
    if len(values)!=74 or {key[0] for key in values}!=set(PANELS):
        raise ValueError("The Figure 4 numerical replay requires four charts and 74 audited quantities")
    out.mkdir(parents=True,exist_ok=True)
    draw(values,out)
    for tag,stem in zip(("4b","4c","4d","4e"),PANELS):
        target=out/(tag+".pdf")
        (out/(stem+".pdf")).replace(target)
        with pdf.open(target) as doc:
            target.with_suffix(".svg").write_text(doc[0].get_svg_image(text_as_path=True),encoding="utf8")


def plot_linkage(out):
    subprocess.run([sys.executable,str(HERE/"data_structure.py"),str(out)],check=True)


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    inputs=out/"source"
    inputs.mkdir(exist_ok=True)
    for p in (HERE/"authored").glob("*.pdf"):
        shutil.copyfile(p,inputs/p.name)
    plot_linkage(inputs/"fig_data_structure.pdf")
    render_inset(inputs/"address_payment_inset.pdf")
    compose(inputs,out)
    numeric_redraw(out/"numeric_redraw",REPO/"validation/paper_panel_values.csv")
    # Run the recorded and illustrative usage panels in separate interpreters
    # to isolate their Matplotlib styles and module search paths.
    reuse=out/"reuse"
    subprocess.run([sys.executable,str(GALLERY/"render_gallery.py"),"--out-dir",str(reuse)],check=True)
    panels=reuse/"panels"
    diagram=out/"fig_reuse_gallery.drawio"
    subprocess.run([sys.executable,str(GALLERY/"assemble_drawio.py"),"--panels",str(panels),"--out",str(diagram)],check=True)
    export(diagram,panels,out/"fig_reuse_gallery.pdf",scale=.75)
    mapping={"A1":"5a1","A2":"5a2","B":"5b","C":"5c","D":"5d","E":"5e","F":"5f"}
    for old,new in mapping.items():
        for ext in ("pdf","svg"):
            shutil.copyfile(panels/f"{old}.{ext}",out/"panels"/f"{new}.{ext}")
    summary={"fig_address_activity":["3a","3b","3c","3d"],
             "fig_coverage_gallery":["4a","4b","4c","4d","4e"],
             "fig_reuse_gallery":list(mapping.values()),
             "additional_independent_plot_redraws":["4b","4c","4d","4e"],"audited_numeric_marks":74}
    for stem,tags in list(summary.items())[:3]:
        with pdf.open(out/(stem+".pdf")) as d:
            if len(d)!=1 or d[0].get_images() or len(d[0].get_drawings())<1:
                raise ValueError(f"Expected one complete vector plate: {stem}")
        for tag in tags:
            with pdf.open(out/"panels"/(tag+".pdf")) as d:
                if len(d)!=1 or not d[0].get_drawings():
                    raise ValueError(f"Missing drawn panel {tag}")
    (out/"panel-index.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf8")
    receipt = check(out)
    (out/"validation.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf8")
    print(f"Three complete plates, 16 individual panels, and four additional numerical redraws: {out}")


if __name__=="__main__":
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("--out",type=Path,required=True)
    build(cmd.parse_args().out.resolve())
