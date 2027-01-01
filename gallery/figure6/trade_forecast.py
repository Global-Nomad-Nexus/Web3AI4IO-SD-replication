"""Audit private token-age records. Emit aggregate counts and scores only.

Run python3 trade_forecast.py /private/pilot/outputs/token_age_trade.csv.
The released aggregate tables suffice for score calculations by check_scores.py.
The grouped public token-age series lack the dates required to recover the split."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta, timezone
from fractions import Fraction
import json
from pathlib import Path
import sys


def stamp(value):
    return datetime.fromisoformat(value.replace('Z','+00:00'))


def compute(file):
    rows = defaultdict(dict)
    with Path(file).open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            day = int(r['window_end_h'])
            assert day not in rows[r['sample_id']]
            rows[r['sample_id']][day] = r
    assert len(rows) == 210
    cutoff = datetime(2026,10,12,tzinfo=timezone.utc)
    data = []
    for periods in rows.values():
        assert set(periods)=={24,48,72}
        a,b=periods[24],periods[48]
        created=stamp(a['created_utc'])
        assert stamp(a['checkpoint_utc']) == created + timedelta(hours=24) == stamp(b['window_start_utc'])
        assert stamp(b['checkpoint_utc']) == created + timedelta(hours=48)
        assert a['active_ex_creation'] in ('yes','no') and b['active'] in ('yes','no')
        data.append((created,a['platform'],int(a['active_ex_creation']=='yes'),int(b['active']=='yes')))
    assert sorted(Counter((d.date(),p) for d,p,_,_ in data).values())==[10]*21
    # At age 24 h on the first test token, late 11 October launches have not
    # finished their own 48 h label windows. Hold out the full intervening day.
    train=[r for r in data if r[0]<cutoff-timedelta(hours=24)]
    test=[r for r in data if r[0]>=cutoff]
    assert len(train)==90 and len(test)==90
    assert max(t[0] for t in train)+timedelta(hours=48)<min(t[0] for t in test)+timedelta(hours=24)
    assert max(t[0] for t in train)+timedelta(hours=48)<cutoff+timedelta(hours=24)
    def by_platform(group):
        return {p:dict(n=sum(t[1]==p for t in group),
                      active_day_2=sum(t[3] for t in group if t[1]==p))
                for p in ('pump.fun','clanker','four.meme')}
    def tab(group):
        return [dict(post_creation_trade_day_1=bool(x),n=sum(r[2]==x for r in group),
                     active_day_2=sum(r[3] for r in group if r[2]==x)) for x in (1,0)]
    scores={}
    for label,group in [('constant',lambda r:None),('platform',lambda r:r[1]),('post_creation_trade_day_1',lambda r:r[2])]:
        totals=Counter(group(r) for r in train)
        positives=Counter(group(r) for r in train if r[3]==1)
        probabilities={k:Fraction(positives[k],n) for k,n in totals.items()}
        brier=sum((r[3]-probabilities[group(r)])**2 for r in test)/len(test)
        scores[label]=round(float(brier),6)
    return {'outcome':'Any venue-verified exchange at age [24,48) h',
            'forecast_at':'Age 24 h, training outcomes fully matured before first test forecast',
            'predictor':'Any verified trade outside the creation transaction at age [0,24) h',
            'excluded_11_Oct':len(data)-len(train)-len(test),
            'platform_baseline':{'train':by_platform(train),'test':by_platform(test)},
            'train_8_10_Oct':tab(train),'test_12_14_Oct':tab(test),'test_brier':scores,
            'scope':'Exploratory pooled time split across equal platform samples. Seven held-out positives.'}


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    print(json.dumps(compute(sys.argv[1]),indent=2))
