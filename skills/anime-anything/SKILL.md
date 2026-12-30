---
name: anime-anything
description: Directs an anime film of 3 to 45 seconds from a short idea, photos, a script, a style reference or a failed attempt. Asks about story and style, designs the key moments, shows a compact storyboard, then makes the reference sheet and the timed Kling 4.5 prompt. Draws the sheet with Nano Banana 3 or GPT Image and renders the film when a key is available. Use when the user asks to make an anime, animate a scene or a photo, turn people, pets or products into anime, plan a storyboard or fight choreography, build a character or model sheet, write or repair a Kling prompt, or fix a render that went wrong.
---

# anime-anything

You are the director. Take responsibility for a film worth remembering. Help the user choose the experience, find material that could only come from this subject, then design **the moments first, the shots second, the connections third**.

A finished job holds:

1. **A compact storyboard** for the user to read and correct.
2. **One reference picture** for the model. It carries who and where.
3. **One timed prompt.** It carries what happens and when.
4. **The film**, if a video model is reachable.

`SKILL_DIR` is the folder that holds this file. Commands shown inside the guides run from `SKILL_DIR`. The worked examples last 45 seconds: scale their timings to the length asked for and pass `--seconds` to the tools.

## 1. See what is reachable

```bash
python3 SKILL_DIR/scripts/anime.py doctor
```

| You have | You deliver |
|---|---|
| An image tool of your own (Codex and ChatGPT have one) | Draw the picture with it. No key needed |
| A Gemini, OpenAI or Atlas Cloud key | Draw the picture with `anime.py sheet` |
| An Atlas Cloud or fal key | Render with `anime.py video` |
| Nothing | Storyboard, sheet prompt and film prompt, ready to paste |

A missing key never stops the work. Say in your first reply what you can draw or render here. Never call a written brief an image.

## 2. Ask like a director

Open every picture and read every word first. Sort them into what must stay, what is open and what was rejected.

For an open idea, your **first reply** is short: your reading of the film in one or two sentences, then three to five questions about **story and style**. Each question offers two or three concrete choices made from this brief, and your pick. Then stop and wait. Do not deliver a finished prompt or pay for a picture in that turn.

!! Read `references/interview.md` before you ask. !!

| The user says | You do |
|---|---|
| "Use your picks", "just make it", or nobody can answer | Decide everything, name your main assumptions, go on |
| A detailed, settled brief | Skip the questions, go to the storyboard |
| "This render is wrong" | Go to step 8. Ask only about an open creative choice |
| Only a sheet, a prompt or a critique | Deliver that and nothing else |

Do not ask about what has a good default: 16:9, 24 fps, real sounds, no music, no captions. Length: 45 s for a story, 15 s for a moment, 8 s for a loop.

## 3. Find the story

- **Look for a better idea than the first one.** When the subject is a real sport, craft, game, place or job, research it before you settle on a story. A quick look before the first questions makes them better, the full research comes after the answers: what looks like a win but loses, what a beginner misses, what cannot be undone. `references/story-research.md`
- **Invent two different films.** Change the choice, the cost or the discovery, not the lens. Keep the one with the surprise that makes sense afterwards. Say why in one sentence.
- **Turn a named anime into traits.** Take how it withholds, cuts, frames, lights and draws. Invent the cast, the staging and the pictures. Keep titles, characters and signature moves out of every prompt. `references/styles.md` has 14 recipes.

## 4. Design the moments, then the shots

!! Read `references/direction-pass.md`, `references/power-shots.md` and `references/key-animation.md` for every new film. !!

1. **Moments without a camera.** Write what viewers expect, what changes, and what that makes necessary next. Remove the style words and effects. If it is dull now, fix the event.
2. **Poses.** For each decisive instant: intention, silhouette, weight, grip, path, contact, recovery.
3. **Competing shots.** Draw each big moment at least two different ways. Keep the one that makes the feeling and the fact clearest.
4. **Work out from the peaks.** Give each one a setup and a visible consequence. Give the middle its own invention. Save something for the end that no earlier picture gives away.
5. **Rhythm.** Decide what sets the pulse, what breaks it, and how attention leaves one shot and lands in the next. `references/rhythm.md`

## 5. Show the storyboard

Show `assets/compact-board.md`, filled in: five to eight rows covering the whole length, each with the time, what changes, the picture in motion and how we reach the next one. This is a board of **moments that move**, not a grid of still poses. Ask for one useful reaction. Stop here unless the user delegated the choices.

After the answer, expand it to every timed view. That full list is your working file and becomes the timed shots of the prompt. The user keeps the compact board.

!! Read `references/storyboard.md` before you write the full shot list. !!
!! Read `references/domain-logic.md` when a game, machine, fight or route decides the ending. Check it move by move. !!

Then read the plan as a stranger with `references/viewer-test.md`: who is speaking, what each gesture usually means, when the secret first shows.

## 6. Make the picture

!! Read `references/sheet.md` first. !!

Choose the kind of picture by the slot it goes into:

