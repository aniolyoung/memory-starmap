# Memory Constellation · 记忆星图

**English** | [中文](README.md)

Turn an **LLM Wiki**-style markdown knowledge base (YAML frontmatter + `[[wikilinks]]`) into a rotatable 3D deep-space star map.
One command produces a single HTML file that opens offline by double-click; or click **Sync memory** on the page, pick a wiki folder and rebuild on the spot.

> ⚠️ This project reads **LLM Wiki / bidirectionally-linked notes**, **not** Hermes Agent's built-in memory (`~/.hermes/memories/MEMORY.md`, `USER.md`) — see ["Which memory does it support?"](#which-memory-does-it-support) below.

![Memory Constellation](screenshots/preview.jpg)

> The Milky Way, nebulae, stardust and star flares are generated in code — no third-party image assets, works offline, no CDN.

**🔭 Live demo (GitHub Pages)**: [aniolyoung.github.io/memory-starmap](https://aniolyoung.github.io/memory-starmap/) — open and play, nothing to download.

## Which memory does it support?

**In one sentence: it supports markdown knowledge bases in "LLM Wiki format"; it does NOT read Hermes Agent's built-in memory.**

| Memory source | Supported? | Notes |
|---|---|---|
| **An LLM Wiki-format knowledge base**<br>(a directory of Markdown + YAML frontmatter + `[[wikilink]]`) | ✅ Native | This is exactly what the "stars" and "links" are: every `.md` file becomes a star, every `[[slug]]` becomes a line, and the first tag becomes its domain. A `~/wiki` maintained with Hermes' `llm-wiki` skill (`entities/`, `concepts/`, `index.md`, `log.md`, `SCHEMA.md`, `raw/`) is this format; an Obsidian vault or any other bidirectional-linked notes work too. |
| **Hermes Agent's built-in persistent memory**<br>`~/.hermes/memories/MEMORY.md`, `USER.md` | ❌ Not read directly | Those are plain text injected into the agent every turn (`§`-separated entries with no headings, tags or `[[links]]`) — they have no graph structure, so on a star map they would only be isolated points with no lines. The **Sync memory** button expects a **wiki folder** (a directory with `index.md` or `entities/`-style `.md` files), not `~/.hermes/memories/`. |

To bring your daily Hermes memory onto the map: first use `llm-wiki` to curate the facts worth keeping into `entities/xxx.md` / `concepts/xxx.md` files that `[[link]]` each other — the star map reads that wiki and never touches `MEMORY.md` / `USER.md`.

---

## Features

- **Single-file, offline**: Three.js is inlined into the HTML — no network, no server, no install.
- **Procedural deep space**: celestial-sphere Milky Way band (bright band + dark dust lanes + core), filamentary nebulae, per-domain stardust, star flares for large stars, twinkling star field, distant spiral galaxies, occasional shooting stars.
- **Real data**: nodes = pages, size = link count, colour = first tag (domain), lines = wikilinks (thickness/brightness scale with reference count).
- **Interaction**: drag to rotate · scroll to zoom · idle auto-spin · hover tooltip · click for summary / metadata / outgoing & incoming links (`↔` two-way) · link navigation · search (title / tag / summary, Enter to focus) · random star · reset view · click a domain in the legend to filter.
- **Sync memory (in the browser)**: top-right **Sync memory** → choose a wiki folder → the browser parses the markdown locally, computes the layout and rebuilds the map; then **Download updated HTML** gives you a standalone file with the latest data that you can share.
- **Read the full page in-app**: click the page title in the detail panel (or the **Read page** button) to open a built-in Markdown reader — headings, lists, tables, code blocks and quotes render, and `[[wikilinks]]` inside the text are clickable. No hunting for files in Finder.
- **Chinese / English UI**: follows the browser language by default, with a one-click toggle at the top right (shows `English` or `中文`; the choice is stored in `localStorage`); domain colours understand common English tags via aliases (`People` / `Companies` / `Projects` / `Methods` / `Tech`…), so English knowledge bases are no longer uniformly grey; common domain names are also translated in the UI (人物 → People, 公司 → Companies, 项目 → Projects, 方法论 → Methods, 技术 → Tech, 命理 → Astrology, and back again for English tags in the Chinese UI).
- **CLI build**: `python3 build_starmap.py --wiki <your wiki>` produces the same single file.
- Label collision avoidance (screen-space); under `prefers-reduced-motion` the auto-spin / twinkle and other animations are switched off.

## Quick start

### Option A: ready to use (no Python needed)

1. To see it first: open the [live demo](https://aniolyoung.github.io/memory-starmap/); or download/clone this repo and double-click [`demo.html`](demo.html) (built from a fictional demo wiki, 18 stars — the preview image above is it).
2. Click **Sync memory** in the top-right corner → **Choose wiki folder** → select your markdown knowledge base directory.
3. The star map rebuilds immediately (local files only, nothing uploaded). Click **Download updated HTML** to save a standalone, shareable `memory-starmap.html` containing your data.

Browser requirements: a recent Chrome / Edge / Safari / Firefox that supports `<input webkitdirectory>` and WebGL.

### Option B: CLI build (CI / cron friendly)

```bash
python3 build_starmap.py --wiki ~/wiki
# → ~/wiki/memory-starmap.html
# or specify: --wiki ./notes --out ./site/memory-starmap.html
```

Only the Python 3 standard library is required — no `pip install` at all.
Host the resulting HTML on GitHub Pages or any static site to share it (`demo.html` is built this way).

## Wiki conventions

| Item | Requirement |
|---|---|
| Files | `.md` files in any subdirectory (recommended: `entities/`, `concepts/`, …) |
| Frontmatter | `title`, `tags`, `type`, `updated`, `created` inside `---` YAML blocks |
| Links | `[[slug]]`, `[[slug\|display name]]`, `[[slug#heading]]`; slug = file name without `.md` |
| Domain | First entry of `tags`; colours live in `GROUP_COLORS`. Common English tags (People / Company / Projects / Methods / Tech…) map to the same palette through `GROUP_ALIASES`; any other unknown tag gets an automatic colour from the palette |
| Summary | `- [[slug]] — summary` in `index.md` takes priority; otherwise the first paragraph of the body is used |
| Skipped | `raw/`, `_archive/`, `_viz/`, `.git/`, `node_modules/`, plus root-level `SCHEMA.md` / `index.md` / `log.md` |

Compatible with directories organised the [Karpathy's LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) way (e.g. the default layout of the [llm-wiki skill](https://hermes-agent.nousresearch.com/docs)).

## File structure

```
memory-starmap/
├── build_starmap.py      CLI build: parse wiki → 3D force layout → inject HTML
├── template.html         The page itself: CSS + Three.js scene + in-browser parsing / export
├── vendor/three.min.js   Three.js r128 (MIT, inlined into the output)
├── demo.html             Demo (built from a fictional demo wiki; open directly)
├── demo-wiki/            The fictional wiki behind demo.html (18 pages; rebuild it yourself)
├── index.html            Same as demo.html — served as the GitHub Pages home page
├── screenshots/          Preview images
├── README.md / README.en.md
└── LICENSE
```

## Tuning

| What to change | Where |
|---|---|
| Domain colours | `GROUP_COLORS` in `template.html` (JS) and in `build_starmap.py` (Python, used by the CLI); English aliases in `GROUP_ALIASES` |
| Star size | `template.html`: `const base = 3.2 + Math.min(4.0, Math.sqrt(n.deg \|\| 0) * 0.68)` |
| Glow / flare | `glowTex()` / `flareTex()`; the flare threshold is `(n.deg \|\| 0) >= 6` |
| Milky Way brightness / direction | Coefficients in `skyTexture()` and `nx, ny, nz` (the normal must be ⟂ to the default view direction) |
| Layout radius / iterations | `52.0` and `420` in `build_starmap.py`; the same parameters in `layoutJS()` in `template.html` |
| Labels on screen at once | `maxLabels` in the frame loop (default 16; 40 when a star is selected or searching) |
| UI language strings | `I18N` in `template.html` (zh / en dictionaries, plus `langBtn`) |

After editing, re-run `python3 build_starmap.py --wiki ...` (or just reopen `demo.html` to debug).

## How the "Sync memory" button works

![Sync memory](screenshots/sync.jpg)

- Reads every `.md` file in the folder you pick (skips `raw/ _archive/ _viz/ .git/` and root `SCHEMA/index/log`).
- Does in the browser the same work as the Python builder: parse frontmatter / summaries / `[[wikilinks]]` → 3D force layout (`layoutJS`) → clear the old scene and rebuild (`buildGraph`).
- Never modifies your files; **Download updated HTML** writes the current data back into `<script id="graph-data">` and produces a standalone file.
- Also callable from the console: `window.__starmap.importPages([{path:'entities/a.md', text:'...'}])` (and `setLang('en' | 'zh')`, `select(id)`).

## Notes

- No copyright risk: the background Milky Way / nebulae / flares are all computed at runtime from canvas noise functions.
- Very large repositories (thousands of pages) make the in-browser build slow (O(n²) force layout; the iteration count is reduced automatically) — for that scale use the CLI (the Python version is faster) and share the generated HTML.
- Star-map data contains titles, tags, summaries (≤ 180 chars), character counts, link relations **and the full markdown body of every page** (so the built-in reader works offline). Sharing this HTML therefore shares the text of those pages — prune a sensitive wiki before sharing.
- The GitHub Pages site may be served from cache for up to 10 minutes (`cache-control: max-age=600`); do a hard refresh (⌥⌘R / Ctrl-F5) if you don't see a recent change.

## License

MIT © 2026 Antonio Young. Three.js is MIT-licensed (the original copyright header is preserved in `vendor/three.min.js`).

## Inspiration

- [Karpathy's LLM Wiki pattern](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)
- The DSH memory-star-map plugin family (dsh-memory-starmap / dsh-memory-nebula / dsh-memory-panel …) — the nebula and star-map imagery here is inspired by them, but this project is an independent, backend-free single-file tool.
