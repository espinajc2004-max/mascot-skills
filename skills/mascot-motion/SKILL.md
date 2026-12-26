---
name: mascot-motion
description: Make a mascot move, for a website or an app. Films out of Blender for everything that limbs do - waving, jumping, ringing, clapping, pulling, holding - as one light animated picture, and a small web puppet for looking at the pointer and talking. Use for animations, loops, loading and success states, reminders, hover and press reactions, whole landing pages and hero sections with a mascot, matching light and dark versions, reduced motion. Use mascot-ads for videos.
license: MIT
---

# Mascot motion

**The movement comes out of Blender.** A mascot is one body: when a part of it moves, the whole of it is rendered again for that
moment, and the page plays the moments. Never cut an arm, a tail, a bell or a flag out of a finished picture and turn it on
top of the rest. Everybody sees that it was laid on.

## 0. Film or puppet

| What it does | Make |
| --- | --- |
| Waves, jumps, claps, rings, pulls, presses, writes, balances, holds something that swings, breathes, sleeps, blinks | **a film** (step 1). This is the normal way, also in an app |
| Follows the pointer, moves its mouth while a voice talks, changes its mood while somebody types | a puppet (step 2) |
| Only a flat picture exists, no recipe | the whole picture may breathe or hop, about its feet. Nothing else: say that a film needs the recipe |

Not sure? A film.

A whole landing page, or a first screen where he sits on a phone and is alive: [references/page.md](references/page.md). It has the order of the
parts, the layers, his breath and his glance, three sizes, light and dark as one design, and how to do it for another product.

## 1. A film

Read [references/films.md](references/films.md). It has the whole way: the key moments, the code, a table with timing that
works, what to do when two things touch, and the test. In short:

```python
# in the recipe
FILMS = dict(wave=dict(
    moments=[dict(), dict(right=-13), dict(right=-28, left=5), dict(right=5, left=-3), dict(blink=1)],      # the first one is the pose itself
    play=[(0, 360), (1, 70), (2, 130), (1, 70), (3, 130), (1, 70), (2, 130), (1, 70), (3, 140), (0, 420), (4, 100), (0, 260)],
))
hand = swing((1.54, -0.44, 1.62), shoulder, up=m.act["right"])       # in build(), for the hand and for all that it holds
```

```bash
<render command> <mascot-maker>/recipes/tugtog.py --film wave --size 720
python <mascot-maker>/scripts/publish.py out/tugtog-wave-film --to public/mascots
```

You get `tugtog-wave.webp`, one picture that moves by itself, a still for people who want no movement, a small `.json` that
says when it hits, and `check.png`.

**Open `check.png` every time, before anybody else sees the film.** The joint has to be one fur and one shade in every
moment, only what moves may be dark in the grey row, and nothing may be cut off. If the renderer said `NOTE arm-right runs into
...`, look at that moment big: a hand that goes through a mouth is seen, also when it lasts 70 ms. If anything fails, do it again.

- Get ready, act, stay for a quarter of a second, spring back. The rest of the body answers.
- A hand and what it holds: one joint, one number.
- Sound, light and buzzing start at the hit, which the `.json` tells you, not when the film starts.
- Every screen its own movement, one that only makes sense there.
- He holds it the way a person does, in every moment: not across the picture, not aimed at us like a needle. `--around` on the pose before you film it.

## 2. A puppet

For what cannot be known before: where the pointer is, what somebody types, what a voice says. `assets/mascot-puppet.js` is a
web component, `<mascot-puppet>`. It bends **one** picture of the mascot, so it is good for a glance, a breath, a nod and a
small wave with an empty hand. It is not for hands that hold, hit or touch anything, and not for big moves: make a film.

### Get the rig

Use the installed mascot-maker folder for `<mascot-maker>` and its doctor command for rendering.

```bash
<render command> <mascot-maker>/recipes/itik.py --taken-apart --size 720            # mascot-maker: twice as many pixels as it is ever big
python <mascot-maker>/scripts/publish.py out/itik-parts --to public/mascots --size 720 --kb 60
```

This gives three files: `itik.webp` (its one picture), `itik.json` (the rig) and `itik-still.webp` (the whole mascot,
for everybody who does not get the moving one). Only a flat PNG of a mascot? Then there is no rig: give the `<img>`
itself a small idle in CSS (`scale` from the ground point) and leave it at that.

#### Pick a pose that can move

Start with both hands out to the sides, away from the face, with room to swing. Use a free hand for waving. Keep a two-handed grip still relative to its prop, or switch to a separate free-hand pose first. Attach a glove or a one-handed prop to the same limb that moves it. A rigid sign held by both hands should not be duplicated across the two arms.

For a costume, leave the outer eyes fixed and give the inner face the changing moods. Put the resting mood first. Include the mood an action needs, often `happy`, then add only the extra expressions the interface actually uses.

