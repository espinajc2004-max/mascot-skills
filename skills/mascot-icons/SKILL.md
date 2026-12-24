---
name: mascot-icons
description: Make an app icon, a favicon and every size of both out of a mascot, an object or any picture with a clear background - for browser tabs, iPhone, Android (adaptive, round and one-colour), PWA and maskable icons, Expo, Electron, Tauri and browser extensions - and see it in a tab, on a phone and at 16 pixels before it ships. Use it whenever somebody wants an app icon, favicon, tab icon, browser icon, PWA icon, apple-touch-icon, launcher icon or store icon, says that theirs is blurry, generic or gets lost, or wants their mascot in the browser tab, even if they only say "the tab still has the default logo".
license: MIT
---

# Mascot icons

`scripts/icons.py` turns one picture into every icon that a website or an app needs. You decide three things: what is on
it, how close, and on which colour. It only needs Python with Pillow and numpy (`python -m pip install pillow numpy`).

Paths below are relative to this skill's folder. Run the commands from the project you work in.

## 1. What is on it

One thing. No words: nobody can read them at this size.

| The product has | Put on it | The picture |
| --- | --- | --- |
| a mascot | its **face, up close**. A whole body is a dot in a tab | **mascot-maker**: `<render command> duck.py --size 1900`, without `--ground` |
| no mascot, but one clear thing | that thing: a bell, a cup, a rocket | **mascot-props**: `<render command> recipes/things.py --pose bell --size 1200` |
| a logo that has to stay | the logo | its PNG with a clear background, 1024 px or more |

The render writes a small `.json` next to its picture that says where the face is. Keep them together, and the crop is
right by itself. A calm or happy face works best: a wink or closed eyes are gone at 16 pixels.

## 2. On which colour

```bash
python scripts/icons.py out/duck.png --try auto --to out                          # eight that it stands off from
python scripts/icons.py out/duck.png --try "#0b5cff,#ffe27a/#ffb800,#1d1836" --to out     # these; a / b is a gradient
```

It says how far the outline is from each colour: under 25 it gets lost. Take the brand's own colour if it passes. If not,
a lighter or darker one of the same family. Home screens are full of blue and white, so yellow, coral, mint and lilac are
found first. Show the person `icon-colours.png` and let them choose.

## 3. Make them

```bash
python scripts/icons.py out/duck.png --on "#ffcf26" --name "Itik" --to public               # a website
python scripts/icons.py out/duck.png --on "#ffe27a,#ffb800" --for ios,android --to icons      # two colours: a gradient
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

## 4. Look, then show

Open `icon-preview.png` yourself. It has the icon in a light and a dark tab, on a phone between others, in every shape,
and at 16 pixels, big enough to count them.

- At 16 pixels, are there still two eyes? If not: `--zoom 1.15`, or `--small` with a second picture that has less in it
  (without the hat, without glasses).
- In the circle, is anything cut off that matters? `--move 0,0.04` puts it a little lower, `--zoom 0.9` further away.
- Does it stand off in the dark tab as well?
- Next to other icons, would you find it first?

Then show that picture to the person, not the single files.

## 5. Put it in place

`references/files.md` says where every file goes: plain HTML, Next.js, Vite, WordPress, Xcode, Android Studio, Expo,
Electron, Tauri. Read the part you need.

Browsers keep old favicons for days. To see the new one: a private window, or `?v=2` behind its address.

## 6. What only a mascot can do

- **The tab falls asleep.** Render it with `--mood calm,sleepy` and add `--away out/duck-sleepy.png`: when somebody goes to
  another tab it shuts its eyes, and it wakes up when they come back. The script prints the few lines for it.
- **It dresses up.** The same recipe with another hat for a holiday or a launch is a new icon in minutes. Phones can switch
  between several (alternate icons on iOS, aliases on Android), and a website only swaps the file.
