"""Freeze the planned 210 launches before any lookup. Requires Python 3.12."""
import random,csv,hashlib,json,time,sys
from collections import defaultdict,Counter
from datetime import datetime,timedelta,timezone
from pathlib import Path
seed=20261231
def sha(f):
    with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def run(reg,out):
    out.mkdir(exist_ok=True,parents=True)
    start=time.perf_counter()
    h=sha(reg)
    assert h=='e5670346c228529c65c9011f6b3882ccc5034684fff97483379dbc585329e020'
    groups=defaultdict(list)
    with reg.open() as s:
        for r in csv.DictReader(s):
            assert r['execution_status']=='success_committed'
            groups[(r['chain_key'],r['created_at_utc'][:10])].append(r['token_id'])
    assert sum(map(len,groups.values()))==367373 and len(groups)==21
    rng=random.Random(seed); plan={}; populations=[]
    for key,ids in sorted(groups.items()):
        assert len(ids)==len(set(ids))
        populations.append([*key,len(ids)])
        for rank,i in enumerate(rng.sample(sorted(ids),10),1):
            plan[i]={'sample_id':f'P{len(plan)+1:03}','rank':rank,'nested':int(rank<=2),'N':len(ids),'weight_7d':len(ids)/10,'weight_nested':len(ids)/2 if rank<=2 else ''}
    assert len(plan)==210
    public=['chain_key','platform_id','token_id','token_address_canonical','creation_tx_hash_or_signature','created_at_utc','block_height_or_slot','transaction_index','log_index','native_instruction_path','program_or_factory_address','platform_version_id']
    fields=public+['initial_attributes_json','native_receipt_raw_ref','native_block_raw_ref','block_hash','instruction_commitment_evidence_ref']
    compare=defaultdict(Counter);allhours=defaultdict(Counter)
    with reg.open() as s:
        for r in csv.DictReader(s):
            i=r['token_id'];ts=datetime.fromisoformat(r['created_at_utc'])
            delta=(ts-datetime(2026,10,9,13,48,tzinfo=timezone.utc)).total_seconds()
            if -86400<=delta<86400:compare[r['platform_id']][int(delta//21600)]+=1
            allhours[r['platform_id']][ts.strftime('%Y-%m-%dT%H')]+=1
            if i not in plan:continue
            d=plan[i]
            for k,hours in [('end7',168),('start30',696),('end30',720),('start60',1416),('end60',1440)]:
                d[k]=(ts+timedelta(hours=hours)).strftime('%Y-%m-%dT%H:%M:%SZ')
            d.update({k:r[k] for k in fields})
    assert all(len(d['token_id']) for d in plan.values())
    with (out/'sample.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=[k for k in next(iter(plan.values())) if k not in fields or k in public])
        w.writeheader();w.writerows({k:v for k,v in r.items() if k in w.fieldnames} for r in plan.values())
    (out/'private.json').write_text(json.dumps(list(plan.values()),indent=1))
    (out/'issuance.json').write_text(json.dumps(dict(around_notice=compare,by_hour=allhours),sort_keys=True,indent=1))
    meta={'seed':seed,'python':sys.version.split()[0],'registry_sha256':h,'stratum_sizes':populations,'sample_sha256':sha(out/'sample.csv'),'wall_seconds':round(time.perf_counter()-start,4)}
    stable={k:v for k,v in meta.items() if k not in ('python','wall_seconds')}
    (out/'sample.json').write_text(json.dumps(stable,indent=2))
    print(meta['sample_sha256'],meta['wall_seconds'],{k:dict(v) for k,v in compare.items()})
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))

