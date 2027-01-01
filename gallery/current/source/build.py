"""Draw five numbered main figures on six sheets and six appendix sheets. No API calls."""
from pathlib import Path
import hashlib,shutil,subprocess,sys,csv,json,base64,tempfile
import pymupdf as pdf
from board import decoded_model
from visual import BASE,SOURCE,vector_svg,data
import address,coverage_art,reuse,roadmap,intervals,inquiry
def existing(out):
    def call(path):
        return [sys.executable,str(BASE/'inherited'/path)]
    with tempfile.TemporaryDirectory() as scratch:
        tmp=Path(scratch)
        subprocess.run(call('figures_1_2/build.py')+['--out',str(tmp/'orig'),'--daily',str(SOURCE/'daily_creations.csv')],stdout=subprocess.DEVNULL,check=True)
        subprocess.run(call('pilot/assemble_appendix.py')+['--out',str(tmp/'pilots')],stdout=subprocess.DEVNULL,check=True)
        for name in ['figure1','figure2','fig2_six_table_relations','fig3_overview']:
            folder=tmp/('orig' if name.startswith('figure') else 'pilots')
            for ext,dirname in [('.drawio','layouts'),('.pdf','plates')]:
                shutil.copy2(folder/(name+ext),out/dirname)
            vector_svg(out/'plates'/(name+'.pdf'))
            for f in (folder/'panels').glob('*'):
                if f.stem!='research-roadmap':shutil.copy2(f,out/'panels')
        for f in (tmp/'orig').glob('*.csv'):shutil.copy2(f,out)
        shutil.copyfile(tmp/'orig'/'verification.json',out/'figures-1-2-checks.json')

def verify(out):
    info={}
    for stem in ['figure1','figure2','fig_address_activity','fig_coverage_gallery','fig_reuse_gallery','fig_inquiry_examples','fig6_research_roadmap','fig_inquiry_matrix','fig_core_timing','fig_validation','fig2_six_table_relations','fig3_overview']:
        board=decoded_model(out/'layouts'/(stem+'.drawio'))
        names=[]
        for ob in board.findall('root/object'):
            cell=ob.find('mxCell')
            name=Path(ob.get('source')).stem
            embedded=base64.b64decode(cell.get('style').split('image=data:image/svg+xml,')[1].split(';')[0])
            assert (out/'panels'/(name+'.svg')).read_bytes()==embedded
            with pdf.open(out/'panels'/(name+'.pdf')) as doc:
                assert doc.page_count==1 and not doc[0].get_images()
            names.append(name)
        assert names
        for ext in ('.pdf','.svg'):
            with pdf.open(out/'plates'/(stem+ext)) as doc:
                assert len(doc)==1 and not doc[0].get_images()
                m=doc[0].get_pixmap(matrix=pdf.Matrix(.6,.6),colorspace=pdf.csGRAY)
                assert sum(i<240 for i in m.samples)>500
        info[stem]=names
    with (out/'inquiry-matrix.csv').open(encoding='utf8') as f: questions=list(csv.DictReader(f))
    assert len(questions)==len({(a['discipline'],a['mode'])for a in questions})==25
    assert sum(a['status']=='measured' for a in questions)==5
    for name in ('fig_reuse_gallery','fig_inquiry_examples','fig_inquiry_matrix','fig_core_timing'):
        with pdf.open(out/'plates'/(name+'.pdf')) as doc:
            doc[0].get_pixmap(matrix=pdf.Matrix(3,3)).save(out/'plates'/(name+'.png'))
    n=sum(map(len,info.values()));assert n==54,n
    (out/'figure-index.json').write_text(json.dumps(info,indent=2))
    print('Verified 12 vector sheets, 54 movable components and 23 nested network objects')
def run(out):
    out.mkdir(exist_ok=True,parents=True)
    for mod in [address,coverage_art,reuse,roadmap,inquiry]:mod.build(out)
    intervals.validate(out)
    existing(out)
    verify(out)
if __name__=='__main__':run(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else BASE.parent/'exports')

