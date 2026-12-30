#!/usr/bin/env python3
"""Check a shot list and optionally export an offline, printable timing board."""
import argparse
import base64
import csv
from fractions import Fraction
from html import escape
from itertools import groupby
from pathlib import Path
import re
import sys

FIELDS = 'id start end scene mode camera action change carry frame'.split()
NUMBER = r'(?:[0-9]+(?:\.[0-9]+)?|[0-9]+/[0-9]+)'
VIEW = re.compile(rf'^([0-9]+)\s*\(\s*({NUMBER})\s*[-–—]\s*({NUMBER})\s*\|')
CANDIDATE = re.compile(r'^[0-9]+\s*\(')
NAMED = re.compile(rf'^({NUMBER})\s*s?\s*[-–—]\s*({NUMBER})\s*s\s*\(([^()]+)\)(?:\s+(.+))?$', re.I)
INLINE = re.compile(rf'^[0-9]+\s*\(\s*{NUMBER}\s*[-–—]\s*{NUMBER}\s*\|\s*([^|]+?)\)\s+(.+)$')


def read_rows(path, fps, length=Fraction(45)):
    rows = []
    end = 0
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f, strict=True)
        if next(reader, []) != FIELDS:
            raise ValueError('Expected header ' + ','.join(FIELDS))
        for cells in reader:
            if not cells:
                continue
            n = len(rows) + 1
            if len(cells) != len(FIELDS):
                raise ValueError(f'Line {reader.line_num} needs ten cells. Quote commas and include frame.')
            row = dict(zip(FIELDS, map(str.strip, cells)))
            missing = [k for k in FIELDS[:-1] if not row[k]]
            if missing:
                raise ValueError(f'View {n} missing {", ".join(missing)}')
            if not re.fullmatch('[0-9]+', row['id']) or int(row['id']) != n:
                raise ValueError(f'Expected view {n}, found {row["id"]}')
            for key in ('start', 'end'):
                raw = row[key]
                if not re.fullmatch(NUMBER, raw) or re.search(r'/0+$', raw):
                    raise ValueError(f'View {n} needs {key} in seconds')
                frame = Fraction(raw) * fps
                if frame.denominator != 1:
                    raise ValueError(f'View {n} {key} at {raw}s falls between frames at {fps} fps')
                row[key] = int(frame)
            if row['start'] != end:
                kind = 'gap' if row['start'] > end else 'overlap'
                raise ValueError(f'View {n} {kind}. Expected frame {end}, found {row["start"]}')
            end = row['end']
            if end <= row['start']:
                raise ValueError(f'View {n} needs positive duration')
            rows.append(row)
    if end != fps * length:
        raise ValueError(f'Expected {float(length):g}s ({float(fps*length):g} frames), found {end} frames')
    return rows


def compare(rows, path, fps, strict=False):
    views = []
    style = None
    for num, raw in enumerate(path.read_text(encoding='utf-8-sig').splitlines(), 1):
        line=raw.strip()
        m, named = VIEW.match(line), NAMED.fullmatch(line)
        if m:
            views.append((int(m[1]), Fraction(m[2])*fps, Fraction(m[3])*fps))
            current, body = 'numbered', INLINE.fullmatch(line)
            content = body.groups() if body else None
        elif named:
            views.append((len(views)+1, Fraction(named[1])*fps, Fraction(named[2])*fps))
            current, content = 'time-first', (named[3], named[4])
        elif CANDIDATE.match(line):
            raise ValueError(f'Unrecognized timed heading on prompt line {num}')
        else:
            continue
        if style and current != style:
            raise ValueError(f'Mixed prompt formats on line {num}')
        style = current
        if strict and len(views) <= len(rows):
            row=rows[len(views)-1]
            if not content or content[1] != row['action']:
                raise ValueError(f'View {len(views)} inline action differs from board')
            if current == 'numbered' and content[0].strip() != row['camera']:
                raise ValueError(f'View {len(views)} camera differs from board')
    if len(views) != len(rows):
        raise ValueError(f'Board has {len(rows)} views. Prompt has {len(views)} timed headings.')
    for n, (row, timed) in enumerate(zip(rows, views), 1):
        if (n, row['start'], row['end']) != timed:
            raise ValueError(f'View {n} number or timing differs from prompt')


def review(rows):
    for key, threshold, question in [
        (lambda r: r['end']-r['start'], 4, 'equal durations. Is the pulse deliberate?'),
        (lambda r: ' '.join(r['camera'].casefold().split()), 3, 'same camera. What changes within the frame?'),
        (lambda r: ' '.join(r['change'].casefold().split()), 2, 'same change. Is the beat duplicated?'),
    ]:
        for _, group in groupby(rows, key):
            run = list(group)
            if len(run) >= threshold:
                print(f'CHECK {run[0]["id"]}–{run[-1]["id"]} · {question}')


