"""Generate the editable Figure 4 plate from measured cells. Run with measure.py, fonts and the included CSV tables."""
from pathlib import Path
from matplotlib.path import Path as Curve
from matplotlib.patches import Wedge
from matplotlib.colors import to_rgb,to_hex
import zlib,base64,urllib.parse
import xml.etree.ElementTree as X
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as ft
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as C
P=Path(__file__).resolve().parent
from measure import get_data
D=get_data(); H=965;W=820
title='Web3AI4IO-Figure-4';pdf=canvas.Canvas(str(P/(title+'.pdf')),pagesize=(W,H),invariant=True)
pdf.setTitle('Market entry, structure and dynamics across three blockchains')
pdf.setAuthor('Web3AI4IO')
for k,n in [('R','Regular'),('B','Bold')]:ft.registerFont(TTFont(k,str(P/'fonts'/('LiberationSans-'+n+'.ttf'))))
file=X.Element('mxfile',host='app.diagrams.net',type='device');diagram=X.SubElement(file,'diagram',name='Figure 4',id='gallery')
root=X.SubElement(X.SubElement(diagram,'mxGraphModel',grid='0',page='1',pageScale='1',pageWidth=str(W),pageHeight=str(H),background='#FFFFFF'),'root')
X.SubElement(root,'mxCell',id='0');X.SubElement(root,'mxCell',id='1',parent='0')
ink='#132F50';gray='#405E77';hair='#C9D8E2';light='#EBF1F6';faint='#F5F8FA';blue='#2659AA';teal='#007F79'
colors=['#00827D','#7751BA','#C35F09'];names=['Pump.fun','Clanker','Four.meme'];chains=['Solana','Base','BSC']
def mx(v,s,x,y,w,h):
 c=X.SubElement(root,'mxCell',id=str(len(root)),value=v,style=s,vertex='1',parent='1')
 X.SubElement(c,'mxGeometry',{'x':str(round(x,3)),'y':str(round(y,3)),'width':str(round(w,3)),'height':str(round(h,3)),'as':'geometry'})
def box(x,y,w,h,c=light,kind='rectangle'):
 if w<=0:return
 pdf.setFillColor(C(c))
 if kind=='ellipse':pdf.ellipse(x,H-y-h,x+w,H-y,fill=1,stroke=0)
 elif kind=='triangle':
  p=pdf.beginPath();p.moveTo(x+w/2,H-y);p.lineTo(x+w,H-y-h);p.lineTo(x,H-y-h);p.close();pdf.drawPath(p,stroke=0,fill=1)
 else:pdf.rect(x,H-y-h,w,h,fill=1,stroke=0)
 mx('',kind+';strokeColor=none;fillColor='+c+';rounded=0;'+('direction=north;' if kind=='triangle'else ''),x,y,w,h)
def txt(x,y,s,size=14,b=False,c=ink,al='left',w=None):
 f='B' if b else 'R';s=str(s);l=ft.stringWidth(s,f,size)
 if w and l>w:print('width',s,round(l,1),w)
 xx=x-(l if al=='right' else l/2 if al=='center' else 0);assert xx>=-.3 and xx+l<=W+.2,(s,xx,l)
 pdf.setFillColor(C(c));pdf.setFont(f,size);pdf.drawString(xx,H-y,s)
 n=l+2;mx(s,'text;html=0;strokeColor=none;fillColor=none;whiteSpace=nowrap;align='+al+';verticalAlign=middle;fontFamily=Arial;fontSize='+str(size)+';fontColor='+c+';fontStyle='+str(int(b))+';spacing=0;',x-(n if al=='right' else n/2 if al=='center' else 0),y-size*1.02,n,size*1.32)
pale='#E1F3F1';pale2='#EDF2F8';white='#FFFFFF';soft='#F4F7FA'
dark='#103957';green='#00685F'
def right(x,y,s,size=14,b=0,c=ink,w=None):txt(x,y,s,size,b,c,'right',w)
def center(x,y,s,size=14,b=0,c=ink,w=None):txt(x,y,s,size,b,c,'center',w)
def tag(x,y,s):
 box(x,y-17,22,22,dark)
 center(x+11,y,s,17,1,white)
