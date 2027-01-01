"""Create diagrams.net layouts with independently movable SVG plots plus editable SVG originals."""
from pathlib import Path
import xml.etree.ElementTree as E
import json,base64,csv
from copy import deepcopy
from board import layout,decoded_model
import pymupdf as fitz
base=Path(__file__).parent
art=base/'art'
svg='{http://www.w3.org/2000/svg}'
E.register_namespace('',svg[1:-1])
groups={'Core-and-concentration':{'net-':(156,260),'share-':(549,92),'hhi-':(674,89)},'Core-through-time':{'hourly-':(100,257),'daily-':(453,194),'bins-':(703,82),'reference-':(905,78)}}
def pages():
 b=fitz.open()
 for name,bands in groups.items():
    with fitz.open(art/(name+'.pdf')) as a:
        assert len(a)==1 and not a[0].get_images() and a[0].get_text()
        b.insert_pdf(a)
    root=E.parse(art/(name+'.svg')).getroot()
    h=float(root.get('viewBox').split()[-1])
    pcs=art/'panels';pcs.mkdir(exist_ok=True)
    fixed=name+'-labels'
    figs=[(fixed,0,0,900,h)]
    for el in list(root):
        target=el.get('id','')
        prefix=next((k for k in bands if target.startswith(k)),None)
        if not prefix or not target[-1].isdigit(): continue
        idx=int(target.split('-')[-1]);X=(158,450,742)[idx]-140
        Y,H=bands[prefix]
        n=name+'-'+target
        sub=E.Element(svg+'svg',viewBox=f'{X} {Y} 280 {H}',width='280',height=str(H))
        E.SubElement(sub,svg+'title').text=n
        sub.append(deepcopy(el)); root.remove(el)
        E.ElementTree(sub).write(pcs/(n+'.svg'),encoding='utf-8')
        figs.append((n,X,Y,280,H))
    E.ElementTree(root).write(pcs/(fixed+'.svg'),encoding='utf-8')
    path=art/(name+'.drawio')
    layout(pcs,(900,h),figs,path)
    assert len(decoded_model(path).findall('root/object'))==len(figs)
    for o in decoded_model(path).findall('root/object'):
        assert base64.b64decode(o.find('mxCell').get('style').split('image=data:image/svg+xml,')[1].split(';')[0])==(pcs/(o.get('panel')+'.svg')).read_bytes()
 b.set_metadata({'title':'Figure 5a3 | Issuance networks and daily concentration','author':'Web3AI4IO'})
 b.set_toc([[1,'Weekly core and daily concentration',1],[1,'Hourly activity and daily core changes',2]])
 b.save(art/'Web3AI4IO-Figure-5a3.pdf',deflate=True,garbage=4)
 b.close()
 d=json.loads((base/'sample.json').read_text())
 for k in ['daily','sensitivity']:
    with (art/(k+'.csv')).open('w',newline='')as f:
        fields=['platform']+[a for a in d[0][k][0] if a!='daily']
        out=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore')
        out.writeheader()
        for x in d:
            for r in x[k]:out.writerow(dict(platform=x['name'],**r))
if __name__=='__main__':pages()

