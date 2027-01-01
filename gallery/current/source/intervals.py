"""Three new figure components link the clocks and the concentration statistics to observations."""
from visual import *
def read(name):
    with (BASE.parent/'derived'/(name+'.csv')).open() as f:return list(csv.DictReader(f))
def clocks(out):
    a=read('age_summary');t=read('frequency_by_event')
    assert sum(int(r['N'])for r in a)==18672
    p=Panel(out,'4f',HALF,126)
    p.title('f','Two ways to locate an observation')
    p.txt(0,27,'Token age',8.55,TEAL,True)
    p.txt(225,27,'Same token over time',7.85,SUB,False,'right')
    p.arrow([(6,41),(224,41)],TEAL,1.05,3.9)
    for j,x in enumerate([8,74,140,206]):
        p.dot(x,41,2.9,TEAL);p.txt(x+(3 if not j else 0),54,['0 h','24 h','48 h','72 h'][j],7.65,INK,True,'center')
    p.txt(0,66,'Creation sets age zero. First retrieval can lag.',7.8,SUB)
    p.txt(0,80,'Calendar event',8.5,PLUM,True)
    p.txt(225,80,'Now  ·  entry on fixed platforms',7.8,SUB,False,'right')
    p.arrow([(6,94),(224,94)],PLUM,1.05,3.9)
    for x,label in [(14,'−24 h'),(111,'Notice minute'),(210,'+24 h')]:
        p.point(x,94,'square' if x!=111 else 'diamond',PLUM,2.9)
        p.txt(x,108,label,7.7,INK,True,'center')
    p.txt(0,121,'Next  ·  follow pre-existing pools through the event.',7.75,SUB)
    p.finish()
    p=Panel(out,'4g',HALF,126)
    p.title('g','How often is there no launch?')
    p.txt(0,27,'Empty intervals around the Base notice (%)',7.8,SUB)
    for j,w in enumerate(['1 s','1 min','15 min','1 h']):
        p.txt(78+j*42,40,w,7.8,INK,True,'center')
    for i,(n,_,c,sh) in enumerate(CHAIN):
        y=52+16*i
        p.marker_label(0,y+2.5,n,c,sh,7.55)
        for j,w in enumerate([1,60,900,3600]):
            z=next(z for z in t if z['event']=='bridge' and z['platform']==PLATFORMS[i]and int(z['seconds'])==w)
            pct=float(z['empty_pct'])
            x=78+42*j
            p.box(x-20,y-7,40,14,mix(BLUE,.04+.92*pct/100))
            p.txt(x,y+2.5,f'{pct:.2f}' if pct else '0',7.7,WHITE if pct>64 else INK,True,'center')
    p.txt(0,105,'Same 48 h at every resolution',7.85,SUB)
    p.txt(226,105,'UTC',7.6,SUB,True,'right')
    p.txt(0,121,'Zero counts require verified coverage.',7.75,SUB)
    p.finish()

def network(out):
    """Three equally scaled address–day networks. No strokes for zero-count cells."""
    p=Panel(out,'5a3-key',FULL,28)
    p.title('a3','Measurement  /  When did the two busiest addresses issue tokens?','8–14 Oct 2026',TEAL)
    p.txt(0,25,'A and B rank weekly output. Circles mark UTC dates.',7.85,SUB)
    p.txt(205,25,'Launches per link',7.85,INK,True)
    widths=(.8,1.6,2.9,4.9)
    for x,lab,lw in zip([282,317,360,421],['1–9','10–99','100–999','1,000+'],widths):
        p.line([(x,22.5),(x+10,22.5)],SUB,lw)
        p.txt(x+15,25,lab,7.85,TEXT)
    p.finish()
    rows=read('address_day_edges')
    cuts=lambda v:sum(v>=q for q in [10,100,1000])
    for j,(name,_,col,sh) in enumerate(CHAIN):
        sub=[r for r in rows if r['platform']==PLATFORMS[j]]
        p=Panel(out,'5a3-'+str(j+1),152,91)
        p.box(.25,1,151.5,88.8,mix(col,.046),mix(col,.34),.5,4)
        p.point(8,8.1,sh,col,2.65)
        p.txt(15,10.85,name,8.6,INK,True)
        total=sum(int(r['launches'])for r in sub)
        p.txt(146,10.85,f'A + B   {total:,}',7.85,SUB,True,'right')
        # Rank A and B sit on opposite sides of the date row, avoiding any crossing.
        # Ports divide each rank node into seven chronological destinations.
        for rank,side in [(1,-1),(2,1)]:
            rset=sorted([r for r in sub if int(r['rank'])==rank],key=lambda z:z['day'])
            assert len(rset)==7
            for i,row in enumerate(rset):
                n=int(row['launches'])
                if n==0:continue
                x=76+5.45*(i-3); dest=76+20.95*(i-3)
                y=50+side*19.8
                p.curve([x,y,x,50+side*14.8,dest,50+side*19.8,dest,50+side*9.25],mix(col,.90),widths[cuts(n)])
        for i in range(7):
            x=76+20.95*(i-3)
            p.dot(x,50,8.45,WHITE,col,.85)
            p.txt(x,52.3,str(8+i),8.05,INK,True,'center')
        for rank,side in [(1,-1),(2,1)]:
            wk=next(int(r['week_total'])for r in sub if int(r['rank'])==rank)
            y=50+side*28.4
            p.box(50,y-7.7,52,15.4,INK,r=3)
            p.txt(76,y+2.45,('A' if rank==1 else 'B')+f'   {wk:,}',8.25,WHITE,True,'center')
        p.finish()


