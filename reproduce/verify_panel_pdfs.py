"""Numerically audit the four manuscript PDFs against a specific fixed table directory.

Pass --tables pointing to released gzip-shard subdirectories or a directory of
restored/rebuilt CSVs. The output contains each plotted value, decoded geometry,
and its discrepancy in PDF points. No authors' plotting summaries are used.
"""
from __future__ import annotations
import argparse
import csv
import gzip
import hashlib
import json
import math
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import fitz
import numpy as np


def checksum(path):
    with path.open('rb') as fp:
        return hashlib.file_digest(fp, 'sha256').hexdigest()


def pdf_details(path):
    raw=path.read_bytes()
    return {'filename':path.name, 'sha256': checksum(path),
            'git_blob':hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()}


def records(root, name):
    single=root/(name+'.csv')
    files=[single] if single.exists() else sorted((root/name).glob('part-*.csv.gz'))
    if not files:
        raise FileNotFoundError(name)
    for f in files:
        opener=gzip.open if f.name.endswith('.gz') else open
        with opener(f,'rt',newline='',encoding='utf-8-sig') as fp:
            yield from csv.DictReader(fp)


def coordinate_row(series,datum,actual_pts,predicted_pts,label):
    return dict(series=series, statistic=label, value=datum,
                pdf_coordinate_pt=actual_pts, expected_coordinate_pt=predicted_pts,
                abs_error_pt=abs(actual_pts-predicted_pts))


def scored(path, page, rows, extra=None):
    max_error=max(r['abs_error_pt'] for r in rows)
    return {**pdf_details(path), 'page_size_pt':list(page.rect),
            'n_scalar_checks':len(rows), 'max_error_pt':max_error,
            'tolerance_pt':0.01, 'geometry_pass':max_error<=0.01,
            'rows':rows, **(extra or {})}


def activity(root, pdf):
    populations=defaultdict(set)
    for row in records(root,'registry'):
        populations[(row['chain_key'],row['created_at_utc'][:10])].add(row['token_id'])
    p=fitz.open(pdf)[0]; d=p.get_drawings()
    # The y-grid lines at the four labelled decades, and x-axis tick marks.
    y100=d[9]['rect'].y0; y1k=d[11]['rect'].y0
    xticks=[d[i]['rect'].x0 for i in range(2,9)]
    series={'solana:mainnet':19, 'eip155:8453':27, 'eip155:56':35}
    rows=[]; x_errors=[]
    for chain,idx in series.items():
        seg=d[idx]['items']
        vertices=[seg[0][1]]+[line[2] for line in seg]
        assert len(vertices)==7
        for i,(v,x) in enumerate(zip(vertices,xticks,strict=True)):
            day=f'2026-10-{8+i:02}'
            count=len(populations[(chain,day)])
            yhat=y100+(y1k-y100)*math.log10(count/100)
            rows.append(coordinate_row(chain,count,v.y,yhat,day))
            x_errors.append(abs(v.x-x))
    return scored(pdf,p, rows,{'max_x_axis_tick_error_pt':max(x_errors),
           'method':'Unique token_id per chain_key and UTC creation date; calibrate each line against log-scale tick positions in the published vector PDF.'})


def market(root, pdf, review_file):
    candidates=defaultdict(set)
    for row in records(root,'pm_candidate_catalogue'):
        candidates[row['category']].add(row['market_id'])
    snap_to_market={r['market_snapshot_id']:r['market_id'] for r in records(root,'pm_markets')}
    market_outcomes=defaultdict(set)
    outcome_keys={}
    for r in records(root,'pm_outcomes'):
        mid=snap_to_market[r['market_snapshot_id']]
        market_outcomes[mid].add(r['pm_outcome_key'])
        outcome_keys[(mid,r['outcome_label'])]=r['pm_outcome_key']
    has_history={r['pm_outcome_key'] for r in records(root,'pm_prices')}
    mapped={r['pm_outcome_key'] for r in records(root,'pm_mapping')}
    # The two outer series count retrieval-topic memberships (which can overlap).
    # Accepted semantic mappings instead use the adjudicated target topic.
    semantic=defaultdict(set)
    with review_file.open(newline='',encoding='utf8') as fp:
        for review in csv.DictReader(fp):
            x=outcome_keys[(review['market_id'],review['outcome_label'])]
            if review['review_decision']=='map' and x in mapped:
                for cat in review['semantic_categories'].split('|'):
                    semantic[cat].add(x)
    cats=['macro','solana','bnb','base_token','pump_listing','pump_revenue','pump_sale']
    p=fitz.open(pdf)[0]; d=p.get_drawings()
    x0=d[2]['rect'].x0; x5=d[4]['rect'].x0; step=(x5-x0)/5
    rows=[]
    for i,cat in enumerate(cats):
        outcomes=set().union(*(market_outcomes[market] for market in candidates[cat]))
        counts=[len(outcomes),len(outcomes & has_history),len(semantic[cat])]
        for idx,key,count in zip([22,29,36],['reviewed','with_history','eligible'],counts,strict=True):
            bounds=d[idx+i]['rect']
            centre=(bounds.x0+bounds.x1)/2
            rows.append(coordinate_row(cat,count,centre,x0+step*count,key))
    return scored(pdf,p,rows,{'method':'Reviewed and with-history count distinct detailed outcomes in each discovery category. Eligible uses accepted rule-review semantic_categories corroborated by pm_mapping. Using discovery categories for all three yields one extra outcome in Pump revenue and Pump sale: the CEX listing market was discovered in all three Pump categories, but assigned only to pump_listing.', 'review_input_sha256':checksum(review_file)})


