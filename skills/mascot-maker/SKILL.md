---
name: mascot-maker
description: Design original 3D mascots from a brief, image reference or existing recipe. Use for character options, plush creatures, costumes, robots, living objects, poses, side views and three-quarter views, tools held in the right direction, hands, expressions, outfits, transparent art, Blender scenes and web puppet parts. Runs Blender with Python.
license: MIT
---

# Mascot maker

Write a short Python recipe, render it with Blender, inspect the result and refine the design. Keep the recipe so the next pose still looks like the same character. The renderer handles the geometry, materials, fur, camera and lights. No image generator is needed.

## The rules

Read [rules.md](references/rules.md) before the first design and go through its last check before you show anything. They are
corrections from a real app with more than sixty screens. The ones that are broken most often:

- **A new pose for every place.** Never the same picture twice, not mirrored, not recolored. The character stays the same one.
- **A hand really holds:** a fist, the thing goes in on one side and comes out on the other. Never floating in front of a paw.
- **Short arms.** Bring the thing to the hand. Do not stretch the arm.
- **He holds a thing the way a person really holds it** while standing like that. Think of that first, then write the angle. Never across the picture because
  there is room, and never aimed at the viewer like a needle because "he looks there". When he is turned, all of him is: hands, tool, knees, toes, soles.
  Both mistakes are measured: `aim()` and `--around`, see [turned.md](references/turned.md#first-how-would-you-hold-it).
- **Shown together, made together.** Light and dark, left and right, phone and desktop: same outfit, same things, same pose. Only the light changes.
- **The eyes of a costume are fixed,** straight ahead of him, the same in every picture. The one inside makes the faces.
- **Movement is rendered, whole.** Never a part turned on top of a finished picture. See `--film` below.
- **No live words or numbers on a 3D thing that moves.** They look stuck on.
- **One fault found means: look for it everywhere** and fix all of them, before somebody has to point at the second one.

## Take the rules along, not the examples

The recipes, the frog on the phone and the pictures in these guides are examples. Who it is, what he is made of, what he does, where he stands and from which side
we see him come from the prompt. Answer this in one line each before you build, and take the last column where the prompt does not say:

| Question | If the prompt does not say |
| --- | --- |
| Who is he, and what is he made of? | what fits the product, see [design.md](references/design.md) |
| What does he do there? | what the person does on that screen, or the answer to it |
| Which way does he look, and from where do we see him? | at us. Turned by 35 to 45 when he sits on something turned, stands next to something or uses a tool |
| What has a front, and what is its angle? | a table with one line for each, see [turned.md](references/turned.md#one-number-turns-all-of-him) |
| What does he hold: does he use it, read it, show it, hold it up or across? | one thing, and nothing if it does not help |
| What is seen next to it? | it is one design with that: light and dark, left and right, small and big |

## Start from the brief

Work out where the character lives, who sees it, what it does for them and which colors surround it. Use the conversation and available project files. Ask only about a missing detail that would change the design. If the user gives creative freedom, pick a direction and finish it.

- **A new mascot.** Give it a name, a recognizable outline and a habit. A firefly who delivers the last letter at night has a reason to carry lights. Let that habit decide the pose.
- **Several different mascots.** Vary the body, movement and job before choosing colors. For a study app try a bookmark that folds over the last line, a sleepy moth with a reading lamp and a timer on tiny feet. Compare them at equal height.
- **One mascot, several versions.** Keep one recipe. Hold the silhouette, face proportions, palette, markings and materials steady. Change the gesture, expression or object for each scene. For a new costume keep the wearer recognizable inside it.
- **An existing character.** Reuse its recipe when supplied. For inspiration from someone else's character, take broad traits and invent a new design. Separate the reference for the character from any references for layout or lighting.

Read [design.md](references/design.md) for proportions, silhouette and materials. With an open brief, explore a few distinct ideas before spending time on detail. A request for one specific character can go straight to a draft.

## Check the studio

Run from the project directory. Resolve script and recipe paths against this skill's folder. Keep drafts in `out/` and exclude `out/` and `.mascot-env/` from version control unless the user wants to publish selected outputs.

```bash
python scripts/doctor.py
```

Use the render command it prints in place of `<render>` below. Blender 4.2 or newer works. If it is missing, explain the roughly 400 MB download and 1 GB disk use before running `python scripts/doctor.py --install`. If rendering is unavailable, deliver the recipe and the exact command still needed. Identify any result that has not been rendered.

## Choose a body by what it needs to do

Copy the closest recipe into the project. Open only the relevant sections of [library.md](references/library.md) for arguments and materials.

| Design problem | Starting point in `recipes/` |
| --- | --- |
| A simple shape that reads in a tab | `presa.py`, `balyena.py` |
| A plush creature with hands, feet or wings | `sindi.py`, `tugtog.py` |
| A smaller face inside a furry suit | `buko.py`, `itik.py` |
| Armor, gloves and an object to grip | `pip.py` |
| One toy in different suits | `kalaro.py` |
| A pencil, a cup, a megaphone or an umbrella in one hand | `hawak.py` |
| Somebody who sits, seen from the side, with a tool in both hands | `kokak.py` |
| A floating guide or a single expressive shape | `multo.py`, `ulap.py`, `siga.py` |
| A product or food with a face | `kahon.py`, `halo.py` |
| A screen or robot with hard joints | `telebot.py` |
| Many arms or a four-footed animal | `pugita.py`, `ipon.py` |

Build the large shapes first. The character faces negative Y, X runs across the picture and Z rises from the floor. A typical body is about two units wide. Use `body.front(x, z)` for depth, `body.at(x, z)` for a point and normal and `body.around(z)` for a fitted band.

```python
from mascot import *

def build(m, pose):
    body = ball((0, 0, 1.22), (.94, .83, .99)).join(
        ball((0, 0, .63), (.86, .76, .65)), soft=.38)
    for s, arm in [(-1, "arm-left"), (1, "arm-right")]:
        z = 1.53 if pose == "hello" and s > 0 else .95
        body = m.limb(body, arm, (s*.67, 0, 1.12), (s*1.23, -.34, z), .31, .23, soft=.27)
    body = body.flat()
    m.fur(body, "#155ca8", "#9bdcff", patches=cheeks(body, .54, 1.04))
    m.face(body, 1.3, apart=.53, glow="#ffb340")
```

For a smooth toy use `m.add(body, color, "vinyl")` instead of fur. For a costume build the suit first, call `suit, kid = m.hood(...)`, then put fur on the suit and the expressive face on the kid. Give the hood's own eyes a fixed `mood="calm", mouth=None`. Check that teeth and trim clear both eyes and the smile in every expression.

## Make the hands tell the story

For a wave, glove, claw, sign, handle or two-handed pose read [Hands and grips](references/hands.md). Start with the point of contact, bend the elbow toward it, then add fingers only where they clarify the action. Grow soft arms with `m.limb()` before applying fur. Attach moving accessories to the correct arm. Test both the front view and a three-quarter view.

## Draft and inspect

```bash
<render> friend.py --draft --pose hello
python scripts/sheet.py out/friend-hello.png
<render> friend.py --around --pose hello          # front, turned, side and above, and a red arrow that says where his front is
```

Read what the renderer prints. A `NOTE` is something that it measured: a tool that lies across the picture or is aimed at us like a needle, a hat that the head comes through, an arm that
runs into the mouth. Mend it before you look at anything else, and do not explain it away.

With a tool, a turn or a costume, open the picture of `--around` and look at the view from above first: nose, both hands and his toes go the way of
the arrow, and what he uses is on that side of him. A picture that is only looked at from the camera is right one time and wrong the next.

Open the sheet. Check the outline at 32 px, the expression at 96 px and the joints, fingers, hair and props at full size. Look for light leaking through a grip, merged fingers, hidden lettering, floating hats, fur in the eyes and cropped tips. Test on light and dark backgrounds. Fix the largest visible problem first and render again. See [fixes.md](references/fixes.md) for specific symptoms.

Show complete characters side by side when the user wants to choose. If the direction is already settled, proceed to the requested outputs. Read [performance.md](references/performance.md) before a large batch.

## Render and hand off

| Deliverable | Command after `<render>` |
| --- | --- |
| Transparent PNG and matching crop metadata | `friend.py --final` |
| Editable Blender pose, camera and lighting alongside the PNG | `friend.py --final --blend` |
| Grounded hero or poster | `friend.py --final --ground` |
| Eight expressions with consistent framing | `friend.py --moods` |
| A movement: waving, ringing, jumping, two things that touch | `friend.py --film wave --size 720`, then `scripts/publish.py out/friend-wave-film` |
| Turned to the side, him alone | `friend.py --final --turn 40` |
| On or next to a phone, a tablet or a monitor, with the app live on it | `device.py --on friend.py` of **mascot-props**, see its [screens.md](../mascot-props/references/screens.md) |
| Neutral web rig with interchangeable expressions | `friend.py --taken-apart --mood calm,happy,wink --size 720` |

Use poses supported by the recipe. Several poses and several moods in one call produce every combination. Run separate commands for specific pairs. Inspect the printed filenames. The default pose can omit its suffix.

Keep the PNG beside its JSON for **mascot-icons**. Use **mascot-props** for matching objects and hats, **mascot-motion** to publish the parts and wire up interactions, and **mascot-ads** for layouts, stickers and videos. For a still on a website run `python scripts/publish.py out/friend.png --to public/mascots`. For a movement read [films.md](../mascot-motion/references/films.md) in mascot-motion: every moment is the whole mascot out of Blender. A saved Blender pose is editable. The web puppet has a separate rig. Run the two exports separately.

Deliver the requested assets, the recipe and a compact preview. Verify the actual files before reporting completion.
