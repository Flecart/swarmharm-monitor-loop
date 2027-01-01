# /// script
# requires-python = ">=3.12"
# dependencies = ["reportlab==5.2.0", "pymupdf==1.28.2"]
# ///
"""Typeset the linked report and export its three data graphics for Markdown."""
from html import escape
import json
from pathlib import Path
import posixpath
import re

import pymupdf as fitz
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.platypus import Paragraph

BASE = Path(__file__).resolve().parent
report = (BASE/'README.md').read_text()
study = json.loads((BASE/'results/study.json').read_text())
audit = json.loads((BASE/'results/audit.json').read_text())
sections = report.split('\n## ')
labels = ['The question', 'Data and scope', 'Theoretical control', 'Primary comparison',
          'Secondary comparison', 'Exploratory audit', 'Certificate cost', 'Exploratory audit',
          'Exploratory audit', 'Related work', 'Limits and next test', 'Methods and artifacts']
assert len(labels) == len(sections)
repo = 'https://github.com/Flecart/swarmharm-monitor-loop/blob/main/'
W,H = A4
L, U = 44, W-88
ink, muted, green, rust = '#162C3C', '#435D71', '#006451', '#A13B22'
line, mint, pale, paper, warm = '#CBD9D8', '#E7F4EE', '#F0F4F7', '#FFFEFB', '#FBEFE4'
path = BASE/'report.pdf'
pdf = Canvas(str(path), pagesize=A4, invariant=1, pageCompression=1)
pdf.setTitle('What three yeses leave out')
pdf.setSubject('When to stop asking about an unwritten rule: a Housekeep replay')
pdf.setAuthor('Automated specification discovery | Research report')
charts = {}
urls = set()


def box(x, y, w, h, color):
    pdf.setFillColor(colors.HexColor(color))
    pdf.rect(x, y, w, h, fill=1, stroke=0)


def label(x, y, text, size=9, color=green, font='Helvetica-Bold', align='left'):
    pdf.setFont(font, size)
    pdf.setFillColor(colors.HexColor(color))
    {'left': pdf.drawString, 'center': pdf.drawCentredString, 'right': pdf.drawRightString}[align](x, y, text)


def connector(x, y, a, b, color=muted):
    pdf.setStrokeColor(colors.HexColor(color))
    pdf.setLineWidth(1)
    pdf.line(x,y,a,b)


def inline(raw):
    def url(match):
        title, link = match.groups()
        if not link.startswith('https://'):
            assert (BASE / link.split('#')[0]).exists(), link
            link = repo + posixpath.normpath('report/checklist/'+link)
        urls.add(link)
        return f'<link href="{link}" color="{green}"><b>{title}</b></link>'
    s = re.sub(r'\\\((\w+)\\\)', r'<i>\1</i>', escape(raw))
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'\*([^*]+?)\*', r'<i>\1</i>', s)
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', url, s)


def para(txt, w, size, leading, color=ink, font='Helvetica'):
    p = Paragraph(inline(txt), ParagraphStyle('p', fontName=font, fontSize=size, leading=leading,
                  textColor=colors.HexColor(color), splitLongWords=False))
    p.wrap(w,H)
    return p


