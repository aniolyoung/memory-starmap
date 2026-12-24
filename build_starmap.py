#!/usr/bin/env python3
"""记忆星图 builder —— 解析 ~/wiki 的 markdown，生成可离线打开的单文件 3D 星图。

用法:
    python3 ~/wiki/_viz/build_starmap.py
输出:
    ~/wiki/memory-starmap.html

每次 wiki 有更新，重跑一次即可（只读取，不修改 wiki 任何文件）。
"""
import os, re, glob, json, math, random, collections, time, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
_ap = argparse.ArgumentParser(description="Build a 3D memory star map from an LLM wiki")
_ap.add_argument("--wiki", default=os.path.expanduser(os.environ.get("WIKI_PATH") or "~/wiki"),
                 help="wiki folder (default: $WIKI_PATH or ~/wiki)")
_ap.add_argument("--out", default=None, help="output html (default: <wiki>/memory-starmap.html)")
ARGS = _ap.parse_args()
WIKI = os.path.abspath(os.path.expanduser(ARGS.wiki))
OUT = os.path.abspath(os.path.expanduser(ARGS.out)) if ARGS.out else os.path.join(WIKI, "memory-starmap.html")

# 分类配色（深空底上的低饱和发光色；UI 强调色统一用暖金）
GROUP_COLORS = {
    "人物": "#e9b949",
    "公司": "#4fb6e8",
    "项目": "#e06c9f",
    "方法论": "#9d8cff",
    "技术": "#45d6b0",
    "命理": "#f08a5d",
    "其他": "#aab4c8",
}
DEFAULT_COLOR = "#aab4c8"


def slug(p):
    return os.path.splitext(os.path.basename(p))[0]


def parse():
    pages = [p for p in glob.glob(os.path.join(WIKI, "**", "*.md"), recursive=True)
             if "/raw/" not in p and "/_archive/" not in p and "/_viz/" not in p
             and os.path.basename(p) not in ("SCHEMA.md", "index.md", "log.md")]
    ids = {slug(p) for p in pages}

    # index.md 的一句话摘要
    summaries = {}
    idx_path = os.path.join(WIKI, "index.md")
    if os.path.exists(idx_path):
        for line in open(idx_path, encoding="utf-8", errors="replace"):
            m = re.match(r"\s*-\s*\[\[([^\]|#]+)[^\]]*\]\]\s*[—–-]\s*(.*)", line)
            if m:
                summaries[m.group(1).strip()] = m.group(2).strip()

    meta, out_link, in_link = {}, collections.defaultdict(set), collections.defaultdict(set)
    weights = collections.Counter()
    for p in pages:
        t = open(p, encoding="utf-8", errors="replace").read()
        sid = slug(p)
        fm = t.split("---", 2)[1] if t.startswith("---") else ""

        def f(k):
            m = re.search(r"^%s:\s*(.+)$" % k, fm, re.M)
            return m.group(1).strip() if m else ""

        tags = [x.strip() for x in f("tags").strip("[]").split(",") if x.strip()]
        title = f("title").strip('"') or sid
        body = t.split("---", 2)[2] if t.startswith("---") else t
        # 摘要：index.md 优先，否则正文第一段
        sm = summaries.get(sid)
        if not sm:
            for para in re.split(r"\n\s*\n", body):
                para = para.strip()
                if para and not para.startswith("#") and not para.startswith("|"):
                    sm = re.sub(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]", lambda m: m.group(2) or m.group(1), para)
                    sm = re.sub(r"[`*>_]", "", sm)
                    break
        meta[sid] = dict(id=sid, title=title, tags=tags, type=f("type") or "concept",
                         updated=f("updated"), created=f("created"),
                         summary=(sm or "")[:180], chars=len(body), md=body.strip())
        for m in re.finditer(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]", body):
            tgt = m.group(1).strip()
            if tgt in ids and tgt != sid:
                out_link[sid].add(tgt)
                in_link[tgt].add(sid)
                weights[(sid, tgt)] += 1

    # 无向边（双向合并）
    und = {}
    for (a, b), w in weights.items():
        key = tuple(sorted((a, b)))
        und[key] = und.get(key, 0) + w

    nodes = []
    for sid, m in meta.items():
        m = dict(m)
        m["deg"] = len(out_link[sid] | in_link[sid])
        m["out"] = sorted(out_link[sid])
        m["in"] = sorted(in_link[sid])
        m["group"] = m["tags"][0] if m["tags"] else "其他"
        m["color"] = GROUP_COLORS.get(m["group"], DEFAULT_COLOR)
        nodes.append(m)

    edges = [dict(s=a, t=b, w=w) for (a, b), w in und.items()]
    return nodes, edges


