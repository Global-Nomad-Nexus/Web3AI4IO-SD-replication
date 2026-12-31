"""Render the reading inset for the author's illustrated address network (Figure 3d)."""
import argparse
from copy import deepcopy
from pathlib import Path
import subprocess
from xml.etree import ElementTree as ET

import networkx as nx

INK = "#19324D"
COLORS = {"purchase": "#007F78", "sale": "#345BC5", "transfer": "#7950A8", "fee": "#C45418"}
ICON_SOURCE = Path(__file__).resolve().parent / "icons"
NODES = {
    "Fee recipient": (1, 73, "#FDF3E9", COLORS["fee"], "coins"),
    "Pool": (111, 50, "#E7F3F0", COLORS["purchase"], "coins"),
    "Wallet B": (220, 57, "#EAF0F6", INK, "wallet"),
    "Wallet C": (322, 56, "#EAF0F6", INK, "wallet"),
    "Wallet D": (414, 53, "#EAF0F6", INK, "wallet"),
}
# SVG positions are paired with explicit source, destination, and economic role.
EDGES = [
    ("Pool", "Fee recipient", "fee", "Fee", "M110 54 H76", 93, 47),
    ("Wallet B", "Pool", "purchase", "Purchase payment", "M223 45 C207 29 169 29 153 45", 189, 26),
    ("Pool", "Wallet B", "sale", "Sale proceeds", "M153 63 C170 78 206 78 223 63", 189, 85),
    ("Wallet B", "Wallet C", "transfer", "Transfer", "M278 54 H321", 300, 45),
    ("Wallet C", "Wallet D", "transfer", "Transfer", "M379 54 H412", 396, 45),
]


def add(parent, tag, text=None, **attrs):
    element = ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})
    element.text = text
    return element


def check_graph():
    graph = nx.DiGraph()
    graph.add_nodes_from(NODES)
    for source, target, role, *_ in EDGES:
        graph.add_edge(source, target, role=role)
    assert graph.number_of_nodes() == 5 and graph.number_of_edges() == 5
    assert graph["Wallet B"]["Pool"]["role"] == "purchase" and graph["Pool"]["Wallet B"]["role"] == "sale"
    assert nx.shortest_path(graph, "Wallet B", "Wallet D") == ["Wallet B", "Wallet C", "Wallet D"]
    assert set(graph.predecessors("Fee recipient")) == {"Pool"} and graph.out_degree("Fee recipient") == 0


def icon(parent, name, x, y, color):
    source = ET.parse(ICON_SOURCE / (name + ".svg")).getroot()
    group = add(parent, "g", transform=f"translate({x} {y}) scale(0.37)",
                fill="none", stroke=color, stroke_width="2", stroke_linecap="round", stroke_linejoin="round")
    for element in source:
        if element.tag.split("}")[-1] in {"circle","path","rect","line","polyline","polygon","ellipse"}:
            child = deepcopy(element)
            child.tag = child.tag.split("}")[-1]
            group.append(child)


def render(output):
    check_graph()
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width="468pt", height="88pt",
                      viewBox="0 0 468 88")
    add(root, "title", "Reading a payment path")
    add(root, "desc", "Wallet B pays the pool on a purchase. The pool pays B on a sale and pays the fee recipient. B pays C and C pays D. Arrows indicate direction without encoding amounts.")
    defs = add(root, "defs")
    for role, color in COLORS.items():
        marker = add(defs, "marker", id=role, viewBox="0 0 8 8", refX="7.2", refY="4",
                     markerWidth="5.5", markerHeight="5.5", orient="auto", markerUnits="userSpaceOnUse")
        add(marker,"path",d="M0.4 0.5 L7.8 4 L0.4 7.5 L2.0 4 Z",fill=color)
    root.set("font-family", "Liberation Sans, Arial, sans-serif")
    add(root,"rect",x=0,y=0,width=468,height=88,fill="white")
    add(root,"line",x1=0,y1=.5,x2=468,y2=.5,stroke="#CAD7DF",stroke_width=.85)
    add(root,"text","d",x=1,y=14,fill=INK,font_weight="bold",font_size=11)
    add(root,"text","Reading a payment path",x=15,y=14,fill=INK,font_weight="bold",font_size=10.8)
    for _, _, role, label, path, x, y in EDGES:
        add(root,"path",d=path,fill="none",stroke=COLORS[role],stroke_width=1.55,
            stroke_linecap="round",marker_end=f"url(#{role})")
        add(root,"text",label,x=x,y=y,text_anchor="middle",fill=INK,font_size=8)
    for name, (x, width, fill, border, mark) in NODES.items():
        add(root,"rect",x=x,y=46,width=width,height=16,rx=6,fill=fill,stroke=border,stroke_width=.9)
        icon(root,mark,x+3.8,49.6,border)
        add(root,"text",name,x=x+15.4,y=57,fill=INK,font_weight="bold",font_size=8)
    output.parent.mkdir(parents=True,exist_ok=True)
    svg = output.with_suffix(".svg")
    ET.indent(root)
    ET.ElementTree(root).write(svg, encoding="utf-8", xml_declaration=True)
    subprocess.run(["inkscape",str(svg),"--export-type=pdf","--export-filename="+str(output.with_suffix(".pdf"))],check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    render(parser.parse_args().out)
