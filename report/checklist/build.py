# /// script
# requires-python = ">=3.12"
# dependencies = ["reportlab==5.2.0", "pymupdf==1.28.2"]
# ///
"""Typeset the short article and its technical companion from the two Markdown files."""
from argparse import ArgumentParser
from html import escape
import json
from pathlib import Path
import posixpath
import re

import pymupdf as fitz
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

BASE = Path(__file__).resolve().parent
STUDY = json.loads((BASE/'results/study.json').read_text())['test']['b3']
AUDIT = json.loads((BASE/'results/audit.json').read_text())['test']['count']
TOY = json.loads((BASE/'results/trace.json').read_text())['sorting_toy']
REPO = 'https://github.com/Flecart/swarmharm-monitor-loop/blob/main/'
W, H = A4
L, U = 52, W-104
ink, muted, green, rust = '#162D3A', '#425B6A', '#006457', '#99341F'
line, mint, pale, paper, warm = '#CAD8DC', '#DEEFE7', '#F0F5F7', '#FFFFFF', '#FCEBDC'

# First-column headings identify tables in EVIDENCE.md. The column proportions
# give short numbers less space than labels without reducing the body font.
WIDTHS = {
    'Place': [29, 15, 15, 41],
    'Question limit': [23, 18, 19, 18, 22],
    'Data': [23, 16, 20, 19, 22],
    'Method': [25, 12, 12, 12, 18, 21],
    'Yes answers': [22, 16, 18, 44],
    'Group by room': [37, 13, 19, 31],
    'Minimum': [19, 28, 29, 24],
    'Places still': [23, 23, 31, 23],
    'Forms matching': [31, 17, 18, 23, 11],
    'After which': [19, 17, 14, 17, 13, 20],
    'Split': [20, 13, 15, 17, 21, 14],
}


def box(x, y, w, h, color):
    pdf.setFillColor(colors.HexColor(color))
    pdf.rect(x, y, w, h, fill=1, stroke=0)


def label(x, y, text, size=10, color=green, font='Helvetica-Bold', align='left'):
    pdf.setFont(font, size)
    pdf.setFillColor(colors.HexColor(color))
    {'left': pdf.drawString, 'center': pdf.drawCentredString,
     'right': pdf.drawRightString}[align](x, y, text)


def local(path):
    return REPO + posixpath.normpath('report/checklist/' + path)


def inline(raw):
    def url(match):
        title, link = match.groups()
        if not link.startswith('https://'):
            assert (BASE / link.split('#')[0]).exists(), link
            link = local(link)
        urls.add(link)
        return f'<link href="{link}" color="{green}"><u>{title}</u></link>'
    s = re.sub(r'\\\((\w+)\\\)', r'<i>\1</i>', escape(raw))
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'\*([^*]+?)\*', r'<i>\1</i>', s)
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', url, s)


def para(txt, w, size, leading, color=ink, font='Times-Roman'):
    p = Paragraph(inline(txt), ParagraphStyle('p', fontName=font, fontSize=size,
                  leading=leading, textColor=colors.HexColor(color), splitLongWords=False))
    p.wrap(w, H)
    return p


def icon(which, x, y):
    """Simple line drawings. In particular distinguish the two chair labels."""
    pdf.saveState()
    pdf.translate(x, y)
    pdf.setLineWidth(1.25)
    pdf.setStrokeColor(colors.HexColor(ink))
    pdf.setLineJoin(1)
    pdf.setLineCap(1)

    def block(left, bottom, w, h, radius=1.5, shade='#FBFCF9'):
        pdf.setFillColor(colors.HexColor(shade))
        pdf.roundRect(left, bottom, w, h, radius, stroke=1, fill=1)

    if which in ('sofa', 'sofa_chair'):
        a = 14 if which == 'sofa' else 9
        for s in (-1, 1):
            pdf.line(s*(a-1), -5, s*(a-1), -8)
        block(-a, -2, 2*a, 10 if a == 14 else 12, 3.5, '#CBDFDB')
        if a == 14:
            pdf.line(0, 0, 0, 8)
        block(-a, -6, 2*a, 6, 2)
        for left in (-a-3, a-2):
            block(left, -6, 5, 10, 2, '#CBDFDB')
    elif which == 'chair':
        for s in (-1, 1):
            pdf.line(s*6, -8, s*6, 7)
        block(-7, 4, 14, 5, 1, '#F5CE96')
        block(-8, -2, 16, 3, 1, '#F5CE96')
    elif which == 'coffee_table':
        for s in (-1, 1):
            pdf.line(s*11, -1, s*12, -7)
        block(-16, -1, 32, 4, 1, '#F5CE96')
        block(-7, 3, 10, 3, 0.6)
    else:
        block(-11, -3, 4, 11, 0.4, '#F5CE96')
        block(-7, -3, 4, 13, 0.4, '#CBDFDB')
        block(-3, -3, 4, 9, 0.4)
        block(5, -3, 7, 7, 0.8, '#CBDFDB')
        block(-15, -6, 30, 3, 0.6, '#F5CE96')
        for s in (-1, 1):
            pdf.line(s*10, -6, s*10, -8)
    pdf.restoreState()


