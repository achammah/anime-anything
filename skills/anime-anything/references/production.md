# Make a complete shooting board from one film record

Use this expanded workflow for a requested storyboard, timing study or full production package. For ordinary films give a compact human review board alongside the image and prompt. Only the image and prompt are Kling inputs. A new assignment should stand on its own. Use a fresh project directory. Make the timing board, review document and generation text agree. The optional exporter below implements the layout. Use the same specification with other tools when necessary.

## What to deliver

1. **One usable visual reference when appropriate.** Keep it separate from the storyboard. Supply a literal occupied first frame for a starting-frame field, a well edited design reference for a design slot, or complete text descriptions if the task is text-only. Choose the subject count, angles and style for this film. Never introduce an image slot the user cannot fill.
2. **A complete illustrated shooting board.** Begin the first page with action. Give each scene a heading, the outcome and a brief description of how the pulse changes. Include the timing strip and all numbered views in order, then evidence and review pages. Keep the editing worksheet in the project unless requested.
3. **Clean generation text.** Use the actual image bindings. Include the opening image, identity and world rules, direction, time-ordered view prose and audio treatment. Do not copy shot captions verbatim when a movement requires fuller direction. Make the payoff visible.
4. **An offline timing study when useful.** Its duration, IDs, images and sequence must agree with the board. A preview of stills cannot verify continuous motion or sound. The editable plan can stay in the project unless requested. Keep the final response short and say exactly what to use.

Respond to the requested scope. An explicit standalone request for a full storyboard calls for illustration unless the user chooses another format. The routine preview and companion board are compact. A request for only a poster, only the prompt or a few corrected shots does not require the other files. Preserve any user-specified template and actual output language.

## The page design

- Use portrait review pages for a sequence of landscape shots. The included layout uses 800 × 1110 points and 30-point margins. A small project name, the view span, elapsed range and page number sit above the scene title. Under that, place a horizontal bar divided in proportion to each shot’s duration within the page. Put short IDs over sufficiently wide segments. Use color for different modes, and label them in text too.
- Place up to six 16:9 images per page in two columns and three rows. Keep scenes together. A long scene can occupy multiple pages and a short scene can use fewer, larger frames. For square or portrait media use fewer rows and preserve the original frame. Review ink, warm headings, cool labels and amber cues belong to the document only. The film takes its own palette.
- Below every frame include ID, in/out seconds, frame count, take, mode, image type, short title, one succinct directional sentence and any voice or sound cue. Keep text outside pictures. A change of attention in one unbroken take has a new view ID and the same take ID. A cut has a new take ID. Place the outgoing transition beside the image it starts from. The printed labels CUT, STAY and END indicate whether the next view starts a new shot, continues this take or concludes the film.
- Add a **proof page** with the most fragile relation in this film. Select two to four clear states when useful. Examples include an overhead route and elevation, object inventory before and after, score history, hand-to-tool contact, character sightlines, the clue and misinterpretation, light path or a loop seam. Relate each to its actual view ID. State the governing relationship and test the strongest alternative explanation. Use dedicated measured drawings for exact spatial relations. A proof may reference the relevant still when that image already proves the fact.
- Add a **review page**. For a new film, use proposed tests by time and name the observable outcome that would pass or fail. For a revision, include the evidence source, affected time, earliest fault, what changes and how to check the repair. State uncertainty about samples, narration, speed and audio. Never invent prior observations. A page may be omitted in a custom layout if the same checks already appear next to the relevant image.
- Extensive or multi-language dialogue belongs in a matching cue sheet if needed. Keep enough space for subtitles. Render all pages, inspect at actual size, check neighboring compositions as a contact sheet, then correct overflow, crop, lost art, duplicates, mislabeling, pacing and legibility.

## Illustrate the sequence

Start with the complete view list. Prepare a single source of design truth for the cast, place, material and props. When the tools support illustration, make real panels. Give each image a camera location, instant, foreground scale, focal relationship, physical state and entry/exit pose. Carry the approved design into every batch. Keep the media, light, scale and recognizable landmarks consistent across batches. For a repeated setup change the depicted state as time passes.

Draw frames separately when detail matters. If using a batch panel generator, request a clean sheet of equal film-aspect cells without letters, captions, controls, frames or gutters. Bind each to a known view ID. Inspect the returned count and actual cell boundaries. Isolate each full panel with permitted tools, or regenerate separately. Never let a cut edge import the neighboring image. Use an accurate geometric layer when the activity depends on exact positions. Declare an illustration, sketch or diagram truthfully. Mark every unknown. A duplicate panel can be intentional for a hold but needs a reason and a matching duration. Do not fill missing panels with repeated portraits or pictures from an unrelated example.

## Compile, if using Python

Run scripts from this package using absolute paths to a separate project workspace. Nothing needs to be written in the installed folder. Core checks use Python 3.9+. PDF output needs ReportLab and its image support. The timing study uses standard Python only. Importing user photos can expose embedded metadata in the preview. Use only material intended for the user.

