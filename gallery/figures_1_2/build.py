"""Rebuild the article's issuance and lifecycle artwork, movable panels and numeric inputs."""
import argparse
import base64
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
from urllib.parse import quote, unquote
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape
import zlib

import pymupdf as pdf

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source"
ISSUANCE = "fig1_issuance_mechanisms.pdf"
LIFECYCLE = "fig_token_lifecycle.pdf"
HASHES = {
    ISSUANCE: "e9305fcf0542e34337956cde663276e424a51a0fea7c74aab01658539ab874c9",
    LIFECYCLE: "f9c7949f8df0a2105cbb991bbbd9530243ce3e6e15a5f30dfbaaa455e5d0fb99",
}
# Original PDF points, measured from the top left. Boundaries tile the artwork,
# including the common before/after divider and the curve-to-pool continuation.
LAYOUT = {
    1: (ISSUANCE, [
        ("header", "Before and after the first trade", (0, 0, 468, 17)),
        ("a", "Initial public offering", (0, 17, 468, 70)),
        ("b", "Initial coin offering", (0, 70, 468, 119)),
        ("c", "Token launch platform", (0, 119, 468, 177)),
        ("legend", "Independent third party, issuer or creator, contract rule", (0, 177, 468, 189.46)),
    ]),
    2: (LIFECYCLE, [
        ("a", "Token creation and creator incentives", (0, 0, 119, 204)),
        ("b", "Price on the SOL-paired bonding curve", (119, 0, 348, 204)),
        ("c", "Graduation or continued trading on the curve", (348, 0, 468, 204)),
        ("d", "Participants, payments and fees", (0, 204, 468, 324)),
        ("e", "Three launch platforms and cohort counts", (0, 324, 468, 399)),
        ("legend", "Roles, illustrative trade outlines and source style", (0, 399, 468, 410)),
    ]),
}
VIRTUAL_SOL = 30.0
VIRTUAL_TOKENS_M = 1073.0
SELL_OUT_M = 793.1


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def curve(sold_m):
    """Relative marginal price and cumulative SOL paid into a fee-free curve."""
    retained_m = VIRTUAL_TOKENS_M - sold_m
    return (VIRTUAL_TOKENS_M / retained_m) ** 2, VIRTUAL_SOL * sold_m / retained_m


def numerical_checks(source, daily, out):
    prices = []
    for i in range(794):
        relative, raised = curve(i)
        prices.append({"tokens_sold_millions": i, "relative_price": relative, "sol_raised": raised})
    end_price, end_sol = curve(SELL_OUT_M)
    prices.append({"tokens_sold_millions": SELL_OUT_M, "relative_price": end_price, "sol_raised": end_sol})
    write_csv(out / "figure2-b-curve.csv", prices)

    # Locate the price line by axes and drawing style; require all its PDF vertices
    # to agree with the constant-product curve at the displayed sales quantity.
    with pdf.open(source / LIFECYCLE) as document:
        paths = [item for item in document[0].get_drawings()
                 if item["type"] == "s" and item["rect"] is not None
                 and item["rect"].get_area() > 15000 and 1.79 < (item["width"] or 0) < 1.81
                 and all(segment[0] == "l" for segment in item["items"])]
        if len(paths) != 1:
            raise ValueError("Could not identify the original marginal-price line")
        vertices = [paths[0]["items"][0][1]] + [segment[2] for segment in paths[0]["items"]]
        errors = []
        for x, y in vertices:
            sold_m = (x - 146) / 180 * SELL_OUT_M
            relative, _ = curve(sold_m)
            expected_y = 178 - 138 * (relative - 1) / (end_price - 1)
            errors.append(abs(y - expected_y))
    maximum_error = max(errors)
    if len(vertices) != 38 or maximum_error >= .001:
        raise ValueError("Original figure diverges from its labelled pricing calculation")

    with daily.open(encoding="utf-8", newline="") as handle:
        observations = list(csv.DictReader(handle))
    expected_days = {f"2026-10-{i:02d}" for i in range(8,15)}
    totals = Counter()
    scopes = set()
    for row in observations:
        k = (row["date_utc"], row["platform"])
        if k in scopes or k[0] not in expected_days:
            raise ValueError("Unexpected or duplicate platform day")
        scopes.add(k)
        totals[k[1]] += int(row["creations"])
    expected = {"Pump.fun":330061, "Four.meme V2":35777, "Clanker":1535}
    expected_scopes = {(day, platform) for day in expected_days for platform in expected}
    if scopes != expected_scopes or totals != expected:
        raise ValueError("Counts do not reproduce the article's three cohort entries")
    write_csv(out/"figure2-e-launch-counts.csv",
              [{"platform":key,"creations":totals[key]} for key in expected])
    return {"source_daily_sha256":sha(daily.read_bytes()),"launches":dict(totals),
            "curve_vertices":len(vertices),"max_vertex_error_pdf_points":maximum_error,
            "at_500_million":{"relative_price":curve(500)[0],"sol_raised":curve(500)[1]},
            "at_sellout":{"tokens_sold_millions":SELL_OUT_M,"relative_price":end_price,"sol_raised":end_sol}}


def dimensions(box):
    left, top, right, bottom = box
    return {"x":str(left),"y":str(top),"width":format(right-left,".8g"),"height":format(bottom-top,".8g")}


