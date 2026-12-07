"""Generate a reproducible, public-domain Kindle compatibility test EPUB."""
from pathlib import Path
from html import escape
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
from io import BytesIO
import math
import xml.etree.ElementTree as ET
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle
import numpy as np

TITLE="数学公式与图表综合测试 V3"
UID="urn:uuid:29c6f181-884e-4b9d-8347-cd090ae70403"
plt.rcParams.update({"mathtext.fontset":"stix","font.size":12,"axes.unicode_minus":False,"figure.facecolor":"white","savefig.facecolor":"white"})
font=FontProperties(fname="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
images={}
chapters=[]
def save(name,fig):
    b=BytesIO()
    fig.savefig(b,format="png",dpi=170,facecolor="white")
    plt.close(fig)
    images[name+".png"]=b.getvalue()
    return '<div class="figure"><img src="images/'+name+'.png" alt="'+name+'"/></div>'
def formula(name,lines,fs=21):
    if isinstance(lines,str): lines=[lines]
    height=max(0.78,0.69*len(lines))
    fig=plt.figure(figsize=(6,height))
    for i,s in enumerate(lines):
        fig.text(.5,1-(i+.5)/len(lines),"$"+s+"$",fontsize=fs,ha="center",va="center",color="black")
    fig.canvas.draw()
    renderer=fig.canvas.get_renderer()
    for t in fig.texts:
        if t.get_window_extent(renderer).width>fig.bbox.width*.94:
            t.set_fontsize(fs*fig.bbox.width*.94/t.get_window_extent(renderer).width)
    return save(name,fig)
def chapter(title,body): chapters.append((title,body))
def para(s): return "<p>"+s+"</p>"
def h(s): return "<h2>"+s+"</h2>"
def plot(name,x,y,xlabel,ylabel,extra=None,labels=None):
    fig,ax=plt.subplots(figsize=(6,3.6))
    ax.plot(x,y,color="black",lw=2,label=labels[0] if labels else None)
    if extra is not None: ax.plot(x,extra,color="black",lw=1.6,ls="--",label=labels[1])
    ax.set_xlabel(xlabel,fontproperties=font,fontsize=14)
    ax.set_ylabel(ylabel,fontproperties=font,fontsize=14)
    ax.grid(True,color=".78",ls=":",lw=.7)
    if labels: ax.legend(prop=font,loc="best")
    fig.tight_layout()
    return save(name,fig)
def matrix(name,arr):
    n,m=len(arr),len(arr[0]);fig,ax=plt.subplots(figsize=(6,0.54*n+.48))
    ax.set_xlim(0,6);ax.set_ylim(0,n+.6);ax.axis("off")
    left,right=1.0,5.0
    for x,d in [(left,.23),(right,-.23)]:
        ax.plot([x+d,x,x,x+d],[n+.25,n+.25,.35,.35],color="black",lw=1.8)
    for i,row in enumerate(arr):
        for j,value in enumerate(row):
            ax.text(left+.45+(right-left-.9)*(j/(m-1) if m>1 else .5),n-i-.2,str(value),ha="center",va="center",fontsize=20)
    return save(name,fig)
chapter("01 阅读说明",para("这是第三轮综合测试。电子书源文件为 EPUB，由 GitHub Actions 使用 Calibre 转换成 AZW3 和 MOBI。请优先下载 AZW3，再与 MOBI 对照。")+para("重点检查字号、公式上下标、跨页、图表中文、目录和离线阅读。所有算例与曲线均为自编示例，不含真实项目数据。"))
s=r"\frac{\partial f}{\partial x}=2x+y"
chapter("02 公式字号对照",para("同一公式使用统一宽度画布，依次测试三档数学字号。")+h("A：小号")+formula("size-a",s,16)+h("B：标准号")+formula("size-b",s,21)+h("C：大号")+formula("size-c",s,26)+para("行内字符测试：f(x)=x²；α、β、λ、Σ、∂、∇、∞、≤、≥。请比较图片公式与正文的比例。"))
chapter("03 微分与积分",para("设发电成本函数为 C(Q)=100+20Q+Q²，Q 为一小时内的发电量（MWh），C 为总成本（元）。")+formula("derivative",[r"\frac{dC}{dQ}=\lim_{h\to0}\frac{C(Q+h)-C(Q)}{h}",r"=20+2Q"])+h("换元积分：多行推导")+formula("integral",[r"I=\int_0^1 xe^{x^2}\,dx",r"u=x^2,\quad du=2x\,dx",r"I=\frac{1}{2}\int_0^1 e^u\,du",r"=\frac{e-1}{2}"])+h("二重积分")+formula("double-integral",r"\int_0^1\int_0^2(x+y)\,dy\,dx=3")+para("多行公式应完整显示，积分上下限和分式线不可缺失。"))
chapter("04 线性代数与梯度",para("矩阵元素使用独立图片绘制，测试括号、元素间距和复杂结构。")+h("三阶矩阵")+matrix("matrix3",[[2,1,0],[1,3,1],[0,1,2]])+h("四阶矩阵")+matrix("matrix4",[[4,-1,0,0],[-1,4,-1,0],[0,-1,4,-1],[0,0,-1,4]])+h("梯度与海森矩阵")+formula("gradient",r"\nabla f=(2x+y,\ x+2y)^T")+matrix("hessian",[[2,1],[1,2]])+h("线性方程组")+formula("system",[r"2x_1+x_2=5",r"x_1+3x_2=7",r"x_1=\frac{8}{5},\quad x_2=\frac{9}{5}"]))
x=np.linspace(0,3,200)
fig,ax=plt.subplots(figsize=(6,3.5))
ax.plot(x,x*x,"k-",lw=2,label="函数")
ax.plot(x,2*x-1,"k--",lw=1.5,label="切线")
ax.scatter([1],[1],color="black")
ax.set_xlabel("自变量",fontproperties=font);ax.set_ylabel("函数值",fontproperties=font)
ax.legend(prop=font);ax.grid(ls=":",color=".75");fig.tight_layout()
tangent=save("tangent",fig)
fig,ax=plt.subplots(figsize=(6,3.5))
ax.plot(x,x*x,"k-",lw=2)
xx=np.linspace(0,2,100)
ax.fill_between(xx,0,xx*xx,color=".85",edgecolor="black",hatch="//")
ax.set_xlabel("积分区间",fontproperties=font);ax.set_ylabel("函数值",fontproperties=font)
ax.grid(ls=":",color=".8");fig.tight_layout()
area=save("area",fig)
fig,ax=plt.subplots(figsize=(6,4))
X,Y=np.meshgrid(np.linspace(-2,2,150),np.linspace(-2,2,150))
cs=ax.contour(X,Y,X**2+X*Y+Y**2,levels=[.5,1,2,3,4,6],colors="black")
ax.clabel(cs,fontsize=10)
ax.annotate("",xy=(1.65,1.15),xytext=(.7,.4),arrowprops=dict(arrowstyle="->",lw=2,color="black"))
ax.set_xlabel("变量 x",fontproperties=font);ax.set_ylabel("变量 y",fontproperties=font)
ax.set_aspect("equal");fig.tight_layout()
contour=save("contour",fig)
chapter("05 数学插图",h("函数与切线")+tangent+para("实线是函数，虚线是 x=1 处的切线。")+h("定积分与面积")+area+para("斜线阴影表示积分区间下方的面积。")+h("等高线与梯度")+contour+para("箭头表示沿梯度方向上升的示意。请检查中文坐标、曲线与阴影是否清楚。"))
z=np.linspace(-4,4,240)
chapter("06 概率与级数",h("泰勒展开")+formula("series",r"e^x=\sum_{n=0}^{\infty}\frac{x^n}{n!}=1+x+\frac{x^2}{2!}+\cdots")+h("贝叶斯公式")+formula("bayes",r"P(A\mid B)=\frac{P(B\mid A)P(A)}{P(B)}")+h("正态分布")+formula("normal",r"f(x)=\frac{1}{\sigma\sqrt{2\pi}}e^{-\frac{(x-\mu)^2}{2\sigma^2}}")+plot("normal-curve",z,np.exp(-z*z/2)/math.sqrt(2*math.pi),"随机变量","概率密度")+para("标准正态分布的均值为 0，标准差为 1。"))
chapter("07 电力经济学与优化",para("两台机组共同满足总需求 D。在不考虑网损且最优解不触及出力边界时，可用等式约束的拉格朗日乘子法求解。")+formula("objective",r"\min_{P_1,P_2}\ C_1(P_1)+C_2(P_2)")+formula("constraints",[r"P_1+P_2=D",r"P_i^{\min}\leq P_i\leq P_i^{\max}"])+h("拉格朗日函数")+formula("lagrange",[r"\mathcal{L}=C_1(P_1)+C_2(P_2)",r"+\lambda(D-P_1-P_2)"])+h("一阶最优条件")+formula("conditions",[r"\frac{\partial\mathcal{L}}{\partial P_1}=C_1'(P_1)-\lambda=0",r"\frac{\partial\mathcal{L}}{\partial P_2}=C_2'(P_2)-\lambda=0",r"\frac{\partial\mathcal{L}}{\partial\lambda}=D-P_1-P_2=0"])+para("内点最优解满足边际成本相等；在适当的可微性条件下，乘子 λ 是最优成本随需求变化的边际值。"))
t=np.arange(96)/4
load=5+1.2*np.exp(-((t-10)/3)**2)+2.5*np.exp(-((t-19)/3)**2)
shift=.7*np.exp(-((t-3)/2.5)**2)-.7*np.exp(-((t-19)/2.5)**2)
price=.24+.22*np.exp(-((t-19)/2.5)**2)-.20*np.exp(-((t-12)/3)**2)
table='<table><thead><tr><th>时段</th><th>调节前 MW</th><th>调节后 MW</th></tr></thead><tbody><tr><td>00–06</td><td>5.0</td><td>5.7</td></tr><tr><td>11–15</td><td>6.0</td><td>6.0</td></tr><tr><td>18–21</td><td>7.5</td><td>6.8</td></tr></tbody></table>'
chapter("08 虚拟电厂图表",para("以下 96 点负荷和电价曲线仅用于电子墨水屏测试；表格为独立的示意数据，并非实际项目统计。")+h("96 点负荷曲线")+plot("load",t,load,"时间（小时）","功率（MW）",load+shift,["调节前","调节后"])+h("96 点电价曲线")+plot("price",t,price,"时间（小时）","电价（元/kWh）")+h("三列表格")+table+para("请检查表格是否超出屏幕，线型与单位是否易读。"))
fig,ax=plt.subplots(figsize=(6,4.5));ax.set_xlim(0,6);ax.set_ylim(0,5);ax.axis("off")
for i,label in enumerate(["资源接入与数据采集","负荷预测与价格预测","协同优化与策略生成","交易执行及收益复盘"]):
    y=4.35-i*1.17
    ax.add_patch(Rectangle((.65,y-.32),4.7,.64,fill=False,ec="black",lw=1.5))
    ax.text(3,y,label,fontproperties=font,fontsize=17,ha="center",va="center")
    if i<3: ax.annotate("",xy=(3,y-.83),xytext=(3,y-.32),arrowprops=dict(arrowstyle="->",lw=1.4,color="black"))
chapter("09 中文流程图",save("flow",fig)+para("检查矩形、箭头和中文是否完整，以及图片是否可以放大。"))
chapter("10 测试记录",para("建议分别打开 AZW3 和 MOBI：检查第二章 A/B/C 字号、第三章多行公式、第四章四阶矩阵、第五章等高线、第八章曲线与表格、第九章流程图。")+para("从目录直接跳转至第七章，调整字号后再次查看公式和图表。最后关闭 Wi-Fi，确认本地书籍仍可阅读。"))
toc='<h2 id="toc">目录</h2><ol>'+''.join(f'<li><a href="ch{i:02}.xhtml">{escape(title)}</a></li>' for i,(title,_) in enumerate(chapters,1))+'</ol>'
chapters[0]=(chapters[0][0],chapters[0][1]+toc)
css='body{margin:4%;line-height:1.55;} h1{font-size:1.5em;margin:0 0 1em;} h2{font-size:1.12em;margin:1.1em 0 .4em;page-break-after:avoid;} p{text-indent:2em;margin:.6em 0;} .figure{text-align:center;margin:.65em 0;page-break-inside:avoid;} img{width:100%;max-width:100%;height:auto;} table{width:100%;border-collapse:collapse;font-size:.85em;} th,td{border:1px solid #444;padding:.3em;text-align:center;} li{margin:.4em 0;}'
manifest='<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/><item id="css" href="style.css" media-type="text/css"/>'
spine='';nav=''
out=Path("books/math-comprehensive-v3.epub")
out.parent.mkdir(exist_ok=True)
with ZipFile(out,"w",compression=ZIP_DEFLATED) as zz:
    zz.writestr("mimetype","application/epub+zip",compress_type=ZIP_STORED)
    zz.writestr("META-INF/container.xml",'<?xml version="1.0" encoding="UTF-8"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
    zz.writestr("OEBPS/style.css",css)
    for i,(title,body) in enumerate(chapters,1):
        file=f"ch{i:02}.xhtml"
        doc=f'<?xml version="1.0" encoding="UTF-8"?><html xmlns="http://www.w3.org/1999/xhtml" xml:lang="zh-CN"><head><title>{escape(title)}</title><link rel="stylesheet" type="text/css" href="style.css"/></head><body><h1>{escape(title)}</h1>{body}</body></html>'
        ET.fromstring(doc)
        zz.writestr("OEBPS/"+file,doc)
        manifest+=f'<item id="ch{i}" href="{file}" media-type="application/xhtml+xml"/>'
        spine+=f'<itemref idref="ch{i}"/>'
        nav+=f'<navPoint id="nav{i}" playOrder="{i}"><navLabel><text>{escape(title)}</text></navLabel><content src="{file}"/></navPoint>'
    for i,(name,data) in enumerate(images.items()):
        zz.writestr("OEBPS/images/"+name,data)
        manifest+=f'<item id="img{i}" href="images/{name}" media-type="image/png"/>'
    opf=f'<?xml version="1.0" encoding="UTF-8"?><package xmlns="http://www.idpf.org/2007/opf" version="2.0" unique-identifier="uid"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="uid">{UID}</dc:identifier><dc:title>{TITLE}</dc:title><dc:creator>ChatGPT</dc:creator><dc:language>zh-CN</dc:language></metadata><manifest>{manifest}</manifest><spine toc="ncx">{spine}</spine><guide><reference type="toc" title="目录" href="ch01.xhtml#toc"/></guide></package>'
    ncx=f'<?xml version="1.0" encoding="UTF-8"?><ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1"><head><meta name="dtb:uid" content="{UID}"/><meta name="dtb:depth" content="1"/><meta name="dtb:totalPageCount" content="0"/><meta name="dtb:maxPageNumber" content="0"/></head><docTitle><text>{TITLE}</text></docTitle><navMap>{nav}</navMap></ncx>'
    ET.fromstring(opf);ET.fromstring(ncx)
    zz.writestr("OEBPS/content.opf",opf);zz.writestr("OEBPS/toc.ncx",ncx)
with ZipFile(out) as zz:
    assert zz.testzip() is None
    assert len(images)>=20
print(f"Generated {out}: {len(chapters)} chapters, {len(images)} PNG images, {out.stat().st_size} bytes")
