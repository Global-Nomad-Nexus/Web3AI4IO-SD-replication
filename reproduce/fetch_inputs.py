"""Download only frozen study dependencies; cache and verify each file by SHA-256."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import shutil
import tempfile
import time
from urllib.request import Request, urlopen

from tables import (CORE, CORE_INDEX, ECO, ECO_CODE, ECO_INDEX, INPUT_CHECKS, JOBS, LOCK,
                    REVIEWS, REVISION, core_inventory, index, sha, subset)

REPO = 'https://raw.githubusercontent.com/Global-Nomad-Nexus/Web3AI4IO-SD-Template/' + REVISION + '/'


def fetch(cache, rel, digest):
    output = cache / rel
    if output.exists():
        if sha(output) == digest:
            return
        raise ValueError(f'Previously cached file is different: {rel}. Move it aside and retry.')
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, fname = tempfile.mkstemp(prefix='.fetch-', dir=output.parent)
    os.close(fd)
    temp = Path(fname)
    try:
        for attempt in range(3):
            try:
                req = Request(REPO + rel.as_posix(), headers={'User-Agent': 'Web3AI4IO-SD-replication'})
                with urlopen(req, timeout=90) as response, temp.open('wb') as f:
                    shutil.copyfileobj(response, f, 1024 * 1024)
                if sha(temp) != digest:
                    raise ValueError(f'Download hash differs: {rel}')
                temp.replace(output)
                return
            except OSError:
                if attempt == 2:
                    raise
                time.sleep(2 ** attempt)
    finally:
        temp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scope', choices=['panels', 'core', 'ecosystem', 'all'], default='all')
    parser.add_argument('--cache', type=Path, required=True)
    parser.add_argument('--workers', type=int, choices=range(1, 9), default=4)
    args = parser.parse_args()
    paths = {}
    if args.scope in ('core', 'panels', 'all'):
        fetch(args.cache, CORE_INDEX, LOCK[CORE_INDEX])
        for table in core_inventory(args.cache).values():
            wanted = subset(args.scope)
            if wanted is None or table['id'].split('/')[1] in wanted:
                for part in table.get('parts', []):
                    paths[CORE / part['path']] = part['sha256']
        paths[REVIEWS] = LOCK[REVIEWS]
    if args.scope in ('ecosystem', 'all'):
        for key in (ECO_INDEX, JOBS, ECO_CODE, INPUT_CHECKS):
            fetch(args.cache, key, LOCK[key])
        for table in index(args.cache, ECO_INDEX):
            paths[ECO / 'data' / table['path']] = table['sha256']
        for rel, digest in index(args.cache, INPUT_CHECKS).items():
            paths[ECO / 'reproduce/inputs' / rel] = digest
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for _ in pool.map(lambda item: fetch(args.cache, *item), paths.items()):
            pass
    print(f'{args.scope} inputs verified in {args.cache} at {REVISION}')


if __name__ == '__main__':
    main()
