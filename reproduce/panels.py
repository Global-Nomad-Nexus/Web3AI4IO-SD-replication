"""Derive and render the four empirical panels; compare their 74 values with the paper."""
from __future__ import annotations
import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime
import math
from pathlib import Path
import statistics

from tables import LOCK, REVIEWS, checked

CHAINS = {'solana:mainnet': 'Solana', 'eip155:8453': 'Base', 'eip155:56': 'BSC'}
DATES = [f'2026-10-{d:02d}' for d in range(8, 15)]
TOPICS = {'macro':'Macro', 'solana':'Solana', 'bnb':'BNB', 'base_token':'Base token',
          'pump_listing':'Pump listing', 'pump_revenue':'Pump revenue', 'pump_sale':'Pump sale'}
CHECKPOINTS = ['T0', 'T24', 'T48', 'T72']
STATES = ['observed', 'request_failed', 'parse_failed']
PANELS = ['fig2_creation_activity', 'fig3_market_coverage', 'fig4_checkpoint_timing',
          'fig5_metadata_coverage']


def records(path):
    with path.open(newline='', encoding='utf-8-sig') as fp:
        yield from csv.DictReader(fp)


def derive(tables, review_file):
    def rows(name):
        return records(tables / (name + '.csv'))
    values = {}
    populations = defaultdict(set)
    for row in rows('registry'):
        populations[row['chain_key'], row['created_at_utc'][:10]].add(row['token_id'])
    for chain in CHAINS:
        for date in DATES:
            values[PANELS[0], chain, date] = len(populations[chain, date])

    topics = defaultdict(set)
    for row in rows('pm_candidate_catalogue'):
        topics[row['category']].add(row['market_id'])
    snapshots = {r['market_snapshot_id']: r['market_id'] for r in rows('pm_markets')}
    outcomes = defaultdict(set)
    keys = {}
    for row in rows('pm_outcomes'):
        market = snapshots[row['market_snapshot_id']]
        key = row['pm_outcome_key']
        outcomes[market].add(key)
        keys[market, row['outcome_label']] = key
    historical = {r['pm_outcome_key'] for r in rows('pm_prices')}
    mapped = {r['pm_outcome_key'] for r in rows('pm_mapping')}
    eligible = defaultdict(set)
    for row in records(checked(review_file, LOCK[REVIEWS])):
        key = keys[row['market_id'], row['outcome_label']]
        if row['review_decision'] == 'map' and key in mapped:
            for category in row['semantic_categories'].split('|'):
                eligible[category].add(key)
    for category in TOPICS:
        reviewed = {k for market in topics[category] for k in outcomes[market]}
        for label, number in [('reviewed',len(reviewed)), ('with_history',len(reviewed & historical)),
                              ('eligible',len(eligible[category]))]:
            values[PANELS[1], category, label] = number

    delays = defaultdict(list)
    counts = Counter()
    for row in rows('metadata_coverage'):
        cp = row['checkpoint']
        counts[cp, row['final_state']] += 1
        if row['final_state'] == 'observed':
            delta = datetime.fromisoformat(row['actual_completed_at_utc']) - datetime.fromisoformat(row['scheduled_at_utc'])
            delays[cp].append(delta.total_seconds() / 60)
    for cp in CHECKPOINTS:
        sample = delays[cp]
        quartiles = statistics.quantiles(sample, method='inclusive')
        for stat, value in zip(['min','q1','median','q3','max'], [min(sample), *quartiles, max(sample)]):
            values[PANELS[2], cp, stat] = value
        for state in STATES:
            values[PANELS[3], cp, state] = counts[cp, state]
    return values


