---
name: mascot-ads
description: Create posters, social images, banners, sticker packs, looping GIFs, WebPs and MP4 videos featuring a mascot. Use for campaign layouts, documentation galleries, multi-size exports and recordings of a web puppet or HTML page.
license: MIT
---

# Mascot ads

Choose the output from the brief. A poster starts with a transparent still. A gesture needs the **mascot-motion** rig. A page animation needs the HTML page and its assets. A documentation gallery needs a clean lineup, accurate labels and accessible descriptions. Skip promotional copy for a gallery or a character-only clip.

One page of HTML becomes every size. You choose the idea, the words, the font and the colours; the scripts do the cutting.

You need a picture of the mascot with a clear background, best from **mascot-maker** with `--final --ground` (the soft
shadow makes it stand somewhere). A browser takes the pictures: Chrome or Edge that is already there is enough.

## 1. One idea

For a campaign, settle the idea in one sentence: **who sees it, what they should feel, what they do next.** Then the words:

- A headline of two to five words that only this product could say. "Warm at seven." is a bakery. "Fresh and delicious"
  is every bakery.
- One line that explains it. No more text than that on the picture; the rest goes in the caption.
- Nothing that is not true: no invented numbers, prices, quotes, stars or "best". Ask for what you do not know.

A cup, a gift, a phone, a trophy for the scene come from **mascot-props**, in the same light as the mascot.

The mascot has a job in the picture: it says the headline, holds the thing, or is the loudest one in it. If it only stands
next to the text, change the idea.

## 2. Choose a page

| In `assets/` | The idea | Slots |
| --- | --- | --- |
| `poster.html` | big words, and the mascot right under them | headline, line, brand, note, mascot |
| `say.html` | the mascot says the headline | headline, line, brand, mascot |
| `loud.html` | one word over and over, the mascot in the middle of it | headline, line, brand, mascot |

They are starts, not limits. Copy one into the project and change it, or write your own: any page with
`data-slot="headline"` works. Every size is the same page in another window, so lay it out with `vmin`, `vh` and
`@media (aspect-ratio)`, as they do.

Fonts carry half of it. The system font is a placeholder: take a display font that fits the product (its own, or an open
one: `npm pack @fontsource/caprasimo` has the files) and give it with `--font`. Colours: a full, flat ground that the mascot
stands off from, and words in a dark or light tone of the same family. `design.md` of mascot-maker has more.

## 3. Take the pictures

```bash
python scripts/shoot.py assets/poster.html --font Caprasimo.woff2 \
  --set mascot=out/presa.png --set headline="Warm at seven." --set brand="Presa Bakery" \
  --set line="Strawberry loaves, straight from the oven, every morning." \
  --set color="#ffd3cc" --set ink="#a3122b" --sizes square,feed,story,google --to ads
```

Sizes by name: `square`, `feed`, `story`, `google`, `google_square`, `google_tall`, `wide`, or any `970x250`. `references/sizes.md`
says where each belongs, how heavy it may be, and what the apps cover. For a campaign put the values in a `.json` and use
`--data`: next week's ad is another file.

Then look at every size, not at one: `python <mascot-maker>/scripts/sheet.py ads/*.jpg --plain`.

- Can you read it at the size of a thumb? Squint: is it still the mascot and the headline?
- Is every word whole, and none under what the app puts at the top and bottom of a story?
- Does the mascot look at the words or at you, not out of the picture?
- Does he hold it the way a person does? In a layout it is tempting to lay a rod, a brush or a megaphone where there is room for it. Turn all of him instead, and never aim it
  at the reader like a needle: [turned.md](../mascot-maker/references/turned.md#first-how-would-you-hold-it).
- A light and a dark version, or a left and a right one: same outfit, same thing, same pose. Never a flipped picture.
- Is there one thing you could take off?

### Documentation and galleries

Give every character the same visual weight and a baseline. For three poses, keep the identity and change the action. For a prop collection, fit the longest dimension into each cell and preserve the image proportions. Inspect the sheet at phone width. Split dense sheets into rows or supply a link to the full image. Keep labels in HTML or Markdown where possible.

## 4. Stickers and films

Everything that limbs do comes out of Blender: make the film with **mascot-motion** ([films.md](../mascot-motion/references/films.md)).
The WebP that `publish.py` writes there is already a moving sticker. For an MP4 put it on a page as an `<img>` and record that
with `--page`. The puppet (`--rig`) is for a glance, a nod and a small wave with an empty hand.

Replace `<mascot-maker>` with the installed maker folder. Use its doctor command to render and the published rig from **mascot-motion** to record actions.

```bash
<render command> <mascot-maker>/recipes/itik.py --moods && python scripts/stickers.py out/itik-*.png --to stickers
python scripts/film.py --rig public/mascots/itik.json --act wave --on "#d9ecff" --size 1080x1080 --out itik.mp4
python scripts/film.py --rig public/mascots/itik.json --act dance --size 512x512 --kb 500 --out itik.webp      # clear, for a sticker
python scripts/film.py --page my-ad.html --size 1080x1920 --seconds 6 --out story.mp4
```

`film.py` records the page frame by frame. For rig mode use the published JSON and atlas from **mascot-motion**. For page mode use `--page` with a self-contained layout. Both need Playwright with Chromium. MP4 and WebM also need FFmpeg. A short greeting can be one wave. Use a sequence such as `--act wave,jump` when a second beat makes the action clearer.

Let the actions set the duration unless a fixed runtime is required. A jump needs extra space above the head. Start with `--room 0.72` and inspect the peak. Set `--on` for an opaque MP4. On a slow machine test a short 720x720 export before increasing resolution.

Play the finished file. Inspect the first frame, the largest movement and the loop seam. Verify the file decodes, the action finishes and the dimensions, timing and weight match the request. Pair a short animated WebP with a linked MP4 for a repository gallery. Describe it as a web puppet recording when that is the source.

## 5. Hand over

Give the finished pictures, by channel, with the sizes in their names. Show them as people will see them, never as layers
or steps. Say what is still a placeholder (a brand name, a date, a font) and what somebody has to check, such as a claim or
a price.
