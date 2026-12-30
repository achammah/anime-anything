#!/usr/bin/env python3
"""Read only. Check the timed views of a plain text prompt. No external packages."""
import argparse
from decimal import Decimal
from pathlib import Path
import re
import sys

VIEW = re.compile(r'^(\d{2,})\s+\((\d+(?:\.\d+)?)\s*[-–—]\s*(\d+(?:\.\d+)?)\s*\|\s*([^|]+?)\)(?:\s+(.+))?$')
CANDIDATE = re.compile(r'^(?:\d{2,}\s*\(|\d+\s*\(\s*\d+\.|\d+\.\d+\s*[-–—]\s*\d)')
NAMED = re.compile(r'^(\d+(?:\.\d+)?)\s*s?\s*[-–—]\s*(\d+(?:\.\d+)?)\s*s\s*\(([^()]+)\)(?:\s+(.+))?$', re.I)
TIMED = re.compile(r'^\d+(?:\.\d+)?\s*s?\s*[-–—]\s*\d+(?:\.\d+)?\s*s\s*\(', re.I)
SLOT = re.compile(r'@image\d+\b', re.I)
HEADING = re.compile(r'^(?:#|【|```|(?:ACT|PART|SCENE)\s+(?:\d+|[IVX]+)\b)', re.I)

def rhythm_checks(views):
    """Flag equal-duration runs for creative review, including runs across acts."""
    i = 0
    while i < len(views):
        num, start, stop = views[i]
        span = stop - start
        j = i + 1
        while j < len(views):
            _, lo, hi = views[j]
            if lo != views[j - 1][2] or hi - lo != span:
                break
            j += 1
        if j - i >= 4 and span > 0:
            last, _, end = views[j - 1]
            yield (f"Views {num}–{last} ({start}–{end} s) repeat {j-i} × {span} s. "
                   "Check whether the even rhythm is intentional.")
        i = j

def timeline(s, fps=24, seconds=Decimal(45), table=False):
    """Return (views, errors, warnings) for the timed views of a prompt."""
    errors, warnings = [], []
    count, end = 0, Decimal(0)
    views = []
    style = None
    lines = [(n, raw.strip()) for n, raw in enumerate(s.splitlines(), 1) if raw.strip()]
    for i, (line_no, line) in enumerate(lines):
        m = VIEW.fullmatch(line)
        named = NAMED.fullmatch(line)
        if m:
            num, lo, hi, camera, action = m.groups()
            current = "numbered"
        elif named:
            lo, hi, camera, action = named.groups()
            num = f"{count+1:02}"
            current = "time-first"
        else:
            if CANDIDATE.search(line) or TIMED.match(line):
                errors.append(f"Line {line_no} looks like a malformed timed view")
            continue
        if style and style != current:
            errors.append(f"Line {line_no} mixes time-first and numbered formats")
        style = current
        if action is None and i + 1 < len(lines):
            body = lines[i + 1][1]
            if not CANDIDATE.match(body) and not TIMED.match(body) and not HEADING.match(body):
                action = body
        count += 1
        start, stop = Decimal(lo), Decimal(hi)
        views.append((num, start, stop))
        if int(num) != count:
            errors.append(f"Line {line_no} expected view {count:02}, found {num}")
        if start != end:
            errors.append(f"View {num} {'gap' if start > end else 'overlap'} at {end} to {start}")
        if stop <= start:
            errors.append(f"View {num} needs a positive duration")
        if not camera.strip() or not action:
            errors.append(f"View {num} needs camera and action")
        f = (stop - start) * fps
        if start * fps % 1 or stop * fps % 1:
            warnings.append(f"View {num} fractional frame boundary at {fps} fps. Use exact frame indices in edit.")
        if table:
            print(f"{num}    {lo:>6}–{hi:<6}    {f:>7f} frames    {camera}")
        end = stop
    warnings.extend(rhythm_checks(views))
    if not count:
        errors.append("No timed views. Use 01 (0.00–3.00 | close tracking) Action. Or 0–3s (Name) Action.")
    if end != seconds:
        errors.append(f"Last end {end} must be {seconds}")
    return views, errors, warnings

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt", type=Path)
    parser.add_argument("--fps", type=int, default=24, help="Positive integer planning rate")
    parser.add_argument("--seconds", type=Decimal, default=Decimal(45))
    parser.add_argument("--views", type=int)
    parser.add_argument("--max-chars", type=int)
    parser.add_argument("--refs", nargs="*", help="Expected @imageN tokens, or pass alone to expect none")
    parser.add_argument("--table", action="store_true", help="Print view spans and frame counts")
    a = parser.parse_args()
    if a.fps <= 0 or not a.seconds.is_finite() or a.seconds <= 0:
        parser.error("Use positive fps and finite positive duration")
    try:
        s = a.prompt.read_bytes().decode("utf-8-sig")
    except (OSError, UnicodeError) as e:
        print(e, file=sys.stderr)
        return 2
    views, errors, warnings = timeline(s, a.fps, a.seconds, a.table)
    count, end = len(views), views[-1][2] if views else Decimal(0)
    if a.views is not None and count != a.views:
        errors.append(f"Found {count} views, expected {a.views}")
    if a.max_chars is not None and len(s) > a.max_chars:
        errors.append(f"Exceeds supplied character allowance by {len(s)-a.max_chars}")
    refs = sorted(set(SLOT.findall(s)))
    if a.refs is not None and set(refs) != set(a.refs):
        errors.append(f"Reference mismatch. Found {refs}, expected {a.refs}")
    if re.search(r'\{\{[^}\n]+\}\}|\[(?:TODO|TBD|INSERT)\b', s, re.I):
        errors.append("Unresolved template field")
    print(f"{count} views | end {end} s | end frame {end * a.fps:f} exclusive | {len(s)} characters | {refs}")
    for w in warnings:
        print("CHECK", w)
    for e in errors:
        print("ERROR", e)
    if errors:
        return 1
    print("Timing structure passes. Review action, cut points, references and rendered footage separately.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
