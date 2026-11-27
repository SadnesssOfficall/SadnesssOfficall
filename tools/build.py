"""Builds the static animated SVGs in assets/ (hero, dividers, cards, stack).

Run:  python tools/build.py
Everything is self-contained: no external fonts, images or links inside the SVGs
(GitHub serves them through camo as <img>, which blocks external refs and JS).
"""
import base64
import math
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")
os.makedirs(OUT, exist_ok=True)

SERIF = "'Cormorant Garamond','Cormorant','Didot','Bodoni 72',Georgia,'Times New Roman',serif"
SANS = "'Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif"

THEMES = {
    "dark": dict(bg="#0b0c0a", panel="#11130f", panel2="#171a14", border="#262a22",
                 text="#e4ddcc", muted="#8f8a7e", amber="#f5c27a", amber2="#e0a456",
                 leaf="#1e3a20", leaf2="#2f5a31", vein="#4f8048", vine="#3a5a33"),
    "light": dict(bg="#f5f1e8", panel="#fbf8f2", panel2="#efe9dc", border="#d8cfbd",
                  text="#1c1e19", muted="#6d675a", amber="#b07a2a", amber2="#c9903e",
                  leaf="#3f6b3c", leaf2="#58864f", vein="#8db47a", vine="#5d7f52"),
}

REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


def leaf_path(s=1.0):
    """Heart-shaped ivy leaf hanging from (0,0), tip pointing down."""
    p = [(0, 0), (-7, -6), (-19, -2), (-17, 10), (-15, 20), (-5, 25), (0, 34),
         (5, 25), (15, 20), (17, 10), (19, -2), (7, -6)]
    q = [(x * s, y * s) for x, y in p]
    d = "M{:.1f},{:.1f} C{:.1f},{:.1f} {:.1f},{:.1f} {:.1f},{:.1f} C{:.1f},{:.1f} {:.1f},{:.1f} {:.1f},{:.1f} " \
        "C{:.1f},{:.1f} {:.1f},{:.1f} {:.1f},{:.1f} C{:.1f},{:.1f} {:.1f},{:.1f} {:.1f},{:.1f}Z"
    a = q
    return d.format(a[0][0], a[0][1], a[1][0], a[1][1], a[2][0], a[2][1], a[3][0], a[3][1],
                    a[4][0], a[4][1], a[5][0], a[5][1], a[6][0], a[6][1],
                    a[7][0], a[7][1], a[8][0], a[8][1], a[9][0], a[9][1],
                    a[10][0], a[10][1], a[11][0], a[11][1], a[0][0], a[0][1])


def leaf(x, y, s, rot, fill, vein, cls="", style=""):
    c = f' class="{cls}"' if cls else ""
    st = f' style="{style}"' if style else ""
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f})"><g{c}{st}>'
            f'<path d="{leaf_path(s)}" fill="{fill}"/>'
            f'<path d="M0,{2*s:.1f} L0,{30*s:.1f} M0,{12*s:.1f} L{-8*s:.1f},{6*s:.1f} M0,{12*s:.1f} L{8*s:.1f},{6*s:.1f}" '
            f'stroke="{vein}" stroke-width="{0.9*s:.2f}" fill="none" stroke-linecap="round" opacity=".7"/></g></g>')


