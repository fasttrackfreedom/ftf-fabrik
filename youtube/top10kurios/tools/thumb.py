import sys, json
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H=1280,720
import os
A=next(p for p in [os.path.join(os.path.dirname(os.path.abspath(__file__)),"../../../assets/fonts/Anton-Regular.ttf"),"/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"] if os.path.exists(p))
def make(img, lines, badge, out):
    im=Image.open(img).convert("RGB")
    s=max(W/im.width,H/im.height); im=im.resize((int(im.width*s)+1,int(im.height*s)+1),Image.LANCZOS)
    x=(im.width-W)//2; y=(im.height-H)//2; im=im.crop((x,y,x+W,y+H))
    im=ImageEnhance.Contrast(im).enhance(1.25); im=ImageEnhance.Color(im).enhance(1.35)
    # left dark gradient + vignette
    g=Image.new("L",(W,H)); gd=ImageDraw.Draw(g)
    for i in range(W):
        a=int(235*max(0,1-i/(W*0.62))**1.3); gd.line([(i,0),(i,H)],fill=a)
    im=Image.composite(Image.new("RGB",(W,H),(0,0,0)),im,g)
    v=Image.new("L",(W,H),0); ImageDraw.Draw(v).ellipse((-250,-180,W+250,H+180),fill=255); v=v.filter(ImageFilter.GaussianBlur(120))
    im=Image.composite(im,Image.new("RGB",(W,H),(0,0,0)),v)
    d=ImageDraw.Draw(im)
    cols=[(255,255,255),(255,214,0)]
    size=150 if max(len(l) for l in lines)<=10 else 118 if max(len(l) for l in lines)<=13 else 96
    f=ImageFont.truetype(A,size)
    total=len(lines)*size*1.08; y=(H-total)/2-10
    for i,l in enumerate(lines):
        while d.textlength(l,font=f)>W*0.60 and f.size>60: f=ImageFont.truetype(A,f.size-4)
        d.text((60,y),l,font=f,fill=cols[i%2],stroke_width=8,stroke_fill=(0,0,0)); y+=f.size*1.08
    bf=ImageFont.truetype(A,92); bw=d.textlength(badge,font=bf)+60
    d.rounded_rectangle((W-bw-40,36,W-40,160),radius=22,fill=(230,20,30),outline=(0,0,0),width=6)
    d.text((W-bw-40+30,40),badge,font=bf,fill=(255,255,255))
    im.save(out,"JPEG",quality=90)
if __name__=="__main__":
    for job in json.load(open(sys.argv[1])): make(*job)
