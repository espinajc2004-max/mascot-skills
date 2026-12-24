"""Tugtog, a monster that hears music everywhere. A whole body: arms, feet, horns, headphones and a big mouth.

The brief was: "A mascot for a music app for teenagers. Loud, warm, a bit silly. It has to dance."
"""
from mascot import *

TEAL, MINT, CORAL = "#12c4b2", "#b0f7ea", "#ff6238"


def build(m, pose):
    body = ball((0, 0, 1.82), (0.96, 0.88, 0.94)).join(ball((0, 0, 0.98), (1.1, 0.95, 0.84)), soft=0.5)
    body = body.join(foot(-0.5), foot(0.5), soft=0.09)
    # The arms grow out of the body: thick at the shoulder, and one fur over both.
    hands = dict(
        idle=((-1.5, -0.4, 1.12), (1.54, -0.44, 1.62)),
        cheer=((-1.5, -0.44, 1.74), (1.5, -0.44, 1.74)),
        dance=((-1.56, -0.42, 1.3), (1.44, -0.44, 1.84)),
    )[pose]
    for s, hand in zip((-1, 1), hands):
        body = m.limb(body, "arm-left" if s < 0 else "arm-right", (s * 0.74, -0.1, 1.3), hand, 0.36, 0.29, soft=0.34)
    body = body.flat()
    front = body.front(0, 0.95)
    m.fur(
        body, TEAL, MINT, low=("#0aa79c", "#74e6d7"), length=0.15, tuft=4.2, mess=0.56,
        patches=[
            Patch((0, front, 0.78), (0.56, 0.5, 0.46), "#ffd9b0", "#fff6e6", edge=0.16),
            *(Patch((s * 1.0, -0.3, z), (0.42, 0.7, 0.085), "#07857f", "#2dbdb0", edge=0.5) for s in (-1, 1) for z in (1.06, 1.34)),
        ],
    )
    m.face(body, 1.98, apart=0.56, eyes="goggle", r=0.27, iris=("#f07800", "#ffc23d"), mouth="grin", mouth_z=1.5, mouth_size=1.35, look_at=(0.0, 0.02))

    for s in (-1, 1):
        # In front of the band of his headphones, so that both fit.
        horn = curve([(s * 0.4, -0.42, 2.5), (s * 0.52, -0.5, 2.74), (s * 0.5, -0.56, 2.96)], 24)
        m.tube(horn, 0.14, ("#ffd9a8", "#ff8a5c"), "soft", taper=lambda u: 1 - 0.72 * u**1.3)

    with m.part("headphones", pin=(0, 0, 2.0), cut=True):
        m.wear(headphones("#fff3e2", CORAL, "#fff3e2", band=CORAL), body, 2.02)