# ---------------------------------------------------------------- hero
def hero():
    W, H = 1360, 480
    with open(os.path.join(ROOT, "tools", "hero.jpg"), "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    rnd = random.Random(7)
    css = [
        "@keyframes flick{0%,100%{opacity:.35}20%{opacity:1}45%{opacity:.55}60%{opacity:.95}80%{opacity:.5}}",
        "@keyframes drift{0%{transform:translate(0,0);opacity:0}12%{opacity:.9}100%{transform:translate(26px,-150px);opacity:0}}",
        "@keyframes sway{0%{transform:rotate(-2.2deg)}100%{transform:rotate(2.4deg)}}",
        "@keyframes flut{0%{transform:rotate(-6deg)}100%{transform:rotate(7deg)}}",
        "@keyframes ray{0%,100%{opacity:.35}50%{opacity:.8}}",
        "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}",
        "@keyframes rule{0%{transform:scaleY(0)}100%{transform:scaleY(1)}}",
        ".f{animation:flick 4s ease-in-out infinite}",
        ".p{animation:drift 9s linear infinite;opacity:0}",
        ".sw{transform-box:fill-box;transform-origin:50% 0;animation:sway 6s ease-in-out infinite alternate}",
        ".fl{transform-box:fill-box;transform-origin:50% 0;animation:flut 3.2s ease-in-out infinite alternate}",
        ".ray{animation:ray 8s ease-in-out infinite;mix-blend-mode:screen}",
        ".rule{transform-box:fill-box;transform-origin:50% 0;animation:rule 1.6s ease-out both}",
    ]
    parts = [f'<image href="data:image/jpeg;base64,{b64}" x="0" y="0" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice"/>']
    # god rays
    parts.append('<g class="ray"><polygon points="1010,0 1100,0 760,480 560,480" fill="url(#rayg)"/>'
                 '<polygon points="1120,0 1160,0 900,480 820,480" fill="url(#rayg)" opacity=".6"/></g>')
    # fairy lights at bokeh spots of the photo + a few extra
    spots = [(22, 225, 6), (383, 172, 5), (449, 232, 6), (1168, 64, 8), (1170, 361, 7), (1043, 15, 6),
             (285, 375, 6), (930, 40, 4), (1290, 300, 4), (610, 60, 3.5), (205, 120, 3.5), (1240, 180, 3)]
    for i, (x, y, r) in enumerate(spots):
        d = 2.6 + rnd.random() * 3.4
        b = -rnd.random() * 5
        parts.append(f'<g class="f" style="animation-duration:{d:.2f}s;animation-delay:{b:.2f}s">'
                     f'<circle cx="{x}" cy="{y}" r="{r*3.2:.1f}" fill="url(#glow)"/>'
                     f'<circle cx="{x}" cy="{y}" r="{r*0.55:.1f}" fill="#fff1d6"/></g>')
    # drifting dust / pollen
    for i in range(26):
        x = rnd.uniform(40, W - 40)
        y = rnd.uniform(200, H - 10)
        r = rnd.uniform(0.8, 2.2)
        d = rnd.uniform(7, 14)
        b = -rnd.uniform(0, 14)
        parts.append(f'<circle class="p" cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#f5c27a" '
                     f'style="animation-duration:{d:.1f}s;animation-delay:{b:.1f}s"/>')
    # hanging foreground ivy (dark silhouettes with a warm rim)
    def vine(x0, length, seed, scale=1.0):
        r = random.Random(seed)
        pts, x, y = [], x0, 0
        d = f"M{x0},-4"
        leaves = []
        n = int(length / 26)
        for k in range(n):
            nx = x + r.uniform(-9, 9)
            ny = y + 26
            d += f" Q{x + r.uniform(-14, 14):.1f},{y + 13:.1f} {nx:.1f},{ny:.1f}"
            x, y = nx, ny
            side = -1 if k % 2 else 1
            leaves.append((x + side * 4, y - 6, r.uniform(0.75, 1.15) * scale, side * r.uniform(25, 55)))
        g = [f'<path d="{d}" stroke="#1a2a17" stroke-width="2.2" fill="none"/>']
        for i, (lx, ly, s, rot) in enumerate(leaves):
            dl = r.uniform(2.4, 4.2)
            g.append(leaf(lx, ly, s, rot, "#0f1a0e", "#3b5f34", "fl", f"animation-duration:{dl:.1f}s;animation-delay:{-r.uniform(0, 4):.1f}s"))
        dur = r.uniform(5, 8)
        return f'<g class="sw" style="animation-duration:{dur:.1f}s" filter="url(#rim)">{"".join(g)}</g>'

    parts.append(vine(70, 140, 3, 1.05))
    parts.append(vine(118, 90, 5, .9))
    parts.append(vine(1300, 120, 11, 1.1))
    parts.append(vine(1335, 190, 13, .95))
    # typing tagline (left, like the wide banner)
    lines = ["DREAM BIGGER.", "BUILD BETTER.", "WITH SORVIA."]
    x0, y0, lh, fs = 62, 214, 30, 15
    widths = [158, 158, 146]
    cycle = 12.0
    seg = 2.2
    parts.append(f'<rect class="rule" x="44" y="{y0 - 20}" width="1.4" height="{lh * 3 + 10}" fill="#f5c27a" opacity=".75"/>')
    for i, (t, w) in enumerate(zip(lines, widths)):
        y = y0 + i * lh
        s0 = (0.4 + i * seg) / cycle * 100
        s1 = (0.4 + i * seg + seg * 0.85) / cycle * 100
        n = len(t)
        css.append(f"@keyframes ty{i}{{0%,{s0:.1f}%{{transform:scaleX(0);animation-timing-function:steps({n},end)}}"
                   f"{s1:.1f}%,94%{{transform:scaleX(1)}}100%{{transform:scaleX(0)}}}}")
        css.append(f"@keyframes cr{i}{{0%,{s0:.1f}%{{transform:translateX(0);opacity:0;animation-timing-function:steps({n},end)}}"
                   f"{s0 + .01:.2f}%{{opacity:1}}{s1:.1f}%{{transform:translateX({w}px);opacity:1}}"
                   f"{(s1 + (seg * .15 / cycle * 100) if i < 2 else 94):.1f}%{{transform:translateX({w}px);opacity:{1 if i == 2 else 0}}}"
                   f"94.1%,100%{{opacity:0;transform:translateX({w}px)}}}}")
        css.append(f".ty{i}{{transform-box:fill-box;transform-origin:0 0;animation:ty{i} {cycle}s infinite}}")
        css.append(f".cr{i}{{opacity:0;animation:cr{i} {cycle}s infinite}}")
        parts.append(f'<clipPath id="c{i}"><rect class="ty{i}" x="{x0 - 2}" y="{y - fs - 4}" width="{w + 6}" height="{fs + 10}"/></clipPath>')
        parts.append(f'<text clip-path="url(#c{i})" x="{x0}" y="{y}" font-family="{SANS}" font-size="{fs}" '
                     f'font-weight="300" textLength="{w}" lengthAdjust="spacing" fill="#e8dfcb" opacity=".9">{t}</text>')
        parts.append(f'<g class="cr{i}"><rect x="{x0 + 3}" y="{y - fs + 1}" width="1.6" height="{fs + 1}" fill="#f5c27a" '
                     f'style="animation:blink 1s step-end infinite"/></g>')
    defs = ('<defs>'
            '<radialGradient id="glow"><stop offset="0" stop-color="#ffd89a" stop-opacity=".95"/>'
            '<stop offset=".35" stop-color="#f5c27a" stop-opacity=".45"/><stop offset="1" stop-color="#f5c27a" stop-opacity="0"/></radialGradient>'
            '<linearGradient id="rayg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe2b0" stop-opacity=".22"/>'
            '<stop offset="1" stop-color="#ffe2b0" stop-opacity="0"/></linearGradient>'
            '<filter id="rim" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="1" dy="1.5" stdDeviation="1.2" flood-color="#f5c27a" flood-opacity=".18"/></filter>'
            '</defs>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
           f'aria-label="Sadness - Sorvia.net. Dream bigger. Build better. With Sorvia.">'
           f'<title>Sadness · Sorvia.net</title><style>{"".join(css)}{REDUCED}</style>{defs}{"".join(parts)}</svg>')
    open(os.path.join(OUT, "hero.svg"), "w", encoding="utf-8").write(svg)


# ---------------------------------------------------------------- divider
def divider(theme, label=None):
    t = THEMES[theme]
    W, H = 900, 64
    cy = 32
    r = random.Random(21)
    d = f"M60,{cy}"
    x = 60
    while x < 840:
        nx = x + 40
        d += f" Q{x + 20},{cy + (7 if (x // 40) % 2 else -7)} {nx},{cy}"
        x = nx
    css = [
        "@keyframes grow{0%{stroke-dashoffset:900}35%,100%{stroke-dashoffset:0}}",
        "@keyframes pop{0%,var{transform:scale(0)}}",
        "@keyframes pulse{0%,100%{opacity:.45;transform:scale(.8)}50%{opacity:1;transform:scale(1.15)}}",
        "@keyframes flut{0%{transform:rotate(-8deg)}100%{transform:rotate(8deg)}}",
        ".vine{stroke-dasharray:900;animation:grow 9s ease-out infinite}",
        ".dot{transform-box:fill-box;transform-origin:center;animation:pulse 3.2s ease-in-out infinite}",
        ".fl{transform-box:fill-box;transform-origin:50% 0;animation:flut 3s ease-in-out infinite alternate}",
    ]
    css = [c for c in css if "var" not in c]
    leaves = []
    for i, lx in enumerate(range(100, 820, 52)):
        if 380 < lx < 520:
            continue
        frac = (lx - 60) / 780 * 35  # % of cycle when the vine reaches it
        name = f"lp{i}"
        css.append(f"@keyframes {name}{{0%,{frac:.1f}%{{transform:scale(0)}}{frac + 4:.1f}%,100%{{transform:scale(1)}}}}")
        css.append(f".{name}{{transform-box:fill-box;transform-origin:50% 0;animation:{name} 9s ease-out infinite}}")
        side = 1 if i % 2 else -1
        s = r.uniform(.42, .6)
        rot = (180 if side < 0 else 0) + r.uniform(-30, 30)
        leaves.append(f'<g class="{name}">' + leaf(lx, cy + side * 2, s, rot, t["leaf2"], t["vein"], "fl",
                                                    f"animation-delay:{-r.uniform(0, 3):.1f}s") + "</g>")
    center = (f'<g class="dot"><circle cx="450" cy="{cy}" r="9" fill="{t["amber"]}" opacity=".18"/>'
              f'<circle cx="450" cy="{cy}" r="3.2" fill="{t["amber"]}"/></g>'
              f'<path d="M420,{cy} L436,{cy} M464,{cy} L480,{cy}" stroke="{t["amber"]}" stroke-width="1" opacity=".6"/>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="divider">'
           f'<style>{"".join(css)}{REDUCED}</style>'
           f'<path d="M20,{cy} L880,{cy}" stroke="{t["border"]}" stroke-width="1"/>'
           f'<path class="vine" d="{d}" stroke="{t["vine"]}" stroke-width="1.6" fill="none" stroke-linecap="round"/>'
           f'{"".join(leaves)}{center}</svg>')
    open(os.path.join(OUT, f"divider-{theme}.svg"), "w", encoding="utf-8").write(svg)


# ---------------------------------------------------------------- section title
def title(theme, key, text, sub):
    t = THEMES[theme]
    W, H = 900, 92
    spaced = text
    css = ("@keyframes in{0%{opacity:0;transform:translateY(6px)}100%{opacity:1;transform:none}}"
           "@keyframes line{0%{transform:scaleX(0)}100%{transform:scaleX(1)}}"
           ".in{animation:in 1.2s ease-out both}.ln{transform-box:fill-box;transform-origin:center;animation:line 1.6s .3s ease-out both}")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{text}">'
           f'<style>{css}{REDUCED}</style>'
           f'<g class="in"><text x="450" y="46" text-anchor="middle" font-family="{SERIF}" font-size="30" letter-spacing="14" '
           f'fill="{t["text"]}">{spaced}</text>'
           f'<text x="450" y="78" text-anchor="middle" font-family="{SANS}" font-size="12" letter-spacing="4" fill="{t["muted"]}">{sub}</text></g>'
           f'<rect class="ln" x="250" y="62" width="140" height="1" fill="{t["amber"]}" opacity=".7"/>'
           f'<rect class="ln" x="510" y="62" width="140" height="1" fill="{t["amber"]}" opacity=".7"/></svg>')
    open(os.path.join(OUT, f"title-{key}-{theme}.svg"), "w", encoding="utf-8").write(svg)


