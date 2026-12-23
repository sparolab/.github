"""Regenerate profile/README.md from profile/projects.json.

Each column is ordered by GitHub stars. Every project gets a small SVG (star pill + venue)
in profile/badges/, styled like hogyun2.github.io, in a light and a dark version.
"""
import json, os, urllib.request
from html import escape
from pathlib import Path

ORG = "sparolab"
ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "profile/projects.json").read_text())
BADGES = ROOT / "profile/badges"
THEMES = {  # same palette as hogyun2.github.io (light / dark)
    "light": dict(bg="#f8fafc", border="#e2e8f0", text="#6b7280"),
    "dark": dict(bg="#111827", border="#374151", text="#d1d5db"),
}
STAR = "#f59e0b"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"


def stars(repo):
    req = urllib.request.Request(f"https://api.github.com/repos/{ORG}/{repo}")
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    with urllib.request.urlopen(req) as r:
        return json.load(r)["stargazers_count"]


def text_width(s, size):
    w = 0.0
    for ch in s:
        if ord(ch) > 0x2000:
            w += 1.25          # emoji
        elif ch in "il.,'|:;!":
            w += 0.30
        elif ch in "MWmw":
            w += 0.85
        elif ch.isupper() or ch.isdigit():
            w += 0.64
        else:
            w += 0.54
    return w * size


def star_path(cx, cy, r):
    import math
    pts = []
    for k in range(10):
        rad = r if k % 2 == 0 else r * 0.45
        a = -math.pi / 2 + k * math.pi / 5
        pts.append(f"{cx + rad * math.cos(a):.2f},{cy + rad * math.sin(a):.2f}")
    return "M" + " L".join(pts) + " Z"


def badge(n, venue, t):
    count = f"{n / 1000:.1f}k" if n >= 1000 else str(n)
    h, fs = 20, 11
    pill_w = 6 + 10 + 4 + text_width(count, fs) + 7
    vx = pill_w + 6
    w = vx + (text_width(venue, fs) if venue else 0) + 2
    venue_el = (f'<text x="{vx:.1f}" y="14" font-size="{fs}" fill="{t["text"]}">{escape(venue)}</text>'
                if venue else "")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h}" viewBox="0 0 {w:.0f} {h}" '
            f'font-family="{FONT}" font-weight="600">'
            f'<rect x="0.5" y="1.5" width="{pill_w - 1:.1f}" height="17" rx="8.5" fill="{t["bg"]}" stroke="{t["border"]}"/>'
            f'<path d="{star_path(11, 10, 5)}" fill="{STAR}"/>'
            f'<text x="20" y="14" font-size="{fs}" fill="{t["text"]}">{count}</text>'
            f"{venue_el}</svg>\n")


def item(p, n):
    repo = p["repo"]
    for name, t in THEMES.items():
        (BADGES / f"{repo}-{name}.svg").write_text(badge(n, p.get("venue", ""), t))
    url = f"https://github.com/{ORG}/{repo}"
    pic = (f'<picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/sparolab/.github/main/profile/badges/{repo}-dark.svg">'
           f'<img src="https://raw.githubusercontent.com/sparolab/.github/main/profile/badges/{repo}-light.svg" alt="{n} stars"></picture>')
    return f'<a href="{url}"><b>{p.get("label", repo)}</b></a><br><a href="{url}">{pic}</a>'


BADGES.mkdir(exist_ok=True)
for old in BADGES.glob("*.svg"):
    old.unlink()

top, sub, cells = [], [], []
for sec in CFG["sections"]:
    width = 0
    for g in sec["groups"]:
        ps = [(p, stars(p["repo"])) for p in g["projects"]]
        ps.sort(key=lambda x: -x[1])
        n = g.get("split", 1)
        per = -(-len(ps) // n)
        for k in range(n):
            cells.append('<td valign="top">' + "<br>".join(item(p, s) for p, s in ps[k * per:(k + 1) * per]) + "</td>")
        sub.append(f'<th colspan="{n}">{g["title"]}</th>' if n > 1 else f"<th>{g['title']}</th>")
        width += n
    top.append(f'<th colspan="{width}">{sec["title"]}</th>')

readme = f"""<p align="center"><img src="https://raw.githubusercontent.com/sparolab/.github/main/profile/owl_wave.webp" width="88" alt="SPARO owl waving"></p>
<h2 align="center">SPARO Lab · Spatial AI & Robotics</h2>
<p align="center">Robots that <b>understand space</b> 🧠 and <b>act together</b> 🤖 anywhere in the real world.<br>
<a href="https://sparolab.github.io">🏠 Homepage</a> · <a href="https://sparolab.github.io/publications/">📄 Publications</a> · <a href="https://www.youtube.com/@sparolab/featured">▶️ YouTube</a> · <a href="https://sparolab.github.io/prospective-students/">🙋 Join us</a></p>

<table align="center">
<tr>{"".join(top)}</tr>
<tr>{"".join(sub)}</tr>
<tr>{"".join(cells)}</tr>
</table>

<p align="center"><sub>All open source 🦉 · SPARO Lab, Inha University</sub></p>
"""
(ROOT / "profile/README.md").write_text(readme)
