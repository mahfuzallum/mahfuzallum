"""Builds every static SVG in assets/ (dark + light) from one set of tokens.

    python scripts/build_assets.py

Pure Python 3.9+. Optional: `pip install fonttools brotli` to subset the
embedded fonts per file (smaller SVGs). Every animation starts from a fully
drawn frame, so renderers that ignore SMIL still show the finished design.
"""
from __future__ import annotations

from pathlib import Path

from svgkit import (
    ROOT, THEMES, brand, chip, document, esc, frame, icon, text, width, window_chrome,
)

ASSETS = ROOT / "assets"
W = 1200


def save(rel: str, svg: str) -> None:
    path = ASSETS / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg, encoding="utf-8", newline="\n")
    print(f"  {rel:38s} {len(svg.encode()) / 1024:6.1f} KB")


def diamond(cx, cy, r, fill, extra=""):
    return f'<rect x="{cx - r:g}" y="{cy - r:g}" width="{2 * r:g}" height="{2 * r:g}" rx="1" fill="{fill}" transform="rotate(45 {cx:g} {cy:g})" {extra}/>'


# ---------------------------------------------------------------- header
def header(theme: str) -> str:
    t = THEMES[theme]
    H = 440
    defs, body = frame(W, H, t, blobs=[
        (150, 30, 230, "amber", 170, 17),
        (1060, 430, 250, "cobalt", -190, 19),
        (720, -60, 170, "coral", 140, 23),
    ])
    first, last = "Mahfuz ", "Allum"
    fw = width(first, "d7", 100, -2)
    lw = width(last, "d7", 100, -2)
    defs += (
        f'<linearGradient id="name" gradientUnits="userSpaceOnUse" x1="{72 + fw:.0f}" y1="0" x2="{72 + fw + lw:.0f}" y2="0" spreadMethod="reflect">'
        f'<stop offset="0" stop-color="{t["amber"]}"/><stop offset="0.5" stop-color="{t["coral"]}"/><stop offset="1" stop-color="{t["cobalt"]}"/>'
        f'<animateTransform attributeName="gradientTransform" type="translate" values="0 0;{lw:.0f} 0;0 0" dur="9s" repeatCount="indefinite"/>'
        f"</linearGradient>"
    )

    # kicker pill
    kick = "gm, welcome to my corner of GitHub"
    kw = width(kick, "m4", 14, 0.3) + 52
    body += (
        f'<rect x="72" y="52" width="{kw:.0f}" height="34" rx="17" fill="{t["panel"]}" fill-opacity="0.8" stroke="{t["line2"]}"/>'
        f'<circle cx="94" cy="69" r="5" fill="{t["mint"]}"/>'
        f'<circle cx="94" cy="69" r="5" fill="none" stroke="{t["mint"]}">'
        f'<animate attributeName="r" values="5;12" dur="2.4s" repeatCount="indefinite"/>'
        f'<animate attributeName="stroke-opacity" values="0.8;0" dur="2.4s" repeatCount="indefinite"/></circle>'
        + text(110, 74, kick, "m4", 14, t["sub"], ls=0.3)
    )
    # name
    body += (
        f'<text x="72" y="196" class="d7" font-size="100" letter-spacing="-2" fill="{t["text"]}">{esc(first)}'
        f'<tspan fill="url(#name)">{esc(last)}</tspan></text>'
    )
    # role line
    roles = ["Web3 Marketing Manager", "KOL", "Ambassador"]
    x = 74
    parts = []
    for i, r in enumerate(roles):
        if i:
            parts.append(text(x + 12, 250, "/", "m4", 21, t["amber"]))
            x += 34
        parts.append(text(x, 250, r, "m4", 21, t["text"]))
        x += width(r, "m4", 21)
    body += "".join(parts)
    body += text(74, 304, "Growing Web3 communities, and building", "d5", 26, t["sub"], ls=-0.2)
    body += text(74, 340, "the tools behind the work.", "d5", 26, t["sub"], ls=-0.2)

    # chain of blocks
    blocks = [("01", "Marketing", "amber", "0x9f3a...c2e1"), ("02", "Community", "coral", "0x41bd...07fa"), ("03", "Code", "cobalt", "0xe86c...5b39")]
    bx, bw, bh = 806, 270, 78
    rail = bx + bw + 34
    ys = [56, 162, 268]
    cycle = 6.0
    body += f'<line x1="{rail}" y1="{ys[0] + bh / 2}" x2="{rail}" y2="{ys[-1] + bh / 2}" stroke="{t["line2"]}" stroke-dasharray="3 6"/>'
    for i, ((idx, name, col, h), y) in enumerate(zip(blocks, ys)):
        c = t[col]
        cy = y + bh / 2
        hit = (i / (len(ys) - 1)) * 0.8  # when the packet passes this block
        k0, k1, k2 = max(hit - 0.04, 0), hit, min(hit + 0.12, 1)
        body += (
            f'<rect x="{bx}" y="{y}" width="{bw}" height="{bh}" rx="14" fill="{t["panel"]}" fill-opacity="0.92" stroke="{t["line2"]}"/>'
            f'<rect x="{bx}" y="{y}" width="{bw}" height="{bh}" rx="14" fill="none" stroke="{c}" stroke-width="1.5" stroke-opacity="0.25">'
            f'<animate attributeName="stroke-opacity" values="0.25;0.25;1;0.25;0.25" keyTimes="0;{k0:.3f};{k1:.3f};{k2:.3f};1" dur="{cycle}s" repeatCount="indefinite"/></rect>'
            f'<rect x="{bx + 18}" y="{y + 20}" width="38" height="38" rx="10" fill="{c}" fill-opacity="0.14" stroke="{c}" stroke-opacity="0.6"/>'
            + text(bx + 37, y + 44, idx, "m7", 14, c, "middle")
            + text(bx + 72, y + 34, f"BLOCK {idx}", "m4", 11.5, t["muted"], ls=1.5)
            + text(bx + 72, y + 60, name, "d7", 24, t["text"], ls=-0.3)
            + text(bx + bw - 18, y + 34, h, "m4", 11, t["faint"], "end")
            + f'<line x1="{bx + bw}" y1="{cy}" x2="{rail}" y2="{cy}" stroke="{t["line2"]}"/>'
            + f'<circle cx="{rail}" cy="{cy}" r="6" fill="{t["bg"]}" stroke="{c}" stroke-width="2"/>'
        )
    y0, y1 = ys[0] + bh / 2, ys[-1] + bh / 2
    body += (
        f'<circle cx="{rail}" cy="{y0}" r="4.5" fill="{t["amber"]}">'
        f'<animate attributeName="cy" values="{y0};{y1};{y1}" keyTimes="0;0.8;1" dur="{cycle}s" repeatCount="indefinite"/>'
        f'<animate attributeName="fill" values="{t["amber"]};{t["coral"]};{t["cobalt"]};{t["cobalt"]}" keyTimes="0;0.4;0.8;1" dur="{cycle}s" repeatCount="indefinite"/></circle>'
    )

    # ticker band
    ty = 384
    items = ["WEB3 MARKETING", "KOL", "AMBASSADOR", "NFT", "COMMUNITY GROWTH", "SOCIAL AUTOMATION",
             "JAVASCRIPT", "TYPESCRIPT", "NODE.JS", "NEXT.JS"]
    seg = ""
    x = 0.0
    gap = 30
    for it in items:
        seg += text(x, ty + 34, it, "m4", 14, t["muted"], ls=2.5)
        x += width(it, "m4", 14, 2.5) + gap
        seg += diamond(x - gap / 2, ty + 29, 3, t["amber"])
    span = x
    reps = int(W // span) + 2
    track = "".join(f'<g transform="translate({span * r:.1f} 0)">{seg}</g>' for r in range(reps))
    body += (
        f'<rect x="0" y="{ty}" width="{W}" height="{H - ty}" fill="{t["bg2"]}" fill-opacity="0.85"/>'
        f'<line x1="0" y1="{ty}" x2="{W}" y2="{ty}" stroke="{t["line"]}"/>'
        f'<g><animateTransform attributeName="transform" type="translate" from="0 0" to="{-span:.1f} 0" dur="38s" repeatCount="indefinite"/>{track}</g>'
    )
    return document(W, H, "Mahfuz Allum: Web3 Marketing Manager, KOL and Ambassador. Growing Web3 communities, and building the tools behind the work.", body, defs)


# ---------------------------------------------------------------- badges
def badge(theme: str, slug: str, platform: str, handle: str) -> tuple[str, int]:
    t = THEMES[theme]
    h = 46
    pw = width(platform, "d5", 15)
    hw = width(handle, "m4", 14)
    w = int(18 + 20 + 10 + pw + 14 + 1 + 14 + hw + 20)
    x2 = 48 + pw + 14
    body = (
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{(h - 1) / 2}" fill="{t["panel"]}" stroke="{t["line2"]}"/>'
        + icon(slug, 18, 13, 20, brand(slug, t, theme))
        + text(48, 28.5, platform, "d5", 15, t["text"])
        + f'<line x1="{x2:.1f}" y1="14" x2="{x2:.1f}" y2="32" stroke="{t["line2"]}"/>'
        + text(x2 + 14, 28, handle, "m4", 14, t["muted"])
    )
    svg = document(w, h, f"{platform} {handle}", body).replace('rx="20"/></clipPath>', f'rx="{h / 2}"/></clipPath>')
    return svg, w


# ---------------------------------------------------------------- section headers
SECTIONS = [
    ("about", "01", "About", "// marketer who ships code"),
    ("stack", "02", "Stack", "// tools I build with"),
    ("projects", "03", "Projects", "// public work on GitHub"),
    ("stats", "04", "GitHub stats", "// refreshed daily by Actions"),
    ("contributions", "05", "Contributions", "// one square per day"),
]


def section(theme: str, key, idx, title, note) -> str:
    t = THEMES[theme]
    H = 96
    defs = (
        f'<linearGradient id="rule" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{t["amber"]}"/><stop offset="0.5" stop-color="{t["coral"]}"/>'
        f'<stop offset="1" stop-color="{t["cobalt"]}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="glint" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{t["text"]}" stop-opacity="0"/><stop offset="0.5" stop-color="{t["text"]}" stop-opacity="0.9"/>'
        f'<stop offset="1" stop-color="{t["text"]}" stop-opacity="0"/></linearGradient>'
    )
    tw = width(title, "d7", 42, -0.8)
    body = (
        text(2, 58, idx, "m7", 16, t["amber"], ls=1)
        + text(30, 58, "/", "m4", 16, t["faint"])
        + text(56, 62, title, "d7", 42, t["text"], ls=-0.8)
        + text(W - 2, 58, note, "m4", 15, t["muted"], "end")
        + f'<rect x="0" y="82" width="{W}" height="1" fill="{t["line"]}"/>'
        + f'<rect x="0" y="81" width="{max(tw + 56, 360):.0f}" height="3" rx="1.5" fill="url(#rule)"/>'
        + f'<rect x="-140" y="81" width="140" height="3" fill="url(#glint)" opacity="0.6">'
        f'<animate attributeName="x" values="-140;{W};{W}" keyTimes="0;0.6;1" dur="7s" repeatCount="indefinite"/></rect>'
        + diamond(W - 5, 82.5, 3.5, t["coral"])
    )
    svg = document(W, H, f"{idx}. {title}", body, defs)
    # transparent card: no clip rounding needed, keep the page background
    return svg


# ---------------------------------------------------------------- about / editor card
def about(theme: str) -> str:
    t = THEMES[theme]
    H = 472
    defs, body = frame(W, H, t, grid=False)
    body += f'<rect width="{W}" height="{H}" fill="{t["panel"]}"/>'
    # title bar + tabs
    bar = 52
    body += (
        f'<rect width="{W}" height="{bar}" fill="{t["panel2"]}"/>'
        f'<line x1="0" y1="{bar}" x2="{W}" y2="{bar}" stroke="{t["line"]}"/>'
        f'<circle cx="28" cy="26" r="6" fill="#FF5F57"/><circle cx="48" cy="26" r="6" fill="#FEBC2E"/><circle cx="68" cy="26" r="6" fill="#28C840"/>'
        f'<rect x="96" y="10" width="150" height="43" rx="8" fill="{t["panel"]}" stroke="{t["line"]}"/>'
        f'<rect x="96" y="40" width="150" height="14" fill="{t["panel"]}"/>'
        f'<rect x="104" y="10" width="134" height="2" rx="1" fill="{t["amber"]}"/>'
        f'<rect x="114" y="25" width="16" height="12" rx="2" fill="{t["cobalt"]}"/>'
        + text(122, 34.5, "TS", "m7", 8, t["panel"], "middle")
        + text(138, 36, "mahfuz.ts", "m4", 14, t["text"])
        + text(272, 36, "README.md", "m4", 14, t["muted"])
        + text(W - 26, 36, "~/mahfuzallum", "m4", 13, t["faint"], "end")
    )
    K, P, V, S, C, KW = t["cobalt"], t["muted"], t["text"], t["amber"], t["faint"], t["coral"]

    def strs(items):
        out = [(P, "[")]
        for i, s in enumerate(items):
            if i:
                out.append((P, ", "))
            out.append((S, f'"{s}"'))
        out.append((P, "]"))
        return out

    lines = [
        [(C, "// whoami: the short version")],
        [(KW, "const "), (V, "mahfuz "), (P, "= {")],
        [(V, "  "), (K, "role"), (P, ":   ")] + strs(["Web3 Marketing Manager", "KOL", "Ambassador"]) + [(P, ",")],
        [(V, "  "), (K, "focus"), (P, ":  ")] + strs(["Web3", "NFT", "community growth"]) + [(P, ",")],
        [(V, "  "), (K, "builds"), (P, ": ")] + strs(["PostPilot", "Web3 personal site"]) + [(P, ",")],
        [(V, "  "), (K, "stack"), (P, ":  ")] + strs(["JavaScript", "TypeScript", "Node.js", "Next.js"]) + [(P, ",")],
        [(V, "  "), (K, "reach"), (P, ":  { "), (V, "telegram"), (P, ": "), (S, '"@mahfuzallum"'), (P, ", "), (V, "x"), (P, ": "), (S, '"@mahfuzxallum"'), (P, " },")],
        [(P, "};")],
        [(KW, "export default "), (V, "mahfuz"), (P, "; "), (C, "// gm")],
    ]
    fs, lh, x0, y0 = 20, 37, 92, 104
    # current-line highlight stepping through the file
    ys = [y0 - 26 + i * lh for i in range(len(lines))]
    vals = ";".join(f"{y:g}" for y in ys + [ys[-1]])
    kt = ";".join(f"{i / len(lines):.3f}" for i in range(len(lines))) + ";1"
    body += (
        f'<rect x="0" y="{ys[-1]}" width="{W}" height="{lh}" fill="{t["amber"]}" fill-opacity="0.06">'
        f'<animate attributeName="y" values="{vals}" keyTimes="{kt}" calcMode="discrete" dur="{len(lines) * 1.1:.1f}s" repeatCount="indefinite"/></rect>'
    )
    cw = width("M", "m4", fs)
    for i, toks in enumerate(lines):
        y = y0 + i * lh
        body += text(56, y, str(i + 1), "m4", 15, t["faint"], "end")
        spans = "".join(f'<tspan fill="{c}">{esc(s)}</tspan>' for c, s in toks)
        body += f'<text x="{x0}" y="{y}" class="m4" font-size="{fs}" xml:space="preserve">{spans}</text>'
    # cursor after the last line
    last_len = sum(len(s) for _, s in lines[-1])
    cx = x0 + last_len * cw + 4
    body += (
        f'<rect x="{cx:.1f}" y="{y0 + (len(lines) - 1) * lh - 19}" width="11" height="24" rx="1.5" fill="{t["amber"]}">'
        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1.1s" repeatCount="indefinite"/></rect>'
    )
    # minimap
    mx = W - 92
    body += f'<rect x="{mx - 14}" y="{bar}" width="1" height="{H - bar - 38}" fill="{t["line"]}"/>'
    for i, toks in enumerate(lines):
        xx = mx
        for c, s in toks:
            ww = len(s) * 0.95
            if s.strip():
                body += f'<rect x="{xx:.1f}" y="{bar + 22 + i * 9}" width="{ww:.1f}" height="4" rx="1" fill="{c}" fill-opacity="0.55"/>'
            xx += ww
    # status bar
    sb = H - 38
    body += (
        f'<rect x="0" y="{sb}" width="{W}" height="38" fill="{t["panel2"]}"/>'
        f'<line x1="0" y1="{sb}" x2="{W}" y2="{sb}" stroke="{t["line"]}"/>'
        f'<circle cx="28" cy="{sb + 19}" r="4.5" fill="{t["mint"]}"/>'
        + text(42, sb + 24, "main", "m4", 13, t["sub"])
        + text(100, sb + 24, "TypeScript", "m4", 13, t["muted"])
        + text(W - 24, sb + 24, f"Ln {len(lines)}, Col {last_len + 1}   UTF-8   LF", "m4", 13, t["muted"], "end")
        + f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="19.5" fill="none" stroke="{t["line"]}"/>'
    )
    return document(W, H, "About: Mahfuz Allum is a Web3 Marketing Manager, KOL and Ambassador focused on Web3, NFT and community growth. Builds PostPilot and a Web3 personal site with JavaScript, TypeScript, Node.js and Next.js.", body, defs)


# ---------------------------------------------------------------- stack
STACK = [
    ("Languages", [("javascript", "JavaScript"), ("typescript", "TypeScript"), ("python", "Python"),
                   ("html5", "HTML5"), ("css", "CSS"), ("mdx", "MDX")]),
    ("Frontend", [("react", "React"), ("nextdotjs", "Next.js"), ("tailwindcss", "Tailwind CSS"),
                  ("framer", "Framer Motion"), ("astro", "Astro"), ("chartdotjs", "Chart.js")]),
    ("Backend & data", [("nodedotjs", "Node.js"), ("express", "Express"), ("sqlite", "SQLite"),
                        ("postgresql", "PostgreSQL"), ("drizzle", "Drizzle ORM")]),
    ("Platforms & APIs", [("threads", "Threads API"), ("x", "X API"), ("reddit", "Reddit API"),
                          ("openai", "OpenAI API"), ("railway", "Railway"), ("cloudinary", "Cloudinary"),
                          ("github", "Git & GitHub")]),
]


def stack(theme: str) -> str:
    t = THEMES[theme]
    tile_w, tile_h, gap = 122, 108, 12
    row_gap = 18
    top = 36
    H = top * 2 + len(STACK) * tile_h + (len(STACK) - 1) * row_gap
    defs, body = frame(W, H, t, blobs=[(1100, 60, 200, "cobalt", -160, 21), (120, H - 40, 200, "amber", 160, 19)])
    x0 = W - 36 - 7 * tile_w - 6 * gap
    total = sum(len(r[1]) for r in STACK)
    cycle = total * 0.45 + 2
    n = 0
    for r, (label, items) in enumerate(STACK):
        y = top + r * (tile_h + row_gap)
        body += (
            text(40, y + 34, f"0{r + 1}", "m7", 13, t["amber"], ls=1)
            + text(40, y + 66, label, "d7", 22, t["text"], ls=-0.3)
            + text(40, y + 92, f"{len(items)} tools", "m4", 13, t["muted"])
        )
        for i, (slug, name) in enumerate(items):
            x = x0 + i * (tile_w + gap)
            col = brand(slug, t, theme)
            k = n * 0.45 / cycle
            body += (
                f'<rect x="{x}" y="{y}" width="{tile_w}" height="{tile_h}" rx="14" fill="{t["panel"]}" stroke="{t["line"]}"/>'
                f'<rect x="{x}" y="{y}" width="{tile_w}" height="{tile_h}" rx="14" fill="{col}" fill-opacity="0" stroke="{col}" stroke-opacity="0">'
                f'<animate attributeName="stroke-opacity" values="0;0;0.9;0;0" keyTimes="0;{k:.3f};{k + 0.03:.3f};{k + 0.12:.3f};1" dur="{cycle:.1f}s" repeatCount="indefinite"/>'
                f'<animate attributeName="fill-opacity" values="0;0;0.07;0;0" keyTimes="0;{k:.3f};{k + 0.03:.3f};{k + 0.12:.3f};1" dur="{cycle:.1f}s" repeatCount="indefinite"/></rect>'
                f'<circle cx="{x + tile_w / 2}" cy="{y + 42}" r="25" fill="{col}" fill-opacity="0.10"/>'
                + icon(slug, x + tile_w / 2 - 15, y + 27, 30, col)
                + text(x + tile_w / 2, y + 90, name, "d5", 14.5 if width(name, "d5", 15) < tile_w - 16 else 13, t["sub"], "middle")
            )
            n += 1
    return document(W, H, "Stack. Languages: JavaScript, TypeScript, Python, HTML5, CSS, MDX. Frontend: React, Next.js, Tailwind CSS, Framer Motion, Astro, Chart.js. Backend and data: Node.js, Express, SQLite, PostgreSQL, Drizzle ORM. Platforms and APIs: Threads API, X API, Reddit API, OpenAI API, Railway, Cloudinary, Git and GitHub.", body, defs)


# ---------------------------------------------------------------- project cards
def bullets(x, y, items, t, size=18, lh=36, col="amber"):
    out = ""
    for i, s in enumerate(items):
        yy = y + i * lh
        out += diamond(x + 4, yy - size * 0.33, 3.6, t[col]) + text(x + 22, yy, s, "d5", size, t["sub"])
    return out


def chips_row(x, y, labels, t, col="muted"):
    out = ""
    for lab in labels:
        c, w = chip(x, y, lab, t[col] if col != "muted" else t["sub"], t, size=13, h=30, fill_op=0.06)
        out += c
        x += w + 10
    return out


def postpilot(theme: str) -> str:
    t = THEMES[theme]
    H = 500
    defs, body = frame(W, H, t, blobs=[(160, 40, 200, "amber", 150, 18), (1000, 480, 220, "coral", -160, 21)])
    c1, w1 = chip(48, 48, "FEATURED", t["amber"], t, size=12, h=28, cls="m7", fill_op=0.14)
    c2, _ = chip(48 + w1 + 10, 48, "JavaScript · Node 20+", t["muted"], t, size=12, h=28, fill_op=0.05)
    body += c1 + c2
    body += text(46, 146, "PostPilot", "d7", 62, t["text"], ls=-1.5)
    body += text(48, 188, "Social media scheduler for Threads, X and Reddit", "d5", 22, t["coral"], ls=-0.2)
    body += bullets(50, 246, [
        "Exact-time posts or auto slots weighted to prime time",
        "One post fans out to a queue row per platform & account",
        "OAuth logins encrypted with AES-256-GCM, auto-renewed",
        "AI writing, image-library scoring, calendar & analytics",
    ], t)
    body += chips_row(48, 404, ["Node.js", "Express", "SQLite", "OAuth 2.0", "Railway"], t)
    body += text(48, 466, "github.com/mahfuzallum/PostPilot  →", "m4", 13.5, t["muted"])

    # app mock
    wx, wy, ww, wh = 676, 44, 476, 412
    body += window_chrome(wx, wy, ww, wh, t, "PostPilot · Queue")
    tabs = ["Compose", "Queue", "Calendar", "Dashboard"]
    tx = wx + 22
    for tab in tabs:
        tw = width(tab, "d5", 13.5)
        active = tab == "Queue"
        body += text(tx, wy + 72, tab, "d5", 13.5, t["text"] if active else t["muted"])
        if active:
            body += f'<rect x="{tx}" y="{wy + 82}" width="{tw:.0f}" height="2.5" rx="1.25" fill="{t["amber"]}"/>'
        tx += tw + 26
    body += f'<line x1="{wx}" y1="{wy + 88}" x2="{wx + ww}" y2="{wy + 88}" stroke="{t["line"]}"/>'
    rows = [("threads", "09:30", "anim", 0.78), ("x", "13:00", "Scheduled", 0.62), ("reddit", "16:30", "Published", 0.7), ("threads", "20:00", "Scheduled", 0.55)]
    ry = wy + 104
    cyc = 7
    for i, (slug, tm, status, frac) in enumerate(rows):
        y = ry + i * 62
        body += (
            f'<rect x="{wx + 16}" y="{y}" width="{ww - 32}" height="52" rx="10" fill="{t["bg2"]}" stroke="{t["line"]}"/>'
            f'<rect x="{wx + 28}" y="{y + 10}" width="32" height="32" rx="8" fill="{t["panel2"]}" stroke="{t["line"]}"/>'
            + icon(slug, wx + 35, y + 17, 18, brand(slug, t, theme))
            + f'<rect x="{wx + 74}" y="{y + 15}" width="{170 * frac:.0f}" height="8" rx="4" fill="{t["sub"]}" fill-opacity="0.55"/>'
            + f'<rect x="{wx + 74}" y="{y + 31}" width="{120 * frac:.0f}" height="6" rx="3" fill="{t["muted"]}" fill-opacity="0.45"/>'
            + text(wx + 262, y + 31, tm, "m4", 13, t["muted"])
        )
        px = wx + ww - 32 - 104
        def pill(label, col, op_attr="", anim=""):
            return (f'<g{op_attr}>{anim}<rect x="{px}" y="{y + 13}" width="104" height="26" rx="13" fill="{t["bg2"]}"/>'
                    f'<rect x="{px}" y="{y + 13}" width="104" height="26" rx="13" fill="{col}" fill-opacity="0.13" stroke="{col}" stroke-opacity="0.6"/>'
                    + text(px + 52, y + 30.5, label, "m4", 12, col, "middle") + "</g>")
        if status == "anim":
            # published -> scheduled -> publishing -> published (opens on the finished state)
            def op(vals):
                return f'<animate attributeName="opacity" values="{vals}" keyTimes="0;0.5;0.72;0.9" calcMode="discrete" dur="{cyc}s" repeatCount="indefinite"/>'
            body += pill("Published", t["mint"], ' opacity="1"', op("1;0;0;1"))
            body += pill("Scheduled", t["muted"], ' opacity="0"', op("0;1;0;0"))
            body += pill("Publishing", t["amber"], ' opacity="0"', op("0;0;1;0"))
            body += (
                f'<rect x="{wx + 16}" y="{y + 49}" width="{ww - 32}" height="3" fill="{t["amber"]}" opacity="0">'
                f'<animate attributeName="width" values="0;0;{ww - 32};{ww - 32}" keyTimes="0;0.72;0.9;1" dur="{cyc}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;0.72;0.9" calcMode="discrete" dur="{cyc}s" repeatCount="indefinite"/></rect>'
            )
        else:
            body += pill(status, t["mint"] if status == "Published" else t["muted"])
    # dashboard strip
    dy = wy + wh - 62
    body += f'<line x1="{wx}" y1="{dy - 10}" x2="{wx + ww}" y2="{dy - 10}" stroke="{t["line"]}"/>'
    for i, (lab, col) in enumerate([("PUBLISHED", "mint"), ("REACHED", "amber"), ("DELETED", "coral")]):
        x = wx + 22 + i * 150
        body += text(x, dy + 12, lab, "m4", 11, t["muted"], ls=1.2)
        for j, hgt in enumerate([10, 16, 12, 22, 18, 26, 20, 30]):
            hh = hgt * (0.8 if i == 2 else 1) * (0.5 if i == 2 else 1)
            body += f'<rect x="{x + j * 13}" y="{dy + 46 - hh:.0f}" width="8" height="{hh:.0f}" rx="2" fill="{t[col]}" fill-opacity="{0.35 + j * 0.08:.2f}"/>'
    return document(W, H, "PostPilot: social media scheduler for Threads, X and Reddit. Exact-time posts or auto slots, a queue row per platform and account, OAuth logins encrypted with AES-256-GCM, AI writing, image-library scoring, calendar and analytics. Built with Node.js, Express and SQLite, deployed on Railway.", body, defs)


def web3site(theme: str) -> str:
    t = THEMES[theme]
    H = 500
    defs, body = frame(W, H, t, blobs=[(1060, 40, 210, "cobalt", -150, 19), (180, 480, 220, "amber", 160, 22)])
    defs += (
        f'<radialGradient id="orb" cx="0.35" cy="0.3" r="0.75"><stop offset="0" stop-color="{t["amber"]}"/>'
        f'<stop offset="0.55" stop-color="{t["coral"]}"/><stop offset="1" stop-color="{t["cobalt"]}"/></radialGradient>'
    )
    # browser mock (left)
    wx, wy, ww, wh = 48, 44, 500, 412
    body += window_chrome(wx, wy, ww, wh, t)
    body += (
        f'<rect x="{wx + 84}" y="{wy + 9}" width="{ww - 168}" height="22" rx="11" fill="{t["bg2"]}" stroke="{t["line"]}"/>'
        + text(wx + ww / 2, wy + 24.5, "localhost:3000", "m4", 12, t["muted"], "middle")
    )
    ix, iy = wx + 24, wy + 62
    # nav
    body += f'<circle cx="{ix + 8}" cy="{iy + 4}" r="8" fill="url(#orb)"/>'
    for k, wdt in enumerate([34, 44, 38, 30]):
        body += f'<rect x="{ix + 150 + k * 58}" y="{iy + 1}" width="{wdt}" height="6" rx="3" fill="{t["muted"]}" fill-opacity="0.6"/>'
    body += (
        f'<rect x="{ix + 400}" y="{iy - 6}" width="30" height="18" rx="9" fill="{t["panel2"]}" stroke="{t["line2"]}"/>'
        f'<circle cx="{ix + 409}" cy="{iy + 3}" r="6" fill="{t["amber"]}">'
        f'<animate attributeName="cx" values="{ix + 409};{ix + 409};{ix + 421};{ix + 421};{ix + 409}" keyTimes="0;0.4;0.5;0.9;1" dur="8s" repeatCount="indefinite"/></circle>'
    )
    # hero
    body += (
        f'<rect x="{ix}" y="{iy + 40}" width="250" height="18" rx="5" fill="url(#sig)"/>'
        f'<rect x="{ix}" y="{iy + 68}" width="200" height="18" rx="5" fill="{t["text"]}" fill-opacity="0.85"/>'
        f'<rect x="{ix}" y="{iy + 100}" width="230" height="7" rx="3.5" fill="{t["muted"]}" fill-opacity="0.55"/>'
        f'<rect x="{ix}" y="{iy + 114}" width="190" height="7" rx="3.5" fill="{t["muted"]}" fill-opacity="0.55"/>'
        f'<rect x="{ix}" y="{iy + 138}" width="96" height="30" rx="15" fill="{t["amber"]}"/>'
        f'<rect x="{ix + 106}" y="{iy + 138}" width="96" height="30" rx="15" fill="none" stroke="{t["line2"]}"/>'
        f'<rect x="{ix + 22}" y="{iy + 150}" width="52" height="6" rx="3" fill="{t["bg"]}" fill-opacity="0.75"/>'
        f'<rect x="{ix + 128}" y="{iy + 150}" width="52" height="6" rx="3" fill="{t["muted"]}"/>'
    )
    ox, oy = ix + 360, iy + 100
    body += (
        f'<circle cx="{ox}" cy="{oy}" r="56" fill="url(#orb)" opacity="0.92"/>'
        f'<circle cx="{ox}" cy="{oy}" r="72" fill="none" stroke="{t["line2"]}" stroke-dasharray="4 8">'
        f'<animateTransform attributeName="transform" type="rotate" from="0 {ox} {oy}" to="360 {ox} {oy}" dur="30s" repeatCount="indefinite"/></circle>'
        f'<circle cx="{ox + 72}" cy="{oy}" r="5" fill="{t["cobalt"]}">'
        f'<animateTransform attributeName="transform" type="rotate" from="0 {ox} {oy}" to="-360 {ox} {oy}" dur="12s" repeatCount="indefinite"/></circle>'
    )
    # counter cards + chart
    cy0 = iy + 196
    for k, col in enumerate(["amber", "coral", "cobalt"]):
        x = ix + k * 112
        body += (
            f'<rect x="{x}" y="{cy0}" width="100" height="84" rx="10" fill="{t["bg2"]}" stroke="{t["line"]}"/>'
            f'<rect x="{x + 14}" y="{cy0 + 16}" width="44" height="12" rx="3" fill="{t[col]}"/>'
            f'<rect x="{x + 14}" y="{cy0 + 36}" width="60" height="5" rx="2.5" fill="{t["muted"]}" fill-opacity="0.55"/>'
        )
        for j in range(5):
            hh = 8 + ((j * 7 + k * 5) % 18)
            body += (
                f'<rect x="{x + 14 + j * 15}" y="{cy0 + 74 - hh}" width="9" height="{hh}" rx="2" fill="{t[col]}" fill-opacity="0.55">'
                f'<animate attributeName="height" values="{hh};{hh * 0.4:.0f};{hh}" dur="{3 + j * 0.4:.1f}s" repeatCount="indefinite"/>'
                f'<animate attributeName="y" values="{cy0 + 74 - hh};{cy0 + 74 - hh * 0.4:.0f};{cy0 + 74 - hh}" dur="{3 + j * 0.4:.1f}s" repeatCount="indefinite"/></rect>'
            )
    # chat bubble (AI chat)
    bx, by = wx + ww - 70, wy + wh - 30
    body += (
        f'<rect x="{bx - 112}" y="{by - 44}" width="120" height="34" rx="12" fill="{t["panel2"]}" stroke="{t["line2"]}"/>'
        + "".join(
            f'<circle cx="{bx - 82 + d * 14}" cy="{by - 27}" r="3.5" fill="{t["muted"]}">'
            f'<animate attributeName="opacity" values="0.3;1;0.3" dur="1.2s" begin="{d * 0.2:.1f}s" repeatCount="indefinite"/></circle>'
            for d in range(3))
        + text(bx - 26, by - 22, "AI", "m7", 11, t["cobalt"])
        + f'<circle cx="{bx + 18}" cy="{by + 14}" r="22" fill="{t["cobalt"]}"/>'
        f'<path d="M{bx + 8} {by + 9}h20a3 3 0 0 1 3 3v8a3 3 0 0 1-3 3h-12l-6 5v-5a3 3 0 0 1-2-3v-8a3 3 0 0 1 3-3z" fill="{t["panel"]}"/>'
    )

    # text column (right)
    x = 596
    c1, w1 = chip(x, 48, "WEB3 · PERSONAL SITE", t["cobalt"], t, size=12, h=28, cls="m7", fill_op=0.14)
    c2, _ = chip(x + w1 + 10, 48, "TypeScript", t["muted"], t, size=12, h=28, fill_op=0.05)
    body += c1 + c2
    body += text(x - 2, 146, "Web3 Personal Site", "d7", 54, t["text"], ls=-1.3)
    body += text(x, 188, "Premium personal website built with Next.js & Tailwind", "d5", 21, t["cobalt"], ls=-0.2)
    body += bullets(x + 2, 246, [
        "Next.js 16 App Router with React 19 and TypeScript",
        "Tailwind CSS 4 styling with Framer Motion animation",
        "AI chat, light / dark theme and multi-language UI",
        "Charts, animated counters, Postgres via Drizzle ORM",
    ], t, col="cobalt")
    body += chips_row(x, 404, ["Next.js", "React", "Tailwind CSS", "Drizzle", "PostgreSQL"], t)
    body += text(x, 466, "github.com/mahfuzallum/mahfuzxallum-web3  →", "m4", 13.5, t["muted"])
    return document(W, H, "Web3 Personal Site: premium personal website built with Next.js and Tailwind CSS. Next.js 16 App Router, React 19, TypeScript, Tailwind CSS 4, Framer Motion, AI chat, light and dark theme, multi-language UI, charts, animated counters and Postgres via Drizzle ORM.", body, defs)


# ---------------------------------------------------------------- footer
def footer(theme: str) -> str:
    t = THEMES[theme]
    H = 270
    defs, body = frame(W, H, t, blobs=[(200, 280, 220, "amber", 180, 18), (1000, -20, 220, "cobalt", -180, 20)])
    # mini chain across the top
    n, bw, gap = 11, 70, 32
    total = n * bw + (n - 1) * gap
    x0 = (W - total) / 2
    y = 40
    body += f'<line x1="{x0}" y1="{y + 14}" x2="{x0 + total}" y2="{y + 14}" stroke="{t["line2"]}" stroke-dasharray="3 6"/>'
    cols = ["amber", "coral", "cobalt"]
    for i in range(n):
        x = x0 + i * (bw + gap)
        c = t[cols[i % 3]]
        k = i / n
        body += (
            f'<rect x="{x:.1f}" y="{y}" width="{bw}" height="28" rx="8" fill="{t["panel"]}" stroke="{t["line2"]}"/>'
            f'<rect x="{x:.1f}" y="{y}" width="{bw}" height="28" rx="8" fill="none" stroke="{c}" stroke-opacity="0.2">'
            f'<animate attributeName="stroke-opacity" values="0.2;0.2;1;0.2;0.2" keyTimes="0;{max(k - 0.02, 0):.3f};{k + 0.02:.3f};{min(k + 0.12, 1):.3f};1" dur="8s" repeatCount="indefinite"/></rect>'
            f'<rect x="{x + 12:.1f}" y="{y + 11}" width="{bw - 34}" height="6" rx="3" fill="{c}" fill-opacity="0.6"/>'
            f'<circle cx="{x + bw - 13:.1f}" cy="{y + 14}" r="3" fill="{c}"/>'
        )
    defs += (
        f'<linearGradient id="gm" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="80" y2="0" spreadMethod="reflect">'
        f'<stop offset="0" stop-color="{t["amber"]}"/><stop offset="1" stop-color="{t["coral"]}"/></linearGradient>'
    )
    line1a, line1b = "gm", " thanks for stopping by."
    wa = width(line1a, "d7", 44, -1)
    wb = width(line1b, "d7", 44, -1)
    sx = (W - wa - wb) / 2
    defs = defs.replace('x1="0" y1="0" x2="80"', f'x1="{sx:.0f}" y1="0" x2="{sx + wa:.0f}"')
    body += (
        f'<text x="{sx:.1f}" y="152" class="d7" font-size="44" letter-spacing="-1" fill="{t["text"]}">'
        f'<tspan fill="url(#gm)">{line1a}</tspan>{esc(line1b)}</text>'
    )
    body += text(W / 2, 194, "t.me/mahfuzallum   ·   x.com/mahfuzxallum   ·   github.com/mahfuzallum", "m4", 15, t["sub"], "middle")
    body += f'<line x1="{W / 2 - 220}" y1="222" x2="{W / 2 + 220}" y2="222" stroke="{t["line"]}"/>'
    body += text(W / 2, 246, "graphics hand-built as SVG  ·  stats regenerated daily by GitHub Actions", "m4", 12, t["muted"], "middle")
    return document(W, H, "gm, thanks for stopping by. t.me/mahfuzallum, x.com/mahfuzxallum, github.com/mahfuzallum", body, defs)


def main() -> None:
    print("building assets/")
    for theme in THEMES:
        save(f"header-{theme}.svg", header(theme))
        save(f"footer-{theme}.svg", footer(theme))
        save(f"about-{theme}.svg", about(theme))
        save(f"stack-{theme}.svg", stack(theme))
        save(f"projects/postpilot-{theme}.svg", postpilot(theme))
        save(f"projects/web3-site-{theme}.svg", web3site(theme))
        for key, idx, title, note in SECTIONS:
            save(f"sections/{key}-{theme}.svg", section(theme, key, idx, title, note))
        widths = {}
        for slug, platform, handle in [("telegram", "Telegram", "@mahfuzallum"), ("x", "X", "@mahfuzxallum"), ("github", "GitHub", "Follow @mahfuzallum")]:
            svg, w = badge(theme, slug, platform, handle)
            widths[slug] = w
            save(f"badges/{slug}-{theme}.svg", svg)
    print("badge widths:", widths)


if __name__ == "__main__":
    main()
