"""Build the static profile graphics (hero, app diagrams, stack) in dark and light.

  python scripts/build.py                 writes assets/*.svg
  python scripts/build.py --renotify DIR  also writes the ReNotify diagram into DIR

The diagrams share one idea: the rounded panel is the phone, its right edge is where data
would leave it. Blue stays on the device, orange crosses the edge.
"""
import sys
from pathlib import Path

from svgkit import (BODY, DISPLAY, LABEL, LEAD, NOTE, TITLE, THEMES, Canvas, arrow, fmt,
                    math, smooth_path, smoothstep)

ASSETS = Path(__file__).resolve().parent.parent / "assets"
W = 1200


# Hero ------------------------------------------------------------------------------------

def band(c: Canvas, t: dict, y0: float, amp: float) -> None:
    """Two bundles of light, blue and orange like the halves of the Fluxera mark, braid into one."""
    for name, stops in (("b", t["blue_band"]), ("o", t["orange_band"])):
        c.add_def(f'<linearGradient id="{name}" gradientUnits="userSpaceOnUse" x1="0" y1="0" '
                  f'x2="{W}" y2="0">' + "".join(
                      f'<stop offset="{i / (len(stops) - 1):.2f}" stop-color="{s}"/>'
                      for i, s in enumerate(stops)) + "</linearGradient>")
    c.add_def('<linearGradient id="fade" x1="0" y1="0" x2="1" y2="0">'
              '<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
              '<stop offset=".12" stop-color="#fff"/><stop offset=".9" stop-color="#fff"/>'
              '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
              f'<mask id="m"><rect width="{W}" height="{c.h}" fill="url(#fade)"/></mask>')
    strokes = []
    xs = [i * 20 for i in range(W // 20 + 1)]
    for side, grad in ((-1, "b"), (1, "o")):
        for k in range(9):
            o = (k - 4) / 4
            pts = []
            for x in xs:
                a = amp * (1 - smoothstep(520, 1020, x))
                centre = y0 + side * a * math.cos(math.pi * x / 470)
                spread = 7 + 9 * (a / amp)
                twist = 0.8 + 0.2 * math.cos(x / 120 + k * 0.7)
                pts.append((x, centre + o * spread * twist + side * 1.2 * math.sin(x / 85 + k)))
            alpha = 0.95 - 0.55 * abs(o)
            strokes.append(f'<path d="{smooth_path(pts)}" stroke="url(#{grad})" '
                           f'stroke-opacity="{alpha:.2f}" stroke-width="1.4"/>')
    c.add(f'<g fill="none" stroke-linecap="round" mask="url(#m)">{"".join(strokes)}</g>')


def hero(theme: str) -> str:
    t = THEMES[theme]
    c = Canvas(W, 470, "Mahere, founder of Fluxera",
               "I design and build privacy-first apps for iPhone and Android, from the model "
               "on the device to the backend at the edge. Four apps live on the App Store "
               "and Google Play.")
    c.text("Mahere", -4, 118, DISPLAY, 600, t["fg"], tracking=-0.03)
    c.text("I design and build privacy-first apps for iPhone and Android,", 0, 196, LEAD, 400,
           t["fg"])
    c.text("from the model on the device to the backend at the edge.", 0, 242, LEAD, 400, t["fg"])
    c.text("Founder of Fluxera. Four apps live on the App Store and Google Play.", 0, 302, BODY,
           500, t["muted"])
    band(c, t, 392, 30)
    return c.render()


# Boundary diagrams -----------------------------------------------------------------------

PITCH = 74


def boundary(theme: str, *, split: int, inside: str, outside: str, phone: list, off: dict,
             desc: str, title: str | None = None, subtitle: str = "", alt: str = "",
             below: tuple | None = None) -> str:
    """phone: [(label, sub)]; off: {row: (kind, label, sub)} with kind node, statement, in, out."""
    t = THEMES[theme]
    rows = max(len(phone), max(off) + 1)
    top = 112 if title else 2
    panel_h = 100 + rows * PITCH
    height = top + panel_h + (92 if below else 4)
    c = Canvas(W, height, title or alt, desc)

    if title:
        c.text(title, 0, 44, TITLE, 600, t["fg"])
        c.text(subtitle, 0, 82, BODY, 400, t["muted"])

    c.add(f'<rect x="1" y="{top}" width="{split}" height="{panel_h}" rx="30" '
          f'fill="{t["panel"]}" stroke="{t["panel_line"]}" stroke-width="2"/>')
    c.text(inside, 36, top + 46, NOTE, 500, t["device"])
    tx = split + 72
    c.text(outside, tx, top + 46, NOTE, 500, t["muted"])

    def row_y(i: int) -> float:
        return top + 108 + i * PITCH

    for i, (label, sub) in enumerate(phone):
        y = row_y(i)
        c.add(f'<circle cx="44" cy="{fmt(y - 9)}" r="7" fill="{t["device"]}"/>')
        if i + 1 < len(phone):
            c.add(f'<path d="M44 {fmt(y + 6)}V{fmt(y + PITCH - 24)}" stroke="{t["device"]}" '
                  f'stroke-opacity=".45" stroke-width="2"/>')
        c.text(label, 68, y, LABEL, 500, t["fg"])
        c.text(sub, 68, y + 29, NOTE, 400, t["muted"])

    nodes = sorted(r for r, v in off.items() if v[0] == "node")
    for r, (kind, label, sub) in off.items():
        y = row_y(r)
        if kind == "node":
            c.add(f'<circle cx="{split + 44}" cy="{fmt(y - 9)}" r="6.5" fill="none" '
                  f'stroke="{t["muted"]}" stroke-width="2"/>')
            if r + 1 in nodes:
                c.add(f'<path d="M{split + 44} {fmt(y + 6)}V{fmt(y + PITCH - 24)}" '
                      f'stroke="{t["faint"]}" stroke-width="2"/>')
            c.text(label, tx, y, LABEL, 500, t["fg"])
        elif kind == "statement":
            c.text(label, tx, y, LABEL, 600, t["fg"])
        else:
            x_in, x_out = split - 40, split + 50
            c.add(arrow(x_in, y - 9, x_out, t["cross"]) if kind == "out"
                  else arrow(x_out, y - 9, x_in, t["cross"]))
            c.text(label, tx, y, LABEL, 500, t["cross"])
        if sub:
            c.text(sub, tx, y + 29, NOTE, 400, t["muted"])

    if below:
        y = top + panel_h + 52
        w = c.text(below[0], 0, y, NOTE, 500, t["muted"])
        c.text(below[1], w + 14, y, NOTE, 400, t["muted"])
    return c.render()


def velum(theme: str) -> str:
    return boundary(
        theme, title="Velum",
        subtitle="Finds the photos not everyone should see and locks them away.",
        split=700, inside="On the phone", outside="Off the phone",
        phone=[("Photo library", "read through the Photos framework, nothing copied"),
               ("SigLIP 2 on the Neural Engine", "one embedding per photo, via Core ML"),
               ("SQLite index", "every photo checked once, rescored without a rescan"),
               ("Category heads", "small linear classifiers, our own training data"),
               ("Hidden album", "hits move there, protected by Face ID")],
        off={0: ("statement", "No server ever sees a photo.", "No account, no analytics."),
             1: ("statement", "Works in airplane mode.", ""),
             3: ("in", "Retrained heads", "a few KB of JSON, over the air")},
        desc="On the phone: the photo library is read through the Photos framework, SigLIP 2 "
             "computes one embedding per photo with Core ML on the Neural Engine, a SQLite index "
             "keeps every photo checked once, small linear category heads decide, and hits move "
             "to the Hidden album protected by Face ID. Off the phone: nothing. No server, no "
             "account, no analytics. Only retrained heads, a few KB of JSON, come in over the air.")


def appxpose(theme: str) -> str:
    return boundary(
        theme, title="AppXpose",
        subtitle="Shows which trackers hide inside the apps on your phone.",
        split=600, inside="On the phone", outside="At the edge",
        phone=[("Installed app", "APK and manifest read in-process"),
               ("DEX extraction", "parallel, on the device"),
               ("270+ tracker signatures", "pattern matching decides"),
               ("App Index", "three Room databases, local")],
        off={0: ("node", "Cloudflare Worker and D1", "deterministic pre-score first"),
             1: ("node", "Claude", "explains the findings, never decides"),
             2: ("out", "Match results", "HMAC-signed, no personal data"),
             3: ("in", "Report and signatures", "new trackers confirmed across devices")},
        desc="On the phone: the installed app's APK and manifest are read in-process, DEX "
             "extraction runs in parallel on the device, 270+ tracker signatures decide by "
             "pattern matching, and results land in a local App Index of three Room databases. "
             "Only match results cross to the edge, HMAC-signed and without personal data. At "
             "the edge a Cloudflare Worker with D1 computes a deterministic pre-score, Claude "
             "explains the findings but never decides, and the report plus new tracker "
             "signatures, confirmed across devices, come back.")


def stack(theme: str) -> str:
    return boundary(
        theme, alt="Stack, grouped by where it runs", split=640, inside="On the phone", outside="At the edge",
        phone=[("Android", "Kotlin, Jetpack Compose, Room, Hilt, Glance"),
               ("iPhone", "Swift, Core ML, StoreKit, background tasks"),
               ("Cross-platform", "Expo, React Native, Skia, Reanimated"),
               ("On-device ML", "SigLIP 2 embeddings with our own heads")],
        off={0: ("node", "Cloudflare", "Workers, D1, R2, Pages"),
             1: ("node", "Web", "Astro, React, TypeScript"),
             2: ("node", "Language models", "Claude, for explanations only")},
        below=("Around it", "Python for training and tooling, Node.js, GitHub Actions, "
               "EAS Build and Update, App Store Connect API"),
        desc="On the phone: Android with Kotlin, Jetpack Compose, Room, Hilt and Glance; iPhone "
             "with Swift, Core ML, StoreKit and background tasks; cross-platform with Expo, React "
             "Native, Skia and Reanimated; on-device ML with SigLIP 2 embeddings and our own "
             "heads. At the edge: Cloudflare Workers, D1, R2 and Pages; Astro, React and "
             "TypeScript for the web; Claude for explanations only. Around it: Python, Node.js, "
             "GitHub Actions, EAS Build and Update, App Store Connect API.")


def renotify(theme: str) -> str:
    return boundary(
        theme, alt="How ReNotify works", split=700, inside="On the phone", outside="Off the phone",
        phone=[("NotificationListenerService", "sees every notification as it arrives"),
               ("Room database", "the history: searchable, grouped, auto-delete"),
               ("Rules", "hide or silence by app, keyword and time"),
               ("Repost engine", "rebuilds a notification with its time and icon"),
               ("Exact alarms", "reminders and snoozed notifications")],
        off={0: ("statement", "Nothing, by default.", "No account, no ads, no tracking."),
             4: ("out", "Optional statistics", "only with your own server and consent")},
        desc="On the phone: a NotificationListenerService sees every notification, a Room "
             "database keeps the searchable history, rules hide or silence by app, keyword and "
             "time, a repost engine rebuilds notifications with their original time and icon, "
             "and exact alarms run reminders. Off the phone: nothing by default. Statistics only "
             "if whoever builds the app sets a server and the user agrees.")


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    targets = {"hero": hero, "velum": velum, "appxpose": appxpose, "stack": stack}
    for name, fn in targets.items():
        for theme in THEMES:
            path = ASSETS / f"{name}-{theme}.svg"
            path.write_text(fn(theme), encoding="utf-8", newline="\n")
            print(f"{path.name}: {path.stat().st_size // 1024} KB")
    if "--renotify" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--renotify") + 1])
        for theme in THEMES:
            path = out / f"architecture-{theme}.svg"
            path.write_text(renotify(theme), encoding="utf-8", newline="\n")
            print(f"{path}: {path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
