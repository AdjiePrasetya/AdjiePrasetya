"""Contribution calendar as a night on the Kapuas: a boat sails through the year and lights a lantern for every active day.

    python Assets/src/contributions.py --user <github name> --out dist/contributions.svg

Reads the public calendar, so it needs no token. Run daily by .github/workflows/contributions.yml.
"""
import argparse
import re
import urllib.request
from datetime import date
from pathlib import Path

import numpy as np

from pixel import Px, Scene

W, H = 400, 131
X0, Y0, P = 15, 63, 7             # grid origin and pitch
CREAM, AMBER, CORAL, DARK, TILE = "#FFF0C7", "#FFC45C", "#F2683F", "#050E16", "#123340"
T, SAIL0, SAIL1 = 21.0, .6, 13.4  # loop length, boat enters, boat leaves

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
BOAT = ["..............rrrrrr..........", "............rrrrrrrrrr........", "...h........w..w..w..w........",
        "..sss.......w..w..w..w......y.", "..ddd.......w..w..w..w......yb", "b.dddd......w..w..w..w......bb",
        "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbb", ".btttttttttttttttttttttttttbb.", "...bbbbbbbbbbbbbbbbbbbbbbb...."]
LANTERN = {1: [".aa.", "accA", "accA", ".rr."],
           2: [".aaa.", "acccA", "accCA", "acccA", ".rrr."],
           3: ["..aa..", ".accA.", "accccA", "accccA", ".accA.", ".rrrr."],
           4: ["...aa...", "..accA..", ".accccA.", "accccccA", "accccccA", ".accccA.", "..accA..", ".rrrrrr."]}


