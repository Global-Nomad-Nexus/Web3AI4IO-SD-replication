"""Read only the original verified fields. Cache anonymised counters within each platform."""
import csv,sys,hashlib,json
from pathlib import Path
from collections import defaultdict,Counter
from datetime import datetime
from itertools import chain
days=range(8,15)
platforms=['pump.fun','clanker','four.meme']
def ingest(path,out):
    with path.open('rb')as f: assert hashlib.file_digest(f,'sha256').hexdigest()=='e5670346c228529c65c9011f6b3882ccc5034684fff97483379dbc585329e020'
    ids=[{} for p in platforms]; counts=[Counter() for p in platforms];n=0
    with path.open('r',encoding='utf-8-sig',newline='')as f:
        r=csv.reader(f)
        h=next(r); idx=[h.index(col) for col in ['platform_id','creator_address','created_at_utc','execution_status']]
        for row in r:
            p,ad,date,stat=[row[i]for i in idx]; j=platforms.index(p);ad=ad.strip(); assert ad and (j==0 or ad==ad.lower()) and stat=='success_committed'
            dt=datetime.fromisoformat(date);assert dt.year==2026 and dt.month==10 and dt.day in days and dt.utcoffset().total_seconds()==0
            address=ids[j].setdefault(ad,len(ids[j]));t=((dt.day-8)*24+dt.hour)*60+dt.minute
            counts[j][address,t]+=1;n+=1
    assert n==367373 and [len(x)for x in ids]==[98477,275,1359]
    with out.open('w') as f:
        for i,c in enumerate(counts):
            for (a,t),v in sorted(c.items()):f.write(f"{i},{a},{t},{v}\n")
    print(n, [len(x)for x in ids],sum(map(len,counts)))
if __name__=='__main__':ingest(*map(Path,sys.argv[1:3]))

