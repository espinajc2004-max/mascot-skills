---
name: mascot-props
description: Create toy-like 3D objects, matching illustration sets, hats, glasses and rewards in Blender, and realistic phones, tablets and monitors, turned to the side, with a live app or website on the screen. Use when a mascot should hold, wear, sit on or stand next to something, for device mockups on landing pages, or for transparent product illustrations. Use mascot-icons for app and favicon exports.
license: MIT
---

# Mascot props

Start with the job the object has in the picture. Use the existing character recipe when dressing a mascot. For a new character, build the body with **mascot-maker** first.

| Request | What to make |
| --- | --- |
| A single object | Render one transparent PNG. Pick a view that shows the identifying feature. |
| A collection | Share the palette, lighting and scale. Save each PNG separately, then make a comparison sheet. |
| The same mascot in hats | Keep one head and face. Change only the hat unless the brief calls for different characters. |
| A character carrying something | Work from the handle or edges back to the wrist and elbow. Hold it the way a person does. Check with `--around`. |
| A phone, a tablet or a monitor with your app on it, alone or with a mascot | `scripts/device.py`, see [step 5](#5-a-device-with-the-app-live-on-it). |

Things, without a character: a cup, a rocket, a pair of glasses. They come out of the same studio as the mascots, so on one
page they belong together.

They are made with the library of **mascot-maker**, which has to be installed too. It lies next to this skill: look for
`../mascot-maker/scripts/doctor.py` from this folder. If it is not there:

```bash
npx skills add espinajc2004-max/mascot-skills --skill mascot-maker
```

`python ../mascot-maker/scripts/doctor.py` reports the render command. If Blender is missing, follow the setup in **mascot-maker**. Run the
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

The icons in the navigation bar of an app are a set too, with rules of their own: one sign that they all share, one quiet tone for the
ones that wait, no words. Read [references/bar-icons.md](references/bar-icons.md) first.

## 4. With a mascot

Read **mascot-maker**'s [hands guide](../mascot-maker/references/hands.md) for placement and grip examples. Pick a method before adjusting fingers.

- A plush hand holds by closing: `fist()` at the point where the handle is, and the handle goes right through it. You see a piece of the thing, the hand, and the thing again. Never an open paw with something lying in front of it.
- **He holds it the way a person does,** standing like that. A pencil waits beside him with its tip up, a lamp goes half to the side, a rod goes up, a cup is upright.
  When he is turned, what he uses goes ahead of him. Never across the picture because there is room, never aimed at us like a needle. Ready things stand upright:
  `lean=20` leans one out, `nod=70` lays it down ahead of somebody who is turned. The table: [turned.md](../mascot-maker/references/turned.md#first-how-would-you-hold-it).
- What he shows is in front of the hand: a coin has the palm behind it and the thumb on its edge.
- Bring the thing to the hand, close to the body. An arm that is stretched to reach a prop is the second thing that people see. A board is at most as wide as the body.
- A mug or trophy has one grip. Create the limb first, then use `m.hold` once. If the handle is buried, increase `out` a little. If it floats, reduce it. Use `by` for a different point on the object.
- A sign or a box spans two hands. Place it once, compute the two edges from its dimensions, and bring the fingertips just over those edges. Keep words and labels clear. See `pip.py --pose sign` in mascot-maker.
- A custom cuff, glove or claw moves with its arm inside `with m.holding(arm):`. Put a separate call to `m.hold` outside the block.
- A hat needs the actual head surface. Choose the height of its rim first, then adjust lean. For headphones or a band around the body use a named part with `cut=True` when exporting motion.

```python
m.hold("arm-right", mug("#2f6bff"), 0.7, lean=-6)         # in a hand that m.limb() made; the fur closes round it
m.put(cactus(), (1.5, -0.2, 0), 0.9)                      # next to it, on the ground
m.wear(cap("#2468f5"), body, 1.7, lean=-5)                # on its head, measured to fit
m.glasses(body, 1.9, apart=0.5, lens="#0b0b12")           # on its nose
```

**A thing that is held never moves by itself.** A bell that rings, a flag, a lantern that swings: render the movement as a film of the whole mascot, see [films.md](../mascot-motion/references/films.md) in **mascot-motion**. Hand and thing get the same joint and the same number.

Check at the intended size. The prop should read clearly without covering the face. For a series, compare the same object in each hand or outfit before rendering the full set. A donut already stands upright in this library. Inspect each object's default orientation before rotating it.

## 5. A device with the app live on it

```bash
# A phone that looks to our left. <python> is the Python of the render command.
<python> scripts/device.py --yaw -22 --draft
# Somebody sits on it, and your own screen is on it.
<python> scripts/device.py --on ../mascot-maker/recipes/kokak.py --app today.html
# He stands next to a tablet, in the colour of the product.
<python> scripts/device.py tablet --on friend.py --at right --accent "#ff5c8a"
```

It gives a picture with a clear window where the glass is, the `matrix3d` that lays your HTML on it, and a page that shows both. The screen stays sharp and
live. [references/screens.md](references/screens.md) has all options by what people ask for, how it works, what it stands in, and the check. Read it before you build a
device in any other way: a white card with round corners is not a phone.

## 6. Hand over

```bash
python ../mascot-maker/scripts/publish.py out/things-mug.png --to public/things --sizes 240,480 --kb 40     # light WebP and the <img>
```

For a gallery include a contact sheet, short names and one transparent file per object. Check the first, middle and last item against the requested size. The renderer can share the first item's pixel scale across a batch. Render individually when exact longest sides matter.

For a feature section 240 pixels wide on screen, 480 is enough. A thing as an app icon or in the browser tab:
**mascot-icons**. In posts, stories and banners: **mascot-ads**.

No real products, logos or brands: a phone, not somebody's phone. What people sell themselves they can of course ask for.
