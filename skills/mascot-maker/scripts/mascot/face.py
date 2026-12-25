"""Faces: eyes in the round, wet, with a light in them; mouths; and the moods that they make together."""
import math

import numpy as np
from mathutils import Euler

from . import look
from .shapes import Mesh, ball, limb, on_skin, smax, tube

rad = math.radians
INK, INSIDE, TONGUE, TEETH = "#1a1024", "#4a1030", "#ff7b8f", "#fffaf0"

# What each side does: the eye on the left of the picture, the one on the right, the mouth, the brows.
MOODS = dict(
    calm=("open", "open", None, None),
    cheer=("open", "open", "laugh", None),
    happy=("arc", "arc", "laugh", None),
    wow=("wide", "wide", "o", None),
    wink=("open", "arc", "laugh", None),
    sleepy=("shut", "shut", "small", None),
    sad=("low", "low", "frown", "sad"),
    grumpy=("open", "open", "flat", "angry"),
)


def turned_to(n):
    """How something on the surface is turned so that it faces the way the surface does, up and down only half as much."""
    return Euler((-math.asin(max(-1, min(1, float(n[2])))) * 0.5, 0, math.atan2(float(n[0]), -float(n[1]))))


class Face:
    """One face on a body. Mascot.face() keeps what it was asked for; build() makes it, in any mood."""

    def __init__(self, on, z, apart=0.5, x=0.0, size=1.0, eyes="bead", mouth="smile", mouth_z=None, ink=None, glow=None, iris="#ff9d1c", white="#fbf8ff", r=None, lid=None, drop=0.0, look_at=(0.0, 0.04), out=0.95, mouth_size=1.0, tongue=TONGUE, inside=INSIDE, glints=True, pupil=1.0, mood=None):
        self.on, self.z, self.apart, self.x, self.size, self.eyes, self.mouth = on, z, apart, x, size, eyes, mouth
        self.ink, self.glow, self.iris, self.white, self.r, self.lid, self.drop = ink or ("#bff6ff" if eyes == "light" else INK), glow, iris, white, r, lid, drop
        self.look_at, self.out, self.mouth_size, self.tongue, self.inside, self.glints = look_at, out, mouth_size, tongue, inside, glints
        self.pupil, self.always, self.made = pupil, mood, False
        self.mouth_z = z - (0.27 if eyes == "bead" else 0.42) * size if mouth_z is None else mouth_z
        self.part = "body"

    def paint(self, name, rough=0.17):
        """What lines are drawn with: wet ink, or light on a screen."""
        return look.material(name, self.ink, "light", glow=1.0) if self.eyes == "light" else look.material(name, self.ink, "wet", rough=rough)

    # ---- eyes ------------------------------------------------------------------

    def radii(self):
        if self.eyes == "goggle":
            return self.r or 0.2 * self.size
        if self.eyes == "light":
            return self.r or (0.07 * self.size, 0.02, 0.125 * self.size)
        return self.r or (0.094 * self.size, 0.056 * self.size, 0.146 * self.size)

    def eye(self, m, side, how, deep):
        """One bead: dark, wet, with a glow in its lower half if it was given one, and glints."""
        x, z, r = self.x + side * self.apart / 2, self.z, np.array(self.radii(), float)
        p, n = self.on.at(x, z)
        if how in ("arc", "shut"):
            up = 1 if how == "arc" else -1
            t = np.linspace(-1, 1, 15)
            pts = [self.on.at(x + r[0] * 1.2 * k, z + up * r[2] * (0.36 - 0.74 * k * k) * (1 if up > 0 else 0.8))for k in t]
            line = tube([q + w * (deep + r[0] * 0.12) for q, w in pts], r[0] * (0.31 if self.eyes != "light" else 0.42), taper=lambda u: 1 - 0.25 * abs(2 * u - 1) ** 3, sides=24)
            m._put(line, self.paint("line"), name="eye", face=("left", "right")[side > 0], eye=True)
            m.clear += [(q + w * deep, r[0] * 0.4) for q, w in pts]
            return
        if self.eyes == "light":
            # A lamp behind the glass of a screen: flat, and as bright in the shade.
            w, h = {"open": (r[0], r[2]), "wide": (r[0] * 1.45, r[2] * 0.95), "low": (r[0] * 1.1, r[2] * 0.66)}[how]
            edge = lambda X, Z: np.hypot(X - x, np.maximum(np.abs(Z - z + (0.3 * r[2] if how == "low" else 0)) - (h - w if h > w else 0), 0)) - w
            m._put(on_skin(self.on, edge, 0.02 * self.size, (x - 2 * w, x + 2 * w, z - 2 * h, z + 2 * h), soft=0.008), self.paint("eye"), name="eye", face=("left", "right")[side > 0])
            return
        if how == "wide":
            r = r * (1.16, 1, 1.04)
        rot, c = turned_to(n), p + n * (deep + r[1] * 0.2)
        dark = look.lit_eye("eye", self.ink, self.glow, r[2])
        # With glints of its own it needs no window to shine in.
        piece = dict(face=("left", "right")[side > 0], eye=not self.glints, at=c, turn=rot)
        m._put(ball((0, 0, 0), tuple(r)).mesh(r[0] / 14), dark, name="eye", **piece)
        m.clear.append((c, (r[0] * 0.9, 0.3 * self.size, r[2] * 0.92)))
        if not self.glints:
            return
        shine = look.material("glint", "#ffffff", "flat", glow=1.1)
        for dx, dz, w in {"open": ((-0.3, 0.44, 0.235), (0.36, -0.1, 0.085)), "wide": ((-0.27, 0.38, 0.3), (0.38, -0.32, 0.15)), "low": ((-0.26, 0.12, 0.22), (0.34, -0.42, 0.1))}[how]:
            y = -r[1] * math.sqrt(max(0, 1 - dx * dx - dz * dz)) * 0.985
            q = ball((dx * r[0], y, dz * r[2]), (w * r[2], 0.012 * self.size, w * r[2] * 1.25)).mesh(w * r[2] / 9)
            m._put(q, shine, name="glint", **piece)

    def goggle(self, m, side, how, deep):
        """A white ball that sits in the fur, with an iris on it."""
        x, z, R = self.x + side * self.apart / 2, self.z, float(self.radii())
        p, n = self.on.at(x, z)
        c = p + n * (R * self.out - R + deep * 0.6)
        which = ("left", "right")[side > 0]
        gaze = np.array([self.look_at[0] - x * 0.12, -1.0, self.look_at[1] + 0.08])
        gaze /= np.linalg.norm(gaze)
        if not m.has("ball", which):
            m._put(ball((0, 0, 0), R).mesh(R / 22), look.material("white", self.white, "wet", sss=0.1), name="ball", which=which, eye=True, at=c, part=self.part)
        m.clear.append((c + (0, -0.2 * R, 0), R * 0.98))
        up = np.array([0, 0, 1.0]) - gaze * gaze[2]
        up /= np.linalg.norm(up)
        across = np.cross(gaze, up)
        piece = dict(face=which, eye=True, at=c)
        if how in ("arc", "shut"):
            s, t = 1 if how == "arc" else -1, np.linspace(-1, 1, 15)
            a, b, over = 0.62 * t, s * (0.3 - 0.62 * t * t), 1.03
            skin = self.lid or next((look.blend(j["root"], j["tip"], 0.4) for j in m.furs if j["shape"] is self.on), None)
            if m.act["blink"] and skin:
                # A blink: for a moment there is skin over the whole eye, in the colour of the fur round it.
                m._put(ball((0, 0, 0), R * 1.05).mesh(R / 18), look.material("shut", skin, "soft"), name="shut", **piece)
                a, b, over = 0.7 * t, -0.3 + 0.16 * t * t, 1.08
            pts = [(gaze * math.sqrt(max(0, 1 - i * i - j * j)) - across * i + up * j) * R * over for i, j in zip(a, b)]
            m._put(tube(pts, R * 0.115, sides=24), look.material("line", self.ink, "wet"), name="iris", **piece)
        else:
            pupil, ring = (k * self.pupil for k in {"open": (29, 50), "wide": (17, 38), "low": (31, 50)}[how])
            t, a = np.linspace(0.0004, rad(ring), 40), np.linspace(0, 2 * math.pi, 96, endpoint=False)
            k = R * (1.012 + 0.03 * np.cos(np.linspace(0, math.pi / 2, 40)))
            V = (k * np.cos(t))[:, None, None] * gaze + (k * np.sin(t))[:, None, None] * (np.cos(a)[None, :, None] * across + np.sin(a)[None, :, None] * up)
            i, j = np.meshgrid(np.arange(39), np.arange(96), indexing="ij")
            F = np.stack([i * 96 + j, i * 96 + (j + 1) % 96, (i + 1) * 96 + (j + 1) % 96, (i + 1) * 96 + j], -1).reshape(-1, 4)
            m._put(Mesh(V.reshape(-1, 3), F), look.iris("iris", gaze, *((self.iris, look.blend(self.iris, "#fff1b8", 0.3)) if isinstance(self.iris, str) else self.iris), pupil, ring), name="iris", **piece)
            if self.glints:
                shine = look.material("glint", "#ffffff", "flat", glow=1.1)
                for i, j, w in ((-0.24, 0.3, 0.115), (0.25, -0.2, 0.05)):
                    q = (gaze * math.sqrt(1 - i * i - j * j) + across * -i + up * j) * R * 1.035
                    m._put(ball(q, (w * R, w * R * 0.5, w * R * 1.15)).mesh(w * R / 9), shine, name="glint", **piece)
        drop = max(self.drop, {"low": 0.3}.get(how, 0))
        if self.lid and drop:
            L = ball((0, 0, 0), R * 1.075)
            lean = {"low": 14, "open": 0}.get(how, 0) * side
            cut = L.keep(_plane(R * (1 - 2 * drop)), 0.02 * self.size).turn(lean, "y")
            m._put(cut.mesh(R / 18), look.material("lid", self.lid, "soft"), name="lid", part=self.part, at=c, which=which)["lid"] = True

    def brow(self, m, side, how, deep):
        r = self.radii()
        w, h = (r * 0.8, r) if self.eyes == "goggle" else (r[0] * 1.35, r[2])
        x, tilt = self.x + side * self.apart / 2, {"sad": -0.34, "angry": 0.42}[how]
        pts = []
        for t in np.linspace(-1, 1, 9):
            q, n = self.on.at(x + side * w * t, self.z + h * 1.42 + w * tilt * t - w * 0.1 * t * t)
            pts.append(q + n * (deep + 0.02))
        m._put(tube(pts, 0.024 * self.size, taper=lambda u: 1 - 0.4 * abs(2 * u - 1) ** 2), self.paint("brow"), name="brow", face=("left", "right")[side > 0], eye=True)

    # ---- mouths ----------------------------------------------------------------

    def lips(self, m, how, deep):
        s, z0 = self.size * self.mouth_size, self.mouth_z
        ink = lambda: self.paint("lip", 0.3)
        piece = dict(face="mouth")
        line = {
            "smile": (0.118, 0.056, 0.026),
            "small": (0.056, 0.026, 0.022),
            "frown": (0.094, -0.05, 0.025),
            "flat": (0.09, -0.012, 0.024),
            "fang": (0.15, 0.06, 0.026),
        }.get(how)
        if line or how == "cat":
            arcs = [(self.x, *line)] if line else [(self.x + k * 0.062 * s, 0.062, 0.036, 0.022) for k in (-1, 1)]
            for x0, w, up, r in arcs:
                pts = [self.on.at(x0 + w * s * t, z0 + up * s * (t * t - 0.4)) for t in np.linspace(-1, 1, 21)]
                m._put(tube([q + n * (deep + 0.004) for q, n in pts], r * s, taper=lambda u: 1 - 0.3 * abs(2 * u - 1) ** 3, sides=24), ink(), name="mouth", **piece)
                m.clear += [(q + n * deep * 0.5, r * s * 1.2) for q, n in pts]
            if how == "fang":
                q, n = self.on.at(self.x + 0.085 * s, z0 - 0.028 * s)
                q = q + n * (deep + 0.004)
                m._put(limb(q, q + (0.004 * s, 0, -0.062 * s), 0.031 * s, 0.013 * s).mesh(0.004 * s), look.material("tooth", TEETH, "gloss", coat=0.6), name="tooth", **piece)
            return
        # An open one: a hollow in the shape of a D, or an O, that follows the skin.
        w, h = {"laugh": (0.13, 0.17), "grin": (0.25, 0.23), "o": (0.066, 0.088)}[how]
        w, h = w * s, h * s
        z1 = z0 + (0.06 * s if how != "o" else 0)

        def edge(X, Z):
            k0 = np.sqrt((X - self.x) ** 2 / w**2 + (Z - z1) ** 2 / h**2)
            k1 = np.sqrt((X - self.x) ** 2 / w**4 + (Z - z1) ** 2 / h**4) + 1e-6
            d = k0 * (k0 - 1) / k1
            return d if how == "o" else smax(d, Z - z1 - 0.12 * h * ((X - self.x) / w) ** 2, 0.05 * s)

        rim, box = deep + 0.016 * s, (self.x - w * 1.1, self.x + w * 1.1, z1 - h * 1.1, z1 + h * (1.1 if how == "o" else 0.32))
        low = lambda X, Z: rim * (1 - 0.72 * np.clip(-edge(X, Z) / (0.34 * min(w, h)), 0, 1) ** 0.7)
        fine = 0.0045 * max(1, s)
        if self.eyes == "light":
            m._put(on_skin(self.on, edge, 0.02 * s, box, soft=0.008).mesh(fine), ink(), name="mouth", **piece)
            return
        m._put(on_skin(self.on, edge, low, box, soft=0.012 * s).mesh(fine), look.material("inside", self.inside, "wet", rough=0.35, coat=0.5), name="mouth", **piece)
        if how != "o":
            tz, tw, th = z1 - h * 0.86, w * 0.6, h * 0.42
            tongue = lambda X, Z: smax((np.sqrt((X - self.x) ** 2 / tw**2 + (Z - tz) ** 2 / th**2) - 1) * min(tw, th), edge(X, Z) + 0.014 * s, 0.01 * s)
            m._put(on_skin(self.on, tongue, rim * 0.92, box, soft=0.02 * s).mesh(fine), look.material("tongue", self.tongue, "wet", rough=0.4, coat=0.4, sss=0.15), name="tongue", **piece)
        if how == "grin":
            for k in (-1, 1):
                x0 = self.x + k * w * 0.2
                tooth = lambda X, Z: smax(np.abs(X - x0) - w * 0.17, (z1 - h * 0.24) - Z, 0.03 * s)
                m._put(on_skin(self.on, lambda X, Z: smax(tooth(X, Z), edge(X, Z) + 0.008 * s, 0.01), rim * 1.02, box, soft=0.02 * s).mesh(fine), look.material("tooth", TEETH, "gloss", coat=0.6), name="tooth", **piece)
        for a in np.linspace(0, 2 * math.pi, 14, endpoint=False):
            for k in (0.0, 0.45, 0.8):
                q, n = self.on.at(self.x + w * k * math.cos(a), z1 - h * 0.42 + h * 0.5 * k * math.sin(a))
                m.clear.append((q + n * deep * 0.5, 0.036 * s))

    # ---- all of it -------------------------------------------------------------

    def build(self, m, mood, deep):
        left, right, mouth, brows = MOODS[self.always or mood]
        if m.act["blink"] and not self.always:
            left = right = "shut"          # only the eyes: the mouth goes on with what it does
        one = self.goggle if self.eyes == "goggle" else self.eye
        one(m, -1, left, deep)
        one(m, 1, right, deep)
        mouth = mouth or self.mouth
        if mouth == "laugh" and self.mouth == "grin":
            mouth = "grin"
        if mouth:
            self.lips(m, mouth, deep)
        if brows:
            self.brow(m, -1, brows, deep)
            self.brow(m, 1, brows, deep)


def _plane(z):
    from .shapes import above

    return above(z)
