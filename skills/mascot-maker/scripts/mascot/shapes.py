"""Shapes. Everything a mascot is made of starts as a solid that knows how far any point is from it (a signed distance,
less than 0 inside). That is why two of them can melt into each other, and why the front of a body can be measured
instead of guessed.

x goes right, z goes up, the ground is z = 0 and the mascot looks at you, down -y. A body is about 2 wide.

This file only needs numpy.
"""
import math

import numpy as np

rad = math.radians
FAR = 1e6


def smin(a, b, k):
    """The smaller of two distances, rounded off over about `k` where they meet."""
    if k <= 0:
        return np.minimum(a, b)
    return np.minimum(a, b) - np.maximum(k - np.abs(a - b), 0) ** 2 / (4 * k)


def smax(a, b, k):
    return -smin(-a, -b, k)


def turning(deg, axis="z"):
    """A 3x3 turn about x, y or z."""
    c, s = math.cos(rad(deg)), math.sin(rad(deg))
    return np.array(
        {
            "x": [[1, 0, 0], [0, c, -s], [0, s, c]],
            "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]],
            "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]],
        }[axis],
        float,
    )


def aim(up=0.0, across=0.0):
    """A direction counted from his own face, as an arrow of length 1: straight ahead, `up` degrees up, `across` degrees to the
    right of the picture (less than 0 is left). First think of how a person holds the thing, then write that down:

        aim(up=20)                 he is turned (--turn 40) and uses it: a rod, a lamp, a brush, a hose. His toes go ahead too
        aim(up=64, across=16)      he faces us with something long: it goes up, so that we see it
        aim(up=66, across=26)      he faces us with a pencil that waits beside him
        aim(up=14, across=38)      he faces us with a lamp: we see its side and its glass

    Straight at the camera it is a needle, and nobody holds it like that."""
    u, a = rad(up), rad(across)
    return np.array([math.sin(a) * math.cos(u), -math.cos(a) * math.cos(u), math.sin(u)])


def swing(p, joint, up=0.0, ahead=0.0, across=0.0):
    """Where a point of a limb is after the limb has turned about its joint: `up` degrees up (less than 0 is down). An arm that
    hangs comes `ahead` towards you, and one that is out to the side comes `across`, round to the front. For films. Give the
    hand, the elbow and what the hand holds the same joint and the same numbers, and they stay one limb:

        shoulder = (0.74, -0.1, 1.3)
        body = m.limb(body, "arm-right", shoulder, swing((1.4, -0.5, 1.7), shoulder, up=m.act["wave"]), 0.36, 0.29)"""
    p, c = np.asarray(p, float), np.asarray(joint, float)
    side = 1 if p[0] >= c[0] else -1
    return turning(-side * across, "z") @ turning(-side * up, "y") @ turning(-ahead, "x") @ (p - c) + c


