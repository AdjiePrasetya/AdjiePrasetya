"""Builds the animated SVGs used in the profile README.

    python Assets/src/build.py --repos <folder with the cloned repos>

The folder must contain clones of doc-enhance-ocr and TanjakSyn: the hero runs the real
OCR clean-up pipeline, the chart reads its CSV results, and the tanjak drawings are traced
from the try-on assets. Needs opencv-python, scikit-image, numpy, Pillow and fontTools.
Lettering is Bahnschrift (ships with Windows), converted to outlines.
"""
from __future__ import annotations

import argparse
import base64
import csv
import math
import sqlite3
import sys
from pathlib import Path

import cv2
import numpy as np
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from PIL import Image, ImageDraw, ImageFont

FONT = "C:/Windows/Fonts/bahnschrift.ttf"
OUT = Path(__file__).resolve().parents[1] / "profile"
W = 1200
NARROW = 560  # below this rendered width the SVG swaps to its large-type layout

THEMES = {
    "dark": dict(page="#0d1117", panel="#090C11", ink="#E9EDF2", mute="#8D97A5", mid="#566170", line="#2B333E",
                 faint="#171D26", acc="#FF5238"),
    "light": dict(page="#ffffff", panel="#F3F4F2", ink="#11151B", mute="#59636F", mid="#A9B3BE", line="#CDD4DC",
                  faint="#ECEFF2", acc="#D4290F"),
}


# ------------------------------------------------------------------ lettering
class Type:
    _fonts: dict = {}

    @classmethod
    def font(cls, wght, wdth):
        if (wght, wdth) not in cls._fonts:
            f = instancer.instantiateVariableFont(TTFont(FONT), {"wght": wght, "wdth": wdth})
            cls._fonts[wght, wdth] = (f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm)
        return cls._fonts[wght, wdth]


def width(s, size, wght=400, wdth=100, track=0.0):
    gs, cmap, upm = Type.font(wght, wdth)
    return sum(gs[cmap[ord(c)]].width * size / upm + track for c in s) - track


def text(s, x, y, size, wght=400, wdth=100, anchor="start", cls="", track=0.0, extra=""):
    gs, cmap, upm = Type.font(wght, wdth)
    k = size / upm
    w = width(s, size, wght, wdth, track)
    x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for c in s:
        g = gs[cmap[ord(c)]]
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += g.width * k + track
    return f'<path class="{cls}" {extra} d="{pen.getCommands()}"/>'


# ------------------------------------------------------------------ svg shell
class Svg:
    def __init__(self, h, theme, title, desc):
        self.h, self.c, self.title, self.desc = h, THEMES[theme], title, desc
        self.css, self.motion, self.defs, self.wide, self.narrow, self.body = [], [], [], [], [], []
        self.n = 0

    def anim(self, sel, total, frames, ease="linear", delay=0.0):
        """frames: (second, 'prop:value;...') or (second, props, easing towards the next frame)."""
        name = f"k{self.n}"
        self.n += 1
        ks = []
        for fr in frames:
            t, p = fr[0], fr[1]
            e = f";animation-timing-function:{fr[2]}" if len(fr) > 2 else ""
            ks.append(f"{t / total * 100:.3f}%{{{p}{e}}}")
        self.motion.append(f"@keyframes {name}{{{''.join(ks)}}}")
        self.motion.append(f"{sel}{{animation:{name} {total}s {ease} {delay}s infinite both}}")

    def render(self):
        c = self.c
        css = "".join(f".{k}{{fill:{c[k]}}}.s-{k}{{stroke:{c[k]};fill:none}}" for k in c)
        css += (".n{display:none}@media (max-width:%dpx){.w{display:none}.n{display:inline}}" % NARROW)
        css += f".on{{fill:{c['page']}}}.halo{{stroke:{c['page']};stroke-width:8;paint-order:stroke;stroke-linejoin:round}}"
        css += "".join(self.css)
        css += "@media (prefers-reduced-motion:no-preference){" + "".join(self.motion) + "}"
        parts = "".join(self.body)
        if self.wide:
            parts += f'<g class="w">{"".join(self.wide)}</g><g class="n">{"".join(self.narrow)}</g>'
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {self.h}" width="{W}" height="{self.h}" '
                f'role="img" aria-labelledby="t d"><title id="t">{self.title}</title><desc id="d">{self.desc}</desc>'
                f"<style>{css}</style><defs>{''.join(self.defs)}</defs>{parts}</svg>")


