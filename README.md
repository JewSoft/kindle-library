# 科工个人图书馆
Kindle Paperwhite 3 专用公开学习书库。固定网址：https://jewsoft.github.io/kindle-library/

- manuscripts/：结构化教材 JSON（公开内容）
- generate_books.py：通用 EPUB 生成，公式及图表渲染
- generate_test.py：历史第三轮测试保留
- build.py：Calibre AZW3/MOBI 转换、网站目录
- skills/kindle-ebook-generator/SKILL.md：制作、质量检查、发布规范
- GitHub Actions：构建并部署 Pages

新增一本书：复制 manuscript 示例为新英文 slug，修改元数据与章节。提交 main 后自动构建。下载版本使用不同文件名；主页永久固定，点击刷新书库。公开站点不得保存内部工作文件、隐私或未经授权材料。

## 正式排版基准：V1.1
2026-12-07 用户确认《微积分基础》V1.1 宋体版实机显示效果，指定为后续教材正式基准。默认沿用宋体、STIX 数学公式、28 pt 公式渲染、1080 px 画布及原有正文行距和版心，不默认嵌入字体。
- 基准稿件：`manuscripts/calculus-for-energy-v1-1.json`；已验证部署：[运行记录](https://github.com/JewSoft/kindle-library/actions/runs/47792530683)。
- `validate_release.py`：发布前验证文件结构、字体 CSS、图片尺寸、目录引用、下载链接和转换文件签名。自动校验不替代实机验收。
- [Skill V1.1](skills/kindle-ebook-generator/SKILL.md)：跨对话先读取此文件，再按用户明确的发布意图执行。仓库版本不代表已安装至其他客户端。

## V1.1.1 行内角标修订
V1.1 排版参数保持不变；`inline_math.py` 将行内上下标转换成 XHTML sub/sup。新稿参考 `manuscripts/calculus-for-energy-v1-1-1.json`，旧稿保留历史对照。新增回归测试和发布前缺字风险扫描，2026-12-08 用户确认 V1.1.1 实机上下标均正常，角标修订验收通过。

## 构建性能优化（不改变 V1.1/V1.1.1 排版）
- `Dockerfile`：Ubuntu 24.04，固定上次成功构建的 Calibre 7.6.0、Matplotlib 3.6.3、NumPy 1.26.4 和 CJK 字体包版本；其余基础镜像和间接依赖未逐项锁定。按 Dockerfile 内容哈希标记 GHCR 镜像，同一标签正常情况下直接拉取。首次或镜像缺失需要构建；推送失败会记录警告，当前运行可继续。
- `pipeline.py`：以稿件、渲染器和转换环境代码的 SHA-256 指纹判定单本书是否需更新；每个缓存文件核验大小、SHA-256 和 Kindle 文件签名。未命中才进入 Docker；全部命中跳过 Docker。每次都重新组装完整站点、运行原有自动质检。站点 HTML 变化不使旧书重新转换。缓存可被 GitHub 回收，回收后安全重建。缓存内仅公开教材产物，不存密钥。
- 软件源连接/下载超时、最多一次镜像重建重试、各阶段及 job 超时。未通过完整质检不得部署。镜像或缓存异常不改变已经上线的网站。

## 首次优化构建与验收
首次 Docker 构建、GHCR 上传、5 项书籍产物缓存及完整站点质检均通过，运行 47865319636，总耗时 3 分 50 秒。后续进行独立的仅网页变更与单书增量构建验证。
