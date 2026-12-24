# Sizes

Checked in December 2026. Platforms change these: look at the page that is linked before a campaign that costs money.

| `--sizes` | Pixels | Where | Limits |
| --- | --- | --- | --- |
| `feed` | 1080 x 1350 (4:5) | Instagram and Facebook feed, the best first choice | the profile grid cuts it to 3:4, so keep words away from the edges |
| `square` | 1080 x 1080 | feeds, marketplaces, chats | |
| `story` | 1080 x 1920 (9:16) | stories, reels, status, vertical video | see below |
| `google` | 1200 x 628 (1.91:1) | Google responsive display ads, landscape | 5120 KB |
| `google_square` | 1200 x 1200 | the same, square | 5120 KB |
| `google_tall` | 900 x 1600 (9:16) | the same, portrait | 5120 KB |
| `wide` | 1600 x 900 | slides, blog headers, video covers | |

Google: [best practices for responsive display ads](https://support.google.com/google-ads/answer/9823397), and keep what matters in the
[middle 80 %](https://support.google.com/adspolicy/answer/10347108). Meta: the Ads Guide in Ads Manager has the current numbers
for every placement.

## What the apps cover

In a story the app puts the name of the account at the top and a reply field or a button at the bottom. Keep words and the
face out of the top 14 % and the bottom 20 %; for reels the bottom 35 %. The mascot's feet may stand there. The pages in
`assets/` do this for everything narrower than 0.62:1.

## Stickers

| | Size | Weight |
| --- | --- | --- |
| [WhatsApp](https://github.com/WhatsApp/stickers/blob/master/Android/README.md), still | 512 x 512 WebP, clear background | 100 KB |
| WhatsApp, moving | 512 x 512 WebP | 500 KB |
| WhatsApp, picture of the pack | 96 x 96 | 50 KB |
| [Telegram](https://core.telegram.org/stickers), still | one side exactly 512, PNG or WebP | |
| Telegram, moving | one side exactly 512, WebM (VP9), 3 seconds, 30 fps, no sound | 256 KB |

A pack needs at least three stickers. Good ones: hello, thank you, yes, no, wow, asleep, sorry. That is `--moods`.
