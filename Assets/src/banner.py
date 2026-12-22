"""Banner: dusk on the Kapuas, the Equator Monument in front of the sun, and an object detector at work."""
import numpy as np

from pixel import Px, Scene, text_mask

W, H, HZ = 400, 168, 112          # canvas size and horizon
SX, SY = 262, 78                  # sun centre
SKY = ["#071521", "#0A2030", "#0E3044", "#154756", "#256266", "#4F7C6E", "#A48F62", "#E39A4E", "#F2803F"]
DARK, SHORE, CREAM, AMBER = "#06121A", "#0B222D", "#FFF0C7", "#FFC45C"

BOAT = ["...........rrrrrrrr...........",
        "..........rrrrrrrrrr..........",
        "..........w..w..w..w..........",
        "y.........w..w..w..w.........b",
        "bb........w..w..w..w........bb",
        "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
        ".bttttttttttttttttttttttttttb.",
        "..bbbbbbbbbbbbbbbbbbbbbbbbbb..",
        "....bbbbbbbbbbbbbbbbbbbbbb...."]
ME = ["......hhhhhh........", ".....hhhhhhhhh......", "....hhhhhhhhhhh.....", "....sshhhhhhhhh.....",
      "....ssssshhhhhh.....", "...ggggggsshhhh.....", "...gGgsgsssshhh.....", "...ggggggsssshh.....",
      "...sssssssssh.......", "....ssssssss........", ".....sssssdd........", "......sddddddd......",
      ".....dddddddddd.....", "l...ddddddddddddd...", "l...dddddedddddddd..", "ll..dddddedddddddd..",
      ".l.sssdddddeddddddd.", ".ll.sssssdddddddddd.", "..llllllllddddddddd.", "...pppppppppppdddd..",
      "..pppppppppppppppp..", "..pppppppppppppp....", "..pppp..............", "..ppp...............",
      "..ppp...............", "..ppp...............", "..ppp...............", ".kkkk...............", "kkkkk..............."]


def cloud(px, cx, cy, w, rng, lit, body):
    for j, f in enumerate((.35, .7, 1, .8, .45)):
        ww = int(w * f * rng.uniform(.85, 1.1))
        x = int(cx - ww / 2 + rng.integers(-4, 5))
        px.rect(x, cy + j, ww, 1, lit if j >= 3 else body)
    return px


