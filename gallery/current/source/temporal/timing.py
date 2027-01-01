"""The fixed weekly core and independently re-estimated daily cores."""
from design import *
import re
def matrix(p,x,d,j):
    p.start('hourly-'+str(j),x,0)
    c=colors[j];dc=deep[j]
    p.line(-137,105,137,105,c,2.5)
    p.mark(-130,127,j,6.7);p.txt(-117,133,d['name'],19,navy,True)
    p.txt(137,132,f"{d['n_core']} addresses",14.5,dc,True,'end')
    w=39;hh=163;top=165
    ystep=hh/d['n_core'];N=0
    for i in range(7):
        xx=w*(i-3);xx0=xx-w/2+1;px=(w-2)/24
        p.txt(xx,157,str(8+i),13.3,navy,True,'middle')
        p.rect(xx0,top,w-2,hh,'#EFF3F7')
        bits=[]
        for k,row in enumerate(d['incidence']):
            for m in re.finditer('1+',row[i*24:(i+1)*24]):
                L=m.start();R=m.end(); N+=R-L
                X=xx0+L*px; y=top+ystep*k
                bits.append('M'+xy(X,y)+'h'+fmt((R-L)*px)+'v'+fmt(ystep)+'h-'+fmt((R-L)*px)+'Z')
        if bits:p.path(' '.join(bits),'none',0,c,extra='data-day="'+str(i)+'"')
        p.txt(xx,349,d['daily'][i]['weekly_core_active'],13.3,dc,True,'middle')
    assert N==sum(r[1]for r in d['all_hours'])
    p.end()
def flows(p,x,d,j):
    p.start('daily-'+str(j),x,0)
    xx=[39*(i-3)for i in range(7)];w=12;ds=d['daily'];co=colors[j];dk=deep[j]
    n=[r['day_core_addresses']for r in ds];s=74/max(n)
    p.line(-136,458,136,458,co,1.6)
    y=591
    for i in range(7):
        tx=xx[i]
        p.txt(tx,480,str(8+i),13,mid,False,'middle')
        p.txt(tx,501,n[i],14.5,dk,True,'middle')
        p.txt(tx,639,ds[i]['day_core_order'],13,mid,False,'middle')
        if not i:continue
        h=ds[i]['day_core_retained'];th=s*h
        xl=xx[i-1]+w/2;xr=tx-w/2;yy0=y-s*n[i-1];yy1=y-s*n[i];xm=(xr+xl)/2
        if h:
            path='M'+xy(xl,yy0)+' C'+xy(xm,yy0)+' '+xy(xm,yy1)+' '+xy(xr,yy1)+' L'+xy(xr,yy1+th)+' C'+xy(xm,yy1+th)+' '+xy(xm,yy0+th)+' '+xy(xl,yy0+th)+' Z'
            p.path(path,'none',0,blend(co,.43),extra=f'data-retained="{h}"')
        p.txt(xm,615,str(h),13,dk if h else mid,True,'middle')
    for i in range(7):
        p.rect(xx[i]-w*.5,y-s*n[i],w,s*n[i],co,r=.8)
    p.line(-136,592,136,592,grid,.7)
    p.end()
def sensitivity(p,d,j,x):
    p.start('bins-'+str(j),x,0)
    c=colors[j];dc=deep[j]
    for i,b in enumerate(sorted(d['sensitivity'],key=lambda b:b['minutes'])):
        tx=(i-1)*91
        if i==1:p.rect(tx-43,707,86,77,blend(c,.082),r=3)
        p.txt(tx,724,f"{b['minutes']} min",13,mid,False,'middle')
        p.txt(tx,747,f"{b['addresses']}   ·   k {b['k']}",13,navy,True,'middle')
        p.txt(tx,773,f"{100*b['share']:.1f}%",15.5,dc,True,'middle')
    p.end()
def draw():
    p=Page('Core-through-time',1000,'Hourly participation and daily core turnover')
    headline(p,'A2    /    TEMPORAL NETWORKS','Do the same addresses stay in the core?','8–14 OCTOBER 2026    /    UTC')
    p.txt(20,86,'Each row tracks one weekly core address for 168 hours. A coloured cell marks at least one launch during that hour.',14.6,mid)
    for j,x in enumerate((158,450,742)):matrix(p,x,data[j],j)
    p.txt(20,373,'Numbers below the grid count active weekly core addresses by date. Rows are ordered by first active hour within the week.',13.25,mid)
    p.line(20,387,880,387)
    p.txt(20,413,'What changes when we identify the core afresh each day?',18,navy,True)
    p.txt(20,435,'Bars count addresses in that day’s deepest core. A band connects addresses that remain in the core on both adjacent dates.',13.5,mid)
    for j,x in enumerate((158,450,742)):flows(p,x,data[j],j)
    p.txt(20,662,'Counts above bars give core size. Counts under gaps give shared addresses. The last row gives daily k. Scales vary by platform.',13.1,mid)
    p.line(20,674,880,674)
    p.txt(20,696,'How much does the time interval matter?',17.5,navy,True)
    p.txt(880,696,'Weekly core size, k and share of launches',13.3,mid,False,'end')
    for j,x in enumerate((158,450,742)):sensitivity(p,data[j],j,x)
    for x in (304,596):
        p.line(x,712,x,780)
    p.txt(20,808,'The shaded column uses one-hour bins. Changing bin width changes which addresses and times qualify for the core.',13.1,mid)
    p.line(20,826,880,826)
    p.txt(20,851,'Is the weekly core deeper than in rewired networks?',17.4,navy,True)
    p.txt(880,851,'Hourly links   ·   99 trials per comparison',13.3,mid,False,'end')
    p.txt(20,874,'Each trial holds fixed the number of active hours per address and the number of active addresses per hour.',13.5,mid)
    p.txt(20,893,'The second comparison also fixes each address’s active hours per date. Each row gives the range of k and observed k divided by the trial mean.',13.3,mid)
    checks=[]
    for fname in ['rewired.csv','within.csv']:
        trials=list(csv.DictReader((BASE/fname).open()))
        checks.append([[int(v['k']) for v in trials if int(v['platform'])==j and int(v['proposals_per_edge'])==20] for j in range(3)])
    for j,x in enumerate((158,450,742)):
        p.start('reference-'+str(j),x,0)
        p.line(-136,909,136,909,colors[j],1.7)
        for l,title in enumerate(['Observed','Swap across week','Swap within days']):
            yy=931+22*l
            if l:
                a=checks[l-1][j];assert len(a)==99
                msg=f"{min(a)}–{max(a)}   /   {data[j]['k']/(sum(a)/len(a)):.3f}×"
            else:msg=str(data[j]['k'])
            p.txt(-135,yy,title,13.4,navy if not l else mid,not l)
            p.txt(135,yy,msg,14.3,deep[j] if not l else text,True,'end')
        p.end()
    p.finish()
if __name__=='__main__':draw()

