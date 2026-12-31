# /// script
# requires-python = ">=3.12"
# dependencies = ["reportlab==5.2.0", "bibtexparser==1.4.4", "pymupdf==1.28.2"]
# ///
"""Run `uv run report/literature/build.py` to typeset the review and check citations."""
from pathlib import Path
from html import escape
import re
import bibtexparser
from bibtexparser.latexenc import latex_to_unicode
import pymupdf
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

BASE = Path(__file__).parent
read = lambda file: (BASE / file).read_text(encoding='utf-8')
refs = bibtexparser.loads(read('sources.bib')).entries
review = read('README.md')
parts = review.split('\n---\n')[0].split('\n## ')[1:]
assert len(parts) == 7 and len(refs) == 42
assert len(set(e['ID'] for e in refs)) == len(refs)
assert len(set(e.get('doi', e.get('url')) for e in refs)) == len(refs)
keys = {k for group in re.findall(r'\\cite\{(.*?)\}', read('opening.tex')) for k in group.split(',')}
assert keys <= {e['ID'] for e in refs}
cover = ['The argument', 'Closest comparisons', 'Evidence and limits', 'Manuscript draft', 'Proposed follow-up', 'Hypotheses', 'Search notes']
groups = ['How tests become agreements', 'How a missing decision comes to light', 'How to choose the next example', 'When several answers fit', 'How to check a specification', 'What changes after a repair', 'How coding assistants clarify intent']
short = {'IEEE Transactions on Software Engineering':'IEEE TSE','ACM Transactions on Software Engineering and Methodology':'ACM TOSEM','International Conference on Software Engineering':'ICSE','IEEE/ACM International Conference on Automated Software Engineering':'ASE','IEEE International Requirements Engineering Conference':'IEEE RE','International Conference on Machine Learning':'ICML','IEEE Transactions on Information Theory':'IEEE TIT','ACM/IEEE International Conference on Human-Robot Interaction':'HRI','Journal of Machine Learning Research':'JMLR','Joint Meeting on Foundations of Software Engineering':'ESEC/FSE','International Symposium on Software Testing and Analysis':'ISSTA','USENIX Symposium on Operating Systems Design and Implementation':'OSDI','Proceedings of the ACM on Programming Languages':'PACMPL / PLDI','International Workshop on Models and Evolution (ME 2010)':'Models and Evolution','Conference on Empirical Methods in Natural Language Processing':'EMNLP','Proceedings of the ACM on Software Engineering':'PACMSE / FSE','International Conference on Learning Representations':'ICLR','Findings of the Association for Computational Linguistics: EMNLP':'Findings of EMNLP'}


def info(e):
    authors = [latex_to_unicode(a.split(',')[0] if ',' in a else a.split()[-1]) for a in e['author'].split(' and ')]
    who = ' and '.join(authors) if len(authors) <= 2 else authors[0]+' et al.'
    venue = e.get('journal') or e.get('booktitle') or 'Preprint '+e['eprint']
    doi = 'https://doi.org/'+e['doi'] if 'doi' in e else None
    return (who, short.get(venue, venue), latex_to_unicode(e['title']), doi, e.get('url') or doi)


