"""One-hour launch forecasts and sample autocorrelations. No future data in fits."""
from pathlib import Path
from datetime import datetime,timedelta
from statistics import mean
import csv, json, math, sys

def estimate(folder):
    with (folder/'products/temporal_hours.csv').open(encoding='utf-8-sig') as f:
        raw=list(csv.DictReader(f))
    assert len(raw)==504 and sum(int(r['launches']) for r in raw)==367373
    results={}
    for k in ('pump.fun','clanker','four.meme'):
        rows=sorted((v for v in raw if v['platform']==k),key=lambda v:v['hour_utc'])
        dates=[datetime.fromisoformat(r['hour_utc'].replace('Z','+00:00')) for r in rows]
        assert len(dates)==168 and all(t==dates[0]+timedelta(hours=i) for i,t in enumerate(dates))
        z=[math.log1p(int(r['launches'])) for r in rows]
        centered=[x-mean(z) for x in z]
        variance=sum(x*x for x in centered)
        acf=[sum(a*b for a,b in zip(centered,centered[j:]))/variance for j in range(1,25)]
        scores={'ar':[],'persistence':[],'last_day':[],'mean':[]}
        for h in range(96,len(z)):
            x,y=z[:h-1],z[1:h]
            mx,my=mean(x),mean(y)
            beta=sum((a-mx)*(b-my) for a,b in zip(x,y))/sum((a-mx)**2 for a in x)
            scores['ar'].append(abs(my+beta*(z[h-1]-mx)-z[h]))
            scores['persistence'].append(abs(z[h-1]-z[h]))
            scores['last_day'].append(abs(z[h-24]-z[h]))
            scores['mean'].append(abs(mean(z[:h])-z[h]))
        assert len(scores['ar'])==72 and dates[96].day==12
        results[k]={'acf':acf,'n':len(z),'test':72,'mae':{j:mean(v) for j,v in scores.items()}}
    return results

if __name__=='__main__':
    print(json.dumps(estimate(Path(sys.argv[1])),indent=2,allow_nan=False))
