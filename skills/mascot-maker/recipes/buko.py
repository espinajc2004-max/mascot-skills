"""Buko, a tiny pandan jelly who borrows an oversized plush T-rex suit."""

from mascot import *

MELON, PEACH = "#ee4428", "#ff9960"
BUTTER, MILK = "#ffbc38", "#fff3c7"
MINT, INK = "#39e3b6", "#411926"
POSE = "roar"
MOOD = "happy"


def build(m, pose):
    head = ball((0, 0, 2.045), (1.087, 0.965, 0.986))
    suit = head.join(ball((0, 0.045, 0.983), (0.94, 0.876, 0.855)), soft=0.35)
    suit = suit.join(foot(-0.47, -0.235, (0.409, 0.585, 0.298)), foot(0.47, -0.235, (0.409, 0.585, 0.298)), soft=0.15)
    # The tail rises behind the tiny arms and curves out to the right.
    tail = cord(
        [(0.29, 0.49, 0.73), (0.83, 0.725, 0.615), (1.35, 0.85, 0.64), (1.71, 0.87, 0.86), (1.925, 0.80, 1.223)],
        [0.48, 0.425, 0.308, 0.21, 0.059],
    )
    suit = suit.join(tail, soft=0.24)
    hands = {
        "roar": ((-1.17, -0.60, 1.48), (1.12, -0.64, 1.38)),
        "rest": ((-1.145, -0.53, 1.038), (1.145, -0.53, 1.23)),
        "snack": ((-0.58, -0.966, 0.923), (0.58, -0.966, 0.923)),
    }[pose]
    for sign, hand in zip((-1, 1), hands):
        arm = "arm-left" if sign < 0 else "arm-right"
        suit = m.limb(
            suit,
            arm,
            (sign * 0.693, -0.135, 1.23),
            hand,
            0.285,
            0.201,
            soft=0.215,
            elbow=(sign * 0.93, -0.54, 0.985) if pose == "snack" else None,
        )
        if pose != "snack":
            with m.holding(arm):
                for k in (-1, 1):
                    p = np.array(hand) + (k * 0.081, -0.133, 0.043)
                    m.add(limb(p, p + (k * 0.023, -0.154, 0.044), 0.074, 0.026), MILK, "soft", name="claw")
        for k in (-1, 0, 1):
            x = sign * 0.47 + k * 0.18
            pt = (x, -0.737 + 0.053 * abs(k), 0.213)
            m.add(limb(pt, (x + k * 0.022, pt[1] - 0.18, 0.148), 0.095, 0.025), MILK, "soft", name="toe")
    suit = suit.flat()
    patches = [Patch((0, suit.front(0, 0.817), 0.807), (0.545, 0.44, 0.53), "#ffcc6f", "#fff6c9", edge=0.16)]
    for s in (-1, 1):
        for x, z, r in [(0.909, 2.087, 0.099), (0.94, 1.891, 0.075), (0.823, 1.945, 0.043)]:
            patches.append(Patch((s * x, head.front(s * x, z), z), (r, 0.165, r), BUTTER, "#fff6a9", edge=0.16))
    suit, kid = m.hood(suit, 1.818, (0.657, 0.478), inside=MINT, trim=MILK, cheeks="#ffaf91")
    m.fur(suit, MELON, PEACH, low=("#c72a29", "#ff7249"), length=0.105, patches=patches)
    m.face(kid, 1.854, apart=0.475, size=1.09, glow="#167c88", mouth_z=1.656, mouth_size=1.1)
    # Fixed eyes belong to the costume. The smaller face inside does all the acting.
    m.face(
        suit,
        2.612,
        apart=1.085,
        eyes="goggle",
        r=0.181,
        pupil=1.27,
        iris=("#6f3125", "#ffcd4c"),
        mood="calm",
        mouth=None,
    )
    snout = ball((0, -0.889, 2.459), (0.657, 0.413, 0.224))
    m.add(snout, ("#ed502c", "#ff9958"), "vinyl", name="muzzle")
    for s in (-1, 1):
        p, n = snout.at(s * 0.227, 2.537)
        m.add(ball(p, (0.062, 0.039, 0.047)), INK, "soft", name="nostril")
        for x, z, reach in [(0.471, 2.352, 0.169), (0.227, 2.304, 0.104)]:
            y = snout.front(s * x, z) + 0.066
            m.add(
                limb((s * x, y, z), (s * (x - 0.025), y + 0.035, z - reach), 0.077, 0.021), MILK, "vinyl", name="fang"
            )
    for i, (x, y, z, sz) in enumerate(
        [
            (0, -0.114, 2.99, 0.244),
            (0, 0.376, 2.925, 0.216),
            (0, 0.737, 2.668, 0.202),
            (1.29, 0.826, 0.999, 0.205),
            (1.565, 0.837, 1.092, 0.178),
            (1.766, 0.83, 1.231, 0.121),
        ]
    ):
        m.add(
            limb((x, y, z - 0.055), (x + 0.23 * sz, y + 0.41 * sz, z + sz), sz * 0.814, sz * 0.24),
            ("#ff812b", "#ffde52"),
            "soft",
            name="spine",
        )
    if pose == "snack":
        m.put(donut("#ff92bb"), (0.039, -1.087, 0.397), 0.925, nod=-4, lean=-5)
    if pose == "roar":
        m.tip(lean=-6)
