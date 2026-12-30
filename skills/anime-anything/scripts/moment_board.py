#!/usr/bin/env python3
"""Build a compact Markdown review board and verify its links to timed prompt views."""
import argparse
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
from check_timeline import VIEW, NAMED


def need(test, message):
    if not test:
        raise ValueError(message)


def label(obj, key):
    value = obj.get(key)
    need(isinstance(value, str) and value.strip() and '{{' not in value, 'Missing ' + key)
    return ' '.join(value.split())


def cell(value):
    return value.replace('|', r'\|').replace('<', '&lt;').replace('>', '&gt;')


def render(data, script):
    views = []
    for line in script.splitlines():
        match = VIEW.fullmatch(line.strip())
        named = NAMED.fullmatch(line.strip())
        if match:
            _, start, end, frame, text = match.groups()
        elif named:
            start, end, frame, text = named.groups()
        else:
            continue
        need(text, 'Put each timed direction on its heading line for this exporter')
        views.append((start, end, ' '.join((frame + ' ' + text).casefold().split())))
    need(views, 'No timed views')
    need(isinstance(data, dict), 'Use a JSON object')
    rows = data.get('moments')
    need(isinstance(rows, list) and rows, 'List the key moments')
    result = ['# ' + label(data, 'title'), '', label(data, 'direction'), '',
              label(data, 'pulse'), '',
              '| Time | Views | What we see | Transition or ending |',
              '|---|---|---|---|']
    current = 1
    for row in rows:
        need(isinstance(row, dict), 'Malformed moment')
        name = label(row, 'name')
        span = row.get('views')
        need(isinstance(span, list) and len(span)==2 and all(type(n) is int for n in span),
             f'{name} needs first and last view IDs')
        a, b = span
        k = row.get('key')
        need(current==a and a<=b<=len(views), f'{name} must start at {current} and cover consecutive views')
        need(type(k) is int and a<=k<=b, f'{name} needs a key view in its own range')
        phrase = label(row, 'evidence')
        need(phrase.casefold() in views[k-1][2], f'{name} lost its evidence phrase in view {k}: {phrase}')
        time = f'{Decimal(views[a-1][0]):f}–{Decimal(views[b-1][1]):f} s'
        ids = f'{a:02}–{b:02}' if a!=b else f'{a:02}'
        image, handoff = label(row,'image'), label(row,'join')
        result.append(f'| {time} | {ids} | **{cell(name)}** · {cell(image)} | {cell(handoff)} |')
        current = b+1
    need(current==len(views)+1, f'Missing coverage from view {current}')
    return '\n'.join(result) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('moments', type=Path)
    parser.add_argument('prompt', type=Path)
    parser.add_argument('--fps', type=int, default=24)
    parser.add_argument('--seconds', default='45', help='Film length. Default 45')
    parser.add_argument('--out', type=Path, help='New Markdown file. By default print the board.')
    args = parser.parse_args()
    tool = Path(__file__).with_name('check_timeline.py')
    checked = subprocess.run([sys.executable,'-B',str(tool),str(args.prompt.resolve()),
                              '--fps',str(args.fps),'--seconds',args.seconds], capture_output=True, text=True)
    if checked.returncode:
        print(checked.stdout + checked.stderr, file=sys.stderr)
        return checked.returncode
    for line in checked.stdout.splitlines():
        if line.startswith('CHECK'):
            print(line,file=sys.stderr)
    try:
        board = render(json.loads(args.moments.read_text(encoding='utf-8-sig')),
                       args.prompt.read_text(encoding='utf-8-sig'))
        if args.out:
            with args.out.open('x',encoding='utf-8') as f:
                f.write(board)
        else:
            print(board, end='')
    except (ValueError, OSError) as exc:
        print('ERROR', exc, file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
