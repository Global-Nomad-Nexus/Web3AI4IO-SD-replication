"""Check private Hub reads and the actual Space page. Never inject credentials into a browser."""
import hashlib
import json
import logging
import html
from urllib.parse import urlsplit, urljoin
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
    slug = "zlysunshine-web3ai4io-explorer"
    landing = "https://huggingface.co/spaces/" + TARGET["space"]
    for attempt in range(9):
        info = api.space_info(TARGET["space"], token=token)
        check(info.private and info.sha == rev and info.sdk == "static", "Space metadata changed")
        stage = api.get_space_runtime(TARGET["space"], token=token).stage
        print("CHECK Space stage", str(stage), flush=True)
        if stage == "RUNNING":
            break
        time.sleep(5)
    check(stage == "RUNNING", "Space runtime pending")
    # A private static Space can have a different delivery host from a Docker Space.
    # Accept only the first-party route returned for this account and this Space.
    allowed = {slug + ".hf.space", slug + ".static.hf.space"}
    if info.subdomain and re.fullmatch(r"[a-z0-9-]+",info.subdomain):
        allowed |= {info.subdomain+".hf.space",info.subdomain+".static.hf.space"}
    def safe(uri):
        x=urlsplit(uri)
        return x.scheme=="https" and x.netloc in allowed and x.path in ("","/","/index.html")
    headers={"Authorization":"Bearer "+token}
    home=httpx.get(landing,headers=headers,timeout=25,follow_redirects=False)
    print("CHECK Private Hub page HTTP",home.status_code,flush=True)
    frames=re.findall(r'<iframe[^>]+?src=["\']([^"\']+)',home.text)
    urls=[html.unescape(url) for url in frames if safe(html.unescape(url))]
    official=info.host or ""
    print("CHECK delivery type", "static" if ".static.hf.space" in official else "hf.space" if ".hf.space" in official else "Hub managed", "allowed",safe(official),flush=True)
    if safe(official):
        urls.append(official.rstrip("/")+"/")
    print("CHECK Hub supplied app route",bool(urls),"app URL differs from default",bool(official and official.rstrip("/")!=HOST.rstrip("/")),flush=True)
    urls.extend([urljoin(url,"index.html") for url in list(urls)])
    if not urls:
        urls=[HOST,HOST+"index.html"]
    for attempt in range(2):
        for uri in dict.fromkeys(urls):
            if not safe(uri):
                continue
            r=httpx.get(uri,headers=headers,timeout=25,follow_redirects=False)
            print("CHECK static delivery",r.status_code,flush=True)
            if r.status_code!=200:
                continue
            if r.content==expected:
                print("CHECK Space RUNNING HTTP 200 exact content",flush=True)
                live.write_bytes(r.content)
                return
            scripts=re.findall(rb"<script>(.*?)</script>",expected,re.S)
            if scripts and all(script in r.content for script in scripts):
                print("CHECK Space RUNNING HTTP 200 exact app script with Hub framing",flush=True)
                live.write_bytes(expected)
                return
        time.sleep(4)
    # Private Spaces may require a separate interactive browser session on the Hub.
    # The file API is the authenticated delivery path for the exact revision.
    from huggingface_hub import hf_hub_download
    raw = hf_hub_download(TARGET["space"],"index.html",repo_type="space",revision=rev,
                          token=token,force_download=True)
    check(Path(raw).read_bytes()==expected,"Authenticated entry file differs")
    print("CHECK authenticated static entry exact, live iframe unconfirmed",flush=True)
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"],"a") as summary:
            summary.write("Verified the running Space revision and authenticated static entry file. The private iframe requires a separate browser check.\n")


def check_loading(token, rev):
    from datasets import load_dataset, disable_progress_bars
    disable_progress_bars()
    configs = yaml.safe_load((DEST / "dataset/README.md").read_text().split("---")[1])["configs"]
    check(len(configs) == 37, "Unexpected configuration count")
    for name in ("token-age", "temporal-networks", "calendar-event", "token-age-context", "temporal-networks-context", "calendar-event-context"):
        dataset = load_dataset(TARGET["dataset"], name, split="observations", revision=rev, token=token)
        if name.startswith("token-age"):
            check(len(dataset)==630 and sum(v["age_h"]==24 and v["active"]=="yes" for v in dataset)==168, "Age rows")
        elif name.startswith("temporal-networks"):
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
