from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random
F="/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
Y=(255,204,0); W=(255,255,255); BG=(12,12,14)
def font(s): return ImageFont.truetype(F,s)
def bg(w,h,seed=3):
    im=Image.new("RGB",(w,h),BG); d=ImageDraw.Draw(im)
    random.seed(seed)
    # subtle question marks pattern
    f=font(int(h*0.12))
    for _ in range(40):
        x,y=random.randint(0,w),random.randint(0,h)
        d.text((x,y),random.choice("?!"),font=f,fill=(30,30,34),anchor="mm")
    glow=Image.new("RGB",(w,h),(0,0,0)); g=ImageDraw.Draw(glow)
    g.ellipse((w*0.25,h*0.1,w*0.75,h*0.9),fill=(70,55,0))
    glow=glow.resize((w//4,h//4)).filter(ImageFilter.GaussianBlur(40)).resize((w,h))
    return Image.blend(im,Image.composite(glow,im,Image.new("L",(w,h),255)),0.5) if False else Image.fromarray(__import__('numpy').clip(__import__('numpy').asarray(im,dtype='int16')+__import__('numpy').asarray(glow,dtype='int16'),0,255).astype('uint8'))
# Profilbild
s=800; im=bg(s,s); d=ImageDraw.Draw(im)
d.text((s/2,s*0.40),"TOP",font=font(150),fill=W,anchor="mm")
d.text((s/2,s*0.62),"10",font=font(300),fill=Y,anchor="mm",stroke_width=6,stroke_fill=(0,0,0))
d.text((s/2,s*0.83),"KURIOS",font=font(92),fill=W,anchor="mm")
im.save("profilbild_top10kurios.png")
# Banner 2560x1440, safe area 1546x423 centered
w,h=2560,1440; im=bg(w,h,7); d=ImageDraw.Draw(im)
cx,cy=w/2,h/2
d.text((cx-370,cy-10),"TOP 10",font=font(210),fill=Y,anchor="mm",stroke_width=6,stroke_fill=(0,0,0))
d.text((cx+330,cy-10),"KURIOS",font=font(210),fill=W,anchor="mm")
d.text((cx,cy+150),"Kuriose Fakten  ·  Rätsel  ·  Rekorde  ·  Neue Videos jeden Tag",font=ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf",54),fill=(220,220,220),anchor="mm")
im.save("banner_top10kurios.png")