def contours_path(cs, closed=True, scale=1.0, dx=0.0, dy=0.0):
    out = []
    for c in cs:
        p = c.reshape(-1, 2) * scale + (dx, dy)
        if len(p) < 2:
            continue
        out.append("M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in p) + ("Z" if closed else ""))
    return "".join(out)


OUT_EASE = "cubic-bezier(.2,.7,.2,1)"
INOUT = "cubic-bezier(.6,0,.2,1)"


# ------------------------------------------------------------------ 1. hero
STAGES = [("grayscale", "grayscale"), ("illumination", "illumination"), ("denoise", "denoise"),
          ("clahe", "CLAHE"), ("sharpen", "sharpen"), ("binarize", "Sauvola"), ("deskew", "deskew")]
BAND = 300


def photograph():
    """A sheet with the name on it, shot badly: shadow, falloff, blur, sensor noise, 5.5 degrees off."""
    f = ImageFont.truetype(FONT, 142)
    f.set_variation_by_axes([640, 100])
    im = Image.new("L", (W, BAND), 232)
    ImageDraw.Draw(im).text((W / 2, 202), "ADJIE PRASETYA", font=f, fill=36, anchor="ms")
    a = np.asarray(im).astype(np.float32)
    m = cv2.getRotationMatrix2D((W / 2, BAND / 2), -5.5, 1)
    a = cv2.warpAffine(a, m, (W, BAND), flags=cv2.INTER_CUBIC, borderValue=232)
    a = cv2.GaussianBlur(a, (0, 0), 1.2)
    y, x = np.mgrid[0:BAND, 0:W]
    shade = 1 - .52 * np.exp(-(((x - 960) / 400) ** 2 + ((y - 270) / 200) ** 2))
    shade *= .76 + .24 * np.clip(1 - x / 1500, 0, 1)
    n = cv2.GaussianBlur(np.random.default_rng(0).normal(0, 1, a.shape).astype(np.float32), (0, 0), .7)
    return np.clip(a * shade * .88 + 18 + n / n.std() * 7.5, 0, 255).astype(np.uint8)


def duotone(gray, theme):
    """Dark theme shows the negative, light theme the positive."""
    c = THEMES[theme]
    rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    t = gray.astype(np.float32)[..., None] / 255
    img = rgb(c["ink"]) * (1 - t) + rgb(c["panel"]) * t
    ok, buf = cv2.imencode(".webp", img[..., ::-1].astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 46])
    return "data:image/webp;base64," + base64.b64encode(buf).decode()


