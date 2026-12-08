"""Render assets/activity-{dark,light}.svg from the contribution calendar. Standard library only.

The calendar counts private work too, because the profile shares private contribution
counts. Token from GITHUB_TOKEN (the Action's own token is enough):
  GITHUB_TOKEN=$(gh auth token) python scripts/stats.py
"""
import json
import os
import urllib.request
from pathlib import Path

from svgkit import LEAD, NOTE, THEMES, Canvas, fmt

LOGIN = "Bahoz420"
ASSETS = Path(__file__).resolve().parent.parent / "assets"
QUERY = """query($login: String!) { user(login: $login) { contributionsCollection {
  contributionCalendar { totalContributions weeks { contributionDays { contributionCount } } }
} } }"""


def fetch(token: str) -> tuple[int, list[list[int]]]:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-activity"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.load(resp)
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    total = int(cal["totalContributions"])
    weeks = [[int(d["contributionCount"]) for d in w["contributionDays"]] for w in cal["weeks"]]
    if total < 0 or not weeks or any(n < 0 for w in weeks for n in w):
        raise ValueError("unexpected calendar data")
    return total, weeks


def render(theme: str, total: int, weeks: list[list[int]]) -> str:
    t = THEMES[theme]
    days = sum(1 for w in weeks for n in w if n > 0)
    sentence = f"{total:,} contributions in the last year, on {days} days."
    c = Canvas(1200, 268, sentence,
               "Weekly contributions over the last year, oldest on the left, private work included.")
    c.text(sentence, 0, 40, LEAD, 500, t["fg"])
    c.text("Private repositories included. One bar per week, the current week in blue.", 0, 80,
           NOTE, 400, t["muted"])

    sums = [sum(w) for w in weeks]
    peak = max(max(sums), 1)
    base, max_h = 244, 124
    gap = 6
    bar = (1200 - gap * (len(sums) - 1)) / len(sums)
    bars = []
    for i, n in enumerate(sums):
        h = max(3.0, max_h * (n / peak) ** 0.75)
        colour = t["device"] if i == len(sums) - 1 else t["faint"]
        bars.append(f'<rect x="{fmt(i * (bar + gap))}" y="{fmt(base - h)}" width="{fmt(bar)}" '
                    f'height="{fmt(h)}" rx="2.5" fill="{colour}"/>')
    c.add("".join(bars))
    c.add(f'<path d="M0 {base + 12}H1200" stroke="{t["faint"]}" stroke-width="1.5"/>')
    return c.render()


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN", "")
    if not token:
        raise SystemExit("GITHUB_TOKEN is not set")
    total, weeks = fetch(token)
    record = ASSETS / "activity.json"
    if record.exists():
        previous = int(json.loads(record.read_text(encoding="utf-8"))["total"])
        # A rolling year never halves overnight; a drop like that means the token
        # no longer sees the private counts. Keep the old graphic and fail loudly.
        if total < previous // 2:
            raise SystemExit(f"total fell from {previous} to {total}, graphic left unchanged")
    ASSETS.mkdir(exist_ok=True)
    record.write_text(json.dumps({"total": total, "weeks": [sum(w) for w in weeks]}) + "\n",
                      encoding="utf-8", newline="\n")
    for theme in THEMES:
        path = ASSETS / f"activity-{theme}.svg"
        path.write_text(render(theme, total, weeks), encoding="utf-8", newline="\n")
    print(f"{total} contributions, {len(weeks)} weeks")


if __name__ == "__main__":
    main()
