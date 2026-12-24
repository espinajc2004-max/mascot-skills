"""Telebot, a small television that watches you back. A thing with a face: a hard shell, a screen, and short soft limbs.

The brief was: "A helper for our app. It answers questions day and night. A robot, but one you would have on your desk."
"""
from mascot import *

RED, CREAM, GLASS, LIGHT = "#ff5a3c", "#fff1dd", "#241a3d", "#ffd98a"


def build(m, pose):
    case = box((0, 0, 1.72), (2.1, 1.36, 1.74), 0.42)
    hands = dict(idle=((-1.42, -0.3, 0.86), (1.5, -0.34, 1.86)), cheer=((-1.5, -0.34, 1.9), (1.5, -0.34, 1.9)))[pose]
    # Arms and legs are of another stuff than the case, so here they are pieces of their own: each goes into a socket.
    for s, hand in zip((-1, 1), hands):
        a, b, side = np.array([s * 0.98, 0, 1.36]), np.array(hand), "arm-left" if s < 0 else "arm-right"
        m.joint(case, side, a, b, GLASS, r=0.175, r2=0.165, elbow=(a + b) / 2 + (s * 0.12, 0, -0.06))
        with m.holding(side):
            m.add(paw(b, b - a + (0, 0, 0.25 if hand[2] > 1.3 else -0.1), s, 1.25), CREAM, "clay", name="hand")
        m.add(disc((s * 1.03, 0, 1.36), 0.27, 0.14, 0.05, "x"), CREAM, "gloss", name="socket")
        m.add(limb((s * 0.42, 0, 0.95), (s * 0.45, -0.02, 0.3), 0.19, 0.185), GLASS, "rubber", name="leg")
        m.add(ball((s * 0.46, -0.14, 0.17), (0.33, 0.46, 0.24)).flat(0, 0.06), CREAM, "clay", name="foot")
    m.add(case, RED, "gloss", name="case")
    m.add(case.grow(0.03).keep(ahead(-0.42), 0.02).keep(slab(round_edge(1.86, 1.5, 0.36, (0, 1.72)), 4, (-2, 2, 0, 3)), 0.03), CREAM, "clay", name="frame")
    glass = slab(round_edge(1.52, 1.16, 0.34, (0, 1.76)), 0.3, (-0.9, 0.9, 1.0, 2.5), 0.1, puff=0.5).move(0, -0.62, 0)
    m.add(glass, (GLASS, "#3b2a63"), "wet", name="screen")
    m.face(glass, 1.86, apart=0.62, size=1.75, eyes="light", ink=LIGHT, mouth_z=1.52)
    m.tube([(-0.62, -0.8, 2.12), (-0.56, -0.8, 2.2), (-0.42, -0.8, 2.24)], 0.028, "#ffffff", "light", glow=0.55)
    for s, lean, long in ((-1, -30, 0.62), (1, 24, 0.78)):
        a = np.array([s * 0.12, 0.1, 2.56])
        b = a + long * np.array([math.sin(rad(lean)), 0, math.cos(rad(lean))])
        m.tube([a, (a + b) / 2, b], 0.035, "#d9d4e6", "metal")
        m.add(ball(b, 0.11), "#ffc830", "gloss", name="tip")
    m.add(ball((0, 0.1, 2.57), (0.27, 0.27, 0.13)), CREAM, "gloss")
