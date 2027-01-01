"""Check the visible original artwork, measurement labels and movable panel objects."""
import argparse
import hashlib
import json
from pathlib import Path
import re

import pymupdf as pdf

from assemble_empirical import decoded_model

# SHA-256 of the decoded drawing streams (ignoring surrounding PDF whitespace).
# Reference is the authors' 31-page manuscript PDF, SHA-256
# ce571516fb4740f086d05a4ac2bb9448d479847fd691f9da5238cc995f41def4.
ORIGINALS = {
    "3a–c": ("address", "9ce850f9367a0bba53f883f1c72a6b399398e74f2de6eea2c3774336f8bbd40b"),
    "4b": ("fig2_creation_activity", "4bd426f977c45edc92ed001cfd1665f6fada4df3b9088a15c3b0a7343d89ad2c"),
    "4c": ("fig3_market_coverage", "a243bdde662d201cb39d480d2fc7c6c689691a6cd38b5feda484a062d9038985"),
    "4d": ("fig4_checkpoint_timing", "293e0720e6e42c564b1e122c101b14dbe9b24a708d253ec98debf9b5c63b70b9"),
    "4e": ("fig5_metadata_coverage", "0def8ac861925b4425c4270373c792d54307a95e0479410552aeb561690e80e4"),
}
PLATES = {"fig_address_activity": 4, "fig_coverage_gallery": 5, "fig_reuse_gallery": 7}


def invoked_forms(page):
    children = {}
    for xref, name, parent, _ in page.get_xobjects():
        children.setdefault(parent, []).append((xref, name))
    todo = [(0, page.read_contents())]
    visited = set()
    digests = set()
    while todo:
        parent, content = todo.pop()
        for xref, name in children.get(parent, []):
            if xref in visited or not re.search(rb"/" + re.escape(name.encode()) + rb"\s+Do\b", content):
                continue
            visited.add(xref)
            stream = page.parent.xref_stream(xref)
            digests.add(hashlib.sha256(stream.strip()).hexdigest())
            todo.append((xref, stream))
    return digests


def check(out):
    records = {}
    for name, count in PLATES.items():
        model = decoded_model(out / (name + ".drawio"))
        groups = model.findall("root/object")
        if len(groups) != count or len({g.get("id") for g in groups}) != count:
            raise ValueError(f"Unexpected panel objects in {name}")
        with pdf.open(out / (name + ".pdf")) as doc:
            page = doc[0]
            if len(doc) != 1 or page.get_images(full=True):
                raise ValueError(f"Expected one native vector plate in {name}")
            streams = invoked_forms(page)
        included = []
        for tag, (stem, digest) in ORIGINALS.items():
            if not ((name == "fig_address_activity" and tag.startswith("3")) or
                    (name == "fig_coverage_gallery" and tag.startswith("4"))):
                continue
            if digest not in streams:
                raise ValueError(f"Original form no longer visibly called for {tag}")
            if tag.startswith("4"):
                with pdf.open(out / "source" / (stem + ".pdf")) as source:
                    original_labels = source[0].get_text().splitlines()
                with pdf.open(out / "panels" / (tag + ".pdf")) as part:
                    restored_labels = part[0].get_text().splitlines()
                for label in original_labels:
                    if label not in restored_labels:
                        raise ValueError(f"Missing chart label in {tag}: {label}")
            included.append(tag)
        records[name] = {"movable_groups": count, "native_reference_forms": included, "raster_images": 0}
    with pdf.open(out / "source/address.pdf") as original, pdf.open(out / "fig_address_activity.pdf") as plate:
        options = {"matrix": pdf.Matrix(2, 2), "clip": original[0].rect, "alpha": False}
        reference = original[0].get_pixmap(**options).samples
        assembled = plate[0].get_pixmap(**options).samples
        if reference != assembled:
            raise ValueError("Rejoining the original Fig. 3a–c changes visible pixels at 144 dpi")
    return {"plates": records, "original_address_pixel_comparison_144dpi": "identical",
            "original_axis_and_legend_labels_retained_in": ["4b", "4c", "4d", "4e"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    print(json.dumps(check(parser.parse_args().out), indent=2))
