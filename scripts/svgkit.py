"""Small SVG toolkit for the profile graphics: design tokens, Geist text as outlines, helpers.

Text is drawn from glyphs.json (made by make_glyphs.py), so the graphics look the same in
every browser and need no web font. Standard library only.
"""
import json
import math
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

GLYPHS = json.loads(Path(__file__).with_name("glyphs.json").read_text(encoding="utf-8"))
UPEM = GLYPHS["upem"]

# Design tokens. Blue marks what stays on the device, orange what crosses its edge.
THEMES = {
    "dark": {
        "fg": "#f0f6fc",
        "muted": "#9198a1",
        "faint": "#3d444d",
        "panel": "#151b23",
        "panel_line": "#2f3742",
        "device": "#3d9dff",
        "cross": "#ff8a1f",
        "blue_band": ("#043eff", "#0099ff", "#00e8ff"),
        "orange_band": ("#ffc828", "#ff8104", "#ff261a"),
    },
    "light": {
        "fg": "#1f2328",
        "muted": "#59636e",
        "faint": "#d1d9e0",
        "panel": "#f6f8fa",
        "panel_line": "#d1d9e0",
        "device": "#0062e0",
        "cross": "#c25000",
        "blue_band": ("#043eff", "#0086f0", "#00b4d8"),
        "orange_band": ("#f2a900", "#ff7a00", "#e8231a"),
    },
}

# Type scale in viewBox units (all graphics are 1200 wide and scale with the README column).
DISPLAY, LEAD, TITLE, LABEL, BODY, NOTE = 112, 34, 40, 26, 23, 21


def fmt(v: float) -> str:
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


class Canvas:
    """Collects elements and the glyph outlines they use, then writes one SVG document."""

    def __init__(self, width: int, height: int, title: str, desc: str = ""):
        self.w, self.h = width, height
        self.title, self.desc = title, desc
        self.body: list[str] = []
        self.defs: list[str] = []
        self.used: set[tuple[str, str]] = set()

    # Text ------------------------------------------------------------------------------

    @staticmethod
    def _font(weight: int) -> dict:
        return GLYPHS["weights"][str(weight)]

    def width(self, text: str, size: float, weight: int = 400, tracking: float = 0) -> float:
        font = self._font(weight)
        units = 0.0
        for i, ch in enumerate(text):
            units += font["glyphs"][ch]["a"] + tracking * UPEM
            if i + 1 < len(text):
                units += font["kern"].get(ch + text[i + 1], 0)
        return units * size / UPEM

    def text(self, text: str, x: float, y: float, size: float, weight: int = 400,
             fill: str = "#000", anchor: str = "start", tracking: float = 0) -> float:
        """Draw text with its baseline at y. Returns the drawn width."""
        font = self._font(weight)
        w = self.width(text, size, weight, tracking)
        if anchor == "middle":
            x -= w / 2
        elif anchor == "end":
            x -= w
        s = size / UPEM
        uses, pen = [], 0.0
        for i, ch in enumerate(text):
            g = font["glyphs"][ch]
            if g["d"]:
                gid = f"g{weight}-{ord(ch)}"
                if (gid, ch) not in self.used:
                    self.used.add((gid, ch))
                    self.defs.append(f'<path id="{gid}" d="{g["d"]}"/>')
                uses.append(f'<use href="#{gid}" x="{round(pen)}"/>')
            pen += g["a"] + tracking * UPEM
            if i + 1 < len(text):
                pen += font["kern"].get(ch + text[i + 1], 0)
        self.body.append(
            f'<g fill="{fill}" transform="translate({fmt(x)} {fmt(y)}) scale({s:.5f} {-s:.5f})">'
            + "".join(uses) + "</g>")
        return w

    def wrap(self, text: str, size: float, weight: int, max_width: float) -> list[str]:
        lines, line = [], ""
        for word in text.split():
            trial = f"{line} {word}".strip()
            if line and self.width(trial, size, weight) > max_width:
                lines.append(line)
                line = word
            else:
                line = trial
        if line:
            lines.append(line)
        return lines

    def paragraph(self, text: str, x: float, y: float, size: float, weight: int, fill: str,
                  max_width: float, leading: float) -> float:
        """Draw wrapped text from baseline y. Returns the baseline after the last line."""
        lines = self.wrap(text, size, weight, max_width)
        for i, line in enumerate(lines):
            self.text(line, x, y + i * leading, size, weight, fill)
        return y + (len(lines) - 1) * leading

    # Shapes ------------------------------------------------------------------------------

    def add(self, element: str) -> None:
        self.body.append(element)

    def add_def(self, element: str) -> None:
        self.defs.append(element)

    def render(self) -> str:
        desc = f"<desc>{escape(self.desc)}</desc>" if self.desc else ""
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label={quoteattr(self.title)}>'
            f"<title>{escape(self.title)}</title>{desc}"
            f"<defs>{''.join(self.defs)}</defs>{''.join(self.body)}</svg>\n")


def arrow(x1: float, y: float, x2: float, color: str, width: float = 2.2) -> str:
    """Horizontal arrow from x1 to x2 with an open chevron head at x2."""
    d = 1 if x2 > x1 else -1
    head = (f"M{fmt(x2 - d * 11)} {fmt(y - 7)}L{fmt(x2)} {fmt(y)}L{fmt(x2 - d * 11)} {fmt(y + 7)}")
    return (f'<path d="M{fmt(x1)} {fmt(y)}H{fmt(x2)}{head}" fill="none" stroke="{color}" '
            f'stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>')


def smooth_path(points: list[tuple[float, float]]) -> str:
    """Catmull-Rom spline through the points, as cubic Bezier segments."""
    d = [f"M{fmt(points[0][0])} {fmt(points[0][1])}"]
    for i in range(len(points) - 1):
        p0 = points[max(i - 1, 0)]
        p1, p2 = points[i], points[i + 1]
        p3 = points[min(i + 2, len(points) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d.append(f"C{fmt(c1[0])} {fmt(c1[1])} {fmt(c2[0])} {fmt(c2[1])} {fmt(p2[0])} {fmt(p2[1])}")
    return "".join(d)


def smoothstep(a: float, b: float, x: float) -> float:
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


__all__ = ["Canvas", "THEMES", "arrow", "smooth_path", "smoothstep", "math",
           "DISPLAY", "LEAD", "TITLE", "LABEL", "BODY", "NOTE"]
