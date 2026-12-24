"""Things to wear and to hold. Every hat is made for a head of radius 1 whose middle is the origin of the hat: its rim
lies at z = 0 and it is worn towards -y. Mascot.wear() measures the real head and makes the hat fit it.

A hat is a function of `tall`, how high the head goes on above the rim, so that no head ever comes through the top.
It gives a list of (shape, colour, look) and the solid that has to cover the head, or None when nothing has to."""
import math

import numpy as np

from .shapes import Shape, above, ball, below, box, disc, lathe, leaf, limb, plate, smax, tube, within

rad = math.radians


def _dome(tall, r=1.08, more=0.08):
    """What goes over a head, down to the rim."""
    return ball((0, 0, 0), (r, r, max(0.72, tall + more))).keep(above(0), 0.02)


def _way(r, z, a0=0, a1=360, n=48, wave=None):
    a = np.linspace(rad(a0), rad(a1), n, endpoint=a1 - a0 < 360)
    return [(r * math.sin(k), -r * math.cos(k), z + (wave(k) if wave else 0)) for k in a]


def cap(color="#2468f5", bill=None, button=None, badge="#ffffff"):
    """A baseball cap."""
    bill = bill or color

    def make(tall):
        dome = _dome(tall)
        h = max(0.72, tall + 0.08)
        brim = plate(
            lambda X, Y: 0.115 - 0.2 * X**2 - 0.1 * np.clip(-Y - 1, 0, 2) ** 1.2,
            lambda X, Y: smax(np.sqrt((X / 0.93) ** 2 + ((Y + 0.98) / 0.78) ** 2) * 0.8 - 0.8, Y + 0.35, 0.05),
            0.075, (-1, -1.85, -0.35), (1, -0.3, 0.25),
        )
        seams = [tube([(1.085 * math.cos(t) * math.sin(rad(a)), -1.085 * math.cos(t) * math.cos(rad(a)), h * 1.003 * math.sin(t)) for t in np.linspace(0.06, math.pi / 2, 24)], 0.012, sides=10) for a in (32, 90, 148, 212, 270, 328)]
        out = [(dome, color, "cloth"), (brim, bill, "cloth"), (ball((0, 0, h + 0.01), (0.12, 0.12, 0.06)), button or bill, "cloth"), *((s, bill, "cloth") for s in seams)]
        if badge:
            z = h * 0.52
            y = dome.front(0, z)
            out.append((disc((0, 0, 0), 0.24, 0.07, axis="y").turn(-26, "x").move(0, y - 0.005, z), badge, "gloss"))
        return out, dome

    return make


def beanie(color="#ff5d73", band=None, pompom="#ffffff"):
    """A knitted hat with a fold and a pompom."""

    def make(tall):
        dome = _dome(tall, 1.07, 0.16)
        top = max(0.72, tall + 0.16)
        def ribs(X, Y, Z):
            a = np.arctan2(X, -Y)
            return dome.fn(X, Y, Z) - 0.016 * np.cos(a * 30) * np.clip((1.02 - Z / top) * 2.4, 0, 1)
        fold = disc((0, 0, 0.16), 1.15, 0.34, 0.12)
        def knit(X, Y, Z):
            return fold.fn(X, Y, Z) - 0.02 * np.cos(np.arctan2(X, -Y) * 30)
        out = [(Shape(ribs, dome.lo - 0.02, dome.hi + 0.02), color, "cloth"), (Shape(knit, fold.lo - 0.02, fold.hi + 0.02), band or color, "cloth")]
        if pompom:
            out.append((ball((0, 0, top + 0.16), 0.25), pompom, "fur"))
        return out, dome

    return make


