"""Self-generated GitHub stats + top languages cards (dark/light), no third-party card service.

Env: GH_TOKEN (GITHUB_TOKEN or a PAT with read:user + repo for private counts), GH_USER, OUT_DIR.
"""
import datetime as dt
import json
import os
import urllib.request

USER = os.environ.get("GH_USER", "SadnesssOfficall")
TOKEN = os.environ["GH_TOKEN"]
OUT = os.environ.get("OUT_DIR", "dist")
os.makedirs(OUT, exist_ok=True)

SERIF = "'Cormorant Garamond','Didot','Bodoni 72',Georgia,'Times New Roman',serif"
SANS = "'Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif"
REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"
THEMES = {
    "dark": dict(panel="#11130f", panel2="#171a14", border="#262a22", text="#e4ddcc", muted="#8f8a7e",
                 amber="#f5c27a", bars=["#f5c27a", "#7fae5f", "#4f8048", "#c9903e", "#2f5a31", "#8f8a7e"]),
    "light": dict(panel="#fbf8f2", panel2="#efe9dc", border="#d8cfbd", text="#1c1e19", muted="#6d675a",
                  amber="#b07a2a", bars=["#b07a2a", "#58864f", "#3f6b3c", "#c9903e", "#7a9a6a", "#6d675a"]),
}

Q = """
query($login:String!){
  user(login:$login){
    createdAt
    followers{totalCount}
    pullRequests{totalCount}
    issues{totalCount}
    contributionsCollection{
      totalCommitContributions
      restrictedContributionsCount
      contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } }
    }
    repositories(first:100, ownerAffiliations:OWNER, isFork:false, orderBy:{field:PUSHED_AT,direction:DESC}){
      totalCount
      nodes{ stargazerCount languages(first:10, orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name } } } }
    }
  }
}"""


def gql():
    req = urllib.request.Request("https://api.github.com/graphql",
                                 data=json.dumps({"query": Q, "variables": {"login": USER}}).encode(),
                                 headers={"Authorization": f"bearer {TOKEN}", "User-Agent": "profile-stats"})
    data = json.load(urllib.request.urlopen(req, timeout=60))
    if "errors" in data:
        raise SystemExit(data["errors"])
    return data["data"]["user"]


def streaks(days):
    days = sorted(days, key=lambda d: d["date"])
    longest = cur = 0
    for d in days:
        cur = cur + 1 if d["contributionCount"] > 0 else 0
        longest = max(longest, cur)
    # current streak: today may still be empty, so allow it
    current = 0
    for i, d in enumerate(reversed(days)):
        if d["contributionCount"] > 0:
            current += 1
        elif i == 0:
            continue
        else:
            break
    return current, longest


def fmt(n):
    return f"{n/1000:.1f}k" if n >= 10000 else f"{n:,}".replace(",", ".")


