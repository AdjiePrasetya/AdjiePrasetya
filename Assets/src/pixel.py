"""Tiny pixel-art toolkit: a canvas, a 5x7 font and an animated SVG wrapper."""
import base64
import io

import numpy as np
from PIL import Image

# Classic 5x7 LCD font, one byte per column, top bit first row.
_F = """00000000 00005F0000 0007000700 147F147F14 242A7F2A12 2313086462 3649562050 0008070300 001C224100 0041221C00
2A1C7F1C2A 08083E0808 0080703000 0808080808 0000606000 2010080402 3E5149453E 00427F4000 7249494946 2141494D33
1814127F10 2745454539 3C4A494931 4121110907 3649494936 464949291E 0000140000 0040340000 0008142241 1414141414
0041221408 0201590906 3E415D594E 7E1111117E 7F49494936 3E41414122 7F4141413E 7F49494941 7F09090901 3E41415173
7F0808087F 00417F4100 2040413F01 7F08142241 7F40404040 7F021C027F 7F0408107F 3E4141413E 7F09090906 3E4151215E
7F09192946 2649494932 03017F0103 3F4040403F 1F2040201F 3F4038403F 6314081463 0304780403 6159494D43 007F414141
0204081020 004141417F 0402010204 4040404040 0003070800 2054547840 7F28444438 3844444428 384444287F 3854545418
00087E0902 18A4A49C78 7F08040478 00447D4000 2040403D00 7F10284400 00417F4000 7C04780478 7C08040478 3844444438
FC18242418 18242418FC 7C08040408 4854545424 04043F4424 3C4040207C 1C2040201C 3C4030403C 4428102844 4C9090907C
4464544C44""".split()


def glyph(ch):
    cols = list(bytes.fromhex(_F[ord(ch) - 32].zfill(10)))
    if ch == " ":
        return np.zeros((8, 3), bool)
    while cols[0] == 0:
        cols.pop(0)
    while cols[-1] == 0:
        cols.pop()
    return np.array([[c >> r & 1 for c in cols] for r in range(8)], bool)


def text_mask(s, k=1):
    parts = []
    for ch in s:
        parts += [glyph(ch), np.zeros((8, 1), bool)]
    return np.kron(np.hstack(parts[:-1]), np.ones((k, k), bool))


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + .5) / 16


class Px:
    def __init__(self, w, h, fill=None):
        self.w, self.h = w, h
        self.a = np.zeros((h, w, 4), np.uint8)
        if fill:
            self.a[:] = (*rgb(fill), 255)

    def rect(self, x, y, w, h, c):
        x, y = int(x), int(y)
        self.a[max(0, y):max(0, y + int(h)), max(0, x):max(0, x + int(w))] = (*rgb(c), 255)
        return self

    def dot(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.a[int(y), int(x)] = (*rgb(c), 255)
        return self

    def line(self, x0, y0, x1, y1, c, t=1):
        n = int(max(abs(x1 - x0), abs(y1 - y0), 1))
        for i in range(n + 1):
            self.rect(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), t, t, c)
        return self

    def mask(self, m, c, x=0, y=0):
        h, w = m.shape
        x0, y0, x1, y1 = max(0, x), max(0, y), min(self.w, x + w), min(self.h, y + h)
        if x1 > x0 and y1 > y0:
            self.a[y0:y1, x0:x1][m[y0 - y:y1 - y, x0 - x:x1 - x]] = (*rgb(c), 255)
        return self

    def oval(self, cx, cy, rx, ry, c, ring=0):
        y, x = np.mgrid[0:self.h, 0:self.w]
        m = ((x - cx) / (rx + .3)) ** 2 + ((y - cy) / (ry + .3)) ** 2 <= 1
        if ring:
            m &= ((x - cx) / max(.1, rx - ring + .3)) ** 2 + ((y - cy) / max(.1, ry - ring + .3)) ** 2 > 1
        return self.mask(m, c)

    def text(self, s, x, y, c, k=1, shadow=None, center=False):
        m = text_mask(s, k)
        x = int(x - m.shape[1] / 2) if center else x
        if shadow:
            self.mask(m, shadow, x + k, y + k)
        return self.mask(m, c, x, y)

    def sprite(self, rows, cmap, x, y):
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch in cmap:
                    self.dot(x + i, y + j, cmap[ch])
        return self

    def ramp(self, v, stops):
        """v in 0..1 per pixel, ordered-dithered between palette stops."""
        h, w = v.shape
        t = np.clip(v, 0, 1) * (len(stops) - 1)
        i = np.floor(t).astype(int)
        i += (t - i) > np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
        pal = np.array([(*rgb(c), 255) for c in stops], np.uint8)
        self.a[:h, :w] = pal[np.clip(i, 0, len(stops) - 1)]
        return self

    def paste(self, im, x, y):
        a = np.asarray(im.convert("RGBA"))
        m = a[..., 3] > 127
        h, w = m.shape
        self.a[y:y + h, x:x + w][m] = np.dstack([a[..., :3], np.full(m.shape, 255, np.uint8)])[m]
        return self

    def uri(self, k):
        im = Image.fromarray(self.a).resize((self.w * k, self.h * k), Image.NEAREST)
        solid = im.getchannel("A").getextrema()[0] == 255
        colours = len(im.getcolors(1 << 24))
        im = im.convert("RGB").quantize(min(256, colours), dither=0) if solid else im
        b = io.BytesIO()
        im.save(b, "PNG", optimize=True)
        return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


