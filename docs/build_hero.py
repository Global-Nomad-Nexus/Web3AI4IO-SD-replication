"""Draw the two native SVG covers from the paper-edition public CSVs.

Run from the checkout root with Python 3.9 or later, no third-party dependencies.
    python3 docs/build_hero.py --dataset hub/dataset --output docs
Reading order follows Figures 4–6. Topic labels refer to the worked examples in
gallery/figure6, including the simulated weekly cap, not a deployed policy.
"""
import argparse
import csv
from html import escape
from pathlib import Path
from xml.etree import ElementTree


def measurements(root):
    def rows(file):
        with (root / (file+'.csv')).open(encoding='utf-8-sig', newline='') as f:
            return list(csv.DictReader(f))

    platform=['pump.fun', 'clanker', 'four.meme']
    pilot=[r for r in rows('products/token_age') if r['age_h']=='24']
    active=sum(r['active']=='yes' for r in pilot)
    other=sum(r['active_ex_creation']=='yes' for r in pilot)
    assert (other,active,len(pilot))==(84,168,210)
    hours=sorted(rows('products/temporal_hours'),key=lambda r:r['hour_utc'])
    launches=[[int(r['launches']) for r in hours if r['platform']==p] for p in platform]
    assert all(len(h)==168 for h in launches)
    assert [sum(h) for h in launches]==[330061,1535,35777]
    links=sum(int(r['edges']) for r in hours)
    repeat={r['platform']:float(r['all_days_share']) for r in rows('products/participation')}
    weekly=[100*repeat[p] for p in platform]
    events=rows('products/calendar_event')
    def count(p,after):
        vals=[int(r['launches']) for r in events if r['event']=='cpi'
              and r['platform']==p and (int(r['minute'])>=0)==after]
        assert len(vals)==600
        return sum(vals)
    change=[100*(count(p,True)/count(p,False)-1) for p in platform]
    assert (links,len(events))==(167136,12240)
    layers=list(dict.fromkeys(r['group'] for r in rows('metadata/source_to_products')
                              if r['layer'] in ('L1','L2','L3','L4','L5')))
    assert len(layers)==5
    disciplines=['Computer science','Economics','Behavioural science','Finance','Network science']
    modes=['Measurement','Explanation','Prediction','Causal inference','Optimisation']
    assert set(disciplines)=={r['discipline'] for r in rows('examples/disciplines')}
    assert set(modes)=={r['inquiry'] for r in rows('examples/inquiry')}
    return launches,links,len(events),other,active,len(pilot),weekly,change,layers,disciplines,modes


