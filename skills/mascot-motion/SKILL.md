---
name: mascot-motion
description: Animate a mascot on a website or in an app using a lightweight web puppet. Use for waving, blinking, dancing, form reactions, pointer tracking, custom actions and accessible still fallbacks. Use mascot-ads to record the puppet as a video.
license: MIT
---

# Mascot motion

Start by checking what exists. A recipe can produce a rig. A published rig needs its JSON and matching WebP atlas. A still alone can support a small idle effect. For an editable 3D scene use **mascot-maker** with `--blend`. Browser actions are separate from Blender keyframes.

`assets/mascot-puppet.js` is a web component, `<mascot-puppet>`. It takes the rig that **mascot-maker** makes and does the
acting. You decide when it acts, and why.

## 1. Get the rig

Use the installed mascot-maker folder for `<mascot-maker>` and its doctor command for rendering.

Use the installed mascot-maker folder for `<mascot-maker>` and its doctor command for rendering.

```bash
<render command> <mascot-maker>/recipes/itik.py --taken-apart --size 720            # mascot-maker: twice as many pixels as it is ever big
python <mascot-maker>/scripts/publish.py out/itik-parts --to public/mascots --size 720 --kb 60
```

This gives three files: `itik.webp` (its one picture), `itik.json` (the rig) and `itik-still.webp` (the whole mascot,
for everybody who does not get the moving one). Only a flat PNG of a mascot? Then there is no rig: give the `<img>`
itself a small idle in CSS (`scale` from the ground point) and leave it at that.

### Pick a pose that can move

Start with both hands out to the sides, away from the face, with room to swing. Use a free hand for waving. Keep a two-handed grip still relative to its prop, or switch to a separate free-hand pose first. Attach a glove or a one-handed prop to the same limb that moves it. A rigid sign held by both hands should not be duplicated across the two arms.

For a costume, leave the outer eyes fixed and give the inner face the changing moods. Put the resting mood first. Include the mood an action needs, often `happy`, then add only the extra expressions the interface actually uses.

For example, using the maker's installed `buko.py` recipe:

```bash
<render command> <mascot-maker>/recipes/buko.py --pose rest --mood calm,happy,wink --taken-apart --size 760
python <mascot-maker>/scripts/publish.py out/buko-rest-parts --to public/mascots --size 760 --kb 115
```

The folder includes the pose but the published name comes from the recipe or `--name`. The example writes `buko.json`. Use distinct names when publishing multiple rigs of one mascot.

## 2. Put it on the page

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

## 3. Tell it when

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

## 4. Keep it light

`references/performance.md` has the budgets and how to measure. The short version:

- One mascot that acts per screen. Others may only breathe.
- It never holds up the page: the still is an ordinary image, the script is a module (it waits), the rig is fetched when
  the mascot is nearly in view.
- Nothing runs off screen or in a hidden tab. That is built in, so do not wrap it in a loop of your own.
- Do not animate `width`, `top`, `filter` or shadows round it. Transforms and opacity, nothing else.

## 5. Look before you say it is done

Open the page and see it with your own eyes, on a phone's width and on a wide one:

- Before the script, and with `prefers-reduced-motion: reduce`, there is a whole, still mascot in the same place.
- When the puppet takes over nothing moves by a pixel.
- Arms bend out of the body. If you see one turning round a point like paper, it was not made with `m.limb()`.
- It does not cover anything that can be pressed, and it does not act while somebody reads or types next to it.
- It has a name for people who do not see it (`alt`), or an empty `alt` when it is only decoration.

If the still never changes, check reduced motion and data-saving preferences, then the JSON request, the atlas URL relative to that JSON and the `data-live` attribute. Keep the fallback intact. Test a full gesture, a second interaction and the return to rest. Look at the wrist at maximum extension and check the top of the frame during a jump.

Show the person the page, or a film of it (`mascot-ads/scripts/film.py`), not a list of parts.
