"""PDF rendering for direct.py. All artwork is placed intact, without cropping."""
from pathlib import Path
from math import ceil
import reportlab
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader

W,H=800,1110
PAPER='#101921'
INK='#fff2dd'
TEXT='#e2eaed'
MUTED='#a9bfcc'
LINE='#344954'
ACCENT='#ffbe77'
MINT='#82d9c9'
STEEL='#93aebc'
MODES={'real':STEEL,'thought':INK,'symbol':ACCENT,'memory':'#d7b3ff','forecast':'#ffd699'}

def register(font):
    fonts=Path(reportlab.__file__).parent/'fonts'
    for name,file in (('Text','Vera.ttf'),('Heavy','VeraBd.ttf')):
        pm.registerFont(TTFont(name,str(font or fonts/file)))

def groups(shots,limit):
    pages=ceil(len(shots)/limit)
    n=ceil(len(shots)/pages)
    return [shots[i:i+n] for i in range(0,len(shots),n)]

def render(d,path,font=None,plan=False):
    register(font)
    c=Canvas(str(path),pagesize=(W,H),pageCompression=1)
    c.setTitle(d['title']+' / Shooting board')
    c.setAuthor('Animation direction')
    ratio=tuple(map(int,d['aspect'].split(':')))
    vertical=ratio[0]/ratio[1]<1.4
    chunks=[(s,g) for s in d['scenes'] for g in groups(s['shots'],4 if vertical else 6)]
    views=[s for scene in d["scenes"] for s in scene["shots"]]
    total=len(chunks)+2
    index=0

    def box(x,y,w,h,ink):
        c.setFillColor(HexColor(ink))
        c.rect(x,H-y-h,w,h,stroke=0,fill=1)

    def label(x,y,t,width,size=11,face='Text',color=TEXT,align='l',floor=8):
        t=str(t)
        missing={ch for ch in t if ord(ch)>127 and ord(ch) not in pm.getFont(face).face.charWidths}
        if missing:
            raise ValueError(f'Choose a TrueType --font covering {sorted(missing)} or use a typesetter for this script')
        w=pm.stringWidth(t,face,size)
        if w>width:
            size*=width/w
        if size<floor-.001:
            raise ValueError('Shorten the PDF label or caption near '+repr(t[:60]))
        c.setFillColor(HexColor(color))
        c.setFont(face,size)
        {'l':c.drawString,'r':c.drawRightString,'c':c.drawCentredString}[align](x,H-y,t)

    def para(x,y,t,w,h,size=12,color=TEXT,face='Text'):
        if not t:
            return
        while size>=9.5:
            lines=[]
            line=''
            tokens=t.split()
            joiner=' '
            if any(pm.stringWidth(word,face,size)>w and any(ord(ch)>0x2fff for ch in word) for word in tokens):
                tokens=list(t)
                joiner=''
            for word in tokens:
                words=(line+joiner+word).strip()
                if line and pm.stringWidth(words,face,size)>w:
                    lines.append(line)
                    line=word
                else:
                    line=words
            lines.append(line)
            if len(lines)*size*1.22<=h and max(pm.stringWidth(line,face,size) for line in lines)<=w:
                for i,line in enumerate(lines):
                    label(x,y+size*(.92+i*1.22),line,w,size,face,color)
                return
            size-=.5
        raise ValueError(f'Shorten page {index} text or choose a compatible font near {t[:48]!r}')

    def image(shot,x,y,w,h):
        box(x,y,w,h,'#091117')
        if not shot.get('source'):
            v=views[int(shot['ref'])-1] if 'ref' in shot else shot
            label(x+14,y+21,'TEXT DRAFT    /    '+v['camera'],w-28,10,'Heavy',MINT,floor=7)
            para(x+14,y+31,v['action'],w-28,(h-40)*.51,13,INK)
            line=y+31+(h-40)*.53
            space=(h-40)*.21
            for i, (head,k) in enumerate([('CHANGE','change'),('CARRY','carry')]):
                yy=line+space*i
                label(x+14,yy+11,head,50,9,'Heavy',ACCENT)
                para(x+70,yy,v[k],w-84,space-1,11.3,TEXT)
            return
        artwork=ImageReader(str(shot['source']))
        iw,ih=artwork.getSize()
        m=min(w/iw,h/ih)
        c.drawImage(artwork,x+(w-iw*m)/2,H-y-h+(h-ih*m)/2,iw*m,ih*m,mask='auto')

    def header(kind,title,sub):
        nonlocal index
        index+=1
        box(0,0,W,H,PAPER)
        label(30,33,d['title'].upper(),272,12,'Heavy',INK)
        label(445,33,kind,265,10,'Text',MUTED,'c')
        label(770,33,f'{index:02}  /  {total:02}',96,11,'Heavy',ACCENT,'r')
        box(30,46,740,1,LINE)
        label(30,87,title.upper(),338,30,'Heavy',INK,floor=13)
        para(389,57,sub,381,42,11.5)

    def finish(note):
        box(30,1066,740,1,LINE)
        label(30,1087,note,505,10,'Text',MUTED)
        label(770,1087,f"{d['aspect']}    /    {d['fps']} FPS    /    {float(d.get('seconds',45)):.2f} S",209,10,'Heavy',ACCENT,'r')
        c.showPage()

    def time(value):
        t=float(value)
        return f'{t:05.2f}' if abs(round(t,2)-t)<1e-8 else f'{t:09.6f}'.rstrip('0')

    def timing(shot):
        return f"{time(shot['start'])} – {time(shot['end'])}"

    for scene,shots in chunks:
        header(f"VIEWS  {shots[0]['id']:02} – {shots[-1]['id']:02}    /    {time(shots[0]['start'])} – {time(shots[-1]['end'])} S",scene['title'],scene['outcome']+' '+scene.get('rhythm',''))
        x=30
        for s in shots:
            wid=s['frames']/sum(q['frames'] for q in shots)*740
            box(x,105,max(.2,wid-1.6),14,MODES.get(s['mode'],MINT))
            if wid>17:
                label(x+wid/2,115,f"{s['id']:02}",wid-2,8.5,'Heavy',PAPER,'c')
            x+=wid
        cols=1 if len(shots)==1 else 2
        nrows=ceil(len(shots)/cols)
        width=(740-16*(cols-1))/cols
        stride=929/nrows
        for i,s in enumerate(shots):
            x=30+(i%cols)*(width+16)
            y=132+(i//cols)*stride
            h=stride-104
            if nrows<3 and s.get('source'):
                h=min(stride-117,max(width*ratio[1]/ratio[0],stride*.73))
            image(s,x,y,width,h)
            y+=h+6
            box(x,y,25,15,MODES.get(s['mode'],MINT))
            label(x+12.5,y+11,f"{s['id']:02}",23,9,'Heavy',PAPER,'c')
            label(x+32,y+11,timing(s),114,10,'Text',MUTED)
            tag='  /  '.join((s['take'],s['mode'],s['kind'])).upper()
            label(x+149,y+11,tag,width-211,8.5,'Heavy',MINT,'l',7)
            label(x+width,y+11,str(s['frames'])+' FR',58,10,'Text',MUTED,'r')
            label(x,y+36,s['title'],width,17.5,'Heavy',INK,floor=12)
            if s.get('transition'):
                body=' '.join(t for t in (s['caption'],s['cue']) if t)
                para(x,y+40,body,width,29,11.3)
                lead='END' if s is views[-1] else ('STAY' if views[s['id']]['take']==s['take'] else 'CUT')
                label(x,y+80,lead,31,9,'Heavy',MINT)
                para(x+34,y+70,s['transition'],width-34,25,10,ACCENT)
            else:
                para(x,y+41,s['caption'],width,30,11.7)
                if s['cue']:
                    para(x,y+71,s['cue'],width,21,10.8,ACCENT)
        note='TEXT DRAFT   /   Artwork pending' if plan else 'Bar width follows duration. Each panel shows take, mode and image type.'
        finish(note)
    p=d['proof']
    header('CONTINUITY   /   EVIDENCE',p['title'],p['lead'])
    cols=1 if len(p['cards'])==1 else 2
    stride=737/ceil(len(p['cards'])/cols)
    width=(740-(cols-1)*16)/cols
    for i,card in enumerate(p['cards']):
        x=30+(i%cols)*(width+16)
        y=114+(i//cols)*stride
        h=stride-121
        image(card,x,y,width,h)
        label(x,y+h+24,'VIEW '+card['ref'].zfill(2),65,10,'Heavy',ACCENT)
        label(x+73,y+h+24,card['title'],width-73,15,'Heavy',INK,floor=10)
        para(x,y+h+34,card['caption'],width,70,12)
    box(30,857,740,1,LINE)
    label(30,895,'THE DECISIVE TEST',730,12,'Heavy',MINT)
    para(30,912,p['test'],724,135,16,INK)
    finish('Staging diagrams and annotations stay outside the film.')
    r=d['review']
    prior=r['source']=='render'
    header('REVIEW   /   PRIOR MATERIAL' if prior else 'REVIEW   /   FIRST RENDER',r['title'],
           r['evidence'] if prior else 'Planned acceptance checks. Render, motion and sound still to be verified.')
    for x,v in [(30,'WHEN'),(145,'EVIDENCE' if prior else 'WHAT SHOULD READ'),(464,'WHAT TO TEST')]:
        label(x,137,v,284,10,'Heavy',ACCENT if x<450 else MINT)
    stride=min(178,695/len(r['rows']))
    for i,row in enumerate(r['rows']):
        y=151+i*stride
        box(30,y,740,1,LINE)
        label(30,y+27,row['time'],103,11,'Heavy',ACCENT)
        para(145,y+15,row['claim'],293,stride-24,13,INK,'Heavy')
        para(464,y+15,row['test'],306,stride-24,12.5)
    y=min(852,173+len(r['rows'])*stride)
    box(30,y,740,2,ACCENT)
    label(30,y+38,'PRIORITY FOR THE NEXT CUT' if prior else 'HOW TO JUDGE THE FILM',720,12,'Heavy',MINT)
    para(30,y+55,r['summary'],724,145,16,INK)
    finish(d['subtitle'])
    c.save()
