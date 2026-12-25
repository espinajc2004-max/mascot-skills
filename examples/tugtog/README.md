# Tugtog

> A mascot for a music app for teenagers. Loud, warm, a bit silly. It has to dance.

Made by Claude Opus 5.6, with [this recipe](../../skills/mascot-maker/recipes/tugtog.py). It is a creature: arms, feet, horns and a big mouth.

## His films

<p>
  <picture><source media="(prefers-reduced-motion: reduce)" srcset="wave-still.webp" /><img src="wave.webp" width="49%" alt="Tugtog waves" /></picture>
  <picture><source media="(prefers-reduced-motion: reduce)" srcset="clash-still.webp" /><img src="clash.webp" width="49%" alt="Tugtog bangs two cymbals together" /></picture>
</p>

Every moment is the whole of him, rendered: five for the wave, six for the cymbals. A third film, `skip`, has a rope that goes round him in twelve. The numbers are at the top of [the recipe](../../skills/mascot-maker/recipes/tugtog.py).

```bash
<render> recipes/tugtog.py --film wave,clash --size 620 --up 6
python scripts/publish.py out/tugtog-clash-film --to public/mascots --size 560
```

This is the sheet that `publish.py` makes next to it, to look at before anybody else sees the film: every step, the joint that moves most, and in grey what is not as it is at rest.

<img src="clash-check.webp" width="98.5%" alt="All steps of the film next to each other, below them his arm up close in every moment, and below that what changes from moment to moment" />

## In an ad

<p>
  <img src="film.webp" width="49%" alt="Tugtog, a teal monster with horns and headphones, dances" />
  <img src="square.jpg" width="49%" alt="A square ad with the words: Louder" />
</p>
<p>
  <img src="feed.jpg" width="43%" alt="The same ad for a feed, 1080 x 1350" />
  <img src="story.jpg" width="30.3%" alt="The same ad for a story, 1080 x 1920" />
  <img src="icon.png" width="24%" alt="An app icon with the face of Tugtog" />
</p>
<p>
  <img src="wide.jpg" width="98.5%" alt="The same ad as a wide banner, 1200 x 628" />
</p>
<p>
  <img src="stickers.webp" width="98.5%" alt="Eight stickers of Tugtog: happy, surprised, winking, cheering, calm, asleep, sad and grumpy" />
</p>
