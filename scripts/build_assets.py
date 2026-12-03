"""Builds every static SVG in assets/ (dark + light) from one set of tokens.

    python scripts/build_assets.py

Pure Python 3.9+. Optional: `pip install fonttools brotli` to subset the
embedded fonts per file (smaller SVGs).

Animation rule used throughout: an element's *base* attributes describe the
finished frame, and SMIL animations start at t=0. Browsers that run SMIL
(GitHub on desktop and mobile web) play the reveal; anything that ignores
SMIL still shows the complete design instead of an empty card.
"""
from __future__ import annotations

import math

from svgkit import (
    ROOT, THEMES, brand, chip, document, esc, frame, icon, text, width, window_chrome,
)

ASSETS = ROOT / "assets"
W = 1200

# ------------------------------------------------------------------ helpers


def save(rel: str, svg: str) -> None:
    path = ASSETS / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg, encoding="utf-8", newline="\n")
    print(f"  {rel:40s} {len(svg.encode()) / 1024:6.1f} KB")


def anim(attr, values, key_times=None, dur=16, extra="", spline=None, discrete=False):
    kt = f' keyTimes="{key_times}"' if key_times else ""
    cm = ""
    if spline:
        cm = f' calcMode="spline" keySplines="{spline}"'
    elif discrete:
        cm = ' calcMode="discrete"'
    return f'<animate attributeName="{attr}" values="{values}"{kt}{cm} dur="{dur}s" repeatCount="indefinite" {extra}/>'


def anim_tf(kind, values, key_times=None, dur=16, spline=None, extra=""):
    kt = f' keyTimes="{key_times}"' if key_times else ""
    cm = f' calcMode="spline" keySplines="{spline}"' if spline else ""
    return (f'<animateTransform attributeName="transform" type="{kind}" values="{values}"{kt}{cm} '
            f'dur="{dur}s" repeatCount="indefinite" {extra}/>')


def spin(cx, cy, dur, reverse=False, start=0):
    a, b = (start, start - 360) if reverse else (start, start + 360)
    return (f'<animateTransform attributeName="transform" type="rotate" from="{a} {cx} {cy}" to="{b} {cx} {cy}" '
            f'dur="{dur}s" repeatCount="indefinite"/>')


def diamond(cx, cy, r, fill, extra=""):
    return (f'<rect x="{cx - r:g}" y="{cy - r:g}" width="{2 * r:g}" height="{2 * r:g}" rx="1" fill="{fill}" '
            f'transform="rotate(45 {cx:g} {cy:g})" {extra}/>')


def spark(cx, cy, r, fill, extra=""):
    """Four-point sparkle."""
    k = r * 0.22
    d = (f"M{cx} {cy - r}C{cx + k} {cy - k} {cx + k} {cy - k} {cx + r} {cy}"
         f"C{cx + k} {cy + k} {cx + k} {cy + k} {cx} {cy + r}"
         f"C{cx - k} {cy + k} {cx - k} {cy + k} {cx - r} {cy}"
         f"C{cx - k} {cy - k} {cx - k} {cy - k} {cx} {cy - r}Z")
    return f'<path d="{d}" fill="{fill}" {extra}/>'


