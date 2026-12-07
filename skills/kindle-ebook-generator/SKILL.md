---
name: kindle-ebook-generator
description: Generate Chinese reflowable Kindle textbooks with mathematically precise formulas, high-contrast diagrams, EPUB/AZW3/MOBI and publish to JewSoft/kindle-library when explicitly requested. Use for Kindle教材、数学讲义、电子书及个人书库发布.
---
# Kindle 电子书制作与发布规范 V1.1.1（沿用 V1.1 正式排版基准）

## 触发及安全边界
用户要求制作 Kindle 教材/讲义时使用。仅在明确要求发布到公开书库时提交 GitHub；公司内部材料、个人信息、未获公开授权的版权材料不得上传。书库地址固定：https://jewsoft.github.io/kindle-library/ 。设备：Paperwhite 第七代（2015），固件 5.16.2.1.1。AZW3 主格式，MOBI 旧格式备选，EPUB 保留源文件。

## 内容
先确认主题、深度及来源；有明确资料则忠实基于原文。面向能源产品经理的数学教材采用“直观解释—严格定义—逐步推导—单位/适用条件—电力算例—常见误区—习题”。一般完整课程按章节分解，避免把聊天记录直接堆砌。算例用公开或自编数据，注明假设。检验每个推导、数值、单位及图表对应关系；对重要概念解释数学符号。

