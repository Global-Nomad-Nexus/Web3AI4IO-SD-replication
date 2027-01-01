"""Vector drawings for the evidence and teaching panels of the launch gallery."""
import matplotlib as mpl
from matplotlib.path import Path
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, PathPatch, Rectangle
from matplotlib.ticker import PercentFormatter
from symbols import draw_icon

INK = "#19324D"
MUTED = "#4C596C"
GRID = "#D6DCE5"
BLUE = "#3C5488"
SKY = "#59BDD3"
TEAL = "#007F78"
CORAL = "#DB5132"
PLUM = "#7950A8"
PALE = "#E6F5F3"
PINK = "#FCEBE8"
GOLD = "#E6A62B"
BAND = "#F1E4BE"
PLATFORMS = ["Pump.fun", "Clanker", "Four.meme V2"]

mpl.rcParams.update({"font.family":"DejaVu Sans", "font.size":7.3, "axes.labelcolor":INK,
                     "text.color":INK, "xtick.color":MUTED, "ytick.color":MUTED,
                     "pdf.fonttype":42, "svg.fonttype":"none",
                     "svg.hashsalt":"web3ai4io-market-gallery-v2", "savefig.facecolor":"white"})


def label(ax, x, y, words, size=7.3, color=INK, weight="normal", ha="left", **kw):
    return ax.text(x, y, words, fontsize=size, color=color, weight=weight, ha=ha,
                   va="center", linespacing=1.14, **kw)


def panel(ax, letter, method, title, status):
    ax.set(xlim=(0,1), ylim=(0,1))
    ax.axis("off")
    observed = status == "RECORDED"
    color = BLUE if observed else PLUM
    ax.plot([0,1],[.99,.99], color=GRID, lw=.7)
    label(ax,0,.915,letter.lower(),11.3,INK,"bold")
    label(ax,.105,.916,method,7.4,color,"bold")
    label(ax,.918,.916,status,5.95,color,"bold",ha="right")
    draw_icon(ax,[.933,.853,.067,.126],letter,color,SKY if observed else "#F6BFCA")
    label(ax,0,.785,title,9.0,INK,"bold")


def plot_area(ax, box):
    plot = ax.inset_axes(box)
    plot.spines[["top","right"]].set_visible(False)
    for edge in ["left","bottom"]:
        plot.spines[edge].set(color=GRID,linewidth=.6)
    plot.tick_params(length=2,pad=2,width=.55,labelsize=6.5)
    plot.set_axisbelow(True)
    plot.grid(axis="y", color=GRID, lw=.4, alpha=.8)
    return plot


def hhi(counts):
    total = sum(counts)
    return sum((x / total) ** 2 for x in counts)


def concentration(ax, data):
    panel(ax,"A2","Measurement","Where does issuance concentrate?","RECORDED")
    daily = data["daily_creations"]
    pooled = [sum(r[name] for r in daily.values()) for name in PLATFORMS]
    index = hhi(pooled)
    plot = plot_area(ax,[.12,.23,.84,.38])
    plot.set(xlim=(7.8,14.2),ylim=(.76,.86),xticks=[8,10,12,14],yticks=[.76,.81,.86])
    plot.axhline(index,color=MUTED,lw=1,ls=(0,(3,2)))
    plot.plot(range(8,15), [hhi(r.values()) for r in daily.values()],color=TEAL,
              marker="o",markersize=3.4,linewidth=1.7)
    label(ax,0,.66,"Issuance HHI",6.9,MUTED)
    label(ax,1,.66,f"Pooled {index:.3f}  – –",6.9,MUTED,ha="right")
    label(ax,.54,.105,"Day of October 2026 (UTC)",6.8,MUTED,ha="center")
    label(ax,0,.019,f"{sum(pooled):,} successful launches across three platforms.",6.75)


def fee_language(ax, data):
    panel(ax,"B","Explanation · text","How often do rules mention fees?","RECORDED")
    colors = [TEAL,BLUE,CORAL]
    shapes = ["o","s","D"]
    x0, x1 = .36, .76
    for i, name in enumerate(PLATFORMS):
        info=data["fee_mentions"][name]
        ratio=info["mentions"]/info["statements"]
        y=.576-.146*i
        label(ax,0,y,name,7.0)
        ax.plot([x0,x1],[y,y],color=GRID,lw=2.0,solid_capstyle="round")
        end=x0+(x1-x0)*ratio
        ax.plot([x0,end],[y,y],color=colors[i],lw=3.1,solid_capstyle="round")
        ax.plot(end,y,marker=shapes[i],ms=3.6,color=colors[i])
        label(ax,1,y,f"{info['mentions']} / {info['statements']}",7.1,INK,"semibold",ha="right")
    label(ax,x0,.18,"0%",6.3,MUTED,ha="center")
    label(ax,x1,.18,"100%",6.3,MUTED,ha="center")
    label(ax,0,.062,"Statements containing “fee” or “fees”",6.8)
    label(ax,0,.000,"Denominator: all retained statements for that platform.",6.5,MUTED)