class Shape:
    """A solid. `fn(X, Y, Z)` gives distances for arrays of points; `lo` and `hi` are the corners of a box that holds it.

    Make one of your own with Shape(lambda X, Y, Z: ..., lo, hi) when the ready ones below are not enough."""

    def __init__(self, fn, lo, hi, about=None):
        self.fn, self.lo, self.hi = fn, np.asarray(lo, float), np.asarray(hi, float)
        self.about = about or {}  # what a costume knows about its opening (see Mascot.hood)

    def __call__(self, X, Y, Z):
        return self.fn(X, Y, Z)

    # ---- putting them together -------------------------------------------------

    def join(self, *others, soft=0.1):
        """All of them as one. `soft` is how wide the seam melts: 0.05 for ears, 0.1 for arms, 0.3 to 0.5 for a body."""

        def fn(X, Y, Z):
            d = self.fn(X, Y, Z)
            for o in others:
                d = smin(d, o.fn(X, Y, Z), soft)
            return d

        lo = np.min([self.lo, *(o.lo for o in others)], 0) - soft / 4
        hi = np.max([self.hi, *(o.hi for o in others)], 0) + soft / 4
        return Shape(fn, lo, hi, self.about)

    def cut(self, other, soft=0.04):
        """This without the other."""
        return Shape(lambda X, Y, Z: smax(self.fn(X, Y, Z), -other.fn(X, Y, Z), soft), self.lo, self.hi, self.about)

    def keep(self, other, soft=0.04):
        """Only what is in both."""
        lo, hi = np.maximum(self.lo, other.lo), np.minimum(self.hi, other.hi)
        return Shape(lambda X, Y, Z: smax(self.fn(X, Y, Z), other.fn(X, Y, Z), soft), lo, hi, self.about)

    def grow(self, by):
        """Thicker all round (or thinner). `body.grow(0.1)` is a suit for `body`."""
        return Shape(lambda X, Y, Z: self.fn(X, Y, Z) - by, self.lo - by, self.hi + by, self.about)

    def hollow(self, thick):
        """Only its skin, `thick` inwards."""
        return Shape(lambda X, Y, Z: smax(self.fn(X, Y, Z), -(self.fn(X, Y, Z) + thick), thick * 0.3), self.lo, self.hi, self.about)

    def flat(self, z=0.0, soft=0.1):
        """Stands flat on the ground."""
        return self.keep(above(z), soft)

    def shaped(self, fn, more=0.0):
        """The same, changed point by point: `fn(d, X, Y, Z)` gets the distance `d` that it has there and gives the new one.
        For ribs, waves, a hem: body.shaped(lambda d, X, Y, Z: d - 0.03 * np.cos(np.arctan2(X, -Y) * 18), 0.03). `more` is by
        how much it can get bigger."""
        was = self.fn
        return Shape(lambda X, Y, Z: fn(was(X, Y, Z), X, Y, Z), self.lo - more, self.hi + more, self.about)

    def both(self):
        """This and its mirror image, for ears, arms and feet."""
        m = np.maximum(np.abs(self.lo[0]), np.abs(self.hi[0]))
        lo, hi = self.lo.copy(), self.hi.copy()
        lo[0], hi[0] = -m, m
        return Shape(lambda X, Y, Z: np.minimum(self.fn(X, Y, Z), self.fn(-X, Y, Z)), lo, hi, self.about)

    # ---- moving them -----------------------------------------------------------

    def move(self, x=0.0, y=0.0, z=0.0):
        d = np.array([x, y, z], float)
        return Shape(lambda X, Y, Z: self.fn(X - x, Y - y, Z - z), self.lo + d, self.hi + d, self.about)

    def turn(self, deg, axis="y", about=(0, 0, 0)):
        """Turned round a point: about "y" it leans to a side (positive to the right), about "x" it nods, about "z" it spins."""
        R, c = turning(deg, axis), np.asarray(about, float)

        def fn(X, Y, Z):
            x, y, z = X - c[0], Y - c[1], Z - c[2]
            return self.fn(*(R[0, i] * x + R[1, i] * y + R[2, i] * z + c[i] for i in range(3)))

        box = np.array([[(self.lo, self.hi)[i][0], (self.lo, self.hi)[j][1], (self.lo, self.hi)[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)])
        box = (np.clip(box, -FAR, FAR) - c) @ R.T + c
        return Shape(fn, box.min(0), box.max(0), self.about)

    def scale(self, k, about=(0, 0, 0)):
        c = np.asarray(about, float)
        fn = lambda X, Y, Z: self.fn((X - c[0]) / k + c[0], (Y - c[1]) / k + c[1], (Z - c[2]) / k + c[2]) * k
        return Shape(fn, (self.lo - c) * k + c, (self.hi - c) * k + c, self.about)

    # ---- measuring them --------------------------------------------------------

    def d(self, P):
        """Distances for points in an n x 3 array."""
        P = np.asarray(P, float).reshape(-1, 3)
        return np.broadcast_to(self.fn(P[:, 0], P[:, 1], P[:, 2]), (len(P),))

    def normal(self, P, eps=0.004):
        P = np.asarray(P, float).reshape(-1, 3)
        # All six in one go: what a shape is made of takes longer than the points.
        e = np.concatenate([np.eye(3), -np.eye(3)]) * eps
        d = self.d((P[None] + e[:, None]).reshape(-1, 3)).reshape(6, -1)
        g = (d[:3] - d[3:]).T
        return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-12)

    def _first(self, start, way, reach):
        """How far along `way` from `start` the surface is, or None."""
        start, way = np.asarray(start, float), np.asarray(way, float)
        t = np.linspace(0, reach, 400)
        d = self.d(start + t[:, None] * way)
        hit = np.where(d < 0)[0]
        if not len(hit):
            return None
        i = hit[0]
        if i == 0:
            return 0.0
        a, b = t[i - 1], t[i]
        for _ in range(2):
            u = np.linspace(a, b, 65)
            k = max(1, int(np.argmax(self.d(start + u[:, None] * way) < 0)))
            a, b = u[k - 1], u[k]
        return b

    def front(self, x, z):
        """The y of its front at x and z: where to put an eye, a button, a pocket."""
        y0, y1 = max(self.lo[1], -FAR) - 0.05, min(self.hi[1], FAR) + 0.05
        t = self._first((x, y0, z), (0, 1, 0), y1 - y0)
        if t is None:
            raise ValueError(f"nothing of the shape is at x={x:.2f}, z={z:.2f}; it goes from {np.round(self.lo, 2)} to {np.round(self.hi, 2)}")
        return y0 + t

    def at(self, x, z):
        """The point on its front at x and z, and which way the surface faces there."""
        p = np.array([x, self.front(x, z), z])
        return p, self.normal(p)[0]

    def top(self, x=0.0, y=0.0):
        """The z of its top over x and y."""
        t = self._first((x, y, self.hi[2] + 0.05), (0, 0, -1), self.hi[2] - self.lo[2] + 0.1)
        if t is None:
            raise ValueError(f"nothing of the shape is over x={x:.2f}, y={y:.2f}")
        return self.hi[2] + 0.05 - t

    def slice(self, z):
        """The box round it at the height z: (x0, x1, y0, y1)."""
        x, y = np.linspace(self.lo[0], self.hi[0], 160), np.linspace(self.lo[1], self.hi[1], 160)
        X, Y = np.meshgrid(x, y, indexing="ij")
        inside = self.fn(X, Y, np.full_like(X, z)) < 0
        if not inside.any():
            raise ValueError(f"nothing of the shape is at the height {z:.2f}")
        xs, ys = np.where(inside.any(1))[0], np.where(inside.any(0))[0]
        return x[xs[0]], x[xs[-1]], y[ys[0]], y[ys[-1]]

    def around(self, z, out=0.0, lean=0.0, nod=0.0, n=72):
        """The way round it at the height z, `out` off its surface: for a band, a scarf, a belt. `lean` (degrees) drops it
        to the right, `nod` to the front."""
        x0, x1, y0, y1 = self.slice(z)
        c = np.array([(x0 + x1) / 2, (y0 + y1) / 2, z])
        R = turning(lean, "y") @ turning(nod, "x")
        pts = []
        for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]:
            way = R @ np.array([math.sin(a), -math.cos(a), 0.0])
            t = self._first(c + way * 6, -way, 6)
            pts.append(c + way * (6 - (t if t is not None else 6) + out))
        return np.array(pts)

    # ---- the mesh --------------------------------------------------------------

    def step(self):
        """A fine enough grid for its size."""
        return float(np.clip((self.hi - self.lo).max() / 88, 0.0045, 0.034))

    def mesh(self, step=None, still=False):
        """`still` is for films: the grid lies fast in the world, so what does not move has the same points in every picture."""
        step = step or self.step()
        if (np.abs(np.concatenate([self.lo, self.hi])) >= FAR).any():
            raise ValueError("a shape without an end has no mesh: use it in keep() or cut()")
        V, F, own = net(self.fn, self.lo, self.hi, step, still)
        # The net is close; these steps put every point exactly on the surface, so few of them are enough.
        for _ in range(3):
            g = np.stack([self.d(V + e) - self.d(V - e) for e in np.eye(3) * step * 0.25], 1) / (step * 0.5)
            go = self.d(V)[:, None] * g / np.maximum((g * g).sum(1, keepdims=True), 0.04)
            far = np.linalg.norm(go, axis=1, keepdims=True)
            V = V - go * np.minimum(1, step * 0.6 / np.maximum(far, 1e-9))
        return Mesh(V, F, self.normal(V, step * 0.35), own)


