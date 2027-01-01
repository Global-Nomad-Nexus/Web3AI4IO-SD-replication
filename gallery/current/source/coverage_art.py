import intervals
"""Four checks retain all 74 quantities in the authors' original plots."""
import math
from visual import *

def schematic(out):
    p=Panel(out,"4a",FULL,124)
    p.title("a","From a successful creation to its economic context","8–14 October 2026  ·  UTC")
    for x,s in [(0,'Creation evidence'),(146,'Launch registry'),(292,'How other records connect')]:
        p.txt(x,30,s,8.4,SUB,True)
    for i,(name,chain,col,sh) in enumerate(CHAIN):
        y=47+29*i
        p.point(3,y-2.3,sh,col,2.85)
        p.txt(11,y,name+'  /  '+chain,8.15,INK,True)
        p.txt(11,y+10,['Committed instruction','Factory event','Token manager event'][i],7.75,SUB)
        p.arrow([(103,y+1),(111,y+1),(133,77+(i-1)*12),(142,77+(i-1)*12)],col,1.1)
    p.box(145,46,104,63,mix(TEAL,.08),r=3)
    p.semantic('cube',156,57,12,TEAL)
    p.txt(166,60,'One launch',8.65,INK,True)
    p.lines(152,74,['Token and event IDs','Chain and platform','Creation time in UTC'],7.95,INK,leading=11.5)
    rows=[('Token metadata','Match historical IDs to requests and fields.'),
          ('Prediction markets','Check outcome, validity and price time.'),
          ('Market conditions, news and rules','Select by date and scope across L2–L5.')]
    for i,(label,desc) in enumerate(rows):
        col=[TEAL,BLUE,SUB][i]
        y=47+i*29
        p.arrow([(252,77+(i-1)*12),(261,77+(i-1)*12),(277,y+1),(287,y+1)],col,1.1)
        p.txt(292,y,label,8.2,INK,True)
        p.txt(292,y+10,desc,7.8,SUB)
    p.finish()

def counts(out,src):
    p=Panel(out,"4b",HALF,160)
    p.title("b","Daily launches")
    for x,(name,chain,col,sh) in zip([0,78,146],CHAIN):
        p.marker_label(x,27,name,col,sh,8)
    X=lambda i:31+i*31.25
    Y=lambda v:129-(math.log10(v)-2)*30.4
    for j in range(2,6):
        y=Y(10**j)
        p.rule(y,24,225)
        p.txt(20,y+2.6,['100','1k','10k','100k'][j-2],7.55,SUB,False,'right')
    for i in range(7):
        p.txt(X(i),140,str(8+i),7.5,SUB,False,'center')
    for k,(_,_,col,sh) in zip(['solana:mainnet','eip155:8453','eip155:56'],CHAIN):
        pts=[(X(i),Y(src[k][f'2026-10-{8+i:02}'])) for i in range(7)]
        p.line(pts,col,1.25)
        for x,y in pts:p.point(x,y,sh,col,2.45,True,1.2)
    p.txt(0,154,'October 2026, UTC  ·  logarithmic count scale',7.65,SUB)
    p.finish()

def markets(out,src):
    p=Panel(out,'4c',HALF,160)
    p.title('c','Prediction markets by topic')
    for x,s,col,shape,op in [(0,'Reviewed',SUB,'circle',True),(73,'With prices',BLUE,'circle',False),(155,'Eligible',TEAL,'diamond',False)]:
        p.point(x+3,24.5,shape,col,2.7,op)
        p.txt(x+10,27,s,7.8)
    X=lambda v:64+5.96*v
    for v in [0,5,10,15,20,25]:
        p.line([(X(v),34),(X(v),130)],GRID,.5)
        p.txt(X(v),140,str(v),7.5,SUB,False,'center')
    for i,(k,s) in enumerate(zip(['macro','solana','bnb','base_token','pump_listing','pump_revenue','pump_sale'],
                     ['Macro','Solana','BNB','Base token','Pump listing','Pump revenue','Pump sale'])):
        y=40+i*14
        p.txt(54,y+2.5,s,7.6,TEXT,False,'right')
        rev,hist,eli=[X(src[k][t]) for t in ['reviewed','with_history','eligible']]
        p.rule(y,eli,rev,HAIR,1.4)
        p.point(rev,y,'circle',SUB,3.5,True,.95)
        p.point(hist,y,'circle',BLUE,2.05)
        p.point(eli,y,'diamond',TEAL,3.35)
    p.txt(0,154,'Number of outcomes  ·  topics can overlap',7.65,SUB)
    p.finish()