def ribbon(ax,x0,x1,l0,l1,r0,r1,color):
    # Each end uses the same height per chain-membership. No widths are rescaled.
    a=x0+(x1-x0)*.54
    b=x0+(x1-x0)*.46
    coords=[(x0,l0),(a,l0),(b,r0),(x1,r0),(x1,r1),(b,r1),(a,l1),(x0,l1),(x0,l0)]
    code=[Path.MOVETO,Path.CURVE4,Path.CURVE4,Path.CURVE4,Path.LINETO,
          Path.CURVE4,Path.CURVE4,Path.CURVE4,Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(coords,code),facecolor=color,edgecolor="white",
                           lw=.35,alpha=.78,joinstyle="round"))


def context_sankey(ax, data):
    panel(ax,"C","Explanation · network","Which chains share market context?","RECORDED")
    records=data["contextual_mappings"]
    sources=["Chain","Platform","Shared economy"]
    targets=["Solana","Base","BNB Smart Chain"]
    source_total={s:sum(records[s]["applicable"].values()) for s in sources}
    target_total={t:sum(records[s]["applicable"][t] for s in sources) for t in targets}
    n=sum(source_total.values())
    if n!=sum(target_total.values()):
        raise ValueError("Context memberships do not balance")
    unit=.41/n
    gap=.041
    def upper_edges(counts):
        y=.646
        result={}
        for name,v in counts.items():
            result[name]=y
            y-=v*unit+gap
        return result
    left=upper_edges(source_total)
    right=upper_edges(target_total)
    left_ptr=dict(left)
    right_ptr=dict(right)
    flow_colors={"Chain":BLUE,"Platform":CORAL,"Shared economy":TEAL}
    x0,x1=.305,.686
    for s in sources:
        for t in targets:
            weight=records[s]["applicable"][t]
            if not weight:
                continue
            width=weight*unit
            ribbon(ax,x0,x1,left_ptr[s],left_ptr[s]-width,
                   right_ptr[t],right_ptr[t]-width,flow_colors[s])
            left_ptr[s]-=width
            right_ptr[t]-=width
    for pos,top,counts in [(x0,left,source_total),(x1,right,target_total)]:
        for name, count in counts.items():
            height=count*unit
            color=flow_colors.get(name,INK)
            ax.add_patch(Rectangle((pos-.008,top[name]-height),.016,height,
                                   facecolor=color,edgecolor=color,lw=.3))
            if pos==x0:
                lbl={"Shared economy":"Shared","Platform":"Platform","Chain":"Chain"}[name]
                label(ax,pos-.022,top[name]-height/2,f"{lbl}  {count}",6.8,INK,ha="right")
            else:
                lbl={"BNB Smart Chain":"BNB Chain"}.get(name,name)
                label(ax,pos+.024,top[name]-height/2,f"{count}  {lbl}",6.8)
    unique=sum(x["mappings"] for x in records.values())
    label(ax,.295,.699,"Scope",6.6,MUTED,"semibold",ha="right")
    label(ax,.700,.699,"Chain",6.6,MUTED,"semibold")
    label(ax,0,.073,f"{unique} mappings yield {n} chain memberships.",6.8)
    label(ax,0,.005,"The five shared mappings each apply to all three chains.",6.5,MUTED)


def prediction(ax, example):
    panel(ax,"D","Prediction","Can we predict trading at day 30?","SYNTHETIC")
    bins=example["prediction"]["bins"]
    x=[b["forecast"] for b in bins]
    y=[b["active"]/b["total"] for b in bins]
    plot=plot_area(ax,[.18,.24,.76,.37])
    plot.set(xlim=(0,1),ylim=(0,1),xticks=[0,.5,1],yticks=[0,.5,1])
    plot.xaxis.set_major_formatter(PercentFormatter(1,decimals=0))
    plot.yaxis.set_major_formatter(PercentFormatter(1,decimals=0))
    plot.plot([0,1],[0,1],ls=(0,(3,2)),lw=.9,color=MUTED)
    plot.plot(x,y,ls="-",color=PLUM,lw=1.2,marker="o",markersize=3.6)
    label(ax,0,.666,"Share active at day 30",6.9,MUTED)
    label(ax,.99,.666,"– –  Perfect calibration",6.3,MUTED,ha="right")
    label(ax,.55,.114,"Predicted probability at launch",6.8,MUTED,ha="center")
    sample=sum(b["total"] for b in bins)
    label(ax,0,.017,f"{sample} simulated labels in five equally sized bins.",6.7)


