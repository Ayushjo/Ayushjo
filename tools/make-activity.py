#!/usr/bin/env python3
"""Contribution graph card in the freedisk.space look (light + dark).

Usage: GITHUB_TOKEN=... python3 tools/make-activity.py cards [username]
Run daily by .github/workflows/activity.yml.
"""
import datetime as dt
import json
import os
import sys
import urllib.request
from html import escape as esc

OUT = sys.argv[1] if len(sys.argv) > 1 else "cards"
USER = sys.argv[2] if len(sys.argv) > 2 else os.environ.get("GITHUB_REPOSITORY_OWNER", "Ayushjo")
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
HERE = os.path.dirname(os.path.abspath(__file__))

QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""

req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
    headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json", "User-Agent": "profile-cards"},
)
cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks = cal["weeks"]
days = [d for w in weeks for d in w["contributionDays"]]
total = cal["totalContributions"]

# streaks (today with nothing yet doesn't break the current streak)
counts = [d["contributionCount"] for d in days]
longest = run = 0
for c in counts:
    run = run + 1 if c else 0
    longest = max(longest, run)
current = 0
i = len(counts) - 1
if counts and counts[i] == 0:
    i -= 1
while i >= 0 and counts[i]:
    current += 1
    i -= 1
best = max(days, key=lambda d: d["contributionCount"])
active = sum(1 for c in counts if c)

THEMES = {
    "light": dict(card="#ffffff", ink="#252b31", muted="#66717e", faint="#8a929c", line="#e1e2e5",
                  vtext="#6554c0", violet="#7966da",
                  levels=["#efeee9", "#e1dafb", "#bfb1f4", "#9884e8", "#6f5bd2"]),
    "dark": dict(card="#171b22", ink="#eceef1", muted="#a1a9b3", faint="#7d8691", line="#2a3039",
                 vtext="#c3b9ff", violet="#a597ff",
                 levels=["#222831", "#342d5c", "#4f43a0", "#7a6ad8", "#b1a6ff"]),
}
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Helvetica Neue',Arial,sans-serif"

import base64
SERIF = base64.b64encode(open(os.path.join(HERE, "InstrumentSerif-Italic.woff2"), "rb").read()).decode()

W, H = 1000, 400
GX, GY, STEP, CELL = 48, 178, 17, 13


def fmt(n):
    return f"{n:,}"


for name, t in THEMES.items():
    b = [f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="24" fill="{t["card"]}" stroke="{t["line"]}"/>',
         '<text x="48" y="62" class="k">05 — ACTIVITY</text>',
         f'<text x="48" y="118" font-size="40" font-weight="740" letter-spacing="-1.9">{fmt(total)} contributions in the <tspan class="s" font-size="46" letter-spacing="-.5">last year.</tspan></text>']
    # month labels
    last_month = None
    for wi, w in enumerate(weeks):
        d0 = dt.date.fromisoformat(w["contributionDays"][0]["date"])
        if d0.month != last_month and d0.day <= 7 and wi < len(weeks) - 2:
            b.append(f'<text x="{GX + wi*STEP}" y="{GY-10}" font-size="11.5" class="f">{d0.strftime("%b")}</text>')
            last_month = d0.month
        elif last_month is None:
            last_month = d0.month
    # cells
    for wi, w in enumerate(weeks):
        for d in w["contributionDays"]:
            wd = (dt.date.fromisoformat(d["date"]).weekday() + 1) % 7  # Sunday = 0
            lv = LEVEL.get(d["contributionLevel"], 0)
            b.append(f'<rect x="{GX + wi*STEP}" y="{GY + wd*STEP}" width="{CELL}" height="{CELL}" rx="3.5" fill="{t["levels"][lv]}">'
                     f'<title>{d["contributionCount"]} on {d["date"]}</title></rect>')
    # footer: stats + legend
    fy = GY + 7*STEP + 30
    b.append(f'<line x1="48" y1="{fy-4}" x2="952" y2="{fy-4}" stroke="{t["line"]}"/>')
    stats = [(f"{current} days", "current streak"), (f"{longest} days", "longest streak"),
             (f"{active}", "active days"), (fmt(best["contributionCount"]), "on the busiest day")]
    x = 48
    for big, small in stats:
        b.append(f'<text x="{x}" y="{fy+30}" font-size="19" font-weight="740" letter-spacing="-.6" class="v">{esc(big)}</text>')
        b.append(f'<text x="{x}" y="{fy+50}" font-size="12.5" class="m">{esc(small)}</text>')
        x += 168
    lx = 952 - (5*STEP) - 34
    b.append(f'<text x="{lx-8}" y="{fy+38}" text-anchor="end" font-size="11.5" class="f">Less</text>')
    for i, c in enumerate(t["levels"]):
        b.append(f'<rect x="{lx + i*STEP}" y="{fy+27}" width="{CELL}" height="{CELL}" rx="3.5" fill="{c}"/>')
    b.append(f'<text x="{lx + 5*STEP + 4}" y="{fy+38}" font-size="11.5" class="f">More</text>')
    b.append(f'<text x="952" y="62" text-anchor="end" font-size="12" class="f">updated {dt.date.today().strftime("%-d %b %Y")}</text>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{fmt(total)} GitHub contributions in the last year">
<style>@font-face{{font-family:'IS';src:url(data:font/woff2;base64,{SERIF}) format('woff2');font-style:italic;font-weight:400}}
text{{font-family:{SANS};fill:{t['ink']}}}
.k{{font-size:12px;font-weight:750;letter-spacing:.15em;fill:{t['vtext']}}}
.m{{fill:{t['muted']}}} .f{{fill:{t['faint']}}} .v{{fill:{t['violet']}}}
.s{{font-family:'IS',Georgia,serif;font-style:italic;font-weight:400;fill:{t['violet']}}}
</style>
{chr(10).join(b)}
</svg>
"""
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, f"activity-{name}.svg"), "w") as fh:
        fh.write(svg)
print(f"{total} contributions, streak {current}, longest {longest}")