def svg_for_panel(figure, box, title, dest):
    with pdf.open(figure) as document:
        p = document[0]
        clip = pdf.Rect(box)
        p.clip_to_rect(clip)
        p.set_cropbox(clip)
        # Removing excluded components before SVG export keeps each file local to
        # the selected slice and retains the embedded typeface as vector outlines.
        source = p.get_svg_image(text_as_path=True)
        marker = source.index(">") + 1
        source = source[:marker] + "<title>" + escape(title) + "</title>" + source[marker:]
        dest.write_text(source, encoding="utf-8")
        document.save(dest.with_suffix(".pdf"), garbage=4, deflate=True)


def write_board(number, width, height, panels, panel_dir, out):
    mx = ET.Element("mxfile",host="app.diagrams.net",type="device")
    page = ET.SubElement(mx,"diagram",id=f"author-figure-{number}",name=f"Figure {number}")
    model = ET.Element("mxGraphModel",grid="0",page="1",pageScale="1",
                       pageWidth=str(width),pageHeight=str(height),background="#ffffff")
    cells = ET.SubElement(model,"root")
    ET.SubElement(cells,"mxCell",id="0")
    ET.SubElement(cells,"mxCell",id="1",parent="0")
    backdrop = ET.SubElement(cells,"mxCell",id="paper",parent="1",vertex="1",
                             style="rect;fillColor=#ffffff;strokeColor=none;movable=0;resizable=0;deletable=0;")
    ET.SubElement(backdrop,"mxGeometry",dict(dimensions((0,0,width,height)),**{"as":"geometry"}))
    for key,title,box in panels:
        filename = f"figure{number}-{key}.svg"
        encoded = base64.b64encode((panel_dir / filename).read_bytes()).decode()
        obj = ET.SubElement(cells,"object",id=key,label="",panel=key,title=title,source="panels/"+filename)
        cell = ET.SubElement(obj,"mxCell",parent="1",vertex="1",
                             style="shape=image;aspect=fixed;imageAspect=1;image=data:image/svg+xml,"+encoded+";")
        ET.SubElement(cell,"mxGeometry",dict(dimensions(box),**{"as":"geometry"}))
    encoded = quote(ET.tostring(model,encoding="unicode"),safe="~()*!.'-").encode()
    compressor = zlib.compressobj(level=9,wbits=-15)
    page.text = base64.b64encode(compressor.compress(encoded)+compressor.flush()).decode()
    ET.ElementTree(mx).write(out,encoding="utf-8",xml_declaration=True)


def compose_native(board, panel_dir, out):
    """Use the geometry of the written, reopenable board for the native-PDF export."""
    encoded = ET.parse(board).getroot().find("diagram").text
    mx = ET.fromstring(unquote(zlib.decompress(base64.b64decode(encoded),-15).decode()))
    with pdf.open() as document:
        page = document.new_page(width=float(mx.get("pageWidth")),height=float(mx.get("pageHeight")))
        for object_node in mx.findall("./root/object"):
            cell = object_node.find("mxCell")
            g = cell.find("mxGeometry")
            x,y,w,h = [float(g.get(k,"0")) for k in ("x","y","width","height")]
            file = panel_dir/Path(object_node.get("source")).name
            payload = cell.get("style").split("data:image/svg+xml,")[1].split(";")[0]
            if base64.b64decode(payload) != file.read_bytes():
                raise ValueError("The board references a different vector panel")
            with pdf.open(file.with_suffix(".pdf")) as component:
                page.show_pdf_page(pdf.Rect(x,y,x+w,y+h),component)
        document.save(out,garbage=4,deflate=True)


def visual_difference(first, second):
    with pdf.open(first) as a, pdf.open(second) as b:
        aa = a[0].get_pixmap(matrix=pdf.Matrix(2,2))
        bb = b[0].get_pixmap(matrix=pdf.Matrix(2,2))
    if (aa.width,aa.height) != (bb.width,bb.height):
        raise ValueError("Output dimensions differ")
    diffs = [abs(x-y) for x,y in zip(aa.samples,bb.samples)]
    mean = sum(diffs)/len(diffs)
    fraction = sum(d>16 for d in diffs)/len(diffs)
    if mean>.25 or fraction>.002:
        raise ValueError(f"Material visual change: mean absolute channel error {mean:.3f}; fraction {fraction:.3f}")
    return {"width_px":aa.width,"height_px":aa.height,"mean_channel_difference":mean,
            "fraction_of_channels_differing_by_over_16":fraction}


def build(source, daily, output):
    for name,expected in HASHES.items():
        if sha((source/name).read_bytes())!=expected:
            raise ValueError(f"Original standalone figure hash mismatch: {name}")
    (output/"panels").mkdir(parents=True,exist_ok=True)
    report = {"numeric":numerical_checks(source,daily,output),"figures":{}}
    for number,(name,panels) in LAYOUT.items():
        figure = source/name
        with pdf.open(figure) as doc:
            w,h = doc[0].rect.width,doc[0].rect.height
        for key,title,box in panels:
            svg_for_panel(figure,box,title,output/"panels"/f"figure{number}-{key}.svg")
        board = output/f"figure{number}.drawio"
        write_board(number,w,h,panels,output/"panels",board)
        combined = output/f"figure{number}.pdf"
        compose_native(board,output/"panels",combined)
        report["figures"][number] = dict(authored_source_sha256=HASHES[name],
            layers=[p[0] for p in panels], visual_144dpi=visual_difference(figure,combined))
    (output/"verification.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",type=Path,default=SOURCE,help="Directory of the two supplied, single-figure PDFs")
    parser.add_argument("--daily",type=Path,default=ROOT.parent/"daily_creations.csv",help="The 21 frozen creation counts")
    parser.add_argument("--out",type=Path,required=True,help="Output directory for all figure artifacts")
    args=parser.parse_args()
    print(json.dumps(build(args.source,args.daily,args.out),indent=2))
