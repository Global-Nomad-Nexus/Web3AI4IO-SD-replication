"""Check the published 48-hour counts against a local frozen registry (CSV or CSV.GZ)."""
import argparse
import csv
import gzip
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("registry", type=Path)
args = p.parse_args()
with (ROOT / "calendar_inputs.csv").open() as f:
    windows = {r["id"]: r for r in csv.DictReader(f)}
parse = lambda iso: datetime.fromisoformat(iso.replace("Z", "+00:00"))
start = parse(windows["panel"]["start_utc"])
cut = parse(windows["bridge"]["start_utc"]).replace(second=0, microsecond=0)
end = parse(windows["panel"]["end_exclusive_utc"])
with (ROOT / "event_panel_summary.csv").open() as f:
    expected = {r["platform_id"]: [int(r["before_24h"]), int(r["from_notice_minute_24h"])] for r in csv.DictReader(f)}
counts = Counter()
seen = set()
opener = gzip.open if args.registry.suffix == ".gz" else open
with opener(args.registry, "rt", encoding="utf-8", newline="") as f:
    for row in csv.DictReader(f):
        if row["execution_status"] != "success_committed":
            raise ValueError("Registry outside the verified success definition.")
        t = parse(row["created_at_utc"])
        if start <= t < end:
            k = row["token_id"]
            if k in seen:
                raise ValueError("Duplicate token identifier in event window.")
            seen.add(k)
            counts[row["platform_id"], int(t >= cut)] += 1
if set(expected) != {k[0] for k in counts} or any(
    counts[platform, period] != value
    for platform, periods in expected.items() for period, value in enumerate(periods)
):
    raise ValueError(f"Counts disagree with frozen aggregates: {counts}")
cells = len(expected) * int((end-start).total_seconds() // 60)
print(f"{cells:,} covered platform-minutes; {len(seen):,} successful launches")
