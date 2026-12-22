"""Small animated cards, one per data and machine learning notebook."""
import numpy as np

from pixel import Px, Scene

W, H, F = 75, 84, 54               # card canvas; picture above F, caption below
CREAM, AMBER, CORAL, INK, MINT, SKY = "#FFF0C7", "#FFC45C", "#F2683F", "#0A1A24", "#6FE3B4", "#7FC4D6"
TEAL = ["#0A222C", "#10363F", "#185059", "#23686C"]
NAVY = ["#0B1230", "#121D48", "#1B2B60", "#28407D"]
WINE = ["#2B0B14", "#421320", "#5C1D2C", "#78303A"]
LEAF = ["#08251F", "#0E372D", "#15503F", "#1F6A53"]
CLAY = ["#21130D", "#3A2116", "#573422", "#7A4A2E"]
DUSK = ["#1C1F33", "#3A2C3F", "#6E4144", "#B4624A"]


def tile(title, sub, stops, desc):
    s = Scene(W, H, 4, f"{title}: {desc}")
    s.bg = Px(W, H).ramp(np.repeat(np.linspace(0, H / F, H)[:, None], W, 1), stops)
    s.bg.rect(0, F, W, H - F, INK).rect(0, F, W, 1, AMBER)
    s.bg.text(title, W / 2 + .5, F + 6, CREAM, center=True).text(sub, W / 2 + .5, F + 18, "#C99A4E", center=True)
    return s


def move(*p):
    return "transform:translate(%gpx,%gpx)" % p


def diabetes(s):
    b = s.bg.rect(20, 32, 36, 17, "#E9E1CF").rect(20, 32, 36, 1, "#FFFFFF").rect(24, 36, 20, 9, "#17323A").rect(48, 36, 4, 4, CORAL).rect(48, 42, 4, 3, "#8FA3A8")
    b.rect(34, 26, 8, 6, "#CFC4A8")
    s.add(b)
    d = Px(9, 12).oval(4, 7, 4, 4, "#E23D3D").rect(4, 0, 1, 3, "#E23D3D").rect(3, 2, 3, 3, "#E23D3D").rect(2, 7, 1, 2, "#FF9A8A")
    s.add(d, 33, 13, "a")
    s.anim("a", 4, [(0, move(0, -14) + ";opacity:1", "steps(12)"), (1.2, move(0, 7) + ";opacity:1"), (1.35, "opacity:0"), (4, "opacity:0")])
    for i, h in enumerate((2, 4, 3, 6, 5, 7)):
        s.raw(f'<rect class="c{i}" x="{25 + i * 3}" y="{44 - h}" width="2" height="{h}" fill="{MINT if h < 6 else AMBER}"/>')
        s.show(f"c{i}", 4, [(1.5 + i * .2, 3.7)])


def lungs(s):
    def pair(k):
        p = Px(W, F)
        for sx in (-1, 1):
            p.oval(37 + sx * (10 + k), 30, 8 + k, 15 + k, "#C95B55").oval(37 + sx * (11 + k), 28, 6 + k, 12 + k, "#E07A6C")
            p.rect(37 + sx * 3 - 1, 20, 3, 30, "#5C1D2C")
            p.line(37, 18, 37 + sx * (10 + k), 26, "#F4C9B0").line(37 + sx * (8 + k), 25, 37 + sx * (11 + k), 34, "#F4C9B0")
        return p.rect(36, 5, 3, 14, "#F4C9B0").rect(36, 7, 3, 1, "#C95B55").rect(36, 10, 3, 1, "#C95B55").rect(36, 13, 3, 1, "#C95B55")
    s.add(s.bg)
    s.add(pair(0), cls="a")
    s.add(pair(1), cls="b")
    s.css.append(".b{opacity:0}")
    s.show("a", 3.2, [(0, 1.2), (2.8, 3.2)])
    s.show("b", 3.2, [(1.2, 2.8)])
    s.raw(f'<rect class="d" x="51" y="33" width="3" height="3" fill="{AMBER}"/>')
    s.anim("d", 1.6, [(0, "opacity:1"), (.8, "opacity:.2"), (1.6, "opacity:1")])


