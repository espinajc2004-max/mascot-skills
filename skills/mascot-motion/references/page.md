# A whole page with a mascot, and a first screen that is alive

How a landing page with a mascot is built, from the first idea to the last check. The example is the page of
[Dilis](../../../examples/dilis), a todo app, made on 26 December 2026. **Take the order and the rules, not the sea.** Your product has
a world of its own, and [For another product](#for-another-product) shows how to find it.

[One world](#one-world) · [One sentence for each part](#one-sentence-for-each-part) · [The first screen, in layers](#the-first-screen-in-layers) ·
[He is alive](#he-is-alive) · [Three sizes](#three-sizes-three-compositions) · [Shown together, made together](#shown-together-made-together) ·
[Buttons](#buttons-out-of-blender-words-out-of-the-page) · [A film](#a-film-on-the-page) · [Sent back](#sent-back) · [Weight](#weight) ·
[For another product](#for-another-product) · [The check](#the-check)

![The first screen: a big headline on the left, an island over a reef, and on the right a phone turned to the left. The mascot sits on it, and the download button hangs from his fishing rod](page/hero.webp)

## One world

Before the first section, three answers in one sentence each: **who is he, where does he live, what does he do all day?** Every picture on the
page then comes out of that place, under the same light. Dilis is a small fish. So the first screen is an island over a reef, the phones stand in
sand, the dark theme is the deep sea with a submarine, the download is a treasure chest, and at the end he floats away and waves.

A page whose parts each have a look of their own reads as a template with a mascot stuck on it.

- 60 % quiet, 30 % from his body, 10 % for the accent. The accent is for what can be pressed.
- One round, heavy font that fits his shape. Headlines of two to eight words.
- The places are rendered. No code gradient next to fur.

## One sentence for each part

A part has one sentence, one picture and one movement. If it needs two sentences, it is two parts. He has another pose in each.

| Part | What it has to do | Ours |
| --- | --- | --- |
| First screen | say what it is, show the app, one button | "Small fish. Big plans." He sits on the phone and fishes the button |
| Film | a story, 30 to 40 seconds, not a list of functions | a poster with a play button. He stands next to it twice: with a clapperboard and with popcorn |
| The idea | what nobody else has | "Every todo gets a start and an end." Two posters, and he bangs his cymbals at both |
| The app | real screens, live | "One app. Four places." One phone that folds out in four |
| When the app is closed | show where it still works | "He rings, even when the app is closed." Three phones in the sand |
| A surprise | something to press | "Lights off." His submarine shines over the phone, and the app turns to the light theme where the light falls |
| What people share | make them want one | "Show what you did." He has a camera, and the pictures hang from a line that is tied to his fin |
| The button again | the same button, one more reason | "Take him home." He comes out of a treasure chest |
| The end | a goodbye, a link, a name | "See you tomorrow." He floats in his swim ring and waves |

![Four of the parts: the film with him on both sides, three phones in the sand, the submarine that lights up the phone, and the goodbye](page/parts.webp)

What does not say anything goes: three steps like "1 download, 2 install, 3 open" were left out, everybody knows them.

## The first screen, in layers

![The same first screen taken apart: the place, the live screen, the mascot on the phone, the sand before it, and the button that hangs from his rod](page/layers.webp)

From the back to the front:

| | Layer | What it is | Moves |
| --- | --- | --- | --- |
| 1 | The place | one render for each size of page, calm where the words go | no |
| 2 | Small life | fish, each a picture of its own | drifts |
| 3 | The words | a real `<h1>`, a line, a menu | no |
| 4 | The app | live HTML at 390 by 844, laid on the glass. See [screens.md](../../mascot-props/references/screens.md) | the one on the screen bobs |
| 5 | He on the phone | **one** render of both, clear where the glass is | see below |
| 6 | The ground before it | a strip of the place, over the foot of the phone, so that it stands | no |
| 7 | What he brings | the line, the hook, the button. It hangs from a point that the render gives: `points.tip` | swings |

**What he does brings the button.** He fishes it, so people look at him and end at the button. If he only stands next to it, change what he does.

He looks at the words or at the button, never out of the picture, and he is turned as much as the phone needs:
[turned.md](../../mascot-maker/references/turned.md).

## He is alive

Nothing of him is cut out and turned. **Whole pictures of him, rendered by the same camera, come and go over the first one.** Three are enough:

| | Picture | How it moves |
| --- | --- | --- |
| He breathes | the whole of him a second time, breathed in: 1.4 % taller, the fin 2 degrees back | `opacity` 0 to 1 to 0, 3.6 s, three breaths |
| He looks who is there | only his open eyes, a third one | on and off in one step, twice, after the third breath |
| What he holds | the line, the hook and the button in one `<div>`, turned about the tip of the rod | -1.3 to 1.5 degrees, 2.8 s, there and back |
| The one on the screen | a whole picture | 5 px up and down, 1.2 degrees, 2.6 s |
| Small life | each fish | 7 to 9 px, 2.1 to 3 s, every one with a time of its own |

```css
/* One clock of 14 s for him: three breaths, then a look, and rest. */
.breath { animation: doze   14s ease-in-out infinite }
.eyes   { animation: glance 14s step-end infinite }
.line   { animation: hang  2.8s ease-in-out infinite alternate; transform-origin: 0 0 }      /* its 0 0 is the tip of the rod */
@keyframes doze   { 0%, 26%, 52%, 78%, 100% { opacity: 0 } 13%, 39%, 65% { opacity: 1 } }
@keyframes glance { 0% { opacity: 0 } 80.5% { opacity: 1 } 88% { opacity: 0 } 89% { opacity: 1 } 96%, 100% { opacity: 0 } }
@keyframes hang   { from { transform: rotate(-1.3deg) } to { transform: rotate(1.5deg) } }
@media (prefers-reduced-motion: reduce) { .breath, .eyes, .line { animation: none } .breath, .eyes { opacity: 0 } }
```

`MOMENTS` in a recipe and [device.py](../../mascot-props/scripts/device.py) make these pictures, cut them to what is different, and write a page with
this CSS.

- **The second picture has to cover the first.** What grows is fine. What moves away stays visible below it, and you see two of it. Fur hides
  1.4 %. On a hard toy only change what is inside his outline: a throat that swells, a belly, the eyes.
- **Eyes and breath never at the same time.** One clock for both, not two animations with times of their own.
- **More than a breath is a film,** with 6 to 14 moments: [films.md](films.md).
- **Everything that hangs is one thing.** Line, hook and button turn about one point. If the button has a movement of its own, it comes off the hook.
- He is the only one who acts. The fish, the water and the line are slower and smaller than he is.

## Three sizes, three compositions

A picture that is made smaller is not a layout for a phone. Render the place once for each size, and let him and the phone go where the room is.

![The same part twice. On a wide screen the submarine shines to the side. On a phone it is above the phone and shines down](page/sizes.webp)

| | 1440 | 834 | 390 |
| --- | --- | --- | --- |
| First screen | words left, he and the phone right | words above, the phone below on the right, the reef on the left | words above, the phone in the middle, the button before it |
| Lights off | the submarine left, its light goes right, over the phone | the same, closer | the submarine is **above** the phone and its lamp shines down |
| Film | he stands left and right of it | the same, smaller | he stands at its two lower corners |
| Three phones | side by side | two, and one below them | one under the other |

- On a phone the headline gets smaller before he does, so that his fin has room.
- He is level with what he stands next to: his feet and the lower edge of the cards are one line.
- Scroll through each size once from the top to the end. The last part is the one that is cut off, and nobody looks at it.

## Shown together, made together

![On the left he has sunglasses by day and none by night. On the right he wears them in both, and only the light is another one](page/light-dark.webp)

By day he wore sunglasses, by night he did not. It was sent back at once, and rightly: next to each other people see two designs, and one of them looks
like a mistake.

**Everything that people see next to each other is one design.** Light and dark, before and after, the left and the right one, the phone
and the desktop.

| Stays the same | May change |
| --- | --- |
| who he is, what he wears, what he holds, his pose, his size | the light on him |
| the place of every thing, every word and every button | the colours of the place: day and night, shallow and deep |
| the font, the round corners, the icons | the one word that says which of the two it is |

- **One recipe with a switch,** `night=True`, and two renders through one camera. Never a second recipe that is "nearly the same".
- Then one can turn into the other: the dark picture lies over the light one and is wiped away where the lamp shines. That only works when both are the same to the
  pixel.
- He may look different by night on another screen, asleep in a nightcap. But then on both of its themes.
- Put the two next to each other and go from one to the other: hat, glasses, hands, feet, prop, fin, phone, words, buttons. One difference that
  is not light means: do it again.

## Buttons out of Blender, words out of the page

A flat button on a rendered hook looks pasted on. A word that was rendered gets soft. So:

1. Render the pill, its icon, its hook and its shadow, **without the word**. Twice as big as on the page.
2. The word is HTML over the face of the pill, in the font of the page. Sharp at every size, it can be read aloud, and it can change.
3. Render the other states through the same camera: working, done. "Download APK", then the pill fills from the left (a second picture with
   `clip-path: inset(0 100% 0 0)` to `inset(0)`, 2.3 s), "Downloading", then "Open the file".
4. Pressed: `scale(0.965)`, 160 ms. With the keyboard: an outline that you can see.

The rule "no words on a 3D thing that moves" is about words that lie on a thing that turns by itself. Here the word and the pill are in
one `<div>` and swing together.

## A film on the page

- The poster is a picture with a play button. The film is loaded when somebody presses it, and it has sound. Nothing plays by itself with sound.
- 1280 by 720 and 4 MB are enough for 35 seconds. The big file is for social media.
- Who stands next to it looks at it: [Two or more](../../mascot-maker/references/turned.md#two-or-more).
- A story, not a list: somebody wants something, it goes wrong, he helps, it is good. The name and the button come at the end.
- Where a page takes pictures but no video, an animated WebP plays it without sound. Read [On a page, with a strip or a WebP](films.md#on-a-page-with-a-strip-or-a-webp) first.

## Sent back

| Sent back | Right |
| --- | --- |
| The phones float | They stand in something, with a heap round the foot and a place behind them |
| "I can't see that this is a phone" | A metal edge, keys, a camera. See [screens.md](../../mascot-props/references/screens.md) |
| The light of a lamp has a hard edge | Light is soft at its sides and gets weaker on its way. A cone with sharp lines is a triangle |
| He swims and nothing carries him | A swim ring, a boat, a board. Or people think that he drowns |
| At the end he looks to the side | A goodbye is said to somebody. He faces the viewer |
| Words on the button are soft | The page writes them |
| His hat hides the fin | The fin comes out at its top |
| The text at the end of the page cannot be read | The page was longer than its frame. Measure it: `document.body.scrollHeight`, at every size |
| Three pictures of the same pose on one page | A list of parts and poses, before the first render |
| Next to the cards he is higher than they are | His feet on the line of their lower edge |

The picture for a shared link is a design of its own: 1200 by 630, the headline, he, and the thing he does. Nothing important in the outer 60 px.

## Weight

What the first screen of the example weighs on a desktop: the place 126 KB, the sand 11, he and the phone 262, the breath 55, the eyes 2, the button with its states 80. All of it is WebP
at twice its size on the page.

- The place and he: `fetchpriority="high"`, no `loading="lazy"`. Everything further down: `loading="lazy"`.
- `width` and `height` on every picture, so that nothing jumps.
- Animate `transform`, `opacity` and `clip-path`. Nothing else.
- What is not on the screen does not move: an `IntersectionObserver` that sets `animation-play-state`.

## For another product

The world comes from the product, and what he does brings the button.

| Product | His world | The first screen |
| --- | --- | --- |
| A bakery | flour, trays, an oven | he pulls the button out of the oven, on a long peel |
| A savings app | a garden, a jar, a shed | he waters a plant, and the button is what grows on it |
| A gym | a hill, ropes, chalk | he pulls the button up on a rope |
| A language school | a post office for words | he sticks the button on a letter like a stamp |
| A logistics firm | a harbour, a crane | the button hangs from his crane |
| A clinic for pets | a waiting room, blankets | he holds the door open, and the button is its sign |
| A tool for developers | a workshop, cables | he plugs the button in, and the screen lights up |

No mascot who sits, no phone, no sea? The order stays: world, sentence, picture, movement, three sizes, both themes, check.

## The check

- [ ] Read only the headlines, one after the other. Do they tell the story?
- [ ] Every part has a pose that is on no other part.
- [ ] Squint at the first screen: words, he, button. Nothing else is loud.
- [ ] What he uses points where he looks, and he looks into the page.
- [ ] Light and dark next to each other: only the light is another one.
- [ ] 1440, 834 and 390 wide, scrolled from the top to the end.
- [ ] Less motion switched on: whole, still, and nothing is missing.
- [ ] Every button pressed once, also with the keyboard.
