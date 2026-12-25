"""Makes light pictures for the web out of renders.

    python publish.py out/duck.png --to public/mascots               duck-480.webp, duck-960.webp and the <img> for them
    python publish.py out/duck-parts --to public/mascots             duck.webp, duck.json and duck-still.webp, for a puppet
    python publish.py out/duck-wave-film --to public/mascots         duck-wave.webp, a picture that moves by itself, its still, and a sheet to check it
    python publish.py out/duck.png --to public --icon "#ffcf26"      favicon.ico, apple-touch-icon.png and icon-512.png

Every picture gets as much quality as fits in its budget (--kb), and what does not fit is said out loud.
"""
import argparse
import io
import json
import pathlib
import sys

try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:
    sys.exit("Pillow and numpy are not here yet. Run: python doctor.py")


def load(path):
    return np.asarray(Image.open(path).convert("RGBA")).astype(np.float32)


def resize(a, w, h):
    """Smaller, without the dark or light seams that a clear background leaves behind."""
    if (a.shape[1], a.shape[0]) == (w, h):
        return a
    k = a[..., 3:] / 255
    pm = np.dstack([a[..., :3] * k, a[..., 3:]])
    pm = np.dstack([np.asarray(Image.fromarray(pm[..., i]).resize((w, h), Image.LANCZOS)) for i in range(4)])
    al = np.clip(pm[..., 3], 0, 255)
    return np.dstack([np.clip(pm[..., :3] / np.maximum(al / 255, 1e-4)[..., None], 0, 255), al])


def picture(a):
    a = a.round().clip(0, 255).astype(np.uint8)
    a[a[..., 3] < 2] = 0
    return Image.fromarray(a, "RGBA")


def fit(im, kb, best=84, worst=46):
    """The best WebP that is not bigger than `kb`: (bytes, quality)."""
    q, last = best, None
    while True:
        b = io.BytesIO()
        im.save(b, "WEBP", quality=q, alpha_quality=max(60, min(90, q + 8)), method=6)
        last = b.getvalue()
        if len(last) <= kb * 1024 or q <= worst:
            return last, q
        q -= 6


def save(im, path, kb):
    data, q = fit(im, kb)
    path.write_bytes(data)
    size = len(data) / 1024
    print(f"{path}  {im.width} x {im.height}  {size:.1f} KB  quality {q}" + (f"  OVER its {kb:g} KB: make it smaller, or allow more with --kb" if size > kb else ""))
    return size


def cut(a, pad=1):
    """Without its empty edges: (picture, x, y)."""
    ys, xs = np.where(a[..., 3] >= 2)
    if not len(xs):
        return None
    x0, x1, y0, y1 = max(0, xs.min() - pad), min(a.shape[1], xs.max() + 1 + pad), max(0, ys.min() - pad), min(a.shape[0], ys.max() + 1 + pad)
    return a[y0:y1, x0:x1], int(x0), int(y0)


def pack(sizes):
    """All pieces in one picture, on shelves, the tallest first; the width that wastes least."""

    def shelves(width):
        x = y = high = 0
        at = {}
        for n, (w, h) in sorted(sizes.items(), key=lambda k: -k[1][1]):
            if x + w > width:
                x, y, high = 0, y + high + 2, 0
            at[n] = (x, y)
            x, high = x + w + 2, max(high, h)
        return at, y + high

    widest = max(w for w, _ in sizes.values())
    total = sum(w + 2 for w, _ in sizes.values())
    w, (at, h) = min(((w, shelves(w)) for w in range(widest, max(total, widest + 1), 4)), key=lambda k: k[0] * k[1][1] * (1 + 0.15 * abs(k[0] - k[1][1]) / max(k[0], k[1][1])))
    return at, w, h


def blur(a, s):
    return np.asarray(Image.fromarray(a.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s))).astype(np.float32)


