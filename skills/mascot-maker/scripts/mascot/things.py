"""Things: what a mascot holds, sits on or dreams of, and 3D objects of their own for a page, an ad or an icon.

Every one is a function that gives a Thing: a list of (shape, colour, look) that belong together. A Thing is about 1 high
and wide, stands on z = 0 with its middle over the origin, and looks at you, down -y. m.put(mug(), at, size) puts it
somewhere, m.hold("arm-right", mug()) puts it in a hand, where `grip` is the point it is held by."""
import math

import numpy as np

from .shapes import Shape, above, ahead, ball, below, box, corners, curve, disc, heart_edge, lathe, leaf, limb, ring, round_edge, sheet, slab, smax, smin, star_edge, tube, turning, within

rad = math.radians
INK, PAPER, GOLD, SILVER, STEEL = "#24212e", "#fffaf2", "#ffc830", "#dfe3ee", "#8d93a8"


class Thing:
    """Shapes that belong together. Make your own: Thing((shape, "#hex", "clay"), (shape, "#hex", "gloss"), grip=(0, 0, 0.4)).
    A fourth value holds more of m.add(), like {"glow": 1}. dict(words="A+", high=0.3, color="#hex", at=(x, y, z)) is text."""

    def __init__(self, *items, grip=(0, 0, 0.4)):
        self.items, self.grip = [i for i in items if i], grip

    def __add__(self, other):
        return Thing(*self.items, *other.items, grip=self.grip)

    def placed(self, at=(0, 0, 0), size=1.0, lean=0.0, nod=0.0, spin=0.0):
        """The same somewhere else, to build one thing out of several: three books, a bunch of balloons."""
        R = turning(lean, "y") @ turning(nod, "x") @ turning(spin, "z")
        M = np.eye(4)
        M[:3, :3], M[:3, 3] = R * size, at
        out = []
        for i in self.items:
            if isinstance(i, dict):
                raise ValueError("words cannot be moved along: put them in after placed()")
            s = i[0]
            if isinstance(s, Shape):
                s = s.scale(size).turn(spin, "z").turn(nod, "x").turn(lean, "y").move(*at)
            else:
                s = s.moved(M)
            out.append((s, *i[1:]))
        return Thing(*out, grip=tuple(M[:3, :3] @ np.asarray(self.grip, float) + M[:3, 3]))


def _circle(r, z=0.0, n=48, y=None):
    """A circle that lies down, or with `y` one that looks at you with its middle at the height z."""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    return [(r * math.sin(t), -r * math.cos(t), z) if y is None else (r * math.sin(t), y, z + r * math.cos(t)) for t in a]


def _shine(*lines, r=0.02, glow=0.9):
    """White strokes: the window that glass and balloons reflect."""
    return [(tube(l, r, taper=lambda u: 1 - 0.55 * abs(2 * u - 1) ** 2), "#ffffff", "light", dict(glow=glow)) for l in lines]


def _pot(r0, r1, z0, z1, round=0.04):
    """A round solid that gets wider: r0 at z0, r1 at z1."""
    k = (r1 - r0) / (z1 - z0)
    c = 1 / math.sqrt(1 + k * k)

    def fn(X, Y, Z):
        a = (np.hypot(X, Y) - (r0 + k * (Z - z0))) * c + round
        b = np.abs(Z - (z0 + z1) / 2) - (z1 - z0) / 2 + round
        return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - round

    r = max(r0, r1)
    return Shape(fn, (-r, -r, z0), (r, r, z1))


# ---- to eat and drink -----------------------------------------------------------


def mug(color="#ff6238", drink="#6b3b20", steam="#ffffff", mark=None):
    """A mug of something hot. `mark` puts a heart of that colour on it."""
    wall = _pot(0.36, 0.4, 0, 0.82, 0.07).join(ring((0.42, 0, 0.42), 0.2, 0.135, "y"), soft=0.06).cut(_pot(0.3, 0.34, 0.12, 1.2, 0.05), 0.04)
    out = [(wall, color, "gloss"), (disc((0, 0, 0.68), 0.345, 0.06, 0.02), drink, "wet")]
    if mark:
        out.append((_on(_pot(0.36, 0.4, 0, 0.82, 0.07), heart_edge(0.15, (0, 0.44)), 0.02, (-0.17, 0.17, 0.25, 0.62)), mark, "gloss"))
    if steam:
        for x, y, h in ((-0.12, 0.02, 0.42), (0.08, -0.04, 0.52)):
            pts = [(x + 0.05 * math.sin(t * 5.2 + x * 9), y, 0.84 + h * t) for t in np.linspace(0, 1, 9)]
            out.append((tube(pts, 0.042, taper=lambda u: math.sin(math.pi * (0.12 + 0.86 * u)) ** 0.7), steam, "soft"))
    return Thing(*out, grip=(0.6, 0, 0.42))


def glass(drink=("#ff5a2f", "#ff9a2e", "#ffcf4a"), ice=True, straw=("#ff4f7b", "#ffffff"), fruit="#ffc21f"):
    """A tall glass of something cold, with ice, a straw and a slice of fruit on its rim."""
    r = lambda z: 0.27 + 0.085 * z
    wall = lathe([(0.0005, 0.03), (0.2, 0.03), (r(0.03) - 0.012, 0.035), (r(0.05), 0.075), *((r(z), z) for z in np.linspace(0.12, 1.0, 8))])
    out = [
        (wall, "#eef8ff", "glass"),
        (_pot(0.24, r(0.1), 0.0, 0.1, 0.045), "#d6efff", "glass", dict(clear=0.45)),
        (tube(_circle(r(1.0), 1.0), 0.02, closed=True), "#eaf6ff", "glass", dict(clear=0.35)),
        (_pot(r(0.1) - 0.035, r(0.8) - 0.03, 0.1, 0.8, 0.03), drink, "wet", dict(sss=0.3)),
    ]
    if ice:
        for (x, y, z), a, b in (((-0.13, -0.12, 0.8), 24, 15), ((0.13, -0.08, 0.83), -31, 40), ((0.0, 0.1, 0.86), 12, 70)):
            out.append((box((0, 0, 0), (0.2, 0.2, 0.2), 0.045).turn(b, "z").turn(a, "y").move(x, y, z), "#f1fbff", "glass", dict(clear=0.55)))
    if straw:
        a, b = np.array([-0.08, 0.08, 0.16]), np.array([0.25, 0.1, 1.42])
        n = 9
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            out.append((_rod(p, q, 0.042), straw[i % 2] if not isinstance(straw, str) else straw, "gloss"))
    if fruit:
        out += slice_of(fruit).placed((-r(1.0) + 0.02, -0.03, 0.76), 0.42, -14, 0, -16).items
    out += _shine([(-0.14, -0.3, 0.7), (-0.13, -0.275, 0.36)], [(-0.128, -0.27, 0.27), (-0.126, -0.268, 0.24)], r=0.019)
    return Thing(*out, grip=(0, 0, 0.45))


