#!/usr/bin/env python3
"""Compare the timed structure of two Kling masters. No provider or artistic verdict."""
import argparse
from decimal import Decimal
from pathlib import Path
import sys
import check_timeline as spec


def inspect(path):
    raw = path.read_bytes()
    text = raw.decode("utf-8-sig")
    styles = set()
    ends = []
    for line_no, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        m = spec.VIEW.fullmatch(line)
        n = spec.NAMED.fullmatch(line)
        if m:
            num, a, b = m.groups()[:3]
            if int(num) != len(ends) + 1:
                raise ValueError(f"{path.name}:{line_no} unexpected view number")
            styles.add("numbered")
        elif n:
            a, b = n.groups()[:2]
            styles.add("named")
        elif spec.CANDIDATE.search(line) or spec.TIMED.match(line):
            raise ValueError(f"{path.name}:{line_no} unrecognized timed heading")
        else:
            continue
        a, b = Decimal(a), Decimal(b)
        if a != (ends[-1] if ends else Decimal(0)) or b <= a:
            raise ValueError(f"{path.name}:{line_no} gap, overlap or reversed range")
        ends.append(b)
    if len(styles) != 1:
        raise ValueError(f"{path.name} requires one consistent timed heading format")
    slots = sorted(set(spec.SLOT.findall(text)))
    print(f"{path.name} | {len(text)} chars | {len(ends)} views | {ends[-1]} s | {slots}")
    return raw, ends


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old", type=Path)
    parser.add_argument("new", type=Path)
    parser.add_argument("--images", nargs=2, type=Path, metavar=("OLD", "NEW"))
    args = parser.parse_args()
    try:
        old, a = inspect(args.old)
        new, b = inspect(args.new)
        if args.images:
            left, right = (p.read_bytes() for p in args.images)
            if not (left and right):
                raise ValueError("Empty image input")
            print("Image bytes identical:", left == right)
    except (OSError, ValueError) as e:
        print(e, file=sys.stderr)
        return 2
    print("Prompt bytes identical:", old == new)
    shared = set(a[:-1]) & set(b[:-1])
    print(f"Shared internal times in seconds: {len(shared)} "
          f"(old {len(a)-1}, new {len(b)-1}). Final endpoints excluded.")
    print("Only old:", ", ".join(map(str, sorted(set(a[:-1])-shared))) or "none")
    print("Only new:", ", ".join(map(str, sorted(set(b[:-1])-shared))) or "none")
    if a[-1] != b[-1]:
        print("Different durations. Times are absolute, without normalization.")
    if shared:
        print("Check whether shared timing serves the current action and audience.")
    print("Compare the actual story, signals, poses, picture and results separately.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
