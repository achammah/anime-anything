#!/usr/bin/env python3
"""Draw exact orthodox chess layouts. Move and mate checks require python-chess."""
import argparse
import json
from pathlib import Path
import re
from xml.sax.saxutils import escape

DEMO = (
    "6k1/6p1/3Q4/4r3/8/1q6/6PP/2R4K b - - 0 1",
    "6k1/6p1/3Q4/4r3/8/2q5/6PP/2R4K w - - 1 2",
    "6k1/6p1/3Q4/4r3/8/2R5/6PP/7K b - - 0 2",
    "6k1/6p1/3Q4/8/8/2R5/6PP/4r2K w - - 1 3",
)
DEMO_MOVES = ("Qc3", "Rxc3", "Re1#")
FILES = "abcdefgh"
NAMES = dict(K="king", Q="queen", B="bishop", N="knight", R="rook", P="pawn")


def layout(fen):
    """Check structure only. Expand to one square per piece, never guess a move."""
    parts = fen.split()
    if len(parts) != 6:
        raise ValueError("Supply the six fields of a standard FEN.")
    grid, turn, rights, ep, half, full = parts
    if turn not in ("w", "b") or not re.fullmatch(r"-|(?=.)K?Q?k?q?", rights):
        raise ValueError("Invalid side to move or castling field.")
    if ep != "-" and not re.fullmatch("[a-h]" + ("6" if turn == "w" else "3"), ep):
        raise ValueError("Invalid en passant field for the side to move.")
    if not re.fullmatch("[0-9]+", half) or not re.fullmatch("[1-9][0-9]*", full):
        raise ValueError("Invalid halfmove clock or fullmove number.")
    rows = grid.split("/")
    if len(rows) != 8:
        raise ValueError("Expected eight ranks.")
    pieces = {}
    for rank, row in zip("87654321", rows):
        if not re.fullmatch("[KQRBNPkqrbnp1-8]+", row) or re.search("[1-8]{2}", row):
            raise ValueError(f"Bad FEN run or piece on rank {rank}.")
        cells = "".join("." * int(c) if c.isdigit() else c for c in row)
        if len(cells) != 8:
            raise ValueError(f"Rank {rank} needs eight squares.")
        for file, piece in zip(FILES, cells):
            if piece == ".":
                continue
            if piece in "Pp" and rank in "18":
                raise ValueError("A pawn cannot remain on rank 1 or 8.")
            pieces[file + rank] = piece
    for side in ("K", "k"):
        owned = [p for p in pieces.values() if p.isupper() == side.isupper()]
        if owned.count(side) != 1 or len(owned) > 16 or sum(p in "pP" for p in owned) > 8:
            raise ValueError("Each side needs one king, at most eight pawns and at most 16 men.")
    kings = [sq for sq, p in pieces.items() if p in "Kk"]
    if max(abs(ord(a)-ord(b)) for a, b in zip(*kings)) <= 1:
        raise ValueError("The kings cannot touch.")
    return pieces


def replay(fen, moves, expect_mate):
    try:
        import chess
    except ImportError as exc:
        raise ValueError("Legal moves and mate require python-chess. Use a single --fen or --demo for staging only.") from exc
    if not hasattr(chess, "Board"):
        raise ValueError("This chess module does not expose python-chess Board.")
    board = chess.Board(fen)
    if not board.is_valid():
        raise ValueError("The starting position fails the standard chess validity checks.")
    result = [(board.fen(), "Start")]
    for ply, token in enumerate(moves, 1):
        if board.is_game_over():
            raise ValueError(f"The game ended before ply {ply}.")
        try:
            move = board.parse_san(token)
        except ValueError as exc:
            raise ValueError(f"Ply {ply}, {token!r} is illegal or ambiguous.") from exc
        if move not in board.legal_moves:
            raise ValueError(f"Ply {ply} is not a legal move.")
        san = board.san(move)
        if token.endswith(("+", "#")) and token[-1] != san[-1]:
            raise ValueError(f"Ply {ply} claims {token!r}. The move is {san!r}.")
        board.push(move)
        result.append((board.fen(), san))
    if expect_mate and not board.is_checkmate():
        raise ValueError("The final position is not checkmate.")
    return result, board.is_checkmate()


# All coordinates are local to the 100-unit cell center. No chess font needed.
SHAPES = {
    "K": "M-17 16 Q-10 5 -12 -3 Q-31 -23 -4 -21 V-26 H-11 V-32 H-4 V-39 H4 V-32 H11 V-26 H4 V-21 Q31 -23 12 -3 Q10 5 17 16 Z M-12 -3 H12 M-11 2 H11",
    "Q": "M-18 17 Q-9 5 -16 -6 L-25 -29 L-12 -16 L-8 -32 L0 -18 L8 -32 L12 -16 L25 -29 L16 -6 Q9 5 18 17 Z M-16 -6 H16 M-13 0 H13",
    "R": "M-19 17 L-15 12 V-8 L-23 -15 V-28 H-13 V-20 H-5 V-28 H5 V-20 H13 V-28 H23 V-15 L15 -8 V12 L19 17 Z M-22 -15 H22 M-15 -8 H15",
    "B": "M-18 17 Q-7 11 -10 1 Q-30 -15 0 -33 Q6 -29 9 -26 L-2 -13 L1 -10 L13 -22 Q24 -8 10 1 Q7 11 18 17 Z M-10 1 H10 M-10 6 H10",
    "N": "M-20 17 Q-19 9 0 -8 L-15 -2 L-25 -7 L-14 -24 L-14 -34 L-4 -28 Q23 -28 20 17 Z M-9 -19 l2 -1 M5 -17 Q16 -9 13 9",
    "P": "M-17 17 Q-6 7 -8 -2 A13 13 0 1 1 8 -2 Q6 7 17 17 Z M-9 -1 H9",
}
BASE = " M-20 17 H20 L25 23 V29 H-25 V23 Z M-24 23 H24"


