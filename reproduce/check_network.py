"""Check aggregate network comparisons offline using only the Python standard library.
Run the notebook to reconstruct the graphs and all 1,782 seeded runs from source."""
import csv
import hashlib
import math
from pathlib import Path
FILE = Path(__file__).resolve().parents[1] / 'gallery/current/comparison.csv'
EXPECTED = '71180cde418bb7ac229c82468a3071f8cdf190952bcda8069d9f554c3b89d4b1'

def verify(path=FILE):
    if hashlib.sha256(path.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError('Use the summary shipped with this checkout.')
    with path.open(encoding='utf-8') as stream:
        rows = list(csv.DictReader(stream))
    keys = {(r['platform'], int(r['minutes']), r['shuffle'], int(r['steps_per_edge'])) for r in rows}
    assert len(rows) == 36 and keys == {(p,w,s,b) for p in ('Pump.fun','Clanker','Four.meme')
            for w in (30,60,120) for s in ('week','within') for b in (5,20)}
    for r in rows:
        n = int(r['addresses'])
        assert 0 < int(r['deepest_addresses']) <= int(r['two_core']) <= n
        assert int(r['minimum']) <= float(r['mean']) <= int(r['maximum'])
        assert int(r['draws']) == 99
        for field, expected in [('two_core_fraction', int(r['two_core'])/n),
                                ('deepest_fraction', int(r['deepest_addresses'])/n),
                                ('ratio', int(r['deepest_k'])/float(r['mean']))]:
            if not math.isclose(float(r[field]), expected, rel_tol=1e-12):
                raise ValueError((r['platform'],r['minutes'],field))
    print('Platform      Minutes   2-core   Deepest    k   Weekly ratio    Within-day ratio')
    for r in rows:
        if r['shuffle'] != 'week' or r['steps_per_edge'] != '20':
            continue
        d = next(t for t in rows if t['shuffle']=='within' and t['steps_per_edge']=='20'
                 and (t['platform'], t['minutes']) == (r['platform'], r['minutes']))
        print(f"{r['platform']:12} {r['minutes']:>7}  {float(r['two_core_fraction']):7.2%}"
              f"  {float(r['deepest_fraction']):8.2%}  {r['deepest_k']:>3}"
              f"       {float(r['ratio']):8.3f}            {float(d['ratio']):8.3f}")
    print('Checked 36 aggregate rows including both checkpoints. No network requests.')

if __name__ == '__main__':
    verify()