# ---------------------------------------------------------------- project cards
PROJECTS = [
    ("sorvia", "SORVIA", "STUDIO", ["Independent software company.", "Web, hosting, game servers, SaaS."], "sorvia.net"),
    ("kafe", "KAFE", "SAAS", ["Café &amp; restaurant management:", "menus, orders, tables, staff."], "kafe.sorvia.net"),
    ("berber", "BERBER", "SAAS", ["Barber shop platform:", "online booking, staff, payments."], "berber.sorvia.net"),
    ("desktop", "DESKTOP", "APP", ["Sorvia Desktop - one shared,", "OS-like workspace. Auto-updates."], "sorvia.net/urunler"),
    ("sentinel", "SENTINEL", "WINDOWS", ["Device-health guardian for", "Windows, built with .NET."], "sorvia.net/urunler"),
    ("game", "GAME SERVERS", "MINECRAFT · FIVEM", ["Plugins, resources &amp; hosting", "for Minecraft and FiveM."], "sorvia.net/hosting"),
]


def card(theme, p):
    key, name, tag, desc, url = p
    t = THEMES[theme]
    W, H = 440, 176
    r = random.Random(sum(map(ord, key)))
    css = ("@keyframes pulse{0%,100%{opacity:.35}50%{opacity:1}}"
           "@keyframes sheen{0%{transform:translateX(-520px)}60%,100%{transform:translateX(520px)}}"
           "@keyframes flut{0%{transform:rotate(-7deg)}100%{transform:rotate(7deg)}}"
           ".pl{animation:pulse 2.4s ease-in-out infinite}"
           ".sh{animation:sheen 7s ease-in-out infinite}"
           ".fl{transform-box:fill-box;transform-origin:50% 0;animation:flut 3.4s ease-in-out infinite alternate}")
    leaves = []
    vx, vy = W - 70, 0
    vd = f"M{W - 70},-2 Q{W - 40},18 {W - 14},40"
    for i, (lx, ly, s, rot) in enumerate([(W - 62, 6, .55, -40), (W - 44, 16, .62, -20), (W - 26, 30, .5, 10), (W - 16, 46, .4, 30)]):
        leaves.append(leaf(lx, ly, s, rot, t["leaf2"] if i % 2 else t["leaf"], t["vein"], "fl",
                           f"animation-delay:{-r.uniform(0, 3):.1f}s;animation-duration:{r.uniform(2.6, 4):.1f}s"))
    spaced = name
    d1, d2 = desc
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{name} - {url}">'
           f'<style>{css}{REDUCED}</style><defs>'
           f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["panel2"]}"/><stop offset="1" stop-color="{t["panel"]}"/></linearGradient>'
           f'<linearGradient id="sg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t["amber"]}" stop-opacity="0"/>'
           f'<stop offset=".5" stop-color="{t["amber"]}" stop-opacity=".10"/><stop offset="1" stop-color="{t["amber"]}" stop-opacity="0"/></linearGradient>'
           f'<clipPath id="cp"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14"/></clipPath></defs>'
           f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="url(#bg)" stroke="{t["border"]}"/>'
           f'<g clip-path="url(#cp)"><rect class="sh" x="0" y="0" width="160" height="{H}" fill="url(#sg)" transform="skewX(-20)"/>'
           f'<path d="{vd}" stroke="{t["vine"]}" stroke-width="1.4" fill="none"/>{"".join(leaves)}</g>'
           f'<text x="28" y="40" font-family="{SANS}" font-size="10.5" letter-spacing="3" fill="{t["amber"]}">{tag}</text>'
           f'<text x="28" y="76" font-family="{SERIF}" font-size="27" letter-spacing="8" fill="{t["text"]}">{spaced}</text>'
           f'<text x="28" y="106" font-family="{SANS}" font-size="13" fill="{t["muted"]}">{d1}</text>'
           f'<text x="28" y="124" font-family="{SANS}" font-size="13" fill="{t["muted"]}">{d2}</text>'
           f'<path d="M28,142 L{W - 28},142" stroke="{t["border"]}"/>'
           f'<circle class="pl" cx="34" cy="158" r="3.2" fill="{t["amber"]}"/>'
           f'<text x="46" y="162" font-family="{SANS}" font-size="12" letter-spacing="1.5" fill="{t["text"]}">{url.upper()}</text>'
           f'<text x="{W - 28}" y="162" text-anchor="end" font-family="{SANS}" font-size="12" letter-spacing="2" fill="{t["amber"]}">VISIT →</text>'
           f'</svg>')
    open(os.path.join(OUT, f"card-{key}-{theme}.svg"), "w", encoding="utf-8").write(svg)