def checkpoint(root, timing_pdf, coverage_pdf):
    time_groups=defaultdict(list); counts=defaultdict(Counter)
    for r in records(root,'metadata_coverage'):
        cp=r['checkpoint']; state=r['final_state']
        counts[cp][state]+=1
        if state=='observed':
            dt=datetime.fromisoformat(r['actual_completed_at_utc'])-datetime.fromisoformat(r['scheduled_at_utc'])
            time_groups[cp].append(dt.total_seconds()/60)
    checkpoints=['T0','T24','T48','T72']
    p=fitz.open(timing_pdf)[0]; d=p.get_drawings()
    x001=d[2]['rect'].x0; x01=d[4]['rect'].x0
    scale=(x01-x001)
    rows=[]; labels=[]
    raw_text=' '.join(p.get_text().split())
    for i,c in enumerate(checkpoints):
        q=np.quantile(time_groups[c], [0,.25,.5,.75,1], method='linear')
        box=d[12+6*i]['rect']
        xs=[d[16+i*6]['rect'].x0,box.x0,d[36+i]['rect'].x0,box.x1,d[17+i*6]['rect'].x0]
        for stat,val,x in zip(('min','q1','median','q3','max'),q,xs,strict=True):
            y=x001+scale*math.log10(val/.01)
            rows.append(coordinate_row(c,float(val),x,y,stat))
        label=f'{c} (n={len(time_groups[c]):,})'
        labels.append([label,label in raw_text])
    timing=scored(timing_pdf,p,rows,{'method':'Only observed JSON checkpoints. Delay is actual_completed_at_utc minus scheduled_at_utc, in minutes. Type-7 linear sample quantiles and full extremes; log-axis conversion after computing summary statistics.', 'sample_size_labels':labels})
    p=fitz.open(coverage_pdf)[0]; d=p.get_drawings()
    x0=d[2]['rect'].x0; x100=d[6]['rect'].x0
    width=x100-x0
    rows=[]; printed_values=[]
    raw_text=' '.join(p.get_text().split())
    for i,c in enumerate(checkpoints):
        n=sum(counts[c].values())
        for j,state in enumerate(('observed','request_failed','parse_failed')):
            count=counts[c][state]; r=d[9+i+4*j]['rect']
            rows.append(coordinate_row(c,count,r.width,width*count/n,state))
            if j<2:
                printed_values.append([c,state,count,f'{count:,}' in raw_text])
    coverage=scored(coverage_pdf,p,rows,{'method':'Each independently counted terminal status divided by all scheduled rows at its own checkpoint; widths of all three coloured PDF bar segments tested, including the tiny parse/evidence group.',
          'planned_each':[sum(counts[c].values()) for c in checkpoints], 'printed_counts':printed_values})
    return timing,coverage


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tables',type=Path,required=True)
    parser.add_argument('--paper-pdfs',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--review-file',type=Path,required=True)
    parser.add_argument('--source-stage',required=True)
    a=parser.parse_args()
    paths=[a.paper_pdfs/(s+'.pdf') for s in ('fig2_creation_activity','fig3_market_coverage',
                              'fig4_checkpoint_timing','fig5_metadata_coverage')]
    expected_hashes = ('ca2bf7380f55cefc55cf9994ca3e8203eb97cb5590f077ab176351f7d2a36de2',
                       '26a5edb46d9fcbbb03a7f64557b074d0e00f490ed7839c910e1e121fe4422156',
                       'd258d52fb92807189ed0ecbd75c3343c8b8e2d674611670ae2eb1033d02be89a',
                       'a8998384f3c2ca67934f8dd389cb69e14d5b2e7528088e723241649c0c5db7e5')
    for path, expected in zip(paths, expected_hashes, strict=True):
        if checksum(path) != expected:
            raise ValueError(f'Geometry decoder expects the archived manuscript figure: {path}')
    if checksum(a.review_file) != 'b36a093e5f57ba36badf30ae74b257ef25aa8d9c55aad3b6cac31cc3033bada1':
        raise ValueError('Rule-review input differs from the pinned release')
    out={'paper_commit':'6ceeaa1f81430abc0053a6218b5be658e7bbc0fe',
         'data_commit':'379fa57b7a29d1a69693ab3b8d17f3943933acb8',
         'table_source':a.source_stage, 'method':'Numerical and vector-geometry audit of authored PDFs, without original drawing code; no byte/pixel identity claim.'}
    out['verified_at_utc'] = datetime.now(timezone.utc).isoformat()
    out['panels']=[activity(a.tables,paths[0]),market(a.tables,paths[1],a.review_file),*checkpoint(a.tables,*paths[2:])]
    activity_panel, market_panel, timing_panel, coverage_panel = out['panels']
    out['scalar_checks'] = sum(panel['n_scalar_checks'] for panel in out['panels'])
    out['passes'] = (out['scalar_checks'] == 74
                     and all(panel['geometry_pass'] for panel in out['panels'])
                     and activity_panel['max_x_axis_tick_error_pt'] <= 0.01
                     and all(row[-1] for row in timing_panel['sample_size_labels'])
                     and all(row[-1] for row in coverage_panel['printed_counts']))
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(out,indent=2) + '\n', encoding='utf-8')
    if not out['passes']:
        raise SystemExit(f'Geometry or printed label mismatches. See {a.output}')
    print([(p['filename'],p['geometry_pass'],p['n_scalar_checks'],p['max_error_pt']) for p in out['panels']])

if __name__=='__main__':
    main()
