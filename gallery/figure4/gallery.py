"""Generate the editable Figure 4 plate from measured cells. Run with measure.py, fonts and the included CSV tables."""
from pathlib import Path
import xml.etree.ElementTree as X
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as ft
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as C
P=Path(__file__).resolve().parent
from measure import get_data
D=get_data(); H=965;W=820
title='Web3AI4IO-Figure-4';pdf=canvas.Canvas(str(P/(title+'.pdf')),pagesize=(W,H),invariant=True)
pdf.setTitle('Five data layers and three dimensions of market development')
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
def bar(x,y,width,v,maximum,i):
 box(x,y-9.5,width,8.5,light)
 box(x,y-9.5,width*v/maximum,8.5,colors[i])
def tablehead(x,y,s):txt(x,y,s,13.9,1,gray)
def ri(x,y,s):right(x,y,s,13.9,1,gray)
def count(v):return f'{v:,}'
def pct(v):return f'{v:.2f}%'

# a. Columns name exactly the data products in the abstract and key the plates below.
tag(4,19,'a')
txt(35,19,'How five data layers feed two panels and temporal networks',19.4,1)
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
txt(6,225,'Nine of the 42 tables link prediction markets by scope and time. Panel b also uses separately verified trade events.',14,0,gray,w=810)

# b. Disjoint intervals and creation-transaction sensitivity.
titlebar(269,'b','Token-age panel','Individual evolution','Pilot of 210 tokens   /   630 token-days')
txt(6,295,'Market entry',15.6,1,blue);txt(116,295,'Which tokens traded beyond the creation transaction?',15.3,0)
right(816,295,'70 tokens per chain   ·   scale 0–70',14.1,0,gray)
tablehead(6,323,'Platform / chain')
x0=[191,319,477,600,710]
for x,label in zip(x0,['At creation','Day 1 excl. creation','Day 1 total','Day 2','Day 3']):
 tablehead(x,323,label)
box(588,308,1.2,119,hair)
for i,m in enumerate(D):
 y=345+i*24
 chainrow(i,y,True)
 cells=[m['at_creation'],m['ex']]+m['active']
 for j,(x,v) in enumerate(zip(x0,cells)):
  bar(x,y,71,v,70,i)
  right(x+97,y,v,15,1)
box(4,400,812,25,pale2)
txt(24,418,'All 210 tokens',14.8,1)
for j,v in enumerate([sum(s[k] for s in D) for k in ('at_creation','ex')]+[sum(s['active'][k] for s in D) for k in range(3)]):
 right(x0[j]+97,418,v,16,1,dark)
txt(6,444,'Day 1 counts each token once. Of 168 tokens that traded, 67 traded both at creation and later that day.',14,0,gray,w=808)
txt(6,465,'Separate metadata sample',14,1,green)
txt(201,465,'4,668 Solana tokens   ·   18,672 checks at T0, 24, 48 and 72 h   ·   16,736 usable responses',13.95,0,ink,w=614)

# c. The three 168-hour traces show temporal structure. Bar plots share a 0–60% scale.
titlebar(503,'c','Temporal networks','Collective organisation','367,373 launches   /   167,136 address–hour links')
txt(6,530,'Market structure',15.6,1,blue);txt(145,530,'How concentrated was issuance across addresses?',15.2,0)
right(816,530,'100,111 platform–address pairs',14.1,0,gray)
tablehead(6,558,'Platform');ri(190,558,'Launches');ri(268,558,'Links')
center(360,558,'Addresses per hour',13.9,1,gray)
center(486,558,'Issuer HHI',13.9,1,gray)
center(600,558,'Daily overlap',13.9,1,gray)
center(747,558,'7-day issuers’ share',13.9,1,gray)
for i,m in enumerate(D):
 y=588+31*i
 chainrow(i,y)
 right(190,y,count(m['launches']),14.8,0)
 right(268,y,count(m['links']),14.8,1)
 vals=m['hourly']; base=y+3; peak=max(vals)
 for k in range(7):
  box(279+24*k,base-23,23.6,23,('#F1F5F7' if k%2==0 else '#FAFBFC'))
 for k,v in enumerate(vals):
  h=22.5*v/peak
  if h>0:box(279+k,base-h,1,h,colors[i])
 box(279,base,168,.75,hair)
 for k in range(1,7):box(279+24*k-.3,base-23,.65,23,white)
 right(518,y,f"{m['hhi']:.5f}",14.4,1)
 for j,x in enumerate([539,680]):
  v=m['overlap' if j==0 else 'share']
  bar(x,y,67,v,60,i)
  right(x+133,y,pct(v),14.4,1,ink)
txt(6,679,'Hourly profiles use each platform’s peak. HHI measures weekly issuance concentration by address on a 0–1 scale.',14,0,gray,w=808)
txt(6,700,'Bars span 0–60%. They show mean overlap on adjacent dates and the launch share of addresses active every day.',14,0,gray,w=808)

# d. Before and after counts plus signed percentage change on the same scale.
titlebar(745,'d','Calendar-event panel','Environmental change','2 events   /   12,240 platform-minutes')
txt(6,773,'Market dynamics',15.6,1,blue);txt(148,773,'How did launch counts change around each event?',15.3,0)
right(816,773,'3 chains × (2,880 + 1,200 minutes)',14,0,gray)
tablehead(6,829,'Platform')
box(460,791,1.2,130,hair)
for j,(name,when,event)in enumerate([('L3   Base bridge notice','9 Oct  ·  24 h per side','bridge'),('L5   US inflation release','14 Oct  ·  10 h per side','cpi')]):
 x=112+355*j
 txt(x+4,802,name,14.5,1,green,w=175)
 right(x+343,802,when,14,0,gray,w=164)
 ri(x+62,829,'Before');ri(x+136,829,'After');center(x+249,829,'Change in launches',13.9,1,gray)
 origin=x+192
 box(origin,839,1.1,80,gray)
 for i,m in enumerate(D):
  y=855+29*i
  if j==0:chainrow(i,y)
  b,a,change=m[event]
  right(x+62,y,count(b),14.6)
  right(x+136,y,count(a),14.6,1)
  width=change*1.65
  box(origin+min(0,width),y-10,abs(width),9,colors[i])
  right(x+343,y,f'{change:+.1f}%'.replace('-','−'),14.6,1)
txt(6,943,'The announcement minute starts the second window. Both charts use the same scale for changes from the prior count.',13.9,0,gray,w=810)
rule(960)
pdf.showPage();pdf.save()
X.ElementTree(file).write(P/(title+'.drawio'),encoding='UTF-8',xml_declaration=True)
