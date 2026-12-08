"""Extract Geist outlines, advances and kerning for printable ASCII into glyphs.json.

Run once when the font or the weights change (needs fonttools, brotli, uharfbuzz):
  uv run --no-project --with fonttools --with brotli --with uharfbuzz \
    python scripts/make_glyphs.py <geist-latin-wght-normal.woff2>

Everything else (build.py, stats.py) reads glyphs.json with the standard library only,
so the GitHub Action needs no packages and the font file stays out of this repo.
Geist is licensed under the SIL Open Font License 1.1 (https://github.com/vercel/geist-font).
"""
import io
import json
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

WEIGHTS = (400, 500, 600)
CHARS = [chr(c) for c in range(32, 127)]


def main(font_path: str) -> None:
    raw = Path(font_path).read_bytes()
    tt = TTFont(io.BytesIO(raw))
    tt.flavor = None
    buf = io.BytesIO()
    tt.save(buf)
    ttf_bytes = buf.getvalue()
    upem = tt["head"].unitsPerEm
    cmap = tt.getBestCmap()

    face = hb.Face(ttf_bytes)
    out = {"upem": upem, "weights": {}}
    for w in WEIGHTS:
        font = hb.Font(face)
        font.set_variations({"wght": w})
        glyph_set = tt.getGlyphSet(location={"wght": w})

        def shape(text: str):
            b = hb.Buffer()
            b.add_str(text)
            b.guess_segment_properties()
            hb.shape(font, b, {"liga": False, "calt": False})
            return b.glyph_positions

        glyphs = {}
        for ch in CHARS:
            if ord(ch) not in cmap:
                continue
            pen = SVGPathPen(glyph_set, ntos=lambda v: str(round(v)))
            glyph_set[cmap[ord(ch)]].draw(pen)
            glyphs[ch] = {"a": shape(ch)[0].x_advance, "d": pen.getCommands()}

        kern = {}
        for a in CHARS:
            for b_ in CHARS:
                if a == " " or b_ == " ":
                    continue
                pos = shape(a + b_)
                delta = pos[0].x_advance - glyphs[a]["a"]
                if delta:
                    kern[a + b_] = delta
        out["weights"][str(w)] = {"glyphs": glyphs, "kern": kern}
        print(f"wght {w}: {len(glyphs)} glyphs, {len(kern)} kerning pairs")

    target = Path(__file__).with_name("glyphs.json")
    target.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print(f"wrote {target} ({target.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main(sys.argv[1])
