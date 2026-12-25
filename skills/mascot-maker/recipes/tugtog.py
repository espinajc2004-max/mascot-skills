"""Tugtog, a monster that hears music everywhere. A whole body: arms, feet, horns, headphones and a big mouth.

The brief was: "A mascot for a music app for teenagers. Loud, warm, a bit silly. It has to dance."

It has three films. Every moment of them is the whole of him, rendered: nothing is cut out, nothing lies on top.

    python render.py recipes/tugtog.py --film wave,clash,skip
"""
from mascot import *

TEAL, MINT, CORAL = "#12c4b2", "#b0f7ea", "#ff6238"
BRASS = ("#f5ac1c", "#ffd05a")
# His right arm with the cymbal, elbow and hand: before, and at the hit. There the two really meet, in front of the belly and
# below the mouth.
APART, TOGETHER = np.array([(1.1, -0.36, 1.36), (1.42, -0.62, 1.42)]), np.array([(1.18, -0.84, 0.98), (0.34, -1.34, 0.8)])

# `moments` is what is rendered: how far each limb is from the pose. The first one is the pose itself. `play` is how it is
# shown: which moment, how many ms, and for the whole of him how high, how wide, how tall, how many degrees he leans.
FILMS = dict(
    # One arm waves, as far up as the headphones let it. The other one and the rest of him only answer.
    wave=dict(
        moments=[dict(), dict(right=-13), dict(right=-28, left=5), dict(right=5, left=-3), dict(blink=1)],
        play=[(0, 360), (1, 70, 0, 1, 1, 0.6), (2, 130, 0, 1, 1, 1.2), (1, 70, 0, 1, 1, 0.4), (3, 130, 0, 1, 1, -1), (1, 70, 0, 1, 1, 0.4), (2, 130, 0, 1, 1, 1.2), (1, 70, 0, 1, 1, 0.4), (3, 140, 0, 1, 1, -0.8), (0, 420), (4, 100), (0, 260)],
    ),
    # Two hands meet: get ready, hit, stay there for a moment, spring back. All of him feels it.
    clash=dict(
        pose="clash", hit=4,
        moments=[dict(), dict(hit=-0.2), dict(hit=0.35), dict(hit=0.7), dict(hit=1, mood="happy"), dict(hit=0.85, mood="happy")],
        play=[(0, 420), (1, 300, 0, 0.99, 1.012), (0, 70), (2, 70), (3, 70), (4, 70, 0.04, 1, 1, -1.4), (4, 160, -0.01, 1.012, 0.988, 1.2), (5, 95), (4, 70, 0.03, 1, 1, 1.2), (4, 160, -0.01, 1.012, 0.988, -1), (5, 95), (3, 70), (2, 80), (0, 170)],
    ),
    # A rope goes round him, twelve moments for one round, all equally long. He is at the top when it is under his feet.
    skip=dict(
        pose="skip",
        moments=[dict(turn=30 * k, left=round(-5 * math.sin(rad(30 * k)), 1), right=round(-5 * math.sin(rad(30 * k)), 1)) for k in range(12)],
        play=[(k, 60, up, wide, tall) for k, (up, wide, tall) in enumerate([
            (0, 1.02, 0.98), (0, 1.035, 0.955), (0, 1.02, 0.975), (0.1, 0.99, 1.02), (0.27, 0.98, 1.03), (0.38, 0.985, 1.02),
            (0.42, 1, 1), (0.38, 1, 1), (0.27, 0.99, 1.01), (0.1, 0.99, 1.015), (0, 1.03, 0.96), (0, 1.04, 0.95)])],
    ),
)


def cymbal(side):
    """It looks to the middle. The hand goes through the strap outside, so that is where it is held."""
    return Thing((disc((0, 0, 0), 0.52, 0.075, 0.035, axis="x"), BRASS, "gloss"), (ring((0, 0, 0), 0.36, 0.07, "x"), "#e2920f", "gloss"),
                 (ball((0.04 * side, 0, 0), (0.17, 0.2, 0.2)), BRASS, "gloss"), grip=(0.31 * side, 0, 0))


def rope(turn, left, right):
    """A skipping rope at one moment of its way round: 0 over his head, 90 in front of him, 180 under his feet, 270 behind. It goes
    from hand to hand, and its middle comes a little later than its ends."""
    pts = []
    for u in np.linspace(0, 1, 31):
        out, a = math.sin(math.pi * u) ** 0.6, rad(turn - 22 * math.sin(math.pi * u))
        far = (1.3 if math.sin(a) > 0 else 1.75, 2.35 if math.cos(a) > 0 else 1.42)
        wide = -np.sign(math.cos(math.pi * u)) * abs(math.cos(math.pi * u)) ** 0.8
        end = np.array(left) * (1 - u) + np.array(right) * u
        pts.append((abs(right[0]) * wide * (1 + 0.08 * out), end[1] - out * far[0] * math.sin(a), end[2] + out * far[1] * math.cos(a)))
    return curve(pts, 120)


