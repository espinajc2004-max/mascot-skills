"""Renders a mascot from its recipe.

    python render.py recipes/duck.py --draft             a quick look (about 15 seconds)
    python render.py recipes/duck.py --final             the picture to use
    python render.py recipes/duck.py --around            from the front, turned, from the side and from above, in one picture
    python render.py recipes/duck.py --moods             all of its moods, for stickers
    python render.py recipes/duck.py --taken-apart       in parts, for a mascot that moves on a page
    python render.py recipes/tugtog.py --film clash     a movement: every moment of it the whole mascot, through one camera

With Blender instead of the bpy module: blender -b -P render.py -- recipes/duck.py --draft
"""
import argparse
import importlib.util
import json
import pathlib
import sys
import time
import traceback

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def arguments():
    a = argparse.ArgumentParser(prog="render.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("recipe", help="a .py file with build(m, pose)")
    a.add_argument("--out", default="out", help="folder for the pictures (default: out)")
    a.add_argument("--name", help="what the pictures are called (default: the name of the recipe)")
    a.add_argument("--draft", action="store_true", help="small, few samples, thin fur: only to look at the design")
    a.add_argument("--final", action="store_true", help="big and clean")
    a.add_argument("--size", type=int, help="pixels along the longest side (draft 480, else 900, final 1600)")
    a.add_argument("--samples", type=int, help="draft 8, else 14, final 22: the denoiser does the rest, and more is only slower")
    a.add_argument("--around", action="store_true", help="four small views in one picture: front, turned, side, above. The arrow on the ground is his front: nose, hands and toes go the same way as it does, and what he uses is on that side of him, in all four")
    a.add_argument("--pose", help="a pose that the recipe knows; several with commas")
    a.add_argument("--mood", help="calm, cheer, happy, wow, wink, sleepy, sad, grumpy; several with commas")
    a.add_argument("--moods", action="store_true", help="every mood")
    a.add_argument("--turn", type=float, default=0, help="walk round it: degrees to its left (-25 is a nice three-quarter view)")
    a.add_argument("--up", type=float, default=10, help="how high the camera is, in degrees")
    a.add_argument("--ground", action="store_true", help="with a soft shadow under it, for posters and cards")
    a.add_argument("--blend", action="store_true", help="also save the editable pose, camera and lights beside each still")
    a.add_argument("--taken-apart", action="store_true", help="every part and every mood of the face on its own, for publish.py")
    a.add_argument("--film", help="a movement from the FILMS of the recipe, or several with commas, or all: every moment is rendered whole, then publish.py makes one moving picture of them")
    a.add_argument("--only", help="with --film: only these moments, by number (0,3), to do one of them again")
    a.add_argument("--gpu", action="store_true", help="use the graphics card")
    argv = sys.argv[1:]
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    return a.parse_args(argv)


def recipe(path):
    p = pathlib.Path(path).resolve()
    if not p.exists():
        sys.exit(f"there is no recipe at {p}")
    spec = importlib.util.spec_from_file_location(p.stem.replace("-", "_"), p)
    r = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r)
    return p.stem, r