def chef(color="#ffffff", band=None):
    """A chef's hat: a band and a soft, full top."""

    def make(tall):
        h = max(0.62, tall + 0.04)
        up = disc((0, 0, h / 2), 1.05, h, 0.06)
        puff = ball((0, 0, h + 0.22), (1.06, 1.06, 0.42))
        lobes = [ball((0.82 * math.sin(a), -0.82 * math.cos(a), h + 0.24 + 0.05 * (i % 2)), (0.5, 0.5, 0.4)) for i, a in enumerate(np.linspace(0, 2 * math.pi, 8)[:-1])]
        top = puff.join(*lobes, soft=0.12)
        pleats = Shape(lambda X, Y, Z: up.fn(X, Y, Z) - 0.012 * np.cos(np.arctan2(X, -Y) * 22) * np.clip((Z - 0.3) * 6, 0, 1), up.lo - 0.02, up.hi + 0.02)
        hem = disc((0, 0, 0.14), 1.085, 0.28, 0.05)
        return [(pleats, color, "soft"), (top, color, "soft"), (hem, band or color, "soft")], up.join(top, hem, soft=0.05)

    return make


def hardhat(color="#ffc400", ridge="#ffdf5c"):
    """A builder's helmet."""

    def make(tall):
        dome = _dome(tall, 1.12)
        rib = dome.grow(0.09).keep(within(0.2), 0.09).keep(above(0.02))
        thin = [dome.grow(0.045).keep(within(0.075), 0.05).move(x).keep(dome.grow(0.05), 0.03).keep(above(0.02)) for x in (-0.5, 0.5)]
        brim = plate(
            lambda X, Y: 0.03 - 0.05 * np.clip(np.hypot(X, Y) - 1.05, 0, 1) - 0.06 * np.clip(-Y - 0.9, 0, 1) ** 2,
            lambda X, Y: np.hypot(X, np.where(Y < 0, Y / 1.13, Y)) - 1.36,
            0.1, (-1.4, -1.6, -0.2), (1.4, 1.4, 0.12),
        )
        return [(dome.join(*thin, soft=0.05), color, "gloss"), (rib, ridge, "gloss"), (brim, color, "gloss")], dome

    return make


def sunhat(color="#ffcb1f", ribbon="#f0a010", look="gloss", wide=1.62):
    """A round hat with a wide brim. In "gloss" it is for the rain, in "cloth" for the sun."""

    def make(tall):
        dome = _dome(tall, 1.06, 0.06)
        brim = plate(lambda X, Y: 0.03 - 0.2 * np.clip(np.hypot(X, Y) - 0.95, 0, 2) ** 1.35, lambda X, Y: np.hypot(X, Y) - wide, 0.085, (-wide, -wide, -0.35), (wide, wide, 0.12))
        return [(dome.join(brim, soft=0.12), color, look), (tube(_way(1.09, 0.13), 0.065, closed=True), ribbon, look)], dome

    return make


def party(color=("#ff4f7b", "#ffb52e"), pompom="#ffffff", dots="#ffffff"):
    """A paper cone that stands on top of the head; give it a high z."""

    def make(tall):
        h = 1.9
        cone = lathe([(0.0005, 0), (0.98, 0), (1.0, 0.02), (0.99, 0.05), (0.035, h), (0.0005, h + 0.01)])
        out = [(cone, color, "gloss")]
        if dots:
            rng = np.random.default_rng(3)
            for i in range(26):
                a, t = i * 2.4, (i + 0.8) / 27
                r, z = 0.99 - 0.955 * t, 0.05 + (h - 0.05) * t
                n = np.array([math.sin(a), -math.cos(a), 0.5])
                out.append((ball((r * n[0], r * n[1], z), 0.055 + 0.02 * rng.random()), dots, "gloss"))
        if pompom:
            out.append((ball((0, 0, h + 0.1), 0.3), pompom, "fur"))
        return out, None

    return make


def crown(color="#ffc531", gem="#ff4f7b", points=7):
    def make(tall):
        def fn(X, Y, Z):
            r, a = np.hypot(X, Y) - 0.06 * Z, np.arctan2(X, -Y)
            tri = np.abs((a * points / (2 * math.pi)) % 1 - 0.5) * 2
            return smax(smax(np.abs(r - 1.03) - 0.05, (Z - 0.34 - 0.4 * tri) * 0.75, 0.03), -Z, 0.03)
        out = [(Shape(fn, (-1.2, -1.2, 0), (1.2, 1.2, 0.8)), color, "metal"), (tube(_way(1.05, 0.08), 0.075, closed=True), color, "metal")]
        for i in range(points):
            a = 2 * math.pi * i / points
            out.append((ball((1.08 * math.sin(a), -1.08 * math.cos(a), 0.77), 0.085), color, "metal"))
            b = 2 * math.pi * (i + 0.5) / points
            out.append((ball((1.09 * math.sin(b), -1.09 * math.cos(b), 0.24), 0.08), gem, "gloss"))
        return out, None

    return make


