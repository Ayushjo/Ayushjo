#!/usr/bin/env python3
"""Generate the profile README cards in the freedisk.space look (light + dark)."""
import base64, os, sys
from html import escape as esc

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

SERIF = base64.b64encode(open(os.path.join(HERE, "InstrumentSerif-Italic.woff2"), "rb").read()).decode()
ICON = base64.b64encode(open(os.path.join(HERE, "icon160.png"), "rb").read()).decode()

THEMES = {
    "light": dict(bg="#f8f7f4", card="#ffffff", ink="#252b31", muted="#66717e", faint="#8a929c",
                  line="#e1e2e5", violet="#7966da", vsoft="#ede9fa", vtext="#6554c0",
                  blob1="#f3c6da", blob2="#d9d0fb", btn="#252b31", btntext="#ffffff", chip="#ffffff",
                  chipline="#d9dbe0", shadow="0.06", pilltext="#ffffff"),
    "dark": dict(bg="#12151b", card="#171b22", ink="#eceef1", muted="#a1a9b3", faint="#7d8691",
                 line="#2a3039", violet="#a597ff", vsoft="#2a2546", vtext="#c3b9ff",
                 blob1="#5a2f47", blob2="#3a3168", btn="#eceef1", btntext="#171b22", chip="#1d222a",
                 chipline="#353c46", shadow="0.0", pilltext="#14121f"),
}

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Helvetica Neue',Arial,sans-serif"
MONO = "ui-monospace,'SF Mono',SFMono-Regular,Menlo,Consolas,monospace"


def svg(w, h, t, body, serif=False, title=""):
    font = (f"@font-face{{font-family:'IS';src:url(data:font/woff2;base64,{SERIF}) format('woff2');"
            f"font-style:italic;font-weight:400}}") if serif else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">
<style>{font}
text{{font-family:{SANS};fill:{t['ink']}}}
.k{{font-size:12px;font-weight:750;letter-spacing:.15em;fill:{t['vtext']}}}
.m{{fill:{t['muted']}}}
.f{{fill:{t['faint']}}}
.v{{fill:{t['violet']}}}
.s{{font-family:'IS',Georgia,serif;font-style:italic;font-weight:400;fill:{t['violet']}}}
.mono{{font-family:{MONO}}}
</style>
{body}
</svg>
"""


def card(w, h, t, r=24, blobs=False, gid="g"):
    out = []
    if blobs:
        out.append(f"""<defs>