def main():
    o = arguments()
    if o.blend and o.taken_apart:
        sys.exit("Use --blend for a complete still pose. Run --taken-apart separately for the web puppet.")
    try:
        import bpy  # noqa: F401
        import numpy as np
    except ImportError:
        sys.exit("Blender is not here yet. Run: python doctor.py")
    from mascot import MOODS, Mascot
    from mascot.studio import Studio, camera_at

    stem, r = recipe(o.recipe)
    # Blender on Windows can resolve relative paths against the drive root.
    name, out = o.name or stem, pathlib.Path(o.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    size = o.size or (480 if o.draft else 1600 if o.final else 900)
    samples = o.samples or (8 if o.draft else 22 if o.final else 14)
    own = getattr(r, "POSE", "idle")
    poses = o.pose.split(",") if o.pose else [own]
    moods = list(MOODS) if o.moods else o.mood.split(",") if o.mood else [getattr(r, "MOOD", "calm")]
    for x in moods:
        if x not in MOODS:
            sys.exit(f"no mood is called {x!r}: {', '.join(MOODS)}")

    said = set()

    def build(pose, mood, px, act=None, seen=None, detail=None, view=None):
        m = Mascot(mood, o.taken_apart, detail or (0.42 if o.draft else 1.0), act, seen)
        try:
            r.build(m, pose)
            if view:
                arrow(m)
        except Exception as e:
            # Only where it went wrong in the recipe.
            at = [f for f in traceback.extract_tb(e.__traceback__) if f.filename == r.__file__]
            sys.exit("".join(f"{pathlib.Path(f.filename).name}, line {f.lineno}: {f.line}\n" for f in at) + f"{type(e).__name__}: {e}")
        m.finish(camera_at(*(view or (o.turn, o.up))), px)
        for n in m.notes:
            # Four views of one pose say most things four times. What is only true from one side counts in the view of the picture itself.
            if not view or (n not in said and (view[0] == o.turn and view[1] < 45 or "camera" not in n and "from here" not in n)):
                print("NOTE", n, flush=True)
                said.add(n)
        return m

    if o.around:
        if o.taken_apart or o.film:
            sys.exit("--around is a look at one pose. Leave out --taken-apart and --film.")
        around(o, out / f"{name}-around.png", poses[0], moods[0], build, Studio)
        return
    if o.film:
        if o.taken_apart or o.blend or o.ground:
            sys.exit("--film makes whole pictures. Leave out --taken-apart, --blend and --ground.")
        films = getattr(r, "FILMS", {})
        for x in films if o.film == "all" else o.film.split(","):
            if x not in films:
                sys.exit(f"{stem} has no film called {x!r}. In its FILMS: {', '.join(films) or 'nothing yet, see references/films.md of mascot-motion'}")
            film(o, out / f"{name}-{x}-film", f"{name}-{x}", films[x], films[x].get("pose", own), films[x].get("mood", moods[0]), size, samples, build, Studio)
        return
    t, px = time.time(), size / 3.0
    for i, pose in enumerate(poses):
        frame = None
        for j, mood in enumerate(moods if not o.taken_apart else moods[:1]):
            m = build(pose, mood, px)
            # All moods of a pose share one frame, so that they can take each other's place.
            s = Studio(m, o.turn, o.up, frame=frame, ground=o.ground)
            frame = s.frame
            if i == j == 0:
                px = size / max(s.wide, s.high)
            built, tail = time.time() - t, [pose] if len(poses) > 1 or pose != own else []
            s.open(px, samples, o.gpu)
            if o.taken_apart:
                from mascot.puppet import take_apart

                file = out / ("-".join([name, *tail]) + "-parts")
                take_apart(s, file, moods if o.mood or o.moods else ["calm", "happy"], name)
            else:
                file = out / ("-".join([name, *tail, *([mood] if len(moods) > 1 or o.mood else [])]) + ".png")
                s.shoot(file)
                if o.ground:
                    s.ground(file)
                info = dict(size=s.size, px=round(px, 2), ground=s.spot((0, 0, 0)), pose=pose, mood=mood, turn=o.turn)
                if m.faces:
                    # For icons: the middle of its face (of the suit and of who is in it together) with half of what should
                    # be round it, and the same up close for the one that talks.
                    at = lambda f: np.array(s.spot(m.where(f.on.at(f.x, f.z - 0.05)[0])))
                    f = next((f for f in m.faces if not f.always), m.faces[0])
                    info["face"] = [*(round(float(v), 1) for v in np.mean([at(k) for k in m.faces], 0)), round(1.06 * px, 1)]
                    near = m.where(f.on.at(f.x, (f.z + f.mouth_z) / 2 + 0.04)[0])
                    info["near"] = [*s.spot(near), round((f.apart / 2 + 0.36 * f.size) * 1.5 * px, 1)]
                file.with_suffix(".json").write_text(json.dumps(info), encoding="utf-8")
                if o.blend:
                    # Save a copy without making it the active file for subsequent renders.
                    scene_file = file.with_suffix(".blend")
                    s.sc.render.filepath = "//" + file.name
                    bpy.ops.wm.save_as_mainfile(filepath=str(scene_file), copy=True, compress=True)
                    print(scene_file, flush=True)
            print(f"{file}  {s.size[0]} x {s.size[1]}  {m.hairs // 1000}k hairs, {built:.0f} s to build, {time.time() - t - built:.0f} s to render", flush=True)
            t = time.time()


def arrow(m):
    """On the ground, straight out of his face: his front. What he uses is on that side of him, ahead or up."""
    import bpy
    from mascot import corners, slab

    low = min([0.0, *((o.matrix_world @ v.co).z for o in bpy.context.scene.objects if o.type == "MESH" for v in o.data.vertices)])
    flat = slab(corners([(-0.13, 0), (0.13, 0), (0.13, 0.75), (0.40, 0.75), (0, 1.3), (-0.40, 0.75), (-0.13, 0.75)], 0.03), 0.05, (-0.45, 0.45, -0.05, 1.35), 0.02)
    m.add(flat.turn(90, "x").move(0, -1.75, low - 0.06), "#e8243c", "flat", name="his-front")


def around(o, file, pose, mood, build, Studio):
    """Four views of one pose next to each other. Seen from the camera alone, a rod that lies across the picture looks fine;
    from above everybody sees that it goes somewhere else than he does."""
    import numpy as np
    from mascot.studio import read, write

    size, t, shots, px = o.size or 420, time.time(), [], None
    for turn, up in ((0, 8), (o.turn or 40, 8), (90, 0), (0, 88)):
        m = build(pose, mood, 120, detail=0.3, view=(turn, up))
        s = Studio(m, turn, up)
        px = px or size / max(s.wide, s.high)
        s.open(px, o.samples or 6, o.gpu)
        s.shoot(file)
        shots.append(read(file))
    high, gap = max(a.shape[0] for a in shots), 14
    row = np.ones((high + 2 * gap, sum(a.shape[1] + gap for a in shots) + gap, 4), np.float32)
    row[..., :3] = (0.86, 0.92, 0.97)
    x = gap
    for a in shots:
        h, w = a.shape[:2]
        part = row[gap + (high - h) // 2 :][:h, x : x + w]
        part[..., :3] = part[..., :3] * (1 - a[..., 3:]) + a[..., :3] * a[..., 3:]
        x += w + gap
    write(file, row)
    print(f"{file}  front, turned {o.turn or 40:g}, side, above  {time.time() - t:.0f} s\nLook at the last one first: nose, hands and toes go the way of the red arrow, and what he uses is on that side of him.", flush=True)


def film(o, folder, name, f, pose, mood, size, samples, build, Studio):
    """A movement: every moment is the whole mascot, never one part of it. The camera, the lights and the frame are the same
    for all of them, every hair stays where it grows, and only what is not the same as at rest is rendered again. So nothing
    shimmers and nothing jumps. Where the light of what moves comes further than that, all of it is rendered, so no edge shows."""
    many = f["moments"]
    if not many or any(v for k, v in many[0].items() if k not in ("mood", "blink")):
        sys.exit(f"{name}: the first moment has to be the pose itself, at rest: moments=[dict(), ...]")
    t = time.time()
    # First with hardly any hair, only to see how much room all of it takes.
    views = [Studio(build(pose, mood, 80, act, None, 0.12), o.turn, o.up) for act in many]
    x0, x1, y0, y1 = (k([v.frame[i] for v in views]) for i, k in enumerate((min, max, min, max)))
    frame = (x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05)
    high = (min(v.tall[0] for v in views), max(v.tall[1] for v in views))
    px = size / max(frame[1] - frame[0], frame[3] - frame[2])
    folder.mkdir(parents=True, exist_ok=True)
    only, seen, files = {int(x) for x in o.only.split(",")} if o.only else set(range(len(many))), {}, []
    for i, act in enumerate(many):
        file = folder / f"{i:02d}.png"
        files.append(file.name)
        if i and i not in only:
            continue
        # The first one is always built: it knows where every hair is, and how the camera stands.
        m = build(pose, mood, px, act, seen)
        s = Studio(m, o.turn, o.up, frame=frame, high=high)
        if not i:
            seen["lens"] = s
            if 0 not in only and file.exists():
                continue
        s.open(px, samples, o.gpu)
        if m.rooms is None:
            s.shoot(file)
        else:
            edge = s.shoot_changes(file, folder / files[0])
            if edge > 5:
                # Its light or its shade came further than what moved. All of it again, so that there is no edge at all.
                m = build(pose, mood, px, act, {k: v for k, v in seen.items() if k != "lens"})
                s = Studio(m, o.turn, o.up, frame=frame, high=high)
                s.open(px, samples, o.gpu)
                s.shoot(file)
        seen["size"], seen["ground"] = s.size, s.spot((0, 0, 0))
        print(f"{file}  {', '.join(f'{k} {v}' for k, v in act.items()) or 'at rest'}  {s.size[0]} x {s.size[1]}  {time.time() - t:.0f} s", flush=True)
        t = time.time()
    info = dict(name=name, size=seen["size"], px=round(px, 2), ground=seen["ground"], pose=pose, mood=mood, moments=many, files=files, play=f.get("play") or [(i, 100) for i in range(len(many))], hit=f.get("hit"), loop=f.get("loop", True))
    (folder / "film.json").write_text(json.dumps(info, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
