"""Shared print geometry, typography and explanatory marks for the figure set."""
import base64
import csv
import json
import math
from pathlib import Path
from xml.etree import ElementTree as ET
import pymupdf as pdf
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from board import layout, export, decoded_model

BASE = Path(__file__).resolve().parent
SOURCE = BASE / "inputs"
INK, TEXT, SUB = "#152D48", "#263F58", "#475F75"
GRID, HAIR, SOFT = "#D1DDE6", "#A8BCCB", "#EFF4F7"
TEAL, BLUE, PLUM, AMBER, CORAL = "#00837C", "#2B60C1", "#7551C2", "#CE7216", "#CA4F47"
WHITE = "#FFFFFF"
CHAIN = [("Pump.fun", "Solana", TEAL, "circle"), ("Clanker", "Base", PLUM, "square"),
         ("Four.meme", "BSC", AMBER, "triangle")]
PLATFORMS = ["pump.fun","clanker","four.meme"]
FULL, HALF, GAP = 468, 226, 16
for family, style in [("Sans", "Regular"), ("SansBold", "Bold")]:
    pdfmetrics.registerFont(TTFont(family, str(BASE/"fonts"/f"LiberationSans-{style}.ttf")))


def data(name):
    return json.loads((SOURCE/name).read_text())


def records(filename):
    with (SOURCE/filename).open(newline="", encoding="utf8") as f:
        return list(csv.DictReader(f))


def mix(color, ratio, bg=WHITE):
    def rgb(s):
        return [int(s[i:i+2],16) for i in (1,3,5)]
    return "#" + "".join(f"{round(a*ratio+b*(1-ratio)):02X}" for a,b in zip(rgb(color),rgb(bg)))


def font(bold=False):
    return "SansBold" if bold else "Sans"


def tw(s, size, bold=False):
    return pdfmetrics.stringWidth(str(s),font(bold),size)


