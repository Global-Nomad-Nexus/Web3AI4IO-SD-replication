"""Rebuild the self-contained browser reader from the gallery data. Uses Python 3."""
import argparse
import csv
from datetime import datetime, timezone
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def public_time(value):
    instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return instant.astimezone(timezone.utc).isoformat()


def build(target):
    with (ROOT / "daily_creations.csv").open(encoding="utf-8", newline="") as stream:
        counts = list(csv.DictReader(stream))
    summary = json.loads((ROOT / "gallery_data.json").read_text(encoding="utf-8"))
    with (ROOT / "calendar_inputs.csv").open(encoding="utf-8", newline="") as stream:
        events = {row["id"]: row for row in csv.DictReader(stream)}
    dates = sorted({row["date_utc"] for row in counts})
    rows = {}
    for day in ["All seven days", *dates]:
        groups = {}
        for row in counts:
            if day == "All seven days" or row["date_utc"] == day:
                platform = row["platform"]
                groups[platform] = groups.get(platform, 0) + int(row["creations"])
        total = sum(groups.values())
        rows[day] = {
            "total": total,
            "hhi": round(sum((n / total) ** 2 for n in groups.values()), 4),
            "groups": groups
        }
    notice, cpi = summary["event_example"], summary["cpi_release"]
    instants = [public_time(notice["date"] + "T" + notice["first_notice_utc"]),
                public_time(cpi["public_utc"])]
    for stamp, name in zip(instants, ("bridge", "cpi")):
        if stamp != public_time(events[name]["start_utc"]):
            raise ValueError("Calendar disagrees with source record")
    planned = events["planned_ecosystem"]
    if planned["evidence_class"] != "planned" or planned["kind"] != "planned_target":
        raise ValueError("Ecosystem extension must retain its planned status")
    with (ROOT / "frozen_ecosystem_coverage.csv").open(encoding="utf-8", newline="") as f:
        windows = list(csv.DictReader(f))
    if len({row["table"] for row in windows}) != 27:
        raise ValueError("Coverage list must describe all 27 frozen ecosystem tables")
    coverage_html = "".join(
        f"<tr><td>{escape(row['table'])}</td><td>{escape(row['time_meaning'])}</td>"
        f"<td>{escape(row['frozen_dates_inclusive_unless_timestamp'])}</td></tr>"
        for row in windows
    )
    options = "".join(f'<option>{escape(day)}</option>' for day in rows)
    template = (ROOT / "reader_template.html").read_text(encoding="utf-8")
    payload = json.dumps({"rows": rows, "instants": instants}, separators=(",", ":"))
    target.write_text(template.replace("__DAYS__", options).replace("__DATA__", payload)
                      .replace("__COVERAGE__", coverage_html).replace("__TARGET__", escape(planned["display_range"])),
                      encoding="utf-8")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, default=ROOT / "explore.html")
    build(cli.parse_args().out)
