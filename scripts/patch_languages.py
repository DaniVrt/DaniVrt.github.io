#!/usr/bin/env python3
"""Replace the language donut in the github-profile-3d-contrib SVGs with a real
language breakdown.

Why: the action's own donut counts commits per repository *primary language*, and
every commit in a repo GitHub can't classify goes into one grey "other" slice.
This script instead adds up the bytes of code per language across all of your own
repositories (non-forks) and redraws the donut and legend in the same place and style.

Run it AFTER the action has generated the SVGs and BEFORE the commit step:

    GITHUB_TOKEN=<token> USERNAME=<you> python3 scripts/patch_languages.py

With a classic token that has the `repo` scope, private repositories are counted
too (only language names and percentages end up in the image, never repo names).
Without one, it falls back to your public repositories.

Test without network:  python3 patch_languages.py --fixture langs.json
(where langs.json looks like {"JavaScript": 52000, "HTML": 30000}).
"""
import glob
import json
import math
import os
import sys
import urllib.error
import urllib.request
from xml.sax.saxutils import escape

API = "https://api.github.com"
SVG_GLOB = "profile-3d-contrib/*.svg"
MAX_LANGS = 6            # languages named in the chart
MIN_OTHER_SHARE = 0.05   # only show an "Other" slice if the leftovers are at least this big

START = '<g transform="translate(40, 520)">'            # where the action puts the donut group
END = '<g><text style="font-size: 32px; font-weight: bold;"'  # the stats row that follows it

# GitHub's usual language colours (fallback: a colour derived from the name).
COLORS = {
    "HTML": "#e34c26", "CSS": "#563d7c", "SCSS": "#c6538c", "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6", "Python": "#3572A5", "Java": "#b07219", "Kotlin": "#A97BFF",
    "C": "#555555", "C++": "#f34b7d", "C#": "#178600", "Go": "#00ADD8", "Rust": "#dea584",
    "PHP": "#4F5D95", "Ruby": "#701516", "Shell": "#89e051", "PLpgSQL": "#336790",
    "SQL": "#e38c00", "Vue": "#41b883", "Svelte": "#ff3e00", "Lua": "#000080",
    "Nix": "#7e7eff", "Dockerfile": "#384d54", "Makefile": "#427819",
    "Jupyter Notebook": "#DA5B0B", "Batchfile": "#C1F12E", "PowerShell": "#012456",
    "Dart": "#00B4AB", "Swift": "#F05138", "Other": "#6b7a89",
}


def color_for(name):
    if name in COLORS:
        return COLORS[name]
    h = sum(ord(c) * (i + 7) for i, c in enumerate(name)) % 360
    return f"hsl({h},60%,55%)"