def raster(base, name, embed):
    if Path(name).anchor or '..' in Path(name).parts:
        raise ValueError('Use a relative frame path under the CSV directory')
    path = (base / name).resolve()
    if base not in path.parents or not path.is_file():
        raise ValueError('Expected a local image under the CSV directory')
    with path.open('rb') as f:
        b = f.read(12)
        if b.startswith(b'\x89PNG\r\n\x1a\n'):
            kind = 'png'
        elif b.startswith(b'\xff\xd8\xff'):
            kind = 'jpeg'
        elif b[:4] == b'RIFF' and b[8:] == b'WEBP':
            kind = 'webp'
        else:
            raise ValueError('Expected PNG, JPEG or WebP')
        if embed:
            return f'data:image/{kind};base64,' + base64.b64encode(b+f.read()).decode('ascii')


def card(row, uri, fps):
    n, lo, hi = int(row['id']), row['start'], row['end']
    r = {k: escape(v) for k, v in row.items() if isinstance(v, str)}
    art = (f'<img alt="Keyframe {n}" src="{uri}">' if uri else
           f'<div class="blank"><small>TEXT ONLY · {n:02}</small><strong>{r["camera"]}</strong></div>')
    return f'''<article data-lo="{lo}" data-hi="{hi}">
      <button class="seek" aria-label="Cue view {n}">{art}</button>
      <aside><div class="meta">{n:02} · {lo/fps:.3f}–{hi/fps:.3f} s · {hi-lo} fr</div>
      <small>{r["scene"]} / {r["mode"]}</small>
      <h2>{r["camera"]}</h2><p>{r["action"]}</p>
      <p><b>Change</b> {r["change"]}</p><p><b>Carry</b> {r["carry"]}</p></aside></article>'''


