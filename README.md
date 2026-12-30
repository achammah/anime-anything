<p align="center">
  <img src="assets/banner.webp" width="100%" alt="anime-anything: three manga panels from two films, then two boxing gloves collide across the full width">
</p>

<h3 align="center">A skill for Claude and Codex that directs an anime from your photos.</h3>

<p align="center">
  <a href="#see-it">See it</a> ·
  <a href="#install">Install</a> ·
  <a href="#use-it">Use it</a> ·
  <a href="#why-it-works">Why it works</a> ·
  <a href="#what-you-need">What you need</a>
</p>

Say who, where and what happens. The skill makes the two files a video model needs:

- **A reference sheet.** One image of numbered panels that keeps every face the same through the whole film.
- **A timed prompt.** Every shot, to the fraction of a second, written for Kling 4.5.

Give it a key and it renders the film too.

## See it

### The Tell

> Can you animate a scene between these two guys where they play chess like Death Note? First one is Yann, second is Hassan. Hassan wins in the end. Scene takes place here.

*Attached: a photo of each player and one of the room.*

<table>
  <tr>
    <td width="50%"><img src="examples/the-tell/sheet.jpg" alt="Nine numbered panels: two chess players from several angles and an empty meeting room at night"></td>
    <td width="50%"><a href="https://achammah.github.io/anime-anything/examples/the-tell/film.mp4"><img src="examples/the-tell/preview.webp" alt="Moments from The Tell: an eye, white glasses, a split screen as the rook lands"></a></td>
  </tr>
  <tr>
    <td><b>The sheet.</b> Panels 1-4 are Yann, 5-8 are Hassan, 9 is the room. Panel 8 is the smile the film pays off on.</td>
    <td><b>The film.</b> 45 cuts in 45 seconds, on a real checkmate.<br><a href="https://achammah.github.io/anime-anything/examples/the-tell/film.mp4">Watch with sound</a> · <a href="examples/the-tell/prompt.txt">Read the prompt</a></td>
  </tr>
</table>

### Dead Center

<table>
  <tr>
    <td width="50%"><img src="examples/dead-center/sheet.jpg" alt="Nine numbered panels: two boxers from several angles and a boxing arena"></td>
    <td width="50%"><a href="https://achammah.github.io/anime-anything/examples/dead-center/film.mp4"><img src="examples/dead-center/preview.webp" alt="Moments from Dead Center: a duck under a glove, a fight on the stairs, two fists colliding"></a></td>
  </tr>
  <tr>
    <td><b>The sheet.</b> The small faces are blank. The prompt tells the model to draw them from the large portraits.</td>
    <td><b>The film.</b> One fight through six places. The first 16.5 seconds are written as one camera move.<br><a href="https://achammah.github.io/anime-anything/examples/dead-center/film.mp4">Watch with sound</a> · <a href="examples/dead-center/prompt.txt">Read the prompt</a></td>
  </tr>
</table>

### Last Bus

No photos and no people this time. A robot, a wet cat and one umbrella.

<img src="examples/last-bus/sheet.jpg" alt="Eight numbered panels: a small red robot, a thin grey cat and a country bus stop in the rain">

[The sheet prompt](examples/last-bus/sheet-prompt.txt) · [The 15-second film prompt](examples/last-bus/prompt.txt), ready to render.

## Install

**Claude Code**

```
/plugin marketplace add achammah/anime-anything
/plugin install anime-anything@anime-anything
```

**Codex**

```bash
git clone https://github.com/achammah/anime-anything
./anime-anything/install.sh codex
```

**Any other agent that reads skills:** `./install.sh <its skills folder>`

## Use it

Attach your pictures and ask.

```
Make an anime of my dog stealing a croissant from this café. 15 seconds, 90s style.
```

```
These are my two co-founders. Animate them arguing over the last slot in this parking lot,
like a samurai duel. Nobody wins.
```

```
No photos. A lighthouse keeper hears a voice on a dead radio. Horror, 30 seconds.
Give me the sheet and the prompt, I will render it myself.
```

It works for people, pets, creatures, robots and products, from 3 to 45 seconds, wide or vertical. Fourteen style recipes are included, from psychological thriller to food.

## Why it works

| Problem with AI anime | What the skill does |
|---|---|
| Faces change between shots | Draws each face large, several times, on one sheet. Every shot points at a panel number |
| It looks like a slideshow | Every shot has a verb and something that changes until its last frame |
| Nothing is at stake | Finds one small gesture that comes back and changes meaning before it writes any shot |
| The logic breaks | Keeps a list of facts: sides, hands, counts, what is broken. The chess is legal, move by move |
| You pay for broken prompts | A free check finds gaps, overlaps and missing parts before anything is sent |
| Each try is expensive | Drafts in 480p, then finishes the draft you like in 1080p |
| The film opens on the sheet | Finds the frame where the sheet leaves and cuts there |

## What you need

Any one of these is enough to start. The skill checks what you have and does the most it can.

| You have | You get |
|---|---|
| Nothing | Both prompts, ready to paste into Gemini or ChatGPT, then Kling 4.5 |
| An agent that draws images | The prompts and the sheet |
| `GEMINI_API_KEY` or `OPENAI_API_KEY` | The sheet, with Nano Banana 3 or GPT Image |
| `ATLASCLOUD_API_KEY` | The sheet and the film |
| `FAL_KEY` | The film, from a single sheet |

You also need Python 3.9. `ffmpeg` is needed to cut the finished film. There is nothing else to install.

**Cost of a 45-second film**, at the list prices of 30 December 2026: a draft is about $3 on fal and $3.90 on Atlas Cloud. The 1080p finish is about $11 on fal and $14.40 on Atlas Cloud. The script prints the price and waits for your yes.

## The script on its own

```bash
cd skills/anime-anything/scripts
python3 anime.py doctor                              # what is ready
python3 anime.py check prompt.txt --duration 45      # free
python3 anime.py sheet sheet-prompt.txt --ref me.jpg --out sheet.png
python3 anime.py video prompt.txt --sheet sheet.png --duration 45 --out draft.mp4 --yes
python3 anime.py finish --job draft.mp4.json --out film.mp4 --yes
python3 anime.py trim film.mp4 --start 0.68 --out final.mp4
```

## What's inside

| File | What it holds |
|---|---|
| [`SKILL.md`](skills/anime-anything/SKILL.md) | The eight steps, from the brief to the finished film |
| [`reference-sheet.md`](skills/anime-anything/references/reference-sheet.md) | Panel layouts, the sheet prompt and the test it must pass |
| [`prompt.md`](skills/anime-anything/references/prompt.md) | The order of the film prompt and the grammar of a shot |
| [`direction.md`](skills/anime-anything/references/direction.md) | Camera, speed, impact, cuts and endings |
| [`styles.md`](skills/anime-anything/references/styles.md) | Fourteen style recipes, and how to turn a named anime into traits |
| [`continuity.md`](skills/anime-anything/references/continuity.md) | How to keep facts true through every cut |
| [`troubleshooting.md`](skills/anime-anything/references/troubleshooting.md) | What you see, why, and what to change |

## People in your pictures

Ask people before you animate them, and again before you publish. The people in these examples appear as drawings; their photos are not in this repository.

## Contributing

The most useful contribution is a finished example: the sheet, the prompt and what you had to change. New style recipes and fixes for the troubleshooting table are welcome too. Run `python3 -m unittest discover tests` first. It needs no key and costs nothing.

MIT licence.
