"""Check the author-approved five-figure, three-table layout in the compiled paper."""
import csv
import json
from pathlib import Path
import re
import unicodedata

import pymupdf

from author_tables import verify as verify_table_archive
from author_version.author_figure_forms import verify_pdf as verify_figure_forms

COLUMNS = ("cohort", "chains", "platforms", "terms", "repeated_metadata", "social", "context", "open")
HEADERS = (("Cohort",), ("Chains",), ("Platf.",), ("Terms",), ("Rep.", "meta."),
           ("Social",), ("Context",), ("Open",))
CAPTION = re.compile(r"^(Figure|Table)\s+(\d+)[.:]\s+")
COVERAGE = ("Figure 4 left", "Figure 4 right", "Figure 5 left", "Figure 5 right")


def normal(text):
    return " ".join(unicodedata.normalize("NFKC", text).split())


def main_captions(document):
    captions = {"Figure": {}, "Table": {}}
    for page_number, page in enumerate(document, 1):
        blocks = [normal(b[4]) for b in page.get_text("blocks") if b[6] == 0]
        for block in blocks:
            if block == "References":
                return captions, page_number
            match = CAPTION.match(block)
            if match:
                kind, number = match.groups()
                captions[kind].setdefault(int(number), []).append(page_number)
    raise ValueError("Bibliography boundary missing from the compiled PDF")


def comparison_values(page, expected):
    words = page.get_text("words")
    header = []
    for anchor in words:
        if anchor[4] != "Resource":
            continue
        on_line = [w for w in words if abs(w[1] - anchor[1]) < (anchor[3] - anchor[1]) * 0.4]
        by_x = sorted(on_line, key=lambda w:w[0])
        if [w[4] for w in by_x] == ["Resource", *(t for group in HEADERS for t in group)]:
            header = by_x
            break
    if not header:
        raise ValueError("Comparison matrix header missing before its resource rows")
    left, header_y = header[0][:2]
    height = header[0][3] - header_y
    centres = []
    pos = 1
    for tokens in HEADERS:
        group = header[pos:pos+len(tokens)]
        centres.append((group[0][0] + group[-1][2]) / 2)
        pos += len(tokens)
    gap = min(b - a for a,b in zip(centres,centres[1:]))
    result = []
    for row in expected:
        row_name = row["resource"]
        resource = normal(f'{row_name} ({row["year"]})')
        label_words = [w for w in words if w[1]>header_y and w[0]<centres[0]-gap/3]
        matches = []
        for start in label_words:
            if start[4]!=row_name.split()[0] or abs(start[0]-left)>height/2:
                continue
            line = sorted((w for w in label_words if abs(w[1]-start[1])<height/3), key=lambda w:w[0])
            if normal(" ".join(w[4] for w in line))==resource:
                matches.append(start[1])
        if len(matches)!=1:
            raise ValueError(f"Expected one typeset row for {resource}, found {len(matches)}")
        y = matches[0]
        actual = {}
        for column,centre in zip(COLUMNS,centres):
            cell = sorted((w for w in words if abs(w[1]-y)<height*0.58
                           and abs((w[0]+w[2])/2-centre)<gap/3),key=lambda w:w[0])
            actual[column] = normal("".join(w[4] for w in cell))
        result.append({"resource":row_name, "printed_cells":actual,
                       "matched_cells":sum(actual[c]==row[c] for c in COLUMNS)})
    return result