HEAD = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:">
<title>Timed storyboard</title><style>
*{box-sizing:border-box}body{margin:auto;padding:2vw;max-width:1300px;background:#141719;color:#f6f2e7;font:16px/1.45 system-ui,sans-serif}
h1,h2,p{margin:0 0 .45rem}h1{font-size:clamp(22px,3vw,36px)}h2{font-size:1.15rem;line-height:1.2}
small,.meta,b,output{font:600 .85rem/1.5 monospace;color:#fcb471}small,b{color:#8fceca}small{display:block;margin:.25rem 0}
#stage article,main{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;align-items:start}
article{background:#202629;overflow-wrap:anywhere}#stage article{grid-template-columns:2fr 1fr;align-items:center}
aside{padding:1rem}#stage article aside{max-height:52vh;overflow:auto}
button{color:inherit;background:#30393e;border:0;border-radius:4px;padding:.5rem 1rem;font:inherit;cursor:pointer}
.seek{display:block;width:100%;padding:0;aspect-ratio:16/9;background:#080b0c;overflow:hidden}
img{display:block;width:100%;height:100%;object-fit:contain}.seek:has(img){aspect-ratio:auto}.seek img{height:auto;max-height:42vh}#stage .seek img{max-height:57vh}
.blank{display:grid;align-content:center;gap:.45rem;height:100%;padding:5%;background:#102128}
#stage .blank strong{font-size:clamp(18px,2.4vw,36px)}#stage .seek{cursor:default}
nav{display:flex;align-items:center;flex-wrap:wrap;gap:.5rem;margin:14px 0 28px}
input{flex:1;min-width:120px;accent-color:#fcb471}#play{background:#fcb471;color:#141719;min-width:6rem}
.current{outline:2px solid #fcb471}
@media(max-width:850px){main{grid-template-columns:1fr 1fr}#stage article{grid-template-columns:1fr;gap:0}#stage article aside{max-height:none}}
@media(max-width:550px){main{grid-template-columns:1fr}}
#stage.clean article{grid-template-columns:1fr}
#stage.clean aside{display:none}
#stage.clean img{max-height:68vh}
#join[aria-pressed=true],#clean[aria-pressed=true]{color:#102128;background:#8fceca}
#join:disabled,#clean:disabled{opacity:.52}
#range{font:600 .85rem/1.5 monospace;color:#8fceca;min-height:1.55em}
@media print{#range{display:none}body{background:white;color:#101419;font-size:10pt;padding:0}nav,#stage,.hint{display:none}
main{display:block}main article{display:flex;align-items:center;break-inside:avoid;border-top:1px solid #aaa;background:white;padding:8px 0}
main article .seek{width:39%;flex:none}aside{padding:.3rem .8rem}.current{outline:none}small,.meta,b{color:#50463b}h2{font-size:12pt}.blank{background:white;color:black;border:1px solid #aaa}}
</style><body><h1>Timed storyboard</h1>"""

TAIL = """</main><script>
const byId=id=>document.getElementById(id), deck=[...document.querySelectorAll('main article')];
const stage=byId('stage'), bar=byId('bar'), play=byId('play'), length=Number(bar.dataset.seconds), fps=Number(bar.max)/length;
let time=0, selected=-1, running=false, origin=0, request, loop=null;
const join=byId('join'),clean=byId('clean'),range=byId('range');
const seconds=frame=>Number(frame)/fps;
const stamp=t=>t.toFixed(3).replace(/0$/, '');
const digits=i=>String(i+1).padStart(2,'0');
function clearLoop(){
 loop=null;join.setAttribute('aria-pressed','false');
 range.textContent='';join.textContent='Loop join';
}
function focusPair(){
 const i=Math.min(selected,deck.length-2),j=i+1;
 loop={start:seconds(deck[i].dataset.lo),end:seconds(deck[j].dataset.hi)};
 range.textContent='Views '+digits(i)+' → '+digits(j)+'   /   '+stamp(loop.start)+'–'+stamp(loop.end)+' s   /   Join at '+stamp(seconds(deck[j].dataset.lo))+' s';
 join.textContent='Exit loop';join.setAttribute('aria-pressed','true');
 pause();draw(loop.start);start();
}
function draw(t){
 time=Math.max(0,Math.min(length,t));
 const frame=Math.min(Number(bar.max)-1,Math.floor(time*fps+1e-8));
 const i=deck.findIndex(a=>frame<Number(a.dataset.hi));
 if(i!==selected){
   if(selected>=0) deck[selected].classList.remove('current');
   stage.replaceChildren(deck[i].cloneNode(true));
   stage.querySelector('button').disabled=true;
   deck[i].classList.add('current'); selected=i;
 }
 bar.value=frame; byId('time').textContent=time.toFixed(2)+' / '+length+' s';
}
function pause(){running=false;cancelAnimationFrame(request);play.textContent=time>=length?'Replay':'Play'}
function tick(){
 let next=(performance.now()-origin)/1000;
 if(loop && next>=loop.end)next=loop.start+(next-loop.start)%(loop.end-loop.start);
 draw(next);
 if(time>=length && !loop)pause();else request=requestAnimationFrame(tick);
}
function start(){
 if(time>=length)draw(0);
 origin=performance.now()-time*1000;running=true;play.textContent='Pause';tick();
}
function cue(i){clearLoop();draw(seconds(deck[Math.min(deck.length-1,Math.max(0,i))].dataset.lo));pause()}
play.onclick=()=>{if(running)pause();else start()};
join.disabled=deck.length<2;
join.onclick=()=>{if(loop){clearLoop();if(running){pause();start()}}else focusPair()};
clean.disabled=deck.some(a=>!a.querySelector('img'));
clean.onclick=()=>{
 const hidden=stage.classList.toggle('clean');
 clean.setAttribute('aria-pressed',String(hidden)); clean.textContent=hidden?'Show notes':'Hide notes';
};
bar.oninput=()=>{clearLoop();draw(seconds(bar.value));pause()};
byId('prev').onclick=()=>cue(selected-1);byId('next').onclick=()=>cue(selected+1);
deck.forEach((card,i)=>card.querySelector('button').onclick=()=>{cue(i);stage.scrollIntoView()});
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
draw(0);
</script></body></html>"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--fps', type=int, default=24)
    parser.add_argument('--seconds', type=Fraction, default=Fraction(45), help='Film length. Default 45')
    parser.add_argument('--prompt', type=Path)
    parser.add_argument('--strict-content', action='store_true', help='Compare inline action and numbered camera labels with --prompt')
    parser.add_argument('--html', type=Path, help='New file for an offline contact sheet and timing player')
    a = parser.parse_args()
    if a.strict_content and not a.prompt:
        parser.error('--strict-content requires --prompt')
    if a.fps < 1:
        parser.error('fps must be a positive integer')
    if a.seconds <= 0:
        parser.error('seconds must be positive')
    try:
        rows = read_rows(a.csv, a.fps, a.seconds)
        if a.prompt:
            compare(rows, a.prompt, a.fps, a.strict_content)
        review(rows)
        count = sum(bool(r['frame']) for r in rows)
        print(f'{len(rows)} views · {count} images · {rows[-1]["end"]} frames at {a.fps} fps')
        cards = []
        for r in rows:
            uri = None
            if r['frame']:
                try:
                    uri = raster(a.csv.resolve().parent, r['frame'], bool(a.html))
                except (OSError, RuntimeError, ValueError) as e:
                    raise ValueError(f'View {r["id"]} frame · {e}') from e
            if a.html:
                cards.append(card(r, uri, a.fps))
        if a.html:
            with a.html.open('x', encoding='utf-8') as out:
                out.write(HEAD + f"""
<p class="hint">{len(rows)} views · {count} images · {a.fps} fps · Silent timing study. Click a panel to cue it.</p>
<div id="stage"></div><nav><button id="play">Play</button><button id="prev">Previous</button>
<button id="next">Next</button>
<button id="join" aria-pressed="false" title="Repeat this view and the next. At the end, repeat the last pair.">Loop join</button>
<button id="clean" aria-pressed="false" title="Only for fully illustrated boards">Hide notes</button>
<input id="bar" type="range" min="0" max="{rows[-1]["end"]}" data-seconds="{float(a.seconds):g}" value="0" aria-label="Frame">
<output id="time"></output></nav><div id="range" role="status"></div><main>""")
                out.writelines(cards)
                out.write(TAIL)
            print(f'Wrote {a.html}')
        print('Structure passes. Inspect the pictures, cuts and domain logic separately.')
        return 0
    except (OSError, csv.Error, ValueError, ZeroDivisionError) as e:
        print(f'ERROR {e}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