class Scene:
    """Layers of pixel art in canvas units, scaled k times, animated with CSS keyframes."""

    def __init__(self, w, h, k, title):
        self.w, self.h, self.k, self.title = w, h, k, title
        self.body, self.css, self.motion, self.n = [], [], [], 0

    def add(self, px, x=0, y=0, cls=""):
        self.body.append(f'<image class="{cls}" x="{x}" y="{y}" width="{px.w}" height="{px.h}" href="{px.uri(self.k)}"/>')

    def raw(self, s):
        self.body.append(s)

    def anim(self, cls, total, frames, ease="steps(1,end)", delay=0):
        """frames: (second, props[, easing]) ; default easing jumps from frame to frame."""
        name = f"a{self.n}"
        self.n += 1
        ks = "".join(f"{f[0] / total * 100:.2f}%{{{f[1]}" + (f";animation-timing-function:{f[2]}" if len(f) > 2 else "") + "}"
                     for f in frames)
        self.motion.append(f"@keyframes {name}{{{ks}}}.{cls}{{animation:{name} {total}s {ease} {delay}s infinite both}}")

    def show(self, cls, total, spans, delay=0):
        """Visible only during the given (start, end) spans."""
        fr = [(0, f"opacity:{int(any(a <= 0 for a, _ in spans))}")]
        for a, b in spans:
            fr += ([(a, "opacity:1")] if a > 0 else []) + ([(b, "opacity:0")] if b < total else [])
        self.anim(cls, total, fr + [(total, fr[-1][1])], delay=delay)

    def save(self, path, radius=0):
        W, H = self.w * self.k, self.h * self.k
        clip = f'<clipPath id="f"><rect width="{self.w}" height="{self.h}" rx="{radius}"/></clipPath>'
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{self.title}">'
               f"<title>{self.title}</title><style>image{{image-rendering:pixelated}}{''.join(self.css)}"
               f"@media (prefers-reduced-motion:no-preference){{{''.join(self.motion)}}}</style><defs>{clip}</defs>"
               f'<g transform="scale({self.k})" shape-rendering="crispEdges"><g clip-path="url(#f)">{"".join(self.body)}</g></g></svg>')
        path.write_text(svg, encoding="utf-8", newline="\n")
        print(f"{path.name:18}{path.stat().st_size / 1024:6.0f} KB")