def build(m, pose):
    body = ball((0, 0, 1.82), (0.96, 0.88, 0.94)).join(ball((0, 0, 0.98), (1.1, 0.95, 0.84)), soft=0.5)
    body = body.join(foot(-0.5), foot(0.5), soft=0.09)
    # The arms grow out of the body: thick at the shoulder, and one fur over both.
    k = m.act["hit"]
    # A little faster down than to the middle, so that they pass below the mouth and never in front of it.
    elbow, right = APART + (TOGETHER - APART) * (k, k, min(max(1.25 * k, 0), 1))
    hands = dict(
        clash=(tuple(right * (-1, 1, 1)), tuple(right)),
        idle=((-1.5, -0.4, 1.12), (1.54, -0.44, 1.62)),
        cheer=((-1.5, -0.44, 1.74), (1.5, -0.44, 1.74)),
        dance=((-1.56, -0.42, 1.3), (1.44, -0.44, 1.84)),
        skip=((-1.5, -0.62, 1.1), (1.5, -0.62, 1.1)),
    )[pose]
    ends = []
    for s, hand in zip((-1, 1), hands):
        arm, shoulder = ("arm-left", (-0.74, -0.1, 1.3)) if s < 0 else ("arm-right", (0.74, -0.1, 1.3))
        hand = swing(hand, shoulder, up=m.act["left" if s < 0 else "right"])
        body = m.limb(body, arm, shoulder, hand, 0.36, 0.29, soft=0.34, elbow=tuple(elbow * (s, 1, 1)) if pose == "clash" else None)
        if pose == "skip":
            # The handle turns about the same shoulder as the hand, and the rope starts where the handle ends.
            tip = swing(hands[s > 0] + np.array((s * 0.46, 0, 0.04)), shoulder, up=m.act["left" if s < 0 else "right"])
            with m.holding(arm):
                m.add(limb(hand - (s * 0.1, 0, 0), tip, 0.1, 0.085), CORAL, "gloss", name="handle")
            ends.append(tip)
    if pose == "skip":
        # It is in the same picture as he is. So it goes behind him, over him and under him by itself.
        m.tube(rope(m.act["turn"], *ends), 0.055, "#fff3e2", "gloss", name="rope")
    if pose == "clash":
        # Everything comes from the same number: the arm, the thing in the hand, how it is turned, and his face.
        for s in (-1, 1):
            m.hold("arm-left" if s < 0 else "arm-right", cymbal(s), 1.0, lean=-10 * s * (1 - k), spin=-s * (34 - 31 * k), out=0.45)
        if k > 0.95:
            for a in (-82, -56, 56, 82):
                d = np.array((math.sin(rad(a)), 0, math.cos(rad(a))))
                m.add(limb((0, -1.5, 0.8) + d * 1.0, (0, -1.5, 0.8) + d * 1.26, 0.05), BRASS, "soft", name="noise")
    body = body.flat()
    front = body.front(0, 0.95)
    m.fur(
        body, TEAL, MINT, low=("#0aa79c", "#74e6d7"), length=0.15, tuft=4.2, mess=0.56,
        patches=[
            Patch((0, front, 0.78), (0.56, 0.5, 0.46), "#ffd9b0", "#fff6e6", edge=0.16),
            *(Patch((s * 1.0, -0.3, z), (0.42, 0.7, 0.085), "#07857f", "#2dbdb0", edge=0.5) for s in (-1, 1) for z in (1.06, 1.34)),
        ],
    )
    m.face(body, 1.98, apart=0.56, eyes="goggle", r=0.27, iris=("#f07800", "#ffc23d"), mouth="grin", mouth_z=1.5, mouth_size=1.35, look_at=(0.0, 0.02))

    for s in (-1, 1):
        # In front of the band of his headphones, so that both fit.
        horn = curve([(s * 0.4, -0.42, 2.5), (s * 0.52, -0.5, 2.74), (s * 0.5, -0.56, 2.96)], 24)
        m.tube(horn, 0.14, ("#ffd9a8", "#ff8a5c"), "soft", taper=lambda u: 1 - 0.72 * u**1.3)

    with m.part("headphones", pin=(0, 0, 2.0), cut=True):
        m.wear(headphones("#fff3e2", CORAL, "#fff3e2", band=CORAL), body, 2.02)
