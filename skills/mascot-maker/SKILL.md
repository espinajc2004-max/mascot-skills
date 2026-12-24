---
name: mascot-maker
description: Design and render original 3D mascots - furry creatures, somebody in a costume, round toys that change suits, robots, animals, ghosts and clouds without feet, food and things with a face - with Blender driven by a short Python recipe (no modelling by hand, no image generator). Use it whenever somebody wants a mascot, character, monster, plush, furry logo figure or brand animal for an app, game, website, theme, ad, empty state, 404 page, app icon or stickers, and to change one they have (new pose, mood, hat, colour, costume or angle), even if they only say "make our app cuter" or "we need a character".
license: MIT
---

# Mascot maker

You write a recipe of 30 to 80 lines and `scripts/render.py` makes a picture of it with a clear background. The library
already knows what takes long to get right: fur that stays off the face, hats that are measured to the head, light, and
framing. What is left is design, so that is where your time goes.

The design is yours, so it is only as good as your eye for it. If you are a small, fast model, tell the person once that a
larger one will make a better mascot, and then do your best: more drafts, one change at a time.

Paths below are relative to this skill's folder. Run the commands from the project you work in: pictures go to `out/`
there. Add `out/` and `.mascot-env/` to its `.gitignore`.

## 1. See what is here

```bash
python scripts/doctor.py
```

It prints the exact command to render with. If Blender is missing it says so; `python scripts/doctor.py --install` puts
it in `.mascot-env/` in the project (it downloads about 400 MB and takes 1 GB on disk, so tell the person before you do
it). An installed Blender 4.2 or later works as well.

## 2. Settle who it is

You need four things: what the product does, who it is for, where the mascot will live (hero, card, ad, icon, chat), and
the colours that are around it. Take them from the conversation or the project; ask only for what you cannot find.

Read `references/design.md` now. It is short, and it is the difference between a mascot and a blob with eyes.

Then write three directions, one sentence each: **who it is, what it does for the user, and the one thing it has on or
holds.** Make them different in kind, not only in colour:

| Kind | What it is | Good for | Start from (`recipes/`) |
| --- | --- | --- | --- |
| Lump | one furry shape, one thing on it | small sizes, sets of several, icons | `presa.py` `balyena.py` |
| Costume | a furry suit with somebody smooth inside | a main character with a story | `itik.py` |
| Creature | a whole body with arms, feet, a big face | dancing, waving, holding things | `tugtog.py` |
| Toy | one round smooth body on short legs, and suits to change | games, seasons, running and jumping | `kalaro.py`: corn, shark, cactus |
| Floater | no feet, it hangs in the air | dark mode, cloud, privacy, empty pages | `multo.py` `ulap.py` |
| One shape | no arms, no feet: a flame, a drop | streaks, scores, loading | `siga.py` |
| Thing with a face | the product itself, alive | delivery, food, books | `kahon.py` `halo.py` |
| Robot | a hard shell and a face made of light | assistants, gadgets | `telebot.py` |
| Many arms | an octopus, somebody busy | support, many things at once | `pugita.py` |
| Four feet | the head in front, the back behind | animals that walk, saving, patience | `ipon.py` |

With fur or without: `vinyl`, `clay` and `glass` are as good, and two of them on one body are better than one.

## 3. Write a recipe

Copy the nearest recipe next to the project's own files and change it. The skeleton is always the same:

```python
from mascot import *

def build(m, pose):                     # the ground is z = 0, it looks at you, a body is about 2 wide
    body = ball((0, 0, 1.3), (1.0, 0.9, 0.9)).join(ball((0, 0, 0.6), (1.05, 0.92, 0.6)), soft=0.4).flat()
    m.fur(body, "#5a6fe0", "#b9c5ff", patches=cheeks(body, 0.55, 1.15))
    m.face(body, 1.35, apart=0.52)
    with m.part("hat", pin=(0, 0, 1.8)):
        m.wear(beanie("#ff5d73"), body, 1.72, lean=-6)
```

`references/library.md` lists every shape, look, hat, eye, mouth and thing with its arguments, 46 ready things among them. Read the parts that you
need. Do not read the library's source for that.

Arms are never stuck on. `body = m.limb(body, "arm-right", shoulder, hand, 0.36, 0.29, soft=0.34)` lets one grow out of
the body, under the same fur, and on a page it bends like a plush toy instead of turning like a paper puppet.

Measure, never guess: `body.front(x, z)` is where the surface is, `body.at(x, z)` gives the point and its direction,
`body.around(z)` the way round it. A thing that floats or sinks in was placed by guessing.

## 4. Draft, look, change

```bash
<render command> my-mascot.py --draft                       # about 15 seconds
python scripts/sheet.py out/my-mascot.png                   # on light, on dark, at 96 and 32 px, in one picture
```

Look at the sheet yourself and go through this before anybody else sees it:

- At 32 px, is it still clear what it is? If not, the shape is wrong, not the details.
- Does it look at you, and is it friendly? Eyes wet and round, not flat, not lost in the fur.
- Is it one skin? Arms, ears and tail grow out of the body, with no line where they begin (`m.limb()`).
- Does everything touch what it sits on? No gaps under a hat, nothing through the head.
- Do the colours stand off the light and the dark ground?
- Is there one thing too many? Take it off.

Two or three rounds are normal. `references/fixes.md` has the cause of what most often looks wrong.

**Show people finished mascots.** Three directions side by side (`sheet.py a.png b.png c.png --plain`), each whole, on a
colour. Not the parts, the steps, or the wireframe: nobody can judge a mascot from its pieces.

## 5. Make what is needed

```bash
<render command> my-mascot.py --final                       # 1600 px, for print, ads and heroes
<render command> my-mascot.py --ground                      # with a soft shadow under it
<render command> my-mascot.py --moods                       # calm cheer happy wow wink sleepy sad grumpy
<render command> my-mascot.py --pose cheer --turn -25       # a pose of the recipe, from the side
<render command> my-mascot.py --taken-apart                 # for a mascot that moves on a page
python scripts/publish.py out/my-mascot.png --to public/mascots         # light WebP, with the <img> to paste
python scripts/publish.py out/my-mascot-parts --to public/mascots       # one picture and a rig, for mascot-motion
python scripts/publish.py out/my-mascot.png --to public --icon "#ffcf26"  # a quick favicon; mascot-icons makes all of them
```

`publish.py` gives every picture a budget and says when it does not fit. Read `references/performance.md` before you
render many pictures, or when a page or a render is slow.

Keep the recipe in the project. It is the source of the mascot: next month's hat is one line in it.

## 6. What comes next

- It has to move on a page, greet, load, react: the **mascot-motion** skill, with the rig from `--taken-apart`.
- Posts, stories, banners, stickers, films: the **mascot-ads** skill, with `--final --ground` pictures.
- An app icon, the picture in the browser tab, every size of both: **mascot-icons**, with a `--size 1900` picture.
- Something for it to hold or wear, or objects in the same look for the rest of the page: **mascot-props**.

If those skills are not installed, the pictures work anywhere as they are.
