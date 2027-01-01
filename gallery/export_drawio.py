"""Render the editable diagrams.net page using draw.io's pinned Graph renderer and Inkscape."""
import argparse
import base64
import hashlib
from pathlib import Path
import re
import subprocess
from urllib.request import urlopen
import xml.etree.ElementTree as ET

from playwright.sync_api import sync_playwright

BASE = "https://raw.githubusercontent.com/jgraph/drawio/v26.2.2/src/main/webapp/js/"
SCRIPTS = {
    "export-init.js": "0c17d2ee02bee08f5c41f418165f4d69a637a41f657093ce52fe0bec80568169",
    "app.min.js": "540843528bfd299c8aeba3c4afb143bf0afd6489e06781fa0067a4c438028288",
}
SVG = "{http://www.w3.org/2000/svg}"
XLINK = "{http://www.w3.org/1999/xlink}"
ET.register_namespace("", SVG[1:-1])
ET.register_namespace("xlink", XLINK[1:-1])
RENDER = """xml => {
  const doc = new DOMParser().parseFromString(xml, 'text/xml');
  const graph = new Graph(document.querySelector('#canvas'));
  new mxCodec(doc).decode(doc.querySelector('mxGraphModel'), graph.getModel());
  graph.view.validate();
  return new XMLSerializer().serializeToString(graph.getSvg('#ffffff', 1, 0));
}"""


def checked_assets(cache):
    cache.mkdir(parents=True, exist_ok=True)
    for name, digest in SCRIPTS.items():
        path = cache / name
        if not path.exists():
            with urlopen(BASE + name, timeout=60) as r:
                data = r.read()
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError(f"Unexpected draw.io asset: {name}")
            path.write_bytes(data)
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected cached draw.io asset: {name}")


def flatten(svg, expected_count):
    """Inline plot vectors using the positions exported from the draw.io graph."""
    outer = ET.fromstring(svg)
    count = 0
    for parent in list(outer.iter()):
        for pos, image in enumerate(list(parent)):
            if image.tag != SVG + "image":
                continue
            href = image.attrib[XLINK + "href"]
            if not href.startswith("data:image/svg+xml;base64,"):
                raise ValueError("All panels must be embedded vectors")
            layer = ET.fromstring(base64.b64decode(href.split(",", 1)[1], validate=True))
            ids = {node.attrib["id"]: f"panel{count}-{node.attrib['id']}" for node in layer.iter() if "id" in node.attrib}
            for elem in layer.iter():
                if "id" in elem.attrib:
                    elem.set("id", ids[elem.get("id")])
                for name, value in list(elem.attrib.items()):
                    if name in {XLINK + "href","href"} and value.startswith("#"):
                        elem.set(name, "#" + ids[value[1:]])
                    elif "url(#" in value:
                        elem.set(name, re.sub(r'url\(#([^)]*)\)', lambda m: f"url(#{ids[m[1]]})", value))
            for attr in ("x", "y", "width", "height"):
                layer.set(attr, image.attrib[attr])
            parent.remove(image)
            parent.insert(pos, layer)
            count += 1
    if count != expected_count:
        raise ValueError(f"Expected {expected_count} vector groups, found {count}")
    return outer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("diagram", type=Path)
    parser.add_argument("--out", required=True, type=Path, help="Output SVG path (a sibling PDF is also written)")
    parser.add_argument("--assets", type=Path, default=Path("cache/drawio-26.2.2/js"))
    parser.add_argument("--chromium", help="Optional installed Chromium executable")
    parser.add_argument("--expected-panels",type=int,default=7,help="Number of separately placed SVG images")
    args = parser.parse_args()
    checked_assets(args.assets)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chromium)
        page = browser.new_page()
        page.route("**/*", lambda route: route.abort())
        page.set_content('<html><body><div id="canvas"></div></body></html>')
        for name in SCRIPTS:
            page.add_script_tag(path=str(args.assets / name))
        tree = ET.parse(args.diagram)
        node = tree.getroot().find("diagram")
        if node.find("mxGraphModel") is None:
            import zlib
            from urllib.parse import unquote
            raw = zlib.decompress(base64.b64decode(node.text), -15).decode("ascii")
            node.text = None
            node.append(ET.fromstring(unquote(raw)))
        svg = flatten(page.evaluate(RENDER, ET.tostring(tree.getroot(),encoding="unicode")), args.expected_panels)
        browser.close()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(svg).write(args.out, encoding="utf-8", xml_declaration=True)
    subprocess.run(["inkscape", str(args.out), "--export-type=pdf", "--export-filename=" + str(args.out.with_suffix(".pdf"))], check=True)


if __name__ == "__main__":
    main()
