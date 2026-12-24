---
name: mascot-motion
description: Bring a rendered mascot to life on a website or in a web app - it breathes, blinks, looks at the pointer, waves, jumps, dances, tips its hat, talks, and bends like a plush toy, in about 100 KB and without a library. Use it whenever a mascot or character has to move, greet, react to clicks, forms or chat, appear on a loading screen, an entrance, an empty state, a 404 page or a theme switch, and whenever a mascot on a page is slow, heavy, janky or looks like paper parts turning. Works in plain HTML, React, Next.js, Vue and Svelte.
license: MIT
---

# Mascot motion

`assets/mascot-puppet.js` is a web component, `<mascot-puppet>`. It takes the rig that **mascot-maker** makes and does the
acting. You decide when it acts, and why.

## 1. Get the rig

```bash
<render command> duck.py --taken-apart --size 720            # mascot-maker: twice as many pixels as it is ever big
python <mascot-maker>/scripts/publish.py out/duck-parts --to public/mascots --size 720 --kb 60
```

This gives three files: `duck.webp` (its one picture), `duck.json` (the rig) and `duck-still.webp` (the whole mascot,
for everybody who does not get the moving one). Only a flat PNG of a mascot? Then there is no rig: give the `<img>`
itself a small idle in CSS (`scale` from the ground point) and leave it at that.

More faces than calm and happy: `--mood calm,happy,wow,sleepy` when you render it. Each costs 2 to 4 KB.

## 2. Put it on the page

Copy `assets/mascot-puppet.min.js` into the project's static files.

```html
<script type="module" src="/mascot-puppet.min.js"></script>
<mascot-puppet src="/mascots/duck.json" style="width: 320px">
  <img src="/mascots/duck-still.webp" width="720" height="678" alt="Itik, a duck with a magnifying glass" />
</mascot-puppet>
```

Always keep the `<img>` inside. It is there before the script, it holds the place so that nothing jumps, and it is all
that people get who asked for less motion or to save data. Without it the page is empty until the script has run.

React and Next.js: copy `assets/Mascot.tsx`, `assets/mascot-puppet.js` and `assets/mascot-puppet.d.ts` next to each other, and
write `<Mascot name="duck" width={720} height={678} alt="..." />`. Vue and Svelte take the tag as it is (in Vue tell the
compiler: `isCustomElement: tag => tag === "mascot-puppet"`).

To look at a rig by itself: serve the project and open `assets/demo.html?rig=/mascots/duck.json`.

## 3. Tell it when

It breathes, blinks, glances about and looks at the pointer by itself, and now and then it does something small.

```js
const duck = document.querySelector("mascot-puppet");
duck.addEventListener("click", () => duck.play("jump"));       // a promise that ends with the act
duck.lookAt(field);                                            // keeps looking at an element; lookAt(null) lets go
duck.mood = "sleepy";                                          // or the attribute
duck.talk(1800);                                               // moves its mouth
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

Show the person the page, or a film of it (`mascot-ads/scripts/film.py`), not a list of parts.
