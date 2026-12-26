# Things

[The ready ones](#the-ready-ones), [putting them somewhere](#putting-them-somewhere), [building your own](#building-your-own),
[looks](#looks), [what goes wrong](#what-goes-wrong).

Everything comes with `from mascot import *`. The shapes themselves (`ball`, `limb`, `box`, `disc`, `ring`, `leaf`, joining and
cutting) are in `references/library.md` of mascot-maker.

## The ready ones

Colours are `"#rrggbb"`. A list of colours goes from the bottom to the top. `None` leaves a part out.

| | |
| --- | --- |
| `mug(color, drink, steam, mark)` | `mark` is the colour of a heart on it |
| `glass(drink=(...), ice=True, straw=(a, b), fruit="#hex")` | a tall one with ice, a striped straw and a slice on its rim |
| `boba(tea=(...), pearl, straw, cup)` | milk tea with pearls |
| `slice_of(color)` | a slice of lemon, orange or lime |
| `donut(glaze, dough, sprinkles=(...))` `cupcake(cream, cup, top, cake)` `icecream(scoops=(...), cone, top)` | `top` is the cherry |
| `gift(color, ribbon)` `balloon(color, string, long)` | several balloons make a bunch, each leaned differently |
| `trophy(color, base, mark)` `medal(color, ribbon=(a, b), mark)` | |
| `star(color)` `heart(color)` `bolt(color)` `tick(color, plate)` | fat and soft |
| `coin(color, mark="star")` | `"star"`, `"heart"`, or a letter |
| `rocket(color, trim, window, flame=(...))` `plane(color, fold)` | `flame=None` when it stands |
| `pin(color, eye)` `umbrella(color, other, handle)` | |
| `parcel(color, tape, label)` `suitcase(color, trim, sticker)` | |
| `bulb(color, base)` | with `m.lamp()` next to it, it lights what is near |
| `book(color, mark, pages)` `books(colors=(...))` `pencil(color, rubber)` | |
| `clock(color, face, hands, at=(10, 10))` `calendar(color, paper, day=(2, 1), dots)` | |
| `camera(color, grip_, lens)` `mic(color, head, ring_)` | |
| `phone(color, screen=(...), app="heart", app_color)` | `app` is `"heart"`, `"chat"`, `"tiles"` or `None` |
| `laptop(color, screen=(...), window)` `gamepad(color, trim, buttons=(...))` | |
| `lock(color, shackle, open=False)` `key(color)` `shield(color, rim, mark)` | |
| `bell(color, news)` `mail(color, seal, inner)` `megaphone(color, horn, sound)` | `news` is the dot |
| `magnifier(color, lens)` `glasses(color, lens, dark=False, square=0)` | |
| `bag(color, handle, mark)` | |
| `plant(pot, leaf_, soil, many)` `cactus(color, pot, flower, spike)` | |
| `cloud(color)` `sun(color, ray)` `moon(color, star_)` | |
| `worn(cap("#2468f5"))` | any hat on its own |

## Putting them somewhere

| | |
| --- | --- |
| `m.put(thing, at=(0, 0, 0), size=1, lean=0, nod=0, spin=0)` | `at` is the point under its middle. `lean` to the right, `nod` to you, `spin` round |
| `m.hold("arm-right", thing, size, lean, nod, spin, by=None, out=0.35)` | at its `grip`, or at the point `by`. `out=1` holds it in front of the hand instead of in it |
| `m.hold("arm-right", pencil(), 1.3, tip=(x, y, z))` | at work: its foot is at `tip`, the point of the pencil on the paper, the broom on the floor. It goes from there through the hand |
| `a + b` | two things as one |
| `thing.placed(at, size, lean, nod, spin)` | the same somewhere else, to build one thing out of several |
| `m.lamp(at, "#ffd27a", power=25)` | a real light where the bulb, the candle or the screen is |

For a picture of a thing alone: `size=2`, `spin=-24`, and `--up 18` on the command line, so that you see a little of its top.

## Building your own

Beside the solids there are flat shapes that stand up like cut out of a board. An `edge` says where they are:

| | |
| --- | --- |
| `slab(edge, thick, (x0, x1, z0, z1), round, puff=0)` | the board itself. `puff=0.25` makes it a cushion: hearts, stars |
| `corners([(x, z), ...], round=0.03)` | any shape with straight sides, its corners in order |
| `round_edge(w, h, r, c=(x, z))` | a card, a screen, a button |
| `star_edge(r, inner, points)` `heart_edge(r, c)` | |
| `sheet(a, b, c, thick)` | a stiff triangle between three points: paper, sails, flags |
| `shape.shaped(lambda d, X, Y, Z: ...)` | ribs, waves, pleats: change the distance point by point |

And turned or drawn ones, finished as they are: `lathe([(radius, z), ...])` from the bottom up for cups, bells and bottles,
`tube(points, r)` for handles, straws and cords.

`body.grow(0.015).keep(region)` lies on a body like a sticker and follows it: stripes with `above()` and `below()`, dots with a
`ball()`, a label with `slab()`. That looks better than paint, because its edge catches the light.

Text on a thing is `dict(words="A+", high=0.3, color="#hex", at=(x, y, z))` in the list of its shapes.

## Looks

`clay` `soft` `cloth` `vinyl` `gloss` `rubber` `wet` `metal` `flat`, and:

| | |
| --- | --- |
| `glass` | see-through, also in the picture itself: the page shows behind it. `clear=0.9` nearly invisible, `0.4` thick |
| `jelly` | coloured and see-through: gummy things, lamps, drops |
| `light` | shines by itself: screens, flames, the white strokes on glass. `glow=0.6` to `2` |

A glass is one thin wall (`lathe`), a thicker rim (`tube`), something in it, and one or two white strokes in `light` where a
window would shine. Without the strokes nobody sees that it is glass.

## What goes wrong

- **It floats or sinks in.** Something was placed by guessing. Measure: `body.at(x, z)` gives the point and its direction.
- **It looks like a drawing.** Everything is too thin. Make every part a third fatter.
- **A flat side is dark.** It looks away from the light, which comes from the upper left. `spin=-24` shows it the front and the
  side that is lit.
- **Two parts flicker into each other.** They have the same surface. Let one stand 0.01 further out.
- **Glass is grainy.** More samples for this one: `--samples 40`. Without fur that is still fast.
