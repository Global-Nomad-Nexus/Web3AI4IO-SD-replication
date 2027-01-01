"""Rebuild the ten derived views from the frozen tables. Python 3.12, no network."""
import argparse,csv,hashlib,json,math,statistics
from datetime import datetime, timedelta
from pathlib import Path
from collections import Counter,defaultdict
HERE=Path(__file__).resolve().parent
PLAT=['pump.fun','clanker','four.meme']
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def write(p,seq):
    seq=iter(seq);head=next(seq)
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=head.keys(),lineterminator='\n')
        w.writeheader();w.writerow(head);w.writerows(seq)
def stamp(s):return datetime.fromisoformat(s).timestamp()
def metrics(counts):
    v=sorted(counts);m=len(v);n=sum(v)
    p=[x/n for x in v]
    h=-math.fsum(x*math.log2(x) for x in p)
    g=sum((2*i-m-1)*k for i,k in enumerate(v,1))/(m*n)
    hhi=sum(x*x for x in v)/(n*n)
    running=0
    for k,x in enumerate(reversed(v),1):
        running+=x
        if 2*running>n:break
    assert 2*(running-x)<=n<2*running
    return dict(launches=n,addresses=m,once=v.count(1),top1_count=math.ceil(m/100),top1_volume=sum(v[-math.ceil(m/100):]),top_address=v[-1],entropy_bits=h,entropy_normalised=h/math.log2(m) if m>1 else '',gini=g,hhi=hhi,effective_addresses=1/hhi,majority_k=k,majority_volume=running,volume_at_k_minus_1=running-x)