1. Copy the contents of [the template](../assets/film-template.json) into a new project file. Write the new record yourself. The single row illustrates structure. Duplicate the required scene and shot objects, choose the actual pacing, replace all fields and set all global times. Use standard JSON, with no trailing commas. An [independent example](../assets/signal.json) shows a completed record for one particular film.
2. Use numeric ascending IDs starting at 1. Set `seconds` to the film length. Use decimal seconds from 0 to that length on frame boundaries, positive integer fps and a W:H aspect. With a 24 fps clock, increments of 0.125 s equal 3 frames. Frame counts govern. If an exact frame boundary requires a nonterminating decimal, use a frame-based timeline and export manually instead of approximating an exact edit.
3. Name takes with short labels. Each continuous run shares one take label. A label cannot resume after a cut. Mode is real, thought, symbol, forecast, memory or another short meaningful term. Write the visible performance in `action`. Add a short optional sound or line in `cue`. Put the outgoing instruction in `transition`, for example “The closing fan wipes right to the judge’s raised palm.” The exporter joins these in that order once for the master and the timed board. Start the next view on the inherited action. For an uninterrupted take, describe what takes over the viewer’s attention. For the last view describe the release, final image or loop seam. Keep `caption`, `change`, `carry` and the scene’s `rhythm` as review notes. Stage that rhythm in the directions themselves. Both fields, `rhythm` and `transition`, may be omitted on older records or when already covered in the action. If supplied, use concise, nonempty lines. Opening, direction and sound are the surrounding generation paragraphs. Leave the aspect, runtime and frame rate to the exporter. Use no timing delimiters or closing parenthesis in a camera label.
4. Put a PNG, JPEG or WebP under the project media folder for each frame. Supply paths relative to that folder, like frames/01.png. Use kind art, sketch or diagram. Include reuse_reason only for a deliberate identical still. Omit frame or leave it empty in a text draft. Proof cards use ref as a string ID and default to the corresponding image. Supply frame on a card to use a separate technical picture. Review source is plan for an untested first render or render for actual prior evidence. In the latter case include a brief evidence string. Each review row pairs a timed claim with a test.
5. Keep captions short enough to print. Aim for 24 characters in the shot name, 100 for caption and cue together when a transition is present, 85 for the transition, 110 for scene outcome and rhythm combined and 125 per review cell. Use one to four proof cards and one to six meaningful test rows. A failed fit should be fixed in the record. For longer passages or scripts with special shaping, provide a compatible TrueType font with --font or use a typesetter with appropriate coverage and shaping. Verify the glyphs.

```sh
python3 scripts/direct.py /project/film.json --out /project/review
```

This writes film.txt, shots.csv, edits.csv, timing.html and, with PDF enabled, storyboard.pdf under a fresh directory. Supplied illustrations go in frames. It compares times and checks for missing or reused images. Inspect the actual content separately. The PDF uses ReportLab’s bundled Vera faces by default. Use --media /project to set a different media root, --states /project/states.csv for additional [event checks](state-tool.md), --plan for a labeled draft when artwork is missing, or --no-pdf for a dependency-free timing export. Re-export to a new directory after corrections. If a browser cannot open the timing study in a chat preview, open the downloaded HTML locally.

## Rehearse the edit

Open `edits.csv` alongside the master. Each row gives the outgoing view, scene pulse, take, frame range, duration, destination, type of boundary, handoff, cue, carried fact and the next change. Ranges include the first frame and exclude the end. At 24 fps the last frame is 1079 and the end is 1080. The final row has no successor. For a loop compare its exit with the opening manually. A blank handoff on an older record calls for checking the action text.

Use the [player](board-tool.md) to review joins. Run the entire sequence without notes before inspecting individual holds. For audio-led timing rehearse with the actual speech or planned sounds at their intended marks, respecting requests for silence. When delivering a scored or voiced study, time the permitted track against the same frames, verify the exported audiovisual file and label temporary cues. Keep the clean generation text separate. An illustrated timing study demonstrates sequence and duration. Verify motion and performance in the resulting footage.

## Rehearse the workflow from a clean installation

This optional example uses NumPy for precise geometry and ReportLab for the document. Use new paths in a writable workspace. There are no earlier files, private assets, fonts or links to recover.

```sh
python3 scripts/signal_study.py --out /project/demo/frames
python3 scripts/direct.py assets/signal.json --media /project/demo --out /project/example
```

Expect 12 attention intervals, 2 sections, 1 continuous take, 1,080 frames and four PDF pages. The [example geometry script](../scripts/signal_study.py) belongs to this exercise only. Do not use it to create arbitrary film illustrations. The [compiler](../scripts/direct.py) and [layout](../scripts/book.py) are general. For a different brief create new pictures and a fresh record. If these tools are unavailable, follow the page and prompt specifications above with the available equivalents.

For an entirely different rehearsal, compile [a dry comedy](../assets/vertical-access.json) with [its continuity record](../assets/vertical-access-states.csv). This shows the text planning stage before art exists. Use this when a project calls for a text draft.

```sh
python3 scripts/direct.py assets/vertical-access.json --states assets/vertical-access-states.csv --plan --out /project/comedy
```

Expect 12 views in 11 takes, three scenes and five pages. Compare the intent of the cuts to the graphic exercise. In this example the proof depends on when a damaged drawing becomes visible, the course taken by the mouse and when the architect understands the damage. The latest view must preserve the state of the earlier actions. A full production would replace the text panels with checked illustrations before delivery.

For a mix of fast joins and a continuous return, try [the wordless kite launch](../assets/last-kite.json).

```sh
python3 scripts/direct.py assets/last-kite.json --plan --out /project/kite
```

Expect 17 views, 13 takes and 1,080 frames. Compare the printed transitions with the commands in film.txt. The first handoff changes scale, a later one changes direction and views 13–16 carry attention through the same take. Check that the wind, sun and string still explain the motion when the camera changes.