def layout(nodes, edges, seed=7):
    rnd = random.Random(seed)
    pos = {}
    groups = collections.defaultdict(list)
    for n in nodes:
        groups[n["group"]].append(n["id"])

    # 初始：按分组经纬度分区，铺在一个球壳上
    names = sorted(groups)
    for gi, g in enumerate(names):
        lat0 = math.pi * (0.5 - (gi + 0.5) / len(names))     # 顶部到底部
        mem = groups[g]
        for k, nid in enumerate(sorted(mem)):
            ang = 2 * math.pi * k / max(1, len(mem)) + gi * 0.9
            lat = lat0 + (rnd.random() - 0.5) * 0.35
            r = 15 + rnd.uniform(-2.5, 2.5)
            pos[nid] = [r * math.cos(lat) * math.cos(ang), r * math.sin(lat), r * math.cos(lat) * math.sin(ang)]

    adj = [(e["s"], e["t"]) for e in edges]
    vel = {n["id"]: [0.0, 0.0, 0.0] for n in nodes}
    ids = [n["id"] for n in nodes]

    for it in range(420):
        force = {i: [0.0, 0.0, 0.0] for i in ids}
        # 斥力
        for i in range(len(ids)):
            a = ids[i]; pa = pos[a]
            for j in range(i + 1, len(ids)):
                b = ids[j]; pb = pos[b]
                dx, dy, dz = pa[0] - pb[0], pa[1] - pb[1], pa[2] - pb[2]
                d2 = dx * dx + dy * dy + dz * dz
                if d2 < 1e-4:
                    dx = rnd.uniform(-1, 1); dy = rnd.uniform(-1, 1); dz = rnd.uniform(-1, 1)
                    d2 = dx * dx + dy * dy + dz * dz
                if d2 > 45 * 45:
                    continue
                k = 130.0 / d2
                d = math.sqrt(d2)
                fx, fy, fz = dx / d * k, dy / d * k, dz / d * k
                force[a][0] += fx; force[a][1] += fy; force[a][2] += fz
                force[b][0] -= fx; force[b][1] -= fy; force[b][2] -= fz
        # 弹簧（边长随两端度数收短：核心更紧凑）
        for a, b in adj:
            pa, pb = pos[a], pos[b]
            dx, dy, dz = pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2]
            d = math.sqrt(dx * dx + dy * dy + dz * dz) or 1e-3
            rest = 11.0
            k = 0.045 * (d - rest) / d
            force[a][0] += dx * k; force[a][1] += dy * k; force[a][2] += dz * k
            force[b][0] -= dx * k; force[b][1] -= dy * k; force[b][2] -= dz * k
        # 分组内聚（弱，形成星域感）
        for g, mem in groups.items():
            cx = sum(pos[i][0] for i in mem) / len(mem)
            cy = sum(pos[i][1] for i in mem) / len(mem)
            cz = sum(pos[i][2] for i in mem) / len(mem)
            for i in mem:
                force[i][0] += (cx - pos[i][0]) * 0.012
                force[i][1] += (cy - pos[i][1]) * 0.012
                force[i][2] += (cz - pos[i][2]) * 0.012
        # 向心
        for i in ids:
            p = pos[i]
            force[i][0] -= p[0] * 0.006
            force[i][1] -= p[1] * 0.006
            force[i][2] -= p[2] * 0.006
        # 积分
        for i in ids:
            for ax in range(3):
                vel[i][ax] = vel[i][ax] * 0.82 + force[i][ax] * 0.9
                pos[i][ax] += vel[i][ax]

    # 归一化到半径 ~52（外推指数 0.9，让中段不要太挤）
    mx = max(math.sqrt(sum(c * c for c in p)) for p in pos.values()) or 1
    for i in ids:
        r = math.sqrt(sum(c * c for c in pos[i])) or 1e-6
        k = 52.0 * (r / mx) ** 0.9 / r
        for ax in range(3):
            pos[i][ax] *= k

    # 分组质心与半径（画星云用）
    gmeta = {}
    for g, mem in groups.items():
        cx = sum(pos[i][0] for i in mem) / len(mem)
        cy = sum(pos[i][1] for i in mem) / len(mem)
        cz = sum(pos[i][2] for i in mem) / len(mem)
        r = max(math.sqrt((pos[i][0] - cx) ** 2 + (pos[i][1] - cy) ** 2 + (pos[i][2] - cz) ** 2) for i in mem)
        gmeta[g] = dict(name=g, color=GROUP_COLORS.get(g, DEFAULT_COLOR), count=len(mem),
                        cx=cx, cy=cy, cz=cz, r=r + 9)
    return pos, gmeta


def main():
    nodes, edges = parse()
    pos, gmeta = layout(nodes, edges)
    for n in nodes:
        n["x"], n["y"], n["z"] = [round(v, 3) for v in pos[n["id"]]]

    # 排序：度高的先画
    nodes.sort(key=lambda n: -n["deg"])
    data = dict(
        generated=time.strftime("%Y-%m-%d %H:%M"),
        stats=dict(pages=len(nodes), links=len(edges), mentions=sum(e["w"] for e in edges),
                   groups=len(gmeta)),
        groups=sorted(gmeta.values(), key=lambda g: -g["count"]),
        nodes=nodes,
        edges=edges,
    )

    tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
    three = open(os.path.join(HERE, "vendor", "three.min.js"), encoding="utf-8").read()
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")

    html = tpl.replace("/*__THREE__*/", three).replace("/*__DATA__*/", payload)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(html)
    print("✓ 输出:", OUT)
    print("  节点 %d · 连线 %d · 提及 %d · 星域 %d" % (data["stats"]["pages"], data["stats"]["links"],
                                                data["stats"]["mentions"], data["stats"]["groups"]))
    for g in data["groups"]:
        print("   %-6s %2d 颗  %s" % (g["name"], g["count"], g["color"]))


if __name__ == "__main__":
    main()
