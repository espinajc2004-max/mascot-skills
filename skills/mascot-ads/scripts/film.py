"""Films a page on which a mascot moves, frame by frame, so that no frame is ever late: MP4, WebP, WebM or GIF.

    python film.py --rig public/mascots/duck.json --act wave --on "#d9ecff" --size 720x720 --out duck.mp4
    python film.py --rig public/mascots/duck.json --act dance --size 512x512 --kb 500 --out duck.webp      a clear sticker
    python film.py --page ad.html --size 1080x1920 --seconds 6 --out story.mp4

It needs Playwright (pip install playwright && playwright install chromium); ffmpeg for MP4 and WebM; Pillow for WebP and
GIF. WebP, WebM and GIF have a clear background unless --on gives them one.
"""
import argparse
import io
import json
import pathlib
import shutil
import subprocess
import sys

PUPPET = pathlib.Path(__file__).resolve().parents[2] / "mascot-motion" / "assets" / "mascot-puppet.js"

# The page's timers are ours (page.clock), and so are its animations: each one is stopped and put where it should be.
# What never ends gets a little faster or slower, so that it is back where it was when the film is over: a loop has no jump.
STEP = """([now, total]) => {
  const roots = [document];
  for (const el of document.querySelectorAll('*')) if (el.shadowRoot) roots.push(el.shadowRoot);
  window.__film ??= new WeakMap();
  for (const r of roots) for (const a of r.getAnimations()) {
    if (a.playState === 'paused' && !window.__film.has(a)) continue;
    const time = a.effect.getComputedTiming();
    if (!window.__film.has(a)) { window.__film.set(a, { from: now, at: a.currentTime ?? 0 }); a.pause(); }
    const { from, at } = window.__film.get(a), end = time.endTime;
    let t = at + now - from;
    if (time.iterations === Infinity) {
      const once = time.duration * (time.direction.startsWith('alternate') ? 2 : 1);
      t = at + ((now - from) * once * Math.max(1, Math.round(total / once))) / total;
    }
    if (t >= end) { window.__film.delete(a); a.finish(); } else a.currentTime = t;
  }
}"""


