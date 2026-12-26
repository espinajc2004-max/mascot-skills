# Moments

Contents: [first look](#first-look), [loading screen](#loading-screen), [forms](#forms), [chat](#chat),
[done](#done), [nothing here](#nothing-here), [dark theme](#dark-theme).

`m` is the `<mascot-puppet>` everywhere.

## First look

`enter="drop"` in a hero, `enter="peek"` at the bottom edge of a card (its feet at the edge), `enter="pop"` for anything small.
Under 1.5 seconds, once per visit, and the words of the page are there before it. After it lands, let it wave:

```js
m.addEventListener("mascot-ready", () => setTimeout(() => m.play("wave"), 1500), { once: true });
```

## Loading screen

Only when there is something to load for more than a second. The page underneath is already in the HTML, or search engines
and slow phones see nothing.

```html
<div id="hold"><img src="/mascots/duck-still.webp" width="720" height="678" alt="" fetchpriority="high" /></div>
<style>
  #hold { position: fixed; inset: 0; z-index: 99; display: grid; place-items: center; background: #ffcf26; transition: opacity .35s, visibility .35s }
  #hold img { width: 180px; height: auto; transform-origin: 50% 94%; animation: hold .52s cubic-bezier(.45, .05, .4, 1) infinite alternate }
  #hold.gone { opacity: 0; visibility: hidden }
  @keyframes hold { from { transform: scale(1.05, .93) } to { transform: translateY(-9%) scale(.97, 1.05) } }
  @media (prefers-reduced-motion: reduce) { #hold img { animation: none } }
</style>
<script>
  // It is gone when the page is there, and after three seconds whatever happens.
  const gone = () => document.getElementById("hold").classList.add("gone");
  addEventListener("load", () => setTimeout(gone, 250));
  setTimeout(gone, 3000);
</script>
```

The still and one CSS animation: the puppet itself comes later than the page and is no use here. Lock no scrolling, wait
for no fake progress, and show it once per visit (`sessionStorage`, in `try`).

## Forms

```js
form.addEventListener("focusin", (e) => m.lookAt(e.target));
form.addEventListener("focusout", () => m.lookAt(null));
password.addEventListener("focus", () => (m.mood = "sleepy"));      // it does not look
password.addEventListener("blur", () => (m.mood = "calm"));
form.addEventListener("invalid", () => m.play("shake"), true);
```

Put `idle="off"` on it while there is a form next to it. What is wrong still has to stand in words at the field.

## Chat

`m.talk(ms)` for as long as the answer needs to appear, about 45 ms a word; `m.lookAt(message)` at what was just written;
`mood="wow"` for a surprise. While it thinks: `m.play("look")`, no spinner next to it.

## Done

`await save(); m.play("cheer");` once, at the end, never before the answer of the server is there. A small success (copied,
liked) is a `nod` or a `jump`.

## Nothing here

An empty list or a 404 page is where a mascot helps most, because there is nothing else. Large, in a pose that says it: a
searching look, a sign (`m.sign("404", ...)` in the recipe), sad only when something is really lost. One sentence, one
button to go on. A still is enough here: `duck-sad.webp`, 40 KB.

## Dark theme

- Render it once. The rim light and the soft edge of the fur are made for both. Look at it on both, and if it drowns in the
  dark, take the fur lighter in the recipe, not a glow in CSS.
- **He is the same one in both.** Same hat, same glasses, same thing in his hand, same pose, same size: only the light is another one. Where
  both themes are seen next to each other, or one turns into the other, any other difference looks like a mistake. It was sent back when he had
  sunglasses by day and none by night. [Shown together, made together](page.md#shown-together-made-together) says how to make the pair.
- Night can be a mood on a screen that has no day next to it: `m.mood = dark ? "sleepy" : "calm"`. A `nightcap()` belongs to a pose of its own,
  "asleep", and that pose is then the same in both themes.
- It can be the one who switches it. The new theme grows out of it, and everything else stands still:

```js
async function switchTheme(next, from) {
  const apply = () => document.documentElement.setAttribute("data-theme", next);
  if (!document.startViewTransition || matchMedia("(prefers-reduced-motion: reduce)").matches) return apply();
  const b = from.getBoundingClientRect();
  const [x, y] = [b.left + b.width / 2, b.top + b.height * 0.4];
  const r = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
  await document.startViewTransition(apply).ready;
  document.documentElement.animate(
    { clipPath: [`circle(0px at ${x}px ${y}px)`, `circle(${r}px at ${x}px ${y}px)`] },
    { duration: 620, easing: "cubic-bezier(.3, 0, .2, 1)", pseudoElement: "::view-transition-new(root)" },
  );
}
```

```css
::view-transition-old(root), ::view-transition-new(root) { animation: none; mix-blend-mode: normal }
```

  What costs time to find out: the theme has to be set inside `startViewTransition` and be complete when it returns (in React,
  `flushSync`). A `view-transition-name` in a CSS module is renamed, so set it as a style. Load nothing lazily in that
  moment, or the first press comes late. And while the picture of the page grows, presses do not reach the page, so stay
  under 700 ms.