def puppet(folder, to, size, kb):
    rig = json.loads((folder / "parts.json").read_text(encoding="utf-8"))
    W, H = rig["size"]
    k = min(1, size / max(W, H))
    w, h = round(W * k), round(H * k)
    get = lambda f: resize(load(folder / f), w, h)
    whole = {p["name"]: get(p["file"]) for p in rig["parts"]}
    for p in rig["parts"]:
        if "bare" not in p:
            continue
        # What it has on throws shade on it; but below that, where it only shows when that moves, there is none.
        a, bare = whole[p["name"]], get(p["bare"])
        over = np.max([whole[q][..., 3] for q in p["worn"]], 0).clip(0, 255).astype(np.uint8)
        r = max(2, round(0.011 * max(w, h)))
        m = blur(np.asarray(Image.fromarray(over).filter(ImageFilter.MaxFilter(2 * r + 1))), r) / 255
        shade = ((1 - m) * 0.72)[..., None]
        shade = np.where(bare[..., 3:] > 0, shade, 1)
        mixed = a * shade + bare * (1 - shade)
        mixed[..., 3] = np.maximum(a[..., 3], bare[..., 3])
        whole[p["name"]] = mixed
    pieces, places = {}, {}

    def put(name, a):
        c = cut(a)
        if c:
            pieces[name], *places[name] = c

    for n, a in whole.items():
        put(n, a)
    still = [n for n in whole]
    if rig["face"]:
        for which, f in rig["face"]["pieces"].items():
            for mood, file in f["moods"].items():
                a = get(file)
                # The soft dark line that a thing leaves where it sits in fur.
                al = a[..., 3] / 255
                rim = np.clip(blur(a[..., 3], max(0.8, 0.0042 * max(w, h))) / 255 * 1.2, 0, 1) * 0.3 * (1 - al)
                A = al + rim
                rgb = (a[..., :3] * al[..., None] + np.array([30, 12, 34.0]) * rim[..., None]) / np.maximum(A, 1e-4)[..., None]
                key = f"{which}.{mood}"
                put(key, np.dstack([rgb, A * 255]))
                # A face can have no mouth at rest but laugh in another mood.
                # Keep the mood addressable without borrowing another expression.
                if key not in pieces:
                    pieces[key] = np.zeros((1, 1, 4), dtype=np.float32)
                    places[key] = [0, 0]
    sizes = {n: (a.shape[1], a.shape[0]) for n, a in pieces.items()}
    # The same mouth in two moods only once.
    same = {}
    for n in list(pieces):
        for o in same.values():
            if n != o and pieces[n].shape == pieces[o].shape and places[n] == places[o] and np.abs(pieces[n] - pieces[o]).mean() < 1.2:
                same[n] = o
                sizes.pop(n)
                break
        else:
            same[n] = n
    at, sw, sh = pack(sizes)
    sheet = np.zeros((sh, sw, 4), np.float32)
    for n, (x, y) in at.items():
        a = pieces[n]
        sheet[y : y + a.shape[0], x : x + a.shape[1]] = a
    where = lambda n: [*at[same[n]], *sizes[same[n]], *places[n]]
    name = rig["name"]
    out = dict(
        name=name,
        src=f"{name}.webp",
        still=f"{name}-still.webp",
        frame=[w, h],
        sheet=[sw, sh],
        ground=rig["ground"],
        **({"floats": True} if rig.get("floats") else {}),
        parts=[dict(name=p["name"], pin=p["pin"], cut=where(p["name"]), **({"on": p["on"]} if p["on"] else {}), **({"under": True} if p["under"] else {}), **({"with": p["with"]} if "with" in p else {}), **({"bend": p["bend"]} if "bend" in p else {})) for p in rig["parts"]],
        face=dict(on=rig["face"]["on"], pieces={q: {mood: where(f"{q}.{mood}") for mood in f["moods"]} for q, f in rig["face"]["pieces"].items()}) if rig["face"] else None,
    )
    to.mkdir(parents=True, exist_ok=True)
    total = save(picture(sheet), to / out["src"], kb)
    # All of it in one, calm: what is there before the script is, and for who does not want movement.
    order = []

    def walk(p):
        kids = [q for q in out["parts"] if q.get("on") == p]
        for q in kids:
            if q.get("under"):
                walk(q["name"])
        order.append(p)
        if out["face"] and out["face"]["on"] == p:
            order.extend(f"{q}.{next(iter(f))}" for q, f in out["face"]["pieces"].items())
        for q in kids:
            if not q.get("under"):
                walk(q["name"])

    for p in out["parts"]:
        if not p.get("on"):
            walk(p["name"])
    all_ = Image.new("RGBA", (w, h))
    for n in order:
        all_.alpha_composite(picture(pieces[same[n]]), tuple(places[n]))
    total += save(all_, to / out["still"], kb * 0.6)
    text = json.dumps(out, separators=(",", ":"))
    (to / f"{name}.json").write_text(text, encoding="utf-8")
    print(f"{to / (name + '.json')}  {len(text) / 1024:.1f} KB  parts: {', '.join(still)}")
    print(f"{total:.0f} KB in all")


