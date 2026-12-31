"""Single-column ACL figures. Each chart reads a verified, frozen result.
python3 -B paper_figures.py DATA_DIRECTORY OUTPUT [--fonts FONTDIR]
"""
import argparse
from fractions import Fraction
import json
from pathlib import Path
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

INK="#142D39"
GRAY="#435D69"
GRAYBAR="#748C99"
TEAL="#00786B"
PALE="#E2F3F0"
LIGHT="#ECF1F4"
LINE="#BDCDD5"
RUST="#A44623"
WIDTH=218


class Drawing:
    def __init__(self,out,stem,height,title):
        self.c=Canvas(str(out/("spec-"+stem+".pdf")),pagesize=(WIDTH,height),pageCompression=1,
            invariant=1, initialFontName="Regular")
        self.c.setTitle(title)
        self.c.setAuthor("Automated Specification Discovery")
        self.c.setLineCap(1)
        self.c.setLineJoin(1)
        self.h=height

    def text(self,x,y,label,size=9,col=INK,bold=False,align="left"):
        font="Bold" if bold else "Regular"
        w=pdfmetrics.stringWidth(label,font,size)
        x-=w*dict(left=0,center=.5,right=1)[align]
        assert -.1<=x and x+w<=WIDTH+.1 and y+size*.22<=self.h and y-size*.80>=0,(label,x,y,w)
        self.c.setFillColor(HexColor(col))
        self.c.setFont(font,size)
        self.c.drawString(x,self.h-y,label)

    def center(self,x,y,*args):
        self.text(x,y,*args,align="center")

    def box(self,x,y,w,h,col,r=0):
        self.c.setFillColor(HexColor(col))
        self.c.roundRect(x,self.h-y-h,w,h,r,fill=1,stroke=0)

    def line(self,x,y,X,Y,col=GRAY,width=.85):
        self.c.setLineWidth(width)
        self.c.setStrokeColor(HexColor(col))
        self.c.line(x,self.h-y,X,self.h-Y)

    def down(self,x,y,Y):
        self.line(x,y,x,Y)
        self.line(x,Y,x-2.6,Y-3.1)
        self.line(x,Y,x+2.6,Y-3.1)

    def finish(self):
        self.c.showPage()
        self.c.save()


def opening(out):
    g=Drawing(out,"undo",153,"A second undo distinguishes two repairs")
    g.center(109,10,"Undo fails in both queues",10.25,INK,True)
    g.center(109,24,"All ten places are still occupied.",8.85,GRAY)
    for i in range(10):
        g.box(10+20*i,32,18,17,LIGHT,1.3)
        g.center(19+20*i,44,str(i+2),9,INK,True)
    g.line(109,51,109,57)
    g.line(52,57,166,57)
    for x,choice in [(52,"Keep the record"),(166,"Clear the record")]:
        g.down(x,57,65)
        g.center(x,78,choice,9.3,INK,True)
        g.down(x,82,91)
    g.box(0,95,218,21,LIGHT,1.1)
    g.center(109,109,"Try undo again",9.7,INK,True)
    for x,label,col in [(52,"“Full”",TEAL),(166,"“No record”",RUST)]:
        g.down(x,119,129)
        g.center(x,146,label,11.3,col,True)
    g.finish()


def plans(out,raw,after):
    g=Drawing(out,"plans",148,"What the planner does after success changes how much it reveals")
    values=[("Pursue both goals",float(Fraction(after["mean_before"]))),
        ("Test the reported properties",raw["totals"]["claims"]["guard"]/18),
        ("Uniform calls",float(Fraction(raw["means"]["uniform"]["guard"]))),
        ("Randomise after success",float(Fraction(after["mean_after"])))]
    assert after["higher"]==18 and len(after["records"])==18
    g.text(0,9,"Choices exposed per plan",9.7,INK,True)
    for i,(label,n) in enumerate(values):
        y=29+30*i+7*(i>=2)
        color=TEAL if i==3 else GRAYBAR
        g.text(0,y,label,9.25,TEAL if i==3 else INK,i==3)
        if i>=2:g.text(217,y,"Expected",8.25,GRAY,False,"right")
        g.box(0,y+4,61*n,8.5,color)
        g.text(61*n+5,y+11.7,f"{n:.1f}",9.6,TEAL if i==3 else INK,True)
    g.line(0,81,218,81,LINE,.55)
    g.finish()


def consequences(out,stats,obligations,unions):
    g=Drawing(out,"consequences",96,"Gains a successor can reverse while passing review")
    x=stats["full"]["outcomes"]["all"]
    forced=x["prefix"]["win"]+x["grammar_only"]["win"]
    gains=forced+x["opposite_exists"]["win"]
    one=obligations["outcomes"]["all"]["empirical"]["win"]
    three=unions["counts"]["original_gains"]
    assert (one,three,forced,gains)==(48,90,25,116)
    g.text(0,10,"How many gains could be lost?",9.65,INK,True)
    for j,(label,n) in enumerate([("One condition",one),("Up to three conditions",three)]):
        y=32+j*38
        g.text(0,y,label,9.4,INK)
        g.text(217,y,f"{n} of {gains}",9.4,RUST if j else INK,True,"right")
        g.box(0,y+6,218,11,LIGHT)
        g.box(0,y+6,218*n/gains,11,RUST if j else GRAYBAR)
    g.finish()


def timing(out,record):
    g=Drawing(out,"timing",83,"An alert after the change comes too late")
    # Numbers are replayed from the required discovery word in the recorded comparison.
    assert record["before"]==6 and record["after"]==5
    g.center(32,12,"Four lookups",8.6,GRAY)
    g.center(103,12,"Change",9.0,INK,True)
    g.center(180,12,"Message",9.0,INK,True)
    g.line(5,28,180,28,LINE,1.55)
    for x in (5,23,41,59,103,180):
        g.box(x-3.7,24.3,7.4,7.4,GRAYBAR if x<70 else INK,3.7)
    for x,label,effect,col in [(103,"With deadline","In time",TEAL),(180,"No deadline","Too late",RUST)]:
        g.line(x,36,x,49,col,1.05)
        g.line(x-2.7,39,x,36,col,1.05)
        g.line(x+2.7,39,x,36,col,1.05)
        g.center(x,62,label,8.85,col,True)
        g.center(x,76,effect,9.1,INK)
    g.finish()


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("data",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("--fonts",type=Path,default=Path("/usr/share/fonts/truetype/dejavu"))
    a=p.parse_args()
    for name,file in (("Regular","DejaVuSans.ttf"),("Bold","DejaVuSans-Bold.ttf")):
        pdfmetrics.registerFont(TTFont(name,str(a.fonts/file)))
    a.out.mkdir(parents=True,exist_ok=True)
    read=lambda name:json.loads((a.data/(name+".json")).read_bytes())
    opening(a.out)
    plans(a.out,read("paired-plans"),read("after-success"))
    consequences(a.out,read("grammar"),read("next_proposal"),read("unions"))
    timing(a.out,read("timing-example"))
