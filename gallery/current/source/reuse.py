"""Measurement and explanation use the archived cohort. Prediction and event contrasts use observed pilot or cohort records."""
from datetime import datetime
from visual import *
import intervals, shutil, tempfile, subprocess, sys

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
    total2=sum(int(z['launches'])for z in intervals.read('event_panel') if z['event']=='cpi')
    p.box(255,91.4,7.4,5.8,mix(BLUE,.16),BLUE,.7)
    p.txt(267,97,'Inflation release  ·  20 h',7.9,INK,True)
    p.txt(467,97,f'{total2:,} launches',7.9,TEXT,False,'right')
    p.finish()

def heading(p,letter,field,tag,col=TEAL):
    p.rule(.6,0,p.w,col,1.15)
    p.txt(0,12,letter,10.8,col,True)
    p.txt(13,12,field,9.5,INK,True)
    p.txt(p.w,12,tag,7.75,col,True,'right')

def measure(out):
    d=data('measures.json')
    p=Panel(out,'5a',HALF,84)
    heading(p,'a','Computer science','Metadata  /  Pump.fun')
    p.txt(0,24,'How soon could a reader retrieve token details?',8.35,INK,True)
    z=[r for r in intervals.read('token_age') if r['checkpoint']=='T0']
    assert len(z)==4668
    for j,t in enumerate([15,30,60,300]):
        y=34+10.6*j
        n=sum(r['state']=='observed' and float(r['actual_age_s'])<=t for r in z)
        v=n/len(z)
        p.txt(22,y+2.45,f'{t} s',7.9,TEXT,False,'right')
        p.rule(y,28,142,SOFT,4.9)
        p.rule(y,28,28+114*v,TEAL,4.9)
        p.txt(181,y+2.45,f'{n:,}',8,TEXT,False,'right')
        p.txt(225,y+2.45,f'{100*v:.1f}%',8.1,INK,True,'right')
    p.txt(0,81,'Valid first responses by age  ·  4,668 initial checks',7.85,SUB)
    p.finish()
    p=Panel(out,'5b',HALF,84)
    heading(p,'b','Economics','Issuance concentration',BLUE)
    p.txt(0,24,'How concentrated was entry?',8.35,INK,True)
    shares=lambda n:sum((v/sum(n.values()))**2 for v in n.values())
    days=[shares(n) for n in d['launches_by_day'].values()]
    total=shares({k:v['launches'] for k,v in d['creator_addresses'].items()})
    assert abs(total-.816688)<.000001
    x=lambda j:21+j*14
    y=lambda v:61-(v-.70)*137
    for tick in [.70,.80,.90]:
        p.txt(18,y(tick)+2.5,f'{tick:.2f}',7.8,SUB,False,'right')
        p.rule(y(tick),21,105)
    pts=[(x(j),y(v)) for j,v in enumerate(days)]
    p.line(pts,BLUE,1.15)
    for point in pts:p.dot(*point,1.85,BLUE)
    for j in (0,3,6):p.txt(x(j),71,str(8+j),7.8,SUB,False,'center')
    p.txt(0,81,f'Platform HHI  ·  week {total:.3f}',7.85,INK,True)
    p.txt(119,34,'Top 1% of addresses',7.9,SUB,True)
    stats={r['platform']:r for r in intervals.read('creator_indices') if r['window']=='week'}
    for i,(name,_,col,sh) in enumerate(CHAIN):
        row=stats[PLATFORMS[i]]
        pos=45+11.7*i
        p.marker_label(119,pos,name,col,sh,7.85)
        p.txt(225,pos,f"{int(row['top1_volume'])/int(row['launches']):.1%}",8.05,INK,True,'right')
    p.txt(119,81,'Share of weekly launches',7.85,SUB)
    p.finish()
    p=Panel(out,'5c',HALF,84)
    heading(p,'c','Behavioural science','Repeat activity',PLUM)
    p.txt(0,24,'How often did the same addresses return?',8.35,INK,True)
    stats={r['platform']:r for r in intervals.read('participation')}
    for x0,lab in [(98,'1 issue'),(138,'2+ days'),(180,'Overlap'),(225,'Output')]:
        p.txt(x0,36,lab,7.9,SUB,True,'right')
    for j,(name,_,col,sh) in enumerate(CHAIN):
        n=d['creator_addresses'][PLATFORMS[j]]
        rec=stats[PLATFORMS[j]]
        pos=45+j*14.5
        p.marker_label(0,pos+2.6,name,col,sh,7.85)
        for x0,v in [(98,n['one_launch']/n['addresses']),(138,int(rec['active_multiple_days'])/int(rec['active_any_day'])),(180,float(rec['mean_jaccard'])),(225,float(rec['all_days_share']))]:
            p.box(x0-37,pos-5.7,37,12.1,mix(col,.055+.35*v),r=1.4)
            p.txt(x0-3,pos+2.9,f'{100*v:.1f}%',8,INK,True,'right')
    p.finish()
    p=Panel(out,'5d',HALF,84)
    heading(p,'d','Finance','Reference markets',AMBER)
    p.txt(0,24,'How volatile were prices during the launch week?',8.35,INK,True)
    x=lambda j:17+j*21.3
    y=lambda v:66-6.7*v
    for tick in [0,2.5,5]:
        p.rule(y(tick),17,145)
        p.txt(14,y(tick)+2.35,f'{tick:g}',7.8,SUB,False,'right')
    for j in range(7):p.txt(x(j),78,str(8+j),7.8,SUB,False,'center')
    for i,(k,(_,_,col,sh)) in enumerate(zip(['SOL/USDT','ETH/USDC','BNB/USDC'],CHAIN)):
        pts=[(x(j),y(v)) for j,v in enumerate(d['daily_realised_volatility_pct'][k].values())]
        p.line(pts,col,1.05)
        for pt in pts:p.point(*pt,sh,col,2.0)
        p.marker_label(157,36+i*11,k,col,sh,7.8)
    p.txt(157,69,'Daily volatility',7.9,SUB,True)
    p.txt(157,79,'(%)  ·  October',7.8,SUB)
    p.finish()