# ---------------------------------------------------------------- stack
STACK = [
    ("WEB", ["TypeScript", "Next.js", "React", "Node.js", "Tailwind"]),
    ("DATA", ["PostgreSQL", "Prisma", "SQLite", "Redis"]),
    ("DESKTOP", ["Electron", "C# / .NET", "WPF"]),
    ("GAME", ["Java · Paper", "Lua · FiveM", "Pterodactyl"]),
    ("OPS", ["Linux", "Caddy", "GitHub Actions", "Python"]),
]


def stack(theme):
    t = THEMES[theme]
    W = 900
    rowh = 46
    H = 30 + rowh * len(STACK)
    css = ("@keyframes in{0%{opacity:0;transform:translateY(4px)}100%{opacity:1;transform:none}}"
           ".c{animation:in .7s ease-out both}")
    out = []
    k = 0
    for i, (grp, items) in enumerate(STACK):
        y = 20 + i * rowh
        out.append(f'<text x="24" y="{y + 21}" font-family="{SANS}" font-size="11" letter-spacing="3" fill="{t["amber"]}">{grp}</text>')
        x = 130
        for it in items:
            w = 22 + len(it) * 7.6
            out.append(f'<g class="c" style="animation-delay:{k * 0.07:.2f}s">'
                       f'<rect x="{x}" y="{y}" width="{w:.0f}" height="30" rx="15" fill="{t["panel2"]}" stroke="{t["border"]}"/>'
                       f'<circle cx="{x + 13}" cy="{y + 15}" r="2.6" fill="{t["leaf2"]}"/>'
                       f'<text x="{x + 22}" y="{y + 19.5}" font-family="{SANS}" font-size="12.5" fill="{t["text"]}">{it}</text></g>')
            x += w + 10
            k += 1
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Tech stack">'
           f'<style>{css}{REDUCED}</style>{"".join(out)}</svg>')
    open(os.path.join(OUT, f"stack-{theme}.svg"), "w", encoding="utf-8").write(svg)


if __name__ == "__main__":
    hero()
    for th in THEMES:
        divider(th)
        title(th, "work", "WORK", "THINGS I BUILD AT SORVIA")
        title(th, "stack", "STACK", "TOOLS OF THE TRADE")
        title(th, "pulse", "PULSE", "LIVE FROM GITHUB")
        title(th, "journal", "JOURNAL", "LATEST FROM THE SORVIA BLOG")
        title(th, "about", "ABOUT", "THE PERSON BEHIND IT")
        for p in PROJECTS:
            card(th, p)
        stack(th)
    print("ok", sorted(os.listdir(OUT)))
