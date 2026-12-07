from pathlib import Path
from html import escape
from datetime import datetime, timezone, timedelta
import shutil, subprocess, json, os, sys
REUSE_PRODUCTS='--reuse-products' in sys.argv
site=Path("site");site.mkdir(exist_ok=True)
(site/"books").mkdir(exist_ok=True);(site/"covers").mkdir(exist_ok=True)
meta={
"test":{"title":"数学学习下载测试（基础版）","category":"兼容性测试","version":"V1","date":"2026-12-07","description":"简单中文及数学字符，用于验证下载。"},
"math-comprehensive-v3":{"title":"数学公式与图表综合测试 V3","category":"兼容性测试","version":"V3","date":"2026-12-07","description":"10章、25张图片：公式、矩阵、数学图表、流程图。"}
}
for p in Path("manuscripts").glob("*.json"):
    meta[p.stem]=json.loads(p.read_text(encoding="utf-8"))
groups={}; count=0
for src in sorted(Path("books").iterdir()):
    if src.suffix.lower() not in (".txt",".epub"):continue
    m=meta.get(src.stem,{"title":src.stem,"category":"其他资料","version":"","date":"","description":""})
    dest=site/"books"/src.name;shutil.copy2(src,dest)
    links=[]
    for ext,opts in [("azw3",[]),("mobi",["--mobi-file-type","old"])]:
        out=dest.with_suffix("."+ext)
        if REUSE_PRODUCTS:
            assert out.is_file(), f"Missing prepared product: {out}"
        else:
            subprocess.run(["ebook-convert",str(src),str(out),"--output-profile","kindle_pw3","--title",m["title"],*opts],check=True,timeout=240)
        assert out.read_bytes()[60:68]==b"BOOKMOBI"
        links.append(f'<a class="download" href="books/{escape(out.name)}">下载 {ext.upper()}'+("（推荐）" if ext=="azw3" else "（备用）")+"</a>")
    if src.suffix==".epub":links.append(f'<a class="minor" href="books/{escape(src.name)}">EPUB 源文件（手机/电脑）</a>')
    cover=Path("covers")/(src.stem+".png"); coverhtml=""
    if cover.exists():
        shutil.copy2(cover,site/"covers"/cover.name)
        coverhtml=f'<img class="cover" src="covers/{escape(cover.name)}" alt="封面"/>'
    card=f'<div class="book">{coverhtml}<h3>{escape(m["title"])}</h3><p class="meta">{escape(m.get("version",""))} · {escape(m.get("date",""))}'+(f' · {len(m["chapters"])}章' if "chapters" in m else "")+f'</p><p>{escape(m.get("description",""))}</p>'+"".join(links)+'</div>'
    if m.get("approved_layout_reference"):card=card.replace('<h3>','<p class="meta"><strong>正式排版基准 V1.1</strong></p><h3>',1)
    groups.setdefault(m["category"],[]).append((m.get("date",""),card));count+=1
assert count
order=sorted(groups,key=lambda x:({"历史版本":1,"兼容性测试":2}.get(x,0),x))
sections="".join(f'<h2 id="g{i}">{escape(cat)}</h2>'+"".join(card for _,card in sorted(groups[cat],reverse=True)) for i,cat in enumerate(order))
nav=" · ".join(f'<a href="#g{i}">{escape(cat)}</a>' for i,cat in enumerate(order))
stamp=datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d %H:%M")
rev=os.environ.get("GITHUB_SHA","local")[:8]
html='''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Cache-Control" content="no-cache"><title>科工个人图书馆</title><style>body{max-width:650px;margin:16px auto;padding:0 12px;font-family:serif;line-height:1.5;background:white;color:black}h1{font-size:1.6em;margin:.3em 0}h2{font-size:1.25em;border-bottom:2px solid #333;padding-bottom:.25em}h3{font-size:1.15em;margin:.25em 0}a{color:black}p{margin:.45em 0}.meta{font-size:.86em}.book{border:1px solid #444;padding:12px;margin:12px 0;overflow:hidden}.cover{width:76px;height:auto;float:right;margin:0 0 8px 8px}.download{display:block;clear:both;border:1px solid #333;padding:10px;margin:8px 0;font-size:1.05em;text-align:center}.minor{display:block;font-size:.9em;text-align:center;padding:5px}.refresh{display:block;padding:10px;border:2px solid #333;text-align:center;font-weight:bold}footer{border-top:1px solid #666;margin-top:20px;padding:12px 0;font-size:.85em}</style></head><body><h1>科工个人图书馆</h1><p>Kindle 专用 · 公开学习资料</p>'''
html+=f'<p class="meta">最近发布：{stamp}（北京时间） · {count}本 · {escape(rev)}</p>'
# Keep the permanent bookmark; one tap generates a fresh URL without typing.
# The static fallback link works without JS, and browser reload remains available.
html+=f'<a class="refresh" href="./?refresh={escape(rev)}" onclick="window.location.href=\'./?refresh=\'+new Date().getTime();return false;">刷新书库 / 查看最新发布</a>'
html+='<p class="meta">收藏固定主页即可；点击上方“刷新书库”查看新增教材。推荐下载 AZW3，MOBI 为备用格式。</p><p>'+nav+'</p>'+sections
html+='<footer>公开书库 · 无需登录 · 优先下载 AZW3。<br>固定主页：<a href="./">返回书库首页</a></footer></body></html>'
(site/"index.html").write_text(html,encoding="utf-8")
print(f"Published index with {count} books")