def language(out,g):
    p=Panel(out,'6b',HALF,143)
    heading(p,'b','Explanation','Rule texts',PLUM)
    p.txt(0,28,'What do platforms say about fees?',9.05,INK,True)
    p.c.saveState()
    p.c.translate(0,-15)
    p.txt(0,27,'Statements mentioning fees',7.85,SUB)
    p.txt(225,27,'Share',7.8,SUB,True,'right')
    for i,((name,row),(_,_,col,sh)) in enumerate(zip(g['fee_mentions'].items(),CHAIN)):
        n=row['mentions'];N=row['statements']
        pos=40+i*18
        p.txt(0,pos+2.7,name,7.8,INK)
        p.rule(pos,62,148,GRID,1)
        p.rule(pos,62,62+n/N*86/.6,col,2)
        p.point(62+n/N*86/.6,pos,sh,col,3)
        p.txt(190,pos+2.7,f'{n} / {N}',7.8,SUB,False,'right')
        p.txt(225,pos+2.7,f'{n/N*100:.1f}%',8,INK,True,'right')
    for i in (0,20,40,60):
        x=62+i*86/60
        p.txt(x,94,f'{i}%',7.8,SUB,False,'center')
    p.c.restoreState()
    p.box(0,121,p.w,21,mix(PLUM,.065),r=2)
    p.txt(5,134.5,'The text records disclosure. Payments need receipts.',7.9,TEXT,False,limit=p.w-8)
    p.finish()

def network(out,g):
    p=Panel(out,'6c',HALF,143)
    heading(p,'c','Explanation','Shared outcomes',PLUM)
    p.txt(0,28,'Which forecasts span several chains?',9.05,INK,True)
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
    p.txt(5,134.5,'Five shared outcomes contribute 15 links.',7.9,TEXT,False,limit=p.w-8)
    p.finish()

