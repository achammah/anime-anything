#!/usr/bin/env python3
"""Compile one film record to a master, shot list, offline player and shooting board."""
import argparse
import csv
from fractions import Fraction
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
import board

HERE = Path(__file__).resolve().parent

def require(test, reason):
    if not test:
        raise ValueError(reason)

def field(obj, key, label):
    value = obj.get(key)
    require(isinstance(value, str) and value.strip(), f"{label} needs {key}")
    require('{{' not in value and '}}' not in value, f"Unfilled {label} {key}")
    return value.strip()

def seconds(value):
    t = Fraction(str(value))
    require(t >= 0 and Fraction(f"{float(t):.6f}") == t,
            "Use nonnegative decimal seconds with up to six places")
    return f"{float(t):.6f}".rstrip('0').rstrip('.') if t*100%1 else f"{float(t):.2f}"

def frame_file(root, name):
    board.raster(root, name, False)
    return (root/name).resolve()

def parse(project, base, plan):
    for k in ('title','subtitle','aspect','opening','direction','sound'):
        field(project,k,'Film')
    fps = project['fps']
    require(isinstance(fps,int) and fps>0,'Choose a positive whole fps')
    require(re.fullmatch(r'[1-9]\d*:[1-9]\d*',project['aspect']), 'Aspect should be in W:H form')
    length=Fraction(str(project.get('seconds',45)))
    require(length>0,'Choose a positive length in seconds')
    scenes=project.get('scenes')
    require(isinstance(scenes,list) and scenes,'Add at least one scene')
    lines=[project['opening'],f"{float(length):.2f} seconds  /  {project['aspect']}  /  {fps} fps\n"+project['direction']]
    rows, seen, takes = [], {}, []
    by_size = {}
    end=0
    for scene in scenes:
        title=field(scene,'title','Scene')
        field(scene,'outcome',title)
        if 'rhythm' in scene:
            scene['rhythm']=field(scene,'rhythm',title)
            require(len(scene['rhythm'].splitlines())==1,f'{title} needs one rhythm line')
        require(scene.get('shots'),f'Empty scene {title}')
        if len(scenes)>1:
            lines.append(title.upper())
        for shot in scene['shots']:
            n=len(rows)+1
            label=f"View {n:02}"
            require(shot['id']==n,f"Expected ID {n}")
            for k in ('title','take','mode','camera','action','change','carry','caption'):
                field(shot,k,label)
            require(isinstance(shot.get('cue',''),str),f'{label} needs a string cue or none')
            shot['cue']=shot.get('cue','').strip()
            if 'transition' in shot:
                shot['transition']=field(shot,'transition',label)
                require('\n' not in shot['transition'] and '\r' not in shot['transition'],
                        f'{label} needs one transition line')
                require(shot['transition'] not in shot['action']+' '+shot['cue'],
                        f'{label} transition already appears in the action or cue')
            require('|' not in shot['camera'] and ')' not in shot['camera'],f'{label} camera contains a timing delimiter')
            require(not any('\n' in shot[k] for k in ('camera','action','cue')),f'{label} needs single-line directions')
            lo,hi=seconds(shot['start']),seconds(shot['end'])
            a,b=Fraction(lo)*fps,Fraction(hi)*fps
            require(a==end and a<b and b.denominator==1,f'{label} needs positive duration on whole frames from frame {end}')
            shot['frames']=int(b-a)
            end=int(b)
            if not takes or takes[-1]!=shot['take']:
                require(shot['take'] not in takes,f'{label} resumes a finished take. Use a new take ID.')
                takes.append(shot['take'])
            if shot.get('frame'):
                source=frame_file(base,shot['frame'])
                shot['source']=source
                require(shot.get('kind') in ('art','diagram','sketch'),f'{label} set kind to art, diagram or sketch')
                require(source.suffix.lower() in ('.png','.jpg','.jpeg','.webp'), f'{label} needs PNG, JPEG or WebP')
                copies = by_size.setdefault(source.stat().st_size, [])
                for previous in copies:
                    if source != previous and source.read_bytes() == previous.read_bytes():
                        require(shot.get('reuse_reason','').strip(),f'{label} duplicates view {seen[previous]}. State reuse_reason or replace it.')
                copies.append(source)
                if source in seen:
                    require(shot.get('reuse_reason','').strip(),f'{label} repeats view {seen[source]}. State reuse_reason or replace it.')
                seen[source]=n
            else:
                require(plan,f'{label} missing artwork. Use --plan for a labeled text draft only.')
                shot['kind']='text'
            body=' '.join(s for s in (shot['action'].strip(),shot['cue'],shot.get('transition')) if s)
            rows.append([f'{n:02}',lo,hi,title,shot['mode'],shot['camera'],body,shot['change'],shot['carry'],''])
            lines.append(f"{n:02} ({lo}–{hi} | {shot['camera']}) {body}")
    require(end==length*fps,f'Film ends on frame {end}. Need {float(length*fps):g}.')
    shots=[s for scene in scenes for s in scene['shots']]
    if len(takes)==1 and len(rows)==1:
        lines.insert(2,'One unbroken take throughout.')
    elif len(takes)==1:
        lines.insert(2,'One unbroken take. The numbered intervals are phases of the same continuous shot.')
    elif len(takes)==len(rows):
        lines.insert(2,'Each numbered view begins a new shot. Cut forward in the action.')
    elif len(takes)<len(rows):
        pairs=list(zip(shots[1:],shots))
        cuts=[f"{s['id']:02}" for s,prev in pairs if s['take']!=prev['take']]
        follows=[f"{s['id']:02}" for s,prev in pairs if s['take']==prev['take']]
        if len(follows)<len(cuts):
            lines.insert(2,'Continue without a cut into views '+', '.join(follows)+'. All other views begin new shots.')
        else:
            lines.insert(2,'Cut at the start of views '+', '.join(cuts)+'. Continue the same take across all other boundaries.')
    proof=project['proof']
    for k in ('title','lead','test'):
        field(proof,k,'Proof')
    require(1<=len(proof['cards'])<=4,'Use one to four key evidence cards')
    for card in proof['cards']:
        for k in ('title','caption','ref'):
            field(card,k,'Proof card')
        require(card['ref'].isdigit() and 1<=int(card['ref'])<=len(shots),'Proof ref must be a view ID')
        shot=shots[int(card['ref'])-1]
        if card.get('frame'):
            card['source']=frame_file(base,card['frame'])
        elif shot.get('source'):
            card['source']=shot['source']
        else:
            require(plan,'Missing proof image')
    review=project['review']
    require(review.get('source') in ('plan','render'),'Review source must be plan or render')
    if review['source']=='render':
        field(review,'evidence','Review of prior material')
    for k in ('title','summary'):
        field(review,k,'Review')
    require(1<=len(review['rows'])<=6,'Use one to six actionable review rows')
    for row in review['rows']:
        for k in ('time','claim','test'):
            field(row,k,'Review row')
    return rows,shots,'\n\n'.join(lines+[project['sound']])+'\n'

