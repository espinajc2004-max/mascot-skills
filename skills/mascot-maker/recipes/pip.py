"""Pip, a pocket knight whose scarf is always a stride behind."""

from mascot import *

POSE = "ready"
INK, STEEL = "#25213b", "#162a74"
AZURE, LIGHT = "#2260df", "#52d2ff"
GOLD, HONEY = "#ffb51b", "#ff7b10"


def helmet(m):
    # A raised visor. Carve five vents in a flat plate, then wrap it around the brow.
    dome = ball((0, 0.035, 2.30), (1.025, 0.95, 0.985)).flat(2.43, 0.08)
    m.add(dome, (AZURE, "#43bfff"), "vinyl", name="helm")
    outline = corners(
        [(-0.97, 2.48), (0.97, 2.48), (0.88, 2.91), (0.12, 3.41), (-0.12, 3.41), (-0.88, 2.91)], round=0.085
    )
    plate = slab(outline, 0.175, (-1.05, 1.05, 2.4, 3.5), 0.045)
    for i in range(-2, 3):
        x = i * 0.315
        vent = box((x, 0, 2.935 - 0.08 * abs(i)), (0.153, 0.54, 0.624 - 0.16 * abs(i)), round=0.075)
        plate = plate.cut(vent, soft=0.027)

    def curve_plate(shape):
        return Shape(
            lambda X, Y, Z: shape.fn(X, Y + 1.045 - 0.54 * X**2, Z), (-1.05, -1.2, 2.37), (1.05, -0.29, 3.52)
        )

    lining = slab(outline, 0.09, (-1.05, 1.05, 2.4, 3.5), 0.035)
    m.add(curve_plate(lining).move(0, 0.107, -0.017), STEEL, "soft", name="lining")
    m.add(curve_plate(plate), (AZURE, LIGHT), "gloss", name="visor")
    for s in (-1, 1):
        m.add(ball((s * 0.91, -0.31, 2.56), (0.16, 0.31, 0.3)), AZURE, "vinyl", name="hinge")
        m.add(disc((s * 1.045, -0.31, 2.56), 0.203, 0.1, axis="x"), LIGHT, "gloss", name="boss")
        m.add(disc((s * 1.106, -0.31, 2.56), 0.122, 0.08, axis="x"), GOLD, "gloss", name="rivet")
    # A swept plume that reads above the silhouette even from the front.
    m.add(disc((0, 0.02, 3.255), 0.19, 0.125), STEEL, "vinyl", name="socket")
    m.add(disc((0, 0.02, 3.33), 0.147, 0.09), GOLD, "gloss", name="socket")
    plume = [(0, 0, 3.34), (0.044, 0.065, 3.54), (0.31, 0.19, 3.70), (0.56, 0.33, 3.62), (0.77, 0.48, 3.47)]
    m.tube(
        curve(plume, 32),
        0.165,
        (HONEY, "#ffdc42"),
        "soft",
        taper=lambda t: 0.49 + 0.59 * math.sin(math.pi * t) - 0.40 * t**3,
    )


def armour(m, core):
    # V-shaped overlapping plates. The bottom edges follow the belly.
    for z, w, depth in ((0.67, 0.625, 0.06), (0.99, 0.79, 0.115)):
        edge = corners([(0, z), (w, z + 0.295), (w, z + 0.59), (-w, z + 0.59), (-w, z + 0.295)], round=0.08)
        m.add(on_skin(core, edge, depth, (-0.9, 0.9, z - 0.05, z + 0.89)), LIGHT, "vinyl", name="welt")
        m.add(
            on_skin(core, lambda X, Z: edge(X, Z - 0.068) + 0.035, depth + 0.032, (-0.9, 0.9, z - 0.05, z + 0.95)),
            (AZURE, "#448bff"),
            "vinyl",
            name="plate",
        )
    for i in range(2):
        points = []
        for a in np.linspace(0, 2 * math.pi, 60, endpoint=False):
            k = max(0, math.cos(a))
            points.append(
                (
                    0.977 * math.sin(a),
                    -(1.06 - 0.026 * i) * math.cos(a),
                    1.824 + 0.081 * i - (0.36 - 0.185 * i) * k**3 + 0.072 * math.sin(a),
                )
            )
        m.tube(points, 0.206 - i * 0.04, (HONEY, "#ffda30"), "cloth", closed=True)
    m.add(
        leaf((0.66, 0.45, 1.87), (1.71, 0.88, 1.11), 0.375, 0.094, bend=0.25, point=0.13),
        (HONEY, GOLD),
        "cloth",
        name="scarf-end",
    )


def board_grip(wrist, side):
    """A palm behind the edge, three fingertips in front, thumb against the back."""

    def pt(x, y, z):
        return np.asarray(wrist) + (side * x, y, z)

    hand = ball(pt(0.073, -0.025, 0), (0.173, 0.176, 0.224))
    for z in (-0.135, 0, 0.135):
        bend = limb(pt(0.115, -0.06, z), pt(0.086, -0.287, z), 0.092, 0.082)
        tip = limb(pt(0.086, -0.287, z), pt(-0.102, -0.315, z), 0.082, 0.079)
        hand = hand.join(bend.join(tip, soft=0.052), soft=0.032)
    return hand.join(limb(pt(0.032, -0.035, 0.1), pt(-0.14, -0.078, 0.047), 0.097), soft=0.055)