def stats_svg(theme, u):
    t = THEMES[theme]
    cc = u["contributionsCollection"]
    days = [d for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    cur, longest = streaks(days)
    stars = sum(r["stargazerCount"] for r in u["repositories"]["nodes"])
    items = [
        ("CONTRIBUTIONS", fmt(cc["contributionCalendar"]["totalContributions"]), "last 12 months"),
        ("COMMITS", fmt(cc["totalCommitContributions"] + cc["restrictedContributionsCount"]), "incl. private"),
        ("ACTIVE DAYS", str(sum(1 for d in days if d["contributionCount"] > 0)), f"longest streak {longest}d"),
        ("REPOSITORIES", fmt(u["repositories"]["totalCount"]), f"{stars} stars"),
        ("PULL REQUESTS", fmt(u["pullRequests"]["totalCount"]), "all time"),
        ("FOLLOWERS", fmt(u["followers"]["totalCount"]), "on GitHub"),
    ]
    # sparkline of the last 26 weeks
    weeks = cc["contributionCalendar"]["weeks"][-26:]
    vals = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
    mx = max(vals) or 1
    W, H = 440, 300
    pts = " ".join(f"{28 + i * (384 / max(1, len(vals) - 1)):.1f},{272 - v / mx * 44:.1f}" for i, v in enumerate(vals))
    css = ("@keyframes in{0%{opacity:0;transform:translateY(6px)}100%{opacity:1;transform:none}}"
           "@keyframes draw{0%{stroke-dashoffset:800}100%{stroke-dashoffset:0}}"
           "@keyframes pulse{0%,100%{opacity:.35}50%{opacity:1}}"
           ".c{animation:in .8s ease-out both}.ln{stroke-dasharray:800;animation:draw 2.4s .4s ease-out both}.pl{animation:pulse 2.4s infinite}")
    cells = []
    for i, (k, v, s) in enumerate(items):
        x = 28 + (i % 3) * 136
        y = 56 + (i // 3) * 78
        cells.append(f'<g class="c" style="animation-delay:{i * .1:.1f}s">'
                     f'<text x="{x}" y="{y}" font-family="{SANS}" font-size="9.5" letter-spacing="2" fill="{t["muted"]}">{k}</text>'
                     f'<text x="{x}" y="{y + 32}" font-family="{SERIF}" font-size="30" fill="{t["text"]}">{v}</text>'
                     f'<text x="{x}" y="{y + 50}" font-family="{SANS}" font-size="10.5" fill="{t["amber"]}">{s}</text></g>')
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="GitHub stats">'
           f'<style>{css}{REDUCED}</style>'
           f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="{t["panel"]}" stroke="{t["border"]}"/>'
           f'<circle class="pl" cx="32" cy="27" r="3" fill="{t["amber"]}"/>'
           f'<text x="42" y="31" font-family="{SANS}" font-size="10.5" letter-spacing="3" fill="{t["text"]}">ACTIVITY</text>'
           f'<text x="{W-28}" y="31" text-anchor="end" font-family="{SANS}" font-size="9.5" fill="{t["muted"]}">updated {now}</text>'
           f'{"".join(cells)}'
           f'<path d="M28,272 L412,272" stroke="{t["border"]}"/>'
           f'<polyline class="ln" points="{pts}" fill="none" stroke="{t["amber"]}" stroke-width="1.6" stroke-linejoin="round"/>'
           f'</svg>')
    open(os.path.join(OUT, f"stats-{theme}.svg"), "w", encoding="utf-8").write(svg)


def langs_svg(theme, u):
    t = THEMES[theme]
    agg = {}
    for r in u["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            agg[e["node"]["name"]] = agg.get(e["node"]["name"], 0) + e["size"]
    top = sorted(agg.items(), key=lambda kv: -kv[1])[:6]
    total = sum(v for _, v in top) or 1
    W, H = 440, 300
    css = ("@keyframes grow{0%{transform:scaleX(0)}100%{transform:scaleX(1)}}"
           "@keyframes in{0%{opacity:0}100%{opacity:1}}"
           ".g{transform-box:fill-box;transform-origin:0 50%;animation:grow 1.4s ease-out both}.c{animation:in .8s ease-out both}")
    bar, x = [], 28.0
    rows = []
    for i, (name, v) in enumerate(top):
        w = 384 * v / total
        col = t["bars"][i % len(t["bars"])]
        bar.append(f'<rect class="g" style="animation-delay:{i * .12:.2f}s" x="{x:.1f}" y="58" width="{max(w - 2, 1):.1f}" height="8" rx="4" fill="{col}"/>')
        x += w
        rx = 28 + (i % 2) * 200
        ry = 108 + (i // 2) * 58
        rows.append(f'<g class="c" style="animation-delay:{.3 + i * .1:.1f}s">'
                    f'<circle cx="{rx + 4}" cy="{ry - 4}" r="4" fill="{col}"/>'
                    f'<text x="{rx + 16}" y="{ry}" font-family="{SANS}" font-size="13" fill="{t["text"]}">{name}</text>'
                    f'<text x="{rx + 16}" y="{ry + 22}" font-family="{SERIF}" font-size="20" fill="{t["muted"]}">{v / total * 100:.1f}%</text></g>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Top languages">'
           f'<style>{css}{REDUCED}</style>'
           f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="{t["panel"]}" stroke="{t["border"]}"/>'
           f'<text x="28" y="31" font-family="{SANS}" font-size="10.5" letter-spacing="3" fill="{t["text"]}">LANGUAGES</text>'
           f'<text x="{W-28}" y="31" text-anchor="end" font-family="{SANS}" font-size="9.5" fill="{t["muted"]}">by code size, own repos</text>'
           f'<rect x="28" y="58" width="384" height="8" rx="4" fill="{t["panel2"]}"/>{"".join(bar)}{"".join(rows)}</svg>')
    open(os.path.join(OUT, f"langs-{theme}.svg"), "w", encoding="utf-8").write(svg)


if __name__ == "__main__":
    u = gql()
    for th in THEMES:
        stats_svg(th, u)
        langs_svg(th, u)
    print("stats ok")