def _rod(a, b, r):
    """A stick with flat ends."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    u = (b - a) / L

    def fn(X, Y, Z):
        t = (X - a[0]) * u[0] + (Y - a[1]) * u[1] + (Z - a[2]) * u[2]
        d = np.sqrt(np.maximum((X - a[0]) ** 2 + (Y - a[1]) ** 2 + (Z - a[2]) ** 2 - t * t, 1e-12))
        return smax(d - r, np.abs(t - L / 2) - L / 2, r * 0.12)

    return Shape(fn, np.minimum(a, b) - r, np.maximum(a, b) + r)


def _on(body, edge, out, box_, sink=0.05):
    from .shapes import on_skin

    return on_skin(body, edge, out, box_, sink)


def slice_of(color="#ffc21f", rind=None, light="#fff3c4"):
    """A round slice of lemon, orange or lime."""
    from .look import blend

    rind = rind or blend(color, "#ff8a00", 0.25)
    c = (0, 0, 0.5)
    out = [(disc(c, 0.5, 0.12, 0.05, "y"), rind, "gloss"), (disc(c, 0.43, 0.135, 0.02, "y"), light, "soft")]
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        d, s = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)])
        p = [d * 0.07, d * 0.36 + s * 0.115, d * 0.385, d * 0.36 - s * 0.115]
        out.append((slab(corners([(x, z + 0.5) for x, z in p], 0.022), 0.16, (-0.45, 0.45, 0.05, 0.95), 0.03), color, "wet"))
    return Thing(*out, grip=(0, 0, 0.5))


def boba(tea=("#8a5230", "#c98f5f", "#edc79b"), pearl="#241512", straw="#ff4f7b", cup="#e6f3ff"):
    """Milk tea with pearls, in a cup with a round lid."""
    r = lambda z: 0.27 + 0.11 * z
    out = [
        (lathe([(0.0005, 0.02), (0.22, 0.02), (r(0.02), 0.05), *((r(z), z) for z in np.linspace(0.1, 0.86, 7))]), cup, "glass"),
        (_pot(r(0.04) - 0.03, r(0.76) - 0.028, 0.045, 0.76, 0.03), tea, "clay", dict(rough=0.35)),
        (tube(_circle(r(0.87), 0.87), 0.035, closed=True), cup, "glass", dict(clear=0.3)),
        (lathe([(r(0.87), 0.88), (0.36, 0.98), (0.3, 1.09), (0.2, 1.17), (0.09, 1.205), (0.0005, 1.21)]), cup, "glass", dict(clear=0.86)),
    ]
    rng = np.random.default_rng(5)
    for row, z in enumerate((0.1, 0.205, 0.31)):
        for k in range(9 if row < 2 else 6):
            a = rad(-84 + 21 * k + (10 if row % 2 else 0) + (22 if row == 2 else 0)) + rng.uniform(-0.05, 0.05)
            q = r(z) - 0.062
            out.append((ball((q * math.sin(a), -q * math.cos(a), z + rng.uniform(-0.01, 0.01)), 0.058), pearl, "wet"))
    out.append((_rod((-0.05, 0.03, 0.3), (0.17, 0.05, 1.56), 0.062), straw, "gloss"))
    out += _shine([(-0.16, -0.32, 0.72), (-0.145, -0.29, 0.44)], r=0.02)
    return Thing(*out, grip=(0, 0, 0.45))


def donut(glaze="#ff7fb0", dough="#e9ac5f", sprinkles=("#ffffff", "#ffd23f", "#5fd0ff", "#7b45f5")):
    """A doughnut that looks at you."""
    c = (0, 0, 0.5)
    body = ring(c, 0.315, 0.35, "y")
    wavy = Shape(lambda X, Y, Z: Y + 0.045 - (0.035 * np.sin(np.arctan2(X, Z - 0.5) * 9 + 1) + 0.02 * np.sin(np.arctan2(X, Z - 0.5) * 5)) * np.clip(np.hypot(X, Z - 0.5) / 0.36, 0, 1.2) ** 2, (-9, -9, -9), (9, 0.2, 9))
    ice = body.grow(0.022).keep(wavy, 0.05)
    out = [(body, dough, "soft"), (ice, glaze, "gloss")]
    rng = np.random.default_rng(2)
    a0 = 0.0
    for i in range(30):
        a0 += 2.399963
        t = 0.315 + 0.115 * math.sin(i * 1.9)
        x, z = t * math.sin(a0), 0.5 + t * math.cos(a0)
        p, n = ice.at(x, z)
        w = np.cross(n, (math.cos(i * 2.1), 0, math.sin(i * 2.1)))
        w = w / np.linalg.norm(w) * 0.03
        out.append((limb(p + n * 0.006 - w, p + n * 0.006 + w, 0.0135), sprinkles[i % len(sprinkles)], "gloss"))
    return Thing(*out, grip=(0, 0, 0.1))


def icecream(scoops=("#ff9cc2", "#fff3dc"), cone="#e2a254", top="#e0243f"):
    """A cone with scoops, the last one on top, and a cherry."""
    tip, edge = (0, 0, 0.02), 0.56
    body = limb((0, 0, 0.06), (0, 0, edge), 0.035, 0.235).keep(below(edge + 0.02), 0.03)
    out = [(body, cone, "soft")]
    for s in (-1, 1):
        for k in range(-3, 6):
            pts = []
            for t in np.linspace(0, 1, 18):
                z = 0.08 + (edge - 0.09) * t
                r = 0.045 + 0.195 * (z - 0.06) / (edge - 0.06)
                a = s * (t * 2.0) + k * 0.7
                pts.append((r * math.sin(a), -r * math.cos(a), z))
            out.append((tube(pts, 0.012, sides=8), "#c37f34", "soft"))
    out.append((disc((0, 0, edge), 0.262, 0.08, 0.035), cone, "soft"))
    z = edge + 0.12
    for i, c in enumerate(scoops):
        r = 0.275 - 0.035 * i
        rng = np.random.default_rng(i + 4)
        skirt = [ball((r * 0.82 * math.sin(a), -r * 0.82 * math.cos(a), z - r * 0.45 + 0.02 * rng.random()), r * 0.3) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]
        out.append((ball((0, 0, z), (r, r, r * 0.92)).join(*skirt, soft=0.05), c, "clay", dict(rough=0.42, bump=0.8)))
        z += r * 1.12
    if top:
        out += [(ball((0.02, -0.02, z + 0.0), 0.085), top, "wet"), (tube([(0.02, -0.02, z + 0.07), (0.05, -0.02, z + 0.16), (0.12, -0.02, z + 0.22)], 0.012), "#5a8f2f", "soft")]
    return Thing(*out, grip=(0, 0, 0.3))


def cupcake(cream="#fff1f6", cup="#ff5d8f", top="#e0243f", cake="#c98546"):
    """A cupcake with cream and a cherry."""
    base = _pot(0.28, 0.38, 0, 0.42, 0.03)
    pleat = Shape(lambda X, Y, Z: base.fn(X, Y, Z) - 0.014 * np.cos(np.arctan2(X, -Y) * 22), base.lo - 0.02, base.hi + 0.02)
    out = [(pleat, cup, "cloth"), (ball((0, 0, 0.42), (0.385, 0.385, 0.12)), cake, "soft")]
    pts, z = [], 0.5
    for t in np.linspace(0, 1, 90):
        a, r = t * 2 * math.pi * 3.1, 0.29 * (1 - t) ** 0.75 + 0.02
        pts.append((r * math.sin(a), -r * math.cos(a), 0.5 + 0.42 * t))
    swirl = tube(pts, 0.115, taper=lambda u: 1 - 0.52 * u, n=200, sides=22)
    out += [(ball((0, 0, 0.56), (0.28, 0.28, 0.2)), cream, "soft"), (swirl, cream, "soft")]
    if top:
        out += [(ball((0.0, -0.01, 1.0), 0.085), top, "wet"), (tube([(0, -0.01, 1.07), (0.03, -0.01, 1.15), (0.1, -0.01, 1.2)], 0.011), "#5a8f2f", "soft")]
    return Thing(*out, grip=(0, 0, 0.2))


# ---- to win and to celebrate ----------------------------------------------------------


def gift(color="#7b45f5", ribbon="#ffd23f"):
    """A present with a bow."""
    out = [(box((0, 0, 0.32), (0.82, 0.82, 0.64), 0.05), color, "clay"), (box((0, 0, 0.7), (0.92, 0.92, 0.2), 0.055), color, "clay")]
    for w, d in ((0.17, 0.845), (0.845, 0.17)):
        out.append((box((0, 0, 0.32), (w, d, 0.655), 0.02), ribbon, "gloss"))
    for w, d in ((0.18, 0.95), (0.95, 0.18)):
        out.append((box((0, 0, 0.705), (w, d, 0.225), 0.03), ribbon, "gloss"))
    for s in (-1, 1):
        loop = [(0, 0, 0.84), (s * 0.13, 0.0, 1.0), (s * 0.3, 0.0, 1.07), (s * 0.36, 0.0, 0.97), (s * 0.24, 0.0, 0.88)]
        out.append((_flat_loop(loop, 0.085, 0.032), ribbon, "gloss"))
        out.append((limb((s * 0.03, -0.05, 0.83), (s * 0.25, -0.2, 0.82), 0.045, 0.04), ribbon, "gloss"))
    out.append((ball((0, -0.035, 0.875), (0.1, 0.1, 0.09)), ribbon, "gloss"))
    return Thing(*out, grip=(0, 0, 0.1))


def _flat_loop(pts, deep, thick):
    """A ribbon that goes round through the points and back, `deep` wide on both sides."""
    p = curve(pts, 40, closed=True)

    def fn(X, Y, Z):
        d = np.full(np.broadcast(X, Y, Z).shape, 1e9)
        for a, b in zip(p, np.roll(p, -1, 0)):
            ex, ez = b[0] - a[0], b[2] - a[2]
            t = np.clip(((X - a[0]) * ex + (Z - a[2]) * ez) / (ex * ex + ez * ez + 1e-12), 0, 1)
            d = np.minimum(d, (X - a[0] - ex * t) ** 2 + (Z - a[2] - ez * t) ** 2)
        a, b = np.sqrt(d) - thick * 0.35, np.abs(Y - p[0][1]) - deep
        return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - thick * 0.65

    m = np.array([thick, deep + thick, thick])
    return Shape(fn, p.min(0) - m, p.max(0) + m)


def balloon(color="#ff4f7b", string="#ffffff", long=0.62):
    """A balloon on a string. m.put() some of them, each a little different, for a bunch."""
    z = long + 0.4
    skin = ball((0, 0, z), (0.31, 0.31, 0.37)).join(limb((0, 0, z - 0.3), (0, 0, z - 0.4), 0.1, 0.03), soft=0.1)
    out = [(skin, color, "gloss", dict(sss=0.25, coat=0.8, coat_rough=0.05)), (_pot(0.055, 0.02, z - 0.44, z - 0.385, 0.01), color, "gloss")]
    if string:
        out.append((tube([(0, 0, z - 0.43), (0.03, 0, z - 0.6), (-0.03, 0, z - 0.8), (0.0, 0, 0)], 0.0095, sides=8), string, "soft"))
    out += _shine([(-0.13, -0.245, z + 0.17), (-0.175, -0.245, z + 0.03)], r=0.024)
    return Thing(*out, grip=(0, 0, 0.12))


def trophy(color=GOLD, base="#3a2f55", mark="#fff3c9"):
    """A cup for whoever won."""
    cup = Shape(lambda X, Y, Z: smax(ball((0, 0, 0.93), (0.36, 0.36, 0.5)).fn(X, Y, Z), Z - 0.95, 0.03), (-0.37, -0.37, 0.42), (0.37, 0.37, 0.96))
    cup = cup.join(limb((0, 0, 0.46), (0, 0, 0.25), 0.06, 0.055), soft=0.12).join(_pot(0.2, 0.12, 0.2, 0.28, 0.03), soft=0.06)
    hole = ball((0, 0, 0.98), (0.31, 0.31, 0.36))
    ears = [ring((s * 0.36, 0, 0.76), 0.145, 0.07, "y") for s in (-1, 1)]
    whole = cup.join(*ears, soft=0.03).cut(hole, 0.03)
    return Thing(
        (whole, color, "metal"),
        (tube(_circle(0.345, 0.945), 0.03, closed=True), color, "metal"),
        (_pot(0.26, 0.22, 0, 0.2, 0.035), base, "gloss"),
        (_on(cup, star_edge(0.13, 0.5, c=(0, 0.72), round=0.02), 0.025, (-0.16, 0.16, 0.56, 0.88)), mark, "gloss"),
        grip=(0, 0, 0.3),
    )


def medal(color=GOLD, ribbon=("#ff4f5e", "#ffffff"), mark="#fff3c9"):
    """A medal on a ribbon."""
    c = (0, 0, 0.34)
    out = []
    for s in (-1, 1):
        for w, col, y in ((0.2, ribbon[0], 0.0), (0.07, ribbon[1], -0.012)):
            x0, x1 = s * 0.3, s * 0.03
            out.append((slab(corners([(x0 - w / 2, 1.05), (x0 + w / 2, 1.05), (x1 + w / 2, 0.5), (x1 - w / 2, 0.5)], 0.004), 0.05, (-0.45, 0.45, 0.45, 1.08), 0.015).move(0, y + 0.03 * (s > 0), 0), col, "cloth"))
    out += [(disc(c, 0.33, 0.1, 0.04, "y"), color, "metal"), (ring((0, -0.045, 0.34), 0.285, 0.045, "y"), color, "metal"), (slab(star_edge(0.19, 0.5, c=(0, 0.34), round=0.02), 0.15, (-0.25, 0.25, 0.1, 0.6), 0.03), mark, "gloss"), (ring((0, 0, 0.69), 0.045, 0.035, "y"), color, "metal")]
    return Thing(*out, grip=(0, 0, 0.95))


def star(color=GOLD):
    """A fat, soft star."""
    return Thing((slab(star_edge(0.47, 0.56, c=(0, 0.47), round=0.055), 0.34, (-0.56, 0.56, 0.0, 1.03), 0.09, puff=0.26), color, "gloss"), grip=(0, 0, 0.2))


def heart(color="#ff3d5e"):
    """A fat, soft heart."""
    return Thing((slab(heart_edge(0.52, (0, 0.47), 0.09), 0.44, (-0.54, 0.54, -0.02, 1.0), 0.12, puff=0.27), color, "gloss"), grip=(0, 0, 0.15))


def coin(color=GOLD, mark="star", inner="#ffd766"):
    """A coin. `mark` is "star", "heart", or a letter or a sign: coin(mark="P")."""
    c = (0, 0, 0.45)
    out = [(disc(c, 0.45, 0.15, 0.045, "y"), color, "metal"), (disc(c, 0.35, 0.16, 0.01, "y"), inner, "metal", dict(rough=0.34)), (ring((0, -0.07, 0.45), 0.385, 0.05, "y"), color, "metal")]
    if mark in ("star", "heart"):
        edge = star_edge(0.2, 0.52, c=(0, 0.45), round=0.025) if mark == "star" else heart_edge(0.2, (0, 0.45), 0.04)
        out.append((slab(edge, 0.23, (-0.26, 0.26, 0.2, 0.72), 0.03), color, "metal"))
    elif mark:
        out.append(dict(words=mark, high=0.36, color=color, at=(0, -0.1, 0.45), look_="metal", deep=0.02, puff=0.03, wide=0.5))
    return Thing(*out, grip=(0, 0, 0.1))


def bolt(color="#ffd21f"):
    """A flash of lightning: fast, power, a streak."""
    e = corners([(-0.06, 1.0), (0.27, 1.0), (0.1, 0.63), (0.31, 0.63), (-0.16, 0.0), (-0.04, 0.45), (-0.27, 0.45)], 0.05)
    return Thing((slab(e, 0.24, (-0.34, 0.38, -0.07, 1.07), 0.07), color, "gloss"), grip=(0, 0, 0.25))


def tick(color="#26c281", plate="#ffffff"):
    """A tick on a round plate: done, paid, safe."""
    e = corners([(-0.25, 0.5), (-0.09, 0.33), (0.25, 0.68)], 0)
    line = lambda X, Z: np.minimum(_seg(X, Z, (-0.2, 0.5), (-0.06, 0.36)), _seg(X, Z, (-0.06, 0.36), (0.22, 0.64))) - 0.062
    return Thing((disc((0, 0, 0.5), 0.5, 0.2, 0.08, "y"), color, "gloss"), (slab(line, 0.3, (-0.3, 0.32, 0.26, 0.74), 0.045), plate, "soft"), grip=(0, 0, 0.1))


def _seg(X, Z, a, b):
    ex, ez = b[0] - a[0], b[1] - a[1]
    t = np.clip(((X - a[0]) * ex + (Z - a[1]) * ez) / (ex * ex + ez * ez), 0, 1)
    return np.hypot(X - a[0] - ex * t, Z - a[1] - ez * t)


# ---- to go somewhere --------------------------------------------------------------------


def rocket(color="#ffffff", trim="#ff4a3d", window="#3aa8ff", flame=("#ff5a1f", "#ffd23f")):
    """A rocket. Lean it: m.put(rocket(), lean=24)."""
    body = ball((0, 0, 0.62), (0.235, 0.235, 0.5)).keep(above(0.27), 0.03)
    nose = body.grow(0.008).keep(above(0.83), 0.01)
    out = [(body, color, "gloss"), (nose, trim, "gloss"), (body.grow(0.012).keep(above(0.3), 0.01).keep(below(0.36), 0.01), trim, "gloss"), (_pot(0.12, 0.17, 0.18, 0.28, 0.02), STEEL, "metal")]
    for a in (0, 120, 240):
        fin = slab(corners([(0.12, 0.5), (0.36, 0.24), (0.36, 0.1), (0.13, 0.26)], 0.03), 0.07, (0.05, 0.42, 0.05, 0.56), 0.028)
        out.append((fin.turn(a + 90 - 48, "z"), trim, "gloss"))
    y = body.front(0, 0.66)
    out += [(ring((0, y - 0.005, 0.66), 0.098, 0.05, "y"), SILVER, "metal"), (ball((0, y + 0.02, 0.66), (0.095, 0.05, 0.095)), window, "wet")]
    if flame:
        out += [(ball((0, 0, 0.1), (0.115, 0.115, 0.2)).keep(below(0.2), 0.02), flame, "light", dict(glow=1.0)), (ball((0, -0.075, 0.14), (0.06, 0.05, 0.11)), "#fff6cf", "light", dict(glow=1.2))]
    return Thing(*out, grip=(0, 0, 0.45))


def plane(color="#ffffff", fold="#d5dcf5"):
    """A paper plane that flies to the right."""
    nose, tail = np.array([0.55, -0.02, 0.72]), np.array([-0.4, 0.0, 0.3])
    far, near, keel = np.array([-0.32, 0.38, 0.62]), np.array([-0.52, -0.36, 0.5]), np.array([-0.2, -0.02, 0.12])
    mid1, mid2 = np.array([-0.34, 0.06, 0.42]), np.array([-0.38, -0.06, 0.38])
    return Thing((sheet(nose, far, mid1, 0.028), color, "soft"), (sheet(nose, mid2, near, 0.028), color, "soft"), (sheet(nose, mid2, keel, 0.024), fold, "soft"), (sheet(nose, mid1, keel, 0.024), fold, "soft"), grip=(-0.1, 0, 0.32))


def pin(color="#ff3d4f", eye="#ffffff"):
    """A pin on a map."""
    head = ball((0, 0, 0.68), 0.32)
    body = head.join(limb((0, 0, 0.5), (0, 0, 0.04), 0.23, 0.03), soft=0.12)
    y = body.front(0, 0.7)
    return Thing((body, color, "gloss"), (disc((0, y + 0.045, 0.7), 0.145, 0.12, 0.04, "y"), eye, "soft"), grip=(0, 0, 0.2))


def umbrella(color="#ff4f7b", other="#ffffff", handle="#8a5230"):
    """An open umbrella, held up."""
    dome = ball((0, 0, 0.66), (0.6, 0.6, 0.42)).hollow(0.035)
    n = 8

    def fn(X, Y, Z):
        a = np.arctan2(X, -Y) * n / 2
        return smax(dome.fn(X, Y, Z), 0.66 + 0.07 * np.abs(np.cos(a)) - Z, 0.02)

    def panels(odd):
        def g(X, Y, Z):
            a = np.sin(np.arctan2(X, -Y) * n / 2 + math.pi / 2)
            return smax(fn(X, Y, Z), (-a if odd else a) * np.hypot(X, Y) * 0.35, 0.004)

        return Shape(g, (-0.61, -0.61, 0.62), (0.61, 0.61, 1.09))

    hook = [(0, 0, 1.14), (0, 0, 0.7), (0, 0, 0.12), (0.03, 0, 0.03), (0.1, 0, 0.0), (0.17, 0, 0.04), (0.18, 0, 0.1)]
    return Thing((panels(False), color, "cloth"), (panels(True), other, "cloth"), (tube(hook[:3], 0.02, smooth=False), SILVER, "metal"), (tube(curve([(0, 0, 0.2), *hook[2:]], 40), 0.036, smooth=False), handle, "gloss"), (ball((0, 0, 1.1), (0.035, 0.035, 0.06)), SILVER, "metal"), grip=(0, 0, 0.24))


def parcel(color="#dba25f", tape="#f6d9a6", label="#ffffff"):
    """A box on its way to somebody."""
    out = [(box((0, 0, 0.36), (0.9, 0.78, 0.72), 0.03), color, "clay", dict(bump=0.2)), (box((0, 0, 0.36), (0.19, 0.795, 0.735), 0.012), tape, "gloss")]
    y = -0.39
    out.append((slab(round_edge(0.27, 0.19, 0.03, (0.26, 0.2)), 0.03, (0.1, 0.42, 0.08, 0.32), 0.01).move(0, y, 0), label, "soft"))
    for k, w in ((0.24, 0.17), (0.2, 0.12), (0.16, 0.15)):
        out.append((limb((0.26 - 0.085, y - 0.016, k), (0.26 - 0.085 + w, y - 0.016, k), 0.009), "#8d93a8", "flat"))
    return Thing(*out, grip=(0, 0, 0.1))


def suitcase(color="#1fb5a8", trim="#ffffff", sticker="#ffd23f"):
    """A suitcase for a journey."""
    body = box((0, 0, 0.42), (0.92, 0.36, 0.66), 0.12)
    out = [(body, color, "gloss")]
    for x in (-0.28, 0.28):
        out.append((body.grow(0.014).keep(within(0.045).move(x), 0.01), trim, "gloss"))
    out.append((tube([(-0.16, 0, 0.74), (-0.15, 0, 0.86), (-0.08, 0, 0.9), (0.08, 0, 0.9), (0.15, 0, 0.86), (0.16, 0, 0.74)], 0.036), trim, "gloss"))
    for x in (-0.3, 0.3):
        out.append((disc((x, -0.02, 0.055), 0.06, 0.09, 0.025, "x"), INK, "rubber"))
    if sticker:
        out.append((slab(star_edge(0.1, 0.52, c=(0.0, 0.4), round=0.015), 0.38, (-0.13, 0.13, 0.27, 0.53), 0.01), sticker, "soft"))
    return Thing(*out, grip=(0, 0, 0.9))


# ---- to work and to learn --------------------------------------------------------------------


def bulb(color="#ffd23f", base="#aab0c4"):
    """A light bulb: an idea."""
    skin = ball((0, 0, 0.68), 0.33).join(limb((0, 0, 0.5), (0, 0, 0.3), 0.17, 0.135), soft=0.2)
    out = [
        (skin, color, "jelly", dict(clear=0.42, glow=0.22)),
        (tube([(-0.055, 0, 0.32), (-0.07, 0, 0.55), (-0.11, 0, 0.68), (-0.05, 0, 0.62), (0, 0, 0.7), (0.05, 0, 0.62), (0.11, 0, 0.68), (0.07, 0, 0.55), (0.055, 0, 0.32)], 0.017), "#ffffff", "light", dict(glow=2.2)),
        (ball((0, 0, 0.02), (0.07, 0.07, 0.045)), INK, "gloss"),
    ]
    for z, r in ((0.23, 0.15), (0.155, 0.145), (0.08, 0.13)):
        out.append((disc((0, 0, z), r, 0.085, 0.04), base, "metal"))
    out += _shine([(-0.2, -0.2, 0.86), (-0.255, -0.18, 0.72)], r=0.026)
    return Thing(*out, grip=(0, 0, 0.16))


def book(color="#2f6bff", mark="#ffd23f", pages=PAPER):
    """A thick book that stands and shows its cover."""
    out = [
        (box((0.02, 0, 0.5), (0.68, 0.2, 0.92), 0.02), pages, "soft"),
        (box((0, -0.115, 0.5), (0.76, 0.05, 1.0), 0.022), color, "clay"),
        (box((0, 0.115, 0.5), (0.76, 0.05, 1.0), 0.022), color, "clay"),
        (limb((-0.36, 0, 0.09), (-0.36, 0, 0.91), 0.128).keep(within(0.045).move(-0.4), 0.02).keep(above(0.001)).keep(below(0.999)), color, "clay"),
    ]
    if mark:
        out.append((slab(star_edge(0.17, 0.52, c=(0.03, 0.62), round=0.025), 0.05, (-0.2, 0.26, 0.4, 0.84), 0.015).move(0, -0.145, 0), mark, "metal"))
        for z, w in ((0.3, 0.17), (0.21, 0.1)):
            out.append((limb((0.03 - w, -0.142, z), (0.03 + w, -0.142, z), 0.021), mark, "metal"))
    return Thing(*out, grip=(0, 0, 0.12))


def books(colors=("#ff5d73", "#ffc42e", "#2f6bff")):
    """A pile of books."""
    out, z = [], 0.0
    for i, (c, w, h, a) in enumerate(zip(colors, (1.0, 0.88, 0.94), (0.24, 0.2, 0.22), (4, -9, 7))):
        d = 0.68 - 0.04 * i
        for s in (box((0, 0, z + 0.025), (w, d, 0.05), 0.02), box((0, 0, z + h - 0.025), (w, d, 0.05), 0.02), limb((-w / 2 + 0.05, -d / 2 + 0.02, z + h / 2), (-w / 2 + 0.05, d / 2 - 0.02, z + h / 2), h / 2).keep(within(0.05).move(-w / 2 + 0.03), 0.02)):
            out.append((s.turn(a, "z"), c, "clay"))
        out.append((box((0.02, 0, z + h / 2), (w - 0.07, d - 0.06, h - 0.08), 0.01).turn(a, "z"), PAPER, "soft"))
        z += h
    return Thing(*out, grip=(0, 0, 0.1))


def pencil(color="#ffc21f", rubber="#ff8fa8"):
    """A pencil that stands on its point. Lean it: m.put(pencil(), lean=30)."""

    def six(X, Y, Z):
        a = np.abs(X), np.abs(Y)
        return smax(np.maximum(a[0] * 0.8660254 + a[1] * 0.5, a[1]) - 0.105, np.abs(Z - 0.6) - 0.32, 0.02)

    wood = limb((0, 0, 0.05), (0, 0, 0.3), 0.028, 0.108).keep(below(0.3), 0.01)
    return Thing((Shape(six, (-0.13, -0.13, 0.27), (0.13, 0.13, 0.93)), color, "gloss"), (wood, "#f3cf9b", "soft"), (limb((0, 0, 0.02), (0, 0, 0.09), 0.018, 0.043), INK, "gloss"), (disc((0, 0, 0.95), 0.118, 0.1, 0.02), SILVER, "metal"), (disc((0, 0, 1.05), 0.108, 0.16, 0.06), rubber, "soft"), grip=(0, 0, 0.5))


def clock(color="#ff4a3d", face=PAPER, hands=INK, at=(10, 10)):
    """An alarm clock. `at` is (hour, minute)."""
    c = np.array([0, 0, 0.47])
    out = [(disc(c, 0.39, 0.26, 0.08, "y"), color, "gloss"), (disc(c + (0, -0.05, 0), 0.325, 0.2, 0.02, "y"), face, "soft"), (ring(c + (0, -0.125, 0), 0.345, 0.07, "y"), color, "gloss")]
    y = -0.165
    for i in range(12):
        a = 2 * math.pi * i / 12
        d, l = np.array([math.sin(a), 0, math.cos(a)]), 0.05 if i % 3 == 0 else 0.018
        out.append((limb(c + (0, y + 0.015, 0) + d * (0.27 - l), c + (0, y + 0.015, 0) + d * 0.27, 0.014), hands, "flat"))
    h, m = at
    for a, l, r in ((rad(30 * (h % 12) + m / 2), 0.15, 0.026), (rad(6 * m), 0.215, 0.02)):
        out.append((limb(c + (0, y - 0.005, 0), c + (l * math.sin(a), y - 0.005, l * math.cos(a)), r), hands, "gloss"))
    out.append((ball(c + (0, y - 0.01, 0), 0.036), color, "gloss"))
    for s in (-1, 1):
        d = np.array([math.sin(rad(34 * s)), 0, math.cos(rad(34 * s))])
        bell = ball((0, 0, 0), (0.155, 0.155, 0.13)).keep(above(0), 0.02).turn(34 * s, "y").move(*(c + d * 0.42))
        out += [(bell, GOLD, "metal"), (limb(c + d * 0.36, c + d * 0.57, 0.022), STEEL, "metal")]
        out.append((limb((s * 0.2, 0, 0.15), (s * 0.29, 0, 0.035), 0.045, 0.035), color, "gloss"))
    return Thing(*out, grip=(0, 0, 0.15))


def calendar(color="#ff4f5e", paper="#ffffff", day=(2, 1), dots="#cfd3e2"):
    """A page of a calendar; `day` is the row and the place of the day that counts."""
    out = [(slab(round_edge(0.92, 0.86, 0.1, (0, 0.43)), 0.14, (-0.47, 0.47, 0, 0.87), 0.04), paper, "soft"), (slab(lambda X, Z: smax(round_edge(0.93, 0.87, 0.1, (0, 0.43))(X, Z), 0.64 - Z, 0.01), 0.16, (-0.47, 0.47, 0.62, 0.88), 0.04), color, "gloss")]
    for x in (-0.24, 0.24):
        out.append((limb((x, -0.03, 0.8), (x, -0.03, 0.95), 0.036), "#ffffff", "gloss"))
    for r in range(3):
        for k in range(4):
            x, z = -0.29 + k * 0.193, 0.52 - r * 0.17
            if (r, k) == tuple(day):
                out.append((slab(heart_edge(0.105, (x, z), 0.02), 0.19, (x - 0.12, x + 0.12, z - 0.12, z + 0.12), 0.03), color, "gloss"))
            else:
                out.append((disc((x, 0, z), 0.052, 0.16, 0.012, "y"), dots, "soft"))
    return Thing(*out, grip=(0, 0, 0.1))


def camera(color="#fff3e2", grip_="#ff6238", lens="#1d2340"):
    """A camera."""
    body = box((0, 0, 0.36), (1.02, 0.34, 0.66), 0.12)
    c = (0.06, -0.17, 0.35)
    out = [
        (body.join(box((0.06, 0, 0.7), (0.4, 0.28, 0.16), 0.07), soft=0.06), color, "clay"),
        (body.grow(0.012).keep(above(0.12), 0.01).keep(below(0.5), 0.01), grip_, "clay", dict(bump=1.0, grain=12)),
        (disc((c[0], -0.2, c[2]), 0.255, 0.2, 0.04, "y"), "#ffffff", "gloss"),
        (disc((c[0], -0.3, c[2]), 0.2, 0.14, 0.03, "y"), INK, "gloss"),
        (ball((c[0], -0.33, c[2]), (0.145, 0.07, 0.145)), ("#3d57d8", "#141a3a"), "wet"),
        (ring((c[0], -0.375, c[2]), 0.155, 0.03, "y"), STEEL, "metal"),
        (disc((-0.34, 0, 0.72), 0.085, 0.09, 0.03), "#ff4a3d", "gloss"),
        (slab(round_edge(0.15, 0.09, 0.03, (-0.33, 0.57)), 0.37, (-0.42, -0.24, 0.51, 0.63), 0.015), "#fff6cf", "light", dict(glow=0.6)),
        (ball((c[0] - 0.05, -0.395, c[2] + 0.055), (0.026, 0.01, 0.026)), "#ffffff", "light"),
        (ball((c[0] + 0.045, -0.395, c[2] - 0.05), (0.012, 0.008, 0.012)), "#ffffff", "light"),
    ]
    return Thing(*out, grip=(0.45, 0, 0.3))


def phone(color="#24212e", screen=("#7b45f5", "#c9a2ff"), app="heart", app_color="#ffffff"):
    """A phone. `app` is what is on its screen: "heart", "chat", "tiles" or None."""
    out = [(slab(round_edge(0.54, 1.06, 0.11, (0, 0.53)), 0.1, (-0.28, 0.28, 0, 1.07), 0.04), color, "gloss"), (slab(round_edge(0.475, 0.995, 0.085, (0, 0.53)), 0.106, (-0.25, 0.25, 0.02, 1.04), 0.004), screen, "light", dict(glow=0.55, rough=0.3)), (limb((-0.05, -0.053, 0.985), (0.05, -0.053, 0.985), 0.016), color, "gloss")]
    if app == "heart":
        out.append((slab(heart_edge(0.155, (0, 0.55), 0.03), 0.2, (-0.18, 0.18, 0.36, 0.74), 0.03, puff=0.1), app_color, "gloss"))
    elif app == "chat":
        for x, z, w, c in ((-0.05, 0.78, 0.3, app_color), (0.06, 0.6, 0.27, "#ffd23f"), (-0.03, 0.42, 0.33, app_color)):
            out.append((slab(round_edge(w, 0.125, 0.06, (x, z)), 0.17, (x - w / 2 - 0.01, x + w / 2 + 0.01, z - 0.07, z + 0.07), 0.03), c, "soft"))
    elif app == "tiles":
        for i, c in enumerate(("#ffd23f", "#ff6f91", "#5fd0ff", "#7ee08a", "#ffffff", "#ff9a3d")):
            x, z = (i % 2 - 0.5) * 0.2, 0.75 - (i // 2) * 0.2
            out.append((slab(round_edge(0.155, 0.155, 0.045, (x, z)), 0.16, (x - 0.09, x + 0.09, z - 0.09, z + 0.09), 0.025), c, "gloss"))
    out.append((limb((-0.07, -0.056, 0.085), (0.07, -0.056, 0.085), 0.011), "#ffffff", "flat"))
    return Thing(*out, grip=(0, 0, 0.25))


def laptop(color=SILVER, screen=("#2f6bff", "#7fd0ff"), window="#ffffff"):
    """A laptop, open."""
    out = [(box((0, -0.1, 0.04), (1.16, 0.74, 0.075), 0.035), color, "clay"), (box((0, -0.03, 0.078), (0.98, 0.36, 0.012), 0.005), "#59607a", "soft"), (box((0, -0.33, 0.078), (0.3, 0.17, 0.01), 0.004), "#c3c9d9", "soft")]
    lid = lambda s: s.turn(-14, "x", (0, 0, 0)).move(0, 0.25, 0.07)
    out.append((lid(slab(round_edge(1.12, 0.76, 0.07, (0, 0.38)), 0.05, (-0.57, 0.57, 0, 0.77), 0.02)), color, "clay"))
    out.append((lid(slab(round_edge(1.04, 0.67, 0.035, (0, 0.385)), 0.055, (-0.53, 0.53, 0.03, 0.73), 0.003)), screen, "light", dict(glow=0.6)))
    if window:
        out.append((lid(slab(round_edge(0.62, 0.4, 0.04, (-0.08, 0.36)), 0.1, (-0.4, 0.24, 0.15, 0.57), 0.02)), window, "soft"))
        for x, z, w, c in ((-0.2, 0.45, 0.24, "#ffb52e"), (-0.12, 0.35, 0.4, "#d8dcea"), (-0.16, 0.27, 0.32, "#d8dcea")):
            out.append((lid(limb((x - w / 2 + 0.02, -0.052, z), (x + w / 2 - 0.02, -0.052, z), 0.022)), c, "soft"))
        out.append((lid(disc((0.33, -0.06, 0.24), 0.12, 0.1, 0.035, "y")), "#ff5d73", "gloss"))
    return Thing(*out, grip=(0, 0, 0.1))


def lock(color=GOLD, shackle="#c5cad8", open=False):
    """A padlock. `open=True` for one that is not."""
    body = box((0, 0, 0.32), (0.78, 0.36, 0.64), 0.15)
    up = 0.13 if open else 0.0
    line = [(-0.23, 0, 0.45 + up), (-0.23, 0, 0.72 + up), (-0.17, 0, 0.9 + up), (0, 0, 0.98 + up), (0.17, 0, 0.9 + up), (0.23, 0, 0.72 + up), (0.23, 0, (0.45 if not open else 0.7 + up))]
    y = -0.185
    return Thing((tube(line, 0.068, n=60), shackle, "metal"), (body, color, "gloss"), (ball((0, y, 0.38), (0.082, 0.03, 0.082)).join(limb((0, y, 0.36), (0, y, 0.2), 0.036, 0.05), soft=0.02).keep(ahead(-0.17), 0.01), INK, "gloss"), grip=(0, 0, 0.15))


def key(color=GOLD, inner="#ff5d73"):
    """A key. Lean it: m.put(key(), lean=32)."""
    head = ring((0, 0, 0.78), 0.175, 0.115, "y")
    shaft = head.join(limb((0, 0, 0.58), (0, 0, 0.05), 0.055), soft=0.05).join(box((0.11, 0, 0.1), (0.2, 0.085, 0.085), 0.03), box((0.09, 0, 0.25), (0.17, 0.085, 0.085), 0.03), soft=0.03)
    return Thing((shaft, color, "metal"), (disc((0, 0, 0.555), 0.095, 0.07, 0.03), color, "metal"), grip=(0, 0, 0.75))


def bell(color=GOLD, news="#ff3d4f"):
    """A bell; `news` is the dot that says there is some."""
    side = [(0.0005, 0.155), (0.35, 0.155), (0.395, 0.165), (0.415, 0.19), (0.405, 0.22), (0.36, 0.275), (0.315, 0.35), (0.285, 0.45), (0.27, 0.56), (0.255, 0.67), (0.215, 0.76), (0.15, 0.82), (0.07, 0.848), (0.0005, 0.853)]
    out = [(lathe([(max(x, 0.0005), z) for x, _, z in curve([(x, 0, z) for x, z in side], 90)]), color, "metal"), (tube(_circle(0.405, 0.195), 0.034, closed=True), color, "metal"), (ball((0, -0.03, 0.1), 0.1), "#ff9d1f", "metal"), (ring((0, 0, 0.9), 0.055, 0.05, "y"), color, "metal")]
    if news:
        out.append((ball((0.24, -0.2, 0.76), 0.14), news, "gloss"))
    return Thing(*out, grip=(0, 0, 0.9))


def mail(color="#ffffff", seal="#ff3d5e", inner="#d8e0fb"):
    """A letter with a heart on it."""
    out = [
        (slab(round_edge(1.04, 0.72, 0.07, (0, 0.36)), 0.14, (-0.53, 0.53, 0, 0.73), 0.045), color, "soft"),
        (slab(corners([(-0.46, 0.655), (0.46, 0.655), (0.03, 0.27), (-0.03, 0.27)], 0.045), 0.07, (-0.53, 0.53, 0.2, 0.72), 0.03).move(0, -0.07, 0), color, "soft"),
        (tube([(-0.475, -0.092, 0.64), (-0.02, -0.112, 0.245), (0.02, -0.112, 0.245), (0.475, -0.092, 0.64)], 0.011, smooth=False), inner, "soft"),
    ]
    if seal:
        out.append((slab(heart_edge(0.13, (0, 0.33), 0.03), 0.1, (-0.15, 0.15, 0.17, 0.49), 0.03, puff=0.09).move(0, -0.13, 0), seal, "gloss"))
    return Thing(*out, grip=(0, 0, 0.12))


def megaphone(color="#ff4a3d", horn="#ffffff", sound="#ffc42e"):
    """A megaphone that calls to the right."""
    a, b = np.array([-0.32, 0.05, 0.44]), np.array([0.26, -0.12, 0.7])
    u = (b - a) / np.linalg.norm(b - a)

    def cone(X, Y, Z, grow=0.0):
        t = (X - a[0]) * u[0] + (Y - a[1]) * u[1] + (Z - a[2]) * u[2]
        d = np.sqrt(np.maximum((X - a[0]) ** 2 + (Y - a[1]) ** 2 + (Z - a[2]) ** 2 - t * t, 1e-12))
        return t, d

    L = float(np.linalg.norm(b - a))
    r = lambda t: 0.105 + 0.23 * np.clip(t / L, 0, 1.1) ** 1.6

    def shell(X, Y, Z):
        t, d = cone(X, Y, Z)
        return smax(smax(np.abs(d - r(t)) - 0.022, np.abs(t - L / 2) - L / 2, 0.02), -t, 0.02) * 0.85

    def back(X, Y, Z):
        t, d = cone(X, Y, Z)
        return smax(d - r(t) - 0.024, np.abs(t - 0.06) - 0.13, 0.04) * 0.85

    lo, hi = np.minimum(a, b) - 0.4, np.maximum(a, b) + 0.4
    v = np.cross(u, (0, 1, 0.0))
    v /= np.linalg.norm(v)
    w = np.cross(u, v)
    rim = [b + (v * math.cos(k) + w * math.sin(k)) * float(r(L)) for k in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
    out = [(Shape(shell, lo, hi), horn, "gloss"), (Shape(back, lo, hi), color, "gloss"), (tube(rim, 0.036, closed=True), color, "gloss"), (ball(a + u * 0.24, 0.11), "#ffd9c9", "soft"), (limb(a + u * 0.14 + (0.0, 0, -0.1), a + u * 0.17 + (0.05, 0, -0.42), 0.06, 0.055), color, "gloss")]
    if sound:
        for s, l in ((-34, 0.13), (0, 0.17), (34, 0.13)):
            d = u * math.cos(rad(s)) + v * math.sin(rad(s)) * -1
            q = b + u * 0.02
            out.append((limb(q + d * 0.44, q + d * (0.44 + l), 0.03), sound, "gloss"))
    return Thing(*out, grip=tuple(a + u * 0.16 + (0.03, 0, -0.3)))


def mic(color="#24212e", head="#c5cad8", ring_="#ff4f7b"):
    """A microphone. Lean it: m.put(mic(), lean=28)."""
    c = np.array([0, 0, 0.82])
    grid = ball(c, 0.215)
    mesh = Shape(lambda X, Y, Z: grid.fn(X, Y, Z) - 0.005 * np.cos(np.arctan2(X, -Y) * 30) * np.clip(1.25 - np.abs(Z - 0.82) / 0.17, 0, 1) - 0.005 * np.cos((Z - 0.82) * 130), grid.lo - 0.02, grid.hi + 0.02)
    return Thing((mesh, head, "metal", dict(rough=0.32)), (disc((0, 0, 0.7), 0.205, 0.07, 0.03), ring_, "gloss"), (limb((0, 0, 0.6), (0, 0, 0.09), 0.145, 0.085), color, "gloss"), (limb((0, -0.118, 0.5), (0, -0.108, 0.43), 0.026), ring_, "gloss"), grip=(0, 0, 0.35))


def gamepad(color="#ffffff", trim="#7b45f5", buttons=("#ff5d73", "#ffc42e", "#26c281", "#2f9bff")):
    """A game controller that lies in two hands and looks at you."""
    core = slab(round_edge(0.9, 0.44, 0.2, (0, 0.62)), 0.26, (-0.46, 0.46, 0.39, 0.85), 0.11)
    grips = [limb((s * 0.32, 0.0, 0.56), (s * 0.45, 0.02, 0.24), 0.165, 0.125) for s in (-1, 1)]
    body = core.join(*grips, soft=0.14)
    out = [(body, color, "clay", dict(rough=0.38))]
    f = lambda x, z: body.front(x, z)
    x, z = -0.29, 0.66
    for w, h in ((0.17, 0.056), (0.056, 0.17)):
        out.append((slab(round_edge(w, h, 0.02, (x, z)), 0.07, (x - 0.1, x + 0.1, z - 0.1, z + 0.1), 0.02).move(0, f(x, z) - 0.012, 0), INK, "gloss"))
    for (dx, dz), c in zip(((0, 0.075), (0.075, 0), (0, -0.075), (-0.075, 0)), buttons):
        out.append((ball((0.29 + dx, f(0.29 + dx, 0.66 + dz) - 0.008, 0.66 + dz), (0.037, 0.03, 0.037)), c, "gloss"))
    for x in (-0.13, 0.13):
        y = f(x, 0.5)
        out += [(disc((x, y, 0.5), 0.085, 0.03, 0.01, "y"), trim, "gloss"), (disc((x, y - 0.045, 0.5), 0.066, 0.075, 0.025, "y"), INK, "rubber")]
    out.append((slab(heart_edge(0.055, (0, 0.72), 0.012), 0.05, (-0.07, 0.07, 0.64, 0.8), 0.015).move(0, f(0, 0.72) - 0.01, 0), trim, "gloss"))
    return Thing(*out, grip=(0.42, 0, 0.34))


def magnifier(color="#5a2ee0", lens=("#a9dcff", "#e6f7ff")):
    """A magnifying glass. Lean it: m.put(magnifier(), lean=-32)."""
    c = np.array([0, 0, 0.72])
    return Thing((ring(c, 0.27, 0.095, "y"), color, "gloss"), (disc(c, 0.25, 0.045, 0.02, "y"), lens, "glass", dict(clear=0.72)), (limb((0, 0, 0.42), (0, 0, 0.36), 0.045), SILVER, "metal"), (limb((0, 0, 0.33), (0, 0, 0.06), 0.06, 0.075), color, "gloss"), *_shine([(-0.14, -0.04, 0.84), (-0.17, -0.04, 0.73)], r=0.022), grip=(0, 0, 0.16))


# ---- to buy, to wear, to have around ----------------------------------------------------------------


def bag(color="#ff6fa3", handle="#ffffff", mark="#ffffff"):
    """A shopping bag."""
    body = Shape(lambda X, Y, Z: box((0, 0, 0.37), (0.78, 0.36, 0.74), 0.04).fn(X / (1 + 0.1 * (0.37 - Z)), Y, Z), (-0.42, -0.19, 0), (0.42, 0.19, 0.75))
    body = body.cut(box((0, 0, 0.75), (0.66, 0.28, 0.2), 0.02), 0.02)
    out = [(body, color, "clay", dict(bump=0.12))]
    for y in (-0.165, 0.165):
        out.append((tube([(-0.17, y, 0.7), (-0.16, y, 0.86), (-0.09, y, 0.97), (0.09, y, 0.97), (0.16, y, 0.86), (0.17, y, 0.7)], 0.027), handle, "gloss"))
    if mark:
        out.append((slab(heart_edge(0.14, (0, 0.35), 0.03), 0.06, (-0.16, 0.16, 0.18, 0.52), 0.02).move(0, -0.18, 0), mark, "gloss"))
    return Thing(*out, grip=(0, 0, 0.96))


def glasses(color="#ff4f7b", lens="#dff3ff", dark=False, square=0.0):
    """Glasses that lie on nothing: for a nose use m.glasses(). `dark=True` for sunglasses."""
    power = 2 + square * 4
    out, z = [], 0.3
    for s in (-1, 1):
        pts = []
        for a in np.linspace(0, 2 * math.pi, 41)[:-1]:
            c, d = math.cos(a), math.sin(a)
            e = (abs(c) ** power + abs(d) ** power) ** (-1 / power) * 0.235
            pts.append((s * 0.29 + e * c * 1.04, 0.03 * abs(e * c + s * 0.0), z + e * d * 0.94))
        out.append((tube(pts, 0.045, closed=True, n=96), color, "gloss"))
        egg = lambda X, Z, s=s: ((np.abs((X - s * 0.29) / 1.04) ** power + np.abs((Z - z) / 0.94) ** power) ** (1 / power) - 0.232)
        out.append((slab(egg, 0.05, (s * 0.29 - 0.26, s * 0.29 + 0.26, z - 0.24, z + 0.24), 0.02), ("#3a2b52", "#0e0b18") if dark else lens, "wet" if dark else "glass", {} if dark else dict(clear=0.8)))
        out.append((tube([(s * 0.53, 0.0, z + 0.07), (s * 0.565, 0.1, z + 0.08), (s * 0.55, 0.42, z + 0.06), (s * 0.53, 0.62, z - 0.03)], 0.034), color, "gloss"))
        out += _shine([(s * 0.29 - 0.12, -0.035, z + 0.12), (s * 0.29 - 0.155, -0.035, z + 0.03)], r=0.017)
    out.append((tube([(-0.075, 0, z + 0.04), (0, -0.02, z + 0.085), (0.075, 0, z + 0.04)], 0.04), color, "gloss"))
    return Thing(*out, grip=(0.4, 0, 0.06))


def worn(hat, tall=0.75):
    """A hat from the wardrobe on its own: worn(cap("#2468f5"))."""
    items, _ = hat(tall)
    return Thing(*(((s.scale(0.5) if isinstance(s, Shape) else s.moved(np.diag([0.5, 0.5, 0.5, 1]))), *rest) for s, *rest in items), grip=(0.5, 0, 0.05))


def plant(pot="#ff7a4d", leaf_="#3fae5a", soil="#5a3a28", many=7):
    """A plant in a pot."""
    out = [(_pot(0.2, 0.28, 0, 0.36, 0.04), pot, "clay"), (_pot(0.31, 0.32, 0.3, 0.42, 0.035), pot, "clay"), (disc((0, 0, 0.415), 0.275, 0.05, 0.02), soil, "soft", dict(bump=1.0))]
    for i in range(many):
        a = 2 * math.pi * i / (many - 1) + 0.35
        if i == many - 1:
            root, tip, w = (0, 0, 0.42), (0.02, -0.02, 1.12), 0.27
        else:
            long = 0.42 + 0.1 * (i % 2)
            root, tip, w = (0.04 * math.sin(a), -0.04 * math.cos(a), 0.42), (long * math.sin(a), -long * math.cos(a), 0.78 + 0.12 * ((i + 1) % 2)), 0.25
        d = np.array([math.sin(a), -math.cos(a), 0.6]) if i < many - 1 else np.array([0, -1, 0.0])
        out.append((leaf(root, tip, w, 0.05, 0.16 if i < many - 1 else 0.03, d, 0.55, 0.7), (("#2f8f49", leaf_) if i % 2 else (leaf_, "#7fd07f")), "soft"))
    return Thing(*out, grip=(0, 0, 0.12))


def cactus(color="#3fae5a", pot="#ffb52e", flower="#ff5d9e", spike="#eaffdf"):
    """A cactus in a pot."""
    def ribs(s, c, n=11):
        return Shape(lambda X, Y, Z: s.fn(X, Y, Z) - 0.014 * np.cos(np.arctan2(X - c[0], -(Y - c[1])) * n), s.lo - 0.02, s.hi + 0.02)

    trunk = limb((0, 0, 0.36), (0, 0, 0.86), 0.18)
    arms = [limb((0.1, 0, 0.6), (0.31, 0, 0.62), 0.082).join(limb((0.31, 0, 0.62), (0.33, 0, 0.8), 0.082), soft=0.05), limb((-0.1, 0, 0.5), (-0.3, 0, 0.52), 0.074).join(limb((-0.3, 0, 0.52), (-0.31, 0, 0.67), 0.074), soft=0.05)]
    out = [(ribs(trunk, (0, 0)).join(*arms, soft=0.04), color, "soft"), (_pot(0.19, 0.26, 0, 0.3, 0.04), pot, "clay"), (_pot(0.285, 0.295, 0.25, 0.36, 0.03), pot, "clay")]
    for i in range(16):
        a, z = rad(-70 + 47 * (i % 4) + 20 * ((i // 4) % 2)), 0.47 + 0.135 * (i // 4)
        p, n = trunk.at(0.17 * math.sin(a), z)
        out.append((limb(p, p + n * 0.05, 0.009, 0.004), spike, "soft"))
    c = np.array([0.03, -0.03, 1.05])
    for i in range(6):
        a = 2 * math.pi * i / 6
        d = np.array([math.sin(a), -math.cos(a) * 0.9, 0.55])
        out.append((leaf(c - (0, 0, 0.02), c + d * 0.15, 0.1, 0.04, -0.1, (0, 0, 1), 0.6, 0.2), flower, "soft"))
    out.append((ball(c + (0, 0, 0.035), 0.04), "#ffd23f", "soft"))
    return Thing(*out, grip=(0, 0, 0.12))


def cloud(color="#ffffff"):
    """A cloud."""
    return Thing((ball((0, 0, 0.42), (0.34, 0.27, 0.34)).join(ball((-0.33, 0.02, 0.28), 0.23), ball((0.33, 0.02, 0.3), 0.25), ball((0.12, -0.08, 0.26), (0.32, 0.24, 0.24)), ball((-0.14, -0.08, 0.24), (0.28, 0.22, 0.22)), soft=0.05), color, "soft"), grip=(0, 0, 0.1))


def sun(color="#ffc21f", ray="#ff9a1f"):
    """The sun."""
    c = np.array([0, 0, 0.5])
    out = [(ball(c, (0.28, 0.24, 0.28)), color, "gloss")]
    for i in range(10):
        a = 2 * math.pi * i / 10
        d = np.array([math.sin(a), 0, math.cos(a)])
        out.append((limb(c + d * 0.37, c + d * (0.47 if i % 2 else 0.43), 0.045, 0.04), ray, "gloss"))
    return Thing(*out, grip=(0, 0, 0.1))


def moon(color="#ffe08a", star_="#ffffff"):
    """A moon with a star next to it."""
    c = np.array([0, 0, 0.5])
    body = ball(c, (0.46, 0.2, 0.46)).cut(ball(c + (0.26, 0, 0.12), (0.4, 0.6, 0.4)), 0.07)
    out = [(body, color, "soft")]
    if star_:
        out.append((slab(star_edge(0.14, 0.52, c=(0.27, 0.68), round=0.025), 0.12, (0.08, 0.46, 0.48, 0.88), 0.035, puff=0.09), star_, "gloss"))
    return Thing(*out, grip=(0, 0, 0.1))


def shield(color="#2f6bff", rim="#ffffff", mark="#ffffff"):
    """A shield with a tick on it: safe."""
    half = curve([(0, 0, 0.97), (0.2, 0, 0.9), (0.4, 0, 0.86), (0.41, 0, 0.55), (0.3, 0, 0.25), (0, 0, 0.03)], 30)[1:-1]
    way = [(0, 0.97), *((x, z) for x, _, z in half), (0, 0.03), *((-x, z) for x, _, z in half[::-1])]
    edge = lambda k: corners([(x * k, 0.5 + (z - 0.5) * k) for x, z in way], 0.02)
    line = lambda X, Z: np.minimum(_seg(X, Z, (-0.16, 0.54), (-0.05, 0.42)), _seg(X, Z, (-0.05, 0.42), (0.17, 0.67))) - 0.05
    return Thing((slab(edge(1.0), 0.18, (-0.46, 0.46, 0.0, 1.0), 0.06), rim, "gloss"), (slab(edge(0.79), 0.24, (-0.4, 0.4, 0.05, 0.95), 0.07), color, "gloss"), (slab(line, 0.32, (-0.23, 0.24, 0.34, 0.74), 0.035), mark, "soft"), grip=(0, 0, 0.2))


THINGS = dict(
    mug=mug, glass=glass, boba=boba, donut=donut, icecream=icecream, cupcake=cupcake,
    gift=gift, balloon=balloon, trophy=trophy, medal=medal, star=star, heart=heart, coin=coin, bolt=bolt, tick=tick,
    rocket=rocket, plane=plane, pin=pin, umbrella=umbrella, parcel=parcel, suitcase=suitcase,
    bulb=bulb, book=book, books=books, pencil=pencil, clock=clock, calendar=calendar, camera=camera, phone=phone, laptop=laptop, lock=lock, key=key, bell=bell, mail=mail, megaphone=megaphone, mic=mic, gamepad=gamepad, magnifier=magnifier,
    bag=bag, glasses=glasses, plant=plant, cactus=cactus, cloud=cloud, sun=sun, moon=moon, shield=shield,
)