def checkpoints(out,timing,states):
    p=Panel(out,'4d',HALF,155)
    p.title('d','Delay after a scheduled check')
    p.txt(0,27,'Minutes to a valid response  ·  logarithmic scale',7.65,SUB)
    X=lambda m:34+(math.log10(m)+2)*44.4
    for i,l in enumerate(['0.01','0.1','1','10','100']):
        x=X(10**(i-2))
        p.line([(x,36),(x,118)],GRID,.6)
        p.txt(x,130,l,7.6,SUB,False,'center')
    for i,t in enumerate(['T0','T24','T48','T72']):
        mn,a,m,b,mx=[X(timing[t][q]) for q in ['min','q1','median','q3','max']]
        y=45+21*i
        p.txt(0,y+2.6,t,7.95,INK,True)
        p.rule(y,mn,mx,SUB,.8)
        for x in [mn,mx]:p.line([(x,y-3),(x,y+3)],SUB,.85)
        p.box(a,y-5,b-a,10,mix(BLUE,.16),BLUE,.9)
        p.line([(m,y-5),(m,y+5)],INK,1.35)
    p.txt(0,147,'Boxes show the middle 50% of observed delays.',7.6,SUB)
    p.finish()
    p=Panel(out,'4e',HALF,155)
    p.title('e','Metadata retrieval at each check')
    for x,col,title in [(0,TEAL,'Observed'),(68,AMBER,'Request failed'),(146,CORAL,'Parse / evidence')]:
        p.box(x,21.3,6,6,col)
        p.txt(x+9,27,title,7.65)
    for i,t in enumerate(['T0','T24','T48','T72']):
        row=states[t]
        good,fail,other=[int(row[z]) for z in ['observed','request_failed','parse_failed']]
        assert good+fail+other==4668
        y=45+21*i
        p.txt(0,y+2.6,t,7.95,INK,True)
        # The 3 failures in the final category are drawn at their true width.
        x=23
        for n,col in zip([good,fail,other],[TEAL,mix(AMBER,.6),CORAL]):
            w=n*123/4668
            p.box(x,y-5.8,w,11.6,col)
            x+=w
        p.txt(78,y+2.7,f'{good:,}',7.95,WHITE,True,'center')
        p.rule(y,147,153,HAIR,.7)
        p.txt(174,y+2.65,str(fail),8.15,INK,True,'right')
        p.txt(216,y+2.65,str(other),8.15,CORAL,True,'right')
    p.txt(23,130,'0',7.5,SUB,False,'center')
    p.txt(84.5,130,'50',7.5,SUB,False,'center')
    p.txt(146,130,'100%',7.5,SUB,False,'center')
    p.txt(167,130,'Req.',7.5,SUB,False,'center')
    p.txt(212,130,'Other',7.5,SUB,False,'center')
    p.txt(0,147,'4,668 scheduled checks at each token age',7.6,SUB)
    p.finish()

def build(out):
    vals=records('paper_panel_values.csv')
    tables={}
    for row in vals:
        tables.setdefault(row['panel'],{}).setdefault(row['series'],{})[row['statistic']]=float(row['value'])
    assert sum(len(item) for panel in tables.values() for item in panel.values())==len(vals)==74
    schematic(out)
    counts(out,tables['fig2_creation_activity'])
    markets(out,tables['fig3_market_coverage'])
    checkpoints(out,tables['fig4_checkpoint_timing'],tables['fig5_metadata_coverage'])
    intervals.clocks(out)
    place(out,'fig_coverage_gallery',[('4a',0,0),('4b',0,131),('4c',242,131),('4d',0,296),('4e',242,296),('4f',0,457),('4g',242,457)])

