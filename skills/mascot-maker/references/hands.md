# Hands and grips

Choose the action first. A plush sleeve can carry a letter without individual fingers. A glove needs a thumb and a clear wrap around a trophy stem. A costume can have tiny claws that move with the paw. Use the simplest silhouette that explains the action at the intended size.

## Where it points, before anything else

Take the nearest pencil in your hand and face somebody. Where is your fist, where are the two ends? That is the pose. A pencil waits beside the chest with
its tip up, or its tip is down on the paper. A lamp goes half to the side. A rod goes up in front of him, and only when he is turned it goes ahead. A cup is
upright. Two things are always wrong: across the picture because there is room, and straight at the viewer like a needle. The table, the numbers and the picture
are in [turned.md](turned.md#first-how-would-you-hold-it). The renderer measures both and prints a `NOTE`, and `--around` shows the pose from above.

## Place the prop before drawing the fingers

1. Pick the final view and the part of the prop that must stay readable. For a phone this is the screen, for a sign the lettering, for a cup the opening. If it cannot be read from there, turn all of him, not the prop.
2. Mark the contact points in object space. On a centered board these are the left and right edges at half its width. Rotate the points with the board if it leans. In the default front view, more negative Y means closer to the camera.
3. Work back to each shoulder. Start the upper arm inside the torso. For a hug, put the elbow out to the side and the hand in front. Use `m.limb(..., elbow=...)` and assign the returned body before adding fur.
4. Place the palm behind or beside the grip and let only the tips cross the near edge. Oppose the fingers with a shorter thumb. A little overlap sells contact. A whole finger through the object breaks it.

The examples below use a body about two units wide. Rescale offsets and radii together when the body changes. Left and right refer to the picture.

## Wave or reach

[The knight](../recipes/pip.py) has a glove that overlaps a rounded cuff. Use a three-finger paw for a big readable wave. Turn the wrist until you can see the thumb and finger lobes. A palm aimed straight at the lens can hide its fingers.

```python
# In build(m, pose), after defining the torso as body
arm = "arm-right"
wrist = np.array([1.33, -.37, 1.58])
way = np.array([.72, -.2, .55])
body = m.limb(body, arm, (.76, 0, 1.46), wrist, .29, .204, soft=.20)
with m.holding(arm):
    m.add(paw(wrist + .285*way, way, side=1, size=1.22, fingers=3),
          "#25213b", "soft", name="glove")
```

For the opposite hand mirror the X coordinates and use `side=-1`. Adjust `turn` for palm roll. For a furry mitt, let the rounded end of the limb be the paw. [Buko](../recipes/buko.py) adds two tiny tapered claws in `m.holding(arm)` only when the hands are free.

## A fist round it

The most common fault of all: an open paw with the bell, the pencil or the rod lying in front of it. A plush hand holds by
closing. `fist()` makes the hand and its small thumb at a point, and the handle goes right through that same point.

```python
arm, at = "arm-right", np.array([1.42, -.62, 1.86])               # where the hand is
body = m.limb(body, arm, (.68, -.1, 1.28), (1.16, -.5, 1.5), .31, .25, soft=.26)
body = body.join(fist(at, side=1), soft=.12)                      # part of the body, so it gets the same fur
with m.holding(arm):
    m.add(limb(at - (0, 0, .5), at + (0, 0, .6), .06), "#ffb929", "gloss", name="handle")
```

- You see all three: a piece of the handle, the hand, the handle again. If one is missing, move the thing along its handle.
- The fur closes round it by itself. Do not leave a gap for it.
- A cord, a chain, a string: hang it on a ring that a paw can hold.
- Two hands on a board hold its lower corners from the front, on a rim they lie over it.

## How long an arm may be

For a body 2 wide: about 0.7 from the shoulder to the wrist, at most 1.25 to the tip of the hand. If the hand does not reach,
the thing is in the wrong place or too big. A big prop next to a short arm makes the arm look long as well: a board is at most
as wide as the body.

## Handle or trophy

For a plush grip, try `m.hold("arm-right", mug("#186ddb"), .68, lean=-6)` after creating the limb. The prop's `grip` lands near the hand. `by=(x,y,z)` overrides the contact in the prop's original coordinates. Increasing `out` shifts the prop toward the viewer in units of arm radius. A large value can separate the palm from the handle.

For a smooth glove, see the **prize** pose in [pip.py](../recipes/pip.py). A small palm sits beside the stem. Three short, rounded fingers start in that palm and curl toward the viewer at different heights. The thumb meets them from the other side. Make the fingers and thumb one shape with soft joins. Put custom glove geometry inside `with m.holding(arm):`. Call `m.hold` outside that block because it attaches the prop itself.

## Both hands on a rod, a broom, a hose

One behind the other, in the middle of him, on a line that goes ahead of him when he is turned, and up in front of him when he faces us.

```python
way, near = aim(up=20), np.array([0.05, -1.08, 0.80])              # with --turn 40. Facing us: aim(up=64, across=16)
for s, k in ((1, 0), (-1, 0.48)):                                  # the other hand is 0.48 further along
    p, arm = near + way * k, "arm-right" if s > 0 else "arm-left"
    body = m.limb(body, arm, (s*.74, -.2, 1.2), p + (s*.17, .09, 0), .25, .175, soft=.22, elbow=(s*.9, -.75, .86))
```

- The palm is beside the rod, on the side of its own arm. Three fingers go over the top, and their round tips come down on the other side.
  So you see the back of the near hand and the fingertips of the far one, and both say "held".
- The thumb lies along the rod, or under it.
- The rod starts a hand's width behind the near hand, not inside his belly.
- `grip()` in [kokak.py](../recipes/kokak.py) is such a hand, ready to copy, for every direction.

## Something round that he shows us

A coin, a medal, a cookie. It is in front of the hand: the palm behind it, the thumb over its edge and on its face. A coin behind the hand
is a moon. Seen from the front you see all of it, only the thumb covers a little of its edge.

## Sign, phone or card

The **sign** pose in [pip.py](../recipes/pip.py) is a complete two-handed example. The sign is 1.96 wide and .16 thick. Its center is at Y = -1.31. The front is at -1.39, the wrists at -1.13. Each finger wraps around the outside edge and ends at -1.445, just over the front. The thumb stays on the back.

- Size the board and reserve a clear center for the text before positioning the hands.
- Mirror the side offsets, keeping depth unchanged. Use the same edge calculation for both wrists and the board.
- For a phone, move the grip down and keep the screen clear. For a letter or a soft object, the rounded end of the arm can cover a corner. See **post** in [sindi.py](../recipes/sindi.py) and **snack** in [buko.py](../recipes/buko.py).
- A two-handed object appears once. Place it with `m.put` or `m.sign`. Keep both arms still relative to it during motion. For an independent wave, render a separate free-hand pose.

## Inspect contact

```bash
<render> recipes/pip.py --draft --pose sign --name front
<render> recipes/pip.py --draft --pose sign --turn 35 --name side
python scripts/sheet.py out/front-sign.png out/side-sign.png
```

Check the front, the side and the smallest display size. If the prop floats, adjust depth before making hands larger. If a wrist looks cut off, overlap the palm with the sleeve. If fingers merge into a bar, increase their spacing slightly or reduce the join softness. If the prop hides the smile, lower the entire grip together. For a film inspect every moment, most of all the widest one (`check.png`), for a puppet the widest swing as well as the resting frame.