def validate(paper_pdf, root):
    path=Path(paper_pdf)
    root=Path(root)
    art_path=root/"reproduce/author_version/author-figure-forms.json"
    art=verify_figure_forms(path,json.loads(art_path.read_text()))
    tables=verify_table_archive(path,root/"validation/author-tables.json")
    with (root/"validation/author_version/comparison_matrix.csv").open(newline="",encoding="utf-8") as h:
        expected=list(csv.DictReader(h))
    with pymupdf.open(path) as doc:
        captions,bibpage=main_captions(doc)
        fig=captions["Figure"]
        tab=captions["Table"]
        caption_checks = (set(fig)==set(range(1,6)) and set(tab)==set(range(1,4))
                          and all(len(v)==1 for group in (fig,tab) for v in group.values()))
        rows=comparison_values(doc[tab[1][0]-1],expected) if len(tab.get(1,[]))==1 else []
    cell_count=sum(r["matched_cells"] for r in rows)
    matrix_match=len(rows)==10 and cell_count==80
    pages=art["pages"]
    merged=all(pages[name]==fig.get(4) and len(pages[name])==1 for name in COVERAGE)
    opening=all(pages[f"Figure {n}"]==fig.get(n) and len(pages[f"Figure {n}"])==1 for n in (1,2,3))
    original_t3=next(r["pages_in_revision"] for r in tables["parts"] if r["table"]==3)
    same_t3 = len(original_t3)==1 and original_t3==pages["Table 3"]
    roadmap=pages["Figure 6"]
    roadmap_in_appendix=len(roadmap)==1 and roadmap[0]>bibpage
    result = all((caption_checks,matrix_match,opening,merged,same_t3,roadmap_in_appendix,
                  art["all_nine_invoked"],tables["all_22_tables_present"]))
    return {"passes":result,"main_captions":captions,"five_figures_three_tables":caption_checks,
            "references_begin_on":bibpage,"author_nine_graphical_objects":art,
            "original_22_tables":tables,"first_three_figures_keep_numbers":opening,
            "original_four_empirical_panels_share_figure_4_page":merged,
            "complete_original_roadmap_in_appendix":roadmap_in_appendix,
            "native_worked_example_and_its_original_table_share_page":same_t3,
            "comparison_matrix":{"matched_cells":cell_count,"expected_cells":80,"rows":rows}}


def page_receipt(full, root):
    """Summarize a successful compiled check without distributing manuscript content."""
    layout = full['author_layout']
    manifest = json.loads((root/'reproduce/author_version/author-figure-forms.json').read_text())
    artwork = layout['author_nine_graphical_objects']['pages']
    figure_crosswalk = {
        form['label']: {'source_page': form['source_page'], 'revised_pages': artwork[form['label']]}
        for form in manifest['forms']
    }
    tables = {}
    for part in layout['original_22_tables']['parts']:
        entry = tables.setdefault(str(part['table']), {'source_pages': [], 'revised_pages': []})
        entry['source_pages'].append(part['source_page'])
        entry['revised_pages'].append(part['pages_in_revision'][0])
    older_blocks = full['original_table_blocks']
    return {
        'passes': full['passes'],
        'author_pdf_sha256': manifest['reference_pdf_sha256'],
        'revised_pdf_sha256': full['paper_pdf_sha256'],
        'page_numbering': 'One-based PDF page indices. Table lists preserve continuation order.',
        'main_caption_pages': layout['main_captions'],
        'main_table_1': {'printed_cells_verified': layout['comparison_matrix']['matched_cells'],
                         'expected': layout['comparison_matrix']['expected_cells']},
        'original_graphic_objects': figure_crosswalk,
        'original_table_plates': tables,
        'original_empirical_panels_share_page': layout['original_four_empirical_panels_share_figure_4_page'],
        'original_table_3_native_illustration_with_caption': layout['native_worked_example_and_its_original_table_share_page'],
        'historical_git_artwork_verified': sum(item['pass'] for item in full['figures']),
        'historical_table_blocks_unchanged': [k for k, v in older_blocks.items() if v['source_block_matches']],
        'historical_table_blocks_recast': [k for k, v in older_blocks.items() if not v['source_block_matches']],
        'frozen_files_with_printed_row_counts_verified': sum(bool(v['pages']) for v in full['printed_file_row_counts'].values()),
        'evidence_scope': 'Page preservation and printed inventory. Independent release-level reconstruction is registered separately for the 15+27 edition. The author-PDF archive documents the 15+31 edition.'
    }
