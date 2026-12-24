---
name: mascot-ads
description: Turn a rendered mascot into finished marketing - posters, feed posts, stories, web banners, display ads, sticker packs for WhatsApp and Telegram, and short looping films (MP4, WebP, GIF) - at the exact size of every channel, from one HTML page. Use it whenever somebody wants an ad, post, story, banner, poster, promo, launch picture, sticker or animated clip with their mascot or character in it, or wants one design in many sizes.
license: MIT
---

# Mascot ads

One page of HTML becomes every size. You choose the idea, the words, the font and the colours; the scripts do the cutting.

You need a picture of the mascot with a clear background, best from **mascot-maker** with `--final --ground` (the soft
shadow makes it stand somewhere). A browser takes the pictures: Chrome or Edge that is already there is enough.

## 1. One idea

Write one sentence before you open a file: **who sees it, what they should feel, what they do next.** Then the words:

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
- Is there one thing you could take off?

## 4. Stickers and films

```bash
<render command> duck.py --moods && python scripts/stickers.py out/duck-*.png --to stickers
python scripts/film.py --rig public/mascots/duck.json --act wave --on "#d9ecff" --size 1080x1080 --out duck.mp4
python scripts/film.py --rig public/mascots/duck.json --act dance --size 512x512 --kb 500 --out duck.webp      # clear, for a sticker
python scripts/film.py --page my-ad.html --size 1080x1920 --seconds 6 --out story.mp4
```

`film.py` steps the page frame by frame, so nothing is ever late, and what it makes loops without a jump. It needs
Playwright, ffmpeg for MP4, and a rig (`--taken-apart` in mascot-maker). Two to four seconds and one act are enough.

## 5. Hand over

Give the finished pictures, by channel, with the sizes in their names. Show them as people will see them, never as layers
or steps. Say what is still a placeholder (a brand name, a date, a font) and what somebody has to check, such as a claim or
a price.
