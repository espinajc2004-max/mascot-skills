"""Fur: where every hair starts, what colour it is, how long it may be, and which way it goes. All of it is numpy, so a
quarter of a million hairs take a few seconds; Cycles then draws them as real curves."""
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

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


def lean(P, N, comb, mess, tuft, seed):
    """Where every hair points."""
    rng = np.random.default_rng(seed)
    d = N + comb + swirl(P, tuft, seed) * mess + rng.normal(size=(len(P), 3)) * mess * 0.42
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


def grow(name, P, N, D, L, root, tip, lift, mat, thick=0.0046, comb=(0, 0, 0), curl=0.0, seed=1, steps=6):
    """The hairs themselves: from `P` on a skin that faces `N`, towards `D`, and `L` long. `comb` bends their ends."""
    rng = np.random.default_rng(seed)
    n = len(P)
    t = np.linspace(0, 1, steps)
    pts = np.empty((n, steps, 3), np.float32)
    if curl:
        side = np.cross(D, rng.normal(size=(n, 3)))
        side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9
        up, ph = np.cross(D, side), rng.uniform(0, 6.283, n)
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
    shade = rng.uniform(0.94, 1.05, (n, 1))
    for key, col in (("root", root), ("tip", tip)):
        at = cu.attributes.new(key, "FLOAT_COLOR", "CURVE")
        at.data.foreach_set("color", np.hstack([np.clip(col * shade, 0, 1), np.ones((n, 1))]).reshape(-1).astype(np.float32))
    cu.attributes.new("lift", "FLOAT", "CURVE").data.foreach_set("value", np.asarray(lift, np.float32))
    cu.materials.append(mat)
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    return o, pts