def figure(name, y, n, draw):
    h = {'answers': 220, 'gain': 143, 'stops': 129}[name]
    if not draw:
        return h
    charts[name] = (n-1, fitz.Rect(L, H-y, L+U, H-y+h))
    box(L, y-h, U, h, paper)
    if name == 'answers':
        box(L, y-32, U, 32, ink)
        xa, xb = L+U*.72, L+U*.905
        label(L+15, y-21, 'What the program saw and what stayed hidden', 11.6, paper)
        for x, form in ((xa, 'Form A'), (xb, 'Form B')):
            label(x, y-21, form, 12, paper, align='center')
        rows = [('sofa', 'Sofa'), ('shelf', 'Shelf'), ('coffee_table', 'Coffee table'),
                ('chair', 'Ordinary chair'), ('sofa_chair', 'Armchair')]
        assert [r[0] for r in rows[:3]] == TOY['records']['1']['adaptive']
        for i, (q, place) in enumerate(rows):
            t = y-32-37*i-18.5 - (3 if i >= 3 else 0)
            if i == 3:
                box(L, t+18.5, U, 3, paper)
            box(L, t-18.5, U, 37, pale if i < 3 else warm)
            if i in (0, 3):
                label(L+15, t-4, 'Asked' if i == 0 else 'Hidden', 12, muted if not i else rust)
            icon(q, L+105, t)
            label(L+136, t-4, place, 13, ink, 'Helvetica')
            for x, slot in ((xa, '4'), (xb, '1')):
                yes = TOY['records'][slot]['ranks'][q] > 0
                if i == 4 and yes:
                    box(x-26, t-12, 52, 24, rust)
                color = paper if i == 4 and yes else green if yes else ink
                label(x, t-4, 'Yes' if yes else 'No', 13, color,
                      'Helvetica-Bold' if yes else 'Helvetica', 'center')
    elif name == 'gain':
        box(L, y-h, U, h, pale)
        label(L+15, y-23, 'Total yes answers across all test forms', 12.5, ink)
        values = [('Random choice', STUDY['random_count'], '#8DA4B0'),
                  ('Checklist', STUDY['fixed'], ink), ('Adaptive program', STUDY['count'], green)]
        width = U - 232
        for i, (caption, count, col) in enumerate(values):
            t = y-48-28*i
            label(L+15, t-4, caption, 12, ink, 'Helvetica')
            box(L+141, t-6, width*count/max(STUDY['fixed'], STUDY['count']), 12, col)
            label(L+U-15, t-4, f'{count:,.0f}', 13, ink, align='right')
        label(L+15, y-h+12, 'For random choice, we show the average over all possible draws, rounded.',
              10.5, muted, 'Helvetica')
    else:
        total = AUDIT['cases']['open']
        cells = AUDIT['open_stops']['1']
        stops, misses = cells['closed'], cells['false']
        box(L, y-h, U, h, pale)
        rows = [(f'{total:,} test forms had places the program hadn’t asked about', total-stops, stops,
                 'left open', 'called complete', '#A9BEC7', ink),
                (f'Of the {stops:,} lists the program called complete, {misses:,} missed a tidy place', stops-misses, misses,
                 'really were complete', 'missed at least one', green, rust)]
        for i, (caption, a, b, left, right, c1, c2) in enumerate(rows):
            t = y-18-60*i
            label(L+15, t, caption, 12, ink)
            w = (U-30)*a/(a+b)
            box(L+15, t-19, w, 11, c1)
            box(L+15+w, t-19, U-30-w, 11, c2)
            label(L+15, t-35, f'{a:,} {left}', 11.5, muted, 'Helvetica')
            label(L+U-15, t-35, f'{b:,} {right}', 11.5, c2, align='right')
    return h


def table(lines, top, size, draw):
    rows = [[x.strip() for x in s.strip('|').split('|')] for s in lines if not s.startswith('|---')]
    weights = WIDTHS[max((k for k in WIDTHS if rows[0][0].startswith(k)), key=len)]
    assert len(weights) == len(rows[0]) and sum(weights) == 100
    widths = [v*U/100 for v in weights]
    y = top
    for i, row in enumerate(rows):
        ps = [para(s, w-12, min(size*.85, 10.5), min(size*1.04, 12.9), paper if i == 0 else ink,
                   'Helvetica-Bold' if i == 0 or j == 0 else 'Helvetica')
              for j, (s, w) in enumerate(zip(row, widths, strict=True))]
        height = max(p.height for p in ps)+10
        if draw:
            box(L, y-height, U, height, ink if i == 0 else mint if i % 2 else pale)
            x = L
            for p, w in zip(ps, widths):
                p.drawOn(pdf, x+6, y-height+(height-p.height)/2+1)
                x += w
        y -= height
    return top-y