def background():
    p = Px(W, H)
    y, x = np.mgrid[0:HZ, 0:W].astype(float)
    glow = .42 * np.exp(-(((x - SX) / 95) ** 2 + ((y - SY - 6) / 44) ** 2))
    p.ramp((y / HZ) ** 1.55 * .84 + glow, SKY)
    p.oval(SX, SY, 31, 31, "#FFD477").oval(SX, SY - 1, 29, 29, "#FFE7A3").oval(SX, SY - 3, 24, 24, "#FFF3CB")

    # river
    yy, xx = np.mgrid[0:H - HZ, 0:W].astype(float)
    water = Px(W, H - HZ).ramp(yy / (H - HZ) * 1.02, ["#2E6467", "#1D4D57", "#133947", "#0D2836", "#091C28"])
    p.a[HZ:] = water.a

    # far bank: tree line, stilt houses, palms
    rng = np.random.default_rng(11)
    hgt = 4 + 2.2 * np.sin(np.arange(W) / 17) + 1.6 * np.sin(np.arange(W) / 5.3 + 1) + rng.integers(0, 2, W)
    for i in range(W):
        p.rect(i, HZ - max(2, int(hgt[i])), 1, max(2, int(hgt[i])), SHORE)
    for hx, hw, hh in ((14, 15, 8), (36, 12, 7), (54, 17, 9), (92, 13, 7), (112, 16, 8), (150, 12, 7), (171, 15, 8),
                       (318, 14, 8), (339, 12, 7), (360, 17, 9), (384, 13, 7)):
        top = HZ - hh - 3
        p.rect(hx, top, hw, hh, DARK)
        for r in range(4):
            p.rect(hx - 1 + r * 2, top - r - 1, hw + 2 - r * 4, 1, DARK)
        for s in range(hx + 1, hx + hw, 4):
            p.rect(s, HZ - 3, 1, 3, DARK)
        for wx in range(hx + 2, hx + hw - 2, 4):
            if rng.random() < .62:
                p.rect(wx, top + 3, 2, 2, AMBER)
    for tx, th in ((30, 20), (79, 24), (86, 17), (136, 22), (196, 19), (312, 23), (333, 18), (379, 24)):
        p.line(tx, HZ, tx + 1, HZ - th, DARK)
        for dx, dy in ((-6, 2), (-5, -1), (-2, -3), (3, -3), (6, -1), (7, 2)):
            p.line(tx + 1, HZ - th, tx + 1 + dx, HZ - th + dy, DARK)
    p.rect(0, HZ - 1, W, 1, DARK)

    # Tugu Khatulistiwa
    m, b = SX, HZ
    p.rect(m - 27, b - 4, 55, 5, DARK).rect(m - 21, b - 8, 43, 4, DARK).rect(m - 27, b - 4, 55, 1, "#7C4326")
    for dx, top, t in ((-7, 74, 3), (5, 74, 3), (-15, 88, 3), (13, 88, 3)):
        p.rect(m + dx, top, t, b - 8 - top, DARK)
    p.rect(m - 15, 86, 31, 3, DARK)
    p.oval(m, 62, 14, 14, DARK, ring=2).oval(m, 62, 5, 14, DARK, ring=1).oval(m, 62, 14, 5, DARK, ring=1)
    p.rect(m, 48, 1, 28, DARK)
    p.rect(m - 25, 61, 50, 2, DARK)
    for i in range(5):
        p.rect(m + 25 + i, 57 + i, 1, 10 - 2 * i, DARK)
        p.rect(m - 27 + i // 2, 59 + i, 3, 1, DARK)
    return p


def glints(seed):
    p, rng = Px(W, H), np.random.default_rng(seed)
    for y in range(HZ + 1, H, 2):
        d = (y - HZ) / (H - HZ)
        for _ in range(3):
            w = int(rng.integers(5, 16) * (1.3 - d * .5))
            x = int(SX + rng.normal(0, 7 + 15 * d) - w / 2)
            p.rect(x, y, w, 1, ("#FFE7A3", "#FFC45C", "#F2803F")[int(min(2, rng.random() * 1.3 + d * 1.5))])
    for _ in range(34):
        p.rect(rng.integers(0, W), rng.integers(HZ + 3, H), rng.integers(4, 12), 1, "#3B7A7A")
    return p


def jetty():
    p = Px(110, 60)
    for x in (12, 44, 76, 104):
        p.rect(x, 20, 4, 40, "#1C120D").rect(x, 20, 1, 40, "#5A3620")
    p.rect(4, 15, 106, 5, "#2C1B12").rect(4, 14, 106, 2, "#8A5530")
    for x in range(12, 110, 11):
        p.rect(x, 14, 1, 6, "#1C120D")
    # lamp and coffee
    p.rect(98, 0, 2, 14, "#1C120D")
    p.rect(52, 9, 6, 5, "#E9E1CF").rect(58, 10, 2, 3, "#E9E1CF").rect(53, 9, 4, 1, "#4A2A18")
    return p


def lamp():
    p = Px(26, 26)
    y, x = np.mgrid[0:26, 0:26]
    d = np.hypot(x - 12.5, y - 12.5)
    a = np.zeros((26, 26, 4), np.uint8)
    for r, al in ((12, 28), (8, 60), (5, 110)):
        a[d < r] = (255, 196, 92, al)
    p.a = a
    p.rect(9, 9, 8, 8, "#1C120D").rect(10, 10, 6, 6, "#FFE7A3")
    return p


def tag(scene, cls, x, y, w, h, label):
    """Detector box: corner brackets and a filled label."""
    lw = text_mask(label).shape[1] + 6
    p = Px(max(w, lw), h + 11)
    for cx, sx in ((0, 1), (w - 1, -1)):
        for cy, sy in ((11, 1), (h + 10, -1)):
            for i in range(6):
                p.dot(cx + sx * i, cy, CREAM)
                p.dot(cx, cy + sy * i, CREAM)
    p.rect(0, 0, lw, 11, CREAM).text(label, 3, 2, "#0A2030")
    scene.add(p, x, y - 11, cls)


def build(path):
    s = Scene(W, H, 3, "Adjie Prasetya, computer vision and machine learning. Pixel art of dusk on the Kapuas river in Pontianak: "
                       "the Equator Monument stands before the sun, a boat passes, and an object detector labels what it sees.")
    s.add(background())

    rng = np.random.default_rng(5)
    for i in range(34):
        x, y = int(rng.integers(4, W - 4)), int(rng.integers(3, 52))
        if (abs(x - SX) < 62 and y > 26) or x < 170 and y > 8:
            continue
        s.raw(f'<rect class="st{i % 4}" x="{x}" y="{y}" width="1" height="1" fill="{CREAM if i % 3 else "#9FD0CC"}"/>')
    for i in range(4):
        s.anim(f"st{i}", 3.2 + i * .9, [(0, "opacity:1"), (1.6, "opacity:.25"), (2.1, "opacity:1"), (3.2 + i * .9, "opacity:1")])

    for i, (seed, dist, dur, spec) in enumerate(((3, 24, 46, ((196, 6, 40), (330, 24, 60))),
                                                 (8, -20, 38, ((372, 58, 54), (176, 34, 30), (322, 78, 40))))):
        c, r = Px(W + 60, 100), np.random.default_rng(seed)
        for cx, cy, w in spec:
            cloud(c, cx + 30, cy, w, r, "#C9744A" if cy > 30 else "#3E7274", "#2A5E66" if cy > 30 else "#1B4857")
        s.add(c, -30, 0, f"cl{i}")
        s.anim(f"cl{i}", dur, [(0, "transform:translateX(0px)", f"steps({abs(dist)})"),
                               (dur / 2, f"transform:translateX({dist}px)", f"steps({abs(dist)})"), (dur, "transform:translateX(0px)")])

    # name
    n = Px(210, 84)
    n.text("Adjie", 0, 0, CREAM, 3, shadow="#0A2030").text("Prasetya", 0, 27, CREAM, 3, shadow="#0A2030")
    n.text("computer vision + machine learning", 1, 60, "#0A2030").text("computer vision + machine learning", 0, 59, CREAM)
    s.add(n, 18, 13)

    for i in range(3):
        s.add(glints(20 + i), cls=f"g{i}")
        if i:
            s.css.append(f".g{i}{{opacity:0}}")
        s.show(f"g{i}", 1.8, [(i * .6, (i + 1) * .6)])

    # boat, with its detection box travelling along
    T = 44
    b = Px(30, 9).sprite(BOAT, {"r": "#8C3B26", "w": "#1C120D", "b": "#1C120D", "t": "#7C4326", "y": AMBER}, 0, 0)
    s.raw('<g class="boat"><g class="bob">')
    s.add(b, 0, 124)
    s.raw(f'<rect x="1" y="135" width="28" height="1" fill="{DARK}" opacity=".6"/></g>')
    tag(s, "d1", -4, 118, 38, 19, "sampan")
    s.raw("</g>")
    s.css.append(".boat{transform:translateX(120px)}.d2{opacity:0}")
    s.anim("boat", T, [(0, "transform:translateX(-44px)"), (T, "transform:translateX(404px)")], ease="steps(448)")
    s.anim("bob", 2.4, [(0, "transform:translateY(0px)"), (1.2, "transform:translateY(1px)"), (2.4, "transform:translateY(0px)")])
    s.show("d1", T, [(5, 33)])

    s.add(lamp(), 376, 112, "lamp")
    s.anim("lamp", 5, [(0, "opacity:1"), (2.1, "opacity:.72"), (2.2, "opacity:1"), (3.9, "opacity:.8"), (4.0, "opacity:1"), (5, "opacity:1")])
    s.add(jetty(), 290, 124)
    me = Px(20, 29).sprite(ME, {"h": "#17120F", "s": "#CF9468", "g": "#0D0B0A", "G": "#BDF3EA", "d": "#26343C", "e": "#1A252B",
                                "p": "#2F4560", "k": "#E9E1CF", "l": "#9FB4B8"}, 0, 0)
    s.add(me, 296, 117)
    s.raw('<g class="scr"><rect x="293" y="122" width="4" height="8" fill="#BDF3EA" opacity=".35"/>'
          '<rect x="297" y="130" width="1" height="5" fill="#BDF3EA"/></g>')
    s.anim("scr", 2.6, [(0, "opacity:1"), (.9, "opacity:.6"), (1.1, "opacity:1"), (1.9, "opacity:.75"), (2.0, "opacity:1"), (2.6, "opacity:1")])
    for i, (x, y) in enumerate(((344, 129), (346, 126), (344, 123))):
        s.raw(f'<rect class="sm{i}" x="{x}" y="{y}" width="1" height="2" fill="{CREAM}" opacity=".7"/>')
        s.anim(f"sm{i}", 2.4, [(0, "opacity:0"), (.4 + i * .4, "opacity:.7"), (1.4 + i * .3, "opacity:0"), (2.4, "opacity:0")])

    tag(s, "d0", SX - 31, 45, 63, 68, "equator monument")
    tag(s, "d2", 292, 114, 28, 33, "adjie")
    s.show("d0", 15, [(1.2, 6.2)])
    s.show("d2", 15, [(7.2, 13.2)])
    s.save(path, radius=4)