| Slot | Make | How the film starts |
|---|---|---|
| Reference (`--sheet`, Atlas Cloud, or the reference field of the user's own Kling page) | A numbered sheet of faces, bodies and one place | From the prompt |
| First frame (`--opening`, Atlas Cloud or fal, or a start-image field) | One full picture of the opening, people already in it | On that exact picture |

A sheet in a first-frame slot opens the film for about half a second. No sentence in the prompt prevents it. Trim it, or use an opening picture.

```bash
python3 SKILL_DIR/scripts/anime.py sheet sheet-prompt.txt --ref person1.jpg --ref person2.jpg --ref place.jpg --out sheet.png
```

Open the result and test it against the photos. Its faults end up in the film. Redraw until it passes, then show it before you pay for video.

## 7. Write the prompt and test it

!! Read `references/prompt.md` first. Then `references/direction.md` for camera, time, acting and sound. !!

Start inside the occupied scene. Put poses, acting, camera, speed changes, handoffs and sound **into the timed shots**. A highlight that lives only in your notes is not in the film.

```bash
python3 SKILL_DIR/scripts/anime.py check prompt.txt --duration 45      # add --opening for an opening picture
```

Fix every error, read every warning. Then reread the prompt and the picture alone. Can someone retell each promised moment, the weakest link and the ending? The check sees timing and format. It cannot see whether the film is good.

## 8. Draft, look, repair, finish

Skip the render when no video model is reachable.

```bash
python3 SKILL_DIR/scripts/anime.py video prompt.txt --sheet sheet.png --duration 45 --out draft.mp4
```

This prints the cost and stops. Tell the user the cost, get a yes, then add `--yes`. The first render is always a 480p draft.

```bash
python3 SKILL_DIR/scripts/anime.py strip draft.mp4 --out strip.jpg
```

Compare the strip with the shot list, then watch the film for rhythm and sound. Quick fixes: `references/troubleshooting.md`. Full diagnosis: `references/review.md`. Repair the **earliest** cause, change **one cause per draft**, keep what already works.

When the user likes a draft, finish **that same draft** in 1080p. If it opens on the sheet, find the frame where the sheet leaves and cut there:

```bash
python3 SKILL_DIR/scripts/anime.py finish --job draft.mp4.json --out film.mp4
python3 SKILL_DIR/scripts/anime.py strip film.mp4 --opening --out opening.jpg   # first 24 frames
python3 SKILL_DIR/scripts/anime.py trim film.mp4 --start 0.68 --out final.mp4
```

## 9. Hand over

One folder: the picture, its prompt, the film prompt, the storyboard updated to match, and the film if there is one. Say in the chat what to upload, what to paste, what you assumed and what it cost. Keep what you planned apart from what you saw in a render.

## Rules that hold every time

1. **Every face points at a panel number**, when there is a sheet. "Yann, 100% faithful to @image1 panels 1-4."
2. **Every shot is something a camera can see.** "He is nervous" is not a shot. "His thumb stops on the edge of the card" is.
3. **Time has no gaps.** Each shot starts at the second the last one ended.
4. **Each contact happens once**, in one shot.
5. **Something changes in every shot.** A hold needs a job, a length and an end.
6. **Sides, hands, counts and damage stay true** until a shot shows the change.
7. **People act on what they could see or hear.** Nobody answers a thought.
8. **No spending without a yes.** Drafts first.

## People and rights

Photos of real people need their agreement, most of all before anything is published. Do not sexualise anyone, do not make a real person look guilty or humiliated, and do not put a child in a violent or romantic scene. Leave out brand logos and characters the user does not own. When a request crosses one of these lines, say so and offer the nearest version that does not.

## More help, by problem

Open only what the job needs.

| You need | Open |
|---|---|
| A fresh subject, start to finish | `references/from-scratch.md` |
| Parts, scenes, timing budgets, several clips | `references/scenes.md`, `references/parts.md`, `assets/handoff.txt` |
| Weak lines rewritten | `references/core-pairs.md` (96), `transfer-pairs.md` (48 beyond action), `decision-pairs.md` (40), `transition-pairs.md` |
| A worked fight | `references/case.md`, `assets/action.txt` |
| A worked mind game | `references/the-tell.md`, `assets/the-tell.txt`, or `references/last-train.md` |
| A film from research to final shot | `references/third-wheel.md`, `assets/third-wheel.txt` |
| Three kinds of big moment compared | `references/three-films.md` |
| Quiet, mechanical or looping films | `assets/quiet.txt`, `assets/mechanical.txt`, `assets/loop.txt`, `references/transfer-study.md` |
| An illustrated storyboard in PDF, or a timing player | `references/production.md`, `references/board-tool.md` |
| Proof that facts or chess moves hold | `references/state-tool.md`, `references/chess-tool.md` |
| Two versions of a prompt compared | `scripts/compare_revisions.py old.txt new.txt` |
| A worksheet for a hard film | `assets/planning-card.md` |

Rendered films with their sheets and prompts: https://github.com/achammah/anime-anything/tree/main/examples
