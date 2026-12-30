# The Fourth Rider

A worked example for a fresh subject. Use the process. Give the next film its own rhythm and form.

## Start with a question

Brief — “Four women on bikes. Give me a 45-second film about sacrifice.”

Ask if the sacrifice should be a defeat or a small success the crowd could miss. Offer the rush of a road race against the geometry of a track. Would the viewer prefer a documentary close to the riders or moving brushwork with an almost musical pattern of wheels? Recommend a track, a success and brushwork. In this example the user chooses the track, brushwork, no commentary and a finish a first-time fan can feel.

## Research possibilities

Who is allowed to be last and still decide the result? A sprint lead-out offers the emotional sight of a helper peeling away as the winner goes by. In team pursuit, the **third** rider sets the team's time. With four in line, the rider initially bringing up the rear can become the one we most need to see. This changes whose wheel the camera should follow. Choose a qualifying ride against the clock and let the fourth rider's effort tell the story without staging a second team.

See [UCI Track Regulations, July 2026 edition, team pursuit articles 3.2.077–3.2.083 and 3.2.090](https://assets.ctfassets.net/761l7gh5x5an/7IE4WjTvQLqeRF5aniDP34/8a65a0feb153c6525e98fca04d1c9aa6/PART_3_E_-_As_of_01.07.2026.pdf#page=20) and [Cycling Southland's race guide](https://www.cyclingsouth.org.nz/pages/track-cycling-races/). Check the edition and event for a new job. These sources establish the discipline and rule. The captain's sacrifice, our point of attention and the three editorial knocks are inventions. Do not imply the timing system in a real velodrome makes these sounds.

## Pitch the key images

**The captain seems to be our hero. We nearly follow her out of the story.** A black brushstroke with a red tip splits in two. Halfway through the film we discover which end we should have been watching. Make the third crossing sound like the resolution of a chord.

| Time | Picture | Handoff |
|---|---|---|
| 0–5.5 | One red helmet pulls three black ones. Four wheels cross. Only the first three get a knock. A high overtone on three. | Chase the silent fourth rider. |
| 5.5–17 | Between her forearms the disk she shelters behind shrinks. She fights back into its slipstream. | The track roof wipes us to the last lap. |
| 17–28 | Directly overhead, red peels up the bank. We follow her long enough for the other three to nearly escape. | Her glance leads us down the track. |
| 28–35 | A lateral move separates three helmets. The gap opens ahead of the same struggling rider. Now she is third. | A glint up her fork takes us ahead to the line. |
| 35–39 | Two wheels cross. Keep looking at the apparently empty stripe. The third shadow arrives before the wheel. The missing high ring sounds only as it crosses. | Carry it to the captain above. |
| 39–45 | The original leader goes through fourth. Her shoulders finally drop. | One high view of the curve. Red has given away her place. |

Ask whether to stay with the third rider or give the last breath back to the captain. A changed answer alters the last view and whose body we need to see close. This example keeps the captain.

## Solve the hard drawings

- **20 seconds.** A close view of pain would make this an endurance film. Overhead, the split of one line into two shows a decision and its cost together. Let the lens follow the wrong rider briefly. Preserve all four and the clear lane below red.
- **37 seconds.** Following the apparent winner would take us away from the important event. Return to the exact earlier line view. Tighten only after the second wheel so the gap fits the composition. Let the shadow move through the empty stripe. Preserve movement under slow motion.
- **Check the order.** Captain, two helpers, struggling rider. After the split the two helpers keep their order, the struggling rider is third and the captain follows on the high side. Two passages of the same line separated by an explicit time cut. No fifth rider, additional bell, result board or second crossing for the winner.

## Design one image and compile

For a design-reference slot give the upper half to the four riders just before the first crossing on the wooden home straight, all in single file. Give one lower tile to the captain's single red band and tuck, the other to the black rider's forearms and the rear disk ahead. Repeat the same kit, handlebars and direction. In a first-frame slot use the opening track composition by itself. Protect the later separation. This example supplies a design brief and timed text. Generate and inspect the actual image when producing a film.

Open the [full prompt](../assets/third-wheel.txt) and the [six-moment map](../assets/third-wheel.json). Run from the package root with Python 3.9 or later.

```sh
python3 -B scripts/check_timeline.py assets/third-wheel.txt --refs @image1
python3 -B scripts/moment_board.py assets/third-wheel.json assets/third-wheel.txt
```

Append `--out path/to/new-board.md` to the second command to save a new file in a writable project folder. Use a fresh filename. To adapt it, write a new JSON with a title, direction, pulse and moments. Each moment covers an inclusive range of timed view numbers. Set key to the view with the decisive drawing. Set evidence to a short exact, distinctive phrase in that view. Write the image and join in ordinary language. Keep each timed direction on its heading line. For this exporter use one continuous master and pass its length with `--seconds` if it is not 45. Supply another integer frame rate with `--fps` if needed.

The tool refuses gaps, overlap, an out-of-range key and evidence missing from the assigned view. The output draws times from the checked prompt. Manually compare the picture, story, action and underlying logic with the pitch. A phrase match cannot do that work.
