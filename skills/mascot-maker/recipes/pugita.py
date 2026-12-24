"""Pugita, an octopus who answers everybody at once. Many arms: four of them stand, four of them work.

The brief was: "Our support team is three people and has to look like more. Patient, quick, never alone."
"""
from mascot import *

PINK, PALE = "#ff86a0", "#ffe0e4"


def build(m, pose):
    head = ball((0, 0, 2.0), (1.06, 0.95, 0.98)).join(ball((0, 0, 1.12), (0.82, 0.74, 0.55)), soft=0.45)
    # Where every arm starts, the points it goes through, and its tip.
    arms = {
        "foot-1": ((-0.42, -0.3, 0.8), [(-0.75, -0.75, 0.24), (-1.2, -0.95, 0.17)], (-1.45, -0.82, 0.42)),
        "foot-2": ((0.42, -0.3, 0.8), [(0.75, -0.75, 0.24), (1.2, -0.95, 0.17)], (1.45, -0.82, 0.42)),
        "foot-3": ((-0.5, 0.1, 0.8), [(-1.1, 0.0, 0.3), (-1.62, -0.05, 0.2)], (-1.88, -0.05, 0.46)),
        "foot-4": ((0.5, 0.1, 0.8), [(1.1, 0.0, 0.3), (1.62, -0.05, 0.2)], (1.88, -0.05, 0.46)),
        "arm-left": ((-0.6, 0.1, 1.25), [(-1.2, -0.1, 1.2), (-1.62, -0.2, 1.55)], (-1.62, -0.3, 2.02)),
        "arm-right": ((0.6, 0.1, 1.25), [(1.2, -0.1, 1.2), (1.62, -0.2, 1.55)], (1.62, -0.3, 2.02)),
        "low-left": ((-0.45, -0.35, 1.05), [(-0.8, -0.85, 0.9), (-1.1, -1.05, 0.95)], (-1.22, -1.1, 1.18)),
        "low-right": ((0.45, -0.35, 1.05), [(0.8, -0.85, 0.9), (1.1, -1.05, 0.95)], (1.22, -1.1, 1.18)),
    }
    body = head
    for name, (a, way, b) in arms.items():
        body = m.limb(body, name, a, b, 0.27, 0.12, soft=0.18, elbow=way)
    body = body.flat(0.02, 0.06)
    body.about["trunk"] = head
    m.fur(body, PINK, PALE, low=("#ff6f90", "#ffc6d0"), length=0.085, patches=cheeks(head, 0.52, 1.72, root="#ff4d74", tip="#ff9db0"))
    m.face(body, 1.98, apart=0.54, size=1.18, glow="#ffb15c", mouth="laugh", mouth_z=1.7)

    m.hold("arm-left", phone(app="chat"), 0.95, lean=-10, out=0.9)
    m.hold("arm-right", mail(), 0.92, lean=8, by=(0, 0, 0.05), out=0.9)
    m.hold("low-left", mug("#2f6bff", mark="#ffffff"), 0.62, lean=-4, by=(0, 0, 0.1), out=1.0)
    m.hold("low-right", clock("#ffb52e"), 0.68, lean=6, by=(0, 0, 0.06), out=1.0)
    with m.part("headphones", pin=(0, 0, 2.1), cut=True):
        m.wear(headphones("#2a2352", "#5fd0ff", "#ffffff", band="#2a2352"), head, 2.08)
    m.tube([(-1.12, -0.18, 1.86), (-1.08, -0.72, 1.6), (-0.62, -1.02, 1.5)], 0.035, "#2a2352", "gloss")
    m.add(ball((-0.56, -1.03, 1.49), (0.1, 0.075, 0.075)), "#5fd0ff", "soft")
