# Kokak

> Somebody sits on our phone, and the phone is turned. Then he has to be turned as well, all of him. And our app stays live on it.

Made by Claude Opus 5.6, with [this recipe](../../skills/mascot-maker/recipes/kokak.py). He is the example for everything that is seen from the side: a tree frog who can wait.

<p>
  <picture><source media="(prefers-reduced-motion: reduce)" srcset="moves-still.webp" /><img src="moves.webp" width="38%" alt="Kokak, a green tree frog, sits on a turned phone and fishes. His throat swells when he breathes in, now and then he looks at you, and the button on his line swings" /></picture>
  <img src="around.webp" width="60%" alt="The same pose from the front, turned, from the side and from above. A red arrow on the ground says where his front is, and his rod goes the same way in all four" />
</p>

On the left the finished page. The words on the phone are HTML, the frog and the phone are one picture with a clear window. On the right how it was checked: his hands and his toes go the way of the red arrow, and his rod is ahead of him. He is made for the second view, turned. If he faced us, the rod would go up.

```bash
# The four views on the right.
<render> recipes/kokak.py --around
# The picture, the json and the page on the left.
<python> ../mascot-props/scripts/device.py --on recipes/kokak.py --final
```

Open [kokak-phone.html](kokak-phone.html) in a browser and copy from it: the order of the layers, the `matrix3d` that lays the app on the glass, the breath, the glance and the line are all in it. It needs the pictures next to it. The list on its screen is only a stand-in: put your own screen there with `--app`.

| Has a front | Turned by |
| --- | :---: |
| the phone | -22 |
| he on it, with his hands, his knees and his toes | -42 |
| his rod | ahead of him, 20 degrees up |

## The first try was wrong

<img src="../../skills/mascot-maker/references/turned/aim.webp" width="98.5%" alt="Above, the rod lies across the picture, 28 degrees past where he looks. Below he is turned, and it goes ahead of him" />

In the second picture of the upper row the rod looks fine, and that is why nobody saw it. From the front and from above everybody does. Now the renderer measures it and says so. [How he holds it, and turned to the side](../../skills/mascot-maker/references/turned.md)

## With somebody else

<img src="../../skills/mascot-props/references/screens/others.webp" width="98.5%" alt="A frog fishes on a phone, a robot stands next to a tablet, a monster stands on a phone that looks to our right, a whale in a hard hat looks at a monitor" />

The same script with four mascots, three devices and both sides. [A phone, tablet or monitor that looks real](../../skills/mascot-props/references/screens.md)

Kokak is yours to use, like every recipe here.
