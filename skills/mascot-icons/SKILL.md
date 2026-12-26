---
name: mascot-icons
description: Turn a mascot, logo or transparent illustration into an app icon or favicon. Use for browser tabs, web manifests, Apple, Android, Expo, desktop and extension exports, tiny-size legibility and icon previews.
license: MIT
---

# Mascot icons

Identify the target platform and where the icon will be seen. For a browser tab, protect the expression. For a launcher, show enough of the silhouette to recognize the character. For a costume, a useful compromise is the outer hood on the app tile and the inner face on the tab. Inspect both crops.

`scripts/icons.py` turns one picture into every icon that a website or an app needs. You decide three things: what is on
it, how close, and on which colour. It only needs Python with Pillow and numpy (`python -m pip install pillow numpy`).

Use the installed mascot-maker folder for `<mascot-maker>`. Other paths are relative to this skill. Run the commands from the project you work in.

## 1. What is on it

One thing. No words: nobody can read them at this size.

| The product has | Put on it | The picture |
| --- | --- | --- |
| a mascot | its **face, up close**. A whole body is a dot in a tab | **mascot-maker**: `<render command> <mascot-maker>/recipes/itik.py --size 1900`, without `--ground` |
| no mascot, but one clear thing | that thing: a bell, a cup, a rocket | **mascot-props**: `<render command> <mascot-props>/recipes/things.py --pose bell --size 1200` |
| a logo that has to stay | the logo | its PNG with a clear background, 1024 px or more |

The render writes a small `.json` next to its picture that says where the face is. Keep them together, and the crop is
right by itself. Prefer an expression with both eyes open. A wink or a closed smile can disappear at 16 pixels. Avoid the shadow from `--ground` and props across the face. If the only source is a photo or flattened graphic, check that it has real transparency before running the exporter. For an existing logo, keep its proportions and use `--fit whole`.

**Which way he looks.** Straight at the viewer is the normal one: it stays readable at 16 pixels. If the brief wants a turned head, turn all of it, eyes, snout, ears and hat
together, 20 to 30 degrees and no more, and let what trails lean back. If he holds something in the tile, it is upright beside his face, never aimed at us. Check the pose with `--around` of
**mascot-maker** before you cut the icon out of it: at this size nobody can say what is wrong, they only see that something is. The light and the dark icon show the same
head in the same pose. [How he holds it, and turned to the side](../mascot-maker/references/turned.md)

## 2. On which colour

```bash
python scripts/icons.py out/itik.png --try auto --to out                          # eight that it stands off from
python scripts/icons.py out/itik.png --try "#0b5cff,#ffe27a/#ffb800,#1d1836" --to out     # these; a / b is a gradient
```

It says how far the outline is from each colour: under 25 it gets lost. Take the brand's own colour if it passes. If not,
a lighter or darker one of the same family. Home screens are full of blue and white, so yellow, coral, mint and lilac are
found first. Use `icon-colours.png` to compare options. When the palette is fixed or the user delegates the choice, select a readable candidate and continue. When they ask for options, show the comparison.

## 3. Make them

```bash
python scripts/icons.py out/itik.png --on "#ffcf26" --name "Itik" --to public               # a website
python scripts/icons.py out/itik.png --on "#ffe27a,#ffb800" --for ios,android --to icons      # two colours: a gradient
```

| `--for` | What you get |
| --- | --- |
| `web` | `favicon.ico` (16, 32, 48), `icon-96`, `icon-192`, `icon-512`, a maskable one, `apple-touch-icon`, the manifest, and the tags to paste |
| `ios` | `AppIcon.appiconset` with the normal, dark and tinted icon, and the two layers for Icon Composer |
| `android` | `res/` with the adaptive icon (foreground, background, one colour), the round and old ones, and the 512 for the Play Store |
| `expo` | the pictures for `assets/images`, with the lines for `app.json`, also for the splash screen |
| `desktop` | `icon.icns`, `icon.ico`, `icon.png` for Electron and Tauri |
| `extension` | 16, 32, 48 and 128 for a browser extension |

`all`, or several with commas. In a tab and at 48 pixels and less it goes closer by itself: only the eyes and the mouth.

For a single target, files go directly into the destination. Multiple targets create separate platform folders. For example, `--for web,ios --to out/icons` gives `out/icons/web/favicon.ico` and `out/icons/ios/AppIcon.appiconset/`. Keep different characters in different destinations.

## 4. Look, then show

Open `icon-preview.png` yourself. It has the icon in a light and a dark tab, on a phone between others, in every shape,
and at 16 pixels, big enough to count them.

- At 16 pixels, are there still two eyes? If not: `--zoom 1.15`, or `--small` with a second picture that has less in it
  (without the hat, without glasses).
- In the circle, is anything cut off that matters? `--move 0,0.04` puts it a little lower, `--zoom 0.9` further away.
- Does it stand off in the dark tab as well?
- Next to other icons, would you find it first?

When the expression is clear but the character is hard to recognize, pull back the large crop first. Try `--zoom 0.92` for a wide hood or `--zoom 1.16` for a small face. If only the favicon fails, supply `--small` with its own PNG and matching JSON. Inspect at actual size after every change.

Show the preview and link the requested files. Check the ICO contains 16, 32 and 48 pixel entries. Verify the manifest references files that exist. For an existing app, merge the generated icon list with its existing metadata and adapt root-relative paths to its deployment base.

## 5. Put it in place

`references/files.md` says where every file goes: plain HTML, Next.js, Vite, WordPress, Xcode, Android Studio, Expo,
Electron, Tauri. Read the part you need.

Browsers keep old favicons for days. To see the new one: a private window, or `?v=2` behind its address.

## 6. What only a mascot can do

- **The tab falls asleep.** Render it with `--mood calm,sleepy` and add `--away out/itik-sleepy.png`: when somebody goes to
  another tab it shuts its eyes, and it wakes up when they come back. The script prints the few lines for it.
- **It dresses up.** The same recipe with another hat for a holiday or a launch is a new icon in minutes. Phones can switch
  between several (alternate icons on iOS, aliases on Android), and a website only swaps the file.
