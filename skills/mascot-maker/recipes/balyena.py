"""Balyena, a whale that keeps the servers up. A lump: one shape, two fins that wave, and a hat for the work.

The brief was: "A whale that carries our servers, for the 404 page."
"""
from mascot import *

SEA, FOAM = "#3f8cff", "#bfe0ff"


def build(m, pose):
    body = ball((0, 0, 1.2), (1.12, 0.98, 0.95)).join(ball((0, 0.1, 0.6), (1.0, 0.9, 0.6)), soft=0.4)
    body = m.limb(body, "tail", (0.3, 0.7, 0.6), (1.25, 1.0, 1.35), 0.34, 0.16, soft=0.3)
    # The two halves of its tail.
    body = body.join(ball((1.12, 1.0, 1.62), (0.28, 0.12, 0.14)).turn(25, "y", (1.25, 1.0, 1.4)), ball((1.5, 1.0, 1.55), (0.28, 0.12, 0.14)).turn(-20, "y", (1.25, 1.0, 1.4)), soft=0.12)
    for s in (-1, 1):
        body = m.limb(body, "arm-left" if s < 0 else "arm-right", (s * 0.86, -0.2, 0.95), (s * 1.5, -0.42, 1.42 if s < 0 else 0.62), 0.27, 0.2, soft=0.28)
    body = body.flat()
    m.fur(body, SEA, FOAM, low=("#2a6fe0", "#9ccaff"), length=0.09,
          patches=[Patch((0, body.front(0, 0.5), 0.45), (0.8, 0.6, 0.5), "#e6f2ff", "#ffffff", edge=0.2)] + cheeks(body, 0.6, 1.12))
    m.face(body, 1.36, apart=0.62, mouth="laugh")
    with m.part("hat", pin=(0, 0, 1.8)):
        m.wear(hardhat(), body, 1.74, lean=6, nod=2)