class Panel:
    """Coordinates in final-size PDF points, measured from the upper left."""
    def __init__(self, out, name, width, height):
        self.name, self.w, self.h = name, width, height
        self.dest = out/"panels"/(name+".pdf")
        self.dest.parent.mkdir(exist_ok=True,parents=True)
        self.c = Canvas(str(self.dest),pagesize=(width,height),invariant=1,pageCompression=1)
        self.c.setTitle(name)
        self.c.setAuthor("Web3AI4IO")
        self.c.setLineJoin(1)
        self.c.setLineCap(1)
        self.box(0,0,width,height,WHITE)

    def finish(self):
        self.c.showPage()
        self.c.save()
        vector_svg(self.dest)

    def txt(self,x,y,s,size=8,color=TEXT,bold=False,align="left",limit=None):
        width = tw(s,size,bold)
        left = x - {"left":0,"right":width,"center":width/2}[align]
        if left < -.25 or left+width>self.w+.25 or y>self.h+.1 or (limit and width > limit+.1):
            raise ValueError(f"{self.name}: bounds for '{s}' at {left:.1f}, {y}: width {width:.1f} / {limit}")
        self.c.setFont(font(bold),size)
        self.c.setFillColor(HexColor(color))
        self.c.drawString(left,self.h-y,str(s))

    def lines(self,x,y,strings,size=8,color=TEXT,bold=False,leading=10,align="left",limit=None):
        for k,s in enumerate(strings):
            self.txt(x,y+leading*k,s,size,color,bold,align,limit)

    def paint(self,fill,stroke,lw):
        if fill:
            self.c.setFillColor(HexColor(fill))
        if stroke:
            self.c.setStrokeColor(HexColor(stroke))
            self.c.setLineWidth(lw)

    def box(self,x,y,w,h,fill,stroke=None,lw=.7,r=0):
        self.paint(fill,stroke,lw)
        self.c.roundRect(x,self.h-y-h,w,h,r,fill=int(bool(fill)),stroke=int(bool(stroke)))

    def line(self,pts,color=GRID,lw=.65,dash=None):
        self.paint(None,color,lw)
        path = self.c.beginPath()
        path.moveTo(pts[0][0],self.h-pts[0][1])
        for x,y in pts[1:]:
            path.lineTo(x,self.h-y)
        if dash:
            self.c.setDash(dash)
        self.c.drawPath(path)
        self.c.setDash([])

    def rule(self,y,x=0,end=None,color=GRID,lw=.65):
        self.line([(x,y),(self.w if end is None else end,y)],color,lw)

    def poly(self,points,fill,stroke=None,lw=.7):
        self.paint(fill,stroke,lw)
        path=self.c.beginPath()
        path.moveTo(points[0][0],self.h-points[0][1])
        for x,y in points[1:]:
            path.lineTo(x,self.h-y)
        path.close()
        self.c.drawPath(path,stroke=int(bool(stroke)),fill=int(bool(fill)))

    def dot(self,x,y,r,fill,stroke=None,lw=.7):
        self.paint(fill,stroke,lw)
        self.c.circle(x,self.h-y,r,stroke=int(bool(stroke)),fill=int(bool(fill)))

    def point(self,x,y,shape,color,r=2.35,open_mark=False,lw=1):
        face=WHITE if open_mark else color
        edge=color if open_mark else None
        if shape=="circle":
            self.dot(x,y,r,face,edge,lw)
        elif shape=="square":
            self.box(x-r*.9,y-r*.9,r*1.8,r*1.8,face,edge,lw)
        elif shape=="triangle":
            self.poly([(x,y-1.18*r),(x+1.07*r,y+.85*r),(x-1.07*r,y+.85*r)],face,edge,lw)
        elif shape=="diamond":
            self.poly([(x-r,y),(x,y-r),(x+r,y),(x,y+r)],face,edge,lw)

    def tip(self,x,y,theta,col,length=4.3):
        a,b=math.cos(theta)*length,math.sin(theta)*length
        self.poly([(x,y),(x-a-.47*b,y-b+.47*a),(x-.8*a,y-.8*b),(x-a+.47*b,y-b-.47*a)],col)

    def arrow(self,pts,col=INK,lw=1.1,length=4.3):
        x,y=pts[-1]
        a,b=pts[-2]
        angle=math.atan2(y-b,x-a)
        self.line(pts[:-1]+[(x-.65*length*math.cos(angle),y-.65*length*math.sin(angle))],col,lw)
        self.tip(x,y,angle,col,length)

    def curve(self,p,col=SUB,lw=.9):
        x0,y0,x1,y1,x2,y2,x3,y3=p
        self.paint(None,col,lw)
        self.c.bezier(x0,self.h-y0,x1,self.h-y1,x2,self.h-y2,x3,self.h-y3)

    def band(self,left,right,ly,ry,width,fill):
        k=(right-left)*.42
        self.paint(fill,None,0)
        p=self.c.beginPath()
        p.moveTo(left,self.h-ly)
        p.curveTo(left+k,self.h-ly,right-k,self.h-ry,right,self.h-ry)
        p.lineTo(right,self.h-ry-width)
        p.curveTo(right-k,self.h-ry-width,left+k,self.h-ly-width,left,self.h-ly-width)
        p.close()
        self.c.drawPath(p,stroke=0,fill=1)

    def title(self,letter,title,note="",note_color=SUB):
        self.rule(.6)
        start=17 if len(letter)>1 else 12
        notesize=7.9 if self.name.startswith(('5','A1c','A1d')) else 7.5
        cap=self.w-start-(tw(note,notesize,True)+7 if note else 0)
        self.txt(0,13.4,letter,11.2,INK,True)
        self.txt(start,13.4,title,10.2,INK,True,limit=cap)
        if note:
            self.txt(self.w-(.6 if notesize>7.5 else 0),13,note,notesize,note_color,True,"right")

    def marker_label(self,x,y,label,color,shape,sz=7.6):
        self.point(x+2.8,y-2.5,shape,color,2.4)
        self.txt(x+8,y,label,sz)

    def semantic(self,role,x,y,size,ink=INK):
        """Small role icons. All paths are drawn in the same 16-point coordinate system."""
        def pos(u,v):
            return x+(u-8)*size/16,y+(v-8)*size/16
        def path(pts):
            self.line([pos(*p) for p in pts],ink,size*.083)
        def circle(u,v,r):
            self.dot(*pos(u,v),r*size/16,None,ink,size*.083)
        if role=="cube":
            path([(8,1),(14,4.6),(14,11.6),(8,15),(2,11.6),(2,4.6),(8,1)])
            path([(2,4.6),(8,8),(14,4.6)])
            path([(8,8),(8,15)])
        if role=="pool":
            path([(1,5),(14,5),(10,1.7)])
            path([(15,11),(2,11),(6,14.3)])
        if role=="money":
            circle(6,6,4.5)
            path([(5,4.7),(6.5,4.7),(6.5,8.1)])
            path([(12,6),(14,8.2),(14.5,11),(13,13.6),(10,14.5),(7.5,13.5)])
        if role=="activity":
            path([(2,13),(2,9)])
            path([(7.5,13),(7.5,5)])
            path([(13,13),(13,1.5)])
        if role=="share":
            circle(8,8,6)
            path([(8,2),(8,8),(13,11)])
        if role=="grid":
            for u in (1.5,9):
                for v in (1.5,9):
                    self.box(*pos(u,v),5.2*size/16,5.2*size/16,ink,r=.5)
        if role=="policy":
            for dy,dx in [(3,5),(8,11),(13,6)]:
                path([(1,dy),(dx-2,dy)])
                path([(dx+2,dy),(15,dy)])
                circle(dx,dy,1.6)
        if role=="market":
            path([(1,14),(15,14)])
            for dx,h in [(3,6),(8,3),(13,8)]:
                path([(dx,h-1.5),(dx,12)])
                self.box(*pos(dx-1.8,h),size*3.6/16,size*3.8/16,ink)


