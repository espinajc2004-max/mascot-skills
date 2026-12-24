"""Puts pictures next to each other in one, to look at them: on light, on dark, and as small as an icon.

    python sheet.py out/duck.png                        light, dark, 96 px and 32 px
    python sheet.py out/a.png out/b.png out/c.png       one next to the other
    options: --out out/sheet.png  --high 420  --on "#ffe9d6,#dff3ea"  --plain (no dark, no small ones)
"""
import argparse
import pathlib
import sys

try:
    from PIL import Image
except ImportError:
    sys.exit("Pillow is not here yet. Run: python doctor.py")


def put(im, color, high, pad=18, wide=None):
    im = im.resize((max(1, round(im.width * high / im.height)), high), Image.LANCZOS)
    b = Image.new("RGBA", (max(im.width + pad * 2, wide or 0), high + pad * 2), color)
    b.alpha_composite(im, ((b.width - im.width) // 2, pad))
    return b.convert("RGB")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("pictures", nargs="+")
    a.add_argument("--out", default="out/sheet.png")
    a.add_argument("--high", type=int, default=420)
    a.add_argument("--on", default="#f3efe8,#e9ecf8,#e6f1e4,#fbe8e4")
    a.add_argument("--plain", action="store_true")
    o = a.parse_args()
    light, rows = o.on.split(","), []
    ims = [Image.open(p).convert("RGBA") for p in o.pictures]
    rows.append([put(im, light[i % len(light)], o.high) for i, im in enumerate(ims)])
    if not o.plain:
        if len(ims) == 1:
            rows[0].append(put(ims[0], "#16161d", o.high))
        small = []
        for i, im in enumerate(ims):
            for c in (light[i % len(light)], "#16161d"):
                small += [put(im, c, 96, 12), put(im, c, 32, 44, 88)]
        rows.append(small)
    w = max(sum(i.width for i in r) for r in rows)
    s, y = Image.new("RGB", (w, sum(max(i.height for i in r) for r in rows)), "#ffffff"), 0
    for r in rows:
        x = 0
        for i in r:
            s.paste(i, (x, y))
            x += i.width
        y += max(i.height for i in r)
    pathlib.Path(o.out).parent.mkdir(parents=True, exist_ok=True)
    s.save(o.out)
    print(o.out, f"{s.width} x {s.height}")


if __name__ == "__main__":
    main()
