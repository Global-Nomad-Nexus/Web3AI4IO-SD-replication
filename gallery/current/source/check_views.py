"""Check 24 address distributions, all 18,672 follow-ups and two calendar windows offline."""
from pathlib import Path
import csv,sys,json,math,itertools,collections,bisect,statistics
here=Path(__file__).resolve().parent
def check(d):
    def rows(name):
        with (d/(name+'.csv')).open() as f:return list(csv.DictReader(f))
    def older(name):
        with (here.parent/'pilot/observed'/(name+'.csv')).open() as f:return list(csv.DictReader(f))
    base=json.loads((here/'inputs/measures.json').read_text())
    matches=rows('creator_indices'); hist=rows('degree_histogram')
    edges=rows('address_day_edges');participation=rows('participation')
    assert len(matches)==len(set((r['platform'],r['window']) for r in matches))==24
    for r in matches:
        p,window=r['platform'],r['window']
        v=sorted([int(a['launches_per_address'])for a in hist if (a['platform'],a['window'])==(p,window) for _ in range(int(a['n_addresses']))])
        n=sum(v);m=len(v)
        assert n==int(r['launches']) and m==int(r['addresses']) and int(r['once'])==v.count(1)
        area2=sum((a+b) for a,b in itertools.pairwise([0]+list(itertools.accumulate(v))))
        gini=1-area2/(m*n)
        hhi=math.fsum((i/n)**2 for i in v)
        H=math.log2(n)-math.fsum(i*math.log2(i) for i in v)/n
        k=bisect.bisect_right(list(itertools.accumulate(reversed(v))),n//2)+1
        for key,value in [('gini',gini),('hhi',hhi),('entropy_bits',H),('entropy_normalised',H/math.log2(m)),('effective_addresses',1/hhi)]:
            assert math.isclose(value,float(r[key]),rel_tol=1e-11,abs_tol=1e-12)
        assert k==int(r['majority_k']) and sum(v[-k:])==int(r['majority_volume']) and sum(v[m-k+1:])==int(r['volume_at_k_minus_1'])
        if window=='week':
            g=base['creator_addresses'][p]
            assert [n,m,v.count(1),sum(v[-g['top_k']:])]==[g['launches'],g['addresses'],g['one_launch'],g['top_output']]
            for rank in [1,2]:
                es=[a for a in edges if a['platform']==p and int(a['rank'])==rank]
                assert len(es)==7 and sum(int(a['launches']) for a in es)==v[-rank]
            z=next(a for a in participation if a['platform']==p)
            assert int(z['active_multiple_days'])+int(z['active_one_day'])==m
        else:assert base['launches_by_day'][window][p]==n
    patterns=rows('weekly_presence');overlap=rows('adjacent_overlap')
    assert len(overlap)==len(set((r['platform'],r['day_from']) for r in overlap))==18
    assert len(patterns)==len(set((r['platform'],r['pattern']) for r in patterns))
    assert len(edges)==len(set((r['platform'],r['rank'],r['day'])for r in edges))==42
    assert len(participation)==3
    for z in participation:
        p=z['platform']
        pop=[a for a in patterns if a['platform']==p]
        counts={a['pattern'][1:]:int(a['address_count']) for a in pop}
        assert all(len(bits)==7 and set(bits)<={'0','1'} and '1' in bits for bits in counts)
        assert sum(counts.values())==int(z['active_any_day'])
        assert sum(n for a,n in counts.items() if a.count('1')==1)==int(z['active_one_day'])
        assert counts['1111111']==int(z['active_all_days'])
        tot=sum(int(a['weekly_launches']) for a in pop)
        core=sum(int(a['weekly_launches'])for a in pop if a['pattern']=='D1111111')
        assert tot==base['creator_addresses'][p]['launches'] and core==int(z['all_days_launches'])
        assert math.isclose(core/tot,float(z['all_days_share']))
        byday=sorted((r['window'],int(r['addresses']))for r in matches if r['platform']==p and r['window']!='week')
        js=[]
        for i,(day,n) in enumerate(byday):
            assert n==sum(count for bits,count in counts.items() if bits[i]=='1')
            if i==6:continue
            r=next(a for a in overlap if a['platform']==p and a['day_from']==day)
            assert r['day_to']==byday[i+1][0]
            both=sum(cnt for pattern,cnt in counts.items()if pattern[i:i+2]=='11')
            anyday=n+byday[i+1][1]-both
            assert (both,anyday)==(int(r['shared_addresses']),int(r['distinct_addresses']))
            js.append(both/anyday)
            assert math.isclose(js[-1],float(r['jaccard']))
        assert math.isclose(statistics.mean(js),float(z['mean_jaccard']))
        assert all(sum(int(r['launches']) for r in edges if r['platform']==p and r['day']==day)<=base['launches_by_day'][day][p] for day,_ in byday)
    print('Verified activity patterns, 18 day pairs, three means and three all-week launch shares.')
    events=rows('event_panel');assert len(events)==len(set((r['event'],r['platform'],r['minute'])for r in events))==12240
    assert sum(int(r['launches']) for r in events if r['event']=='cpi')==39096
    assert sum(int(r['launches']) for r in events if r['event']=='bridge')==110871
    for z in rows('frequency_by_event'):
        s=int(z['seconds']);k=z['event'];p=z['platform']
        vals=[int(r['launches'])for r in events if r['event']==k and r['platform']==p]
        assert sum(vals)==int(z['n'])
        if s>=60:
            cnt=[sum(vals[j:j+s//60]) for j in range(0,len(vals),s//60)]
            assert (len(cnt),cnt.count(0),max(cnt))==(int(z['bins']),int(z['empty']),int(z['max']))
        if k=='bridge':
            r=next(r for r in older('frequency') if r['platform']==p and int(r['seconds'])==s)
            assert all(r[key]==z[key] for key in ['n','empty','max','bins'])
    v=rows('token_age');assert len(v)==len(set((r['record_id'],r['checkpoint']) for r in v))==18672
    assert len(set(r['record_id']for r in v))==4668
    for z in rows('age_summary'):
        a=[r for r in v if r['checkpoint']==z['checkpoint']]
        assert len(a)==4668 and float(z['median_age_seconds'])==statistics.median(float(r['actual_age_s'])for r in a)
        for f in ['observed','parse_failed','request_failed']:assert sum(r['state']==f for r in a)==int(z[f])
    print('Passed: 24 index profiles, 42 ranked address-day cells, 18,672 metadata checkpoints, 12,240 event minutes and 48 frequency rows.')
if __name__=='__main__':check(Path(sys.argv[1]) if len(sys.argv)>1 else here.parent/'derived')
