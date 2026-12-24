# Acts of your own

An act is a list of where bones are and when. The browser plays it; the page has nothing to do.

```js
import { MascotPuppet } from "/mascot-puppet.min.js";

MascotPuppet.act("bow", (m) => ({
  ms: 1800,                                   // all of it
  mood: "happy",                              // the face meanwhile
  needs: "hat",                               // only for who has one; leave it out otherwise
  bones: {
    whole: [{ at: 300, size: [1.05, 0.93] }, { at: 1200, size: [1, 1] }],
    body: [{ at: 300, turn: -2 }, { at: 700, turn: 7 }, { at: 1200, turn: 0 }],
    [m.arm]: [{ at: 700, turn: m.aim(m.arm, 30) }, { at: 1500, turn: 0 }],
    hat: [{ at: 300, y: 1 }, { at: 700, y: -9, turn: 14 }, { at: 1300, y: 0 }],
  },
}));
```

| | |
| --- | --- |
| `at` | ms after the start |
| `turn` | degrees, clockwise. About the ground for `whole` and `body`, about the shoulder for an arm |
| `x` `y` | in % of the mascot, to the right and down |
| `size` | `[wide, high]`, from the ground up |
| `then` | how it goes on from here: `soft` (the normal one), `up` (against gravity), `down` (with it), `snap` (past it and back) |

Bones: `whole`, `body`, `face`, every limb (`arm-left`, `arm-right`, `tail`, `ear-left`...) and every part (`hat`, `bag`, `prop`).
What a mascot does not have is skipped. `m.arms((name, side) => keys)` does both arms, `m.aim(arm, 60)` is how far an arm
turns until it points 60 degrees above the horizontal, wherever it was rendered. Everything goes back to rest at the end
by itself.

## What makes it alive

1. **Get ready first.** 150 to 250 ms the other way: down before a jump, back before a bow. Without it things only slide.
2. **Squash and stretch.** Wide when it lands, long when it flies, and the area stays the same: `[1.1, 0.83]`, not `[1.1, 1]`.
3. **Not everything at once.** The body leads, the hat and the tail come 60 to 120 ms later and go a little too far.
4. **Land softly.** One smaller hop or a wobble after the big one, then rest. An act that ends dead looks broken.
5. **One idea.** A wave is an arm, a small lean and a happy face. Not also a jump.
6. **Short.** 1.2 to 2.5 seconds. Only dancing may be longer.

An arm bends well up to 80 degrees from where it was rendered. For more, render another pose.

## When it should not

Do not act next to something that people read or type into, do not do the same act twice in a row, and never make
somebody wait for an act before they can go on. `play()` returns a promise for your timing, not for theirs.