def did(ax, example):
    panel(ax,"E","Causal inference · DiD","Did exposed pools change differently?","SYNTHETIC")
    ex=example["did"]
    times=ex["hours"]
    c=ex["comparison"]
    e=ex["exposed"]
    cf=e[-2]+c[-1]-c[-2]
    plot=plot_area(ax,[.13,.33,.68,.27])
    plot.set(xlim=(-3.2,1.32),ylim=(1,10),yticks=[2,5,8],xticks=times)
    plot.set_xticklabels(["−3","−2","−1","+1"])
    plot.axvline(0,color=MUTED,lw=.65,ls=(0,(1,1.5)))
    plot.plot(times,e,color=CORAL,marker="o",lw=1.55,ms=3)
    plot.plot(times,c,color=BLUE,marker="s",lw=1.3,ms=2.9)
    plot.plot(times[-2:], [e[-2],cf],color=CORAL,ls=(0,(2.5,2)),lw=1.15)
    plot.scatter([times[-1]],[cf],facecolor="white",edgecolor=CORAL,s=12,zorder=5,lw=.8)
    plot.annotate("",xy=(1.17,cf),xytext=(1.17,e[-1]),arrowprops=dict(
        arrowstyle="<->",color=INK,lw=.78,shrinkA=0,shrinkB=0,mutation_scale=5))
    label(ax,.82,.538,f"DiD {e[-1]-cf:+d}".replace("-","−"),7.2,INK,"bold")
    label(ax,0,.677,"Trades per pool-hour",6.9,MUTED)
    plot.annotate("Event (0)", xy=(0, 10), xytext=(0, 2), textcoords="offset points", fontsize=6.15, color=MUTED, ha="center", va="bottom", annotation_clip=False)
    label(ax,.48,.201,"Periods around the event",6.7,MUTED,ha="center")
    for x,color,shape,words in [(.015,CORAL,"o","Exposed"),(.34,BLUE,"s","Comparison")]:
        ax.plot(x,.104,marker=shape,ms=3.4,color=color)
        label(ax,x+.035,.104,words,6.5)
    ax.plot([.672,.726],[.104,.104],color=CORAL,lw=1,ls=(0,(2.5,2)))
    label(ax,.74,.104,"Counterfactual",6.4)
    label(ax,0,.014,"Exposure fixed before event. Values are illustrative.",6.6,MUTED)


def rl_feedback(ax):
    panel(ax,"F","Optimisation · RL","How could fees adapt to trading?","DESIGN")
    def box(x,title,subtitle,fill,outline):
        ax.add_patch(FancyBboxPatch((x+.011,.322),.359,.182,boxstyle="round,pad=.011,rounding_size=.018",facecolor=outline,edgecolor="none",alpha=.36))
        ax.add_patch(FancyBboxPatch((x,.337),.359,.182,boxstyle="round,pad=.011,rounding_size=.018",
                                    facecolor=fill,edgecolor=outline,lw=.8))
        label(ax,x+.1795,.454,title,7.8,INK,"bold",ha="center")
        label(ax,x+.1795,.384,subtitle,6.25,MUTED,ha="center")
    box(.045,"Fee policy","Choose a permitted fee",PINK,CORAL)
    box(.597,"Market","Observe orders & depth",PALE,TEAL)
    def path(points, color):
        xs,ys=zip(*points[:-1])
        ax.plot(xs,ys,color=color,lw=.95)
        ax.add_patch(FancyArrowPatch(points[-2],points[-1],arrowstyle="-|>",
                               mutation_scale=7,color=color,lw=.95,shrinkA=0,shrinkB=0))
    path([(.224,.536),(.224,.602),(.777,.602),(.777,.536)],CORAL)
    path([(.777,.322),(.777,.254),(.224,.254),(.224,.322)],TEAL)
    label(ax,.50,.664,"Action: fee schedule",6.9,INK,"semibold",ha="center")
    label(ax,.50,.175,"Next state and reward: negative execution cost",6.7,INK,ha="center")
    label(ax,0,.069,"Benchmark: fixed fee for the same order size.",6.65)
    label(ax,0,.005,"Needs logged actions or a validated simulator.",6.5,MUTED)