def graduate(color="#22222c", tassel="#ffb91f"):
    """A mortarboard."""

    def make(tall):
        h = max(0.6, tall + 0.04)
        skull = ball((0, 0, 0), (1.06, 1.06, h * 1.12)).keep(above(0), 0.02).keep(below(h + 0.02), 0.06)
        board = box((0, 0, 0), (2.06, 2.06, 0.13), 0.05).turn(45, "z").move(z=h + 0.06)
        e = (0.95, -0.55)
        cord = [(0, 0, h + 0.16), (0.32, -0.18, h + 0.16), (0.64, -0.37, h + 0.155), (e[0] - 0.08, e[1] + 0.05, h + 0.15), (e[0] + 0.02, e[1] - 0.01, h + 0.06), (e[0] + 0.03, e[1] - 0.02, h - 0.18), (e[0] + 0.03, e[1] - 0.02, h - 0.42)]
        x, y, z = e[0] + 0.03, e[1] - 0.02, h - 0.44
        fringe = [tube([(x + 0.03 * math.cos(a), y + 0.03 * math.sin(a), z), (x + 0.085 * math.cos(a), y + 0.085 * math.sin(a), z - 0.16), (x + 0.1 * math.cos(a), y + 0.1 * math.sin(a), z - 0.44)], 0.03, sides=10) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]
        out = [(skull, color, "cloth"), (board, color, "cloth"), (ball((0, 0, h + 0.15), (0.1, 0.1, 0.05)), tassel, "soft"), (tube(cord, 0.03), tassel, "soft"), (ball((x, y, z), 0.085), tassel, "soft")]
        return out + [(f, tassel, "soft") for f in fringe], skull

    return make


def nightcap(color="#5b6cf0", trim="#ffffff"):
    """A sleeping hat whose tip hangs down to one side: for a dark theme."""

    def make(tall):
        h = max(0.72, tall + 0.1)
        dome = _dome(tall, 1.06, 0.1)
        tail = limb((0.1, 0.05, h * 0.55), (0.62, 0.05, h + 0.42), 0.78, 0.44).join(limb((0.62, 0.05, h + 0.42), (1.3, 0.0, h + 0.12), 0.44, 0.24), limb((1.3, 0.0, h + 0.12), (1.5, -0.05, h - 0.42), 0.24, 0.1), soft=0.2)
        hem = disc((0, 0, 0.1), 1.17, 0.32, 0.15)
        return [(dome.join(tail, soft=0.3), color, "cloth"), (hem, trim, "fur"), (ball((1.52, -0.06, h - 0.62), 0.24), trim, "fur")], dome

    return make


def headphones(color="#1e2230", pad="#ff7a3d", light="#ffffff", band=None):
    """Give wear() the height of the ears. The band goes over whatever is above them."""

    def make(tall):
        h = tall + 0.1
        over = [(1.13 * math.cos(a), 0.02, h * math.sin(a)) for a in np.linspace(rad(8), rad(172), 40)]
        out = [(tube(over, 0.075), band or color, "gloss")]
        top = [p for p in over if p[2] > h * 0.72]
        out.append((tube([(x * 0.985, y, z * 0.985 - 0.02) for x, y, z in top], 0.115), pad, "cloth"))
        for s in (-1, 1):
            out += [
                (disc((s * 1.0, 0, 0), 0.4, 0.26, 0.12, "x"), pad, "cloth"),
                (disc((s * 1.17, 0, 0), 0.42, 0.24, 0.1, "x"), color, "gloss"),
                (disc((s * 1.29, 0, 0), 0.24, 0.08, 0.035, "x"), light, "gloss"),
            ]
        return out, None

    return make