def render(data,phone):
    launches,links,minutes,other,active,n,shares,delta,layers,disciplines,modes=data
    total=sum(map(sum,launches))
    W,H=(380,1995) if phone else (960,950)
    P=17 if phone else 25
    R=W-P
    bg='#08151f'; ink='#f2f8fb'; soft='#c0d2dd'; muted='#9fbbcc'; grid='#2b4658'
    mint,violet,amber='#65efd7','#c5adff','#ffb779'
    colors=[mint,violet,amber]
    desc=(f'{total:,} launches on three blockchains. In the pilot, {other} of {n} tokens traded outside the creation transaction on day one. '
          f'Addresses active on all seven days issued {shares[1]:.1f}% of Clanker launches. Pump.fun launches rose {delta[0]:.1f}% in the ten hours after US CPI news compared with the preceding ten. '
          'Five disciplines and five modes of inquiry use the same three products. The framework combines measurement, offline replication and governance.')
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">',
         '<title id="title">Web3AI4IO · How do token markets form?</title>',
         f'<desc id="desc">{escape(desc)}</desc>',
         '<style>text{font-family:Arial,"Liberation Sans",sans-serif;font-variant-numeric:tabular-nums}.book{font-family:Georgia,"Liberation Serif",serif}.lean{font-family:Georgia,"Liberation Serif",serif;font-style:italic}</style>',
         '<defs><radialGradient id="space"><stop stop-color="#103341"/><stop offset="1" stop-color="#08151f"/></radialGradient>']
    for j,c in enumerate(colors):
        out.append(f'<linearGradient id="sky{j}" x2="0" y2="1"><stop stop-color="{c}" stop-opacity=".7"/><stop offset="1" stop-color="{c}" stop-opacity=".02"/></linearGradient>')
    out+=['</defs>', f'<rect width="{W}" height="{H}" rx="14" fill="{bg}"/>']
    def text(x,y,s,size=16,c=ink,bold=False,end=False,style='',tracking=0):
        out.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}" font-weight="{700 if bold else 400}" text-anchor="{"end" if end else "start"}" class="{style}" letter-spacing="{tracking}">{escape(str(s))}</text>')
    def path(d,c='none',w=1,f='none',alpha=1):
        out.append(f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="{f}" opacity="{alpha}" stroke-linejoin="round"/>')
    def ln(x,y,u,v,c=grid,w=1):
        path(f'M{x:g} {y:g}L{u:g} {v:g}',c,w)
    def dot(x,y,r,c):
        out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{c}"/>')
    def tag(x,y,s):
        text(x,y,s.upper(),15 if phone else 16,mint,True,tracking=1.15)
    def section(y,name,extra=''):
        ln(P,y-24,R,y-24)
        tag(P,y,name)
        if extra:text(R,y,extra,16,muted,False,True)
    def group(x,y):
        out.append(f'<g transform="translate({x} {y})">')
    def end():
        out.append('</g>')

    # The topographic traces are the actual 168 hourly counts in chronological
    # order. The filled trace shows each series scaled to its own seven-day peak.
    x0=P if phone else 377
    top=179 if phone else 36
    step=41 if phone else 53
    width=R-x0
    out.append(f'<ellipse cx="{x0+width/2}" cy="{top+step*1.5}" rx="{width/2}" ry="{step*1.88}" fill="url(#space)"/>')
    text(x0,top-8,'Hourly launches',15 if phone else 16,ink,True)
    text(x0+(121 if phone else 156),top-8,'Scaled by peak' if phone else 'Each chain scales to its peak',15 if phone else 16,muted)
    text(R,top-8,'Week total' if phone else 'Weekly total',15 if phone else 16,ink,True,True)
    for j,(chain,series,c) in enumerate(zip(['Solana','Base','BSC'],launches,colors)):
        left=x0+(65 if phone else 78)
        right=R-(67 if phone else 80)
        y=top+step*(j+1)-7
        text(x0,y-4,chain,16,c,True)
        text(R,y-4,f'{sum(series):,}',16,ink,True,True)
        coords=[(left+(right-left)*i/(len(series)-1),y-(step-12)*v/max(series)) for i,v in enumerate(series)]
        ridge='M'+' '.join(f'{a:.1f} {b:.1f}' for a,b in coords)
        path(ridge+f'L{right} {y}H{left}Z',f=f'url(#sky{j})')
        for i in range(0,168,24):
            x=coords[i][0]
            ln(x,y,x,y-step+13,'#2d4c56',.75)
        for k in range(4):
            points=[(a-3*k,b+(y-b)*k*.075+k*2) for a,b in coords]
            path('M'+' '.join(f'{a:.1f} {b:.1f}' for a,b in points),c,1.5 if k==0 else .7,alpha=[1,.44,.29,.16][k])
        a,b=coords[series.index(max(series))]
        dot(a,b,3,c)
        dot(a,b,1.3,ink)
    # Five offset layers echo the explorer's project mark.
    group(P,19)
    for j in range(4,-1,-1):
        path(f'M0 {9+j*5}l19 -9 19 9-19 9Z',bg,1.6,[mint,'#4ac9bc','#3f9c9f','#337983','#2b5969'][j])
    end()
    text(P+49,49,'Web3AI4IO',33,ink,True,tracking=-1.3)
    if phone:
        text(P,84,'How do token',27,ink,True,tracking=-1)
        text(P+174,84,'markets form?',28,mint,style='lean',tracking=-.6)
        text(P,117,f'{total:,} launches across 3 blockchains',17,ink,True)
        text(P,140,'8–14 October 2026 UTC',16,soft)
    else:
        text(P,98,'How do token',44,ink,True,tracking=-1.7)
        text(P,142,'markets form?',50,mint,style='lean',tracking=-1.5)
        text(P,175,f'{total:,} launches across 3 blockchains',17,ink,True)
        text(P,198,'8–14 October 2026 UTC',16,soft)
    section(339 if phone else 243,'Five data layers')
    for i,label in enumerate(layers):
        x,y=([(P,367),(193,367),(P,393),(193,393),(P,419)] if phone else [(x,272) for x in [P,207,390,562,697]])[i]
        text(x,y,str(i+1),16,mint,True)
        text(x+18,y,label,16,ink)

    # All three data products use their own unit. The network bars are shares of
    # launches, not shares of addresses. Only the CPI event is plotted here.
    section(459 if phone else 316,'Three data products','' if phone else 'Two panels and temporal networks')
    for j,c in enumerate(colors):
        x=P if phone else [P,340,655][j]
        top=475+303*j if phone else 329
        w=R-P if phone else 280
        if j and phone:ln(P,top-7,R,top-7)
        if j and not phone:ln(x-18,top+4,x-18,top+279)
        group(x,top)
        text(0,27,['Market entry','Market structure','Market dynamics'][j],29,ink,style='book',tracking=-.4)
        text(0,54,['Token-age panel','Temporal networks','Calendar-event panel'][j],18,c,True)
        text(0,77,[f'{n} pilot tokens · 72 hours',f'{links:,} address–hour links',f'{minutes:,} platform-minutes · 2 events'][j],16,soft)
        if j==0:
            text(0,107,'First 24 hours · one dot per token',16,ink)
            colors0=[c,'#88aabb','#466171']
            for m in range(n):
                dot(4+(m%30)*(w-8)/29,125+9*(m//30),3.25,colors0[0 if m<other else 1 if m<active else 2])
            for k,s in enumerate([f'{other} traded outside creation',f'{active-other} traded only at creation',f'{n-active} had no observed trade']):
                dot(4,199+21*k,3.8,colors0[k])
                text(16,204+k*21,s,16,c if not k else soft,k==0)
        else:
            labels=[['Share of launches by addresses','that issued on all seven days'],['Launches after vs before US CPI','10 hours each side · 14 October']][j-1]
            for k,s in enumerate(labels):
                text(0,107+21*k,s,16,ink)
            left,right=91,w-68
            for k,p in enumerate(['Pump.fun','Clanker','Four.meme']):
                y=155+39*k
                text(0,y+6,p,16,ink)
                if j==1:
                    ln(left,y,right,y,grid,11)
                    ln(left,y,left+(right-left)*shares[k]/100,y,c,11)
                    val=f'{shares[k]:.2f}%'
                else:
                    origin=left+(right-left)/7
                    if not k:ln(origin,y-15,origin,y+93,soft)
                    ln(left,y,right,y,grid,1.5)
                    target=origin+(right-left)*delta[k]/70
                    ln(origin,y,target,y,c,3)
                    dot(target,y,5.5,c)
                    val=f'{delta[k]:+.1f}%'.replace('-','−')
                text(w,y+6,val,16,c,True,True)
        text(0,278,['Individual evolution','Collective organisation','Environmental change'][j],19,c,style='lean')
        end()
    # Independent lists, without implying that an inquiry belongs to only one field.
    measures=['Metadata retrieval time','Issuance concentration','Repeat addresses','Reference price volatility','Address–hour links']
    examples=['Time the bridge notice','Study creator rewards','Forecast hourly launches','Run a placebo test','Simulate listing caps']
    titles=['Five disciplines and their measures','Five modes of scientific inquiry']
    if not phone:
        ln(P,628,R,628)
        ln(480,645,480,793)
    for i,rows in enumerate([disciplines,modes]):
        x=P if phone or not i else 504
        y=1411+190*i if phone else 656
        if phone:ln(P,y-25,R,y-25)
        tag(x,y,titles[i])
        for j,k in enumerate(rows):
            pos=y+30+27*j
            text(x,pos,k,15 if phone else 16,ink,True)
            text(x+([160,133][i] if phone else [190,161][i]),pos,[measures,examples][i][j],15 if phone else 16,soft)
    section(1791 if phone else 837,'Three main contributions')
    heads=['Interdisciplinary measurement','Reproducible workflow','Multimodal data governance']
    copy=[['Distinguish access, participation','and concentration.'],['Repeat cross-chain comparisons','offline from saved records.'],['Record when disclosures appeared','and which markets they covered.']]
    for i,name in enumerate(heads):
        x=P if phone else [P,340,655][i]
        y=1822+58*i if phone else 877
        text(x,y,name,17,mint,True)
        if phone:
            text(x,y+22,['Compare participation and concentration.','Repeat cross-chain comparisons offline.','Track disclosure timing and scope.'][i],16,soft)
        else:
            for k,t in enumerate(copy[i]):text(x,y+25+21*k,t,16,soft)
    out.append('</svg>')
    result='\n'.join(out)+'\n'
    ElementTree.fromstring(result)
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset',type=Path,default=Path('hub/dataset'))
    parser.add_argument('--output',type=Path,default=Path('docs'))
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    series=measurements(args.dataset)
    for phone,file in [(False,'hero.svg'),(True,'hero-mobile.svg')]:
        (args.output/file).write_text(render(series,phone),encoding='utf-8')
