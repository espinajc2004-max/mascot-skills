"""Sindi, the night courier. Two lanterns light the way to the last mailbox."""

from mascot import *

MINT, SEA = "#90ffcd", "#028d85"
INK, SUN = "#193851", "#ffad21"
POSE = "hello"
MOOD = "cheer"


def wings(m):
    # Two pairs of pillowy wings, with an amber teardrop on each upper wing.
    for s in (-1, 1):
        for height, angle, length, width in [(1.41, 61, 0.57, 0.285), (1.93, 41, 0.775, 0.37)]:
            mid = (s * 1.105, 0.52, height)
            wing = ball((0, 0, 0), (width, 0.171, length)).turn(s * angle, "y").move(*mid)
            m.add(wing, ("#ffdca4", "#fffdf0"), "vinyl", name="wing")
            if height > 1.5:
                mark = ball((0, 0, 0), (0.128, 0.056, 0.243)).turn(s * angle, "y")
                m.add(mark.move(s * 1.345, 0.382, 2.24), ("#ff943c", "#ffdf67"), "gloss", name="pollen")


def build(m, pose):
    # A wide fuzzy cheek line and a small pear-shaped belly, all in one skin.
    head = ball((0, 0, 1.79), (1.087, 0.902, 0.935))
    body = head.join(ball((0, 0, 0.982), (0.83, 0.762, 0.815)), soft=0.36)
    body = body.join(foot(-0.386, -0.23, (0.355, 0.474, 0.26)), foot(0.386, -0.23, (0.355, 0.474, 0.26)), soft=0.14)
    hands = {
        "hello": ((-1.19, -0.52, 0.96), (1.285, -0.59, 1.58)),
        "post": ((-0.56, -0.922, 0.925), (0.56, -0.922, 0.925)),
        "sleep": ((-0.63, -0.95, 1.0), (0.38, -1.022, 0.838)),
        "rest": ((-1.25, -0.46, 1.05), (1.25, -0.48, 1.29)),
    }[pose]
    for s, hand in zip((-1, 1), hands):
        elbow = (s * 0.94, -0.52, 1.00) if pose in ("post", "sleep") else None
        body = m.limb(
            body,
            "arm-left" if s < 0 else "arm-right",
            (s * 0.642, -0.125, 1.15),
            hand,
            0.274,
            0.211,
            soft=0.22,
            elbow=elbow,
        )
    body = body.flat()
    fuzz = [Patch((0, -0.765, 0.832), (0.523, 0.46, 0.53), "#ffde98", "#fffad3", edge=0.17)]
    for s in (-1, 1):
        fuzz.append(
            Patch(
                (s * 0.571, head.front(s * 0.571, 1.75), 1.75), (0.198, 0.22, 0.135), "#ff7357", "#ffbd92", edge=0.28
            )
        )
    m.fur(body, SEA, MINT, low=("#085671", "#2ed4bd"), length=0.109, mess=0.48, tuft=4.8, patches=fuzz)
    m.face(body, 1.976, apart=0.64, size=1.38, glow="#ffb634", mouth_z=1.702, mouth_size=1.22)
    with m.part("wings", pin=(0, 0.48, 1.46), under=True):
        wings(m)
    for s in (-1, 1):
        anchor = (s * 0.35, 0, head.top(s * 0.35, 0) - 0.08)
        end = (s * 0.77, -0.06, 3.014 if s < 0 else 3.131)
        points = [anchor, (s * 0.401, 0, 2.868), (s * 0.54, -0.02, end[2] - 0.04), end]
        m.tube(curve(points, 24), 0.062, INK, "soft", taper=lambda t: 1 - 0.31 * t)
        m.add(ball(end, 0.181), ("#ff8112", "#ffe662"), "gloss", glow=0.18, name="lantern")
        m.lamp((end[0], -0.19, end[2] - 0.115), "#ffbb2a", power=1.8)
    if pose == "post":
        m.put(mail("#fff6d2", "#ff4a50", "#ffaf37"), (0, -1.01, 0.56), 0.91, lean=-7, nod=-6)
    elif pose == "sleep":
        m.put(moon("#ffc138", "#fff8b9"), (-0.075, -1.052, 0.395), 1.12, lean=-12)
        m.lamp((0, -1.325, 1.14), "#ffba3d", power=7)
        m.tip(lean=-7)
    elif pose == "hello":
        m.tip(lean=-5)
