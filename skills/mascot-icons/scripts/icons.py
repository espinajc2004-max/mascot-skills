"""Makes the app icon, the picture in the browser tab and every size of both out of one picture with a clear background.

    python icons.py out/duck.png --try auto                                which colours it looks best on, side by side
    python icons.py out/duck.png --on "#ffcf26" --to public                for a website: favicon.ico and all the others
    python icons.py out/duck.png --on "#ffe27a,#ffb800" --for ios,android --to icons
    python icons.py out/duck.png --on "#ffcf26" --away out/duck-sleepy.png --to public

--for: web (the normal one), ios, android, expo, desktop, extension; several with commas, or all.
A render of mascot-maker knows where its face is, and the face fills the icon. Any other picture is shown whole. Look at
icon-preview.png before you call it done: it has the icon in a tab, on a phone, in every shape and at 16 pixels.
"""
import argparse
import colorsys
import copy
import io
import json
import pathlib
import sys

try:
    import numpy as np
    from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont
except ImportError:
    sys.exit("Pillow and numpy are missing: python -m pip install pillow numpy")

BIG = 1024
KINDS = ("web", "ios", "android", "expo", "desktop", "extension")


# ---- colours --------------------------------------------------------------------


def rgb(h):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        sys.exit(f"#{h} is not a colour; write it like #ffcf26")
    return np.array([int(h[i : i + 2], 16) for i in (0, 2, 4)], float)


def hexa(c):
    return "#" + "".join(f"{round(float(np.clip(v, 0, 255))):02x}" for v in c)


def mix(a, b, t):
    return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t


