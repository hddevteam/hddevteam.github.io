# HD Dev Team 产品与开源项目目录

这是一个静态双语目录页，集中介绍个人作品中的应用、桌面工具、开源项目、VS Code/浏览器扩展和演示项目。访客可以按类型、平台、源码状态和试用准备情况筛选，并打开各产品自己的试用、获取与反馈入口。

## 维护产品目录

- `data/projects.json` 是产品信息的唯一数据源。中英文名称、简介、平台、源码/许可证状态、准备要求、试用入口和反馈入口都应在此维护。
- 源码为私有或未公开的产品不显示源码状态标签；只有可查看的公开仓库才标注开源状态或许可证情况。
- 只有核实过的公开来源、许可证和可访问链接才可标注为开源或提供对应入口；无法确认的状态应明确标注。
- 每个产品需保留可试用/获取路径、反馈路径和带日期的来源记录。跨平台客户端属于同一产品时，应合并为一条并分别标明平台入口。
- `index.html` 和 `en/index.html` 由构建脚本生成，直接编辑会在下次构建时被覆盖。

## 本地检查与预览

```bash
python3 -m unittest discover -s tests -v
python3 scripts/build_site.py
python3 scripts/validate_catalog.py data/projects.json
python3 scripts/check_site.py
python3 -m http.server 8000 --bind 127.0.0.1
```

在浏览器打开 `http://127.0.0.1:8000/` 查看简体中文页面，打开 `http://127.0.0.1:8000/en/` 查看英文页面。预览服务器仅绑定本机回环地址。

页面内容直接输出在 HTML 中；JavaScript 仅增强筛选交互。没有 JavaScript 时，访客仍可浏览全部产品。

## 发布边界

目标地址为 `https://hddevteam.github.io/`，计划使用 GitHub Pages。当前工作仅是本地源文件与六个产品站的 feature 分支改动；建立远程仓库、提交、推送、合并和发布均需单独授权。