def build(m, pose):
    core = ball((0, 0, 2.17), (0.941, 0.86, 0.95)).join(ball((0, 0, 1.22), (0.97, 0.886, 0.898)), soft=0.52)
    # Wrist, direction of fingers, toe. Left and right refer to screen space.
    poses = {
        "ready": [
            ((-1.34, -0.33, 1.33), (-0.9, 0, -0.2), (-0.405, -0.11, 0.255)),
            ((1.33, -0.37, 1.58), (0.72, -0.2, 0.55), (0.405, -0.11, 0.255)),
        ],
        "reach": [
            ((-1.38, -0.73, 1.59), (-0.66, -0.38, 0.53), (-0.43, 0.34, 0.44)),
            ((1.29, -0.91, 1.82), (0.24, -0.51, 0.86), (0.42, -0.49, 0.262)),
        ],
        "prize": [
            ((-1.32, -0.52, 1.64), (-0.42, -0.1, 0.86), (-0.42, -0.10, 0.26)),
            ((1.32, -0.57, 1.28), (0.88, -0.08, 0.25), (0.43, -0.12, 0.26)),
        ],
        "dash": [
            ((-1.16, -0.95, 1.79), (-0.15, -0.47, 0.87), (-0.55, -0.6, 0.34)),
            ((1.39, 0.3, 1.10), (0.88, 0, -0.55), (0.52, 0.44, 0.54)),
        ],
    }
    poses["wave"] = poses["ready"]
    if pose == "sign":
        half, y, z = 0.98, -1.31, 1.13
        m.sign("404", (0, y, z), size=(2 * half, 0.78), nod=0, lean=0, high=0.44)
        poses["sign"] = [((s * half, y + 0.18, z), (0, -1, 0), (s * 0.41, -0.11, 0.26)) for s in (-1, 1)]
    body = core
    for s, side, (wrist, way, toe) in zip((-1, 1), ("left", "right"), poses[pose]):
        arm = "arm-" + side
        elbow = (s * 1.17, -0.49, 1.25) if pose == "sign" else None
        body = m.limb(body, arm, (s * 0.76, 0, 1.46), wrist, 0.29, 0.204, soft=0.2, elbow=elbow)
        body = body.join(limb((s * 0.405, 0, 0.73), toe, 0.24, 0.20), soft=0.12)
        x, y, z = toe
        boot = ball((x, y - 0.115, z), (0.318, 0.418, 0.257)).flat(z - 0.244, 0.07)
        m.add(boot, (STEEL, AZURE), "vinyl", name="boot")
        m.add(boot.grow(0.023).keep(below(z - 0.123), soft=0.035), LIGHT, "rubber", name="sole")
        with m.holding(arm):
            a = np.array(wrist)
            b = np.array((s * 0.76, 0, 1.46))
            if pose == "sign":
                m.add(board_grip(wrist, s), INK, "soft", name="glove")
                continue
            m.add(limb(a * 0.55 + b * 0.45, a, 0.275, 0.282), (STEEL, AZURE), "vinyl", name="bracer")
            m.add(limb(a, a + 0.025 * np.array(way), 0.289, 0.28), (AZURE, LIGHT), "vinyl", name="cuff")
            if pose == "prize" and s == 1:
                palm = ball(a + (0.14, -0.12, 0), (0.24, 0.22, 0.205))
                for h in [-0.127, 0, 0.127]:
                    palm = palm.join(limb(a + (0.19, -0.22, h), a + (0.025, -0.39, h), 0.089, 0.084), soft=0.032)
                m.add(
                    palm.join(limb(a + (-0.145, -0.22, 0.10), a + (-0.135, -0.366, 0.05), 0.101), soft=0.053),
                    INK,
                    "soft",
                    name="grip",
                )
            else:
                m.add(paw(a + 0.285 * np.array(way), way, side=s, size=1.22), INK, "soft", name="glove")
    m.add(body, INK, "soft", name="undersuit")
    mask = ball((0, -0.632, 2.202), (0.62, 0.325, 0.56))
    m.add(mask, "#fff1d7", "soft", name="faceplate")
    # The greeting has a small smile even before the first wave.
    mouth = "smile" if pose == "wave" else None
    m.face(mask, 2.24, apart=0.463, size=1.08, ink="#181329", mouth=mouth, mouth_z=2.075)
    armour(m, core)
    helmet(m)
    if pose == "prize":
        m.hold("arm-right", trophy("#ffb316", STEEL, "#fff096"), 1.32, lean=13, out=0.78)
    if pose == "dash":
        m.tip(lean=-12, nod=4, up=0.19)
