"""Create the two responsive charts, local navigation images and the offline walkthrough.
Run with Pillow and PyMuPDF installed. Optionally pass the rebuilt exports directory."""
import csv,sys,subprocess
from pathlib import Path
from xml.sax.saxutils import escape
from PIL import Image, ImageFont, ImageDraw
import pymupdf as pdf
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
G=ROOT/'gallery/current'
bg='#10273F'; white='#F8FBFF'; pale='#C0D6E8'; green='#4BE2CB';purple='#C5ADFF';gold='#FFB84D'
palette=[green,purple,gold]
platforms=['Pump.fun','Clanker','Four.meme']
def read(p):
    with open(p,encoding='utf-8') as stream:return list(csv.DictReader(stream))
stats=read(G/'participation.csv')
assert [r['platform'] for r in stats]==[p.lower() for p in platforms]
byday=read(G/'source/inputs/daily_creations.csv')
N=sum(int(r['creations']) for r in byday)
assert N==367373 and len(byday)==21
def make(w,h,title,desc):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="title desc"><title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc><rect width="{w}" height="{h}" rx="15" fill="{bg}"/>']
def text(a,x,y,s,fs,c=white,b=True,pos='start',tracking=0):
    a.append(f'<text x="{x}" y="{y}" font-family="Arial, Liberation Sans, sans-serif" font-weight="{700 if b else 400}" font-size="{fs}" text-anchor="{pos}" letter-spacing="{tracking}" fill="{c}">{escape(s)}</text>')
def line(a,x,y,X,Y,col,w=2):
    a.append(f'<path d="M{x} {y}L{X} {Y}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>')
def mark(a,j,x,y,c):
    if j==0:a.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{c}"/>')
    elif j==1:a.append(f'<rect x="{x-5.5}" y="{y-5.5}" width="11" height="11" rx="1" fill="{c}"/>')
    else:a.append(f'<path d="M{x-7} {y+6}l7 -13 7 13Z" fill="{c}"/>')
def save(a,name):
    (HERE/name).write_text('\n'.join(a+['</svg>\n']))
for mobile in (False,True):
    w,h=(390,461) if mobile else (1000,340)
    a=make(w,h,'Who sustains new markets?', 'Three token launch platforms ranked by average overlap of active addresses on adjacent dates and the weekly share issued by addresses active every day. Four.meme ranks first on the former and last on the latter.')
    x=20 if mobile else 35
    text(a,x,34 if mobile else 49,'WEB3AI4IO    /    OPEN RESEARCH',15 if mobile else 17,green,True,tracking=1.1)
    if mobile:
        text(a,x,80,'Who sustains',36);text(a,x,119,'new markets?',36)
        text(a,x,154,f'{N:,} token launches across three chains',16,pale,False)
        text(a,x,179,'8–14 October 2026  ·  UTC',16,pale,False)
        line(a,20,202,370,202,'#39546A',1)
    else:
        text(a,x,127,'Who sustains',55);text(a,x,187,'new markets?',55)
        text(a,x,254,f'{N:,} launches across three chains',21,pale,False)
        text(a,x,287,'8–14 October 2026   /   UTC',19,pale,False)
        line(a,458,37,458,303,'#39546A',1)
    x0,x1,top,x2,x3,gap,fs=(20,370,230,185,292,50,15) if mobile else (494,966,57,711,868,74,20)
    text(a,x0,top,'Adjacent-day',fs,white)
    text(a,x0,top+fs+4,'overlap',fs,white)
    text(a,x1,top,'Launch share of addresses',fs,white,True,'end')
    text(a,x1,top+fs+4,'active every day',fs,white,True,'end')
    values=[[float(r[key]) for r in stats] for key in ('mean_jaccard','all_days_share')]
    ys=[[top+3*fs+13+gap*sorted(arr,reverse=True).index(v) for v in arr] for arr in values]
    for j,col in enumerate(palette):
        y,Y=ys[0][j],ys[1][j]
        line(a,x2,y,x3,Y,bg,8);line(a,x2,y,x3,Y,col,3)
        mark(a,j,x2,y,col);mark(a,j,x3,Y,col)
        text(a,x0,y+fs*.35,platforms[j],fs,col)
        text(a,x2-15,y+fs*.35,f'{values[0][j]:.1%}',fs,col,True,'end')
        text(a,x1,Y+fs*.35,f'{values[1][j]:.1%}',fs,col,True,'end')
    save(a,'hero-mobile.svg' if mobile else 'hero.svg')
