"""Itik, somebody small in a duck suit, who looks for bugs. A costume: fur outside, smooth clay inside.

The brief was: "A mascot for our bug tracker. Developers explain their bugs to a rubber duck, so: a duck. Smart, calm, on your side."
"""
from mascot import *

YELLOW, LIGHT, ORANGE, BLUE = "#ffcf26", "#fff4ae", "#ff7a1c", "#2466f2"


def build(m, pose):
    head = ball((0, 0.02, 2.02), (1.0, 0.95, 0.95))
    suit = head.join(ball((0, 0.02, 0.92), (1.04, 0.95, 0.86)), soft=0.34)
    # Short, plump wings that grow out of the suit: one hangs, the other one has work to do.
    hands = dict(idle=((-1.38, -0.3, 0.92), (1.46, -0.32, 1.2)), cheer=((-1.44, -0.28, 1.6), (1.44, -0.28, 1.6)))[pose]
    for s, hand in zip((-1, 1), hands):
        suit = m.limb(suit, "arm-left" if s < 0 else "arm-right", (s * 0.72, -0.06, 1.22), hand, 0.36, 0.25, soft=0.32)
    # And a tail, that points up.
    suit = m.limb(suit, "tail", (0.55, 0.62, 0.72), (1.16, 0.92, 1.0), 0.32, 0.12, soft=0.24).flat()

    suit, him = m.hood(suit, 1.72, (0.64, 0.46), inside=BLUE, trim="#fffbe6", cheeks="#7f9dff")
    m.fur(suit, YELLOW, LIGHT, low=("#ffbe12", "#ffe680"), length=0.115)
    m.face(him, 1.76, apart=0.45, size=1.0, glow="#5fd0ff", mouth_z=1.53)

    # The suit has a face of its own: a beak that shades the opening, and two beads.
    beak = ball((0, -0.86, 2.3), (0.5, 0.42, 0.12)).join(ball((0, -0.7, 2.36), (0.34, 0.3, 0.17)), soft=0.12)
    m.add(beak, ORANGE, "gloss", name="beak")
    for s in (-1, 1):
        p, n = beak.at(s * 0.13, 2.42)
        m.add(ball(p, (0.026, 0.02, 0.018)), "#b8480a", "soft")
        p, n = suit.at(s * 0.5, 2.5)
        m.add(ball((0, 0, 0), (0.075, 0.06, 0.09)), "#1a1024", "wet", at=p + n * 0.06, name="bead", bare=True)
    # Two feathers that never lie down.
    for pts, r in (([(0.02, 0, 2.9), (0.0, -0.02, 3.12), (0.16, -0.04, 3.3)], 0.075), ([(-0.06, 0, 2.9), (-0.12, 0.0, 3.05), (-0.06, -0.02, 3.17)], 0.06)):
        a, b, c = pts
        m.fur(limb(a, b, r, r * 0.9).join(limb(b, c, r * 0.9, r * 0.4), soft=0.05), YELLOW, LIGHT, length=0.075, name="feather")

    for s in (-1, 1):
        web = ball((s * 0.42, -0.42, 0.1), (0.36, 0.5, 0.13)).flat(0, 0.05)
        toes = [limb((s * 0.42 + t * 0.12, -0.6, 0.1), (s * 0.42 + t * 0.25, -0.9, 0.075), 0.1, 0.085) for t in (-1, 0, 1)]
        m.add(web.join(*toes, soft=0.09).flat(0, 0.04), ORANGE, "gloss", name="foot")

    if pose != "cheer":
        with m.holding("arm-right"):
            glass(m, (1.47, -0.44, 1.2))


def glass(m, at):
    """A magnifying glass."""
    x, y, z = at
    c = (x + 0.12, y - 0.05, z + 0.72)
    m.tube([(x - 0.04, y, z - 0.3), (x + 0.07, y - 0.03, z + 0.32)], 0.075, "#5a2ee0", "gloss")
    m.add(ring(c, 0.36, 0.13, "y"), "#5a2ee0", "gloss", name="frame")
    m.add(disc(c, 0.33, 0.06, axis="y"), ("#a9dcff", "#e6f7ff"), "wet", name="lens")
    for dx, dz, long in ((-0.09, 0.08, 0.15), (-0.02, 0.01, 0.08)):
        m.add(limb((c[0] + dx - long / 2, c[1] - 0.045, c[2] + dz - long / 2), (c[0] + dx + long / 2, c[1] - 0.045, c[2] + dz + long / 2), 0.022), "#ffffff", "flat", glow=0.6, name="shine")
