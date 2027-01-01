"""Derive all numeric marks from the checked paper-edition tables."""
from pathlib import Path
import csv
from collections import defaultdict,Counter

ROOT=Path(__file__).resolve().parent

def read(name):
    folder = 'metadata' if name in ('table_catalogue','fields') else 'products'
    with (ROOT.parents[1]/'hub'/'dataset'/folder/f'{name}.csv').open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))

def get_data():
    tab=read('table_catalogue')
    ns=Counter(row['layer'] for row in tab)
    assert [ns['L'+str(i)] for i in range(1,6)]==[6,9,3,7,8]
    assert ns['linkage']==9 and len(tab)==42 and len(read('fields'))==511
    assert sum(int(q['rows']) for q in tab if q['layer']=='L3')==35
    assert sum(int(q['rows']) for q in tab if q['layer']=='L4' and q['table'].split('/')[-1] in ['mechanism-facts.csv','four_meme_mechanisms.csv'])==121
    meta=read('metadata_checkpoints')
    assert sum(int(q['N']) for q in meta)==18672 and all(int(q['N'])==4668 for q in meta)
    assert sum(int(q['observed']) for q in meta)==16736
    data=[]
    for key,name,chain in [('pump.fun','Pump.fun','Solana'),('clanker','Clanker','Base'),('four.meme','Four.meme','BSC')]:
        r={'key':key,'name':name,'chain':chain}
        t=[q for q in read('token_age') if q['platform']==key]
        assert len(t)==len({(q['series_id'],q['age_h']) for q in t})==210
        assert len({q['series_id'] for q in t})==70
        r['active']=[]
        for a in ['24','48','72']:
            q=[v for v in t if v['age_h']==a]
            assert len(q)==70 and all(v['active']in ('yes','no') for v in q)
            r['active'].append(sum(v['active']=='yes' for v in q))
        first = [v for v in t if v['age_h']=='24']
        r['at_creation'] = sum(int(v['creation_trade']) for v in first)
        r['both'] = sum(v['creation_trade']=='1' and v['active_ex_creation']=='yes' for v in first)
        assert all((v['active']=='yes') == (v['creation_trade']=='1' or v['active_ex_creation']=='yes') for v in first)
        r['ex']=sum(v['active_ex_creation']=='yes' for v in t if v['age_h']=='24')
        h=sorted((q for q in read('temporal_hours') if q['platform']==key),key=lambda q:q['hour_utc'])
        assert len(h)==len({q['hour_utc']for q in h})==168
        r['hourly']=[int(v['edges']) for v in h]
        r['links']=sum(r['hourly'])
        r['launches']=sum(int(v['launches']) for v in h)
        z=next(q for q in read('participation') if q['platform']==key)
        r['addresses']=int(z['active_any_day'])
        weekly = next(q for q in read('concentration') if q['platform']==key and q['window']=='week')
        assert int(weekly['launches'])==r['launches'] and int(weekly['addresses'])==r['addresses']
        r['hhi']=float(weekly['hhi'])
        r['overlap']=float(z['mean_jaccard'])*100
        r['share']=100*int(z['all_days_launches'])/r['launches']
        assert abs(r['share']-100*float(z['all_days_share']))<1e-9
        for event,width in [('bridge',1440),('cpi',600)]:
            rows=[q for q in read('calendar_event') if q['event']==event and q['platform']==key]
            assert sorted(int(q['minute']) for q in rows)==list(range(-width,width))
            before,after=[sum(int(v['launches']) for v in rows if (int(v['minute'])>=0)==post) for post in (False,True)]
            r[event]=(before,after,100*(after-before)/before)
        data.append(r)
    assert [sum(r['active'][i] for r in data) for i in range(3)]==[168,14,10]
    assert sum(r['ex']for r in data)==84
    assert [sum(r[k] for r in data) for k in ['links','launches','addresses']]==[167136,367373,100111]
    assert sum(y>0 for r in data for y in r['hourly'])==502
    assert [sum(sum(d[event][:2]) for d in data)for event in ['bridge','cpi']]==[110871,39096]
    assert len(read('calendar_event'))==12240
    assert [sum(v[k] for v in data) for k in ('at_creation','both')]==[151,67]
    assert all(v['at_creation'] + v['ex'] - v['both']==v['active'][0] for v in data)
    return data

if __name__=='__main__':
    for row in get_data():
        print({k:v for k,v in row.items() if k!='hourly'})
