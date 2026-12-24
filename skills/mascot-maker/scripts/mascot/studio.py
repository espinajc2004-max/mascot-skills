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


def camera_at(turn=0.0, up=10.0):
    """Which way the camera is, from the mascot."""
    return np.array([math.sin(rad(turn)) * math.cos(rad(up)), -math.cos(rad(turn)) * math.cos(rad(up)), math.sin(rad(up))])


class Studio:
    def __init__(self, m, turn=0.0, up=10.0, margin=0.05, frame=None, ground=False):
        """Finds out how big the picture has to be. `frame` (left, right, low, high) comes from the mascot itself unless it
        is given; with `ground` there is room for its shadow. open() then sets everything up."""
        self.sc, self.m = bpy.context.scene, m
        P = np.concatenate(m.tips)
        self.mid = np.array([0, 0, (max(0, P[:, 2].min()) + P[:, 2].max()) / 2])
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
        self.big = max(1.0, (P[:, 2].max() - P[:, 2].min()) / 3.3)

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
