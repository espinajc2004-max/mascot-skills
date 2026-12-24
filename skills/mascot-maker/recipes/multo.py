"""Multo, a ghost that is afraid of the dark, so it brings a lamp. No feet: it hangs in the air over its shadow.

The brief was: "Something for our dark mode. Night, but nobody should be scared."
"""
from mascot import *

WHITE, LILAC = "#e6e1fb", "#ffffff"


def build(m, pose):
    hem = lambda X, Y: 0.66 + 0.2 * np.cos(np.arctan2(X, -Y) * 7) + 0.12 * X
    body = ball((0, 0, 2.12), (0.95, 0.86, 0.95)).join(ball((0, 0, 1.2), (1.06, 0.92, 0.95)), soft=0.7)
    body = m.limb(body, "arm-left", (-0.78, -0.1, 1.55), (-1.34, -0.42, 1.36), 0.3, 0.22, soft=0.26)
    body = m.limb(body, "arm-right", (0.78, -0.1, 1.55), (1.38, -0.46, 1.74), 0.3, 0.22, soft=0.26)
    # Below it ends in waves.
    body = body.shaped(lambda d, X, Y, Z: smax(d, (hem(X, Y) - Z) * 0.8, 0.12))
    m.fur(body, WHITE, LILAC, low=("#8f7fe6", "#c9bcff"), length=0.13, patches=cheeks(body, 0.5, 1.86, root="#f7a8d8", tip="#ffd6ee"), lift=0.12)
    m.face(body, 2.1, apart=0.52, size=1.16, glow="#8f7bff", mouth="small", mouth_z=1.8)
    m.hold("arm-right", bulb("#ffd23f"), 1.0, lean=10)
    m.lamp((1.4, -0.95, 2.3), "#ffc55c", 26)