def main(core,out):
    out.mkdir(parents=True,exist_ok=True)
    locks=json.loads((HERE/'inputs/source-checksums.json').read_text())
    for key in ['registry.csv','metadata_coverage.csv']:
        with (core/key).open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==locks[key]
    calendar={r['id']:r for r in read(HERE/'inputs/calendar_inputs.csv')}
    start,end=[int(stamp(calendar['cohort'][s])) for s in ['start_utc','end_exclusive_utc']]
    anchors={k:int(stamp(calendar[k]['start_utc'])//60)*60 for k in ['bridge','cpi']}
    sizes=dict(bridge=1440,cpi=600)
    assert all(start<=a-60*sizes[k]<a+60*sizes[k]<=end for k,a in anchors.items())
    metadata=list(read(core/'metadata_coverage.csv'))
    keys={r['token_id'] for r in metadata};ts={};assert len(keys)==4668
    roles=Counter();freq=defaultdict(Counter);event=Counter();totals=Counter();bysec=defaultdict(Counter)
    for r in read(core/'registry.csv'):
        pid=r['platform_id']; a=r['creator_address'].strip(); day=r['created_at_utc'][:10];t=stamp(r['created_at_utc'])
        assert a and pid in PLAT and start<=t<end and r['execution_status']=='success_committed'
        if pid!='pump.fun':assert a==a.lower()
        if r['token_id'] in keys:ts[r['token_id']]=t
        roles[pid,r['creator_role_definition']]+=1
        freq[pid,'week'][a]+=1;freq[pid,day][a]+=1;totals[pid]+=1
        bysec[pid][int(t)]+=1
        for k,origin in anchors.items():
            j=int((t-origin)//60)
            if -sizes[k]<=j<sizes[k]:event[k,pid,j]+=1
    assert sum(totals.values())==367373 and len(ts)==4668 and len(freq)==24
    print('Creator role frequencies',roles)
    degree=[];summary=[]
    for p in PLAT:
        for key in ['week']+sorted(day for platform,day in freq if p==platform and day!='week'):
            dist=Counter(freq[p,key].values())
            degree.extend(dict(platform=p,window=key,launches_per_address=k,n_addresses=v) for k,v in sorted(dist.items()))
            summary.append(dict(platform=p,window=key,**metrics(freq[p,key].values())))
    profile=[];temporal=[];patterns=[];pairs=[]
    for p in PLAT:
        wk=freq[p,'week'];days=sorted(day for platform,day in freq if p==platform and day!='week')
        top2=sorted(wk,key=lambda a:(-wk[a],a))[:2]
        for day in days:
            d=freq[p,day]
            for i,addr in enumerate(top2):
                profile.append(dict(platform=p,rank=i+1,day=day,launches=d[addr],week_total=wk[addr]))
        active=Counter(a for day in days for a in freq[p,day])
        temporal.append(dict(platform=p,active_any_day=len(active),active_one_day=sum(v==1 for v in active.values()),
                  active_multiple_days=sum(v>=2 for v in active.values()),active_all_days=sum(v==7 for v in active.values())))
        assert len(active)==len(wk)
        # No address labels leave this routine. The mask runs from 8 to 14 October UTC.
        seq=[set(freq[p,day]) for day in days]
        masks=Counter();volume=Counter()
        for addr,n in wk.items():
            mask='D'+''.join('1' if addr in group else '0' for group in seq)
            masks[mask]+=1; volume[mask]+=n
        for mask in sorted(masks):
            patterns.append(dict(platform=p,pattern=mask,address_count=masks[mask],weekly_launches=volume[mask]))
        for j,(left,right) in enumerate(zip(seq,seq[1:])):
            common=len(left & right); both=len(left|right)
            pairs.append(dict(platform=p,day_from=days[j],day_to=days[j+1],shared_addresses=common,
                              distinct_addresses=both,jaccard=common/both if both else ''))
        all_days=set.intersection(*seq)
        n=sum(wk[a] for a in all_days)
        temporal[-1].update(all_days_launches=n,all_days_share=n/sum(wk.values()),
            mean_jaccard=statistics.mean(r['jaccard'] for r in pairs if r['platform']==p))
        assert n==volume['D1111111'] and len(all_days)==masks['D1111111']
    write(out/'weekly_presence.csv',patterns)
    write(out/'adjacent_overlap.csv',pairs)
    write(out/'address_day_edges.csv',profile)
    write(out/'participation.csv',temporal)
    write(out/'degree_histogram.csv',degree)
    write(out/'creator_indices.csv',summary)
    for s in summary:
        if s['window']=='week':print(s)
    ages=[]
    ids={k:f'M{i:04}'for i,k in enumerate(sorted(keys),1)}
    for r in metadata:
        t0=ts[r['token_id']]
        age=round(stamp(r['actual_completed_at_utc'])-t0,3)
        assert abs(age-float(r['delay_from_creation_seconds']))<.002
        ages.append(dict(record_id=ids[r['token_id']],checkpoint=r['checkpoint'],actual_age_s=age,
                         scheduled_age_s=round(stamp(r['scheduled_at_utc'])-t0,3),state=r['final_state']))
    ages.sort(key=lambda z:(z['record_id'],z['checkpoint']))
    assert len(set((r['record_id'],r['checkpoint'])for r in ages))==18672
    write(out/'token_age.csv',ages)
    age_summary=[]
    for name in ('T0','T24','T48','T72'):
        v=[r for r in ages if r['checkpoint']==name]
        age_summary.append(dict(checkpoint=name,N=len(v),observed=sum(r['state']=='observed'for r in v),
            request_failed=sum(r['state']=='request_failed'for r in v),parse_failed=sum(r['state']=='parse_failed'for r in v),
            median_age_seconds=statistics.median(r['actual_age_s']for r in v)))
    write(out/'age_summary.csv',age_summary);print(age_summary)
    windows=[dict(event=k,public_utc=calendar[k]['start_utc'],scope={'bridge':'Base bridge withdrawals','cpi':'shared US release'}[k],minute0_utc=datetime.fromtimestamp(anchors[k],datetime.fromisoformat('2000-01-01T00:00Z').tzinfo).isoformat(),platform=p,minute=j,launches=event[k,p,j]) for k,h in sizes.items() for p in PLAT for j in range(-h,h)]
    write(out/'event_panel.csv',windows)
    for k in sizes:print(k,[sum(r['launches']for r in windows if r['event']==k and r['platform']==p)for p in PLAT])
    assert len(windows)==12240
    # A digest of all 8,640 pilot counts verifies recovery without shipping the panel.
    counts=''.join(f"{r['platform']},{r['minute']},{r['launches']}\n" for r in windows if r['event']=='bridge')
    assert hashlib.sha256(counts.encode()).hexdigest()=='0c0d79bdf368c7e752656a6856717da697df7beef3d1cc41acbc6a6d70be9384'
    previous=HERE.parent/'pilot/observed/event_minutes.csv'
    if previous.exists():
        old=list(read(previous))
        assert len(old)==8640 and all(int(r['launches'])==event['bridge',r['platform'],int(r['minute_from_notice'])]for r in old)
    diagnostics=[]
    for k,h in sizes.items():
        sec0=anchors[k]-h*60
        for p in PLAT:
            local={s-sec0:n for s,n in bysec[p].items()if sec0<=s<sec0+120*h}
            assert sum(local.values())==sum(event[k,p,j]for j in range(-h,h))
            for w in [1,5,60,300,900,1800,3600,21600,86400]:
                if h*60%w:continue
                v=Counter()
                for s,n in local.items():v[s//w]+=n
                bins=h*120//w
                diagnostics.append(dict(event=k,platform=p,seconds=w,bins=bins,empty=bins-len(v),empty_pct=100*(1-len(v)/bins),n=sum(v.values()),max=max(v.values())))
    write(out/'frequency_by_event.csv',diagnostics)
    for r in read(HERE.parent/'pilot/observed/frequency.csv'):
        s=next(d for d in diagnostics if d['event']=='bridge' and d['platform']==r['platform'] and d['seconds']==int(r['seconds']))
        assert all(s[k]==int(r[k])for k in ['n','max','bins','empty'])
if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('core',type=Path);q.add_argument('out',type=Path)
    a=q.parse_args();main(a.core,a.out)
