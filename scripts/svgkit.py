"""Shared design tokens and SVG helpers for every graphic in this profile.

Standard library only, so the GitHub Actions stats job can import it without
installing anything. If fontTools + brotli happen to be installed (local
builds), embedded fonts are subset to the exact glyphs each SVG uses.
"""
from __future__ import annotations

import base64
import io
import json
import re
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "assets" / "fonts"
ICON_DIR = Path(__file__).resolve().parent / "icons"

# --------------------------------------------------------------------------
# Design tokens. One palette, two themes. Warm ink + cream, with an
# amber -> coral -> cobalt signal gradient and mint for "live" states.
# --------------------------------------------------------------------------
THEMES = {
    "dark": {
        "bg": "#0B0C10",
        "bg2": "#0F1117",
        "panel": "#13161D",
        "panel2": "#191C25",
        "line": "#272B36",
        "line2": "#343949",
        "text": "#F2EEE6",
        "sub": "#C2BDB4",
        "muted": "#80869A",
        "faint": "#4A5062",
        "amber": "#FFB547",
        "coral": "#FF7A59",
        "cobalt": "#7C93FF",
        "mint": "#3FE0B2",
        "grid": "#F2EEE6",
        "grid_op": "0.07",
        "blob_op": "0.20",
        "dots": ["#161A22", "#3A2A1C", "#7A4B22", "#E0893A", "#FFB547"],
    },
    "light": {
        "bg": "#FBF8F2",
        "bg2": "#F5F0E6",
        "panel": "#FFFFFF",
        "panel2": "#F7F2E9",
        "line": "#E7DFD1",
        "line2": "#D9CFBE",
        "text": "#17181E",
        "sub": "#3D404B",
        "muted": "#737887",
        "faint": "#B4AFA4",
        "amber": "#D9790B",
        "coral": "#E3502E",
        "cobalt": "#3D5FE0",
        "mint": "#0C9A72",
        "grid": "#17181E",
        "grid_op": "0.06",
        "blob_op": "0.16",
        "dots": ["#EFE9DE", "#F8D9AE", "#F1AE5C", "#DE7A16", "#9C4A08"],
    },
}

# Brand colours for icons, tuned per theme where the official colour would
# vanish on the background (black marks on dark, pale marks on light).
BRAND = {
    "javascript": ("#F7DF1E", "#C9A800"),
    "typescript": ("#4B8FE0", "#3178C6"),
    "python": ("#5A9FD4", "#3776AB"),
    "html5": ("#F06A3C", "#E34F26"),
    "css": ("#8A6CF0", "#663399"),
    "mdx": ("#F9AC00", "#C78500"),
    "react": ("#61DAFB", "#0E8FB5"),
    "nextdotjs": (None, None),
    "tailwindcss": ("#38BDF8", "#0891B2"),
    "framer": ("#5C8BFF", "#0055FF"),
    "astro": ("#C77DFF", "#9B3FD6"),
    "chartdotjs": ("#FF6384", "#E0365C"),
    "nodedotjs": ("#6CC24A", "#3E8E2C"),
    "express": (None, None),
    "sqlite": ("#5BB4E5", "#0F80CC"),
    "postgresql": ("#6E95E8", "#336791"),
    "drizzle": ("#C5F74F", "#6E9A00"),
    "railway": (None, None),
    "cloudinary": ("#6B85FF", "#3448C5"),
    "openai": (None, None),
    "threads": (None, None),
    "x": (None, None),
    "reddit": ("#FF5A1F", "#FF4500"),
    "git": ("#F05033", "#E0381F"),
    "github": (None, None),
    "telegram": ("#2AABEE", "#1E96D1"),
    "kotlin": ("#A97BFF", "#7F52FF"),
    "qt": ("#41CD52", "#2E9E3E"),
    "fastapi": ("#05B39D", "#009688"),
    "redis": ("#FF5A4A", "#D82C20"),
    "docker": ("#4C9BFF", "#1D63ED"),
    "googlechrome": ("#5B9BFF", "#4285F4"),
    "android": ("#3DDC84", "#1EA362"),
    "solana": ("#B277FF", "#9945FF"),
}

FONTS = {
    # css family, file, class
    "d7": ("SG7", "sg-700"),
    "d5": ("SG5", "sg-500"),
    "m4": ("JB4", "jb-400"),
    "m7": ("JB7", "jb-700"),
}
FALLBACK = {
    "d": "'Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif",
    "m": "ui-monospace,SFMono-Regular,Consolas,'Liberation Mono',Menlo,monospace",
}

_METRICS = json.loads((FONT_DIR / "metrics.json").read_text(encoding="utf-8"))


def brand(slug: str, t: dict, theme: str) -> str:
    dark, light = BRAND.get(slug, (None, None))
    col = dark if theme == "dark" else light
    return col or t["text"]


def width(s: str, cls: str, size: float, ls: float = 0.0) -> float:
    """Advance width of `s` in px for a font class (kerning ignored)."""
    m = _METRICS[FONTS[cls][1]]
    adv = m["adv"]
    fallback = adv.get("n", m["upm"] * 0.55)
    total = sum(adv.get(ch, fallback) for ch in s) / m["upm"] * size
    return total + ls * max(len(s) - 1, 0)


def esc(s) -> str:
    return escape(str(s), {'"': "&quot;"})


def text(x, y, s, cls="d5", size=16, fill="#000", anchor="start", ls=0, extra="", raw=False):
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    l = f' letter-spacing="{ls}"' if ls else ""
    body = s if raw else esc(s)
    return f'<text x="{x:g}" y="{y:g}" class="{cls}" font-size="{size:g}" fill="{fill}"{a}{l} {extra}>{body}</text>'


