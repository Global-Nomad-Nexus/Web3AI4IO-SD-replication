"""UTC calendar for the common launch cohort and the two public releases."""
import csv
from datetime import datetime, timedelta
from pathlib import Path
from matplotlib.patches import Rectangle
from panels import BLUE, CORAL, GRID, INK, MUTED, TEAL, PLUM, PALE, label
from symbols import draw_icon

def utc(value):
    return datetime.fromisoformat(value.replace("Z","+00:00"))

def draw_timeline(ax):
    with Path(__file__).with_name("calendar_inputs.csv").open(encoding="utf8",newline="") as f:
        sources={r["id"]:r for r in csv.DictReader(f)}
    with Path(__file__).with_name("event_panel_summary.csv").open(encoding="utf8",newline="") as f:
        counts=list(csv.DictReader(f))
    records=sum(int(r[k]) for r in counts for k in ["before_24h","from_notice_minute_24h"])
    ax.set(xlim=(0,1),ylim=(0,1));ax.axis("off")
    ax.plot([0,1],[.99,.99],color=GRID,lw=.7)
    label(ax,0,.905,"A1",11.3,INK,"bold")
    label(ax,.055,.906,"Measurement · information time",7.4,BLUE,"bold")
    label(ax,.956,.907,"FROZEN + PLANNED",5.95,BLUE,"bold",ha="right")
    draw_icon(ax,[.966,.849,.033,.13],"A1",BLUE,"#59BDD3")
    label(ax,0,.768,"What was public when a token launched?",10.0,INK,"bold")
    ax.plot([.516,.516],[.139,.655],color=GRID,lw=.7)
    label(ax,0,.62,"Selected source windows",7.4,INK,"bold")
    label(ax,.545,.62,"8–14 October 2026 · UTC",7.4,INK,"bold")
    target=sources["planned_ecosystem"]
    if target["kind"]!="planned_target" or target["evidence_class"]!="planned" or target["start_utc"]:
        raise ValueError("Follow-up cutoff must be a proposed endpoint without claimed observed coverage")
    start=utc(sources["daily_crypto"]["start_utc"])
    end=utc(target["end_exclusive_utc"])
    def scale(v,start,end,left,right):
        return left+(right-left)*(v-start)/(end-start)
    def small_x(s): return scale(utc(s),start,end,.230,.485)
    cohort=sources["cohort"]
    a,b=small_x(cohort["start_utc"]),small_x(cohort["end_exclusive_utc"])
    ax.add_patch(Rectangle((a,.222),b-a,.335,fc=PALE,ec="none"))
    rows=[("daily_crypto","Crypto  ·  1 Sep–27 Oct"),("sol_market","SOL  ·  1–24 Oct"),
          ("evm_market","ETH / BNB  ·  1–21 Oct"),("base_news","Base news  ·  1–21 Oct"),
          ("other_news","Other news  ·  5–17 Oct"),("cohort","Registry  ·  8–14 Oct")]
    for i,(key,name) in enumerate(rows):
        y=.530-i*.056; r=sources[key]
        a,b=small_x(r["start_utc"]),small_x(r["end_exclusive_utc"])
        label(ax,0,y,name,5.85,INK,"bold" if key=="cohort" else "normal")
        color=TEAL if key=="cohort" else (PLUM if "news" in key else BLUE)
        ax.plot([a,b],[y,y],color=color,lw=3.2 if key=="cohort" else 1.7,
                ls=(0,(1.2,1.2)) if "news" in key else "-",solid_capstyle="round")
    label(ax,0,.169,"Proposed follow-up",5.85,PLUM,"bold")
    # The short dashed leader distinguishes the horizon symbol from an observed interval.
    # Each source must resume at its own first uncovered date.
    cutoff_x=small_x(target["end_exclusive_utc"])
    ax.plot([cutoff_x-.032,cutoff_x],[.169,.169],color=PLUM,ls=(0,(2,1.4)),lw=1)
    ax.plot(cutoff_x,.169,"o",ms=3.7,mec=PLUM,mew=.8,mfc="white")
    label(ax,.230,.095,"Sep",5.55,MUTED,ha="center")
    label(ax,small_x("2026-10-01T00:00Z"),.095,"Oct",5.55,MUTED,ha="center")
    label(ax,small_x("2026-11-01T00:00Z"),.095,"Nov",5.55,MUTED,ha="center")
    label(ax,cutoff_x,.095,"31 Dec 2026",5.7,PLUM,"semibold",ha="right")
    first,last=utc(cohort["start_utc"]),utc(cohort["end_exclusive_utc"])
    def zx(t): return scale(t,first,last,.555,.989)
    ax.plot([.555,.989],[.32,.32],color=GRID,lw=1)
    for i in range(8):
        t=first+timedelta(days=i); x=zx(t)
        ax.plot([x,x],[.295,.345],color=MUTED,lw=.55)
        label(ax,x,.237,str(t.day),5.9,MUTED,ha="center")
    for key,txt,color,marker,align in [("bridge","Base bridge withdrawals",CORAL,"D","left"),
                                     ("cpi","US inflation release",BLUE,"o","right")]:
        x=zx(utc(sources[key]["start_utc"]))
        ax.plot([x,x],[.32,.40],lw=.8,color=color)
        ax.plot(x,.32,marker=marker,ms=4.3,color=color)
        xpos=.552 if key=="bridge" else 1.
        label(ax,xpos,.494,txt,6.45,color,"bold",ha=align)
        label(ax,xpos,.414,sources[key]["display_range"],5.9,MUTED,ha=align)
    window=sources["panel"]
    p0,p1=utc(window["start_utc"]),utc(window["end_exclusive_utc"])
    ax.plot([zx(p0),zx(p1)],[.156,.156],color=TEAL,lw=2.9,solid_capstyle="butt")
    cells=len(counts)*int((p1-p0).total_seconds()/60)
    label(ax,.545,.072,f"48 h · {cells:,} platform-minutes · {records:,} launches",6.45,TEAL,"semibold")
    label(ax,0,-.012,"Macro series begin in January 2026. Documents retain their own dates. Open circle: proposed ecosystem cutoff.",6.4,MUTED)
    return ax
