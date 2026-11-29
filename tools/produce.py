"""Produziert den Content eines Tages für alle Konten.

Pro Konto: 3 Beiträge (Zitat Karte JPEG 1080x1350), 3 Reels (MP4), 3 Stories (JPEG 1080x1920).
Mo, Mi, Fr ist Beitrag 2 ein Karussell aus content/carousels_<lang>.json. Reel und Beitrag laufen zur selben Uhrzeit.
Ein Plan vom Chef Agenten in content/plan/DATUM.json hat Vorrang vor der Zitatbank.
Ergebnis: Medien unter site/m/DATUM/<konto>/ und Zeitplan unter state/schedule/DATUM.json.

Aufruf: python3 tools/produce.py [DATUM]   (Standard: morgen, Berliner Zeit)
"""
import json, os, sys, random, shutil, datetime
from zoneinfo import ZoneInfo
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
import reel  # noqa: E402

FL = os.path.join(ROOT, "assets/fonts/DejaVuSans-ExtraLight.ttf")
FB = os.path.join(ROOT, "assets/fonts/DejaVuSans-Bold.ttf")
KEEP_DAYS = 4

HASHTAGS = {
    "de": ["#ki", "#künstlicheintelligenz", "#chatgpt", "#claude", "#automatisierung", "#onlinebusiness",
           "#passiveseinkommen", "#digitaleprodukte", "#mindset", "#freiheit", "#selbstständig", "#nebeneinkommen"],
    "en": ["#ai", "#artificialintelligence", "#chatgpt", "#claude", "#automation", "#onlinebusiness",
           "#passiveincome", "#digitalproducts", "#mindset", "#freedom", "#sidehustle", "#aitools"],
}
CTA = {
    "de": "Folge {h} für deine tägliche Dosis KI und Freiheit.\nDen KI Autopilot Bauplan findest du über den Link im Profil.",
    "en": "Follow {h} for your daily dose of AI and freedom.\nGet The AI Autopilot Blueprint via the link in bio.",
}
STORY_CTA = {
    "de": {"product": ("Ideen hat jeder.", "Systeme haben wenige. Der KI Autopilot Bauplan: Link im Profil."),
           "free": ("Gratis:", "30 Tage Content in 1 Stunde. Link im Profil."),
           "recap": ("Wochenrückblick:", "Die Fabrik läuft. Alle Zahlen gibt es diese Woche in den Stories.")},
    "en": {"product": ("Everyone has ideas.", "Few have systems. The AI Autopilot Blueprint: link in bio."),
           "free": ("Free:", "30 Days of Content in 1 Hour. Link in bio."),
           "recap": ("Weekly recap:", "The factory is running. All numbers in this week's stories.")},
}


def wrap(d, text, font, maxw):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            out.append(cur); cur = w
    if cur:
        out.append(cur)
    return out


def card(light, bold, handle, path, w, h, size):
    img = Image.new("RGB", (w, h), (0, 0, 0))
    d = ImageDraw.Draw(img)
    fl, fb = ImageFont.truetype(FL, size), ImageFont.truetype(FB, size)
    fh = ImageFont.truetype(FL, int(size * 0.55))
    maxw = w - 220
    lines = [(l, fl, (215, 215, 215)) for l in wrap(d, light.upper(), fl, maxw)]
    lines += [(l, fb, (255, 255, 255)) for l in wrap(d, bold.upper(), fb, maxw)]
    lh = int(size * 1.6)
    y = (h - len(lines) * lh) // 2
    for t, f, c in lines:
        d.text((110, y), t, font=f, fill=c); y += lh
    hw = d.textlength(handle, font=fh)
    d.text(((w - hw) / 2, h - int(h * 0.09)), handle, font=fh, fill=(110, 110, 110))
    img.save(path, "JPEG", quality=92)