def stills(path, to, sizes, kb):
    a = load(path)
    got = cut(a, 2)
    a = got[0]
    to.mkdir(parents=True, exist_ok=True)
    made = []
    for s in sorted(sizes):
        k = min(1, s / max(a.shape[:2]))
        w, h = round(a.shape[1] * k), round(a.shape[0] * k)
        f = to / f"{path.stem}-{s}.webp"
        save(picture(resize(a, w, h)), f, kb * (s / 960) ** 1.5)
        made.append((f.name, w, h))
        if k == 1 and s > max(a.shape[:2]):
            print(f"  the render is only {max(a.shape[:2])} px: render it bigger for more")
            break
    f, w, h = made[-1]
    print("\n" + f'<img src="/{to.name}/{f}" srcset="{", ".join(f"/{to.name}/{n} {x}w" for n, x, _ in made)}" sizes="(max-width: 600px) 60vw, 480px" width="{w}" height="{h}" alt="" decoding="async">')


def pose_of(a, info, up=0, wide=1, tall=1, lean=0, k=1):
    """The whole of it, pushed, stretched or leaned about the point where it stands. This is all that may be done to a finished
    picture: never to a part of it."""
    if not up and wide == tall == 1 and not lean:
        return a
    c, s = np.cos(np.radians(lean)), np.sin(np.radians(lean))
    R, at = np.array([[c * wide, -s * tall], [s * wide, c * tall]]), np.array(info["ground"], float) * k
    B = np.linalg.inv(R)
    o = at - B @ (at - np.array([0, up * info["px"] * k]))
    al = a[..., 3:] / 255
    pm = np.dstack([a[..., :3] * al, a[..., 3:]])
    way = (B[0, 0], B[0, 1], o[0], B[1, 0], B[1, 1], o[1])
    pm = np.dstack([np.asarray(Image.fromarray(pm[..., i]).transform((a.shape[1], a.shape[0]), Image.AFFINE, way, Image.BICUBIC)) for i in range(4)])
    al = np.clip(pm[..., 3], 0, 255)
    return np.dstack([np.clip(pm[..., :3] / np.maximum(al / 255, 1e-3)[..., None], 0, 255), al])