# --------------------------------------------------------------------------- data
def api(path, token):
    req = urllib.request.Request(API + path, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "profile-language-card",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def list_repos(token, user):
    for base in (f"/user/repos?affiliation=owner&visibility=all&per_page=100",
                 f"/users/{user}/repos?type=owner&per_page=100"):
        repos, page = [], 1
        try:
            while True:
                batch = api(f"{base}&page={page}", token)
                repos += batch
                if len(batch) < 100:
                    return repos
                page += 1
        except urllib.error.HTTPError as e:   # e.g. 403 for the built-in Actions token
            print(f"  note: {base.split('?')[0]} -> HTTP {e.code}, trying the next endpoint")
    return []


def fetch_languages(token, user):
    totals = {}
    repos = [r for r in list_repos(token, user) if not r.get("fork")]
    print(f"  counting languages in {len(repos)} repositories")
    for r in repos:
        try:
            for lang, n in api(f"/repos/{r['full_name']}/languages", token).items():
                totals[lang] = totals.get(lang, 0) + n
        except urllib.error.HTTPError as e:
            print(f"  skipped {r['name']}: HTTP {e.code}")
    return totals


def prepare(totals):
    totals = {k: v for k, v in totals.items() if v > 0}
    total = sum(totals.values())
    if not total:
        return []
    items = sorted(totals.items(), key=lambda kv: -kv[1])
    top, rest = items[:MAX_LANGS], sum(v for _, v in items[MAX_LANGS:])
    if rest / total >= MIN_OTHER_SHARE:
        top.append(("Other", rest))
    s = sum(v for _, v in top)
    return [(name, v / s) for name, v in top]


# --------------------------------------------------------------------------- drawing
def arc(a0, a1, R=117, r=65):
    a1 = min(a1, a0 + 2 * math.pi - 1e-4)          # a full circle can't be one arc
    pt = lambda rad, a: (rad * math.sin(a), -rad * math.cos(a))
    large = 1 if a1 - a0 > math.pi else 0
    (ox0, oy0), (ox1, oy1) = pt(R, a0), pt(R, a1)
    (ix1, iy1), (ix0, iy0) = pt(r, a1), pt(r, a0)
    return (f"M{ox0:.3f},{oy0:.3f}A{R},{R},0,{large},1,{ox1:.3f},{oy1:.3f}"
            f"L{ix1:.3f},{iy1:.3f}A{r},{r},0,{large},0,{ix0:.3f},{iy0:.3f}Z")


FADE = ('<animate attributeName="fill-opacity" values="0;0.2;0.4;0.6;0.8;1;1" '
        'dur="3s" repeatCount="1"></animate>')


def build_group(slices, text_fill, stroke):
    row, box = 32.5, 21.666666666666668
    top = 130 - len(slices) * row / 2
    legend, paths, angle = [], [], 0.0
    for i, (name, share) in enumerate(slices):
        c = color_for(name)
        y = top + i * row + (row - box) / 2
        label = escape(f"{name} {share * 100:.0f}%")
        legend.append(
            f'<rect x="0" y="{y:.2f}" width="{box:.2f}" height="{box:.2f}" fill="{c}" '
            f'stroke="{stroke}" stroke-width="1px">{FADE}</rect>'
            f'<text dominant-baseline="middle" x="26" y="{y + box / 2:.2f}" fill="{text_fill}" '
            f'font-size="{box:.2f}px">{label}{FADE}</text>'
        )
        sweep = share * 2 * math.pi
        paths.append(
            f'<path d="{arc(angle, angle + sweep)}" style="fill: {c};" stroke="{stroke}" '
            f'stroke-width="2px"><title>{label}</title>{FADE}</path>'
        )
        angle += sweep
    return (f'{START}<g transform="translate(273, 0)">{"".join(legend)}</g>'
            f'<g transform="translate(130, 130)">{"".join(paths)}</g></g>')


def style_of(old):
    """Reuse the text colour and outline colour the action used for this theme."""
    import re
    t = re.search(r'fill="([^"]+)" font-size="21', old)
    s = re.search(r'stroke="([^"]+)" stroke-width="2px"', old)
    return (t.group(1) if t else "#eeeeff"), (s.group(1) if s else "#00000f")


def patch_file(path, slices):
    svg = open(path, encoding="utf-8").read()
    a = svg.find(START)
    b = svg.find(END, a) if a >= 0 else -1
    if a < 0 or b < 0:
        print(f"  {path}: donut not found, left unchanged")
        return False
    text_fill, stroke = style_of(svg[a:b])
    open(path, "w", encoding="utf-8").write(svg[:a] + build_group(slices, text_fill, stroke) + svg[b:])
    print(f"  {path}: patched")
    return True


def main():
    if "--fixture" in sys.argv:
        totals = json.load(open(sys.argv[sys.argv.index("--fixture") + 1]))
    else:
        token, user = os.environ.get("GITHUB_TOKEN"), os.environ.get("USERNAME")
        if not token or not user:
            print("GITHUB_TOKEN and USERNAME must be set; leaving the SVGs unchanged.")
            return
        totals = fetch_languages(token, user)
    slices = prepare(totals)
    if not slices:
        print("No language data found; leaving the SVGs unchanged.")
        return
    print("Languages:", ", ".join(f"{n} {s * 100:.0f}%" for n, s in slices))
    files = sorted(glob.glob(SVG_GLOB))
    if not files:
        print(f"No files match {SVG_GLOB}; run this from the repository root.")
    for f in files:
        patch_file(f, slices)


if __name__ == "__main__":
    main()
