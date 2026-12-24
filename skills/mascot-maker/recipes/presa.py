"""Presa, a strawberry that bakes. A simple furry lump: one shape, one colour, one hat.

The brief was: "A mascot for a small bakery. Sweet, a little proud of its bread, and easy to spot on a paper bag."
"""
from mascot import *

RED, PALE = "#ee2b41", "#ffa49b"


def build(m, pose):
    # Widest at the cheeks, narrower at the foot: that is all that makes it a berry.
    berry = ball((0, 0, 1.24), (1.03, 0.88, 0.86)).join(ball((0, 0, 0.55), (0.66, 0.6, 0.55)), soft=0.7).flat()
    m.fur(berry, RED, PALE, low=("#d81c38", "#ff837c"), length=0.1, patches=cheeks(berry, 0.56, 1.04, root="#ff6f82", tip="#ffb3ba"))
    m.face(berry, 1.22, apart=0.54, size=1.08)

    # The seeds sit in the fur, in rows, and keep away from the face.
    for z, turn in ((0.34, 0), (0.66, 0.5), (1.0, 0), (1.42, 0.5)):
        wide = berry.slice(z)[1]
        for k in range(-4, 5):
            x = (k + turn) * 0.42
            if abs(x) > wide * 0.93 or (abs(x) < 0.62 and 0.86 < z < 1.6):
                continue
            p, n = berry.at(x, z)
            m.add(ball((0, 0, 0), (0.036, 0.03, 0.062)), "#ffe08a", "gloss", at=p + n * 0.05, name="seed")

    # Her leaves come out from under the hat.
    for x, z, lean, long in ((-0.72, 1.84, -40, 0.46), (-0.44, 1.92, -22, 0.52), (-0.15, 1.95, -6, 0.5), (0.15, 1.95, 8, 0.54), (0.44, 1.92, 24, 0.5), (0.72, 1.84, 40, 0.46)):
        m.add(leaf_on(berry, x, z, long, 0.38, lean), ("#74cc55", "#3f9a35"), "soft", name="leaf")
    with m.part("hat", pin=(0, 0, 1.8)):
        m.wear(chef(), berry, 1.84, lean=-7, nod=2)
