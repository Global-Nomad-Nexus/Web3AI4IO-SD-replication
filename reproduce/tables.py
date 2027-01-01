"""Restore the 42 paper tables from a local frozen-source directory, or rebuild Layer 2–5."""
from __future__ import annotations
import argparse
import csv
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
import os
from pathlib import Path
import shutil
import sys
import tempfile

REVISION = '379fa57b7a29d1a69693ab3b8d17f3943933acb8'
CORE = Path('pilots/shilin_v2')
ECO = Path('ecosystem-context')
CORE_INDEX = CORE / 'metadata/tables.json'
ECO_INDEX = ECO / 'metadata/manifest.json'
JOBS = ECO / 'reproduce/jobs.json'
INPUT_CHECKS = ECO / 'reproduce/input-checksums.json'
ECO_CODE = ECO / 'reproduce/code/reproduce.py'
REVIEWS = CORE / 'source/2026-10-27/registry_polymarket/p3/runs/formal_20261008_15_v6/configs/mapping_reviews.csv'
LOCK = {
    CORE_INDEX: '7a34b4880c82047b17e1947d30698041330ccf8344ed449fa45de1bf2991bf93',
    ECO_INDEX: 'e00e01aa8d238b45a2d06aa0776db065fb629e75b1912ab79773ca33d94c2ecd',
    JOBS: '82ef667771e0fa555edcf7194d5e5a4f7f843ca835a8468279677f5d90d6db9c',
    INPUT_CHECKS: '5ac056b45548456add3ffc45e3d4a8ea12d4da0e622e79d5b14bcd31f8ff5855',
    ECO_CODE: 'e55e040e5722f630a4026dccf536357ce5c108fc1133b7630a671bd83f9ed427',
    REVIEWS: 'b36a093e5f57ba36badf30ae74b257ef25aa8d9c55aad3b6cac31cc3033bada1',
}
PANEL_TABLES = {'registry', 'metadata_coverage', 'pm_candidate_catalogue', 'pm_markets',
                'pm_outcomes', 'pm_prices', 'pm_mapping'}


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def checked(path, expected):
    if sha(path) != expected:
        raise ValueError(f'SHA-256 mismatch: {path}')
    return path


def index(source, rel):
    return json.loads(checked(source / rel, LOCK[rel]).read_bytes())


def core_inventory(source):
    return {row['id']: row for row in index(source, CORE_INDEX)['tables']
            if row['id'].startswith('p3_v6/')}


def subset(scope):
    return PANEL_TABLES if scope == 'panels' else None


def restore_core(source, dest, selected=None):
    inventory = core_inventory(source)
    completed = {}
    # Materialize aliases last. Their full CSV byte identity is part of the release.
    for row in sorted(inventory.values(), key=lambda t: 'alias_of' in t):
        name = row['id'].split('/')[1]
        if selected is not None and name not in selected:
            continue
        output = dest / 'core' / (name + '.csv')
        output.parent.mkdir(parents=True, exist_ok=True)
        if 'alias_of' in row:
            try:
                os.link(completed[row['alias_of']], output)
            except OSError:
                shutil.copyfile(completed[row['alias_of']], output)
        else:
            header = None
            with output.open('wb') as stream:
                for part in row['parts']:
                    path = checked(source / CORE / part['path'], part['sha256'])
                    with gzip.open(path, 'rb') as zipped:
                        current = zipped.read(row['header_bytes'])
                        if header is None:
                            header = current
                            stream.write(header)
                        elif current != header:
                            raise ValueError(f'Different headers in {path}')
                        shutil.copyfileobj(zipped, stream, 1024 * 1024)
        checked(output, row['sha256'])
        completed[row['id']] = output


def restore_ecosystem(source, dest):
    for row in index(source, ECO_INDEX):
        rel = Path(row['path'])
        output = dest / 'ecosystem' / rel
        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / ECO / 'data' / rel, output)
        checked(output, row['sha256'])


