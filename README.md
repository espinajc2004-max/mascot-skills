<p align="center">
  <img src="examples/banner.webp" width="100%" alt="Three furry mascots in front of the name mascot-skills: a strawberry with a chef's hat, somebody in a duck suit with a magnifying glass, and a teal monster with headphones" />
</p>

# mascot-skills

Three skills that let your AI agent make an original 3D mascot: with real fur, alive on your website, and ready for your ads. You say who it is. The agent writes a short Python recipe, Blender renders it, and you never have to open Blender.

```bash
npx skills add espinajc2004-max/mascot-skills
```

It works with Claude, ChatGPT and Codex, Cursor, Gemini CLI, GitHub Copilot, Windsurf, OpenCode and every other agent that reads `SKILL.md`. [Here are all the ways to install it](#install).

## Three examples

All three were made with these skills, from the brief that is written above them. Body, arms and tail are one skin with one fur, so nothing looks stuck on.

### Presa

> A mascot for a small bakery. Sweet, a little proud of its bread, and easy to spot on a paper bag.

<p>
  <img src="examples/presa/film.webp" width="49%" alt="Presa, a furry strawberry, lifts her chef's hat" />
  <img src="examples/presa/square.jpg" width="49%" alt="An ad for Presa Bakery with the words: Warm at seven." />
</p>

The [recipe](skills/mascot-maker/recipes/presa.py) is 30 lines long. [More sizes, stickers and the app icon](examples/presa)

### Itik

> A mascot for our bug tracker. Developers explain their bugs to a rubber duck, so: a duck. Smart, calm, on your side.

<p>
  <img src="examples/itik/film.webp" width="49%" alt="Itik, somebody small in a furry duck suit, waves with a magnifying glass" />
  <img src="examples/itik/square.jpg" width="49%" alt="An ad for Itik. The duck asks: So, what broke?" />
</p>

The [recipe](skills/mascot-maker/recipes/itik.py) is 55 lines long. [More sizes, stickers and the app icon](examples/itik)

### Tugtog

> A mascot for a music app for teenagers. Loud, warm, a bit silly. It has to dance.

<p>
  <img src="examples/tugtog/film.webp" width="49%" alt="Tugtog, a teal monster with headphones, dances" />
  <img src="examples/tugtog/square.jpg" width="49%" alt="An ad for Tugtog with the word Louder, over and over, and the monster in the middle" />
</p>

The [recipe](skills/mascot-maker/recipes/tugtog.py) is 38 lines long. [More sizes, stickers and the app icon](examples/tugtog)

## On a real website

<a href="https://www.jcportfolio.dev/">
  <img src="examples/jcportfolio/film.webp" width="100%" alt="The front page of jcportfolio.dev: two eyes light up in the dark, JC steps into the light in his furry carabao costume, and a hard hat lands on his head" />
</a>
<p>
  <img src="examples/jcportfolio/projects.webp" width="49%" alt="The projects of the portfolio on a carousel, each with a small mascot of its own" />
  <img src="examples/jcportfolio/404.webp" width="49%" alt="The 404 page of the portfolio: JC sits on a ledge and holds a sign that says 404" />
</p>

**[jcportfolio.dev](https://www.jcportfolio.dev/)** is where these skills come from. JC opens the site, follows your pointer, puts on a hat for every side of his owner, stamps your message when you send it, and sits on the 404 page with a sign. Every project there has a small mascot of its own.

It is still a light page: the picture of JC in the hero is 95 KB on a desktop and 34 KB on a phone.

## What is in it

| Skill | What your agent can do with it |
| --- | --- |
| [mascot&#8209;maker](skills/mascot-maker/SKILL.md) | Design a mascot and render it: fur, eyes, costumes, twelve hats, glasses, signs, poses and eight moods. It also exports light WebP pictures, a favicon and app icons. |
| [mascot&#8209;motion](skills/mascot-motion/SKILL.md) | Make it live on a page: it breathes, blinks, looks at the pointer, waves, jumps, dances and talks. For plain HTML, React, Next.js, Vue and Svelte. |
| [mascot&#8209;ads](skills/mascot-ads/SKILL.md) | Turn it into posts, stories, banners, stickers and looping films, in the exact size of every channel. |

## Install

### Any agent, with one command

```bash
npx skills add espinajc2004-max/mascot-skills
```

It asks which skills you want and for which agents. To get all three without questions, in every project you have:

```bash
npx skills add espinajc2004-max/mascot-skills --skill '*' -a claude-code -a codex -a cursor -g -y
```

Other names for `-a` are `gemini-cli`, `github-copilot`, `windsurf`, `opencode`, `cline`, `zed` and [many more](https://github.com/vercel-labs/skills/blob/main/docs/agents.md). Later, `npx skills update` brings you the newest version. The command needs Node.js 22.20 or later.

### Claude Code, as a plugin

```
/plugin marketplace add espinajc2004-max/mascot-skills
/plugin install mascot-skills@mascot-skills
```

### Codex, as a plugin

```bash
codex plugin marketplace add espinajc2004-max/mascot-skills
codex plugin add mascot-skills@mascot-skills
```

### The Claude app and ChatGPT

Download the three files: [mascot-maker.zip](https://github.com/espinajc2004-max/mascot-skills/releases/latest/download/mascot-maker.zip), [mascot-motion.zip](https://github.com/espinajc2004-max/mascot-skills/releases/latest/download/mascot-motion.zip) and [mascot-ads.zip](https://github.com/espinajc2004-max/mascot-skills/releases/latest/download/mascot-ads.zip). Then upload them one by one:

- **Claude**: open [claude.ai/plugins](https://claude.ai/plugins), choose Add, then Upload plugin. Code execution has to be on. [Help from Anthropic](https://support.claude.com/en/articles/12512180-use-skills-in-claude)
- **ChatGPT**: open Skills, choose Create, then Upload from your computer. This is for Business, Enterprise, Healthcare and Edu plans. [Help from OpenAI](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)

### By hand

Copy the folders from [`skills/`](skills) to where your agent looks for them:

| Agent | In one project | In all of them |
| --- | --- | --- |
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| Codex, Cursor, Gemini CLI, GitHub Copilot, Windsurf, OpenCode and most others | `.agents/skills/` | `~/.agents/skills/` |

## Use it

Just ask. The agent picks the right skill by itself.

- "Make three mascots for my laundry app and show them side by side. The app is mint green."
- "I like the second one. Give it a yellow raincoat, and an app icon."
- "Put it on the login page. It looks away while somebody types a password."
- "Make a 404 picture where it holds a sign."
- "We launch on Friday. Make a feed post, a story and a web banner with it."

It makes new characters only. Ask for one that belongs to somebody else and you get an original instead.

## Light by default

Keeping it light is part of the skills, not something you do afterwards.

| What | How light |
| --- | --- |
| A mascot that moves on a page | 105 to 130 KB in all, with its still picture |
| The script for all of them | 20 KB, 8 KB after compression, no library |
| Layout shift when it comes in | 0 |
| Off screen or in a hidden tab | nothing runs |
| For people who want less motion or save data | one still picture and nothing else |
| Every exported picture | gets a budget in KB, and the script says so when it does not fit |
| A draft render | about 15 seconds on two processor cores, no graphics card |
| A final render, 1600 px | 4 to 6 minutes on the same two cores |

The details are in the notes on [rendering and pictures](skills/mascot-maker/references/performance.md) and on [motion](skills/mascot-motion/references/performance.md).

## What it needs

- An agent that can run Python and commands.
- Blender, without its window. The agent can fetch it as a Python module (400 MB to download and 1 GB on disk, in one folder of your project, and it tells you first), or it uses Blender 4.2 or later if you have it. An app that keeps its agent offline cannot fetch it. There the agent can still write the recipe, and you render it on your own computer.
- For ads and films: Chrome or Edge, or Playwright, and ffmpeg for MP4.

Tested on Linux with Blender 4.2 and 5.3. Blender's Python module also exists for Windows and macOS.

## License

[MIT](LICENSE), for the skills, the recipes, and the pictures of Presa, Itik and Tugtog. Use them, change them, and sell what you make with them.

JC and the small mascots of [jcportfolio.dev](https://www.jcportfolio.dev/) are the face of that site. Their pictures in [`examples/jcportfolio`](examples/jcportfolio) are only here to look at, and are not part of the license.

Made by [Jc Espina](https://www.jcportfolio.dev/).
