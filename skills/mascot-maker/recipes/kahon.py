"""Kahon, a parcel that brings itself. A thing with a face: a box, short legs, and always in a hurry.

The brief was: "Same-day delivery. People should smile when they see it on the van."
"""
from mascot import *

CARD, DARK, TAPE, SHOE = "#e3a964", "#b97a3c", "#fbe3b8", "#2f6bff"


def build(m, pose):
    crate = box((0, 0, 1.62), (1.96, 1.56, 1.66), 0.09)
    body = crate
    hands = dict(idle=((-1.5, -0.35, 1.5), (1.5, 0.15, 1.95)), stand=((-1.5, -0.25, 1.1), (1.52, -0.3, 2.1)))[pose]
    toes = dict(idle=((-0.5, -0.5, 0.42), (0.52, 0.5, 0.5)), stand=((-0.5, -0.05, 0.3), (0.5, -0.05, 0.3)))[pose]
    for s, hand, toe in zip((-1, 1), hands, toes):
        body = m.limb(body, "arm-left" if s < 0 else "arm-right", (s * 0.86, -0.05, 1.45), hand, 0.23, 0.21, soft=0.16)
        body = m.limb(body, "leg-left" if s < 0 else "leg-right", (s * 0.46, 0, 0.9), toe, 0.23, 0.21, soft=0.14)
        shoe = ball((toe[0], toe[1] - 0.12, toe[2] - 0.08), (0.3, 0.44, 0.24))
        sole = shoe.grow(0.03).keep(below(toe[2] - 0.17), 0.03).flat(toe[2] - 0.3, 0.03)
        m.add(shoe.flat(toe[2] - 0.22, 0.02), SHOE, "gloss", name="shoe")
        m.add(sole, "#ffffff", "soft", name="sole")
    m.add(body, CARD, "clay", name="body", bump=0.25)
    # Open on top: inside it is dark, and its flaps are up like ears.
    m.add(box((0, 0, 2.45), (1.72, 1.32, 0.05), 0.02), DARK, "clay", bump=0.2)
    for s in (-1, 1):
        flap = box((0, 0, 0), (0.09, 1.5, 0.74), 0.04).move(0, 0, 0.36).turn(s * 34, "y").move(s * 0.93, 0, 2.42)
        m.add(flap, CARD, "clay", name="flap", bump=0.2)
    m.add(box((0, 0, 0), (1.84, 0.09, 0.6), 0.04).move(0, 0, 0.3).turn(-26, "x").move(0, 0.72, 2.42), CARD, "clay", name="flap", bump=0.2)
    m.add(box((0, 0, 0), (1.84, 0.09, 0.42), 0.04).move(0, 0, -0.2).turn(-14, "x").move(0, -0.79, 2.47), "#eab876", "clay", name="flap", bump=0.2)
    y = crate.front(0, 1.2)
    m.add(crate.grow(0.012).keep(within(0.2), 0.008).keep(below(1.1), 0.01), TAPE, "gloss", name="tape")
    m.add(slab(heart_edge(0.17, (0.62, 1.06), 0.03), 0.06, (0.4, 0.84, 0.84, 1.28), 0.02).move(0, y - 0.01, 0), "#ff4f5e", "gloss", name="sticker")
    m.face(crate, 1.72, apart=0.62, size=1.35, mouth="laugh", mouth_z=1.42)
    for s in (-1, 1):
        m.add(ball((s * 0.62, y + 0.01, 1.46), (0.14, 0.03, 0.09)), "#f0885c", "soft", name="cheek")
    if pose == "idle":
        m.tip(lean=11, spin=-20, up=0.12)