def calibration(out,example):
    p=Panel(out,'6d',HALF,165)
    heading(p,'d','Prediction','Trading pilot',BLUE)
    p.txt(0,28,'Do early trade rates predict later ones?',9.05,INK,True)
    p.c.saveState()
    p.c.translate(0,-15)
    p.txt(0,27,'Share with a trade in the launch transaction',7.8,SUB)
    X=lambda u:24+118*(u-.5)/.5
    Y=lambda u:94-60*(u-.5)/.5
    for v in [.5,.75,1]:
        p.rule(Y(v),24,142)
        p.txt(21,Y(v)+2.5,f'{v*100:g}',7.8,SUB,False,'right')
        p.txt(X(v),106,f'{v*100:g}',7.8,SUB,False,'center')
    p.line([(X(.5),Y(.5)),(X(1),Y(1))],SUB,.95,[3,2])
    for j,(name,chain,col,sh) in enumerate(CHAIN):
        row=example['holdout'][PLATFORMS[j]]
        v=row['later_positive']/row['later_n']
        forecast=row['earlier_positive']/row['earlier_n']
        x=X(forecast)
        p.line([(x,Y(forecast)),(x,Y(v))],col,.8)
        p.point(x,Y(v),sh,col,3.0)
        p.marker_label(151,45+12*j,name,col,sh,7.7)
    
    p.txt(83,118,'Forecast (%)  ·  8–11 Oct',7.8,TEXT,False,'center')
    p.line([(151,79),(164,79)],SUB,.9,[3,2])
    p.txt(168,81.6,'Equality',7.8,TEXT)
    p.lines(151,98,['Vertical axis','Observed (%)','12–14 Oct'],7.8,SUB,leading=9.5)
    p.c.restoreState()
    p.box(0,143,p.w,21,mix(BLUE,.065),r=2)
    p.txt(5,156.5,'40 early and 30 later launches per platform.',7.9,TEXT,False,limit=p.w-8)
    p.finish()

def did(out,example):
    p=Panel(out,'6e',HALF,165)
    heading(p,'e','Causal inference','Event design',BLUE)
    p.txt(0,28,'Did issuance change after the notice?',9.05,INK,True)
    p.c.saveState()
    p.c.translate(0,-15)
    p.txt(0,27,'Launches per 6 h',7.8,SUB)
    vals=example['event_bins_6h']
    X=lambda j:21+18.4*j
    Y=lambda v:94-60*v/200
    for i in [0,100,200]:
        p.rule(Y(i),19,156)
        p.txt(15,Y(i)+2.3,str(i),7.8,SUB,False,'right')
    p.line([(X(3.5),34),(X(3.5),94)],INK,.9,[2,2])
    p.txt(X(3.5),27,'',7.4,SUB,False,'center')
    for j,v in [(0,'−21'),(2,'−9'),(3.5,'0'),(5,'+9'),(7,'+21')]:
        p.txt(X(j),106,v,7.8,SUB,False,'center')
    for k,y0 in [(0,81),(2,50),(1,66)]:
        name,chain,col,sh=CHAIN[k]
        v=vals[PLATFORMS[k]]
        mu=sum(v[:4])/4
        pts=[(X(i),Y(100*n/mu)) for i,n in enumerate(v)]
        p.line(pts,col,1.1)
        for pt in pts:p.point(*pt,sh,col,2.05)
        p.line([pts[-1],(167,y0-2.5)],col,.85)
        p.txt(170,y0,name,7.8,INK,True)
    p.txt(225,27,'Prior mean = 100',7.8,SUB,False,'right')
    p.txt(85,118,'Hours from Base notice',7.8,TEXT,False,'center')
    p.c.restoreState()
    p.box(0,143,p.w,21,mix(BLUE,.065),r=2)
    p.txt(5,156.5,'A causal claim needs a credible comparison.',7.9,TEXT,False,limit=p.w-8)
    p.finish()


