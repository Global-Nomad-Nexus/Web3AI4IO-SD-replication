"""Draw the measured and prospective panels of the Usage Notes gallery."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from matplotlib.path import Path as Curve
from matplotlib.patches import PathPatch

INK = "#143c40"
TEAL = "#126f69"
GRAY = "#47565b"
RUST = "#93502e"
LIGHT = "#d1dedc"
PALE = "#edf5f3"
CREAM = "#f8f2ec"
matplotlib.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8,
                            "pdf.fonttype": 42, "svg.fonttype": "none",
                            "svg.hashsalt": "web3ai4io-reuse-gallery-v1",
                            "text.color": INK, "axes.labelcolor": INK})


def label(ax, x, y, content, **kw):
    options = dict(ha="left", va="center", fontsize=8.0, linespacing=1.22)
    options.update(kw)
    return ax.text(x, y, content, **options)


def heading(ax, key, method, subject, observed):
    color = TEAL if observed else RUST
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")
    ax.plot([0, 1], [.995, .995], color=color, lw=1.05)
    label(ax, 0, .925, key, fontsize=11, fontweight="bold", color=color)
    label(ax, .082, .925, method, fontsize=8.6, fontweight="bold", color=color)
    label(ax, 1, .925, "DATA" if observed else "DESIGN",
          fontsize=7.35, fontweight="bold", ha="right", color=color)
    label(ax, 0, .80, subject, fontsize=10, fontweight="semibold")


def hhi(counts):
    return sum((v / sum(counts)) ** 2 for v in counts)


def draw_concentration(ax, data):
    days = data["daily_creations"]
    series = [hhi(list(x.values())) for x in days.values()]
    totals = [sum(x[p] for x in days.values()) for p in next(iter(days.values()))]
    pooled = hhi(totals)
    inset = ax.inset_axes([.16, .245, .80, .405])
    inset.plot(range(8, 15), series, "-o", lw=1.5, ms=3.1, color=TEAL)
    inset.axhline(pooled, color=GRAY, ls="--", lw=1)
    inset.set(xlim=(7.8, 14.2), ylim=(.76, .86), xticks=[8, 10, 12, 14],
              yticks=[.76, .81, .86])
    inset.tick_params(length=2.5, width=.6, pad=2, colors=GRAY, labelsize=7.8)
    inset.spines[["top", "right"]].set_visible(False)
    for side in ["bottom", "left"]:
        inset.spines[side].set_color(LIGHT)
    label(ax, .045, .702, "Issuance HHI", fontsize=7.7, color=GRAY)
    label(ax, .57, .135, "October 2026 (UTC)", ha="center", fontsize=8)
    label(ax, 0, .034, f"Seven-day HHI = {pooled:.3f} (dashed), N = {sum(totals):,}.", fontsize=7.8)


def draw_text(ax, data):
    items = list(data["fee_mentions"].items())
    for i, (name, counts) in enumerate(items):
        y = .584 - i * .137
        mentions, total = counts["mentions"], counts["statements"]
        label(ax, .005, y, name, fontsize=8.0)
        left, width = .37, .39
        ax.plot([left, left + width], [y, y], color=LIGHT, lw=4, solid_capstyle="butt")
        ax.plot([left, left + width * mentions / total], [y, y],
                color=TEAL, lw=4, solid_capstyle="butt")
        label(ax, .995, y, f"{mentions} / {total}", ha="right", fontsize=8.05)
    label(ax, .005, .145, 'Matched words: “fee” or “fees”.', fontsize=7.8)
    label(ax, 0, .034, "Counts are archived rule statements.", fontsize=7.8)


def draw_network(ax, data):
    net = data["contextual_mappings"]
    left = {"Chain": .56, "Platform": .39, "Shared economy": .22}
    right = {"Solana": .56, "Base": .39, "BNB Smart Chain": .22}
    left_names = {"Chain": "Chain", "Platform": "Platform", "Shared economy": "Shared"}
    right_names = {"Solana": "Solana", "Base": "Base", "BNB Smart Chain": "BSC"}
    for kind, y0 in left.items():
        color = TEAL if kind == "Shared economy" else "#657d83"
        for chain, n in net[kind]["applicable"].items():
            if n:
                y1 = right[chain]
                path = Curve([(.405, y0), (.49, y0), (.555, y1), (.64, y1)],
                             [Curve.MOVETO, Curve.CURVE4, Curve.CURVE4, Curve.CURVE4])
                ax.add_patch(PathPatch(path, fill=False, color=color, lw=.7+.14*n, alpha=.72))
    for kind, y in left.items():
        label(ax, .006, y, f"{left_names[kind]} ({net[kind]['mappings']})")
        ax.plot(.405, y, "o", ms=3.7, color=TEAL if kind == "Shared economy" else GRAY)
    for chain, y in right.items():
        n = sum(row["applicable"][chain] for row in net.values())
        ax.plot(.64, y, "o", ms=3.8, color=INK)
        label(ax, .687, y, f"{right_names[chain]} ({n})")
    label(ax, 0, .70, "Mapping scope", fontsize=7.7, color=GRAY)
    label(ax, .62, .70, "Applicable chain", fontsize=7.7, color=GRAY)
    label(ax, 0, .034, "28 mappings yield 38 chain memberships.", fontsize=7.8)


def arrow(ax, start, end, color=GRAY, style="-|>", **kwargs):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle=style, color=color,
                                 linewidth=.95, mutation_scale=9,
                                 shrinkA=0, shrinkB=0, **kwargs))


def draw_prediction(ax):
    label(ax, 0, .63, "At creation", fontweight="bold")
    label(ax, .58, .63, "Mature label", fontweight="bold")
    ax.plot([.05, .93], [.406, .406], lw=1.1, color=GRAY)
    for x, tick in [(.075, "0"), (.69, "29"), (.935, "30")]:
        ax.plot([x, x], [.375, .44], lw=1, color=GRAY)
        label(ax, x, .31, tick, ha="center")
    ax.plot([.69, .935], [.406, .406], lw=4, color=RUST, solid_capstyle="butt")
    label(ax, 0, .516, "Freeze features", fontsize=7.9)
    label(ax, .59, .516, "Any swap?", fontsize=7.9)
    label(ax, .5, .185, "Token age in days (schematic)", ha="center", fontsize=7.8, color=GRAY)
    label(ax, 0, .034, "Needs pool links, swaps and coverage.", fontsize=7.8)


def draw_did(ax, data):
    date = data["event_example"]["date"][5:]
    month, day = map(int, date.split("-"))
    if month != 10:
        raise ValueError("Unexpected month for the illustrative event")
    label(ax, 0, .665, f"Base bridge notice · {day} Oct · see A1", fontsize=7.9, color=GRAY)
    columns = [(.47, "Before"), (.76, "After")]
    for x, title in columns:
        label(ax, x, .545, title, ha="center", fontweight="semibold")
    for y, group, marker in [(.396, "Exposed", "E"), (.253, "Comparison", "C")]:
        label(ax, .005, y, group)
        for j, (x, _) in enumerate(columns):
            ax.add_patch(FancyBboxPatch((x-.125, y-.055), .25, .114, boxstyle="square,pad=.0",
                                        facecolor=CREAM, edgecolor="none"))
            label(ax, x, y, rf"$\bar y_{{{marker},{j}}}$", ha="center", fontsize=8.8)
    label(ax, 0, .034, "DiD = (after − before) exposed − (after − before) comparison.", fontsize=6.65)


def draw_rl(ax):
    for x, name in [(.022, "Fee policy"), (.613, "Market")]:
        ax.add_patch(FancyBboxPatch((x, .342), .34, .175,
                                    boxstyle="round,pad=.013,rounding_size=.022",
                                    fc=CREAM, ec=RUST, lw=.85))
        label(ax, x+.17, .428, name, ha="center", fontsize=8.4, fontweight="bold")
    ax.plot([.192, .192, .787], [.533, .627, .627], lw=.95, color=GRAY)
    arrow(ax, (.787, .627), (.787, .531))
    label(ax, .48, .691, "Permitted fee action", ha="center", fontsize=7.75)
    ax.plot([.787, .787, .192], [.324, .216, .216], color=GRAY, lw=.95)
    arrow(ax, (.192, .216), (.192, .322))
    label(ax, .49, .144, "Next state and reward (negative cost)", ha="center", fontsize=7.65)
    label(ax, 0, .034, "Needs logged actions or a validated simulator.", fontsize=7.8)
