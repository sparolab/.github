"""Regenerate profile/README.md from profile/projects.json, ordering each column by GitHub stars."""
import json, os, urllib.request
from pathlib import Path

ORG = "sparolab"
ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "profile/projects.json").read_text())
BADGE = "https://img.shields.io/github/stars/{org}/{repo}?style=flat-square&label=%E2%AD%90&color=1f6feb"


def stars(repo):
    req = urllib.request.Request(f"https://api.github.com/repos/{ORG}/{repo}")
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    with urllib.request.urlopen(req) as r:
        return json.load(r)["stargazers_count"]


def item(p):
    venue = f" <sub>{p['venue']}</sub>" if p.get("venue") else ""
    return (f'<a href="https://github.com/{ORG}/{p["repo"]}"><b>{p.get("label", p["repo"])}</b></a><br>'
            f'<img src="{BADGE.format(org=ORG, repo=p["repo"])}" height="16">{venue}')


top, sub, cells = [], [], []
for sec in CFG["sections"]:
    width = 0
    for g in sec["groups"]:
        ps = sorted(g["projects"], key=lambda p: -stars(p["repo"]))
        n = g.get("split", 1)
        per = -(-len(ps) // n)
        for k in range(n):
            cells.append('<td valign="top">' + "<br>".join(item(p) for p in ps[k * per:(k + 1) * per]) + "</td>")
        sub.append(f'<th colspan="{n}">{g["title"]}</th>' if n > 1 else f"<th>{g['title']}</th>")
        width += n
    top.append(f'<th colspan="{width}">{sec["title"]}</th>')

readme = f"""<p align="center"><img src="owl_wave.webp" width="88" alt="SPARO owl waving"></p>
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
