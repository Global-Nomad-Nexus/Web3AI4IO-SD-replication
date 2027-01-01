"""Render the six panels from the released summaries and the measurement archive."""
from pathlib import Path
import argparse
import csv
from datetime import datetime
import json
import sys
from math import sqrt, log10
import numpy as np
import rule_terms, forecast, fig6e, fee_floor, policy_search

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE.parent/'current/source'))
from visual import FULL, records, Panel, INK, TEXT, SUB, TEAL, BLUE, PLUM, AMBER, CORAL, GRID, HAIR, SOFT, WHITE, CHAIN, mix, data, tw
from reuse import assemble_sheet, heading
from visual import HALF

keys=['pump.fun','clanker','four.meme']
cash='#006C67'
purple='#6744A7'
orange='#AC5100'

def clock(out):
    p=Panel(out,'6a',FULL,102)
    heading(p,'a','Measurement     /     What was public at launch?','Observation windows  ·  UTC')
    rows=records('calendar_inputs.csv')
    date=lambda t:datetime.fromisoformat(t.replace('Z','+00:00')).timestamp()/86400
    start=date(rows[0]['start_utc'])
    end=date(rows[0]['end_exclusive_utc'])
    X=lambda s:96+(date(s)-start)*83/(end-start)
    p.txt(0,26,'Selected series',7.95,INK,True)
    p.txt(185,26,'Dates covered',7.85,INK,True)
    p.box(X(rows[5]['start_utc']),30,X(rows[5]['end_exclusive_utc'])-X(rows[5]['start_utc']),70,mix(TEAL,.12))
    for i,(s,r) in enumerate(zip(['Daily crypto prices','Hourly SOL prices','Hourly ETH and BNB','Base news','Solana and BSC news','Launches'],rows)):
        y=36.7+i*11.65
        x=X(r['start_utc']);x1=X(r['end_exclusive_utc'])
        col=TEAL if i==5 else (BLUE if i<3 else SUB)
        p.txt(0,y+2.45,s,7.8,INK if i==5 else TEXT,i==5)
        p.line([(x,y),(x1,y)],col,3.0 if i==5 else 1.65,[1.3,2.2] if i in [3,4] else None)
        p.txt(185,y+2.45,r['display_range'].replace(' – ','–'),7.8,col if i==5 else TEXT,i==5)
    p.line([(245,21),(245,98)],GRID,.75)
    p.txt(255,26,'Launch week',7.95,INK,True)
    p.txt(467,26,'8–14 October',7.8,SUB,False,'right')
    X=lambda s:260+(date(s)-date(rows[5]['start_utc']))*202/7
    mid=58
    p.rule(mid,260,462,HAIR,1.15)
    p.box(X(rows[7]['start_utc'])-10*202/168,mid-4,20*202/168,8,mix(BLUE,.16),BLUE,.75)
    p.box(X(rows[8]['start_utc']),mid-4,X(rows[8]['end_exclusive_utc'])-X(rows[8]['start_utc']),8,mix(TEAL,.16),TEAL,.75)
    for i in range(8):
        x=260+i*202/7
        p.line([(x,mid+5),(x,mid+7)],SUB,.55)
        p.txt(x,mid+15,str(8+i),7.8,SUB,False,'center')
    for i,(label,time,col,sh) in enumerate([('Base bridge notice','9 Oct, 13:48',PLUM,'square'),('US inflation release','14 Oct, 12:30',BLUE,'diamond')]):
        x=X(rows[6+i]['start_utc'])
        x0=255 if not i else 467
        align='right' if i else 'left'
        p.txt(x0,37.8,label,7.9,col,True,align)
        p.txt(x0,47.5,time,7.8,TEXT,False,align)
        p.line([(x,51.5),(x,mid)],col,.85)
        p.point(x,mid,sh,col,3.1)
    events=records('event_panel_summary.csv')
    total=sum(int(r[z]) for r in events for z in ['before_24h','from_notice_minute_24h'])
    assert total==110871
    p.box(255,80.4,7.4,5.8,mix(TEAL,.16),TEAL,.7)
    p.txt(267,86,'Notice  ·  48 h',7.9,INK,True)
    p.txt(467,86,f'{total:,} launches',7.9,TEXT,False,'right')
    with (ROOT/'hub/dataset/products/calendar_event.csv').open(encoding='utf-8-sig') as f:
        total2=sum(int(z['launches']) for z in csv.DictReader(f) if z['event']=='cpi')
    p.box(255,91.4,7.4,5.8,mix(BLUE,.16),BLUE,.7)
    p.txt(267,97,'Inflation release  ·  20 h',7.9,INK,True)
    p.txt(467,97,f'{total2:,} launches',7.9,TEXT,False,'right')
    p.finish()

