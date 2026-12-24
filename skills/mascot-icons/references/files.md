# Where the icons go

[Any website](#any-website), [Next.js](#nextjs), [Vite, Astro, SvelteKit, Nuxt](#vite-astro-sveltekit-nuxt),
[WordPress and shops](#wordpress-and-shops), [iPhone and iPad](#iphone-and-ipad), [Android](#android), [Expo](#expo),
[Electron and Tauri](#electron-and-tauri), [browser extension](#browser-extension), [profile pictures](#profile-pictures).

## Any website

All files of `--for web` go to the folder that is served as `/`. In the `<head>` of every page:

```html
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/icon-96.png" type="image/png" sizes="96x96">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/manifest.webmanifest">
```

`favicon.ico` is also asked for by things that never read your page, so it has to be at `/favicon.ico`. 96 pixels is what
search results take (they want a multiple of 48). Take out the old `<link rel="icon">` lines, or they win.

If there is a manifest already, the script leaves it alone and prints the `icons` for it.

## Next.js

In the App Router the names are the settings, and no tags are needed:

| File | Goes to |
| --- | --- |
| `favicon.ico` | `app/favicon.ico` (only at the top of `app/`) |
| `icon-96.png` | `app/icon.png` |
| `apple-touch-icon.png` | `app/apple-icon.png` |
| `icon-192.png`, `icon-512.png`, `icon-maskable-512.png` | `public/` |
| `manifest.webmanifest` | `app/manifest.webmanifest`, or as code in `app/manifest.ts` |

For the tab that falls asleep, put `icon-96.png` and `icon-96-away.png` in `public/` as well, and change the `href` of
`link[rel="icon"][type="image/png"]` in a small client component.

In the Pages Router everything goes to `public/`, with the tags in `pages/_document`.

## Vite, Astro, SvelteKit, Nuxt

The files go to `public/` (in SvelteKit to `static/`), the tags to `index.html`, the layout, `app.html` or `app.head` in
`nuxt.config`. Delete the `vite.svg` or `favicon.svg` of the template and its tag: an SVG icon wins over a PNG.

## WordPress and shops

Upload `icon-512.png` as the site icon. WordPress, Shopify, Wix and others make the rest from it.

## iPhone and iPad

Put `AppIcon.appiconset` into `Assets.xcassets`, in place of the one that is there. It has one picture of 1024 for each
appearance: `icon.png` without any transparency (the App Store refuses it otherwise), `icon-dark.png` with a clear background
that the system fills, and `icon-tinted.png` in grey. No round corners: the system cuts them.

With Icon Composer (Xcode 26 and later) start from `layers/background.png` and `layers/mascot.png` and leave the shadow to it.

## Android

Copy `res/` over `app/src/main/res/`. The adaptive icon has layers of 108 dp of which the middle 72 show, and only the
middle 66 are safe under every shape; the script has already left that room. `ic_launcher_monochrome` is what people see who
let their phone colour all icons the same.

`play-store-512.png` is for the listing in the Play Console.

## Expo

Copy `assets/images/` into the project and put the printed lines into `app.json`. Icons are built into the app, so make a
new build to see them; Expo Go goes on showing its own.

## Electron and Tauri

`icon.icns` is for macOS, `icon.ico` for Windows, `icon.png` for Linux. Electron Builder looks for them in `build/`, Tauri in
`src-tauri/icons/`. The one for macOS has the empty edge and the small shadow that icons in the Dock have.

## Browser extension

The four PNGs go next to the manifest, with the printed `icons`. Use the same ones for `action.default_icon`.

## Profile pictures

`icon-512.png` works for GitHub, Discord, Slack, X, LinkedIn pages and app stores. Most of them cut it to a circle: check that
shape in the preview.
