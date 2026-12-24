"""Takes pictures of an ad that is a web page, at exactly the sizes that a channel wants.

    python shoot.py poster.html --set mascot=duck.png --set headline="Explain it to the duck." --sizes feed,story
    python shoot.py poster.html --data ad.json --font Caprasimo.woff2 --to ads

Every element with data-slot="headline" gets that text (an <img> gets it as its source), and every value is a CSS variable
as well, so --set color=#ffd5cf sets var(--color). It needs a browser and nothing else: Playwright when it is installed,
or the Chrome, Edge or Chromium that is already on the computer.
"""
import argparse
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

SIZES = dict(
    square=(1080, 1080),
    feed=(1080, 1350),
    story=(1080, 1920),
    google=(1200, 628),
    google_square=(1200, 1200),
    google_tall=(900, 1600),
    wide=(1600, 900),
)

FILL = """<script>
(d => {
  const root = document.documentElement;
  for (const [k, v] of Object.entries(d)) {
    root.style.setProperty('--' + k, v);
    for (const el of document.querySelectorAll(`[data-slot="${k}"]`)) {
      if (el.tagName === 'IMG') el.src = v; else el.textContent = v;
      el.hidden = v === '';
    }
  }
})(%s);
</script>"""


def browser():
    """Chrome, Edge or Chromium, wherever this computer keeps it."""
    names = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "msedge", "chrome")
    found = [os.environ.get("CHROME_PATH"), *(shutil.which(n) for n in names)]
    for base in filter(None, (os.environ.get(k) for k in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"))):
        found += [pathlib.Path(base) / p for p in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe", "Chromium/Application/chrome.exe")]
    found += [f"/Applications/{a}.app/Contents/MacOS/{a}" for a in ("Google Chrome", "Microsoft Edge", "Chromium", "Brave Browser")]
    return next((str(f) for f in found if f and pathlib.Path(f).exists()), None)


def shots(page, jobs):
    """`jobs` are (width, height, file)."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sync_playwright = None
    if sync_playwright:
        with sync_playwright() as p:
            try:
                b = p.chromium.launch()
            except Exception:
                exe = browser()
                if not exe:
                    raise
                b = p.chromium.launch(executable_path=exe)
            for w, h, file in jobs:
                tab = b.new_page(viewport=dict(width=w, height=h))
                tab.on("requestfailed", lambda r: print("  not found:", r.url))
                tab.goto(page.as_uri())
                tab.evaluate("Promise.all([document.fonts.ready, ...[...document.images].map(i => i.decode().catch(() => 0))])")
                tab.screenshot(path=str(file))
                tab.close()
            b.close()
        return
    exe = browser()
    if not exe:
        sys.exit("There is no browser to take the picture with. Install Chrome or Edge, or: pip install playwright && playwright install chromium")
    for w, h, file in jobs:
        args = [exe, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1", "--allow-file-access-from-files", "--virtual-time-budget=5000", f"--window-size={w},{h}", f"--screenshot={file}", page.as_uri()]
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            args.insert(1, "--no-sandbox")
        with tempfile.TemporaryDirectory() as home:
            subprocess.run([*args[:1], f"--user-data-dir={home}", *args[1:]], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)


def main():
    a = argparse.ArgumentParser(prog="shoot.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("page", type=pathlib.Path)
    a.add_argument("--data", type=pathlib.Path, help="a .json with the values")
    a.add_argument("--set", action="append", default=[], metavar="NAME=VALUE")
    a.add_argument("--font", type=pathlib.Path, help="a font file for the headline: var(--display)")
    a.add_argument("--sizes", default="feed", help=f"{', '.join(SIZES)}, or 970x250; several with commas")
    a.add_argument("--to", type=pathlib.Path, default=pathlib.Path("ads"))
    a.add_argument("--name", help="what the pictures are called")
    a.add_argument("--png", action="store_true", help="PNG instead of JPG")
    a.add_argument("--kb", type=float, default=900, help="the biggest that a JPG may be")
    o = a.parse_args()
    values = json.loads(o.data.read_text(encoding="utf-8")) if o.data else {}
    values.update(s.split("=", 1) for s in o.set)
    here = o.data.resolve().parent if o.data else pathlib.Path.cwd()
    for k, v in values.items():
        # Pictures are found from where the command runs, or from where the data is.
        if isinstance(v, str) and v.lower().endswith((".png", ".webp", ".jpg", ".jpeg", ".svg")) and "://" not in v:
            f = next((p for p in (pathlib.Path(v), here / v) if p.exists()), None)
            if not f:
                sys.exit(f"there is no picture at {v}")
            values[k] = f.resolve().as_uri()
    html = o.page.read_text(encoding="utf-8")
    extra = FILL % json.dumps(values, ensure_ascii=False).replace("</", "<\\/")
    if o.font:
        extra = f"<style>@font-face{{font-family:Display;src:url('{o.font.resolve().as_uri()}');font-weight:100 900}}:root{{--display:Display}}</style>" + extra
    o.to.mkdir(parents=True, exist_ok=True)
    # Next to the page itself, so that everything it refers to is still found.
    page = o.page.resolve().with_name(f".{o.page.stem}.shoot.html")
    page.write_text(html.replace("</body>", extra + "</body>") if "</body>" in html else html + extra, encoding="utf-8")
    jobs = []
    for s in o.sizes.split(","):
        if s in SIZES:
            w, h = SIZES[s]
        else:
            try:
                w, h = map(int, s.lower().split("x"))
            except ValueError:
                sys.exit(f"no size is called {s!r}: {', '.join(SIZES)}, or something like 970x250")
        jobs.append((w, h, (o.to / f"{o.name or o.page.stem}-{s}.png").resolve()))
    try:
        shots(page, jobs)
    finally:
        page.unlink(missing_ok=True)
    try:
        from PIL import Image
    except ImportError:
        Image = None
    for w, h, png in jobs:
        file, q = png, None
        if Image and not o.png:
            im, file, q = Image.open(png).convert("RGB"), png.with_suffix(".jpg"), 92
            while True:
                im.save(file, quality=q, optimize=True, progressive=True)
                if file.stat().st_size <= o.kb * 1024 or q <= 60:
                    break
                q -= 6
            png.unlink()
        size = file.stat().st_size / 1024
        try:
            shown = file.relative_to(pathlib.Path.cwd())
        except ValueError:
            shown = file
        print(f"{shown}  {w} x {h}  {size:.0f} KB{f'  quality {q}' if q else ''}")


if __name__ == "__main__":
    main()