def figure(name, y, n, draw):
    h = {'branch':112, 'gain':119, 'stops':115}[name]
    if not draw:
        return h
    charts[name] = (n-1, fitz.Rect(L,H-y,L+U,H-y+h))
    box(L,y-h,U,h,pale)
    if name == 'branch':
        for k, caption in enumerate(('FIND ONE  /  STOP ON YES','COUNT MORE  /  KEEP ASKING')):
            x = L+14+k*(U/2)
            label(x,y-18,caption,8.5)
            mid = y-67
            for t, txt, col, fill in [(mid+20,'Yes',green,mint),(mid-20,'No',rust,warm)]:
                connector(x+50,mid,x+104,t)
                label(x+81,t+(-1 if txt=='Yes' else -5),txt,9,col,align='center')
                box(x+104,t-13,109,26,fill if k or txt=='No' else ink)
                action = 'Ask B' if txt=='Yes' and k else 'Stop' if txt=='Yes' else 'Ask C'
                label(x+158,t-3.5,action,10.5,ink if k or txt=='No' else paper,align='center')
            box(x,mid-13,50,26,green)
            label(x+25,mid-3,'Ask A',10,paper,align='center')
        box(W/2,y-h+10,1,h-20,line)
    elif name == 'gain':
        label(L+14,y-17,'EXTRA CONFIRMATIONS PER 100 RESPONSES   /   THREE QUESTIONS',8.5)
        x0, scale = L+144, 43
        for i,k in enumerate(('train','val','test')):
            row = study[k]['b3']
            d = row['difference'] * 100 / row['n']
            t = y-37-23*i
            label(L+14,t-3,['Training','Validation','Test'][i],10,ink)
            col = green if d>0 else rust
            box(min(x0,x0+d*scale),t-4,abs(d)*scale,8,col)
            label(L+U-14,t-3,f'{d:+.2f}',10,col,align='right')
            if k == 'test':
                a,b = [x0+v*100*scale for v in row['difference_stats']['interval']]
                connector(a,t,b,t,ink)
                for x in (a,b):
                    connector(x,t-6,x,t+6,ink)
        connector(x0,y-24,x0,y-95,muted)
        label(L+14,y-108,'Zero = checklist. The line on the test bar spans the paired 95% object-bootstrap interval.',9,muted,'Helvetica')
    else:
        r = audit['test']['count']
        cells = r['open_stops']['1']
        total, stops, misses = r['cases']['open'], cells['closed'], cells['false']
        for i,(caption, a, b, left, right) in enumerate([
                ('ALL OPEN MENUS',total-stops,stops,'deferred','stopped'),
                ('ONLY STOPS',stops-misses,misses,'complete','missed an option')]):
            t = y-19-52*i
            label(L+14,t,caption,8.5)
            label(L+U-14,t,f'{a:,} {left}     /     {b:,} {right}',9.7,ink,align='right')
            width = (U-28)*a/(a+b)
            box(L+14,t-24,width,14,line if i==0 else green)
            box(L+14+width,t-24,U-28-width,14,ink if i==0 else rust)
    return h


def table(lines, top, size, draw):
    rows = [[x.strip() for x in l.strip('|').split('|')] for l in lines if not l.startswith('|---')]
    if rows[0][0].startswith('Backpack'):
        weights = [.40,.30,.30]
    elif rows[0][0].startswith('Object split'):
        weights = [.19,.105,.13,.245,.21,.12]
    elif rows[0][0].startswith('Test responses'):
        weights = [.63,.18,.19]
    elif rows[0][0].startswith('Test policy'):
        weights = [.36,.13,.13,.13,.25]
    elif rows[0][0].startswith('Budget'):
        weights = [.18,.23,.17,.16,.26]
    elif rows[0][0].startswith('Minimum'):
        weights = [.29,.25,.25,.21]
    elif rows[0][0].startswith('Split'):
        weights = [.18,.21,.14,.15,.20,.12]
    else:
        weights = [.21,.15,.27,.15,.22]
    widths = [v*U for v in weights]
    assert len(widths) == len(rows[0]) and abs(sum(weights)-1)<1e-6
    y=top
    for i, row in enumerate(rows):
        ps = [para(s, w-12, min(size*.9,10), min(size*1.14,12), paper if i==0 else ink,
                   'Helvetica-Bold' if i==0 or j==0 else 'Helvetica') for j,(s,w) in enumerate(zip(row,widths,strict=True))]
        height = max(p.height for p in ps)+10
        if draw:
            box(L,y-height,U,height,ink if i==0 else mint if i%2 else pale)
            x=L
            for p,w in zip(ps,widths):
                p.drawOn(pdf,x+6,y-height+(height-p.height)/2+1)
                x+=w
        y-=height
    return top-y


