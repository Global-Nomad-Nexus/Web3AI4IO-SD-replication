"""Identify reusable and missing UTC chain-days under the frozen issuance definition."""
import argparse
import csv
from datetime import date, timedelta
import hashlib
from pathlib import Path
import sys

RECEIPT = Path(__file__).resolve().parents[1] / 'validation/creation_coverage.csv'
SHA256 = 'a458cf049a795299fe0ed77bd5026fe60ca2b7150643b6d9b7f42e0d229c16a9'
PLATFORMS = {'solana:mainnet': 'pump.fun', 'eip155:8453': 'clanker', 'eip155:56': 'four.meme'}


def verified_days():
    if hashlib.sha256(RECEIPT.read_bytes()).hexdigest() != SHA256:
        raise ValueError('Archived coverage receipt differs from the frozen input.')
    coverage = set()
    with RECEIPT.open(encoding='utf-8', newline='') as fp:
        for row in csv.DictReader(fp):
            if PLATFORMS.get(row['chain']) != row['platform']:
                raise ValueError(f"Unexpected scope: {row['platform']}")
            key = (date.fromisoformat(row['day']), row['chain'])
            if row['status'] == 'complete_for_declared_address_topic_scope':
                if key in coverage:
                    raise ValueError(f'Duplicate verified day: {key}')
                coverage.add(key)
    return coverage


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('start', type=date.fromisoformat, help='First UTC date, inclusive')
    parser.add_argument('end', type=date.fromisoformat, help='Last UTC date, inclusive')
    args = parser.parse_args()
    if args.start > args.end:
        parser.error('Start must precede or equal end.')
    coverage = verified_days()
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['date_utc', 'chain_key', 'platform_id', 'issuance_input'])
    for offset in range((args.end - args.start).days + 1):
        day = args.start + timedelta(days=offset)
        for chain, platform in PLATFORMS.items():
            status = 'reuse' if (day, chain) in coverage else 'needs_query_and_verification'
            out.writerow([day, chain, platform, status])


if __name__ == '__main__':
    main()
