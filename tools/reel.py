"""Erzeugt ein dunkles, ruhiges Reel (1080x1920, 30 fps) mit Zitat und Ambient Ton.

Aufruf: python3 reel.py "Leichter Teil|Fetter Teil" @handle ausgabe.mp4 [sekunden] [seed]
"""
import sys, os, subprocess, tempfile, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FONT_LIGHT = os.path.join(os.path.dirname(__file__), "..", "assets", "fonts", "DejaVuSans-ExtraLight.ttf")
FONT_BOLD = os.path.join(os.path.dirname(__file__), "..", "assets", "fonts", "DejaVuSans-Bold.ttf")
for cand in ["/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]:
    if not os.path.exists(FONT_LIGHT) and os.path.exists(cand):
        FONT_LIGHT = cand


def wrap(draw, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if draw.textlength(t, font=font) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w_
    if cur:
        lines.append(cur)
    return lines


def render(quote, handle, out, seconds=9, seed=1):
    rng = random.Random(seed)
    light, bold = (quote.split("|") + [""])[:2]
    light, bold = light.strip().upper(), bold.strip().upper()
    n = seconds * FPS
    tmp = tempfile.mkdtemp()
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # Grundbild: zwei langsam wandernde Lichtflecken
    ox1, oy1 = rng.uniform(0.2, 0.8) * W, rng.uniform(0.2, 0.5) * H
    ox2, oy2 = rng.uniform(0.2, 0.8) * W, rng.uniform(0.5, 0.8) * H
    hue = rng.choice([(40, 40, 60), (30, 30, 30), (20, 30, 50), (45, 30, 30)])
    fl = ImageFont.truetype(FONT_LIGHT, 54)
    fb = ImageFont.truetype(FONT_BOLD, 54)
    fh = ImageFont.truetype(FONT_LIGHT, 30)
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    maxw = W - 220
    l_lines = wrap(probe, light, fl, maxw) if light else []
    b_lines = wrap(probe, bold, fb, maxw) if bold else []
    lh = 86
    total_h = (len(l_lines) + len(b_lines)) * lh
    y0 = (H - total_h) // 2
    grain = np.random.default_rng(seed).normal(0, 2.5, (H, W, 1)).astype(np.float32)
    for i in range(n):
        t = i / n
        cx1 = ox1 + math.sin(t * 2 * math.pi) * 120
        cy1 = oy1 + math.cos(t * 2 * math.pi) * 80
        cx2 = ox2 + math.cos(t * 2 * math.pi) * 140
        cy2 = oy2 + math.sin(t * 2 * math.pi) * 90
        g = np.exp(-(((xx - cx1) ** 2 + (yy - cy1) ** 2) / (2 * 420 ** 2)))
        g += 0.7 * np.exp(-(((xx - cx2) ** 2 + (yy - cy2) ** 2) / (2 * 380 ** 2)))
        img = np.stack([g * hue[0], g * hue[1], g * hue[2]], -1)
        img += grain  # Filmkorn, statisch für kleine Dateien
        frame = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(frame)
        sec = i / FPS
        y = y0
        for k, ln in enumerate(l_lines):
            a = max(0, min(1, (sec - 0.4 - k * 0.35) / 0.8))
            d.text((110, y), ln, font=fl, fill=(int(215 * a),) * 3); y += lh
        start_b = 0.6 + len(l_lines) * 0.35 + 0.6
        for k, ln in enumerate(b_lines):
            a = max(0, min(1, (sec - start_b - k * 0.35) / 0.8))
            d.text((110, y), ln, font=fb, fill=(int(255 * a),) * 3); y += lh
        ha = max(0, min(1, (sec - 1.0) / 1.0)) * 0.55
        hw = d.textlength(handle, font=fh)
        d.text(((W - hw) / 2, H - 260), handle, font=fh, fill=(int(200 * ha),) * 3)
        frame.save(f"{tmp}/f{i:04d}.png")
    # Ambient Ton: weicher Akkord mit Ein und Ausblenden
    notes = rng.choice([[110, 164.8, 220], [98, 146.8, 196], [87.3, 130.8, 174.6]])
    expr = "+".join(f"0.12*sin(2*PI*{f}*t)" for f in notes)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/f%04d.png",
                    "-f", "lavfi", "-i", f"aevalsrc={expr}:s=44100:d={seconds}",
                    "-af", f"afade=t=in:d=1.5,afade=t=out:st={seconds-2}:d=2,lowpass=f=900",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-tune", "film", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out], check=True)
    subprocess.run(["rm", "-rf", tmp])


if __name__ == "__main__":
    q, h, o = sys.argv[1], sys.argv[2], sys.argv[3]
    s = int(sys.argv[4]) if len(sys.argv) > 4 else 9
    seed = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    render(q, h, o, s, seed)
    print("ok", o)