def intrusion(s):
    b = s.bg
    for i, w in enumerate((22, 24, 24, 24, 24, 24, 24, 24, 22, 22, 20, 20, 18, 16, 14, 12, 10, 8, 6, 4, 2)):
        b.rect(42 - w // 2, 14 + i, w, 1, "#4A6BB8")
        b.rect(42 - w // 2 + 2, 14 + i, max(0, w - 4), 1, "#7C9BE0" if 1 < i < 18 else "#4A6BB8")
    b.rect(38, 23, 9, 7, INK).rect(40, 19, 1, 4, INK).rect(44, 19, 1, 4, INK).rect(40, 18, 5, 1, INK).rect(42, 25, 1, 3, AMBER)
    s.add(b)
    for i, (y, c, stop) in enumerate(((20, CORAL, 23), (28, MINT, 78), (24, CORAL, 23))):
        s.raw(f'<g class="p{i}"><rect x="0" y="{y}" width="5" height="4" fill="{c}"/><rect x="-5" y="{y + 1}" width="4" height="1" fill="{c}" opacity=".5"/></g>')
        t = .2 + i * 1.3
        s.anim(f"p{i}", 4.2, [(0, move(-12, 0) + ";opacity:1"), (t, move(-12, 0) + ";opacity:1", "steps(16)"), (t + .8, move(stop, 0) + ";opacity:1", "steps(6)"),
                              (t + 1.1, move(stop - 9, 7 if stop < 50 else 0) + ";opacity:0"), (4.2, "opacity:0")])
    for i, t in enumerate((1.0, 3.6)):
        s.raw(f'<rect class="h{i}" x="28" y="{19 + i * 3}" width="2" height="9" fill="{CREAM}"/>')
        s.css.append(f".h{i}{{opacity:0}}")
        s.show(f"h{i}", 4.2, [(t, t + .25)])


def flights(s):
    b = s.bg
    b.rect(12, 37, 52, 12, INK).rect(12, 37, 52, 1, "#5B79A8").rect(20, 49, 2, 5, INK).rect(54, 49, 2, 5, INK)
    for x, y, w in ((8, 9, 14), (47, 20, 18), (28, 29, 11)):
        b.rect(x, y, w, 2, "#5B79A8").rect(x + 3, y - 1, w - 7, 1, "#5B79A8")
    s.add(b)
    pl = Px(22, 12).rect(2, 5, 17, 3, "#E9E1CF").rect(18, 6, 3, 2, "#E9E1CF").rect(1, 1, 2, 5, CORAL).rect(3, 3, 1, 3, CORAL).rect(8, 8, 6, 1, "#B9B09A").rect(7, 9, 4, 1, "#B9B09A").rect(6, 10, 3, 1, "#B9B09A")
    for x in (6, 9, 12, 15):
        pl.rect(x, 6, 1, 1, "#28407D")
    s.add(pl, 26, 12, "a")
    s.anim("a", 6, [(0, move(-54, 5), "steps(110)"), (6, move(56, -8))], ease="linear")
    for cls, t, c in (("o", "on time", MINT), ("l", "delayed", CORAL)):
        s.add(Px(52, 9).text(t, 26, 1, c, center=True), 12, 39, cls)
    s.css.append(".o{opacity:0}")
    s.show("o", 6, [(0, 2.8)])
    s.show("l", 6, [(2.8, 3.3), (3.6, 4.1), (4.4, 6)])


def challenge(s):
    b = s.bg
    for i in range(12):
        b.rect(26 + i // 2, 2 + i, 7, 1, CORAL).rect(43 - i // 2, 2 + i, 7, 1, "#C9502A")
    b.oval(37, 30, 17, 17, "#B9782E").oval(37, 30, 15, 15, AMBER).oval(37, 30, 12, 12, "#E39A4E").oval(37, 30, 11, 11, "#FFD98A")
    b.text("62", 37.5, 24, "#7A3E1D", 2, center=True)
    s.add(b)
    for i, (x, y) in enumerate(((14, 18), (60, 14), (57, 43), (17, 42), (66, 30))):
        s.raw(f'<g class="s{i}" fill="{CREAM}"><rect x="{x}" y="{y - 2}" width="1" height="5"/><rect x="{x - 2}" y="{y}" width="5" height="1"/></g>')
        s.anim(f"s{i}", 2.5, [(0, "opacity:0"), (.4 * i, "opacity:1"), (.4 * i + .5, "opacity:0"), (2.5, "opacity:0")])
    s.raw('<clipPath id="m"><circle cx="37.5" cy="30.5" r="15"/></clipPath><g clip-path="url(#m)"><g class="g"><path d="M14 48L26 12H31L19 48Z" fill="#fff" opacity=".45"/></g></g>')
    s.css.append(".g{opacity:0}")
    s.anim("g", 3.5, [(0, move(0, 0) + ";opacity:1", "steps(16)"), (1, move(46, 0) + ";opacity:1"), (1.1, "opacity:0"), (3.5, "opacity:0")])


def flood(s):
    b = s.bg
    b.rect(24, 26, 28, 24, "#E9E1CF").rect(28, 31, 7, 7, "#4A7F8C").rect(41, 31, 7, 7, "#4A7F8C").rect(34, 40, 8, 12, "#8C3B26")
    for i in range(9):
        b.rect(20 + i * 2, 25 - i, 36 - i * 4, 1, CORAL)
    b.rect(0, 50, W, 4, "#1F4A3A")
    s.add(b)
    for i in range(3):
        g, r = Px(W, 60), np.random.default_rng(i)
        for _ in range(13):
            g.rect(r.integers(0, W), r.integers(0, 56), 1, 3, "#9FD0CC")
        s.add(g, 0, -6, f"r{i}")
        s.css.append(f".r{i}{{opacity:{int(i == 0)}}}")
        s.show(f"r{i}", .45, [(i * .15, i * .15 + .15)])
    w = Px(W + 8, 26)
    for x in range(W + 8):
        w.rect(x, 1 if x % 8 < 4 else 0, 1, 26, "#2F7F9A")
        w.rect(x, 1 if x % 8 < 4 else 0, 1, 1, "#9FE0E6")
    s.raw(f'<clipPath id="q"><rect width="{W}" height="{F}"/></clipPath><g clip-path="url(#q)"><g class="u"><g class="v">')
    s.add(w, 0, 36)
    s.raw(f'</g></g></g><rect x="0" y="{F}" width="{W}" height="1" fill="{AMBER}"/>')
    s.anim("v", .9, [(0, move(0, 0), "steps(8)"), (.9, move(-8, 0))])
    s.anim("u", 7, [(0, move(0, 16), "steps(16)"), (4.5, move(0, 0)), (6, move(0, 0), "steps(8)"), (7, move(0, 16))])


def heart(s):
    def h(k):
        p = Px(W, F)
        m = ["..##..##..", ".########.", "##########", "##########", "##########", ".########.", "..######..", "...####...", "....##...."]
        a = np.kron(np.array([[c == "#" for c in r] for r in m]), np.ones((k, k), bool))
        p.mask(a, "#E23D3D", 37 - a.shape[1] // 2, 20 - a.shape[0] // 2)
        return p.rect(37 - 3 * k, 20 - 3 * k, k, k * 2, "#FF9A8A")
    s.add(s.bg)
    s.add(h(3), cls="a")
    s.add(h(4), cls="b")
    s.css.append(".b{opacity:0}")
    s.show("a", 1.2, [(0, .15), (.3, .45), (.62, 1.2)])
    s.show("b", 1.2, [(.15, .3), (.45, .62)])
    pts = [(0, 45), (16, 45), (19, 42), (22, 45), (27, 45), (30, 48), (34, 36), (38, 51), (41, 45), (50, 45), (54, 42), (58, 45), (75, 45)]
    e = Px(W, F)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        e.line(x0, y0, x1, y1, MINT)
    s.raw(f'<clipPath id="q"><rect class="q" width="{W}" height="{F}"/></clipPath><g clip-path="url(#q)">')
    s.add(e)
    s.raw("</g>")
    s.anim("q", 2.4, [(0, "transform:scaleX(0)", "steps(38)"), (1.9, "transform:scaleX(1)"), (2.4, "transform:scaleX(1)")])


def welfare(s):
    b = s.bg.rect(9, 6, 1, 41, "#B98A7A").rect(9, 46, 58, 1, "#B98A7A")
    s.add(b)
    r = np.random.default_rng(12)
    P = [(x, y, 0) for x, y in zip(r.normal(24, 5, 13), r.normal(35, 4, 13))] + [(x, y, 1) for x, y in zip(r.normal(51, 6, 14), r.normal(17, 4.5, 14))]
    for x, y, c in P:
        s.raw(f'<rect x="{int(x)}" y="{int(y)}" width="3" height="3" fill="#D8C7B8"/><rect class="c{c}" x="{int(x)}" y="{int(y)}" width="3" height="3" fill="{(SKY, AMBER)[c]}"/>')
    for c, (dx, dy) in enumerate(((22, -12), (-20, 12))):
        cx, cy = ((25, 36), (52, 18))[c]
        s.raw(f'<g class="k{c}" fill="{CREAM}"><rect x="{cx - 3}" y="{cy}" width="7" height="1"/><rect x="{cx}" y="{cy - 3}" width="1" height="7"/></g>')
        s.anim(f"k{c}", 5, [(0, move(dx, dy)), (.8, move(dx, dy), "steps(8)"), (1.5, move(dx * .4, dy * .4)), (1.9, move(dx * .4, dy * .4), "steps(6)"), (2.4, move(0, 0)), (5, move(0, 0))])
        s.show(f"c{c}", 5, [(2.4 + c * .3, 4.7)])


def accidents(s):
    b = s.bg
    b.rect(0, 33, W, 21, "#2B2F38").rect(0, 33, W, 1, "#8D8F96")
    for x in range(3, W, 13):
        b.rect(x, 43, 7, 1, AMBER)
    b.rect(57, 12, 2, 22, INK).rect(53, 4, 10, 21, INK)
    for i, c in enumerate(("#5A1F1B", "#5A431B", "#1B4A35")):
        b.rect(56, 6 + i * 6, 4, 4, c)
    b.rect(50, 34, 1, 20, CREAM)
    s.add(b)
    T = 6
    for i, (c, sp) in enumerate((("#FF4A3D", [(0, 2.8)]), (AMBER, [(5.2, 6)]), (MINT, [(2.8, 5.2)]))):
        s.raw(f'<rect class="l{i}" x="56" y="{6 + i * 6}" width="4" height="4" fill="{c}"/>')
        if i < 2:
            s.css.append(f".l{i}{{opacity:0}}")
        s.show(f"l{i}", T, sp)
    def car(c, d):
        return Px(20, 10).rect(1, 4, 18, 4, c).rect(5, 0, 10, 4, c).rect(6, 1, 4, 3, "#BFE3E6").rect(11, 1, 3, 3, "#BFE3E6").rect(3, 7, 4, 3, INK).rect(13, 7, 4, 3, INK).rect(18, 5, 1, 1, CREAM).rect(1, 5, 1, 1, d)
    s.add(car(CORAL, "#FFD98A"), 27, 32, "a")
    s.add(car("#4A8FA8", "#FFD98A"), 5, 43, "b")
    s.anim("a", T, [(0, move(-50, 0), "steps(24)"), (1.4, move(0, 0)), (3, move(0, 0), "steps(26)"), (4.4, move(52, 0)), (T, move(52, 0))])
    s.anim("b", T, [(0, move(-30, 0)), (.6, move(-30, 0), "steps(30)"), (2.4, move(23, 0)), (3.3, move(23, 0), "steps(26)"), (4.9, move(75, 0)), (T, move(75, 0))])


def houses(s):
    b = s.bg.rect(0, 49, W, 5, "#1F4A3A").rect(0, 49, W, 1, "#3E8C6C")
    s.add(b)
    T = 6
    s.raw(f'<clipPath id="q"><rect width="{W}" height="49"/></clipPath><g clip-path="url(#q)">')
    for i, (x, h, c) in enumerate(((6, 14, "#D9A25A"), (28, 22, "#E9E1CF"), (50, 31, "#D97A55"))):
        p = Px(20, h + 8).rect(2, 8, 16, h, c)
        for r in range(8):
            p.rect(9 - r, r, 2 + r * 2, 1, "#5C2A1E")
        for y in range(11, h + 2, 7):
            p.rect(5, y, 4, 4, "#2F4560").rect(11, y, 4, 4, "#2F4560").rect(5, y, 4, 1, AMBER).rect(11, y, 4, 1, AMBER)
        s.add(p, x, 41 - h, f"h{i}")
        s.anim(f"h{i}", T, [(0, move(0, h + 9)), (.3 + i * .6, move(0, h + 9), "steps(12)"), (1 + i * .6, move(0, 0)), (5.2, move(0, 0), "steps(8)"), (5.8, move(0, h + 9)), (T, move(0, h + 9))])
    s.raw("</g>")
    a = Px(W, F).line(8, 19, 30, 12, AMBER).line(30, 12, 52, 3, AMBER).line(52, 3, 47, 3, AMBER).line(52, 3, 50, 7, AMBER)
    s.add(a, cls="u")
    s.show("u", T, [(2.5, 5.2)])


def nodule(s):
    b = s.bg
    b.oval(37, 27, 24, 21, "#0A1A24").oval(37, 27, 23, 20, "#5F7480").oval(37, 27, 20, 17, "#A9BBC2")
    b.oval(28, 26, 8, 12, "#17262E").oval(46, 26, 8, 12, "#17262E").oval(37, 40, 3, 3, "#E9F1F2").oval(37, 24, 2, 5, "#C9D6DA")
    for x, y in ((25, 22), (30, 30), (27, 34), (48, 20), (44, 32)):
        b.rect(x, y, 2, 1, "#4A5F69")
    b.oval(48, 28, 2, 2, "#F4F7F7")
    s.add(b)
    s.raw(f'<g class="k" fill="{CORAL}"><rect x="43" y="23" width="4" height="1"/><rect x="43" y="23" width="1" height="4"/><rect x="50" y="23" width="4" height="1"/><rect x="53" y="23" width="1" height="4"/>'
          '<rect x="43" y="33" width="4" height="1"/><rect x="43" y="30" width="1" height="4"/><rect x="50" y="33" width="4" height="1"/><rect x="53" y="30" width="1" height="4"/></g>')
    s.show("k", 5, [(2.7, 3), (3.2, 5)])
    s.raw(f'<g class="b"><rect x="13" y="0" width="49" height="1" fill="{MINT}"/><rect x="13" y="-4" width="49" height="4" fill="{MINT}" opacity=".18"/></g>')
    s.css.append(".b{opacity:0}")
    s.anim("b", 5, [(0, move(0, 5) + ";opacity:1", "steps(44)"), (2.6, move(0, 49) + ";opacity:1"), (2.65, "opacity:0"), (5, "opacity:0")])


def banknote(s):
    n = Px(56, 30, "#BFD9B4").rect(1, 1, 54, 28, "#5E8F68").rect(2, 2, 52, 26, "#BFD9B4")
    n.oval(27, 14, 9, 10, "#7FAE84").oval(27, 12, 4, 5, "#EAF3DF").rect(21, 19, 13, 4, "#EAF3DF")
    n.text("50", 5, 4, "#3E6B49").text("50", 40, 19, "#3E6B49").rect(43, 5, 8, 1, "#5E8F68").rect(43, 8, 6, 1, "#5E8F68").rect(5, 22, 9, 1, "#5E8F68")
    s.bg.rect(11, 14, 56, 30, "#0E1A14")
    s.add(s.bg)
    s.add(n, 9, 12)
    s.raw(f'<g class="b"><rect x="6" y="8" width="2" height="38" fill="#B79BFF"/><rect x="8" y="12" width="6" height="30" fill="#B79BFF" opacity=".35"/></g>')
    s.css.append(".b{opacity:0}")
    s.anim("b", 5, [(0, move(0, 0) + ";opacity:1", "steps(30)"), (1.6, move(56, 0) + ";opacity:1"), (1.65, "opacity:0"), (5, "opacity:0")])
    t = Px(19, 19).oval(9, 9, 9, 9, INK).oval(9, 9, 8, 8, "#2FA36B")
    t.line(4, 9, 7, 12, CREAM, 2).line(8, 12, 13, 6, CREAM, 2)
    s.add(t, 50, 31, "k")
    s.anim("k", 5, [(0, "opacity:0"), (1.9, move(0, -3) + ";opacity:1"), (2.02, move(0, 0) + ";opacity:1"), (4.7, "opacity:0"), (5, "opacity:0")])


def health(s):
    b = s.bg
    b.rect(20, 7, 36, 45, INK).rect(18, 5, 36, 45, "#8A5530").rect(21, 9, 30, 38, "#F7F1E1").rect(29, 3, 14, 6, "#B9C4C6").rect(33, 1, 6, 3, "#B9C4C6")
    for i in range(4):
        y = 14 + i * 8
        b.rect(24, y, 5, 5, "#38454C").rect(25, y + 1, 3, 3, "#F7F1E1").rect(32, y + 1, (15, 11, 16, 9)[i], 1, "#7C746A").rect(32, y + 3, (9, 13, 8, 12)[i], 1, "#B5AB9C")
    s.add(b)
    for i in range(4):
        y = 14 + i * 8
        k = Px(8, 7).line(1, 3, 3, 5, "#2FA36B", 1).line(3, 5, 7, 0, "#2FA36B", 1).line(1, 2, 3, 4, "#2FA36B", 1).line(3, 4, 6, 0, "#2FA36B", 1)
        s.add(k, 23, y - 1, f"k{i}")
        s.show(f"k{i}", 5, [(.6 + i * .7, 4.6)])
    p = Px(9, 14)
    for i in range(10):
        p.rect(8 - i // 2 - 1, i, 2, 1, CORAL)
    p.rect(2, 10, 2, 2, CREAM).dot(1, 12, INK)
    s.add(p, 26, 2, "p")
    s.anim("p", 5, [(0, move(28, 30))] + sum([[(.4 + i * .7, move(-1, i * 8)), (.52 + i * .7, move(1, i * 8 + 2)), (.64 + i * .7, move(4, i * 8 - 2))] for i in range(4)], []) + [(3.2, move(28, 30)), (5, move(28, 30))])


def age(s):
    s.bg.rect(0, 47, W, 7, "#17323A").rect(0, 47, W, 1, "#4F8A8C")
    s.add(s.bg)
    sk, hr = "#CF9468", "#17120F"
    kid = Px(20, 22).oval(9, 6, 6, 6, sk).rect(5, 0, 9, 3, hr).rect(3, 2, 3, 3, hr).rect(6, 12, 8, 6, CORAL).rect(6, 18, 3, 4, "#2F4560").rect(11, 18, 3, 4, "#2F4560").dot(7, 6, INK)
    kid.dot(11, 6, INK)
    big = Px(20, 38).oval(9, 6, 5, 6, sk).rect(4, 0, 11, 4, hr).rect(4, 13, 11, 13, "#2C645B").rect(2, 14, 2, 10, "#2C645B").rect(15, 14, 2, 10, "#2C645B").rect(5, 26, 4, 12, "#2F4560").rect(10, 26, 4, 12, "#2F4560").dot(7, 6, INK)
    big.dot(11, 6, INK)
    old = Px(24, 34).oval(9, 6, 5, 6, "#C08A62").rect(4, 2, 3, 6, "#E9E1CF").rect(6, 0, 7, 2, "#E9E1CF").rect(8, 9, 5, 4, "#E9E1CF").rect(4, 13, 11, 11, "#6E4144").rect(15, 15, 4, 2, "#6E4144").rect(5, 24, 4, 10, "#4A4038").rect(10, 24, 4, 10, "#4A4038")
    old.rect(20, 15, 1, 19, "#8A5530").rect(18, 15, 3, 1, "#8A5530").dot(8, 6, INK)
    old.dot(12, 6, INK)
    for cls, p, x, sp in (("a", kid, 28, [(0, 1.5)]), ("b", big, 28, [(1.5, 3.2)]), ("c", old, 27, [(3.2, 5)])):
        s.add(p, x, 47 - p.h, cls)
        if cls != "b":
            s.css.append(f".{cls}{{opacity:0}}")
        s.show(cls, 5, sp)
    s.raw(f'<rect x="10" y="50" width="55" height="1" fill="#4F8A8C"/><rect class="m" x="10" y="49" width="3" height="3" fill="{AMBER}"/>')
    s.anim("m", 5, [(0, move(0, 0), "steps(52)"), (4.8, move(52, 0)), (5, move(52, 0))])


def bikes(s):
    s.bg.rect(0, 46, W, 8, "#2B1A12").rect(0, 46, W, 1, "#B98A5A")
    s.add(s.bg)
    s.raw('<g class="r" fill="#B98A5A">' + "".join(f'<rect x="{x}" y="50" width="7" height="1"/>' for x in range(0, 100, 14)) + "</g>")
    s.anim("r", .7, [(0, move(0, 0), "steps(14)"), (.7, move(-14, 0))])
    f = Px(W, F)
    c = CORAL
    f.line(20, 37, 30, 22, c, 2).line(30, 22, 48, 22, c, 2).line(30, 24, 36, 37, c, 2).line(36, 37, 48, 22, c, 2).line(20, 37, 36, 37, c, 2).line(47, 17, 54, 37, c, 2)
    f.rect(26, 18, 9, 2, INK).rect(30, 20, 2, 3, INK).rect(45, 15, 8, 2, INK).oval(36, 37, 3, 3, INK, ring=1)
    for cx in (20, 55):
        f.oval(cx, 37, 9, 9, INK, ring=2).oval(cx, 37, 1, 1, CREAM)
    for k in range(2):
        w = Px(W, F)
        for cx in (20, 55):
            for dx, dy in (((6, 0), (0, 6)), ((4, 4), (4, -4)))[k]:
                w.line(cx - dx, 37 - dy, cx + dx, 37 + dy, "#E9E1CF")
        s.add(w, cls=f"w{k}")
        s.show(f"w{k}", .36, [(k * .18, k * .18 + .18)])
    s.css.append(".w1{opacity:0}")
    s.raw('<g class="b">')
    s.add(f)
    s.raw("</g>")


CARDS = [
    ("flights", flights, "Flight delays", "0.709 AUC", NAVY, "a plane passes while the board flips to delayed"),
    ("intrusion", intrusion, "Intrusion", "89% correct", NAVY, "a shield turns away red packets"),
    ("diabetes", diabetes, "Diabetes", "100k rows", TEAL, "a drop falls on a glucose meter"),
    ("challenge", challenge, "AI Challenge", "62nd place", WINE, "a medal with the number 62"),
    ("lungs", lungs, "Lung cancer", "890k rows", WINE, "a pair of lungs breathing"),
    ("flood", flood, "Flood", "1.1M rows", TEAL, "water rises around a house in the rain"),
    ("heart", heart, "Heart attack", "clustering", WINE, "a beating heart and its trace"),
    ("accidents", accidents, "Accidents", "840 rows", DUSK, "cars wait for a traffic light"),
    ("houses", houses, "House prices", "1,460 rows", LEAF, "three houses grow taller"),
    ("nodule", nodule, "Lung nodule", "KNN, XGBoost", TEAL, "a scan finds a small nodule"),
    ("banknote", banknote, "Bank notes", "XGBoost, SVC", LEAF, "a note passes under a lamp and is approved"),
    ("welfare", welfare, "Welfare", "clustering", CLAY, "points split into two groups"),
    ("health", health, "Health", "LightGBM", DUSK, "a checklist is ticked off"),
    ("age", age, "Age", "regression", TEAL, "a child becomes an adult, then an elder"),
    ("bikes", bikes, "Bike store", "team analysis", CLAY, "a bicycle rolling along"),
]


def build(out):
    for key, draw, title, sub, stops, desc in CARDS:
        s = tile(title, sub, stops, desc)
        draw(s)
        s.save(out / f"nb-{key}.svg", 3)