def network(out,g):
    p=Panel(out,'6c',HALF,143)
    heading(p,'c','Explanation','Polymarket',PLUM)
    p.txt(0,28,'Which expectations span several chains?',9.05,INK,True)
    p.c.saveState()
    p.c.translate(0,-15)
    p.txt(0,27,'28 mappings',7.8,SUB,True)
    p.txt(225,27,'38 chain links',7.8,SUB,True,'right')
    groups=g['contextual_mappings']
    names=['Solana','Base','BNB Smart Chain']
    n=[sum(r['applicable'][k] for r in groups.values()) for k in names]
    assert n==[17,6,15]
    unit=1.28
    left=[35,35+22*unit+6,35+23*unit+12]
    right=[35,35+17*unit+6,35+23*unit+12]
    dest=right[:]
    # Each ribbon counts links, including one per network for a shared outcome.
    for i,(group,r) in enumerate(groups.items()):
        y0=left[i]
        for j,k in enumerate(names):
            amount=r['applicable'][k]
            if not amount:continue
            count=amount*unit
            p.band(58,174,y0,dest[j],count,mix(CHAIN[j][2],[.58,.81,.34][i]))
            y0+=count
            dest[j]+=count
        p.box(54,left[i],4,y0-left[i],[INK,PLUM,BLUE][i])
        p.txt(49,(left[i]+y0)/2+2.65,['Chain  22','Platform  1','Shared  5'][i],7.8,TEXT,False,'right')
    for j,(s,num) in enumerate(zip(['Solana','Base','BSC'],n)):
        p.box(174,right[j],4,unit*num,CHAIN[j][2])
        p.txt(183,right[j]+unit*num/2+2.5,s+'  '+str(num),7.8,INK,True)
    p.c.restoreState()
    p.box(0,121,p.w,21,mix(PLUM,.065),r=2)
    p.txt(5,134.5,'Five Fed rate outcomes supply 15 links.',7.9,TEXT,False,limit=p.w-8)
    p.finish()

def explanation(out,r):
    p=Panel(out,'6b',226,143)
    heading(p,'b','Explanation','Rule records since 2024',PLUM)
    p.txt(0,28,'Could fee rules change incentives to enter?',9.05,INK,True)
    p.txt(0,41,'Terms in 121 rule statements',7.9,SUB,True)
    p.txt(226,41,'Fee mentions',7.9,SUB,True,'right')
    # Horizontal word cloud. Heights depend only on statement counts.
    # Row grouping controls packing. Hue provides contrast only.
    words=[['migration','creation','supply'],['pool','fee','creator'],['trade','curve','reward'],['allocation','liquidity','hook']]
    freq=r['counts']
    for j,(row,base) in enumerate(zip(words,[56,78,97,111])):
        sizes=[7.45+14*((sqrt(sum(freq[w]))-sqrt(7))/(sqrt(44)-sqrt(7))) for w in row]
        ww=sum(tw(w,sz,True) for w,sz in zip(row,sizes))+4*(len(row)-1)
        k=min(1.,131/ww)
        # Keep size ordering exact even when a longer term needs a new row.
        if k<.99:raise ValueError((row,ww))
        xx=(131-ww)/2
        for i,(w,sz) in enumerate(zip(row,sizes)):
            c=cash if w=='fee' else [purple,INK,cash,BLUE][(3*j+i)%4]
            p.txt(xx,base,w,sz,c,True)
            xx+=tw(w,sz,True)+4
    p.line([(135,47),(135,112)],GRID,.65)
    for i,(name,_,c,shape) in enumerate(CHAIN):
        y=56+i*22
        p.point(143,y-2.7,shape,c,2.25)
        p.txt(149,y,name,7.7,INK,True)
        n=int(freq['fee'][i])
        p.txt(226,y,f"{n}/{r['n'][i]}",8,INK,True,'right')
        p.txt(226,y+9.5,f"{100*n/r['n'][i]:.1f}%",7.3,SUB,False,'right')
    n=r['fee_with']['creator'][0]
    p.rule(118)
    p.txt(0,129,f"{n} of {freq['fee'][0]} Pump.fun fee statements mention creators.",8,INK,True)
    p.txt(0,140,'Check who received payments before inferring incentives.',7.7,SUB)
    p.finish()