def run(script,*args):
    result = subprocess.run([sys.executable,str(HERE/script),*map(str,args)],capture_output=True, text=True)
    for line in result.stdout.splitlines():
        if not line.startswith('Wrote '):
            print(line)
    if result.returncode:
        raise ValueError(result.stderr.strip() or f'{script} failed')

def write_edits(path, data):
    """Export a frame-based rehearsal list. Use inclusive starts and exclusive ends."""
    entries=[(scene, s) for scene in data['scenes'] for s in scene['shots']]
    fps=data['fps']
    start=0
    with path.open('w',encoding='utf8',newline='') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(['view','scene','rhythm','take','in_frame','out_exclusive','frames',
                         'to_view','boundary','handoff','cue','carry','next_change'])
        for index,(scene,shot) in enumerate(entries):
            nxt=entries[index+1][1] if index+1<len(entries) else None
            how='end' if nxt is None else 'continuous' if nxt['take']==shot['take'] else 'cut'
            stop=start+shot['frames']
            writer.writerow([f"{shot['id']:02}",scene['title'],scene.get('rhythm',''),shot['take'],
                             start,stop,shot['frames'],f"{nxt['id']:02}" if nxt else '',how,
                             shot.get('transition',''),shot['cue'],shot['carry'],nxt['change'] if nxt else ''])
            start=stop
    require(start==fps*Fraction(str(data.get('seconds',45))),'Edit list does not span the film')

def compile_film(args):
    record=args.record.resolve()
    data=json.loads(record.read_text(encoding='utf-8-sig'))
    root=(args.media or record.parent).resolve()
    require('{{' not in json.dumps(data,ensure_ascii=False),'Fill every template field before export')
    rows,shots,master=parse(data,root,args.plan)
    out=args.out.resolve()
    require(not out.exists(),'Choose a new output directory')
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        dest=Path(temp)/'result'
        dest.mkdir()
        (dest/'film.txt').write_text(master,encoding='utf8')
        for s,row in zip(shots,rows):
            if s.get('source'):
                (dest/'frames').mkdir(exist_ok=True)
                name=f"frames/{s['id']:02}"+s['source'].suffix.lower()
                shutil.copyfile(s['source'],dest/name)
                row[-1]=name
        with (dest/'shots.csv').open('w',encoding='utf8',newline='') as f:
            writer=csv.writer(f,lineterminator='\n')
            writer.writerow(board.FIELDS)
            writer.writerows(rows)
        fps, length = data['fps'], data.get('seconds',45)
        write_edits(dest/'edits.csv',data)
        run('check_timeline.py',dest/'film.txt','--fps',fps,'--seconds',length,'--views',len(shots))
        run('board.py',dest/'shots.csv','--fps',fps,'--seconds',length,'--prompt',dest/'film.txt','--strict-content','--html',dest/'timing.html')
        if args.states:
            run('check_states.py',args.states,'--board',dest/'shots.csv')
        if not args.no_pdf:
            from book import render
            render(data,dest/'storyboard.pdf',args.font,args.plan)
        dest.rename(out)
    takes = len(set(s['take'] for s in shots))
    print(f"{len(shots)} views / {len(data['scenes'])} scenes / {takes} take{'s' if takes != 1 else ''}. Saved in {out}")
    print('Inspect the actual art, motion, claims and timing before delivery.')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('record',type=Path,help='UTF-8 film JSON')
    parser.add_argument('--out',required=True,type=Path,help='Fresh directory under the project workspace')
    parser.add_argument('--media',type=Path,help='Base directory of relative artwork paths. Defaults to JSON directory.')
    parser.add_argument('--states',type=Path,help='Also check a state CSV')
    parser.add_argument('--font',type=Path,help='Use a TrueType font with coverage for the project language')
    parser.add_argument('--plan',action='store_true',help='Allow missing artwork and mark document as a draft')
    parser.add_argument('--no-pdf',action='store_true',help='Skip PDF output and ReportLab dependency')
    try:
        compile_film(parser.parse_args())
    except (OSError,ValueError,TypeError,KeyError,AttributeError,ImportError,subprocess.CalledProcessError,ZeroDivisionError) as err:
        parser.error(str(err))

if __name__=='__main__':
    main()