# Use the same destinations for the in-text Markdown links, index and PDF.
index, definitions = [], []
md = ['# Annotated reading list', '', '[Synthesis and scope](README.md) · [PDF](review.pdf) · [Bibliography](sources.bib)', '', 'Evidence labels describe what was consulted, not the quality of the work. **Text** means selected passages; **Record** is bibliographic or indexed context only. Each comment combines a summary and our interpretation. See the review for limits.']
for i, e in enumerate(refs):
    if i % 6 == 0:
        md.extend(['', '## '+groups[i//6]])
        index.extend(['', '### '+groups[i//6], ''])
    who, venue, title, doi, url = info(e)
    index.append(f'{i+1}. [{title}][{i+1}] — {who} ({e["year"]})')
    definitions.append(f'[{i+1}]: {url}')
    alt = ' · [DOI]('+doi+')' if doi and doi != url else ''
    md.extend(['', f"**{i+1}. {who} ({e['year']}).** [{title}]({url}). {venue}{alt} · {e['basis']}", '', e['annote']])
(BASE / 'reading-list.md').write_text('\n'.join(md)+'\n', encoding='utf-8')
start = '<!-- BEGIN paper links generated from sources.bib -->'
end = '<!-- END paper links -->'
assert review.count(start) == review.count(end) == 1
before, after = review.split(start)[0], review.split(end)[1]
updated = before + '\n'.join([start, *index, '', *definitions, '', end]) + after
if review != updated:
    (BASE / 'README.md').write_text(updated, encoding='utf-8')

W,H = A4
L, U = 45, W-90
ink, teal, brick, grey = '#142C3B','#006857','#93401F','#466072'
cream, mint, sand, hair = '#FFFEFB', '#EDF5F1', '#FFF1E4','#CBDAD6'
pdf = BASE / 'review.pdf'
c = Canvas(str(pdf), pagesize=A4, invariant=1)
c.setTitle('When should a test become a requirement?')
c.setAuthor('Specification discovery | Research notes')

def rect(x,y,w,h,colour):
    c.setFillColor(colors.HexColor(colour)); c.rect(x,y,w,h,stroke=0,fill=1)

def label(x,y,t,size=9,col=teal,font='Helvetica-Bold',right=False):
    c.setFillColor(colors.HexColor(col)); c.setFont(font,size)
    (c.drawRightString if right else c.drawString)(x,y,t)

def text(s):
    s = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', escape(s))
    def link(m):
        n = int(m[1]); assert 1 <= n <= len(refs)
        return f'<link href="#source{n}" color="{teal}"><b>[{n}]</b></link>'
    # The PDF keeps numbered jumps to the annotated entries, not Markdown syntax.
    s = re.sub(r'\[([^\[\]]+)\]\[(\d+)\]', r'\1 [\2]', s)
    return re.sub(r'\[(\d+)\]', link, s)

def para(txt,w,sz,ld,font='Helvetica',col=ink):
    p = Paragraph(txt, ParagraphStyle('p',fontName=font,textColor=colors.HexColor(col),fontSize=sz,leading=ld,splitLongWords=False))
    return p,p.wrap(w,H)[1]

def put(p,x,top):
    p.drawOn(c,x,top-p.height)
    return top-p.height

def frame(n,cat,name):
    c.bookmarkPage(f'p{n}'); c.addOutlineEntry(name,f'p{n}')
    rect(0,0,W,H,cream);rect(L,H-35,U,3,teal)
    label(L,H-54,'SPECIFICATION DISCOVERY    /    '+cat.upper(),9)
    label(W-L,H-54,'31 DEC 2026',9,grey,right=True)
    rect(L,43,U,0.65,hair)
    label(L,27,'LITERATURE REVIEW     /     '+('Select a reference number to open the reading list.' if n<=len(parts) else 'Select a title to open its source.'),8.4,grey,'Helvetica')
    label(W-L,27,f'{n:02d}   /   {len(parts)+len(groups)}',8.5,teal,right=True)


def render(section, n, s, draw):
    title,*lines=section.strip().split('\n')
    if n==1: title='When should a test become a requirement?'
    y=H-79
    p,h=para(text(title),U,30 if n==1 else 26,33 if n==1 else 29,'Times-Bold')
    if draw: put(p,L,y)
    y-=h+14
    for line in (line.strip() for line in lines if line.strip()):
        if line.startswith('| ---'): continue
        if line.startswith('|'):
            vals = [v.strip() for v in line.strip('|').split('|')]
            widths = [U*0.42,U*0.29,U*0.29] if len(vals)==3 else [U*0.41,U*0.59]
            hd = vals[0] in ['A two-place queue','What is being counted?']
            cells=[para(text(v),w-16,10.6*s,13*s,'Helvetica-Bold' if hd else 'Helvetica',cream if hd else ink) for v,w in zip(vals,widths)]
            h=max(cell[1] for cell in cells)+13*s
            if draw:
                rect(L,y-h,U,h,teal if hd else mint);rect(L,y-h,U,0.6,cream)
                x=L
                for (p,hh),w in zip(cells,widths):
                    put(p,x+8,y-(h-hh)/2);x+=w
            y-=h
            if 'Try again' in vals[0] or 'Chance of' in vals[0]:y-=12*s
        elif line.startswith('> '):
            p,h=para(text(line[2:]),U-34,14.4*s,17.1*s,'Times-Bold',brick)
            if draw:
                rect(L,y-h-23,U,h+23,sand);rect(L,y-h-23,3,h+23,brick);put(p,L+16,y-10)
            y-=h+36*s
        elif line.startswith('### '):
            y-=3*s
            p,h=para(text(line[4:]),U,13.3*s,16*s,'Helvetica-Bold',teal)
            if draw:put(p,L,y)
            y-=h+5*s
        else:
            p,h=para(text(line),U,12.05*s,16.15*s)
            if draw:put(p,L,y)
            y-=h+11*s
    return y

for i,part in enumerate(parts,1):
    frame(i,cover[i-1],part.splitlines()[0])
    s=1.09
    while render(part,i,s,False)<53:s-=0.005
    assert s>=0.84, (i,s)
    print('page',i,'scale',round(s,3),'remaining',int(render(part,i,s,True)))
    c.showPage()

for i,g in enumerate(groups):
    frame(i+len(parts)+1, 'Reading list   /   '+str(i+1)+' of 7',g)
    label(L,H-96,g,24,ink,'Times-Bold')
    for k in range(6):
        n=i*6+k+1;e=refs[n-1]
        who, venue, title, doi, url = info(e)
        y = H-117-111*k
        c.bookmarkHorizontalAbsolute('source'+str(n),y+9)
        rect(L,y,U,.6,hair)
        label(L,y-20,f'{n:02d}',13,teal)
        label(L+31,y-18,who+'    /    '+venue+'    /    '+e['year'],9.1,grey)
        label(W-L,y-18,e['basis'].upper(),8.2,brick,right=True)
        s=1.0
        while True:
            tp,th=para(f'<link href="{escape(url,quote=True)}" color="{teal}">{escape(title)}</link>',U-31,11.4*s,13.3*s,'Helvetica-Bold')
            ap,ah=para(escape(e['annote']),U-31,10.7*s,13.4*s)
            if th+ah<74:break
            s-=0.01
        assert s>0.86,(n,s)
        bottom=put(ap,L+31,put(tp,L+31,y-25)-4)
        assert bottom>49
    c.showPage()
c.save()
with pymupdf.open(pdf) as doc:
    assert len(doc)==len(parts)+len(groups)==len(doc.get_toc())
    links = [link for page in doc for link in page.get_links()]
    urls={link['uri'] for link in links if 'uri' in link}
    assert len(urls)==42,urls
    for page in doc:
        assert not any(w[0]<L-2 or w[2]>W-L+2 for w in page.get_text('words'))
    print('Checked',len(doc),'pages,',len(urls),'sources,',len(keys),'manuscript citation keys.')
