# ChatGPT 6.3 Astra

Three briefs, three ways to start a character. This collection was made in Codex with [mascot-skills](../../skills) and Blender Cycles. The original renders used Blender 5.3.1 on Windows. Each character has one editable recipe.

[Sindi](#sindi) · [Buko](#buko) · [Pip](#pip) · [Hands](#hands-and-grips) · [Props and hats](#props-and-hats) · [Icons](#app-icons-and-favicons) · [Run the examples](#run-the-examples)

## Sindi

A firefly delivers the last letter of the night. The two lights above her head make her easy to spot even after the envelope is gone. The design started from a text concept without a character image.

![Sindi waves, delivers a letter and falls asleep holding a crescent moon](sindi-1600x800.jpg)

<p align="center">
  <img src="motion/sindi-blender.webp" width="43%" alt="Blender animation of Sindi turning and bouncing with a letter" />
  <img src="motion/sindi.webp" width="43%" alt="Web puppet of Sindi waving and cheering" />
</p>

On the left, a Blender scene with a keyed bounce and turn. On the right, the web puppet bends both arms and changes expression.

[Recipe](../../skills/mascot-maker/recipes/sindi.py) · [Blender MP4](motion/sindi-blender.mp4) · [Puppet MP4](motion/sindi.mp4)

## Buko

A tiny pandan jelly tries on a T-rex costume. The hood has its own eyes. The wearer can laugh, blink and smile while those eyes stay open.

![Buko peeks through a dinosaur hood, roars and holds a pink donut](buko-1600x800.jpg)

<p align="center"><img src="motion/buko.webp" width="42%" alt="Buko jumps in a plush orange T-rex suit" /></p>

[Recipe](../../skills/mascot-maker/recipes/buko.py) · [Puppet MP4](motion/buko.mp4)

## Pip

This knight study began with a supplied Fall Guys reference. The recipe shapes the visor around a curved brow, cuts five vents and adds a gold plume. The shoulders and wrists change with each action.

![Pip reaches out, runs the last lap and celebrates with a trophy](lineup-1600x800.jpg)

<p align="center"><img src="motion/pip.webp" width="42%" alt="Pip waves and jumps, wearing a blue helmet and yellow scarf" /></p>

[Recipe](../../skills/mascot-maker/recipes/pip.py) · [Puppet MP4](motion/pip.mp4)

## Hands and grips

![Two views of a 404 sign held at the edges and a close grip on a trophy](hands.webp)

The sign pose starts with the width of the board. The wrists follow its edges and the fingers curve over the front. The trophy pose uses a thumb opposite three curled fingers. See [Hands and grips](../../skills/mascot-maker/references/hands.md) for the coordinates and how to adjust them.

## Props and hats

![Thirty toy props including drinks, a rocket, a camera and a gamepad](props-2000x660.jpg)

[Object recipe](../../skills/mascot-props/recipes/things.py) · [Object and color options](../../skills/mascot-props/references/things.md)

![Twelve headwear options on small fuzzy mascots](hats-1800x696.jpg)

[Wardrobe recipe](wardrobe.py) · [How to fit a hat](../../skills/mascot-maker/references/library.md#hats)

## App icons and favicons

Click a preview to inspect the light and dark tabs, phone masks and enlarged 16 and 32 pixel crops.

| Sindi | Buko | Pip |
| --- | --- | --- |
| [![Sindi icon](icons/sindi.png)](icons/sindi-preview.png) | [![Buko icon](icons/buko.png)](icons/buko-preview.png) | [![Pip icon](icons/pip.png)](icons/pip-preview.png) |
| [PNG](icons/sindi.png) · [ICO](icons/sindi.ico) | [PNG](icons/buko.png) · [ICO](icons/buko.ico) | [PNG](icons/pip.png) · [ICO](icons/pip.ico) |

## Run the examples

From the repository root, run `python skills/mascot-maker/scripts/doctor.py`. The examples below use Python with the Blender module, NumPy and Pillow installed. If the doctor reports a standalone Blender command, use that prefix for the render steps.

```bash
python skills/mascot-maker/scripts/render.py skills/mascot-maker/recipes/sindi.py --pose post --mood happy --turn -10 --up 7 --size 1250 --blend
python skills/mascot-maker/scripts/render.py skills/mascot-maker/recipes/buko.py --pose snack --mood cheer --turn 4 --up 7 --size 1200
python skills/mascot-maker/scripts/render.py skills/mascot-maker/recipes/pip.py --pose sign --turn 35 --up 8 --size 860
python skills/mascot-maker/scripts/render.py examples/mascot-gpt/wardrobe.py --pose cap,beanie,chef,hardhat,sunhat,party,crown,graduate,nightcap,headphones,flowers,leaves --size 342 --samples 9 --up 8
```

The first command saves an editable still scene. The 3D clip above also uses whole-body animation. To make the browser version, export a resting pose, publish its parts and record the actions. The recording step needs Playwright, Chromium and FFmpeg.

```bash
python skills/mascot-maker/scripts/render.py skills/mascot-maker/recipes/buko.py --pose rest --mood calm,happy,wink --up 7 --size 760 --taken-apart
python skills/mascot-maker/scripts/publish.py out/buko-rest-parts --size 760 --kb 115 --to out/rig
python skills/mascot-ads/scripts/film.py --rig out/rig/buko.json --act wave,jump --size 720x720 --room 0.72 --on "#bff4de" --out out/buko.mp4
```

For web icons, keep the PNG together with the JSON that the renderer saves beside it.

```bash
python skills/mascot-maker/scripts/render.py skills/mascot-maker/recipes/buko.py --pose rest --mood calm --up 7 --size 1900
python skills/mascot-icons/scripts/icons.py out/buko-rest-calm.png --name Buko --on "#d2fffa,#67dcd0" --zoom .92 --to out/buko-icons
```
