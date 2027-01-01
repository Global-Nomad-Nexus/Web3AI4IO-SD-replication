"""Build searchable vector plates of all 22 author tables or verify their presence in a typeset paper.

The reference is the author's 31-page PDF. Table numbers and crop rectangles belong to that edition.
Coordinates use points from each page's upper-left corner. This tool needs PyMuPDF 1.26.6.
"""
import argparse
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

import pymupdf as pdf

SOURCE = "ce571516fb4740f086d05a4ac2bb9448d479847fd691f9da5238cc995f41def4"
LEFT, RIGHT = 68, 545
# (author table, part, author page, upper boundary, lower boundary)
PARTS = (
    (1,1,4,444,673), (2,1,8,439,691), (3,1,9,349,560), (4,1,10,145,332),
    (5,1,20,349,493), (6,1,21,76,184), (7,1,24,295,693),
    (8,1,25,137,722), (8,2,26,71,138), (9,1,26,158,305),
    (10,1,26,325,449), (11,1,26,469,703), (11,2,27,71,172),
    (12,1,27,192,478), (13,1,27,497,673), (14,1,28,71,426),
    (15,1,28,446,573), (16,1,28,593,692), (17,1,29,71,307),
    (18,1,29,327,563), (19,1,29,583,717), (19,2,30,71,204),
    (20,1,30,224,364), (21,1,30,384,618), (22,1,31,136,587),
)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def cleaned(text):
    return " ".join(text.split())

def make_clip(source, index, rect):
    work = pdf.open()
    work.insert_pdf(source, from_page=index, to_page=index, links=False, annots=False)
    work[0].clip_to_rect(rect)
    return work

def artwork_region(target, region, source, index, table):
    """Discard outside content while preserving the native vector object of graphical Table 3."""
    if table != 3:
        with make_clip(source, index, region) as local:
            target.show_pdf_page(target.rect, local, 0, clip=region)
        return
    cap = pdf.Rect(region.x0, region.y0, region.x1, 379)
    with make_clip(source, index, cap) as local:
        target.show_pdf_page(pdf.Rect(0, 0, cap.width, cap.height), local, 0, clip=cap)
    with pdf.open() as local:
        local.insert_pdf(source, from_page=index, to_page=index, links=False, annots=False)
        page = local[0]
        # Preserve the recorded Form, fonts and native coordinates. Drop other page text.
        art = re.findall(rb"q\s+1 0 0 1 72 235\.38 cm\s+/Im4 Do\s+Q", page.read_contents())
        if len(art) != 1:
            raise ValueError("Missing the expected Table 3 artwork call")
        contents = local.get_new_xref()
        local.update_object(contents, "<<>>")
        local.update_stream(contents, art[0])
        page.set_contents(contents)
        target.show_pdf_page(target.rect, local, 0, clip=region)

def render_test(source, src_rect, restored):
    original = source.get_pixmap(matrix=pdf.Matrix(3, 3), clip=src_rect, alpha=False)
    copy = restored.get_pixmap(matrix=pdf.Matrix(3, 3), alpha=False)
    if (original.width,original.height,original.n)!=(copy.width,copy.height,copy.n):
        raise ValueError("Pixel dimensions changed")
    a, b = original.samples, copy.samples
    if a == b:
        return 0
    return max(abs(a[i]-b[i]) for i in range(len(a)))

