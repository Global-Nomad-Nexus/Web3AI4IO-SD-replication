"""Export individual native-vector panels, arrange them in draw.io and produce print PDFs."""
import argparse
import base64
from pathlib import Path
from urllib.parse import quote, unquote
import xml.etree.ElementTree as ET
import zlib

import pymupdf as pdf

WIDTH = 468
NAVY = (25/255,50/255,77/255)


def write_pdf(doc, path):
    doc.set_metadata({"title":path.stem,"producer":"Web3AI4IO vector plate assembly"})
    doc.save(path,deflate=True,garbage=4,no_new_id=True)
    doc.close()


def render_panel(path, source, crop, width, heading=None):
    with pdf.open(source) as art:
        box = pdf.Rect(crop) if crop else art[0].rect
        height = width * box.height / box.width
        panel = pdf.open()
        padding = 12 if heading else 0
        page = panel.new_page(width=width, height=height+padding)
        if heading:
            page.insert_text((0,8.2),heading,fontname="hebo",fontsize=8.9,color=NAVY)
        page.show_pdf_page(pdf.Rect(0,padding,width,padding+height),art,0,clip=box)
        write_pdf(panel,path)
    with pdf.open(path) as art:
        path.with_suffix(".svg").write_text(art[0].get_svg_image(text_as_path=True),encoding="utf8")
    return height+padding


def empirical_panels(source, out):
    out.mkdir(parents=True,exist_ok=True)
    # The horizontal rule is y=181.023. Split below it, between the old panels.
    # The bottom divider is at x=247.324. Leave its full ink with panel c.
    with pdf.open(source/"address.pdf") as doc:
        h = doc[0].rect.height
    top=183; split=246
    address = []
    for name,x,y,w,high in [("3a",0,0,WIDTH,top),("3b",0,top,split,h-top),("3c",split,top,WIDTH-split,h-top)]:
        r=(x,y,x+w,y+high)
        render_panel(out/(name+".pdf"),source/"address.pdf",r,w)
        address.append((name,x,y,w,high))
    h_d=render_panel(out/"3d.pdf",source/"address_payment_inset.pdf",None,WIDTH)
    address.append(("3d",0,h+4,WIDTH,h_d))
    address_height = h + 4 + h_d
    cover=[]
    with pdf.open(source/"fig_data_structure.pdf") as art:
        source_box=art[0].rect
        top_height=426*source_box.height/source_box.width
        panel=pdf.open()
        page=panel.new_page(width=WIDTH,height=12+top_height)
        page.insert_text((0,8.2),"a   Linking a launch to its context",fontname="hebo",fontsize=8.9,color=NAVY)
        page.show_pdf_page(pdf.Rect(21,12,447,12+top_height),art,0)
        write_pdf(panel,out/"4a.pdf")
    with pdf.open(out/"4a.pdf") as art:
        (out/"4a.svg").write_text(art[0].get_svg_image(text_as_path=True),encoding="utf8")
        h_a=art[0].rect.height
    cover.append(("4a",0,0,WIDTH,h_a))
    y=h_a+2
    for group in [
        [("4b","fig2_creation_activity","b   Launches by platform and day",14),
         ("4c","fig3_market_coverage","c   Prediction-market outcomes by topic",14)],
        [("4d","fig4_checkpoint_timing","d   Completion delay at each token age",3),
         ("4e","fig5_metadata_coverage","e   Collection state at each token age",3)],
    ]:
        heights=[]
        for index,(name,stem,title,bottom) in enumerate(group):
            src=source/(stem+".pdf")
            with pdf.open(src) as art:
                box=art[0].rect
                crop=(0,4,box.width,box.height-bottom)
            h=render_panel(out/(name+".pdf"),src,crop,231,title)
            cover.append((name,237*index,y,231,h))
            heights.append(h)
        y+=max(heights)+3
    return {"fig_address_activity":(address,address_height),"fig_coverage_gallery":(cover,y-3)}


def layout(panels, size, locations, path):
    model=ET.Element("mxGraphModel",grid="0",page="1",pageScale="1",pageWidth=str(size[0]),pageHeight=str(size[1]),background="#ffffff")
    root=ET.SubElement(model,"root")
    ET.SubElement(root,"mxCell",id="0")
    ET.SubElement(root,"mxCell",id="1",parent="0")
    bg=ET.SubElement(root,"mxCell",id="white",parent="1",vertex="1",style="rect;fillColor=#ffffff;strokeColor=none;movable=0;resizable=0;deletable=0;")
    ET.SubElement(bg,"mxGeometry",x="0",y="0",width=str(size[0]),height=str(size[1]),**{"as":"geometry"})
    for name,x,y,w,h in locations:
        image = (panels/(name+".svg")).read_bytes()
        obj=ET.SubElement(root,"object",id=name,label="",source=name+".pdf",panel=name)
        cell=ET.SubElement(obj,"mxCell",parent="1",vertex="1",style="shape=image;verticalLabelPosition=bottom;aspect=fixed;imageAspect=1;image=data:image/svg+xml,"+base64.b64encode(image).decode()+";")
        ET.SubElement(cell,"mxGeometry",x=str(x),y=str(y),width=str(w),height=str(h),**{"as":"geometry"})
    file=ET.Element("mxfile",host="app.diagrams.net",type="device")
    diagram=ET.SubElement(file,"diagram",id=path.stem,name=path.stem)
    encoder=zlib.compressobj(wbits=-15)
    text=quote(ET.tostring(model,encoding="unicode"),safe="~()*!.'-").encode("ascii")
    diagram.text=base64.b64encode(encoder.compress(text)+encoder.flush()).decode()
    ET.ElementTree(file).write(path,encoding="utf8",xml_declaration=True)


def decoded_model(path):
    diagram=ET.parse(path).getroot().find("diagram")
    model=diagram.find("mxGraphModel")
    if model is None:
        model=ET.fromstring(unquote(zlib.decompress(base64.b64decode(diagram.text),-15).decode("ascii")))
    return model


def export(diagram, panels, output, scale=1):
    model=decoded_model(diagram)
    plate=pdf.open()
    page=plate.new_page(width=scale*float(model.get("pageWidth")),height=scale*float(model.get("pageHeight")))
    for obj in model.findall("root/object"):
        name=Path(obj.get("source")).with_suffix(".pdf").name
        g=obj.find("mxCell/mxGeometry").attrib
        x,y,w,h=[float(g.get(k,"0")) for k in ("x","y","width","height")]
        with pdf.open(panels/name) as art:
            page.show_pdf_page(pdf.Rect(scale*x,scale*y,scale*(x+w),scale*(y+h)),art,0)
    write_pdf(plate,output)


def compose(inputs,out):
    out.mkdir(parents=True,exist_ok=True)
    panels=out/"panels"
    for name,(locations,height) in empirical_panels(inputs,panels).items():
        diagram=out/(name+".drawio")
        layout(panels,(WIDTH,height),locations,diagram)
        export(diagram,panels,out/(name+".pdf"))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--diagram",type=Path,help="Export an edited compressed or uncompressed diagrams.net page")
    args=parser.parse_args()
    if args.diagram:
        export(args.diagram,args.inputs,args.out)
    else:
        compose(args.inputs,args.out)
