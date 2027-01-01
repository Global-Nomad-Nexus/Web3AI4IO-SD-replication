"""Check private Hub reads and the actual Space page. Never inject credentials into a browser."""
import hashlib
import json
import logging
import os
from pathlib import Path
import re
import sys
import time

import httpx
import yaml
from huggingface_hub import HfApi

HUB = Path(__file__).resolve().parent
HOST = "https://zlysunshine-web3ai4io-explorer.hf.space/"
TARGET = {"dataset": "zlysunshine/web3ai4io-scientific-data", "space": "zlysunshine/web3ai4io-explorer"}
SOURCE = "sunshineluyao/Web3AI4IO-SD-replication"
MANIFEST = json.loads((HUB / "publish-manifest.json").read_text())
DEST = Path(os.environ["RUNNER_TEMP"]) / "checked-hub"
logging.disable(logging.WARNING)


def check(ok, message):
    if not ok:
        raise AssertionError(message)


def verify_remote(api, token):
    revisions = {}
    for kind, repo in TARGET.items():
        info = api.repo_info(repo_id=repo, repo_type=kind, token=token)
        check(info.private is True and info.id == repo and re.fullmatch("[a-f0-9]{40}", info.sha), "Unexpected remote")
        revisions[kind] = info.sha
        target = DEST / kind
        paths = MANIFEST["files"][kind]
        marker = "web3ai4io-release.json"
        api.snapshot_download(repo_id=repo, repo_type=kind, revision=info.sha, token=token, max_workers=4,
                              allow_patterns=[*paths, marker], local_dir=target)
        receipt = json.loads((target / marker).read_text())
        check(receipt["target"] == repo and receipt["source"] == SOURCE and receipt["sha256"] == paths,
              "Release marker disagrees with manifest")
        if kind == "space":
            check(receipt["uses_dataset_revision"] == revisions["dataset"], "Mismatched dataset pin")
        for name, digest in paths.items():
            check(hashlib.sha256((target / name).read_bytes()).hexdigest() == digest, "File mismatch")
        print("CHECK", kind, "private", info.sha, "verified files", len(paths), flush=True)
    return revisions


def check_page(api, token, rev):
    # Only use the fixed, owner-controlled origin. Never follow authenticated redirects.
    expected = (DEST / "space/index.html").read_bytes()
    live = DEST / "observatory.html"
    for _ in range(18):
        info = api.space_info(TARGET["space"], token=token)
        check(info.private and info.sha == rev and info.sdk == "static", "Space metadata changed")
        stage = api.get_space_runtime(TARGET["space"], token=token).stage
        if stage != "RUNNING":
            print("CHECK Space stage", str(stage), flush=True)
            time.sleep(5)
            continue
        r = httpx.get(HOST, headers={"Authorization": "Bearer " + token}, timeout=25, follow_redirects=False)
        if r.status_code == 200:
            if r.content == expected:
                print("CHECK Space RUNNING HTTP 200 exact content", flush=True)
                live.write_bytes(r.content)
                return
            # The Hub may add its framing script. Test only the verified application in isolation.
            scripts = re.findall(rb"<script>(.*?)</script>", expected, re.S)
            if scripts and all(script in r.content for script in scripts):
                print("CHECK Space RUNNING HTTP 200 exact app script with Hub framing", flush=True)
                live.write_bytes(expected)
                return
        print("CHECK Space RUNNING HTTP", r.status_code, "checking current build", flush=True)
        if r.status_code in (401, 403, 302, 307):
            break
        time.sleep(5)
    raise AssertionError("Runtime page could not be confirmed")


def check_loading(token, rev):
    from datasets import load_dataset, disable_progress_bars
    disable_progress_bars()
    configs = yaml.safe_load((DEST / "dataset/README.md").read_text().split("---")[1])["configs"]
    check(len(configs) == 33, "Unexpected configuration count")
    for name in ("token-age", "temporal-networks", "calendar-event"):
        dataset = load_dataset(TARGET["dataset"], name, split="observations", revision=rev, token=token)
        if name == "token-age":
            check(len(dataset)==630 and sum(v["age_h"]==24 and v["active"]=="yes" for v in dataset)==168, "Age rows")
        elif name == "temporal-networks":
            check(len(dataset)==504 and sum(dataset["edges"])==167136 and sum(dataset["launches"])==367373, "Network sums")
        else:
            check(len(dataset)==12240 and list(dataset["chain"]).count("base")==4080, "Event coverage")
        print("CHECK load_dataset",name,len(dataset),flush=True)


def main():
    token = os.environ["HF_TOKEN"]
    api = HfApi(endpoint="https://huggingface.co",token=token)
    check(MANIFEST["source"] == SOURCE and MANIFEST["targets"] == TARGET, "Unexpected destination")
    check(api.whoami(token=token).get("name")=="zlysunshine", "Unexpected account")
    rev = verify_remote(api,token)
    failures = 0
    for func, args in [(check_page,(api,token,rev["space"])),(check_loading,(token,rev["dataset"]))]:
        try:
            func(*args)
        except Exception as exc:
            failures += 1
            print("CHECK failed",func.__name__,type(exc).__name__, getattr(getattr(exc,"response",None),"status_code",""), flush=True)
    sys.exit(int(failures>0))


if __name__ == "__main__":
    main()
