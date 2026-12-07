# 科工个人图书馆
Kindle Paperwhite 3 专用公开学习书库。固定网址：https://jewsoft.github.io/kindle-library/

- manuscripts/：结构化教材 JSON（公开内容）
- generate_books.py：通用 EPUB 生成，公式及图表渲染
- generate_test.py：历史第三轮测试保留
- build.py：Calibre AZW3/MOBI 转换、网站目录
- skills/kindle-ebook-generator/SKILL.md：制作、质量检查、发布规范
- GitHub Actions：构建并部署 Pages

新增一本书：复制 manuscript 示例为新英文 slug，修改元数据与章节。提交 main 后自动构建。下载版本使用不同文件名；主页永久固定，点击刷新书库。公开站点不得保存内部工作文件、隐私或未经授权材料。
