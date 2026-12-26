# How he holds it, and turned to the side

A mascot who holds a tool, or who is turned, is hit or miss: one picture is right, the next one is not. There are two ways to get it
wrong. The picture is judged from the camera only, and the rod lies across it. Or the rule is followed to the letter, "he looks
there, so it points there", and he stabs at you with a pencil. Both were sent back. This page has the order that works, and what
can be measured is measured.

**Take the rule, not the picture.** A fish in a shark suit, a frog, a monster, a phone and a fishing rod are what we happened to make. The
prompt decides who it is, what he holds, what he is on and how far he is turned. See [Any other design](#any-other-design).

[First: how would you hold it?](#first-how-would-you-hold-it) · [His front, not ours](#his-front-not-ours) ·
[One number turns all of him](#one-number-turns-all-of-him) ·
[What gets forgotten](#what-gets-forgotten) · [Sitting on something that is turned](#sitting-on-something-that-is-turned) ·
[Two or more](#two-or-more) · [Any other design](#any-other-design) · [The check](#the-check)

## First: how would you hold it?

![A furry monster who faces us, eight times. Right: a pencil beside him with its tip up, a pencil that writes down on paper, a megaphone half to the side, a magnifier up by its handle, a cup by its handle, an umbrella. Wrong: a pencil across his belly, and one that is aimed at us like a needle](turned/hold.webp)

The six right ones are the six poses of [hawak.py](../recipes/hawak.py), with things out of **mascot-props**. Copy the hand, the elbow and the line that
holds the thing, then change who it is.

Before any angle, three questions, in this order:

1. **What is he doing with it at this moment?** Writing, lighting, waiting, showing, resting.
2. **How does a person hold it while doing that, standing the way he stands?** Take the nearest pencil in your hand and face somebody. Write
   down one line: where the fist is, where the two ends of the thing are. "Fist beside the chest, tip up, leaning out."
3. **Do we see what it is,** from the camera of this picture? At least half of its length.

Only then the numbers. They come out of the answers, never the other way round:

| The thing | He faces us | He is turned by 35 to 45 |
| --- | --- | --- |
| a pencil, a brush, a spoon, a wand, that waits | beside him, tip up, leaning out: `aim(up=66, across=26)` | the same |
| the same, at work | its tip is ON what he works on: down on the pad, up on the wall. The pad is tipped so that we see the page | the same, and the pad or the wall is ahead of him |
| a lamp, a megaphone, a spray, a camera at arm's length | half to the side, so that we see its side and its front: `aim(up=14, across=38)` | ahead, `aim(up=10)` |
| something long: a rod, a broom, a spear, a hose | it goes up, steep: `aim(up=64, across=16)` | ahead, `aim(up=20)` |
| a cup, a bottle, a lantern, a candle | upright, held by its handle or round its middle | the same |
| a flag, an umbrella, a torch, a balloon, a net | up, and a little out | up, and a little ahead |
| a hammer, a bat, a sword, that waits | up over his shoulder, or its head on the ground and both hands on top | the same |
| a book, a map, his own phone | low and tipped, so that he can read it and we see that it is one | its page to him, we see the edge or the back |
| a sign, a card, a coin, a phone with your app | its front to us, both hands at its edges or a thumb on its face | its front goes the way that his face does |
| a barbell, a tray, a pole to balance with | across, and say that it is on purpose: `m.across = True` | the same |

`across` counts to the right of the picture. In the hand on the left it is less than 0.

**Aimed at the camera is always wrong,** however right it is as geometry. A pencil becomes a dot, a rod becomes a needle, and it looks as if he
wants to stab somebody. Lift it, lean it out, or turn all of him.

## His front, not ours

![Above: he faces us and his rod lies across the picture. From above it goes 28 degrees past the red arrow. Below: he is turned, and the rod goes ahead of him, also seen from the side and from above](turned/aim.webp)

The upper row was sent back: his rod lies across the picture. Look at the second view: there it seems right, and that is the trap. From above
everybody sees that it goes somewhere else than he does. In the lower row he is turned, and the rod is ahead of him.

**What he uses is on his side of the world:** ahead of him, up in front of him, or down on what he works on. Not across the picture because there
is room for it, and not behind him.

This has a name: **visual perspective-taking**, to see a scene from where somebody else stands. What goes wrong has one too:
**egocentric bias**, to answer from your own place instead, which here is the camera. AI models are weak at exactly this. [In a
test of 103 of them](https://arxiv.org/abs/2602.15892) nine in ten did worse than somebody who guesses, about three quarters of the
mistakes were simply the view of the camera, and thinking step by step did not help. So do not trust your eye here, and do not talk
yourself into a picture. Measure it.

| Where you meet it | What it is called there |
| --- | --- |
| Blender, Unity, Unreal | The [**forward axis**](https://docs.unity3d.com/ScriptReference/Transform-forward.html) in **local space**: straight ahead for him, wherever he is turned. A ["Look At" or "Aim"](https://docs.blender.org/manual/en/dev/animation/constraints/tracking/track_to.html) constraint points it at something |
| Research on how people and AIs see space | His front and his left are the [**intrinsic** frame](https://link.springer.com/content/pdf/10.3758/BF03211310.pdf). Left and right of the picture are the **viewer-centred** one |
| Drawing | [**Foreshortening**](https://www.thehistoryofart.org/topics/perspective-in-art/foreshortening/): what points at you looks short, and you see its end |

In this library his front is `-y`, and `aim()` is an arrow of length 1 that is counted from his own face, never from the picture:

```python
# He is turned, and fishes. So the picture is made with --turn 40. Facing us it would be aim(up=64, across=16).
way = aim(up=20)
# In the middle of him, in front of his belly.
hand = np.array([0, -1.1, 0.8])
body = m.limb(body, "arm-right", (0.74, -0.2, 1.2), hand + (0.17, 0.09, 0), 0.25, 0.18,
              soft=0.22, elbow=(0.92, -0.7, 0.84))
with m.holding("arm-right"):
    m.add(limb(hand - way * 0.2, hand + way * 4, 0.05), "#ecc777", "gloss", name="rod")

# A ready thing stands upright. He faces us and holds it up, leaning out a little.
m.hold("arm-right", mic(), 0.8, lean=20)
# The pencil stands on its point. Turned over, it waits beside him with its tip up.
m.hold("arm-right", pencil(), 1.3, lean=180 + 20, by=(0, 0, 0.72))
# At work: say where it touches. From there it goes through his hand, and the angle comes out of these two points.
m.hold("arm-right", pencil(), 1.3, tip=(-0.02, -1.54, 0.87), out=0)
```

**The end that works goes ahead or up:** the tip of the pencil, the glass of the lamp, the wide end of the megaphone. Look at the thing alone first, to see how it
stands. `megaphone()` calls to the right, so `spin=-42` for one who faces us and `-90` for one who is turned. `phone()` and `laptop()` show their screen to us, so
`spin=180` for one who reads it himself.

Two hands on one thing are one behind the other, in the middle of him. What he rides, pushes or pulls has its front where his is.

## One number turns all of him

Build the pose as if nobody had asked for a side: straight ahead, everything along `aim()`. Then turn the lot with one number. What
is built along his own front cannot be forgotten when he turns.

```bash
# Front, turned, side and above in one picture, with his front as a red arrow.
<render> friend.py --around
# Him alone. --turn walks the camera round him.
<render> friend.py --draft --turn 40
# On something that is turned itself. The same Python as in the render command.
<python> <mascot-props>/scripts/device.py --on friend.py --yaw -22 --his -42 --draft
```

| | Minus | Plus |
| --- | --- | --- |
| `device.py --yaw`, `--his`: how far a thing is turned | looks to our left | looks to our right |
| `render.py --turn`: how far the camera walks round him | he looks to our right | he looks to our left |

**Write the angles down before you build,** one line for everything that has a front. This is ours, for the first screen of a
landing page:

| Has a front | Turned by |
| --- | --- |
| the phone | -22 |
| he on it: belly, head, both hands, knees, toes | -42 |
| his rod | -42, where he looks. 12 more or less is still fine, 28 was sent back |
| his fin and his tail | lean back, to our right |
| the one on the screen of the phone | -26 |
| the pictures next to it | the ones on the left +24, the ones on the right -24, so all look to the middle |

How far: 20 to 25 for something with a screen, you see how thick it is and can still read it. 35 to 45 for a mascot, you see both
eyes, the smile and the side of him. 90 only for a shape on a wall. He is turned about 20 more than what he sits on, or he looks
like a part of it.

## What gets forgotten

![Five steps of the same picture. The head turns first, the hands and the rod come next, then the feet, and at the end the soles](turned/steps.webp)

Nearly all of these were sent back on their own, one after the other. Do them all at once.

| What you see | What to do |
| --- | --- |
| The screen of the phone is on the wrong side | Turned to our left you see its **right** edge, how thick it is, and the key on it. Turned to our right, the left one |
| The body is turned, the hands still face us, palms and all | The palm lies on what he holds. You see the back of the near hand, and the fingertips of the far one that come over |
| The tool lies flat across the picture | `aim()`, see above |
| The feet stand like two faces with a pink sole in the middle | Toes go where he looks. A sole is **under** a foot: you see it only because the toes go up by 30 degrees. Heel and toes are two balls, the sole is `foot.keep(below(...))` |
| The pink sits as high as his knee | The foot starts at the ankle. Hip, knee, ankle, heel, toes: five points, in this order |
| The fin, the ears, a scarf or the hair lean forward | What trails leans **back**, away from where he looks. A mascot who looks the other way has it on the other side |
| The eyes of the costume still stare at us | They are sewn on: they turn with the head. "Straight at the viewer" is for a costume that faces the viewer |
| He is turned, the one on the screen is not | The picture inside is on the glass, and the glass is turned. Render that one turned as well, by about as much as the phone |
| A hat hides what he is known by | The fin, the ears or the horns come out at its top, or the hat sits behind them |

The fin, wrong and right. Both look to the middle, so both fins lean outwards:

![On the left his fin leans forward, over his face. On the right it leans back](turned/back.webp)

**Never flip a picture to get the other side.** The light would come from the right, words would read backwards, and what he is
known by changes sides. Build him the other way round: `f = -1`, and every x of the pose times `f`. `SIDES` in
[kokak.py](../recipes/kokak.py) does that.

## Sitting on something that is turned

1. **The edge is a number.** In his own space it lies at `SEAT`, a little inside of his bottom, so that he rests on it and does not hover.
2. **Legs in three pieces.** The thigh lies on the edge, the shin hangs over it, the foot goes ahead again. A leg in one piece looks as
   if it was stuck to the front.
3. **What is half behind him goes.** The little camera of a phone, half covered by a foot, looks like a speck.
4. **Feet lower than the ground** lose their fur, unless you call `m.tip()` once, also without any numbers.
5. **One render.** He and what he sits on are in the same scene. Then his shadow falls on it, its edge covers his seat, and the light is one.
   Two pictures on top of each other never look like that.
6. **He is asleep, he fishes, he waits:** somebody who sits needs a reason to sit there.

[device.py](../../mascot-props/scripts/device.py) of mascot-props does this for phones, tablets and monitors, and keeps the app on
them live. [screens.md](../../mascot-props/references/screens.md) has the whole way.

## Two or more

![On the left the first phone looks out of the picture. On the right both outer ones look at the one in the middle](turned/middle.webp)

They look at the one in the middle, or at each other. The left one is turned by `+n`, the right one by `-n`, the middle one faces us. This
is true for mascots next to a video, for phones next to a phone, and for two who shake hands. Turned the other way each of them
walks out of the picture.

## Any other design

Ask the same questions for every prompt: **how would a person hold it, what has a front, what trails behind him?** Another body, another material or
another thing in his hand changes nothing about the order.

| The prompt says | What has a front, and where it goes |
| --- | --- |
| "Our logo mascot from the side, no props" | head, feet, ears, the eyes of a costume. Tail and hair trail. Turn 40, not 90 |
| "A cat who paints our name on a wall" | the brush goes from his hand to the wall, so the wall is ahead of HIM. Turn him 35 to 45 towards it, his back a little to us |
| "A robot at a laptop" | the screen faces him, so we see the lid. Must we see the screen? Then he is next to it and shows it, or we look over his shoulder |
| "A bird who delivers a parcel" | beak, feet and parcel are one line. Scarf and tail trail |
| "He looks out of a submarine, a car, a box" | its front is his front. His hands lie on its near edge |
| "A knight with a sword and a shield" | facing us: the sword up beside him, the shield with its front to us. Turned: the sword ahead, and we see the edge of the shield |
| "A chef with a spoon", "a doctor with a thermometer" | beside him, up and leaning out. Nobody is stabbed. In the pot when he cooks |
| "Two mascots shake hands" | one +45, one -45, the hands meet in the middle, at the same height |
| "He looks back over his shoulder" | hips and feet one way, the head up to 60 the other. Tool and hands go with the chest, the eyes with the head |
| "A ghost, a cloud, a snake" | only a face. What trails, mist or a tail, goes back |
| "A character on a tablet, a monitor, a shop sign" | the same as for the phone: the angle of the thing first, then his |

Furry, vinyl, clay or metal makes no difference: it is geometry. Only fur needs to know from where it is looked at, and the
renderer takes care of that.

## The check

```bash
<render> friend.py --around
```

It renders four small views, about 20 seconds. Look at the last one first, the one from above.

The renderer also measures, in every picture, and says so:

| It says | It means |
| --- | --- |
| `NOTE rod in arm-right points 28 degrees away from where he looks` | it lies across the picture. Go back to [how a person holds it](#first-how-would-you-hold-it). A barbell: `m.across = True` |
| `NOTE ... is aimed at the camera like a needle` | nobody holds it like that. Lift it or lean it out, or turn all of him |
| `NOTE ... passes in front of his face from here` | lower, or turn all of him |
| `NOTE the phone looks to one side and he to the other` | what he sits on and he look the same way |

No NOTE is left, and:

- [ ] Would you stand like that with it in your hand? If you have to explain it, no.
- [ ] We see what it is: at least half of its length, both ends and the hand between them.
- [ ] From above: nose, both hands and the toes go the way of the red arrow, and the thing is on that side of him.
- [ ] Every line of your table of angles is in the picture.
- [ ] Hold your thumb over his head. Do hands, tool and feet alone still say which way he is turned?
- [ ] What trails leans back.
- [ ] The soles are under the feet.
- [ ] Turned to our left you see the right side of what he is on.
- [ ] Neighbours look to the middle.
- [ ] Light from the upper left, in every picture on the page.

This page is based on what was made, sent back and made again on 26 December 2026. The pencil that stabs was one of them. The frog is [Kokak](../recipes/kokak.py), yours to use. Dilis, the
fish in the shark suit, belongs to a todo app and is only here to look at.