def rl(out):
    p=Panel(out,'6f',FULL,116)
    heading(p,'f','Optimisation','Reinforcement learning design',TEAL)
    p.txt(0,28,'Can a fee policy encourage participation while limiting small-order costs?',9.05,INK,True)
    p.c.saveState()
    p.c.translate(0,-15)
    for x,icon,txt,note,col in [(0,'policy','Policy agent','Choose a permitted fee',PLUM),(333,'market','Market environment','Observe trades and costs',TEAL)]:
        p.box(x,24,135,39,mix(col,.075),r=3)
        p.semantic(icon,x+14,43.5,16,col)
        p.txt(x+28,41,txt,8.45,INK,True)
        p.txt(x+28,52,note,7.8,TEXT)
    p.arrow([(137,33),(330,33)],PLUM,1.25)
    p.txt(234,28,'Action  ·  fee for the next interval',8,INK,True,'center')
    p.arrow([(330,51),(137,51)],TEAL,1.25)
    p.txt(234,63,'Next state and reward',8,INK,True,'center')
    p.txt(234,73,'Next interval’s liquidity and the chosen measure of participation',7.8,SUB,False,'center')
    p.c.restoreState()
    p.box(0,94,p.w,21,mix(TEAL,.065),r=2)
    p.txt(5,107.5,'Evaluation requires records of fee choices and outcomes or a validated market simulator.',7.9,TEXT,False,limit=p.w-8)
    p.finish()

def networks(out):
    """Render the full registry in two linked vector panels and save their component boards."""
    src=BASE/'temporal'
    if not (src/'sample.json').exists():
        raise RuntimeError("Run source/temporal/rebuild.py on the restored registry and derived directory before rendering.")
    with tempfile.TemporaryDirectory() as scratch:
        scratch=Path(scratch)/'temporal'
        shutil.copytree(src,scratch,ignore=shutil.ignore_patterns('__pycache__','art'))
        for script in ['design','timing','assemble','explorer']:
            subprocess.run([sys.executable,str(scratch/(script+'.py'))],check=True,cwd=scratch)
        work=scratch/'art'
        for name,component in [('Core-and-concentration','5e'),('Core-through-time','A2-core')]:
            for ext in ['.pdf','.svg']:
                shutil.copyfile(work/(name+ext),out/'panels'/(component+ext))
        dest=out/'network'
        shutil.copytree(work,dest,dirs_exist_ok=True,ignore=shutil.ignore_patterns('*.png'))
        assert len(list((dest/'panels').glob('*.svg')))==23
        for item in ['rewired.csv','within.csv','dictionary.csv','rewired30.csv','rewired120.csv','within30.csv','within120.csv']:
            shutil.copyfile(src/item,dest/item)

def assemble_sheet(out,stem,parts):
    entries=[]
    for name,x,y,width in parts:
        with pdf.open(out/'panels'/(name+'.pdf')) as doc:
            height=doc[0].rect.height*width/doc[0].rect.width
        assert x>=0 and x+width<=504 and all(y>=p[2]+p[4] or x>=p[1]+p[3] or x+width<=p[1] for p in entries)
        entries.append((name,x,y,width,height))
    board=out/'layouts'/(stem+'.drawio')
    layout(out/'panels',(504,y+height),entries,board)
    plate=out/'plates'/(stem+'.pdf')
    export(board,out/'panels',plate)
    vector_svg(plate)

def build(out):
    g=data('gallery_data.json')
    evidence=data('gallery-extension.json')
    clock(out);measure(out);networks(out);language(out,g);network(out,g)
    calibration(out,evidence);did(out,evidence);rl(out)
    assemble_sheet(out,'fig_reuse_gallery',[('5a',12,0,231),('5b',261,0,231),('5c',12,90,231),('5d',261,90,231),('5e',0,180,504)])
    assemble_sheet(out,'fig_inquiry_examples',[('6a',0,0,504),('6b',0,125,243),('6c',261,125,243),('6d',0,293,243),('6e',261,293,243),('6f',0,485,504)])
    assemble_sheet(out,'fig_core_timing',[('A2-core',0,0,504)])
