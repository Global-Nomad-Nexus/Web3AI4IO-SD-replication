"""Repoint public Hub links in place. No creation, deletion or visibility changes."""
from pathlib import Path, PurePosixPath
from hashlib import sha256
import json
import logging
import os
import re
import sys
import time

GH = "Global-Nomad-Nexus/Web3AI4IO-SD-replication"
BASE = "d6ca4bc1390029db63ef4afed2bbfb1e54be91f3"
ORG = "global-nomad-nexus"
TARGETS = {"dataset": ORG + "/web3ai4io-sd", "space": ORG + "/web3ai4io-explorer"}
MARK = "web3ai4io-release.json"
ALLOWED = {"dataset": {"README.md", "croissant.json", "metadata/rai.json", "metadata/context.md"},
           "space": {"README.md", "index.html"}}
HUB = "https://huggingface.co"
APP = "https://global-nomad-nexus-web3ai4io-explorer.static.hf.space/index.html"
ROOT = Path(__file__).resolve().parents[1]
OLD = (b"sunshineluyao", b"zlysunshine")
logging.disable(logging.WARNING)


class LinkError(Exception):
    pass


def require(ok, reason):
    if not ok:
        raise LinkError(reason)


def digest(b):
    return sha256(b).hexdigest()


def update(body):
    s = body.decode("utf-8")
    replacements = [
        ("sunshineluyao/Web3AI4IO-SD-replication", GH),
        ("zlysunshine/web3ai4io-", ORG + "/web3ai4io-"),
        ("zlysunshine-web3ai4io-explorer.", ORG + "-web3ai4io-explorer."),
        (GH + "/blob/5ad733fa62294d7c91b2be32c10a35d6267688fa/", GH + "/blob/" + BASE + "/"),
        ("Private repositories require an authenticated session with read access.",
         "The distributed files are publicly readable under the terms listed for each source."),
        (" Opening a private dataset link requires access.", ""),
        (" Dataset links may require access.", ""),
        ("数据集页面可能需要访问权限。", ""),
    ]
    for old, new in replacements:
        s = s.replace(old, new)
    return s.encode("utf-8")


def plan(kind, raw, dataset_revision=None):
    frozen = json.loads((ROOT / "hub/publish-manifest.json").read_text())["files"][kind]
    require(set(frozen) <= set(raw), "Missing release files")
    out = raw.copy()
    for name, body in raw.items():
        if name in ALLOWED[kind]:
            out[name] = update(body)
        elif name in frozen:
            require(digest(body) == frozen[name], "Data changed outside the link migration")
    if MARK in raw:
        record = json.loads(raw[MARK])
        require(record["target"] in (TARGETS[kind], TARGETS[kind].replace(ORG, "zlysunshine")),
                "Unexpected release target")
        record.update(target=TARGETS[kind], source=GH, revision=BASE, uses_dataset_revision=dataset_revision,
                      sha256={name: digest(out[name]) for name in frozen})
        out[MARK] = json.dumps(record, indent=2, ensure_ascii=False).encode()
    require(not any(p in s.lower() for s in out.values() for p in OLD), "Unresolved personal account")
    if kind == "dataset":
        for obj in json.loads(out["croissant.json"])["distribution"]:
            require(digest(out[obj["contentUrl"]]) == obj["sha256"], "Croissant digest mismatch")
        json.loads(out["metadata/rai.json"])
        require(TARGETS["space"].encode() in out["README.md"], "Space link missing")
    else:
        for file in ("README.md", "index.html"):
            require(GH.encode() in out[file] and TARGETS["dataset"].encode() in out[file],
                    "Space must link to the public data and code")
    return out


def snapshot(api, kind):
    repo = TARGETS[kind]
    info = api.repo_info(repo_id=repo, repo_type=kind, files_metadata=True, token=False)
    require(info.id == repo and info.private is False and re.fullmatch(r"[0-9a-f]{40}", info.sha),
            "Unexpected public repository")
    names = [item.rfilename for item in info.siblings]
    require(all(re.fullmatch(r"[A-Za-z0-9._/-]+", n) and not n.startswith("/") and
                ".." not in PurePosixPath(n).parts for n in names), "Unexpected path")
    require(sum(x.size or 0 for x in info.siblings) < 50_000_000, "Unexpected snapshot size")
    folder = Path(api.snapshot_download(repo_id=repo, repo_type=kind, revision=info.sha,
                                       max_workers=4, token=False))
    result = {n: (folder / n).read_bytes() for n in names}
    hits = sum(b.lower().count(old) for b in result.values() for old in OLD)
    print("Anonymous read", kind, info.sha, len(names), "files, personal references", hits, flush=True)
    return info.sha, result


def migrate(api):
    from huggingface_hub import CommitOperationAdd, HfApi
    writer = HfApi(endpoint=HUB, token=os.environ["HF_TOKEN"])
    require(writer.whoami()["name"] == "zlysunshine", "Unexpected publishing identity")
    before = {kind: snapshot(api, kind) for kind in TARGETS}
    for kind, (_, raw) in before.items():
        plan(kind, raw)  # Check both snapshots before changing either.
    rev = None
    for kind, repo in TARGETS.items():
        parent, raw = before[kind]
        out = plan(kind, raw, rev)
        changed = sorted(k for k in out if raw[k] != out[k])
        require(set(changed) <= ALLOWED[kind] | {MARK}, "Unsupported change")
        print("Updating", kind, changed, flush=True)
        rev = parent
        if changed:
            operations = [CommitOperationAdd(path_in_repo=n, path_or_fileobj=out[n]) for n in changed]
            rev = writer.create_commit(repo_id=repo, repo_type=kind, parent_commit=parent,
                                       commit_message="Link the public dataset, explorer and replication code",
                                       operations=operations).oid
        print("Revision", kind, rev, flush=True)


def verify(api):
    import httpx
    dest = Path(os.environ["RUNNER_TEMP"]) / "public-check"
    for url in ("https://github.com/" + GH, HUB + "/datasets/" + TARGETS["dataset"],
                HUB + "/spaces/" + TARGETS["space"]):
        res = httpx.get(url, follow_redirects=True, timeout=30)
        print("GET", url, res.status_code, flush=True)
        require(res.status_code == 200 and str(res.url).rstrip("/") == url, "Unexpected landing page")
    ds, raw = snapshot(api, "dataset")
    sp, site = snapshot(api, "space")
    for kind, files in [("dataset", raw), ("space", site)]:
        for name in json.loads((ROOT / "hub/publish-manifest.json").read_text())["files"][kind]:
            fp = dest / kind / name
            fp.parent.mkdir(exist_ok=True, parents=True)
            fp.write_bytes(files[name])
    for attempt in range(25):
        r = httpx.get(APP, params={"v": sp, "check": attempt}, timeout=25, follow_redirects=True)
        if r.status_code == 200 and r.content == site["index.html"]:
            print("Live public iframe matches Space index", digest(r.content), flush=True)
            break
        time.sleep(5)
    else:
        raise LinkError("Live static page did not match the repository")
    require(raw == plan("dataset", raw) and site == plan("space", site, ds), "Link update pending")
    print("Verified public links, release checksums and dataset revision", ds, sp)


if __name__ == "__main__":
    from huggingface_hub import HfApi
    try:
        {"update": migrate, "verify": verify}[sys.argv[1]](HfApi(endpoint=HUB, token=False))
    except Exception as exc:
        status = getattr(getattr(exc, "response", None), "status_code", None)
        print("::error::", type(exc).__name__, status, str(exc) if type(exc) is LinkError else "")
        sys.exit(1)
