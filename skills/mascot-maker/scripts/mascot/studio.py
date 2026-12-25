"""The studio: a long lens a little above the mascot, soft lights that follow the camera, and pictures with a clear
background that are exactly as big as what is in them."""
import contextlib
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

rad = math.radians
FAR = 11.0  # the camera is far away and zoomed in: nothing is bent


@contextlib.contextmanager
def quiet():
    """Blender talks a lot. None of it helps."""
    sys.stdout.flush()
    keep, null = os.dup(1), os.open(os.devnull, os.O_WRONLY)
    os.dup2(null, 1)
    try:
        yield
    finally:
        sys.stdout.flush()
        os.dup2(keep, 1)
        os.close(keep), os.close(null)


def faded(v, lo, hi, first, last, soft):
    """How much of a new part of the picture counts along one side of it: all inside, fading out at its two ends, but not
    where the end of the part is the end of the picture."""
    k = np.full(len(v), 1e9)
    if lo > first + 1e-6:
        k = np.minimum(k, (v - lo) / soft)
    if hi < last - 1e-6:
        k = np.minimum(k, (hi - v) / soft)
    return np.clip((k - 0.15) / 0.8, 0, 1)


def step(new, old, px):
    """Along one line of the picture: how much lighter or darker the new part is there than the old one, from 0 to 255. One
    hair says nothing. Only a stretch of them, all in one direction, can be seen as an edge."""
    n, both = max(8, int(round(0.2 * px))), (new[:, 3] > 0.99) & (old[:, 3] > 0.99)
    if len(both) < n:
        return 0.0
    d = np.where(both, (new[:, :3] - old[:, :3]).mean(1), 0.0) * 255
    all_along = np.convolve(both, np.ones(n), "valid") > n - 0.5
    return float((np.abs(np.convolve(d, np.ones(n) / n, "valid")) * all_along).max())


def camera_at(turn=0.0, up=10.0):
    """Which way the camera is, from the mascot."""
    return np.array([math.sin(rad(turn)) * math.cos(rad(up)), -math.cos(rad(turn)) * math.cos(rad(up)), math.sin(rad(up))])


