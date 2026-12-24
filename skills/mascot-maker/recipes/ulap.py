"""Ulap, a cloud that carries an umbrella, because it knows itself. No feet: it floats.

The brief was: "Our app keeps your photos safe in the cloud. Soft, careful, always prepared."
"""
from mascot import *

WHITE = "#f4f9ff"


def build(m, pose):
    puffs = [ball((-0.86, 0.02, 1.2), (0.62, 0.56, 0.56)), ball((0.88, 0.02, 1.24), (0.66, 0.58, 0.6)), ball((0.46, 0.1, 1.98), (0.6, 0.55, 0.56)), ball((-0.42, 0.12, 1.9), (0.56, 0.52, 0.54))]
    body = ball((0, 0, 1.45), (0.98, 0.82, 0.88)).join(*puffs, soft=0.12)
    body = m.limb(body, "arm-right", (1.0, -0.2, 1.2), (1.5, -0.6, 1.36), 0.3, 0.22, soft=0.2)
    body = body.flat(0.7, 0.34)
    m.fur(body, WHITE, "#ffffff", low=("#a3c8ff", "#e4f0ff"), length=0.16, tuft=4.2, patches=cheeks(body, 0.52, 1.24, root="#ff9fc0", tip="#ffd6e4"), lift=0.2)
    m.face(body, 1.5, apart=0.54, size=1.16, glow="#4d9dff", mouth_z=1.2)
    m.hold("arm-right", umbrella("#ffc42e", "#ffffff"), 2.1, lean=-15, nod=-6)
    for x, z in ((-0.72, 0.34), (-0.12, 0.24), (0.5, 0.36)):
        drop = ball((x, -0.1, z), 0.085).join(limb((x, -0.1, z), (x + 0.02, -0.1, z + 0.2), 0.06, 0.012), soft=0.05)
        m.add(drop, "#4d9dff", "wet", name="drop")
