"""Fur: where every hair starts, what colour it is, how long it may be, and which way it goes. All of it is numpy, so a
quarter of a million hairs take a few seconds; Cycles then draws them as real curves."""
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

from .look import lin


class Patch:
    """Another colour, and perhaps another length, on a part of the fur: a belly, cheeks, the inside of an ear, spots.

    It is an egg round `at` with the half sizes `size`; a point on the surface and a generous depth work best. `edge` is
    how soft its border is (0.05 crisp, 0.6 a blush), `much` how strong it is, `length` what the length is multiplied by."""

    def __init__(self, at, size, root=None, tip=None, edge=0.25, much=1.0, length=None):
        self.at, self.size, self.edge, self.much, self.length = np.asarray(at, float), np.asarray(size, float), edge, much, length
        self.root, self.tip = root or tip, tip or root

    def weight(self, P):
        e = np.sqrt((((P - self.at) / self.size) ** 2).sum(1))
        return np.clip((1 + self.edge / 2 - e) / self.edge, 0, 1) * self.much


def cheeks(body, x, z, size=(0.17, 0.11), root="#ff7f8f", tip="#ffbcc0", much=0.62):
    """A blush under both eyes."""
    y = body.front(x, z)
    return [Patch((s * x, y, z), (size[0], 0.4, size[1]), root, tip, edge=0.9, much=much) for s in (-1, 1)]


def solid(objs):
    """Everything hard as one tree, to send rays at."""
    dg = bpy.context.evaluated_depsgraph_get()
    V, F, n = [], [], 0
    for o in objs:
        ev = o.evaluated_get(dg)
        me, m = ev.to_mesh(), np.array(ev.matrix_world)
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        V.append(co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])
        F += [tuple(n + i for i in p.vertices) for p in me.polygons]
        n += len(me.vertices)
        ev.to_mesh_clear()
    return (BVHTree.FromPolygons(np.concatenate(V).tolist(), F), np.concatenate(V)) if V else None


def scatter(mesh, count, rng):
    """`count` points spread evenly over a mesh of quads, and which way the surface faces at each."""
    V, F, N = mesh.V, mesh.F, mesh.N
    T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
    t = rng.choice(len(T), count, p=area / area.sum())
    u, v = rng.random((2, count))
    flip = u + v > 1
    u[flip], v[flip] = 1 - u[flip], 1 - v[flip]
    w = np.stack([1 - u - v, u, v], 1)[:, :, None]
    P, n = (V[T[t]] * w).sum(1), (N[T[t]] * w).sum(1)
    return P, n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)


U = np.uint64


def _mix(x):
    x = (x ^ (x >> U(30))) * U(0xBF58476D1CE4E5B9)
    x = (x ^ (x >> U(27))) * U(0x94D049BB133111EB)
    return x ^ (x >> U(31))


def luck(own, what):
    """A number between 0 and 1 for every hair. It belongs to the hair and not to its place in a list, so it is the same in
    every picture of a film, whatever else comes and goes."""
    return (_mix(own + U((what + 1) * 0x9E3779B97F4A7C15 % 2**64)) >> U(11)).astype(float) * 2.0**-53


def luck3(own, what):
    """Three of them for every hair, spread like a bell round 0."""
    a, b, c, d = (luck(own, what + i) for i in range(4))
    r, q = np.sqrt(-2 * np.log(a + 1e-12)), np.sqrt(-2 * np.log(b + 1e-12))
    return np.stack([r * np.cos(6.283185 * c), r * np.sin(6.283185 * c), q * np.cos(6.283185 * d)], 1)


