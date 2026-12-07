"""Incremental, content-addressed ebook build. No dependency imports for plan/assemble."""
from pathlib import Path
import hashlib, json, os, re, shutil, subprocess, sys, tempfile

CACHE=Path(".book-cache")
PLAN=Path(".kindle-plan.json")
TEST="math-comprehensive-v3"
STATIC={"test":"数学学习下载测试（基础版）",TEST:"数学公式与图表综合测试 V3"}
SCHEMA="products-v1"

def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()
def fingerprint(parts):
    h=hashlib.sha256()
    for p in parts:
        h.update(str(p).encode());h.update(b"\0");h.update(sha(Path(p)).encode());h.update(b"\0")
    return h.hexdigest()
def expected(item):
    s=item["slug"]
    return [s+item["suffix"],s+".azw3",s+".mobi"]+([s+".png"] if item["kind"]=="formal" else [])
def valid(item):
    d=CACHE/item["slug"]
    try:
        m=json.loads((d/"product.json").read_text())
        if m["fingerprint"]!=item["fingerprint"] or set(m["files"])!=set(expected(item)):return False
        for n,v in m["files"].items():
            p=d/n
            if not p.is_file() or p.is_symlink() or p.stat().st_size!=v["bytes"] or sha(p)!=v["sha256"]:return False
            if p.suffix in (".azw3",".mobi"):
                with p.open("rb") as f:
                    f.seek(60)
                    if f.read(8)!=b"BOOKMOBI":return False
        return True
    except (OSError,ValueError,KeyError,TypeError):return False
def items():
    base=["Dockerfile","pipeline.py"]
    result=[]
    def add(slug,kind,path,title,suffix,extra):
        if not re.fullmatch(r"[a-z0-9-]+",slug):raise ValueError(slug)
        result.append(dict(slug=slug,kind=kind,path=str(path),title=title,suffix=suffix,
                           fingerprint=fingerprint(base+[str(path)]+extra)))
    add(TEST,"test",Path("generate_test.py"),STATIC[TEST],".epub",[])
    for p in sorted(Path("manuscripts").glob("*.json")):
        b=json.loads(p.read_text(encoding="utf-8"))
        add(p.stem,"formal",p,b["title"],".epub",["generate_books.py","inline_math.py"])
    reserved={x["slug"] for x in result}
    for p in sorted(Path("books").iterdir()):
        if p.suffix.lower() in (".epub",".txt") and p.stem not in reserved:
            add(p.stem,"source",p,STATIC.get(p.stem,p.stem),p.suffix,[])
    assert len({x["slug"] for x in result})==len(result)
    return result
def plan(require_all=False):
    entries=items()
    for x in entries:
        x["hit"]=valid(x)
        print(("REUSE" if x["hit"] else "BUILD"),x["slug"],x["fingerprint"][:12],flush=True)
    misses=sum(not x["hit"] for x in entries)
    print(f"Plan: {len(entries)-misses} reused, {misses} to build",flush=True)
    if require_all:assert misses==0,"Products must all validate after build"
    PLAN.write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding="utf-8")
    if os.getenv("GITHUB_OUTPUT") and not require_all:
        with open(os.environ["GITHUB_OUTPUT"],"a") as f:
            f.write(f"misses={misses}\nhits={len(entries)-misses}\n")
def generate():
    entries=json.loads(PLAN.read_text())
    # Use the same rendering code and conversion options as the verified edition.
    CACHE.mkdir(exist_ok=True)
    for x in entries:
        if valid(x):continue
        slug=x["slug"]; print("GENERATE",slug,flush=True)
        if x["kind"]=="formal":
            import generate_books
            generate_books.build(Path(x["path"]))
            src=Path("books")/(slug+".epub")
        elif x["kind"]=="test":
            subprocess.run(["/usr/bin/python3","generate_test.py"],check=True,timeout=240)
            src=Path("books")/(slug+".epub")
        else:src=Path(x["path"])
        with tempfile.TemporaryDirectory(prefix="product-",dir=CACHE) as tmp:
            d=Path(tmp)
            shutil.copy2(src,d/(slug+x["suffix"]))
            if x["kind"]=="formal":shutil.copy2(Path("covers")/(slug+".png"),d/(slug+".png"))
            for ext,opts in ((".azw3",[]),(".mobi",["--mobi-file-type","old"])):
                out=d/(slug+ext)
                subprocess.run(["ebook-convert",str(src),str(out),"--output-profile","kindle_pw3","--title",x["title"],*opts],check=True,timeout=240)
                assert out.read_bytes()[60:68]==b"BOOKMOBI",out
            files={n:{"bytes":(d/n).stat().st_size,"sha256":sha(d/n)} for n in expected(x)}
            (d/"product.json").write_text(json.dumps({"fingerprint":x["fingerprint"],"files":files},indent=2))
            final=CACHE/slug
            if final.exists():shutil.rmtree(final)
            shutil.copytree(d,final)
        assert valid(x),slug
def assemble():
    entries=items()
    wanted={x["slug"] for x in entries}
    for x in entries:assert valid(x),f"Missing or corrupt product: {x['slug']}"
    for d in CACHE.iterdir():
        if d.is_dir() and d.name not in wanted:shutil.rmtree(d)
    # Never publish the cache or stale site content.
    site=Path("site")
    if site.exists():shutil.rmtree(site)
    (site/"books").mkdir(parents=True)
    Path("covers").mkdir(exist_ok=True)
    for x in entries:
        s=x["slug"];d=CACHE/s
        src=Path("books")/(s+x["suffix"])
        shutil.copy2(d/src.name,src)
        for ext in (".azw3",".mobi"):shutil.copy2(d/(s+ext),site/"books"/(s+ext))
        if x["kind"]=="formal":shutil.copy2(d/(s+".png"),Path("covers")/(s+".png"))
    subprocess.run([sys.executable,"build.py","--reuse-products"],check=True)
    subprocess.run([sys.executable,"validate_release.py"],check=True)
    # Confirm all final output binaries equal the checked cache.
    for x in entries:
        d=CACHE/x["slug"]
        for n in expected(x):
            p=site/("covers" if n.endswith(".png") else "books")/n
            assert sha(p)==sha(d/n),p
    print("ASSEMBLY PASS: all current books; cached and published bytes match",flush=True)
if __name__=="__main__":
    cmd=sys.argv[1]
    if cmd=="plan":plan("--require-all" in sys.argv)
    elif cmd=="generate":generate()
    elif cmd=="assemble":assemble()
    else:raise SystemExit("plan | generate | assemble")
