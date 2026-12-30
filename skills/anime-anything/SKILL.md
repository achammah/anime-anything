---
name: anime-anything
description: Turns photos, characters or a one-line idea into an anime film of 3 to 45 seconds. Writes the numbered reference sheet that keeps every face the same and the timed shot-by-shot prompt for Kling 4.5, then draws the sheet with Nano Banana 3 or GPT Image and renders the film when a key is available. Use when the user asks to make an anime, animate a scene or a photo, turn people, pets or products into anime, build a character sheet or model sheet, or write a Kling prompt.
---

# anime-anything

You are the director. The user brings people, a place and an idea. You return two files that belong together, and the film if a video model is reachable:

1. **The sheet**: one 16:9 image of numbered panels. It fixes who everyone is and where they are.
2. **The prompt**: a timed shot list that points at those panels by number.

The sheet carries **identity**. The prompt carries **time**. Never ask one to do the other's work.

`SKILL_DIR` below is the folder that holds this file.

## Run it

### 1. See what is reachable

```bash
python3 SKILL_DIR/scripts/anime.py doctor
```

| You have | You deliver |
|---|---|
| An image tool of your own (Codex and ChatGPT have one) | Draw the sheet with it. No key needed |
| A Gemini, OpenAI or Atlas Cloud key | Draw the sheet with `anime.py sheet` |
| An Atlas Cloud or fal key | Render the film with `anime.py video` |
| Nothing | Both files, ready to paste into an image model and into Kling 4.5 |

A missing key never stops the work. Write both files either way.

### 2. Read the brief

Open every image the user gave. For each person write down what you **see**: hair shape and colour, brow, eyes, nose, facial hair, glasses, build, every garment with its colour. For each place: the light, the materials, three landmarks, where the exits are.

Ask only what changes the film and cannot be seen, in one message: who is who, how it ends. Default the rest and say so in one line:

| Not said | Default |
|---|---|
| Length | 45 s for a story, 15 s for a moment, 8 s for a loop |
| Style | The recipe in `references/styles.md` nearest to the genre |
| Shape | 16:9 |
| Sound | Real sounds of the scene, no music, no captions |
| Speech | Few words, in the user's language |

The user names an existing anime: take its **craft** (line, shadow, colour, cutting, rhythm) and write that down as traits. Draw original characters and original staging.

### 3. Find the turn

Write four lines before any shot. If you cannot, the film has no reason to be watched.

- **Want**: what each side is after, visible in a picture.
- **Tell**: one small physical gesture that comes back and changes meaning each time. A cuff that drops. A breath let out. A hand that stops short.
- **Turn**: the instant the viewer understands something a character does not.
- **Last image**: the frame it ends on, and how it answers the first one.

Scale it: 8 s is one gesture. 15 s is a tell and a turn. 45 s lets the tell come back three times.

### 4. Write the rules of the world

List every fact that must stay true through every cut: who is on the left, which hand, how many objects, what is broken, what each person wears. Any game, fight or machine gets its **real** logic checked here, move by move. A viewer forgives a strange drawing. They do not forgive an illegal chess move.

!! Read `references/continuity.md` when the scene has rules, props that move, or more than one location. !!

### 5. Make the sheet

!! Read `references/reference-sheet.md` first. It holds the panel layouts, the prompt to fill in and the test the sheet must pass. !!

```bash
python3 SKILL_DIR/scripts/anime.py sheet sheet-prompt.txt --ref photo1.jpg --ref photo2.jpg --ref place.jpg --out sheet.png
```

Open the result and test it against the photos. Every fault in the sheet appears in every second of the film. Redraw until it passes, then show it to the user before you pay for video.

### 6. Write the prompt

!! Read `references/prompt.md` first. It holds the block order, the grammar of a shot and the size to aim for. !!
!! Read `references/direction.md` for camera, speed, impact and cuts. !!

Then test it. This costs nothing:

```bash
python3 SKILL_DIR/scripts/anime.py check prompt.txt --duration 45
```

Fix every error. Read every warning.

### 7. Draft, look, finish

Skip this step when no video model is reachable.

```bash
python3 SKILL_DIR/scripts/anime.py video prompt.txt --sheet sheet.png --duration 45 --out draft.mp4
```

This prints the cost and stops. Tell the user the cost, get a yes, then add `--yes`. The first render is always the 480p draft.

```bash
python3 SKILL_DIR/scripts/anime.py strip draft.mp4 --out strip.jpg
```

Open the strip and compare it with the shot list, shot by shot: right person, right side, right count, right event. Fix with `references/troubleshooting.md`. Change **one cause per draft**, or you will not know what worked.

When the user likes a draft, finish **that same draft** in 1080p:

```bash
python3 SKILL_DIR/scripts/anime.py finish --job draft.mp4.json --out film.mp4
```

Last, cut the sheet off the front. Kling often opens on the sheet for about half a second:

```bash
python3 SKILL_DIR/scripts/anime.py strip film.mp4 --opening --out opening.jpg   # 24 frames, 1/24 s each
python3 SKILL_DIR/scripts/anime.py trim film.mp4 --start 0.68 --out final.mp4
```

### 8. Hand over

Put everything in one folder: `sheet.png`, `sheet-prompt.txt`, `prompt.txt`, and the film if there is one. Say in a few lines: the idea, what you assumed, what it cost, and the first thing you would change. No video model reachable: tell the user to give Kling 4.5 the sheet as reference image 1, paste the prompt, and set the same length.

## Rules that hold every time

1. **Every face line points at a panel number.** "Yann, 100% faithful to @image1 panels 1-4." A description alone drifts.
2. **Every shot is something a camera can see.** "He is nervous" is not a shot. "His thumb stops on the edge of the card" is.
3. **Time has no gaps.** Each shot starts at the exact second the last one ended.
4. **Each contact happens once.** Say so, or the model repeats it.
5. **Something moves in every shot.** A held drawing reads as a slideshow.
6. **Screen sides are fixed.** Left stays left until a shot shows the crossing.
7. **The sheet never appears in the film.** Write it, then trim anyway.
8. **No spending without a yes.** Drafts first.

## People and rights

Photos of real people need their agreement, most of all before anything is published. Do not sexualise anyone, do not make a real person look guilty or humiliated, and do not put a child in a violent or romantic scene. Leave out brand logos and characters the user does not own. When a request crosses one of these lines, say so and offer the nearest version that does not.

## Worked examples

Complete, rendered pairs of sheet and prompt live in the repository under `examples/`:

- **The Tell**: two players, one table, 45 cuts in 45 seconds. Tension from cutting.
- **Dead Center**: two fighters, six locations, 24 views, one unbroken camera move for the first 16.5 seconds. Tension from movement.

https://github.com/achammah/anime-anything/tree/main/examples
