"""Release checks: structural validation, not a replacement for Kindle review."""
from pathlib import Path
from zipfile import ZipFile, ZIP_STORED
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import xml.etree.ElementTree as ET
import json, posixpath, struct
from inline_math import script_chars, HISTORICAL
from pipeline import items, expected

OPF="{http://www.idpf.org/2007/opf}"
NCX="{http://www.daisy.org/z3986/2005/ncx/}"
XHTML="{http://www.w3.org/1999/xhtml}"
BASELINE="calculus-for-energy-v1-1-1"
SONG_RULE="font-family: STSong, STSongSC, serif;"
class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="a" and "href" in a:self.links.append(a["href"])
        if tag=="img" and "src" in a:self.links.append(a["src"])
def check_epub(path,formal,legacy=False,prebuilt=False):
    with ZipFile(path) as z:
        assert z.testzip() is None
        assert z.namelist()[0]=="mimetype" and z.getinfo("mimetype").compress_type==ZIP_STORED
        assert z.read("mimetype")==b"application/epub+zip"
        names=set(z.namelist())
        package_path="OEBPS/content.opf"
        if prebuilt:
            container=ET.fromstring(z.read("META-INF/container.xml"))
            package_path=next(el.attrib["full-path"] for el in container.iter() if el.tag.endswith("}rootfile"))
        base=posixpath.dirname(package_path)
        opf=ET.fromstring(z.read(package_path))
        items={i.attrib["id"]:i.attrib["href"] for i in opf.findall(".//"+OPF+"item")}
        for href in items.values():assert posixpath.join(base,unquote(href)) in names,(path,href)
        for node in opf.findall(".//"+OPF+"itemref"):assert node.attrib["idref"] in items
        toc=next(i.attrib["href"] for i in opf.findall(".//"+OPF+"item") if i.attrib["media-type"]=="application/x-dtbncx+xml")
        ncx=ET.fromstring(z.read(posixpath.join(base,unquote(toc))))
        nav=ncx.findall(".//"+NCX+"navPoint")
        assert nav
        for node in ncx.findall(".//"+NCX+"content"):assert posixpath.join(base,unquote(node.attrib["src"].split("#")[0])) in names
        scripts=[]
        for name in names:
            if not name.endswith(".xhtml"):continue
            doc=ET.fromstring(z.read(name))
            if formal and path.stem not in HISTORICAL:
                visible="".join(doc.itertext())
                assert not script_chars(visible),(path,name,script_chars(visible))
                assert "[[sub:" not in visible and "[[sup:" not in visible,(path,name)
                scripts.extend(el.tag for el in doc.iter() if el.tag in (XHTML+"sub",XHTML+"sup"))
                if path.stem=="calculus-for-energy-v1-1-1" and name=="OEBPS/ch09.xhtml":
                    raw=z.read(name).decode()
                    for token in ["q<sub>t</sub>","π<sub>t</sub>","S<sub>t</sub>","P<sub>t</sub><sup>c</sup>","P<sub>t</sub><sup>d</sup>","η<sub>c</sub>","η<sub>d</sub>"]:
                        assert token in raw,(name,token)
            for el in doc.iter():
                ref=el.get("src") or el.get("href")
                if ref and not urlsplit(ref).scheme and urlsplit(ref).path:
                    target=posixpath.normpath(posixpath.join(posixpath.dirname(name),unquote(urlsplit(ref).path)))
                    assert target in names,(path,name,target)
        if prebuilt:
            css="".join(z.read(n).decode() for n in names if n.endswith(".css"))
            compact="".join(css.split())
            for rule in ("font-family:STSong,STSongSC,serif","line-height:1.5","text-indent:2em"):
                assert rule in compact,(path,rule)
            assert "@font-face" not in css
            assert scripts.count(XHTML+"sub")>0 and scripts.count(XHTML+"sup")>0
            assert path.read_bytes()==(Path("manuscripts")/path.name).read_bytes()
        if formal and not legacy and not prebuilt:
            css=z.read("OEBPS/style.css").decode()
            for rule in [SONG_RULE,"line-height:1.5;","text-indent:2em;","font-weight:normal;","h1,h2,th{font-weight:bold;}"]:
                assert rule in css,(path,rule)
            assert "@font-face" not in css
        imgs=[n for n in names if n.endswith(".png")]
        for name in imgs:
            data=z.read(name);assert data[:8]==b"\x89PNG\r\n\x1a\n"
            w,h=struct.unpack(">II",data[16:24]);assert w>0 and h>0
            if formal and not prebuilt and name!="OEBPS/images/cover.png":assert w==1080,(name,w)
        if path.stem in (BASELINE,"calculus-for-energy-v1-1-1"):assert len(nav)==11 and len(imgs)==44
        if formal and path.stem not in HISTORICAL:print(f"Inline notation PASS: {path.name}, {scripts.count(XHTML+'sub')} sub and {scripts.count(XHTML+'sup')} sup elements")
        print(f"EPUB PASS: {path.name}, {len(nav)} navigation entries, {len(imgs)} PNG images")
site=Path("site"); parser=Links()
page=(site/"index.html").read_text(encoding="utf-8");parser.feed(page)
assert "正式排版基准 V1.1" in page and "刷新书库" in page
for link in parser.links:
    u=urlsplit(link)
    if not u.scheme and u.path and u.path not in (".","./"):
        assert (site/unquote(u.path)).is_file(),link
assert (site/"books"/(BASELINE+".epub")).is_file()
# Ensure the deployed directory contains exactly the active source catalog.
catalog=items()
expected_books={n for item in catalog for n in expected(item) if not n.endswith(".png")}
expected_covers={n for item in catalog for n in expected(item) if n.endswith(".png")}
assert {p.name for p in (site/"books").iterdir()}==expected_books, "Unexpected or missing book files"
assert {p.name for p in (site/"covers").iterdir()}==expected_covers, "Unexpected or missing cover files"
assert {urlsplit(x).path.removeprefix("books/") for x in parser.links if urlsplit(x).path.startswith("books/")}=={n for n in expected_books if not n.endswith(".txt")}, "Unexpected or missing book links"
print(f"Catalog PASS: {len(catalog)} active books; {len(expected_books)} files; {len(expected_covers)} covers")
for path in sorted((site/"books").glob("*.epub")):
    src=Path("manuscripts")/(path.stem+".json")
    formal=src.exists()
    meta=json.loads(src.read_text(encoding="utf-8")) if formal else {}
    check_epub(path,formal,meta.get("typography")=="legacy",meta.get("prebuilt_epub",False))
for path in sorted((site/"books").iterdir()):
    if path.suffix not in (".epub",".txt"):continue
    for ext in (".azw3",".mobi"):
        out=path.with_suffix(ext);assert out.is_file() and out.read_bytes()[60:68]==b"BOOKMOBI",out
        assert "books/"+out.name in parser.links,out
        print(f"Kindle file PASS: {out.name} ({out.stat().st_size} bytes)")
print("Release validation PASS")
