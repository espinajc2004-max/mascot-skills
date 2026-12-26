# Films: movement that comes out of Blender

**A mascot is one body.** When a part of it moves, the whole of it is rendered again for that moment. Never cut an arm, a
tail or a bell out of a finished picture and turn it on top of the rest. People see it at once, also when they cannot say
what is wrong.

This is what gives it away:

- the fur of the arm slides over the fur of the body, and at the shoulder there is an edge
- the shade under the arm stays where it was
- what the hand holds turns about another point than the hand, so the two come apart
- one part moves and all the rest is as stiff as paper
- the fur shimmers everywhere, because it was scattered again for every picture

## How it is done by hand, and how it is done here

| An animator in Blender | This library |
| --- | --- |
| one mesh for the whole character, a skeleton in it, soft weights round the shoulder | one shape: `m.limb()` melts the arm into the body again for every moment, then one fur goes over both |
| hair is spread over the mesh at rest and carried along by it | `--film` remembers every hair of the first moment. It keeps its root, its colour and its way, and it turns with its arm |
| the prop is a child of the hand bone | `m.hold(arm, thing)`, or `m.holding(arm)` with the same `swing()` for the thing as for the hand |
| key poses first, then what is between them | `moments` |
| stepped keys, about 12 pictures a second, long holds | `play`, in milliseconds |
| one camera, one light, a row of transparent pictures | the frame, the lens and the lights are those of all moments together |