def draw(values, output):
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    plt.rcParams.update({'font.size':9, 'axes.spines.top':False, 'axes.spines.right':False,
                         'pdf.fonttype':42, 'svg.fonttype':'none'})
    palette = ['#237566', '#305D8A', '#A84459']
    for index, panel in enumerate(PANELS):
        fig, ax = plt.subplots(figsize=(4.15, 2.8), layout='constrained')
        def value(series, stat):
            return values[panel, series, stat]
        if index == 0:
            for (chain, label), color in zip(CHAINS.items(), palette):
                ax.plot(range(7), [value(chain, d) for d in DATES], '-o', ms=3, label=label, color=color)
            ax.set(yscale='log', ylabel='Creations per day (log scale)', xlabel='October 2026 (UTC day)')
            ax.set_xticks(range(7), [str(i) for i in range(8, 15)])
            ax.legend(ncols=3, fontsize=7)
        if index == 1:
            for offset, (key, label), color in zip([-.2,0,.2], [('reviewed','Reviewed'),('with_history','With history'),('eligible','Eligible')], palette):
                ax.scatter([value(cat, key) for cat in TOPICS], [i + offset for i in range(len(TOPICS))], label=label, color=color, s=15)
            ax.set_yticks(range(len(TOPICS)), TOPICS.values()); ax.invert_yaxis()
            ax.set(xlabel='Number of outcomes'); ax.legend(fontsize=6.5, ncols=3)
        if index == 2:
            stats = [{'label':cp, 'whislo':value(cp,'min'), 'q1':value(cp,'q1'), 'med':value(cp,'median'),
                      'q3':value(cp,'q3'), 'whishi':value(cp,'max'), 'fliers':[]} for cp in CHECKPOINTS]
            ax.bxp(stats, orientation='horizontal', showfliers=False)
            labels = [f"{cp} (n={values[PANELS[3], cp, 'observed']:,})" for cp in CHECKPOINTS]
            ax.set_yticks(range(1,5),labels); ax.invert_yaxis()
            ax.set(xscale='log', xlabel='Delay (minutes; log scale)')
        if index == 3:
            left = [0.] * 4
            for key, label, color in zip(STATES, ['Observed','Request failed','Parse/evidence'], palette):
                counts = [value(cp,key) for cp in CHECKPOINTS]
                widths = [n*100/sum(value(cp,s) for s in STATES) for n,cp in zip(counts,CHECKPOINTS)]
                bars = ax.barh(CHECKPOINTS, widths, left=left, label=label, color=color)
                if key != 'parse_failed':
                    ax.bar_label(bars, labels=[f'{x:,}' for x in counts], label_type='center', color='white', fontsize=7)
                left = [a+b for a,b in zip(left,widths)]
            ax.set(xlim=(0,100), xlabel='Share of planned checkpoints (%)')
            ax.invert_yaxis(); ax.legend(fontsize=6.5, ncols=3, loc='lower center', bbox_to_anchor=(.5, 1))
        fig.savefig(output / (panel + '.pdf'), metadata={'CreationDate':None})
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--core', type=Path, required=True, help='Restored or independently regenerated core CSV directory')
    parser.add_argument('--source', type=Path, required=True, help='Frozen source/cache containing mapping reviews')
    parser.add_argument('--out', type=Path, required=True, help='New output directory')
    args = parser.parse_args()
    expected_file = Path(__file__).resolve().parents[1] / 'validation/paper_panel_values.csv'
    expected = {(r['panel'],r['series'],r['statistic']):float(r['value']) for r in records(expected_file)}
    values = derive(args.core, args.source / REVIEWS)
    if set(expected) != set(values) or len(values) != 74:
        raise ValueError('Panel checks do not contain the 74 reference statistics.')
    for key, actual in values.items():
        if not math.isclose(actual, expected[key], rel_tol=1e-13, abs_tol=1e-15):
            raise ValueError(f'Panel values differ for {key}: {actual}, expected {expected[key]}')
    args.out.mkdir(parents=True, exist_ok=False)
    with (args.out / 'panel_values.csv').open('w', newline='') as fp:
        out = csv.writer(fp)
        out.writerow(['panel','series','statistic','value'])
        out.writerows([*key, val] for key, val in values.items())
    draw(values, args.out)
    print('Recreated four PDFs and verified 74 plotted values.')


if __name__ == '__main__':
    main()