def rule(y):box(3,y,W-6,1.1,hair)
def titlebar(y,letter,name,dim,unit):
 rule(y-27)
 tag(4,y,letter);txt(35,y,name,19.4,1)
 pos=45+ft.stringWidth(name,'B',19.4)
 box(pos,y-14,1.5,16,hair)
 txt(pos+12,y,dim,18.3,1,green)
 right(W-4,y,unit,14.5,1,gray,w=W-pos-23-ft.stringWidth(dim,'B',18.3))
def chainrow(i,y,both=False):
 box(7,y-10,10,10,colors[i],['ellipse','rectangle','triangle'][i])
 txt(24,y,names[i]+('  /  '+chains[i] if both else ''),14.5,1,ink,w=163 if both else 95)
def tablehead(x,y,s):txt(x,y,s,13.9,1,gray)
def ri(x,y,s):right(x,y,s,13.9,1,gray)
def count(v):return f'{v:,}'
def pct(v):return f'{v:.2f}%'

# a. Columns name exactly the data products in the abstract and key the plates below.
tag(4,19,'a')
txt(35,19,'Five data layers, two panels and temporal networks',19.4,1)
right(W-4,19,'42 source tables   /   511 fields',14.4,1,gray)
box(4,33,15,13,pale);txt(25,45,'Input to the measure',14,0,green)
box(188,33,15,13,pale2);txt(210,45,'Context for interpretation',14,0,gray)
txt(406,45,'—   Outside this comparison',14,0,gray)
right(W-4,45,'8–14 October 2026   ·   UTC',14,0,gray)
edges=[4,240,432,624,817]
tablehead(7,71,'Source layer')
for j,t in enumerate(['b   Token-age panel','c   Temporal networks','d   Calendar-event panel']):
 center((edges[j+1]+edges[j+2])/2,71,t,15.2,1,dark)
rows=[
 ('Token information',['Token and creation time','Issuing address and hour','Platform and launch time'],[1,1,1]),
 ('Token economics',['Reference prices','Chain activity','Market conditions'],[2,2,2]),
 ('Social sentiment',['—','—','9 Oct · Base bridge notice'],[0,0,1]),
 ('Applications',['Trading and migration rules','Protocol roles','Platform rules'],[2,2,2]),
 ('Macroeconomic environment',['—','—','14 Oct · US inflation release'],[0,0,1])]
for i,(name,values,kinds) in enumerate(rows):
 y=94+26*i
 box(3,y-17,233,24,'#F6F8FA')
 txt(8,y,'L'+str(i+1),14.0,1,blue)
 txt(36,y,name,13.9,1,ink,w=198)
 for j,(v,k) in enumerate(zip(values,kinds)):
  x=edges[j+1]
  box(x,y-17,edges[j+2]-x-3,24,[white,pale,pale2][k])
  center((edges[j+2]+x-3)/2,y,v,13.9,k==1,[gray,green,gray][k],w=185)
txt(6,221,'Nine of the 42 tables link prediction markets by scope and time. Panel b also uses separately verified trade events.',14,0,gray,w=810)

# Use the same Matplotlib geometry for the press PDF and for each editable
# diagrams.net shape. Each shape has its own local bounds and no raster fallback.
def tint(c,q):
 return to_hex([q*channel+1-q for channel in to_rgb(c)])
def path(curve,fill,stroke=None,lw=1):
 xmin,ymin,width,height=curve.get_extents().bounds
 assert width>0 and height>0
 shape=X.Element('shape',name="Data",w="100",h="100",aspect="variable",strokewidth="inherit")
 X.SubElement(shape,"connections")
 X.SubElement(shape,"background")
 front=X.SubElement(shape,"foreground");outline=X.SubElement(front,"path")
 p=pdf.beginPath()
 for coords,code in curve.iter_segments(curves=True,simplify=False):
  if code==Curve.CLOSEPOLY:
   X.SubElement(outline,'close');p.close();continue
  op,tag={Curve.MOVETO:(p.moveTo,'move'),Curve.LINETO:(p.lineTo,'line'),Curve.CURVE4:(p.curveTo,'curve')}[code]
  pts=[];attrs={}
  for k,(x,y) in enumerate(zip(coords[::2],coords[1::2])):
   suf=str(k+1) if tag=='curve' else ''
   attrs['x'+suf]=f'{100*(x-xmin)/width:.4f}'
   attrs['y'+suf]=f'{100*(y-ymin)/height:.4f}'
   pts.extend((float(x),float(H-y)))
  X.SubElement(outline,tag,attrs);op(*pts)
 if fill:pdf.setFillColor(C(fill))
 if stroke:pdf.setStrokeColor(C(stroke));pdf.setLineWidth(lw);pdf.setLineJoin(1)
 pdf.drawPath(p,stroke=int(bool(stroke)),fill=int(bool(fill)))
 X.SubElement(front,'fillstroke' if fill and stroke else 'fill' if fill else 'stroke')
 raw=urllib.parse.quote(X.tostring(shape,encoding='unicode'),safe="~()*!.'-").encode('ascii')
 body=base64.b64encode(zlib.compress(raw)[2:-4]).decode()
 mx('',f'shape=stencil({body});fillColor={fill or "none"};strokeColor={stroke or "none"};strokeWidth={lw};',xmin,ymin,width,height)
