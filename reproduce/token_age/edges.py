"""Rebuild the address-hour network privately from the exact authorised creation registry."""
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime
import argparse
import csv
import hashlib

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "hub" / "dataset" / "products"
DIGEST = "e5670346c228529c65c9011f6b3882ccc5034684fff97483379dbc585329e020"

def rebuild(path, dest):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != DIGEST:
            raise ValueError("Use registry.csv from the 379fa57b release.")
    if dest.resolve().is_relative_to(ROOT):
        raise ValueError("Choose a private output path outside the checkout.")
    codes = defaultdict(dict)
    edges, minutes = Counter(), Counter()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            address = row["creator_address"].strip()
            platform = row["platform_id"]
            timestamp = row["created_at_utc"]
            assert address and row["execution_status"]=="success_committed"
            i = codes[platform].setdefault(address, len(codes[platform])+1)
            edges[platform,i,timestamp[:13]+":00:00Z"] += 1
            minutes[platform,int(datetime.fromisoformat(timestamp).timestamp())//60] += 1
    assert sum(map(len, codes.values()))==100111
    assert len(edges)==167136 and sum(edges.values())==367373
    presence, volume = Counter(), Counter()
    for (platform, _, hour), n in edges.items():
        presence[platform,hour]+=1
        volume[platform,hour]+=n
    assert len(presence)==502
    with (DATA / "temporal_hours.csv").open() as f:
        hours=list(csv.DictReader(f))
        assert len(hours)==504
        for r in hours:
            key = r["platform"], r["hour_utc"]
            assert (presence[key], volume[key])==(int(r["edges"]),int(r["launches"]))
    with (DATA / "calendar_event.csv").open() as f:
        events=list(csv.DictReader(f))
        assert len(events)==12240
        for r in events:
            m = int(datetime.fromisoformat(r["minute0_utc"]).timestamp())//60 + int(r["minute"])
            assert minutes[r["platform"],m]==int(r["launches"])
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open("x",newline="") as f:
        w=csv.writer(f)
        w.writerow(["platform","address_id","hour_utc","launches"])
        for (p,i,h),n in sorted(edges.items()):
            w.writerow([p,"A%05d"%i,h,n])
    print("Verified 167,136 edges, 504 platform-hours and 12,240 event minutes.")
    print("Local IDs are platform-specific. Keep this network private.")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("registry",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    rebuild(args.registry,args.output)
