"""Rebuild the private three-chain event panel from frozen, normalized RPC evidence.
No network requests. Half-open bins, no forward fill, no imputation across venues."""
from common import *
from soltrades import poolmap,readtxn
from bsc_receipts import uniq
from bisect import bisect_left
DAY=86400
def words(x,signed=False):return [int.from_bytes(bytes.fromhex(x[i:i+64]),'big',signed=signed) for i in range(2,len(x),64)]
def union(a,z,chunks):
 at=a
 for x,y in sorted(chunks):
  if x>at:break
  at=max(at,y+1)
 return at>z
def truth(n,covered):return 'yes' if n else 'no' if covered else 'unknown'
def combine(status):return 'yes' if 'yes' in status else 'unknown' if 'unknown'in status else 'no'
def analyze():
 E={};bounds=data(RUN/'bounds.json')
 flags=defaultdict(dict);state=[];counts=Counter();pm=poolmap()
 def record(j,k,tx,b,t,pos,a,q,side,quote,fee='',lp=''):
  s=S[j]
  assert int(a)>0 and int(q)>0 and side in ('buy','sell')
  if not 0<=t-s['ts']<3*DAY:return
  if isinstance(pos,list):pos='.'.join(map(str,pos))
  key=(j,k,tx,str(pos))
  value=dict(sample_id=j,platform=s['platform'],window_end_h=((t-s['ts'])//DAY+1)*24,venue=k,tx=tx,block_or_slot=b,position=pos,trade_utc=iso(t),age_s=t-s['ts'],creation_tx=int(tx==s['tx']),side=side,token_raw=str(a),quote_raw=str(q),quote_id=quote,fee_raw=fee,lp_fee_pips=lp)
  if key in E:assert E[key]==value
  E[key]=value
 def add_creation(j,quote):
  s=S[j]
  for r in s['trades']:
   record(j,'launch',s['tx'],s['blk'],s['ts'],r['position'],r['token_raw'],r['quote_raw'],r['side'],quote,r.get('fee_raw',''))
 # Base V4 indexed pool ID, block stamps and launch controls
 covered=defaultdict(list);baseids={S[j]['venue'].split('|')[1]:j for j in BASE}
 assert len(baseids)==70
 for p in sorted(RUN.glob('base.*.json')):
  x=data(p)
  for j in x['ids']:covered[j].append((x['a'],x['z']))
  for r in x['logs']:
   j=baseids[r['topics'][1]];s=S[j];t=ix(r['blockTimestamp']);b=ix(r['blockNumber'])
   assert j in x['ids'] and x['a']<=b<=x['z'] and r['address'].lower()==V4 and r['topics'][0]==SWAP and not r.get('removed')
   assert t==s['ts']+2*(b-s['blk'])
   a,q,_,_,_,lp=words(r['data'],True)
   if s['token']==s['asset1']:a,q=q,a;quote=s['asset0']
   else:assert s['token']==s['asset0'];quote=s['asset1']
   if a*q==0:
    if 0<=t-s['ts']<3*DAY:counts['base_excluded_zero_leg']+=1
    continue
   assert a*q<0
   record(j,'launch',r['transactionHash'],b,t,ix(r['logIndex']),abs(a),abs(q),'buy' if a>0 else 'sell',quote,lp=lp)
 for j in BASE:
  s=S[j]
  for r in s['trades']:
   q=E[(j,'launch',s['tx'],str(r['position']))]
   assert (q['side'],q['token_raw'],q['quote_raw'])==(r['side'],r['token_raw'],r['quote_raw'])
  for i in range(3):
   ok=union(s['blk']+43200*i,s['blk']+43200*(i+1)-1,covered[j])
   flags[j,i].update(primary=ok,extended=ok,all_legs=ok)
 checked=set()
 for p in RUN.glob('good.base.*.json'):
  for q in data(p):
   assert E[(q['sid'],'launch',q['tx'],str(q['log']))]['window_end_h']==24*q['day']
   checked.add((q['sid'],q['day']))
 assert checked=={(r['sample_id'],r['window_end_h']//24)for r in E.values()}
 counts['base_confirmed_positive_cells']=len(checked)
 # BSC joined Transfer ranges and successful receipts, with independent point-state checks
 controls=set();ids={S[j]['token']:j for j in BSC};quote={};miss=set()
 for pat in ['part.*.json','portal.*.json','bn.*.json']:
  for p in RUN.glob(pat):
   x=data(p)
   for j in x['ids']:covered[j].append((x['a'],x['z']))
   for v in x['logs']:
    j=ids[v['address'].lower()]
    assert j in x['ids'] and x['a']<=ix(v['blockNumber'])<=x['z'] and v['topics'][0]==TR and not v.get('removed')
    if v['transactionHash']==S[j]['tx']:controls.add(j)
 for j in BSC:
  s=S[j];prev=s['blk']
  for h0 in [0,24,48,72]:
   x=data(RUN/f'{j}.{h0}.state.json');f=x['fields']
   assert f[0]==2 and f[1]==int(MGR,16) and f[11]==0
   if h0:
    b,t,b1,t1=bounds[j+':'+str(h0)]
    assert b1==b+1 and t<s['ts']+h0*3600<=t1 and b==x['bn']
    ok=union(prev,b,covered[j]) and j in controls
    assert quote[j]=='0x%040x'%f[2]
    flags[j,h0//24-1].update(primary=ok,extended=ok,all_legs=ok)
    prev=b+1
   else:
    quote[j]='0x%040x'%f[2];add_creation(j,quote[j])
    assert x['bn']==s['blk']
   state.append(dict(sample_id=j,hours=h0,block=x['bn'],time_utc=iso(t if h0 else s['ts']),quote_id=quote[j],offers_raw=f[7],funds_raw=f[9],liquidity_added=f[11]))
 counts['bsc_launch_controls']=len(controls)
 transfers=uniq();seen=set()
 for j,b,idx,pos,t,bh,tx,top,amt in transfers.values():
  i=(t-S[j]['ts'])//DAY;p=RUN/('receipt.'+tx+'.json')
  if not p.exists():
   flags[j,i].update(primary=False,extended=False,all_legs=False);miss.add(tx);continue
  o=data(p);assert (o['status'],o['block'],o['idx'],o['bh'],o['tx'],o['tm'])==(1,b,idx,bh,tx,t)
  if (j,tx) in seen:continue
  seen.add((j,tx))
  for v in o['events']:
   assert v['address'].lower()==MGR and v['transactionHash']==tx and v['topics'][0]in (BUY,SELL)
   w=words(v['data']);assert len(w)==8
   if w[0]!=int(S[j]['token'],16):continue
   if w[3] and w[4]:
    record(j,'launch',tx,b,t,ix(v['logIndex']),w[3],w[4],'buy' if v['topics'][0]==BUY else 'sell',quote[j],fee=str(w[5]))
 counts.update(dict(bsc_transfers=len(transfers),bsc_receipts=len(seen),bsc_receipts_missing=len(miss)))
 # Solana complete signature walks, targeted successful transaction decoding
 completed={o['id']for o in data(D/'sol-curve.json') if o['curve_complete']==1}
 assert set(pm)<=completed
 counts['verified_migrations']=len(pm)
 audits=[]
 for j in SOL:
  s=S[j];add_creation(j,'curve_raw')
  for i in range(3):flags[j,i].update(primary=False,extended=j not in completed or j in pm,all_legs=True)
  for k in ['c']+(['p']if j in pm else []):
   p=RUN/(j+('.pool'if k=='p'else '')+'.sig.json');load=data(p) if p.is_file() else dict(matched=False,total=0,records=[])
   records=load['records'];ok=load['matched']
   if ok:
    assert load['ordered'] and len(records)==len({v[0]for v in records}) and all(v[2]!=None for v in records)
    if k=='c':assert [s['tx'],s['blk'],s['ts']]in records
    else:
     m=next((v['migrations'][0]for v in data(D/'sol-curve.json')if v['id']==j and v['migrations']),None)
     if not m:m=next(data(p)for p in RUN.glob('P160-c-*.tx.json')if data(p)['mig'])
     assert any(tx==m['tx'] and b==m['slot'] for tx,b,t in records)
   for i in range(3):
    g=[(j,k,tx,b,t,pm[j] if k=='p' else '')for tx,b,t in records if tx!=s['tx'] and i*DAY<=t-s['ts']<(i+1)*DAY]
    inspected=0;hits=0;cut=0
    for item in g:
     p=readtxn(item)
     if not p.exists():continue
     r=data(p);inspected+=1
     assert [r['j'],r['k'],r['tx'],r['slot'],r['tm'],r['pool']]==list(item)
     if r['truncated']:cut+=1
     for v in r['legs']:
      hits+=1
      record(j,'launch' if k=='c' else 'successor',r['tx'],r['slot'],r['tm'],v['pos'],v['a'],v['q'],v['side'],v['quote'])
    # A positive requires one decoded swap. A negative requires every successful candidate to be resolved.
    cert=ok and (hits>0 or inspected==len(g) and not cut)
    if k=='c':flags[j,i]['primary']=cert
    flags[j,i]['extended'] &= cert
    flags[j,i]['all_legs'] &= ok and inspected==len(g) and cut==0
    audits.append(dict(sample_id=j,market=k,hours=(i+1)*24,anchor=int(ok),history_entries=load['total'],eligible_transactions=len(g),inspected=inspected,truncated=cut,positive_legs=hits))
 # Day indicators and cumulative status. No completed record is inferred from a flat balance.
 rows=[];events=sorted(E.values(),key=lambda r:(r['sample_id'],r['age_s'],r['tx'],str(r['position'])))
 for j,s in S.items():
  ever=[];post=[];first=None
  for i in range(3):
   h0=(i+1)*24
   ev=[r for r in events if r['sample_id']==j and r['window_end_h']==h0]
   pri=[r for r in ev if r['venue']=='launch'];f=flags[j,i]
   ever.append(truth(ev,f['extended']));post.append(truth(any(not r['creation_tx']for r in ev),f['extended']))
   if first==None and ev:first=min(r['age_s']for r in ev)
   exact=f['all_legs'] and f['extended']
   rows.append(dict(sample_id=j,network=s['network'],platform=s['platform'],created_utc=iso(s['ts']),window_end_h=h0,window_start_utc=iso(s['ts']+DAY*i),checkpoint_utc=iso(s['ts']+DAY*(i+1)),creation_trade=int(bool(s['trades'])),launch_venue_active=truth(pri,f['primary']),successor_active=truth(len(ev)-len(pri),f['extended']) if j in completed else 'na',active=ever[-1],active_ex_creation=post[-1],ever=combine(ever),ever_ex_creation=combine(post),first_witness_age_s=first,legs_observed=len(ev),buy_legs=sum(r['side']=='buy' for r in ev),sell_legs=sum(r['side']=='sell' for r in ev),distinct_trade_tx_seen=len({r['tx'] for r in ev}),event_count_scope='complete' if exact else 'lower_bound',quote_raw_total=sum(int(r['quote_raw'])for r in ev) if exact and len({r['quote_id'] for r in ev})<=1 else '',quote_id=ev[0]['quote_id'] if ev and len({r['quote_id'] for r in ev})==1 else ''))
 assert len(rows)==630 and len({(r['sample_id'],r['window_end_h'])for r in rows})==630
 assert sum(bool(s['trades'])for s in S.values())==151
 groups=[]
 for label,idx in [('Solana',SOL),('Base',BASE),('BSC',BSC),('Total',list(S))]:
  for h0 in (24,48,72):
   w=[r for r in rows if r['sample_id']in idx and r['window_end_h']==h0]
   res=dict(chain=label,hours=h0,n=len(idx),creation=sum(r['creation_trade']for r in w))
   res.update({k:sum(r[k]=='yes'for r in w)for k in ['launch_venue_active','successor_active','active','active_ex_creation','ever','ever_ex_creation']})
   res.update(unknown=sum(r['active']=='unknown' for r in w),unknown_ex_creation=sum(r['active_ex_creation']=='unknown'for r in w),complete_counts=sum(r['event_count_scope']=='complete'for r in w),legs_seen=sum(r['legs_observed']for r in w))
   groups.append(res)
   print(*res.values())
 print(counts)
 for name,x in [('token_age_trade',rows),('trade_evidence',events),('activity_summary',groups),('bsc_point_states',state),('solana_decode',audits)]:write(OUT/(name+'.csv'),x)
 dump(OUT/'audit.json',dict(counts))
 return rows
if __name__=='__main__':analyze()