def ribbon(x1,y1,x2,y2,h,col):
 a=x1+.46*(x2-x1);b=x2-.46*(x2-x1)
 v=[(x1,y1),(a,y1),(b,y2),(x2,y2),(x2,y2+h),(b,y2+h),(a,y1+h),(x1,y1+h),(x1,y1)]
 path(Curve(v,[1,4,4,4,2,4,4,4,79]),col)
def disc(x,y,r,col):
 box(x-r,y-r,2*r,2*r,col,'ellipse')
def ring(x,y,r,part,c):
 disc(x,y,r,'#DFE9EF');disc(x,y,r-5.5,white)
 path(Wedge((x,y),r,-90,-90+part*3.6,width=5.5).get_path(),c)
def profile(x,y,width,hh,vs,c):
 # One observation per hour. No smoothing or interpolation across missing periods.
 assert len(vs)==168
 for daynum in range(7):
  if daynum%2==0:box(x+width*daynum/7,y-hh,width/7,hh,'#F2F6F9')
 points=[(x+width*(j+.5)/len(vs),y-(v/max(vs))*hh) for j,v in enumerate(vs)]
 path(Curve([(points[0][0],y),*points,(points[-1][0],y),(points[0][0],y)],closed=True),tint(c,.35))
 path(Curve(points),None,c,1.12)
 box(x,y,width,.7,hair)
def lollipop(x,y,delta,c):
 d=delta*1.77
 box(x+min(0,d),y-1.5,abs(d),3,c)
 disc(x+d,y,5,c);disc(x+d,y,1.35,white)

# b. Token-level flows use mutually exclusive first-day outcomes.
titlebar(258,'b','Token-age panel','Individual evolution','210 sampled tokens   /   630 token-days')
txt(6,282,'Market entry',15.6,1,blue)
txt(117,282,'Which tokens traded outside the creation transaction?',15.3)
right(816,282,'70 tokens per chain',14,0,gray)
tablehead(6,310,'Purchase at entry')
right(335,310,'Later trade on day 1',13.9,1,gray)
start=sum(t['at_creation'] for t in D)
both=sum(t['both'] for t in D);later=sum(t['ex'] for t in D)
sizes=[both,start-both,later-both,210-start-later+both]
assert sizes==[67,84,17,42]
x1,x2=64,270
l0=319;unit=.461;gap=21
a,b,c,d=[v*unit for v in sizes]
yes,no='#05786F','#B96A17'
# Four paths are the joint distribution of the two binary indicators.
for y,z,h,col,q in [(0,0,a,yes,.48),(a,a+c+gap,b,no,.5),(a+b+gap+c,a+c+gap+b,d,no,.5),(a+b+gap,a,c,yes,.76)]:
 ribbon(x1,l0+y,x2,l0+z,h,tint(col,q))
for x,n,label,offset,cl,xmid in [(x1-6,start,'Yes',0,dark,28),(x1-6,210-start,'No',a+b+gap,dark,28),
                                 (x2,later,'Yes',0,yes,306),(x2,210-later,'No',a+c+gap,no,306)]:
 y=l0+offset
 box(x,y,6,unit*n,cl)
 center(xmid,y+n*unit/2-2,label,13.9,0,gray)
 center(xmid,y+n*unit/2+14,str(n),16,1,cl)
for idx,(value,dy) in enumerate(zip(sizes,[a*.5,a+b*.5,a+b+gap+c*.5-2,a+b+gap+c+d*.5+1])):
 xx = 131 if idx==2 else 85.5
 if idx==2:dy-=9
 box(xx-12.5,l0+dy-8.6,25,17.2,white)
 center(xx,l0+dy+5,str(value),14.5,1,dark)
