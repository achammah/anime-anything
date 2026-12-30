<p align="center">
  <img src="assets/banner.webp" width="100%" alt="anime-anything: three manga panels from two films, then two boxing gloves collide across the full width">
</p>

<h3 align="center">A skill for Claude and Codex that directs an anime from an idea and your photos.</h3>

<p align="center">
  <a href="#see-it">See it</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#install">Install</a> ·
  <a href="#use-it">Use it</a> ·
  <a href="#what-we-learned">What we learned</a> ·
  <a href="#what-you-need">What you need</a>
</p>

Most AI anime starts with a prompt. This starts with a story. The skill asks what your film is about, designs the moments worth watching, shows you a storyboard, and only then writes the two things Kling 4.5 needs: **a reference sheet** and **a timed prompt**. Give it a key and it renders the film too.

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

## How it works

| | Step | What you see |
|---|---|---|
| 1 | **It asks** | Three to five questions about story and style, each with a suggestion |
| 2 | **It finds the story** | It researches the real sport, game or craft, and compares two different films |
| 3 | **It designs the moments** | What we expect, what changes, what it costs. Camera and effects come after |
| 4 | **It shows a storyboard** | The key moments in motion, for you to correct |
| 5 | **It makes the sheet** | One picture with numbered panels. It keeps every face the same |
| 6 | **It writes the prompt** | Every shot, timed to the frame. A free check finds gaps before you pay |
| 7 | **It renders and repairs** | A cheap 480p draft, one fix at a time, then the 1080p finish |

In a hurry? Say "use your picks" and it decides everything.

### A storyboard it made

One message, no photos, no corrections:

> Two sisters play table tennis for the last dumpling. 15 seconds, 90s style. Use your picks.

| Time | What changes | What we see |
|---|---|---|
| 0-1.5 | **Two claims** | Two pairs of chopsticks clamp one steaming dumpling. Both let go. The clack becomes the first *tok* of the ball |
| 1.5-4.25 | **The rule** | The little sister braces her free hand on the table. "Hand," says the big one. Point lost |
| 4.25-7.25 | **Speed** | One side view, no cut. Serve, return, smash |
| 7.25-10.5 | **The lob** | The little one dives and scoops the ball very high. It hangs in the orange sky. Her sister looks at the ball, then at the dumpling |
| 10.5-11.5 | **The bite** | She leans in, mouth open. Her free hand lands on the table |
| 11.5-13.5 | **The word comes back** | From the floor, eyes level with the table: "Hand." The ball lands on her head |
| 13.5-15 | **Half each** | They split it. She starts to lean on the table, stops, and takes her half in mid-air |

[The full storyboard](examples/hand/storyboard.md) · [the sheet prompt](examples/hand/sheet-prompt.txt) · [the film prompt](examples/hand/prompt.txt). Not rendered yet.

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

## What we learned

These come from the films above and the drafts behind them. The skill applies them for you.

| Do | Don't |
|---|---|
| Write the last image first. Everything leads to it | Start with the prompt |
| Build on one small habit that changes meaning: a cuff that drops, a breath let out | String cool shots together |
| Give the dullest stretch its own idea | Spend everything on the ending |
| Draw each face large, at least twice, and call it by panel number | Pay for video while the sheet is wrong. Its faults end up in the film |
| Give each person one strong colour | Put your main characters in the picture of the place. You get doubles |
| Write what a camera can see: "his thumb stops on the edge of the card" | Write "he is nervous" |
| Give each shot one new thing, and something that changes until its last frame | Describe the same hit in two shots. It happens twice |
| Slow down the last inch before the hit | Slow down the whole punch |
| Give a pause a length, a job and an end | Leave a pose hanging. It looks like a slideshow |
| Check real rules, move by move, and say what stays broken | Let someone react to a thought they cannot hear |
| Draft in 480p, change one thing, then finish that draft | Change five things at once |

**Kling can open on your sheet.** All five films we checked frame by frame show it for about half a second, whatever the prompt says. The skill finds the frame where it leaves and cuts there, or starts from one opening picture instead.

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

The most useful contribution is a finished example: the sheet, the prompt and what you had to change. *Last Bus* and the dumpling film above are waiting for someone to render them. New style recipes and fixes for the troubleshooting table are welcome too. Run `python3 -m unittest discover tests` first. It needs no key and costs nothing.

MIT licence.