def film(folder, to, size, kb, strip):
    """The moments of a film in the order in which they are played, as one picture that moves by itself."""
    info = json.loads((folder / "film.json").read_text(encoding="utf-8"))
    k = min(1, size / max(info["size"]))
    w, h = (round(v * k) for v in info["size"])
    a = [resize(load(folder / f), w, h) for f in info["files"]]
    steps = [(int(i), int(ms), *(list(more) + [0, 1, 1, 0][len(more):])) for i, ms, *more in info["play"]]
    if any(i >= len(a) for i, *_ in steps):
        sys.exit(f"play asks for moment {max(i for i, *_ in steps)}, and the last one is {len(a) - 1}")
    ims = [pose_of(a[i], info, *more, k=k) for i, _, *more in steps]
    seen = np.max([b[..., 3] for b in ims], 0) >= 2
    ys, xs = np.where(seen.any(1))[0], np.where(seen.any(0))[0]
    if ys[0] == 0 or xs[0] == 0 or ys[-1] == h - 1 or xs[-1] == w - 1:
        print("NOTE it touches the edge of its picture, so something is cut off. Give it more room, or let it jump less high")
    x0, x1, y0, y1 = max(0, xs[0] - 1), min(w, xs[-1] + 2), max(0, ys[0] - 1), min(h, ys[-1] + 2)
    ims = [picture(b[y0:y1, x0:x1]) for b in ims]
    name, W, H = info["name"], int(x1 - x0), int(y1 - y0)
    to.mkdir(parents=True, exist_ok=True)
    q, file = 84, to / f"{name}.webp"
    while True:
        b = io.BytesIO()
        ims[0].save(b, "WEBP", save_all=True, append_images=ims[1:], duration=[ms for _, ms, *_ in steps], loop=0 if info["loop"] else 1, quality=q, alpha_quality=max(60, min(90, q + 8)), method=4, kmin=0, kmax=0)
        if len(b.getvalue()) <= kb * 1024 or q <= 50:
            break
        q -= 6
    file.write_bytes(b.getvalue())
    big = len(b.getvalue()) / 1024
    print(f"{file}  {W} x {H}  {len(steps)} steps, {len(a)} moments, {sum(s[1] for s in steps)} ms  {big:.0f} KB  quality {q}" + (f"  OVER its {kb:g} KB: a smaller --size, fewer steps, or allow more with --kb" if big > kb else ""))
    save(ims[0], to / f"{name}-still.webp", max(24, kb * 0.25))
    at, hits = 0, []
    for i, ms, *_ in steps:
        if i == info.get("hit") and (not hits or at != hits[-1][1]):
            hits.append([at, at + ms])
        elif i == info.get("hit"):
            hits[-1][1] = at + ms
        at += ms
    ground = [round((info["ground"][0] * k - x0) / W, 4), round((info["ground"][1] * k - y0) / H, 4)]
    rig = dict(name=name, src=file.name, still=f"{name}-still.webp", frame=[W, H], ground=ground, ms=at, loop=info["loop"], hits=[a_ for a_, _ in hits])
    if strip:
        rig["strip"] = f"{name}-strip.webp"
        strip_of(a, steps, info, to, name, k, (x0, x1, y0, y1), kb, at, hits)
    (to / f"{name}.json").write_text(json.dumps(rig, separators=(",", ":")), encoding="utf-8")
    if hits:
        print("it hits after", " and ".join(str(a_) for a_, _ in hits), "ms: let sound, light and buzzing start there")
    check(a, steps, ims, folder / "check.png", info)
    src = f"/{to.name}/{name}"
    print(f'''
<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="{src}-still.webp">
  <img src="{src}.webp" width="{W}" height="{H}" alt="" decoding="async">
</picture>''')