class Mesh:
    """Points, faces and (perhaps) normals."""

    def __init__(self, V, F, N=None, own=None):
        self.V, self.F, self.N, self.own = np.asarray(V, float), F, N, own

    def moved(self, M):
        M = np.asarray(M, float)
        N = None if self.N is None else self.N @ np.linalg.inv(M[:3, :3])
        if N is not None:
            N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
        return Mesh(self.V @ M[:3, :3].T + M[:3, 3], self.F, N, self.own)


def net(fn, lo, hi, step, still=False):
    """Surface nets: one point in every cell of a grid that the surface goes through, joined up in fours. The third thing it
    gives is a number for every four that only depends on where they are in the world."""
    if still:
        first = [int(np.floor(a / step)) - 2 for a in lo]
        ax = [(np.arange(i, int(np.ceil(b / step)) + 3) * step).astype(np.float32) for i, b in zip(first, hi)]
    else:
        first = [0, 0, 0]
        ax = [np.arange(a - 1.7 * step, b + 2.7 * step, step, dtype=np.float32) for a, b in zip(lo, hi)]
    d = np.array(fn(*np.meshgrid(*ax, indexing="ij")), np.float32)
    # A flat side can lie exactly in the grid. Rounding would then put it inside here and outside there, and the net goes to pieces.
    d[np.abs(d) < 2e-5] = 2e-5
    n = np.array(d.shape)
    cells = n - 1
    inside = d < 0
    who, where, quads, own = [], [], [], []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        s0, s1 = [slice(None)] * 3, [slice(None)] * 3
        s0[a], s1[a] = slice(None, -1), slice(1, None)
        s0, s1 = tuple(s0), tuple(s1)
        e = np.argwhere(inside[s0] != inside[s1])
        # Away from the edge of the box there are four cells round every edge.
        e = e[(e[:, b] > 0) & (e[:, c] > 0) & (e[:, b] < cells[b]) & (e[:, c] < cells[c])]
        far = e.copy()
        far[:, a] += 1
        d0, d1 = d[tuple(e.T)], d[tuple(far.T)]
        p = e.astype(np.float64)
        p[:, a] += d0 / (d0 - d1)
        ring = []
        for db, dc in ((0, 0), (-1, 0), (-1, -1), (0, -1)):
            k = e.copy()
            k[:, b] += db
            k[:, c] += dc
            k = np.ravel_multi_index(tuple(k.T), tuple(cells))
            ring.append(k)
            who.append(k)
            where.append(p)
        ring = np.stack(ring, 1)
        flip = d0 > 0
        ring[flip] = ring[flip][:, ::-1]
        quads.append(ring)
        own.append(((e + first + 4096) @ np.array([1 << 30, 1 << 15, 1 << 1])).astype(np.uint64) * np.uint64(3) + np.uint64(a))
    who, where, quads = np.concatenate(who), np.concatenate(where), np.concatenate(quads)
    if not len(who):
        raise ValueError(f"there is nothing in the box from {np.round(lo, 2)} to {np.round(hi, 2)}")
    ids, back = np.unique(who, return_inverse=True)
    many = np.bincount(back)
    V = np.stack([np.bincount(back, where[:, i]) / many for i in range(3)], 1) * step + [x[0] for x in ax]
    return V, np.searchsorted(ids, quads), np.concatenate(own)


