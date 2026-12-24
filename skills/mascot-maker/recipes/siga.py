"""Siga, a flame that never goes out. No arms, no feet: one shape, and fur that is brushed up.

The brief was: "A streak. Every day you study, it burns on. It should make people proud, not guilty."
In Filipino a siga is a bonfire, and also the tough one of the street. So it wears dark glasses.
"""
from mascot import *

RED, ORANGE = "#ff3d1f", "#ff9a3d"


def build(m, pose):
    fire = ball((0, 0, 0.98), (1.02, 0.9, 0.92))
    main = limb((0, 0, 1.3), (-0.1, 0.02, 2.2), 0.78, 0.4).join(limb((-0.1, 0.02, 2.2), (0.2, 0, 3.12), 0.4, 0.03), soft=0.3)
    side = limb((-0.55, 0.05, 1.2), (-0.98, 0.06, 2.3), 0.46, 0.03)
    other = limb((0.5, 0.05, 1.2), (1.0, 0.06, 2.52), 0.5, 0.03)
    fire = fire.join(main, soft=0.35).join(side, other, soft=0.24).flat(0.06, 0.2)
    m.fur(
        fire, RED, ORANGE, low=("#ffab1f", "#fff08a"), length=0.17, comb=(0, 0, 0.75), mess=0.34, tuft=3.4, skin="#f59a1c",
        patches=[Patch((0, fire.front(0, 0.85), 0.7), (0.72, 0.6, 0.72), "#ffc93d", "#fff6b8", edge=0.6)],
    )
    m.face(fire, 1.3, apart=0.56, size=1.15, mouth="fang", mouth_z=0.86)
    with m.part("glasses", pin=(0, -0.9, 1.3)):
        m.glasses(fire, 1.32, apart=0.62, color="#1b1626", lens="#0f0b18", r=0.255, square=0.5, out=0.1, thick=0.04)
        for s in (-1, 1):
            m.tube([(s * 0.31 - 0.13, -1.06, 1.45), (s * 0.31 - 0.16, -1.06, 1.33)], 0.02, "#ffffff", "light", glow=0.8)
