"""A real phone, tablet or monitor, turned to the side, with the app live on it: where its screen is, the picture has a clear
window, and the app lies under it.

    python device.py                                           a phone that looks to our left
    python device.py --yaw 24 --stand sand --card 560x720      it looks to our right and stands in sand, for a card on a page
    python device.py --on recipes/kokak.py                     somebody sits on its upper edge and looks the same way
    python device.py tablet --on recipes/telebot.py --at right --his -25          or stands next to it and looks at it
    python device.py monitor --app shop.html                   your own screen in the preview: a page or a picture

Use the Python of the render command that doctor.py of mascot-maker prints. With Blender itself: blender -b -P device.py -- phone
Add --draft for a quick look and --final for the picture to use. Everything that belongs to one product is an option: the size of
the app, the colours, who is on it, where, how big and how far each of them is turned.

You get, in out/:
    NAME.png, NAME.webp    the device and who is on it, clear where the app goes, with a little light on the glass
    NAME.json              its size on the page in css px, the four corners of the screen, the matrix3d that lays an app on
                           them, and the points that a page needs to know, like the tip of a rod
    NAME-1.webp ...        what is not the same in the other MOMENTS of the recipe: a breath, a glance
    NAME.html              all of it together. Open it, look at it, copy from it

Angles say how far a thing is turned, seen by us: minus looks to our left, plus to our right. (--turn of render.py walks the
camera round, so there it is the other way: --turn 42 shows somebody who is turned by -42 here.)
"""
import argparse
import html
import importlib.util
import json
import math
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
MAKER = next((p for p in (HERE.parents[1] / "mascot-maker/scripts", pathlib.Path.cwd() / "skills/mascot-maker/scripts") if (p / "mascot").is_dir()), None)
if MAKER is None:
    sys.exit("device.py needs the mascot-maker skill next to this one: npx skills add espinajc2004-max/mascot-skills --skill mascot-maker")
sys.path.insert(0, str(MAKER))
try:
    import bpy
    import numpy as np
except ImportError:
    sys.exit(f"Blender is not here yet. Run: python {MAKER / 'doctor.py'}")
from mathutils import Matrix, Vector  # noqa: E402
from mascot import Mascot, turning  # noqa: E402
from mascot.look import lin  # noqa: E402
from mascot.studio import Studio, quiet, read, write  # noqa: E402

GLASS = "screen-of-the-device"          # the one material that becomes the clear window
# One unit is 100 px of the app, so a phone is about 4 by 8.7. `app` is the size that the app is made for, `wide` how wide its
# screen is on the page, `big` how much bigger somebody has to be next to it than next to a phone.
DEVICES = dict(
    phone=dict(app=(390, 844), wide=300, big=1.0, round=0.78, bezel=0.105, rim=0.052, thick=0.42),
    tablet=dict(app=(834, 1194), wide=420, big=1.55, round=0.60, bezel=0.30, rim=0.06, thick=0.40),
    monitor=dict(app=(1440, 900), wide=680, big=1.9, round=0.30, bezel=0.16, rim=0.05, thick=0.36),
)


# ---- the phone ------------------------------------------------------------------------------------------------------------


def paint(name, color, rough=0.4, metal=0.0, coat=0.0, glow=0.0, spec=0.5):
    # A name of its own: a mascot may well have a "frame" or a "back" too, and would lend it his colour.
    name = name if name == GLASS else f"device-{name}"
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b, c = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), (*lin(color), 1)
    for key, v in (("Base Color", c), ("Roughness", rough), ("Metallic", metal), ("Coat Weight", coat), ("Coat Roughness", 0.08), ("Specular IOR Level", spec)):
        b.inputs[key].default_value = v
    if glow:
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = c, glow
    return m


def outline(w, h, r, inset=0.0, many=28):
    """The edge of a phone: a rectangle whose corners are a little squarer than a circle."""
    P, r, e = [], max(r - inset, 0.004), 2 / 2.25
    x0, y0, x1, y1 = inset, inset, w - inset, h - inset
    for cx, cy, a0 in ((x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90)):
        for i in range(many + 1):
            a = math.radians(a0 + 90 * i / many)
            c, s = math.cos(a), math.sin(a)
            P.append((cx + r * math.copysign(abs(c) ** e, c), cy + r * math.copysign(abs(s) ** e, s)))
    return P


def plate(name, w, h, r, thick, edge, mat, M):
    """A flat piece, w by h, with a round edge. Its lower left corner is the origin of M, and it looks along +Z of M."""
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions, c.fill_mode, c.extrude, c.bevel_depth, c.bevel_resolution = "2D", "BOTH", max(thick / 2 - edge, 0.0005), edge, 6
    p = outline(w, h, r, edge)
    s = c.splines.new("POLY")
    s.points.add(len(p) - 1)
    for q, (x, y) in zip(s.points, p):
        q.co = (x, y, 0, 1)
    s.use_cyclic_u = s.use_smooth = True
    o = bpy.data.objects.new(name, c)
    o.data.materials.append(mat)
    o.matrix_world = M
    bpy.context.scene.collection.objects.link(o)
    return o


