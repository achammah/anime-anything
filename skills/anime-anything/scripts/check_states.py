#!/usr/bin/env python3
"""Check the internal consistency of a staged action log. Reads CSV files only."""
import argparse
import csv
from pathlib import Path
import sys

EVENTS = "view,op,item,before,after,why"
BOARD = "id,start,end,scene,mode,camera,action,change,carry,frame"


def rows(path, header):
    fields = header.split(",")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        try:
            if next(reader, []) != fields:
                raise ValueError(f"{path} line 1 expected header {header}")
            for cells in reader:
                if not cells:
                    continue
                raw = cells[0].strip()
                where = f"{path} line {reader.line_num}, view {raw or '?'}"
                if len(cells) != len(fields):
                    raise ValueError(f"{where} expected {len(fields)} fields, found {len(cells)}")
                if not raw.isascii() or not raw.isdecimal():
                    raise ValueError(f"{where} expected a nonnegative integer view ID")
                yield where, int(raw), [cell.strip() for cell in cells[1:]]
        except csv.Error as error:
            raise ValueError(f"{path} line {reader.line_num} invalid CSV ({error})") from error


def read_modes(path):
    modes = {}
    for where, view, cells in rows(path, BOARD):
        mode = cells[3]
        if not view or view in modes or not mode:
            raise ValueError(f"{where} expected a unique positive ID and a mode")
        modes[view] = mode
    return modes


def check(path, modes):
    states, occupied = {}, {}
    previous = changes = observations = vacancies = 0
    for where, view, (op, item, before, after, why) in rows(path, EVENTS):
        if view < previous:
            raise ValueError(f"{where} expected view {previous} or later")
        previous = view
        if view and modes is not None and view not in modes:
            raise ValueError(f"{where} unknown storyboard view")
        if not item:
            raise ValueError(f"{where} expected a nonempty item")
        where += f", item {item!r}"
        if view == 0:
            if op != "init" or before or not after:
                raise ValueError(f"{where} expected init with empty before and nonempty after")
            if item in states:
                raise ValueError(f"{where} already initialized to {states[item]!r}")
        else:
            if op == "empty":
                if not item.startswith("@") or len(item) == 1 or before or after or not why:
                    raise ValueError(f"{where} empty requires an @slot, blank before and after, and a reason")
                if item in occupied:
                    raise ValueError(f"{where} expected empty, occupied by {occupied[item]!r}")
                vacancies += 1
                continue
            if op not in ("change", "see"):
                raise ValueError(f"{where} expected change, see or empty, found {op!r}")
            if item not in states:
                raise ValueError(f"{where} expected init in view 0")
            if before != states[item]:
                raise ValueError(f"{where} expected before {states[item]!r}, found {before!r}")
            if not why:
                raise ValueError(f"{where} expected a cause or visible proof in why")
            if op == "see":
                if after:
                    raise ValueError(f"{where} expected empty after for see")
                observations += 1
                continue
            if modes is not None and modes[view] != "real":
                raise ValueError(f"{where} change requires mode real, found {modes[view]!r}")
            if not after or after == before:
                raise ValueError(f"{where} expected a nonempty after different from {before!r}")
            changes += 1
        if after in occupied:
            raise ValueError(f"{where} expected {after!r} free, occupied by {occupied[after]!r}")
        occupied.pop(before, None)
        if after.startswith("@"):
            occupied[after] = item
        states[item] = after
    if not states:
        raise ValueError(f"{path} line 2, view 0 expected at least one init row")
    print(f"State log passes | items={len(states)} changes={changes} observations={observations} empty={vacancies}")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Start with view 0 init rows (empty before). In view order, use change "
               "with a new after and a cause, or see with empty after and observed proof. "
               "Both require the current before. For empty, give an exclusive @slot in item, both states blank and a reason. States starting with @ are exclusive.",
    )
    parser.add_argument("events", type=Path, help=f"CSV with header {EVENTS}")
    parser.add_argument("--board", type=Path, help="Require listed views and mode real for changes")
    args = parser.parse_args()
    try:
        check(args.events, read_modes(args.board) if args.board else None)
    except (OSError, ValueError) as error:
        print("ERROR", error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
