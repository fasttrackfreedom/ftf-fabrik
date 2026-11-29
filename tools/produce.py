"""Produziert den Content eines Tages für alle Konten.

Pro Konto: 3 Beiträge (Zitat Karte JPEG 1080x1350), 3 Reels (MP4), 3 Stories (JPEG 1080x1920).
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
        quotes = [q.split("|", 1) if isinstance(q, str) else q for q in quotes]
        # 3 Beiträge
        for i in range(3):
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
    if len(sys.argv) > 1:
        day = datetime.date.fromisoformat(sys.argv[1])
    else:
        day = datetime.datetime.now(ZoneInfo("Europe/Berlin")).date() + datetime.timedelta(days=1)
    produce(day)
