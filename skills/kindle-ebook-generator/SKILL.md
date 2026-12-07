---
name: kindle-ebook-generator
description: Generate Chinese reflowable Kindle textbooks with mathematically precise formulas, high-contrast diagrams, EPUB/AZW3/MOBI and publish to JewSoft/kindle-library when explicitly requested. Use for Kindle教材、数学讲义、电子书及个人书库发布.
---
# Kindle 电子书制作与发布规范 V1.0

## 触发及安全边界
用户要求制作 Kindle 教材/讲义时使用。仅在明确要求发布到公开书库时提交 GitHub；公司内部材料、个人信息、未获公开授权的版权材料不得上传。书库地址固定：https://jewsoft.github.io/kindle-library/ 。设备：Paperwhite 第七代（2015），固件 5.16.2.1.1。AZW3 主格式，MOBI 旧格式备选，EPUB 保留源文件。

## 内容
先确认主题、深度及来源；有明确资料则忠实基于原文。面向能源产品经理的数学教材采用“直观解释—严格定义—逐步推导—单位/适用条件—电力算例—常见误区—习题”。一般完整课程按章节分解，避免把聊天记录直接堆砌。算例用公开或自编数据，注明假设。检验每个推导、数值、单位及图表对应关系；对重要概念解释数学符号。

## 结构化输入与可复用渲染
仓库 generate_books.py 读取 manuscripts/*.json（一个文件对应一本书；英文小写 slug，版本变更用新 slug，避免 Kindle 下载缓存/旧书冲突）。参考 manuscripts/calculus-for-energy-v1.json。
字段：title, series, cover_title, cover_subtitle, version, date（ISO 日期）, description, category, chapters；每章 title 和 blocks。block type: p/h/note（text）；list（items）；formula（lines 字符串或 1–5 行数组；align true 按首个等号对齐；可选 size）；chart（x/y/series，每 series 的 points 为 [x,y] 列表，可选 label/fill；caption）；matrix（rows）；table（headers/rows）。
统一正文使用 XHTML/CSS 重排；中文正文优先设备自带宋体（STSong、STSongSC、serif），常规字重，标题加粗；不嵌入或分发设备字体文件，允许读者通过 Aa 调整字体。V1.1 字体方案须实机复核；短行内数学符号用 Unicode，独立复杂公式使用 MathText/LaTeX 语法渲染的黑白 PNG；MathText 不支持的语法改为分行或经完整 LaTeX 渲染的图像，不声称原生 MathML 可用。不得提交无法解析的公式。
固定画布 6 英寸×180 dpi（1080 px 宽），默认 28 pt，保留 A/B/C 实测基准；自动测量实际字形，压缩公式垂直留白，长式拆行，最低渲染字号 18 pt，超过限制应拆分而非继续缩小。连续等式按等号对齐，矩阵间距按阶数收缩。图片用黑白高对比度，线型而非颜色区分，中文坐标和图例尽量大；表格优先不超过 4 列，必要时拆表。标题与紧随公式/图表合组，尽量避免孤立标题；Kindle 动态分页仍需实测。

## 执行
1. 获取最新仓库 main、检查现有文件和元数据。新增独立 manuscript JSON，保留既有书籍。勿使用未经授权的仓库。
2. 本地如有依赖可运行 python3 generate_books.py，检查 ZIP/manifest/NCX/XHTML 和图像；没有则使用 GitHub Actions。Ubuntu 安装 calibre、python3-matplotlib、fonts-noto-cjk。云端运行 generate_test.py（历史测试）、generate_books.py、build.py。
3. Calibre 命令：ebook-convert input.epub output.azw3 --output-profile kindle_pw3；MOBI 加 --mobi-file-type old。不要自己实现格式转换，也不要将改扩展名当转换。
4. 明确要求发布时，在同一 commit 新增稿件/必要渲染修改，保留其他文件；检查 push 后 Actions build 和 deploy 结果、日志及生成文件。检查转换后 BOOKMOBI 签名；转换成功不等于真机排版通过。未成功时明确报告错误，不宣称上线。
5. 网站 build.py 自动索引封面、分类、版本、日期、固定主页、下载地址；告诉用户收藏固定主页，点“刷新书库”或浏览器刷新。仅已验证上线的链接标为可下载。必要时检查旧浏览器缓存；不要要求每次手输版本参数。
6. 实机验收：目录跳转、中文、复杂公式、图表、分页、字号调节、AZW3 下载/离线打开。根据反馈调整，不因一次成功就声称所有格式已通过。

## 输出及状态
报告书名、章数、图数、版本、源格式、AZW3/MOBI、固定书库链接、实际 Actions 状态及未验证项目。仓库内本文件是可复用 Skill 定义；如需在其他 Codex/ChatGPT 环境安装，需该环境支持自定义 Skill 并显式导入，不假定当前会话已安装。