<radialGradient id="{gid}a" cx="1" cy="0" r="0.75"><stop offset="0" stop-color="{t['blob2']}" stop-opacity=".95"/><stop offset="1" stop-color="{t['blob2']}" stop-opacity="0"/></radialGradient>
<radialGradient id="{gid}b" cx="0.62" cy="0" r="0.5"><stop offset="0" stop-color="{t['blob1']}" stop-opacity=".8"/><stop offset="1" stop-color="{t['blob1']}" stop-opacity="0"/></radialGradient>
<clipPath id="{gid}c"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r}"/></clipPath>
</defs>""")
    out.append(f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r}" fill="{t["bg"] if blobs else t["card"]}" stroke="{t["line"]}"/>')
    if blobs:
        out.append(f'<g clip-path="url(#{gid}c)"><rect width="{w}" height="{h}" fill="url(#{gid}a)"/><rect width="{w}" height="{h}" fill="url(#{gid}b)"/></g>')
    return "\n".join(out)


def pill(x, y, label, t, filled=False, size=15, pad=18, h=40, cw=8.6):
    w = int(len(label) * cw + pad * 2)
    fill = t["violet"] if filled else t["chip"]
    stroke = t["violet"] if filled else t["chipline"]
    color = t["pilltext"] if filled else t["ink"]
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}" fill="{fill}" stroke="{stroke}"/>'
            f'<text x="{x + w/2}" y="{y + h/2 + size*0.36:.1f}" text-anchor="middle" font-size="{size}" font-weight="600" style="fill:{color}">{esc(label)}</text>'), w


def write(name, theme, content):
    with open(os.path.join(OUT, f"{name}-{theme}.svg"), "w") as fh:
        fh.write(content)


for name, t in THEMES.items():
    # ---------- hero ----------
    W, H = 1000, 430
    b = [card(W, H, t, r=28, blobs=True, gid="h")]
    b.append(f'<circle cx="62" cy="70" r="4.5" fill="{t["violet"]}"/>')
    b.append('<text x="76" y="74.5" class="k">AYUSH SINGH · SYSTEMS ENGINEER</text>')
    b.append('<text x="56" y="160" font-size="64" font-weight="740" letter-spacing="-3.4">I build software</text>')
    b.append('<text x="56" y="232" font-size="64" font-weight="740" letter-spacing="-3.4">that makes <tspan class="s" font-size="72" letter-spacing="-1.2">sense.</tspan></text>')
    b.append('<text x="57" y="285" font-size="19" class="m">Systems engineer from Naya Raipur, India. I make freedisk.space,</text>')
    b.append('<text x="57" y="312" font-size="19" class="m">fix things in FreeCAD, and like Rust, TypeScript and AI agents.</text>')
    x = 56
    for i, lab in enumerate(["Open source", "Rust", "TypeScript", "AI agents"]):
        p, w = pill(x, 350, lab, t, filled=(i == 0))
        b.append(p); x += w + 10
    # now-building mini card (top right)
    cx, cy, cw_, ch = 700, 52, 250, 92
    b.append(f'<rect x="{cx}" y="{cy}" width="{cw_}" height="{ch}" rx="18" fill="{t["card"]}" stroke="{t["line"]}" fill-opacity=".92"/>')
    b.append(f'<image x="{cx+14}" y="{cy+14}" width="64" height="64" href="data:image/png;base64,{ICON}" xlink:href="data:image/png;base64,{ICON}"/>')
    b.append(f'<text x="{cx+92}" y="{cy+36}" font-size="11" font-weight="750" letter-spacing="1.6" class="f">NOW BUILDING</text>')
    b.append(f'<text x="{cx+92}" y="{cy+60}" font-size="19" font-weight="740" letter-spacing="-.5">freedisk<tspan class="v">.space</tspan></text>')
    b.append(f'<text x="{cx+92}" y="{cy+79}" font-size="12.5" class="m">Mac &amp; Windows · free</text>')
    write("hero", name, svg(W, H, t, "\n".join(b), serif=True, title="Ayush Singh, systems engineer. I build software that makes sense."))

    # ---------- buttons ----------
    for key, label, primary in [("portfolio", "Portfolio", True), ("resume", "Résumé", False),
                                ("linkedin", "LinkedIn", False), ("x", "X  @_wickyjohn", False), ("email", "Email", False)]:
        BW, BH = 190, 54
        fill = t["btn"] if primary else t["card"]
        stroke = t["btn"] if primary else t["chipline"]
        color = t["btntext"] if primary else t["ink"]
        body = (f'<rect x="1" y="1" width="{BW-2}" height="{BH-2}" rx="12" fill="{fill}" stroke="{stroke}"/>'
                f'<text x="{BW/2}" y="{BH/2+5.5}" text-anchor="middle" font-size="15.5" font-weight="700" style="fill:{color}">{esc(label)}  ↗</text>')
        write(f"btn-{key}", name, svg(BW, BH, t, body, title=label))

    # ---------- freedisk ----------
    W, H = 1000, 330
    b = [card(W, H, t, r=24, blobs=True, gid="f")]
    b.append('<text x="48" y="62" class="k">01 — NOW BUILDING</text>')
    b.append(f'<image x="48" y="92" width="96" height="96" href="data:image/png;base64,{ICON}" xlink:href="data:image/png;base64,{ICON}"/>')
    b.append('<text x="168" y="134" font-size="44" font-weight="740" letter-spacing="-2.2">freedisk<tspan class="v">.space</tspan></text>')
    b.append('<text x="169" y="166" font-size="17" class="m">A free, open-source disk space analyzer for Mac and Windows. See what</text>')
    b.append('<text x="169" y="190" font-size="17" class="m">fills your disk and review every removal before it goes to the Trash.</text>')
    b.append(f'<line x1="48" y1="226" x2="952" y2="226" stroke="{t["line"]}"/>')
    cols = [("1.79M files", "scanned in 7.3 seconds"), ("Mac + Windows", "SwiftUI and WPF, one design"),
            ("Fully offline", "cleanup only moves to the Trash")]
    for i, (big, small) in enumerate(cols):
        x = 48 + i * 301
        if i:
            b.append(f'<line x1="{x-20}" y1="244" x2="{x-20}" y2="306" stroke="{t["line"]}"/>')
        b.append(f'<text x="{x}" y="270" font-size="22" font-weight="740" letter-spacing="-.8">{esc(big)}</text>')
        b.append(f'<text x="{x}" y="294" font-size="14" class="m">{esc(small)}</text>')
    b.append('<text x="952" y="62" text-anchor="end" font-size="13.5" font-weight="700" class="v">github.com/freediskspace  ↗</text>')
    write("freedisk", name, svg(W, H, t, "\n".join(b), title="freedisk.space: free, open-source disk space analyzer for Mac and Windows"))

    # ---------- open source ----------
    prs = [("34222", "TechDraw", "fix crash on undo after removing a cosmetic edge"),
           ("34126", "BIM", "fix crash when Curtain Wall or Truss ends with Enter"),
           ("33954", "CAM", "fix spiral facing leaving material in the center"),
           ("33592", "Sketcher", "keep internal geometry attached when splitting conics"),
           ("33930", "PartDesign", "fix the Motorcycle 420 sprocket roller diameter"),
           ("32618", "Gui", "open the expression dialog on = for string fields")]
    W, H = 1000, 420
    b = [card(W, H, t, r=24)]
    b.append('<text x="48" y="62" class="k">02 — OPEN SOURCE</text>')
    b.append('<text x="48" y="122" font-size="42" font-weight="740" letter-spacing="-2">28 pull requests merged into <tspan class="s" font-size="48" letter-spacing="-.6">FreeCAD.</tspan></text>')
    b.append('<text x="49" y="158" font-size="17" class="m">Crash fixes and sharp edges across Part, BIM, TechDraw, Sketcher, CAM and the Gui.</text>')
    b.append('<text x="49" y="182" font-size="17" class="m">26 more are in review. A few favourites:</text>')
    for i, (num, area, text) in enumerate(prs):
        col, row = i % 2, i // 2
        x, y = 48 + col * 464, 218 + row * 62
        b.append(f'<line x1="{x}" y1="{y}" x2="{x+440}" y2="{y}" stroke="{t["line"]}"/>')
        b.append(f'<text x="{x}" y="{y+26}" font-size="13" font-weight="700" class="mono v">#{num}</text>')
        b.append(f'<text x="{x+66}" y="{y+26}" font-size="14.5" font-weight="700">{esc(area)}</text>')
        b.append(f'<text x="{x}" y="{y+47}" font-size="14" class="m">{esc(text)}</text>')
    b.append('<text x="952" y="62" text-anchor="end" font-size="13.5" font-weight="700" class="v">See all  ↗</text>')
    write("oss", name, svg(W, H, t, "\n".join(b), serif=True, title="28 pull requests merged into FreeCAD"))

    # ---------- projects ----------
    projects = [
        ("strata", "Strata", "Rust", "LSM-tree key-value store with a", "write-ahead log and compaction.", "1.87M writes/s"),
        ("relay", "Relay", "Rust", "Async reverse proxy with load", "balancing, health checks, rate limits.", "~70k req/s, within 1% of nginx"),
        ("pullwright", "Pullwright", "TypeScript", "Hand it a GitHub issue, get back", "a reviewed draft pull request.", "Issue in, reviewed PR out"),
        ("cineprism", "CinePrism", "Full stack", "Movie reviews and a newsletter,", "running in production.", "36k+ active users"),
        ("sahaayak", "Sahaayak", "AWS Bedrock", "Multi-agent AI staff for small", "businesses. I led the team.", "Team lead"),
        ("ztacnn", "zta-cnn", "FPGA · ML", "CIFAR-10 CNN co-designed for the", "ztachip FPGA AI accelerator.", "int8 → uint8 TFLite rewriter"),
    ]
    for key, title, tag, d1, d2, metric in projects:
        W, H = 490, 216
        b = [card(W, H, t, r=22)]
        p, _ = pill(28, 26, tag, t, size=12.5, pad=12, h=28, cw=7.2)
        b.append(p)
        b.append(f'<text x="462" y="46" text-anchor="end" font-size="16" class="f">↗</text>')
        b.append(f'<text x="28" y="98" font-size="30" font-weight="740" letter-spacing="-1.3">{esc(title)}</text>')
        b.append(f'<text x="28" y="128" font-size="15" class="m">{esc(d1)}</text>')
        b.append(f'<text x="28" y="149" font-size="15" class="m">{esc(d2)}</text>')
        b.append(f'<line x1="28" y1="168" x2="462" y2="168" stroke="{t["line"]}"/>')
        b.append(f'<circle cx="34" cy="190" r="4" fill="{t["violet"]}"/>')
        b.append(f'<text x="46" y="195" font-size="14.5" font-weight="700">{esc(metric)}</text>')
        write(f"proj-{key}", name, svg(W, H, t, "\n".join(b), title=f"{title}: {d1} {d2} {metric}"))

    # projects heading
    W, H = 1000, 96
    b = ['<text x="4" y="40" class="k">03 — SELECTED WORK</text>',
         '<text x="2" y="84" font-size="36" font-weight="740" letter-spacing="-1.6">Things I built and <tspan class="s" font-size="42" letter-spacing="-.4">shipped.</tspan></text>']
    write("head-work", name, svg(W, H, t, "\n".join(b), serif=True, title="Selected work: things I built and shipped"))

    # ---------- about ----------
    W, H = 1000, 400
    b = [card(W, H, t, r=24)]
    b.append('<text x="48" y="62" class="k">04 — ABOUT</text>')
    rows = [("Now", "SDE intern at Amrevx, on TRADElogs"),
            ("Before", "SDE intern at VedaAI"),
            ("Studying", "B.Tech ECE at IIIT Naya Raipur, class of 2028"),
            ("Also", "Head of the DevOps Club")]
    for i, (k, v) in enumerate(rows):
        y = 100 + i * 46
        b.append(f'<line x1="48" y1="{y-20}" x2="540" y2="{y-20}" stroke="{t["line"]}"/>' if i else "")
        b.append(f'<text x="48" y="{y+4}" font-size="13" font-weight="750" letter-spacing="1.2" class="f">{k.upper()}</text>')
        b.append(f'<text x="150" y="{y+4}" font-size="16.5">{esc(v)}</text>')
    stats = [("36k+", "users served"), ("60%", "off an AWS bill"), ("<100 ms", "API response times")]
    for i, (big, small) in enumerate(stats):
        x = 600 + (i % 2) * 180
        y = 104 if i < 2 else 196
        b.append(f'<text x="{x}" y="{y}" font-size="34" font-weight="740" letter-spacing="-1.4" class="v">{esc(big)}</text>')
        b.append(f'<text x="{x}" y="{y+26}" font-size="14.5" class="m">{esc(small)}</text>')
    b.append(f'<line x1="48" y1="292" x2="952" y2="292" stroke="{t["line"]}"/>')
    x, y = 48, 316
    for lab in ["Rust", "TypeScript", "Python", "Go", "C++", "Node.js", "FastAPI", "Next.js",
                "PostgreSQL", "Redis", "Docker", "AWS", "LangChain", "Claude Code"]:
        p, w = pill(x, y, lab, t, size=13, pad=12, h=30, cw=7.6)
        if x + w > 952:
            x, y = 48, y + 40
            p, w = pill(x, y, lab, t, size=13, pad=12, h=30, cw=7.6)
        b.append(p); x += w + 8
    write("about", name, svg(W, H, t, "\n".join(b), title="About: SDE intern at Amrevx; B.Tech ECE at IIIT Naya Raipur; Rust, TypeScript, Python, Go"))

    # ---------- footer ----------
    W, H = 1000, 120
    b = ['<text x="500" y="62" text-anchor="middle" font-size="40" class="s">Thanks for stopping by.</text>',
         '<text x="500" y="96" text-anchor="middle" font-size="15" class="m">Say hi on X or by email.</text>']
    write("footer", name, svg(W, H, t, "\n".join(b), serif=True, title="Thanks for stopping by."))

print("ok")