def prediction(out,r):
    p=Panel(out,'6d',226,165)
    heading(p,'d','Prediction','168 hours per platform',BLUE)
    p.txt(0,27,'Does persistence help forecast new launches?',8.98,INK,True)
    p.txt(0,40,'Autocorrelation',7.7,SUB,True)
    p.txt(226,40,'Forecast error  ·  MAE',7.7,SUB,True,'right')
    p.txt(145,51,'Lag 1',7.65,SUB,True,'right')
    p.txt(188,51,'AR(1)',7.65,SUB,True,'right')
    p.txt(226,51,'Last',7.65,SUB,True,'right')
    for j in (1,6,12,18,24):
        x=4+(j-1)*4.55
        p.line([(x,54),(x,134)],SOFT,.55)
        p.txt(x,51,j,7.4,SUB,False,'center')
    for i,(name,chain,c,shape) in enumerate(CHAIN):
        y=68+i*26
        row=r[keys[i]]
        p.rule(y,0,113,HAIR,.62)
        for j,v in enumerate(row['acf']):
            x=4+j*4.55;yy=y-12.6*v
            p.line([(x,y),(x,yy)],c,1.05)
            p.dot(x,yy,1.25,c)
        p.txt(117,y-2,name,7.7,c if i!=2 else orange,True)
        p.txt(145,y+8,f"{row['acf'][0]:.2f}",7.9,INK,False,'right')
        for k,x in [('ar',188),('persistence',226)]:
            p.txt(x,y+5,f"{row['mae'][k]:.4f}",8,INK,row['mae'][k] < row['mae']['persistence' if k=='ar' else 'ar'],'right')
    p.rule(136)
    p.txt(0,148,'Lags 1–24 h on a shared scale from −1 to 1.',7.65,SUB)
    p.txt(0,160,'72 one-hour forecasts of log(1 + launches) per platform.',7.65,SUB)
    p.finish()

def contrasts(out,r):
    p=Panel(out,'6e',226,165)
    heading(p,'e','Causal inference','Clanker on Base',PLUM)
    p.txt(0,27,'Could slower withdrawals deter entry?',9.1,INK,True)
    p.txt(0,38,'9 Oct  ·  Bridge risk       14 Oct  ·  Shared US CPI release',7.7,SUB,True)
    f=json.loads((HERE/'issuer_windows.json').read_text())
    hdr=[('Window',0),('Launches',83),('Role HHI',163),('First h',226)]
    for t,x in hdr:p.txt(x,50,t,7.7,SUB,True,'right' if x else 'left')
    for i,(name,item) in enumerate([('Base',f),('CPI',f['cpi'])]):
        row=item['platforms']['clanker']
        a,b=row['before'],row['after']
        u=row['phases']['first_hour']
        vals=[name,f"{a['launches']} → {b['launches']}",f"{a['hhi']:.3f} → {b['hhi']:.3f}",f"{u['prior_day']['launches']} → {u['event_day']['launches']}"]
        for v,(_,x) in zip(vals,hdr):p.txt(x,61+11*i,v,8,INK if i else purple,not i,'right' if x else 'left')
    p.rule(77)
    p.txt(0,87,'Base only  ·  Launch index comparison',7.9,INK,True)
    p.txt(0,98,'Donors   Pump.fun on Solana and Four.meme on BSC',7.65,SUB)
    dd=r['bridge']['diagnostic']
    model=dd['hourly']
    lines=[('Equal-weight DiD',model['equal_did']),('Linear detrending',model['equal_linear_detrended_gap']),
           ('Synthetic DiD',model['sdid_gap']),('Pre-event placebo',dd['placebo_minus6h']['sdid_gap'])]
    for t in (-20,0,20):
        xx=139+t*2.35
        p.txt(xx,109,str(t).replace('-','−'),7.3,SUB,t==0,'center')
        p.line([(xx,112),(xx,162)],HAIR if t==0 else GRID,.65)
    for i,(key,val) in enumerate(lines):
        y=121+i*13
        col=purple if i<3 else SUB
        p.txt(0,y,key,7.8,INK,i==2)
        x=139+val*2.35
        p.line([(139,y-2.6),(x,y-2.6)],mix(col,.6),1.25)
        p.point(x,y-2.6,'circle' if i<3 else 'diamond',col,2.75,i==3,1.2)
        p.txt(226,y,f"{val:+.2f}".replace('-','−'),8.2,col,True,'right')
    p.finish()

