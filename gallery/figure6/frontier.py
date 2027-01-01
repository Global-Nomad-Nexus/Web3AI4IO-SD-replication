"""Weekly discovery-feed cap scenarios. Standard library, no network access.

python frontier.py > frontier.json
python frontier.py --registry /path/to/registry.csv --write-counts counts.json > frontier.json

counts.json maps each platform to {weekly launches per role: number of roles}.
Only the optional rebuild needs a locally reconstructed or authorised registry.
Cap eligibility affects the hypothetical feed, never the underlying registry.
"""
import argparse
from collections import Counter
import csv
from datetime import datetime
from fractions import Fraction
import json
from pathlib import Path

GRID = (1, 2, 5, 10, 20, 25, 50, 100, 150, 200, 237, 300, 400, 500, 600)
FLOORS = (80, 90, 95)
# Public products/concentration.csv. Totals, role addresses and weekly HHI.
REFERENCE = {"clanker": (1535, 275, 0.1975554117285064),
             "pump.fun": (330061, 98477, 0.0009307718885249384),
             "four.meme": (35777, 1359, 0.0030499485361150545)}
ROLES = {"clanker": "TokenCreated.tokenAdmin", "pump.fun": "creator argument",
         "four.meme": "TokenCreate.creator"}


def registry_histograms(path):
    """Compute weekly frequency histograms in memory. No identifiers emitted."""
    counts = {p: Counter() for p in REFERENCE}
    start = datetime.fromisoformat("2026-10-08T00:00:00+00:00")
    end = datetime.fromisoformat("2026-10-15T00:00:00+00:00")
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        cols = next(reader)
        p, t, a, s, r = map(cols.index, ("platform_id", "created_at_utc", "creator_address",
                                         "execution_status", "creator_role_definition"))
        for row in reader:
            platform = row[p]
            if platform not in counts:
                continue
            ts = datetime.fromisoformat(row[t].replace("Z", "+00:00"))
            if not start <= ts < end:
                continue
            if not row[a] or row[s] != "success_committed" or not row[r].startswith(ROLES[platform]):
                raise ValueError("Missing role, unexpected definition or failed launch")
            role = row[a] if platform == "pump.fun" else row[a].lower()
            counts[platform][role] += 1
    return {p: dict(sorted(Counter(c.values()).items())) for p, c in counts.items()}


def cap_curve(hist):
    """Yield k, eligible count and sum of squared listing counts at every cap."""
    active, listings, squared = sum(hist.values()), 0, 0
    for k in range(1, max(hist) + 1):
        # Each address with at least k launches adds its kth listing.
        listings += active
        squared += (2*k - 1) * active
        yield k, listings, squared
        active -= hist.get(k, 0)


def metrics(point, total):
    cap, listings, squared = point
    return dict(k=cap, retained=listings, excluded=total-listings,
                coverage=listings/total, hhi=squared/listings**2, effective=listings**2/squared)


def frontier(hist, floors=FLOORS):
    """Minimise HHI over all caps at each integer coverage floor in percent."""
    curve = list(cap_curve(hist))
    total = curve[-1][1]
    hhi = [Fraction(q, n*n) for _, n, q in curve]
    # Retention rises with k, so a larger k with weakly lower HHI dominates.
    best, efficient = None, set()
    for point, h in zip(reversed(curve), reversed(hhi)):
        if best is None or h < best:
            efficient.add(point[0])
            best = h
    optima = {}
    for floor in floors:
        feasible = (i for i, (_, n, _) in enumerate(curve) if n*100 >= floor*total)
        j = min(feasible, key=lambda i: (hhi[i], -curve[i][1]))
        optima[str(floor)] = metrics(curve[j], total)
    selected = set(GRID) | {max(hist)} | {v["k"] for v in optima.values()}
    sample = [dict(**metrics(pt, total), efficient=pt[0] in efficient)
              for pt in curve if pt[0] in selected]
    # Illustrative rule that admits only the two most prolific roles.
    largest = [x for x in sorted(hist, reverse=True) for _ in range(min(hist[x], 2))][:2]
    only = metrics((None, sum(largest), sum(x*x for x in largest)), total)
    better = next(pt for pt in curve if pt[1] > only["retained"] and
                  pt[2]*only["retained"]**2 < sum(x*x for x in largest)*pt[1]**2)
    return dict(roles=sum(hist.values()), tested=len(curve), efficient_count=len(efficient),
                uncapped=metrics(curve[-1], total), minimum_hhi_at_coverage_pct=optima,
                selected=sample, two_largest_only=only, dominating_cap=metrics(better, total))


def analyse(data):
    if set(data) != set(REFERENCE):
        raise ValueError("Unexpected platforms")
    result = {}
    for p, (total, addresses, ref_hhi) in REFERENCE.items():
        hist = {int(k): v for k, v in data[p].items()}
        if len(hist) != len(data[p]) or any(k < 1 or type(v) is not int or v < 1 for k, v in hist.items()):
            raise ValueError("Invalid weekly histogram")
        if (sum(hist.values()) != addresses or sum(x*n for x, n in hist.items()) != total
                or abs(sum(x*x*n for x, n in hist.items())/total**2 - ref_hhi) > 1e-12):
            raise ValueError("Weekly aggregate mismatch")
        result[p] = dict(role=ROLES[p], **frontier(hist))
    return dict(week_utc="8–14 October 2026", unit="Eligible listings per protocol role address per week",
                rule="Retain at most k listings per address. Keep on-chain launches fixed.",
                objectives="Maximise eligible listings and minimise HHI of eligible listing shares.",
                caution="Eligibility is a proxy for opportunity. Impressions, ownership, behavioural responses and welfare are unobserved.",
                platforms=result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--registry", type=Path)
    choice.add_argument("--counts", type=Path, default=Path(__file__).with_name("counts.json"))
    parser.add_argument("--write-counts", type=Path)
    args = parser.parse_args()
    if args.write_counts and not args.registry:
        parser.error("--write-counts needs --registry")
    data = registry_histograms(args.registry) if args.registry else json.loads(args.counts.read_text(encoding="utf-8"))
    out = analyse(data)
    if args.write_counts:
        if args.write_counts.resolve() == args.registry.resolve():
            parser.error("Use a separate path for aggregate output")
        args.write_counts.write_text(json.dumps(data, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(out, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