def layout(section, n, size, draw):
    title, *rest = section.strip().split('\n')
    title = title.removeprefix('# ')
    if n==1:
        rest = [t for t in rest if not t.startswith('[Illustrated')]
    top = H-75
    if draw:
        pdf.bookmarkPage(f'p{n}')
        pdf.addOutlineEntry(title,f'p{n}')
        box(0,0,W,H,paper)
        box(L,H-34,U,3,green if n<6 or n>9 else rust)
        label(L,H-51,'SPECIFICATION DISCOVERY     /     '+labels[n-1].upper(),8.8)
        label(W-L,H-51,'01 JAN 2027',8.8,muted,align='right')
        box(L,43,U,.75,line)
        label(L,27,'HOUSEKEEP    /    REPLAY STUDY',8.2,green)
        label(L+152,27,'Green links in the text open sources and artifacts.',8.4,muted,'Helvetica')
        label(W-L,27,f'{n:02d}    /    {len(labels):02d}',8.5,ink,align='right')
    title_size = min(34 if n==1 else 28, U*20/stringWidth(title,'Times-Bold',20))
    if draw:
        label(L,top-title_size*.73,title,title_size,ink,'Times-Bold')
    top -= title_size + 8
    for block in '\n'.join(rest).strip().split('\n\n'):
        block=block.strip()
        if block.startswith('|'):
            top-=table(block.splitlines(),top,size,draw)
        elif block.startswith('!['):
            top-=figure(re.search(r'figures/(\w+)\.png',block)[1],top,n,draw)
        elif block.startswith('```'):
            commands = block.splitlines()[1:-1]
            h=16+len(commands)*13
            if draw:
                box(L,top-h,U,h,ink)
                for i,cmd in enumerate(commands):
                    label(L+12,top-18-i*13,cmd,9.3,paper,'Courier')
            top-=h
        elif block.startswith('\\['):
            if draw:
                box(L,top-44,U,44,mint)
                label(W/2,top-18,r'c(S, F)  =  |S|  +  hit( { T \ S : T in F and T strictly contains S } )',13,green,'Times-Bold',align='center')
                label(W/2,top-33,'The negative questions must hit the extra locations of every rival that contains the target.',9,muted,'Helvetica',align='center')
            top-=44
        elif block.startswith('### '):
            if draw:
                label(L,top-14,block[4:],15,green,'Times-Bold')
            top-=18
        else:
            callout=block.startswith('> ')
            extra=14 if callout else 0
            p=para(block.removeprefix('> '),U-2*extra,size+(.25 if callout else 0),size*1.37,
                   ink,'Helvetica')
            top-=p.height + (20 if callout else 0)
            if draw:
                if callout:
                    box(L,top,U,p.height+20,mint)
                    box(L,top,3,p.height+20,green)
                p.drawOn(pdf,L+extra,top+(11 if callout else 0))
        top-=size*.90
    if draw:
        pdf.showPage()
    return top + size*.90


for n,section in enumerate(sections,1):
    size=11.8
    while layout(section,n,size,False)<57:
        size=round(size-.1,2)
        assert size>=9.3,(n,size)
    floor=layout(section,n,size,True)
    print(f'Page {n:02d}: {size:.1f} pt; bottom margin {floor:.1f} pt')
pdf.save()
fig=BASE/'figures'
fig.mkdir(exist_ok=True)
with fitz.open(path) as doc:
    assert len(doc)==len(labels)==len(doc.get_toc())
    links={l['uri'] for p in doc for l in p.get_links() if 'uri' in l}
    assert urls==links,(urls-links,links-urls)
    for name,(i,rect) in charts.items():
        doc[i].get_pixmap(matrix=fitz.Matrix(2.4,2.4),clip=rect).save(fig/(name+'.png'))
    for p in doc:
        assert '\ufffd' not in p.get_text() and '\u25a0' not in p.get_text()
        assert all(w[0]>L-2 and w[2]<W-L+2 for w in p.get_text('words')),p.number
    print(f'{len(links)} unique links, {len(charts)} charts, {len(doc)} pages')