def flowers(petal="#ffffff", heart="#ffa90a", green="#5b9c38", many=9):
    """A crown of flowers."""

    def make(tall):
        out = [(tube(_way(1.0, 0.0, n=64, wave=lambda a, k=k: 0.035 * math.sin(a * 9 + k)), 0.045, closed=True), green, "soft") for k in (0, math.pi)]
        for i in range(many):
            a = 2 * math.pi * i / many
            r = 0.36 - 0.05 * (i % 2)
            n = np.array([math.sin(a), -math.cos(a), 0.3])
            n /= np.linalg.norm(n)
            c = np.array([math.sin(a), -math.cos(a), 0.0]) * 1.0 + n * 0.1
            u = np.cross((0, 0, 1.0), n)
            u /= np.linalg.norm(u)
            v = np.cross(n, u)
            for j in range(7):
                b = 2 * math.pi * (j + 0.3 * i) / 7
                w = u * math.cos(b) + v * math.sin(b)
                out.append((leaf(c + w * r * 0.12, c + w * r * 1.02 + n * 0.07, r * 0.62, 0.07, 0.0, n, 0.62, 0.0), petal, "soft"))
            out.append((ball(c + n * 0.045, r * 0.3), heart, "soft"))
        return out, None

    return make


def leaves(color="#4fa83d", many=6, long=0.95, stem=True, hang=0.0, wide=0.62):
    """What a berry, a tomato or a radish has on its head: leaves that lie round a stem. Give it a high z. With `hang` their
    tips come down over the shoulders, for under a hat."""

    def make(tall):
        t = tall + 0.02
        out = []
        for i in range(many):
            a = 2 * math.pi * (i + 0.5) / many
            d = np.array([math.sin(a), -math.cos(a), 0.0])
            out.append((leaf(d * 0.05 + (0, 0, t + 0.06), d * long * 1.05 + (0, 0, t * 0.55 - hang), wide, 0.09, 0.22 - 0.3 * hang, d * (0.4 + hang) + (0, 0, 1), 0.42 + 0.16 * min(1, hang), 0.9), color, "soft"))
        if stem:
            out.append((limb((0, 0, t), (0.08, -0.02, t + 0.42), 0.09, 0.075), color, "soft"))
        return out, None

    return make


HATS = dict(cap=cap, beanie=beanie, chef=chef, hardhat=hardhat, sunhat=sunhat, party=party, crown=crown, graduate=graduate, nightcap=nightcap, headphones=headphones, flowers=flowers, leaves=leaves)


# ---- to hold ---------------------------------------------------------------------


def board(size, thick=0.16, corner=0.17, handmade=0.006):
    """A flat sign standing up, its middle at the origin. A little crooked, as if it was cut by hand."""
    w, h = size

    def fn(X, Y, Z):
        X = X + handmade * (np.sin(Z * 2.3 + 0.7) + 0.5 * np.sin(Z * 5.1))
        Z = Z + handmade * (np.sin(X * 1.7 + 0.4) + 0.5 * np.sin(X * 4.3 + 1))
        qx, qz, e = np.abs(X) - (w / 2 - corner), np.abs(Z) - (h / 2 - corner), thick * 0.4
        d2 = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qz, 0) ** 2) + np.minimum(np.maximum(qx, qz), 0) - corner
        a, b = d2 + e, np.abs(Y) - (thick / 2 - e)
        return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - e

    return Shape(fn, (-w / 2 - 0.02, -thick / 2, -h / 2 - 0.02), (w / 2 + 0.02, thick / 2, h / 2 + 0.02))


def bubble(size, thick=0.16, side=-1):
    """A speech bubble standing up, its middle at the origin; its tail points down to `side`."""
    w, h = size
    tail = limb((side * w * 0.2, 0, -h * 0.36), (side * w * 0.34, 0, -h * 0.74), thick * 0.62, thick * 0.3)
    return board(size, thick, min(w, h) * 0.42, 0).join(tail, soft=0.12)
