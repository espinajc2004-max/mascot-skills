# The library

Everything comes with `from mascot import *` (also `np`, `math` and `rad` for degrees). Contents: [space](#space),
[shapes](#shapes), [measuring](#measuring), [fur](#fur), [hard things](#hard-things), [faces](#faces),
[arms, legs, ears, tails](#arms-legs-ears-tails), [costumes](#costumes), [hats](#hats),
[other things to wear and hold](#other-things-to-wear-and-hold), [things](#things), [parts](#parts),
[poses and moods](#poses-and-moods).

## Space

`(x, y, z)`: x to the right of the picture, z up, **y away from you, so the front is negative**. The ground is `z = 0`.
A body is about 2 wide. Colours are `"#rrggbb"`. Angles are degrees.

`aim(up=0, across=0)` is an arrow of length 1 that is counted from his own face: `up` degrees up, `across` to the right of the picture. A thing goes along it:
`limb(hand, hand + aim(64, 16) * 3, 0.05)`. Which angle: the way a person holds it, [turned.md](turned.md#first-how-would-you-hold-it) has a table. The renderer
measures long things in a hand and prints a `NOTE` when they lie across the picture or are aimed at the camera like a needle. `m.across = True` says that across is
on purpose, for a barbell or a pole to balance with. `render.py --around` shows the pose from the front, turned, from the side and from above.

## Shapes

A shape is a solid that knows how far any point is from it. That is why shapes can melt into each other.

| | |
| --- | --- |
| `ball(c, r)` | ball; an egg when `r` is `(x, y, z)` |
| `limb(a, b, ra, rb)` | sausage from a to b with its radius at both ends. For arms use `m.limb()` |
| `fist(at, side=1, size=1)` | the closed hand of a plush arm, with its thumb. Join it to the body where the hand is, and lead the handle through the same point |
| `cord(points, r)` | a sausage along several points; `r` may be a list, one for each |
| `box(c, (w, d, h), round=0.08)` | box with soft edges |
| `disc(c, r, thick, axis="z")` | coin; `axis="y"` faces you |
| `ring(c, r, thick, axis="z")` | doughnut |
| `leaf(a, b, wide, thick=0.07, bend=0, face=(0, -1, 0), fat=0.45, point=0.3)` | leaf, petal, feather, flat ear, from stem to tip |
| `leaf_on(body, x, z, long, wide, lean=0)` | a leaf that lies on the front of a body and hangs down |
| `foot(x, y=-0.22, size=(0.4, 0.54, 0.28))` | soft foot on the ground |
| `paw(at, way, side=1, size=1, fingers=3)` | plush hand; `way` is where the fingers point, `side=-1` for the hand on the left |
| `on_skin(body, edge, out, (x0, x1, z0, z1))` | something flat that follows the front: `edge(X, Z)` is below 0 where it is |
| `slab(edge, thick, (x0, x1, z0, z1), round, puff=0)` | a flat shape that stands up, as if cut out of a board: screens, fins, signs. `puff=0.25` makes it a cushion |
| `corners([(x, z), ...], round=0.03)` `round_edge(w, h, r, c)` `star_edge(r, inner)` `heart_edge(r, c)` | the edges for it, and for `on_skin()` |
| `sheet(a, b, c, thick)` | a stiff triangle between three points |
| `above(z)` `below(z)` `ahead(y)` `within(x)` | half of everything, for `keep()` and `cut()` |
| `Shape(lambda X, Y, Z: distance, lo, hi)` | your own, with a box that holds it |

Putting them together. All of these give a new shape:

| | |
| --- | --- |
| `a.join(b, c, soft=0.1)` | one shape. `soft` is how wide the seam is: 0.05 ears, 0.1 arms and feet, 0.3 to 0.7 for a body of two balls |
| `a.cut(b, soft=0.04)` `a.keep(b, soft=0.04)` | without b, only inside b |
| `a.flat(z=0, soft=0.1)` | stands flat. Do this last |
| `a.both()` | with its mirror image: `limb(...).both()` is two ears |
| `a.grow(0.1)` | thicker all round: clothes for `a`. `a.hollow(0.1)` is only its skin |
| `a.shaped(lambda d, X, Y, Z: ..., more=0.03)` | the same, changed point by point: ribs, waves, a hem. `d` is the distance it has there |
| `a.move(x, y, z)` `a.turn(deg, "y", about)` `a.scale(k, about)` | turning about `"y"` leans to a side, about `"x"` nods, about `"z"` spins |

Patterns on a smooth body are thin layers of the body itself: `body.grow(0.015).keep(region)` is a sticker that follows it.
Stripes with `above()` and `below()`, dots with a `ball()`, a belly with a big one.

Lines and turned things are finished meshes, for `m.add()` only: `tube(points, r, closed=False, taper=lambda u: 1 - u)`
goes smoothly through its points, `lathe([(radius, z), ...])` is a pot or a bell, from the bottom up, `curve(points, n)` gives
the points of a smooth line.

## Measuring

| | |
| --- | --- |
| `body.front(x, z)` | the y of its front there |
| `body.at(x, z)` | `(point, direction)`: put something at `p + n * 0.05` |
| `body.top(x=0, y=0)` | the z of its top |
| `body.slice(z)` | `(x0, x1, y0, y1)` at that height |
| `body.around(z, out=0, lean=0, nod=0)` | points all the way round |

## Fur

```python
m.fur(shape, root, tip=None, low=None, length=0.11, patches=(), ...)
```

| | |
| --- | --- |
| `root`, `tip` | the two ends of every hair; the tip a lot lighter. Fur comes out deeper than its hex, so take it light |
| `low=(root, tip)` | other colours at the feet; it changes on the way down |
| `length` | 0.08 to 0.12 plush, 0.13 to 0.2 shaggy |
| `patches=[Patch(at, size, root, tip, edge=0.25, much=1, length=None)]` | another colour in an egg round `at`. Take `at` on the surface and make `size` deep: `Patch((0, body.front(0, 0.8), 0.8), (0.6, 0.5, 0.5), "#ffd9b0", "#fff6e6")` is a belly |
| `cheeks(body, x, z, root=..., tip=...)` | a list with two blushes |
| `lengths=lambda P: ...` | multiplies the length, for a crest or a short belly; `P` is n x 3 |
| `where=lambda P, N: ...` | True where hair grows |
| `comb=(0, 0, -0.34)` `mess=0.52` `tuft=5` `curl=0` | brushed down, how untidy, how small the tufts are, curls (0.1 is a lamb) |
| `density=1` `skin="#hex"` | how many hairs; the colour below them |

Small furry things (a pompom, a feather) are `m.fur()` as well, or `m.add(shape, "#hex", "fur")`.

## Hard things

```python
m.add(shape, color, look="clay", at=None, bare=False, name="thing", **more)
m.tube(points, r, color, look="clay", closed=False, taper=None)
m.words("404", high=0.5, color="#24104f", at=(0, -1.2, 0.8), nod=-10, font="Fredoka-Bold.ttf")
```

| Look | |
| --- | --- |
| `clay` | matt, a little handmade. The normal one |
| `soft` | smoother: noses, seeds, petals |
| `cloth` | hats, bags, ties |
| `vinyl` | a smooth toy: bodies without fur |
| `gloss` | plastic, rubber boots, beaks |
| `wet` | eyes, glass, lips |
| `metal` `rubber` `flat` | |
| `glass` | see-through, also in the finished picture. `clear=0.9` nearly invisible, `0.4` thick |
| `jelly` | coloured and see-through: drops, gummy things, lamps |
| `light` | shines by itself: screens, flames, the white stroke on glass. `glow=0.6` to `2` |

`color` can be a list from the bottom to the top: `("#3f9a35", "#74cc55")`. `at` moves the shape, `bare=True` keeps the
fur round something small from falling over it. In `more`: `rough`, `coat`, `sss` (light goes in), `sheen`, `bump`,
`grain`, `metal`, `glow`, and `spots=[(point, radius, "#hex")]` for blush on clay.

Hair never goes through anything hard: it is cut off in time, also under a hat.

## Faces

```python
m.face(on, z, apart=0.5, size=1.0, eyes="bead", mouth="smile", mouth_z=None, ...)
```

| | |
| --- | --- |
| `on`, `z` | the shape it is on and the height of the eyes. `x=0.1` puts it off the middle |
| `eyes="bead"` | dark, wet, with glints. `glow="#5fd0ff"` lights the lower half; `ink` is the dark colour |
| `eyes="goggle"` | white ball of radius `r=0.2` with an `iris="#ff9417"` (or two colours, outside and inside). `lid="#hex"` and `drop=0.1` to `0.4` for an eyelid; `look_at=(0.1, 0)`; `pupil=1.3` makes iris and pupil bigger, which is sweeter |
| `eyes="light"` | a face on a screen, for robots: flat and bright, `ink` is the colour of the light. Give it the screen as `on` |
| `mood="calm"` | this face never changes, whatever `--mood` says. For the eyes of a costume, with `mouth=None`: somebody inside laughs, the suit goes on looking as it does |
| `mouth` | `smile` `laugh` `grin` (teeth) `fang` `cat` `small` `flat` `o`, or `None` |
| `mouth_z` `mouth_size` | where and how big; without it, close under the eyes |
| `tongue` `inside` | colours of an open mouth |

A nose is a `ball` at `body.at(0, z)` in `gloss`. A beak is two flat balls joined, see `recipes/itik.py`.

## Arms, legs, ears, tails

For a wave, claws, a curled grip, or a board in both hands, see [Hands and grips](hands.md).
The complete `pip.py` recipe has `reach`, `prize` and `sign` poses to compare.

```python
body = m.limb(body, "arm-right", shoulder=(0.74, -0.1, 1.3), hand=(1.5, -0.4, 1.6), r=0.36, r2=0.29, soft=0.34)
body = m.limb(body, "arm-left", (-0.74, -0.1, 1.3), (-1.5, -0.4, 1.1), 0.36, 0.29, soft=0.34)
m.fur(body, ...)          # after the limbs: one skin and one fur over all of it
with m.holding("arm-right"):
    m.add(...)            # in that hand; its handle goes right through the hand, and the fur closes round it
```

`limb()` gives back the body with the limb grown out of it. **Never put an arm on a finished body as a shape with fur of
its own: you see the line where it was stuck on, and it looks like a stick man.** Begin inside the body, thicker there
(`r`) than at the hand (`r2`), with a `soft` of about the same size as `r`.

On a page the limb bends where it leaves the body, up to about 80 degrees each way, so give arms the pose in the middle:
out to the side, a little up or down. Names: `arm-left`, `arm-right`, `leg-left`, `leg-right`, `tail`, `ear-left`,
`ear-right`; left and right are those of the picture. At most four of them move. `elbow=(x, y, z)` gives a limb a bend, and a
list of points makes it a tentacle or a curled tail (`recipes/pugita.py`).

Without fur it is the same: `m.add(body, "#ff7d3c", "vinyl")` in place of `m.fur()`. Only a hard body may have arms that are
pieces of their own, of another stuff: `m.joint(case, "arm-left", shoulder, hand, "#241a3d", r=0.17)`, with a `disc` as a socket
round its beginning and the hand made in `m.holding("arm-left")`. See `recipes/telebot.py`.

## Costumes

```python
suit, him = m.hood(suit, z=1.7, size=(0.62, 0.47), inside="#2466f2", trim="#fffbe6", cheeks="#7f9dff")
m.fur(suit, ...)          # knows about the opening and its edge
m.face(him, 1.74, apart=0.45, glow="#5fd0ff", mouth_z=1.51)
```

`size` is half the width and half the height of the opening. The suit needs a head of about radius 1 round it. `wide` is
how broad the edge of fur is.

## Hats

```python
m.wear(cap("#2468f5"), body, z=1.7, lean=-5, nod=2)
```

`z` is where the rim goes, over the eyes by 0.3 or more. The head is measured there, so the hat has its width, its depth
and its height. `turn` spins it, `size` only for a hat that is meant to be too big.

| | |
| --- | --- |
| `cap(color, bill, button, badge)` | `badge=None` for none |
| `beanie(color, band, pompom)` | |
| `chef(color, band)` | |
| `hardhat(color, ridge)` | |
| `sunhat(color, ribbon, look="gloss", wide=1.62)` | rain hat in `gloss`, straw hat in `cloth` |
| `graduate(color, tassel)` | |
| `nightcap(color, trim)` | for a dark theme |
| `party(color, pompom, dots)` `crown(color, gem, points)` | small, on top: `z` near the top of the head, `size=0.6` to `0.8` |
| `headphones(color, pad, light, band)` | `z` is the height of the ears. A `part` with `cut=True` |
| `flowers(petal, heart, green, many)` | `z` near the top |
| `leaves(color, many, long, stem, hang, wide)` | what a berry or a tomato has on its head |

A hat of your own is a function: `def bucket(tall): return [(shape, "#hex", "cloth"), ...], covers`. The head has radius 1
and its rim is at `z = 0`; `tall` is how high the head goes on above it; `covers` is the solid that hides the head, or
`None`.

## Other things to wear and hold

| | |
| --- | --- |
| `m.glasses(on, z, apart, r=0.19, color, lens=None, square=0)` | the same `z` and `apart` as the eyes; `lens="#0b0b12"` for dark ones |
| `m.band(on, z, color, r=0.055, rows=1, lean=0)` | right round it: a strap, a belt, `r=0.12` a scarf, `rows=3` a sweatband |
| `m.bow(on, z, color, size=1)` | bow tie |
| `m.sign("SALE", at, size=(1.9, 0.8), color, ink, nod=-10, lean=4)` | a board with fat letters that fit it. For arms that hold it, `m.limb()` from the shoulder to the edge of the sign, `(±0.86, -1.02, 0.8)` |
| `m.sign("Hi!", at, size=(1.1, 0.8), kind="bubble")` | speech bubble |

## Things

46 are ready, each a function that nearly always takes colours: `mug` `glass` `boba` `donut` `icecream` `cupcake`, `gift`
`balloon` `trophy` `medal` `star` `heart` `coin` `bolt` `tick`, `rocket` `plane` `pin` `umbrella` `parcel` `suitcase`, `bulb` `book`
`books` `pencil` `clock` `calendar` `camera` `phone` `laptop` `lock` `key` `bell` `mail` `megaphone` `mic` `gamepad` `magnifier`, `bag`
`glasses` `plant` `cactus` `cloud` `sun` `moon` `shield`.

| | |
| --- | --- |
| `m.hold("arm-right", mug("#2f6bff"), 0.7, lean=-6)` | in a hand, at the place where such a thing is held. `out=1` puts it in front of the hand. Six ways of it: `recipes/hawak.py` |
| `m.hold("arm-right", pencil(), 1.3, tip=(x, y, z))` | at work: the foot of the thing is there, on the paper or the floor, and it goes from there through the hand |
| `m.put(cactus(), (1.5, -0.2, 0), 0.9, spin=-20)` | anywhere; things are about 1 high and stand on `z = 0` |
| `m.lamp(at, "#ffd27a", power=25)` | a real light where a bulb, a candle or a screen is |

Your own is a list: `Thing((shape, "#hex", "clay"), (shape, "#hex", "gloss"), grip=(0, 0, 0.4))`. The **mascot-props** skill is
about nothing else: all arguments, how to build new ones, sets for a page.

## Parts

Only for a mascot that moves on a page, and only for what it wears. It changes nothing in a still picture.

```python
with m.part("hat", pin=(0, 0, 1.8)):                    # can lift, tilt and hop
    m.wear(...)
with m.part("headphones", pin=(0, 0, 2.0), cut=True):   # goes round the body on both sides
    m.wear(headphones(), body, 2.0)
```

`pin` is the point it turns about: the middle of a hat's rim, the hook of a bag. `cut=True` leaves out what the body hides of
it, for headphones and scarves; `under=True` puts it behind the body, for a cape or petals round the head. mascot-motion
moves `hat`, `bag` and `prop` by itself.

## Films

A movement. `render.py --film NAME` renders its moments, each of them the whole mascot, and `publish.py` makes one moving picture
of them. The whole way with timing is in [films.md](../../mascot-motion/references/films.md) of mascot-motion.

| | |
| --- | --- |
| `FILMS = dict(wave=dict(moments=[...], play=[...]))` | at the top of the recipe. Also `pose="hello"` (which pose it starts from), `mood`, `hit=4` (the moment where it hits), `loop=False` |
| `m.act["right"]` | how far something is in this moment. The names are yours; 0 where nothing is said, and always 0 in a still |
| `swing(point, joint, up=20)` | where a point of a limb is after it has turned about its joint, in degrees. For the hand, the elbow and what the hand holds. `ahead=20` brings an arm that hangs towards you, `across=20` one that is out to the side round to the front |
| `dict(blink=1)`, `dict(mood="happy")` | in a moment: the eyes shut, another face. Nothing to do in `build()` |
| `play=[(2, 130, 0.1, 1.05, 0.95, -2)]` | moment 2 for 130 ms; all of it 0.1 up, a little wider and lower, 2 degrees to the left |

Hair is scattered once, in the first moment, and carried along by the limbs after that. So `m.limb()` has to be called with the
same names in every moment.

## On a phone, a tablet or a monitor

`device.py` of mascot-props takes any recipe with `--on`. A recipe can say more, at its top:

| | |
| --- | --- |
| `TURN = 42` | how far he is turned when he sits on it, to the side that it looks to |
| `SEAT = 0.16` | the height in his own space that lies on its edge. 0 is the ground that he stands on |
| `BIG = 0.92` | how big he is next to a phone |
| `SIDES = ("left", "right")` | his poses for something that looks to our left and to our right |
| `MOMENTS = [dict(), dict(puff=1), dict(look=1)]` | whole pictures that the page lets come and go over the first one. The first one is the pose itself |

and in `build()`: `m.spots = dict(tip=point)`, points that the page needs to know, like the tip of a rod that a button hangs from.

## Poses and moods

`build(m, pose)` gets what `--pose` says, `"idle"` without it (or `POSE = "wave"` at the top of the recipe). Use it to choose
where the arms go; see `recipes/tugtog.py`.

`m.tip(lean=12, nod=0, spin=-18, up=0.3)` at the end of `build()` leans, turns and lifts the whole mascot with everything it
has on: running, jumping, falling over. For pictures only; on a page the page moves it.

`--mood` changes the face and needs nothing in the recipe: `calm`, `cheer` (open mouth), `happy` (eyes shut with joy),
`wow`, `wink`, `sleepy`, `sad`, `grumpy`. `MOOD = "cheer"` at the top of the recipe is its normal one.
