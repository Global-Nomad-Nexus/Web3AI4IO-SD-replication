"""Compare each observed graph with aggregated, degree-preserving reference graphs."""
from pathlib import Path
import csv, json, statistics
HERE = Path(__file__).resolve().parent
def drawfile(method, width):
    return ('within' if method=='within' else 'rewired')+('' if width==60 else str(width))+'.csv'
def compute(root=HERE):
    graphs=json.loads((root/'sample.json').read_text())
    result=[]
    for minutes in (30,60,120):
        for method in ('week','within'):
            with (root/drawfile(method,minutes)).open() as f:
                rows=list(csv.DictReader(f))
            for j,g in enumerate(graphs):
                info=next(x for x in g['sensitivity'] if x['minutes']==minutes)
                ss=[r for r in rows if int(r['platform'])==j]
                obs=[r for r in ss if r['replicate']=='0']
                assert len(obs)==1 and int(obs[0]['k'])==info['k'] and int(obs[0]['core_addresses'])==info['addresses']
                for steps in (5,20):
                    draws=[r for r in ss if int(r['proposals_per_edge'])==steps]
                    assert sorted(int(r['replicate']) for r in draws)==list(range(1,100))
                    sample=[int(r['k']) for r in draws]
                    mean=statistics.mean(sample)
                    assert mean>0
                    result.append(dict(platform=g['name'],minutes=minutes,shuffle=method,steps_per_edge=steps,
                        addresses=g['n'],two_core=info['two_core'],two_core_fraction=info['two_core']/g['n'],
                        deepest_k=info['k'],deepest_addresses=info['addresses'],deepest_fraction=info['addresses']/g['n'],
                        launch_share=info['share'],draws=len(sample),minimum=min(sample),mean=mean,maximum=max(sample),
                        ratio=info['k']/mean))
    assert len(result)==36
    return result
def save(rows,path):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
if __name__=='__main__':
    out=HERE/'art'
    out.mkdir(exist_ok=True)
    save(compute(),out/'comparison.csv')
