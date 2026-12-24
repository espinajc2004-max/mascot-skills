"""Makes stickers for chats out of renders: cut out, with a white edge, 512 px and light enough.

    python render.py duck.py --moods && python stickers.py out/duck-*.png --to stickers

WhatsApp and Telegram both take what comes out: 512 x 512 WebP, not over 100 KB, and tray.png (96 x 96) for the pack.
"""
import argparse
import io
import pathlib
import sys

try:
    import numpy as np
    from PIL import Image, ImageFilter
except ImportError:
    sys.exit("Pillow and numpy are not here yet: pip install pillow numpy")


def sticker(im, size=512, edge=10, color="#ffffff"):
    im = im.crop(im.getbbox())
    k = (size - edge * 2 - 6) / max(im.size)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    pic = Image.new("RGBA", (size, size))
    pic.paste(im, ((size - im.width) // 2, (size - im.height) // 2))
    # The edge: everything that is near the picture. Fur is ragged, so it is smoothed first.
    a = pic.getchannel("A").point(lambda v: 255 if v > 90 else 0).filter(ImageFilter.GaussianBlur(2.2)).point(lambda v: 255 if v > 110 else 0)
    big = a.resize((size // 2, size // 2)).filter(ImageFilter.MaxFilter(3))
    r = edge / 2
    y, x = np.mgrid[-int(r) : int(r) + 1, -int(r) : int(r) + 1]
    src, out = np.asarray(big) > 127, np.zeros((size // 2, size // 2), bool)
    for dy, dx in zip(y[(x**2 + y**2) <= r * r], x[(x**2 + y**2) <= r * r]):
        out |= np.roll(src, (dy, dx), (0, 1))
    mask = Image.fromarray((out * 255).astype(np.uint8)).resize((size, size), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.6)).point(lambda v: max(0, min(255, (v - 96) * 4)))
    back = Image.new("RGBA", (size, size), color)
    back.putalpha(mask)
    back.alpha_composite(pic)
    return back


def main():
    a = argparse.ArgumentParser(prog="stickers.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("pictures", nargs="+", type=pathlib.Path)
    a.add_argument("--to", type=pathlib.Path, default=pathlib.Path("stickers"))
    a.add_argument("--edge", type=int, default=10, help="how thick the white edge is, in pixels")
    a.add_argument("--color", default="#ffffff")
    a.add_argument("--kb", type=float, default=100)
    o = a.parse_args()
    o.to.mkdir(parents=True, exist_ok=True)
    first = None
    for f in o.pictures:
        s = sticker(Image.open(f).convert("RGBA"), edge=o.edge, color=o.color)
        first = first or s
        q = 88
        while True:
            b = io.BytesIO()
            s.save(b, "WEBP", quality=q, method=6)
            if b.tell() <= o.kb * 1024 or q <= 40:
                break
            q -= 6
        to = o.to / f"{f.stem}.webp"
        to.write_bytes(b.getvalue())
        print(f"{to}  512 x 512  {b.tell() / 1024:.0f} KB")
    first.resize((96, 96), Image.LANCZOS).save(o.to / "tray.png", optimize=True)
    print(f"{o.to / 'tray.png'}  96 x 96  {(o.to / 'tray.png').stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
