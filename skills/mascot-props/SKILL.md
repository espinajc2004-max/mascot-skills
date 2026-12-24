---
name: mascot-props
description: Make 3D objects in the same soft, toy-like look as the mascots, with Blender driven by a short Python recipe - 46 ready ones (mug, iced drink, gift, trophy, rocket, phone, laptop, bell, lock, camera, glasses, cactus and more), twelve hats, and any other thing you can describe - as pictures with a clear background for feature sections, empty states, onboarding, badges, ads and app icons, or for a mascot to hold, wear or sit on. Use it whenever somebody wants 3D icons, 3D illustrations, props, items, accessories, hats, glasses, rewards or a matching set of objects, or wants their mascot to hold or wear something new, even if they only say "make these icons 3D".
license: MIT
---

# Mascot props

Things, without a character: a cup, a rocket, a pair of glasses. They come out of the same studio as the mascots, so on one
page they belong together.

They are made with the library of **mascot-maker**, which has to be installed too. It lies next to this skill: look for
`../mascot-maker/scripts/doctor.py` from this folder. If it is not there:

```bash
npx skills add espinajc2004-max/mascot-skills --skill mascot-maker
```

`python ../mascot-maker/scripts/doctor.py` prints the command to render with, and gets Blender if it is missing. Run the
commands from the project you work in; pictures go to `out/`.

## 1. Is it there already?

46 things are ready. Nearly all take colours: `mug("#12b5a5")`.

| | |
| --- | --- |
| Food and drink | `mug` `glass` `boba` `donut` `icecream` `cupcake` |
| To win and celebrate | `gift` `balloon` `trophy` `medal` `star` `heart` `coin` `bolt` `tick` |
| To go somewhere | `rocket` `plane` `pin` `umbrella` `parcel` `suitcase` |
| To work and learn | `bulb` `book` `books` `pencil` `clock` `calendar` `camera` `phone` `laptop` `lock` `key` `bell` `mail` `megaphone` `mic` `gamepad` `magnifier` |
| To have around | `bag` `glasses` `plant` `cactus` `cloud` `sun` `moon` `shield` |
| Hats, with `worn(...)` | `cap` `beanie` `chef` `hardhat` `sunhat` `graduate` `nightcap` `party` `crown` `headphones` `flowers` `leaves` |

```bash
<render command> recipes/things.py --pose mug,gift,rocket --up 18          # one picture each, without --draft for real
```

`references/things.md` has their arguments, and how to build your own.

## 2. Make a new one

```python
from mascot import *

def build(m, pose):
    m.put(teapot("#ff6238"), size=2, spin=-24)

def teapot(color, lid="#ffffff"):
    pot = ball((0, 0, 0.4), (0.42, 0.4, 0.38)).flat(0.02, 0.06)
    pot = pot.join(limb((0.34, 0, 0.36), (0.62, 0, 0.66), 0.09, 0.05), ring((-0.44, 0, 0.42), 0.17, 0.09, "y"), soft=0.06)
    return Thing((pot, color, "gloss"), (disc((0, 0, 0.76), 0.2, 0.06), lid, "gloss"), (ball((0, 0, 0.83), 0.055), lid, "gloss"), grip=(-0.6, 0, 0.42))
```

A thing is a function that gives a `Thing`: a list of (shape, colour, look). It is about 1 high, stands on `z = 0`, looks
at you, and says with `grip` where a hand would hold it. Three to eight shapes are enough for almost anything.

What makes it look like a toy and not like a technical drawing:

- **Fat.** Thicker, rounder and shorter than the real one: a mug nearly as wide as it is high, a key with a fat ring.
- **No sharp edges.** `round=` on every box, `soft=` on every join.
- **Two colours and one small accent.** A third big colour makes it noise.
- **One thing that says what it is**, bigger than it is in life: the lens of the camera, the dot on the bell.
- **Two looks next to each other**: clay with gloss, gloss with metal, glass with what is in it.

Draft it (`--draft`, a few seconds), look at it at 64 pixels, and change it. If somebody has to ask what it is, the outline
is wrong, not the details.

## 3. A set

Things for one page are a family: the same angle, the same light, the same few colours, one thing per idea.

| Idea | Thing | Idea | Thing |
| --- | --- | --- | --- |
| fast | `bolt` `rocket` | safe | `shield` `lock` |
| an idea, a tip | `bulb` | news | `bell` `megaphone` |
| saved, backup | `cloud` | reward, streak | `trophy` `star` `coin` |
| message, support | `phone(app="chat")` `mail` | plan, deadline | `calendar` `clock` |
| buy, order | `bag` `parcel` | where | `pin` |
| learn | `books` `pencil` | search | `magnifier` |

Pick three or four colours from the product and give every thing two of them. Render all with one command, so that nothing
differs, and look at them side by side: `python ../mascot-maker/scripts/sheet.py out/*.png --plain`.

## 4. With a mascot

```python
m.hold("arm-right", mug("#2f6bff"), 0.7, lean=-6)         # in a hand that m.limb() made; the fur closes round it
m.put(cactus(), (1.5, -0.2, 0), 0.9)                      # next to it, on the ground
m.wear(cap("#2468f5"), body, 1.7, lean=-5)                # on its head, measured to fit
m.glasses(body, 1.9, apart=0.5, lens="#0b0b12")           # on its nose
```

One thing per mascot is usually right. If it needs several, give it more arms, not more hats.

## 5. Hand over

```bash
python ../mascot-maker/scripts/publish.py out/things-mug.png --to public/things --sizes 240,480 --kb 40     # light WebP and the <img>
```

For a feature section 240 pixels wide on screen, 480 is enough. A thing as an app icon or in the browser tab:
**mascot-icons**. In posts, stories and banners: **mascot-ads**.

No real products, logos or brands: a phone, not somebody's phone. What people sell themselves they can of course ask for.