def dot(name, M, at, r, high, mat):
    """A flat round thing on the front: the camera in the screen."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r, depth=high)
    o = bpy.context.object
    o.name, o.matrix_world = name, M @ Matrix.Translation(at)
    o.data.materials.append(mat)


def key(name, M, W, side, y, long, mat, out=0.05, wide=0.13):
    """A button on the metal edge: side -1 is the left one, `y` its middle."""
    x = W + out if side > 0 else -out + 0.10
    N = M @ Matrix.Translation((x, y - long / 2, 0)) @ Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Translation((-wide / 2, 0, -0.05))
    return plate(name, wide, long, wide / 2 - 0.004, 0.10, 0.028, mat, N)


def stance(at, yaw, lean=0.0):
    """Where a thing stands: `at` is the middle of its foot. yaw < 0 turns its face to our left, lean tips it back."""
    y, l = math.radians(yaw), math.radians(lean)
    x, front, up = Vector((math.cos(y), math.sin(y), 0)), Vector((math.sin(y), -math.cos(y), 0)), Vector((0, 0, 1))
    M = Matrix((x, up * math.cos(l) - front * math.sin(l), front * math.cos(l) + up * math.sin(l))).transposed().to_4x4()
    M.translation = Vector(at)
    return M


def device(what, d, M, sw, sh, yaw=0.0, eye=True, metal="#d3dde7", back="#17324f", accent="#ffb920"):
    """The whole of it. Its lower left corner is the origin of M. What makes people see a phone and not a card with round corners
    is all here, so leave none of it out: a metal edge that you can see the thickness of, a thin black frame round the glass, the
    camera, keys on both sides, the thin lines of the aerials. Only the camera is left out (`eye`) when somebody's feet hang
    before it: half of it looks like a speck. Gives the corners of the screen, how round they are, and how big the thing is."""
    thick, bezel, rim, R = d["thick"], d["bezel"], d["rim"], d["round"]
    W, H = sw + 2 * (bezel + rim), sh + 2 * (bezel + rim)
    steel, black, on = paint("metal", metal, 0.19, 1.0), paint("frame", "#071220", 0.16), M @ Matrix.Translation((0, 0, thick / 2))
    plate("edge", W, H, R, thick, 0.085, steel, M)
    plate("back", W - 0.10, H - 0.10, R - 0.05, 0.03, 0.012, paint("back", back, 0.34, coat=0.4), M @ Matrix.Translation((0.05, 0.05, -thick / 2 - 0.004)))
    plate("frame", W - 2 * rim, H - 2 * rim, R - rim, 0.03, 0.013, black, on @ Matrix.Translation((rim, rim, 0)))
    r, S = max(R - rim - bezel + 0.02, 0.05), on @ Matrix.Translation((rim + bezel, rim + bezel, 0.0165))
    plate("glass", sw, sh, r, 0.003, 0.0008, paint(GLASS, "#02060c", 0.06, spec=0.55), S)
    if eye:
        # In the screen of a phone, in the frame of everything else.
        y, k = (sh - 0.235, 1.0) if what == "phone" else (sh + bezel / 2, 0.55)
        for x, up, size, z, high, mat in ((0, 0, 0.098, 0.004, 0.004, paint("eye", "#01030a", 0.12)), (0, 0, 0.052, 0.007, 0.002, paint("lens", "#16325c", 0.10, 0.2)), (-0.016, 0.018, 0.013, 0.0085, 0.001, paint("spark", "#9fd0ff", 0.3, glow=0.7))):
            dot("eye", S, (sw / 2 + x * k, y + up * k, z), size * k, high, mat)
    if what == "phone":
        plate("speaker", 0.62, 0.034, 0.016, 0.004, 0.001, paint("slit", "#2a3a4e", 0.6), on @ Matrix.Translation((W / 2 - 0.31, H - rim - bezel * 0.55 - 0.017, 0.0155)))
        # Softer and louder on its left side, the one that wakes it on its right: a spot of colour.
        for name, at, long in (("mute", 0.845, 0.34), ("louder", 0.765, 0.66), ("softer", 0.672, 0.66)):
            key(name, M, W, -1, H * at, long, steel)
    if what != "monitor":
        key("power", M, W, 1, H * (0.70 if what == "phone" else 0.88), 1.02, paint("accent", accent, 0.30, coat=0.5))
        for side in (1,) if yaw < 0 else (-1,) if yaw > 0 else (-1, 1):
            for y in (H - 1.22, 1.22):
                bpy.ops.mesh.primitive_cube_add(size=1)
                o = bpy.context.object
                o.name, o.matrix_world = "aerial", M @ Matrix.Translation((-0.004 if side < 0 else W + 0.004, y, 0)) @ Matrix.Diagonal((0.012, 0.045, thick * 0.80, 1))
                o.data.materials.append(paint("aerial", "#7d95ab", 0.5))
    else:
        # A neck and a foot. The spot of colour is on the foot.
        plate("neck", 2.6, 3.4, 0.20, 0.26, 0.06, steel, M @ Matrix.Translation((W / 2 - 1.3, -1.72, -thick / 2 - 0.10)))
        flat = M @ Matrix.Translation((W / 2, -1.72, -0.25)) @ Matrix.Rotation(math.radians(-90), 4, "X")
        plate("foot", 5.0, 3.0, 0.45, 0.20, 0.07, steel, flat @ Matrix.Translation((-2.5, -1.5, 0)))
        plate("spot", 0.62, 0.14, 0.069, 0.02, 0.006, paint("accent", accent, 0.30, coat=0.5), flat @ Matrix.Translation((-0.31, -1.30, 0.105)))
    return [S @ Vector(p) for p in ((0, sh, 0), (sw, sh, 0), (sw, 0, 0), (0, 0, 0))], r, W, H


# ---- what it stands in ----------------------------------------------------------------------------------------------------


def sand(W, thick, yaw, wide, color):
    """Soft sand from one side of the picture to the other, dunes behind, and a heap round its foot: that heap, and the shadow in
    it, are why the thing stands there and does not float."""
    a = math.radians(yaw)

    def high(x, y):
        z = 0.035 * np.sin(1.15 * x + 0.6 * y + 0.8) + 0.022 * np.sin(2.3 * x - 1.7 * y + 2.0)
        for u, v, sx, sy, up in ((-3.0, 1.9, 2.3, 1.1, 0.40), (3.0, 1.6, 1.9, 1.2, 0.60), (-3.4, -1.7, 1.4, 0.7, 0.18)):
            z = z + up * np.exp(-(((x - u) / sx) ** 2) - ((y - v) / sy) ** 2)
        u, v = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
        d = np.sqrt(np.maximum(np.abs(u) - W / 2 + 0.25, 0) ** 2 + np.maximum(np.abs(v) - thick / 2, 0) ** 2)
        z = z + (0.13 + 0.05 * np.sin(2.1 * u + 1.0)) * np.exp(-((d / 0.50) ** 2))
        z = z + 0.016 * np.sin(8.5 * (y + 0.10 * np.sin(1.3 * x)) + 0.5 * x) * np.clip((d - 0.7) / 1.2, 0, 1)          # what the wind leaves
        return z - 0.55 * np.maximum(y - 2.5, 0) ** 2

    X, Y = np.meshgrid(np.linspace(-wide, wide, 560), np.linspace(-7.5, 6.0, 380), indexing="ij")
    n, m = X.shape
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij")
    me = bpy.data.meshes.new("sand")
    me.from_pydata(np.stack([X, Y, high(X, Y)], -1).reshape(-1, 3).tolist(), [], np.stack([i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1], -1).reshape(-1, 4).tolist())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new("sand", me)
    bpy.context.scene.collection.objects.link(o)
    mat = paint("sand", color, 0.92, spec=0.2)
    me.materials.append(mat)
    nt = mat.node_tree
    N, L, last = nt.nodes.new, nt.links.new, None
    b, co = next(q for q in nt.nodes if q.type == "BSDF_PRINCIPLED"), N("ShaderNodeTexCoord")
    for size, deep in ((9.0, 0.020), (60.0, 0.0045)):
        t, d = N("ShaderNodeTexNoise"), N("ShaderNodeBump")
        t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = size, 3
        d.inputs["Strength"].default_value, d.inputs["Distance"].default_value = 0.85, deep
        L(co.outputs["Object"], t.inputs["Vector"])
        L(t.outputs[0], d.inputs["Height"])
        if last:
            L(last.outputs["Normal"], d.inputs["Normal"])
        last = d
    L(last.outputs["Normal"], b.inputs["Normal"])


# ---- who is with it -------------------------------------------------------------------------------------------------------


def recipe(path):
    p = pathlib.Path(path).resolve()
    if not p.exists():
        sys.exit(f"there is no recipe at {p}")
    spec = importlib.util.spec_from_file_location(p.stem.replace("-", "_"), p)
    r = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r)
    return p.stem, r


def placed(r, o, act, seen, view, W, H):
    """Builds him the way his recipe says, looking straight ahead, and then turns ALL of him with one number: head, hands, what
    he holds, feet. Gives him and the points of him that the page needs."""
    m = Mascot(act.get("mood", o.mood or getattr(r, "MOOD", "calm")), False, o.detail, act, seen)
    # Looking to our right is not the same picture flipped: what leans, and the hand that is in front, change sides.
    r.build(m, o.pose or (r.SIDES[int(o.his > 0)] if hasattr(r, "SIDES") else getattr(r, "POSE", "idle")))
    if not m.tipped:
        m.tip()          # his feet hang lower than he sits, and nothing of them may be cut off at the ground
    R = turning(o.his, "z")
    # The camera, as he sees it: the fur has to know from where it is looked at.
    m.finish(R.T @ np.array([0.0, -1.0, 0.0]), view.S * o.scale * o.big)
    if o.at == "top":
        # On its upper edge. SEAT is the height in his own space that lies there.
        spot = np.array([o.seat, 0.0, H]) - R @ np.array([0, 0, getattr(r, "SEAT", 0.0)]) * o.big
    else:
        a = math.radians(o.yaw)
        side = (1 if o.at == "right" else -1) * (W / 2 + o.gap * o.big)
        spot = np.array([side * math.cos(a), side * math.sin(a) - 0.2 * o.big, 0.0])
    T = np.eye(4)
    T[:3, :3], T[:3, 3] = R @ np.diag([1, 1, 1 + m.act["tall"]]) * o.big, spot
    for q in bpy.context.scene.objects:
        q.matrix_world = Matrix(T.tolist()) @ q.matrix_world
    bpy.context.view_layer.update()
    m.tips = [P @ T[:3, :3].T + T[:3, 3] for P in m.tips]
    return m, {k: T[:3, :3] @ np.asarray(p, float) + T[:3, 3] for k, p in getattr(m, "spots", {}).items()}


# ---- the picture ----------------------------------------------------------------------------------------------------------


class View:
    """We stand far away and look straight ahead, never down: then the long edges stay upright."""

    def __init__(self, o, far, eye):
        self.far, self.eye, self.S, self.frame = far, eye, o.wide / (o.app_size[0] / 100), None          # S: css px of one unit

    def film(self, P):
        P = np.asarray(P, float).reshape(-1, 3)
        k = self.far / (self.far + P[:, 1])
        return np.stack([P[:, 0] * k, (P[:, 2] - self.eye) * k], 1)

    def css(self, P):
        """Where points are on the page, in css px from the upper left of the picture."""
        f = self.film(P)
        return [(round(float((x - self.frame[0]) * self.S), 3), round(float((self.frame[3] - y) * self.S), 3)) for x, y in f]

    def camera(self, sc):
        x0, x1, y0, y1 = self.frame
        cam = bpy.data.cameras.new("cam")
        o = bpy.data.objects.new("cam", cam)
        sc.collection.objects.link(o)
        sc.camera, o.location, o.rotation_euler = o, (0, -self.far, self.eye), (math.radians(90), 0, 0)
        cam.sensor_fit, cam.sensor_width, cam.clip_end = "HORIZONTAL", 36, 900
        cam.lens = 36 * self.far / (x1 - x0)
        cam.shift_x, cam.shift_y = (x0 + x1) / 2 / (x1 - x0), (y0 + y1) / 2 / (x1 - x0)


class Nobody:
    """A device alone: the studio only wants to know how high it is."""

    def __init__(self, P):
        self.tips = [P]


def scene(o, r, act, seen, view):
    """Everything in its place, for one moment."""
    d, (sw, sh) = o.device, (k / 100 for k in o.app_size)
    W, H = (k + 2 * (d["bezel"] + d["rim"]) for k in (sw, sh))
    # How far its lower edge is over the ground: in the sand, or up on its foot.
    base = -0.30 if o.stand == "sand" else 1.82 if o.what == "monitor" else 0.0
    m, spots = placed(r, o, act, seen, view, W, H + base) if r else (Mascot("calm", False, 1.0), {})
    M = stance((0, 0, base), o.yaw) @ Matrix.Translation((-W / 2, 0, 0))
    C, round_, W, H = device(o.what, d, M, sw, sh, yaw=o.yaw, eye=not (r and o.at == "top"), metal=o.metal, back=o.back, accent=o.accent)
    body = [M @ Vector((x, y, z)) for x in (-0.06, W + 0.06) for y in (0, H) for z in (-d["thick"] / 2, d["thick"] / 2)]
    if o.what == "monitor":
        body += [M @ Vector((W / 2 + x, -1.9, z)) for x in (-2.55, 2.55) for z in (-1.9, 1.4)]
    body = np.array(body)
    if view.frame is None:
        if o.card:
            w, h = o.card
            foot = view.film([(0, 0, 0)])[0]
            view.frame = (foot[0] - w / 2 / view.S, foot[0] + w / 2 / view.S, foot[1] - 50 / view.S, foot[1] + (h - 50) / view.S)
        else:
            f, air = view.film(np.concatenate([body, *m.tips])), 10 / view.S
            view.frame = (f[:, 0].min() - air, f[:, 0].max() + air, f[:, 1].min() - air, f[:, 1].max() + air)
        # Whole css px, or the picture would lie between two of them and come out soft.
        x0, x1, y0, y1 = view.frame
        w, h = math.ceil((x1 - x0) * view.S - 1e-6), math.ceil((y1 - y0) * view.S - 1e-6)
        view.frame, view.size = (x0, x0 + w / view.S, y1 - h / view.S, y1), (w, h)
    if o.stand == "sand":
        sand(W, d["thick"], o.yaw, (view.frame[1] - view.frame[0]) * 0.75 + 1.5, o.sand)
    P = np.concatenate(m.tips or [body])
    s = Studio(m if r else Nobody(P), 0, 0, frame=(0, 1, 0, 1), high=(float(P[:, 2].min()), float(P[:, 2].max())))
    s.px, s.size = view.S * o.scale, tuple(round(k * o.scale) for k in view.size)
    s._scene(*s.size, o.samples, o.gpu)
    s.sc.cycles.adaptive_threshold, s.sc.cycles.glossy_bounces = 0.01, 4
    view.camera(s.sc)
    if r:
        s._lights(s.big)          # the same three lights as every mascot, round him, but not on the glass: they would be big white spots on the app
        rest = bpy.data.collections.new("not-the-glass")
        s.sc.collection.children.link(rest)
        for q in [q for q in s.sc.objects if q.type in ("MESH", "CURVE", "CURVES") and not (q.active_material and q.active_material.name.startswith(GLASS))]:
            rest.objects.link(q)
        for name in ("key", "fill", "rim"):
            bpy.data.objects[name].light_linking.receiver_collection = rest
    lights(s.sc, o.yaw, W, H, alone=not r)
    bpy.context.view_layer.update()
    return m, s, view.css(C), round_ * view.S, {k: view.css([p])[0] for k, p in spots.items()}


def lights(sc, yaw, W, H, alone):
    """Metal only looks like metal when it has something to show: light from above, dark from below, and a long bright strip on
    the side where we see how thick it is. A device alone gets a low sun from the upper left as well: it throws the shadow that
    says that the thing stands there."""
    nt = sc.world.node_tree
    N, L = nt.nodes.new, nt.links.new
    bg = next(q for q in nt.nodes if q.type == "BACKGROUND")
    co, sep, mp, ramp = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeMapRange"), N("ShaderNodeValToRGB")
    L(co.outputs["Generated"], sep.inputs[0])
    mp.inputs[1].default_value, mp.inputs[2].default_value = -1, 1
    L(sep.outputs["Z"], mp.inputs[0])
    L(mp.outputs[0], ramp.inputs[0])
    L(ramp.outputs[0], bg.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.42, (0.10, 0.28, 0.48, 1), 0.60, (0.92, 0.97, 1, 1)
    bg.inputs[1].default_value = 0.42 if alone else 0.62
    side, cool, warm = 1 if yaw <= 0 else -1, (0.95, 0.98, 1), (1, 0.955, 0.88)
    k = max(W, H) / 8.75          # everything here was found for a phone
    all_of_them = [("strip", (side * (W / 2 + 7.9 * k), -4.0 * k, H * 0.45), (0, 0, H * 0.5), 2.2, 12, 900, cool)]
    if alone:
        all_of_them += [("sun", (-13 * k, -8.5 * k, 11 * k), (0, 0, 1.6 * k), 2.6, 2.6, 4300, warm), ("rim", (9 * k, 7 * k, 12 * k), (0, 0, 5 * k), 5, 5, 1300, (0.82, 0.92, 1))]
    else:
        all_of_them += [("wall", (-9 * k, -11 * k, H * 0.6), (0, 0, H * 0.5), 5, 9, 700, (1, 0.98, 0.94))]
    for name, at, to, wide, long, power, color in all_of_them:
        l = bpy.data.lights.new(name, "AREA")
        l.shape, l.size, l.size_y, l.energy, l.color = "RECTANGLE", wide * k, long * k, power * k * k, color
        q = bpy.data.objects.new(name, l)
        q.location, q.rotation_euler = at, (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(q)
        q.visible_glossy = name in ("strip", "rim")          # the others would be white squares on the glass


def shoot(path, box=None):
    """`box` (left, top, right, bottom) in parts of the picture renders only that."""
    r = bpy.context.scene.render
    r.use_border, r.use_crop_to_border = box is not None, False
    if box:
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = box[0], box[2], 1 - box[3], 1 - box[1]
    r.filepath = str(path)
    with quiet():
        bpy.ops.render.render(write_still=True)
    return read(path)


def only_glass():
    """The second look: the glass is white, everything else is black. Together with the first one that says, for every pixel, how
    much of the screen is really seen there, also behind his feet and through his fur."""
    sc = bpy.context.scene
    for q in bpy.data.materials:
        if q.node_tree:
            q.node_tree.nodes.clear()
            e, out = q.node_tree.nodes.new("ShaderNodeEmission"), q.node_tree.nodes.new("ShaderNodeOutputMaterial")
            v = float(q.name.startswith(GLASS))
            e.inputs[0].default_value = (v, v, v, 1)
            q.node_tree.links.new(e.outputs[0], out.inputs[0])
    next(q for q in sc.world.node_tree.nodes if q.type == "BACKGROUND").inputs[1].default_value = 0
    for l in bpy.data.lights:
        l.energy = 0
    c = sc.cycles
    c.use_denoising, c.samples, c.use_adaptive_sampling, c.max_bounces = False, 64, False, 0
    sc.view_settings.view_transform = "Raw"


def soften(a, r):
    """A box of (2r + 1) px, twice in each direction."""
    for axis in (0, 1, 0, 1):
        a = np.moveaxis(a, axis, 0)
        c = np.cumsum(np.concatenate([np.zeros((r + 1, *a.shape[1:]), a.dtype), a, np.zeros((r, *a.shape[1:]), a.dtype)]), 0)
        a = np.moveaxis(c[2 * r + 1 :] - c[: -2 * r - 1], 0, axis) / (2 * r + 1)
    return a


def window(seen, glass, shine=0.42):
    """The picture with its glass taken out. What shines on the glass stays, as a little soft light over the app: without it the
    screen looks like a hole, with too much of it nobody can read the app, and sharp it looks like dirt."""
    rgb, a, M = seen[..., :3], seen[..., 3], glass[..., 1] * (glass[..., 3] > 0)
    q = np.zeros_like(a)
    if shine:
        r = max(3, round(a.shape[1] * 0.02))
        light = np.clip((rgb.max(2) - 0.05) * shine, 0, 0.4) * M
        q = soften(light, r) / np.maximum(soften(M, r), 1e-3)
    out = a * (1 - M) + q * M
    col = (rgb * (a * (1 - M))[..., None] + (q * M)[..., None]) / np.maximum(out, 1e-4)[..., None]
    return np.dstack([np.clip(col, 0, 1), out])


def changed(a, b, much=0.045):
    """The box of what is not the same in two pictures, in px. Single pixels do not count, they are only noise."""
    d = (np.abs(a * np.dstack([a[..., 3:]] * 3 + [np.ones(a.shape[:2])]) - b * np.dstack([b[..., 3:]] * 3 + [np.ones(b.shape[:2])])).max(2) > much).astype(np.float32)
    for axis in (0, 1):
        c = np.cumsum(np.concatenate([np.zeros_like(np.take(d, [0] * 3, axis)), d, np.zeros_like(np.take(d, [0] * 2, axis))], axis), axis)
        d = np.take(c, range(5, c.shape[axis]), axis) - np.take(c, range(0, c.shape[axis] - 5), axis)
    ys, xs = np.nonzero(d > 12)
    if not len(xs):
        return None
    h, w = a.shape[:2]
    # On even px, so that it falls on whole css px at twice the size.
    return max(xs.min() - 6, 0) // 2 * 2, max(ys.min() - 6, 0) // 2 * 2, min(xs.max() + 8, w) // 2 * 2, min(ys.max() + 8, h) // 2 * 2


def save(path, a, quality):
    write(path, a)
    try:
        from PIL import Image
    except ImportError:
        return path.name
    Image.fromarray((np.clip(a, 0, 1) * 255).round().astype(np.uint8)).save(path.with_suffix(".webp"), quality=quality, method=6, alpha_quality=92)
    return path.with_suffix(".webp").name


# ---- the app under it -----------------------------------------------------------------------------------------------------


def solve(w, h, C):
    """The eight numbers that lay a flat w by h on four corners: upper left, upper right, lower right, lower left."""
    A, b = [], []
    for (x, y), (u, v) in zip(((0, 0), (w, 0), (w, h), (0, h)), C):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        b += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(b, float))


def lay(C, w, h, under=2.2):
    """The css for the app: `transform-origin: 0 0; transform: matrix3d(...)`. It goes `under` px of the app further out on
    every side, below the black frame, or a light line shows between the two."""
    m = np.append(solve(w, h, C), 1).reshape(3, 3)
    P = [m @ (x, y, 1) for x, y in ((-under, -under), (w + under, -under), (w + under, h + under), (-under, h + under))]
    a, b, c, d, e, f, g, k = solve(w, h, [(q[0] / q[2], q[1] / q[2]) for q in P])
    t = lambda v: "0" if abs(v) < 1e-9 else f"{v:.10f}".rstrip("0").rstrip(".")
    return f"matrix3d({t(a)}, {t(d)}, 0, {t(g)}, {t(b)}, {t(e)}, 0, {t(k)}, 0, 0, 1, 0, {t(c)}, {t(f)}, 0, 1)"


# A stand-in until the real screen is there: a player, without a word, in the accent of the device.
PLAIN = """<div class="plain"><div class="cover"></div><p></p><p></p><hr><nav><i></i><b></b><i></i></nav></div>"""


def page(name, info, app):
    """A page with all of it in the right order: the app, the picture over it, what changes over that, and what hangs from him."""
    (w, h), (aw, ah) = info["size"], info["app"]
    kind = pathlib.Path(app).suffix.lower() if app else ""
    if kind in (".png", ".jpg", ".jpeg", ".webp", ".avif", ".gif", ".svg"):
        screen = f'<img src="{html.escape(app)}" alt="" style="width: 100%; height: 100%; object-fit: cover; display: block">'
    elif app:
        screen = f'<iframe src="{html.escape(app)}" title="The app" style="width: 100%; height: 100%; border: 0" tabindex="-1"></iframe>'
    else:
        screen = PLAIN
    k = min(aw / 390, ah / 760)          # the plain screen is drawn for a phone
    more = "".join(f'\n    <img class="moment m{i}" src="{q["file"]}" alt="" style="left: {q["left"]:g}px; top: {q["top"]:g}px; width: {q["width"]:g}px; height: {q["height"]:g}px">' for i, q in enumerate(info["moments"], 1))
    tip, line, long, accent = info["points"].get("tip"), "", round(h * 0.30), info.get("accent", "#ffb920")
    if tip:
        line = f'\n    <div class="line" style="left: {tip[0]:g}px; top: {tip[1]:g}px"><span></span><button type="button">Start</button></div>'
    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width">
<title>{html.escape(name)}</title>
<style>
  body {{ margin: 0; min-height: 100vh; display: grid; place-items: center; background: #cfeafb; font: 800 20px/1.2 ui-rounded, "SF Pro Rounded", Nunito, system-ui, sans-serif; color: #12304f }}
  .stage {{ position: relative; width: {w}px; height: {h}px; margin: 40px }}
  .stage > img {{ position: absolute; left: 0; top: 0; width: {w}px; height: {h}px; max-width: none; pointer-events: none }}
  /* The app: always {aw} by {ah}, laid on the glass by the four corners out of {name}.json. */
  .app {{ position: absolute; left: 0; top: 0; width: {aw}px; height: {ah}px; overflow: hidden; border-radius: {info["round"]:g}px; background: linear-gradient({accent} 41%, #fbf7ef 41%); transform-origin: 0 0; transform: {info["css"]} }}
  .plain {{ position: absolute; left: {(aw - 390 * k) / 2:g}px; top: 0; width: 390px; padding: 128px 46px 0; box-sizing: border-box; transform-origin: 0 0; transform: scale({k:g}) }}
  .plain .cover {{ height: 298px; border-radius: 48px; background: radial-gradient(circle, #fbf7ef 24px, {accent} 25px 56px, #17324f 57px 74px, #21466d 75px 92px, #17324f 93px 110px, #2b5a89 111px) }}
  .plain p {{ width: 210px; height: 26px; margin: 40px auto 0; border-radius: 13px; background: #17324f }} .plain p + p {{ width: 130px; height: 18px; margin-top: 14px; opacity: 0.3 }}
  .plain hr {{ height: 10px; margin: 40px 0; border: 0; border-radius: 5px; background: linear-gradient(90deg, #17324f 38%, #ddd5c6 38%) }}
  .plain nav {{ display: flex; justify-content: center; align-items: center; gap: 28px }} .plain i {{ width: 52px; height: 52px; border-radius: 50%; background: #e9e1d2 }}
  .plain nav b {{ width: 86px; height: 86px; border-radius: 50%; background: {accent}; display: grid; place-items: center }} .plain nav b::before {{ content: ""; margin-left: 7px; border: 15px solid transparent; border-left: 24px solid #17324f; border-right: 0 }}
  /* He never moves in parts. These are whole pictures of him that come and go over the first one, on one clock: three breaths, then a look. */
  .stage > .moment {{ opacity: 0 }}
  .stage > .m1 {{ animation: breathe 14s ease-in-out infinite }}
  .stage > .m2 {{ animation: glance 14s step-end infinite }}
  .line {{ position: absolute; width: 0; height: 0; transform-origin: 0 0; animation: hang 2.8s ease-in-out infinite alternate }}
  .line span {{ position: absolute; left: -1px; top: 0; width: 2px; height: {long}px; background: #fff }}
  .line button {{ position: absolute; top: {long}px; left: 0; transform: translateX(-50%); padding: 18px 34px; border: 0; border-radius: 99px; background: #ffc233; color: inherit; font: inherit; box-shadow: 0 14px 26px rgb(18 48 79 / 0.28) }}
  @keyframes breathe {{ 0%, 26%, 52%, 78%, 100% {{ opacity: 0 }} 13%, 39%, 65% {{ opacity: 1 }} }}
  @keyframes glance {{ 0% {{ opacity: 0 }} 80.5% {{ opacity: 1 }} 88% {{ opacity: 0 }} 89% {{ opacity: 1 }} 96%, 100% {{ opacity: 0 }} }}
  @keyframes hang {{ from {{ transform: rotate(-1.3deg) }} to {{ transform: rotate(1.5deg) }} }}
  @media (prefers-reduced-motion: reduce) {{ .stage > .moment, .line {{ animation: none }} }}
</style>
<div class="stage">
    <div class="app" inert>{screen}</div>
    <img src="{info["file"]}" alt="{html.escape(name)}">{more}{line}
</div>
</html>
"""


