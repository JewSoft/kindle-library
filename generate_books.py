"""Build reflowable EPUB 2 from structured, non-executable JSON manuscripts."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
from html import escape
from io import BytesIO
from inline_math import render, plain_text, HISTORICAL
import json, re, uuid, xml.etree.ElementTree as ET
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
import numpy as np

DPI=180
WIDTH=6
FONT=FontProperties(fname="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
plt.rcParams.update({"mathtext.fontset":"stix","font.family":"STIXGeneral","font.size":13,"figure.facecolor":"white","axes.unicode_minus":False})
CSS="""body{margin:3%;line-height:1.5;}h1{font-size:1.45em;margin:.2em 0 .8em;}h2{font-size:1.13em;margin:.8em 0 .3em;page-break-after:avoid;}p{text-indent:2em;margin:.45em 0;} .figure{text-align:center;margin:.35em 0;page-break-inside:avoid;} .keep{page-break-inside:avoid;} img{width:100%;max-width:100%;height:auto;} .caption{text-align:center;text-indent:0;font-size:.85em;} .note{border-left:2px solid #333;padding-left:.6em;text-indent:0;} li{margin:.3em 0;} table{width:100%;border-collapse:collapse;font-size:.88em;} th,td{border:1px solid #555;padding:.25em;text-align:center;}"""
# V1.1: user-approved native Song serif baseline. Preserve the exact rendered CSS.
LAYOUT_BASELINE="V1.1"
SONG_CSS=" body,p,li,td,th,h1,h2 {font-family: STSong, STSongSC, serif;} body,p,li,td {font-weight:normal;} h1,h2,th{font-weight:bold;}"
def png(fig):
    b=BytesIO(); fig.savefig(b,format="png",dpi=DPI,facecolor="white");plt.close(fig);return b.getvalue()
def math_image(lines,fs=28,align=False):
    if isinstance(lines,str):lines=[lines]
    if not 1<=len(lines)<=5:raise ValueError("Use 1–5 rows per formula block")
    # A probe measures real glyph extents; keep a fixed horizontal canvas and
    # choose compact vertical spacing from glyph bounds rather than fixed rows.
    parts=[(s.split("=",1)[0], "="+s.split("=",1)[1]) if align and "=" in s else (None,s) for s in lines]
    aligned=align and all(a is not None for a,b in parts)
    if not aligned:parts=[(None,s) for s in lines]
    def measure(size):
        fig=plt.figure(figsize=(WIDTH,5),dpi=DPI)
        ts=[]
        for a,b in parts:
            ts.append([fig.text(.5,.5,"$"+p+"$",fontsize=size,ha="center",va="center") if p else None for p in (a,b)])
        fig.canvas.draw();renderer=fig.canvas.get_renderer()
        out=[[(t.get_window_extent(renderer).width/DPI,t.get_window_extent(renderer).height/DPI) if t else (0,0) for t in row] for row in ts]
        plt.close(fig);return out
    m=measure(fs)
    w=(max(row[0][0] for row in m)+max(row[1][0] for row in m)+.10) if aligned else max(row[1][0] for row in m)
    if w>5.62:fs*=5.62/w;m=measure(fs)
    if fs<18:raise ValueError("Formula too long; split it into shorter rows: "+str(lines))
    heights=[max(.25,*[p[1] for p in row])+.11 for row in m]
    height=sum(heights)+.18
    fig=plt.figure(figsize=(WIDTH,height),dpi=DPI)
    top=height-.09
    anchor=(WIDTH-max(row[0][0] for row in m)-max(row[1][0] for row in m)-.10)/2+max(row[0][0] for row in m) if aligned else WIDTH/2
    for (a,b),rh in zip(parts,heights):
        y=(top-rh/2)/height
        if aligned:
            if a:fig.text((anchor-.04)/WIDTH,y,"$"+a+"$",fontsize=fs,ha="right",va="center")
            fig.text((anchor+.04)/WIDTH,y,"$"+b+"$",fontsize=fs,ha="left",va="center")
        else:fig.text(.5,y,"$"+b+"$",fontsize=fs,ha="center",va="center")
        top-=rh
    return png(fig)
def chart_image(b):
    fig,ax=plt.subplots(figsize=(6,3.65),dpi=DPI)
    styles=["-","--",":","-."]
    for i,s in enumerate(b["series"]):
        x,y=zip(*s["points"])
        ax.plot(x,y,color="black",lw=2.1,ls=styles[i%4],label=s.get("label"))
        if s.get("fill"):ax.fill_between(x,y,0,color=".88",edgecolor="black",hatch="//",linewidth=.6)
    ax.set_xlabel(b["x"],fontproperties=FONT,fontsize=15)
    ax.set_ylabel(b["y"],fontproperties=FONT,fontsize=15)
    ax.tick_params(labelsize=13)
    ax.grid(True,color=".8",ls=":",lw=.65)
    if any(s.get("label") for s in b["series"]):ax.legend(prop=FontProperties(fname=FONT.get_file(),size=12),loc="best")
    fig.tight_layout(pad=.6)
    return png(fig)
def matrix_image(rows):
    n,m=len(rows),len(rows[0]);assert n<=6 and m<=6 and all(len(r)==m for r in rows)
    span=min(5.4,max(1.45,.72*m+.4)); height=.46*n+.36
    fig,ax=plt.subplots(figsize=(6,height),dpi=DPI)
    ax.set_position([0,0,1,1]);ax.set_xlim(0,6);ax.set_ylim(0,height);ax.axis("off")
    left,right=3-span/2,3+span/2
    for x,d in ((left,.13),(right,-.13)):ax.plot([x+d,x,x,x+d],[height-.11,height-.11,.11,.11],color="black",lw=1.6)
    for i,row in enumerate(rows):
        for j,v in enumerate(row):
            x=left+.28+(span-.56)*(j/(m-1) if m>1 else .5)
            ax.text(x,height-.18-.46*(i+.5),str(v),fontsize=25,ha="center",va="center")
    return png(fig)
def cover_image(book):
    fig=plt.figure(figsize=(5,6.8),dpi=DPI)
    fig.text(.5,.86,book.get("series","数学基础学习"),ha="center",fontproperties=FONT,fontsize=19)
    fig.add_artist(plt.Line2D([.12,.88],[.8,.8],color="black",lw=1.2))
    fig.text(.5,.62,book.get("cover_title",book["title"]),ha="center",va="center",fontproperties=FONT,fontsize=28,linespacing=1.4)
    fig.text(.5,.33,book.get("cover_subtitle","能源系统与电力经济学"),ha="center",fontproperties=FONT,fontsize=13)
    fig.text(.5,.12,"科工个人图书馆  ·  "+book["version"],ha="center",fontproperties=FONT,fontsize=13)
    return png(fig)
def build(path):
    book=json.loads(path.read_text(encoding="utf-8"));slug=path.stem
    assert re.fullmatch(r"[a-z0-9-]+",slug)
    if book.get("prebuilt_epub"):
        # Preserve the already reviewed, reflowable edition byte-for-byte.
        from shutil import copyfile
        from PIL import Image
        from posixpath import dirname, join, normpath
        source=path.with_suffix(".epub")
        with ZipFile(source) as z:
            container=ET.fromstring(z.read("META-INF/container.xml"))
            opf=next(el.attrib["full-path"] for el in container.iter() if el.tag.endswith("}rootfile"))
            manifest=ET.fromstring(z.read(opf))
            cover=next(el.attrib["href"] for el in manifest.iter() if el.tag.endswith("}item") and "cover-image" in el.get("properties","").split())
            Path("covers").mkdir(exist_ok=True)
            with Image.open(BytesIO(z.read(normpath(join(dirname(opf),cover))))) as im:
                im.convert("RGB").save(Path("covers")/(slug+".png"))
        Path("books").mkdir(exist_ok=True)
        copyfile(source,Path("books")/(slug+".epub"))
        return
    uid="urn:uuid:"+str(uuid.uuid5(uuid.NAMESPACE_URL,"https://jewsoft.github.io/kindle-library/"+slug))
    imgs={"cover.png":cover_image(book)}
    inline=escape if slug in HISTORICAL else render
    title_text=lambda t: t if slug in HISTORICAL else plain_text(t)
    def block(b):
        typ=b["type"]
        if typ=="p":return "<p>"+inline(b["text"])+"</p>"
        if typ=="h":return "<h2>"+inline(b["text"])+"</h2>"
        if typ=="note":return '<p class="note">'+inline(b["text"])+"</p>"
        if typ=="list":return "<ol>"+"".join("<li>"+inline(t)+"</li>" for t in b["items"])+"</ol>"
        if typ=="table":
            return "<table><thead><tr>"+"".join("<th>"+inline(str(v))+"</th>" for v in b["headers"])+"</tr></thead><tbody>"+"".join("<tr>"+"".join("<td>"+inline(str(v))+"</td>" for v in row)+"</tr>" for row in b["rows"])+"</tbody></table>"
        if typ=="formula":data=math_image(b["lines"],b.get("size",28),b.get("align",False));alt="; ".join(b["lines"]) if isinstance(b["lines"],list) else b["lines"]
        elif typ=="chart":data=chart_image(b);alt=b.get("caption",b["y"])
        elif typ=="matrix":data=matrix_image(b["rows"]);alt=str(b["rows"])
        else:raise ValueError("Unknown block type: "+typ)
        name=f"img{len(imgs):03}.png";imgs[name]=data
        caption='<p class="caption">'+inline(b["caption"])+"</p>" if b.get("caption") else ""
        return '<div class="figure"><img src="images/'+name+'" alt="'+escape(alt,quote=True)+'"/>'+caption+"</div>"
    chapters=book["chapters"]
    docs=[]
    for i,c in enumerate(chapters,1):
        bs=c["blocks"];out=[];j=0
        while j<len(bs):
            # Keep a short subheading with its first following object, but never
            # make a long chapter an unbreakable block.
            if bs[j]["type"]=="h" and j+1<len(bs) and bs[j+1]["type"] in ("formula","matrix","chart"):
                out.append('<div class="keep">'+block(bs[j])+block(bs[j+1])+"</div>");j+=2
            else:out.append(block(bs[j]));j+=1
        docs.append((f"ch{i:02}.xhtml",c["title"],"<h1>"+inline(c["title"])+"</h1>"+"".join(out)))
    toc="<h1>目录</h1><ol>"+"".join(f'<li><a href="{f}">{inline(t)}</a></li>' for f,t,_ in docs)+"</ol>"
    all_docs=[("cover.xhtml","封面",'<div class="figure"><img src="images/cover.png" alt="封面"/></div>'),("toc.xhtml","目录",toc)]+docs
    def xhtml(title,body):
        return '<?xml version="1.0" encoding="UTF-8"?><html xmlns="http://www.w3.org/1999/xhtml" xml:lang="zh-CN"><head><title>'+escape(title_text(title))+'</title><link rel="stylesheet" type="text/css" href="style.css"/></head><body>'+body+'</body></html>'
    manifest='<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/><item id="css" href="style.css" media-type="text/css"/>'
    spine="";nav=""
    out=Path("books")/(slug+".epub");out.parent.mkdir(exist_ok=True)
    with ZipFile(out,"w",compression=ZIP_DEFLATED) as z:
        z.writestr("mimetype","application/epub+zip",compress_type=ZIP_STORED)
        z.writestr("META-INF/container.xml",'<?xml version="1.0" encoding="UTF-8"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
        z.writestr("OEBPS/style.css", CSS if book.get("typography")=="legacy" else CSS+SONG_CSS)
        for i,(f,t,body) in enumerate(all_docs):
            doc=xhtml(t,body);ET.fromstring(doc);z.writestr("OEBPS/"+f,doc)
            manifest+=f'<item id="d{i}" href="{f}" media-type="application/xhtml+xml"/>'
            spine+=f'<itemref idref="d{i}"/>'
            if i>0:nav+=f'<navPoint id="n{i}" playOrder="{i}"><navLabel><text>{escape(title_text(t))}</text></navLabel><content src="{f}"/></navPoint>'
        for i,(name,data) in enumerate(imgs.items()):
            z.writestr("OEBPS/images/"+name,data)
            manifest+=f'<item id="img{i}" href="images/{name}" media-type="image/png"/>'
        title=escape(book["title"])
        opf=f'<?xml version="1.0" encoding="UTF-8"?><package xmlns="http://www.idpf.org/2007/opf" version="2.0" unique-identifier="uid"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="uid">{uid}</dc:identifier><dc:title>{title}</dc:title><dc:creator>ChatGPT</dc:creator><dc:language>zh-CN</dc:language><dc:date>{book["date"]}</dc:date><meta name="cover" content="img0"/></metadata><manifest>{manifest}</manifest><spine toc="ncx">{spine}</spine><guide><reference type="cover" title="封面" href="cover.xhtml"/><reference type="toc" title="目录" href="toc.xhtml"/></guide></package>'
        ncx=f'<?xml version="1.0" encoding="UTF-8"?><ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1"><head><meta name="dtb:uid" content="{uid}"/><meta name="dtb:depth" content="1"/><meta name="dtb:totalPageCount" content="0"/><meta name="dtb:maxPageNumber" content="0"/></head><docTitle><text>{title}</text></docTitle><navMap>{nav}</navMap></ncx>'
        for f,s in (("content.opf",opf),("toc.ncx",ncx)):ET.fromstring(s);z.writestr("OEBPS/"+f,s)
    with ZipFile(out) as z:
        assert z.testzip() is None and z.namelist()[0]=="mimetype" and z.getinfo("mimetype").compress_type==ZIP_STORED
        names=set(z.namelist())
        root=ET.fromstring(z.read("OEBPS/content.opf"))
        for it in root.findall(".//{http://www.idpf.org/2007/opf}item"):assert "OEBPS/"+it.attrib["href"] in names
    Path("covers").mkdir(exist_ok=True);(Path("covers")/(slug+".png")).write_bytes(imgs["cover.png"])
    print(f"Generated {out}: {len(chapters)} chapters, {len(imgs)} PNGs, {out.stat().st_size} bytes")
if __name__=="__main__":
    for path in sorted(Path("manuscripts").glob("*.json")):build(path)
