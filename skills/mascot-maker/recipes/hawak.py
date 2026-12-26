"""Hawak, "to hold": six things in one hand, for somebody who faces us, each held the way a person does.

The brief was: "He should hold a pencil, but not like that. Nobody aims a pencil at somebody." So this is a recipe to copy hands from,
with a monster like Tugtog and things out of mascot-props. The numbers of the hand and the elbow come first, the thing last.

    python render.py recipes/hawak.py --pose write
    python render.py recipes/hawak.py --pose wait,write,call,search,drink,rain --draft
"""
from mascot import *

POSE = "write"
TEAL, MINT, CORAL = "#12c4b2", "#b0f7ea", "#ff6238"
# A free hand beside him, as high as his chest and a little in front, with the elbow below it: from here everything goes up.
READY = (1.24, -0.74, 1.34), (1.30, -0.32, 0.92)
# A hand that writes: in front of him, over the paper. The other one holds the board.
WRITES, BOARD = ((0.60, -1.36, 1.24), (1.26, -0.86, 0.96)), ((-0.72, -1.22, 0.80), (-1.22, -0.70, 0.90))


def on_board(shape):
    """The board is tipped by 40 degrees: he can read it, and we see that it is paper."""
    return shape.turn(40, "x").turn(-6, "z").move(-0.22, -1.42, 0.80)


def build(m, pose):
    writes = pose == "write"
    body = ball((0, 0, 1.82), (0.96, 0.88, 0.94)).join(ball((0, 0, 0.98), (1.1, 0.95, 0.84)), soft=0.5)
    body = body.join(foot(-0.5), foot(0.5), soft=0.09)
    hand, elbow = WRITES if writes else READY
    body = m.limb(body, "arm-right", (0.74, -0.1, 1.3), hand, 0.36, 0.27, soft=0.34, elbow=elbow).join(fist(hand, 1), soft=0.1)
    hand, elbow = BOARD if writes else ((-1.5, -0.4, 1.06), None)
    body = m.limb(body, "arm-left", (-0.74, -0.1, 1.3), hand, 0.36, 0.29, soft=0.34, elbow=elbow)
    if writes:
        body = body.join(fist(hand, -1), soft=0.1)
    body = body.flat()
    belly = body.about["trunk"].front(0, 0.95)
    m.fur(
        body, TEAL, MINT, low=("#0aa79c", "#74e6d7"), length=0.15, tuft=4.2, mess=0.56,
        patches=[Patch((0, belly, 0.78), (0.56, 0.34, 0.46), "#ffd9b0", "#fff6e6", edge=0.16)],
    )
    m.face(body, 1.98, apart=0.56, eyes="goggle", r=0.27, iris=("#f07800", "#ffc23d"), mouth="grin", mouth_z=1.5, mouth_size=1.2, look_at=(0.0, 0.02))
    for s in (-1, 1):
        horn = curve([(s * 0.4, -0.42, 2.5), (s * 0.52, -0.5, 2.74), (s * 0.5, -0.56, 2.96)], 24)
        m.tube(horn, 0.14, ("#ffd9a8", "#ff8a5c"), "soft", taper=lambda u: 1 - 0.72 * u**1.3)

    if writes:
        m.add(on_board(box((0, 0, 0), (1.02, 1.16, 0.07), 0.034)), "#3b2a78", "gloss", name="board")
        m.add(on_board(box((0, -0.03, 0.045), (0.90, 1.02, 0.03), 0.012)), "#fffdf6", "clay", name="paper")
        for i, end in enumerate((0.28, 0.20, 0.0)):
            m.add(on_board(limb((-0.32, 0.26 - 0.18 * i, 0.066), (end, 0.26 - 0.18 * i, 0.066), 0.017)), "#9aa6d8", "soft", name="line")
        # Its point is on the paper, right where the last line ends. The angle comes out of that.
        m.hold("arm-right", pencil(), 1.3, tip=(-0.02, -1.54, 0.87), out=0)
    elif pose == "wait":
        # It stands on its point, so it is turned over: tip up, leaning out, held in its lower half.
        m.hold("arm-right", pencil(), 1.3, lean=180 + 20, by=(0, 0, 0.72))
    elif pose == "call":
        # It calls to the right. Half round to us we see its side and its wide end.
        m.hold("arm-right", megaphone(), 1.05, spin=-42)
    elif pose == "search":
        m.hold("arm-right", magnifier(), 1.35, lean=16)
    elif pose == "drink":
        # Turned round, so that its handle is on the side of the hand.
        m.hold("arm-right", mug("#ffc42e", mark=CORAL), 0.95, spin=180)
    elif pose == "rain":
        m.hold("arm-right", umbrella(CORAL, "#fff3e2"), 1.9, lean=8)
