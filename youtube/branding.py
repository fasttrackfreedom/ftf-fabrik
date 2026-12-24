"""Erzeugt Profilbild (800x800) und Banner (2560x1440) fuer einen Kanal aus youtube/kanaele.json.
Aufruf: python3 youtube/branding.py <slug>   ->  site/yt/branding/<slug>_profil.png, <slug>_banner.png"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = f"{ROOT}/assets/fonts/Anton-Regular.ttf"
slug = sys.argv[1]
K = {k["slug"]: k for k in json.load(open(f"{ROOT}/youtube/kanaele.json"))}[slug]
pal = K.get("palette", {})
def hx(c): c = c.lstrip("#"); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
top = hx(pal.get("bg", "#3a1230")); acc = hx(pal.get("accent", "#ffd23f"))
c1 = tuple(min(255, int(v * 1.9) + 20) for v in top); c2 = tuple(int(v * 0.6) for v in top)
words = K.get("profil_lines") or K["brand"].split()
def grad(w, h):
    im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / h; d.line([(0, y), (w, y)], fill=tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3)))
    return im
def fit(d, text, size, maxw):
    f = ImageFont.truetype(A, size)
    while d.textlength(text, font=f) > maxw and size > 20:
        size -= 6; f = ImageFont.truetype(A, size)
    return f
os.makedirs(f"{ROOT}/site/yt/branding", exist_ok=True)
p = grad(800, 800); d = ImageDraw.Draw(p)
d.ellipse((110, 110, 690, 690), outline=acc, width=20)
if len(words) > 1:
    d.text((400, 365), words[0], font=fit(d, words[0], 230, 460), fill=(255, 255, 255), anchor="mm")
    d.text((400, 545), " ".join(words[1:]), font=fit(d, " ".join(words[1:]), 100, 430), fill=acc, anchor="mm")
else:
    d.text((400, 400), words[0], font=fit(d, words[0], 230, 460), fill=(255, 255, 255), anchor="mm")
p.save(f"{ROOT}/site/yt/branding/{slug}_profil.png")
b = grad(2560, 1440); d = ImageDraw.Draw(b)
d.text((1280, 640), K["brand"], font=fit(d, K["brand"], 210, 1500), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
claim = K.get("claim", "").upper()
if claim:
    d.text((1280, 800), claim, font=fit(d, claim, 70, 1400), fill=acc, anchor="mm")
b.save(f"{ROOT}/site/yt/branding/{slug}_banner.png")
print("ok", slug)