def validate(out):
    with (BASE.parent/'pilot/observed/coverage.json').open() as f:pilot=json.load(f)
    ext=data('external-check.json')
    p=Panel(out,'V1',FULL,128)
    p.title('a','Which records document exchange?','Section 5.1   /   210 sampled launches')
    p.txt(0,29,'Creation verified',8.1,SUB,True)
    p.box(99,22,9,7,TEAL);p.txt(112,29,'Trade at creation',7.85,TEXT)
    p.box(195,22,9,7,PLUM);p.txt(208,29,'Found later',7.85,TEXT)
    p.box(272,22,9,7,GRID);p.txt(285,29,'Unresolved',7.85,TEXT)
    p.txt(467,29,'Any trade by day 7',7.8,INK,True,'right')
    for j,(pname,chain,c,sh)in enumerate(CHAIN):
        r=pilot[PLATFORMS[j]]
        y=47+23*j
        assert int(r['same_at_second_read'])==70
        p.marker_label(0,y+3,pname,c,sh,8.2)
        p.txt(86,y+3,'70',8.0,INK,True,'right')
        x=99
        for k,n in enumerate([r['launch_trade'],r['found_7d']-r['launch_trade'],70-r['found_7d']]):
            if n==0:continue
            p.box(x,y-7.8,3.76*n,15.6,[TEAL,PLUM,GRID][k])
            p.txt(x+3.76*n*.5,y+2.9,str(n),8.1,WHITE if k<2 else INK,True,'center');x+=3.76*n
        p.txt(466,y+3,str(r['found_7d'])+' / 70',8.75,INK,True,'right')
    p.txt(0,119,'A missing trade record can reflect incomplete history. A trade at creation can include a creator purchase.',8.05,SUB)
    p.finish()
    p=Panel(out,'V2',FULL,177)
    p.title('b','Where do external sources agree?','Section 5.2   /   8–14 October 2026')
    p.txt(0,31,'Evidence for launch records',8.7,INK,True)
    p.txt(197,31,'Absolute price gap at the end of each UTC day (bp)',8.45,INK,True)
    p.line([(180,24),(180,166)],GRID,.8)
    for j,(n,_,c,sh) in enumerate(CHAIN):
        y=53+43*j
        p.marker_label(0,y,n,c,sh,8.2)
        p.txt(167,y,['7 / 7 days','10 / 10 pages','Manager only'][j],8.45,INK,True,'right')
        p.txt(0,y+14,['Counts agree on every date','Address and date agree in sample','Contract scope, no count check'][j],7.9,SUB)
    a=ext['market']['absolute_basis_points']
    assert len(a)==21
    for j in range(7):
        p.txt(266+30.7*j,49,str(j+8),7.85,INK,True,'center')
    for i,pair in enumerate(['SOL/USDT','ETH/USDC','BNB/USDC']):
        y=65+20*i
        p.txt(197,y+2.9,pair,7.85,TEXT,True)
        for j in range(7):
            v=a[f'2026-10-{j+8:02} '+pair];x=266+30.7*j
            p.box(x-14.8,y-9.4,29.6,18.8,mix(BLUE,.06+.9*v/11))
            p.txt(x,y+2.75,f'{v:.2f}',7.85,WHITE if v>6.5 else INK,True,'center')
    p.txt(197,133,'Median  2.87 bp',8.45,INK,True);p.txt(466,133,'Maximum  10.44 bp',8.45,INK,True,'right')
    p.lines(197,150,['Reference markets only. Daily agreement cannot verify','an intraday path or the price of an individual launch.'],7.9,SUB,leading=11)
    p.finish()
    p=Panel(out,'V3',FULL,125)
    p.title('c','What can another reader reconstruct?','Section 5.3   /   Frozen tables')
    p.txt(0,30,'One square per table',8.25,SUB,True)
    for j,(lab,N) in enumerate([('Core',15),('Ecosystem',27)]):
        y=48+22*j;p.txt(0,y+3,lab,8.2,INK,True)
        for i in range(N):
            x=59+12.1*i
            p.box(x,y-5,10,10,TEAL if j==0 or i<25 else BLUE if i==25 else CORAL)
        p.txt(466,y+3,str(N)+' tables',8.05,INK,True,'right')
    for i,(x,label,col) in enumerate([(0,'40 exact file matches',TEAL),(130,'1 within tolerance',BLUE),(254,'1 exact mismatch in a BNB return',CORAL)]):
        p.box(x,89,8,8,col);p.txt(x+13,96,label,8.05,TEXT)
    p.txt(0,117,'All 74 plotted values agree with the four source panels. Six market input files were held fixed.',8.05,SUB)
    p.finish()
    place(out,'fig_validation',[('V1',0,0),('V2',0,139),('V3',0,327)])
