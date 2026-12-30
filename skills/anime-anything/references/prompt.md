# The film prompt

Kling 4.5 reads up to 52,000 characters. Two rendered examples used 14,300 and 24,400 for 45 seconds. Aim for **300 to 550 characters for each second** of film. Shorter leaves choices to chance. Longer starts to contradict itself.

## Block order

1. **Opening image.** What fills the screen on frame one, in one or two sentences. It starts inside the place, full frame.
2. **Title, length, frame rate, shape.** `THE TELL / 45 seconds / 24 fps / 16:9`
3. **The film in a few lines.** Want, tell, turn, ending. State the plan of the cuts: where the camera never cuts, where it speeds up.
4. **Style and camera.** From [styles](styles.md), then made specific to this film.
5. **Cast and panel map.** One paragraph per person: panel numbers, screen side, five fixed features, the outfit, and how they **move**. "He changes his mind with his whole body."
6. **Place.** Panel number, landmarks, where things stand relative to each other, what lies beyond the exits.
7. **Rules of the world.** Counts, positions, real logic. Skip if there are none.
8. **Light and colour through time.** One line per stretch: `01-09 tobacco gold. 10-13 cold dawn.`
9. **Sound.** What is heard, what is not, who speaks and how the voice feels.
10. **Timed shots.** Most of the prompt.
11. **Negative.** Short. Only faults this film is likely to have. Check that it does not forbid something a shot asks for.

[The master template](../assets/master.txt) holds these blocks ready to fill in.

Name the sheet `@image1` everywhere. The script rewrites it to `@image_1` for Atlas Cloud and fal. A user who pastes by hand uses the name their page shows for the uploaded picture.

## The grammar of a shot

```
05 (4.25-6.25 | The offer) One extreme worm's-eye view between squares. The black
queen on b3 towers above the lens. Hassan's fingers blot out a window, pinch the
queen and lift. Its dark base wipes to the overhead angle.
```

- **Number, start, end.** Start equals the end of the shot before. The last end equals the length.
- **After the bar**: the camera, or a two-word name for the beat.
- **First sentence**: where the lens is.
- **Middle**: one action, by one named person, with one named hand. For a hit or a catch, say where it lands, that it happens once, and where the hand goes next.
- **Last sentence**: what carries us into the next shot.

One shot holds **one new piece of information**. Two events need two shots, or a camera that travels from one to the other.

## How many shots

| Feeling | Average shot | 15 s | 45 s |
|---|---|---|---|
| Quiet, tender | 3 to 5 s | 3-5 | 9-15 |
| Action in long takes | about 2 s | 7-8 | 20-25 |
| Psychological, fast cutting | about 1 s | 12-15 | 40-45 |

Vary inside the average. Three quick shots make the slow one land. Give frame-precise times (`31.75-32.125`) only where a cut must hit a sound. Every time falls on a frame: at 24 fps, use steps of 0.125 s or whole frames.

A sheet used as the first frame eats about half a second. Start the first shot with movement that can lose its beginning.

**The other format.** Some users prefer time first: `12.0-13.5s (The Slack) Low along the rail. ...` The check reads it too. Use one format per prompt. See [named timed beats](storyboard.md#named-timed-beats).

## Words that work

- **Verbs with a body.** Bites, folds, peels, skids, snaps. Not "moves", "goes", "is seen".
- **Something to measure by.** "Three windows pass between the glove and his nose." The model can draw that. It cannot draw "very close".
- **The visible sign of a feeling.** "The little pulse under his eye stops."
- **Both faces named again** in the hardest shots: "Both faces MUST be 100% faithful to @image1."
- **Emphasis is rare.** One MUST in ten shots is heard. Ten are not.

## Speech

Write who, the exact words in quotes, and the state of the lips. "Yann thinks, 'Move it.' Lips still." Count about two and a half words per second. Let a line run over a cut. Put the most important word on the cut.

## Other models

The method is built for Kling 4.5. Another model works if it takes a reference image and timed text. Check its length and character limits first. For a short limit keep, in this order: opening image, cast with panel numbers, one sentence per shot with its times, one line of style, one line of sound.
