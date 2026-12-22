"""Project cards, link buttons and the divider, in the same pixel style as the banner."""
import numpy as np
from PIL import Image, ImageEnhance

from pixel import Px, Scene

W, H, AX = 210, 84, 108            # card canvas; art starts at AX
CREAM, AMBER, CORAL, INK = "#FFF0C7", "#FFC45C", "#F2683F", "#0A1A24"


def card(title, lines, sub, stops, label):
    s = Scene(W, H, 4, label)
    y = np.repeat(np.linspace(0, 1, H)[:, None], W, 1)
    bg = Px(W, H).ramp(y, stops)
    k = 0 if len(lines) == 2 else 8
    for i, t in enumerate(lines):
        bg.text(t, 10, 16 + k + i * 18, CREAM, 2, shadow=stops[0])
    bg.text(sub, 11, 67, stops[0]).text(sub, 10, 66, AMBER)
    s.bg = bg
    return s


# ---------------------------------------------------------------- document OCR
def paper(seed, dirty):
    p, rng = Px(46, 60, "#EFE8D4"), np.random.default_rng(seed)
    p.rect(6, 7, 22, 3, INK)
    for r in range(8):
        x = 6
        while x < 38:
            w = int(rng.integers(3, 9))
            p.rect(x, 15 + r * 5, min(w, 40 - x), 2, "#38454C")
            x += w + 2
    if dirty:
        y, x = np.mgrid[0:60, 0:46]
        shade = 1 - .62 * np.clip((x + y * .7 - 18) / 62, 0, 1) + rng.normal(0, .09, (60, 46))
        p.a[..., :3] = (np.clip(p.a[..., :3] * shade[..., None], 0, 255) // 24 * 24).astype(np.uint8)
    return p


def ocr(path):
    stops = ["#0A222C", "#0E303B", "#15444E", "#1D5A62"]
    s = card("ocr", ["Document", "OCR"], "OpenCV, Tesseract", stops,
             "Document OCR: a scan line turns a dark, tilted page into a clean, level one")
    a, b = Px(W, H), Px(W, H)
    a.a[:] = b.a[:] = s.bg.a
    im = Image.fromarray(paper(2, True).a).rotate(-13, Image.NEAREST, expand=True)
    a.paste(im, 154 - im.width // 2, 42 - im.height // 2)
    b.rect(134, 15, 46, 60, "#071820").paste(Image.fromarray(paper(2, False).a), 131, 12)
    s.add(a)
    T = 8
    s.raw(f'<clipPath id="r"><rect class="rv" width="{W}" height="{H}"/></clipPath><g clip-path="url(#r)">')
    s.add(b)
    s.raw(f'</g><rect class="bar" x="{AX + 6}" y="0" width="80" height="2" fill="{CORAL}"/>')
    s.css.append(".bar{opacity:0}")
    s.anim("rv", T, [(0, "transform:scaleY(0)"), (1.6, "transform:scaleY(0)", "steps(42)"), (3.4, "transform:scaleY(1)"),
                     (7.4, "transform:scaleY(1)"), (7.5, "transform:scaleY(0)"), (T, "transform:scaleY(0)")])
    s.anim("bar", T, [(0, "opacity:0;transform:translateY(0px)"), (1.6, "opacity:1;transform:translateY(0px)", "steps(42)"),
                      (3.4, "opacity:1;transform:translateY(84px)"), (3.45, "opacity:0;transform:translateY(84px)"),
                      (T, "opacity:0;transform:translateY(0px)")])
    s.save(path, 3)


# ---------------------------------------------------------------- tanjak
def tanjak(path, repos):
    stops = ["#2B0B14", "#3A0F1B", "#4E1624", "#65202E"]
    s = card("tanjak", ["TanjakSyn"], "MediaPipe, Flask", stops, "TanjakSyn: a red and gold tanjak settles on a portrait")
    for y in range(-6, H, 14):
        for x in range(AX + 14, W + 8, 14):
            for d in range(4):
                for sx, sy in ((d, 3 - d), (-d, 3 - d), (d, d - 3), (-d, d - 3)):
                    s.bg.dot(x + sx + (7 if (y // 14) % 2 else 0), y + sy, "#7E3034")
    cx, sk, dk = 160, "#C98D61", "#A86F49"
    p = s.bg
    p.oval(cx, 92, 31, 21, "#1E4A44").rect(cx - 5, 66, 11, 12, dk)
    p.rect(cx - 1, 74, 3, 10, AMBER).rect(cx - 7, 72, 15, 2, "#2C645B")
    p.oval(cx - 16, 52, 3, 4, dk).oval(cx + 16, 52, 3, 4, dk).oval(cx, 52, 15, 19, sk)
    p.oval(cx, 36, 16, 8, "#17120F")
    for sx in (-1, 1):
        p.rect(cx + sx * 7 - 2, 47, 5, 1, "#17120F").rect(cx + sx * 7 - 1, 50, 3, 3, "#17120F").dot(cx + sx * 7, 50, CREAM)
    p.rect(cx, 53, 1, 4, dk).rect(cx - 1, 57, 3, 1, dk).rect(cx - 4, 62, 9, 1, "#8A4A3A").rect(cx - 3, 63, 7, 1, "#B9685A")
    p.dot(cx - 5, 61, "#8A4A3A")
    p.dot(cx + 5, 61, "#8A4A3A")
    s.add(p)
    im = Image.open(repos / "TanjakSyn/tanjak_assets/tanjak_lipatan_sambas.png").convert("RGBA")
    al = np.asarray(im)[..., 3] > 128
    ys, xs = np.where(al[:, :int(al.shape[1] * .8)])
    im = im.crop((int(np.percentile(xs, .02)), ys.min(), int(np.percentile(xs, 99.98)), ys.max()))
    im = im.resize((40, round(40 * im.height / im.width)), Image.BOX)
    al = np.asarray(im)[..., 3] > 110
    col = ImageEnhance.Contrast(ImageEnhance.Brightness(im.convert("RGB")).enhance(1.18)).enhance(1.2)
    col = np.asarray(col.quantize(14, dither=0).convert("RGB"))
    t, pad = Px(im.width + 2, im.height + 2), np.pad(al, 1)
    rim = pad | np.roll(pad, 1, 0) | np.roll(pad, -1, 0) | np.roll(pad, 1, 1) | np.roll(pad, -1, 1)
    t.mask(rim, "#14060A")
    t.a[1:-1, 1:-1, :3][al] = col[al]
    s.add(t, cx - 21, 43 - im.height, "hat")
    T = 7
    s.anim("hat", T, [(0, "transform:translateY(-46px)"), (1, "transform:translateY(-46px)", "steps(16)"), (2.1, "transform:translateY(2px)"),
                      (2.25, "transform:translateY(0px)"), (6.3, "transform:translateY(0px)", "steps(12)"), (T, "transform:translateY(-46px)")])
    s.save(path, 3)


# ---------------------------------------------------------------- door lock
def lock(path):
    stops = ["#0B1230", "#111B42", "#192757", "#22356C"]
    s = card("lock", ["Smart", "Door Lock"], "Go, MQTT, React", stops,
             "Smart Door Lock: a fingerprint turns the light green and the server room door opens")
    s.bg.rect(0, 76, W, 8, "#0B1230")
    s.bg.rect(126, 12, 42, 64, "#070C22").rect(124, 10, 46, 2, "#4A5F99").rect(124, 10, 2, 66, "#4A5F99").rect(168, 10, 2, 66, "#4A5F99")
    for r in range(8):                                           # server rack behind the door
        s.bg.rect(131, 14 + r * 7, 32, 5, "#1C2C52").rect(133, 16 + r * 7, 12, 1, "#3B5288")
    s.bg.rect(180, 30, 17, 26, "#2B3C6E").rect(181, 31, 15, 24, "#141E40")
    s.add(s.bg)
    for r in range(8):
        for c in range(3):
            s.raw(f'<rect class="b{(r * 3 + c) % 4}" x="{150 + c * 4}" y="{16 + r * 7}" width="2" height="1" fill="{("#6FE3B4", AMBER, "#6FE3B4")[c]}"/>')
    for i in range(4):
        s.anim(f"b{i}", 1.1 + i * .37, [(0, "opacity:1"), (.5 + i * .1, "opacity:.15"), (1.1 + i * .37, "opacity:1")])
    d = Px(42, 64, "#5C6FA8").rect(0, 0, 42, 1, "#8496C9").rect(0, 0, 1, 64, "#8496C9").rect(41, 0, 1, 64, "#3A4A7D")
    d.rect(6, 7, 30, 20, "#4A5C93").rect(6, 34, 30, 23, "#4A5C93").rect(6, 7, 30, 1, "#3A4A7D").rect(6, 34, 30, 1, "#3A4A7D")
    d.rect(35, 30, 4, 2, "#E9E1CF").rect(36, 32, 2, 3, "#B9B09A")
    s.raw('<g class="dr">')
    s.add(d, 126, 12)
    s.raw("</g>")
    f = Px(11, 13)
    for r in (5, 3, 1):
        f.oval(5, 6, r, r + 1, "#8FA6DE", ring=1)
    f.rect(5, 6, 1, 7, "#8FA6DE")
    s.add(f, 183, 34)
    s.raw(f'<rect x="185" y="50" width="7" height="2" fill="{CORAL}"/><rect class="ok" x="185" y="50" width="7" height="2" fill="#6FE3B4"/>'
          f'<rect class="fs" x="182" y="33" width="13" height="1" fill="{CREAM}"/>')
    T = 8
    s.css.append(".dr{transform-origin:126px 0;transform:scaleX(.24)}.fs{opacity:0}")
    s.show("ok", T, [(2.4, 7)])
    s.anim("fs", T, [(0, "opacity:0;transform:translateY(0px)"), (1, "opacity:1;transform:translateY(0px)", "steps(14)"),
                     (1.7, "opacity:1;transform:translateY(14px)", "steps(14)"), (2.4, "opacity:0;transform:translateY(0px)"), (T, "opacity:0")])
    s.anim("dr", T, [(0, "transform:scaleX(1)"), (2.7, "transform:scaleX(1)", "steps(8)"), (3.5, "transform:scaleX(.24)"),
                     (6.6, "transform:scaleX(.24)", "steps(8)"), (7.4, "transform:scaleX(1)"), (T, "transform:scaleX(1)")])
    s.save(path, 3)


# ---------------------------------------------------------------- faculty rooms
def rooms(path):
    stops = ["#1C1F33", "#3A2C3F", "#6E4144", "#B4624A"]
    s = card("rooms", ["SIPBMN-FT"], "PHP, MySQL", stops, "SIPBMN-FT: seventeen rooms light up one by one in a faculty building")
    b, wall = s.bg, "#141726"
    b.rect(0, 76, W, 8, "#10121E")
    b.rect(118, 28, 84, 48, wall).rect(114, 25, 92, 3, "#262B42").rect(150, 17, 20, 8, wall).rect(147, 15, 26, 2, "#262B42")
    b.text("FT", 160, 17, AMBER, center=True).rect(190, 9, 1, 16, "#262B42").rect(191, 9, 8, 3, "#D8412F").rect(191, 12, 8, 3, CREAM)
    wins = [(123 + c * 13, y) for y in (32, 46) for c in range(6)] + [(123 + c * 13, 60) for c in (0, 1, 3, 4, 5)]
    for x, y in wins:
        b.rect(x, y, 8, 9, "#262B42").rect(x + 1, y + 1, 6, 7, "#1B2033")
    b.rect(149, 60, 8, 16, "#262B42").rect(150, 61, 6, 15, "#3A2C3F")
    s.add(b)
    T, order = 11, np.random.default_rng(4).permutation(17)
    for i, j in enumerate(order):
        x, y = wins[j]
        s.raw(f'<g class="w{i}"><rect x="{x + 1}" y="{y + 1}" width="6" height="7" fill="{AMBER}"/><rect x="{x + 1}" y="{y + 1}" width="6" height="2" fill="{CREAM}"/>'
              f'<rect x="{x + 4}" y="{y + 1}" width="1" height="7" fill="#8A5530"/></g>')
        s.show(f"w{i}", T, [(.6 + i * .34, 9.6 + i * .06)])
    s.save(path, 3)


# ---------------------------------------------------------------- water sort
# Puzzle and answer from solveBFS() in AdjiePrasetya.github.io (0-based tubes).
PUZZLE = [[2, 1, 2, 2], [0, 0, 1, 1], [1, 0, 2, 0], [], []]
MOVES = [(0, 3), (1, 0), (2, 1), (2, 3), (2, 1), (0, 2), (0, 3)]


def water(path):
    stops = ["#08251F", "#0C332A", "#124538", "#1A5A48"]
    s = card("water", ["Water", "Sort"], "BFS solver, JS", stops, "Water Sort: seven pours sort three colours, as found by the solver")
    s.add(s.bg)
    cols = [("#F2683F", "#FF9468"), ("#FFC45C", "#FFE199"), ("#58C7C0", "#96E6DF")]
    tx, base, uh, tw = [114 + i * 19 for i in range(5)], 73, 11, 14
    state, units = [], []
    for i, t in enumerate(PUZZLE):
        state.append([dict(c=c, start=(i, j), pos=(i, j), fr=[]) for j, c in enumerate(t)])
        units += state[-1]
    at = lambda p: (tx[p[0]] + 2, base - 2 - uh * (p[1] + 1))
    T0, DT = .8, .95
    T = T0 + DT * len(MOVES) + 2.4
    for m, (a, b) in enumerate(MOVES):
        t, c, k = T0 + m * DT, state[a][-1]["c"], 0
        assert not state[b] or state[b][-1]["c"] == c
        while state[a] and state[a][-1]["c"] == c and len(state[b]) < 4:
            u = state[a].pop()
            q = (b, len(state[b]))
            state[b].append(u)
            u["fr"].append((t + k * .06, u["pos"], q))
            u["pos"], k = q, k + 1
    assert all(len({u["c"] for u in t}) <= 1 and len(t) in (0, 4) for t in state)
    for i, u in enumerate(units):
        fx, fy = at(u["pos"])
        tr = lambda p, y=None: f"transform:translate({at(p)[0] - fx}px,{(at(p)[1] if y is None else y) - fy}px)"
        s.raw(f'<g class="u{i}"><rect x="{fx}" y="{fy}" width="{tw - 4}" height="{uh}" fill="{cols[u["c"]][0]}"/>'
              f'<rect x="{fx + 1}" y="{fy}" width="1" height="{uh}" fill="{cols[u["c"]][1]}"/></g>')
        fr = [(0, tr(u["start"]))]
        for t, p, q in u["fr"]:
            fr += [(t, tr(p), "steps(6)"), (t + .24, tr(p, 9), "steps(6)"), (t + .5, tr(q, 9), "steps(6)"), (t + .76, tr(q))]
        s.anim(f"u{i}", T, fr + [(T - .4, tr(u["pos"])), (T - .35, tr(u["start"])), (T, tr(u["start"]))])
    g = Px(W, H)
    for x in tx:
        g.rect(x, 24, 1, 48, "#BFE3D6").rect(x + tw - 1, 24, 1, 48, "#BFE3D6").rect(x + 1, 72, tw - 2, 1, "#BFE3D6")
        g.rect(x - 1, 23, 3, 1, "#BFE3D6").rect(x + tw - 2, 23, 3, 1, "#BFE3D6")
    s.add(g)
    s.save(path, 3)


# ---------------------------------------------------------------- coffee shop POS
def kasir(path):
    stops = ["#21130D", "#321D13", "#472A1B", "#613B25"]
    s = card("kasir", ["Kasir", "Pintar"], "Java, SQLite", stops, "Kasir Pintar: a coffee cup steams beside a till printing a receipt")
    b = s.bg
    b.rect(0, 76, W, 8, "#1A0E09").rect(0, 76, W, 1, "#8A5530")
    # cup
    b.rect(122, 56, 24, 14, "#EFE8D4").rect(124, 70, 20, 3, "#D9CFB6").rect(122, 56, 24, 2, "#3B2013").rect(146, 59, 5, 2, "#EFE8D4")
    b.rect(149, 61, 2, 5, "#EFE8D4").rect(146, 65, 5, 2, "#EFE8D4").rect(118, 73, 32, 3, "#CFC4A8").rect(122, 58, 2, 12, "#FFFFFF")
    # till
    b.rect(160, 54, 42, 22, "#2F4A50").rect(160, 54, 42, 2, "#5B868C").rect(164, 68, 34, 2, "#1C2E33")
    for r in range(2):
        for c in range(5):
            b.rect(165 + c * 7, 59 + r * 4, 5, 2, "#8FB9BC" if (r + c) % 4 else CORAL)
    s.add(b)
    rc = Px(24, 40, "#F7F1E1").text("KOPI", 12, 3, INK, center=True)
    for y, w in ((14, 12), (18, 9), (22, 14), (26, 7)):
        rc.rect(3, y, w, 1, "#7C746A").rect(18, y, 3, 1, "#7C746A")
    rc.rect(3, 30, 18, 1, INK).rect(3, 33, 8, 2, INK).rect(14, 33, 7, 2, INK)
    s.raw(f'<clipPath id="r"><rect x="160" y="0" width="42" height="55"/></clipPath><g clip-path="url(#r)"><g class="rc">')
    s.add(rc, 169, 16)
    s.raw("</g></g>")
    s.raw(f'<rect x="166" y="54" width="30" height="1" fill="{INK}"/>')
    T = 7
    s.anim("rc", T, [(0, "transform:translateY(40px)"), (.8, "transform:translateY(40px)", "steps(14)"), (3.4, "transform:translateY(0px)"),
                     (6.2, "transform:translateY(0px)", "steps(5)"), (6.6, "transform:translateY(-52px)"), (6.62, "transform:translateY(40px)"),
                     (T, "transform:translateY(40px)")])
    for i, pts in enumerate((((128, 50), (129, 46), (128, 42), (127, 38)), ((134, 51), (133, 47), (134, 43), (135, 39)),
                             ((140, 50), (141, 46), (140, 42), (139, 38)))):
        s.raw(f'<g class="sm{i}">' + "".join(f'<rect x="{x}" y="{y}" width="1" height="3" fill="{CREAM}" opacity="{.75 - j * .16}"/>'
                                             for j, (x, y) in enumerate(pts)) + "</g>")
        s.anim(f"sm{i}", 2.1, [(0, "transform:translateY(2px);opacity:.3"), (.5 + i * .15, "transform:translateY(0px);opacity:1"),
                               (1.2 + i * .15, "transform:translateY(-2px);opacity:.6"), (2.1, "transform:translateY(2px);opacity:.3")])
    s.save(path, 3)


# ---------------------------------------------------------------- road damage
def road(path):
    stops = ["#14171F", "#20252F", "#2E3541", "#404957"]
    s = card("road", ["Road", "Damage"], "YOLO, in progress", stops, "Road damage: potholes roll by and a detector frames each one")
    b = s.bg
    b.rect(124, 0, 76, H, "#1F4A3A").rect(130, 0, 64, H, "#4A4F58").rect(130, 0, 2, H, "#C9C4B4").rect(192, 0, 2, H, "#C9C4B4")
    s.add(b)
    s.raw(f'<clipPath id="r"><rect x="124" y="0" width="76" height="{H}"/></clipPath><g clip-path="url(#r)"><g class="rd">')
    L = 126                                                      # one loop of road, drawn twice
    p = Px(76, L * 2)
    for k in range(2):
        r = np.random.default_rng(6)
        for _ in range(120):
            p.rect(r.integers(9, 66), k * L + r.integers(0, L), int(r.integers(1, 3)), 1, "#565C66" if r.random() < .5 else "#40454E")
        for y in range(4, L, 21):
            p.rect(37, k * L + y, 3, 11, AMBER)
        for x, y in ((2, 20), (70, 60), (1, 96)):
            p.rect(x, k * L + y, 3, 3, "#3E8C6C").rect(x + 1, k * L + y - 1, 1, 5, "#3E8C6C")
    holes = ((19, 26, 9, 6), (55, 70, 8, 5), (22, 108, 6, 5))
    for k in range(2):
        for x, y, rx, ry in holes:
            p.oval(x, k * L + y, rx, ry, "#2A2E35").oval(x, k * L + y, rx - 2, ry - 2, "#14171C").oval(x + 1, k * L + y + 1, max(1, rx - 5), max(1, ry - 4), "#33506A")
    s.add(p, 124, -L)
    T = 7
    for i, (x, y, rx, ry) in enumerate(holes):
        for k in range(2):
            q, w, h = Px(2 * rx + 8, 2 * ry + 8), 2 * rx + 8, 2 * ry + 8
            for cx, sx in ((0, 1), (w - 1, -1)):
                for cy, sy in ((0, 1), (h - 1, -1)):
                    for d in range(5):
                        q.dot(cx + sx * d, cy, CORAL)
                        q.dot(cx, cy + sy * d, CORAL)
            s.add(q, 124 + x - rx - 4, -L + k * L + y - ry - 4, f"d{i}{k}")
            # visible once the hole has come far enough into view
            on = [t / 20 for t in range(T * 20) if 14 < -L + k * L + y + L * t / 20 / T < H + 8]
            s.show(f"d{i}{k}", T, [(min(on), max(on) + .05)] if on else [])
    s.raw("</g></g>")
    s.anim("rd", T, [(0, "transform:translateY(0px)", f"steps({L})"), (T, f"transform:translateY({L}px)")])
    s.save(path, 3)


# ---------------------------------------------------------------- portfolio site
def site(path):
    stops = ["#0E1B2E", "#15294A", "#1E3A62", "#2A4F7E"]
    s = card("site", ["Portfolio"], "Go, HTML, CSS", stops, "Portfolio: a web page builds itself and a cursor clicks the button")
    b = s.bg
    b.rect(118, 13, 84, 62, "#081120").rect(115, 10, 84, 62, "#E9E1CF").rect(115, 10, 84, 8, "#2B3C5E")
    for i, c in enumerate((CORAL, AMBER, "#6FE3B4")):
        b.rect(118 + i * 5, 13, 3, 3, c)
    b.rect(136, 12, 58, 4, "#4A5F8C").rect(116, 18, 82, 53, "#F7F1E1")
    s.add(b)
    T = 8
    av = Px(18, 18).rect(0, 0, 18, 18, "#8FB9BC").oval(8, 9, 4, 5, "#CF9468").rect(4, 3, 10, 3, "#17120F").rect(3, 14, 12, 4, "#26343C").rect(5, 8, 3, 2, INK).rect(10, 8, 3, 2, INK)
    s.add(av, 120, 22, "e0")
    parts = [(142, 24, 40, 4, INK), (142, 31, 50, 2, "#A79D8C"), (142, 35, 44, 2, "#A79D8C"), (120, 55, 22, 13, "#D97A55"), (146, 55, 22, 13, "#4A8FA8"), (172, 55, 22, 13, "#6E9A78")]
    for i, (x, y, w, h, c) in enumerate(parts):
        s.raw(f'<rect class="e{i + 1}" x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
    s.raw(f'<g class="e7"><rect x="142" y="41" width="24" height="9" fill="{AMBER}"/><rect x="147" y="45" width="14" height="1" fill="{INK}"/></g>'
          f'<g class="hit"><rect x="142" y="41" width="24" height="9" fill="{CORAL}"/><rect x="147" y="45" width="14" height="1" fill="{CREAM}"/></g>')
    for i in range(8):
        s.show(f"e{i}", T, [(.4 + i * .3, 7.5)])
    s.css.append(".hit{opacity:0}")
    s.show("hit", T, [(4.6, 4.9), (5.1, 5.4)])
    cur = Px(8, 11).sprite(["#.......", "##......", "#o#.....", "#oo#....", "#ooo#...", "#oooo#..", "#ooooo#.", "#ooo####", "#o#o#...", "##.#o#..", "....#..."], {"#": INK, "o": "#FFFFFF"}, 0, 0)
    s.add(cur, 157, 46, "cu")
    s.anim("cu", T, [(0, "transform:translate(34px,22px)"), (3.2, "transform:translate(34px,22px)", "steps(20)"), (4.5, "transform:translate(0px,0px)"),
                     (6.4, "transform:translate(0px,0px)", "steps(14)"), (7.4, "transform:translate(34px,22px)"), (T, "transform:translate(34px,22px)")])
    s.save(path, 3)


# ---------------------------------------------------------------- buttons and divider
ICONS = {
    "linkedin": ["##.......", "##.......", ".........", "##.##.##.", "##.######", "##.##..##", "##.##..##", "##.##..##", "##.##..##"],
    "instagram": [".#######.", "#.......#", "#.....#.#", "#..###..#", "#..#.#..#", "#..###..#", "#.......#", "#.......#", ".#######."],
    "x": ["##.....##", ".##...##.", "..##.##..", "...###...", "...###...", "..##.##..", ".##...##.", "##.....##", "........."],
    "email": [".........", "#########", "##.....##", "#.#...#.#", "#..#.#..#", "#...#...#", "#.......#", "#########", "........."],
    "repos": [".........", "####.....", "#...#####", "#.......#", "#.......#", "#.......#", "#.......#", "#########", "........."],
}


def button(path, key, label, hot=False):
    from pixel import text_mask
    w = text_mask(label).shape[1] + 30
    face, edge, ink = (AMBER, "#C9744A", INK) if hot else ("#123645", "#2E6467", CREAM)
    p = Px(w, 20)
    p.rect(1, 0, w - 2, 20, edge).rect(0, 1, w, 18, edge).rect(1, 1, w - 2, 16, face).text(label, 21, 5, ink)
    p.sprite(ICONS[key], {"#": ink if hot else AMBER}, 7, 5)
    s = Scene(w, 20, 2, label)
    s.add(p)
    s.save(path)


def divider(path):
    w = 423
    s = Scene(w, 14, 2, "")
    p = Px(w, 14)
    for x in range(w):
        if abs(x - w / 2) < w * .5 * (1 - (x * 7 % 13) / 60):
            p.dot(x, 11, "#C9744A")
    for x in range(11, w, 25):
        p.rect(x, 10, 1, 3, "#C9744A")
    p.rect(w // 2, 7, 1, 7, "#E39A4E")
    s.add(p)
    b = Px(18, 9).sprite(["........#.........", ".......###........", "......####........", ".....#####........", "....######........",
                          "........#.........", "##################", ".################.", "...............  "],
                         {"#": "#E39A4E"}, 0, 0)
    s.raw('<g class="b">')
    s.add(b, 0, 2)
    s.raw("</g>")
    s.css.append(".b{transform:translateX(202px)}")
    s.anim("b", 60, [(0, "transform:translateX(-20px)"), (60, f"transform:translateX({w + 2}px)")], ease=f"steps({w + 22})")
    s.save(path)