box(348,297,1,142,hair)
xcols=[531,623,695,753,812]
tablehead(364,310,'Chain')
for x,label in zip(xcols,['Entry','Day 1 excl.','Day 1','Day 2','Day 3']):ri(x,310,label)
table=[]
for i,r in enumerate(D):
 y=338+i*29
 box(366,y-10,10,10,colors[i],['ellipse','rectangle','triangle'][i])
 txt(383,y,chains[i],14.5,1)
 table.append([r['at_creation'],r['ex'],*r['active']])
 for j,(x,n) in enumerate(zip(xcols,table[-1])):right(x,y,n,15.5,j==1 or j==2,ink)
box(360,409,457,28,pale)
txt(366,428,'All tokens',15,1,green)
for x,t in zip(xcols,zip(*table)):right(x,428,sum(t),16,1,green)
txt(6,461,'Day 1 excl. omits creation transactions. Of the 168 tokens that traded on day 1, 67 traded both at creation and later that day.',13.8,0,gray,w=809)

# c. Link profiles have independent peaks, address shares have identical ring scales.
titlebar(501,'c','Temporal networks','Collective organisation','367,373 launches   /   167,136 address–hour links')
txt(6,526,'Market structure',15.6,1,blue);txt(146,526,'How concentrated was issuance across addresses?',15.2)
right(816,526,'100,111 platform–address pairs',14,0,gray)
tablehead(6,553,'Platform')
ri(181,553,'Launches');ri(258,553,'Links')
center(366,553,'Active issuers per hour',13.9,1,gray)
ri(546,553,'Issuer HHI');ri(637,553,'Overlap')
center(738,553,'7-day issuers’ share',13.9,1,gray)
for i,r in enumerate(D):
 y=580+i*43
 chainrow(i,y-1)
 txt(24,y+15,chains[i],13.7,0,gray)
 right(181,y+4,count(r['launches']),14.6)
 right(258,y+4,count(r['links']),14.6,1)
 profile(273,y+12,187,31,r['hourly'],colors[i])
 right(546,y+4,f"{r['hhi']:.5f}",14.55,1)
 right(637,y+4,pct(r['overlap']),14.55)
 ring(702,y,17,r['share'],colors[i])
 right(801,y+4,pct(r['share']),14.9,1)
for j in range(7):center(273+(j+.5)*187/7,696,str(8+j),12.8,0,gray)
txt(6,716,'Each profile spans 8–14 October and uses its own peak. Rings show the share of launches by addresses active every day.',13.7,0,gray,w=807)

# d. The baseline always marks zero change. Identical signed scales for the two events.
titlebar(755,'d','Calendar-event panel','Environmental change','2 events   /   12,240 platform-minutes')
txt(6,780,'Market dynamics',15.6,1,blue);txt(147,780,'How did launch counts change around each event?',15.2)
right(816,780,'3 chains × (2,880 + 1,200 minutes)',14,0,gray)
tablehead(6,830,'Platform');box(460,791,1,134,hair)
for j,(name,when,event)in enumerate([('L3   Base bridge notice','9 Oct  ·  24 h per side','bridge'),('L5   US inflation release','14 Oct  ·  10 h per side','cpi')]):
 x=112+355*j
 txt(x+4,805,name,14.5,1,green,w=175)
 right(x+344,805,when,14,0,gray,w=164)
 ri(x+55,830,'Before');ri(x+115,830,'After')
 origin=x+178
 for tick in [-20,0,20,40,60]:
  pos=origin+tick*1.77
  box(pos-.5,838,1.3 if tick==0 else .75,84,gray if tick==0 else hair)
  center(pos,829,str(tick).replace('-','−'),13,0,gray)
 ri(x+344,830,'Δ %')
 for i,r in enumerate(D):
  y=855+i*28
  if j==0:chainrow(i,y)
  before,after,change=r[event]
  right(x+55,y,count(before),14.5)
  right(x+115,y,count(after),14.5,1)
  lollipop(origin,y-5,change,colors[i])
  right(x+344,y,f'{change:+.1f}%'.replace('-','−'),14.5,1)
txt(6,945,'The announcement minute starts the second window. Dots show percentage changes from the preceding window.',13.9,0,gray,w=810)
rule(960)
pdf.showPage();pdf.save()
X.ElementTree(file).write(P/(title+'.drawio'),encoding='UTF-8',xml_declaration=True)
