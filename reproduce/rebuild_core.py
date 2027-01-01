"""Prepare pinned inputs, rebuild the creation cohort offline, and audit all 15 core CSVs."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
import os
import platform
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
from urllib.request import urlopen


REPOSITORY = "Global-Nomad-Nexus/Web3AI4IO-SD-Template"
REVISION = "379fa57b7a29d1a69693ab3b8d17f3943933acb8"
PREFIX = "pilots/shilin_v2/reproduction/p4_sealed"
RAW = f"https://raw.githubusercontent.com/{REPOSITORY}/{REVISION}/{PREFIX}"
CAPSULE = "inputs.tar.gz"
CAPSULE_URL = f"https://github.com/{REPOSITORY}/releases/download/shilin-v2-20261029/{CAPSULE}"
CAPSULE_SHA = "d2e6cfd069cfde8ef5ecc507d4a397375d7975eb56b13ee3c535fc47ddc20fc0"
LOCK = {
    "code/rebuild_worker.py": "d66e1ed3931b68eaded7c9f4e4e037c68237dec57d5b2f6f8ce1785815a3a980",
    "code/gallery.py": "38de68457e0b89621265872ec6f9ae8fba89faec84f9ed57a0acc7fde11d9b18",
    "data_manifest.csv": "a4507765ebc458adf7aa431e098544998d9da56844212512ccb82923e745731b",
}
RUN = Path("2026-10-27/registry_polymarket/p3/runs/formal_20261008_15_v6")
FROZEN = {"pm_activity", "pm_candidate_catalogue", "pm_mapping", "pm_markets", "pm_outcomes", "pm_prices"}


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def require_digest(path, expected):
    if digest(path) != expected:
        raise ValueError(f"Failed SHA-256 verification for {path}")


def download(url, path, expected):
    if path.exists():
        require_digest(path, expected)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
        stage = Path(temporary.name)
        try:
            with urlopen(url, timeout=120) as response:
                shutil.copyfileobj(response, temporary, length=1024 * 1024)
            temporary.flush()
            require_digest(stage, expected)
            os.replace(stage, path)
        finally:
            stage.unlink(missing_ok=True)


def audit(source, workspace, report_path):
    manifest = source / "data_manifest.csv"
    require_digest(manifest, LOCK["data_manifest.csv"])
    csv.field_size_limit(sys.maxsize)
    with manifest.open(newline="", encoding="utf8") as input_file:
        reference = list(csv.DictReader(input_file))
    results = []
    for row in reference:
        path = workspace / RUN / row["path"]
        mode = "capsule input" if path.stem in FROZEN else "derived table"
        if path.name == "registry.csv":
            mode = "byte-identical alias of derived creation_events"
        with path.open(newline="", encoding="utf8") as file:
            reader = csv.reader(file)
            fields = next(reader)
            count = sum(1 for record in reader)
        value = digest(path)
        columns_match = fields == json.loads(row["columns"])
        expected_rows = int(row["rows"])
        size = path.stat().st_size
        results.append({
            "table": path.name, "origin": mode, "rows": count, "expected_rows": expected_rows,
            "columns_match": columns_match, "bytes": size, "sha256": value,
            "expected_sha256": row["sha256"],
            "passes": (columns_match and count == expected_rows and size == int(row["bytes"])
                       and value == row["sha256"]),
        })
    worker = json.loads((workspace / "worker_receipt.json").read_text())
    checks = worker["validation_checks"]
    report = {
        "source_revision": REVISION, "capsule_sha256": CAPSULE_SHA,
        "verified_at_utc": datetime.now(timezone.utc).isoformat(),
        "verifier_python": platform.python_version(),
        "starting_evidence": "Frozen normalized native instruction/receipt envelopes, six market input CSVs and historical metadata summaries.",
        "pipeline_status": worker["status"],
        "successful_network_requests_reported_by_worker": worker["successful_network_requests"],
        "pipeline_elapsed_seconds": worker["elapsed_seconds"],
        "pipeline_validation_checks": len(checks),
        "pipeline_failed_checks": [c["check_id"] for c in checks if c["status"] != "passed"],
        "blocked_controls": worker["blocked_negative_controls"],
        "tables": results,
        "byte_identical": sum(r["sha256"] == r["expected_sha256"] for r in results),
        "meets_all_table_criteria": sum(r["passes"] for r in results),
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
    if (len(results) != 15 or not all(r["passes"] for r in results)
            or worker["status"] != "passed" or report["pipeline_failed_checks"]):
        raise SystemExit(f"Core verification failed; see {report_path}")
    print(f"{len(results)} core tables passed; details in {report_path}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    prepare = actions.add_parser("prepare", help="Download pinned source files and verify their checksums")
    prepare.add_argument("--source", type=Path, required=True)
    build = actions.add_parser("build", help="Reconstruct in a new output directory without network queries")
    build.add_argument("--source", type=Path, required=True)
    build.add_argument("--out", type=Path, required=True)
    check = actions.add_parser("verify", help="Recheck rebuilt output against the original table manifest")
    check.add_argument("--source", type=Path, required=True)
    check.add_argument("--workspace", type=Path, required=True)
    check.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    source = args.source.resolve()
    if args.action == "prepare":
        for name, expected in LOCK.items():
            download(f"{RAW}/{name}", source / name, expected)
        download(CAPSULE_URL, source / CAPSULE, CAPSULE_SHA)
    elif args.action == "verify":
        audit(source, args.workspace, args.report)
    else:
        for name, expected in LOCK.items():
            require_digest(source / name, expected)
        require_digest(source / CAPSULE, CAPSULE_SHA)
        output = args.out.resolve()
        output.mkdir(parents=True, exist_ok=False)
        workspace = output / "workspace"
        workspace.mkdir()
        with tarfile.open(source / CAPSULE) as archive:
            archive.extractall(workspace, filter="data")
        processed = workspace / RUN / "processed"
        if {p.stem for p in processed.iterdir()} != FROZEN:
            raise ValueError("Unexpected pre-existing outputs in the extracted capsule")
        worker = Path(__file__).with_name("core_worker.py").resolve()
        subprocess.run([sys.executable, "-I", "-B", str(worker), "--work", str(workspace),
                        "--release", str(source)], check=True)
        audit(source, workspace, output / "core-rebuild.json")


if __name__ == "__main__":
    main()