def scatter_still(mesh, dens, seed):
    """scatter() for films: where a hair starts only depends on the skin right there. Fur that is scattered anew for every
    picture boils, also where nothing moves. Gives the points, the normals and a number of its own for every hair."""
    V, F, N = mesh.V, mesh.F, mesh.N
    a, b, c, d = (V[F[:, i]] for i in range(4))
    one, two = (np.linalg.norm(np.cross(p - a, q - a), axis=1) / 2 for p, q in ((b, c), (c, d)))
    key = _mix(mesh.own * U(0x9E3779B97F4A7C15) + U(seed))
    n = np.floor((one + two) * dens + luck(key, 0)).astype(int)
    q = np.repeat(np.arange(len(F)), n)
    own = _mix(key[q] + (np.arange(len(q)) - np.repeat(np.cumsum(n) - n, n)).astype(np.uint64) * U(0xD6E8FEB86659FD93))
    first = luck(own, 1) * (one + two)[q] < one[q]
    T = np.where(first[:, None], F[q][:, [0, 1, 2]], F[q][:, [0, 2, 3]])
    u, v = luck(own, 2), luck(own, 3)
    flip = u + v > 1
    u[flip], v[flip] = 1 - u[flip], 1 - v[flip]
    w = np.stack([1 - u - v, u, v], 1)[:, :, None]
    P, n = (V[T] * w).sum(1), (N[T] * w).sum(1)
    return P, n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9), own


def _onto(u, v):
    """The turn that brings one direction onto another, and nothing else."""
    u, v = u / np.linalg.norm(u), v / np.linalg.norm(v)
    c, k = float(u @ v), np.cross(u, v)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + K + K @ K / max(1 + c, 1e-6)