For example, using the maker's installed `buko.py` recipe:

```bash
<render command> <mascot-maker>/recipes/buko.py --pose rest --mood calm,happy,wink --taken-apart --size 760
python <mascot-maker>/scripts/publish.py out/buko-rest-parts --to public/mascots --size 760 --kb 115
```

The folder includes the pose but the published name comes from the recipe or `--name`. The example writes `buko.json`. Use distinct names when publishing multiple rigs of one mascot.

### Put it on the page

Copy `assets/mascot-puppet.min.js` into the project's static files.

```html
<script type="module" src="/mascot-puppet.min.js"></script>
<mascot-puppet src="/mascots/itik.json" style="width: 320px">
  <img src="/mascots/itik-still.webp" width="720" height="678" alt="Itik, a duck with a magnifying glass" />
</mascot-puppet>
```

Always keep the `<img>` inside. It is there before the script, it holds the place so that nothing jumps, and it is all
that people get who asked for less motion or to save data. Without it the page is empty until the script has run.

React and Next.js: copy `assets/Mascot.tsx`, `assets/mascot-puppet.js` and `assets/mascot-puppet.d.ts` next to each other, and
write `<Mascot name="itik" width={720} height={678} alt="..." />`. Vue and Svelte take the tag as it is (in Vue tell the
compiler: `isCustomElement: tag => tag === "mascot-puppet"`).

Use the actual still's width and height above. Serve the page over HTTP so the component can fetch the JSON and its atlas. To try a rig separately, serve the demo and component files from this skill and open `assets/demo.html?rig=/mascots/itik.json` on the same server.

### Tell it when

It breathes, blinks, glances about and looks at the pointer by itself, and now and then it does something small.

```js
const itik = document.querySelector("mascot-puppet");
itik.addEventListener("click", () => itik.play("jump"));       // a promise that ends with the act
itik.lookAt(field);                                            // keeps looking at an element; lookAt(null) lets go
itik.mood = "sleepy";                                          // or the attribute
itik.talk(1800);                                               // moves its mouth
```

| Act | When |
| --- | --- |
| `wave` | hello and goodbye. Without arms it lifts its hat, without a hat it hops |
| `jump` | it was pressed, something small went well |
| `cheer` | the big moment: paid, sent, finished. Once |
| `dance` | waiting that is nearly over, music, a party |
| `nod` `shake` | yes and no: a field is right or wrong |
| `wobble` | somebody pokes it |
| `tip` | polite: thank you, welcome back. Needs a hat |
| `look` | it is searching, or nothing was found |

`idle="off"` stops the small things by itself, `idle="nod,look"` allows only those. `enter="pop"`, `"drop"` or `"peek"` is how it
comes in the first time that it is seen. Acts of your own: read `references/acting.md` first, then
`MascotPuppet.act("bow", () => ({ ms, mood, bones }))`.

Loading screens, entrances, forms, passwords, chat, empty pages and theme switches: `references/moments.md` has a tested
way for each. Read the part you need.

## 3. Keep it light

`references/performance.md` has the budgets and how to measure. The short version:

- One mascot that acts per screen. Others may only breathe.
- A film of 8 to 14 steps at 560 px is 100 to 300 KB. Show its still first, and `loading="lazy"` for all that are further down.
- It never holds up the page: the still is an ordinary image, the script is a module (it waits), the rig is fetched when
  the mascot is nearly in view.
- Nothing runs off screen or in a hidden tab. That is built in, so do not wrap it in a loop of your own.
- Do not animate `width`, `top`, `filter` or shadows round it. Transforms and opacity, nothing else.

## 4. Look before you say it is done

Open the page and see it with your own eyes, on a phone's width and on a wide one. Then once slowly: DevTools, Animations, 10 %.

- **Light and dark next to each other:** is the light the only difference? The same hat, glasses, thing and pose in both.
- **Does anything look laid on top?** An edge at a shoulder, a shade that stays behind, a prop that slides in the hand, one
  part that moves while the rest is stiff. Then it is not finished, whatever the reason is.
- Before the script, and with `prefers-reduced-motion: reduce`, there is a whole, still mascot in the same place.
- When the puppet takes over nothing moves by a pixel.
- Arms bend out of the body. If you see one turning round a point like paper, it was not made with `m.limb()`, or it should
  have been a film.
- It does not cover anything that can be pressed, and it does not act while somebody reads or types next to it.
- It has a name for people who do not see it (`alt`), or an empty `alt` when it is only decoration.

If the still never changes, check reduced motion and data-saving preferences, then the JSON request, the atlas URL relative to that JSON and the `data-live` attribute. Keep the fallback intact. Test a full gesture, a second interaction and the return to rest. Look at the wrist at maximum extension and check the top of the frame during a jump.

Show the person the page, or a film of it (`mascot-ads/scripts/film.py`), not a list of parts.