# ---- the ready ones ------------------------------------------------------------


def ball(c=(0, 0, 0), r=1.0):
    """A ball, or an egg when `r` is (x, y, z)."""
    c = np.asarray(c, float)
    if np.ndim(r) == 0:
        fn = lambda X, Y, Z: np.sqrt((X - c[0]) ** 2 + (Y - c[1]) ** 2 + (Z - c[2]) ** 2) - r
        return Shape(fn, c - r, c + r)
    r = np.asarray(r, float)

    def fn(X, Y, Z):
        x, y, z = (X - c[0]) / r[0], (Y - c[1]) / r[1], (Z - c[2]) / r[2]
        k0 = np.sqrt(x * x + y * y + z * z)
        k1 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2) + 1e-6
        return k0 * (k0 - 1) / k1

    return Shape(fn, c - r, c + r)


def limb(a, b, ra, rb=None):
    """A sausage from a to b, `ra` thick at a and `rb` at b: arms, legs, ears, tails, fingers."""
    a, b, rb = np.asarray(a, float), np.asarray(b, float), ra if rb is None else rb
    d = b - a

    def fn(X, Y, Z):
        t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / (d @ d), 0, 1)
        return np.sqrt((X - a[0] - d[0] * t) ** 2 + (Y - a[1] - d[1] * t) ** 2 + (Z - a[2] - d[2] * t) ** 2) - (ra + (rb - ra) * t)

    r = max(ra, rb)
    return Shape(fn, np.minimum(a, b) - r, np.maximum(a, b) + r)


def cord(pts, r):
    """A sausage along several points, `r` thick at each of them (or everywhere): tentacles, fingers, curled tails."""
    p = np.asarray(pts, float)
    r = np.full(len(p), float(r)) if np.ndim(r) == 0 else np.asarray(r, float)

    def fn(X, Y, Z):
        out = None
        for a, b, u, v in zip(p, p[1:], r, r[1:]):
            d = b - a
            x, y, z = X - a[0], Y - a[1], Z - a[2]
            t = np.clip((x * d[0] + y * d[1] + z * d[2]) / (d @ d), 0, 1)
            k = np.sqrt((x - d[0] * t) ** 2 + (y - d[1] * t) ** 2 + (z - d[2] * t) ** 2) - (u + (v - u) * t)
            out = k if out is None else np.minimum(out, k)
        return out

    return Shape(fn, (p - r[:, None]).min(0), (p + r[:, None]).max(0))