def vector_svg(file):
    with pdf.open(file) as doc:
        if len(doc) != 1 or doc[0].get_images():
            raise ValueError(f"Expected a single vector page: {file}")
        # Use live text for the new gallery. Legacy vector masters keep their original glyphs.
        import re
        fresh=file.stem.startswith(('5a','5b','5c','5d','5e','5f','A1c','A1d','fig_reuse_gallery','fig_inquiry_matrix'))
        svg=doc[0].get_svg_image(text_as_path=not fresh)
        if fresh:
            svg=svg.replace('font-family="LiberationSans"', 'font-family="Liberation Sans, Arial, sans-serif"')
            # All new child panels already sit inside their own artboards. No crop is needed.
            if file.stem in ('fig_reuse_gallery','fig_inquiry_matrix'):
                svg=re.sub(r'<clipPath [^>]*>.*?</clipPath>', '',svg,flags=re.S)
                svg=re.sub(r' clip-path="url\(#clip_\d+\)"', '',svg)
        titles={'fig_reuse_gallery':'Five modes of inquiry into market formation','fig_inquiry_matrix':'Five disciplines and five modes of inquiry with weekly address statistics','5a3-1':'Pump.fun address by date network','5a3-2':'Clanker address by date network','5a3-3':'Four.meme address by date network'}
        title=titles.get(file.stem,'Web3AI4IO '+file.stem.replace('_',' '))
        svg=svg.replace('>', '><title>'+title+'</title>',1)
        file.with_suffix(".svg").write_text(svg,encoding="utf8")


def place(out,stem,parts):
    entries=[]
    for name,x,y in parts:
        with pdf.open(out/"panels"/(name+".pdf")) as doc:
            w,h=doc[0].rect.width,doc[0].rect.height
        entries.append((name,x,y,w,h))
    height=max(y+h for _,x,y,w,h in entries)
    (out/"layouts").mkdir(exist_ok=True)
    (out/"plates").mkdir(exist_ok=True)
    board=out/"layouts"/(stem+".drawio")
    layout(out/"panels",(FULL,height),entries,board)
    model=decoded_model(board)
    objects=model.findall("root/object")
    assert len(objects)==len(parts)
    for o in objects:
        name=o.get("panel")
        svg=o.find("mxCell").get("style").split("image=data:image/svg+xml,")[1].split(";")[0]
        assert base64.b64decode(svg)==(out/"panels"/(name+".svg")).read_bytes()
    for i,(name,x,y,w,h) in enumerate(entries):
        assert min(x,y)>=0 and x+w<=FULL+.01
        for label,u,v,a,b in entries[:i]:
            assert x+w<=u or u+a<=x or y+h<=v or v+b<=y,(name,label)
    dest=out/"plates"/(stem+".pdf")
    export(board,out/"panels",dest)
    vector_svg(dest)
    print(stem,len(parts),"panels",height,"pt")
