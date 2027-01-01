"""Two scientific plates. Rebuild from aggregates in sample.json with Python, Inkscape and PyMuPDF."""
from pathlib import Path
import json,math,sys,subprocess,csv,shutil
from math import pi,sin,cos,atan2,hypot,log2,sqrt,ceil,floor
from xml.sax.saxutils import escape
from collections import Counter
import pymupdf as fitz
import normalise
BASE=Path(__file__).resolve().parent
OUT=BASE/'art';OUT.mkdir(exist_ok=True)
data=json.loads((BASE/'sample.json').read_text())
navy='#152D48';text='#2C445E';mid='#455F77';gray='#899DB0';grid='#D3DFE8';pale='#EAF0F5';white='#FFFFFF'
colors=['#00837C','#7551C2','#CE7216'];deep=['#006960','#58319E','#A04D00']
shapes=['circle','square','tri']
W=900
def blend(a,p,b=white):return '#'+''.join('%02x'%round(p*int(a[j:j+2],16)+(1-p)*int(b[j:j+2],16)) for j in [1,3,5])
def fmt(v):return f"{v:.2f}".rstrip('0').rstrip('.')
def xy(x,y):return fmt(x)+','+fmt(y)
class Page:
 def __init__(self,stem,height,title):
    self.offset=0;self.stem=stem;self.h=height
    self.s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="540pt" height="{height*.6:g}pt" viewBox="0 0 900 {height}"><title>{escape(title)}</title>']
    self.parts=[];self.x=0;self.y=0
    self.rect(0,0,W,height,white)
 def start(self,id,rx=0,ry=0):
    ry+=self.offset;self.x=rx;self.y=ry;self.s.append(f'<g id="{id}" transform="translate({rx},{ry})">')
 def end(self):self.s.append('</g>');self.x=0;self.y=0
 def line(self,x,y,X,Y,c=grid,w=1,dash=''):
    self.path('M'+xy(x,y)+' L'+xy(X,Y),c,w,dash=dash)
 def path(self,d,c,w,fill='none',op=1,dash='',extra=''):
    zz=f'stroke-dasharray="{dash}" ' if dash else ''
    self.s.append(f'<path d="{d}" stroke-width="{w}" stroke="{c}" fill="{fill}" stroke-opacity="{op}" stroke-linejoin="round" stroke-linecap="round" {zz}{extra}/>')
 def rect(self,x,y,w,h,c,stroke="none",lw=0,r=0,extra=''):
    self.s.append(f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" rx="{r}" fill="{c}" stroke="{stroke}" stroke-width="{lw}" {extra}/>')
 def txt(self,x,y,s,fs=13,c=text,b=False,an='start',space=0):
    self.s.append(f'<text x="{fmt(x)}" y="{fmt(y)}" text-anchor="{an}" font-family="Liberation Sans, Arial, sans-serif" font-weight="{700 if b else 400}" font-size="{fs}" fill="{c}" letter-spacing="{space}">{escape(str(s))}</text>')
 def dot(self,x,y,r,c,stroke='none',lw=0,extra=''):
    self.s.append(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{fmt(r)}" fill="{c}" stroke="{stroke}" stroke-width="{lw}" {extra}/>')
 def mark(self,x,y,j,r,edge=white,lw=1.2):
    if j==0:self.dot(x,y,r,colors[j],edge,lw)
    if j==1:self.rect(x-r*.915,y-r*.915,r*1.83,r*1.83,colors[j],edge,lw,1.0)
    if j==2:self.path('M'+xy(x,y-r*1.26)+' L'+xy(x+r*1.15,y+r*.87)+' L'+xy(x-r*1.15,y+r*.87)+' Z',edge,lw,colors[j])
 def finish(self):
    stem=OUT/self.stem
    stem.with_suffix('.svg').write_text('\n'.join(self.s+['</svg>']))
    subprocess.run(['inkscape',str(stem.with_suffix('.svg')),'--export-type=pdf','--export-filename='+str(stem.with_suffix('.pdf'))],check=True,stdout=subprocess.DEVNULL)
    with fitz.open(stem.with_suffix('.pdf'))as doc:
        p=doc[0]
        assert not p.get_images()
        for scale,su in [(4.2,''),(2,'-review')]:p.get_pixmap(matrix=fitz.Matrix(scale,scale)).save(str(stem)+su+'.png')
def pol(t,r):return r*cos(t),r*sin(t)
def angle(i):return 2*pi*i/7-pi/2
def delta(a,b):return (a-b+pi)%(2*pi)-pi
def rad(r):return (2.28)*sqrt(log2(1+r['addresses']))
def place_patterns(x):
    z=[]
    for c in [True,False]:
        rv=sorted([r for r in x['patterns'] if r['core']==c],key=lambda q:(-q['addresses'],-sum(q['launches'])))
        for r in rv:
            ids=[i for i,b in enumerate(r['pattern'])if b=='1']; r['days']=ids
            a=sum(cos(angle(i))for i in ids);b=sum(sin(angle(i))for i in ids)
            theta=atan2(b,a) if len(ids)<7 else -pi/2
            if c:
                R=44*math.sqrt(max(0,1-(len(ids)-1)/6))
                if len(rv)==1 or len(ids)==7:R=0
            else:R=115 if len(ids)==1 else 96+min(1,hypot(a,b)/len(ids))*23
            x0,y0=pol(theta,R)
            r0=rad(r)
            def viable(P):
                x,y=P
                return all((x-X)**2+(y-Y)**2>(r0+S+1.04)**2 for X,Y,S in z)
            candidates=[(0,x0,y0)]
            if not viable((x0,y0)):
                candidates=[]
                for rc in (range(1,48,2) if c else range(87,127,2)):
                    for t in range(-126,127):
                        tc=theta+.025*t
                        x1,y1=pol(tc,rc)
                        value=(x1-x0)**2+(y1-y0)**2
                        candidates.append((value,x1,y1))
                candidates.sort()
            X,Y=next((xx,yy)for _,xx,yy in candidates if viable((xx,yy)))
            r['position']=(X,Y);z.append((X,Y,r0))
def net(p,d,j,x,y):
    p.start('net-'+str(j),x,y)
    place_patterns(d)
    col=colors[j];dark=deep[j];R=66
    p.dot(0,0,79,blend(col,.046))
    for di in range(7):
        p.path("M"+xy(*pol(angle(di)+.235,R))+" A66,66 0 0,1 "+xy(*pol(angle(di+1)-.235,R)),blend(col,.28),.9)
    for state in [False,True]:
        rows=[r for r in d['patterns']if r['core']==state]
        for r in sorted(rows,key=lambda q:q['addresses']):
            x1,y1=r['position'];theta=atan2(y1,x1);rr=hypot(x1,y1)
            for i in r['days']:
                t=angle(i);xc,yc=pol(t,R);n=r['launches'][i]
                sw=.88
                if not state:
                    # Keep the outer paths in the annulus. The last section enters the date from outside.
                    dv=delta(t,theta);lane=85.5+min(21,abs(dv)*6)+4.1*sin(1.73*sum((v+1)**2 for v in r["days"])+i)
                    if len(r['days'])==1:
                        path='M'+xy(x1,y1)+' L'+xy(*pol(t,R+13.8));sw=1.3
                    else:
                        ta=theta+dv*.14;tb=t-dv*.185
                        A=pol(ta,lane);B=pol(tb,lane)
                        path='M'+xy(x1,y1)+' Q'+xy(*pol(theta,lane))+' '+xy(*A)
                        if abs(dv)>.005:path+=f' A{lane:.2f},{lane:.2f} 0 0,{int(dv>=0)} '+xy(*B)
                        path+=' Q'+xy(*pol(t,lane))+' '+xy(*pol(t,R+13.8))
                    opacity=.27 if len(rows)>60 else .52
                    p.path(path,'#6F879F',sw,op=opacity if len(r['days'])>1 else .90,extra=f'class="tie ns{j} noncore" data-day="{i}" data-pattern="{r["pattern"]}"')
                else:
                    # Direct all inner paths into their own date port.
                    bx,by=pol(t,R-13.8)
                    xx,yy=pol(t,R-23)
                    path='M'+xy(x1,y1)+' Q'+xy(.19*x1+.81*xx,.19*y1+.81*yy)+' '+xy(bx,by)
                    p.path(path,col,sw if len(rows)>1 else 1.6,op=.38 if len(rows)>1 else 1,extra=f'class="tie ns{j} core" data-day="{i}" data-pattern="{r["pattern"]}"')
    for i in range(7):
        tx,ty=pol(angle(i),R)
        p.rect(tx-12,ty-11.6,24,23.2,navy,white,1.25,3.5)
        p.txt(tx,ty+4.45,8+i,12.8,white,True,'middle')
    for r in d['patterns']:
        a,b=r['position']
        typ='core'if r['core']else 'noncore'
        cc=col if r['core']else '#879AAE'
        p.dot(a,b,rad(r),cc,white,.9,f'class="address ns{j} {typ}" data-pattern="{r["pattern"]}" data-n="{r["addresses"]}" data-v="{",".join(map(str,r["launches"]))}"')
    p.end()
def headline(p,id,title,right):
    p.start('header')
    p.txt(20,29,id,13,mid,True,space=.85)
    p.txt(880,29,right,13,mid,True,'end',.45)
    p.txt(20,62,title,27,navy,True)
    p.end()
def main():
    p=Page('Core-and-concentration',864,'A weekly core and daily concentration of token issuance')
    rows=normalise.compute()
    normalise.save(rows,OUT/'comparison.csv')
    hourly=[r for r in rows if r['shuffle']=='week' and r['minutes']==60 and r['steps_per_edge']==20]
    headline(p,'5e    /    NETWORK SCIENCE','Which addresses form the core of issuance?','8–14 OCTOBER 2026    /    UTC')
    p.txt(20,86,'Across 367,373 launches, each address links once to every UTC hour in which it issued at least one token.',14.5,mid)
    for j,x in enumerate([158,450,742]):
        d=data[j];c=colors[j];dc=deep[j]
        p.start('head-'+str(j),x,0)
        p.line(-137,103,137,103,c,2.5)
        p.mark(-130,123,j,6.8)
        p.txt(-117,129,d['name'],19,navy,True)
        p.txt(137,128,str(d['k'])+'-core',15.5,dc,True,'end')
        p.txt(-137,150,f"{d['n']:,} addresses",13.5,mid)
        p.txt(137,150,f"{d['launches']:,} launches",13.5,mid,False,'end')
        p.end()
        net(p,d,j,x,287)
        p.start('network-summary-'+str(j),x,0)
        p.txt(0,433,f"{d['n_core']} core addresses  ·  {d['n_core']/d['n']:.2%}",16.5,dc,True,'middle')
        p.txt(0,452,f"{d['core_issue_share']:.1%} of weekly launches",14,text,False,'middle')
        p.end()
        row=hourly[j]
        assert row['platform']==d['name']
        p.start('ratio-'+str(j),x,0)
        p.txt(-136,476,f"2-core   {row['two_core_fraction']:.1%}",14,navy,True)
        p.txt(-25,476,'Depth',13.7,mid)
        p.line(21,471,84,471,grid,3.5)
        p.line(52.5,464,52.5,478,navy,1.4)
        p.mark(52.5+105*(row['ratio']-1),471,j,5)
        p.txt(136,476,f"{row['ratio']:.3f}×",14.2,dc,True,'end')
        p.end()
    p.txt(450,498,'2-core shows the share of addresses retained at k = 2. Depth compares maximum k with the mean of 99 rewired networks (tick = 1).',13.35,mid,False,'middle')
    p.offset=40
    p.start('key')
    p.line(20,466,880,466)
    p.rect(20,478,13,13,navy,r=2.5);p.txt(41,489,'October date',13,navy,True)
    for j in range(3):p.dot(174+j*10,484,4.3,colors[j])
    p.txt(207,489,'Core groups',13,navy,True)
    p.dot(327,484,5,gray);p.txt(339,489,'Other groups',13,navy,True)
    p.line(464,484,489,484,mid,1.4)
    p.txt(500,489,'Lines connect each group to its active dates.',13.2,text)
    p.txt(20,511,'Each circle groups addresses with the same active dates and core status. Area scales with log(1 + group size).',13.2,mid)
    p.end()
    p.start('share-title')
    p.txt(20,541,'How much of each day’s issuance came from the weekly core?',17.4,navy,True)
    p.txt(880,541,'Daily share (%)',13.2,mid,False,'end')
    p.end()
    p.start('hhi-title')
    p.txt(20,667,'How concentrated was issuance across all addresses?',17.4,navy,True)
    p.txt(880,667,'Daily HHI in points   ·   different vertical scales',13.2,mid,False,'end')
    p.end()
    for j,x in enumerate([158,450,742]):
        d=data[j];c=colors[j];dc=deep[j];series=d['daily']
        p.start('share-'+str(j),x,0)
        xx=[39*(i-3) for i in range(7)]
        for i,r in enumerate(series):
            share=r['weekly_core_share']
            p.rect(xx[i]-12.5,575,25,44,pale,r=1.5)
            if share>0:p.rect(xx[i]-12.5,619-44*share,25,44*share,c,r=.8)
            p.txt(xx[i],566,f"{share*100:.1f}" if share else '0',13.1,dc if share else mid,True,'middle')
            p.txt(xx[i],635,str(8+i),12.7,mid,False,'middle')
        p.end()
        p.start('hhi-'+str(j),x,0)
        p.line(-136,739,136,739,grid,1.0)
        values=[q['hhi']*10000 for q in series];bound=[40,4100,145][j]
        pts=[(xx[i],739-41*v/bound)for i,v in enumerate(values)]
        p.path('M'+xy(xx[0],739)+' '+' '.join(['L'+xy(*t)for t in pts])+' L'+xy(xx[-1],739)+' Z','none',0,blend(c,.075))
        p.path('M'+' L'.join(xy(*t)for t in pts),c,2.2)
        for i,(tx,ty) in enumerate(pts):
            p.mark(tx,ty,j,4.3)
            p.txt(tx,689,f'{values[i]:.0f}' if j==1 else f'{values[i]:.1f}',12.85,dc,True,'middle')
            p.txt(tx,756,str(8+i),12.7,mid,False,'middle')
        p.end()
    p.line(20,809,880,809)
    p.txt(20,826,'Repeatedly remove addresses and hours with fewer than k links. The highest k that leaves any links defines the weekly core.',13,mid)
    p.txt(20,843,'HHI = 10,000 × the sum of squared daily launch shares by address. Addresses record protocol roles, which can be shared.',13,mid)
    p.finish()
if __name__=='__main__':main()

