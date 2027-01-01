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
# Bundle drawing code, data and the original typefaces into one offline document.
import base64
fontCSS=[]
for face,file,weight,style in [('DM Sans','DMSans_400Regular.ttf',400,'normal'),('DM Sans','DMSans_700Bold.ttf',700,'normal'),('Lora','Lora_400Regular_Italic.ttf',400,'italic')]:
 raw=base64.b64encode((P/'fonts'/file).read_bytes()).decode('ascii')
 fontCSS.append(f"@font-face{{font-family:'{face}';font-weight:{weight};font-style:{style};font-display:swap;src:url(data:font/ttf;base64,{raw}) format('truetype')}}")
for license in sorted((P/'fonts').glob('*OFL.txt')):
 fontCSS.append('/*'+license.read_text().replace('*/','* /')+'*/')
code='\n'.join((P/name).read_text() for name in ['app.js','early.js','five.js','six.js','home.js','navigation.js'])
s=(P/'index.tpl').read_text().replace('/*SCRIPT*/',code).replace('/*FACES*/','\n'.join(fontCSS)).replace('/*SKIN*/',(P/'skin.css').read_text()).replace('__DATA__',json.dumps(data,separators=(',',':')))
assert s.count('<script>')==1 and '__DATA__' not in s
(output/'index.html').write_text(s)
print(len(s))