class Studio:
    def __init__(self, m, turn=0.0, up=10.0, margin=0.05, frame=None, ground=False, high=None):
        """Finds out how big the picture has to be. `frame` (left, right, low, high) comes from the mascot itself unless it
        is given; with `ground` there is room for its shadow. `high` (from, to) is how high it is, for a camera and lights
        that do not move between the moments of one movement. open() then sets everything up."""
        self.sc, self.m = bpy.context.scene, m
        P = np.concatenate(m.tips)
        low, top = high or (float(max(0, P[:, 2].min())), float(P[:, 2].max()))
        self.tall = (low, top)
        self.mid = np.array([0, 0, (low + top) / 2])
        self.way, self.turn = camera_at(turn, up), turn
        right = np.array([math.cos(rad(turn)), math.sin(rad(turn)), 0.0])
        self.axes = np.stack([right, np.cross(self.way, right), self.way])
        self.at = self.mid + self.way * FAR
        f = self.film(P)
        if frame is None:
            (x0, y0), (x1, y1) = f.min(0) - margin, f.max(0) + margin
            if ground:
                # Room for the shadow, also of what it holds out in front.
                g = self.film(P[P[:, 2] < 0.8] * (1, 1, 0))
                x0, x1, y0 = min(x0, g[:, 0].min()) - 0.26, max(x1, g[:, 0].max()) + 0.26, min(y0, g[:, 1].min() - 0.06) - 0.2
            frame = (x0, x1, y0, y1)
        self.frame = tuple(map(float, frame))
        self.wide, self.high = self.frame[1] - self.frame[0], self.frame[3] - self.frame[2]
        self.big = max(1.0, ((P[:, 2].max() - P[:, 2].min()) if high is None else top - low) / 3.3)

    def open(self, px=220, samples=64, gpu=False):
        """`px` is how many pixels one unit gets; a mascot is 2 to 3 units."""
        self.px, sc = px, self.sc
        x0, x1, y0, y1 = self.frame
        w, h = self.size = tuple(2 * math.ceil(k * px / 2) for k in (self.wide, self.high))
        self._scene(w, h, samples, gpu)
        cam = bpy.data.cameras.new("cam")
        o = bpy.data.objects.new("cam", cam)
        sc.collection.objects.link(o)
        sc.camera = o
        M = np.eye(4)
        M[:3, :3], M[:3, 3] = self.axes.T, self.at
        o.matrix_world = Matrix(M.tolist())
        cam.sensor_fit, cam.sensor_width, cam.lens = "HORIZONTAL", 36, 36 * FAR * px / w
        cam.shift_x, cam.shift_y = (x0 + x1) / 2 * px / w, (y0 + y1) / 2 * px / w
        self._lights(self.big)
        return self

    def film(self, P):
        """Where points are in the picture, in units from its middle line."""
        v = (np.asarray(P, float).reshape(-1, 3) - self.at) @ self.axes.T
        return v[:, :2] * FAR / -v[:, 2:]

    def spot(self, p):
        """Where a point is in the picture, in pixels from its top left."""
        x, y = self.film(p)[0]
        x0, _, _, y1 = self.frame
        return round((x - x0) * self.px, 1), round((y1 - y) * self.px, 1)

    def _scene(self, w, h, samples, gpu):
        sc = self.sc
        sc.render.engine = "CYCLES"
        c = sc.cycles
        c.device = use_gpu() if gpu else "CPU"
        c.samples, c.use_adaptive_sampling, c.adaptive_threshold = samples, True, 0.02
        c.use_denoising, c.denoiser = True, "OPENIMAGEDENOISE"
        # Enough for light to get through white wool, and no more.
        c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 6, 4, 2, 4, 8
        sc.cycles_curves.shape = "RIBBONS"
        r = sc.render
        r.film_transparent, r.use_persistent_data, r.threads_mode = True, True, "AUTO"
        r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
        r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.color_depth, r.image_settings.compression = "PNG", "RGBA", "8", 15
        sc.view_settings.view_transform = "Khronos PBR Neutral"
        wd = sc.world = bpy.data.worlds.new("world")
        wd.use_nodes = True
        bg = next(n for n in wd.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs[0].default_value, bg.inputs[1].default_value = (0.93, 0.95, 1, 1), 0.55

    def light(self, name, loc, size, power, color=(1, 1, 1), target=(0, 0, 0.3), only=None, big=1.0):
        """An area light, placed as seen from the camera: x to its right, -y towards it, from the mascot's middle."""
        l = bpy.data.lights.new(name, "AREA")
        l.shape, l.size, l.energy, l.color = "DISK", size * big, power * big**2, color
        o = bpy.data.objects.new(name, l)
        R = np.array([[math.cos(rad(self.turn)), -math.sin(rad(self.turn)), 0], [math.sin(rad(self.turn)), math.cos(rad(self.turn)), 0], [0, 0, 1]])
        a, b = (Vector((R @ (np.asarray(p, float) * big) + self.mid).tolist()) for p in (loc, target))
        o.location, o.rotation_euler = a, (b - a).to_track_quat("-Z", "Y").to_euler()
        self.sc.collection.objects.link(o)
        if only is not None:
            col = bpy.data.collections.new(name)
            self.sc.collection.children.link(col)
            for x in only:
                col.objects.link(x)
            o.light_linking.receiver_collection = col
        return o

    def _lights(self, big):
        k = dict(big=big)
        self.light("key", (-4.6, -5.0, 5.7), 3.4, 480, (1, 0.97, 0.94), **k)
        self.light("fill", (5.5, -5.0, 1.6), 5, 80, (0.92, 0.94, 1), **k)
        self.light("rim", (4.2, 3.6, 4.0), 2.6, 430, (1, 0.96, 1), **k)
        self.relight(big)

    def relight(self, big=1.0):
        """Fur swallows light, so what is soft has a light of its own from the front; and eyes have a window to shine in."""
        for n in ("front", "catch"):
            if n in bpy.data.objects:
                bpy.data.objects.remove(bpy.data.objects[n])
                bpy.data.collections.remove(bpy.data.collections[n])
        obs = [o for o in self.sc.objects if o.type in ("MESH", "CURVES")]
        self.light("front", (-1.2, -7.5, 0.7), 4, 105, (1, 0.98, 1), (0, -0.6, 0.1), [o for o in obs if o.get("soft") or o.name.startswith("him")], big)
        self.light("catch", (-2.6, -7.2, 4.1), 1.25, 80, (1, 1, 1), (0, -1, 0.4), [o for o in obs if o.get("eye")], big)

    def things(self):
        return [o for o in self.sc.objects if o.type in ("MESH", "CURVES")]

    def shoot(self, path, crop=None):
        """`crop` (left, right, low, high) in units leaves the rest of the picture empty, and saves the time for it."""
        r = self.sc.render
        r.use_border, r.use_crop_to_border = crop is not None, False
        if crop is not None:
            x0, x1, y0, y1 = self.frame
            a, b, c, d = (float(np.clip(k, 0, 1)) for k in ((crop[0] - x0) / (x1 - x0), (crop[1] - x0) / (x1 - x0), (crop[2] - y0) / (y1 - y0), (crop[3] - y0) / (y1 - y0)))
            r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = a, b, c, d
        r.filepath = str(path)
        with quiet():
            bpy.ops.render.render(write_still=True)
        glass = [o for o in self.things() if o.type == "MESH" and not o.hide_render and any(m and m.get("clear") for m in o.data.materials)]
        if glass:
            self.clean(path, glass)

    def rooms(self, P, skins=(), margin=0.2, cell=0.05, start=0.7):
        """The boxes of the picture that hold these points and a margin for their shadows, as `crop`s for shoot(). As few and
        as small as it pays: `start` is what one more box costs, as an area. `skins` are the roots of all hairs, before and
        now: what is behind them is not seen, so it does not count."""
        x0, x1, y0, y1 = self.frame
        n, m = int((x1 - x0) / cell) + 1, int((y1 - y0) / cell) + 1

        def place(P):
            f = self.film(P)
            i, j = ((f[:, 0] - x0) / cell).astype(int), ((f[:, 1] - y0) / cell).astype(int)
            return i, j, (i >= 0) & (i < n) & (j >= 0) & (j < m), P @ self.way

        i, j, ok, near = place(P)
        hidden = np.full(len(P), bool(len(skins)))
        for skin in skins:
            u, v, on, deep = place(skin)
            front = np.full((n, m), -99.0)
            np.maximum.at(front, (u[on], v[on]), deep[on])
            behind = np.zeros(len(P), bool)
            behind[ok] = near[ok] < front[i[ok], j[ok]] - 0.4
            hidden &= behind
        ok &= ~hidden
        many = np.zeros((n, m))
        np.add.at(many, (i[ok], j[ok]), 1)
        busy, k = many > 2, int(round(margin / cell))          # a hair or two that is not the same is no change
        for axis in (0, 1):
            busy = np.any([np.roll(np.pad(busy, k), q, axis)[k:-k, k:-k] for q in range(-k, k + 1)], 0)

        def split(a, b, c, d):
            part = busy[a:b, c:d]
            if not part.any():
                return []
            u, v = np.where(part.any(1))[0], np.where(part.any(0))[0]
            a, b, c, d = a + u[0], a + u[-1] + 1, c + v[0], c + v[-1] + 1
            best, how = (b - a) * (d - c) * cell**2 - start, None
            for axis, lo, hi in ((0, a, b), (1, c, d)):
                for q in range(lo + 1, hi):
                    both = ((a, q, c, d), (q, b, c, d)) if axis == 0 else ((a, b, c, q), (a, b, q, d))
                    area = 0
                    for r in both:
                        w = busy[r[0] : r[1], r[2] : r[3]]
                        if w.any():
                            u, v = np.where(w.any(1))[0], np.where(w.any(0))[0]
                            area += (u[-1] - u[0] + 1) * (v[-1] - v[0] + 1) * cell**2
                    if area < best:
                        best, how = area, both
            return split(*how[0]) + split(*how[1]) if how else [(a, b, c, d)]

        return [(max(a * cell + x0, x0), min(b * cell + x0, x1), max(c * cell + y0, y0), min(d * cell + y0, y1)) for a, b, c, d in split(0, n, 0, m)]

    def near(self, P, rooms, margin=0.35):
        """Which points are in these boxes or next to them."""
        f, ok = self.film(P), np.zeros(len(P), bool)
        for a, b, c, d in rooms:
            ok |= (f[:, 0] > a - margin) & (f[:, 0] < b + margin) & (f[:, 1] > c - margin) & (f[:, 1] < d + margin)
        return ok

    def shoot_changes(self, path, first, soft=0.09):
        """Renders only what is different from the picture `first`, and lays it into that one. Where nothing moves the two are
        the same to the last pixel, and it takes a fraction of the time. Gives back how big a step there is at the edge of what
        is new, from 0 to 255: light and shade can come further than the thing that moves."""
        old = read(first)
        old[..., :3] *= old[..., 3:]
        out, h, w, most = old.copy(), *old.shape[:2], 0.0
        x0, x1, y0, y1 = self.frame
        X, Y = x0 + (np.arange(w) + 0.5) / self.px, y1 - (np.arange(h) + 0.5) / self.px
        for i, (a, b, c, d) in enumerate(self.m.rooms):
            # A little more than it needs, for the soft edge.
            wide = max(a - soft, x0), min(b + soft, x1), max(c - soft, y0), min(d + soft, y1)
            self.shoot(path, wide)
            new = read(path)
            new[..., :3] *= new[..., 3:]
            k = (faded(Y, *wide[2:], y0, y1, soft)[:, None] * faded(X, *wide[:2], x0, x1, soft)[None])[..., None]
            out = out * (1 - k) + new * k
            alone = np.ones((h, w), bool)
            for q, (e, f, g, z) in enumerate(self.m.rooms):
                if q != i:
                    alone[np.ix_((Y > g - soft) & (Y < z + soft), (X > e - soft) & (X < f + soft))] = False
            seen = new * alone[..., None]
            rows, columns = (Y > c) & (Y < d), (X > a) & (X < b)
            if columns.any() and rows.any():
                at = np.where(columns)[0][[0, -1]], np.where(rows)[0][[0, -1]]
                for u, far in ((at[0][0], a > x0 + 1e-6), (at[0][1], b < x1 - 1e-6)):
                    most = max(most, step(seen[rows, u], old[rows, u], self.px)) if far else most
                for v, far in ((at[1][0], d < y1 - 1e-6), (at[1][1], c > y0 + 1e-6)):
                    most = max(most, step(seen[v, columns], old[v, columns], self.px)) if far else most
        out[..., :3] /= np.maximum(out[..., 3:], 1e-4)
        write(path, out)
        return most

    def clean(self, path, glass):
        """How much shows through glass comes out grainy with few samples, and the denoiser leaves that alone. So it is evened
        out here, along the picture itself, and only inside of what is glass."""
        a = read(path)
        h, w = a.shape[:2]
        al, r = a[..., 3].astype(np.float64), max(3, round(max(w, h) / 150))
        rgb = a[..., :3] * al[..., None]
        room = np.zeros((h, w))
        for o in glass:
            co = np.empty(len(o.data.vertices) * 3)
            o.data.vertices.foreach_get("co", co)
            M = np.array(o.matrix_world)
            f = self.film(co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
            x, y = ((f[:, 0] - self.frame[0]) * self.px).astype(int), ((self.frame[3] - f[:, 1]) * self.px).astype(int)
            ok = (x >= 0) & (x < w) & (y >= 0) & (y < h)
            room[y[ok], x[ok]] = 1

        def box(v):
            for axis in (0, 1):
                v = np.moveaxis(v, axis, 0)
                c = np.cumsum(np.concatenate([np.repeat(v[:1], r + 1, 0), v, np.repeat(v[-1:], r, 0)]), 0)
                v = np.moveaxis((c[2 * r + 1 :] - c[: -2 * r - 1]) / (2 * r + 1), 0, axis)
            return v

        # Its points as an area.
        room = box(room) > 1e-6
        see = rgb @ (0.3, 0.55, 0.15)
        m, n = box(see), box(al)
        k = (box(see * al) - m * n) / (box(see * see) - m * m + 4e-4)
        smooth = np.clip(box(k) * see + box(n - k * m), 0, 1)
        much = np.clip((0.995 - n) / 0.02, 0, 1) * room
        new = al + (smooth - al) * much
        write(path, np.dstack([np.where(new[..., None] > 1e-3, rgb / np.maximum(new, 1e-3)[..., None], 0), new]))

    def ground(self, path, much=0.5):
        """Puts a soft shadow under a picture that shoot() has made. It is worked out, not rendered: dark where the mascot
        touches the ground, and gone where it is a hand's width above it."""
        P, n, cell = np.concatenate(self.m.tips), 200, 0.03
        i = np.clip(((P[:, :2] / cell) + n / 2).astype(int), 0, n - 1)
        near = np.full((n, n), 9.0)
        np.minimum.at(near, (i[:, 0], i[:, 1]), np.maximum(P[:, 2], 0))
        dark = np.exp(-near / 0.24) * (near < 9)

        def blur(a, s):
            k = np.exp(-0.5 * (np.arange(-3 * s, 3 * s + 1) / s) ** 2)
            for axis in (0, 1):
                a = np.apply_along_axis(np.convolve, axis, a, k / k.sum(), "same")
            return a

        dark = np.clip(blur(dark, 3) * 1.15, 0, 1) * 0.62 + np.clip(blur(dark, 8) * 1.3, 0, 1) * 0.38
        w, h = self.size
        x0, _, _, y1 = self.frame
        u, v = np.meshgrid(x0 + (np.arange(w) + 0.5) / self.px, y1 - (np.arange(h) + 0.5) / self.px)
        right, up, way = self.axes
        ray = u[..., None] * right + v[..., None] * up - FAR * way
        t = np.where(ray[..., 2] < -1e-6, -self.at[2] / np.minimum(ray[..., 2], -1e-6), 0)
        q = np.clip((self.at[:2] + ray[..., :2] * t[..., None]) / cell + n / 2 - 0.5, 0, n - 1.001)
        i, f = q.astype(int), q % 1
        g = lambda a, b: dark[i[..., 0] + a, i[..., 1] + b]
        dark = (g(0, 0) * (1 - f[..., 0]) + g(1, 0) * f[..., 0]) * (1 - f[..., 1]) + (g(0, 1) * (1 - f[..., 0]) + g(1, 1) * f[..., 0]) * f[..., 1]
        dark = much * np.where(t > 0, dark, 0)
        top = read(path)
        a = top[..., 3]
        both = a + dark * (1 - a)
        rgb = (top[..., :3] * a[..., None] + np.array([0.09, 0.06, 0.16]) * (dark * (1 - a))[..., None]) / np.maximum(both, 1e-4)[..., None]
        write(path, np.dstack([rgb, both]))


def read(path):
    """A picture as numbers from 0 to 1, its top row first, its alpha apart from its colours."""
    im = bpy.data.images.load(str(path), check_existing=False)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1].copy()


def write(path, a):
    h, w = a.shape[:2]
    im = bpy.data.images.new("out", w, h, alpha=True)
    im.alpha_mode = "STRAIGHT"
    im.pixels.foreach_set(np.clip(a, 0, 1)[::-1].astype(np.float32).ravel())
    im.filepath_raw, im.file_format = str(path), "PNG"
    im.save()
    bpy.data.images.remove(im)


def use_gpu():
    """The first kind of graphics card that Blender can use, or the processor."""
    try:
        p = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("OPTIX", "CUDA", "METAL", "HIP", "ONEAPI"):
            try:
                p.compute_device_type = kind
            except TypeError:
                continue
            p.get_devices()
            cards = [d for d in p.devices if d.type == kind]
            if cards:
                for d in p.devices:
                    d.use = d.type == kind
                return "GPU"
    except (KeyError, AttributeError):
        pass
    print("no graphics card that Blender can use: rendering on the processor")
    return "CPU"
