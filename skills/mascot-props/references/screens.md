# A phone, tablet or monitor that looks real, with the app live on it

For a landing page, a store picture, a feature card, an ad: a device out of Blender, turned as far as you like, and on its glass your
real screen as HTML. The words stay sharp, the timer runs, and a new version of the app needs no new render.

![A frog fishes on a phone, a robot stands next to a tablet, a monster stands on a phone that looks the other way, and a monitor](screens/others.webp)

Four prompts, one script. Who is there, what he does, which device, which side and which colours come from the prompt.

## Make one

```bash
# A phone that looks to our left.
<python> ../mascot-props/scripts/device.py --draft
# Somebody sits on it, and your own screen is on it.
<python> ../mascot-props/scripts/device.py --on recipes/kokak.py --app today.html --final
# Only another screen in the preview: nothing is rendered.
<python> ../mascot-props/scripts/device.py --page out/kokak-phone.json --app next.html
```

`<python>` is the Python out of the render command that `doctor.py` of **mascot-maker** prints. `--draft` takes 10 to 25 seconds, `--final` two to
four minutes on two cores. Without `--app` there is a player without words on the glass, in your `--accent`: a stand-in, until your screen is there.

| The prompt says | Options |
| --- | --- |
| "on a phone", "on a tablet", "on a laptop or a website" | `phone`, `tablet`, `monitor`. Another size: `--app-size 360x780` |
| "turned", "from the side", "3D" | `--yaw -22`: it looks to our left, and we see its right edge. `--yaw 22`: to our right |
| "he sits on it", "he peeks over it" | `--on friend.py`. `--his` turns him, `--seat` moves him along the edge, `--big` makes him bigger |
| "he stands next to it" | `--on friend.py --at right`. He looks at the device by himself |
| "in our colours" | `--accent` for the key, `--metal` and `--back` for the body. One colour of the product is enough |
| "on the beach", "in our world" | `--stand sand`, and see [What it stands in](#what-it-stands-in) |
| "for this card, 560 by 720" | `--card 560x720`: the picture gets exactly that size. The foot of the phone is 50 px above its lower edge |

You get `NAME.webp`, `NAME.json` and `NAME.html`. **Open the html**: it is the picture with a screen on it, and all the CSS to copy.

A recipe can say more: `TURN`, `SEAT` and `BIG` for how he sits, `m.spots = dict(tip=...)` for a point that the page needs, like the tip of a
rod that a button hangs from, and `MOMENTS` for a breath and a glance. [kokak.py](../../mascot-maker/recipes/kokak.py) has all of them.

## How it works

![The render, the glass as a white shape, the picture with a window in it, the app laid on the four corners, and both together](screens/how.webp)

1. **Two renders through one camera.** The picture, and once more with the glass white and everything else black. The second one says for
   every pixel how much of the screen is seen there, also behind a foot and through fur. Cutting the window out by hand never gets that
   right.
2. **The window.** Where the glass is, the picture becomes clear. A little of the light on it stays, blurred: without it the screen is a
   hole, sharp it looks like dirt, and with more than a third of it nobody can read the app.
3. **Four corners.** Blender knows where they are in the picture. They go into the json.
4. **The app lies under the picture** at its real size, 390 by 844, and one `matrix3d` lays it on the four corners.

```html
<div style="position: relative; width: 471px; height: 935px">
  <div class="app" inert>the app, 390 by 844</div>
  <img src="kokak-phone.webp" alt="Kokak fishes on a phone" width="471" height="935">
</div>
<style>
  .app { position: absolute; left: 0; top: 0; width: 390px; height: 844px; overflow: hidden }
  .app { border-radius: 62px; transform-origin: 0 0; transform: matrix3d(...) }
  .app + img { position: absolute; left: 0; top: 0; pointer-events: none }
</style>
```

The picture is on top, the app is below it. So his feet hang in front of the screen without any trick.

The matrix comes with the json. When the corners change on the page, for a phone that opens or a picture that is scaled, work it out
there. `C` are the corners in css px: upper left, upper right, lower right, lower left.

```js
function lay(C, w, h) {
  const M = [], b = [];
  [[0, 0], [w, 0], [w, h], [0, h]].forEach(([x, y], i) => {
    const [u, v] = C[i];
    M.push([x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]);
    b.push(u, v);
  });
  for (let i = 0; i < 8; i++) {
    let p = i;
    for (let r = i + 1; r < 8; r++) if (Math.abs(M[r][i]) > Math.abs(M[p][i])) p = r;
    [M[i], M[p]] = [M[p], M[i]];
    [b[i], b[p]] = [b[p], b[i]];
    for (let r = 0; r < 8; r++) {
      if (r === i) continue;
      const f = M[r][i] / M[i][i];
      for (let c = i; c < 8; c++) M[r][c] -= f * M[i][c];
      b[r] -= f * b[i];
    }
  }
  const [a1, a2, a3, b1, b2, b3, c1, c2] = b.map((v, i) => v / M[i][i]);
  return `matrix3d(${[a1, b1, 0, c1, a2, b2, 0, c2, 0, 0, 1, 0, a3, b3, 0, 1].join(", ")})`;
}
```

- **Let the app go about 2 px under the frame** on every side (`lay()` in device.py does). Else a light line shows between the two.
- `overflow: hidden` and the radius out of the json: the corners of an app are square, those of the glass are not.
- **`inert`,** or people tab into a picture. It gets one `aria-label` that says what is on it.
- **A picture of the screen lies under the live one,** for the time until it is there and for people who asked for less motion.
- **A mascot on the screen is turned as well,** by about as much as the phone. He is on the glass, and the glass is turned.
- Never put a flat screenshot into the render. It gets soft, it takes on the light of the room, and next month it is old.

## It has to be a phone at first sight

"I can't tell that this is a phone" is the first thing that was sent back.

| Wrong | Right |
| --- | --- |
| A white card with round corners | A metal edge that you can see the **thickness** of, a thin black frame, the camera, keys on both sides, the thin lines of the aerials |
| Turned, and the thick side is on the wrong edge | It looks to our left: we see its **right** edge. device.py cannot get this wrong, a sketch in CSS does |
| Metal that looks like grey plastic | It has something to show: light above, dark below, and a long bright strip on the side that we see |
| Corners like a circle | A little squarer than a circle |
| Four phones in a row, all of them the same | One thing that nobody else has: a phone that folds out, one that is shut and still shows something |
| The outer phones look out of the picture | They look at the one in the middle. See [Two or more](../../mascot-maker/references/turned.md#two-or-more) |

## What it stands in

A device that hangs in the air says "template". It stands in something from the world of the product, and that is one more thing in
the same scene, under the same light.

- **A heap round its foot, and a shadow.** The foot is 0.3 deep in the sand, the sand rises towards it. That does more than any shadow
  in CSS.
- **A place behind it,** softer than the phone: sky, sea, dunes. Rendered, too. A phone in sand on a white page is a cut-out.
- **Its own world.** A bakery: flour on a table. A garden app: soil and leaves. A game: blocks. Snow, clouds, books, water. Change
  `sand()` in the script for that: it is one surface with a height, a colour and two noises.
- **Somebody in water needs something that carries him,** a swim ring or a boat. Or he looks as if he drowns.
- On a page the ground may be a picture of its own that lies **over** the foot of the phone. Then the same phone stands in it at
  every size of the page.

## Weight

| | |
| --- | --- |
| A phone with a mascot, twice as big as on the page | 200 to 300 KB as WebP |
| A breath and a glance over it | 3 to 60 KB and 2 to 5 KB, because only what changes is in them |
| The app under it | what your HTML weighs |

First screen: `loading="eager" fetchpriority="high"` for the picture, and the live app after it. Further down: `loading="lazy"`.

## The check

- [ ] Cover the screen with your hand. Still a phone?
- [ ] All four corners of the app are under the black frame, no light line, also on a dark page.
- [ ] Words on the screen are sharp and can be read at the size of a real phone.
- [ ] It stands: a heap, a shadow, a place behind it.
- [ ] We see the edge on the side that it is turned away from.
- [ ] Who sits on it looks the same way as it does, and so does the one on its screen.
- [ ] Turn off JavaScript, and turn on less motion: there is still a whole phone with a screen.
