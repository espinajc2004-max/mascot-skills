"""Takes a mascot apart for a page that moves it: every part as a picture of its own, and its face in every mood. The
pictures all have the same frame. publish.py cuts them out, packs them and writes the rig."""
import json
import pathlib

import bpy
import numpy as np


def _bounds(s, obs):
    """The box round some objects, in units of the film."""
    P = []
    for o in obs:
        co = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", co)
        M = np.array(o.matrix_world)
        P.append(co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
    f = s.film(np.concatenate(P))
    return np.array([f[:, 0].min(), f[:, 0].max(), f[:, 1].min(), f[:, 1].max()])


def _weights(s, part, nx=30, ny=26):
    """How much every place of the picture goes along with an arm that bends: not at all on the body, all the way at the
    hand, and little by little in between. On a grid over the frame, and over everything that an arm can reach."""
    m = s.m
    limbs = {n: l for n, l in m.limbs.items() if l["part"] == part}
    if not limbs:
        return None
    names = list(limbs)
    x0, x1, y0, y1 = s.frame
    box = [x0, x1, y0, y1]
    for l in limbs.values():
        a, b = s.film([l["pin"], l["tip"]])
        r = float(np.linalg.norm(b - a)) + l["r"] * 1.6
        box = [min(box[0], a[0] - r), max(box[1], a[0] + r), min(box[2], a[1] - r), max(box[3], a[1] + r)]
    P, W = [], []
    for p, q in m.roots:
        if p == part:
            P.append(q)
            W.append(np.stack([_goes(limbs[n], q) for n in names], 1))
    for o in s.things():
        if o["part"] == part and o.type == "MESH" and o["hard"] and not o["face"]:
            co = np.empty(len(o.data.vertices) * 3)
            o.data.vertices.foreach_get("co", co)
            M = np.array(o.matrix_world)
            q = (co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])[::4]
            P.append(q)
            # A body without fur is one of these; a seed or a horn is too far from every limb to go along.
            W.append(np.stack([_goes(limbs[n], q) for n in names], 1))
    P, W = np.concatenate(P), np.concatenate(W)
    film, deep = s.film(P), (P - s.at) @ s.way
    gx, gy = (box[1] - box[0]) / (nx - 1), (box[3] - box[2]) / (ny - 1)
    i, j = np.rint((film[:, 0] - box[0]) / gx).astype(int), np.rint((box[3] - film[:, 1]) / gy).astype(int)
    ok = (i >= 0) & (i < nx) & (j >= 0) & (j < ny)
    k, W, deep = (j * nx + i)[ok], W[ok], deep[ok]
    # Only what is in front counts.
    front = np.full(nx * ny, -1e9)
    np.maximum.at(front, k, deep)
    near = deep > front[k] - 0.35
    k, W = k[near], W[near]
    many = np.bincount(k, minlength=nx * ny)
    G = np.stack([np.bincount(k, W[:, n], nx * ny) for n in range(len(names))], 1) / np.maximum(many, 1)[:, None]
    known = many > 2
    # Where there is nothing, something in between: so nothing tears.
    G, known = G.reshape(ny, nx, -1), known.reshape(ny, nx)
    F = np.where(known[..., None], G, 0)
    for _ in range(900):
        E = np.pad(F, ((1, 1), (1, 1), (0, 0)), "edge")
        F = np.where(known[..., None], G, (E[:-2, 1:-1] + E[2:, 1:-1] + E[1:-1, :-2] + E[1:-1, 2:]) / 4)
    # And no steps.
    for _ in range(2):
        E = np.pad(F, ((1, 1), (1, 1), (0, 0)), "edge")
        F = F * 0.5 + (E[:-2, 1:-1] + E[2:, 1:-1] + E[1:-1, :-2] + E[1:-1, 2:]) / 8
    w, h = x1 - x0, y1 - y0
    at = lambda p: [round(float((p[0] - x0) / w), 4), round(float((y1 - p[1]) / h), 4)]
    digits = "0123456789abcdefghijklmnopqrstuvwxyz"
    return dict(
        grid=[nx, ny],
        box=[*at((box[0], box[3])), *at((box[1], box[2]))],
        limbs=[dict(name=n, pin=at(s.film([limbs[n]["pin"]])[0]), tip=at(s.film([limbs[n]["tip"]])[0]), w="".join(digits[int(round(v * 35))] for v in np.clip(F[..., c], 0, 1).ravel())) for c, n in enumerate(names)],
    )


