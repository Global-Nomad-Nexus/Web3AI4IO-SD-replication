"""Bounded-memory Linux adapter for the locked reconstruction of the October 2026 cohort."""
import argparse
import csv
import functools
import gc
import itertools
import os
from pathlib import Path
import runpy
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--release", type=Path, required=True)
    args = parser.parse_args()

    # The archive ships macOS binaries. Load the same dependency versions for
    # this host before the archived decoder prepends its own vendor directory.
    import eth_abi
    import pydantic_core
    import cytoolz
    import regex
    from Crypto.Hash import keccak

    run = args.work / "2026-10-27/registry_polymarket/p3/runs/formal_20261008_15_v6"
    sys.path.insert(0, str(run.parents[1] / "code"))
    import core
    import markets
    import pipeline
    import views

    for module in (views, pipeline):
        module.resolve = functools.lru_cache(30000)(module.resolve)
    views.ref = functools.lru_cache(25000)(views.ref)
    for module in (pipeline, views, markets):
        module.epoch = functools.lru_cache(8192)(core.epoch)
    original_read = core.read_csv

    def project(path, field_names):
        fields = field_names.split()
        return [{key: row[key] for key in fields if key in row} for row in core.iter_csv(path)]

    def write_stream(path, rows, fields=None):
        rows = iter(rows)
        first = next(rows, None)
        if first is None and fields is None:
            raise ValueError("Empty table requires explicit columns")
        fields = fields or list(first)
        all_rows = itertools.chain([first], rows) if first is not None else ()
        core.stream_csv(path, all_rows, fields)

    views.write_csv = write_stream

    def build_registry(root, config):
        legacy_ids = {row["token_id"] for row in core.iter_csv(core.PARENT / "processed/registry.csv")}
        target = root / "processed/creation_events.csv"
        temporary = target.with_suffix(".tmp")
        seen_tokens, seen_events = set(), set()
        with temporary.open("w", newline="", encoding="utf8") as output:
            writer = None
            for chain in sorted(core.CHAINS):
                days = core.utc_days(config["candidate_start_utc"], config["candidate_end_utc"])
                for day in days:
                    start, end = core.day_window(day)
                    source = root / "days" / day / (chain.replace(":", "_") + "_normalized.ndjson")
                    decoded = views.decode_envelopes(
                        views.read_envelopes(source), chain, start, end, config["cohort_id"],
                        legacy_ids, root, root,
                    )
                    # Partitions are disjoint in the original sort key (chain, UTC time, event).
                    rows = sorted(decoded, key=lambda row: (row["created_at_utc"], row["creation_event_id"]))
                    if rows and writer is None:
                        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
                        writer.writeheader()
                    for row in rows:
                        token, event = row["token_id"], row["creation_event_id"]
                        if token in seen_tokens or event in seen_events:
                            raise ValueError(f"Duplicate registry record in {source.name}")
                        seen_tokens.add(token)
                        seen_events.add(event)
                        writer.writerow(row)
                    print("registry partition", chain, day, len(rows), flush=True)
        os.replace(temporary, target)
        os.link(target, root / "processed/registry.csv")
        write_stream(root / "reports/creation_conflicts.csv", [],
                     ["token_id", "first_event", "second_event", "resolution"])

    def compact_stage(function, columns):
        @functools.wraps(function)
        def run_stage(root, config):
            def read(path):
                if Path(path) == root / "processed/registry.csv":
                    return project(path, columns)
                return original_read(path)

            views.read_csv = read
            try:
                return function(root, config)
            finally:
                views.read_csv = original_read
                gc.collect()
        return run_stage

    pipeline.build_registry = build_registry
    pipeline.build_expectations = compact_stage(
        views.build_expectations, "token_id chain_key platform_id creation_event_id created_at_utc",
    )
    pipeline.legacy_audit = compact_stage(
        views.legacy_audit, "token_id chain_key created_at_utc creation_tx_hash_or_signature "
        "creator_address creation_event_id native_instruction_path platform_version_id "
        "initial_metadata_uri native_receipt_raw_ref",
    )
    pipeline.metadata = compact_stage(views.metadata, "token_id chain_key")

    def validation_input(path):
        if Path(path) == run / "processed/registry.csv":
            return project(path, "token_id creation_event_id created_at_utc execution_status chain_key "
                           "token_address_canonical native_receipt_raw_ref native_block_raw_ref "
                           "instruction_commitment_evidence_ref platform_id dataset_kind")
        if Path(path) == run / "processed/creation_events.csv":
            return project(path, "creation_event_id")
        return original_read(path)

    pipeline.read_csv = validation_input
    worker = args.release / "code/rebuild_worker.py"
    sys.argv = [str(worker), "--workspace", str(args.work), "--release", str(args.release),
                "--forbidden-original", "/nonexistent_original_project"]
    runpy.run_path(str(worker), run_name="__main__")


if __name__ == "__main__":
    main()