## 结构化输入与可复用渲染
仓库 generate_books.py 读取 manuscripts/*.json（一个文件对应一本书；英文小写 slug，版本变更用新 slug，避免 Kindle 下载缓存/旧书冲突）。以 manuscripts/calculus-for-energy-v1-1-1.json 为新稿件参考；V1.1 是已确认的宋体排版基准，V1.0 与 V1.1 原文件留作历史对照。
字段：title, series, cover_title, cover_subtitle, version, date（ISO 日期）, description, category, chapters；每章 title 和 blocks。block type: p/h/note（text）；list（items）；formula（lines 字符串或 1–5 行数组；align true 按首个等号对齐；可选 size）；chart（x/y/series，每 series 的 points 为 [x,y] 列表，可选 label/fill；caption）；matrix（rows）；table（headers/rows）。
统一正文使用 XHTML/CSS 重排；中文正文优先设备自带宋体（STSong、STSongSC、serif），常规字重，标题加粗；不嵌入或分发设备字体文件，允许读者通过 Aa 调整字体。V1.1 已经用户实机照片确认宋体风格及多行求导公式显示效果，并于 2026-12-07 获用户确认作为正式排版基准。不要擅自改动默认字体、公式字号、正文行距和版心。普通行内数学字母和符号可用 Unicode，但上下标一律通过 inline_math.py 渲染为 XHTML <sub>/<sup>；独立复杂公式使用 MathText/LaTeX 语法渲染的黑白 PNG；MathText 不支持的语法改为分行或经完整 LaTeX 渲染的图像，不声称原生 MathML 可用。不得提交无法解析的公式。
正式默认 CSS：body margin 3%、line-height 1.5、正文首行缩进 2em、段距 .45em、h1 1.45em、h2 1.13em；保留生成程序原有分页控制。固定画布 6 英寸×180 dpi（1080 px 宽），默认 28 pt，保留 A/B/C 实测基准；自动测量实际字形，压缩公式垂直留白，长式拆行，最低渲染字号 18 pt，超过限制应拆分而非继续缩小。连续等式按等号对齐，矩阵间距按阶数收缩。图片用黑白高对比度，线型而非颜色区分，中文坐标和图例尽量大；表格优先不超过 4 列，必要时拆表。标题与紧随公式/图表合组，尽量避免孤立标题；Kindle 动态分页仍需实测。

## 执行
1. 获取最新仓库 main、检查现有文件和元数据。新增独立 manuscript JSON，保留既有书籍。勿使用未经授权的仓库。
2. 本地如有依赖可运行 python3 generate_books.py，检查 ZIP/manifest/NCX/XHTML 和图像；没有则使用 GitHub Actions。正式发布采用 Dockerfile 预装镜像与 pipeline.py 增量构建，依赖版本沿用成功的 V1.1.1；先恢复产物缓存并按稿件/渲染器/环境指纹判断单书是否变化。只有缓存缺失或内容变化才生成和转换；全部命中时不拉取镜像、不安装依赖。
3. Calibre 命令：ebook-convert input.epub output.azw3 --output-profile kindle_pw3；MOBI 加 --mobi-file-type old。不要自己实现格式转换，也不要将改扩展名当转换。
4. 明确要求发布时，在同一 commit 新增稿件/必要渲染修改，保留其他文件；检查 push 后 Actions build 和 deploy 结果、日志及生成文件。运行 validate_release.py 检查 EPUB 结构、目录与图片引用、正式字体 CSS、网站链接、AZW3/MOBI 文件签名；转换成功不等于真机排版通过。未成功时明确报告错误，不宣称上线。
5. 网站 build.py 自动索引封面、分类、版本、日期、固定主页、下载地址；告诉用户收藏固定主页，点“刷新书库”或浏览器刷新。仅已验证上线的链接标为可下载。必要时检查旧浏览器缓存；不要要求每次手输版本参数。
6. V1.1 作为排版基准，不是所有章节与格式的全面验收证明。新教材实机验收：目录跳转、中文、复杂公式、图表、分页、字号调节、AZW3 下载/离线打开。根据反馈调整，不因一次成功就声称所有格式已通过。

## 输出及状态
报告书名、章数、图数、版本、源格式、AZW3/MOBI、固定书库链接、实际 Actions 状态及未验证项目。仓库内本文件是可复用 Skill 定义；如需在其他 Codex/ChatGPT 环境安装，需该环境支持自定义 Skill 并显式导入，不假定当前会话已安装。

## 基准管理及跨对话调用
- 基准证据：2026-12-07 用户确认 V1.1 宋体版实拍（第四章求导法则），中文正文、标题、分式和多行等号对齐显示正常。已成功部署的基准提交为 e446f69c0db761476f6c98c472731df24de1c739，Actions run 47792530683。实际照片不能独立识别下载格式；目录跳转、所有图表、不同字号及完整离线测试仍需按书验证。
- 采用原生宋体映射，不默认嵌入字体、不将全文栅格化。正式稿件可省略 typography 字段；仅历史稿件可用 legacy。不得为了新教材覆盖已确认的版本文件名。若需改动默认样式，另建版本并获得用户确认。
- 在具备 GitHub 读写权限的其他对话中，可先读取本仓库的 skills/kindle-ebook-generator/SKILL.md，再执行。仅生成文件不自动公开发布；只有明确要求发布才写入公开书库。
- 用户端固定网址不变。新增书籍进入主分类，历史和兼容性测试放在末尾。缓存存在时点击刷新书库，无需手输版本号。

## V1.1.1 行内上下标兼容性补丁
- 实机问题：V1.1 正文 qₜ、πₜ、Sₜ 的 Unicode 下标 t 显示方框，独立公式图片正常。保持已确认的 V1.1 宋体、STIX、28 pt、版心和行距不变。
- 新稿正文、标题、列表、表格、图片说明使用 `[[sub:t]]`、`[[sup:2]]` 等结构化记号，例如 `q[[sub:t]]`、`P[[sub:t]][[sup:c]]`、`η[[sub:c]]`。生成器只输出安全 XHTML 标签，不接受任意 HTML；对输入的兼容性 Unicode 上下标自动转换，禁止它们残留在新书可见正文。不可对全部正文做 NFKC 归一化；不要改变独立公式 LaTeX 或图表数据。
- 复杂行内公式改用独立图片公式；若旧设备仍不能显示 XHTML 角标，则保留语义并采用独立公式或清晰 ASCII 记号作为备用，不得无声丢弃角标。
- `python3 inline_math.py` 执行回归测试，`validate_release.py` 在发布前扫描新书所有 XHTML 正文及核对第九章具体变量；历史书保留原始排版用于对照。新稿件版本/文件名独立。2026-12-08 用户确认 V1.1.1 下载后上下标均显示正常，行内角标实机验收通过；仍须对新书分别进行实机抽查。

## 云端性能与稳定性
- 不为了加速修改 V1.1 排版或 V1.1.1 角标规则。依赖核心版本固定在 Dockerfile；正常情况下复用 GHCR 已构建的工具链镜像。首次构建或镜像丢失才安装依赖，缓存可能被回收。
- pipeline.py 对单书的源内容、生成程序、转换环境及输出 SHA-256 进行校验。新增一本书优先复用其他书，网站改版不触发旧书转换；修改共享渲染器/环境会使相关缓存失效。每次发布仍须重新组装完整网站并执行 validate_release.py。禁止跳过检查直接发布。
- 核对实际工作流日志中的 REUSE/BUILD、TOOLCHAIN REUSE/PUBLISHED 及 ASSEMBLY PASS；未见跨运行缓存命中与镜像拉取证据前，不宣称性能优化已实测通过。超时后有限重试，失败保留已发布站点。

- 首次优化构建 47865319636 已验证 GHCR 镜像上传及 5 本书的产物缓存保存，耗时 3 分 50 秒；跨任务复用需独立测试。