def calendar(user):
    req = urllib.request.Request(f"https://github.com/users/{user}/contributions", headers={"User-Agent": "profile-readme"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
    days = {}
    for td in re.findall(r"<td[^>]*data-date[^>]*>", html):
        get = lambda k: re.search(rf'\b{k}="([^"]*)"', td)[1]
        days[get("id")] = [date.fromisoformat(get("data-date")), int(get("data-level")), 0]
    for key, tip in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>(.*?)</tool-tip>', html, re.S):
        m = re.match(r"\s*([\d,]+)", tip)
        if m and key in days:
            days[key][2] = int(m[1].replace(",", ""))
    days = sorted(days.values())
    if len(days) < 350 or any((lv > 0) != (n > 0) for _, lv, n in days):
        raise SystemExit(f"calendar markup changed: parsed {len(days)} days")  # keeps yesterday's image online
    first = days[0][0].toordinal()
    return [((d.toordinal() - first) // 7, (d.toordinal() - first) % 7, d, lv, n) for d, lv, n in days]


def glow(r, k=1.0):
    p, s = Px(2 * r, 2 * r), 2 * r
    y, x = np.mgrid[0:s, 0:s]
    d = np.hypot(x - r + .5, y - r + .5) / r
    for lim, al in ((1, 26), (.74, 50), (.48, 92)):
        p.a[d < lim] = (255, 176, 74, int(al * k))
    return p


def backdrop():
    p = Px(W, H)
    y, x = np.mgrid[0:H, 0:W].astype(float)
    halo = .5 * np.exp(-(((x - 338) / 60) ** 2 + ((y - 17) / 26) ** 2))
    p.ramp(np.clip(y / 48, 0, 1) * .62 + halo, ["#050D18", "#081726", "#0C2435", "#123546", "#1C4A58", "#2B6068"])
    water = Px(W, H - 46).ramp(np.repeat(np.linspace(0, 1, H - 46)[:, None], W, 1), ["#12333F", "#0D2733", "#0A1E2A", "#071722"])
    p.a[46:] = water.a
    p.oval(338, 17, 10, 10, "#E9E1CF").oval(338, 16, 9, 9, CREAM)
    for cx, cy, r in ((335, 13, 2), (342, 18, 1), (336, 21, 1)):
        p.oval(cx, cy, r, r, "#E2D3A6")
    rng = np.random.default_rng(3)
    for i in range(W):                                             # far bank
        h = int(3 + 1.8 * np.sin(i / 15) + 1.3 * np.sin(i / 4.7) + rng.integers(0, 2))
        p.rect(i, 46 - max(2, h), 1, max(2, h), DARK)
    for hx in (186, 207, 232, 256, 283, 371):
        w, h = int(rng.integers(11, 17)), int(rng.integers(6, 9))
        p.rect(hx, 43 - h, w, h, DARK)
        for r in range(4):
            p.rect(hx - 1 + r * 2, 42 - h - r, w + 2 - r * 4, 1, DARK)
        for wx in range(hx + 2, hx + w - 2, 4):
            if rng.random() < .6:
                p.rect(wx, 45 - h, 2, 2, AMBER)
    for tx, th in ((225, 21), (249, 15), (276, 20), (302, 16), (362, 19), (391, 15)):
        p.line(tx, 46, tx + 1, 46 - th, DARK)
        for dx, dy in ((-6, 2), (-5, -1), (-2, -3), (3, -3), (6, -1), (7, 2)):
            p.line(tx + 1, 46 - th, tx + 1 + dx, 46 - th + dy, DARK)
    p.rect(0, 46, W, 1, DARK)
    return p


def build(user, path):
    cal = calendar(user)
    total, cols = sum(c[4] for c in cal), max(c[0] for c in cal) + 1
    s = Scene(W, H, 3, f"{total} contributions in the last year. A boat sails through the calendar at night and lights a lantern for each active day.")
    s.add(backdrop())

    rng = np.random.default_rng(9)
    for i in range(46):
        x, y = int(rng.integers(3, W - 3)), int(rng.integers(2, 26))
        if abs(x - 338) > 16 and not (x < 170 and y > 5):
            s.raw(f'<rect class="s{i % 5}" x="{x}" y="{y}" width="1" height="1" fill="{CREAM if i % 3 else "#9FD0CC"}"/>')
    for i in range(5):
        L = 2.6 + i * .7
        s.anim(f"s{i}", L, [(0, "opacity:1"), (L * .5, "opacity:.2"), (L * .68, "opacity:1"), (L, "opacity:1")])
    for f in range(3):                                             # moonlight on the channel
        g, r = Px(60, 15), np.random.default_rng(40 + f)
        for y in range(0, 15, 2):
            for _ in range(2):
                g.rect(int(30 + r.normal(0, 3 + y * .5)) - 5, y, int(r.integers(4, 11)), 1, "#CFC79F" if r.random() < .5 else "#7F9C93")
        s.add(g, 308, 48, f"m{f}")
        if f:
            s.css.append(f".m{f}{{opacity:0}}")
        s.show(f"m{f}", 1.8, [(f * .6, f * .6 + .6)])

    # water tiles, with a diagonal ripple running across them
    base = Px(cols * P, 7 * P)
    waves = [Px(cols * P, 7 * P) for _ in range(10)]
    for c, r, _, _, _ in cal:
        base.rect(c * P, r * P + 1, 6, 4, TILE).rect(c * P + 1, r * P, 4, 6, TILE)
        waves[(c + r * 2) % 10].rect(c * P + 1, r * P + 1, 4, 1, "#3E8288").rect(c * P, r * P + 2, 6, 2, "#25626B").rect(c * P + 1, r * P + 4, 4, 1, "#1C4F5A")
    s.add(base, X0, Y0)
    for i, w in enumerate(waves):
        s.add(w, X0, Y0, f"w{i}")
        s.css.append(f".w{i}{{opacity:0}}")
        s.anim(f"w{i}", 3, [(0, "opacity:.55"), (.3, "opacity:1"), (.6, "opacity:.45"), (.9, "opacity:0"), (3, "opacity:0")], delay=i * .3 - 3)

    # the light hangs from the bow, 28px into the sprite
    a, b = -34, W + 6
    lit = lambda c: SAIL0 + (X0 + c * P + 3 - 28 - a) / (b - a) * (SAIL1 - SAIL0)

    # lanterns
    pad, sprites, seen, steps = 0, {}, 0, []
    cmap = {"a": AMBER, "A": "#E39A4E", "c": CREAM, "C": "#FFE199", "r": "#8C3B26"}
    k = 0
    for c, r, _, lv, n in cal:
        if not lv:
            continue
        cx, cy, t = X0 + c * P + 3, Y0 + r * P + 3, lit(c)
        sp = LANTERN[lv]
        w, h = len(sp[0]), len(sp)
        s.raw(f'<rect x="{cx - 2}" y="{cy - 2}" width="4" height="4" fill="#4A3222"/>')
        rad = (7, 10, 13, 19)[lv - 1]
        s.raw(f'<g class="L{k}">')
        s.add(glow(rad), cx - rad, cy - rad, f"f{k % 4}")
        s.raw(f'<g class="b{k % 3}">')
        s.add(Px(w, h).sprite(sp, cmap, 0, 0), cx - w // 2, cy - h // 2)
        s.raw("</g>")
        if lv >= 3:                                                # sparks above the busiest days
            for j, dx in enumerate((-3, 1, 4)):
                s.raw(f'<rect class="p{j}" x="{cx + dx}" y="{cy - h // 2 - 1}" width="1" height="1" fill="{(AMBER, CREAM, CORAL)[j]}"/>')
        s.raw("</g>")
        s.anim(f"L{k}", T, [(0, "opacity:0"), (t, "opacity:.5"), (t + .12, "opacity:1"), (T - 1.3 + k % 5 * .1, "opacity:.5"),
                            (T - 1.0 + k % 5 * .1, "opacity:0"), (T, "opacity:0")])
        k += 1
        seen += n
        if steps and steps[-1][0] == t:
            steps[-1] = (t, seen)
        else:
            steps.append((t, seen))
    for i in range(4):
        s.anim(f"f{i}", 2.2 + i * .5, [(0, "opacity:1"), (.7 + i * .2, "opacity:.6"), (.95 + i * .2, "opacity:1"), (1.7 + i * .2, "opacity:.8"), (2.2 + i * .5, "opacity:1")])
    for i in range(3):
        s.anim(f"b{i}", 2 + i * .6, [(0, "transform:translateY(0px)"), (1 + i * .3, "transform:translateY(-1px)"), (2 + i * .6, "transform:translateY(0px)")])
        s.css.append(f".p{i}{{opacity:0}}")
        s.anim(f"p{i}", 2.4 + i * .5, [(0, "transform:translateY(0px);opacity:0"), (.3 + i * .4, "transform:translateY(0px);opacity:1", "steps(9)"),
                                       (1.9 + i * .4, "transform:translate(1px,-10px);opacity:0"), (2.4 + i * .5, "transform:translateY(0px);opacity:0")])

    # running total
    frames = [(0, 0), *steps]
    for i, (t, v) in enumerate(frames):
        end = frames[i + 1][0] if i + 1 < len(frames) else T - .9
        lab = Px(150, 18).text(str(v), 0, 0, AMBER if i else "#6D7F86", 2, shadow=DARK)
        s.add(lab, X0, 7, f"n{i}")
        if i + 1 < len(frames):
            s.css.append(f".n{i}{{opacity:0}}")
        s.show(f"n{i}", T, [(t, end)] + ([(T - .9, T)] if i == 0 else []))
    s.add(Px(170, 9).text("contributions in the last year", 0, 0, CREAM), X0, 25)

    # months light up as the boat passes
    months = {}
    for c, r, d, _, _ in cal:
        if r == 0:
            months.setdefault((d.year, d.month), (c, d))
    months = list(months.values())
    for i, (c, d) in enumerate(months):
        nxt = months[i + 1][0] if i + 1 < len(months) else cols
        if nxt - c < 3:                                            # too narrow for its label
            continue
        for cls, col in (("", "#4F6B74"), (f"o{i}", CREAM)):
            s.add(Px(24, 9).text(MONTHS[d.month - 1], 0, 0, col), X0 + c * P, Y0 + 7 * P + 5, cls)
        s.show(f"o{i}", T, [(lit(c), T - 1.0)])

    # boat, light beam, wake
    s.raw(f'<g class="boat"><rect x="25" y="{Y0 - 2}" width="7" height="{7 * P + 2}" fill="{AMBER}" opacity=".16"/>'
          f'<rect x="28" y="{Y0 - 4}" width="1" height="{7 * P + 4}" fill="{CREAM}" opacity=".5"/><g class="bob">')
    s.add(glow(11, 1.2), 17, 43)
    s.add(Px(30, 9).sprite(BOAT, {"r": "#8C3B26", "w": "#1C120D", "b": "#1C120D", "t": "#8A5530", "y": CREAM, "h": "#C9A25E", "s": "#CF9468", "d": "#2C645B"}, 0, 0), 0, 49)
    s.raw("</g>")
    for i in range(3):
        s.raw(f'<rect class="k{i}" x="{-6 - i * 8}" y="{57 + i % 2}" width="{7 - i}" height="1" fill="#7FB0AE"/>')
        s.show(f"k{i}", .9, [(i * .3, i * .3 + .5)])
    s.raw("</g>")
    s.css.append(f".boat{{transform:translateX({W - 44}px)}}")
    s.anim("boat", T, [(0, f"transform:translateX({a}px)"), (SAIL0, f"transform:translateX({a}px)", f"steps({b - a})"),
                       (SAIL1, f"transform:translateX({b}px)"), (T, f"transform:translateX({b}px)")])
    s.anim("bob", 1.6, [(0, "transform:translateY(0px)"), (.8, "transform:translateY(1px)"), (1.6, "transform:translateY(0px)")])

    # while the lanterns burn: a shooting star and a jumping fish
    st = Px(18, 9)
    for i in range(9):
        st.rect(i * 2, 8 - i, 2, 1, ("#2B6068", "#2B6068", "#5C8F92", "#5C8F92", "#9FD0CC", "#9FD0CC", CREAM, CREAM, CREAM)[8 - i])
    s.css.append(".star,.fish,.spl{opacity:0}")
    s.add(st, 230, 2, "star")
    s.anim("star", T, [(0, "opacity:0;transform:translate(0px,0px)"), (14.2, "opacity:1;transform:translate(0px,0px)", "steps(20)"),
                       (14.9, "opacity:1;transform:translate(-80px,24px)"), (14.95, "opacity:0"), (T, "opacity:0")])
    fish = Px(9, 5).sprite(["...##....", "#.#####..", "#######o#", "#.#####..", "...##...."], {"#": "#9FD0CC", "o": DARK}, 0, 0)
    s.add(fish, 96, 53, "fish")
    s.anim("fish", T, [(0, "opacity:0"), (15.6, "opacity:1;transform:translate(0px,3px) rotate(0deg)"), (15.72, "opacity:1;transform:translate(4px,-3px)"),
                       (15.84, "opacity:1;transform:translate(9px,-7px)"), (16.0, "opacity:1;transform:translate(15px,-7px)"),
                       (16.14, "opacity:1;transform:translate(20px,-3px)"), (16.26, "opacity:1;transform:translate(24px,3px)"), (16.38, "opacity:0"), (T, "opacity:0")])
    s.raw('<g class="spl" fill="#9FD0CC"><rect x="119" y="57" width="2" height="1"/><rect x="129" y="57" width="2" height="1"/>'
          '<rect x="121" y="55" width="1" height="1"/><rect x="128" y="55" width="1" height="1"/><rect x="122" y="59" width="6" height="1"/></g>')
    s.show("spl", T, [(16.38, 16.9)])

    path.parent.mkdir(parents=True, exist_ok=True)
    s.save(path, radius=4)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", required=True)
    ap.add_argument("--out", type=Path, required=True)
    o = ap.parse_args()
    build(o.user, o.out)
