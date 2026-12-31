"""Render the Usage Notes gallery and its standalone A1 calendar from frozen inputs."""

import argparse
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import panels
from timeline import draw_timeline
from datetime import datetime


SOURCE = Path(__file__).resolve().parent
CALENDAR_WIDTH = 7.42
CALENDAR_HEIGHT = 3.0
PANEL_HEADINGS = [
    ("A2", "Measurement", "How concentrated is issuance?"),
    ("B", "Explanation · text", "How often do rules mention fees?"),
    ("C", "Explanation · network", "Which chains share market context?"),
    ("D", "Prediction", "Will a token still trade at day 30?"),
    ("E", "Causal inference · DiD", "Did changes differ by prior exposure?"),
    ("F", "Optimization · RL", "How could a fee policy respond?"),
]


def read_aggregates():
    data = json.loads((SOURCE / "gallery_data.json").read_text(encoding="utf-8"))
    daily = {}
    with (SOURCE / "daily_creations.csv").open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            counts = daily.setdefault(row["date_utc"], {})
            platform = row["platform"]
            if platform in counts:
                raise ValueError("Repeated date and platform in the daily counts.")
            counts[platform] = int(row["creations"])
    expected_platforms = {"Pump.fun", "Clanker", "Four.meme V2"}
    if sorted(daily) != [f"2026-10-{d:02d}" for d in range(8, 15)]:
        raise ValueError("Daily counts must cover all seven issuance dates.")
    if any(set(counts) != expected_platforms or min(counts.values()) < 0
           for counts in daily.values()):
        raise ValueError("Daily counts must be nonnegative for all three platforms.")
    with (SOURCE / "calendar_inputs.csv").open(encoding="utf-8", newline="") as file:
        calendar = {row["id"]: row for row in csv.DictReader(file)}
    def instant(value):
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    notice = data["event_example"]
    if instant(calendar["bridge"]["start_utc"]) != instant(notice["date"] + "T" + notice["first_notice_utc"]):
        raise ValueError("Bridge marker disagrees with the verified notice.")
    if instant(calendar["cpi"]["start_utc"]) != instant(data["cpi_release"]["public_utc"]):
        raise ValueError("Inflation marker disagrees with the verified first-release series.")
    data["daily_creations"] = dict(sorted(daily.items()))
    return data


def save_views(fig, output_directory, stem, title):
    target = output_directory / stem
    fig.savefig(target.with_suffix(".pdf"),
                metadata={"Title": title, "CreationDate": None, "ModDate": None})
    fig.savefig(target.with_suffix(".svg"), metadata={"Title": title, "Date": None})
    fig.savefig(target.with_suffix(".png"), dpi=200)


def render(output_directory):
    output_directory.mkdir(parents=True, exist_ok=True)
    data = read_aggregates()

    gallery_width, gallery_height = 7.72, 9.25
    gallery = plt.figure(figsize=(gallery_width, gallery_height))
    left_margin = (gallery_width - CALENDAR_WIDTH) / 2
    top_margin = 0.14
    calendar_bottom = gallery_height - top_margin - CALENDAR_HEIGHT
    draw_timeline(gallery, [left_margin / gallery_width, calendar_bottom / gallery_height,
                            CALENDAR_WIDTH / gallery_width, CALENDAR_HEIGHT / gallery_height])
    grid = gallery.add_gridspec(
        3, 2, left=left_margin / gallery_width, right=1 - left_margin / gallery_width,
        top=(calendar_bottom - 0.15) / gallery_height, bottom=0.02,
        wspace=0.12, hspace=0.11)
    axes = [gallery.add_subplot(cell) for cell in grid]
    for i, (ax, heading) in enumerate(zip(axes, PANEL_HEADINGS)):
        panels.heading(ax, *heading, observed=(i < 3))
    a2, b, c, d, e, f = axes
    panels.draw_concentration(a2, data)
    panels.draw_text(b, data)
    panels.draw_network(c, data)
    panels.draw_prediction(d)
    panels.draw_did(e, data)
    panels.draw_rl(f)
    save_views(gallery, output_directory, "fig_reuse_gallery",
               "Six research uses of the three-platform token launch dataset")
    plt.close(gallery)

    calendar = plt.figure(figsize=(CALENDAR_WIDTH + .32, CALENDAR_HEIGHT + .16))
    draw_timeline(calendar, [.16 / (CALENDAR_WIDTH + .32), .08 / (CALENDAR_HEIGHT + .16),
                             CALENDAR_WIDTH / (CALENDAR_WIDTH + .32), CALENDAR_HEIGHT / (CALENDAR_HEIGHT + .16)])
    save_views(calendar, output_directory, "event_calendar",
               "Event and observation calendar for the October 2026 demonstration cohort")
    plt.close(calendar)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=Path.cwd(),
                        help="Destination directory for PDF, editable SVG, and PNG views.")
    render(parser.parse_args().out_dir)