def strip_of(a, steps, info, to, name, k, box, kb, all_ms, hits):
    """The same for a page that has to keep step with it: all moments next to each other, and CSS that shows one at a time. The
    picture and whatever else moves on the page then run on one clock."""
    x0, x1, y0, y1 = box
    n, W, H = len(a), int(x1 - x0), int(y1 - y0)
    if W * n > 16383:
        sys.exit(f"{n} moments of {W} px are {W * n} px side by side, and a WebP ends at 16383. Use a smaller --size.")
    save(picture(np.concatenate([b[y0:y1, x0:x1] for b in a], 1)), to / f"{name}-strip.webp", kb)
    gx, gy = (info["ground"][0] * k - x0) / W * 100, (info["ground"][1] * k - y0) / H * 100
    show, whole, at = [], [], 0
    for j, (i, ms, up, wide, tall, lean) in enumerate(steps):
        t = f"{at / all_ms * 100:.4g}%" + (", 100%" if j == len(steps) - 1 else "")
        show.append(f"  {t} {{ transform: translateX({-100 * i / n:.5g}%) }}")
        whole.append(f"  {t} {{ transform: translateY({-up * info['px'] * k / H * 100:.4g}%) rotate({lean:g}deg) scale({wide:g}, {tall:g}) }}")
        at += ms
    go = f".{name}" if info["loop"] else f".{name}.go"
    run = f"{all_ms}ms step-end {'infinite' if info['loop'] else 'both'}"
    css = f"""/* {n} moments, {all_ms} ms. {"It hits after " + " and ".join(str(a_) for a_, _ in hits) + " ms." if hits else ""} */
.{name} {{ position: relative; overflow: hidden; aspect-ratio: {W} / {H}; transform-origin: {gx:.4g}% {gy:.4g}%{"; --hit: %dms" % hits[0][0] if hits else ""} }}
.{name} > img {{ position: absolute; left: 0; top: 0; width: {100 * n}%; max-width: none; height: 100% }}
{go} {{ animation: {name}-whole {run} }}
{go} > img {{ animation: {name}-show {run} }}
@keyframes {name}-show {{
{chr(10).join(show)}
}}
@keyframes {name}-whole {{
{chr(10).join(whole)}
}}
@media (prefers-reduced-motion: reduce) {{ {go}, {go} > img {{ animation: none }} }}
"""
    (to / f"{name}.css").write_text(css, encoding="utf-8")
    print(f'{to / (name + ".css")}   <div class="{name}" style="width: {round(W / 2)}px"><img src="/{to.name}/{name}-strip.webp" alt=""></div>')


def check(a, steps, ims, path, info):
    """What is easy to miss in a film while it runs, next to each other: every step; the place that moves most, big; and what is
    not the same as at rest. Look at it before you say that it is good."""
    pm = [b[..., :3] * b[..., 3:] / 255 + 238 * (1 - b[..., 3:] / 255) for b in a]
    diff = [np.abs(b - pm[0]).max(-1) for b in pm]
    much = np.max(diff, 0) > 24
    high = 210
    small = [Image.alpha_composite(Image.new("RGBA", im.size, "#dcebf7"), im).convert("RGB") for im in ims]
    small = [im.resize((max(1, round(im.width * high / im.height)), high), Image.LANCZOS) for im in small]
    wide = small[0].width
    rows = [small[i:i + 8] for i in range(0, len(small), 8)]
    h, w = pm[0].shape[:2]
    if much.any():
        ys, xs = np.where(much)
        # The joint: where the part that moves meets the part that does not.
        cx, cy = int(np.median(xs)), int(np.median(ys))
        r = max(20, round(0.2 * max(w, h)))
        box = (max(0, min(w - 2 * r, cx - r)), max(0, min(h - 2 * r, cy - r)))
        near = [Image.fromarray(b.astype(np.uint8)).crop((*box, box[0] + 2 * r, box[1] + 2 * r)).resize((high, high), Image.LANCZOS) for b in pm]
        rows += [near[i:i + 8] for i in range(0, len(near), 8)]
        heat = [Image.fromarray(np.clip(255 - d * 3, 0, 255).astype(np.uint8)).convert("RGB").resize((max(1, round(w * high / h)), high)) for d in diff]
        rows += [heat[i:i + 8] for i in range(0, len(heat), 8)]
    sheet = Image.new("RGB", (max(sum(i.width + 4 for i in r) for r in rows), sum(high + 4 for _ in rows)), "#ffffff")
    y = 0
    for r in rows:
        x = 0
        for i in r:
            sheet.paste(i, (x, y))
            x += i.width + 4
        y += high + 4
    sheet.save(path)
    print(f"{path}  look at it: every step, the place that moves most, and in grey what is not as it is at rest")
    # In numbers, what an eye finds unpleasant without knowing why.
    unit = info["px"] * w / info["size"][0]
    for d, i in zip(diff[1:], range(1, len(diff))):
        soft = ((d > 6) & (d < 40)).mean() / max((d >= 40).mean(), 1e-4)
        if (d > 6).mean() > 0.02 and soft > 6:
            print(f"NOTE moment {i}: much of the picture is a little different from the one at rest. That shimmers. Render the film again as one, with the same light and size")
    order = [i for i, *_ in steps]
    for p, q in zip(order, order[1:] + order[:1]):
        if p == q:
            continue
        both = np.abs(pm[p] - pm[q]).max(-1) > 60
        far = np.sqrt(both.sum()) / unit
        if far > 1.15:
            print(f"NOTE from moment {p} to {q} is a big step ({far:.1f}). If it looks like a jump and not like a hit, put a moment between them")


