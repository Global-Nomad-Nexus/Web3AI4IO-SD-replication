"""Draw the descriptive event calendar from the bundled, source-labelled intervals."""
import csv
from datetime import datetime, timedelta
from pathlib import Path

from matplotlib.patches import Rectangle

INK = "#183b3e"
MUTED = "#455e61"
GREEN = "#147166"
RUST = "#914825"
BLUE = "#28578b"
GRID = "#d3dfdc"
TINT = "#e8f4ef"
WHITE = "#ffffff"


def utc(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def draw_timeline(fig, bounds):
    with Path(__file__).with_name("calendar_inputs.csv").open(encoding="utf-8") as f:
        rows = {r["id"]: r for r in csv.DictReader(f)}
    with Path(__file__).with_name("event_panel_summary.csv").open(encoding="utf-8") as f:
        platform_counts = list(csv.DictReader(f))
    launches = sum(int(row[col]) for row in platform_counts
                   for col in ("before_24h", "from_notice_minute_24h"))
    ax = fig.add_axes(bounds)
    ax.set(xlim=(0, 800), ylim=(340, 0))
    ax.axis("off")

    def txt(x, y, s, size=7.5, color=INK, weight="normal", ha="left"):
        return ax.text(x, y, s, fontsize=size, color=color, weight=weight,
                       ha=ha, va="center", clip_on=False)

    def line(x1, x2, y1, y2, color, w=0.6, style="-", z=2):
        ax.plot([x1, x2], [y1, y2], color=color, lw=w, ls=style,
                solid_capstyle="butt", zorder=z)

    def scale(t, start, end, left, right):
        return left + (right-left) * (t-start) / (end-start)

    def interval(row):
        return utc(row["start_utc"]), utc(row["end_exclusive_utc"])

    start, end = interval(rows["daily_crypto"])
    cohort_start, cohort_end = interval(rows["cohort"])
    def overview(t):
        return scale(t, start, end, 263, 652)
    def zoom(t):
        return scale(t, cohort_start, cohort_end, 18, 781)

    line(0, 800, 1, 1, GREEN, 1.3)
    txt(0, 15, "A1", 11.2, GREEN, "bold")
    txt(36, 15, "Measurement · observation calendar", 8.7, GREEN, "bold")
    txt(800, 15, "OBSERVED  /  UTC", 7.4, GREEN, "bold", "right")
    txt(0, 38, "What information was public when a token launched?", 12, INK, "bold")
    txt(0, 61, "Selected observation windows", 8.0, INK, "semibold")
    for d, title in [("2026-09-01","1 Sep"),("2026-09-15","15 Sep"),("2026-10-01","1 Oct"),
                     ("2026-10-15","15 Oct"),("2026-10-28","28 Oct")]:
        x=overview(utc(d+"T00:00Z"))
        line(x,x,72,166,GRID,.55)
        txt(x,61,title,7,MUTED,ha="center")
    txt(694,61,"Inclusive dates",7,MUTED)
    x0,x1=overview(cohort_start),overview(cohort_end)
    ax.add_patch(Rectangle((x0,73),x1-x0,95,facecolor=TINT,edgecolor="none",zorder=0))
    row_ids = ["daily_crypto","sol_market","evm_market","base_news","other_news","cohort"]
    for i,key in enumerate(row_ids):
        row=rows[key]; y=79+16.2*i
        first,last=interval(row)
        x0,x1=overview(first),overview(last)
        color=GREEN if key=="cohort" else ("#637d87" if "news" in key else "#53716c")
        txt(0,y,row["label"],7.5,INK,"bold" if key=="cohort" else "normal")
        if "news" in key:
            line(x0,x1,y,y,color,1.3,(0,(1.4,1.3)))
            for x in (x0,x1): line(x,x,y-2.4,y+2.4,color,.8)
        else:
            line(x0,x1,y,y,color,4.2 if key=="cohort" else 2.7)
        txt(694,y,row["display_range"],7.3,color,"bold" if key=="cohort" else "normal")
    txt(0,178,"Rule coverage follows document versions. Macroeconomic histories extend beyond the launch dates.",7.25,MUTED)
    line(0,800,192,192,GRID,.7)
    txt(0,207,"Launch week in detail",9,INK,"bold")
    txt(799,207,"8–14 October 2026 · three platforms",7.6,MUTED,ha="right")
    win_start,win_end=interval(rows["panel"])
    ax.add_patch(Rectangle((zoom(cohort_start),261),zoom(cohort_end)-zoom(cohort_start),12,
                           facecolor=TINT,edgecolor="none",zorder=0))
    ax.add_patch(Rectangle((zoom(win_start),261),zoom(win_end)-zoom(win_start),12,
                           facecolor="#b5d9cc",edgecolor=GREEN,lw=.75,zorder=1))
    for key,color,marker in [("bridge",RUST,"D"),("cpi",BLUE,"o")]:
        r=rows[key]; x=zoom(utc(r["start_utc"]))
        ha="right" if key=="cpi" else "center"
        xlab=x+12 if key=="cpi" else x
        txt(xlab,227,r["label"],8.3,color,"bold",ha)
        txt(xlab,241,r["display_range"],7.2,color,ha=ha)
        line(x,x,247,267,color,.9)
        ax.plot(x,267,marker,ms=4.5,color=color,zorder=5)
    for i in range(8):
        t=cohort_start+timedelta(days=i);x=zoom(t)
        line(x,x,274,278,MUTED,.6)
        txt(x,287,f"{t.day} Oct",7,MUTED,ha="center")
    ax.add_patch(Rectangle((0,306),13,7,facecolor="#b5d9cc",edgecolor=GREEN,lw=.65))
    txt(20,309,"48-hour issuance panel",7.8,GREEN,"bold")
    txt(196,309,"8 Oct 13:48 – 10 Oct 13:48 UTC",7.6)
    cells = len(platform_counts) * int((win_end - win_start).total_seconds() // 60)
    txt(800,309,f"{cells:,} platform-minutes · {launches:,} launches",7.5,INK,"semibold","right")
    txt(0,329,"The inflation index refers to September. Its first release became public on 14 October.",7.15,MUTED)
    return ax
