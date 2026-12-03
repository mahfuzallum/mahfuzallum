"""One-off: build the small WOFF2 font subsets that every SVG in this repo embeds.

Run locally (needs `pip install fonttools brotli`):

    python scripts/make_fonts.py path/to/SpaceGrotesk[wght].ttf path/to/JetBrainsMono[wght].ttf

Both fonts are SIL Open Font License 1.1 (see assets/fonts/OFL-*.txt) and come
from https://github.com/google/fonts. The output is committed, so neither the
stats workflow nor build_assets.py needs fontTools to run.
"""
import io
import json
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

OUT = Path(__file__).resolve().parent.parent / "assets" / "fonts"
# ASCII plus the few typographic marks the designs use.
CHARS = "".join(chr(c) for c in range(32, 127)) + "·—–→←↗’‘“”…×°•"

FACES = {
    # key: (source index, weight)
    "sg-700": (0, 700),
    "sg-500": (0, 500),
    "jb-400": (1, 400),
    "jb-700": (1, 700),
}


def main(sources):
    OUT.mkdir(parents=True, exist_ok=True)
    metrics = {}
    for key, (src, wght) in FACES.items():
        font = TTFont(sources[src])
        font = instancer.instantiateVariableFont(font, {"wght": wght})
        opts = subset.Options()
        opts.flavor = "woff2"
        # Kerning for the display face only; no code ligatures in the mono face.
        opts.layout_features = ["kern"] if key.startswith("sg") else []
        opts.hinting = False
        opts.name_IDs = ["*"]
        sub = subset.Subsetter(opts)
        sub.populate(text=CHARS)
        sub.subset(font)
        buf = io.BytesIO()
        font.save(buf)
        (OUT / f"{key}.woff2").write_bytes(buf.getvalue())
        upm = font["head"].unitsPerEm
        cmap = font.getBestCmap()
        hmtx = font["hmtx"]
        metrics[key] = {
            "upm": upm,
            "adv": {ch: hmtx[cmap[ord(ch)]][0] for ch in CHARS if ord(ch) in cmap},
        }
        print(key, len(buf.getvalue()), "bytes")
    (OUT / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:3])
