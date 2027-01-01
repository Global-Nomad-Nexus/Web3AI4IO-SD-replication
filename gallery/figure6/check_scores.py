"""Recalculate out-of-time Brier scores offline using aggregate counts only."""
from fractions import Fraction
import json
from pathlib import Path
import sys


def risk(train, test):
    # Per category, multiply squared errors by test cases at each outcome.
    total = 0
    n = 0
    for group, t in train.items():
        p = Fraction(t['active_day_2'],t['n'])
        m,k = test[group]['n'],test[group]['active_day_2']
        total += k*(1-p)**2 + (m-k)*p**2
        n += m
    return round(float(total/n),6)


def check(record):
    a,b = [dict(enumerate(record[label])) for label in ('train_8_10_Oct','test_12_14_Oct')]
    def pooled(t):
        return {'all': {k:sum(r[k] for r in t.values()) for k in ('n','active_day_2')}}
    base=record['platform_baseline']
    scores={
        'constant':risk(pooled(a),pooled(b)),
        'platform':risk(base['train'],base['test']),
        'post_creation_trade_day_1':risk(a,b)
    }
    if scores!=record['test_brier'] or pooled(a)!=pooled(base['train']) or pooled(b)!=pooled(base['test']):
        raise ValueError('Aggregate score audit failed.')
    return scores


if __name__=='__main__':
    source=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('trade_forecast.json')
    print(json.dumps(check(json.loads(source.read_text(encoding='utf-8'))),indent=2))