def archive(input_file, output_file, manifest_file):
    if digest(input_file.read_bytes()) != SOURCE:
        raise ValueError("Reference PDF differs from the author-supplied 31-page edition")
    records = []
    with pdf.open(input_file) as source, pdf.open() as dest:
        for plate, (table,part,page,top,bottom) in enumerate(PARTS, 1):
            region = pdf.Rect(LEFT,top,RIGHT,bottom)
            source_page = source[page-1]
            text = cleaned(source_page.get_text(clip=region))
            expected = f"Table {table}{'.' if table==22 else ':'}" if part==1 else "(continued)"
            if expected not in text:
                raise ValueError(f"Missing caption in author table {table}, part {part}")
            outpage = dest.new_page(width=region.width, height=region.height)
            artwork_region(outpage,region,source,page-1,table)
            if cleaned(outpage.get_text()) != text:
                raise ValueError(f"Text differs in table {table}, part {part}")
            diff = render_test(source_page,region,outpage)
            if diff>1:
                raise ValueError(f"Colour/drawing difference of {diff}/255 in table {table}, part {part}")
            # Give each outer PDF stream a stable identity even where the original pagination is reflowed.
            stream = outpage.read_contents().strip()
            xref = dest.get_new_xref()
            dest.update_object(xref,"<<>>")
            stream = f"% Original Table {table}, part {part}, source page {page}\n".encode()+stream+b"\n"
            dest.update_stream(xref,stream)
            outpage.set_contents(xref)
            # Full retained content fingerprints exclude envelope streams shared by other plates.
            inner = {digest(dest.xref_stream(x).strip()) for x,name,_,_ in outpage.get_xobjects()
                        if len(dest.xref_stream(x))>1400}
            if table == 3:
                original = [x for x,name,parent,_ in source_page.get_xobjects() if parent == 0 and name == "Im4"]
                if len(original) != 1 or digest(source.xref_stream(original[0]).strip()) not in inner:
                    raise ValueError("The worked example lost its original native illustration")
            records.append(dict(table=table,part=part,plate=plate,author_page=page,rect=list(region),
                                words=len(text.split()),text_sha256=digest(text.encode()),
                                outer_stream_sha256=digest(stream.strip()),
                                inner_stream_sha256=sorted(inner),max_channel_difference_216dpi=diff))
        dest.set_metadata({"title":"Author-edition tables, original numbering",
                           "subject":"22 tables in 25 parts, including the three continuations"})
        dest.save(output_file,garbage=4,deflate=True,no_new_id=True)
    payload = {"source_sha256":SOURCE,"source_pages":31,"table_count":22,"part_count":25,"plates":records}
    manifest_file.write_text(json.dumps(payload,indent=2)+"\n",encoding="utf-8")

def invoked_streams(document):
    seen_pages = defaultdict(set)
    for page_number,page in enumerate(document,1):
        children = defaultdict(dict)
        for xref,name,parent,bounds in page.get_xobjects():
            if not pdf.Rect(bounds).is_empty:
                children[parent][name.encode()] = xref
        stack = [(0,page.read_contents())]
        visited = set()
        while stack:
            parent,operators = stack.pop()
            for name in re.findall(rb"/([^/\s]+)\s+Do\b",operators):
                xref = children[parent].get(name)
                if not xref or xref in visited:
                    continue
                visited.add(xref)
                stream = document.xref_stream(xref)
                seen_pages[digest(stream.strip())].add(page_number)
                stack.append((xref,stream))
    return seen_pages

def verify(paper,manifest_path):
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest["source_sha256"]!=SOURCE or len(manifest["plates"])!=len(PARTS):
        raise ValueError("Reference mismatch")
    with pdf.open(paper) as document:
        seen = invoked_streams(document)
        result = []
        for record,spec in zip(manifest["plates"],PARTS):
            if (record["table"],record["part"],record["author_page"])!=spec[:3]:
                raise ValueError("Parts do not match the original table order")
            pages = seen.get(record["outer_stream_sha256"],set()).copy()
            for key in record["inner_stream_sha256"]:
                pages.intersection_update(seen.get(key,set()))
            result.append({"table":record["table"],"part":record["part"],"source_page":record["author_page"],
                           "pages_in_revision":sorted(pages)})
    return {"all_22_tables_present":all(r["pages_in_revision"] for r in result),
            "revision_sha256":digest(paper.read_bytes()),"parts":result}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    make=sub.add_parser("extract")
    make.add_argument("input",type=Path)
    make.add_argument("--out",type=Path,required=True)
    make.add_argument("--manifest",type=Path,required=True)
    check=sub.add_parser("verify")
    check.add_argument("input",type=Path)
    check.add_argument("--manifest",type=Path,default=Path(__file__).resolve().parents[1]/"validation"/"author-tables.json")
    args=p.parse_args()
    if args.cmd=="extract":
        archive(args.input,args.out,args.manifest)
        return 0
    result=verify(args.input,args.manifest)
    print(json.dumps(result,indent=2))
    return 0 if result["all_22_tables_present"] else 1

if __name__=="__main__":
    raise SystemExit(main())