def _goes(l, P):
    """From 0 on the body to 1 a hand's width outside it, but only on the limb."""
    out, on = l["core"].d(P), l["shape"].d(P)
    t = np.clip((out + 0.06) / 0.4, 0, 1)
    return t * t * (3 - 2 * t) * np.clip(1.5 - on / 0.14, 0, 1)


def take_apart(s, folder, moods, name):
    """`s` is an open Studio."""
    m, folder = s.m, pathlib.Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.png"):
        old.unlink()
    things = s.things()
    made = [p for p in m.order if any(o["part"] == p and not o["face"] for o in things)]
    kids = {p: [q for q in made if m.on.get(q) == p] for p in made}

    def only(seen, shade=(), hole=False):
        for o in s.things():
            mine = o["part"] in seen and not o["face"]
            o.is_holdout = hole and not mine and not o["face"]
            o.visible_camera = mine or o.is_holdout
            o.hide_render = not (mine or o.is_holdout or (o["part"] in shade and not o["face"]))

    # Nothing is worked out where there is nothing: every part only gets the piece of the picture that it is in.
    room = {p: _bounds(s, [o for o in things if o["part"] == p and not o["face"] and o.type == "MESH"]) + np.array([-1, 1, -1, 1]) * 0.3 for p in made}
    bare = {}
    for p in made:
        # What a part has on throws its shade on it. Without that as well, for when it lifts off.
        on_top = [q for q in kids[p] if q not in m.under]
        only([p], on_top, p in m.cuts)
        s.shoot(folder / f"{p}.png", room[p])
        if on_top:
            b = np.array([room[q] for q in on_top])
            only([p])
            s.shoot(folder / f"{p}.bare.png", (b[:, 0].min(), b[:, 1].max(), b[:, 2].min(), b[:, 3].max()))
            bare[p] = on_top
    only([])
    # The face: the same eyes and mouth in every mood, with nothing else in the picture.
    face, boxes = {}, {}
    if m.faces:
        for mood in moods:
            m.make_face(mood)
            bpy.context.view_layer.update()
            for o in s.things():
                if o["face"]:
                    x = _bounds(s, [o])
                    b = boxes.get(o["face"])
                    boxes[o["face"]] = x if b is None else np.array([min(b[0], x[0]), max(b[1], x[1]), min(b[2], x[2]), max(b[3], x[3])])
        boxes = {k: b + np.array([-1, 1, -1, 1]) * 0.035 for k, b in boxes.items()}
        for mood in moods:
            m.make_face(mood)
            bpy.context.view_layer.update()
            s.relight(s.big)
            for which, b in boxes.items():
                for o in s.things():
                    # A lid hides what is behind it here as well.
                    o.is_holdout = bool(o.get("lid"))
                    o.visible_camera = o["face"] == which or o.is_holdout
                    # Fur takes long, and all it would do here is dull the light in his eyes.
                    o.hide_render = bool(o["face"] != which and (o.type == "CURVES" or o["face"]))
                f = f"face.{which}.{mood}.png"
                s.shoot(folder / f, b)
                face.setdefault(which, {})[mood] = f
    x0, x1, y0, y1 = s.frame
    pc = lambda p: [round(p[0] / s.size[0] * 100, 2), round(p[1] / s.size[1] * 100, 2)]
    box = lambda b: [round(v, 3) for v in ((b[0] - x0) * s.px, (y1 - b[3]) * s.px, (b[1] - x0) * s.px, (y1 - b[2]) * s.px)]
    rig = dict(
        name=name,
        size=s.size,
        ground=pc(s.spot((0, 0, 0)))[1],
        floats=bool(np.concatenate(m.tips)[:, 2].min() > 0.12),
        parts=[dict(name=p, on=m.on.get(p), under=p in m.under, pin=pc(s.spot(m.pins[p])), file=f"{p}.png", **({"bare": f"{p}.bare.png", "worn": bare[p]} if p in bare else {}), **({"with": m.along[p]} if p in m.along else {}), **({"bend": b} if (b := _weights(s, p)) else {})) for p in made],
        face=dict(on=m.faces[0].part, pieces={k: dict(box=box(boxes[k]), moods=face[k]) for k in ("left", "right", "mouth") if k in face}) if face else None,
    )
    (folder / "parts.json").write_text(json.dumps(rig, indent=1), encoding="utf-8")
