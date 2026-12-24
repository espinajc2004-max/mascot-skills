"""Halo, a glass of halo-halo: a bit of everything, and cold. A thing with a face, and only feet.

The brief was: "Merienda, delivered. It should look like summer and like home."
"""
from mascot import *

UBE, CREAM = "#8b5cf6", "#fffaf0"


def build(m, pose):
    r = lambda z: 0.72 + 0.17 * (z - 0.4)
    def layer(z0, z1, gap=0.07):
        return Shape(lambda X, Y, Z: smax((np.hypot(X, Y) - (r(Z) - gap)) * 0.98, np.abs(Z - (z0 + z1) / 2) - (z1 - z0) / 2, 0.05), (-1.3, -1.3, z0), (1.3, 1.3, z1))

    for s in (-1, 1):
        m.add(limb((s * 0.34, 0, 0.62), (s * 0.38, -0.02, 0.3), 0.2, 0.2).join(foot(s * 0.4, -0.16, (0.33, 0.44, 0.26)), soft=0.1), UBE, "vinyl", name="foot")
    m.add(layer(0.46, 0.56, -0.02), "#e4f3ff", "glass", clear=0.4, name="base")
    # What is in it, from the bottom up.
    m.add(layer(0.54, 1.02), ("#8f2a35", "#a83844"), "wet", name="beans")
    m.add(layer(1.0, 1.24), ("#54c36a", "#8be07a"), "wet", name="gulaman")
    m.add(layer(1.22, 2.36), ("#f2e9ff", CREAM, CREAM), "soft", name="ice", bump=1.4, grain=6)
    rng = np.random.default_rng(4)
    for z, many, size, colors in ((0.7, 11, 0.105, ("#b8323f", "#7d1f2b")), (0.88, 11, 0.1, ("#c9404c", "#8f2a35")), (1.12, 9, 0.12, ("#5fd07a", "#f4fff0", "#ffd34d"))):
        for k in range(many):
            a = rad(-82 + 164 * k / (many - 1)) + rng.uniform(-0.05, 0.05)
            q = r(z) - 0.115
            c = (q * math.sin(a), -q * math.cos(a), z + rng.uniform(-0.03, 0.03))
            bit = ball(c, (size, size, size * 0.8)) if z < 1 else box((0, 0, 0), (size * 1.7,) * 3, 0.05).turn(rng.uniform(0, 90), "z").turn(rng.uniform(-30, 30), "y").move(*c)
            m.add(bit, colors[k % len(colors)], "wet", name="bit")
    wall = lathe([(0.0005, 0.47), (r(0.47) - 0.08, 0.47), (r(0.5), 0.52), *((r(z), z) for z in np.linspace(0.6, 2.42, 12))])
    m.add(wall, "#eef8ff", "glass", name="glass", clear=0.93)
    m.add(tube([(r(2.42) * math.sin(a), -r(2.42) * math.cos(a), 2.42) for a in np.linspace(0, 2 * math.pi, 64, endpoint=False)], 0.045, closed=True), "#eaf6ff", "glass", name="rim", clear=0.35)

    # And what is on it.
    heap = ball((0, 0, 2.42), (0.98, 0.94, 0.42)).shaped(lambda d, X, Y, Z: d - 0.035 * np.sin(X * 11 + 1) * np.sin(Y * 12) * np.sin(Z * 13 + 2), 0.05).keep(above(2.3), 0.04)
    m.add(heap, CREAM, "soft", name="ice", bump=1.6, grain=8)
    m.add(ball((-0.34, -0.16, 2.86), (0.46, 0.44, 0.42)).join(*[ball((-0.34 + 0.38 * math.sin(a), -0.16 - 0.36 * math.cos(a), 2.7), 0.13) for a in np.linspace(0, 2 * math.pi, 10)[:-1]], soft=0.08), UBE, "clay", name="ube", bump=0.9, rough=0.45)
    flan = box((0, 0, 0), (0.62, 0.42, 0.3), 0.07).turn(-14, "y").turn(18, "z").move(0.46, -0.22, 2.84)
    m.add(flan, "#ffd77a", "gloss", name="flan")
    m.add(flan.grow(0.02).keep(box((0, 0, 0.12), (0.7, 0.5, 0.12), 0.04).turn(-14, "y").turn(18, "z").move(0.46, -0.22, 2.84), 0.03), "#b8641c", "wet", name="flan")
    m.add(tube([(0.28, 0.24, 2.6), (0.5, 0.3, 3.62)], 0.085, smooth=False), ("#d99a4e", "#f1c27a"), "clay", name="wafer")
    m.add(ball((-0.3, -0.24, 3.32), 0.12), "#e0243f", "wet", name="cherry")
    m.tube([(-0.3, -0.24, 3.42), (-0.26, -0.24, 3.54), (-0.14, -0.24, 3.62)], 0.016, "#5a8f2f", "soft")

    front = layer(0.6, 2.4, -0.012)
    m.face(front, 1.86, apart=0.6, size=1.3, glow="#a78bfa", mouth="laugh", mouth_z=1.56)
    for s in (-1, 1):
        p, n = front.at(s * 0.56, 1.6)
        m.add(ball((0, 0, 0), (0.13, 0.03, 0.085)).turn(math.degrees(math.atan2(n[0], -n[1])), "z"), "#ff9fb8", "soft", at=p, name="cheek")
    m.tube([front.at(-0.74, 2.2)[0], front.at(-0.72, 1.75)[0], front.at(-0.68, 1.3)[0]], 0.035, "#ffffff", "light", glow=0.7, taper=lambda u: 1 - 0.5 * abs(2 * u - 1) ** 2)
