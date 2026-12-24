"""Ipon, a turtle that saves: slowly, and always. Four feet on the ground, a shell with a slot in it.

The brief was: "A savings app for people who think they cannot save. Patient. No bank talk."
"""
from mascot import *

SHELL, RIM, SKIN, PALE = "#3565f0", "#ffe7ad", "#7fdcb0", "#e2fff0"


def build(m, pose):
    shell = ball((0, 0.42, 0.98), (1.32, 1.2, 1.22)).flat(0.5, 0.14)
    # Its plates: one in the middle, others round it, all of them a little raised.
    m.add(shell, SHELL, "gloss", name="shell")
    spots = [(0.0, 1.78, 0.36), (-0.62, 1.62, 0.3), (0.62, 1.62, 0.3), (-0.98, 1.14, 0.27), (0.98, 1.14, 0.27), (-0.34, 1.36, 0.25), (0.34, 1.36, 0.25)]
    for x, z, r in spots:
        p, n = shell.at(x, z)
        plate = shell.grow(0.035).keep(ball(p, (r, r * 1.5, r)), 0.05)
        m.add(plate, "#5b86ff", "gloss", name="plate")
    m.add(Shape(lambda X, Y, Z: np.hypot(np.hypot(X / 1.33, (Y - 0.42) / 1.21) * 1.27 - 1.27, Z - 0.6) - 0.13, (-1.55, -1.0, 0.4), (1.55, 1.85, 0.8)), RIM, "vinyl", name="rim")

    skin = ball((0, -1.02, 1.08), (0.72, 0.62, 0.66)).join(limb((0, -0.2, 0.85), (0, -0.9, 0.95), 0.4, 0.4), soft=0.25)
    skin = skin.join(ball((0, 0.1, 0.46), (0.98, 0.95, 0.34)), soft=0.12)
    for s in (-1, 1):
        skin = m.limb(skin, "arm-left" if s < 0 else "arm-right", (s * 0.72, -0.5, 0.46), (s * 0.95, -0.92, 0.25), 0.33, 0.31, soft=0.14)
        skin = skin.join(limb((s * 0.85, 0.95, 0.5), (s * 1.12, 1.05, 0.24), 0.3, 0.28), soft=0.14)
    skin = skin.flat(0, 0.08)
    m.fur(skin, SKIN, PALE, low=("#58c795", "#bff5da"), length=0.09, patches=cheeks(skin, 0.4, 0.92, size=(0.15, 0.1), root="#ff9a9a", tip="#ffcfc9"))
    m.face(skin, 1.16, apart=0.5, size=1.12, glow="#4fd69a", mouth_z=0.9)

    # The coin is halfway in.
    z = shell.top(0, 0.3)
    m.add(box((0, 0.3, z - 0.02), (0.95, 0.24, 0.14), 0.06), "#1d3ea8", "gloss", name="slot")
    m.put(coin(), (0, 0.3, z - 0.24), 0.92, lean=8)
