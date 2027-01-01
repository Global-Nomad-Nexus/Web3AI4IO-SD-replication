"""Appendix roadmap. Questions are research possibilities. Numeric rows use all roles on each platform."""
from visual import *
from intervals import read
MODES=['Measurement','Explanation','Prediction','Causal inference','Optimisation']
QUESTIONS=[
 ('Computer science',[
  'How soon is metadata readable?',
  'Why do some retrievals fail?',
  'Which requests will time out?',
  'Does a new gateway cut delays?',
  'Which retry rule saves bandwidth?']),
 ('Economics',[
  'How concentrated is issuance?',
  'Why do a few addresses issue so often?',
  'Where will entry grow next week?',
  'Does a fee cut attract new issuers?',
  'Which fee expands access within budget?']),
 ('Behavioural science',[
  'How many addresses return?',
  'What motivates repeat activity?',
  'Which first-time users will return?',
  'Does showing fees change participation?',
  'Which disclosure improves understanding?']),
 ('Finance',[
  'How volatile are reference assets?',
  'Why does liquidity vary at entry?',
  'Which tokens will trade on day 30?',
  'Do rate surprises change market depth?',
  'Which route limits costs for small orders?']),
 ('Network science',[
  'How much do daily address sets overlap?',
  'Why do the same addresses recur?',
  'Which addresses recur next week?',
  'Does a bridge outage affect linked pools?',
  'Which backup links preserve access?'])]
def lines(s,w,size,bold=False):
    result=['']
    for word in s.split():
        trial=(result[-1]+' '+word).strip()
        if tw(trial,size,bold)>w:result.append(word)
        else:result[-1]=trial
    assert max(tw(item,size,bold)for item in result)<=w
    return result
def build(out):
    items=[]
    w=79;start=73;rh=54
    p=Panel(out,'A1c-modes',FULL,65)
    p.title('c','How does the research question change with the method?','Five disciplines  ×  Five modes',TEAL)
    p.dot(3,26,2.8,TEAL);p.txt(10,29,'Measured in this edition',8.45,TEXT)
    p.point(130,26,'circle',PLUM,2.8,True,1.1)
    p.txt(137,29,'Research questions requiring further analysis or evidence',8.45,TEXT)
    p.box(0,39,start-.5,25,INK)
    p.txt(6,54.5,'Discipline',8.8,WHITE,True)
    for j,name in enumerate(MODES):
        x=start+j*w
        p.box(x,39,w-.5,25,'#006D66' if not j else INK)
        p.txt(x+w/2,54.5,name,8.5,WHITE,True,'center',limit=w-2)
    p.finish();items.append(('A1c-modes',0,0))
    sample=[]
    for i,(f,row) in enumerate(QUESTIONS):
        name='A1c-'+str(i+1)
        p=Panel(out,name,FULL,rh)
        p.box(0,0,start-1,rh-.8,mix(PLUM,.12) if i==4 else mix(BLUE,.085))
        words=lines(f,62,8.7,True)
        p.lines(6,30-5.3*(len(words)-1),words,8.7,INK,True,10.6)
        for j,q in enumerate(row):
            sample.append({'discipline':f,'mode':MODES[j],'question':q,'status':'measured' if j==0 else 'research_opportunity'})
            x=start+w*j
            p.box(x,0,w-1,rh-.8,mix(TEAL,.095) if j==0 else mix(PLUM,.047) if i==4 else '#F6F8FB' if i%2==0 else WHITE)
            p.point(x+7.5,8.4,'circle',TEAL if not j else PLUM,2.45,j!=0,.91)
            # A hanging marker reserves the first line's left edge.
            words=q.split();ln=['']
            for word in words:
                possible=(ln[-1]+' '+word).strip()
                if tw(possible,8.45)>w-(16 if len(ln)==1 else 9):
                    if ln==['']:raise ValueError(q)
                    ln.append(word)
                else:ln[-1]=possible
            if len(ln)>4:raise ValueError((q,ln))
            for k,s in enumerate(ln):
                p.txt(x+(13 if not k else 5),11.4+k*10.85,s,8.45,TEXT,limit=w-(16 if not k else 9))
        p.finish();items.append((name,0,65+rh*i))
    with (out/'inquiry-matrix.csv').open('w',newline='',encoding='utf8') as h:
        wr=csv.DictWriter(h,fieldnames=sample[0],lineterminator='\n')
        wr.writeheader();wr.writerows(sample)
    p=Panel(out,'A1d',FULL,154)
    p.title('d','How much activity comes from addresses active on all seven days?','8–14 October 2026',TEAL)
    weekly={r['platform']:r for r in read('creator_indices') if r['window']=='week'}
    repeat={r['platform']:r for r in read('participation')}
    xs=[106,153,193,239,276,319,364,409,462]
    labels=[['Active','addresses'],['Top 1%','share'],['Shannon','evenness'],['Gini','index'],['HHI',''],['Majority','count'],['Mean','overlap'],['All days','addresses'],['All days','output']]
    p.txt(3,29,'Weekly issuance by recorded address',8.35,INK,True)
    p.txt(328,29,'Activity across dates',8.35,TEAL,True)
    p.rule(34,0,321,INK,.8);p.rule(34,325,468,TEAL,.8)
    p.txt(3,53,'Platform',8.2,TEXT,True)
    for x,l in zip(xs,labels):
        for k,word in enumerate(l):p.txt(x,44+k*9.5,word,8.0,SUB,True,'right')
    p.box(325,58,143,56,mix(TEAL,.062))
    for i,(name,_,col,sh) in enumerate(CHAIN):
        a=weekly[PLATFORMS[i]];b=repeat[PLATFORMS[i]]
        vals=[f"{int(a['addresses']):,}",f"{int(a['top1_volume'])/int(a['launches']):.1%}",f"{float(a['entropy_normalised']):.3f}",f"{float(a['gini']):.3f}",f"{float(a['hhi']):.5f}",f"{int(a['majority_k']):,}",f"{float(b['mean_jaccard']):.2%}",b['active_all_days'],f"{float(b['all_days_share']):.2%}"]
        y=70+18.6*i
        p.rule(y-12,0,468,GRID,.62)
        p.marker_label(3,y,name,col,sh,8.4)
        for j,(x,val)in enumerate(zip(xs,vals)):
            p.txt(x,y,val,8.4,INK,j in (6,8),'right')
    p.rule(114,0,468,HAIR,.7)
    p.txt(1,127,'The top 1% share measures output by the busiest 1% of addresses. The majority count is the fewest addresses exceeding 50%.',8.1,SUB)
    p.txt(1,139,'Mean overlap averages six adjacent-day Jaccard similarities. Each platform uses its own protocol-defined address role.',8.1,SUB)
    p.txt(1,151,'The last two columns count addresses active on all seven dates and give their share of issuance within each platform.',8.1,SUB)
    p.finish();items.append(('A1d',0,65+5*rh+9))
    place(out,'fig_inquiry_matrix',items)

