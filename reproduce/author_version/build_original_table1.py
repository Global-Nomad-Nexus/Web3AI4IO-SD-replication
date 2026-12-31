"""Read the author's original Table 1 cells from the positioned text on output.pdf, page 4."""
from pathlib import Path
import argparse
import csv
import fitz
import hashlib
import json

RESOURCES = [
    ("Howell et al.", "howell2020ico"),
    ("Chartalist", "shamsi2022chartalist"),
    ("Cernera et al.", "cernera2023token"),
    ("EX-Graph", "wang2024exgraph"),
    ("SolRPDS", "alhaidari2025solrpds"),
    ("CoinVibe", "long2025coinclip"),
    ("MELT", "hu2026melt"),
    ("MemeChain", "mongardini2026memechain"),
    ("Meme Coin Factories", "szwajcok2026factories"),
    ("This dataset", ""),
]
COLUMNS = ["cohort","chains","platforms","terms","repeated_metadata","social","context","open"]
CENTRES = [235.,272.,305.,336.,380.,421.,458.,493.]
MARKS = {"✓":r"\cmark", "◦":r"\(\circ\)", "✗":r"\xmark", "1b":r"1\textsuperscript{b}",
         "✓a":r"\cmark\textsuperscript{a}"}


def original_matrix(original):
    page=fitz.open(original)[3]
    words=page.get_text("words")
    fieldwords=[w for w in words if 485 < w[1] < 615]
    rows=[]
    for name,citation in RESOURCES:
        lead=name.split()[0]
        word=next(w for w in fieldwords if w[4]==lead and abs(w[0]-109)<1.0)
        y=word[1]
        row_tokens=[w for w in fieldwords if abs(w[1]-y)<3.0 and w[0]<218.]
        row_label=" ".join(w[4] for w in sorted(row_tokens,key=lambda w:w[0]))
        if not row_label.startswith(name+' ('):
            raise ValueError(f"Wrong row: {row_label}")
        row=dict(resource=name,year=row_label[-5:-1],reference_key=citation)
        for col,cx in zip(COLUMNS,CENTRES):
            matches=[w[4] for w in fieldwords if abs((w[0]+w[2])/2-cx)<7.5 and abs(w[1]-y)<3.0]
            if len(matches)!=1: raise ValueError((row_label,col,matches))
            row[col]=matches[0]
        rows.append(row)
    return rows


def generate(original,out):
    out.mkdir(parents=True,exist_ok=True)
    rows=original_matrix(original)
    with (out/'comparison_matrix.csv').open('w',newline='',encoding='utf-8') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    tex=[]
    for i,r in enumerate(rows):
        if i==0:tex.append(r'\multicolumn{9}{@{}l}{\emph{ICO evidence}}\\')
        if i==1:tex.append(r'\addlinespace[3pt]\multicolumn{9}{@{}l}{\emph{Blockchain and token datasets}}\\')
        if i==9:tex.append(r'\midrule\rowcolor{obsrow}')
        label=r['resource']+'~'+(r'\citeyearpar{'+r['reference_key']+'}' if r['reference_key'] else '('+r['year']+')')
        if i==9:label=r'\textbf{'+label+'}'
        tex.append(' & '.join([label]+[MARKS.get(r[c],r[c]) for c in COLUMNS])+r' \\')
    templ=Path(__file__).with_name('comparison_table.template')
    (out/'comparison_table.tex').write_text(templ.read_text().replace('@@ROWS@@','\n'.join(tex)),encoding='utf8')
    audit={'source_pdf_sha256':hashlib.sha256(original.read_bytes()).hexdigest(),'source_page':4,
           'resource_rows':len(rows),'comparison_columns':COLUMNS,'verified_cells':len(rows)*len(COLUMNS),
           'legend':{'✓':'provided','◦':'partial or limited','✗':'not provided','N/A':'not applicable'},
           'footnotes':{'a':'Historical Solana subset of 4,668 tokens at T0, T24, T48 and T72.',
                        'b':'Mostly Ethereum ERC-20; chain is recorded as a token attribute.'}}
    (out/'comparison_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('original',type=Path)
    ap.add_argument('--out',type=Path,default=Path(__file__).resolve().parent)
    a=ap.parse_args();generate(a.original,a.out)
