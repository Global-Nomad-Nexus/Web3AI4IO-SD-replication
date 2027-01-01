from common import *
ALPH='123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
def b58d(x):
 t=0
 for c in x:t=t*58+ALPH.index(c)
 return bytes(len(x)-len(x.lstrip('1')))+t.to_bytes((t.bit_length()+7)//8,'big')
def enc(x):
 n=int.from_bytes(x,'big');r=''
 while n:n,c=divmod(n,58);r=ALPH[c]+r
 return '1'*(len(x)-len(x.lstrip(b'\0')))+r
def disc(s):return hashlib.sha256(('event:'+s).encode()).digest()[:8]
def u(x):return int.from_bytes(x,'little')
def events(o,mint,curve,pool=''):
 mk=b58d(mint);ck=b58d(curve)
 cpi=[];logev=[];migration=[];stack=[];pks=set()
 for a in o['meta']['innerInstructions'] or []:
  for n,r in enumerate(a['instructions']):
   if r['programId']not in [PUMP,AMM] or not 'data'in r:continue
   pks.add(r['programId']);v=b58d(r['data'])
   if v[:8]==bytes.fromhex('e445a52e51cb9a1d'):cpi.append((r['programId'],v[8:],str(a['index'])+'.'+str(n)))
 for i,r in enumerate(o['meta']['logMessages']or []):
  if r.startswith('Program ') and ' invoke [' in r:stack.append(r.split()[1]);pks.add(stack[-1])
  elif stack and r.startswith('Program ') and (r.endswith(' success')or ' failed: ' in r):stack.pop()
  elif stack and stack[-1] in [PUMP,AMM] and r.startswith('Program data: '):
   logev.append((stack[-1],base64.b64decode(r[14:]),'log'+str(i)))
 legs=[]
 for prog,d,pos in cpi+[(x,y,z) for x,y,z in logev if not any(x==a and y==b for a,b,c in cpi)]:
  if prog==PUMP and d[:8]==disc('CompletePumpAmmMigrationEvent') and d[40:72]==mk and d[96:128]==ck:
   migration.append(enc(d[136:168]))
  if prog==PUMP and d[:40]==disc('TradeEvent')+mk and len(d)>=89:
   a=u(d[48:56]);q=u(d[40:48]);side='buy' if d[56] else 'sell';actor=enc(d[57:89]);qn='native'
   off=8+32+8+8+1+32+8+4*8+32+8+8+32+8+8+1+4*8
   off+=4+u(d[off:off+4])+1+4*8
   off+=4+u(d[off:off+4])*34
   if len(d)>=off+80 and u(d[off+32:off+40])>0:qn=enc(d[off:off+32]);q=u(d[off+32:off+40])
  elif prog==AMM and pool and d[:8] in [disc('BuyEvent'),disc('SellEvent')] and d[120:152]==b58d(pool):
   a=u(d[16:24]);q=u(d[64:72]);actor=enc(d[152:184]);qn='pool_quote';side='buy' if d[:8]==disc('BuyEvent') else 'sell'
  else:continue
  if a*q>0:legs.append(dict(a=a,q=q,side=side,actor=actor,pos=pos,quote=qn))
 return legs,migration, (PUMP in pks or AMM in pks)
def readtxn(t):
 j,k,ref,slot,tm,pool=t;p=RUN/(j+'-'+k+'-'+ref+'.tx.json');return p
def fetch(todo):
 opts=dict(encoding='jsonParsed',maxSupportedTransactionVersion=1,commitment='finalized')
 payload=[[r[2],opts]for r in todo]
 out=batch('sol.trades','sol','getTransaction',payload) if len(payload)>1 else [rpc('sol.trades','sol','getTransaction',payload[0])]
 ok=0
 for t,o in zip(todo,out):
  j,k,ref,slot,tm,pool=t
  if not o:continue
  assert o['transaction']['signatures'][0]==ref and o['meta']['err']==None and o['slot']==slot and o['blockTime']==tm
  legs,mig,inv=events(o,S[j]['token'],S[j]['venue'],pool)
  acct=[x['pubkey']for x in o['transaction']['message']['accountKeys']]
  assert (pool or S[j]['venue'])in acct
  dump(readtxn(t),dict(j=j,k=k,tx=ref,slot=slot,tm=tm,pool=pool,legs=legs,mig=mig,invoked=inv,truncated=any('truncated' in s for s in o['meta']['logMessages'] or [])))
  ok+=1
 print('soltx',len(todo),ok,todo[0][:2],flush=True)
 return ok
def poolmap():
 out={x['id']:x['migrations'][0]['pool']for x in data(D/'sol-curve.json') if x['migrations']}
 for p in RUN.glob('P160-c-*.tx.json'):
  r=data(p)
  if r['mig']:out['P160']=r['mig'][0]
 return out
def tasks(mode='priority'):
 todo=[];pm=poolmap()
 for p in sorted(RUN.glob('P*.sig.json')):
  j=p.name[:4];k='p' if 'pool'in p.name else 'c';pool=pm.get(j,'')if k=='p' else ''
  r=data(p);ss=S[j]
  if not r['matched']:continue
  group=defaultdict(list)
  for ref,slot,tm in r['records'][::-1]:
   if not tm or not 0<=tm-ss['ts']<259200 or ref==ss['tx']:continue
   group[(tm-ss['ts'])//86400].append((j,k,ref,slot,tm,pool))
  for day,items in group.items():
   done=[v for v in items if readtxn(v).exists()]
   if mode=='all':todo.extend([v for v in items if not readtxn(v).exists()]);continue
   if mode=='priority' and done and any(data(readtxn(v))['legs'] for v in done):continue
   if mode=='priority' and day==0 and (ss['trades'] or j in ('P144','P148','P156','P197')) and len(items)>4:continue
   cand=[v for v in items if not readtxn(v).exists()]
   if not cand:continue
   if mode=='priority':todo.extend(cand[:1] if len(cand)>4 else cand)
   elif mode=='tail':todo.extend(cand[-1:] if len(cand)>5 else cand)
 return todo
if __name__=='__main__':
 size=int(sys.argv[1]);mode=sys.argv[2]
 for it in range(int(sys.argv[3])):
  v=tasks(mode)
  if not v:break
  if mode=='all':c=Counter(t[0]for t in v);v.sort(key=lambda t:(c[t[0]],t[0]))
  failed=0
  for i in range(0,min(len(v),int(sys.argv[4])),size):
   n=fetch(v[i:i+size]);failed=0 if n else failed+1
   if failed>=3:break
   time.sleep(.75 if n else 4)
  if it+1<int(sys.argv[3]):time.sleep(3)