def main():
    a = argparse.ArgumentParser(prog="film.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--rig", type=pathlib.Path, help="the .json that publish.py wrote")
    a.add_argument("--page", type=pathlib.Path, help="or a page of your own")
    a.add_argument("--act", default="wave", help="what it does; several after each other with commas")
    a.add_argument("--on", default="", metavar="COLOUR", help="background; clear without it")
    a.add_argument("--size", default="640x640")
    a.add_argument("--room", type=float, default=0.78, help="how much of the picture the mascot fills")
    a.add_argument("--fps", type=int, default=24)
    a.add_argument("--seconds", type=float, help="how long (default: as long as the acts)")
    a.add_argument("--quality", type=int, default=56, help="of a WebP")
    a.add_argument("--kb", type=float, help="how heavy it may be: it gets lighter until it fits")
    a.add_argument("--puppet", type=pathlib.Path, default=PUPPET, help="mascot-puppet.js, when it is not next to this skill")
    a.add_argument("--out", type=pathlib.Path, default=pathlib.Path("mascot.mp4"))
    o = a.parse_args()
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("Playwright is not here yet: pip install playwright && playwright install chromium")
    if not (o.rig or o.page):
        sys.exit("give it a --rig or a --page")
    w, h = map(int, o.size.lower().split("x"))
    temp = None
    if o.rig:
        rig = json.loads(o.rig.read_text(encoding="utf-8"))
        fw, fh = rig["frame"]
        k = min(w * o.room / fw, h * o.room / fh)
        # Files cannot fetch files, so the page brings the rig and its picture along.
        import base64

        rig["src"] = "data:image/webp;base64," + base64.b64encode((o.rig.parent / rig["src"]).read_bytes()).decode()
        data = "data:application/json;base64," + base64.b64encode(json.dumps(rig).encode()).decode()
        temp = page = o.rig.resolve().with_name(".film.html")
        script = o.puppet.read_text(encoding="utf-8").replace("</script", "<\\/script")
        page.write_text(
            f"<!doctype html><meta charset=utf-8><style>html{{background:{o.on or 'transparent'}}}body{{margin:0;height:100vh;display:grid;place-items:center;overflow:hidden}}mascot-puppet{{width:{fw * k:.0f}px;height:{fh * k:.0f}px}}</style>"
            f'<mascot-puppet idle="off" look="off" src="{data}"></mascot-puppet><script type=module>{script}</script>',
            encoding="utf-8",
        )
    else:
        page = o.page.resolve()
    clear = not o.on and o.out.suffix != ".mp4" and o.rig
    frames, dt = [], 1000 / o.fps
    with sync_playwright() as p:
        # Without a graphics card the arms are drawn by the processor.
        b = p.chromium.launch(args=["--allow-file-access-from-files", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        tab = b.new_page(viewport=dict(width=w, height=h))
        tab.on("pageerror", lambda e: print("the page says:", e))
        if o.rig:
            tab.goto(page.as_uri())
            tab.wait_for_selector("mascot-puppet[data-live]", timeout=15000)
            tab.evaluate("document.querySelectorAll('mascot-puppet').forEach(m => { m._timers.forEach(clearTimeout); m._timers.clear(); delete m.dataset.blink })")
        tab.clock.install()
        if not o.rig:
            tab.goto(page.as_uri())
            tab.wait_for_load_state("networkidle")
        acts = [x for x in o.act.split(",") if x] if o.rig else []
        long = [tab.evaluate(f"(async () => {{ const m = document.querySelector('mascot-puppet'); const A = m.constructor.acts; return A[{json.dumps(x)}](m._self).ms }})()") for x in acts]
        starts, t = [], 250.0
        for ms in long:
            starts.append(t)
            t += ms + 200
        # Its face needs a moment to calm down again.
        total = o.seconds * 1000 if o.seconds else max(t + 280, 1000)
        n = round(total / dt)
        for i in range(n):
            now = i * dt
            while starts and starts[0] <= now:
                starts.pop(0)
                tab.evaluate(f"void document.querySelector('mascot-puppet').play({json.dumps(acts.pop(0))})")
            tab.evaluate(STEP, [now, n * dt])
            tab.clock.run_for(round(dt * (i + 1)) - round(dt * i))
            frames.append(tab.screenshot(type="png" if clear or o.out.suffix != ".mp4" else "jpeg", omit_background=bool(clear), **({} if clear or o.out.suffix != ".mp4" else dict(quality=94))))
        b.close()
    if temp:
        temp.unlink(missing_ok=True)
    o.out.parent.mkdir(parents=True, exist_ok=True)
    fits = lambda: not o.kb or o.out.stat().st_size <= o.kb * 1024
    fps = o.fps
    if o.out.suffix in (".mp4", ".webm"):
        if not shutil.which("ffmpeg"):
            sys.exit("ffmpeg is not here: install it, or use --out something.webp")
        for less in range(0, 25, 6):
            how = {
                ".mp4": ["-c:v", "libx264", "-preset", "veryfast", "-crf", str(18 + less), "-pix_fmt", "yuv420p", "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-movflags", "+faststart"],
                ".webm": ["-c:v", "libvpx-vp9", "-b:v", "0", "-crf", str(min(63, 37 + less)), "-pix_fmt", "yuva420p" if clear else "yuv420p", "-row-mt", "1"],
            }[o.out.suffix]
            x = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(o.fps), "-c:v", "mjpeg" if o.out.suffix == ".mp4" else "png", "-i", "-", *how, str(o.out)], stdin=subprocess.PIPE)
            for f in frames:
                x.stdin.write(f)
            x.stdin.close()
            x.wait()
            if fits():
                break
    else:
        from PIL import Image

        ims = [Image.open(io.BytesIO(f)).convert("RGBA" if clear else "RGB") for f in frames]
        if o.out.suffix == ".webp":
            # First a little less quality, then every second frame, until it fits.
            for less, alpha, step in ((0, 60, 1), (14, 40, 1), (0, 50, 2), (14, 30, 2), (22, 20, 3)):
                some, fps = ims[::step], o.fps / step
                # Every frame whole: frames that only hold what changed keep the blocks of the one before, and white turns to dirt.
                some[0].save(o.out, save_all=True, append_images=some[1:], duration=round(dt * step), loop=0, quality=max(20, o.quality - less), alpha_quality=alpha, method=4, kmin=0, kmax=1)
                if fits():
                    break
        else:
            ims[0].save(o.out, save_all=True, append_images=ims[1:], duration=round(dt), loop=0, optimize=False, disposal=2)
    print(f"{o.out}  {w} x {h}  {total / 1000:.1f} s, {fps:g} frames a second  {o.out.stat().st_size / 1024:.0f} KB" + ("" if fits() else f"  OVER its {o.kb:g} KB: make it smaller or shorter"))


if __name__ == "__main__":
    main()
