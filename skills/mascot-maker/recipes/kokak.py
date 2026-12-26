"""Kokak, who can wait. A tree frog on the edge of a phone, seen from the side, with a rod that fishes the button of the page.

The brief was: "Somebody sits on our phone, and the phone is turned. Then he has to be turned as well, all of him."
Build the pose the way he looks: straight ahead, along -y. The rod, both hands, the knees and the toes point there too. Then one
number turns the lot, and nothing can be forgotten:

    render.py kokak.py --around                                               is it right from every side?
    render.py kokak.py --draft --turn 42                                      him alone, turned (--turn walks the camera round)
    ../../mascot-props/scripts/device.py --on kokak.py --draft                on a phone whose screen is live
"""
from mascot import *

GREEN, DEEP, BELLY = "#55c06a", "#2f9a55", "#f4fbd0"
ORANGE, SOLE = "#ff9330", "#ffd0a1"
# How far he is turned on the phone: further than the phone itself, so that you see that he looks somewhere. SEAT is the height
# in his own space that lies on the edge. SIDES are the poses for a phone that looks to our left and to our right.
TURN, SEAT, BIG = 42, 0.16, 0.92
POSE, SIDES = "left", ("left", "right")
# At rest, a breath in, one look at who is there. Whole pictures of him: the page lets them come and go over the first one.
MOMENTS = [dict(), dict(puff=1), dict(look=1)]

# He is turned, so the rod goes ahead of him and a little up. If he faced us it would go up, aim(up=64, across=16): aimed at us it is
# only a needle. aim() counts from his own face. Both hands are in the middle of
# him, one behind the other.
WAY, LONG, BOW = aim(up=20), 4.9, 0.24
NEAR = np.array([0.05, -1.08, 0.80])          # the hand at its end; the other one is further along
UNDER, FAR = 0.22, 0.48


def grip(at, way, side):
    """A hand that is closed round a rod: the palm on its own side of it, three fingers over the top with their round tips on
    the other side, the thumb below. `side` is 1 for the hand on the right of the picture."""
    way = way / np.linalg.norm(way)
    out = np.cross(way, (0, 0, 1.0))
    out = out / np.linalg.norm(out) * (1 if out[0] * side > 0 else -1)
    up = np.cross(out, way)
    up = up * (1 if up[2] > 0 else -1)
    p = lambda a, b, c: at + way * a + out * b + up * c
    hand = ball(p(0, 0.15, -0.02), 0.185)
    for k in (-0.15, 0.0, 0.15):
        hand = hand.join(cord([p(k * 0.8, 0.16, 0.05), p(k, 0.07, 0.15), p(k * 1.1, -0.10, 0.13), p(k * 1.15, -0.16, 0.0)], 0.074), soft=0.035)
        hand = hand.join(ball(p(k * 1.15, -0.165, -0.015), 0.098), soft=0.02)
    return hand.join(cord([p(0.02, 0.14, -0.08), p(0.10, 0.05, -0.15), p(0.16, -0.05, -0.14)], 0.076), soft=0.05)


def foot_of(ankle, side):
    """Webbed, three toes with round tips, pointing where he looks. The toes go up, so you see that the sole is under it."""
    shape = limb((0, 0.04, 0), (0, -0.30, 0), 0.165, 0.15)
    for x, y in ((-0.26, -0.60), (0, -0.70), (0.26, -0.60)):
        shape = shape.join(limb((x * 0.2, -0.22, 0), (x, y, 0), 0.10, 0.085), soft=0.12).join(ball((x, y - 0.02, 0.0), (0.135, 0.135, 0.12)), soft=0.03)
    shape = shape.keep(above(-0.085), 0.05)
    # What he would stand on, and nothing else of the foot.
    sole = shape.grow(0.012).keep(below(-0.062), 0.02)
    place = lambda s: s.turn(-30, "x", (0, 0, 0)).turn(-10 * side, "z", (0, 0, 0)).move(*ankle)
    return place(shape), place(sole)


