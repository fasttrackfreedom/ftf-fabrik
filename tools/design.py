"""Neuer Look (ab 2026-12-13): News Karussells, Meme Reels, Pitch Storys.

Vorbild: Themenseiten im Stil @daserfolgskraftwerk. Keine Fotos echter Personen,
nur lizenzfreie Bilder (Openverse CC0, geladen in GitHub Actions) oder ein
erzeugter Hintergrund als Rückfall.
"""
import io, json, os, random, re, subprocess, urllib.parse, urllib.request
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD = os.path.join(ROOT, "assets/fonts")
ANTON = os.path.join(FD, "Anton-Regular.ttf")
INTER = os.path.join(FD, "Inter.ttf")
YEL = (255, 212, 0)
WHITE = (255, 255, 255)
GREY = (170, 170, 170)


def font(path, size, weight=None):
    f = ImageFont.truetype(path, size)
    if weight:
        try:
            f.set_variation_by_axes([weight] if path != INTER else [14, weight])
        except Exception:  # noqa: BLE001
            pass
    return f


# ---------- Bilder ----------
def fetch_image(query, seed=0):
    """Lizenzfreies Bild (CC0/Public Domain) über Openverse. None wenn nicht erreichbar."""
    try:
        url = "https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(
            {"q": query, "license": "cc0,pdm", "page_size": 20, "mature": "false", "size": "large"})
        req = urllib.request.Request(url, headers={"User-Agent": "FTF-Fabrik/1.0"})
        res = json.loads(urllib.request.urlopen(req, timeout=20).read()).get("results", [])
        res = [r for r in res if (r.get("width") or 0) >= 900]
        rnd = random.Random(seed)
        rnd.shuffle(res)
        for r in res[:5]:
            try:
                req = urllib.request.Request(r["url"], headers={"User-Agent": "FTF-Fabrik/1.0"})
                im = Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=30).read())).convert("RGB")
                if min(im.size) >= 600:
                    return im
            except Exception:  # noqa: BLE001
                continue
    except Exception:  # noqa: BLE001
        pass
    return None