def decision(out,r):
    import frontier
    hist=json.loads((HERE/'counts.json').read_text())
    res=frontier.analyse(hist)
    assert res==json.loads((HERE/'frontier.json').read_text())
    a=res['platforms']['clanker']
    ch=a['minimum_hhi_at_coverage_pct']
    raw=a['uncapped']
    N=raw['retained']
    p=Panel(out,'6f',504,172)
    heading(p,'f','Optimisation    /    How widely should a platform feature new launches?','Clanker  ·  1,535 launches',TEAL)
    p.txt(0,28,'Weekly discovery feed',8.75,INK,True)
    for j,(u,v) in enumerate([('Observed supply','Launches per address'),('Policy choice','At most k listings per address'),('Two objectives','More listings and lower HHI')]):
        y=37+j*34
        p.box(0,y,136,25,mix(TEAL,.1) if j==1 else SOFT,r=2)
        p.txt(5,y+10,u,7.9,cash if j==1 else INK,True)
        p.txt(5,y+20,v,7.8,TEXT)
        if j!=2:p.arrow([(67,y+26),(67,y+32)],cash,.9,2.8)
    p.line([(145,22),(145,132)],GRID,.7)
    p.txt(155,28,'Pareto frontier',8.75,INK,True)
    p.txt(339,28,'636 caps',7.7,SUB,False,'right')
    p.txt(155,40,'Listing concentration  ·  HHI',7.85,SUB)
    x=lambda share:178+154*(share-.15)/.85
    y=lambda hhi:107-305*hhi
    for t in [0,.1,.2]:
        p.txt(174,y(t)+2.3,f'{t:.1f}',7.3,SUB,False,'right')
        p.rule(y(t),178,332,GRID,.55)
    for t in [.2,.4,.6,.8,1]:
        p.txt(x(t),118,f'{t:.0%}',7.3,SUB,False,'center')
    p.txt(255,130,'Share eligible for listing',7.8,INK,True,'center')
    pts=[(x(n/N),y(s/n**2)) for k,n,s in frontier.cap_curve({int(t):v for t,v in hist['clanker'].items()})]
    p.line(pts,cash,1.65)
    p.txt(183,57,'Broader coverage',7.6,SUB)
    p.arrow([(183,62),(245,62)],SUB,.75,3)
    p.txt(191,76,'Lower HHI',7.6,SUB)
    p.arrow([(184,70),(184,92)],SUB,.75,3)
    for i,point in enumerate([ch['80'],ch['90'],raw]):
        u,v=x(point['coverage']),y(point['hhi'])
        p.point(u,v,['circle','diamond','square'][i],[cash,orange,purple][i],3.2)
    p.line([(348,22),(348,132)],GRID,.7)
    p.txt(357,28,'Coverage targets',8.75,INK,True)
    for x0,title in [(368,'Target'),(423,'Cap'),(464,'Listed'),(504,'HHI')]:
        p.txt(x0,43,title,7.65,SUB,True,'left' if x0==368 else 'right')
    for i,(key,pt,col,shape) in enumerate([('80%',ch['80'],cash,'circle'),('90%',ch['90'],orange,'diamond'),('100%',raw,purple,'square')]):
        yy=59+16*i
        p.point(360,yy-2.5,shape,col,2.7)
        p.txt(368,yy,key,8,col,True)
        p.txt(423,yy,str(pt['k']) if i!=2 else 'None',7.9,INK,False,'right')
        p.txt(464,yy,f"{pt['retained']:,}",7.95,INK,False,'right')
        p.txt(504,yy,f"{pt['hhi']:.3f}",7.95,col,True,'right')
    p.rule(98,357,504)
    p.txt(357,112,'At 90% coverage, the top share',7.9,TEXT)
    p.txt(357,126,f"falls from {raw['k']/N:.2%} to {ch['90']['k']/ch['90']['retained']:.2%}.",8.6,orange,True)
    p.rule(139)
    p.txt(0,152,'What would count as a better market?',8.35,INK,True)
    p.txt(0,165,'Test whether more tokens keep trading on day two and whether exposure reaches a wider range of issuers.',8.1,TEXT)
    p.txt(504,152,'Eligibility only  ·  On-chain entry stays fixed',7.75,SUB,True,'right')
    (out/'search.json').write_text(json.dumps(policy_search.search(r),indent=2)+'\n')
    p.finish()

def run(out):
    inputs=ROOT/'hub/dataset'
    out.mkdir(parents=True,exist_ok=True)
    for part in ['layouts','plates','panels']:(out/part).mkdir(exist_ok=True)
    clock(out)
    network(out,data('gallery_data.json'))
    for key,fn,draw in [('rule_terms',rule_terms.calculate,explanation),('forecast',forecast.estimate,prediction),
                         ('fig6e',fig6e.collect,contrasts),('fee_floor',fee_floor.compute,decision)]:
        results=json.loads(json.dumps(fn(inputs),default=lambda val:val.tolist() if hasattr(val,'tolist') else float(val),allow_nan=False))
        (out/(key+'.json')).write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
        draw(out,results)
    assemble_sheet(out,'fig_inquiry_examples',[('6a',0,0,504),('6b',0,119,243),('6c',261,119,243),
        ('6d',0,282,243),('6e',261,282,243),('6f',0,469,504)])
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    run(parser.parse_args().output)