def diagram(pieces, heading, black=False):
    items = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="944" viewBox="0 0 900 944">',
             f'<title>{escape(heading)}</title>',
             '<rect width="900" height="944" fill="#141e2b"/>',
             '<g font-family="sans-serif" text-anchor="middle" fill="#f3ead9">',
             f'<text x="450" y="40" font-size="24">{escape(heading)}</text>']
    ranks = "12345678" if black else "87654321"
    files = FILES[::-1] if black else FILES
    for i, file in enumerate(files):
        for y in (80, 928):
            items.append(f'<text font-size="22" x="{100+100*i}" y="{y}">{file}</text>')
    for j, rank in enumerate(ranks):
        for x in (24, 876):
            items.append(f'<text font-size="22" x="{x}" y="{152+100*j}">{rank}</text>')
        for i, file in enumerate(files):
            square = file + rank
            x, y = 100+100*i, 144+100*j
            square_color = "#eed2a9" if (i+j) % 2 == 0 else "#956342"
            items.append(f'<g data-square="{square}" transform="translate({x} {y})">')
            items.append(f'<rect x="-50" y="-50" width="100" height="100" fill="{square_color}" stroke="#472f20" stroke-width="1.5"/>')
            p = pieces.get(square)
            if p:
                color, fill, ink = ("White", "#fff9e9", "#171624") if p.isupper() else ("Black", "#141a26", "#fad69d")
                items.append(f'<title>{square} {color} {NAMES[p.upper()]}</title>')
                size = 0.86 if p.upper() == "P" else 1
                items.append(f'<path data-piece="{p}" d="{SHAPES[p.upper()]+BASE}" transform="scale({size})" fill="{fill}" stroke="{ink}" stroke-width="2.7" stroke-linejoin="round" stroke-linecap="round"/>')
            items.append('</g>')
    return "\n".join(items + ["</g></svg>"]) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--demo", action="store_true", help="The Tell, four prewritten positions")
    source.add_argument("--fen", help="Quoted six-field orthodox starting position")
    parser.add_argument("--moves", nargs="+", help="Moves in SAN from --fen, e.g. Qc3 Rxc3 'Re1#'")
    parser.add_argument("--verify", action="store_true", help="Use python-chess even for the demo or a single FEN")
    parser.add_argument("--expect-mate", action="store_true", help="Require a verified final checkmate")
    parser.add_argument("--view", choices=["white", "black"], default="white", help="Side at the bottom")
    parser.add_argument("--out", type=Path, required=True, help="Directory for numbered SVGs and positions.json")
    args = parser.parse_args()
    if args.demo and args.moves:
        parser.error("Use --fen for a custom line.")
    checked = bool(args.moves or args.verify or args.expect_mate)
    try:
        start = DEMO[0] if args.demo else " ".join(args.fen.split())
        layout(start)
        mate = None
        if checked:
            series, mate = replay(start, DEMO_MOVES if args.demo else args.moves or (), args.expect_mate)
            if args.demo and tuple(fen for fen, _ in series) != DEMO:
                raise ValueError("Demo states disagree with replay.")
        elif args.demo:
            series = list(zip(DEMO, ("Start", "Qc3", "Rxc3", "Re1")))
        else:
            series = [(start, "Start")]
        status = "Position and moves checked" if checked else "Layout only"
        manifest = {"status": status, "checkmate": mate, "view": args.view, "positions": []}
        files = {}
        for n, (fen, move) in enumerate(series):
            pieces = layout(fen)
            side = "White" if fen.split()[1] == "w" else "Black"
            name = f"{n:02d}.svg"
            turn = f"{side} mated" if mate and n == len(series) - 1 else f"{side} to move"
            heading = f"{n:02d}   /   {move}   /   {turn}   /   {len(pieces)} pieces   /   {status}"
            files[name] = diagram(pieces, heading, args.view == "black")
            manifest["positions"].append(dict(file=name, move=move, fen=fen, pieces=pieces))
        files["positions.json"] = json.dumps(manifest, indent=2) + "\n"
        args.out.mkdir(parents=True, exist_ok=True)
        for name in files:
            if (args.out / name).exists():
                raise ValueError(f"{name} already exists. Choose a fresh output directory.")
        for name, contents in files.items():
            with (args.out / name).open("x", encoding="utf-8") as handle:
                handle.write(contents)
        print(f"{len(series)} diagram(s) in {args.out}. {status}.")
        print(f"Final checkmate: {mate}" if checked else "Move legality and mate were not checked.")
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