def frame(n, title, pages, short):
    pdf.bookmarkPage(f'p{n}')
    pdf.addOutlineEntry(title, f'p{n}')
    box(0, 0, W, H, paper)
    label(L, H-42, 'HOUSEKEEP', 10, green)
    label(L+80, H-42, 'Survey study' if short else 'Methods and evidence', 10, muted, 'Helvetica')
    label(W-L, H-42, '1 January 2027', 10, muted, 'Helvetica', 'right')
    box(L, H-53, U, 1.1, green)
    box(L, 46, U, .8, line)
    text, url = ('Methods, checks and sources', 'EVIDENCE.md') if short else ('Read the short report', 'README.md')
    label(L, 28, text, 10, green)
    pdf.linkURL(local(url), (L, 24, L+stringWidth(text, 'Helvetica-Bold', 10), 39))
    urls.add(local(url))
    label(W-L, 28, f'{n}   /   {pages}', 10.5, muted, 'Helvetica', 'right')


def layout(section, n, pages, size, draw, short):
    title, *rest = section.strip().split('\n')
    title = title.removeprefix('# ')
    if n == 1:  # Skip the Markdown navigation bar. The PDF has bookmarks and footers.
        rest = rest[2:]
    top = H-74
    title_size = min(36 if short else 28, U*20/stringWidth(title, 'Times-Bold', 20))
    if draw:
        frame(n, title, pages, short)
        label(L, top-title_size*.73, title, title_size, ink, 'Times-Bold')
    top -= title_size + (11 if short else 6)
    gap = size * (.84 if short else .76)
    for block in '\n'.join(rest).strip().split('\n\n'):
        block = block.strip()
        if block.startswith('|'):
            top -= table(block.splitlines(), top, size, draw)
        elif block.startswith('!['):
            top -= figure(re.search(r'figures/(\w+)\.png', block)[1], top, n, draw)
        elif block.startswith('```'):
            commands = block.splitlines()[1:-1]
            h = 16+len(commands)*13
            if draw:
                box(L, top-h, U, h, ink)
                for i, cmd in enumerate(commands):
                    label(L+12, top-18-i*13, cmd, 9.5, paper, 'Courier')
            top -= h
        elif block.startswith('\\['):
            if draw:
                box(L, top-40, U, 40, mint)
                label(W/2, top-24, r'c(S, F)  =  |S|  +  hit( { T \ S : T in F and T strictly contains S } )',
                      13.5, green, 'Times-Bold', 'center')
            top -= 40
        elif block.startswith('### '):
            fs = 19 if short else 16
            assert stringWidth(block[4:], 'Times-Bold', fs) <= U
            if draw:
                label(L, top-fs*.86, block[4:], fs, green, 'Times-Bold')
            top -= fs*1.08
        else:
            p = para(block, U, size, size*(1.34 if short else 1.28))
            top -= p.height
            if draw:
                p.drawOn(pdf, L, top)
        top -= gap
    if draw:
        pdf.showPage()
    return top + gap


def build(source, dest, short, preview):
    global pdf, urls, charts
    urls, charts = set(), {}
    path = BASE/dest
    sections = (BASE/source).read_text().split('\n## ')
    pdf = Canvas(str(path), pagesize=A4, invariant=1, pageCompression=1)
    pdf.setTitle('Where else could the toy go?' + ('' if short else ' | Methods and evidence'))
    pdf.setSubject('When a checklist helps and when a list of tidy places is incomplete')
    pdf.setAuthor('Automated specification discovery')
    for n, section in enumerate(sections, 1):
        size = 15.1 if short else 13.0
        while layout(section, n, len(sections), size, False, short) < 61:
            size = round(size-.1, 2)
            assert size >= (12.7 if short else 10.5), (source, n, size)
        floor = layout(section, n, len(sections), size, True, short)
        print(f'{dest} {n:02d}: {size:.1f} pt; bottom margin {floor:.1f} pt')
    pdf.save()
    with fitz.open(path) as doc:
        assert len(doc) == len(sections) == len(doc.get_toc())
        links = {a['uri'] for p in doc for a in p.get_links() if 'uri' in a}
        assert urls == links, (urls-links, links-urls)
        for name, (i, rect) in charts.items():
            doc[i].get_pixmap(matrix=fitz.Matrix(2.4, 2.4), clip=rect).save(BASE/'figures'/(name+'.png'))
        for p in doc:
            assert '\ufffd' not in p.get_text() and '\u25a0' not in p.get_text(), p.number
            assert all(w[0] > L-2 and w[2] < W-L+2 for w in p.get_text('words')), p.number
            if preview:
                folder = BASE/'_input'/'preview'
                folder.mkdir(parents=True, exist_ok=True)
                p.get_pixmap(matrix=fitz.Matrix(1.4, 1.4)).save(folder/f'{path.stem}-{p.number+1}.png')
        print(f'{len(links)} unique links, {len(charts)} charts, {len(doc)} pages')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--preview', action='store_true', help='also render pages under _input/preview/')
    args = parser.parse_args()
    build('README.md', 'report.pdf', True, args.preview)
    build('EVIDENCE.md', 'evidence.pdf', False, args.preview)
