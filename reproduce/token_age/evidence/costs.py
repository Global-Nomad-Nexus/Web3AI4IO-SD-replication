"""Read frozen request counters and project lookup units, not an API quotation."""
from common import *
def stats():
 probe=data(RUN/'probe.json')
 q=[json.loads(line) for line in open(RUN/'requests.jsonl')]
 flux=dict(http=len(probe)+len(q),subrequests=sum(r['count']for r in q)+len(probe),body_bytes=sum(r['received']for r in q)+sum(r['bytes_in']for r in probe),success_http=sum(r['http']==200 for r in q+probe),flagged=sum(bool(r['err']) for r in q)+sum(r['http']!=200 for r in probe),wall_s_excl_probes=round(max(r['start']+r['elapsed']for r in q)-min(r['start'] for r in q),1),api_fees_usd=0)
 grouped=[]
 for site in sorted({r['site']for r in q+probe}):
  b=[r for r in q if r['site']==site];a=[r for r in probe if r['site']==site]
  grouped.append(dict(source=site,http=len(b)+len(a),subrequests=sum(r['count']for r in b)+len(a),body_bytes=sum(r['received']for r in b)+sum(r['bytes_in']for r in a),flagged=sum(bool(r['err'])for r in b)+sum(r['http']!=200 for r in a),api_fees_usd=0))
 write(OUT/'network_cost.csv',grouped)
 assert sum(r['body_bytes'] for r in grouped)==flux['body_bytes']
 d=csvread(OUT/'solana_decode.csv');t=defaultdict(Counter)
 for k in d:
  j=k['sample_id']
  if k['hours']=='24':t[j]['pages']+=math.ceil(int(k['history_entries'])/1000)
  t[j]['successful_refs']+=int(k['eligible_transactions'])
  t[j]['inspections']+=int(k['inspected'])
  t[j]['witness_or_exclusion']+=1 if int(k['positive_legs']) else int(k['eligible_transactions'])
 # One row for each successful Transfer transaction requiring an extra manager receipt.
 from bsc_receipts import uniq
 for j,tx in set((r[0],r[6])for r in uniq().values()):t[j]['bsc_receipts']+=1
 weight=lambda j:S[j]['weight']
 assert abs(sum(weight(j)for j in S)-367373)<.01
 for key in ('pages','successful_refs','inspections','witness_or_exclusion','bsc_receipts'):
  actual=sum(t[j][key] for j in S);pred=sum(weight(j)*t[j][key]for j in S)
  flux[key]=dict(observed=actual,projected=round(pred),max_token=max(t[j][key]for j in S))
 top=sorted((t[j]['successful_refs'] for j in SOL),reverse=True)
 flux['sol_top3_pct']=round(100*sum(top[:3])/sum(top),2)
 flux['sol_projected_ex_top3_contribution']=round(sum(t[j]['successful_refs']*weight(j)for j in sorted(SOL,key=lambda j:-t[j]['successful_refs'])[3:]))
 evm=csvread(OUT/'evm_scale.csv')
 est={r['platform']:int(r['approx_log_queries'])for r in evm if r['assumed_filter_cap']==r['observed_max']}
 flux['evm_log_filters']=est
 base=sum(est.values())+flux['bsc_receipts']['projected']+flux['pages']['projected']+367373
 flux['scope']='Sample-weighted work scenarios. One venue resolution per launch, log filters, BSC follow-up receipts and Solana signature pages plus decoding. Excludes calibration, duplicates, retries, historical states, QA and overhead.'
 for k in ('witness_or_exclusion','inspections','successful_refs'):
  n=base+flux[k]['projected']
  flux[k]['scenario_calls']=n;flux[k]['days_at_10_per_s']=round(n/864000,2)
  flux[k]['hypothetical_USD_per_million_5']=round(n*5/1000000,2)
 print(json.dumps(flux,indent=1))
 dump(OUT/'cost_scenarios.json',flux)
if __name__=='__main__':stats()
