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
V1.1 排版参数保持不变；`inline_math.py` 将行内上下标转换成 XHTML sub/sup。新稿参考 `manuscripts/calculus-for-energy-v1-1-1.json`，旧稿保留历史对照。新增回归测试和发布前缺字风险扫描，Kindle 真机角标仍待复核。
