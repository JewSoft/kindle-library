"""Safe reflowable inline mathematical notation for older Kindle fonts."""
from html import escape
import re
import unicodedata

# Only characters with Unicode super/subscript compatibility decompositions
# in the mathematical and modifier-letter ranges; never normalize whole prose.
RANGES=((0x00b2,0x00b3),(0x00b9,0x00b9),(0x02b0,0x02ff),
        (0x1d2c,0x1dbf),(0x2070,0x209f),(0x2c7c,0x2c7d),
        (0xa69c,0xa69d),(0xa770,0xa770),(0xa7f2,0xa7f4),
        (0xa7f8,0xa7f9),(0x10780,0x107bf),(0x1e030,0x1e06d))
SCRIPTS={}
for a,b in RANGES:
    for cp in range(a,b+1):
        ch=chr(cp); dec=unicodedata.decomposition(ch).split()
        if dec and dec[0] in ("<sub>","<super>"):
            SCRIPTS[ch]=("sub" if dec[0]=="<sub>" else "sup",
                         unicodedata.normalize("NFKC",ch))
MARK=re.compile(r"\[\[(sub|sup):([^\[\]\r\n]+)\]\]")
TOKEN=re.compile(MARK.pattern+"|["+re.escape("".join(SCRIPTS))+"]")
HISTORICAL={"calculus-for-energy-v1","calculus-for-energy-v1-1"}
def script_chars(text):
    return sorted(set(text)&SCRIPTS.keys())
def transform(text,html=True):
    text=str(text)
    out=[]; pos=0; kind=None; chunk=""
    def plain(t):return escape(t) if html else t
    def flush():
        nonlocal kind,chunk
        if kind:
            if script_chars(chunk):raise ValueError("Nested Unicode scripts in explicit notation: "+chunk)
            if html:out.append("<"+kind+">"+escape(chunk)+"</"+kind+">")
            else:out.append(("_" if kind=="sub" else "^")+"("+chunk+")")
            kind=None;chunk=""
    for m in TOKEN.finditer(text):
        if m.start()!=pos:
            flush();out.append(plain(text[pos:m.start()]))
        k,v=(m.group(1),m.group(2)) if m.group(1) else SCRIPTS[m.group(0)]
        if k!=kind:flush();kind=k
        chunk+=v;pos=m.end()
    flush();out.append(plain(text[pos:]))
    result="".join(out)
    if "[[sub:" in result or "[[sup:" in result:raise ValueError("Malformed inline notation: "+text)
    return result
def render(text):return transform(text,True)
def plain_text(text):return transform(text,False)

if __name__=="__main__":
    samples={
      "qₜ、πₜ、Sₜ":"q<sub>t</sub>、π<sub>t</sub>、S<sub>t</sub>",
      "Pₜᶜ、Pₜᵈ":"P<sub>t</sub><sup>c</sup>、P<sub>t</sub><sup>d</sup>",
      "C₁₂、x²、x⁻¹":"C<sub>12</sub>、x<sup>2</sup>、x<sup>−1</sup>",
      "η[[sub:c]]，S[[sub:t+1]]":"η<sub>c</sub>，S<sub>t+1</sub>",
      "x < 2 & y > 0":"x &lt; 2 &amp; y &gt; 0",
      "x[[sup:n-1]]":"x<sup>n-1</sup>",
      "Aₙ、xᵢ、Pᵀ":"A<sub>n</sub>、x<sub>i</sub>、P<sup>T</sup>"
    }
    for src,expected in samples.items():
        assert render(src)==expected,(src,render(src),expected)
    for invalid in ("x[[sub:]]","x[[sup:t","x[[sub:ₜ]]"):
        try:render(invalid)
        except ValueError:pass
        else:raise AssertionError(invalid)
    print("Inline notation regression tests PASS")
