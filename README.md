# HD Dev Team 产品推荐矩阵主页

这是我们（HD Dev Team）的双语产品推荐落地页，用于在旗下各个 GitHub 仓库、产品官网与项目文档之间嵌入互推入口、形成跨产品导流协同。全站以**用户价值与真实使用场景**为核心推介我们的移动应用、Mac 桌面工具、VS Code / 浏览器效率扩展及自托管方案。

## 维护产品目录

- `data/projects.json` 是产品信息的唯一数据源。中英文名称、简介、平台、源码状态、上手方式、下载/体验入口和反馈入口都应在此维护。VS Code 扩展在目录中只出现于独立分组，不在 macOS、Windows、Linux 分组重复列出。
- **文案准则（价值导向 + 第一人称）**：
  - 全站统一使用第一人称（“我们” / `we` / `our`），像创作者向朋友推荐好用的工具，而非第三方目录或生硬的工程说明书。
  - 产品卡片文案优先写**用户的痛点场景与实际收益**（能帮用户省下什么时间、解决什么麻烦），不要堆砌底层技术名词、框架依赖或环境门槛“秀技”。
  - 优先把应用商店安装、产品落地页或在线交互演示作为主行动按钮，提升跨站互推的转化体验。
- **精选置顶、归档与同场景互推**：
  - 主力推荐产品可设置 `"featured": true` 出现在首屏下方的“精选主打”展架；可选配置 `"highlights"` 卖点短标签和 `"related_product"` 同场景搭配推荐。
  - 早期维护较少的旧版源码工程可设置 `"archived": true`，自动收纳进页面底部的可折叠归档区，避免分散主力产品的转化注意力。
- **邮件反馈自动化与跨站点互推**：
  - 所有产品均提供带 `[ProductName]` 预设主题的 `mailto:` 链接，方便邮箱过滤器或自动化脚本按产品自动归类。
  - `scripts/build_site.py` 会同步生成支持静态 HTML 兜底与 Light DOM 渐进增强的互推组件 `assets/js/cross-promo.js`。
- 每个项目的 `icon` 使用本地 `assets/projects/` 图标；首页插图位于 `assets/catalog/product-discovery-hero.webp`，不依赖外部图片服务。
- 源码为私有或未公开的产品不显示源码状态标签；只有可查看的公开仓库才标注开源状态或许可证情况。
- 只有包含明确开源许可证的公开仓库才可标注为开源；已公开源码但暂未指定许可证的仓库应如实标注。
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
