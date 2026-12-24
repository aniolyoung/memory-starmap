# 记忆星图 · Memory Constellation

**中文** | [English](README.en.md)

把 **LLM Wiki 格式**的 markdown 知识库（frontmatter + `[[wikilink]]`）变成一张可以旋转的 3D 深空星图。
一条命令生成单文件 HTML，双击即可离线打开；也可以在页面上点「更新记忆」，选一个 wiki 文件夹当场重建。

> ⚠️ 本项目读的是 **LLM Wiki / 双向链接笔记**，**不是** Hermes Agent 的内置记忆（`~/.hermes/memories/MEMORY.md`、`USER.md`）——两者区别见下方「支持哪些记忆？」。

![记忆星图](screenshots/preview.jpg)

> 纯代码生成银河、星云、星尘与星芒，不使用任何第三方图片素材，离线可用，不依赖 CDN。

**🔭 在线体验（GitHub Pages）**：[aniolyoung.github.io/memory-starmap](https://aniolyoung.github.io/memory-starmap/) —— 打开即玩，不需要下载任何东西。

**English**: Memory Constellation turns a folder of interlinked markdown notes into a self-contained 3D star map. → [Read the full English README](README.en.md)

## 支持哪些记忆？

**一句话：支持「LLM Wiki 格式」的 markdown 知识库；不直接读 Hermes Agent 的内置记忆。**

| 记忆来源 | 是否支持 | 说明 |
|---|---|---|
| **LLM Wiki 格式的知识库**<br>（Markdown + YAML frontmatter + `[[wikilink]]` 的目录） | ✅ 原生支持 | 这就是本项目的「星」与「连线」：每个 `.md` 一颗星，每条 `[[slug]]` 一根线，标签 = 星域。Hermes 用 `llm-wiki` skill 维护的 `~/wiki`（`entities/`、`concepts/`、`index.md`、`log.md`、`SCHEMA.md`、`raw/`）就是这种格式；Obsidian vault 或其他双向链接笔记同样适用。 |
| **Hermes Agent 的内置持久记忆**<br>`~/.hermes/memories/MEMORY.md`、`USER.md` | ❌ 不直接读取 | 那是每轮注入 Agent 的纯文本（`§` 分隔的条目，没有标题、标签、`[[链接]]`），没有图结构，放进星图只会是一堆没有连线的孤立点。页面的「更新记忆」按钮选的是 **wiki 文件夹**（顶层有 `index.md` 或 `entities/` 等 md 的目录），不是 `~/.hermes/memories/`。 |

想把 Hermes 的日常记忆搬上星图：先用 `llm-wiki` 把值得长期保留的事实整理成 `entities/xxx.md` / `concepts/xxx.md` 并互相 `[[链接]]`，星图读的就是这个 wiki——它不会碰 `MEMORY.md` / `USER.md`。

---

## 特性

- **单文件离线**：Three.js 内联进 HTML，无网络、无服务器、无安装。
- **程序化深空**：天球银河带（亮带 + 暗尘 + 银核）、丝状星云、星域星尘、大星星芒、闪烁星野、远景旋涡星系、偶发流星。
- **真数据**：节点 = 页面，大小 = 连接数，颜色 = 首个标签（星域），连线 = wikilink（粗细/亮度随引用次数）。
- **交互**：拖拽旋转 · 滚轮缩放 · 闲置自转 · 悬停提示 · 点击看摘要/元数据/出链入链（`↔` 双向）· 链接跳转 · 搜索（标题/标签/摘要，回车聚焦）· 随机探索 · 重置视角 · 星域筛选。
- **更新记忆（浏览器内）**：顶部「更新记忆」→ 选 wiki 文件夹 → 浏览器本地解析 markdown、计算布局、重建星图；再点「下载更新后的 HTML」得到一个包含最新数据、可分享的独立文件。
- **点标题读全文**：详情面板里点页面标题（或「阅读全文」按钮）直接弹出内置 Markdown 阅读器——标题/列表/表格/代码块/引用都能渲染，文内 `[[wikilink]]` 可点着跳转，不用去访达里翻文件。
- **中文 / English 界面**：默认跟随浏览器语言，右上角一键切换（按钮显示 `English` / `中文`，选择记住在 localStorage）；星域配色支持英文标签别名（`People` / `Companies` / `Projects` / `Methods` / `Tech`…），英文知识库不再是清一色灰色；常用星域名在英文界面会翻译显示（人物 → People、公司 → Companies、项目 → Projects、方法论 → Methods、技术 → Tech、命理 → Astrology），英文标签在中文界面也会反向显示为中文。
- **CLI 构建**：`python3 build_starmap.py --wiki <你的 wiki>` 生成同样的单文件。
- 标签自动避让（屏幕级碰撞检测）；`prefers-reduced-motion` 下关闭自转/闪烁等动效。

## 快速开始

### 方式 A：开箱即用（不需要 Python）

1. 想先看效果：直接打开 [在线 demo](https://aniolyoung.github.io/memory-starmap/)；或下载/克隆本仓库，双击打开 [`demo.html`](demo.html)（内置一份虚构的演示 wiki，18 颗星；预览图就是它）。
2. 点右上角 **更新记忆** → **选择 Wiki 文件夹** → 选你的 markdown 知识库目录。
3. 星图会当场重建（只读本地文件，不上传）。点 **下载更新后的 HTML** 保存一份包含你数据、可独立分享的 `memory-starmap.html`。

浏览器要求：Chrome / Edge / Safari / Firefox 近两年的版本，支持 `<input webkitdirectory>` 与 WebGL。

### 方式 B：命令行构建（可放进 CI / 定时任务）

```bash
python3 build_starmap.py --wiki ~/wiki
# → ~/wiki/memory-starmap.html
# 也可指定：--wiki ./notes --out ./site/memory-starmap.html
```

只需要 Python 3 标准库，不用 `pip install` 任何东西。
把输出的 HTML 传到 GitHub Pages / 静态站点即可分享（`demo.html` 就是这样生成的）。

## Wiki 约定

| 项 | 要求 |
|---|---|
| 文件 | 任意子目录里的 `.md`（推荐 `entities/`、`concepts/` 等） |
| frontmatter | `title`、`tags`、`type`、`updated`、`created`，YAML 写在 `---` 之间 |
| 链接 | `[[slug]]`、`[[slug|显示名]]`、`[[slug#标题]]`，slug = 文件名（不含 `.md`） |
| 星域 | 取 `tags` 的第一个标签；颜色在 `GROUP_COLORS`，英文常见标签（People / Company / Projects / Methods / Tech…）通过 `GROUP_ALIASES` 映射到同一套颜色，其余未收录标签自动从调色板分配 |
| 摘要 | 优先 `index.md` 里的 `- [[slug]] — 摘要`；没有则取正文第一段 |
| 跳过的内容 | `raw/`、`_archive/`、`_viz/`、`.git/`、`node_modules/`，根目录的 `SCHEMA.md` / `index.md` / `log.md` |

兼容按 [Karpathy's LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) 方式组织的目录结构（如 [llm-wiki skill](https://hermes-agent.nousresearch.com/docs) 的默认布局）。

## 文件结构

```
memory-starmap/
├── build_starmap.py      CLI 构建：解析 wiki → 3D 力导向布局 → 注入 HTML
├── template.html         页面本体：CSS + Three.js 场景 + 浏览器内解析/导出
├── vendor/three.min.js   Three.js r128（MIT，内联进输出）
├── demo.html             演示（用虚构 demo wiki 构建，可直接打开）
├── demo-wiki/            生成 demo.html 的虚构 wiki（18 页，可自己重建演示）
├── index.html            与 demo.html 相同 —— 供 GitHub Pages 作为首页
├── screenshots/          预览图
├── README.md / README.en.md   中文 / 完整英文说明
└── LICENSE
```

## 调参

| 想改 | 位置 |
|---|---|
| 星域颜色 | `template.html` 的 `GROUP_COLORS`（JS）与 `build_starmap.py` 的 `GROUP_COLORS`（Python，CLI 用） |
| 星体大小 | `template.html`：`const base = 3.2 + Math.min(4.0, Math.sqrt(n.deg || 0) * 0.68)` |
| 辉光/星芒 | `glowTex()` / `flareTex()`；星芒阈值在 `(n.deg || 0) >= 6` |
| 银河亮度/方向 | `skyTexture()` 里的系数与 `nx, ny, nz`（法线需 ⟂ 默认视线） |
| 布局半径 / 迭代 | `build_starmap.py` 的 `52.0`、`420`；`template.html` 的 `layoutJS()` 同款参数 |
| 同屏标签数 | 帧循环里 `maxLabels`（默认 16，选中/搜索时 40） |
| 界面文案 | `template.html` 的 `I18N`（zh / en 两套字典，`langBtn` 是切换按钮文字） |

修改后重新 `python3 build_starmap.py --wiki ...`（或直接重新打开 `demo.html` 调试）。

## 更新记忆按钮怎么工作

![更新记忆](screenshots/sync.jpg)

- 读取你选择的文件夹里的所有 `.md`（跳过 `raw/ _archive/ _viz/ .git/` 与根目录 `SCHEMA/index/log`）。
- 在浏览器里完成 Python 构建器同样的工作：解析 frontmatter / 摘要 / `[[wikilink]]` → 3D 力导向布局（`layoutJS`）→ 清空旧场景并重建（`buildGraph`）。
- 不会修改你的任何文件；「下载更新后的 HTML」会把当前数据写回 `<script id="graph-data">`，生成一个独立文件。
- 也可用控制台调用：`window.__starmap.importPages([{path:'entities/a.md', text:'...'}])`（另有 `setLang('en' | 'zh')`、`select(id)`）。

## 说明

- 无版权风险：背景银河/星云/星芒全部由 canvas 噪声函数在运行时计算生成。
- 大仓库（几千个页面）会让浏览器内构建变慢（O(n²) 力导向布局，迭代次数会自动减少）；这种规模建议用 CLI（Python 版更快）生成后再分享 HTML。
- 星图数据包含标题、标签、摘要（≤180 字）、字数、链接关系，以及每页的 **markdown 正文**（供内置阅读器离线阅读）。所以分享这个 HTML 等于分享这些页面的文字——敏感知识库请先删减再分享。
- GitHub Pages 可能有最多 10 分钟的缓存（`cache-control: max-age=600`），改完没看到变化请强制刷新（⌥⌘R / Ctrl-F5）。

## License

MIT © 2026 Antonio Young. Three.js 为 MIT 许可（`vendor/three.min.js` 保留原始版权头）。

## 灵感

- [Karpathy's LLM Wiki pattern](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)
- DSH 记忆星图系列插件（dsh-memory-starmap / dsh-memory-nebula / dsh-memory-panel 等）——本项目的星云与星图意象受其启发，但实现为独立的零后端单文件工具。
