"""Re-encode the authors' original illustrative network without simulating new links."""
import math
import re
import hashlib
import pymupdf as pdf
from visual import Panel, place, mix, SOURCE, INK, SUB, TEXT, WHITE, TEAL, PLUM, BLUE, AMBER, HAIR, FULL, HALF


def centres(box):
    return ((box[0]+box[2])/2,(box[1]+box[3])/2)


def artwork():
    source=SOURCE/"address.pdf"
    with pdf.open(source) as doc:
        page=doc[0]
        marks=page.get_drawings()
        # Some exchange curves use a PDF pattern stroke. Read their geometry
        # from the native form alongside the other paths exposed by MuPDF.
        forms={name:doc.xref_stream(index).decode("latin1") for index,name,*_ in page.get_xobjects()}
        extra={}
        for ix,number in [(421,430),(526,488)]:
            for j in range(11 if ix==421 else 7):
                stream=forms["x"+str(number+j)]
                match=re.search(r"([\d.]+ [\d.]+) m ([\d.\s]+) c S",stream)
                extra[ix+j]=[float(n) for n in " ".join(match.groups()).split()]
    assert len(marks)==698 and len(extra)==18
    colours={0:TEAL,19:BLUE,45:PLUM,89:AMBER}
    curves=[]
    for k in range(9,571):
        m=marks[k]
        if m["type"]!="f":
            continue
        if k in extra:
            curve=extra[k]
        else:
            previous=marks[k-1]["items"][0]
            assert previous[0]=="c"
            curve=[v for pt in previous[1:] for v in pt]
        assert len(curve)==8
        head=[tuple(item[1]) for item in m["items"][:4]]
        color=colours[round(m["fill"][0]*100)]
        curves.append((curve,head,color,k>=553,k>=421))
    assert len(curves)==290
    return marks,curves


def network(out):
    p=Panel(out,"3a",FULL,199)
    p.title("a","Payments around a trading pool","Illustrative network")
    for x,col,label in [(1,TEAL,"Purchase"),(77,BLUE,"Sale proceeds"),(165,PLUM,"Wallet transfer"),(254,AMBER,"Fee")]:
        p.arrow([(x,26),(x+16,26)],col,1.45,5)
        p.txt(x+20,28.4,label,7.8,TEXT)
    p.dot(310,26,2.8,"#7891A8")
    p.txt(318,28.4,"Other wallets",7.8,TEXT)
    p.txt(467,28.4,"Arrows follow the payment",7.6,SUB,False,"right")
    p.c.saveState()
    p.c.translate(0,p.h-193)
    # Original network coordinates run from y=18 to y=176.
    p.c.translate(0,0)
    p.c.restoreState()
    marks,curves=artwork()
    def coord(x,y):
        return 2+.991*x,y+18
    for curve,head,color,major,near in curves:
        q=[v for x,y in zip(curve[::2],curve[1::2]) for v in coord(x,y)]
        pts=[coord(*xy) for xy in head]
        if major:
            p.curve(q,WHITE,3.55)
            tone=color
            width=1.85
        else:
            tone=mix(color,.52 if near else .19) if color!=PLUM else ("#A1ABC9" if near else "#D2DBE6")
            width=.8 if near else .52
        p.curve(q,tone,width)
        p.poly(pts,tone)
    for m in marks[580:680]:
        box=m["rect"]
        x,y=coord(*centres(box))
        radius=box.width/2
        p.dot(x,y,radius,WHITE)
        p.dot(x,y,radius-.36,mix("#526D91",min(.93,radius/5.6+.05)))
    for k,role in enumerate("ABCDE"):
        box=marks[575+k]["rect"]
        x,y=coord(*centres(box))
        p.dot(x,y,box.width/2+.7,WHITE,INK,.7)
        p.dot(x,y,box.width/2-1,INK)
        p.txt(x,y+3,role,9,WHITE,True,"center")
    for k,role,symbol,color in [(571,"Creator","cube",TEAL),(573,"Fee recipient","money",AMBER)]:
        x,y=coord(*centres(marks[k]["rect"]))
        p.dot(x,y,10.25,WHITE,color,.7)
        p.dot(x,y,8.8,color)
        p.semantic(symbol,x,y,12,WHITE)
        p.box(x-(66 if k==573 else 44),y-5,53 if k==573 else 32,10,WHITE,r=1)
        p.txt(x-13,y+2.7,role,8.25,INK,True,"right")
    x,y=coord(154.051,89.70)
    p.dot(x,y,21.4,WHITE,TEAL,.9)
    p.dot(x,y,19.8,INK)
    p.semantic("pool",x,y-5,13,"#90F0DD")
    p.txt(x,y+9.5,"Pool",9.7,WHITE,True,"center")
    p.finish()


