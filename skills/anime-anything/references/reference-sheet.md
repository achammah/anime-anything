# The reference sheet

One 16:9 image, numbered panels, one drawing style. The film copies whatever is on it, so it holds only what must stay true.

## Choose the layout

Number each panel with a small white digit in a black square, top left. The prompt calls panels by these numbers.

**Duo, 9 panels.** The proven layout. Both worked examples use it.

```
+----+--------+--------+----+--------+
| 1  |   2    |   4    | 6  |   7    |   1 A full body      2 A face, three-quarter
|    |        |        |    |        |   4 A profile        6 B full body
+----+--+-----+-+------+----+--------+   7 B face, three-quarter
|   3   |   5   |  8   |      9      |   3 A eyes           5 B eyes
|       |       |      |             |   8 B profile        9 the place, wide
+-------+-------+------+-------------+
```

**Solo, 8 panels.** 1 full body front, 2 face three-quarter, 3 eyes, 4 profile, 5 full body back, 6 the expression of the turn, 7 hands with the key object, 8 the place, wide.

**Trio, 10 panels.** For each person: full body, face, profile (1-3, 4-6, 7-9). 10 the place, wide.

**Four or more, or two places.** Two sheets. `@image1` holds the cast, two panels each (full body, face). `@image2` holds the places. Needs a host that takes several reference images (Atlas Cloud does, fal does not).

**Animal, creature, robot, product.** Solo layout. Replace the eyes panel with the detail that identifies it: a marking, a joint, a label. Panel 1 shows its size next to a door or a hand.

## Rules for the panels

- **The place is the largest panel, bottom right, and empty.** No people in it, or the film doubles them. Draw it from the angle of the first shot: Kling often enters the film by diving into this panel.
- **Same outfit, same light direction, same line weight in every panel.** A jacket that is open in one and closed in another will flicker.
- **The face is drawn large at least twice.** Large portraits hold a likeness. Small ones lose it.
- **Tiny faces on the full bodies can mislead.** If they come out wrong, leave those faces blank white and tell the film prompt: "1 and 6 give height, build and clothes. Draw complete faces from the large portraits."
- **Give one panel to the turn.** If the film pays off on a smile, white lenses or a transformation, draw it here. The prompt then says "match panel 8".
- **Plain backgrounds behind people**, unless the film has one single light mood. Then light every panel with it.
- **No words**, no logos, no colour swatches, no arrows. Only the panel numbers.

## The prompt to fill in

Attach the photos in the order you name them. Replace each `<...>` with what you saw.

```
Create ONE 16:9 anime character model sheet, <9> panels in two rows, thin black
gutters, a small white number in a black square at the top left of each panel.
No other text anywhere.

STYLE. <line, shadow, palette and light from the chosen recipe>. The same hand
draws every panel. Original character designs.

IDENTITY. <A> is the person in image 1. Keep the likeness exactly: <hair shape,
hairline and colour; brow; eye shape and colour; nose; mouth; jaw; facial hair;
glasses; age>. Outfit: <each garment with its colour>.
<B> is the person in image 2. Keep the likeness exactly: <...>. Outfit: <...>.
Do not beautify, slim, age or swap features between them.

PLACE. The room in image 3, seen from <angle of the first shot>. Keep <three
landmarks>. Light: <time of day, sources, colours>. Empty of people.

PANELS
1 <A>, full body, standing, front, plain background.
2 <A>, face, three-quarter view, <expression>.
3 <A>, extreme close-up of the eyes, <expression>.
4 <A>, exact profile facing <right>, <pose from the story>.
5 <B>, extreme close-up of the eyes, <detail such as glasses>.
6 <B>, full body, standing, front, plain background.
7 <B>, face, three-quarter view, <expression>.
8 <B>, profile facing <left>, <the expression of the turn>.
9 The place, wide, empty. The largest panel.

Row one, left to right: 1, 2, 4, 6, 7. Row two: 3, 5, 8, 9.
```

No photos: describe each person with the same precision and drop the image numbers.

## Test it before you go on

Open the sheet next to the photos. Every answer must be yes.

1. Would a friend recognise each person from the face panel alone?
2. Is each person the same in every one of their panels: hair, facial hair, glasses, clothes?
3. Do the two people stay different: hairline, jaw, brow, build?
4. Do the profiles face the sides they have in the film?
5. Is the place empty, and recognisable by its three landmarks?
6. Are the numbers right, in order, and the only text?
7. Are hands and objects complete?

A no: redraw. Send the sheet back as the first image and name one fault. "Keep every panel identical. In panel 7 only, make the beard shorter and remove the grey." Two failed repairs on the same fault: draw the whole sheet again with that feature moved to the top of IDENTITY.