def comparison(path, reference, numeric):
    """Same column comparisons and RPC-only tolerances as the frozen program."""
    with path.open(encoding='utf-8-sig', newline='') as a, reference.open(encoding='utf-8-sig', newline='') as b:
        got, expected = csv.DictReader(a), csv.DictReader(b)
        if got.fieldnames != expected.fieldnames:
            raise ValueError(f'Column mismatch: {path}')
        first_difference = None
        different = 0
        count = 0
        for count, (left, right) in enumerate(itertools.zip_longest(got, expected), 1):
            if left is None or right is None:
                raise ValueError(f'Row count mismatch: {path}')
            for field in got.fieldnames:
                if left[field] == right[field]:
                    continue
                if numeric:
                    try:
                        if math.isclose(float(left[field]), float(right[field]), rel_tol=1e-12, abs_tol=1e-9):
                            continue
                    except ValueError:
                        pass
                different += 1
                if first_difference is None:
                    first_difference = dict(record=count, field=field, reference=right[field], rebuilt=left[field])
    return count, different, first_difference


def rebuild_ecosystem(source, dest):
    code = checked(source / ECO_CODE, LOCK[ECO_CODE])
    # This imports only the code from the checked revision.
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location('frozen_ecosystem', code)
    frozen = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(frozen)
    inputs = source / ECO / 'reproduce/inputs'
    checks = index(source, INPUT_CHECKS)
    for rel, digest in checks.items():
        checked(inputs / rel, digest)
    references = {r['path']: r for r in index(source, ECO_INDEX)}
    results = []
    for job in index(source, JOBS):
        rel = job['output']
        target = dest / 'ecosystem' / rel
        expected = references[rel]
        reference = checked(source / ECO / 'data' / rel, expected['sha256'])
        frozen.rebuild(job, inputs, dest / 'ecosystem')
        rows, count, first = comparison(target, reference, job['kind'] == 'rpc')
        results.append(dict(path=rel, rows=rows, reference_sha256=expected['sha256'],
                            rebuilt_sha256=sha(target), failed_cells=count, first_difference=first,
                            meets_original_criterion=count == 0 and rows == expected['rows']))
    report = dict(source_revision=REVISION, inputs_verified=len(checks), tables=results,
                  byte_identical=sum(r['rebuilt_sha256'] == r['reference_sha256'] for r in results),
                  meets_original_criterion=sum(r['meets_original_criterion'] for r in results))
    (dest / 'verification.json').write_text(json.dumps(report, indent=2) + '\n')
    print(f"{len(results)} tables regenerated, {report['byte_identical']} byte-identical, "
          f"{report['meets_original_criterion']} meet the original criteria")
    return all(r['meets_original_criterion'] for r in results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['restore', 'rebuild-ecosystem'])
    parser.add_argument('--source', type=Path, required=True, help='Pinned upstream input cache or checkout')
    parser.add_argument('--out', type=Path, required=True, help='New output directory')
    parser.add_argument('--scope', choices=['panels', 'core', 'ecosystem', 'all'], default='all')
    args = parser.parse_args()
    if args.action == 'rebuild-ecosystem' and args.scope not in ('ecosystem', 'all'):
        parser.error('rebuild-ecosystem only accepts the ecosystem scope')
    out = args.out.resolve()
    if out.exists():
        parser.error('The output directory must be new.')
    out.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix='.paper-tables-', dir=out.parent))
    passed = True
    try:
        if args.action == 'restore':
            if args.scope in ('panels', 'core', 'all'):
                restore_core(args.source, stage, subset(args.scope))
            if args.scope in ('ecosystem', 'all'):
                restore_ecosystem(args.source, stage)
        else:
            passed = rebuild_ecosystem(args.source, stage)
        stage.rename(out)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    if not passed:
        print(f'Inspect the original-criterion differences in {out}/verification.json', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