def fallback_image(seed, w=1080, h=1080):
    """Dunkler, dramatischer Verlauf mit Lichtfleck, falls kein Bild verfügbar."""
    rnd = random.Random(seed)
    base = Image.new("RGB", (w // 4, h // 4), (8, 8, 10))
    d = ImageDraw.Draw(base)
    for _ in range(4):
        x, y = rnd.randint(0, w // 4), rnd.randint(0, h // 4)
        r = rnd.randint(w // 10, w // 4)
        c = rnd.choice([(40, 60, 120), (120, 30, 30), (30, 90, 80), (90, 70, 20)])
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    return base.filter(ImageFilter.GaussianBlur(28)).resize((w, h), Image.LANCZOS)


def get_image(query, seed, offline=False):
    im = None if offline or os.environ.get("FTF_OFFLINE") else fetch_image(query, seed)
    return im or fallback_image(seed)


def cover_crop(im, w, h):
    sw, sh = im.size
    s = max(w / sw, h / sh)
    im = im.resize((int(sw * s) + 1, int(sh * s) + 1), Image.LANCZOS)
    x, y = (im.size[0] - w) // 2, (im.size[1] - h) // 2
    return im.crop((x, y, x + w, y + h))


# ---------- Text mit Hervorhebung ----------
def tokens(text):
    """'Das ist *wichtig*!' -> Wörter als Listen von (text, gelb?) Segmenten."""
    out, glue = [], False
    for part in re.split(r"(\*[^*]+\*)", text):
        if not part:
            continue
        hl = part.startswith("*") and part.endswith("*")
        raw = part.strip("*") if hl else part
        starts_glued = not raw[:1].isspace()
        for k, w in enumerate(raw.split()):
            if k == 0 and starts_glued and out and glue:
                out[-1].append((w, hl))
            else:
                out.append([(w, hl)])
        glue = not raw[-1:].isspace()
    return out


def _w(d, word, f):
    return sum(d.textlength(t, font=f) for t, _ in word)


def layout(d, text, f, maxw):
    lines, cur = [], []
    space = d.textlength(" ", font=f)
    for word in tokens(text):
        test = cur + [word]
        width = sum(_w(d, x, f) for x in test) + space * (len(test) - 1)
        if cur and width > maxw:
            lines.append(cur)
            cur = [word]
        else:
            cur = test
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, lines, f, y, W, lh, base=WHITE, hl=YEL, align="center", x0=70):
    space = d.textlength(" ", font=f)
    for ln in lines:
        width = sum(_w(d, x, f) for x in ln) + space * (len(ln) - 1)
        x = (W - width) / 2 if align == "center" else x0
        for word in ln:
            for t_, h in word:
                d.text((x, y), t_, font=f, fill=hl if h else base)
                x += d.textlength(t_, font=f)
            x += space
        y += lh
    return y


def fit(d, text, path, maxw, maxh, start, minimum, lh_factor=1.08, weight=None):
    s = start
    while s > minimum:
        f = font(path, s, weight)
        lines = layout(d, text, f, maxw)
        if len(lines) * s * lh_factor <= maxh:
            return f, lines, int(s * lh_factor)
        s -= 4
    f = font(path, minimum, weight)
    return f, layout(d, text, f, maxw), int(minimum * lh_factor)


def divider(d, W, y, mono):
    f = font(INTER, 30, 700)
    tw = d.textlength(mono, font=f)
    d.line((60, y, W / 2 - tw / 2 - 18, y), fill=WHITE, width=3)
    d.line((W / 2 + tw / 2 + 18, y, W - 60, y), fill=WHITE, width=3)
    d.text((W / 2 - tw / 2, y - 19), mono, font=f, fill=WHITE)


# ---------- Karussell ----------
TXT = {
    "de": {"swipe": "WISCHE FÜR MEHR →", "auto": "Diese Seite läuft zu 100 % automatisiert.",
           "cta_h": "Willst du so eine Seite, die *sich selbst betreibt*?",
           "cta_b": "Kommentiere *AUTOPILOT* und ich schicke dir per DM, wie du sie in einer Stunde aufsetzt.",
           "save": "Speichern. Teilen. Folgen."},
    "en": {"swipe": "SWIPE FOR MORE →", "auto": "This page runs 100% on autopilot.",
           "cta_h": "Want a page that *runs itself*?",
           "cta_b": "Comment *AUTOPILOT* and I'll DM you how to set one up in one hour.",
           "save": "Save. Share. Follow."},
}


def carousel(item, mono, handle, outdir, lang, seed=0, offline=False):
    W, H = 1080, 1350
    t = TXT[lang]
    names = []
    img = get_image(item.get("img", "technology"), seed, offline)

    # Deckblatt
    cv = Image.new("RGB", (W, H), (0, 0, 0))
    ph = int(H * 0.60)
    cv.paste(cover_crop(img, W, ph), (0, 0))
    grad = Image.new("L", (1, 260))
    for i in range(260):
        grad.putpixel((0, i), int(255 * (i / 259) ** 1.4))
    cv.paste((0, 0, 0), (0, ph - 260, W, ph), grad.resize((W, 260)))
    d = ImageDraw.Draw(cv)
    divider(d, W, ph + 10, mono)
    f, lines, lh = fit(d, item["title"].upper(), ANTON, W - 90, H - ph - 210, 96, 50)
    y = draw_lines(d, lines, f, ph + 50, W, lh)
    if item.get("sub"):
        fs = font(ANTON, 40)
        y = draw_lines(d, layout(d, item["sub"].upper(), fs, W - 120), fs, y + 20, W, 48)
    fsw = font(INTER, 24, 700)
    sw = d.textlength(t["swipe"], font=fsw)
    d.text(((W - sw) / 2, H - 52), t["swipe"], font=fsw, fill=WHITE)
    names.append("s01.jpg"); cv.save(os.path.join(outdir, names[-1]), quality=90)

    # Inhalt
    total = len(item["slides"]) + 2
    blur = cover_crop(img, W, H).filter(ImageFilter.GaussianBlur(30))
    item = dict(item, slides=item["slides"][:8])  # Instagram: höchstens 10 Bilder pro Karussell
    for i, (head, body) in enumerate(item["slides"], start=2):
        head = re.sub(r"^\s*\d+[.)]\s*", "", head)  # Nummer steht schon groß oben
        cv = Image.blend(Image.new("RGB", (W, H)), blur, 0.18)
        d = ImageDraw.Draw(cv)
        fn = font(ANTON, 150)
        num = f"{i-1:02d}"
        d.text((70, 90), num, font=fn, fill=YEL)
        d.text((W - 70 - d.textlength(f"{i}/{total}", font=font(INTER, 26, 600)), 110),
               f"{i}/{total}", font=font(INTER, 26, 600), fill=GREY)
        fh, hl_, lhh = fit(d, head.upper(), ANTON, W - 140, 330, 92, 56)
        fb, bl, lhb = fit(d, body, INTER, W - 140, 640, 50, 32, 1.4, weight=500)
        block = len(hl_) * lhh + 40 + len(bl) * lhb
        y = max(300, 300 + (H - 420 - 300 - block) // 2)
        y = draw_lines(d, hl_, fh, y, W, lhh, align="left")
        y += 40
        y = draw_lines(d, bl, fb, y, W, lhb, base=(230, 230, 230), align="left")
        divider(d, W, H - 110, mono)
        if i < total:
            sw = d.textlength(t["swipe"], font=fsw)
            d.text(((W - sw) / 2, H - 70), t["swipe"], font=fsw, fill=GREY)
        names.append(f"s{i:02d}.jpg"); cv.save(os.path.join(outdir, names[-1]), quality=90)

    # Abschluss mit Funnel
    cv = Image.blend(Image.new("RGB", (W, H)), blur, 0.25)
    d = ImageDraw.Draw(cv)
    fa = font(INTER, 30, 600)
    aw = d.textlength(t["auto"], font=fa)
    d.rounded_rectangle(((W - aw) / 2 - 24, 230, (W + aw) / 2 + 24, 290), radius=30, outline=YEL, width=3)
    d.text(((W - aw) / 2, 242), t["auto"], font=fa, fill=YEL)
    f, lines, lh = fit(d, t["cta_h"].upper(), ANTON, W - 140, 380, 100, 60)
    y = draw_lines(d, lines, f, 380, W, lh)
    fb = font(INTER, 44, 600)
    y = draw_lines(d, layout(d, t["cta_b"], fb, W - 160), fb, y + 40, W, 62, base=(230, 230, 230))
    kw = "AUTOPILOT"
    fk = font(ANTON, 90)
    kwid = d.textlength(kw, font=fk)
    d.rounded_rectangle(((W - kwid) / 2 - 50, y + 50, (W + kwid) / 2 + 50, y + 190), radius=24, fill=YEL)
    d.text(((W - kwid) / 2, y + 62), kw, font=fk, fill=(0, 0, 0))
    fs = font(INTER, 30, 600)
    sw = d.textlength(t["save"], font=fs)
    d.text(((W - sw) / 2, H - 170), t["save"], font=fs, fill=WHITE)
    divider(d, W, H - 100, mono)
    names.append(f"s{total:02d}.jpg"); cv.save(os.path.join(outdir, names[-1]), quality=90)
    return names


# ---------- Reel im Meme Stil ----------
def reel(hook, img_query, mono, out, seed=0, seconds=8, offline=False):
    W, H = 1080, 1920
    img = get_image(img_query, seed, offline)
    tmp = out + ".frames"
    os.makedirs(tmp, exist_ok=True)
    # Textbalken oben (weiß, schwarzer Text), darunter Bild mit langsamem Zoom
    bar = Image.new("RGB", (W, 520), WHITE)
    d = ImageDraw.Draw(bar)
    f, lines, lh = fit(d, hook, INTER, W - 110, 400, 70, 42, 1.22, weight=800)
    y = (520 - len(lines) * lh) // 2
    draw_lines(d, lines, f, y, W, lh, base=(10, 10, 10), hl=(200, 30, 30))
    bar.save(os.path.join(tmp, "bar.png"))
    big = cover_crop(img, int(W * 1.15), int((H - 520) * 1.15))
    big.save(os.path.join(tmp, "img.jpg"), quality=92)
    fps, n = 30, seconds * 30
    music = os.path.join(ROOT, "assets/ambient.m4a")
    filt = (f"[1:v]scale={int(W*1.15)}:{int((H-520)*1.15)},"
            f"zoompan=z='min(1+0.0009*on,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H-520}:fps={fps}[z];"
            f"[0:v][z]vstack=inputs=2,format=yuv420p[v]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-t", str(seconds), "-i", os.path.join(tmp, "bar.png"),
           "-loop", "1", "-t", str(seconds), "-i", os.path.join(tmp, "img.jpg")]
    if os.path.exists(music):
        cmd += ["-stream_loop", "-1", "-i", music]
    cmd += ["-filter_complex", filt, "-map", "[v]"]
    if os.path.exists(music):
        cmd += ["-map", "2:a", "-c:a", "aac", "-b:a", "96k", "-shortest"]
    cmd += ["-t", str(seconds), "-r", str(fps), "-c:v", "libx264", "-preset", "veryfast", "-crf", "26",
            "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    for fn in os.listdir(tmp):
        os.remove(os.path.join(tmp, fn))
    os.rmdir(tmp)


# ---------- Pitch Storys ----------
STORY = {
    "de": [("WUSSTEST DU DAS?", "{tip}"),
           ("DIESE SEITE *POSTET JEDEN TAG*", "Ohne dass ich etwas mache. KI schreibt, gestaltet, plant und postet. Ich schaue nur auf die Zahlen."),
           ("WILLST DU *DAS GLEICHE*?", "Schreib mir *AUTOPILOT* per DM. Ich schicke dir den Weg zu deiner eigenen Seite.")],
    "en": [("DID YOU KNOW?", "{tip}"),
           ("THIS PAGE *POSTS EVERY DAY*", "Without me lifting a finger. AI writes, designs, schedules and posts. I just check the numbers."),
           ("WANT *THE SAME*?", "DM me *AUTOPILOT*. I'll send you the path to your own page.")],
}


def story(i, lang, tip, mono, out, img=None):
    W, H = 1080, 1920
    head, body = STORY[lang][i]
    body = body.replace("{tip}", tip)
    cv = Image.new("RGB", (W, H), (0, 0, 0))
    if img is not None:
        cv = Image.blend(cv, cover_crop(img, W, H).filter(ImageFilter.GaussianBlur(24)), 0.35)
    d = ImageDraw.Draw(cv)
    f, lines, lh = fit(d, head, ANTON, W - 140, 460, 130, 70)
    fb, bl, lhb = fit(d, body, INTER, W - 160, 700, 56, 36, 1.4, weight=600)
    block = len(lines) * lh + 60 + len(bl) * lhb + (270 if i == 2 else 0)
    y = (H - block) // 2
    divider(d, W, y - 90, mono)
    y = draw_lines(d, lines, f, y, W, lh)
    y = draw_lines(d, bl, fb, y + 60, W, lhb, base=(235, 235, 235))
    if i == 2:
        fk = font(ANTON, 110)
        kw = "AUTOPILOT"
        kwid = d.textlength(kw, font=fk)
        d.rounded_rectangle(((W - kwid) / 2 - 60, y + 80, (W + kwid) / 2 + 60, y + 250), radius=28, fill=YEL)
        d.text(((W - kwid) / 2, y + 96), kw, font=fk, fill=(0, 0, 0))
    cv.save(out, quality=90)
