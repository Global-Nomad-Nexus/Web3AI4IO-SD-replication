"""Refresh the small public Figure 6 inputs embedded in six.js. Uses only stdlib.

Run 'python six_data.py <repository-root> [--update]' next to six.js.
The rule corpus and weekly histograms come from gallery/figure6. The 3 x 3
incidence counts are the seven nonzero ribbons in Figure 6c, also verifiable
when gallery/current/source/inputs/gallery_data.json is present.
"""
import argparse
import json
from pathlib import Path
from statistics import mean


def comparisons(diag):
    """Display six-hour averages of the hourly paths behind each estimate.

    Adjust each fitted path so that the post-window mean gap exactly equals
    the reported contrast. For SDID, add the time-weighted pre-window gap
    to the unit-weighted comparison. Fit the placebo on its own 18 h base.
    """
    curves = []
    for i, key in enumerate(['equal_did', 'equal_linear_detrended_gap', 'sdid_gap', 'sdid_gap']):
        model = diag['placebo_minus6h' if i == 3 else 'hourly']
        n = model['pre_bins']
        focal, a, b = [[x * 100 / mean(row[:n]) for x in row[:n + model['post_bins']]]
                       for row in diag['plot']['hourly_index']]
        if i < 2:
            slope = model['pre_equal_gap_slope'] if i == 1 else 0
            comp = [(x + y)/2 + slope*(t - (n-1)/2) for t, (x, y) in enumerate(zip(a, b))]
        else:
            wa, wb = model['unit_weights']
            raw = [wa * x + wb * y for x, y in zip(a, b)]
            level = sum(lam * (x - y) for lam, x, y in zip(model['time_weights'], focal[:n], raw[:n]))
            comp = [x + level for x in raw]
        if abs(mean(focal[n:]) - mean(comp[n:]) - model[key]) > 1e-8:
            raise ValueError(f'Chart cannot recover the {key} diagnostic')
        curves.append([[round(mean(row[t:t+6]), 6) for t in range(0, len(row), 6)]
                       for row in (focal, comp)])
    return curves


def snapshot(root):
    gallery = root / 'gallery'
    def load(name):
        return json.loads((gallery / 'figure6' / (name+'.json')).read_text(encoding='utf-8'))
    incidence = [[11, 1, 10], [1, 0, 0], [5, 5, 5]]
    original = gallery / 'current/source/inputs/gallery_data.json'
    if original.is_file():
        groups = json.loads(original.read_text(encoding='utf-8'))['contextual_mappings']
        assert incidence == [[groups[g]['applicable'][k] for k in ('Solana', 'Base', 'BNB Smart Chain')]
                             for g in ('Chain', 'Platform', 'Shared economy')]
    terms = load('rule_terms')
    words = 'migration creation supply pool fee creator trade curve reward allocation liquidity hook'.split()
    forecast, hist = load('forecast'), load('counts')
    diag = load('fig6e')['bridge']['diagnostic']
    platforms = ['pump.fun', 'clanker', 'four.meme']
    return dict(terms={w: terms['counts'][w] for w in words}, links=incidence,
                acf=[[round(x, 8) for x in forecast[p]['acf']] for p in platforms],
                counts=[hist[p] for p in platforms],
                comparisons=comparisons(diag))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--update', action='store_true')
    args = parser.parse_args()
    js = Path(__file__).with_name('six.js')
    code = js.read_text(encoding='utf-8')
    start = code.index('const sixData=') + len('const sixData=')
    end = code.index(';', start)
    value = json.dumps(snapshot(args.root), separators=(',', ':'), allow_nan=False)
    if args.update:
        js.write_text(code[:start]+value+code[end:], encoding='utf-8')
    elif code[start:end] != value:
        raise SystemExit('Figure 6 data differs. Review the inputs, then run with --update.')
    print('Figure 6 embedded counts and time series verified.')
