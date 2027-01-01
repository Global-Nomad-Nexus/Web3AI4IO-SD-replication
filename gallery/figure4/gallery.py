"""Generate the editable Figure 4 plate from measured cells. Run in a folder with gallery.json."""
from pathlib import Path
import json,math,os,sys,xml.etree.ElementTree as X
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as ft
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as C
P=Path(__file__).resolve().parent
D=json.loads((P/'gallery.json').read_text());H=946;W=780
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
def sep(y):box(1,y,W-2,1,hair)
def head(y,letter,t,detail):
 sep(y);txt(2,y+23,letter,19,1);txt(25,y+23,t,18,1);txt(W-3,y+22,detail,13,1,gray,'right')
def mark(i,y,chain=False):
 box(4,y-10,10,10,colors[i],['ellipse','rectangle','triangle'][i]);txt(22,y,names[i]+('  /  '+chains[i] if chain else ''),14.2,True)
def rail(x,y,w,val,lim,i):
 box(x,y-9,w,8,light);box(x,y-9,w*val/lim,8,colors[i])
def col(x,y,s,al='left',size=13.3):txt(x,y,s,size,True,gray,al)
head(1,'a','Five data layers','42 source tables   /   15 core + 27 ecosystem')
col(4,49,'Layer');col(226,49,'Evidence collected');col(493,49,'Processing and linkage')
a=[('Token information','Committed creations and metadata','Link token, role, time and requests.'),
('Token economics','Prices, pool and network records','Match completed intervals.'),
('Social sentiment','Dated reports and service notices','Record source, time and scope.'),
('Applications','Contracts and rule documents','Identify the platform and version.'),
('Macroeconomic environment','Market series and official releases','Separate reference and release dates.')]
for i,(name,mid,action)in enumerate(a):
 y=75+26*i
 if i%2==0:box(1,y-18,W-2,25,faint)
 txt(4,y,str(i+1),13.6,1,blue);txt(24,y,name,13.3,1,w=185);txt(226,y,mid,13.6,w=259);txt(493,y,action,13.6,w=284)
txt(4,204,'Nine core tables link prediction markets by scope and time. L2 and L4 describe market conditions and rules.',13.4,False,gray)
head(219,'b','Individual evolution','Token-age panel   /   210 sampled launches')
txt(235,242,'L1 + venue records',12.8,True,teal)
txt(4,266,'How many tokens traded in each day of life?',15,1)
txt(W-3,266,'70 per platform   ·   scale 0–70',13,False,gray,'right')
for x,s in [(4,'Platform and chain'),(224,'0–24 h'),(365,'24–48 h'),(506,'48–72 h'),(646,'0–24 h*')]:col(x,293,s)
for i,m in enumerate(D):
 y=322+28*i;mark(i,y,True)
 for x,v in zip([224,365,506,646],m['active']+m['post'][:1]):
  rail(x,y,87,v,70,i);txt(x+119,y,str(v),14.3,1,ink,'right')
txt(4,404,'* Excludes the creation transaction. Activity includes verified successor pools and counts each token once per day.',13.2,False,gray)
box(1,416,W-2,30,'#E9F4F3');txt(9,436,'Separate metadata series',13.5,True,teal);txt(195,436,'4,668 Solana tokens   ·   18,672 checks at T0, 24, 48 and 72 h   ·   16,736 usable responses',13.2)
head(461,'c','Collective organisation','Temporal networks   /   all 367,373 launches')
txt(252,484,'L1 roles and times',12.8,True,teal)
txt(4,508,'Does frequent return imply a large share of issuance?',15,1)
txt(W-3,508,'167,136 address–hour links',13,False,gray,'right')
col(4,535,'Platform');col(222,535,'Links','right');col(256,535,'Adjacent-day overlap');col(518,535,'Launch share of 7-day issuers')
for i,m in enumerate(D):
 y=564+28*i;mark(i,y);txt(222,y,format(m['edges'],','),14.3,1,ink,'right')
 for x,key in [(256,'overlap'),(518,'share')]:
  v=m[key]*100;rail(x,y,173,v,60,i);txt(x+239,y,f'{v:.2f}%',14.3,1,ink,'right')
txt(4,646,'Both scales run from 0 to 60%. Overlap averages six Jaccard indices. The launch share uses addresses active on all seven dates.',13.1,False,gray)
head(662,'d','Environmental change','Calendar-event panel   /   12,240 platform–minutes')
txt(253,685,'L1 + public event times',12.8,True,teal)
txt(4,709,'How did new entry vary around two public events?',15,1)
txt(W-3,709,'Counts in equal windows on either side',13,False,gray,'right')
txt(173,739,'9 October   ·   Base bridge notice',14.1,1,blue);txt(488,739,'14 October   ·   US inflation release',14.1,1,blue)
col(4,763,'Platform')
for x,h in [(173,24),(488,10)]:
 col(x+62,763,'Prior '+str(h)+' h','right');col(x+152,763,'Next '+str(h)+' h','right');col(x+240,763,'Change','center')
 box(x+238,771,1,89,hair)
for i,m in enumerate(D):
 y=791+28*i;mark(i,y)
 for x,k in [(173,'bridge'),(488,'cpi')]:
  a,b=m[k];delta=(b-a)*100/a
  txt(x+62,y,format(a,','),14.2,False,ink,'right');txt(x+152,y,format(b,','),14.2,True,ink,'right')
  box(x+238+min(0,delta)*.91,y-9,abs(delta)*.91,8,colors[i])
  txt(x+231 if delta>0 else x+245,y,f'{delta:+.1f}%'.replace('-','−'),13.1,1,ink,'right' if delta>0 else 'left')
txt(4,873,'The next window starts with the announcement minute. Changes describe new launches and depend on the comparison.',13.1,False,gray)
sep(889);txt(4,912,'Measurement',13.3,1,teal);txt(101,912,'Match units',13.3);txt(237,912,'Reproducibility',13.3,1,teal);txt(345,912,'Rebuild intervals',13.3)
txt(505,912,'Governance',13.3,1,teal);txt(598,912,'Keep time and scope',13.3)
txt(4,937,'UTC   /   Launches from 8–14 October 2026   /   Trading follow-up continues for 72 hours after each creation.',13.3,False,gray)
pdf.showPage();pdf.save()
X.indent(file,space='  ');X.ElementTree(file).write(P/(title+'.drawio'),encoding='utf-8',xml_declaration=True)
