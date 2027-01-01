"""Create both Web3AI4IO covers using released aggregates, without external assets.

python3 docs/build_hero.py --dataset hub/dataset --output docs
"""
import argparse
import csv
from html import escape
from pathlib import Path
from xml.etree import ElementTree


def measures(root):
    def read(name):
        with (root/'products'/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
            return list(csv.DictReader(f))
    tokens=[r for r in read('token_age') if r['age_h']=='24']
    others=sum(r['active_ex_creation']=='yes' for r in tokens)
    active=sum(r['active']=='yes' for r in tokens)
    assert (others,active,len(tokens))==(84,168,210)
    hours=read('temporal_hours')
    total=sum(int(r['launches']) for r in hours)
    links=sum(int(r['edges']) for r in hours)
    platforms=['pump.fun','clanker','four.meme']
    regular={r['platform']:float(r['all_days_share']) for r in read('participation')}
    weeks=[100*regular[p] for p in platforms]
    events=read('calendar_event')
    def window(p,after):
        rows=[r for r in events if r['event']=='cpi' and r['platform']==p and (int(r['minute'])>=0)==after]
        assert len(rows)==600
        return sum(int(r['launches']) for r in rows)
    change=[100*(window(p,True)/window(p,False)-1) for p in platforms]
    assert (total,links,len(events))==(367373,167136,12240)
    return total,links,len(events),others,active,len(tokens),weeks,change


def render(data,phone):
    total,links,minutes,other,active,n,shares,delta=data
    W,H=(410,1234) if phone else (1220,628)
    navy='#0a2031'; paper='#f1f9fb'; soft='#bdd0da'; grid='#345163'
    mint,violet,apricot='#69e3ce','#c5b1ff','#ffba7c'
    desc=(f'{total:,} launches on three blockchains. In the pilot, {other} of {n} tokens traded outside the creation transaction on day one. '
          f'Addresses active on all seven days issued {shares[1]:.1f}% of Clanker launches. Windows spanning ten hours on each side of the US CPI release show a {delta[0]:.1f}% increase in Pump.fun launches.')
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">',
         '<title id="title">Web3AI4IO · Market entry, structure and dynamics</title>',
         f'<desc id="desc">{escape(desc)}</desc>',
         '<style>text{font-family:Arial,"Liberation Sans",sans-serif;font-variant-numeric:tabular-nums}.serif{font-family:Georgia,"Liberation Serif",serif}</style>',
         f'<rect width="{W}" height="{H}" rx="15" fill="{navy}"/>']
    def txt(x,y,s,sz,c=paper,w=400,align='start',style='',space=0):
        svg.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{sz}" font-weight="{w}" text-anchor="{align}" class="{style}" letter-spacing="{space}">{escape(str(s))}</text>')
    def line(x,y,X,Y,c=grid,w=1):
        svg.append(f'<path d="M{x:g} {y:g} L{X:g} {Y:g}" stroke="{c}" stroke-width="{w}" />')
    def dot(x,y,r,c):
        svg.append(f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{c}"/>')
    pad=24 if phone else 34
    # Five offset strata make one custom project mark.
    svg.append(f'<g transform="translate({pad} {19 if phone else 27}) scale({0.78 if phone else 1})">')
    for j in range(4,-1,-1):
        svg.append(f'<path d="M0 {15+8*j}l31 -14 31 14-31 14Z" fill="{[mint,"#53bcb5","#4498a0","#3e7a8b","#355e78"][j]}" stroke="{navy}" stroke-width="2"/>')
    svg.append('</g>')
    txt(pad+(61 if phone else 78),57 if phone else 77,'Web3AI4IO',42 if phone else 53,paper,700,space=-1.8)
    if phone:
        txt(pad,98,'How do token markets take shape?',25,paper,400,style='serif')
        txt(pad,132,f'{total:,} launches · 3 blockchains',20,mint,700)
        txt(pad,157,'8–14 October 2026   ·   UTC',17,soft)
        line(pad,176,W-pad,176)
    else:
        txt(W-34,52,'How do token markets take shape?',38,paper,400,'end','serif')
        txt(W-34,88,f'{total:,} launches   ·   3 blockchains   ·   8–14 October 2026 UTC',21,soft,400,'end')
        line(pad,115,W-pad,115)
    layers=['Token information','Token economics','Social sentiment','Applications','Macroeconomic environment']
    if phone:
        txt(pad,201,'FIVE DATA LAYERS',15,mint,700,space=1.6)
        for j,(x,y) in enumerate([(24,229),(217,229),(24,255),(217,255),(24,281)]):
            txt(x,y,str(j+1),16,mint,700); txt(x+19,y,layers[j],17,soft)
        line(pad,301,W-pad,301)
    else:
        txt(pad,147,'FIVE DATA LAYERS',16,mint,700,space=1.7)
        txt(W-pad,147,'TWO PANELS AND TEMPORAL NETWORKS',16,soft,700,'end',space=1.6)
        for j,x in enumerate([34,264,485,706,895]):
            txt(x,185,'0'+str(j+1),17,mint,700)
            txt(x+31,185,layers[j],20,paper)
        line(pad,207,W-pad,207)
    for i,(title,product,colour) in enumerate(zip(
            ['Market entry','Market structure','Market dynamics'],
            ['Token-age panel','Temporal networks','Calendar-event panel'],[mint,violet,apricot])):
        x=pad if phone else [34,438,842][i]
        top=(301+i*311) if phone else 208
        if i:
            if phone:line(24,top,386,top)
            else:line(x-34,232,x-34,600)
        svg.append(f'<g transform="translate({x} {top})">')
        width=362 if phone else 344
        y=40 if phone else 57
        txt(0,y,title,32 if phone else 36,paper,400,style='serif',space=-0.5)
        txt(0,y+29,product,19 if phone else 21,colour,700)
        offset=y+59 if phone else y+72
        def label(Y,s):
            txt(0,Y,s,17 if phone else 19,soft)
        labels=[['First 24 hours · 210 pilot tokens','One dot per token'],
                ['Share of launches by addresses','that issued on all seven days'],
                ['Launches after vs before US CPI','10 hours each side · 14 October']][i]
        label(offset,labels[0]);label(offset+23,labels[1])
        cy=offset+(43 if phone else 51)
        if i==0:
            # Exactly one dot per pilot token. Each row represents 21 tokens.
            spacing=9.5 if phone else 12
            for j in range(n):
                dot(5+(j%21)*(width-10)/20,cy+5+(j//21)*spacing,3.5 if phone else 4.2,
                    colour if j<other else '#8aa9b8' if j<active else '#496274')
            pos=cy+10*spacing+(17 if phone else 20)
            for j,(a,s,c) in enumerate([(other,'traded outside creation',colour),(active-other,'traded only at creation','#b1c6d2'),(n-active,'had no observed trade','#b1c6d2')]):
                dot(5,pos+23*j-5,4,colour if j==0 else '#8aa9b8' if j==1 else '#496274')
                txt(19,pos+23*j,f'{a} {s}',16 if phone else 19,c,700 if j==0 else 400)
        else:
            step=38 if phone else 45
            vals=shares if i==1 else delta
            left=104
            right=width-75
            for j,k in enumerate(['Pump.fun','Clanker','Four.meme']):
                yy=cy+j*step+11
                txt(0,yy+6,k,17 if phone else 18,paper)
                val=vals[j]
                if i==1:
                    line(left,yy,right,yy,grid,12)
                    line(left,yy,left+(right-left)*val/100,yy,colour,12)
                else:
                    origin=left+(right-left)/7
                    if not j:line(origin,yy-15,origin,yy+step*2+15,soft,1.2)
                    line(left,yy,right,yy,grid,1.4)
                    end=origin+(right-left)*val/70
                    line(origin,yy,end,yy,colour,3)
                    dot(end,yy,6,colour)
                show=f'{val:.2f}%' if i==1 else f'{val:+.1f}%'.replace('-','−')
                txt(width,yy+6,show,18 if phone else 19,colour,700,'end')
            pos=cy+step*3+(10 if phone else 16)
            if i==1:
                txt(0,pos,f'{links:,} address–hour links',18 if phone else 19,colour,700)
                txt(0,pos+24,'One week of issuance',17 if phone else 19,soft)
            else:
                txt(0,pos,f'{minutes:,} platform-minutes',18 if phone else 19,colour,700)
                txt(0,pos+24,'Two events · CPI shown here',17 if phone else 19,soft)
        svg.append('</g>')
    svg.append('</svg>')
    output='\n'.join(svg)+'\n'
    ElementTree.fromstring(output)
    return output


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset',type=Path,default=Path('hub/dataset'))
    parser.add_argument('--output',type=Path,default=Path('docs'))
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    for small,file in [(False,'hero.svg'),(True,'hero-mobile.svg')]:
        (args.output/file).write_text(render(measures(args.dataset),small),encoding='utf-8')
