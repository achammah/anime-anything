# Check a board and play the cuts

Use a spreadsheet, plain text or this optional Python 3.9+ tool. The current directory in the examples is the skill folder. Write your own board and exports in the project workspace. Pass absolute paths when running from elsewhere.

## One row per timed view

Use this exact UTF-8 CSV header. The two rows illustrate a handoff. Continue to the end of the film before checking. The tool expects 45 seconds. Pass `--seconds 15` for a 15-second film.

```csv
id,start,end,scene,mode,camera,action,change,carry,frame
01,0,1.75,Arrival,real,High wide,The last bus pulls away.,The child stands alone.,Left glove holds the ticket.,frames/01.png
02,1.75,2.50,Arrival,real,Push into the glove,"Wind peels the ticket up, exposing a name.",The ticket belongs to her sister.,Left thumb pins the corner.,
```

- Number views from 1. Start at zero and end at the film length. Each end is the next start. Use exact decimal seconds or fractions such as `13/24` for the board. The separate plain-text timeline checker expects decimal seconds. For a common decimal clock at 24 fps, multiples of 0.125 s equal three frames each.
- Give every view a scene, mode, camera, action, change and carry. Mode can be `real`, `thought`, `symbol`, `forecast`, `memory` or another defined convention. Change says what becomes visible or newly understood. Carry names the precise state the next view inherits. For the last row, state what remains at cut.
- Frame may be blank, including the final comma. Otherwise give a path relative to the CSV folder, inside that folder. Use a single local PNG, JPEG or WebP panel. Prepare small previews first. The export embeds the supplied files at original size, including any metadata. Use only material intended for the recipient.

## Run

```sh
python3 scripts/board.py assets/the-tell.csv --fps 24 --prompt assets/the-tell.txt
python3 scripts/board.py /path/to/board.csv --prompt /path/to/master.txt --html /path/to/review.html
```

Omit `--prompt` during planning. Add it when a timed master exists to compare view IDs, order and times. Use headings like `01 (0.00–1.75 | high wide) Action.` or `0–1.75s (The arrival) Action.` Choose one format per prompt. For time-first prompts the order supplies the IDs. Run [the timeline checker](../scripts/check_timeline.py) on the final text in either format.

For boards carrying the literal generation text, add `--strict-content` with `--prompt` to catch a changed or missing handoff even if times match. This compares the one-line action and, on numbered headings, the camera label. Leave it off when board text is intentionally abbreviated. The film exporter uses this check automatically. The default rate is 24. Use `--fps` for other positive whole rates. Choose a new HTML filename. The tool will leave an existing file untouched.

A structure error stops the export. A review cue asks about runs of four equal durations, three identical camera descriptions or two identical changes. Keep repetition when it has a purpose. A locked view can sustain a reveal. Different words can describe the same empty reaction.

Open the HTML locally. Play at normal speed, step through views, click a panel to cue it or print the contact sheet. Blank images become labeled text panels.

- **Loop join** starts the current view and repeats it with its successor. At the end it repeats the last two views. The range identifies the pair and join time. **Exit loop** returns to the full timeline. Scrubbing, stepping or choosing a card cancels the loop. A one-view board has no join.
- **Hide notes** shows the stage image alone on a fully illustrated board. Read the contact, transfer and result before restoring notes. For text drafts use the printed direction and rehearse the action separately.
- For a difficult handoff replay the pair, then run in context from one view earlier through the next response. A repeated pair can disguise a weak lead-in or aftermath.

This is a silent timing study. Browser refresh can skip very short inserts. The tool checks frame paths and image signatures only. Inspect the decoded panels yourself. Reconstruct the action from the pictures with captions hidden, then compare the depicted positions, counts and consequences against the approved state. Check domain rules separately. A clean timing report proves none of these.