# ---- all together ---------------------------------------------------------------------------------------------------------


def arguments():
    a = argparse.ArgumentParser(prog="device.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    size = lambda s: tuple(int(k) for k in s.lower().split("x"))
    a.add_argument("what", nargs="?", choices=tuple(DEVICES), default="phone", help="default: phone")
    a.add_argument("--yaw", type=float, default=-22, help="how far it is turned: minus looks to our left, plus to our right, 0 at us (default -22)")
    a.add_argument("--app", help="what is on the screen in the preview: a page or a picture, as seen from the folder of --out (default: a player without words)")
    a.add_argument("--page", help="render nothing: write the page again from this NAME.json, for another --app")
    a.add_argument("--app-size", type=size, help="the size that the app is made for (phone 390x844, tablet 834x1194, monitor 1440x900)")
    a.add_argument("--wide", type=float, help="how wide the screen is on the page, in css px, before it is turned (phone 300, tablet 420, monitor 680)")
    a.add_argument("--card", type=size, help="the size of the picture on the page, like 560x720. Without it: as big as what is in it")
    a.add_argument("--stand", choices=("none", "sand"), default="none", help="what it stands in")
    for name, color, what in (("metal", "#d3dde7", "its edge"), ("back", "#17324f", "its back"), ("accent", "#ffb920", "the key on its right side: the one colour of the product"), ("sand", "#f9e9c6", "the sand")):
        a.add_argument(f"--{name}", default=color, help=f"the colour of {what}")
    a.add_argument("--on", help="the recipe of a mascot who is with it")
    a.add_argument("--at", choices=("top", "left", "right"), default="top", help="where he is: on its upper edge, or next to it on the ground (default top)")
    a.add_argument("--his", type=float, help="how far he is turned. On top: TURN of the recipe, or 20 more than the device, the same way. Next to it: 25, towards the device")
    a.add_argument("--big", type=float, help="how big he is (default: BIG of the recipe, else 0.88; more next to a tablet or a monitor)")
    a.add_argument("--seat", type=float, default=0.24, help="on top: where on the edge, from its middle (default 0.24)")
    a.add_argument("--gap", type=float, default=1.5, help="next to it: how far his middle is from its edge (default 1.5)")
    a.add_argument("--pose", help="a pose of the recipe")
    a.add_argument("--mood", help="his mood")
    a.add_argument("--still", action="store_true", help="only the pose, without the other MOMENTS of the recipe")
    a.add_argument("--draft", action="store_true", help="small and quick")
    a.add_argument("--final", action="store_true", help="clean")
    a.add_argument("--scale", type=float, help="how many px for one css px (draft 1, else 2)")
    a.add_argument("--samples", type=int, help="draft 8, else 24, final 48")
    a.add_argument("--out", default="out", help="folder (default: out)")
    a.add_argument("--name", help="default: phone, or the name of the recipe with -phone")
    a.add_argument("--gpu", action="store_true")
    argv = sys.argv[1:]
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    return a.parse_args(argv)


def main():
    o = arguments()
    if o.page:
        f = pathlib.Path(o.page).resolve()
        info = json.loads(f.read_text(encoding="utf-8"))
        f.with_suffix(".html").write_text(page(info["name"], info, o.app), encoding="utf-8")
        return print(f.with_suffix(".html"))
    stem, r = recipe(o.on) if o.on else (None, None)
    d = o.device = DEVICES[o.what]
    o.app_size, o.wide = o.app_size or d["app"], o.wide or d["wide"]
    o.scale = o.scale or (1 if o.draft else 2)
    o.samples = o.samples or (8 if o.draft else 48 if o.final else 24)
    o.detail = 0.45 if o.draft else 1.0
    if o.his is None:
        o.his = math.copysign(getattr(r, "TURN", abs(o.yaw) + 20), o.yaw or -1) if o.at == "top" else -25.0 if o.at == "right" else 25.0
    o.big = o.big or getattr(r, "BIG", 0.88) * d["big"]
    if r and o.at == "top" and o.yaw * o.his < 0:
        print(f"NOTE the {o.what} looks to one side ({o.yaw:g}) and he to the other ({o.his:g}). What he sits on and he look the same way", flush=True)
    if r and o.at != "top" and o.his * (1 if o.at == "right" else -1) > 0:
        print(f"NOTE he stands on the {o.at} and looks away from the {o.what} ({o.his:g}). Turn him towards it", flush=True)
    name, out = o.name or (f"{stem}-{o.what}" if stem else o.what), pathlib.Path(o.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    many = getattr(r, "MOMENTS", [{}]) if r and not o.still else [{}]
    H = o.app_size[1] / 100
    view, seen, first, t = View(o, 24.0 * max(o.app_size) / 844, H * (0.60 if r and o.at == "top" else 0.50)), {}, None, time.time()
    info = dict(name=name, accent=o.accent, moments=[])
    for i, act in enumerate(many):
        m, s, C, round_, points = scene(o, r, dict(act), seen, view)
        for n in m.notes:
            print("NOTE", n, flush=True)
        path, box = out / (f"{name}.png" if not i else f"{name}-{i}.png"), None
        if i:
            # Only where he is: the device is the same in all of them.
            f = view.film(np.concatenate(m.tips))
            x0, x1, y0, y1 = view.frame
            box = [float(np.clip(k, 0, 1)) for k in ((f[:, 0].min() - 0.2 - x0) / (x1 - x0), (y1 - f[:, 1].max() - 0.2) / (y1 - y0), (f[:, 0].max() + 0.2 - x0) / (x1 - x0), (y1 - f[:, 1].min() + 0.2) / (y1 - y0))]
        beauty = shoot(path, box)
        only_glass()
        mask = shoot(path.with_name(f".{path.name}"), box)
        path.with_name(f".{path.name}").unlink()
        a = window(beauty, mask, 0.42 if not i else 0)
        if not i:
            first = window(beauty, mask, 0)          # what comes over it later has no light on the glass, or that would be there twice
            (w, h), (aw, ah) = view.size, o.app_size
            info.update(size=[w, h], scale=o.scale, file=save(path, a, 84), app=[aw, ah], round=round(round_ * aw / o.wide, 1), corners=C, css=lay(C, aw, ah, 1.7 * aw / o.wide), points=points, yaw=o.yaw, his=o.his if r else None)
            if max(a[0, :, 3].max(), a[-1, :, 3].max(), a[:, 0, 3].max(), a[:, -1, 3].max()) > 0.02 and not o.card:
                print("NOTE something touches the edge of the picture: it is cut off there", flush=True)
        else:
            h, w = a.shape[:2]
            whole = first.copy()
            v0, v1, u0, u1 = round(box[1] * h), round(box[3] * h), round(box[0] * w), round(box[2] * w)
            whole[v0:v1, u0:u1] = a[v0:v1, u0:u1]
            b = changed(first, whole)
            if b is None:
                print(f"NOTE moment {i} is the same as the first one", flush=True)
                continue
            k = o.scale
            info["moments"].append(dict(file=save(path, whole[b[1] : b[3], b[0] : b[2]], 86), act=act, left=b[0] / k, top=b[1] / k, width=(b[2] - b[0]) / k, height=(b[3] - b[1]) / k))
        print(f"{path}  {' '.join(f'{k}={v}' for k, v in act.items()) or 'the pose'}  {m.hairs // 1000}k hairs  {time.time() - t:.0f} s", flush=True)
        t = time.time()
    (out / f"{name}.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    (out / f"{name}.html").write_text(page(name, info, o.app), encoding="utf-8")
    print(f"{out / name}.html  {info['size'][0]} x {info['size'][1]} css px, screen {info['css']}")


if __name__ == "__main__":
    main()
