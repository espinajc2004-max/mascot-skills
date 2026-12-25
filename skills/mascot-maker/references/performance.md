# Fast renders, light pictures

## Rendering

Measured on two processor cores, without a graphics card. It uses every core there is, so eight take about a quarter of
this.

| | Size | Samples | Time |
| --- | --- | --- | --- |
| `--draft` | 480 px | 8 | about 15 s |
| normal | 900 px | 14 | about 1 min |
| `--final` | 1600 px | 22 | 4 to 6 min |
| `--taken-apart --size 720` | 720 px | 14 | 1 to 1.5 min |
| `--film` with 5 moments, `--size 720` | 720 px | 14 | 2.5 to 4 min: the first moment is a whole picture, the others only what moved |

Without fur it is a good deal faster: a smooth toy or a robot of 1000 px takes about 40 s, a single thing of 500 px 5 to 10 s.
Many arms, glass and a lot of small pieces (the kernels of a corn suit) cost time as well, fur over them most of all.

- **Do not raise the samples.** The denoiser makes 14 look like 64, and 64 take five times as long. Fur is so busy that
  what is left of the noise cannot be seen.
- Use drafts to settle the design and test contact. Spend final render time on the chosen poses.
- Several drafts at once are slower than one after the other: each one already uses all cores.
- `--gpu` uses a graphics card if Blender finds one, and says so if it does not.
- Hair is made for the size of the picture: thinner than a pixel is never grown, and nothing grows on the side that faces
  away. Long hair and `density` over 1 are what makes a render slow.
- `--size` is the longest side. Twice the size is four times the time. Render at twice the size it will have on the page,
  not more.

## Pictures

| Where | Longest side | Budget |
| --- | --- | --- |
| hero | 960 to 1200 px | 80 to 100 KB |
| card, empty state, 404 | 480 to 720 px | 25 to 50 KB |
| avatar, chat | 160 to 240 px | 6 to 12 KB |
| film, 8 to 14 steps | 480 to 640 px | 100 to 300 KB |
| puppet, all of its parts in one picture | 480 to 800 px | 35 to 80 KB |
| icon | 512, 180, 48, 32, 16 px | 200 KB, 40 KB, 15 KB |

`publish.py` starts at a high quality and goes down until the picture fits its `--kb`. When it says OVER, the picture is
too big for its place: make it smaller before you allow more.

- WebP, not PNG: fur as a PNG is eight times as heavy. WebP keeps the clear background.
- Give an `<img>` its `width` and `height`, so that nothing jumps when it comes. `publish.py` prints the tag.
- The mascot that people see first: `fetchpriority="high"`, and no `loading="lazy"`. All others: `loading="lazy"` and
  `decoding="async"`.
- One mascot in several hats is one picture of the mascot and one of each hat, not one of every pair.

## Your own context

Pictures cost you a lot more than text. Put drafts in one sheet (`sheet.py a.png b.png c.png`) and look once. Read
`library.md` by section. The render command prints one line per picture; there is nothing else to read.