for label,key,c,width in [('Open in Colab','colab',gold,159),('Reproduce','run',green,138),('Data governance','rights',purple,184),('Figure gallery','figures',green,160)]:
    a=make(width,38,label,'Repository navigation')
    mark(a,{'colab':2,'run':0,'rights':1,'figures':0}[key],19,19,c)
    text(a,34,24,label,16,c)
    save(a,'button-'+key+'.svg')
# Animated guide uses the actual, read-only outputs of the reader scripts.
for cmd in (['compare_issuance.py'],['check_network.py'],['plan_event_week.py','2026-10-14','2026-10-16']):
    run=subprocess.run([sys.executable,ROOT/'reproduce'/cmd[0],*cmd[1:]],check=True,cwd=ROOT,capture_output=True,text=True)
    print(cmd[0],run.stdout.splitlines()[-1])
data=[r for r in read(G/'comparison.csv') if (r['shuffle'],r['steps_per_edge'],r['minutes'])==('week','20','60')]
def font(size,b=True,mono=False):
    return ImageFont.truetype('Liberation'+('Mono' if mono else 'Sans')+('-Bold' if b else '-Regular')+'.ttf',size)
frames=[]
for no,(title,command,subtitle,nums,weights,foot) in enumerate([
    ('Count market entries','python3 reproduce/compare_issuance.py','Verified creations in the shared week',
    [f"{sum(int(r['creations']) for r in byday if r['platform'].startswith(p)):,}" for p in platforms],
    [sum(int(r['creations']) for r in byday if r['platform'].startswith(p))/N for p in platforms],'Keep the creation even when later trading remains unknown.'),
    ('Compare recurring activity','python3 reproduce/check_network.py','Addresses in the hourly 2-core',
    [f"{float(r['two_core_fraction']):.2%}" for r in data],[float(r['two_core_fraction']) for r in data],'Each retained address and hour has at least two neighbours.'),
    ('Plan another event window','python3 reproduce/plan_event_week.py 2026-10-14 2026-10-16','Coverage for the three platforms on each date',
    ['Reuse','Missing','Missing'],[1,0,0],'Reuse three verified chain-days. Six still need collection.')]):
    for repeat in range(6):
        im=Image.new('RGB',(960,380),bg)
        D=ImageDraw.Draw(im)
        def t(x,y,s,n=23,c=white,b=True,mono=False):
            face=font(n,b,mono)
            assert D.textlength(s,font=face)+x<957,(s,x)
            D.text((x,y),s,fill=c,font=face)
        t(33,19,f'0{no+1}   /   03     OFFLINE WALKTHROUGH',17,green)
        t(33,48,title,36)
        t(33,105,command,22,gold,False,True)
        t(33,151,subtitle,22,pale)
        for j,(n,v) in enumerate(zip(nums,weights)):
            baseline=211+43*j
            t(33,baseline-14,platforms[j] if no<2 else f'{14+j} Oct',23)
            D.rounded_rectangle((201,baseline-6,742,baseline+6),radius=5,fill='#314B63')
            length=541*v*(repeat+1)/6
            if length:D.rounded_rectangle((201,baseline-6,201+max(length,2),baseline+6),radius=min(5,int(length/2)),fill=palette[j] if no<2 else green)
            t(774,baseline-15,n,23,palette[j] if no<2 else (green if v else pale))
        t(33,335,foot,22,pale,False)
        frames.append(im)
frames[0].save(HERE/'walkthrough.gif',save_all=True,append_images=frames[1:],loop=0,duration=([100]*5+[4300])*3,optimize=True)
if len(sys.argv)>1:
    for i,stem in enumerate(['figure1','figure2','fig_address_activity','fig_coverage_gallery','fig_reuse_gallery','fig_inquiry_examples'],1):
        with pdf.open(Path(sys.argv[1])/'plates'/(stem+'.pdf')) as doc:
            doc[0].get_pixmap(matrix=pdf.Matrix(1.65,1.65)).save(HERE/f'figure-{i}.png')

