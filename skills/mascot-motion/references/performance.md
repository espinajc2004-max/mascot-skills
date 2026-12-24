# Light and smooth

## What it costs

| | |
| --- | --- |
| script | 20 KB, 8 KB on the wire, once for all mascots |
| a mascot at 720 px | 50 to 80 KB for its picture, 2 to 3 KB for the rig, 25 to 45 KB for the still |
| on the main thread, at rest | the arms are drawn about 20 times a second, one draw of 1450 triangles; all the rest is CSS that the browser plays alone |
| during an act | one style read and one draw per frame |
| off screen, in a hidden tab, with less motion or saved data | nothing |

## Budgets

- All mascots of a page together: 200 KB. One of them acts, at most four breathe.
- The largest picture of the page (LCP) must not wait for the script. When that is the mascot, its still has
  `fetchpriority="high"` and no `loading="lazy"`; everything below the first screen has `loading="lazy"`.
- `--size` when you publish: twice as many pixels as it is ever wide on the page, 800 at most. A mascot of 120 px does not
  need arms that bend: use the still, or a rig of 240 px.
- A row of cards: one rig each, but `idle="off"` for all, and `play()` only for the one in front.

## What is already done, so do not do it again

One `IntersectionObserver` starts and stops it, one listener follows the pointer for all of them, one frame loop runs while
something bends and sleeps when nothing does, the picture is decoded before it is shown, `width` and `height` hold the place,
and one WebGL context draws for the whole page (browsers allow about sixteen). Without WebGL the body simply stands still
and the rest works.

## How to check

1. DevTools, Performance, 4x slowdown, five seconds with an act. No long tasks, nothing purple (layout) that repeats.
2. Rendering, Paint flashing: only the mascot's own canvas may flash.
3. Scroll it out of view and record: the line is flat.
4. Network, Slow 4G, reload: the still is there with the text, the puppet later, and nothing jumps (CLS 0).

## When a page is slow all the same

Look for what is round it: a `filter` or `backdrop-filter` over or behind it is drawn again for every frame, `box-shadow` on
something that moves, a parent with `overflow: hidden` and a large `border-radius`, or a state update of the framework on every
`pointermove`. Leave the pointer to the puppet, it does not need your state.