def carry(rest, now, shape, P, N, own):
    """The hairs of the first picture of a film, on the body of this one. A hair stays on the skin that it grows from: it goes
    along with its arm and turns with it. What was under the arm and is bare now gets new ones, and where the skin is pushed
    together there are fewer.

    `rest` is what the first picture left, `now` the limbs of this one, and P, N, own what scatter_still() found on this body.
    Gives P, N, own, the place where each hair was at rest, how it was turned since, which ones are new; and then the points where
    something is not as it was: the hairs that are somewhere else now, and the places that they have left."""
    P0, own0 = rest["P"], rest["own"]
    goes, turned, all_w = np.zeros_like(P0), np.tile(np.eye(3), (len(P0), 1, 1)), np.zeros(len(P0))
    for name, a in rest["limbs"].items():
        b = now.get(name)
        if b is None or len(a["way"]) != len(b["way"]) or np.allclose(a["way"], b["way"], atol=1e-6):
            continue
        near = np.where(((P0 > a["shape"].lo - 0.9) & (P0 < a["shape"].hi + 0.9)).all(1))[0]
        Q = P0[near]
        # How much a hair belongs to the limb: all of it on the hand, half in the seam, nothing on the belly.
        w = np.clip(0.5 + (a["core"].d(Q) - a["shape"].d(Q)) / 0.4, 0, 1)
        w = w * w * (3 - 2 * w)
        near, Q, w = near[w > 0.002], Q[w > 0.002], w[w > 0.002]
        # Along the bones: the nearest place on them, and from there the same step out of them.
        best, to, R = np.full(len(Q), 1e9), np.zeros_like(Q), np.zeros((len(Q), 3, 3))
        for p, q, r, s in zip(a["way"], a["way"][1:], b["way"], b["way"][1:]):
            t = np.clip((Q - p) @ (q - p) / ((q - p) @ (q - p)), 0, 1)[:, None]
            off = Q - (p + t * (q - p))
            d, turn = np.linalg.norm(off, axis=1), _onto(q - p, s - r)
            ok = d < best
            best[ok], to[ok], R[ok] = d[ok], (r + t * (s - r) + off @ turn.T)[ok], turn
        goes[near] += w[:, None] * (to - Q)
        all_w[near] = np.maximum(all_w[near], w)
        turned[near] = np.einsum("nij,njk->nik", np.eye(3) + w[:, None, None] * (R - np.eye(3)), turned[near])
    # Also where the skin itself has moved: a belly that breathes, or a shoulder that an arm pulls along.
    # One hair in forty tells where to look.
    few, sunk = P0[::40], np.zeros(len(P0), bool)
    off = np.abs(shape.d(few) - rest["shape"].d(few)) > 2e-4
    if off.any():
        near = np.where(((P0 > few[off].min(0) - 0.15) & (P0 < few[off].max(0) + 0.15)).all(1))[0]
        sunk[near] = np.abs(shape.d(P0[near]) - rest["shape"].d(P0[near])) > 1e-3
    moved = (all_w > 0.002) | sunk
    same = ~moved & np.isin(own0, own)
    # Back onto the skin, which has another form now.
    Q = P0[moved] + goes[moved]
    for k in range(4):
        if k in (0, 2):
            n = shape.normal(Q)
        Q = Q - np.clip(shape.d(Q), -0.12, 0.12)[:, None] * n
    fits = (np.abs(shape.d(Q)) < 0.005) & (np.linalg.norm(Q - P0[moved] - goes[moved], axis=1) < 0.2)
    m = np.where(moved)[0][fits]
    Q = Q[fits]
    new = ~np.isin(own, own0[same])
    # As many hairs as there should be, counted in small boxes.
    box = lambda X: (np.floor(X / 0.085).astype(np.int64) + 512) @ np.array([1 << 20, 1 << 10, 1])
    A, B, C, D = box(P0[same]), box(Q), box(P[new]), box(P)
    ids, back = np.unique(np.concatenate([A, B, C, D]), return_inverse=True)
    cut = np.cumsum([len(A), len(B), len(C)])
    a_, b_, c_, d_ = (np.bincount(k, minlength=len(ids)) for k in np.split(back, cut))
    keep = luck(own0[m], 20) < (np.maximum(d_ - a_, 0) / np.maximum(b_, 1))[back[cut[0]:cut[1]]]
    more = luck(own[new], 20) < (np.maximum(d_ - a_ - b_, 0) / np.maximum(c_, 1))[back[cut[1]:cut[2]]]
    m, Q = m[keep], Q[keep]
    s, f = np.where(same)[0], np.where(new)[0][more]
    n = shape.normal(Q) if len(Q) else np.zeros((0, 3))
    far = np.linalg.norm(Q - P0[m], axis=1) > 4e-3
    gone = moved.copy()
    gone[m[~far]] = False
    gone |= ~moved & ~same
    return (np.concatenate([P0[s], Q, P[f]]), np.concatenate([rest["N"][s], n, N[f]]), np.concatenate([own0[s], own0[m], _mix(own[f] + U(77))]),
            np.concatenate([P0[s], P0[m], P[f]]), np.concatenate([turned[s], turned[m], np.tile(np.eye(3), (len(f), 1, 1))]), np.arange(len(s) + len(m) + len(f)) >= len(s) + len(m),
            np.concatenate([Q[far], P[f]]), P0[gone])


