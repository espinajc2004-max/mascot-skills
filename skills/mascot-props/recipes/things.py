"""Every ready thing on its own, turned to where it looks best. --pose takes their names, several with commas:

    render.py recipes/things.py --pose mug,gift,rocket --up 18

Copy it to change colours: put your own things in MINE, by the name that --pose shall have.
"""
from mascot import *

MINE = dict(
    # cup=lambda: mug("#12b5a5", mark="#ffffff"),
    cap=lambda: worn(cap("#2468f5")),
    crown=lambda: worn(crown()),
    beanie=lambda: worn(beanie("#ff5d73")),
    hardhat=lambda: worn(hardhat()),
    sunglasses=lambda: glasses("#24212e", dark=True, square=0.4),
)
# Nearly everything looks best turned a little to its side. These want something else.
HOW = dict(
    rocket=dict(lean=24, spin=-10), key=dict(lean=32, spin=-14), pencil=dict(lean=30), mic=dict(lean=28), magnifier=dict(lean=-32), bell=dict(lean=-8, spin=-14),
    glasses=dict(spin=-20), sunglasses=dict(spin=-20), megaphone={}, phone=dict(lean=8, spin=-18), umbrella=dict(lean=10), pin={}, clock=dict(spin=-16), sun=dict(spin=-14),
    moon=dict(spin=-14), mail=dict(lean=-6, spin=-18), gamepad=dict(nod=-16, spin=-14), cloud={}, bulb={}, medal=dict(spin=-14), balloon=dict(lean=6), cap=dict(spin=28), crown={}, hardhat=dict(spin=24), beanie=dict(lean=-6),
)
POSE = "mug"


def build(m, pose):
    thing = {**THINGS, **MINE}[pose]()
    m.put(thing, size=2, **HOW.get(pose, dict(spin=-24)))
