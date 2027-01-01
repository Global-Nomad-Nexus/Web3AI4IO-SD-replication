import json,csv,collections,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent;top=P.parent;src=top/'dataset';output=top/'space'
def read(f):
 with (src/f).open(newline='')as stream:return list(csv.DictReader(stream))
ps=['pump.fun','clanker','four.meme'];cs=['Solana','Base','BSC'];data=[]
for platform,c in zip(ps,cs):
 q={'p':platform,'chain':c}
 z=[r for r in read('products/temporal_hours.csv')if r['platform']==platform]
 q['volume']=[int(v['launches'])for v in z];q['links']=[int(v['edges'])for v in z]
 for e in ['bridge','cpi']:
  q[e]=[int(r['launches'])for r in read('products/calendar_event.csv') if r['event']==e and r['platform']==platform]
 a=[r for r in read('products/trading_summary.csv')if r['chain']==c]
 for k in ['active','launch_venue_active','active_ex_creation','ever','ever_ex_creation']:q[k]=[int(r[k])for r in a]
 q['creation']=int(a[0]['creation'])
 b=[r for r in read('products/participation.csv')if r['platform']==platform][0]
 q.update({k:float(b[k]) for k in b if k!='platform'})
 b=[r for r in read('products/concentration.csv')if r['platform']==platform][0]
 q.update({k:float(b[k])for k in ['hhi','top1_volume','once','gini','entropy_normalised']})
 q.update({r['variable']:float(r['value']) for r in read('examples/inquiry.csv') if r['scope']==platform})
 q['days']=[int(r['launches']) for r in read('products/entry_days.csv') if r['platform']==platform]
 assert sum(q['volume'])==sum(q['days'])
 data.append(q)
assert sum(sum(v['links'])for v in data)==167136
s=(P/'index.tpl').read_text().replace('/*SCRIPT*/',(P/'app.js').read_text()).replace('__DATA__',json.dumps(data,separators=(',',':')))
(output/'index.html').write_text(s)
print(len(s))
