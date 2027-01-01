"""Recalculate market-entry concentration in the three-platform cohort."""
import argparse
import csv
from collections import Counter
from datetime import date
from pathlib import Path

DEFAULT = Path(__file__).resolve().parents[1] / 'gallery/daily_creations.csv'


def read_counts(path):
    counts = Counter()
    observed = set()
    with path.open(encoding='utf-8-sig', newline='') as fp:
        for row in csv.DictReader(fp):
            day, platform = date.fromisoformat(row['date_utc']), row['platform']
            key = (day, platform)
            value = int(row['creations'])
            if key in observed or not platform or value < 0:
                raise ValueError(f'Invalid platform-day: {row}')
            observed.add(key)
            counts[platform] += value
    dates = {day for day, _ in observed}
    if len(observed) != len(dates) * len(counts) or not sum(counts.values()):
        raise ValueError('A rectangular platform-by-day panel with a positive total is required.')
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--counts', type=Path, default=DEFAULT)
    counts = read_counts(parser.parse_args().counts)
    total = sum(counts.values())
    for platform, value in counts.most_common():
        print(f'{platform}: {value:,} launches ({value / total:.2%})')
    hhi = sum((value / total) ** 2 for value in counts.values())
    print(f'Total launches: {total:,}\nHerfindahl–Hirschman index: {hhi:.6f}')


if __name__ == '__main__':
    main()
