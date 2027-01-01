"""Original vector marks for the gallery. Shapes encode sources and research tasks."""
from matplotlib.patches import Circle, FancyArrowPatch, Polygon, Rectangle


def draw_icon(ax, box, kind, front, accent):
    """Draw in a square screen-space inset so circles remain circular."""
    icon = ax.inset_axes(box)
    icon.set(xlim=(0,1),ylim=(0,1),aspect="equal")
    icon.axis("off")
    line = dict(color=front,lw=1.05,solid_capstyle="round")
    if kind in {"A1","A2"}:
        # Stacked observation layers. The skew belongs only to the source symbol.
        for y,face in [(0.10,accent),(.30,front),(.48,"white")]:
            icon.add_patch(Polygon([(.04,y+.22),(.49,y+.42),(.97,y+.21),(.51,y)],
                                   facecolor=face,edgecolor=front,lw=.75))
    elif kind=="B":
        icon.add_patch(Polygon([(.2,.06),(.91,.18),(.91,.81),(.20,.71)],
                               fc=accent,ec=front,lw=.75))
        icon.add_patch(Polygon([(.06,.18),(.77,.29),(.77,.91),(.06,.80)],
                               fc="white",ec=front,lw=.85))
        for y,w in [(.59,.46),(.43,.36)]:
            icon.plot([.18,.18+w],[y,y+.06],**line)
    elif kind=="C":
        for y in [.22,.76]:
            icon.plot([.20,.54,.80],[.50,.50,y],**line)
            icon.add_patch(Circle((.82,y),.095,fc=accent,ec=front,lw=.85))
        icon.add_patch(Circle((.17,.50),.11,fc=front,ec=front,lw=.8))
    elif kind=="D":
        for r,color in [(.35,accent),(.21,"white"),(.07,front)]:
            icon.add_patch(Circle((.45,.48),r,fc=color,ec=front,lw=.75))
        icon.add_patch(FancyArrowPatch((.95,.91),(.47,.49),arrowstyle="-|>",color=front,
                                       mutation_scale=5,lw=.9,shrinkA=0,shrinkB=0))
    elif kind=="E":
        icon.plot([.08,.38,.92],[.30,.46,.79],**line)
        icon.plot([.08,.38,.92],[.16,.32,.42],**line)
        icon.plot([.38,.92],[.46,.56],ls="--",lw=.65,color=front)
        for xy in [(.92,.79),(.92,.42)]:
            icon.add_patch(Circle(xy,.065,fc=accent,ec=front,lw=.65))
    elif kind=="F":
        for a,b in [((.17,.61),(.8,.61)),((.83,.35),(.2,.35))]:
            icon.add_patch(FancyArrowPatch(a,b,arrowstyle="-|>",mutation_scale=6,lw=1,
                                           color=front,connectionstyle="arc3,rad=-.35"))
        for x in [.09,.76]:
            icon.add_patch(Rectangle((x,.40),.16,.18,fc=accent,ec=front,lw=.65))
    return icon