def wrap(s, cls, size, maxw):
    words, lines, cur = s.split(), [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if width(trial, cls, size) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def fade_in_loop(i, n, cycle, base_start=0.04, step=0.05, out_at=0.95):
    """Staggered entrance that replays every `cycle` seconds (justjibon-style)."""
    s = min(base_start + i * step, 0.6)
    e = s + 0.05
    kt = f"0;{s:.3f};{e:.3f};{out_at:.3f};{min(out_at + 0.03, 0.999):.3f};1"
    return (anim("opacity", "0;0;1;1;0;0", kt, cycle)
            + anim_tf("translate", "0 18;0 18;0 0;0 0;0 0;0 18", kt, cycle,
                      spline="0 0 1 1;0.2 0.8 0.2 1;0 0 1 1;0 0 1 1;0 0 1 1"))


# ================================================================== HERO
TYPED = [
    "social automation tools",
    "Chrome extensions",
    "Telegram bots",
    "Solana research engines",
    "Android & desktop apps",
]


def hero(theme: str) -> str:
    t = THEMES[theme]
    H = 520
    defs, body = frame(W, H, t, blobs=[
        (130, 20, 240, "amber", 180, 17),
        (1080, 470, 260, "cobalt", -200, 19),
        (760, -40, 170, "coral", 150, 23),
    ])
    CYC = 16
    name1, name2 = "Mahfuz", "Allum"
    size, ls = 124, -4
    x0 = 66
    base1, base2 = 216, 336
    w2 = width(name2, "d7", size, ls)
    defs += (
        f'<linearGradient id="nm" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{x0 + w2:.0f}" y2="0" spreadMethod="reflect">'
        f'<stop offset="0" stop-color="{t["amber"]}"/><stop offset="0.5" stop-color="{t["coral"]}"/><stop offset="1" stop-color="{t["cobalt"]}"/>'
        f'<animateTransform attributeName="gradientTransform" type="translate" values="0 0;{w2:.0f} 0;0 0" dur="10s" repeatCount="indefinite"/></linearGradient>'
        f'<linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{t["text"]}" stop-opacity="0"/><stop offset="0.5" stop-color="{t["text"]}" stop-opacity="0.07"/>'
        f'<stop offset="1" stop-color="{t["text"]}" stop-opacity="0"/></linearGradient>'
        f'<clipPath id="l1"><rect x="0" y="{base1 - 104}" width="700" height="{126}"/></clipPath>'
        f'<clipPath id="l2"><rect x="0" y="{base2 - 104}" width="700" height="{126}"/></clipPath>'
    )
    # soft diagonal sheen that sweeps across the card
    body += (f'<g transform="skewX(-20)"><rect x="-400" y="0" width="260" height="{H}" fill="url(#sheen)">'
             f'{anim("x", f"-400;{W + 300};{W + 300}", "0;0.45;1", 11)}</rect></g>')
    # hairline inner frame with corner ticks
    body += f'<rect x="18" y="18" width="{W - 36}" height="{H - 36}" rx="14" fill="none" stroke="{t["line"]}" stroke-opacity="0.7"/>'
    for cx, cy, sx, sy in [(18, 18, 1, 1), (W - 18, 18, -1, 1), (18, H - 18, 1, -1), (W - 18, H - 18, -1, -1)]:
        body += f'<path d="M{cx} {cy + 22 * sy}V{cy + 6 * sy}q0 {-6 * sy} {6 * sx} {-6 * sy}H{cx + 22 * sx}" fill="none" stroke="{t["amber"]}" stroke-width="2" stroke-linecap="round"/>'

    # greeting pill
    kick = "gm, welcome to my corner of GitHub"
    kw = width(kick, "m4", 13.5, 0.3) + 50
    body += (
        f'<g>{fade_in_loop(0, 1, CYC, base_start=0.0)}'
        f'<rect x="{x0 + 4}" y="54" width="{kw:.0f}" height="32" rx="16" fill="{t["panel"]}" fill-opacity="0.85" stroke="{t["line2"]}"/>'
        f'<circle cx="{x0 + 25}" cy="70" r="4.5" fill="{t["mint"]}"/>'
        f'<circle cx="{x0 + 25}" cy="70" r="4.5" fill="none" stroke="{t["mint"]}">{anim("r", "4.5;12", None, 2.4)}{anim("stroke-opacity", "0.8;0", None, 2.4)}</circle>'
        + text(x0 + 40, 74.5, kick, "m4", 13.5, t["sub"], ls=0.3) + "</g>"
    )

    # ---- name: per-letter mask slide-up reveal, replays every CYC seconds
    def letters(word, base, clip, fill, start):
        out = f'<g clip-path="url(#{clip})">'
        x = x0
        for i, ch in enumerate(word):
            s = (start + i * 0.06) / CYC   # seconds -> fraction of the loop
            e = s + 0.9 / CYC
            kt = f"0;{s:.3f};{e:.3f};0.93;0.965;1"
            out += (
                f'<text x="{x:.1f}" y="{base}" class="d7" font-size="{size}" fill="{fill}">{esc(ch)}'
                + anim_tf("translate", "0 140;0 140;0 0;0 0;0 -140;0 -140", kt, CYC,
                          spline="0 0 1 1;0.16 1 0.3 1;0 0 1 1;0.7 0 0.84 0;0 0 1 1")
                + "</text>"
            )
            x += width(ch, "d7", size) + ls
        return out + "</g>"

    body += letters(name1, base1, "l1", t["text"], 0.15)
    body += letters(name2, base2, "l2", "url(#nm)", 0.15 + len(name1) * 0.06 + 0.15)
    # underline that draws in after the name
    ul = w2 + 20
    body += (
        f'<rect x="{x0 + 4}" y="{base2 + 20}" width="{ul:.0f}" height="4" rx="2" fill="url(#sig)">'
        + anim("width", f"0;0;{ul:.0f};{ul:.0f};0;0", "0;0.115;0.175;0.93;0.965;1", CYC, spline="0 0 1 1;0.3 0.9 0.3 1;0 0 1 1;0.7 0 0.84 0;0 0 1 1")
        + "</rect>"
    )
    # sparkle next to the name
    sx = x0 + width(name1, "d7", size, ls) + 26
    body += (f'<g>{spark(sx, base1 - 82, 15, t["amber"])}{anim("opacity", "0;0;1;1;0;0", "0;0.07;0.11;0.93;0.965;1", CYC)}'
             f'{anim_tf("rotate", f"0 {sx} {base1 - 82};90 {sx} {base1 - 82};0 {sx} {base1 - 82}", None, 6)}</g>')
    body += f'<g opacity="0.8">{spark(sx + 26, base1 - 50, 6, t["coral"])}{anim("opacity", "0.2;0.9;0.2", None, 2.8)}</g>'

    # ---- role line + typed "building ..." line
    ry = 396
    roles = ["Web3 Marketing Manager", "KOL", "Ambassador"]
    x = x0 + 4
    role_svg = ""
    for i, r in enumerate(roles):
        if i:
            role_svg += diamond(x + 13, ry - 7, 3.2, t["amber"])
            x += 26
        role_svg += text(x, ry, r, "d5", 24, t["text"], ls=-0.2)
        x += width(r, "d5", 24, -0.2)
    body += f"<g>{fade_in_loop(0, 1, CYC, base_start=0.105)}{role_svg}</g>"

    ty = 438
    pre = "building "
    px = x0 + 4
    body += text(px, ty, "→", "m4", 19, t["amber"])
    tx = px + 30
    body += text(tx, ty, pre, "m4", 19, t["muted"])
    tx2 = tx + width(pre, "m4", 19)
    # timeline: per phrase type (1.2s) hold (2s) delete (0.6s) gap (0.3s)
    seg = [1.2, 2.0, 0.6, 0.3]
    per = sum(seg)
    TT = per * len(TYPED)
    vals_w, vals_x, kts = [], [], []
    tcur = 0.0
    for p in TYPED:
        pw = width(p, "m4", 19) + 2
        for dt_, wv in [(0, 0), (seg[0], pw), (seg[1], pw), (seg[2], 0), (seg[3], 0)]:
            tcur += dt_
            kts.append(tcur / TT)
            vals_w.append(wv)
    # collapse duplicate key times (the first point of each phrase == last of previous)
    pts = []
    for k, v in zip(kts, vals_w):
        if pts and abs(pts[-1][0] - k) < 1e-9:
            pts[-1] = (k, v)
        else:
            pts.append((k, v))
    if pts[-1][0] < 1:
        pts.append((1.0, 0))
    kt = ";".join(f"{k:.4f}" for k, _ in pts)
    vw = ";".join(f"{v:.1f}" for _, v in pts)
    vx = ";".join(f"{tx2 + v + 3:.1f}" for _, v in pts)
    first_w = width(TYPED[0], "m4", 19) + 2
    defs += f'<clipPath id="ty"><rect x="{tx2}" y="{ty - 22}" width="{first_w:.1f}" height="30">{anim("width", vw, kt, f"{TT:.1f}")}</rect></clipPath>'
    typed = ""
    for i, p in enumerate(TYPED):
        s, e = i / len(TYPED), (i + 1) / len(TYPED)
        if i == 0:
            op = f'opacity="1">' + anim("opacity", "1;0;0", f"0;{e:.4f};1", f"{TT:.1f}", discrete=True)
        else:
            op = f'opacity="0">' + anim("opacity", "0;1;0" if e < 1 else "0;1", f"0;{s:.4f};{e:.4f}" if e < 1 else f"0;{s:.4f}", f"{TT:.1f}", discrete=True)
        typed += f'<text x="{tx2}" y="{ty}" class="m4" font-size="19" fill="{t["text"]}" {op}{esc(p)}</text>'
    body += f'<g clip-path="url(#ty)">{typed}</g>'
    body += (f'<rect x="{tx2 + first_w + 3:.1f}" y="{ty - 18}" width="10" height="23" rx="1.5" fill="{t["amber"]}">'
             f'{anim("x", vx, kt, f"{TT:.1f}")}{anim("opacity", "1;1;0;0", "0;0.5;0.5;1", 1)}</rect>')

    # ---- orbit badge (right)
    cx, cy = 930, 250
    defs += (
        f'<radialGradient id="core" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{t["coral"]}" stop-opacity="0.35"/>'
        f'<stop offset="1" stop-color="{t["coral"]}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="ringg" gradientUnits="userSpaceOnUse" x1="{cx - 74}" y1="{cy}" x2="{cx + 74}" y2="{cy}">'
        f'<stop offset="0" stop-color="{t["amber"]}"/><stop offset="0.5" stop-color="{t["coral"]}"/><stop offset="1" stop-color="{t["cobalt"]}"/>'
        f'<animateTransform attributeName="gradientTransform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="8s" repeatCount="indefinite"/></linearGradient>'
        f'<path id="ringpath" d="M{cx - 150} {cy}a150 150 0 1 1 300 0a150 150 0 1 1 -300 0"/>'
    )
    body += f'<circle cx="{cx}" cy="{cy}" r="200" fill="url(#core)">{anim("r", "170;205;170", None, 6)}</circle>'
    body += f'<circle cx="{cx}" cy="{cy}" r="205" fill="none" stroke="{t["line2"]}" stroke-dasharray="2 9">{spin(cx, cy, 70)}</circle>'
    # rotating ring text
    ring = "WEB3 MARKETING • KOL • AMBASSADOR • BUILDER • "
    circ = 2 * math.pi * 150
    body += (
        f'<g>{spin(cx, cy, 36, reverse=True)}'
        f'<text class="m7" font-size="14" fill="{t["sub"]}" letter-spacing="3.2">'
        f'<textPath href="#ringpath" textLength="{circ - 8:.0f}" lengthAdjust="spacing">{esc(ring * 2)}</textPath></text></g>'
    )
    # tick ring
    ticks = "".join(
        f'<line x1="{cx}" y1="{cy - 124}" x2="{cx}" y2="{cy - (118 if k % 3 else 114)}" transform="rotate({k * 7.5} {cx} {cy})"/>'
        for k in range(48))
    body += f'<g stroke="{t["faint"]}" stroke-width="1.4">{spin(cx, cy, 50)}{ticks}</g>'
    # orbiting icons (stay upright by counter-rotating)
    orbit_r = 106
    body += f'<circle cx="{cx}" cy="{cy}" r="{orbit_r}" fill="none" stroke="{t["line2"]}"/>'
    icons = [("x", 0), ("telegram", 90), ("googlechrome", 180), ("solana", 270)]
    od = 30
    for slug, ang in icons:
        a = math.radians(ang - 90)
        ix, iy = cx + orbit_r * math.cos(a), cy + orbit_r * math.sin(a)
        col = brand(slug, t, theme)
        body += (
            f'<g>{spin(cx, cy, od)}<g>'
            f'<animateTransform attributeName="transform" type="rotate" from="0 {ix:.1f} {iy:.1f}" to="-360 {ix:.1f} {iy:.1f}" dur="{od}s" repeatCount="indefinite"/>'
            f'<circle cx="{ix:.1f}" cy="{iy:.1f}" r="21" fill="{t["panel"]}" stroke="{t["line2"]}"/>'
            + icon(slug, ix - 10, iy - 10, 20, col) + "</g></g>"
        )
    # core monogram
    body += (
        f'<circle cx="{cx}" cy="{cy}" r="70" fill="{t["panel"]}"/>'
        f'<circle cx="{cx}" cy="{cy}" r="70" fill="none" stroke="url(#ringg)" stroke-width="3"/>'
        f'<circle cx="{cx}" cy="{cy}" r="60" fill="none" stroke="{t["line"]}"/>'
    )
    mono = "MA"
    mw = width(mono, "d7", 52, -2)
    defs += (f'<linearGradient id="mono" gradientUnits="userSpaceOnUse" x1="{cx - mw / 2:.0f}" y1="0" x2="{cx + mw / 2:.0f}" y2="0">'
             f'<stop offset="0" stop-color="{t["amber"]}"/><stop offset="1" stop-color="{t["coral"]}"/></linearGradient>')
    body += text(cx, cy + 18, mono, "d7", 52, "url(#mono)", "middle", -2)
    # small satellites
    for r_, dur, col, rev in [(150, 14, "amber", False), (205, 22, "cobalt", True), (124, 9, "mint", False)]:
        body += f'<g>{spin(cx, cy, dur, reverse=rev)}<circle cx="{cx}" cy="{cy - r_}" r="4" fill="{t[col]}"/></g>'

    # ---- footer row inside hero
    body += text(x0 + 4, H - 40, "SCROLL", "m4", 11.5, t["muted"], ls=2.5)
    body += (f'<g>{anim_tf("translate", "0 0;0 5;0 0", None, 1.8)}'
             f'<path d="M{x0 + 72} {H - 49}l6 6 6-6" fill="none" stroke="{t["amber"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></g>')
    body += text(W - 44, H - 40, "PROJECTS  ·  STACK  ·  STATS", "m4", 11.5, t["muted"], "end", ls=2.5)

    label = ("Mahfuz Allum. Web3 Marketing Manager, KOL and Ambassador, building social automation tools, "
             "Chrome extensions, Telegram bots, Solana research engines and Android and desktop apps.")
    return document(W, H, label, body, defs)


# ================================================================== social buttons
SOCIALS = [
    ("x", "X / Twitter", "@mahfuzxallum"),
    ("telegram", "Telegram", "@mahfuzallum"),
    ("telegram", "Telegram", "@mahfuzxallum"),
    ("github", "GitHub", "@mahfuzallum"),
]


def social(theme: str, i: int, slug: str, label: str, handle: str) -> str:
    t = THEMES[theme]
    w, h = 196, 64
    col = brand(slug, t, theme)
    disk = col if slug in ("telegram",) else t["text"]
    glyph = "#FFFFFF" if slug == "telegram" else t["bg"]
    defs = (
        f'<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t["text"]}" stop-opacity="0"/>'
        f'<stop offset="0.5" stop-color="{t["text"]}" stop-opacity="0.10"/><stop offset="1" stop-color="{t["text"]}" stop-opacity="0"/></linearGradient>'
    )
    cyc = 8
    s = 0.08 + i * 0.12
    kt = f"0;{s:.2f};{s + 0.04:.2f};{s + 0.12:.2f};1"
    body = (
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="18" fill="{t["panel"]}" stroke="{t["line2"]}"/>'
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="18" fill="none" stroke="{col if slug == "telegram" else t["amber"]}" stroke-opacity="0">'
        + anim("stroke-opacity", "0;0;0.9;0;0", kt, cyc) + "</rect>"
        f'<g transform="skewX(-20)"><rect x="-120" y="0" width="90" height="{h}" fill="url(#sh)">'
        + anim("x", f"-120;-120;{w + 60};{w + 60}", f"0;{s:.2f};{s + 0.12:.2f};1", cyc) + "</rect></g>"
        f'<circle cx="34" cy="32" r="20" fill="{disk}"/>'
        + icon(slug, 24, 22, 20, glyph)
        + text(66, 29, label, "d7", 16, t["text"], ls=-0.2)
        + text(66, 47, handle, "m4", 12.5, t["muted"])
        + text(w - 20, 37, "↗", "m4", 16, t["muted"], "end")
    )
    svg = document(w, h, f"{label} {handle}", body, defs)
    return svg.replace('rx="20"/></clipPath>', 'rx="18"/></clipPath>')


# ================================================================== section headers
SECTIONS = [
    ("about", "01", "About", "WHO I AM"),
    ("stack", "02", "Stack", "TOOLS I BUILD WITH"),
    ("projects", "03", "Projects", "SELECTED WORK"),
    ("stats", "04", "GitHub stats", "LIVE FROM GITHUB · DAILY"),
    ("contributions", "05", "Contributions", "ONE SQUARE PER DAY"),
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
    rw = max(tw + 56, 360)
    body = (
        text(2, 58, idx, "m7", 16, t["amber"], ls=1)
        + text(30, 58, "/", "m4", 16, t["faint"])
        + text(56, 62, title, "d7", 42, t["text"], ls=-0.8)
        + text(W - 22, 58, note, "m4", 13, t["muted"], "end", ls=2.4)
        + spark(W - 7, 53, 6, t["coral"])
        + f'<rect x="0" y="82" width="{W}" height="1" fill="{t["line"]}"/>'
        + f'<rect x="0" y="81" width="{rw:.0f}" height="3" rx="1.5" fill="url(#rule)">'
        + anim("width", f"0;{rw:.0f};{rw:.0f}", "0;0.12;1", 10, spline="0.2 0.8 0.2 1;0 0 1 1") + "</rect>"
        + f'<rect x="-140" y="81" width="140" height="3" fill="url(#glint)" opacity="0.6">'
        + anim("x", f"-140;{W};{W}", "0;0.6;1", 7) + "</rect>"
    )
    return document(W, H, f"{idx}. {title}", body, defs)


# ================================================================== about pillars
def pillar_icon(kind, x, y, t, c):
    s = f'fill="none" stroke="{c}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "marketing":
        g = (f'<path d="M{x + 6} {y + 20}h6l14-9v26l-14-9h-6z" {s}/><path d="M{x + 12} {y + 29}l3 9" {s}/>')
        for k, r in enumerate([7, 13]):
            g += (f'<path d="M{x + 31} {y + 24 - r}a{r} {r} 0 0 1 0 {2 * r}" {s}>'
                  f'{anim("stroke-opacity", "0.15;1;0.15", None, 1.6, extra=f"begin=\"{k * 0.3:.1f}s\"")}</path>')
        return g
    if kind == "community":
        return (f'<circle cx="{x + 24}" cy="{y + 15}" r="6" {s}/><path d="M{x + 13} {y + 38}a11 11 0 0 1 22 0" {s}/>'
                f'<circle cx="{x + 9}" cy="{y + 20}" r="4.5" {s}>{anim("cy", f"{y + 20};{y + 17};{y + 20}", None, 2.2)}</circle>'
                f'<circle cx="{x + 39}" cy="{y + 20}" r="4.5" {s}>{anim("cy", f"{y + 20};{y + 17};{y + 20}", None, 2.2, extra="begin=\"0.5s\"")}</circle>'
                f'<path d="M{x + 1} {y + 37}a8 8 0 0 1 9-8M{x + 47} {y + 37}a8 8 0 0 0-9-8" {s}/>')
    # building: cube
    cx_, cy_ = x + 24, y + 24
    return (f'<g>{anim_tf("rotate", f"0 {cx_} {cy_};0 {cx_} {cy_};180 {cx_} {cy_};180 {cx_} {cy_}", "0;0.55;0.75;1", 6, spline="0 0 1 1;0.6 0 0.2 1;0 0 1 1")}'
            f'<path d="M{cx_} {y + 5}l17 9.5v19L{cx_} {y + 43}l-17-9.5v-19z" {s}/>'
            f'<path d="M{cx_ - 17} {y + 14.5}L{cx_} {y + 24}l17-9.5M{cx_} {y + 24}v19" {s}/></g>')


def about(theme: str) -> str:
    t = THEMES[theme]
    H = 330
    defs, body = frame(W, H, t, blobs=[(160, 330, 220, "amber", 160, 19), (1050, 0, 200, "cobalt", -150, 21)])
    cards = [
        ("marketing", "Marketing", "amber", "Web3 marketing and KOL campaigns across X and Telegram.", ["Web3", "NFT", "KOL"]),
        ("community", "Community", "coral", "Ambassador work and growing Web3 communities that stay active.", ["Ambassador", "Telegram", "X"]),
        ("building", "Building", "cobalt", "The tools behind the work: browser extensions, bots and apps.", ["Chrome", "Telegram bots", "Web"]),
    ]
    cw, gap, x0, y0, ch = 360, 24, 36, 36, 258
    for i, (kind, title, col, desc, tags) in enumerate(cards):
        x = x0 + i * (cw + gap)
        c = t[col]
        k = 0.1 + i * 0.25
        g = (
            f'<rect x="{x}" y="{y0}" width="{cw}" height="{ch}" rx="18" fill="{t["panel"]}" fill-opacity="0.9" stroke="{t["line"]}"/>'
            f'<rect x="{x}" y="{y0}" width="{cw}" height="{ch}" rx="18" fill="none" stroke="{c}" stroke-opacity="0">'
            + anim("stroke-opacity", "0;0;0.8;0;0", f"0;{k:.2f};{k + 0.06:.2f};{k + 0.2:.2f};1", 9) + "</rect>"
            f'<rect x="{x + 28}" y="{y0 + 28}" width="60" height="60" rx="16" fill="{c}" fill-opacity="0.12" stroke="{c}" stroke-opacity="0.4"/>'
            + pillar_icon(kind, x + 34, y0 + 34, t, c)
            + text(x + cw - 28, y0 + 52, f"0{i + 1}", "m7", 13, t["faint"], "end", 1)
            + text(x + 28, y0 + 132, title, "d7", 30, t["text"], ls=-0.6)
        )
        for j, ln in enumerate(wrap(desc, "d5", 17, cw - 56)):
            g += text(x + 28, y0 + 166 + j * 25, ln, "d5", 17, t["sub"])
        tx = x + 28
        for tag in tags:
            cc, tw = chip(tx, y0 + ch - 50, tag, c, t, size=12, h=28, fill_op=0.08)
            g += cc
            tx += tw + 8
        body += f"<g>{fade_in_loop(i, 3, 16, base_start=0.02, step=0.06)}{g}</g>"
    return document(W, H, "What I do. Marketing: Web3 marketing and KOL campaigns across X and Telegram. Community: ambassador work and growing Web3 communities. Building: browser extensions, bots and apps.", body, defs)


# ================================================================== stack
STACK = [
    ("Languages", [("javascript", "JavaScript"), ("typescript", "TypeScript"), ("python", "Python"),
                   ("kotlin", "Kotlin"), ("html5", "HTML5"), ("css", "CSS")]),
    ("Frontend & apps", [("react", "React"), ("nextdotjs", "Next.js"), ("tailwindcss", "Tailwind CSS"),
                         ("framer", "Framer Motion"), ("android", "Jetpack Compose"), ("qt", "Qt / PySide6")]),
    ("Backend & data", [("nodedotjs", "Node.js"), ("express", "Express"), ("fastapi", "FastAPI"),
                        ("postgresql", "PostgreSQL"), ("sqlite", "SQLite"), ("redis", "Redis"), ("docker", "Docker")]),
    ("Platforms & APIs", [("googlechrome", "Chrome MV3"), ("telegram", "Telegram Bots"), ("solana", "Solana"),
                          ("x", "X API"), ("threads", "Threads API"), ("openai", "OpenAI API"), ("railway", "Railway")]),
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
    cycle = total * 0.42 + 2
    n = 0
    for r, (label, items) in enumerate(STACK):
        y = top + r * (tile_h + row_gap)
        body += (
            text(40, y + 34, f"0{r + 1}", "m7", 13, t["amber"], ls=1)
            + text(40, y + 66, label, "d7", 21, t["text"], ls=-0.3)
            + text(40, y + 92, f"{len(items)} tools", "m4", 13, t["muted"])
        )
        for i, (slug, name) in enumerate(items):
            x = x0 + i * (tile_w + gap)
            col = brand(slug, t, theme)
            k = n * 0.42 / cycle
            kt = f"0;{k:.3f};{k + 0.03:.3f};{k + 0.12:.3f};1"
            body += (
                f'<g>{anim_tf("translate", "0 0;0 0;0 -4;0 0;0 0", kt, round(cycle, 1))}'
                f'<rect x="{x}" y="{y}" width="{tile_w}" height="{tile_h}" rx="14" fill="{t["panel"]}" stroke="{t["line"]}"/>'
                f'<rect x="{x}" y="{y}" width="{tile_w}" height="{tile_h}" rx="14" fill="{col}" fill-opacity="0" stroke="{col}" stroke-opacity="0">'
                + anim("stroke-opacity", "0;0;0.9;0;0", kt, round(cycle, 1))
                + anim("fill-opacity", "0;0;0.08;0;0", kt, round(cycle, 1)) + "</rect>"
                f'<circle cx="{x + tile_w / 2}" cy="{y + 42}" r="25" fill="{col}" fill-opacity="0.10"/>'
                + icon(slug, x + tile_w / 2 - 15, y + 27, 30, col)
                + text(x + tile_w / 2, y + 90, name, "d5", 14.5 if width(name, "d5", 14.5) < tile_w - 14 else 12.5, t["sub"], "middle")
                + "</g>"
            )
            n += 1
    label = "Stack. " + ". ".join(f"{lab}: " + ", ".join(nm for _, nm in items) for lab, items in STACK) + "."
    return document(W, H, label, body, defs)


# ================================================================== featured carousel
def bullets(x, y, items, t, size=18, lh=36, col="amber"):
    out = ""
    for i, s in enumerate(items):
        yy = y + i * lh
        out += diamond(x + 4, yy - size * 0.33, 3.6, t[col]) + text(x + 22, yy, s, "d5", size, t["sub"])
    return out


def chips_row(x, y, labels, t):
    out = ""
    for lab in labels:
        c, w = chip(x, y, lab, t["sub"], t, size=13, h=30, fill_op=0.06)
        out += c
        x += w + 10
    return out


def mock_postpilot(t, theme, wx, wy, ww, wh):
    out = window_chrome(wx, wy, ww, wh, t, "PostPilot · Queue")
    tx = wx + 22
    for tab in ["Compose", "Queue", "Calendar", "Dashboard"]:
        tw = width(tab, "d5", 13.5)
        active = tab == "Queue"
        out += text(tx, wy + 72, tab, "d5", 13.5, t["text"] if active else t["muted"])
        if active:
            out += f'<rect x="{tx}" y="{wy + 82}" width="{tw:.0f}" height="2.5" rx="1.25" fill="{t["amber"]}"/>'
        tx += tw + 26
    out += f'<line x1="{wx}" y1="{wy + 88}" x2="{wx + ww}" y2="{wy + 88}" stroke="{t["line"]}"/>'
    rows = [("threads", "09:30", "anim", 0.78), ("x", "13:00", "Scheduled", 0.62), ("reddit", "16:30", "Published", 0.7), ("threads", "20:00", "Scheduled", 0.55)]
    cyc = 7
    for i, (slug, tm, status, frac) in enumerate(rows):
        y = wy + 104 + i * 60
        out += (
            f'<rect x="{wx + 16}" y="{y}" width="{ww - 32}" height="50" rx="10" fill="{t["bg2"]}" stroke="{t["line"]}"/>'
            f'<rect x="{wx + 28}" y="{y + 9}" width="32" height="32" rx="8" fill="{t["panel2"]}" stroke="{t["line"]}"/>'
            + icon(slug, wx + 35, y + 16, 18, brand(slug, t, theme))
            + f'<rect x="{wx + 74}" y="{y + 14}" width="{170 * frac:.0f}" height="8" rx="4" fill="{t["sub"]}" fill-opacity="0.55"/>'
            + f'<rect x="{wx + 74}" y="{y + 30}" width="{120 * frac:.0f}" height="6" rx="3" fill="{t["muted"]}" fill-opacity="0.45"/>'
            + text(wx + 262, y + 30, tm, "m4", 13, t["muted"])
        )
        px = wx + ww - 32 - 104

        def pill(label, col, op_attr="", a=""):
            return (f'<g{op_attr}>{a}<rect x="{px}" y="{y + 12}" width="104" height="26" rx="13" fill="{t["bg2"]}"/>'
                    f'<rect x="{px}" y="{y + 12}" width="104" height="26" rx="13" fill="{col}" fill-opacity="0.13" stroke="{col}" stroke-opacity="0.6"/>'
                    + text(px + 52, y + 29.5, label, "m4", 12, col, "middle") + "</g>")
        if status == "anim":
            def op(vals):
                return anim("opacity", vals, "0;0.5;0.72;0.9", cyc, discrete=True)
            out += pill("Published", t["mint"], ' opacity="1"', op("1;0;0;1"))
            out += pill("Scheduled", t["muted"], ' opacity="0"', op("0;1;0;0"))
            out += pill("Publishing", t["amber"], ' opacity="0"', op("0;0;1;0"))
            out += (f'<rect x="{wx + 16}" y="{y + 47}" width="0" height="3" fill="{t["amber"]}" opacity="0">'
                    + anim("width", f"0;0;{ww - 32};{ww - 32}", "0;0.72;0.9;1", cyc)
                    + anim("opacity", "0;1;0", "0;0.72;0.9", cyc, discrete=True) + "</rect>")
        else:
            out += pill(status, t["mint"] if status == "Published" else t["muted"])
    dy = wy + wh - 60
    out += f'<line x1="{wx}" y1="{dy - 10}" x2="{wx + ww}" y2="{dy - 10}" stroke="{t["line"]}"/>'
    for i, (lab, col) in enumerate([("PUBLISHED", "mint"), ("REACHED", "amber"), ("DELETED", "coral")]):
        x = wx + 22 + i * 150
        out += text(x, dy + 12, lab, "m4", 11, t["muted"], ls=1.2)
        for j, hgt in enumerate([10, 16, 12, 22, 18, 26, 20, 30]):
            hh = hgt * (0.4 if i == 2 else 1)
            out += (f'<rect x="{x + j * 13}" y="{dy + 46 - hh:.0f}" width="8" height="{hh:.0f}" rx="2" fill="{t[col]}" fill-opacity="{0.35 + j * 0.08:.2f}">'
                    + anim("height", f"{hh:.0f};{hh * 0.55:.0f};{hh:.0f}", None, 3 + j * 0.3)
                    + anim("y", f"{dy + 46 - hh:.0f};{dy + 46 - hh * 0.55:.0f};{dy + 46 - hh:.0f}", None, 3 + j * 0.3) + "</rect>")
    return out


def mock_solhunter(t, theme, wx, wy, ww, wh):
    out = window_chrome(wx, wy, ww, wh, t, "SolHunter · Live scanner")
    sol = brand("solana", t, theme)
    # radar
    rx, ry, rr = wx + 96, wy + 140, 66
    out += (
        f'<defs><radialGradient id="sweep" cx="0" cy="1" r="1"><stop offset="0" stop-color="{t["mint"]}" stop-opacity="0.55"/>'
        f'<stop offset="1" stop-color="{t["mint"]}" stop-opacity="0"/></radialGradient></defs>'
        f'<circle cx="{rx}" cy="{ry}" r="{rr}" fill="{t["bg2"]}" stroke="{t["line2"]}"/>'
        f'<circle cx="{rx}" cy="{ry}" r="{rr * 0.66:.0f}" fill="none" stroke="{t["line"]}"/>'
        f'<circle cx="{rx}" cy="{ry}" r="{rr * 0.33:.0f}" fill="none" stroke="{t["line"]}"/>'
        f'<path d="M{rx - rr} {ry}H{rx + rr}M{rx} {ry - rr}V{ry + rr}" stroke="{t["line"]}"/>'
        f'<g>{spin(rx, ry, 4)}<path d="M{rx} {ry}L{rx} {ry - rr}A{rr} {rr} 0 0 1 {rx + rr * 0.7:.1f} {ry - rr * 0.714:.1f}Z" fill="{t["mint"]}" fill-opacity="0.22"/>'
        f'<line x1="{rx}" y1="{ry}" x2="{rx}" y2="{ry - rr}" stroke="{t["mint"]}" stroke-width="2"/></g>'
    )
    for k, (dx, dy, d) in enumerate([(24, -30, 0.2), (-34, 12, 1.4), (14, 38, 2.6), (-12, -46, 3.3)]):
        out += f'<circle cx="{rx + dx}" cy="{ry + dy}" r="4" fill="{t["amber"] if k == 1 else t["mint"]}">{anim("opacity", "0.1;1;0.1", None, 4, extra=f"begin=\"{d}s\"")}</circle>'
    # pipeline meters
    mx = wx + 192
    for i, (lab, frac, col) in enumerate([("DISCOVERED", 0.92, "cobalt"), ("SAFETY FILTERS", 0.55, "amber"), ("CANDIDATES", 0.18, "mint")]):
        y = wy + 84 + i * 40
        out += text(mx, y + 8, lab, "m4", 11, t["muted"], ls=1.2)
        out += f'<rect x="{mx}" y="{y + 16}" width="{ww - 216}" height="8" rx="4" fill="{t["bg2"]}"/>'
        fw = (ww - 216) * frac
        out += (f'<rect x="{mx}" y="{y + 16}" width="{fw:.0f}" height="8" rx="4" fill="{t[col]}">'
                + anim("width", f"{fw:.0f};{fw * 0.7:.0f};{fw:.0f}", None, 4 + i) + "</rect>")
    # candidate rows
    ry0 = wy + 222
    rows = [("PASS", "mint", 0.84), ("PASS", "mint", 0.71), ("REJECT", "coral", 0.22)]
    for i, (st, col, score) in enumerate(rows):
        y = ry0 + i * 50
        c = t[col]
        circ = 2 * math.pi * 12
        out += (
            f'<rect x="{wx + 16}" y="{y}" width="{ww - 32}" height="42" rx="10" fill="{t["bg2"]}" stroke="{t["line"]}"/>'
            f'<circle cx="{wx + 40}" cy="{y + 21}" r="11" fill="{sol}" fill-opacity="{0.9 - i * 0.25:.2f}"/>'
            f'<rect x="{wx + 62}" y="{y + 12}" width="{110 - i * 18}" height="8" rx="4" fill="{t["sub"]}" fill-opacity="0.55"/>'
            f'<rect x="{wx + 62}" y="{y + 26}" width="{70 + i * 10}" height="5" rx="2.5" fill="{t["muted"]}" fill-opacity="0.45"/>'
            f'<rect x="{wx + 250}" y="{y + 9}" width="74" height="24" rx="12" fill="{c}" fill-opacity="0.13" stroke="{c}" stroke-opacity="0.6"/>'
            + text(wx + 287, y + 25.5, st, "m7", 11, c, "middle", 1)
            + f'<circle cx="{wx + ww - 46}" cy="{y + 21}" r="12" fill="none" stroke="{t["line2"]}" stroke-width="4"/>'
            f'<circle cx="{wx + ww - 46}" cy="{y + 21}" r="12" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round" '
            f'stroke-dasharray="{circ * score:.1f} {circ:.1f}" transform="rotate(-90 {wx + ww - 46} {y + 21})">'
            + anim("stroke-dasharray", f"{circ * score:.1f} {circ:.1f};{circ * score * 0.6:.1f} {circ:.1f};{circ * score:.1f} {circ:.1f}", None, 5 + i) + "</circle>"
        )
    # telegram alert toast sliding in
    ty = wy + wh - 52
    tg = brand("telegram", t, theme)
    out += (
        f'<g>{anim_tf("translate", "180 0;180 0;0 0;0 0;180 0", "0;0.3;0.38;0.85;1", 8, spline="0 0 1 1;0.2 0.8 0.2 1;0 0 1 1;0.6 0 0.8 0.2")}'
        f'{anim("opacity", "0;0;1;1;0", "0;0.3;0.38;0.85;1", 8)}'
        f'<rect x="{wx + ww - 230}" y="{ty}" width="214" height="40" rx="12" fill="{t["panel2"]}" stroke="{tg}" stroke-opacity="0.6"/>'
        + icon("telegram", wx + ww - 218, ty + 11, 18, tg)
        + text(wx + ww - 192, ty + 25, "New candidate alert", "d5", 13, t["text"])
        + "</g>"
    )
    return out


def mock_proxy(t, theme, wx, wy, ww, wh):
    out = window_chrome(wx, wy, ww, wh, t, "Proxy Intelligence · Dashboard")
    # sidebar
    sbw = 88
    out += f'<rect x="{wx}" y="{wy + 40}" width="{sbw}" height="{wh - 40}" fill="{t["bg2"]}"/><line x1="{wx + sbw}" y1="{wy + 40}" x2="{wx + sbw}" y2="{wy + wh}" stroke="{t["line"]}"/>'
    for i in range(7):
        y = wy + 64 + i * 30
        active = i == 2
        if active:
            out += f'<rect x="{wx + 10}" y="{y - 9}" width="{sbw - 20}" height="22" rx="7" fill="{t["amber"]}" fill-opacity="0.14"/>'
        out += f'<rect x="{wx + 20}" y="{y}" width="{38 - (i % 3) * 6}" height="5" rx="2.5" fill="{t["amber"] if active else t["muted"]}" fill-opacity="{1 if active else 0.5}"/>'
    mx = wx + sbw + 18
    mw = ww - sbw - 34
    # KPI cards + donut
    for i, col in enumerate(["mint", "amber", "cobalt"]):
        x = mx + i * 96
        out += (f'<rect x="{x}" y="{wy + 56}" width="86" height="62" rx="10" fill="{t["bg2"]}" stroke="{t["line"]}"/>'
                f'<rect x="{x + 12}" y="{wy + 70}" width="40" height="5" rx="2.5" fill="{t["muted"]}" fill-opacity="0.55"/>'
                f'<rect x="{x + 12}" y="{wy + 86}" width="{50 - i * 8}" height="14" rx="4" fill="{t[col]}"/>')
    dcx, dcy, dr = mx + mw - 40, wy + 87, 26
    circ = 2 * math.pi * dr
    out += (f'<circle cx="{dcx}" cy="{dcy}" r="{dr}" fill="none" stroke="{t["line2"]}" stroke-width="8"/>'
            f'<circle cx="{dcx}" cy="{dcy}" r="{dr}" fill="none" stroke="{t["mint"]}" stroke-width="8" stroke-linecap="round" '
            f'stroke-dasharray="{circ * 0.68:.1f} {circ:.1f}" transform="rotate(-90 {dcx} {dcy})">'
            + anim("stroke-dasharray", f"{circ * 0.68:.1f} {circ:.1f};{circ * 0.5:.1f} {circ:.1f};{circ * 0.68:.1f} {circ:.1f}", None, 6) + "</circle>")
    # table
    ty0 = wy + 140
    out += text(mx, ty0, "PROTOCOL", "m4", 10.5, t["muted"], ls=1.2) + text(mx + 110, ty0, "ADDRESS", "m4", 10.5, t["muted"], ls=1.2) + text(mx + 230, ty0, "LATENCY", "m4", 10.5, t["muted"], ls=1.2)
    protos = [("SOCKS5", "cobalt"), ("HTTPS", "mint"), ("HTTP", "amber"), ("SOCKS4", "coral"), ("HTTP", "amber"), ("SOCKS5", "cobalt")]
    for i, (pr, col) in enumerate(protos):
        y = ty0 + 16 + i * 38
        c = t[col]
        lat = [0.35, 0.6, 0.8, 0.45, 0.7, 0.3][i]
        out += (
            f'<rect x="{mx - 8}" y="{y}" width="{mw + 16}" height="32" rx="8" fill="{t["bg2"]}" fill-opacity="{0.9 if i % 2 == 0 else 0.5}"/>'
            f'<rect x="{mx}" y="{y + 6}" width="68" height="20" rx="10" fill="{c}" fill-opacity="0.13" stroke="{c}" stroke-opacity="0.55"/>'
            + text(mx + 34, y + 20, pr, "m7", 10, c, "middle", 0.6)
            + f'<rect x="{mx + 110}" y="{y + 13}" width="{86 - (i % 3) * 10}" height="6" rx="3" fill="{t["sub"]}" fill-opacity="0.5"/>'
            + f'<rect x="{mx + 230}" y="{y + 13}" width="70" height="6" rx="3" fill="{t["line2"]}"/>'
            + f'<rect x="{mx + 230}" y="{y + 13}" width="{70 * lat:.0f}" height="6" rx="3" fill="{c}">'
            + anim("width", f"0;0;{70 * lat:.0f};{70 * lat:.0f}", f"0;{0.1 + i * 0.08:.2f};{0.2 + i * 0.08:.2f};1", 6) + "</rect>"
            # status dot: checking (amber, pulsing) -> alive (mint)
            + f'<circle cx="{mx + mw - 6}" cy="{y + 16}" r="5" fill="{t["mint"]}">'
            + anim("fill", f'{t["faint"]};{t["amber"]};{t["mint"]};{t["mint"]}', f"0;{0.1 + i * 0.08:.2f};{0.2 + i * 0.08:.2f};1", 6, discrete=True) + "</circle>"
        )
    return out


FEATURED = [
    {
        "key": "postpilot", "tag": "SOCIAL · SCHEDULER", "col": "amber", "title": "PostPilot",
        "sub": "Social media scheduler for Threads, X and Reddit",
        "bullets": ["Exact-time posts or auto slots weighted to prime time",
                    "One post fans out to a queue row per platform",
                    "OAuth logins encrypted with AES-256-GCM",
                    "AI writing, image-library scoring and analytics"],
        "chips": ["Node.js", "Express", "SQLite", "OAuth 2.0", "Railway"],
        "foot": "Public repo  ·  github.com/mahfuzallum/PostPilot", "mock": mock_postpilot,
    },
    {
        "key": "solhunter", "tag": "SOLANA · AI RESEARCH", "col": "mint", "title": "SolHunter",
        "sub": "AI-assisted research engine for new Solana tokens",
        "bullets": ["Real-time Pump.fun launch discovery and tracking",
                    "Scam, rug and manipulation filters, with reasons",
                    "Holder, whale and smart-money analysis + ML scores",
                    "GPT second opinion, dashboard and Telegram alerts"],
        "chips": ["Python", "FastAPI", "React", "PostgreSQL", "Redis"],
        "foot": "Private repo  ·  decision support only, never trades", "mock": mock_solhunter,
    },
    {
        "key": "proxy", "tag": "CHROME EXTENSION + LOCAL AGENT", "col": "cobalt", "title": "Proxy Intelligence",
        "sub": "Collect, health-check and rank free public proxies",
        "bullets": ["58 verified sources, deduplicated and filtered",
                    "Checks HTTP, CONNECT, SOCKS4/5 and TLS locally",
                    "Scoring, uptime history, alerts and exports",
                    "16-page React dashboard; data stays on your PC"],
        "chips": ["Chrome MV3", "React", "TypeScript", "FastAPI", "SQLite"],
        "foot": "Windows  ·  local-first  ·  v1.1", "mock": mock_proxy,
    },
]


def featured(theme: str) -> str:
    t = THEMES[theme]
    H = 560
    defs, body = frame(W, H, t, blobs=[(160, 40, 210, "amber", 150, 18), (1020, 540, 230, "cobalt", -170, 21)])
    n = len(FEATURED)
    CYC = 9 * n
    fade = 0.022
    # header: label, story-style progress segments, slide counter
    body += text(48, 52, "FEATURED PROJECTS", "m4", 13, t["muted"], ls=2.4)
    seg_x0, seg_w, seg_g = 330, 220, 12
    for i in range(n):
        x = seg_x0 + i * (seg_w + seg_g)
        s, e = i / n, (i + 1) / n
        body += f'<rect x="{x}" y="44" width="{seg_w}" height="4" rx="2" fill="{t["line2"]}"/>'
        base = seg_w if i == 0 else 0
        if i == 0:
            a = anim("width", f"0;{seg_w};{seg_w};0", f"0;{e:.3f};0.995;1", CYC)
        else:
            a = anim("width", f"0;0;{seg_w};{seg_w};0", f"0;{s:.3f};{e:.3f};0.995;1", CYC)
        body += f'<rect x="{x}" y="44" width="{base}" height="4" rx="2" fill="url(#sig)">{a}</rect>'
    for i in range(n):
        s, e = i / n, (i + 1) / n
        if i == 0:
            op = 'opacity="1">' + anim("opacity", "1;0;1", f"0;{e:.3f};1", CYC, discrete=True)
        else:
            op = 'opacity="0">' + anim("opacity", "0;1;0", f"0;{s:.3f};{e:.3f}", CYC, discrete=True)
        body += f'<g {op}{text(W - 48, 52, f"0{i + 1} / 0{n}", "m7", 13, t["text"], "end", 1.5)}</g>'
    body += f'<line x1="48" y1="72" x2="{W - 48}" y2="72" stroke="{t["line"]}"/>'

    for i, p in enumerate(FEATURED):
        s, e = i / n, (i + 1) / n
        c = t[p["col"]]
        if i == 0:
            kt = f"0;{e - fade:.3f};{e:.3f};{1 - fade:.3f};1"
            op = 'opacity="1">' + anim("opacity", "1;1;0;0;1", kt, CYC)
            mv = anim_tf("translate", "0 0;0 0;0 0;0 14;0 0", kt, CYC)
        else:
            if e < 1:
                kt = f"0;{s - fade:.3f};{s:.3f};{e - fade:.3f};{e:.3f};1"
                vals, mvals = "0;0;1;1;0;0", "0 14;0 14;0 0;0 0;0 0;0 14"
            else:
                kt = f"0;{s - fade:.3f};{s:.3f};{1 - fade:.3f};1"
                vals, mvals = "0;0;1;1;0", "0 14;0 14;0 0;0 0;0 0"
            op = 'opacity="0">' + anim("opacity", vals, kt, CYC)
            mv = anim_tf("translate", mvals, kt, CYC)
        x = 48
        g = (
            chip(x, 100, p["tag"], c, t, size=12, h=28, cls="m7", fill_op=0.14)[0]
            + text(x - 2, 196, p["title"], "d7", 58 if len(p["title"]) < 12 else 50, t["text"], ls=-1.5)
            + text(x, 238, p["sub"], "d5", 21, c, ls=-0.2)
            + bullets(x + 2, 296, p["bullets"], t, size=17.5, lh=36, col=p["col"])
            + chips_row(x, 452, p["chips"], t)
            + text(x, 514, p["foot"], "m4", 13, t["muted"])
            + p["mock"](t, theme, 676, 96, 476, 430)
        )
        body += f"<g {op}{mv}{g}</g>"
    label = "Featured projects: " + " | ".join(f'{p["title"]}: {p["sub"]}. ' + "; ".join(p["bullets"]) + ". Built with " + ", ".join(p["chips"]) for p in FEATURED)
    return document(W, H, label, body, defs)


# ================================================================== more projects grid
GRID = [
    {"title": "Web3 Personal Site", "tag": "WEB · NEXT.JS", "icon": "nextdotjs", "col": "cobalt",
     "desc": "Premium personal site with AI chat, light / dark theme, multi-language UI and charts.",
     "chips": ["Next.js 16", "React 19", "Tailwind 4"], "status": "Public repo"},
    {"title": "SMM Agent", "tag": "TELEGRAM BOT", "icon": "telegram", "col": "cobalt",
     "desc": "Orders social growth services from SMM panels: presets, mass orders, smart delivery and live tracking.",
     "chips": ["Node.js", "Telegraf", "axios"], "status": "Private build"},
    {"title": "PumpBot", "tag": "SOLANA · TELEGRAM", "icon": "solana", "col": "mint",
     "desc": "Solana token bot with RugCheck and GoPlus safety checks, paper mode, take-profit ladder and trailing stop.",
     "chips": ["Python", "Solana", "Telegram"], "status": "Private build"},
    {"title": "Media Downloader", "tag": "ANDROID APP", "icon": "android", "col": "mint",
     "desc": "Saves media from direct links after a server check; Instagram browsing in a Custom Tab, no API or backend.",
     "chips": ["Kotlin", "Jetpack Compose", "Material 3"], "status": "Private build"},
    {"title": "Video Cutter Pro", "tag": "WINDOWS APP", "icon": "qt", "col": "amber",
     "desc": "Batch video cutting with background probing and FFmpeg stream copy, shipped as a single EXE.",
     "chips": ["Python", "PySide6", "FFmpeg"], "status": "Private build"},
]


def grid(theme: str) -> str:
    t = THEMES[theme]
    cols, cw, ch, gap = 3, 362, 292, 21
    x0, y0 = 36, 92
    rows = 2
    H = y0 + rows * ch + (rows - 1) * gap + 36
    defs, body = frame(W, H, t, blobs=[(1060, 40, 210, "coral", -150, 20), (160, H, 230, "cobalt", 160, 22)])
    body += text(40, 54, "MORE THINGS I'VE BUILT", "m4", 13, t["muted"], ls=2.4)
    body += text(W - 40, 54, "NOT ALL OF THEM ARE ON GITHUB YET", "m4", 12, t["faint"], "end", ls=2)
    body += f'<line x1="40" y1="70" x2="{W - 40}" y2="70" stroke="{t["line"]}"/>'
    CYC = 14
    n_cards = len(GRID) + 1
    for i in range(n_cards):
        x = x0 + (i % cols) * (cw + gap)
        y = y0 + (i // cols) * (ch + gap)
        hk = 0.08 + i * 0.13  # simulated hover moves card to card
        hkt = f"0;{hk:.2f};{hk + 0.04:.2f};{hk + 0.11:.2f};{hk + 0.14:.2f};1"
        hover = anim_tf("translate", "0 0;0 0;0 -6;0 -6;0 0;0 0", hkt, CYC, spline="0 0 1 1;0.2 0.8 0.2 1;0 0 1 1;0.2 0.8 0.2 1;0 0 1 1")
        if i < len(GRID):
            p = GRID[i]
            c = t[p["col"]]
            icol = brand(p["icon"], t, theme)
            pub = p["status"] == "Public repo"
            g = (
                f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="18" fill="{t["panel"]}" fill-opacity="0.92" stroke="{t["line"]}"/>'
                f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="18" fill="none" stroke="{c}" stroke-width="1.5" stroke-opacity="0">'
                + anim("stroke-opacity", "0;0;0.9;0.9;0;0", hkt, CYC) + "</rect>"
                f'<rect x="{x + 24}" y="{y + 24}" width="52" height="52" rx="14" fill="{icol}" fill-opacity="0.12" stroke="{icol}" stroke-opacity="0.35"/>'
                + icon(p["icon"], x + 37, y + 37, 26, icol)
                + text(x + cw - 24, y + 46, p["tag"], "m7", 11, c, "end", 1.4)
                + text(x + 24, y + 116, p["title"], "d7", 25, t["text"], ls=-0.5)
            )
            for j, ln in enumerate(wrap(p["desc"], "d5", 15.5, cw - 48)[:3]):
                g += text(x + 24, y + 146 + j * 23, ln, "d5", 15.5, t["sub"])
            tx = x + 24
            for cl in p["chips"]:
                cc, tw = chip(tx, y + ch - 76, cl, t["sub"], t, size=11.5, h=26, fill_op=0.05)
                g += cc
                tx += tw + 7
            scol = t["mint"] if pub else t["muted"]
            g += (f'<line x1="{x + 24}" y1="{y + ch - 38}" x2="{x + cw - 24}" y2="{y + ch - 38}" stroke="{t["line"]}"/>'
                  f'<circle cx="{x + 30}" cy="{y + ch - 19}" r="4" fill="{scol}"/>'
                  + text(x + 42, y + ch - 14.5, p["status"], "m4", 12, scol)
                  + (text(x + cw - 24, y + ch - 14.5, "github ↗", "m4", 12, t["muted"], "end") if pub else ""))
        else:
            # call-to-action card
            g = (
                f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="18" fill="{t["bg2"]}" fill-opacity="0.6" stroke="{t["line2"]}" stroke-dasharray="5 6"/>'
                + f'<g>{spark(x + 52, y + 54, 18, t["amber"])}{anim_tf("rotate", f"0 {x + 52} {y + 54};90 {x + 52} {y + 54};0 {x + 52} {y + 54}", None, 6)}</g>'
                + text(x + 24, y + 116, "On GitHub now", "d7", 25, t["text"], ls=-0.5)
            )
            for j, ln in enumerate(["PostPilot", "mahfuzxallum-web3", "mahfuz-web3", "starlight"]):
                g += diamond(x + 30, y + 146 + j * 28 - 5, 3, t["coral"]) + text(x + 44, y + 146 + j * 28, ln, "m4", 14.5, t["sub"])
            g += (f'<line x1="{x + 24}" y1="{y + ch - 38}" x2="{x + cw - 24}" y2="{y + ch - 38}" stroke="{t["line"]}"/>'
                  + text(x + 24, y + ch - 14.5, "github.com/mahfuzallum", "m4", 12, t["muted"])
                  + text(x + cw - 24, y + ch - 14.5, "↗", "m4", 13, t["amber"], "end"))
        body += f"<g>{fade_in_loop(i, n_cards, CYC, base_start=0.02, step=0.04, out_at=0.96)}<g>{hover}{g}</g></g>"
    label = "More projects: " + " | ".join(f'{p["title"]} ({p["tag"].lower()}): {p["desc"]} {p["status"]}.' for p in GRID)
    return document(W, H, label, body, defs)


# ================================================================== footer
def footer(theme: str) -> str:
    t = THEMES[theme]
    H = 270
    defs, body = frame(W, H, t, blobs=[(200, 280, 220, "amber", 180, 18), (1000, -20, 220, "cobalt", -180, 20)])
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
            + anim("stroke-opacity", "0.2;0.2;1;0.2;0.2", f"0;{max(k - 0.02, 0):.3f};{k + 0.02:.3f};{min(k + 0.12, 1):.3f};1", 8) + "</rect>"
            f'<rect x="{x + 12:.1f}" y="{y + 11}" width="{bw - 34}" height="6" rx="3" fill="{c}" fill-opacity="0.6"/>'
            f'<circle cx="{x + bw - 13:.1f}" cy="{y + 14}" r="3" fill="{c}"/>'
        )
    line1a, line1b = "gm,", " thanks for stopping by."
    wa = width(line1a, "d7", 44, -1)
    wb = width(line1b, "d7", 44, -1)
    sx = (W - wa - wb) / 2
    defs += (f'<linearGradient id="gm" gradientUnits="userSpaceOnUse" x1="{sx:.0f}" y1="0" x2="{sx + wa:.0f}" y2="0">'
             f'<stop offset="0" stop-color="{t["amber"]}"/><stop offset="1" stop-color="{t["coral"]}"/></linearGradient>')
    body += (f'<text x="{sx:.1f}" y="152" class="d7" font-size="44" letter-spacing="-1" fill="{t["text"]}">'
             f'<tspan fill="url(#gm)">{line1a}</tspan>{esc(line1b)}</text>')
    body += text(W / 2, 194, "x.com/mahfuzxallum   ·   t.me/mahfuzallum   ·   t.me/mahfuzxallum   ·   github.com/mahfuzallum", "m4", 14, t["sub"], "middle")
    body += f'<line x1="{W / 2 - 200}" y1="222" x2="{W / 2 + 200}" y2="222" stroke="{t["line"]}"/>'
    body += text(W / 2, 246, "MAHFUZ ALLUM  ·  WEB3 MARKETING  ·  BUILDING IN 2026", "m4", 12, t["muted"], "middle", 2)
    return document(W, H, "gm, thanks for stopping by. x.com/mahfuzxallum, t.me/mahfuzallum, t.me/mahfuzxallum, github.com/mahfuzallum", body, defs)


# ================================================================== main
def main() -> None:
    print("building assets/")
    for theme in THEMES:
        save(f"hero-{theme}.svg", hero(theme))
        save(f"footer-{theme}.svg", footer(theme))
        save(f"about-{theme}.svg", about(theme))
        save(f"stack-{theme}.svg", stack(theme))
        save(f"projects/featured-{theme}.svg", featured(theme))
        save(f"projects/more-{theme}.svg", grid(theme))
        for key, idx, title, note in SECTIONS:
            save(f"sections/{key}-{theme}.svg", section(theme, key, idx, title, note))
        for i, (slug, label, handle) in enumerate(SOCIALS):
            name = f"{slug}-{handle.lstrip('@')}" if slug == "telegram" else slug
            save(f"social/{name}-{theme}.svg", social(theme, i, slug, label, handle))


if __name__ == "__main__":
    main()
