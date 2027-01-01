"""Original seven questions, layer memberships and follow-up requirements."""
from visual import *
ROWS=[
 ('Platform strategy',['What advantage survives when a launch','is copied within minutes?'],[1,4],[0,2],[]),
 ('Platform strategy',['Do new rules attract new creators or','move existing ones between platforms?'],[1,3,4],[1,2],['Activation','times']),
 ('Economics',['Can many creators participate while a','few account for most launches?'],[1,4],[2],['Funding','links']),
 ('Economics',['Does faster settlement broaden entry','or favour faster traders?'],[1,2,3],[0,1,2],[]),
 ('Finance',['Does economic news change the supply','of speculative assets or only prices?'],[1,2,5,6],[1],[]),
 ('Sociology and communication',['Where do memes first appear on-chain,','and how do they cross languages?'],[1,3],[1],['Social','posts']),
 ('Computer science',['Can creation records reveal coordination','before trading begins?'],[1],[0],['Funding','links'])]
def build(out):
    p=Panel(out,'A1-key',FULL,62)
    p.title('a','Which questions can the registry help answer?')
    p.txt(0,33,'Field and research question',8.35,INK,True)
    p.point(195,30,'circle',TEAL,3)
    p.txt(203,33,'Available evidence',8.4,INK,True)
    p.point(319,30,'circle',PLUM,3,True,1.05)
    p.txt(327,33,'Records to add',8.4,INK,True)
    p.rule(39,0,176,HAIR)
    p.rule(39,182,307,TEAL,.95)
    p.rule(39,313,468,PLUM,.95)
    p.txt(0,55,'One cohort, seven research questions',7.7,SUB)
    for i,label in enumerate(['L1','L2','L3','L4','L5','PM']):
        p.txt(192+20.8*i,55,label,7.9,SUB,True,'center')
    for x,labels in [(330,['Trades /','holders']),(365,['Longer','window']),(401,['More','venues']),(444,['Other','evidence'])]:
        p.lines(x,49,labels,7.5,SUB,True,leading=9,align='center')
    p.finish()
    for rowno,(field,q,has,need,extra) in enumerate(ROWS):
        p=Panel(out,f'A1-{rowno+1}',FULL,41)
        p.box(182,0,125,41,mix(TEAL,.055))
        p.rule(.4,0,468,GRID,.65)
        p.txt(0,12,field,8.05,INK,True)
        p.lines(0,24,q,8.05,TEXT,leading=9.9,limit=179)
        for i in has:
            p.point(192+20.8*(i-1),20.5,'circle',TEAL,3.4)
        for i in need:
            p.point([330,365,401][i],20.5,'circle',PLUM,3.25,True,1.15)
        if extra:p.lines(444,18,extra,7.7,TEXT,leading=9.8,align='center')
        p.finish()
    p=Panel(out,'A1-layers',FULL,44)
    p.title('b','What each source contributes')
    for x,lab,t in [(0,'L1','Launches and metadata'),(158,'L2','Markets and networks'),(320,'L3','News and announcements'),(0,'L4','Platform rules'),(158,'L5','Macroeconomic series'),(320,'PM','Prediction markets')]:
        y=26 if lab in ['L1','L2','L3'] else 39
        p.txt(x,y,lab,8.05,TEAL,True)
        p.txt(x+18,y,t,8.05,TEXT)
    p.finish()
    place(out,'fig6_research_roadmap',[('A1-key',0,0)]+[(f'A1-{i+1}',0,62+i*41) for i in range(7)]+[('A1-layers',0,349)])

