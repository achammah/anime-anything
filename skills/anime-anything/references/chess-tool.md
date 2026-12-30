# Stage a real chess position

Use the [diagram tool](../scripts/chess_board.py) to place each piece exactly once. Run commands from the skill folder. Supply a fresh writable output directory outside the skill. Numbered SVGs show the start and each completed half-move. The accompanying `positions.json` lists each occupied square, the position, orientation and validation status.

## Standalone layout

Python 3.8+ and its standard library can draw the four prewritten positions of *The Tell* or a position in six-field Forsyth–Edwards Notation (FEN).

```sh
python3 scripts/chess_board.py --demo --out story/boards
python3 scripts/chess_board.py --fen '6k1/6p1/3Q4/4r3/8/1q6/6PP/2R4K b - - 0 1' --view black --out story/reverse
```

This mode checks row width, symbols, basic counts, kings and FEN fields. It **does not verify legal play or mate**. Its JSON field `checkmate` is null. A black-side view rotates the board 180 degrees. A mirror would invert its handedness.

## Replay with an independent library

When the optional `python-chess` library is available, pass moves in Standard Algebraic Notation with a space between half-moves. Omit move numbers, comments and evaluation marks. Quote moves ending in a hash. The two commands below replay the same game.

```sh
python3 scripts/chess_board.py --demo --expect-mate --out story/verified
python3 scripts/chess_board.py --fen '6k1/6p1/3Q4/4r3/8/1q6/6PP/2R4K b - - 0 1' --moves Qc3 Rxc3 'Re1#' --expect-mate --out story/line
```

Use `--verify` to validate a lone position or replay the demo without requiring mate. Every supplied move triggers replay. The tool rejects illegal moves, incorrect check or mate suffixes and a missing requested mate before writing. If the library is absent these requests fail explicitly. Use an independently verified sequence or describe the uncertainty. FEN cannot establish the entire earlier history. A legal line does not establish best play.

## The Tell, from White’s side

| Plate | Completed action | FEN |
|---|---|---|
| 00 | Yann attacks e5 with Qd6. Hassan moves first. | `6k1/6p1/3Q4/4r3/8/1q6/6PP/2R4K b - - 0 1` |
| 01 | Hassan moves Qb3 to c3. It defends e5 via d4. | `6k1/6p1/3Q4/4r3/8/2q5/6PP/2R4K w - - 1 2` |
| 02 | Yann removes the black queen, then moves Rc1 through c2 to c3. | `6k1/6p1/3Q4/4r3/8/2R5/6PP/7K b - - 0 2` |
| 03 | Hassan moves Re5 to e1. The rook attacks h1 across f1 and g1. | `6k1/6p1/3Q4/8/8/2R5/6PP/4r2K w - - 1 3` |

- A feint toward the white queen on d6 changes no squares. The alternative 2.Qd1 defends c1 and e1. If shown as a thought, isolate it and return to plate 01.
- During the physical capture, remove the black queen before the white rook arrives. Keep it on bare wood beside Yann. That temporary handoff is an insert between plates 01 and 02.
- Inspect every illustrated view, including the opening and closing wides. Check the sides, the active piece and its support, missing and extra pieces, and the empty squares. On the final overhead, the two pawns occupy g2 and h2. Directly below them g1 is empty and the king alone occupies h1. The two ranks need a visible boundary. Each base fits inside a single square.
- Compare the final image to the diagram at viewing size. If perspective collapses the corner or hides the line, recut to an overhead, use a measured board layer, or mark the illustration for correction. The script does not inspect drawings. Labels stay outside the film.
