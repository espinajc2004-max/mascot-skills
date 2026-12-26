"""The mascot itself: what a recipe talks to. A recipe is a file with build(m, pose): it adds shapes, fur, a face and
things to wear, and finish() then does everything that needs to know about everything else."""
import math

import bpy
import numpy as np
from mathutils import Matrix

from . import fur as F, look
from .face import MOODS, Face
from .shapes import Mesh, Shape, ball, cord, curve, smax, tube, turning
from .shapes import limb as _limb
from .wardrobe import board, bubble

rad = math.radians


class Act(dict):
    """What moves in a picture of a film. What is not in it is at rest."""

    def __missing__(self, key):
        return 0


class Mascot:
    """m = Mascot(). `detail` below 1 is for drafts: fewer, thicker hairs."""

    def __init__(self, mood="calm", taken_apart=False, detail=1.0, act=None, film=None):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        # In a film: how far every limb is from the pose in this picture. m.act["wave"] is 0 where nobody says anything.
        self.act = Act(act or {})
        mood = self.act.get("mood", mood)
        if mood not in MOODS:
            raise ValueError(f"no mood is called {mood!r}: {', '.join(MOODS)}")
        self.mood, self.taken_apart, self.detail = mood, taken_apart, detail
        # One dict for all pictures of a film. The first one, at rest, writes into it where every hair is; the others take it.
        self.film = film
        self.now = "body"
        self.pins, self.on, self.order, self.under = {"body": (0, 0, 0)}, {}, ["body"], set()
        self.furs, self.faces, self.clear, self.bare, self.hairs, self.notes = [], [], [], [], 0, []
        self.tips = []  # the ends of the hairs, to know how big the picture has to be
        self.limbs, self.roots, self.along, self.cuts = {}, [], {}, set()
        self.hair, self.other, self.rooms = {}, [], None
        self.tipped = None

    # ---- parts, for a puppet -----------------------------------------------------

    def part(self, name, pin=(0, 0, 0), on="body", under=False, cut=False):
        """What it wears or carries: everything made inside `with m.part("hat", pin=...):` is a picture of its own on a page
        and can move there. It turns about `pin` and goes along with the part it is `on`. In a still picture this changes
        nothing. `under` puts it behind the body (a cape, petals round the head). `cut` is for what goes round the body on
        both sides (headphones, a scarf): what the body hides of it is left out.

        Arms, legs, ears and tails are never parts. They belong to the body: use limb().

        The names that mascot-motion knows: hat, glasses, bag, prop; any other is fine and stays where it is."""
        self.pins[name], self.on[name] = tuple(map(float, pin)), on
        if cut:
            self.cuts.add(name)
        if name not in self.order:
            self.order.append(name)
        if under:
            self.under.add(name)
        return _Inside(self, name)

    def limb(self, body, name, shoulder, hand, r=0.3, r2=None, soft=0.26, elbow=None):
        """An arm, a leg, a tail or an ear that grows out of `body`: one skin, one fur, no seam. Gives the new body, which
        is what m.fur() then gets:

            body = m.limb(body, "arm-right", (0.8, -0.1, 1.4), (1.5, -0.3, 1.9), 0.33, 0.29)

        `r` is how thick it is where it starts and `r2` at its end, `soft` how far it flows into the body. On a page
        mascot-motion bends it at the shoulder like a plush toy, so give it the pose from which it can go up and down: out
        to the side. `elbow` is a point that it bends at, or a list of them, for a tentacle or a curled tail. Names as for
        part()."""
        a, b = np.asarray(shoulder, float), np.asarray(hand, float)
        r2 = r * 0.92 if r2 is None else r2
        way = np.vstack([a, *([] if elbow is None else np.atleast_2d(np.asarray(elbow, float))), b])
        if len(way) > 3:
            way = curve(way, 4 * len(way))
        far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))])
        rs = r + (r2 - r) * far / far[-1]
        bits = [_limb(p, q, u, v) for p, q, u, v in zip(way, way[1:], rs, rs[1:])]
        shape = bits[0] if len(bits) == 1 else bits[0].join(bits[1], soft=min(r, r2) * 0.6) if len(bits) == 2 else cord(way, rs)
        self.limbs[name] = dict(shape=shape, core=body, pin=a, tip=b, r=max(r, r2), part=self.now, way=way)
        out = body.join(shape, soft=soft)
        # Hats and bands are measured on the body, not on its arms.
        out.about = {**body.about, "trunk": body.about.get("trunk", body)}
        return out

    def joint(self, body, name, shoulder, hand, color, look_="rubber", r=0.17, r2=None, elbow=None):
        """An arm or a leg of another stuff than the body, which it leaves as it is: for robots and other hard things. Put a
        socket round its beginning, and the hand into `with m.holding(name):`."""
        self.limb(body, name, shoulder, hand, r, r2, 0.05, elbow)
        return self.add(self.limbs[name]["shape"], color, look_, name=name)

    def holding(self, name):
        """What is made inside `with m.holding("arm-right"):` is in that hand and goes where it goes. Put its handle right
        through the hand: the fur closes round it."""
        part = f"{name}-holds"
        self.along[part] = name
        return self.part(part, self.limbs[name]["pin"], self.limbs[name]["part"], cut=True)

    # ---- hard things ---------------------------------------------------------------

    def _mesh(self, shape):
        """The mesh of a shape. In a film most things are the same as in the picture before, and then so is their mesh."""
        step = shape.step() * (1.35 if self.detail < 0.7 else 1)
        if self.film is None:
            return shape.mesh(step)
        P = np.random.default_rng(5).random((160, 3)) * (shape.hi - shape.lo) + shape.lo
        key = "mesh", np.round(np.concatenate([shape.lo, shape.hi, shape.d(P)]), 6).tobytes()
        if key not in self.film:
            self.film[key] = shape.mesh(step, True)
        return self.film[key]

    def _put(self, thing, mat, name="thing", at=None, turn=None, matrix=None, part=None, face=None, eye=False, which=None, hard=True):
        mesh = self._mesh(thing) if isinstance(thing, Shape) else thing
        V, F_, N = mesh.V, mesh.F, mesh.N
        a, b, c = V[F_[:, 0]], V[F_[:, 1]], V[F_[:, 2]]
        if N is None and (a * np.cross(b, c)).sum() < 0:
            F_ = F_[:, ::-1]
        me = bpy.data.meshes.new(name)
        me.from_pydata(V.tolist(), [], F_.tolist())
        me.shade_smooth()
        if N is not None and len(me.vertices) == len(N):
            me.normals_split_custom_set_from_vertices(N.tolist())
        me.materials.append(mat)
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        if matrix is not None:
            o.matrix_world = Matrix(np.asarray(matrix).tolist())
        if at is not None:
            o.location = tuple(map(float, at))
        if turn is not None:
            o.rotation_euler = turn
        o["part"], o["face"], o["eye"], o["which"], o["hard"] = part or self.now, face or "", eye, which or "", hard
        return o

    def has(self, name, which):
        return any(o.name.split(".")[0] == name and o.get("which") == which for o in bpy.context.scene.objects)

    def add(self, shape, color, look_="clay", name="thing", at=None, bare=False, **more):
        """Something hard: m.add(shape, "#hex", "gloss"). `color` can be several, from the bottom to the top. The looks are
        clay, soft, cloth, gloss, rubber, wet, metal and flat; look.py has what else can be changed. "fur" makes it furry.
        `bare` keeps the fur round something small (a button, a bead) from falling over it."""
        if look_ == "fur":
            return self.fur(shape if at is None else shape.move(*at), color, name=name, length=more.pop("length", 0.1), **more)
        o = self._put(shape, look.material(name, color, look_, **more), name=name, at=at)
        if bare:
            lo, hi = (np.asarray(k) for k in ((shape.lo, shape.hi) if isinstance(shape, Shape) else (shape.V.min(0), shape.V.max(0))))
            self.bare.append(((lo + hi) / 2 + (0 if at is None else np.asarray(at, float)), max(hi[0] - lo[0], hi[2] - lo[2]) / 2 * 1.05))
        return o

    def tube(self, pts, r, color, look_="clay", closed=False, taper=None, **more):
        """A line with a thickness."""
        return self.add(tube(pts, r, closed, taper), color, look_, **more)

    # ---- fur -------------------------------------------------------------------------

    def fur(self, shape, root, tip=None, low=None, length=0.11, patches=(), skin=None, lengths=None, where=None, density=1.0, thick=0.0046, comb=(0, 0, -0.34), mess=0.52, tuft=5.0, curl=0.0, through=0.5, lift=None, name="body", seed=3):
        """Fur on a shape. `root` and `tip` are the colours of every hair at its two ends: the tip a good deal lighter.
        `low` is (root, tip) for the feet, when the colour should change on the way down. `patches` are Patch(...)es.
        `lengths(P)` and `where(P, N)` take the points of all hairs, to make them shorter or leave some out."""
        tip = tip or look.blend(root, "#ffffff", 0.45)
        self.furs.append(dict(shape=shape, root=root, tip=tip, low=low, length=length, patches=list(patches), lengths=lengths, where=where, density=density, thick=thick, comb=comb, mess=mess, tuft=tuft, curl=curl, through=through, lift=lift, name=name, seed=seed, part=self.now))
        still = None if self.film is None else self.film.setdefault(("step", len(self.furs)), shape.step())
        mesh = shape.mesh((still or shape.step()) * (1.35 if self.detail < 0.7 else 1), still is not None)
        o = self._put(mesh, look.skin(), name=name, hard=False)
        o["soft"] = True
        self.furs[-1].update(mesh=mesh, skin=skin, body=o)

    def hood(self, suit, z, size=(0.62, 0.475), inside="#7c3aed", x=0.0, trim="#ffffff", wide=0.3, cheeks=None, **more):
        """Makes a costume of `suit`: an oval opening in its front with a thick edge of fur round it, and somebody made of
        smooth clay who looks out. Gives (suit, him): give `suit` to m.fur() and `him` to m.face()."""
        rx, rz = size
        y = suit.front(x, z)
        hole = ball((x, y - 0.1, z), (rx, 0.66, rz))
        R = 1.27 * max(rx, rz)
        him = ball((x, y + 0.06 + R * 0.97, z - 0.02), (R, R * 0.97, R)).keep(suit.grow(-0.07), 0.1)
        spots = [((x + s * R * 0.52, him.front(x + s * R * 0.52, z - R * 0.24), z - R * 0.24), R * 0.24, cheeks) for s in (-1, 1)] if cheeks else ()
        self.add(him, inside, "clay", name="him", spots=spots, **more)
        out = suit.cut(hole, 0.055)
        out.about = {**suit.about, "hood": dict(x=x, z=z, rx=rx, rz=rz, y=y, trim=trim, wide=wide)}
        return out, him

    # ---- the face ----------------------------------------------------------------------

    def face(self, on, z, **k):
        """Two eyes and a mouth on the front of `on`, the eyes at the height z. `eyes` is "bead" (dark and wet; `glow` puts a
        light in them) or "goggle" (a white ball with an `iris` in a colour, `lid` for an eyelid that has come down by
        `drop`); `mouth` is smile, laugh, grin, fang, cat, small, flat or o. `apart` is between the middles of the eyes."""
        f = Face(on, z, **k)
        f.part = self.now
        self.faces.append(f)
        return f

    def _deep(self, on):
        """How deep the fur is on what a face is on."""
        for j in self.furs:
            if j["shape"] is on:
                return j["length"] * 0.36
        return 0.006

    def make_face(self, mood):
        scene = bpy.context.scene.objects
        for o in [o for o in scene if o.get("face") or o.get("lid")]:
            bpy.data.objects.remove(o)
        self.clear = []
        for f in self.faces:
            if f.always and f.made:
                continue
            was, self.now, before = self.now, f.part, set(scene)
            f.build(self, mood, self._deep(f.on))
            self.now, f.made = was, True
            if f.always:
                # It never changes, so it belongs to what it is on, also when that moves on a page.
                for o in set(scene) - before:
                    o["face"], o["lid"] = "", False
                self.bare += self.clear
                self.clear = []

    # ---- things to wear -------------------------------------------------------------------

    def wear(self, hat, on, z, size=1.0, nod=0.0, lean=0.0, turn=0.0, fluff=0.04, drop=0.0, name="hat"):
        """Puts a hat from the wardrobe on a head. Its rim goes to the height z of `on`, which is measured there, so that the
        hat has exactly that width and depth. `nod`, `lean` and `turn` are degrees; a hat looks best a little crooked
        (lean -5, nod 2). `size` only for a hat that is meant to be too big."""
        on = on.about.get("trunk", on)
        x0, x1, y0, y1 = on.slice(z)
        a, b = (x1 - x0) / 2 + fluff, (y1 - y0) / 2 + fluff
        c = np.array([(x0 + x1) / 2, (y0 + y1) / 2, z + drop])
        a, b = a * size, b * size
        k = (a + b) / 2
        top = on.hi[2]
        items, cover = hat((top - z - drop) / k)
        M = np.eye(4)
        M[:3, :3] = turning(lean, "y") @ turning(nod, "x") @ turning(turn, "z") @ np.diag([a, b, k])
        M[:3, 3] = c
        if cover is not None:
            # Does the head come through anywhere?
            P = on.mesh(0.06).V
            P = P[P[:, 2] > z + 0.1]
            Q = (P - c) @ np.linalg.inv(M[:3, :3]).T
            Q = Q[Q[:, 2] > 0.06]
            out = float((cover.d(Q) * k).max()) if len(Q) else 0
            if out > 0.03:
                self.notes.append(f"{name}: the head comes through it by {out:.2f}; put it higher (z) or lean it less")
        self._pieces(items, M, name)

    def _pieces(self, items, M, name):
        """A hat or a thing: a list of (shape, colour, look) or (shape, colour, look, {more}), or of dict(words=...)."""
        for item in items:
            if isinstance(item, dict):
                self.words(item["words"], under=M, **{k: v for k, v in item.items() if k != "words"})
                continue
            shape, color, how, more = (*item, {})[:4]
            if how == "fur":
                mesh = shape.mesh().moved(M)
                self.furs.append(dict(shape=shape, mesh=mesh, root=look.blend(color, "#000000", 0.06), tip=look.blend(color, "#ffffff", 0.3), low=None, length=0.09, patches=[], lengths=None, where=None, density=1.0, thick=0.0046, comb=(0, 0, -0.15), mess=0.6, tuft=6.0, curl=0.0, through=0.6, lift=None, name=name, seed=11, part=self.now, skin=None, M=M, body=self._put(mesh, look.skin(), name=name, hard=False)))
                self.furs[-1]["body"]["soft"] = True
            else:
                self._put(shape, look.material(name, color, how, **more), name=name, matrix=M)

    def put(self, thing, at=(0, 0, 0), size=1.0, lean=0.0, nod=0.0, spin=0.0, name="prop"):
        """One of the things from things.py, or a Thing of your own: m.put(mug(), (1.4, -0.3, 0), 0.8, lean=6). Things are
        about 1 high and stand on z = 0; `at` is the point under their middle. `lean` tips it to the right, `nod` to you,
        `spin` turns it round."""
        M = np.eye(4)
        M[:3, :3], M[:3, 3] = turning(lean, "y") @ turning(nod, "x") @ turning(spin, "z") * size, at
        self._pieces(thing.items, M, name)
        return M

    def hold(self, limb, thing, size=1.0, lean=0.0, nod=0.0, spin=0.0, by=None, out=0.35, tip=None):
        """Puts a thing in a hand, held where things of its kind are held: m.hold("arm-right", bulb(), 0.7, lean=12). `by` is
        another point of the thing to hold it by, `out` how far in front of the middle of the hand it is, in hands. For somebody
        who works with it say where it touches: tip=(x, y, z) puts the foot of the thing there, the point of a pencil on the
        paper or a broom on the floor, and it goes from there through the hand. Both angles come out of these two points."""
        l = self.limbs[limb]
        hand = l["tip"] + np.array([0, -l["r"] * out, 0])
        if tip is not None:
            way = hand - np.asarray(tip, float)
            far = np.linalg.norm(way)
            lean, nod, by = math.degrees(math.atan2(way[0], way[2])), math.degrees(math.asin(-way[1] / far)), (0, 0, far / size)
        R = turning(lean, "y") @ turning(nod, "x") @ turning(spin, "z") * size
        at = hand - R @ np.asarray(thing.grip if by is None else by, float)
        with self.holding(limb):
            return self.put(thing, at, size, lean, nod, spin)

    def tip(self, lean=0.0, nod=0.0, spin=0.0, up=0.0, about=(0, 0, 1.2)):
        """All of it at once, with everything it has on: running (lean=12), jumping (up=0.5), falling over (lean=70). It turns
        about `about` and goes `up` from the ground. For pictures; a mascot that moves on a page is tipped by the page."""
        self.tipped = turning(lean, "y") @ turning(nod, "x") @ turning(spin, "z"), np.asarray(about, float), float(up)

    def _aims(self, look_from):
        """Where the long things in his hands point. Two ways of holding something look wrong, and both happen again and again: it
        lies across the picture because there was room for it, or it is aimed at the camera like a needle because "he looks
        there". Nobody holds a pencil at you like that. So both are measured. A long thing may be 22 degrees off, a short one
        leans the way a hand holds it, and only lying flat across is wrong. `m.across = True` for what is held across on
        purpose: a barbell, a tray."""
        long = {}
        for o in bpy.context.scene.objects:
            name = o.name.split(".")[0]
            if o.type != "MESH" or o.get("face") or o.get("eye") or o.get("soft") or name in self.limbs:
                continue
            co = np.empty(len(o.data.vertices) * 3)
            o.data.vertices.foreach_get("co", co)
            M = np.array(o.matrix_world)
            long.setdefault((o.get("part"), name), []).append(co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
        right = np.cross((0, 0, 1.0), look_from)
        right /= np.linalg.norm(right) + 1e-9
        up, told = np.cross(look_from, right), set()
        for (_, name), V in sorted(long.items(), key=lambda k: -max(np.ptp(v, 0).max() for v in k[1])):
            V = np.concatenate(V)
            c = V.mean(0)
            axes = np.linalg.eigh(np.cov((V - c).T))[1].T[::-1] if len(V) > 8 else None
            if axes is None:
                continue
            size = [np.ptp((V - c) @ a) for a in axes]
            if size[0] < 0.9 or max(size[1:]) > 0.36 * size[0]:
                continue
            for arm, l in self.limbs.items():
                if not arm.startswith("arm") or arm in told or np.linalg.norm(V - l["tip"], axis=1).min() > l["r"] + 0.15:
                    continue
                told.add(arm)
                if len(told) > 1 and name in told:
                    continue          # the other hand on the same thing
                told.add(name)
                far, hand = (V - c) @ axes[0], (l["tip"] - c) @ axes[0]
                way = axes[0] * (1 if far.max() - hand >= hand - far.min() else -1)
                off = math.degrees(math.atan2(abs(way[0]), -way[1]))
                if abs(way @ look_from) > 0.84:
                    self.notes.append(f"{name} in {arm} is aimed at the camera like a needle. Nobody holds it like that. He faces us: lift it, aim(up=65, across=25), or lean it out, aim(up=14, across=38). Or turn all of him (--turn 40)")
                elif (abs(way[2]) < 0.8 and off > 22 if size[0] > 1.5 else abs(way[2]) < 0.4 and off > 70) and not getattr(self, "across", False):
                    self.notes.append(f"{name} in {arm} points {off:.0f} degrees away from where he looks, so it lies across the picture. Hold it the way a person does: ahead of him when he is turned, aim(up=20), and up when he faces us, aim(up=64, across=16). Held across on purpose, like a barbell: m.across = True")
                for f in self.faces:
                    try:
                        eyes = f.on.at(f.x, f.z)[0]
                    except ValueError:
                        continue
                    low, r = f.mouth_z if f.mouth else f.z, 0.8 * float(np.max(f.radii()))
                    d = V - (eyes + (0, 0, (low - f.z) / 2))
                    over = (np.abs(d @ right) < f.apart / 2 + r) & (np.abs(d @ up) < (f.z - low) / 2 + r) & (d @ look_from > 0)
                    if over.sum() > 4:
                        self.notes.append(f"{name} in {arm} passes in front of his face from here. Aim it lower, or turn all of him")
                        break

    def lamp(self, at, color="#ffd27a", power=25.0, size=0.12):
        """A light that something gives: a bulb in a hand, a candle, a screen. It falls on whatever is near."""
        l = bpy.data.lights.new("lamp", "POINT")
        l.energy, l.color, l.shadow_soft_size = power, tuple(look.lin(color)), size
        o = bpy.data.objects.new("lamp", l)
        o.location = tuple(map(float, at))
        bpy.context.scene.collection.objects.link(o)

    def where(self, p):
        """Where a point is after tip()."""
        if not self.tipped:
            return np.asarray(p, float)
        R, c, up = self.tipped
        return (np.asarray(p, float) - c) @ R.T + c + (0, 0, up)

    def band(self, on, z, color, r=0.055, out=0.03, look_="cloth", lean=0.0, nod=0.0, rows=1, name="band"):
        """A band right round it at the height z: a belt, a strap, a scarf (r=0.12), a sweatband (rows=3)."""
        on = on.about.get("trunk", on)
        for i in range(rows):
            self.tube(on.around(z + (i - (rows - 1) / 2) * r * 0.9, out, lean, nod), r, color, look_, closed=True, name=name)

    def glasses(self, on, z, apart=0.5, color="#17151f", lens=None, r=0.19, square=0.0, out=0.09, thick=0.03, name="glasses"):
        """Round glasses, or dark ones with lens="#0b0b12". `square` (0 to 1) makes them less round."""
        power, on = 2 + square * 4, on.about.get("trunk", on)
        for s in (-1, 1):
            x0 = s * apart / 2
            y0 = min(on.front(x0 + d, z) for d in (-r * 0.9, 0, r * 0.9)) - out
            tilt = rad(9 * s)
            def p(a, k=1.0):
                c, d = math.cos(a), math.sin(a)
                e = (abs(c) ** power + abs(d) ** power) ** (-1 / power) * r * k
                return (x0 + e * c * math.cos(tilt), y0 + e * c * math.sin(tilt), z + e * d * 0.94)
            self.tube([p(a) for a in np.linspace(0, 2 * math.pi, 41)[:-1]], thick, color, "gloss", closed=True, name=name)
            if lens:
                k = np.linspace(0, 1, 9)
                V = [p(a, max(q, 1e-3)) for q in k for a in np.linspace(0, 2 * math.pi, 65)[:-1]]
                V = [(x, y - 0.035 * (1 - q * q), h) for (x, y, h), q in zip(V, np.repeat(k, 64))]
                i, j = np.meshgrid(np.arange(8), np.arange(64), indexing="ij")
                self.add(Mesh(V, np.stack([i * 64 + j, i * 64 + (j + 1) % 64, (i + 1) * 64 + (j + 1) % 64, (i + 1) * 64 + j], -1).reshape(-1, 4)), lens, "wet", name=name)
            x1, _, _, _ = on.slice(z)
            side = [p(0 if s > 0 else math.pi)]
            for t in (0.4, 0.72, 0.9, 0.985):
                # On top of the fur, all the way round.
                q, n = on.at(side[0][0] + (s * abs(x1) - side[0][0]) * t, z + 0.02)
                n = n * (1, 1, 0)
                side.append(q + n / np.linalg.norm(n) * (out + 0.02))
            self.tube(side, thick * 0.9, color, "gloss", name=name)
        y = on.front(0, z) - out
        g = apart / 2 - r
        self.tube([(-g, y - 0.0, z + 0.04), (0, y - 0.03, z + 0.085), (g, y - 0.0, z + 0.04)], thick, color, "gloss", name=name)

    def bow(self, on, z, color="#ff4f7b", size=1.0, look_="cloth", name="bow"):
        """A bow tie."""
        p, n = on.at(0, z)
        c = p + n * 0.07 * size
        for s in (-1, 1):
            wing = Shape(lambda X, Y, Z: smax(np.abs(Z - 0) - 0.07 - 0.34 * np.clip(X * s, 0, 1), np.sqrt((X * s - 0.17) ** 2 + (Y * 2.0) ** 2) - 0.17, 0.06), (-0.4, -0.12, -0.25), (0.4, 0.12, 0.25))
            self.add(wing.scale(size), color, look_, at=c, name=name)
        self.add(ball((0, -0.02, 0), (0.07 * size, 0.075 * size, 0.08 * size)), look.blend(color, "#000000", 0.15), look_, at=c, name=name)

    def words(self, text, high, color, at=(0, 0, 0), nod=0.0, lean=0.0, look_="clay", deep=0.05, puff=0.05, font=None, spread=1.0, wide=None, under=None):
        """Fat letters, their middle at `at`, looking to the front. For signs, bubbles and badges. They get smaller when
        they would be wider than `wide`. `font` is the path of a .ttf or .otf; a heavy, round one looks best."""
        cu = bpy.data.curves.new("words", "FONT")
        cu.body, cu.align_x, cu.align_y = text, "CENTER", "CENTER"
        if font:
            cu.font = bpy.data.fonts.load(str(font))
        puff = puff * high / 0.6
        # The puff makes every letter wider, so they move apart by as much.
        cu.size, cu.space_character = high / 0.7, spread * (1 + 1.9 * puff / (0.62 * high / 0.7))
        cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.offset, cu.resolution_u = deep, puff, 5, -puff * (0.72 if font else 0.05), 16
        o = bpy.data.objects.new("words", cu)
        bpy.context.scene.collection.objects.link(o)
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(o)
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        co -= (co.max(0) + co.min(0)) / 2
        if wide:
            co[:, :2] *= min(1, wide / (co[:, 0].max() * 2))
        me.vertices.foreach_set("co", co.reshape(-1))
        me.materials.clear()
        me.materials.append(look.material("words", color, look_, bump=0.15))
        o = bpy.data.objects.new("words", me)
        bpy.context.scene.collection.objects.link(o)
        M = np.eye(4)
        M[:3, :3], M[:3, 3] = turning(lean, "y") @ turning(nod, "x") @ turning(90, "x"), at
        o.matrix_world = Matrix((M if under is None else under @ M).tolist())
        r = o.modifiers.new("remesh", "REMESH")
        r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", max(0.006, high * 0.022), True
        s = o.modifiers.new("smooth", "SMOOTH")
        s.factor, s.iterations = 0.5, 10
        o["part"], o["face"], o["eye"], o["hard"] = self.now, "", False, True
        return o

    def sign(self, text, at, size=(1.9, 0.8), color="#ffc42e", ink="#24104f", high=None, nod=-10.0, lean=4.0, thick=0.16, kind="board", font=None, spread=1.0):
        """A sign, or a speech bubble with kind="bubble", with fat letters on it. Its middle is at `at`."""
        s = (board if kind == "board" else bubble)(size, thick)
        M = np.eye(4)
        M[:3, :3], M[:3, 3] = turning(lean, "y") @ turning(nod, "x"), at
        self._put(s, look.material("sign", color, "clay", bump=0.4), name="sign", matrix=M)
        if text:
            c = np.asarray(at, float) + M[:3, :3] @ np.array([0, -thick / 2 - 0.02, 0])
            self.words(text, high or size[1] * 0.56, ink, c, nod, lean, font=font, spread=spread, wide=size[0] * 0.8)

    # ---- the end ---------------------------------------------------------------------------

    def finish(self, eye_of_camera=(0.0, -1.0, 0.17), px=220):
        """Makes the face and grows the fur, now that everything it has to keep away from is there."""
        self.make_face(self.mood)
        bpy.context.view_layer.update()
        look_from = np.asarray(eye_of_camera, float)
        look_from /= np.linalg.norm(look_from)
        if self.taken_apart:
            self.tipped = None
        look_from = look_from if not self.tipped else self.tipped[0].T @ look_from
        if self.film is None or "things" not in self.film:
            self._aims(look_from)
        if self.film is not None:
            self._compare(px)
        for i, j in enumerate(self.furs):
            self._grow(i, j, look_from, px)
        if self.tipped:
            M = np.eye(4)
            M[:3, :3], M[:3, 3] = self.tipped[0], self.where((0, 0, 0))
            for o in bpy.context.scene.objects:
                o.matrix_world = Matrix(M.tolist()) @ o.matrix_world
            bpy.context.view_layer.update()
            self.tips = [self.where(t) for t in self.tips]
        for o in bpy.context.scene.objects:
            if o.type == "MESH":
                co = np.empty(len(o.data.vertices) * 3)
                o.data.vertices.foreach_get("co", co)
                M = np.array(o.matrix_world)
                self.tips.append((co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])[:: 3 if len(co) > 9000 else 1])

    def _compare(self, px):
        """For films: where this picture is not the same as the first one, as boxes in the picture: self.rooms. None is all of it."""
        things, self.whose = {}, {}
        for o in bpy.context.scene.objects:
            if o.type == "MESH" and not (o.get("soft") and not o.get("hard")):
                co = np.empty(len(o.data.vertices) * 3)
                o.data.vertices.foreach_get("co", co)
                M = np.array(o.matrix_world)
                things.setdefault(o.name.split(".")[0], []).append(co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
                self.whose.setdefault(o.name.split(".")[0], []).append(o["part"])
        for i, j in enumerate(self.furs):
            P, N, own = F.scatter_still(j["mesh"], self._thick(j, px)[1], j["seed"])
            rest = self.film.get(("fur", i))
            if rest is not None:
                self._through(things, j, rest)
            if rest is None:
                self.film["fur", i] = dict(P=P, N=N, own=own, shape=j["shape"], limbs={k: dict(v) for k, v in self.limbs.items()}, patches=j["patches"], M=j.get("M"))
                self.hair[i] = P, N, own, P, None, None
            elif j.get("M") is not None and len(P) == len(rest["P"]):
                # A furry hat is one stiff thing: all of its hair goes along with it.
                far, R = np.abs(P - rest["P"]).max(1) > 4e-3, j["M"][:3, :3] @ np.linalg.inv(rest["M"][:3, :3])
                self.hair[i] = P, N, own, rest["P"], np.tile(R, (len(P), 1, 1)), np.zeros(len(P), bool)
                self.other += [self.where(P[far]), self.where(rest["P"][far])]
            else:
                *self.hair[i], new, gone = F.carry(rest, self.limbs, j["shape"], P, N, own)
                self.other += [self.where(new), self.where(gone)]
        if "things" not in self.film:
            self.film["things"], self.film["tipped"] = things, str(self.tipped)
            return
        lens, was = self.film.get("lens"), self.film["things"]
        if lens is None or self.film["tipped"] != str(self.tipped):
            return
        for k in {*things, *was}:
            a, b = (np.concatenate(v.get(k, [np.zeros((0, 3))])) for v in (things, was))
            if a.shape == b.shape and np.abs(a - b).max(initial=0) < 5e-3:
                continue
            # Point by point, whatever their order is: only the ones that have no neighbour in the other picture.
            box = lambda V, by=(0, 0, 0): (np.round(V / 0.012).astype(np.int64) + by + 4096) @ np.array([1 << 26, 1 << 13, 1])
            for v, w in ((a, b), (b, a)):
                self.other.append(self.where(v[~np.isin(box(v), np.concatenate([box(w, (x, y, z)) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1)]))]))
        skins = [[self.where(self.film["fur", i]["P"]) for i in range(len(self.furs)) if ("fur", i) in self.film], [self.where(h[0]) for h in self.hair.values()]]
        self.rooms = lens.rooms(np.concatenate([np.zeros((0, 3)), *self.other]), [np.concatenate(k) for k in skins if k])

    def _through(self, things, j, rest):
        """For films: says so when a limb runs through something that it only passes at rest, like a hand through a mouth."""
        was = rest["limbs"]
        moved = [k for k, v in self.limbs.items() if k in was and (len(v["way"]) != len(was[k]["way"]) or np.abs(v["way"] - was[k]["way"]).max() > 0.01)]
        found = []
        for name, now in things.items() if moved else ():
            for a, b, part in zip(self.film["things"].get(name, []), now, self.whose[name]):
                if len(a) != len(b):
                    continue
                k = slice(None, None, 1 + len(b) // 3000)
                deep = -j["shape"].d(b[k])
                new = (deep > 0.07) & (rest["shape"].d(a[k]) > -0.01)
                if new.sum() < 3:
                    continue
                at = b[k][new][deep[new].argmax()]
                off = {l: float(self.limbs[l]["shape"].d(at[None])[0]) for l in moved}
                who = min(off, key=off.get, default=None)
                # A hat that tilts goes into the head, and what a hand holds may slip a little in it. Both are fine.
                if who and off[who] < 0.5 and self.along.get(part) != who:
                    found.append((deep[new].max(), who, name, at))
        if found:
            deep, who, name, at = max(found, key=lambda f: f[0])
            self.notes.append(f"{who} runs {deep:.2f} into {name} at x {at[0]:.2f}, z {at[2]:.2f}, where they do not touch at rest. Take it further out or towards you, or look at it closely")

    def _thick(self, j, px):
        """How thick the hairs are and how many of them there are. A hair thinner than about a pixel is wasted, and thicker hairs
        need fewer of them for the same cover."""
        thick = max(j["thick"], 0.52 / px) * (1.32 if self.detail < 0.7 else 1)
        return thick, 27 * j["density"] * min(1, self.detail) / (2 * thick * max(j["length"], 0.05))

    def _grow(self, i, j, look_from, px):
        rng = np.random.default_rng(j["seed"])
        thick, dens = self._thick(j, px)
        own = turned = fresh = rest = None
        if self.film is not None:
            # A film: every hair keeps its place, its colour and its way from one picture to the next.
            P, N, own, at, turned, fresh = self.hair[i]
            rest = self.film["fur", i] if fresh is not None else None
        else:
            P, N = F.scatter(j["mesh"], int(F.area_of(j["mesh"]) * dens), rng)
            at = P

        def only(ok):
            nonlocal P, N, at, own, turned, fresh
            P, N, at = P[ok], N[ok], at[ok]
            own, turned, fresh = (None if k is None else k[ok] for k in (own, turned, fresh))

        # What faces away is never seen.
        keep = (N @ look_from > -0.45) & ((P[:, 2] > 0.012) | bool(self.tipped))
        if j["where"]:
            keep &= j["where"](at, N)
        hood = j["shape"].about.get("hood")
        if hood:
            e = ((P[:, 0] - hood["x"]) / hood["rx"]) ** 2 + ((P[:, 2] - hood["z"]) / hood["rz"]) ** 2
            # A hand that he holds in front of the opening is no part of it: it keeps its fur and its colour.
            e = np.where(P[:, 1] < hood["y"] - 0.4, 99.0, e)
            keep &= ~((e < 1.04) & (P[:, 1] < hood["y"] + 0.75))
        if self.rooms is not None:
            # Hair that nobody sees in what is rendered of this picture is not grown.
            keep &= self.film["lens"].near(self.where(P), self.rooms)
        if hood:
            e = e[keep]
        only(keep)
        if not len(P):
            return
        V = j["mesh"].V
        high = max(V[:, 2].max(), 1e-6)

        def colours(Q, patches=j["patches"]):
            root, tip, low = np.tile(look.lin(j["root"]), (len(Q), 1)), np.tile(look.lin(j["tip"]), (len(Q), 1)), 1 - np.clip(Q[:, 2] / high, 0, 1)
            if j["low"]:
                root, tip = F.paint(root, j["low"][0], low), F.paint(tip, j["low"][1], low)
            for p in patches:
                if p.root:
                    w = p.weight(Q)
                    root, tip = F.paint(root, p.root, w), F.paint(tip, p.tip, w)
            return root, tip

        root, tip = colours(at)
        if rest is not None and rest["patches"]:
            # The tip of a tail stays white when the tail moves.
            old = ~fresh
            root[old], tip[old] = colours(at[old], rest["patches"])
            # And a new hair has the colour of its neighbours, not that of the place.
            near = F.nearest(P[old], P[fresh]) if fresh.any() and old.any() else None
            if near is not None:
                root[fresh], tip[fresh] = root[old][near], tip[old][near]
        below = look.lin(j["skin"]) + np.zeros((len(V), 1)) if j["skin"] else colours(V)[0] * 0.72
        j["body"].data.attributes.new("skin", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.hstack([below, np.ones((len(V), 1))]).astype(np.float32).ravel())
        L = np.full(len(P), float(j["length"]))
        for p in j["patches"]:
            if p.length is not None:
                L *= 1 + (p.length - 1) * np.clip(p.weight(at), 0, 1)
        if j["lengths"]:
            L *= j["lengths"](at)
        if hood:
            edge = np.where(P[:, 1] < hood["y"] + 0.6, np.clip((1 + hood["wide"] * 2.2 - e) / 0.32, 0, 1), 0)
            L += 0.4 * j["length"] * edge
            white = edge > (rng.uniform(0.25, 0.75, len(P)) if own is None else 0.25 + 0.5 * F.luck(own, 4))
            root[white], tip[white] = look.lin(hood["trim"]), look.lin(hood["trim"])
        # White things and pale colours stay clean in the shade.
        lum = tip @ (0.2126, 0.7152, 0.0722)
        lift = np.full(len(P), j["lift"]) if j["lift"] is not None else 0.105 * np.clip((lum - 0.3) / 0.7, 0, 1)
        for f in self.faces:
            if f.on is j["shape"]:
                # Shorter round the face, so that the eyes are not lost in it.
                w, hh = f.apart / 2 + 0.36 * f.size, 0.4 * f.size
                d = np.sqrt(((P[:, 0] - f.x) / w) ** 2 + ((P[:, 2] - (f.z + f.mouth_z) / 2) / hh) ** 2)
                L *= np.where(N[:, 1] < 0.2, 0.56 + 0.44 * np.clip((d - 0.75) / 0.7, 0, 1), 1)
        clear = self.bare + ([] if self.taken_apart else self.clear)
        if clear:
            k = np.ones(len(P))
            ok = np.ones(len(P), bool)
            for c, r in clear:
                if np.ndim(r):
                    d, r = np.sqrt((((P - c) / r) ** 2).sum(1)) * min(r), min(r)
                else:
                    d = np.sqrt((((P - c) * (1, 0.6, 1)) ** 2).sum(1))
                ok &= d > r
                k = np.minimum(k, np.clip(0.5 + (d - r) / 0.2, 0.5, 1))
            L, root, tip, lift = (L * k)[ok], root[ok], tip[ok], lift[ok]
            only(ok)
        L *= rng.uniform(0.72, 1.12, len(P)) if own is None else 0.72 + 0.4 * F.luck(own, 5)
        comb = np.asarray(j["comb"], float)
        mess = j["mess"]
        if hood:
            # Tidy along the opening: a tuft that leans to the side there would lie across it.
            e = np.where(P[:, 1] < hood["y"] - 0.4, 99.0, ((P[:, 0] - hood["x"]) / hood["rx"]) ** 2 + ((P[:, 2] - hood["z"]) / hood["rz"]) ** 2)
            mess = mess * np.where((e < 1.5) & (P[:, 1] < hood["y"] + 0.6), 0.45, 1)[:, None]
        D = F.lean(at, N, comb, mess, j["tuft"], j["seed"] + 2, own, turned)
        # In a puppet a hat can come off, so only what is in the same part is in the way.
        hard = [o for o in bpy.context.scene.objects if o.get("hard") and o.type == "MESH" and (not self.taken_apart or (o["part"] == j["part"] and not o["face"]))]
        if hard:
            tree = F.solid(hard)
            L = F.shorten(P, D + comb * 0.25, F.shorten(P, N, L, tree), tree)
            ok = L > 0.17 * j["length"]
            D, L, root, tip, lift = D[ok], L[ok], root[ok], tip[ok], lift[ok]
            only(ok)
        if not len(P):
            return
        o, pts = F.grow(f"{j['name']} fur", P, N, D, L, root, tip, lift, look.wool(through=j["through"]), thick, comb * 0.25, j["curl"], j["seed"] + 2, 8 if j["length"] > 0.3 else 6, own)
        o["part"], o["soft"], o["face"] = j["part"], True, ""
        self.hairs += len(P)
        self.roots.append((j["part"], P[::3]))
        self.tips.append(pts[::4, -1].astype(float))


class _Inside:
    def __init__(self, m, name):
        self.m, self.name = m, name

    def __enter__(self):
        self.was, self.m.now = self.m.now, self.name

    def __exit__(self, *_):
        self.m.now = self.was
