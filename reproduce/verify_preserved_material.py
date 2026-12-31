"""Read-only checks for the six inherited figure assets and seven original table environments."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata

import pymupdf

PILOT = "ea4d3eb11dcc4984fe88d8ee87e2262d675486bb"
COHORT = "6ceeaa1f81430abc0053a6218b5be658e7bbc0fe"
TABLES = re.compile(r"\\begin\{(table\*?|longtable)\}.*?\\end\{\1\}", re.DOTALL)
ROW = re.compile(r"\\nolinkurl\{([^}]+\.csv)\}\s*&\s*([\d,]+)")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def invoked_streams(document):
    """Identify Form XObjects called by a compiled page, recursively through other forms."""
    occurrences = {}
    for number, page in enumerate(document, 1):
        children = {}
        for xref, name, parent, bounds in page.get_xobjects():
            if not pymupdf.Rect(bounds).is_empty:
                children.setdefault(parent, []).append((xref, name))
        visited = set()
        stack = [(0, page.read_contents())]
        while stack:
            parent, content = stack.pop()
            for xref, name in children.get(parent, []):
                operator = rb"/" + re.escape(name.encode()) + rb"\s+Do(?=[\s/]|$)"
                if xref in visited or not re.search(operator, content):
                    continue
                visited.add(xref)
                stream = document.xref_stream(xref)
                occurrences.setdefault(digest(stream.strip()), set()).add(number)
                stack.append((xref, stream))
    return occurrences


def compact_pdf_text(text):
    return "".join(unicodedata.normalize("NFKC", text).split())


def inspect(paper, pdf_path, lineage):
    inputs = {entry["revision"]:entry for entry in lineage["source_history"]}
    with pymupdf.open(pdf_path) as paper_pdf:
        streams = invoked_streams(paper_pdf)
        text_pages = [" ".join(unicodedata.normalize("NFKC", page.get_text()).split()) for page in paper_pdf]
        pages = [compact_pdf_text(text) for text in text_pages]
    figures = []
    for revision in (PILOT, COHORT):
        for item in inputs[revision]["figures"]:
            path = paper / item["path"]
            data = path.read_bytes()
            blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
            with pymupdf.open(path) as figure:
                if len(figure) != 1:
                    raise ValueError(f"Expected a single-page vector figure: {path}")
                fingerprint = digest(figure[0].read_contents().strip())
            figure_pages = sorted(streams.get(fingerprint, ()))
            figures.append({"file":item["path"], "source_commit":revision, "git_blob":blob,
                            "drawing_stream_sha256":fingerprint, "pages_in_compiled_paper":figure_pages,
                            "pass":blob==item["git_blob_sha"] and bool(figure_pages)})
    tables, counts = {}, {}
    for label, expected in lineage["table_environments_from_6ceeaa1f"].items():
        text = (paper / "sections" / expected["path"]).read_text(encoding="utf-8")
        matches = [m.group() for m in TABLES.finditer(text) if "\\label{"+label+"}" in m.group()]
        matches_hash = len(matches)==1 and digest(matches[0].encode())==expected["tex_sha256"]
        caption = re.search(r"\\caption\{(.*?)\}", matches[0], re.DOTALL) if len(matches)==1 else None
        # Short opening words precede any cross-reference, citation or inline math.
        title = " ".join(caption.group(1).split()[:3]) if caption else ""
        marker = compact_pdf_text(title).replace("--","–")
        positions = [i for i,text in enumerate(pages,1) if marker and
                     re.search(r"Table\d+[.:]" + re.escape(marker),text)]
        tables[label]={"source_block_matches":matches_hash, "caption_pages":positions,
                       "pass":matches_hash and bool(positions)}
        if label in {"tab:corefiles","tab:ecosystemfiles"} and len(matches)==1:
            for name, value in ROW.findall(matches[0]):
                pattern = r"\s*".join(map(re.escape, name)) + r"\s+" + re.escape(value) + r"(?=\s|$)"
                counts[name] = {"expected":value, "pages":[i for i,t in enumerate(text_pages,1) if re.search(pattern,t)]}
    passed = (len(figures)==6 and all(f["pass"] for f in figures) and
              len(tables)==7 and all(t["pass"] for t in tables.values()) and
              len(counts)==42 and all(r["pages"] for r in counts.values()))
    return {"passes":passed, "paper_pdf_sha256":digest(pdf_path.read_bytes()),
            "figures":figures, "original_table_blocks":tables, "printed_file_row_counts":counts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paper",type=Path,required=True,help="Source directory with figures/ and sections/.")
    parser.add_argument("--pdf",type=Path,required=True,help="Compiled manuscript, produced by pdfLaTeX.")
    parser.add_argument("--lineage",type=Path,default=Path(__file__).resolve().parents[1]/"validation/figure-lineage.json",
                        help="Pinned source-figure and table manifest from the replication repository.")
    args = parser.parse_args()
    receipt = inspect(args.paper,args.pdf,json.loads(args.lineage.read_text()))
    print(json.dumps(receipt, indent=2))
    return 0 if receipt["passes"] else 1


if __name__=="__main__":
    sys.exit(main())
