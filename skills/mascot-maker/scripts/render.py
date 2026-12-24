"""Renders a mascot from its recipe.

    python render.py recipes/duck.py --draft             a quick look (about 15 seconds)
    python render.py recipes/duck.py --final             the picture to use
    python render.py recipes/duck.py --moods             all of its moods, for stickers
    python render.py recipes/duck.py --taken-apart       in parts, for a mascot that moves on a page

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
    a.add_argument("--pose", help="a pose that the recipe knows; several with commas")
    a.add_argument("--mood", help="calm, cheer, happy, wow, wink, sleepy, sad, grumpy; several with commas")
    a.add_argument("--moods", action="store_true", help="every mood")
    a.add_argument("--turn", type=float, default=0, help="walk round it: degrees to its left (-25 is a nice three-quarter view)")
    a.add_argument("--up", type=float, default=10, help="how high the camera is, in degrees")
    a.add_argument("--ground", action="store_true", help="with a soft shadow under it, for posters and cards")
    a.add_argument("--blend", action="store_true", help="also save the editable pose, camera and lights beside each still")
    a.add_argument("--taken-apart", action="store_true", help="every part and every mood of the face on its own, for publish.py")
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

    def build(pose, mood, px):
        m = Mascot(mood, o.taken_apart, 0.42 if o.draft else 1.0)
        try:
            r.build(m, pose)
        except Exception as e:
            # Only where it went wrong in the recipe.
            at = [f for f in traceback.extract_tb(e.__traceback__) if f.filename == r.__file__]
            sys.exit("".join(f"{pathlib.Path(f.filename).name}, line {f.lineno}: {f.line}\n" for f in at) + f"{type(e).__name__}: {e}")
        m.finish(camera_at(o.turn, o.up), px)
        for n in m.notes:
            print("NOTE", n, flush=True)
        return m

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


if __name__ == "__main__":
    main()
