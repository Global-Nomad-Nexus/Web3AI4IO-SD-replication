"""Check aggregate trading indicators and counts from authorised local pilot evidence.

Run python3 trade_counts.py /private/pilot/outputs
Counts are limited to tracked launch venues and verified successor pools.
No raw records, account or token identifiers, or exact times are printed.
"""
import csv
from collections import Counter
import json
from pathlib import Path
import sys


def read(file):
    with file.open(newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def compute(folder):
    indicators = read(folder / 'token_age_trade.csv')
    events = read(folder / 'trade_evidence.csv')
    assert len(indicators)==len({(r['sample_id'],r['window_end_h']) for r in indicators})==630
    assert len(events)==len({(e['sample_id'],e['venue'],e['tx'],e['position']) for e in events})
    assert all(int(e['quote_raw'])>0 and int(e['token_raw'])>0 and e['side'] in ('buy','sell')
               and 0<=int(e['age_s'])<72*3600 for e in events)
    keys=Counter((e['sample_id'],e['window_end_h'],e['side']) for e in events)
    for r in indicators:
        for side in ('buy','sell'):
            assert int(r[side+'_legs'])==keys[r['sample_id'],r['window_end_h'],side]
        assert r['active']==('yes' if int(r['legs_observed'])>0 else 'no')
        assert r['event_count_scope'] in ('complete','lower_bound')
    assert sum(int(r['legs_observed']) for r in indicators)==len(events)

    def summarize(name):
        def select(row):
            return name=='all' or row['platform']==name
        p = [r for r in indicators if select(r)]
        a = [e for e in events if select(e)]
        legs = Counter(e['side'] for e in a)
        ncomplete=sum(r['event_count_scope']=='complete' for r in p)
        return {
            'pilot_tokens':len({r['sample_id'] for r in p}),
            'tokens_with_trade':len({e['sample_id'] for e in a}),
            'tokens_with_observed_sale':len({e['sample_id'] for e in a if e['side']=='sell'}),
            'tokens_with_noncreation_trade':len({e['sample_id'] for e in a if e['creation_tx']=='0'}),
            'token_days':len(p), 'fully_enumerated_token_days':ncomplete,
            'trade_leg_counts':'complete' if ncomplete==len(p) else 'lower_bound',
            'verified_legs':len(a), 'buy_legs':legs['buy'], 'sell_legs':legs['sell'],
            'distinct_witnessed_transactions':len({(e['platform'],e['tx']) for e in a})
        }
    return {
        'population':'210 sampled tokens, 70 per platform, first 72 hours after creation.',
        'unit':'One verified exchange event with two positive absolute legs. A transaction can contain multiple events.',
        'coverage':'Tracked launch venues and three verified successor pools. Counts in incompletely decoded windows are lower bounds.',
        'interpretation':'A sale requires an observed sell event. Absence of a witnessed sale is inconclusive for partially decoded tokens.',
        'counts':{name:summarize(name) for name in ('pump.fun','clanker','four.meme','all')}
    }


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    print(json.dumps(compute(Path(sys.argv[1])),indent=2))
