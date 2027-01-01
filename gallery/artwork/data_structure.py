"""Draw the source and linkage diagram for the five-layer Data Descriptor."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

NAVY = "#18364a"
TEAL = "#146760"
GRAY = "#485c66"
RUST = "#94502c"


def card(ax, x, y, w, h, title, detail, face, ink=NAVY):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.008,rounding_size=0.012",
        facecolor=face, edgecolor="none", zorder=2,
    ))
    ax.text(x + 0.011, y + h - 0.026, title,
            va="top", color=ink, fontsize=8.1, weight="bold")
    ax.text(x + 0.011, y + h - 0.096, detail,
            va="top", color=NAVY, fontsize=7.4, linespacing=1.25)


def arrow(ax, xy1, xy2, color=GRAY, style="-"):
    ax.add_patch(FancyArrowPatch(
        xy1, xy2, arrowstyle="-|>", color=color, linewidth=1.25,
        linestyle=style, mutation_scale=8, shrinkA=0, shrinkB=0, zorder=1,
    ))


def draw(output):
    plt.rcParams.update({"pdf.fonttype": 42, "font.family": "DejaVu Sans"})
    fig, ax = plt.subplots(figsize=(7.05, 3.00))
    fig.subplots_adjust(left=0.014, right=0.986, top=0.982, bottom=0.023)
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")
    for x, text in [(0.012, "Native creation evidence"), (0.302, "Launch registry"),
                    (0.603, "Linkage and observational scope")]:
        ax.text(x, 0.965, text, color=GRAY, va="top", fontsize=8.0, weight="bold")
    sources = [
        (0.65, "Pump.fun · Solana", "Committed creation\ninstructions"),
        (0.39, "Clanker · Base", "Factory creation\nevents"),
        (0.13, "Four.meme · BSC", "Token manager\ncreation events"),
    ]
    for y, name, detail in sources:
        card(ax, 0.012, y, 0.210, 0.190, name, detail, "#e9f0f3")
        arrow(ax, (0.231, y + 0.092), (0.286, 0.492))
    card(ax, 0.296, 0.364, 0.215, 0.265, "Launch · Layer 1",
         "Token and event IDs\nChain and platform\nCreation time (UTC)", "#d8eee9", TEAL)
    destinations = [
        (0.660, "Token metadata · direct IDs", "Historical Solana subset; requests,\ncheckpoints and collection states.", TEAL, "-", "#e4f2ee"),
        (0.388, "Prediction markets · reviewed mappings", "Outcome ID and rule scope; validity window\nand pre-creation price bucket.", RUST, "--", "#f7ece4"),
        (0.114, "Ecosystem · researcher-defined joins", "L2 markets / network; L3 news; L4 rules;\nL5 shared macroeconomic series.", GRAY, ":", "#edf0f3"),
    ]
    for y, title, detail, ink, style, face in destinations:
        card(ax, 0.597, y, 0.386, 0.204, title, detail, face, ink)
        arrow(ax, (0.520, 0.490), (0.587, y + 0.102), ink, style)
    ax.text(0.012, 0.030, "Cohort: successful creations, 8–14 October 2026 UTC.",
            va="center", fontsize=7.4, color=GRAY)
    fig.savefig(output, metadata={"CreationDate": None, "ModDate": None, "Title": "Creation evidence and linkage scopes"})
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    draw(parser.parse_args().output)