def box(c, size, round=0.08):
    """A box with soft edges; `size` is its whole width, depth and height."""
    c, h = np.asarray(c, float), np.asarray(size, float) / 2
    round = min(round, *(h * 0.999))

    def fn(X, Y, Z):
        q = [np.abs(P - c[i]) - h[i] + round for i, P in enumerate((X, Y, Z))]
        out = np.sqrt(sum(np.maximum(k, 0) ** 2 for k in q))
        return out + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - round

    return Shape(fn, c - h, c + h)


def disc(c, r, thick, round=None, axis="z"):
    """A coin: `r` wide from its middle, `thick` along `axis`. `r` may be (across, deep) for an oval one."""
    c, i = np.asarray(c, float), "xyz".index(axis)
    r = (r, r) if np.ndim(r) == 0 else r
    j, k = [n for n in range(3) if n != i]
    m = min(r)
    round = thick * 0.45 if round is None else min(round, thick * 0.499)

    def fn(X, Y, Z):
        P = (X - c[0], Y - c[1], Z - c[2])
        a = (np.sqrt((P[j] / r[0]) ** 2 + (P[k] / r[1]) ** 2) - 1) * m + round
        b = np.abs(P[i]) - thick / 2 + round
        return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - round

    h = np.zeros(3)
    h[i], h[j], h[k] = thick / 2, r[0], r[1]
    return Shape(fn, c - h, c + h)


def ring(c, r, thick, axis="z"):
    """A doughnut: `r` from its middle to the middle of its rim, which is `thick` from side to side."""
    c, i, t = np.asarray(c, float), "xyz".index(axis), thick / 2
    j, k = [n for n in range(3) if n != i]

    def fn(X, Y, Z):
        P = (X - c[0], Y - c[1], Z - c[2])
        return np.sqrt((np.sqrt(P[j] ** 2 + P[k] ** 2) - r) ** 2 + P[i] ** 2) - t

    h = np.zeros(3)
    h[i], h[j], h[k] = t, r + t, r + t
    return Shape(fn, c - h, c + h)


