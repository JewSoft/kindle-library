from pathlib import Path
from html import escape
import shutil, subprocess
site=Path("site")
site.mkdir(exist_ok=True)
(site/"books").mkdir(exist_ok=True)
rows=[]
titles={"test":"数学学习下载测试（基础版）","math-comprehensive-v3":"数学公式与图表综合测试 V3"}
for src in sorted(Path("books").iterdir(), key=lambda p: (p.stem=="test",p.name)):
    if src.suffix.lower() not in (".txt",".epub"): continue
    dest=site/"books"/src.name
    shutil.copy2(src,dest)
    links=[]
    for ext,opts in [("azw3",[]),("mobi",["--mobi-file-type","old"])]:
        out=dest.with_suffix("."+ext)
        subprocess.run(["ebook-convert",str(src),str(out),"--output-profile","kindle_pw3","--title",titles.get(src.stem,src.stem),*opts],check=True)
        assert out.read_bytes()[60:68]==b"BOOKMOBI"
        links.append(f'<a href="books/{escape(out.name)}">下载 {ext.upper()}</a>')
    rows.append(f'<h2>{escape(titles.get(src.stem,src.stem))}</h2>'+"".join(links)+(f'<a href="books/{escape(src.name)}">下载 EPUB 源文件（供其他设备使用）</a>' if src.suffix==".epub" else ""))
assert rows
(site/"index.html").write_text('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>科工个人图书馆</title><style>body{font-family:serif;margin:18px;line-height:1.6;color:#000;background:#fff}a{display:block;border:1px solid #333;padding:12px;margin:12px 0;color:#000;font-size:20px}</style></head><body><h1>科工个人图书馆</h1><p>Kindle 专用 · 公开学习资料</p>'+''.join(rows)+'</body></html>',encoding="utf-8")