def icon(slug: str, x, y, size, fill, extra="") -> str:
    """Inline a Simple Icons glyph (CC0, 24x24 viewBox) scaled to `size`."""
    src = (ICON_DIR / f"{slug}.svg").read_text(encoding="utf-8")
    paths = re.findall(r'<path[^>]*\sd="([^"]+)"', src)
    k = size / 24
    d = " ".join(paths)
    return f'<path transform="translate({x:g} {y:g}) scale({k:g})" d="{d}" fill="{fill}" {extra}/>'


def _subset(data: bytes, chars: str) -> bytes:
    try:
        from fontTools import subset
        from fontTools.ttLib import TTFont
    except ImportError:
        return data
    try:
        font = TTFont(io.BytesIO(data))
        opts = subset.Options()
        opts.flavor = "woff2"
        opts.layout_features = ["kern"]
        opts.name_IDs = ["*"]
        opts.hinting = False
        sub = subset.Subsetter(opts)
        sub.populate(text=chars or " ")
        sub.subset(font)
        buf = io.BytesIO()
        font.save(buf)
        return buf.getvalue()
    except Exception:  # brotli missing etc.: fall back to the full subset
        return data


def font_css(body: str) -> str:
    chars = "".join(sorted(set(re.sub(r"<[^>]+>", "", body)))) + " "
    chars = chars.replace("&amp;", "&")
    rules = []
    for cls, (fam, file) in FONTS.items():
        if not re.search(rf'class="(?:[^"]* )?{cls}(?: [^"]*)?"', body):
            continue
        data = _subset((FONT_DIR / f"{file}.woff2").read_bytes(), chars)
        b64 = base64.b64encode(data).decode()
        rules.append(f"@font-face{{font-family:{fam};src:url(data:font/woff2;base64,{b64}) format('woff2')}}")
        rules.append(f".{cls}{{font-family:{fam},{FALLBACK[cls[0]]}}}")
    return "".join(rules)


def document(w, h, label, body, defs="", css="") -> str:
    style = font_css(body) + "text{font-kerning:normal}" + css
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-labelledby="t"><title id="t">{esc(label)}</title>'
        f"<defs><style>{style}</style>"
        f'<clipPath id="card"><rect width="{w}" height="{h}" rx="20"/></clipPath>{defs}</defs>'
        f'<g clip-path="url(#card)">{body}</g>'
        f"</svg>\n"
    )


def frame(w, h, t, grid=True, blobs=None, border=True) -> tuple[str, str]:
    """Card background: base, dot grid, drifting glow blobs, hairline border."""
    defs = (
        f'<pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<circle cx="2" cy="2" r="1.1" fill="{t["grid"]}" fill-opacity="{t["grid_op"]}"/></pattern>'
        f'<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="70"/></filter>'
        f'<linearGradient id="sig" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{t["amber"]}"/><stop offset="0.5" stop-color="{t["coral"]}"/>'
        f'<stop offset="1" stop-color="{t["cobalt"]}"/></linearGradient>'
        f'<linearGradient id="fadeR" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{t["amber"]}"/><stop offset="0.35" stop-color="{t["coral"]}" stop-opacity="0.7"/>'
        f'<stop offset="1" stop-color="{t["cobalt"]}" stop-opacity="0"/></linearGradient>'
    )
    body = f'<rect width="{w}" height="{h}" fill="{t["bg"]}"/>'
    if blobs:
        body += f'<g filter="url(#soft)" opacity="{t["blob_op"]}">'
        for cx, cy, r, col, dx, dur in blobs:
            body += (
                f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{t[col]}">'
                f'<animate attributeName="cx" values="{cx};{cx + dx};{cx}" dur="{dur}s" repeatCount="indefinite"/></circle>'
            )
        body += "</g>"
    if grid:
        body += f'<rect width="{w}" height="{h}" fill="url(#dots)"/>'
    if border:
        body += f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="19.5" fill="none" stroke="{t["line"]}"/>'
    return defs, body


def chip(x, y, label, col, t, size=14, pad=14, h=30, cls="m4", fill_op=0.10):
    w = width(label, cls, size, 0.4) + pad * 2
    out = (
        f'<rect x="{x:g}" y="{y:g}" width="{w:.1f}" height="{h}" rx="{h / 2:g}" fill="{col}" fill-opacity="{fill_op}" '
        f'stroke="{col}" stroke-opacity="0.55"/>'
        + text(x + w / 2, y + h / 2 + size * 0.36, label, cls, size, col, "middle", 0.4)
    )
    return out, w


def window_chrome(x, y, w, h, t, title="", r=14, bar=40):
    """A minimal app/editor window with traffic lights."""
    out = (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{t["panel"]}" stroke="{t["line"]}"/>'
        f'<path d="M{x} {y + r}a{r} {r} 0 0 1 {r}-{r}h{w - 2 * r}a{r} {r} 0 0 1 {r} {r}v{bar - r}H{x}z" fill="{t["panel2"]}"/>'
        f'<line x1="{x}" y1="{y + bar}" x2="{x + w}" y2="{y + bar}" stroke="{t["line"]}"/>'
        f'<circle cx="{x + 22}" cy="{y + bar / 2}" r="5.5" fill="#FF5F57"/>'
        f'<circle cx="{x + 40}" cy="{y + bar / 2}" r="5.5" fill="#FEBC2E"/>'
        f'<circle cx="{x + 58}" cy="{y + bar / 2}" r="5.5" fill="#28C840"/>'
    )
    if title:
        out += text(x + w / 2, y + bar / 2 + 5, title, "m4", 13, t["muted"], "middle")
    return out