def leaf(a, b, wide, thick=0.07, bend=0.0, face=(0, -1, 0), fat=0.45, point=0.3):
    """A leaf, a petal, a feather or a flat ear, from its stem `a` to its tip `b`. `bend` curls the tip away from the
    side that `face` looks to, `fat` is how far along it is widest, `point` how sharp its tip is (0 to 1)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    u = (b - a) / L
    n = np.asarray(face, float) - u * (np.asarray(face, float) @ u)
    n /= np.linalg.norm(n)
    v = np.cross(u, n)
    p = math.log(0.5) / math.log(fat)

    def fn(X, Y, Z):
        q = (X - a[0], Y - a[1], Z - a[2])
        along, across, up = (sum(q[i] * w[i] for i in range(3)) for w in (u, v, n))
        t = np.clip(along / L, 1e-4, 1 - 1e-4)
        up = up + bend * L * t * t
        k = np.sin(math.pi * t**p) ** (0.52 + 0.6 * point * t)
        w, h = wide / 2 * k + 2e-3, thick / 2 * k**0.5 + 2e-3
        k0 = np.sqrt((across / w) ** 2 + (up / h) ** 2)
        k1 = np.sqrt((across / w**2) ** 2 + (up / h**2) ** 2) + 1e-6
        return smax(k0 * (k0 - 1) / k1, np.abs(along - L / 2) - L / 2, 0.02)

    r = wide / 2 + thick + abs(bend) * L
    return Shape(fn, np.minimum(a, b) - r, np.maximum(a, b) + r)


def leaf_on(body, x, z, long, wide, lean=0.0, thick=0.08, lift=0.05, point=0.8, fat=0.5):
    """A leaf or a petal that lies on the front of `body`: from the point at x and z it goes down along the surface, `lean`
    degrees to the right, `lift` above it."""
    p, n = body.at(x, z)
    way = np.array([math.sin(rad(lean)), 0.0, -math.cos(rad(lean))])
    way -= n * (way @ n)
    way /= np.linalg.norm(way)
    a = p + n * lift
    b = a + way * long
    # Straight on it would leave the surface, so it curls by as much.
    bend = max(0.0, float(body.d(b)[0]) - lift) / long
    return leaf(a, b, wide, thick, bend, n, fat, point)


def plate(high, edge, thick, lo, hi):
    """A bent sheet: `high(X, Y)` is how high it lies and `edge(X, Y)` is less than 0 where it is. For brims and visors."""

    def fn(X, Y, Z):
        h, e = high(X, Y), 0.01
        slope = np.sqrt(1 + ((high(X + e, Y) - h) / e) ** 2 + ((high(X, Y + e) - h) / e) ** 2)
        return smax(np.abs(Z - h) / slope - thick / 2, edge(X, Y), thick * 0.6)

    return Shape(fn, lo, hi)


def above(z):
    """All there is over z, to keep() or cut()."""
    return Shape(lambda X, Y, Z: z - Z, (-FAR, -FAR, z), (FAR, FAR, FAR))


def below(z):
    return Shape(lambda X, Y, Z: Z - z, (-FAR, -FAR, -FAR), (FAR, FAR, z))


def ahead(y):
    """All there is in front of y (towards you)."""
    return Shape(lambda X, Y, Z: Y - y, (-FAR, -FAR, -FAR), (FAR, y, FAR))


def within(x):
    """What is less than x from the middle, left and right."""
    return Shape(lambda X, Y, Z: np.abs(X) - x, (-x, -FAR, -FAR), (x, FAR, FAR))


def on_skin(body, edge, out, box, sink=0.05, soft=None):
    """Something flat that lies on the front of `body` and follows it, `out` thick: a patch, a pocket, a badge.
    `edge(X, Z)` is less than 0 where it is; `box` is (x0, x1, z0, z1). `out` can be a function of x and z as well."""
    high = out if callable(out) else lambda X, Z: out
    out = float(np.max(out(np.linspace(box[0], box[1], 40)[:, None], np.linspace(box[2], box[3], 40)[None]))) if callable(out) else out
    x0, x1, z0, z1 = box
    xs, zs = np.linspace(x0, x1, 7), np.linspace(z0, z1, 7)
    ys = []
    for x in xs:
        for z in zs:
            try:
                ys.append(body.front(x, z))
            except ValueError:
                pass
    soft = out * 0.5 if soft is None else soft

    def fn(X, Y, Z):
        d = body.fn(X, Y, Z)
        return smax(smax(d - high(X, Z), edge(X, Z), soft), -(d + sink), 0.01)

    return Shape(fn, (x0, min(ys) - out - 0.02, z0), (x1, max(ys) + sink + 0.02, z1))


# ---- flat shapes, for slab() ---------------------------------------------------


def slab(edge, thick, box, round=None, puff=0.0):
    """A flat shape that stands up and looks at you, as if it was cut out of a board: hearts, stars, arrows, ticks, screens.
    `edge(X, Z)` is less than 0 where it is, `box` is (x0, x1, z0, z1) round it. `puff` makes it fat in the middle, like a
    cushion, over that far from its edge."""
    t, (x0, x1, z0, z1) = thick / 2, box
    e = min(t * 0.7 if round is None else round, t * 0.98)

    def fn(X, Y, Z):
        d = edge(X, Z)
        h = t if not puff else t * (0.3 + 0.7 * np.sqrt(1 - (1 - np.clip(-d / puff, 0, 1)) ** 2))
        k = np.minimum(e, h * 0.98)
        a, b = d + k, np.abs(Y) - h + k
        return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - k

    return Shape(fn, (x0, -t, z0), (x1, t, z1))


def corners(pts, round=0.03):
    """The edge of a shape with straight sides, for slab() and on_skin(): its corners as (x, z), one after the other."""
    P = np.asarray(pts, float)

    def edge(X, Z):
        d, s = np.full(np.broadcast(X, Z).shape, 1e9), np.ones(np.broadcast(X, Z).shape)
        for (ax, az), (bx, bz) in zip(P, np.roll(P, 1, 0)):
            ex, ez, wx, wz = bx - ax, bz - az, X - ax, Z - az
            t = np.clip((wx * ex + wz * ez) / (ex * ex + ez * ez), 0, 1)
            d = np.minimum(d, (wx - ex * t) ** 2 + (wz - ez * t) ** 2)
            c = np.stack([Z >= az, Z < bz, ex * wz > ez * wx])
            s = np.where(c.all(0) | ~c.any(0), -s, s)
        return s * np.sqrt(d) - round

    return edge


def star_edge(r=0.5, inner=0.55, points=5, c=(0, 0), round=0.05, turn=0.0):
    """The edge of a star with soft points."""
    a = [math.pi * k / points + rad(turn) for k in range(2 * points)]
    return corners([(c[0] + (r if k % 2 == 0 else r * inner) * math.sin(t), c[1] + (r if k % 2 == 0 else r * inner) * math.cos(t)) for k, t in enumerate(a)], round)


def heart_edge(r=0.5, c=(0, 0), round=0.05):
    """The edge of a heart that is 2 r wide."""
    k = 2 * (r - round) / 1.207

    def edge(X, Z):
        x, z = np.abs(X - c[0]) / k, (Z - c[1]) / k + 0.55
        lobe = np.sqrt((x - 0.25) ** 2 + (z - 0.75) ** 2) - math.sqrt(2) / 4
        t = 0.5 * np.maximum(x + z, 0)
        low = np.sqrt(np.minimum(x**2 + (z - 1) ** 2, (x - t) ** 2 + (z - t) ** 2)) * np.sign(x - z)
        return np.where(x + z > 1, lobe, low) * k - round

    return edge


def round_edge(w, h, r=0.1, c=(0, 0)):
    """The edge of a card with round corners, w wide and h high."""
    r = min(r, w / 2, h / 2)

    def edge(X, Z):
        a, b = np.abs(X - c[0]) - w / 2 + r, np.abs(Z - c[1]) - h / 2 + r
        return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - r

    return edge


def sheet(a, b, c, thick=0.04):
    """A stiff triangle between three points: paper planes, flags, sails, folded things."""
    a, b, c = (np.asarray(k, float) for k in (a, b, c))
    ab, bc, ca = b - a, c - b, a - c
    n = np.cross(ab, a - c)

    def fn(X, Y, Z):
        p = [np.stack(np.broadcast_arrays(X - q[0], Y - q[1], Z - q[2]), -1) for q in (a, b, c)]
        inside = sum(np.sign((p[i] @ np.cross(e, n))) for i, e in enumerate((ab, bc, ca))) < 2
        side = np.min([((e * np.clip((p[i] @ e) / (e @ e), 0, 1)[..., None] - p[i]) ** 2).sum(-1) for i, e in enumerate((ab, bc, ca))], 0)
        return np.sqrt(np.where(inside, side, (p[0] @ n) ** 2 / (n @ n))) - thick / 2

    P = np.stack([a, b, c])
    return Shape(fn, P.min(0) - thick / 2, P.max(0) + thick / 2)


# ---- lines and turned things ----------------------------------------------------


def curve(pts, n=None, closed=False):
    """A smooth line through the points."""
    p = np.asarray(pts, float)
    if len(p) < 3:
        n = n or 12
        return p[0] + np.linspace(0, 1, n)[:, None] * (p[-1] - p[0])
    m = len(p) if closed else len(p) - 1
    n = n or max(24, 8 * m)
    q = np.vstack([p[-1], p, p[0], p[1]]) if closed else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    t = np.linspace(0, m, n, endpoint=not closed)
    i = np.minimum(t.astype(int), m - 1)
    f = (t - i)[:, None]
    a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f**2 + (3 * b - a - 3 * c + d) * f**3)


def tube(pts, r, closed=False, taper=None, sides=20, smooth=True, n=None):
    """A line with a thickness, round at its ends: smiles, whiskers, bands, cords. `r` is its radius, `taper(u)` scales
    it on the way from 0 to 1."""
    p = curve(pts, n, closed) if smooth else np.asarray(pts, float)
    m = len(p)
    d = np.roll(p, -1, 0) - np.roll(p, 1, 0) if closed else np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-12
    # Carry one side vector along, so that it does not twist.
    s = np.empty_like(p)
    k = np.eye(3)[np.argmin(np.abs(d[0]))]
    s[0] = k - d[0] * (k @ d[0])
    for i in range(1, m):
        s[i] = s[i - 1] - d[i] * (s[i - 1] @ d[i])
        s[i] /= np.linalg.norm(s[i]) + 1e-12
    s[0] /= np.linalg.norm(s[0]) + 1e-12
    R = np.full(m, float(r)) * (1 if taper is None else np.array([taper(u) for u in np.linspace(0, 1, m)]))
    rings, axis, side = [], [], []
    if closed:
        end = s[-1] - d[0] * (s[-1] @ d[0])
        twist = math.atan2(np.cross(end, s[0]) @ d[0], end @ s[0])
        for i in range(m):
            rings.append((p[i], R[i]))
            axis.append(d[i])
            a = twist * i / m
            side.append(s[i] * math.cos(a) + np.cross(d[i], s[i]) * math.sin(a))
    else:
        caps = np.linspace(math.pi / 2, 0, 7)[:-1]
        for a in caps:
            rings.append((p[0] - d[0] * R[0] * math.sin(a), max(R[0] * math.cos(a), 1e-4)))
            axis.append(d[0]), side.append(s[0])
        for i in range(m):
            rings.append((p[i], R[i]))
            axis.append(d[i]), side.append(s[i])
        for a in caps[::-1]:
            rings.append((p[-1] + d[-1] * R[-1] * math.sin(a), max(R[-1] * math.cos(a), 1e-4)))
            axis.append(d[-1]), side.append(s[-1])
    c, w = np.array([x[0] for x in rings]), np.array([x[1] for x in rings])
    axis, side = np.array(axis), np.array(side)
    a = np.linspace(0, 2 * math.pi, sides, endpoint=False)
    out = side[:, None] * np.cos(a)[None, :, None] + np.cross(axis, side)[:, None] * np.sin(a)[None, :, None]
    V = (c[:, None] + out * w[:, None, None]).reshape(-1, 3)
    return Mesh(V, _wrap(len(c), sides, closed))


def lathe(profile, seg=128):
    """Turns a line of (radius, z) points round the z axis: cups, pots, bells."""
    p = np.asarray(profile, float)
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    V = np.stack([p[:, None, 0] * np.sin(a), -p[:, None, 0] * np.cos(a), np.repeat(p[:, None, 1], seg, 1)], -1).reshape(-1, 3)
    return Mesh(V, _wrap(len(p), seg, False))


def _wrap(rows, sides, closed):
    i, j = np.meshgrid(np.arange(rows if closed else rows - 1), np.arange(sides), indexing="ij")
    k, l = (i + 1) % rows, (j + 1) % sides
    return np.stack([i * sides + j, i * sides + l, k * sides + l, k * sides + j], -1).reshape(-1, 4)


# ---- plush limbs ----------------------------------------------------------------


def foot(x, y=-0.22, size=(0.4, 0.54, 0.28)):
    """A soft foot on the ground, its toes to the front."""
    return ball((x, y, size[2] * 0.72), size).flat(0, 0.09)


def paw(at, way, side=1, size=1.0, turn=0.0, fingers=3):
    """A plush hand at the end of an arm: a palm, round fingers and a thumb. `way` is where the fingers point, `side` is 1
    for the hand on the right of the picture and -1 for the other, `turn` rolls the palm."""
    way = np.asarray(way, float)
    way = way / np.linalg.norm(way)
    k = np.array([0.0, -1.0, 0.0]) if abs(way[1]) < 0.9 else np.array([0.0, 0.0, 1.0])
    back = k - way * (k @ way)
    back /= np.linalg.norm(back)
    across = np.cross(back, way)
    c, s = math.cos(rad(turn)), math.sin(rad(turn))
    across, back = across * c + back * s, back * c - across * s
    at = np.asarray(at, float)
    B = np.stack([across * side, -back, way], 1) * size
    p = lambda x, y, z: at + B @ np.array([x, y, z])
    palm = limb(p(0, 0, -0.03), p(0, 0, 0.07), 0.205 * size, 0.2 * size)
    spread = {2: (-0.1, 0.1), 3: (-0.135, 0.0, 0.135), 4: (-0.17, -0.057, 0.057, 0.17)}[fingers]
    r = {2: 0.125, 3: 0.1, 4: 0.082}[fingers] * size
    tips = [limb(p(f, 0, 0.1), p(f * 1.16, -0.01, 0.245 - abs(f) * 0.32), r, r * 0.94) for f in spread]
    thumb = limb(p(-0.13, -0.03, -0.03), p(-0.285, -0.05, 0.07), 0.09 * size, 0.083 * size)
    return palm.join(*tips, soft=0.05 * size).join(thumb, soft=0.06 * size)


def fist(at, side=1, size=1.0):
    """The closed hand of a plush arm without fingers: a round end with a small thumb. Join it to the body before the fur, at
    the point where the limb ends, and lead the thing that it holds right through it: body.join(fist(hand), soft=0.12).
    `side` is 1 for the hand on the right of the picture and -1 for the other."""
    c = np.asarray(at, float)
    k = float(size)
    b = c + np.array([-0.2 * side, -0.08, 0.06]) * k
    thumb = ball(b, (0.085 * k, 0.095 * k, 0.13 * k)).turn(-20 * side, "y", tuple(b))
    return ball(c, (0.255 * k, 0.215 * k, 0.23 * k)).join(thumb, soft=0.05 * k)
