"""Freeze the reviewed contents. Never add raw captures, local secrets or credentials."""
import argparse
import hashlib
import json
from pathlib import Path
from publish import ROOT, SOURCE, TARGET, check

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request-upload",action="store_true",help="Request private deployment when pushed to main")
    args = parser.parse_args()
    paths = {}
    for kind in TARGET:
        root = ROOT / kind
        paths[kind] = {
            item.relative_to(root).as_posix(): hashlib.sha256(item.read_bytes()).hexdigest()
            for item in sorted(root.rglob('*')) if item.is_file()
        }
    manifest = ROOT / "publish-manifest.json"
    old = manifest.read_bytes() if manifest.exists() else None
    manifest.write_text(json.dumps(dict(source=SOURCE, targets=TARGET, request_upload=args.request_upload, files=paths), indent=2)+"\n")
    try:
        check()
    except Exception:
        if old is None:
            manifest.unlink()
        else:
            manifest.write_bytes(old)
        raise

if __name__ == "__main__":
    main()
