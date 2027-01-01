"""Export individual native-vector panels, arrange them in draw.io and produce print PDFs."""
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