def hero(theme, stages, angle):
    H, T = 372, 16.0
    s = Svg(H, theme, "Adjie Prasetya",
            "The name Adjie Prasetya, photographed crooked and noisy, is cleaned by a seven stage image "
            "pipeline until it is sharp and level with a red line marked zero degrees.")
    c = s.c
    first, step, sweep = 1.4, 1.15, .85
    starts = [first + i * step for i in range(5)]
    rot0, rot1, back = 7.15, 8.35, 15.1

    s.defs.append(f'<clipPath id="band"><rect width="{W}" height="{BAND}"/></clipPath>')
    s.defs.append(f'<linearGradient id="beam"><stop offset="0" stop-color="{c["acc"]}" stop-opacity="0"/>'
                  f'<stop offset="1" stop-color="{c["acc"]}" stop-opacity=".34"/></linearGradient>')
    s.body.append(f'<rect width="{W}" height="{H}" class="panel"/><g clip-path="url(#band)">')

    def layer(i, inner, t0):
        s.defs.append(f'<clipPath id="c{i}"><rect class="r{i}" width="{W}" height="{BAND}"/></clipPath>')
        s.body.append(f'<g clip-path="url(#c{i})">{inner}</g>')
        s.anim(f".r{i}", T, [(0, "transform:scaleX(0)"), (t0, "transform:scaleX(0)", INOUT),
                             (t0 + sweep, "transform:scaleX(1)"), (T, "transform:scaleX(1)")])

    shot = lambda k: f'<image width="{W}" height="{BAND}" href="{duotone(stages[k], theme)}"/>'
    s.body.append(shot("grayscale"))
    for i, k in enumerate(["illumination", "denoise", "clahe", "sharpen"]):
        layer(i, shot(k), starts[i])

    ink = (stages["binarize"] == 0).astype(np.uint8)
    cs, _ = cv2.findContours(cv2.resize(ink, None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR_EXACT),
                             cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    cs = [cv2.approxPolyDP(p, .9, True) for p in cs if cv2.contourArea(p) > 3]
    name = contours_path(cs, scale=.5)
    s.css.append(f".nm{{transform-origin:{W / 2}px {BAND / 2}px;transform:rotate({-angle:.2f}deg)}}")
    s.anim(".nm", T, [(0, "transform:rotate(0deg)"), (rot0, "transform:rotate(0deg)", INOUT),
                      (rot1, f"transform:rotate({-angle:.2f}deg)"), (T, f"transform:rotate({-angle:.2f}deg)")])
    layer(4, f'<rect width="{W}" height="{BAND}" class="panel"/><path class="nm ink" fill-rule="evenodd" d="{name}"/>',
          starts[4])

    # the level the last stage aims for
    s.body.append(f'<rect class="eq acc" y="206" width="{W}" height="2"/>')
    s.anim(".eq", T, [(0, "transform:scaleX(0);opacity:1"), (rot0 - .5, "transform:scaleX(0);opacity:1", INOUT),
                      (rot1, "transform:scaleX(1);opacity:1"), (back, "transform:scaleX(1);opacity:1"),
                      (back + .5, "transform:scaleX(1);opacity:0"), (T, "transform:scaleX(0);opacity:0")])

    # back to the raw frame, so the loop has no cut
    s.defs.append(f'<clipPath id="c9"><rect class="r9" width="{W}" height="{BAND}"/></clipPath>')
    s.css.append(".r9{transform:scaleX(0)}")
    s.body.append(f'<g clip-path="url(#c9)">{shot("grayscale")}</g>')
    s.anim(".r9", T, [(0, "transform:scaleX(0)"), (back, "transform:scaleX(0)", INOUT),
                      (back + sweep, "transform:scaleX(1)"), (T, "transform:scaleX(1)")])

    s.css.append(".beam{opacity:0}")
    s.body.append(f'<g class="beam"><rect x="-150" width="150" height="{BAND}" fill="url(#beam)"/>'
                  f'<rect x="-1.5" width="3" height="{BAND}" class="acc"/></g></g>')
    fr = [(0, "opacity:0;transform:translateX(0px)")]
    for t in [*starts, back]:
        fr += [(t - .01, "opacity:0;transform:translateX(0px)"), (t, "opacity:1;transform:translateX(0px)", INOUT),
               (t + sweep, f"opacity:1;transform:translateX({W}px)"),
               (t + sweep + .01, f"opacity:0;transform:translateX({W}px)")]
    s.anim(".beam", T, fr + [(T, "opacity:0;transform:translateX(0px)")])

    # skew readout under the line
    for mode, size, y in (("wide", 22, 276), ("narrow", 40, 291)):
        g = getattr(s, mode)
        g.append(text("Pontianak, on the equator", 40, y, size, 400, cls="mute place"))
        g.append(text(f"skew {angle:.1f}°", W - 40, y, size, 400, anchor="end", cls="ink sk0"))
        g.append(text("skew 0.0°", W - 40, y, size, 400, anchor="end", cls="acc sk1"))
    s.css.append(".sk0{opacity:0}")
    s.anim(".place", T, [(0, "opacity:0"), (rot1 - .2, "opacity:0"), (rot1 + .5, "opacity:1"),
                         (back, "opacity:1"), (back + .3, "opacity:0"), (T, "opacity:0")])
    s.anim(".sk0", T, [(0, "opacity:0"), (rot0 - .5, "opacity:0"), (rot0 - .3, "opacity:1"),
                       (rot1 - .25, "opacity:1"), (rot1 - .2, "opacity:0"), (T, "opacity:0")])
    s.anim(".sk1", T, [(0, "opacity:0"), (rot1 - .25, "opacity:0"), (rot1 - .2, "opacity:1"),
                       (back, "opacity:1"), (back + .3, "opacity:0"), (T, "opacity:0")])

    # stage track
    s.body.append(f'<rect y="{BAND}" width="{W}" height="1" class="line"/>')
    ws = [width(l, 22) for _, l in STAGES]
    gap = (W - 80 - sum(ws)) / 6
    x, on = 40.0, [0, *starts, rot0]
    for i, (_, label) in enumerate(STAGES):
        s.wide.append(text(label, x, 344, 22, 400, cls=f"ink l{i}"))
        off = on[i + 1] if i < 6 else T
        if i:
            s.anim(f".l{i}", T, [(0, f"fill:{c['mid']}"), (on[i], f"fill:{c['mid']}"), (on[i] + .1, f"fill:{c['acc']}"),
                                 (min(off, rot1 if i == 6 else T), f"fill:{c['acc']}"),
                                 (min(off, rot1 if i == 6 else T) + .3, f"fill:{c['ink']}"),
                                 (back, f"fill:{c['ink']}"), (back + sweep, f"fill:{c['mid']}"), (T, f"fill:{c['mid']}")])
        s.narrow.append(text(label, 40, 353, 46, 400, cls=f"ink b{i}"))
        if i < 6:
            s.css.append(f".b{i}{{opacity:0}}")
        a, b = on[i], off if i < 6 else back
        pre = [(0, "opacity:0"), (a, "opacity:0"), (a + .05, "opacity:1")] if i else [(0, "opacity:1")]
        post = [(b, "opacity:1"), (b + .05, "opacity:0"), (T, "opacity:0")]
        s.anim(f".b{i}", T, pre + (post if i else [(b, "opacity:1"), (b + .05, "opacity:0"), (back, "opacity:0"),
                                                   (back + .05, "opacity:1"), (T, "opacity:1")]))
        x += ws[i] + gap
    return s.render()


# ------------------------------------------------------------------ 2. OCR chart
PHOTOS = {"foto_01": "cover, nearly upright", "foto_02": "cover, with glare", "foto_03": "cover, tilted",
          "foto_04": "page, tilted on a stack", "foto_05": "page, shot sideways", "foto_06": "crumpled boarding pass"}


def read_cer(repos):
    before, after = {}, {}
    with open(repos / "doc-enhance-ocr/results/hasil_per_citra.csv", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["citra"] in PHOTOS and r["varian"] in ("asli", "lengkap"):
                (before if r["varian"] == "asli" else after)[r["citra"]] = float(r["cer"]) * 100
    return [(k, d, before[k], after[k]) for k, d in PHOTOS.items()]


def ocr(theme, rows):
    H, T = 400, 12.0
    mb, ma = (sum(r[i] for r in rows) / len(rows) for i in (2, 3))
    s = Svg(H, theme, "Character error rate before and after clean-up",
            "; ".join(f"{d}: {b:.1f}% before, {a:.1f}% after" for _, d, b, a in rows) +
            f"; mean: {mb:.1f}% before, {ma:.1f}% after.")

    def draw(g, fs, x0, x1, labels, r):
        X = lambda v: x0 + (x1 - x0) * v / 100
        top, pitch = 84, 46
        g.append(text("character error rate, lower is better", 0, 30, fs, 400, cls="mute"))
        lx = W - 8
        for word, cls in (("after", "acc"), ("before", "")):
            g.append(text(word, lx, 30, fs, 400, anchor="end", cls="ink"))
            lx -= width(word, fs) + r + 10
            g.append(f'<circle cx="{lx:.0f}" cy="{30 - fs * .34:.0f}" r="{r}" ' +
                     ('class="acc"/>' if cls else 'class="s-mute" stroke-width="2.5"/>'))
            lx -= r + 30
        for v in (0, 25, 50, 75, 100):
            g.append(f'<path class="s-line" d="M{X(v):.0f} {top - 26}V{top + pitch * 6 - 18}"/>')
        for i, (k, d, b, a) in enumerate([*rows, ("mean", "mean of six", mb, ma)]):
            mean = k == "mean"
            y = top + pitch * i + (12 if mean else 0)
            if labels or mean:
                g.append(text(d if labels else "mean", 0, y + fs * .34, fs, 600 if mean else 400, cls="ink"))
            else:
                g.append(text(k[-2:], 0, y + fs * .34, fs, 400, cls="mute"))
            xb, xa, sw = X(b), X(a), 6 if mean else 3
            g.append(f'<g style="transform-origin:{xb:.1f}px 0"><path class="s-acc g{i}" stroke-width="{sw}" '
                     f'style="transform-origin:{xb:.1f}px 0" d="M{xb:.1f} {y}H{xa:.1f}"/></g>')
            g.append(f'<circle cx="{xb:.1f}" cy="{y}" r="{r}" class="s-mute on" stroke-width="2.5"/>')
            g.append(f'<g class="d{i}" style="--d:{xb - xa:.1f}px"><circle cx="{xa:.1f}" cy="{y}" r="{r}" class="acc"/></g>')
            worse = a > b
            wt = 600 if mean else 400
            g.append(text(f"{b:.1f}%", xb + (-r - 10 if worse else r + 10), y + fs * .34, fs, wt,
                          anchor="end" if worse else "start", cls="mute"))
            g.append(text(f"{a:.1f}%" + ("  worse" if worse and labels else ""), xa + (r + 10 if worse else -r - 10),
                          y + fs * .34, fs, wt, anchor="start" if worse else "end", cls=f"ink v{i}"))

    draw(s.wide, 23, 400, 1090, True, 9)
    draw(s.narrow, 38, 230, 1030, False, 13)
    for i in range(7):
        t0 = .7 + i * .28 + (.3 if i == 6 else 0)
        t1, tb = t0 + 1.2, T - .7
        s.anim(f".d{i}", T, [(0, "transform:translateX(var(--d))"), (t0, "transform:translateX(var(--d))", INOUT),
                             (t1, "transform:translateX(0px)"), (tb, "transform:translateX(0px)", INOUT),
                             (T, "transform:translateX(var(--d))")])
        s.anim(f".g{i}", T, [(0, "transform:scaleX(0)"), (t0, "transform:scaleX(0)", INOUT), (t1, "transform:scaleX(1)"),
                             (tb, "transform:scaleX(1)", INOUT), (T, "transform:scaleX(0)")])
        s.anim(f".v{i}", T, [(0, "opacity:0"), (t1 - .1, "opacity:0"), (t1 + .25, "opacity:1"), (tb - .2, "opacity:1"),
                             (tb, "opacity:0"), (T, "opacity:0")])
    return s.render()


# ------------------------------------------------------------------ 3. tanjak try-on
def trace_tanjak(path):
    """Outline and fabric lines of the asset, in units of the full image width."""
    im = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    H0, W0 = im.shape[:2]
    _, lab, st, _ = cv2.connectedComponentsWithStats((im[..., 3] > 90).astype(np.uint8))
    i = 1 + int(np.argmax(st[1:, 4]))
    x, y, w, h = st[i][:4]
    k = 560 / w
    size = (560, int(h * k))
    mask = cv2.resize((lab == i).astype(np.uint8)[y:y + h, x:x + w], size, interpolation=cv2.INTER_NEAREST)
    g = cv2.resize(cv2.cvtColor(im[y:y + h, x:x + w, :3], cv2.COLOR_BGR2GRAY), size, interpolation=cv2.INTER_AREA)
    dark = g[mask > 0].mean() < 45
    if dark:  # the Pontianak cloth is nearly black
        g = np.clip((g / max(1, np.percentile(g[mask > 0], 97))) ** .5 * 235, 0, 255).astype(np.uint8)
    g = cv2.bilateralFilter(cv2.createCLAHE(9 if dark else 3, (6, 6)).apply(g), 9, 60, 9)
    e = cv2.Canny(g, *((50, 120) if dark else (80, 180)))
    e[cv2.erode(mask, np.ones((9, 9))) == 0] = 0
    inner, _ = cv2.findContours(e, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    inner = [cv2.approxPolyDP(p[:len(p) // 2 + 1], 1.1, False) for p in inner if cv2.arcLength(p, False) > 90]
    outer, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    outer = [cv2.approxPolyDP(max(outer, key=cv2.contourArea), 1.2, True)]
    return dict(ratio=H0 / W0, outer=outer, inner=inner, k=1 / k / W0, x=x / W0, y=y / W0)


def face_points():
    """Schematic landmark cloud, centred on the face, 1 unit = face width (234 to 454)."""
    p = []
    for i in range(36):
        a = math.tau * i / 36
        x, y = math.sin(a), -math.cos(a)
        p.append((x * .5 * (1 - .13 * max(0, y) ** 2), y * (.68 if y > 0 else .64)))
    for sx in (-1, 1):
        for i in range(12):
            a = math.tau * i / 12
            p.append((sx * .215 + .092 * math.cos(a), -.09 + .036 * math.sin(a)))
        p += [(sx * (.1 + .058 * i), -.205 - .026 * math.sin(math.pi * (i + .6) / 5)) for i in range(5)]
        p += [(sx * .035, .0), (sx * .045, .09), (sx * .085, .145), (sx * .05, .175)]
        p += [(sx * .33, .12), (sx * .27, .27), (sx * .36, .28), (sx * .18, .12), (sx * .13, .5), (sx * .36, .0)]
    p += [(0, -.12), (0, -.03), (0, .06), (0, .135), (0, .185), (0, .52), (0, -.33), (-.17, -.36), (.17, -.36)]
    for i in range(14):
        a = math.tau * i / 14
        p.append((.165 * math.cos(a), .335 + .062 * math.sin(a)))
    p += [(-.09, .335), (0, .335), (.09, .335)]
    return p


def tanjak(theme, assets):
    H, T = 452, 11.0
    s = Svg(H, theme, "Tanjak try-on",
            "Three schematic faces drawn as landmark points. A Bugis, a Pontianak and a Sambas tanjak settle on them, "
            "anchored to landmarks 234, 454 and 10, and follow each head as it tilts.")
    fw, cy = 150, 288
    for j, (label, a, scale, voff) in enumerate(assets):
        cx = 200 + 400 * j
        P = lambda q: (cx + q[0] * fw, cy + q[1] * fw)
        dots = "".join(f"M{x:.1f} {y:.1f}h.01" for x, y in map(P, face_points()))
        l, r, f = P((-.5, 0)), P((.5, 0)), P((0, -.64))
        # same placement as calculate_head_target_points() in TanjakSyn, for a level head
        tw = fw * scale
        th = tw * a["ratio"]
        x0, y0 = f[0] - tw / 2, f[1] + th * voff - th
        k = a["k"] * tw
        ox, oy = x0 + a["x"] * tw, y0 + a["y"] * tw
        outer = contours_path(a["outer"], True, k, ox, oy)
        inner = contours_path(a["inner"], False, k, ox, oy)
        s.body.append(
            f'<g class="h{j}"><path d="{dots}" class="s-mute" stroke-width="4" stroke-linecap="round"/>'
            f'<path class="s-acc a{j}" stroke-width="1.5" d="M{l[0]} {l[1]}H{r[0]}"/>'
            f'<g class="t{j}"><path d="{outer}" class="page"/><path d="{inner}" class="s-mute" stroke-width=".9"/>'
            f'<path d="{outer}" class="s-ink" stroke-width="2.4" stroke-linejoin="round"/></g>'
            + "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" class="acc"/>' for x, y in (l, r, f)) + "</g>")
        s.wide.append(f'<g class="h{j}">' + text("234", l[0] - 14, l[1] + 7, 20, anchor="end", cls="acc")
                      + text("454", r[0] + 14, r[1] + 7, 20, cls="acc")
                      + text("10", f[0] + 12, f[1] + 24, 20, cls="acc halo") + "</g>")
        s.wide.append(text(label, cx, H - 14, 24, 400, anchor="middle", cls="ink"))
        s.narrow.append(text(label, cx, H - 14, 44, 400, anchor="middle", cls="ink"))
        s.css.append(f".h{j}{{transform-origin:{cx}px {cy + 100}px}}")
        amp, per = (5, -4, 6)[j], (6.4, 7.6, 7.0)[j]
        s.anim(f".h{j}", per, [(0, f"transform:rotate({amp}deg)", "cubic-bezier(.45,0,.55,1)"),
                               (per / 2, f"transform:rotate({-amp}deg)", "cubic-bezier(.45,0,.55,1)"),
                               (per, f"transform:rotate({amp}deg)")])
        t0 = .8 + j * .55
        up = "transform:translateY(-70px);opacity:0"
        s.anim(f".t{j}", T, [(0, up), (t0, up, OUT_EASE), (t0 + .9, "transform:translateY(0px);opacity:1"),
                             (T - 1 + j * .15, "transform:translateY(0px);opacity:1", INOUT), (T - .4 + j * .15, up), (T, up)])
    return s.render()


# ------------------------------------------------------------------ 4. door lock
def lock(theme):
    H, T = 330, 13.0
    s = Svg(H, theme, "Smart door lock message flow",
            "A fingerprint event travels from the ESP32 through MQTT to the Go service, is written to an insert only "
            "log and shown on the React dashboard. When MQTT delivers the same event twice, the copy is dropped.")
    xs = [90, 415, 740, 1110]
    names = [("ESP32", "fingerprint reader"), ("Mosquitto", "MQTT, QoS 1"), ("Go service", "event_id check"),
             ("React", "live dashboard")]
    rail, ty = 104, 196
    s.body.append(f'<path class="s-line" stroke-width="2" d="M{xs[0]} {rail}H{xs[3]}M{xs[2]} {rail}V{ty - 10}"/>')
    for x in xs:
        s.body.append(f'<circle cx="{x}" cy="{rail}" r="8" class="s-ink on" stroke-width="2.5"/>')
    for (a, b), x, an in zip(names, xs, ("start", "middle", "middle", "end")):
        ax = {"start": 0, "middle": x, "end": W}[an]
        s.wide += [text(a, ax, 30, 27, 600, anchor=an, cls="ink"), text(b, ax, 62, 21, 400, anchor=an, cls="mute")]
        s.narrow.append(text(a, ax, 52, 44, 600, anchor=an, cls="ink"))

    # access_logs
    for g, fs, x0, w, ph in ((s.wide, 21, 500, 480, 40), (s.narrow, 38, 400, 680, 48)):
        g.append(text("access_logs, insert only", x0, ty + fs * .75, fs, 400, cls="mute"))
        for r in range(2):
            y = ty + 30 + ph * r + (fs - 21) * .8
            g.append(f'<rect x="{x0}" y="{y:.0f}" width="{w}" height="1.5" class="line"/>')
            g.append(f'<g class="row{r}">' + text(f"evt-00{r + 1}", x0, y + ph * .5 + fs * .36, fs, 400, cls="ink")
                     + text("success", x0 + w, y + ph * .5 + fs * .36, fs, 400, anchor="end", cls="ink") + "</g>")
        y = ty + 30 + ph * 2 + (fs - 21) * .8
        g.append(f'<rect x="{x0}" y="{y:.0f}" width="{w}" height="1.5" class="line"/>')

    for i, line in enumerate(("ON CONFLICT (event_id)", "DO NOTHING")):
        s.wide.append(text(line, 0, ty + 58 + i * 34, 23, 400, cls="mute sql"))

    def chip(cls, label, fill="acc"):
        w = width(label, 20) + 26
        return (f'<g class="{cls}"><rect x="{-w / 2:.0f}" y="{rail - 18}" width="{w:.0f}" height="36" rx="4" class="{fill}"/>'
                + text(label, 0, rail + 7, 20, 600, anchor="middle", cls="page") + "</g>")

    s.css.append(".p0,.p1,.p2,.q0,.q2{opacity:0}")
    s.wide += [chip("p0", "evt-001"), chip("p1", "evt-001"), chip("p2", "evt-002"), chip("q0", "evt-001"), chip("q2", "evt-002")]
    for c_ in ("p0", "p1", "p2", "q0", "q2"):
        s.narrow.append(f'<g class="{c_}"><circle cy="{rail}" r="20" class="acc"/></g>')
    at = lambda x, o=1, y=0, sc=1: f"transform:translate({x}px,{y}px) scale({sc});opacity:{o}"

    def trip(cls, t, dup=False):
        fr = [(0, at(xs[0], 0)), (t, at(xs[0], 0)), (t + .2, at(xs[0]), INOUT), (t + 1.0, at(xs[1])),
              (t + 1.25, at(xs[1]), INOUT), (t + 2.05, at(xs[2]))]
        fr += ([(t + 2.45, at(xs[2])), (t + 3.0, at(xs[2], 0, -46))] if dup else
               [(t + 2.3, at(xs[2]), INOUT), (t + 2.8, at(xs[2], 0, 96))])
        s.anim(cls, T, fr + [(T, at(xs[0], 0))])

    def onward(cls, t):
        s.anim(cls, T, [(0, at(xs[2], 0)), (t, at(xs[2], 0)), (t + .1, at(xs[2]), INOUT), (t + .95, at(xs[3] - 20)),
                        (t + 1.3, at(xs[3] - 20)), (t + 1.6, at(xs[3] - 20, 0)), (T, at(xs[2], 0))])

    trip(".p0", .3)
    onward(".q0", 2.7)
    trip(".p1", 4.3, dup=True)
    trip(".p2", 7.8)
    onward(".q2", 10.2)
    s.css.append(".dup{opacity:0}")
    s.wide.append(text("seen before, dropped", xs[2] + 62, rail - 20, 21, 400, cls="acc dup"))
    s.narrow.append(text("duplicate", xs[2] + 34, rail + 58, 38, 400, cls="acc dup"))
    s.anim(".dup", T, [(0, "opacity:0"), (6.4, "opacity:0"), (6.55, "opacity:1"), (8.0, "opacity:1"), (8.3, "opacity:0"), (T, "opacity:0")])
    s.anim(".sql", T, [(0, f"fill:{s.c['mute']}"), (6.4, f"fill:{s.c['mute']}"), (6.55, f"fill:{s.c['acc']}"),
                       (8.0, f"fill:{s.c['acc']}"), (8.3, f"fill:{s.c['mute']}"), (T, f"fill:{s.c['mute']}")])
    for r, t in ((0, 2.95), (1, 10.45)):
        s.anim(f".row{r}", T, [(0, "opacity:0"), (t, "opacity:0"), (t + .3, "opacity:1"), (T - .4, "opacity:1"), (T, "opacity:0")])
    return s.render()


# ------------------------------------------------------------------ 5. room booking
def booking(theme):
    H, T = 300, 10.0
    s = Svg(H, theme, "Room booking with overlap check",
            "A timetable for rooms D21, D22 and Aula FT. A request for D22 from 09:00 to 11:00 overlaps an existing "
            "booking and is refused; the same request at 13:00 is accepted.")
    c = s.c
    x0, hw, top, ph = 150, (W - 150) / 11, 52, 78
    X = lambda h: x0 + (h - 7) * hw
    s.defs.append(f'<pattern id="ht" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                  f'<rect width="4" height="9" fill="{c["acc"]}"/></pattern>')
    for h in range(7, 18):
        s.body.append(f'<path class="s-line" d="M{X(h):.1f} {top - 8}V{top + ph * 3}"/>')
        s.wide.append(text(f"{h:02d}:00", X(h) + 6, 28, 19, 400, cls="mute"))
        if h % 3 == 1:
            s.narrow.append(text(f"{h:02d}", X(h) + 6, 34, 38, 400, cls="mute"))
    for r, name in enumerate(("D21", "D22", "Aula FT")):
        y = top + ph * r
        s.wide.append(text(name, 0, y + ph / 2 + 8, 24, 400, cls="ink"))
        s.narrow.append(text(name.replace(" FT", ""), 0, y + ph / 2 + 13, 40, 400, cls="ink"))
        s.body.append(f'<rect x="0" y="{y + ph - .5}" width="{W}" height="1" class="line"/>')
    box = lambda r, a, b, cls, extra="": (f'<rect x="{X(a) + 2:.1f}" y="{top + ph * r + 10}" width="{(b - a) * hw - 4:.1f}" '
                                          f'height="{ph - 20}" rx="4" class="{cls}" {extra}/>')
    for r, a, b in ((0, 8, 10), (0, 13, 16), (1, 10, 12), (1, 15.5, 17), (2, 7.5, 12), (2, 14, 17)):
        s.body.append(box(r, a, b, "mid", 'opacity=".55"'))
    s.css.append(".no,.ov,.msg{opacity:0}")
    s.body.append('<g class="no">' + box(1, 9, 11, "s-ink", 'stroke-width="3"') + "</g>")
    s.body.append('<g class="ov">' + box(1, 10, 11, "", 'fill="url(#ht)"') + "</g>")
    s.body.append('<g class="ok">' + box(1, 13, 15, "acc") + "</g>")
    s.wide.append(text("overlaps 10:00 to 11:00", X(12) + 14, top + ph * 1.5 + 8, 22, 400, cls="acc halo msg"))
    s.narrow.append(text("overlap", X(12) + 14, top + ph * 1.5 + 13, 40, 400, cls="acc halo msg"))
    up, dn = "transform:translateY(-60px);opacity:0", "transform:translateY(0px);opacity:1"
    s.anim(".no", T, [(0, up), (.5, up, OUT_EASE), (1.2, dn), (3.4, dn, INOUT), (3.9, up), (T, up)])
    s.anim(".ov", T, [(0, "opacity:0"), (1.3, "opacity:0"), (1.4, "opacity:1"), (3.4, "opacity:1"), (3.7, "opacity:0"), (T, "opacity:0")])
    s.anim(".msg", T, [(0, "opacity:0"), (1.4, "opacity:0"), (1.6, "opacity:1"), (3.4, "opacity:1"), (3.7, "opacity:0"), (T, "opacity:0")])
    s.anim(".ok", T, [(0, up), (4.3, up, OUT_EASE), (5.0, dn), (T - .6, dn), (T - .1, "transform:translateY(0px);opacity:0"), (T, up)])
    return s.render()


# ------------------------------------------------------------------ 6. water sort
# Puzzle and answer produced by solveBFS() from AdjiePrasetya.github.io (0-based tube indices).
PUZZLE = [[2, 1, 2, 2], [0, 0, 1, 1], [1, 0, 2, 0], [], []]
MOVES = [(0, 3), (1, 0), (2, 1), (2, 3), (2, 1), (0, 2), (0, 3)]
EXPANDED = 538


def water(theme):
    H, T0, DT = 330, 1.2, 1.15
    T = T0 + DT * len(MOVES) + 3.2
    s = Svg(H, theme, "Water sort solver",
            f"Five tubes and three liquids, sorted in {len(MOVES)} pours by breadth first search.")
    tw, uh, base = 86, 50, 306
    tx = [4 + i * 132 for i in range(5)]
    fills = ["acc", "ink", "mid"]
    state, units = [], []
    for i, tube in enumerate(PUZZLE):
        state.append([])
        for col in tube:
            u = dict(col=col, start=(i, len(state[i])), pos=(i, len(state[i])), fr=[])
            state[i].append(u)
            units.append(u)
    place = lambda p: (tx[p[0]] + 7, base - 7 - uh * (p[1] + 1))
    for m, (a, b) in enumerate(MOVES):
        t = T0 + m * DT
        col = state[a][-1]["col"]
        assert not state[b] or state[b][-1]["col"] == col
        k = 0
        while state[a] and state[a][-1]["col"] == col and len(state[b]) < 4:
            u = state[a].pop()
            q = (b, len(state[b]))
            state[b].append(u)
            u["fr"].append((t + k * .07, u["pos"], q))
            u["pos"] = q
            k += 1
    assert all(not t or (len(t) == 4 and len({u["col"] for u in t}) == 1) for t in state), "not solved"

    for i, u in enumerate(units):
        fx, fy = place(u["pos"])  # static state = solved
        s.body.append(f'<rect class="u{i} {fills[u["col"]]}" x="{fx}" y="{fy}" width="{tw - 14}" height="{uh - 3}" rx="3"/>')
        tr = lambda x, y: f"transform:translate({x - fx:.0f}px,{y - fy:.0f}px)"
        sx, sy = place(u["start"])
        fr = [(0, tr(sx, sy))]
        for t, p, q in u["fr"]:
            (px, py), (qx, qy) = place(p), place(q)
            fr += [(t, tr(px, py), "ease-in"), (t + .28, tr(px, 8), "ease-in-out"), (t + .62, tr(qx, 8), "ease-in"),
                   (t + .92, tr(qx, qy))]
        s.anim(f".u{i}", T, fr + [(T - .7, tr(fx, fy), INOUT), (T, tr(sx, sy))])
    for x in tx:
        s.body.append(f'<path class="s-mute" stroke-width="2.5" d="M{x} {base - 4 * uh - 22}V{base - 8}a8 8 0 0 0 8 8H{x + tw - 8}a8 8 0 0 0 8 -8V{base - 4 * uh - 22}"/>')

    rx = 730
    s.wide.append(text("breadth-first search", rx, 100, 22, 400, cls="mute"))
    s.wide.append(text(f"{len(MOVES)} pours, {EXPANDED} states searched", rx, 134, 27, 600, cls="ink"))
    s.narrow.append(text(f"{len(MOVES)} pours", rx, 120, 60, 600, cls="ink"))
    s.narrow.append(text(f"{EXPANDED} states", rx, 180, 44, 400, cls="mute"))
    for m, (a, b) in enumerate(MOVES):
        lab = f"{a + 1} › {b + 1}"
        s.wide.append(text(lab, rx + (m % 4) * 112, 200 + (m // 4) * 48, 30, 400, cls=f"ink m{m}"))
        s.narrow.append(text(lab, rx + (m % 4) * 118, 246 + (m // 4) * 58, 44, 400, cls=f"ink m{m}"))
        t, c = T0 + m * DT, s.c
        s.anim(f".m{m}", T, [(0, f"fill:{c['mid']}"), (t, f"fill:{c['mid']}"), (t + .05, f"fill:{c['acc']}"),
                             (t + .95, f"fill:{c['acc']}"), (t + 1.2, f"fill:{c['ink']}"), (T - .7, f"fill:{c['ink']}"),
                             (T, f"fill:{c['mid']}")])
    return s.render()


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repos", type=Path, required=True)
    repos = ap.parse_args().repos.resolve()
    sys.path.insert(0, str(repos / "doc-enhance-ocr"))
    from src.pipeline import Params, enhance

    res = enhance(cv2.cvtColor(photograph(), cv2.COLOR_GRAY2BGR), Params())
    stages, angle = dict(res.stages), res.info["deskew_angle"]

    db = sqlite3.connect(f"{(repos / 'TanjakSyn/database/tanjaksyn.db').as_uri()}?mode=ro", uri=True)
    cfg = {f: (sc, v) for f, sc, v in db.execute("select file, scale, v_offset from tanjak where is_active = 1")}
    assets = []
    for n in ("bugis", "pontianak", "sambas"):
        f = f"tanjak_lipatan_{n}.png"
        assets.append((n.title(), trace_tanjak(repos / "TanjakSyn/tanjak_assets" / f), *cfg.get(f, (2.6, .35))))
    rows = read_cer(repos)

    OUT.mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        for name, svg in (("hero", hero(theme, stages, angle)), ("ocr", ocr(theme, rows)), ("tanjak", tanjak(theme, assets)),
                          ("lock", lock(theme)), ("booking", booking(theme)), ("water", water(theme))):
            p = OUT / f"{name}-{theme}.svg"
            p.write_text(svg, encoding="utf-8", newline="\n")
            print(f"{p.name:20} {p.stat().st_size / 1024:7.0f} KB")
    print(f"detected skew {angle:.1f}")


if __name__ == "__main__":
    main()
