"""Restore and verify the author's nine native figure and table artwork objects."""
import argparse
import hashlib
import json
from pathlib import Path
import re

import pymupdf


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def form_pages(document):
    """Follow actual PDF Do operators on each page, including nested Form calls."""
    found = {}
    for number, page in enumerate(document, 1):
        children = {}
        for xref, name, parent, box in page.get_xobjects():
            if not pymupdf.Rect(box).is_empty:
                children.setdefault(parent, []).append((xref, name))
        todo = [(0, page.read_contents())]
        visited = set()
        while todo:
            parent, operators = todo.pop()
            for xref, name in children.get(parent, ()):
                call = rb"/" + re.escape(name.encode()) + rb"\s+Do(?=[\s/]|$)"
                if xref in visited or not re.search(call, operators):
                    continue
                visited.add(xref)
                stream = document.xref_stream(xref)
                found.setdefault(sha256(stream.strip()), set()).add(number)
                todo.append((xref, stream))
    return found


def verify_pdf(path, manifest):
    with pymupdf.open(path) as doc:
        found = form_pages(doc)
    artworks = {row["label"]: sorted(found.get(row["trimmed_stream_sha256"], []))
                for row in manifest["forms"]}
    return {"document": path.name, "sha256": sha256(path.read_bytes()),
            "all_nine_invoked": all(artworks.values()), "pages": artworks}


def reference_render(doc, row, xref):
    """Render the original object directly, using only its native resource tree."""
    low_x, low_y, high_x, high_y = row["bbox"]
    proof = doc.new_page(width=high_x - low_x, height=high_y - low_y)
    doc.xref_set_key(proof.xref, "Resources", f"<< /XObject << /Plate {xref} 0 R >> >>")
    objects = doc.get_new_xref()
    doc.update_object(objects, "<< >>")
    cmd = f"q 1 0 0 1 {-low_x} {-low_y} cm /Plate Do Q"
    doc.update_stream(objects, cmd.encode())
    doc.xref_set_key(proof.xref, "Contents", f"{objects} 0 R")
    return doc.reload_page(proof).get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=False)


def restore(source, destination, manifest):
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

    if sha256(source.read_bytes()) != manifest["reference_pdf_sha256"]:
        raise ValueError("Input PDF differs from the supplied reference edition")
    destination.mkdir(parents=True, exist_ok=True)
    reader = PdfReader(source)
    receipt = {}
    with pymupdf.open(source) as doc:
        for row in manifest["forms"]:
            number, filename = row["source_page"], row["filename"]
            resources = reader.pages[number - 1]["/Resources"]["/XObject"]
            original = resources.raw_get("/" + row["resource_name"])
            form = original.get_object()
            if (form.get("/Subtype") != "/Form" or Path(form["/PTEX.FileName"]).name != filename
                    or sha256(form.get_data()) != row["stream_sha256"]):
                raise ValueError(f"Original object mismatch on page {number}: {filename}")
            low_x, low_y, high_x, high_y = [float(v) for v in form["/BBox"]]
            boxes = (low_x, low_y, high_x, high_y)
            if any(abs(a - b) > 0.001 for a, b in zip(boxes, row["bbox"])):
                raise ValueError(f"Unexpected bounding box for {filename}")
            writer = PdfWriter()
            writer.pdf_header = reader.pdf_header
            page = writer.add_blank_page(width=high_x-low_x, height=high_y-low_y)
            key = NameObject("/Plate")
            page[NameObject("/Resources")] = DictionaryObject({
                NameObject("/XObject"): DictionaryObject({key: original.clone(writer)})})
            stream = DecodedStreamObject()
            stream.set_data(f"q 1 0 0 1 {-low_x:g} {-low_y:g} cm /Plate Do Q\n".encode())
            page[NameObject("/Contents")] = writer._add_object(stream)
            # pdfTeX supplies a document-level creation timestamp in some imported
            # Form dictionaries. Native figure streams, fonts and coordinates stay intact.
            target = destination / filename
            with target.open("wb") as out:
                writer.write(out)
            original_pixels = reference_render(doc, row, original.idnum)
            with pymupdf.open(target) as result:
                sources = form_pages(result)
                if sources.get(row["trimmed_stream_sha256"]) != {1}:
                    raise ValueError(f"Expected drawing absent from standalone {filename}")
                figure = result[0]
                pixels = figure.get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=False)
                if (pixels.width, pixels.height) != (original_pixels.width, original_pixels.height):
                    raise ValueError(f"Raster geometry mismatch: {filename}")
                rgb = pixels.samples
                ref = original_pixels.samples
                maxdiff = 0 if rgb == ref else max(abs(a-b) for a,b in zip(rgb,ref))
                if maxdiff > 2:
                    raise ValueError(f"Visible raster change in {filename}: {maxdiff}/255")
                receipt[filename] = {"source_page": number, "sha256": sha256(target.read_bytes()),
                    "original_form_preserved": True, "pixels_144dpi": [pixels.width, pixels.height],
                    "max_channel_difference_255": maxdiff, "drawing_paths": len(figure.get_drawings()),
                    "embedded_bitmap_objects": len(figure.get_images()),
                    "original_text_characters": len(figure.get_text().strip())}
    return receipt


def main():
    base = Path(__file__).resolve().parent
    argv = argparse.ArgumentParser(description=__doc__)
    argv.add_argument("mode", choices=("extract", "verify"))
    argv.add_argument("pdf", type=Path, help="Author reference in extract mode, finished paper in verify mode")
    argv.add_argument("--manifest", type=Path, default=base / "author-figure-forms.json")
    argv.add_argument("--out", type=Path, help="Directory for the nine standalone PDFs in extract mode")
    args = argv.parse_args()
    manifest = json.loads(args.manifest.read_text())
    if len(manifest["forms"]) != 9 or len({row["trimmed_stream_sha256"] for row in manifest["forms"]}) != 9:
        raise ValueError("Reference manifest must identify nine unique native objects")
    if args.mode == "extract":
        if not args.out:
            argv.error("extract requires --out")
        result = restore(args.pdf, args.out, manifest)
    else:
        result = verify_pdf(args.pdf, manifest)
    print(json.dumps(result, indent=2))
    return 1 if args.mode == "verify" and not result["all_nine_invoked"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
