"""Recompute Figure 4 from public products. Python 3.12, standard library, offline."""
import argparse
import csv
import json
from pathlib import Path
from collections import defaultdict, Counter

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "hub" / "dataset" / "products"
GALLERY = ROOT / "gallery" / "figure4" / "gallery.json"

def read(name):
    with (DATA / (name + ".csv")).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))

def summarize():
    age = read("token_age")
    daily = read("trading_summary")
    network = read("temporal_hours")
    calendar = read("calendar_event")
    participation = read("participation")
    metadata = read("metadata_checkpoints")
    assert len(metadata) == 4 and sum(int(r["N"]) for r in metadata) == 18672
    assert sum(int(r["observed"]) for r in metadata) == 16736
    histories = defaultdict(list)
    for row in age:
        histories[row["series_id"]].append(row)
    assert len(histories) == 210 and len(age) == 630
    patterns = Counter()
    for triplet in histories.values():
        triplet.sort(key=lambda r: int(r["age_h"]))
        assert [int(r["age_h"]) for r in triplet] == [24, 48, 72]
        assert len({r["creation_trade"] for r in triplet}) == 1
        for key, ever in [("active","ever"), ("active_ex_creation","ever_ex_creation")]:
            seen = False
            for row in triplet:
                assert row[key] in ("yes","no")
                seen |= row[key] == "yes"
                assert row[ever] == ("yes" if seen else "no")
        patterns[tuple(r["active"] == "yes" for r in triplet)] += 1
    assert patterns[True,True,True] == 6 and patterns[True,False,True] == 4
    assert sum(r["event_count_scope"]=="complete" for r in age) == 570
    assert len(network) == 504 and sum(int(r["edges"]) for r in network) == 167136
    assert sum(int(r["launches"]) for r in network)==367373
    assert sum(int(r["launches"])>0 for r in network)==502
    assert len(calendar)==12240
    result = []
    for platform, chain in zip(["pump.fun","clanker","four.meme"],["Solana","Base","BSC"]):
        q = next(t for t in participation if t["platform"]==platform)
        a = dict(platform=platform, chain=chain, active=[], post=[],
                 edges=sum(int(r["edges"]) for r in network if r["platform"]==platform),
                 overlap=float(q["mean_jaccard"]),share=float(q["all_days_share"]))
        for h in ["24","48","72"]:
            rows = [r for r in age if r["age_h"]==h and r["platform"]==platform]
            assert len(rows)==70
            summary = next(r for r in daily if r["chain"]==chain and r["hours"]==h)
            for key in ["active","active_ex_creation","launch_venue_active","ever","ever_ex_creation"]:
                assert int(summary[key]) == sum(r[key]=="yes" for r in rows)
            a["active"].append(int(summary["active"]))
            a["post"].append(int(summary["active_ex_creation"]))
        for name, window in [("bridge",1440),("cpi",600)]:
            sub = [r for r in calendar if r["event"]==name and r["platform"]==platform]
            assert sorted(int(r["minute"]) for r in sub) == list(range(-window,window))
            a[name] = [sum(int(r["launches"]) for r in sub if (int(r["minute"])>=0)==after)
                       for after in [False,True]]
        result.append(a)
    assert [sum(d["active"][i] for d in result) for i in range(3)] == [168,14,10]
    return result

if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate gallery.json")
    args = parser.parse_args()
    out = summarize()
    if args.write:
        GALLERY.write_text(json.dumps(out,indent=2))
    assert out == json.loads(GALLERY.read_text())
    for d in out:
        print(d["chain"],d["active"],d["post"],d["edges"],d["bridge"],d["cpi"])
    print("Figure 4 matches all three observation dimensions.")
