"""Place seven vector panels as separately movable images in an editable draw.io page."""
import argparse
import base64
from pathlib import Path
import xml.etree.ElementTree as ET

PANELS = {
    "A1": (12, 12, 624, 146), "A2": (12, 168, 302, 162), "B": (334, 168, 302, 162),
    "C": (12, 340, 302, 162), "D": (334, 340, 302, 162),
    "E": (12, 512, 302, 162), "F": (334, 512, 302, 162),
}


def geometry(cell, box):
    ET.SubElement(cell, "mxGeometry", dict(zip(("x", "y", "width", "height"), map(str, box)), **{"as": "geometry"}))


def assemble(source, output):
    root = ET.Element("mxfile", host="app.diagrams.net", type="device")
    page = ET.SubElement(root, "diagram", id="market-formation", name="Market formation")
    model = ET.SubElement(page, "mxGraphModel", grid="0", page="1", pageScale="1", pageWidth="648", pageHeight="686", background="#ffffff")
    cells = ET.SubElement(model, "root")
    ET.SubElement(cells, "mxCell", id="0")
    ET.SubElement(cells, "mxCell", id="1", parent="0")
    background = ET.SubElement(cells, "mxCell", id="paper", parent="1", vertex="1", style="rect;fillColor=#ffffff;strokeColor=none;movable=0;resizable=0;deletable=0;")
    geometry(background, (0, 0, 648, 686))
    for panel, box in PANELS.items():
        image = (source / (panel + ".svg")).read_bytes()
        if ET.fromstring(image).tag != "{http://www.w3.org/2000/svg}svg":
            raise ValueError(f"Missing vector image for {panel}")
        uri = "data:image/svg+xml," + base64.b64encode(image).decode()
        obj = ET.SubElement(cells, "object", id=panel, label="", panel=panel, source="panels/" + panel + ".svg")
        cell = ET.SubElement(obj, "mxCell", vertex="1", parent="1",
                             style="shape=image;verticalLabelPosition=bottom;aspect=fixed;imageAspect=1;image=" + uri + ";")
        geometry(cell, box)
    output.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(output, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panels", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    assemble(args.panels, args.out)