def nearest(P, Q):
    """For every point of Q the number of the nearest one in P."""
    lo, hi = Q.min(0) - 0.12, Q.max(0) + 0.12
    ids = np.where(((P > lo) & (P < hi)).all(1))[0]
    if not len(ids):
        return None
    ids = ids[:: max(1, len(ids) // 60000)]
    tree = KDTree(len(ids))
    for i in ids.tolist():
        tree.insert(P[i], i)
    tree.balance()
    return np.array([tree.find(q)[1] for q in Q])


def area_of(mesh):
    V, F = mesh.V, mesh.F
    a, b, c, d = (V[F[:, i]] for i in range(4))
    return (np.linalg.norm(np.cross(b - a, c - a), axis=1) + np.linalg.norm(np.cross(c - a, d - a), axis=1)).sum() / 2


def swirl(P, scale, seed):
    """A smooth, random direction for every point, so that hairs next to each other lean the same way, in tufts."""
    r = np.random.default_rng(seed)
    out = np.zeros_like(P)
    for k in range(5):
        f = r.normal(size=(3, 3)) * scale * (1 + k * 0.6)
        out += np.sin(P @ f.T + r.uniform(0, 6.283, 3)) / (1 + k * 0.4)
    return out / 2.4


def paint(base, color, weight):
    return base + (lin(color) - base) * np.clip(weight, 0, 1)[:, None]


def lean(P, N, comb, mess, tuft, seed, own=None, turned=None):
    """Where every hair points."""
    noise = np.random.default_rng(seed).normal(size=(len(P), 3)) if own is None else luck3(own, 6)
    own_way = swirl(P, tuft, seed) + noise * 0.42
    if turned is not None:
        own_way = np.einsum("nij,nj->ni", turned, own_way)
    d = N + comb + own_way * mess
    # Never into the skin.
    d = d + N * np.maximum(0.25 - (d * N).sum(1, keepdims=True), 0)
    return d / np.linalg.norm(d, axis=1, keepdims=True)


def shorten(P, D, L, tree, spare=0.78):
    """No hair goes through anything hard: it stops before it, and where there is no room there is none. `D` is where the hairs point."""
    tree, V = tree
    lo, hi = V.min(0) - L.max() * 1.5, V.max(0) + L.max() * 1.5
    near = np.where(((P > lo) & (P < hi)).all(1))[0]
    L = L.copy()
    far = np.linalg.norm(D, axis=1)
    for i in near:
        d = Vector(D[i] / far[i])
        hit = tree.ray_cast(Vector(P[i]) + d * 0.003, d, float(L[i] * far[i]) * 1.5)
        if hit[3] is not None:
            # The far side of something: the hair started inside it.
            L[i] = 0 if hit[1].dot(d) > 0 else min(L[i], hit[3] / far[i] * spare)
    return L


def grow(name, P, N, D, L, root, tip, lift, mat, thick=0.0046, comb=(0, 0, 0), curl=0.0, seed=1, steps=6, own=None):
    """The hairs themselves: from `P` on a skin that faces `N`, towards `D`, and `L` long. `comb` bends their ends."""
    rng = np.random.default_rng(seed)
    n = len(P)
    t = np.linspace(0, 1, steps)
    pts = np.empty((n, steps, 3), np.float32)
    if curl:
        side = np.cross(D, rng.normal(size=(n, 3)) if own is None else luck3(own, 11))
        side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9
        up, ph = np.cross(D, side), rng.uniform(0, 6.283, n) if own is None else luck(own, 15) * 6.283
    for k, s in enumerate(t):
        way = s * D + comb * s * s
        if curl:
            a = ph + s * 7
            way = way + curl * s * (np.cos(a)[:, None] * side + np.sin(a)[:, None] * up)
        pts[:, k] = P - N * 0.012 + L[:, None] * way
    cu = bpy.data.hair_curves.new(name)
    cu.add_curves([steps] * n)
    cu.attributes["position"].data.foreach_set("vector", pts.reshape(-1))
    r = cu.attributes.get("radius") or cu.attributes.new("radius", "FLOAT", "POINT")
    r.data.foreach_set("value", np.tile(thick * (1 - 0.72 * t**1.6), n).astype(np.float32))
    shade = rng.uniform(0.94, 1.05, (n, 1)) if own is None else 0.94 + 0.11 * luck(own, 10)[:, None]
    for key, col in (("root", root), ("tip", tip)):
        at = cu.attributes.new(key, "FLOAT_COLOR", "CURVE")
        at.data.foreach_set("color", np.hstack([np.clip(col * shade, 0, 1), np.ones((n, 1))]).reshape(-1).astype(np.float32))
    cu.attributes.new("lift", "FLOAT", "CURVE").data.foreach_set("value", np.asarray(lift, np.float32))
    cu.materials.append(mat)
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    return o, pts