def lab(c):
    """Colours as people see them: distances between them mean something."""
    c = np.asarray(c, float) / 255
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    x = c @ np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]).T / (0.9505, 1, 1.089)
    f = np.where(x > 0.008856, np.cbrt(x), 7.787 * x + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


# ---- the picture on its tile ------------------------------------------------------


class Subject:
    """What is on the icon, and which part of it belongs in the square."""

    def __init__(self, path, fit=None, zoom=1.0, move=(0, 0)):
        self.path = pathlib.Path(path)
        if not self.path.exists():
            sys.exit(f"there is no {path}")
        self.im = Image.open(self.path).convert("RGBA")
        if self.im.getextrema()[3][0] > 250:
            sys.exit(f"{path} has no clear background: the tile would be hidden behind it. Use the PNG that the render made.")
        side = self.path.with_suffix(".json")
        info = json.loads(side.read_text(encoding="utf-8")) if side.exists() else {}
        face = info.get("face")
        if fit == "face" and not face:
            sys.exit(f"{side} does not say where the face is. Use --fit whole, or --zoom and --move.")
        self.fit = fit or ("face" if face else "whole")
        if self.fit == "face":
            # A little air round its head, and more of it above the eyes than below the mouth.
            self.x, self.y, self.r = face[0], face[1] - face[2] * 0.12, face[2] * 1.2
            # In a tab there is only room for the eyes and the mouth.
            self.tab = info.get("near") or [self.x, self.y, self.r / 1.3]
        else:
            x0, y0, x1, y1 = self.im.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
            self.x, self.y, self.r = (x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0) / 2 / 0.78
            self.tab = [self.x, self.y, self.r / 1.14]
        put = lambda x, y, r: (x - move[0] * r / zoom * 2, y - move[1] * r / zoom * 2, r / zoom)
        self.x, self.y, self.r = put(self.x, self.y, self.r)
        self.tab, self.warned = put(*self.tab), False

    def near(self):
        """The same for a tab: closer."""
        s = copy.copy(self)
        s.x, s.y, s.r = self.tab
        return s

    def layer(self, px, span=1.0, closer=1.0):
        """It alone, on `px` pixels. `span` is how much bigger than the tile the picture is: 1.5 for the layers of Android,
        whose edges only show when they move."""
        r = self.r * span / closer
        box = (self.x - r, self.y - r, self.x + r, self.y + r)
        k = px / (2 * r)
        if k > 1.02 and span == 1 and closer == 1 and px >= BIG and not self.warned:
            self.warned = True
            print(f"  NOTE the picture is {1 / k:.0%} of the size that an icon of {px} px needs: render it bigger (--final, or --size {round(max(self.im.size) * k / 100 + 1) * 100})")
        # Cut out a little more, make it smaller without seams, and put it where it belongs.
        x0, y0 = max(0, int(box[0]) - 4), max(0, int(box[1]) - 4)
        x1, y1 = min(self.im.width, int(box[2]) + 5), min(self.im.height, int(box[3]) + 5)
        out = Image.new("RGBA", (px, px))
        if x1 <= x0 or y1 <= y0:
            return out
        a = self.im.crop((x0, y0, x1, y1))
        w, h = max(1, round(a.width * k)), max(1, round(a.height * k))
        a = a.convert("RGBa").resize((w, h), Image.LANCZOS).convert("RGBA")
        out.paste(a, (round((x0 - box[0]) * k), round((y0 - box[1]) * k)))
        return out


def ground(px, colors, flat=False):
    """The tile. One colour gets a soft light from above; two make a gradient, the first one on top."""
    c = [rgb(k) for k in colors]
    if len(c) == 1:
        c = [c[0], c[0]] if flat else [mix(c[0], (255, 255, 255), 0.2), mix(c[0], (0, 0, 0), 0.05)]
    t = np.linspace(0, 1, px)[:, None, None]
    a = np.repeat(c[0] * (1 - t) + c[1] * t, px, 1)
    if not flat:
        y, x = np.mgrid[0:px, 0:px] / px
        glow = np.clip(1 - np.hypot(x - 0.5, (y - 0.36) * 1.1) / 0.62, 0, 1) ** 2 * 0.2
        a = a + (255 - a) * glow[..., None]
    # A little noise, so that no bands show.
    a = a + np.random.default_rng(1).uniform(-0.5, 0.5, a.shape)
    return Image.fromarray(a.round().clip(0, 255).astype(np.uint8), "RGB").convert("RGBA")


def tile(s, px, colors, flat=False, closer=1.0, shade=True):
    """All of it in one square, up to its edges."""
    out, it = ground(px, colors, flat), s.layer(px, closer=closer)
    if shade and not flat:
        dark = mix(rgb(colors[-1]), (20, 8, 40), 0.72)
        a = below(it.getchannel("A"), round(px * 0.022)).filter(ImageFilter.GaussianBlur(px * 0.03))
        under = Image.new("RGBA", (px, px), tuple(int(v) for v in dark) + (0,))
        under.putalpha(a.point(lambda v: int(v * 0.34)))
        out.alpha_composite(under)
    out.alpha_composite(it)
    return out


def below(mask, by):
    """A shadow falls a little lower."""
    out = Image.new("L", mask.size)
    out.paste(mask, (0, by))
    return out


def shape(px, kind="round"):
    """A mask: `round` corners for the web, `ios` for the shape of Apple, `circle`, `mac` with its empty edge."""
    n = px * 4
    m = Image.new("L", (n, n))
    d = ImageDraw.Draw(m)
    if kind == "circle":
        d.ellipse((0, 0, n - 1, n - 1), fill=255)
    elif kind == "ios":
        t = np.linspace(0, 2 * np.pi, 720)
        c, s = np.cos(t), np.sin(t)
        k = 2 / 5
        d.polygon([((np.sign(a) * abs(a) ** k + 1) * n / 2, (np.sign(b) * abs(b) ** k + 1) * n / 2) for a, b in zip(c, s)], fill=255)
    else:
        e = n * 0.0977 if kind == "mac" else 0
        d.rounded_rectangle((e, e, n - 1 - e, n - 1 - e), (n - 2 * e) * 0.225, fill=255)
    return m.resize((px, px), Image.LANCZOS)


def cut(im, kind):
    out = im.copy()
    out.putalpha(ImageChops.multiply(im.getchannel("A"), shape(im.width, kind)))
    return out


def small(im, px):
    """Smaller, and crisp: what is 16 pixels wide needs its edges."""
    im = im.convert("RGBa").resize((px, px), Image.LANCZOS).convert("RGBA")
    if px > 64:
        return im
    a = im.getchannel("A")
    im = Image.merge("RGBA", (*im.convert("RGB").filter(ImageFilter.UnsharpMask(0.7, 70 if px <= 32 else 40, 0)).split(), a))
    return im


def one_colour(s, px, span):
    """For themes that colour every icon the same: its outline, with the dark of its eyes and mouth left open."""
    layer = s.layer(px, span)
    a = np.asarray(layer).astype(float)
    light = np.asarray(layer.convert("RGB").filter(ImageFilter.GaussianBlur(px / 300))).astype(float) @ (0.3, 0.59, 0.11)
    # Only in its face: stripes and shade further out would be dirt.
    k, (x, y, r) = px / (2 * s.r * span), s.tab
    v, u = np.mgrid[0:px, 0:px]
    face = np.hypot(u - (x - s.x) * k - px / 2, v - (y - s.y) * k - px / 2) < r * k * 0.92
    seen = (a[..., 3] > 200) & face
    usual = np.median(light[seen]) if seen.any() else 128
    open_ = np.where(face, np.clip((light - usual * 0.36) / (usual * 0.16), 0, 1), 1)
    out = np.zeros(a.shape, np.uint8)
    out[..., :3] = 255
    out[..., 3] = (np.clip((a[..., 3] - 70) / 150, 0, 1) * 255 * open_).round()
    return Image.fromarray(out, "RGBA")


def grey(im):
    g = ImageEnhance.Contrast(im.convert("L")).enhance(1.15)
    return Image.merge("RGBA", (g, g, g, im.getchannel("A")))


# ---- which colour ---------------------------------------------------------------------


def edge_of(s):
    """The colours along its outline: that is what has to stand off the tile."""
    im = s.layer(256)
    a = np.asarray(im).astype(float)
    solid = a[..., 3] > 230
    k = np.asarray(im.getchannel("A").point(lambda v: 255 if v > 230 else 0).filter(ImageFilter.MinFilter(15))) > 0
    band = a[..., :3][solid & ~k]
    return band if len(band) else a[..., :3][solid]


def stands_off(band, colors):
    """How far the outline is from the tile, for the quarter of it that is nearest: under 25 it gets lost."""
    back = np.mean([lab(rgb(c)) for c in colors], 0)
    return float(np.percentile(np.linalg.norm(lab(band) - back, axis=1), 25))


def ideas(band, many=8):
    """Backgrounds that it stands out on, all different."""
    h, _, _ = colorsys.rgb_to_hsv(*(np.median(band, 0) / 255))
    pool = ["#ffcf26", "#ff7a3d", "#ff5d73", "#ff9fc4", "#7b45f5", "#cdbcff", "#2f6bff", "#9ed0ff", "#12b5a5", "#a8ecd6", "#46b566", "#fff1d6", "#1d1836", "#24304f"]
    for turn, sat, val in ((0.5, 0.75, 1), (0.42, 0.45, 1), (0.58, 0.45, 1), (0, 0.22, 1), (0, 0.8, 0.34)):
        pool.append(hexa(np.array(colorsys.hsv_to_rgb((h + turn) % 1, sat, val)) * 255))
    got = []
    for c in sorted(pool, key=lambda c: -stands_off(band, [c])):
        if all(np.linalg.norm(lab(rgb(c)) - lab(rgb(o))) > 22 for o in got):
            got.append(c)
        if len(got) == many:
            break
    return got


def try_colours(s, colors, to):
    band = edge_of(s)
    sets = [[c] for c in ideas(band)] if colors == ["auto"] else [c.split("/") for c in colors]
    n, pad, cell = len(sets), 28, 236
    cols = min(4, n)
    W = Image.new("RGB", (cols * (cell + pad) + pad, -(-n // cols) * (cell + 112) + pad), "#ffffff")
    d, f = ImageDraw.Draw(W), font(21)
    for i, c in enumerate(sets):
        x, y = pad + i % cols * (cell + pad), pad + i // cols * (cell + 112)
        t = tile(s, 512, c)
        paste(W, cut(t, "ios").resize((cell, cell), Image.LANCZOS), x, y)
        paste(W, small(cut(tile(s.near(), 512, c), "round"), 32), x, y + cell + 14)
        v = stands_off(band, c)
        d.text((x + 46, y + cell + 12), "/".join(c), "#1b1a22", f)
        d.text((x + 46, y + cell + 38), f"stands off by {v:.0f}" + ("  weak" if v < 25 else ""), "#6b6a76", font(17))
        print(f"{'/'.join(c):24} stands off by {v:.0f}" + ("  weak: its outline gets lost" if v < 25 else ""))
    f = to / "icon-colours.png"
    to.mkdir(parents=True, exist_ok=True)
    W.save(f)
    print(f"{f}  {W.width} x {W.height}")


# ---- files ----------------------------------------------------------------------------------


def few(im):
    """An opaque picture with 256 colours: a quarter of the weight, and nobody sees it."""
    im = im.convert("RGB")
    return im.quantize(palette=im.quantize(256, method=Image.Quantize.MAXCOVERAGE), dither=Image.Dither.FLOYDSTEINBERG)


class Files:
    def __init__(self, to):
        self.to, self.said = to, []

    def put(self, name, im, **k):
        f = self.to / name
        f.parent.mkdir(parents=True, exist_ok=True)
        im.save(f, **k)
        print(f"{f}  {im.width} x {im.height}  {f.stat().st_size / 1024:.1f} KB")

    def text(self, name, text):
        f = self.to / name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
        print(f)

    def say(self, title, text):
        self.said.append(f"{title}\n{text}")


def ico(f, name, ims):
    b = io.BytesIO()
    big = ims[-1]
    big.save(b, "ICO", sizes=[i.size for i in ims], append_images=ims[:-1])
    p = f.to / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b.getvalue())
    print(f"{p}  {', '.join(str(i.width) for i in ims)}  {p.stat().st_size / 1024:.1f} KB")


def web(f, s, o, tiny):
    T = lambda px, **k: tile(s, px, o.on, o.flat, **k)
    tab = cut(tiny, "round")
    ico(f, "favicon.ico", [small(tab, 16), small(tab, 32), small(tab, 48)])
    f.put("icon-96.png", small(tab, 96), optimize=True)
    f.put("icon-192.png", small(cut(T(BIG), "round"), 192), optimize=True)
    f.put("icon-512.png", few(small(T(BIG), 512)), optimize=True)
    # A launcher may cut this one to any shape: what matters has to be in the middle 80 %.
    safe = small(tile(s, BIG, o.on, o.flat, closer=0.9 if s.fit == "face" else 0.82), 512)
    f.put("icon-maskable-512.png", few(safe), optimize=True)
    f.put("apple-touch-icon.png", few(small(T(BIG), 180)), optimize=True)
    icons = [dict(src="/icon-192.png", sizes="192x192", type="image/png"), dict(src="/icon-512.png", sizes="512x512", type="image/png"), dict(src="/icon-maskable-512.png", sizes="512x512", type="image/png", purpose="maskable")]
    m = f.to / "manifest.webmanifest"
    if m.exists():
        f.say("Put these icons into your manifest:", json.dumps(dict(icons=icons), indent=2))
    else:
        f.text("manifest.webmanifest", json.dumps(dict(name=o.name, short_name=o.name, icons=icons, theme_color=o.on[-1], background_color=o.on[-1], display="standalone"), indent=2) + "\n")
    f.say("In the <head> of every page:", '<link rel="icon" href="/favicon.ico" sizes="32x32">\n<link rel="icon" href="/icon-96.png" type="image/png" sizes="96x96">\n<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n<link rel="manifest" href="/manifest.webmanifest">')


def away(f, s, o):
    """The same tab when nobody looks at it."""
    f.put("icon-96-away.png", small(cut(tile(s.near(), BIG, o.on, o.flat), "round"), 96), optimize=True)
    f.say("It changes when somebody goes to another tab, and back when they return:", "<script>\n  const tab = document.querySelector('link[rel=icon][type=\"image/png\"]')\n  document.addEventListener('visibilitychange', () => {\n    tab.href = document.hidden ? '/icon-96-away.png' : '/icon-96.png'\n  })\n</script>")


def ios(f, s, o, tiny):
    d = "AppIcon.appiconset/"
    f.put(d + "icon.png", tile(s, BIG, o.on, o.flat).convert("RGB"), optimize=True)
    it = s.layer(BIG)
    f.put(d + "icon-dark.png", it, optimize=True)
    black = Image.new("RGBA", (BIG, BIG), "#000000")
    black.alpha_composite(grey(it))
    f.put(d + "icon-tinted.png", black.convert("L"), optimize=True)
    look = lambda v: dict(appearances=[dict(appearance="luminosity", value=v)])
    one = dict(idiom="universal", platform="ios", size="1024x1024")
    f.text(d + "Contents.json", json.dumps(dict(images=[dict(filename="icon.png", **one), dict(**look("dark"), filename="icon-dark.png", **one), dict(**look("tinted"), filename="icon-tinted.png", **one)], info=dict(author="xcode", version=1)), indent=2) + "\n")
    f.put("layers/background.png", ground(BIG, o.on, o.flat).convert("RGB"), optimize=True)
    f.put("layers/mascot.png", it, optimize=True)
    f.say("iPhone and iPad:", "Put AppIcon.appiconset into Assets.xcassets in place of the one that is there.\nFor Icon Composer (Xcode 26 and later) take the two pictures in layers/ instead.")


def android(f, s, o, tiny):
    near, back, full = s.layer(BIG * 3 // 2, span=1.5), ground(BIG, o.on, o.flat), tile(s, BIG, o.on, o.flat)
    line = one_colour(s, BIG * 3 // 2, 1.5)
    for name, k in (("mdpi", 1), ("hdpi", 1.5), ("xhdpi", 2), ("xxhdpi", 3), ("xxxhdpi", 4)):
        d, w = f"res/mipmap-{name}/ic_launcher", round(108 * k)
        small(near, w).save(_new(f, d + "_foreground.webp"), quality=90, method=6)
        small(back, w).convert("RGB").save(_new(f, d + "_background.webp"), quality=90, method=6)
        small(line, w).save(_new(f, d + "_monochrome.webp"), quality=90, method=6)
        small(cut(full, "round"), round(48 * k)).save(_new(f, d + ".webp"), quality=92, method=6)
        small(cut(full, "circle"), round(48 * k)).save(_new(f, d + "_round.webp"), quality=92, method=6)
    xml = '<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n    <background android:drawable="@mipmap/ic_launcher_background" />\n    <foreground android:drawable="@mipmap/ic_launcher_foreground" />\n    <monochrome android:drawable="@mipmap/ic_launcher_monochrome" />\n</adaptive-icon>\n'
    for n in ("ic_launcher", "ic_launcher_round"):
        f.text(f"res/mipmap-anydpi-v26/{n}.xml", xml)
    print(f"{f.to / 'res'}  five sizes of every layer")
    f.put("play-store-512.png", small(full, 512).convert("RGB"), optimize=True)
    f.say("Android:", "Copy res/ over app/src/main/res/. play-store-512.png is for the Play Console.")


def _new(f, name):
    p = f.to / name
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def expo(f, s, o, tiny):
    d = "assets/images/"
    near = small(s.layer(BIG * 3 // 2, span=1.5), BIG)
    f.put(d + "icon.png", tile(s, BIG, o.on, o.flat).convert("RGB"), optimize=True)
    f.put(d + "android-icon-foreground.png", near, optimize=True)
    f.put(d + "android-icon-background.png", ground(BIG, o.on, o.flat).convert("RGB"), optimize=True)
    f.put(d + "android-icon-monochrome.png", small(one_colour(s, BIG * 3 // 2, 1.5), BIG), optimize=True)
    f.put(d + "favicon.png", small(cut(tiny, "round"), 48), optimize=True)
    f.put(d + "splash-icon.png", small(whole(s).layer(BIG), 512), optimize=True)
    at = "./assets/images/"
    f.say("In app.json:", json.dumps(dict(expo=dict(icon=at + "icon.png", android=dict(adaptiveIcon=dict(foregroundImage=at + "android-icon-foreground.png", backgroundImage=at + "android-icon-background.png", monochromeImage=at + "android-icon-monochrome.png", backgroundColor=o.on[-1])), web=dict(favicon=at + "favicon.png"), plugins=[["expo-splash-screen", dict(image=at + "splash-icon.png", imageWidth=200, backgroundColor=o.on[-1])]])), indent=2))


def mac(s, o):
    """With the empty edge and the small shadow that icons have in a dock."""
    full, inner = Image.new("RGBA", (BIG, BIG)), round(BIG * (1 - 2 * 0.0977))
    e = (BIG - inner) // 2
    full.paste(tile(s, inner, o.on, o.flat), (e, e))
    a = shape(BIG, "mac")
    full.putalpha(a)
    under = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 0))
    under.putalpha(below(a, 12).filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.3)))
    under.alpha_composite(full)
    return under


def desktop(f, s, o, tiny):
    under = mac(s, o)
    f.put("icon.icns", under)
    f.put("icon.png", small(under, 512), optimize=True)
    tab = cut(tiny, "round")
    ico(f, "icon.ico", [small(tab, k) for k in (16, 24, 32, 48)] + [small(cut(tile(s, BIG, o.on, o.flat), "round"), k) for k in (64, 128, 256)])
    f.say("Desktop:", "icon.icns is for macOS, icon.ico for Windows, icon.png for Linux. Electron Builder looks for them in build/, Tauri in src-tauri/icons/.")


def extension(f, s, o, tiny):
    tab = cut(tiny, "round")
    for k in (16, 32, 48):
        f.put(f"icon-{k}.png", small(tab, k), optimize=True)
    # The store wants some air round this one.
    big = Image.new("RGBA", (128, 128))
    big.paste(small(cut(tile(s, BIG, o.on, o.flat), "round"), 96), (16, 16))
    f.put("icon-128.png", big, optimize=True)
    f.say("In the manifest.json of the extension:", json.dumps(dict(icons={str(k): f"icon-{k}.png" for k in (16, 32, 48, 128)}), indent=2))


def whole(s):
    return Subject(s.path, "whole")


# ---- how it looks where people see it ------------------------------------------------------------------


def font(px):
    return ImageFont.load_default(px)


def paste(on, im, x, y):
    on.paste(im, (round(x), round(y)), im if im.mode == "RGBA" else None)


def card(on, box, r, fill):
    """A smooth rounded rectangle."""
    x0, y0, x1, y1 = (round(v) for v in box)
    m = Image.new("L", ((x1 - x0) * 3, (y1 - y0) * 3))
    ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width - 1, m.height - 1), r * 3, fill=255)
    on.paste(Image.new("RGB", (x1 - x0, y1 - y0), fill), (x0, y0), m.resize((x1 - x0, y1 - y0), Image.LANCZOS))


def browser(on, x, y, w, tab, name, dark):
    """The top of a browser at twice its size, three tabs."""
    bar, act, text, dim, page = ("#1f2027", "#3a3b45", "#f2f2f6", "#8b8c99", "#2a2b33") if dark else ("#dfe1e8", "#ffffff", "#1b1a22", "#7a7b88", "#f6f7fa")
    card(on, (x, y, x + w, y + 176), 26, bar)
    d, tw = ImageDraw.Draw(on), round(w * 0.35)
    card(on, (x + 24, y + 20, x + 24 + tw, y + 100), 20, act)
    d.rectangle((x + 24, y + 80, x + 23 + tw, y + 100), act)
    paste(on, tab, x + 48, y + 42)
    d.text((x + 96, y + 58), name[:16], text, font(26), anchor="lm")
    for k in (1, 2):
        a = x + 24 + tw * k + 20 * k
        if a + tw * 0.8 < x + w:
            card(on, (a + 14, y + 44, a + 44, y + 74), 9, dim)
            card(on, (a + 60, y + 52, a + tw * 0.78, y + 64), 6, dim)
    d.rectangle((x, y + 100, x + w - 1, y + 140), page)
    card(on, (x, y + 100, x + w, y + 176), 26, page)
    d.rectangle((x, y + 98, x + w - 1, y + 130), page)
    card(on, (x + 28, y + 116, x + w - 28, y + 160), 22, act if dark else "#e8eaf0")


def phone(on, x, y, w, icon, name):
    """A home screen where the others are only shapes."""
    h = round(w * 1.72)
    card(on, (x, y, x + w, y + h), 70, "#15151c")
    a = ground(h, ["#b9c6ff", "#ffd9e8"], True).convert("RGB").crop((0, 0, w - 24, h - 24))
    m = Image.new("L", (a.width * 3, a.height * 3))
    ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width - 1, m.height - 1), 174, fill=255)
    on.paste(a, (x + 12, y + 12), m.resize(a.size, Image.LANCZOS))
    d, s = ImageDraw.Draw(on), round(w * 0.185)
    gap = (w - 24 - 4 * s) / 5
    soft = ["#8fa6ff", "#ffb7a0", "#ffe08a", "#9fe0c4", "#c9b3ff", "#ffa8c5", "#9fd4ff", "#f3f4fa", "#7f8bb8", "#ffd0a6", "#b7e39c", "#e9b8f2", "#a5b0d8", "#ffc9d6", "#8fd6d0"]
    k = 0
    for r in range(5):
        for c in range(4):
            px, py = x + 12 + gap + c * (s + gap), y + 84 + r * (s + gap * 1.95)
            if (r, c) == (1, 1):
                paste(on, small(cut(icon, "ios"), s), px, py)
                d.text((px + s / 2, py + s + 19), name[:11], "#1b1a22", font(20), anchor="mm")
            else:
                t = Image.new("RGBA", (s, s), soft[k % len(soft)])
                paste(on, cut(t, "ios"), px, py)
                card(on, (px + s * 0.2, py + s + 14, px + s * 0.8, py + s + 23), 4, "#8f95b8")
                k += 1


def preview(s, o, tiny, to):
    W = Image.new("RGB", (1680, 1160), "#ffffff")
    d = ImageDraw.Draw(W)
    full, tab = tile(s, BIG, o.on, o.flat), cut(tiny, "round")
    phone(W, 56, 60, 600, full, o.name)
    x = 730
    browser(W, x, 60, 890, small(tab, 32), o.name, False)
    browser(W, x, 262, 890, small(tab, 32), o.name, True)
    say = lambda a, b, t: d.text((a, b), t, "#6b6a76", font(22))
    say(x, 470, "Every shape")
    for i, k in enumerate(("ios", "circle", "round", "mac")):
        paste(W, small(mac(s, o) if k == "mac" else cut(full, k), 200), x + i * 230, 506)
    say(x, 742, "Every size")
    for r, c in enumerate(("#f3f4f8", "#17171f")):
        card(W, (x + r * 455, 778, x + r * 455 + 435, 928), 24, c)
        a = x + r * 455 + 22
        for k in (128, 64, 48, 32, 16):
            paste(W, small(tab, k) if k < 64 else small(cut(full, "round"), k), a, 778 + (150 - k) / 2)
            a += k + 26
    say(x, 954, "16 and 32 pixels, up close")
    for i, k in enumerate((16, 32)):
        paste(W, small(tab, k).resize((128, 128), Image.NEAREST), x + i * 154, 992)
    if o.away_:
        a = cut(tile(o.away_.near(), BIG, o.on, o.flat), "round")
        say(x + 455, 954, "The tab when nobody looks at it")
        paste(W, small(a, 128), x + 455, 992)
        paste(W, small(a, 32), x + 610, 1040)
    f = to / "icon-preview.png"
    W.save(f)
    print(f"\n{f}  look at this one before you call it done")


def main():
    a = argparse.ArgumentParser(prog="icons.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("picture", help="a PNG with a clear background, 1200 px or more")
    a.add_argument("--on", default="#ffcf26", help="colour of the tile, or two for a gradient: top,bottom")
    a.add_argument("--try", dest="try_", metavar="COLOURS", help="only show it on these colours (#a,#b,#c or auto)")
    a.add_argument("--to", type=pathlib.Path, default=pathlib.Path("public"))
    a.add_argument("--for", dest="for_", default="web", help=", ".join(KINDS) + ", or all")
    a.add_argument("--name", default="My app", help="what stands under it on a phone")
    a.add_argument("--fit", choices=("face", "whole"), help="its face up close, or all of it")
    a.add_argument("--zoom", type=float, default=1.0, help="1.15 is closer, 0.9 further away")
    a.add_argument("--move", default="0,0", help="across,down in parts of the tile: 0,0.04 is a little lower")
    a.add_argument("--small", help="another picture for 48 pixels and less, with less in it")
    a.add_argument("--away", help="another mood, for the tab when nobody looks at it")
    a.add_argument("--flat", action="store_true", help="plain colour, without light and shade")
    o = a.parse_args()
    move = tuple(float(v) for v in o.move.split(","))
    s = Subject(o.picture, o.fit, o.zoom, move)
    if o.try_:
        return try_colours(s, o.try_.split(","), o.to)
    o.on = o.on.split(",")[:2]
    kinds = KINDS if o.for_ == "all" else o.for_.split(",")
    for k in kinds:
        if k not in KINDS:
            sys.exit(f"{k!r} is not one of {', '.join(KINDS)}")
    t = Subject(o.small, o.fit, o.zoom, move) if o.small else s
    tiny = tile(t.near(), BIG, o.on, o.flat)
    o.away_ = Subject(o.away, o.fit, o.zoom, move) if o.away else None
    o.to.mkdir(parents=True, exist_ok=True)
    f = Files(o.to)
    v = stands_off(edge_of(s), o.on)
    if v < 25:
        print(f"NOTE its outline is close to the colour of the tile ({v:.0f}, 25 is enough). See --try auto")
    for k in kinds:
        f.to = o.to if len(kinds) == 1 else o.to / k
        dict(web=web, ios=ios, android=android, expo=expo, desktop=desktop, extension=extension)[k](f, s, o, tiny)
        if k == "web" and o.away_:
            away(f, o.away_, o)
    preview(s, o, tiny, o.to)
    for t in f.said:
        print("\n" + t)


if __name__ == "__main__":
    main()
