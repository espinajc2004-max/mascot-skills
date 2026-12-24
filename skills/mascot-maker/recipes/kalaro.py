"""Kalaro, somebody small who is never the same twice. A toy: one round body on short legs, and a suit to pull over it.

The brief was: "Our game needs a hero that people can dress up. Round, clumsy, always running somewhere."
Three suits, as poses: corn, shark, cactus. A fourth one is one more function.
"""
from mascot import *

SKIN, CHEEK = "#ff7d3c", "#ffb58f"
POSE = "corn"


def toy(m, hands, feet, elbows=(None, None)):
    """The body that every suit goes over: nearly all head, short arms, short legs."""
    body = ball((0, 0, 1.98), (0.95, 0.87, 0.92)).join(ball((0, 0, 1.24), (1.0, 0.9, 0.78)), soft=0.7)
    for s, hand, toe, elbow in zip((-1, 1), hands, feet, elbows):
        side = "left" if s < 0 else "right"
        body = m.limb(body, f"leg-{side}", (s * 0.44, 0, 0.82), toe, 0.34, 0.31, soft=0.14)
        body = m.limb(body, f"arm-{side}", (s * 0.78, -0.05, 1.42), hand, 0.27, 0.26, soft=0.2, elbow=elbow)
    return body


def inside(m, suit, z=1.98, size=(0.63, 0.5), rim="#ffffff"):
    """Who looks out of it, with a thick soft edge round the opening."""
    edge = [suit.at(size[0] * 1.03 * math.sin(a), z + size[1] * 1.03 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
    suit, him = m.hood(suit, z, size, inside=SKIN, cheeks=CHEEK)
    m.tube([p + n * 0.02 for p, n in edge], 0.085, rim, "soft", closed=True)
    m.face(him, z + 0.05, apart=0.47, size=1.12, glow="#ffcf3d", mouth="laugh", mouth_z=z - 0.17)
    return suit


def build(m, pose):
    dict(corn=corn, shark=shark, cactus=cactus_suit)[pose](m)


def corn(m):
    YELLOW, LEAF, HUSK, PALE = "#ffcf3f", "#8fd14f", "#5fb63c", "#d3f29a"
    body = toy(m, ((-1.3, -0.25, 2.02), (1.3, -0.25, 2.12)), ((-0.5, -0.2, 0.3), (0.62, 0.12, 0.46)))
    suit = inside(m, body, 2.02, (0.6, 0.47), rim="#fff3c0")
    m.add(suit, YELLOW, "vinyl", name="suit")
    # Kernels, in straight rows from the husk to the top, but none over his face.
    core = body.about["trunk"]
    for z in np.arange(1.3, 2.9, 0.19):
        row = core.around(z, 0.0, n=24)
        wide = np.linalg.norm(row[1] - row[0])
        for p in row:
            if p[1] > 0.4 or ((p[0] / 0.75) ** 2 + ((z - 2.02) / 0.62) ** 2 < 1 and p[1] < 0):
                continue
            n = core.normal(p)[0]
            k = box((0, 0, 0), (max(0.1, wide * 0.98), 0.22, 0.2), 0.08).turn(math.degrees(math.asin(-n[2])), "x").turn(math.degrees(math.atan2(n[0], -n[1])), "z")
            m.add(k, ("#ffb71c", "#ffe066"), "vinyl", at=p + n * 0.03, name="kernel")

    # The husk hugs him, in two layers of points.
    def husk(turn, low, high, out, flare):
        def fn(d, X, Y, Z):
            a = np.arctan2(X, -Y) / (2 * math.pi) * 5 + turn
            peak = (1 - np.abs((a % 1) - 0.5) * 2) ** 0.75
            g = out + flare * np.clip(Z - 0.95, 0, 1) ** 1.5
            return smax(smax(d - g, g - 0.09 - d, 0.03), (Z - low - (high - low) * peak) * 0.62, 0.05)
        return core.shaped(fn, 0.5).keep(above(0.42))

    m.add(husk(0.5, 0.7, 1.66, 0.06, 0.22), (HUSK, PALE), "clay", name="husk")
    m.add(husk(0.0, 0.6, 1.5, 0.14, 0.42), ("#4a9f32", LEAF), "clay", name="husk")
    top = core.top()
    for i in range(9):
        a = i * 2.4
        m.tube([(0.05 * math.sin(a), 0.05 * math.cos(a), top - 0.06), (0.12 * math.sin(a), 0.1 * math.cos(a), top + 0.2), (0.32 * math.sin(a) + 0.05, 0.22 * math.cos(a), top + 0.27 + 0.07 * (i % 3))], 0.036, "#ffe9a3", "soft", taper=lambda u: 1 - 0.55 * u)
    m.tip(lean=-9, spin=-12, up=0.42)


def shark(m):
    SEA, DEEP = "#3fa9c9", "#2b86a6"
    body = toy(m, ((-1.3, -0.35, 1.75), (1.28, 0.1, 1.05)), ((-0.46, -0.42, 0.42), (0.5, 0.45, 0.5)))
    # A snout over the opening.
    body = body.join(ball((0, -0.62, 2.66), (0.62, 0.56, 0.3)), soft=0.22)
    body = m.limb(body, "tail", (0.35, 0.62, 0.95), (0.86, 1.28, 1.3), 0.32, 0.1, soft=0.24)
    suit = inside(m, body, 1.93, (0.66, 0.5), rim="#ffffff")
    m.add(suit, SEA, "clay", name="suit")
    m.add(body.grow(0.014).keep(ball((0, -0.95, 0.98), (0.62, 0.6, 0.52)), 0.02), "#f4fbff", "clay", name="belly")
    for a in (-62, -38, -13, 13, 38, 62, 118, 146, 180, 214, 242):
        t = rad(a)
        p, n = body.at(0.6 * math.sin(t), 1.93 + 0.44 * math.cos(t))
        way = np.array([-math.sin(t), 0, -math.cos(t)])
        m.add(limb(p + n * 0.03 - way * 0.05, p + n * 0.02 + way * 0.13, 0.085, 0.014), "#ffffff", "gloss", name="tooth")
    for s in (-1, 1):
        p, n = body.at(s * 0.46, 2.7)
        m.add(ball((0, 0, 0), (0.09, 0.07, 0.105)), "#1a1024", "wet", at=p + n * 0.01, name="bead")
        m.add(ball((0, 0, 0), 0.028), "#ffffff", "light", at=p + n * 0.075 + (-0.025, 0, 0.035), name="glint")
    fin = slab(corners([(-0.36, 0), (0.34, 0), (0.42, 0.62), (0.2, 0.5)], 0.06), 0.2, (-0.5, 0.55, -0.1, 0.75), 0.08, puff=0.18)
    m.add(fin.turn(90, "z").move(0, 0.12, body.top(0, 0.12) - 0.1), DEEP, "clay", name="fin")
    tail = slab(corners([(-0.1, 0), (0.1, 0), (0.42, 0.44), (0.0, 0.2), (-0.36, 0.34)], 0.05), 0.16, (-0.5, 0.55, -0.1, 0.6), 0.06)
    m.add(tail.turn(35, "z").turn(28, "y").move(0.88, 1.28, 1.26), DEEP, "clay", name="fin")
    m.tip(lean=11, spin=-19, up=0.12)


def cactus_suit(m):
    GREEN, POT = "#45b868", "#e8794b"
    body = toy(m, ((-1.34, -0.1, 2.2), (1.36, -0.1, 1.86)), ((-0.46, -0.15, 0.3), (0.52, -0.1, 0.3)), elbows=((-1.3, -0.02, 1.52), (1.32, -0.02, 1.36)))
    core, n = body.about["trunk"], 20
    suit = inside(m, body, 2.0, rim="#ffd9e6")

    def ribs(d, X, Y, Z):
        """On the trunk only: not on the arms, not at the very top, and not where he looks out."""
        trunk = np.clip(1.2 - core.fn(X, Y, Z) * 8, 0, 1) * np.clip(np.hypot(X, Y) * 3 - 0.6, 0, 1)
        out = np.where(Y < 0, np.clip((X / 0.66) ** 2 + ((Z - 2.0) / 0.53) ** 2 - 1, 0, 1), 1)
        return d - 0.028 * np.cos(np.arctan2(X, -Y) * n) * trunk * out

    m.add(suit.shaped(ribs, 0.04), (GREEN, "#62cf80"), "clay", name="suit")
    for i, z in enumerate((1.42, 1.62, 1.84, 2.06, 2.28, 2.5, 2.68, 2.82)):
        for j, p in enumerate(core.around(z, 0.02, n=n)):
            if p[1] > 0.3 or (j + i) % 2 or ((p[0] / 0.8) ** 2 + ((z - 2.0) / 0.66) ** 2 < 1 and p[1] < 0):
                continue
            d = core.normal(p)[0]
            for k in (-1, 0, 1):
                e = d + np.array([0.45 * k * d[1], -0.45 * k * d[0], 0.3 * abs(k)])
                m.add(limb(p, p + e * 0.1, 0.018, 0.005), "#f6ffe6", "soft", name="spike")
    c = np.array([-0.12, -0.12, core.top() + 0.02])
    for many, wide, rise, long in ((8, 0.3, 0.42, 0.46), (6, 0.26, 0.95, 0.4)):
        for i in range(many):
            a = 2 * math.pi * (i + 0.5 * (many == 6)) / many
            d = np.array([math.sin(a), -math.cos(a) * 0.9, rise])
            m.add(leaf(c - (0, 0, 0.03), c + d / np.linalg.norm(d) * long, wide, 0.08, -0.12, (0, 0, 1), 0.6, 0.15), ("#ff3d86", "#ff9cc6"), "soft", name="petal")
    m.add(ball(c + (0, 0, 0.2), (0.12, 0.12, 0.1)), "#ffd23f", "soft")
    # He wears his pot like shorts.
    def pot(r0, r1, z0, z1):
        return Shape(lambda X, Y, Z: smax((np.hypot(X, Y / 0.93) - (r0 + (r1 - r0) * (Z - z0) / (z1 - z0))) * 0.96, np.abs(Z - (z0 + z1) / 2) - (z1 - z0) / 2, 0.12), (-1.3, -1.3, z0), (1.3, 1.3, z1))
    m.add(pot(0.9, 1.08, 0.5, 1.16), POT, "clay", name="pot")
    m.add(pot(1.15, 1.18, 1.02, 1.29), "#f6905f", "clay", name="pot")
    m.tip(lean=9, spin=10)
