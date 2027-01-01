"""Recalculate the source manuscript's descriptive creator-address example."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path

REGISTRY_HASH = 'e5670346c228529c65c9011f6b3882ccc5034684fff97483379dbc585329e020'

def count(path):
    with path.open('rb') as handle:
        if hashlib.file_digest(handle, 'sha256').hexdigest() != REGISTRY_HASH:
            raise ValueError('Use the frozen 379fa57b registry')
    creators = defaultdict(Counter)
    missing = Counter()
    with path.open(encoding='utf-8-sig', newline='') as handle:
        for row in csv.DictReader(handle):
            platform = row['platform_id']
            address = row['creator_address'].strip()
            if address:
                creators[platform][address] += 1
            else:
                missing[platform] += 1
    report = {}
    for platform, counts in sorted(creators.items()):
        n = len(counts)
        tally = sum(counts.values())
        k = math.ceil(n * .01)
        top = sum(c for _,c in counts.most_common(k))
        once = sum(c == 1 for c in counts.values())
        report[platform] = dict(tokens=tally, missing_creator=missing[platform],
            distinct_addresses=n, addresses_with_one_creation=once,
            single_creation_address_fraction=once/n, top_1pct_addresses=k,
            creations_by_top_1pct=top, top_1pct_creation_fraction=top/tally)
    return {'registry_sha256': REGISTRY_HASH,'platforms': report}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('registry', type=Path)
    args = parser.parse_args()
    print(json.dumps(count(args.registry), indent=2))
