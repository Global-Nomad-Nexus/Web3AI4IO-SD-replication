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
CALENDAR_WIDTH = 6.50
CALENDAR_HEIGHT = 1.52
PANEL_WIDTH = 3.13
PANEL_HEIGHT = 1.68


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
    fixture = json.loads((SOURCE / "illustrative_examples.json").read_text(encoding="utf8"))
    drawings = {
        "A1": draw_timeline,
        "A2": lambda ax: panels.concentration(ax, data),
        "B": lambda ax: panels.fee_language(ax, data),
        "C": lambda ax: panels.context_sankey(ax, data),
        "D": lambda ax: panels.prediction(ax, fixture),
        "E": lambda ax: panels.did(ax, fixture),
        "F": panels.rl_feedback,
    }
    directory=output_directory / "panels"
    directory.mkdir(exist_ok=True)
    for name, draw in drawings.items():
        size=(CALENDAR_WIDTH,CALENDAR_HEIGHT) if name=="A1" else (PANEL_WIDTH,PANEL_HEIGHT)
        frame=plt.figure(figsize=size)
        draw(frame.add_axes([.015,.044,.97,.944]))
        save_views(frame,directory,name,name+" · Launch research gallery")
        if name=="A1":
            save_views(frame,output_directory,"event_calendar","Event and information calendar")
        plt.close(frame)
    # Independent proof of the composition. The publication plate is exported
    # from the editable diagrams.net page with these same seven SVG panels.
    w, h=6.64,7.22
    full=plt.figure(figsize=(w,h))
    margins=[.075,.07]; x0,y0=margins
    def add(name,x,top,width,height):
        a=full.add_axes([(x+.015*width)/w,(h-top-height+.044*height)/h,.97*width/w,.944*height/h])
        drawings[name](a)
    add("A1",x0,y0,CALENDAR_WIDTH,CALENDAR_HEIGHT)
    for i,n in enumerate(["A2","B","C","D","E","F"]):
        add(n,x0+(i%2)*(PANEL_WIDTH+.24),1.72+(i//2)*1.81,PANEL_WIDTH,PANEL_HEIGHT)
    save_views(full,output_directory,"gallery_proof","Six research uses of the launch data")
    plt.close(full)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=Path.cwd(),
                        help="Destination directory for PDF, editable SVG, and PNG views.")
    render(parser.parse_args().out_dir)