CAR_CTA = {
    "de": ("Hat es dir geholfen?", "Speichern, teilen und {h} folgen. Den kompletten KI Autopilot Bauplan findest du über den Link im Profil."),
    "en": ("Was this useful?", "Save it, share it and follow {h}. Get the full AI Autopilot Blueprint via the link in bio."),
}
CAR_CAPTION = {
    "de": "{t}\n\nSpeichere dir das Karussell, damit du es wiederfindest.\n\n" ,
    "en": "{t}\n\nSave this carousel so you can find it again.\n\n",
}


def _swipe(d, w, h, fh, txt):
    tw = d.textlength(txt, font=fh)
    d.text((w - 90 - tw, h - 120), txt, font=fh, fill=(140, 140, 140))


def carousel(item, handle, outdir, lang):
    """Rendert ein Karussell: Deckblatt, Inhaltsfolien, Abschluss. Gibt Dateinamen zurück."""
    W, H = 1080, 1350
    names, total = [], len(item["slides"]) + 2
    ft, fs = ImageFont.truetype(FB, 78), ImageFont.truetype(FL, 40)
    fh2, fb2 = ImageFont.truetype(FB, 56), ImageFont.truetype(FL, 40)
    fsm = ImageFont.truetype(FL, 30)
    swipe = "WISCHEN  >" if lang == "de" else "SWIPE  >"

    def base(n):
        img = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(img)
        d.text((90, 80), handle, font=fsm, fill=(110, 110, 110))
        c = f"{n:02d}/{total:02d}"
        d.text((W - 90 - d.textlength(c, font=fsm), 80), c, font=fsm, fill=(110, 110, 110))
        return img, d

    # Deckblatt
    img, d = base(1)
    lines = wrap(d, item["title"].upper(), ft, W - 180)
    y = (H - len(lines) * 100) // 2 - 60
    for l in lines:
        d.text((90, y), l, font=ft, fill=(255, 255, 255)); y += 100
    d.line((90, y + 30, 250, y + 30), fill=(255, 255, 255), width=4)
    d.text((90, y + 70), item.get("sub", ""), font=fs, fill=(190, 190, 190))
    _swipe(d, W, H, fsm, swipe)
    names.append("s01.jpg"); img.save(os.path.join(outdir, names[-1]), "JPEG", quality=92)
    # Inhalt
    for i, (head, body) in enumerate(item["slides"], start=2):
        img, d = base(i)
        hl = wrap(d, head.upper(), fh2, W - 180)
        bl = []
        for para in body.split("\n"):
            bl += wrap(d, para, fb2, W - 180) + [""]
        bl = bl[:-1]
        block = len(hl) * 72 + 50 + len(bl) * 58
        y = max(200, (H - block) // 2)
        for l in hl:
            d.text((90, y), l, font=fh2, fill=(255, 255, 255)); y += 72
        y += 50
        for l in bl:
            d.text((90, y), l, font=fb2, fill=(215, 215, 215)); y += 58
        if i < total:
            _swipe(d, W, H, fsm, swipe)
        names.append(f"s{i:02d}.jpg"); img.save(os.path.join(outdir, names[-1]), "JPEG", quality=92)
    # Abschluss
    img, d = base(total)
    a, b = CAR_CTA[lang]
    card_lines = wrap(d, a.upper(), fh2, W - 180)
    y = H // 2 - 160
    for l in card_lines:
        d.text((90, y), l, font=fh2, fill=(255, 255, 255)); y += 72
    y += 40
    for l in wrap(d, b.format(h=handle), fb2, W - 180):
        d.text((90, y), l, font=fb2, fill=(215, 215, 215)); y += 58
    names.append(f"s{total:02d}.jpg"); img.save(os.path.join(outdir, names[-1]), "JPEG", quality=92)
    return names


def next_carousel(acct, lang):
    bank = json.load(open(os.path.join(ROOT, f"content/carousels_{lang}.json"), encoding="utf-8"))
    used_path = os.path.join(ROOT, f"state/used_car_{acct}.txt")
    used = set(l.strip() for l in open(used_path, encoding="utf-8")) if os.path.exists(used_path) else set()
    fresh = [c for c in bank if c["title"] not in used]
    if not fresh:  # Bank erschöpft: von vorn, Chef Agent soll nachfüllen
        open(used_path, "w").close(); fresh = bank
    with open(used_path, "a", encoding="utf-8") as f:
        f.write(fresh[0]["title"] + "\n")
    return fresh[0]


CAROUSEL_DAYS = (0, 2, 4)  # Mo, Mi, Fr


def load_lines(path):
    with open(path, encoding="utf-8") as f:
        return [l.strip() for l in f if l.strip() and "|" in l]


def next_quotes(acct, lang, n):
    bank = load_lines(os.path.join(ROOT, f"content/quotes_{lang}.txt"))
    used_path = os.path.join(ROOT, f"state/used_{acct}.txt")
    used = set(load_lines(used_path)) if os.path.exists(used_path) else set()
    fresh = [q for q in bank if q not in used]
    if len(fresh) < n:  # Bank erschöpft: von vorn, Chef Agent soll nachfüllen
        used, fresh = set(), bank[:]
    pick = fresh[:n]
    with open(used_path, "a", encoding="utf-8") as f:
        for q in pick:
            f.write(q + "\n")
    return [q.split("|", 1) for q in pick]


def caption(lang, handle, light, bold, rng):
    tags = rng.sample(HASHTAGS[lang], 6)
    return f"{light} {bold}\n\n{CTA[lang].format(h=handle)}\n\n{' '.join(tags)}"


def to_utc(date, hhmm, tz):
    h, m = map(int, hhmm.split(":"))
    local = datetime.datetime(date.year, date.month, date.day, h, m, tzinfo=ZoneInfo(tz))
    return local.astimezone(datetime.timezone.utc).isoformat()


def produce(date):
    accounts = json.load(open(os.path.join(ROOT, "config/accounts.json")))
    base_url = os.environ.get("MEDIA_BASE_URL", "https://claudeweg.vercel.app")
    plan_path = os.path.join(ROOT, f"content/plan/{date.isoformat()}.json")
    plan = json.load(open(plan_path)) if os.path.exists(plan_path) else {}
    schedule = []
    for acct, cfg in accounts.items():
        lang, handle = cfg["lang"], cfg["handle"]
        rng = random.Random(f"{acct}{date}")
        outdir = os.path.join(ROOT, f"site/m/{date.isoformat()}/{acct}")
        os.makedirs(outdir, exist_ok=True)
        p = plan.get(acct, {})
        quotes = p.get("quotes") or next_quotes(acct, lang, 6)
        if p.get("quotes"):  # Plan Zitate als benutzt merken, damit die Bank sie nicht wiederholt
            with open(os.path.join(ROOT, f"state/used_{acct}.txt"), "a", encoding="utf-8") as f:
                for q in p["quotes"]:
                    f.write((q if isinstance(q, str) else "|".join(q)) + "\n")
        quotes = [q.split("|", 1) if isinstance(q, str) else q for q in quotes]
        # 3 Beiträge, Mo Mi Fr ist Beitrag 2 ein Karussell (zeitgleich mit Reel 2)
        for i in range(3):
            if i == 1 and date.weekday() in CAROUSEL_DAYS:
                item = p.get("carousel") or next_carousel(acct, lang)
                cdir = os.path.join(outdir, "car"); os.makedirs(cdir, exist_ok=True)
                files = carousel(item, handle, cdir, lang)
                tags = rng.sample(HASHTAGS[lang], 6)
                schedule.append({"acct": acct, "kind": "carousel",
                                 "url": f"{base_url}/m/{date}/{acct}/car/{files[0]}",
                                 "urls": [f"{base_url}/m/{date}/{acct}/car/{fn}" for fn in files],
                                 "caption": CAR_CAPTION[lang].format(t=item["title"]) + CTA[lang].format(h=handle) + "\n\n" + " ".join(tags),
                                 "at": to_utc(date, cfg["times"]["post"][i], cfg["tz"])})
                continue
            light, bold = quotes[i]
            fn = f"post{i+1}.jpg"
            card(light, bold, handle, os.path.join(outdir, fn), 1080, 1350, 46)
            schedule.append({"acct": acct, "kind": "post", "url": f"{base_url}/m/{date}/{acct}/{fn}",
                             "caption": caption(lang, handle, light, bold, rng), "at": to_utc(date, cfg["times"]["post"][i], cfg["tz"])})
        # 3 Reels
        for i in range(3):
            light, bold = quotes[3 + i]
            fn = f"reel{i+1}.mp4"
            reel.render(f"{light}|{bold}", handle, os.path.join(outdir, fn), 9, rng.randint(1, 10**6))
            schedule.append({"acct": acct, "kind": "reel", "url": f"{base_url}/m/{date}/{acct}/{fn}",
                             "caption": caption(lang, handle, light, bold, rng), "at": to_utc(date, cfg["times"]["reel"][i], cfg["tz"])})
            if cfg.get("youtube"):
                schedule.append({"acct": acct, "kind": "yt", "url": f"{base_url}/m/{date}/{acct}/{fn}",
                                 "title": f"{light} {bold}"[:90] + " #shorts",
                                 "caption": f"{light} {bold}\n\nDaily AI, systems and freedom.\nFree: 30 Days of Content in 1 Hour: https://{cfg['product_url']}/en/free/\nThe AI Autopilot Blueprint: https://{cfg['product_url']}\n\n#shorts #ai #chatgpt #claude #automation #passiveincome",
                                 "at": to_utc(date, cfg["times"]["reel"][i], cfg["tz"])})
        # 3 Stories: Zitat, Tipp, Aufruf
        tips = load_lines(os.path.join(ROOT, f"content/tips_{lang}.txt"))
        tip = p.get("tip") or tips[date.toordinal() % len(tips)]
        tip = tip.split("|", 1) if isinstance(tip, str) else tip
        wd = date.weekday()
        cta_key = "recap" if wd == 6 else ("product" if wd in (0, 2, 4) else "free")
        stories = [quotes[0], tip, list(STORY_CTA[lang][cta_key])]
        for i, (light, bold) in enumerate(stories):
            fn = f"story{i+1}.jpg"
            card(light, bold, handle, os.path.join(outdir, fn), 1080, 1920, 52)
            schedule.append({"acct": acct, "kind": "story", "url": f"{base_url}/m/{date}/{acct}/{fn}",
                             "caption": "", "at": to_utc(date, cfg["times"]["story"][i], cfg["tz"])})
    os.makedirs(os.path.join(ROOT, "state/schedule"), exist_ok=True)
    with open(os.path.join(ROOT, f"state/schedule/{date.isoformat()}.json"), "w", encoding="utf-8") as f:
        json.dump(sorted(schedule, key=lambda x: x["at"]), f, ensure_ascii=False, indent=1)
    # Alte Medien aufräumen (Instagram hat sie nach dem Veröffentlichen kopiert)
    mroot = os.path.join(ROOT, "site/m")
    for d in os.listdir(mroot):
        try:
            if (date - datetime.date.fromisoformat(d)).days > KEEP_DAYS:
                shutil.rmtree(os.path.join(mroot, d))
        except ValueError:
            pass
    print(f"ok {date}: {len(schedule)} Einträge")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--force"]
    if args:
        day = datetime.date.fromisoformat(args[0])
    else:
        day = datetime.datetime.now(ZoneInfo("Europe/Berlin")).date() + datetime.timedelta(days=1)
    if os.path.exists(os.path.join(ROOT, f"state/schedule/{day.isoformat()}.json")) and "--force" not in sys.argv:
        print(f"{day} ist schon produziert, nichts zu tun (--force erzwingt)")
        sys.exit(0)
    produce(day)
