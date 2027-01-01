"""Rebuild aggregate facts in five.js with Python 3.9+.

Example from the replication repository root, with derive.py next to five.js:
    python hub/explorer-source/derive.py gallery/current --check
For an independent check of the 5a cutoffs and 5e core counts, first run the
gallery's restore_views.py, two_clocks.py and temporal/rebuild.py procedures.
Without derived/token_age.csv the script uses published counts from Figure 5a.
The 5e check requires a local source/temporal/sample.json from the gallery build.
The explorer stores only pooled marginal counts. It omits the date profiles.
"""
from argparse import ArgumentParser
import csv
import json
from pathlib import Path


def rows(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def derive(gallery):
    src = gallery / 'source'
    measures = json.loads((src / 'inputs/measures.json').read_text())
    n = measures['historical_observation']['scheduled_tokens']
    assert n == 4668 and measures['historical_observation']['successful_checks']['T0'] == 4197
    checkpoints = [15, 30, 60, 300]
    counts = [64, 1725, 2914, 3406]
    source = gallery / 'derived/token_age.csv'
    if source.is_file():
        cs = [r for r in rows(source) if r['checkpoint'] == 'T0']
        valid = [float(r['actual_age_s']) for r in cs if r['state'] == 'observed']
        assert len(cs) == n and len(valid) == 4197
        assert [sum(t <= cutoff for t in valid) for cutoff in checkpoints] == counts
        print('5a thresholds independently reproduced')
    else:
        print('Using published Figure 5a thresholds. Restore derived/token_age.csv to recompute.')
    rv = measures['daily_realised_volatility_pct']
    pairs = ['SOL/USDT', 'ETH/USDC', 'BNB/USDC']
    daily = [[rv[p]['2026-10-%02d' % day] for day in range(8, 15)] for p in pairs]
    assert round(min(map(min, daily)), 2) == .72 and round(max(map(max, daily)), 2) == 4.84
    net = src / 'temporal'
    data = json.loads((net / 'sample.json').read_text())
    rewires = rows(net / 'rewired.csv')
    networks = []
    for i, rec in enumerate(data):
        assert rec['name'] == ['Pump.fun', 'Clanker', 'Four.meme'][i]
        k = rec['k']
        ref = [int(r['k']) for r in rewires if int(r['platform']) == i and r['proposals_per_edge'] == '20']
        assert len(ref) == 99
        pats = [[int(p['core']), p['pattern'], p['addresses']] for p in rec['patterns']]
        assert sum(p[2] for p in pats) == rec['n']
        assert sum(p[2] for p in pats if p[0]) == rec['n_core']
        days = rec['daily']
        assert sum(d['weekly_core_launches'] for d in days) == rec['core_issues']
        assert sum(d['launches'] for d in days) == rec['launches']
        for j, d in enumerate(days):
            assert sum(p[2] for p in pats if p[1][j] == '1') == d['addresses']
        # Pool neighbouring day counts to keep small groups out of the display.
        # Each published nonzero group-date count must contain at least five addresses.
        bands = [
            {1: [(1,5),(6,7)], 0: [(1,1),(2,3),(4,7)]},
            {1: [(1,3),(4,7)], 0: [(1,7)]},
            {1: [(1,3)], 0: [(1,1),(2,3),(4,7)]}
        ][i]
        groups = []
        for core,ranges in bands.items():
            for low,high in ranges:
                group = [p for p in pats if p[0] == core and low <= p[1].count('1') <= high]
                count = sum(p[2] for p in group)
                active = [sum(p[2] for p in group if p[1][j] == '1') for j in range(7)]
                assert count >= 5 and all(v == 0 or v >= 5 for v in active)
                groups.append([core, str(low) if low==high else f'{low}–{high}', count, active])
        assert sum(g[2] for g in groups) == rec['n']
        assert sum(g[2] for g in groups if g[0]) == rec['n_core']
        for j,d in enumerate(days):
            assert sum(g[3][j] for g in groups) == d['addresses']
            assert sum(g[3][j] for g in groups if g[0]) == d['weekly_core_active']
        networks.append(dict(k=k, ref=round(k*99/sum(ref), 3), k2=rec['sensitivity'][0]['two_core'],
                             n=rec['n_core'], launches=rec['core_issues'], groups=groups,
                             share=[d['weekly_core_launches'] for d in days],
                             hhi=[round(d['hhi']*10000, 2) for d in days]))
    assert sum(len(r['patterns']) for r in data) == 249
    assert sum(p['pattern'].count('1') for r in data for p in r['patterns']) == 827
    return dict(checkpoints=checkpoints, n=n, counts=counts, pairs=pairs, rv=[[round(v, 2) for v in row] for row in daily], net=networks)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('gallery', type=Path)
    parser.add_argument('--script', type=Path, default=Path(__file__).with_name('five.js'))
    parser.add_argument('--check', action='store_true', help='verify the embedded data without writing')
    args = parser.parse_args()
    facts = derive(args.gallery)
    line = 'const F5data=' + json.dumps(facts, separators=(',', ':')) + ';'
    js = args.script.read_text(encoding='utf-8')
    if not js.startswith('const F5data='):
        raise SystemExit('Expected the first line of five.js to contain the generated data')
    if args.check:
        if line != js.splitlines()[0]:
            raise SystemExit('The embedded aggregates are out of date')
    else:
        args.script.write_text(line + '\n' + js.split('\n', 1)[1], encoding='utf-8')
    print(len(line), 'characters of validated aggregate data')
