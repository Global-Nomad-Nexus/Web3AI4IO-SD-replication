from common import *
def uniq():
 lookup={S[k]['token']:k for k in BSC};seen={}
 for pat in ['part.*.json','portal.*.json','bn.*.json']:
  for p in sorted(RUN.glob(pat)):
   for x in data(p)['logs']:
    j=lookup[x['address'].lower()];ts=ix(x['blockTimestamp'])
    assert len(x['topics'])==3
    if not 0<=ts-S[j]['ts']<259200:continue
    if ix(x['blockNumber'])<S[j]['blk']:continue
    if x['transactionHash']==S[j]['tx']:continue
    key=(x['transactionHash'],ix(x['logIndex']))
    r=(j,ix(x['blockNumber']),ix(x['transactionIndex']),ix(x['logIndex']),ts,x['blockHash'],x['transactionHash'],x['topics'],x['data'])
    if key in seen:assert seen[key]==r
    seen[key]=r
 return seen
def gettodo():
 tr=uniq();good={}
 for v in tr.values():
  j,b,idx,pos,t,bh,tx,top,amt=v
  if not (RUN/('receipt.'+tx+'.json')).exists():good[tx]=v
 return list(good.values())
def pull(rows):
 xs=batch('bsc.receipts','bsc2','eth_getTransactionReceipt',[[w[6]]for w in rows])
 out=0
 for o,q in zip(xs,rows):
  if not o:continue
  j,b,idx,pos,t,bh,tx,top,amt=q
  assert o['transactionHash']==tx and o['blockHash']==bh and ix(o['status'])==1 and ix(o['blockNumber'])==b and ix(o['transactionIndex'])==idx
  assert any(ix(x['logIndex'])==pos and x['address'].lower()==S[j]['token'] and x['topics']==top and x['data']==amt for x in o['logs'])
  # Save only verified manager logs plus transaction-level provenance.
  keep=[x for x in o['logs']if x['address'].lower()==MGR and x['topics'] and x['topics'][0]in (BUY,SELL)]
  dump(RUN/('receipt.'+tx+'.json'),dict(block=b,bh=bh,idx=idx,tx=tx,tm=t,status=1,events=keep));out+=1
 print('receipts',out,len(rows),flush=True)
 return out
if __name__=='__main__':
 todo=gettodo();print('need',len(todo),flush=True)
 if todo:parallel(pull,[todo[i:i+10]for i in range(0,len(todo),10)],2)
