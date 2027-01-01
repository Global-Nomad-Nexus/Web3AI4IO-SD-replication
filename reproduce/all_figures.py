"""Recreate the article's five figures, three appendix diagrams and all component exports."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from urllib.parse import unquote
import xml.etree.ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile
import zlib

import pymupdf as pdf

REPO = Path(__file__).resolve().parents[1]
JOBS = {
    "mechanisms": "gallery/figures_1_2/build.py",
    "main": "gallery/artwork/build_gallery_assets.py",
    "appendix": "gallery/artwork/assemble_appendix.py",
}
# Source components, in reading order. In Figure 5 the original board labels
# are A1/A2 and B–F; the individual exports use the manuscript numbering.
PLATES = [
    ("1", "How assets reach a first trade", "mechanisms/figure1", [
        ("header", "figure1-header", "Steps before and after the first trade", "Legend"),
        ("a", "figure1-a", "Initial public offering", "Documentary synthesis"),
        ("b", "figure1-b", "Initial coin offering", "Documentary synthesis"),
        ("c", "figure1-c", "Token launch platform", "Documentary synthesis"),
        ("legend", "figure1-legend", "Parties responsible for each step", "Legend")]),
    ("2", "Token creation, trading and graduation", "mechanisms/figure2", [
        ("a", "figure2-a", "Creation and creator incentives", "Documentary synthesis"),
        ("b", "figure2-b", "Price on the SOL-paired bonding curve", "Protocol calculation"),
        ("c", "figure2-c", "Graduation or continued trading", "Documentary synthesis"),
        ("d", "figure2-d", "Who trades and who receives payment", "Illustrated mechanism"),
        ("e", "figure2-e", "Platform rules and issuance totals", "Recorded and documentary"),
        ("legend", "figure2-legend", "Roles and source conventions", "Legend")]),
    ("3", "Reading address activity", "main/fig_address_activity", [
        ("3a", "3a", "An address network", "Illustrative design"),
        ("3b", "3b", "Activity by token age", "Illustrative design"),
        ("3c", "3c", "Comparison across tokens", "Illustrative design"),
        ("3d", "3d", "Direction of a payment", "Illustrative design")]),
    ("4", "How records link and what they cover", "main/fig_coverage_gallery", [
        ("4a", "4a", "Linking a launch to its context", "Documented linkage"),
        ("4b", "4b", "Launches by platform and day", "Recorded"),
        ("4c", "4c", "Prediction-market outcomes by topic", "Recorded"),
        ("4d", "4d", "Checkpoint completion delays", "Recorded"),
        ("4e", "4e", "Collection states at each token age", "Recorded")]),
    ("5", "Ways to study market formation", "main/fig_reuse_gallery", [
        ("A1", "5a1", "Information available at launch", "Recorded and planned windows"),
        ("A2", "5a2", "Where issuance concentrates", "Recorded"),
        ("B", "5b", "Fee language in platform rules", "Recorded"),
        ("C", "5c", "Which chains share market context", "Recorded"),
        ("D", "5d", "Predicting trading at day 30", "Synthetic example"),
        ("E", "5e", "Comparisons around an event", "Synthetic example"),
        ("F", "5f", "Learning an adaptive fee rule", "Study design")]),
    ("Roadmap", "Research questions and additional evidence", "appendix/fig6_research_roadmap", [
        ("research-roadmap", "research-roadmap", "Research roadmap", "Study design")]),
    ("Pilot relations", "How the six pilot tables relate", "appendix/fig2_six_table_relations", [
        ("pilot-relations", "pilot-relations", "Keys and links between pilot tables", "Historical pilot")]),
    ("Pilot coverage", "When the pilot observed launches and metadata", "appendix/fig3_overview", [
        ("pilot-a", "pilot-a", "Events per ten minutes", "Historical pilot"),
        ("pilot-b", "pilot-b", "Observation states by token age", "Historical pilot"),
        ("pilot-c", "pilot-c", "Metadata field coverage", "Historical pilot")]),
]


def check_page(page, name):
    if page.rect.is_empty or page.rect.is_infinite:
        raise ValueError(f"Invalid page dimensions in {name}")
    scale = min(1.25, 400 / max(page.rect.width, page.rect.height))
    pix = page.get_pixmap(matrix=pdf.Matrix(scale, scale), colorspace=pdf.csGRAY, alpha=False)
    if sum(c < 235 for c in pix.samples) < 5:
        raise ValueError(f"No visible drawing in {name}")


def check_pdf(path):
    with pdf.open(path) as doc:
        if len(doc) != 1 or doc[0].get_images() or not doc[0].get_drawings():
            raise ValueError(f"Expected a single vector page in {path}")
        check_page(doc[0], path)


def check_svg(path):
    data = path.read_bytes()
    if ET.fromstring(data).tag != "{http://www.w3.org/2000/svg}svg":
        raise ValueError(f"Invalid SVG root: {path}")
    # Reopen the actual SVG as a separate document. A valid filename or XML
    # tree alone does not establish that the exported artwork renders.
    with pdf.open(stream=data, filetype="svg") as doc:
        check_page(doc[0], path)
    return data


def board_images(path):
    diagram = ET.parse(path).getroot().find("diagram")
    model = diagram.find("mxGraphModel")
    if model is None:
        data = zlib.decompress(base64.b64decode(diagram.text), wbits=-15)
        model = ET.fromstring(unquote(data.decode("ascii")))
    bounds = (float(model.get("pageWidth")), float(model.get("pageHeight")))
    images = {}
    for obj in model.findall("./root/object"):
        key = obj.get("panel")
        cell = obj.find("mxCell")
        g = cell.find("mxGeometry")
        x, y, w, h = (float(g.get(k, 0)) for k in ("x", "y", "width", "height"))
        if key in images or min(w, h) <= 0 or x < 0 or y < 0 or x+w > bounds[0]+.05 or y+h > bounds[1]+.05:
            raise ValueError(f"Invalid panel placement in {path}: {key}")
        uri = cell.get("style").split("image=data:image/svg+xml,", 1)[1].split(";", 1)[0]
        images[key] = base64.b64decode(uri, validate=True)
    return images


def git_revision():
    cmd = subprocess.run(["git", "rev-parse", "--show-toplevel", "HEAD"], cwd=REPO,
                         capture_output=True, text=True)
    lines = cmd.stdout.splitlines()
    if cmd.returncode == 0 and len(lines) == 2 and Path(lines[0]).resolve() == REPO:
        return lines[1]
    return None


def inventory(out):
    receipt = {"code_revision": git_revision(), "frozen_data_revision": "379fa57b",
               "plates": [], "panels": [], "redraws": []}
    for figure, title, location, components in PLATES:
        stem = out / location
        plate_pdf = stem.with_suffix(".pdf")
        plate_svg = stem.with_suffix(".svg")
        check_pdf(plate_pdf)
        with pdf.open(plate_pdf) as doc:
            plate_svg.write_text(doc[0].get_svg_image(text_as_path=True), encoding="utf8")
        check_svg(plate_svg)
        board = stem.with_suffix(".drawio")
        images = board_images(board)
        if set(images) != {key for key, *_ in components}:
            raise ValueError(f"Panel keys differ in {board}")
        receipt["plates"].append({"id": figure, "title": title, "stem": location,
                                  "panels":len(images), "board_sha256": hashlib.sha256(board.read_bytes()).hexdigest()})
        for key, file, description, evidence in components:
            prefix = stem.parent / "panels" / file
            check_pdf(prefix.with_suffix(".pdf"))
            svg = check_svg(prefix.with_suffix(".svg"))
            if images[key] != svg:
                raise ValueError(f"The board embeds different artwork for {file}")
            receipt["panels"].append({"id": file, "figure": figure, "title": description,
                                      "evidence": evidence, "stem": prefix.relative_to(out).as_posix(),
                                      "svg_sha256": hashlib.sha256(svg).hexdigest()})
    for tag in ("4b", "4c", "4d", "4e"):
        stem = out / "main/numeric_redraw" / tag
        check_pdf(stem.with_suffix(".pdf"))
        check_svg(stem.with_suffix(".svg"))
        receipt["redraws"].append(stem.relative_to(out).as_posix())
    if len(receipt["panels"]) != len({p["id"] for p in receipt["panels"]}) or len(receipt["panels"]) != 32:
        raise ValueError("The complete release must have 32 distinct components.")
    (out / "figure-index.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    return receipt


def archive(out, target):
    # Package only figure products and relevant evidence receipts. Raw data and
    # intermediate working copies of the PDFs are not part of this archive.
    included = {"figure-index.json", "mechanisms/verification.json", "mechanisms/figure2-b-curve.csv",
                "mechanisms/figure2-e-launch-counts.csv", "main/panel-index.json", "main/validation.json", "appendix/appendix-figure-receipt.json"}
    for _, _, stem, components in PLATES:
        included.update(stem + ext for ext in (".drawio", ".pdf", ".svg"))
        panel_dir = Path(stem).parent / "panels"
        for _, file, *_ in components:
            included.update((panel_dir / file).as_posix()+ext for ext in (".pdf", ".svg"))
    for tag in ("4b", "4c", "4d", "4e"):
        included.update("main/numeric_redraw/"+tag+ext for ext in (".pdf", ".svg"))
    from tempfile import NamedTemporaryFile
    target.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=target.parent, suffix=".zip", delete=False) as tmp:
        temporary = Path(tmp.name)
    try:
        with ZipFile(temporary, "w", ZIP_DEFLATED) as bundle:
            for name in sorted(included):
                bundle.write(out/name, name)
        with ZipFile(temporary) as bundle:
            bad = bundle.testzip()
            if bad is not None or set(bundle.namelist()) != included:
                raise ValueError(f"Incomplete archive: {bad}")
        os.replace(temporary, target)
    finally:
        temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True, help="New working directory")
    cli.add_argument("--verify-only", action="store_true", help="Repeat all asset and board checks on existing outputs")
    cli.add_argument("--zip", type=Path, help="Write a checked ZIP of figures, panels and receipts")
    args = cli.parse_args()
    output = args.out.resolve()
    if not args.verify_only:
        output.mkdir(parents=True, exist_ok=False)
        env = dict(os.environ, MPLBACKEND="Agg")
        for subdir, script in JOBS.items():
            subprocess.run([sys.executable, str(REPO/script), "--out", str(output/subdir)], check=True, cwd=REPO, env=env)
    results = inventory(output)
    if args.zip:
        archive(output, args.zip.resolve())
    print("Verified 32 PDF/SVG component pairs, eight PDF/SVG plates and their editable boards, and four numerical redraws.")
