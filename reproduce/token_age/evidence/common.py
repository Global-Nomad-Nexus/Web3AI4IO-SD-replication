import os,sys,json,gzip,hashlib,csv,urllib.request,urllib.error,time,threading,concurrent.futures,datetime,base64,math,random
from collections import defaultdict,Counter
from pathlib import Path
WD=Path(__file__).resolve().parent.parent
D=WD/'inputs210';OUT=WD/'outputs';C=WD/'cache';RUN=WD/'runs'
for p in [OUT,C,RUN]:p.mkdir(exist_ok=True)
def data(p):return json.loads(Path(p).read_bytes())
def csvread(p):
 with open(p,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(p,rows,fields=None):
 rows=list(rows);p=Path(p);p.parent.mkdir(exist_ok=True,parents=True)
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields or list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)
def dump(p,x):
 p=Path(p);p.parent.mkdir(exist_ok=True,parents=True)
 tmp=p.with_suffix('.tmp'+str(threading.get_ident()));tmp.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':')));tmp.replace(p)
def uts(s):return int(datetime.datetime.fromisoformat(s).timestamp())
def iso(t):return datetime.datetime.fromtimestamp(t,datetime.timezone.utc).isoformat().replace('+00:00','Z')
def parallel(fn,jobs,n=3):
 with concurrent.futures.ThreadPoolExecutor(max_workers=n) as e:return list(e.map(fn,jobs))
def h(x):return hashlib.sha256(x).hexdigest()
def log(p,x):
 with open(p,'a')as f:f.write(json.dumps(x,ensure_ascii=False)+'\n')
def ix(v):return int(v,16) if isinstance(v,str) and v.startswith('0x') else int(v)
F=csvread(D/'sample.csv');fst=data(D/'creation_evidence.json')
assert len(F)==len(fst)==210 and h((D/'sample.csv').read_bytes())==data(D/'sample.json')['sample_sha256']
S={}
for a,z in zip(F,fst):
 assert a['sample_id']==z['id'] and z['tx']==a['creation_tx_hash_or_signature'] and z['token']==a['token_address_canonical']
 S[z['id']]=dict(z,blk=int(a['block_height_or_slot']),ts=uts(a['created_at_utc']),platform=a['platform_id'],weight=float(a['weight_7d']),idx=int(a['transaction_index']),sid=z['id'])
BSC,BASE,SOL=[list(S)[k:k+70] for k in (0,70,140)]
V4='0x498581ff718922c3f8e6a244956af099b2652b2b'
SWAP='0x40e9cecb9f5f1f1c5b9c97dec2917b7ee92e57ba5563708daca94dd84ad7112f'
TR='0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'
MGR='0x5c952063c7fc8610ffdb798152d69f0b9550762b'
BUY='0x7db52723a3b2cdd6164364b3b766e65e540d7be48ffa89582956d8eaebe62942'
SELL='0x0a5575b3648bae2210cee56bf33254cc1ddfbc7bf637c0af2ac18b14fb1bae19'
PUMP='6EF8rrecthR5Dkzon8Nwu78hRvfCKubJ14M5uBEwF6P'
AMM='pAMMBay6oceH9fJKBRHGP5D4bD4sWpmSwMn52FMfXEA'
URL={'sol':'https://api.mainnet-beta.solana.com','sol2':'https://solana-rpc.publicnode.com','bsc':'https://bsc-rpc.publicnode.com','bsc2':'https://bsc-dataseed.bnbchain.org','bsc3':'https://bsc.drpc.org','base':'https://mainnet.base.org','base2':'https://base-rpc.publicnode.com','base3':'https://base.drpc.org','sqd-base':'https://portal.sqd.dev/datasets/base-mainnet/stream','sqd-bsc':'https://portal.sqd.dev/datasets/binance-mainnet/stream'}
def req(tag,site,obj=None,ttl=36,refresh=False):
 url=URL.get(site,site);msg=json.dumps(obj,separators=(',',':')).encode() if obj is not None else b''
 key=h(url.encode()+msg);p=C/(key+'.gz')
 if p.exists() and not refresh:
  with gzip.open(p,'rt') as f:return json.load(f)
 start=time.time();code=0;body=b'';v=None;err=None
 try:
  request=urllib.request.Request(url,data=msg or None,headers={'User-Agent':'Web3AI4IO-Research/1.0','Content-Type':'application/json','Accept-Encoding':'gzip'})
  try:r=urllib.request.urlopen(request,timeout=ttl)
  except urllib.error.HTTPError as e:r=e
  with r:
   code=r.status;body=r.read(32*1024**2 if code==200 else 4096)
   raw=gzip.decompress(body) if r.headers.get('Content-Encoding')=='gzip' else body
   if code!=200:err=raw[:160].decode(errors='ignore')
   elif raw.strip():
    try:v=json.loads(raw)
    except ValueError:v=[json.loads(t) for t in raw.splitlines() if t.strip()]
    if site.startswith('sqd-') and isinstance(v,dict) and 'header'in v:v=[v]
    if isinstance(v,dict) and v.get('error'):err=str(v['error'])[:250]
    if isinstance(v,list) and any(isinstance(x,dict) and x.get('error') for x in v):err=str(next(x['error'] for x in v if x.get('error')))[:190]
   else:err='empty'
 except Exception as e:err=str(e)[:180]
 log(RUN/'requests.jsonl',dict(tag=tag,site=site,start=round(start,4),elapsed=round(time.time()-start,3),http=code,count=len(obj) if isinstance(obj,list) else 1,received=len(body),sent=len(msg),req=key,sha=h(body),err=err))
 if v is not None and not err:
  tmp=p.with_suffix('.part'+str(os.getpid())+str(threading.get_ident()))
  with gzip.open(tmp,'wt',compresslevel=3) as f:json.dump(v,f,separators=(',',':'))
  tmp.replace(p)
 return v
def rpc(tag,site,m,args):
 o=req(tag,site,dict(jsonrpc='2.0',method=m,params=args,id=1))
 return o.get('result') if isinstance(o,dict) else None
def batch(tag,site,m,pp):
 out=req(tag,site,[dict(jsonrpc='2.0',method=m,params=p,id=i+1) for i,p in enumerate(pp)])
 ls={x['id']:x.get('result') for x in out} if isinstance(out,list) else {}
 return [ls.get(i+1) for i in range(len(pp))]
def logs(net,a,b,ids,site,tag='tests'):
 q={'fromBlock':hex(a),'toBlock':hex(b)}
 if net=='base':q.update(address=V4,topics=[SWAP,[S[j]['venue'].split('|')[1] for j in ids]])
 else:q.update(address=[S[j]['token'] for j in ids],topics=[TR])
 return rpc(tag,site,'eth_getLogs',[q])
def sqd(net,a,b,ids,tag='tests',alltx=False):
 sel={'address':[V4],'topic0':[SWAP],'topic1':[S[j]['venue'].split('|')[1] for j in ids]} if net=='base' else {'address':[S[j]['token'] for j in ids],'topic0':[TR]}
 if alltx:sel['transactionLogs']=True
 q=dict(type='evm',fromBlock=a,toBlock=b,fields=dict(block=dict(number=True,timestamp=True,hash=True),log=dict(address=True,topics=True,data=True,logIndex=True,transactionIndex=True,transactionHash=True)),logs=[sel])
 return req(tag,'sqd-'+net,q)
