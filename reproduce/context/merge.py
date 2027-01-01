"""Reproduce three public companion files from contextual observations and scope counts."""
from pathlib import Path
import csv,sys
def read(f):
    with f.open(encoding='utf-8-sig',newline='') as s:return list(csv.DictReader(s))
def main(folder,out):
    out.mkdir(parents=True,exist_ok=True)
    for label,bucket,key,expected,total in [
        ('token_age','sample',['platform'],2660,2595),
        ('temporal_hours','hours',['platform','hour_utc'],6384,6232),
        ('calendar_event','minutes',['platform','event','minute'],155040,151067)]:
        fields=lambda r:tuple(r[j] for j in key)
        pairs=read(Path(__file__).parent/'coverage'/('context_'+bucket+'.csv'))
        assert sum(int(r['valid']) for r in pairs)==total and sum(int(r['expected']) for r in pairs)==expected
        grouped={fields(r):r for r in pairs}
        rows=read(folder/(label+'_context.csv'))
        assert len(grouped)==len(pairs) and set(grouped)=={fields(r) for r in rows}
        for row in rows:
            pm=grouped[fields(row)]
            assert pm['chain']==row['chain'] and pm.get('anchor_utc',row['context_at_utc'])==row['context_at_utc']
            pre='pm_platform_sample_' if bucket=='sample' else 'pm_'
            row[pre+'candidate_pairs']=pm['expected']
            row[pre+'eligible_pairs']=pm['valid']
        with (out/(label+'_context.csv')).open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]))