def path(out):
    p=Panel(out,"3b",FULL,83)
    p.title("b","Which payment belongs to the trade?")
    axis=44
    for x,col,label,symbol in [(29,AMBER,"Fee recipient","money"),(122,TEAL,"Pool","pool")]:
        p.dot(x,axis,11.4,mix(col,.12),col,1)
        p.semantic(symbol,x,axis,13,col)
        p.txt(x,67,label,8,INK,True,"center")
    for x,role in [(238,"B"),(340,"C"),(442,"D")]:
        p.dot(x,axis,10.7,INK)
        p.txt(x,axis+3,role,9,WHITE,True,"center")
        p.txt(x,67,"Wallet "+role,8,INK,True,"center")
    for start,end,col,label in [(109,42,AMBER,"Fee"),(251,327,PLUM,"Transfer"),(353,429,PLUM,"Transfer")]:
        p.arrow([(start,axis),(end,axis)],col,1.6,5.4)
        p.txt((start+end)/2,38,label,8,INK,False,"center")
    p.curve([227,39,202,26,159,26,136.5,37.3],TEAL,1.6)
    p.tip(132,39,2.71,TEAL,5.4)
    p.curve([133,49,159,62,201,62,223,50.6],BLUE,1.6)
    p.tip(227,49,-.46,BLUE,5.4)
    p.txt(180,25,"Purchase payment",8,TEAL,True,"center")
    p.txt(180,69,"Sale proceeds",8,BLUE,True,"center")
    p.finish()


def measurements(out):
    p=Panel(out,"3c",HALF,101)
    p.title("c","Time since creation")
    p.txt(0,28,"Group transfers by token age",8.2,INK)
    # The four categorical windows have different lengths. Explicit labels
    # prevent the first hour from appearing as a 24-hour period.
    for j,(s,duration) in enumerate([("0–1 h","1 h"),("1–24 h","23 h"),("24–48 h","24 h"),("48–72 h","24 h")]):
        x=56.9*j
        p.box(x,36,54.5,18,mix(TEAL,.14 if j==0 else .07))
        p.rule(36.6,x,x+54.5,TEAL if j==0 else "#79BFB7",1.3)
        p.txt(x+27.25,48.6,s,8,INK,True,"center")
    p.lines(0,69,["For each interval, count active addresses and sum",
                  "transfers in one asset. Compare the share of launches",
                  "with a transfer among tokens with complete records."],7.8,SUB,leading=10,limit=225)
    p.finish()
    p=Panel(out,"3d",HALF,101)
    p.title("d","Comparisons across tokens")
    for j,(role,col,title,note) in enumerate([
        ("activity",TEAL,"First-hour volume","Sum of transfers in the same asset"),
        ("share",PLUM,"Sender concentration","Largest non-pool sender’s share of volume"),
        ("grid",BLUE,"Metadata at the first check","Fields present out of eight in a retrieved record")]):
        y=30+j*25
        p.semantic(role,9,y+1,13,col)
        p.txt(23,y,title,8.25,INK,True)
        p.txt(23,y+10,note,7.7,SUB)
    p.finish()


def build(out):
    network(out)
    path(out)
    measurements(out)
    place(out,"fig_address_activity",[("3a",0,0),("3b",0,203),("3c",0,286),("3d",242,286)])