Read more: Blender's note on [why hair belongs on the rest position](https://developer.blender.org/T95776),
its node [Deform Curves on Surface](https://docs.blender.org/manual/en/3.4/modeling/geometry_nodes/curve/deform_curves_on_surface.html), and
the [twelve principles of animation](https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation).

## Make one

**1. One sentence.** Who does what, and why on this screen. "He bangs his cymbals because the reminder is due." One idea per
film. If the sentence needs an "and", it is two films.

**2. The key moments.** Four to eight are enough:

| Moment | What it is for |
| --- | --- |
| rest | the pose itself. Always the first in the list, and the picture for people who want no movement |
| ready | a little the other way, so that the eye knows that something is coming |
| on the way | one or two, only for big moves |
| the extreme | the hand is up, the bell is out, the two things touch |
| back | not all the way: it springs |
| blink | the eyes only. It makes everything else feel alive |

**3. Into the recipe.** Every number in a moment is how far a limb is from the pose, and 0 where nothing is said.

```python
FILMS = dict(
    wave=dict(
        moments=[dict(), dict(right=-13), dict(right=-28, left=5), dict(right=5, left=-3), dict(blink=1)],
        play=[(0, 360), (1, 70), (2, 130), (1, 70), (3, 130), (1, 70), (2, 130), (1, 70), (3, 140), (0, 420), (4, 100), (0, 260)],
    ),
)

def build(m, pose):
    ...
    shoulder = (0.74, -0.1, 1.3)
    hand = swing((1.54, -0.44, 1.62), shoulder, up=m.act["right"])     # degrees up about the shoulder
    body = m.limb(body, "arm-right", shoulder, hand, 0.36, 0.29, soft=0.34)
    m.hold("arm-right", bell("#ffc02e"), lean=m.act["ring"])            # goes where the hand goes
```

- `m.act["any name"]` is yours. `mood` (one of the moods) and `blink` change the face and need no code.
- The elbow and everything that is not made with `m.hold` get the same `swing()` with the same shoulder and the same number.
- A tail, ears and the free hand answer the one that acts: 60 to 120 ms later, and a third as far.
- Whatever is not `m.act` has to be the same in every moment. No random numbers without a seed.

[tugtog.py](../../mascot-maker/recipes/tugtog.py) has three complete films: `wave`, `clash`, where two things meet, and `skip`, where a rope goes
round him.

**4. Look at it.**

```bash
<render> recipes/tugtog.py --film wave --draft
python <mascot-maker>/scripts/publish.py out/tugtog-wave-film --to out/web
```

`publish.py` writes the film and next to the moments `check.png`. Open it, see [Test it](#test-it) below, and only then render
it for real: `--size` is twice as many pixels as it is ever big on the screen.

```bash
<render> recipes/tugtog.py --film wave --size 720
python <mascot-maker>/scripts/publish.py out/tugtog-wave-film --to public/mascots --size 720
```

Read what the renderer says as well. `NOTE arm-right runs 0.11 into gum` means that in this moment the arm goes through the mouth,
and at rest it does not. In a small preview you miss it, on the screen of somebody else you do not.

One moment came out wrong? `--film wave --only 3` does that one again. A new `play` needs no rendering at all: change
the numbers in `film.json` (or in the recipe, and run `--only 0`), then publish.

It takes a while: the first moment is a whole picture, the others only render what is not the same as in the first, about a
third of it. If the shade of what moves falls further than that, that moment is rendered as a whole, so no edge can show. Do not run more films at the same time than the machine has cores.

## Timing that works

A step is `(moment, ms, up, wide, tall, lean)`. The last four are for the whole of it, about its feet, and can be left out: how
high it is off the ground, how wide and how tall (1 is normal), how many degrees it leans.

| Movement | Moments | Steps |
| --- | --- | --- |
| **wave** | rest, half way, down, a little higher than at rest | 70 ms on the way, 130 at each end, twice, then 400 of rest |
| **strike** (cymbals, a bell, a knock) | rest, ready (-20 %), 35 %, 70 %, hit, back (85 %) | rest 420, ready 300, 70 a step to the hit, **hit 230**, back 95, hit 230, back 95, home in 70 a step, rest 170 |
| **jump** | arms up, half down, down, higher up | down 150 with `wide 1.05, tall 0.94`, off in two steps of 50, 70 near the top, 130 at the top, the same way down, land 110 wide again, 80 a little too tall, rest |
| **pull or press**, once | rest, up a little, 35 %, 70 %, all the way, back | up 120, 50 a step, **all the way 190**, back 100, home, rest. `loop=False` |
| **ringing, shaking** | a little left, a little right | 60 ms each, five or six times, then at least 900 of rest |
| **swinging** (a lantern, a bag) | left, middle, right | 330 at the ends, 150 in the middle |
| **paddling, balancing** | five from one side to the other | 80 to 90 in between, 190 at the ends, the two arms against each other |
| **round and round** (a rope, a hoop) | twelve, 30 degrees apart | **60 each, all equally long**, no rest. `up` 0, 0, 0, 0.1, 0.27, 0.38, 0.42, 0.38, 0.27, 0.1, 0, 0, and a little wide on the ground |
| **looking round** | the face, or a lens in the hand | 80 on the way, then stay for 500 or more |
| **asleep** | three sizes of the same breath | 200 a step, 450 at both ends |
| **blink** | eyes shut | 100, once or twice in a film, never at the same time as the big move |

- **Get ready, act, stay, spring back.** A move that starts and ends without these only slides.
- **Fast on the way, slow at the ends.** If all steps are equally long it looks like a machine. Only what goes round and round is
  even: a rope has no ends.
- **Arcs.** A limb turns about its joint. `swing()` does that. Moving a hand in a straight line does not, and it smears the fur of
  the palm, because the hair goes along with the arm.
- **Round the face, not through it.** A hand that goes from the button to the air takes the way outside: out to the side and up.
- **Stay.** The eye needs a quarter of a second on the moment that matters.
- **The whole of it answers.** A hit goes through the body: 1.4 % up and -1.4 degrees, then a little down and +1.2, then still.
- **It ends where it began**, so nothing jumps when it starts again.

## A breath and a glance do not need a film

For somebody who sits, sleeps or waits, two or three whole pictures over each other are enough: the pose, the same breathed in, and only his
open eyes. The page fades them in and out. 60 KB instead of 300, and no step can be seen. How, with the timing:
[He is alive](page.md#he-is-alive).

## When two things touch

Clapping, ringing, pressing, pulling a cord, holding with both hands. This is where faked movement is ugliest.

1. Everything comes from **one number**: the arm, the thing, how the thing is turned, the face. In `tugtog.py` that is
   `m.act["hit"]`.
2. At the hit the two things really meet, in the render. Look at that moment big.
3. The world reacts **at the hit**, not when the film starts. Give the film `hit=4` (the number of the moment). Then `publish.py`
   says after how many ms it hits, and writes it into the `.json` as `hits`: start the sound, the light and the buzzing there.
4. Has the page itself to keep step, like a lamp that goes on or a floor that shakes? Publish with `--strip`. It gives all
   moments side by side and CSS that shows one at a time, so the film and the page run on one clock, and `--hit` is a variable
   for `animation-delay`.

## When something goes round him

A skipping rope, a hoop, a ribbon, a ring of stars. The wrong way is a picture of a rope that lies on top of him, or two halves of
it, one before him and one behind. It never passes through his hands, and it has no shade.

1. **Put it into the scene.** It is a thing like any other: `m.tube(rope(m.act["turn"], left, right), 0.055, color, "gloss", name="rope")`. Then it goes
   behind him, over his head, in front of him and under his feet by itself, and it throws its shade on him.
2. **It starts where the handles end.** The handle belongs to the hand: `with m.holding(arm):`, and the end of the rope gets the same
   `swing()` about the same shoulder. If the two come apart by a finger, everybody sees it.
3. **Ten to twelve moments for one round,** all equally far apart. With eight it stutters, with twenty nobody sees more.
4. **The hands only make small circles,** 5 degrees up and down. The rope does the work. Arms that go round with it look like a
   windmill.
5. **Its middle comes later than its ends,** by about 20 degrees. That is what makes it a rope and not a wire.
6. **He is highest when it is under his feet.** Down with bent knees (`wide 1.04, tall 0.95`), off when it passes his face, back on
   the ground when it is behind him. Check the moment under the feet: there has to be air between the two.
7. Its way is not a circle. In front of him it stays near, over him it goes higher than he is tall, under him it only just misses
   the ground.

`rope()` in [tugtog.py](../../mascot-maker/recipes/tugtog.py) does all of this in ten lines. Take it, and change the numbers.

## What may move on the page itself

- **All of it at once**: breathe (`scaleY` 1 to 1.014 from its feet), float, come in, go out.
- **What does not touch it**: water, bubbles, clouds, a shadow on the ground, light.
- **A vehicle that turns round** is a film as well: nine moments from one side to the other in 0.4 s. Never a mirrored
  picture, the light would change sides. What sits in it stands between the far half and the near half of the same render.
- **Words** on something that it holds: only if that thing does not move at all in the film.

Everything else is rendered.

## Test it

Open `check.png`. It has every step, then the place that moves most, big, then in grey what is not the same as at rest.

- [ ] **The joint.** Fur and shade go through from the body to the limb, in every moment. No edge, no gap, no second arm under it.
- [ ] **The grey row.** Only what moves is dark. Grey dust all over it means that the fur or the light changes: something in the
      recipe is random, or the moments were not rendered as one film.
- [ ] **The hand and the thing** are the same distance apart in every moment.
- [ ] **Nothing runs through him.** No gum, tooth or button shows through a hand, and no `NOTE` is left.
- [ ] **Nothing is cut off** at the edge, also not a tail at its widest, and nothing of the next moment looks in.
- [ ] **No step is a jump**, except the hit.
- [ ] **The last step fits the first.**
- [ ] Then watch it, once at the size it will have, and once slowly (DevTools, Animations, 10 %, or a `play` with ten times the
      ms). What you only see slowly, others feel at full speed.

If one of these fails it is not ready. Do it again, do not show it with an excuse.

## Where it plays

An animated WebP is an ordinary picture that moves: 24 bit colour, soft edges, its own timing.

```html
<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="/mascots/tugtog-wave-still.webp">
  <img src="/mascots/tugtog-wave.webp" width="560" height="540" alt="Tugtog waves" decoding="async">
</picture>
```

| | |
| --- | --- |
| Web, React, Vue | the lines above. To play it from the start, give it a new `key` or `?n=2`. For once instead of round and round: `loop=False` in the film |
| Android | `ImageDecoder.decodeDrawable()` gives an [AnimatedImageDrawable](https://developer.android.com/reference/android/graphics/drawable/AnimatedImageDrawable) from Android 9 (API 28) on. It decodes in a thread of its own and only runs while it is seen. Older ones: Coil or Glide with their animated WebP decoder |
| React Native, Expo | `expo-image` plays it. The plain `<Image>` needs `com.facebook.fresco:animated-webp` on Android |
| Flutter | `Image.asset("tugtog-wave.webp")` |
| iOS, Safari | 14 and later. Very early versions of 14 flash white behind clear pictures, so give those the still |

8 to 14 steps at 560 px are 100 to 300 KB. Load the still first when it is on the first screen, one film per screen, and
`loading="lazy"` for all that are further down.

### On a page, with a strip or a WebP

`--strip` puts all moments side by side, and CSS shows one at a time. Take it when the film has to keep step with the page or starts when
somebody presses. What went wrong with these, once each:

| What you see | Why | What to do |
| --- | --- | --- |
| A dot or a thin line next to him | the edge of the next moment, his tail or a fin | the window ends 2 px after him, or leave an empty gutter of 8 px between the moments |
| He slides instead of moving | the steps are not steps | `step-end`, and `translateX(-N%)` with N = moment / number of moments, four digits |
| The film plays once and never again | a WebP that has ended stays at its last picture | `img.src = img.src` on the loaded picture starts it again |
| Pieces of an older moment stay behind | some encoders, like `libwebp_anim` of ffmpeg, only write what has changed | write every moment whole. Then decode the file and compare it with your pictures, block by block |
| "Frame 30" is another one than picture 30 | equal moments are written once, with a longer time | compare by time, not by number |
| His tail is cut off in one moment only | the frame was made for the pose at rest | the frame of all moments together. `--film` does this, a crop of your own does not |

## Film or puppet

| | Film | Puppet (`<mascot-puppet>`) |
| --- | --- | --- |
| Everything that a limb does, holds, hits, rings, pulls | **yes, always** | no |
| The same movement again and again, or once at a certain moment | **yes** | no |
| Looks at the pointer, mouth moves while a voice talks, a mood that changes while you type | no | **yes** |

The puppet bends one picture. That is good for a glance and a breath. As soon as an arm does something, make a film.