def build(m, pose):
    # Looking to our right he is built the other way round: the other hand is in front, and the lily is on the other side. That is
    # not the same as a flipped picture: there the light would come from the right.
    f = -1 if pose == "right" else 1
    side = lambda x, y, z: np.array([f * x, y, z])

    def rod_at(k):
        """A point of the rod, `k` units from the near hand towards its tip. Its end hangs down a little."""
        return side(*NEAR) + WAY * k - np.array([0, 0, BOW * max(k / (LONG - UNDER), 0) ** 2.6])

    body = ball((0, 0, 0.96), (0.92, 0.84, 0.84)).join(ball((0, -0.05, 1.86), (1.03, 0.88, 0.70)), soft=0.34)
    body = body.join(*[ball((s * 0.52, -0.22, 2.40), 0.345) for s in (-1, 1)], soft=0.14)

    # Both hands on the rod, one behind the other. The arms come to it with a bend.
    hands = []
    for s, k, shoulder, elbow, wrist in ((f, 0, (0.74, -0.20, 1.20), (0.92, -0.70, 0.84), (0.17, 0.09, 0)), (-f, FAR, (-0.72, -0.30, 1.20), (-0.84, -0.88, 0.90), (-0.17, 0.09, 0))):
        arm = "arm-right" if s > 0 else "arm-left"
        body = m.limb(body, arm, side(*shoulder), rod_at(k) + side(*wrist), 0.25, 0.175, soft=0.22, elbow=side(*elbow))
        hands.append((arm, rod_at(k), s))

    # He sits: the thigh lies on the edge, the shin hangs over it, the foot points ahead again.
    for s, name in ((-1, "leg-left"), (1, "leg-right")):
        hip, knee, ankle = (s * 0.40, -0.30, 0.34), (s * 0.52, -0.92, 0.26), np.array([s * 0.54, -1.02, -0.22])
        body = m.limb(body, name, hip, ankle, 0.31, 0.15, soft=0.16, elbow=knee)
        foot, sole = foot_of(ankle + (0, -0.03, -0.10), s)
        m.add(foot, (ORANGE, "#ffab52"), "vinyl", name="foot")
        m.add(sole, SOLE, "soft", name="sole")

    pink = [((s * 0.80, body.front(s * 0.80, 1.72), 1.72), 0.24, "#ff9d8a") for s in (-1, 1)]
    m.add(body, (DEEP, GREEN, "#6fd07c"), "vinyl", name="body", spots=pink)
    m.add(body.about["trunk"].grow(0.013).keep(ball((0, -0.92, 0.98), (0.66, 0.52, 0.66)), 0.02), BELLY, "vinyl", name="belly")
    if m.act["puff"]:
        # What a frog does when he breathes in, and nobody else.
        k = m.act["puff"]
        m.add(ball((0, body.front(0, 1.40) + 0.10, 1.38), np.array([0.42, 0.34, 0.27]) * (0.55 + 0.45 * k)), "#fbffe6", "vinyl", name="throat")

    # He looks at his line. Now and then he looks at you: from where he sits, you are to the side.
    look = m.act["look"]
    m.face(body, 2.44, apart=1.04, eyes="goggle", r=0.255, iris=("#e85d1c", "#ffc13a"), pupil=1.3, lid="#4bb563", drop=0.10, look_at=(0.13 * look * f, -0.02 - 0.02 * look), mouth=None)
    smile = [body.at(x, 1.70 + 0.34 * abs(x) ** 1.8)[0] for x in np.linspace(-0.50, 0.50, 25)]
    m.tube(smile, 0.026, "#1d6b41", "soft", name="smile", taper=lambda u: 1 - 0.45 * abs(2 * u - 1) ** 3)
    for s in (-1, 1):
        p, n = body.at(s * 0.13, 2.02)
        m.add(ball((0, 0, 0), (0.032, 0.026, 0.022)), DEEP, "soft", at=p + n * 0.002, name="nostril")

    # The rod: bamboo, with its joints. It goes right through both hands.
    ks = np.linspace(-UNDER, LONG - UNDER, 60)
    thick = lambda u: float(np.interp(u, [0, 0.3, 1], [1, 0.86, 0.34]))
    m.tube([rod_at(k) for k in ks], 0.052, "#ecc777", "gloss", taper=thick, name="rod")
    for k in (0.98, 1.7, 2.36, 2.96, 3.5, 4.0):
        a, d = rod_at(k), rod_at(k + 0.02) - rod_at(k - 0.02)
        d, u = d / np.linalg.norm(d), (k + UNDER) / LONG
        m.add(limb(a - d * 0.02, a + d * 0.02, 0.052 * thick(u) + 0.012), "#c08a3a", "gloss", name="joint")
    m.add(limb(rod_at(-UNDER), rod_at(-UNDER + 0.05), 0.074), "#c08a3a", "gloss", name="end")
    m.add(ball(rod_at(LONG - UNDER), 0.032), "#ffffff", "gloss", name="tip")
    for arm, p, s in hands:
        with m.holding(arm):
            m.add(grip(p, WAY, s), (ORANGE, "#ffab52"), "vinyl", name="hand")

    # A water lily behind his eye, on the side that we see: the only thing on him that is for nothing but show.
    core = body.about["trunk"]
    p = np.array([f * 0.56, 0.30, body.top(f * 0.56, 0.30)])
    n = core.normal(p)[0]
    u = np.cross(n, (0, 1.0, 0))
    u /= np.linalg.norm(u)
    for many, wide, rise, long in ((8, 0.20, 0.5, 0.42), (6, 0.17, 1.3, 0.38)):
        for i in range(many):
            a = 2 * math.pi * (i + 0.5 * (many == 6)) / many
            d = u * math.sin(a) + np.cross(n, u) * math.cos(a) + n * rise
            m.add(leaf(p, p + d / np.linalg.norm(d) * long, wide, 0.06, -0.08, tuple(n), 0.6, 0.2), ("#ff9dbf", "#ffe3ec"), "soft", name="petal")
    m.add(ball(p + n * 0.13, 0.08), "#ffcf3f", "soft", name="heart")

    # Where the page hangs its line from.
    m.spots = dict(tip=rod_at(LONG - UNDER))
