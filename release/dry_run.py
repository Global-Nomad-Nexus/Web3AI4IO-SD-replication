"""Build and validate the candidate distribution locally. No publishing client is used."""
import argparse
import collections
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "reproduce"))
from fetch_inputs import fetch
from tables import CORE, CORE_INDEX, ECO, LOCK, REVISION, checked, core_inventory, restore_core, sha


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def key(row):
    component, path = row["component"], row["path"]
    pieces = path.split("/")
    if component not in {"core", "ecosystem"} or any(i in {"", ".", ".."} for i in pieces) or "\\" in path:
        raise ValueError(f"Invalid table path {component}/{path}")
    return component, path


def read_register():
    inventory = csv_rows(HERE / "table_manifest.csv")
    references = {key(r): r for r in inventory}
    rights = csv_rows(HERE / "rights_manifest.csv")
    if (len(rights) != 42 or len(references) != 42 or
            collections.Counter(key(r) for r in rights) != collections.Counter(references.keys()) or
            collections.Counter(r["component"] for r in rights) != {"core": 15, "ecosystem": 27}):
        raise ValueError("Expected exactly one rights decision for each of the 15 + 27 reference tables")
    for r in rights:
        k = key(r)
        if r["canonical_sha256"] != references[k]["canonical_sha256"]:
            raise ValueError(f"Rights decision refers to different bytes: {k}")
        if r["decision"] not in {"direct", "derived_only", "code_only"} or r["allow_canonical_csv"] not in {"yes", "no"}:
            raise ValueError(f"Unrecognised decision: {k}")
        if r["allow_canonical_csv"] == "yes" and r["decision"] == "code_only":
            raise ValueError(f"Code-only source on file allowlist: {k}")
    return references, rights


def obtain(row, work, local):
    component, name = key(row)
    if local:
        return checked(local / component / name, row["canonical_sha256"])
    cache = work / "inputs"
    if component == "ecosystem":
        rel = ECO / "data" / name
        fetch(cache, rel, row["canonical_sha256"])
        return cache / rel
    fetch(cache, CORE_INDEX, LOCK[CORE_INDEX])
    inventory = core_inventory(cache)
    item = inventory["p3_v6/" + Path(name).stem]
    selected = {Path(name).stem}
    if item.get("alias_of"):
        item = inventory[item["alias_of"]]
        selected.add(item["id"].split("/")[1])
    for part in item["parts"]:
        fetch(cache, CORE / part["path"], part["sha256"])
    restored = work / ("core-" + Path(name).stem)
    restore_core(cache, restored, selected)
    return checked(restored / component / name, row["canonical_sha256"])


def build(args, package, work):
    references, rights = read_register()
    allowed = [r for r in rights if r["allow_canonical_csv"] == "yes"]
    expected = set()
    for row in allowed:
        component, name = key(row)
        target = package / "data" / component / name
        source = obtain(row, work, args.tables)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        checked(target, row["canonical_sha256"])
        with target.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f)
            next(reader)
            if sum(1 for _ in reader) != int(references[component, name]["rows"]):
                raise ValueError(f"Row count mismatch: {name}")
        expected.add(target.relative_to(package))
    subprocess.run([sys.executable, str(HERE / "build_metadata.py"), "--out", str(package)], check=True)
    for filename in ("README.md", "croissant.json", "rai_metadata.json"):
        if (package / filename).read_bytes() != (HERE / "metadata" / filename).read_bytes():
            raise ValueError(f"Checked-in metadata differs from the staged package: {filename}")
    auditdir = package / "metadata"
    auditdir.mkdir(exist_ok=True)
    shutil.copyfile(HERE / "rights_manifest.csv", auditdir / "rights_manifest.csv")
    shutil.copyfile(HERE / "rights_review.md", auditdir / "rights_review.md")
    subprocess.run([sys.executable, str(HERE / "validate_metadata.py"), "--package", str(package)], check=True)
    actual = {f.relative_to(package) for f in (package/"data").rglob("*") if f.is_file()}
    if expected != actual:
        raise ValueError("Staged data files differ from the approved list")
    digests = {p.relative_to(package).as_posix(): sha(p) for p in sorted(package.rglob("*")) if p.is_file()}
    sums = "".join(f"{v}  {k}\n" for k, v in digests.items())
    (auditdir / "checksums.sha256").write_text(sums, encoding="utf8")
    return {"source_revision": REVISION, "table_decisions": len(rights), "per_decision":
        dict(collections.Counter(r["decision"] for r in rights)), "approved_canonical_files": len(allowed),
        "excluded_canonical_files": len(rights)-len(allowed), "approved_materialized_rows":
        sum(int(references[key(r)]["rows"]) for r in allowed), "manifest_sha256": hashlib.sha256(sums.encode()).hexdigest(),
        "metadata_and_payload_checks": "passed", "hf_upload": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path, help="A new directory for the validated candidate package")
    parser.add_argument("--tables", type=Path, help="Previously restored CSVs in core/ and ecosystem/. Defaults to anonymous, pinned source downloads.")
    args = parser.parse_args()
    if any(os.environ.get(k) for k in ("HF_TOKEN","HUGGING_FACE_HUB_TOKEN","HUGGINGFACE_HUB_TOKEN")):
        parser.error("Run the public dry run without Hugging Face credentials")
    if args.out.exists():
        parser.error("Use a new output directory")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.out.parent) as tmp:
        work = Path(tmp)
        package = work / "package"
        package.mkdir()
        receipt = build(args, package, work)
        package.rename(args.out)
    print(json.dumps(receipt, indent=2))
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf8") as f:
            f.write("## Dataset governance dry run\n\n```json\n" + json.dumps(receipt, indent=2) + "\n```\n")


if __name__ == "__main__":
    main()