def few_colours(im):
    """The same with 256 colours, mixed where there are too few: a quarter of the weight, and fur hides the dots."""
    im = im.convert("RGB")
    return im.quantize(palette=im.quantize(256, method=Image.Quantize.MAXCOVERAGE), dither=Image.Dither.FLOYDSTEINBERG)


def icons(path, to, color):
    """Its face, big, on a tile."""
    im = Image.open(path).convert("RGBA")
    info = path.with_suffix(".json")
    face = json.loads(info.read_text(encoding="utf-8")).get("face") if info.exists() else None
    if face:
        x, y, r = face
        box = (x - r, y - r, x + r, y + r)
    else:
        x0, y0, x1, y1 = im.getbbox()
        s = x1 - x0
        box = (x0, y0, x1, y0 + s)
    face = im.crop(tuple(map(round, box))).resize((1024, 1024), Image.LANCZOS)
    tile = Image.new("RGBA", (1024, 1024), color)
    tile.alpha_composite(face)
    mask = Image.new("L", (1024, 1024))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 1023, 1023), 230, fill=255)
    soft = tile.copy()
    soft.putalpha(mask)
    to.mkdir(parents=True, exist_ok=True)
    small = lambda i, s: i.resize((s, s), Image.LANCZOS)
    few_colours(small(tile, 180)).save(to / "apple-touch-icon.png", optimize=True)
    few_colours(small(tile, 512)).save(to / "icon-512.png", optimize=True)
    small(soft, 48).save(to / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)], append_images=[small(soft, 32), small(soft, 16)])
    for n in ("favicon.ico", "apple-touch-icon.png", "icon-512.png"):
        print(f"{to / n}  {(to / n).stat().st_size / 1024:.1f} KB")


def main():
    a = argparse.ArgumentParser(prog="publish.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("what", type=pathlib.Path, help="a .png, or a folder that --film or --taken-apart made")
    a.add_argument("--to", type=pathlib.Path, default=pathlib.Path("public/mascots"))
    a.add_argument("--sizes", default="480,960", help="for a picture: its longest side, in pixels, for every size")
    a.add_argument("--size", type=int, default=720, help="for a film or a puppet: twice as many pixels as it is ever big on the page")
    a.add_argument("--kb", type=float, help="budget: 300 for a film, 80 for a picture of 960 px or for the parts of a puppet")
    a.add_argument("--icon", metavar="COLOUR", help="make icons, its face on this colour")
    a.add_argument("--strip", action="store_true", help="for a film: also as moments side by side with their CSS, when the page has to keep step with it")
    o = a.parse_args()
    if not o.what.exists():
        sys.exit(f"there is no {o.what}")
    if o.what.is_dir() and (o.what / "film.json").exists():
        return film(o.what, o.to, o.size, o.kb or 300, o.strip)
    o.kb = o.kb or 80
    if o.what.is_dir():
        puppet(o.what, o.to, o.size, o.kb)
    elif o.icon:
        icons(o.what, o.to, o.icon)
    else:
        stills(o.what, o.to, [int(s) for s in o.sizes.split(",")], o.kb)


if __name__ == "__main__":
    main()
