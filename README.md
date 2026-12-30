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

Say who, where and what happens. The skill works like a director:

1. **It asks** three to five questions about your story and style, each with a suggestion.
2. **It shows a storyboard** of the moments that matter, in motion, and takes your notes.
3. **It makes a reference sheet.** One image of numbered panels that keeps every face the same.
4. **It writes a timed prompt.** Every shot, to the fraction of a second, for Kling 4.5.

Give it a key and it renders the film too. In a hurry? Say "use your picks" and it decides everything.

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
| Nothing is at stake | Designs the moments before the shots: what we expect, what changes, what it costs |
| The big shots are cool, the middle is dull | Gives the quietest stretch its own idea, and plans how each shot hands over to the next |
| It is the first idea anyone would have | Researches the real sport, game or craft, then compares two different films |
| The logic breaks | Keeps a list of facts: sides, hands, counts, what is broken. The chess is legal, move by move |
| You pay for broken prompts | A free check finds gaps, overlaps and missing parts before anything is sent |
| Each try is expensive | Drafts in 480p, then finishes the draft you like in 1080p |
| The film opens on the sheet | Finds the frame where the sheet leaves and cuts there, or starts from a single opening picture |

## What you need

Any one of these is enough to start. The skill checks what you have and does the most it can.

| You have | You get |
|---|---|
| Nothing | Both prompts, ready to paste into Gemini or ChatGPT, then Kling 4.5 |
| An agent that draws images | The prompts and the sheet |
| `GEMINI_API_KEY` or `OPENAI_API_KEY` | The sheet, with Nano Banana 3 or GPT Image |
| `ATLASCLOUD_API_KEY` | The sheet and the film |
| `FAL_KEY` | The film, from a single sheet |

You also need Python 3.9. `ffmpeg` is needed to cut the finished film. Two extras are optional: `reportlab` for the PDF storyboard (with Python 3.10 or newer) and `numpy` for one example.

**Cost of a 45-second film**, at the list prices of 30 December 2026: a draft is about $3 on fal and $3.90 on Atlas Cloud. The 1080p finish is about $11 on fal and $14.40 on Atlas Cloud. The script prints the price and waits for your yes.

## The script on its own

```bash
cd skills/anime-anything/scripts
python3 anime.py doctor                              # what is ready
python3 anime.py check prompt.txt --duration 45      # free
python3 anime.py sheet sheet-prompt.txt --ref me.jpg --out sheet.png
python3 anime.py video prompt.txt --sheet sheet.png --duration 45 --out draft.mp4 --yes
python3 anime.py video prompt.txt --opening first-frame.png --duration 45 --out draft.mp4 --yes   # no sheet
python3 anime.py finish --job draft.mp4.json --out film.mp4 --yes
python3 anime.py trim film.mp4 --start 0.68 --out final.mp4
```

## What's inside

Everything lives in [`skills/anime-anything`](skills/anime-anything). The agent opens only what a film needs.

| Part | What it holds |
|---|---|
| [`SKILL.md`](skills/anime-anything/SKILL.md) | The nine steps, from the first question to the finished film |
| **Story** | [Interview](skills/anime-anything/references/interview.md) · [story research](skills/anime-anything/references/story-research.md) · [direction pass](skills/anime-anything/references/direction-pass.md) · [the test of a stranger's eye](skills/anime-anything/references/viewer-test.md) |
| **Moments and shots** | [Power shots](skills/anime-anything/references/power-shots.md) · [key animation](skills/anime-anything/references/key-animation.md) · [storyboard](skills/anime-anything/references/storyboard.md) · [rhythm and transitions](skills/anime-anything/references/rhythm.md) · [camera, time, acting, sound](skills/anime-anything/references/direction.md) |
| **Picture and prompt** | [Reference sheet](skills/anime-anything/references/sheet.md) · [film prompt](skills/anime-anything/references/prompt.md) · [14 style recipes](skills/anime-anything/references/styles.md) |
| **Logic and repair** | [Rules and facts](skills/anime-anything/references/domain-logic.md) · [quick fixes](skills/anime-anything/references/troubleshooting.md) · [full review](skills/anime-anything/references/review.md) |
| **Weak line, strong line** | [96 for action](skills/anime-anything/references/core-pairs.md) · [48 beyond action](skills/anime-anything/references/transfer-pairs.md) · [40 storyboard decisions](skills/anime-anything/references/decision-pairs.md) · [transitions](skills/anime-anything/references/transition-pairs.md) |
| **Worked films** | [A fight](skills/anime-anything/references/case.md) · [a chess duel](skills/anime-anything/references/the-tell.md) · [a cycling race](skills/anime-anything/references/third-wheel.md) · [a game on a train](skills/anime-anything/references/last-train.md) · [a snail comedy in three clips](skills/anime-anything/references/parts.md) |
| **Tools** | Prompt check, timing player, illustrated PDF storyboard, fact log, chess board, prompt comparison |

## People in your pictures

Ask people before you animate them, and again before you publish. The people in these examples appear as drawings; their photos are not in this repository.

## Contributing

The most useful contribution is a finished example: the sheet, the prompt and what you had to change. New style recipes and fixes for the troubleshooting table are welcome too. Run `python3 -m unittest discover tests` first. It needs no key and costs nothing.

MIT licence.
