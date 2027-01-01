"""Produziert den Content eines Tages für alle Konten (Stil v2 ab 2026-12-13).

Pro Konto und Tag:
- 3 Beiträge: lange Karussells im News Stil (Deckblatt mit Bild und Headline, 6 bis 12 Folien, Abschluss mit FTF Aufruf)
- 3 Reels im Meme Stil (weißer Textbalken oben, Bild mit Zoom darunter), nur für Reichweite
- 3 Storys: Tipp, Beweis ("diese Seite läuft automatisch"), Aufruf Link in Bio
Funnel: Link in Bio (ab 2026-12-24 kein Kommentar Aufruf mehr). tools/dm.py antwortet weiter, falls jemand AUTOPILOT schreibt.

Quellen: Plan des Chef Agenten (content/plan/DATUM.json, Schlüssel "carousels", "hooks", "tip") hat Vorrang,
sonst die Bänke content/v2/carousels_<lang>.json und content/v2/hooks_<lang>.txt.
Aufruf: python3 tools/produce.py [DATUM] [--force]
"""
import json, os, sys, random, shutil, subprocess, datetime, re
from zoneinfo import ZoneInfo

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
import design
import reel4
import reel5
CLIPQ = ["luxury car night", "dubai skyline", "yacht ocean", "private jet", "city night drive", "penthouse view", "sports car", "luxury watch", "skyscraper timelapse", "sunset ocean drone"]
MUSICQ = ["hip hop instrumental", "trap beat", "motivational", "cinematic epic", "lofi hip hop"]  # noqa: E402

KEEP_DAYS = 4
HASHTAGS = {
    "de": ["#ki", "#künstlicheintelligenz", "#chatgpt", "#automatisierung", "#onlinebusiness", "#themenseite",
           "#passiveseinkommen", "#instagramwachstum", "#nebeneinkommen", "#selbstständig", "#kitools", "#contentcreator"],
    "en": ["#ai", "#artificialintelligence", "#chatgpt", "#automation", "#onlinebusiness", "#themepage",
           "#passiveincome", "#instagramgrowth", "#sidehustle", "#aitools", "#contentcreator", "#facelessaccount"],
}
CAP = {
    "de": {"car": "{t}\n\n{s}\n\nSpeicher dir den Beitrag, damit du ihn wiederfindest.\n\n"
                  "Diese Seite läuft KI automatisiert. Willst du damit Geld verdienen? Alle Infos findest du über den Link in meiner Bio.\n\n"
                  "Folge {h} für mehr.",
           "reel": "{t}\n\nAlle Infos findest du über den Link in meiner Bio.\n\nFolge {h} und lass KI für dich arbeiten.",
           "quote": "{t}\n\nSpeicher dir das für die Tage, an denen es schwer wird.\n\nFolge {h} für tägliche Motivation."},
    "en": {"car": "{t}\n\n{s}\n\nSave this post so you can find it again.\n\n"
                  "This page runs on AI autopilot. Want to make money with it? Everything is behind the link in my bio.\n\n"
                  "Follow {h} for more.",
           "reel": "{t}\n\nAll the details are behind the link in my bio.\n\nFollow {h} and let AI work for you.",
           "quote": "{t}\n\nSave this for the days when it gets hard.\n\nFollow {h} for daily motivation."},
}


def plain(t):
    return re.sub(r"\*", "", t or "")


def lead(text):
    """Erste Zeile der Reel Caption: Absatz 1 des Hooks als ganzer Satz (seit 14.12. fehlte der Hook, Reichweite brach ein)."""
    first = plain(text).split("||")[0]
    return " ".join(x.strip() for x in first.split(" / ") if x.strip())


def mono(handle, cfg=None):
    if cfg and cfg.get("mono"):
        return cfg["mono"]
    return "CW" if "claudeweg" in handle else "AF"


def bank_path(cfg, name):
    """Nischen-Bank (content/v2/<niche>/) hat Vorrang vor der Sprach-Bank."""
    niche = cfg.get("niche")
    if niche:
        p = os.path.join(ROOT, f"content/v2/{niche}/{name}")
        if os.path.exists(p):
            return p
    lang = cfg["lang"]
    base = {"carousels.json": f"content/v2/carousels_{lang}.json", "hooks.txt": f"content/v2/hooks_{lang}.txt",
            "tips.txt": f"content/tips_{lang}.txt"}[name]
    return os.path.join(ROOT, base)


def _used(path):
    return set(l.rstrip("\n") for l in open(path, encoding="utf-8")) if os.path.exists(path) else set()


def take(acct, kind, bank, key, n):
    path = os.path.join(ROOT, f"state/used_v2_{kind}_{acct}.txt")
    used = _used(path)
    fresh = [b for b in bank if key(b) not in used]
    if len(fresh) < n:  # Bank erschöpft: erst den Rest, dann von vorn, Chef Agent muss nachfüllen
        open(path, "w").close()
        fresh = fresh + [b for b in bank if b not in fresh]
    pick = fresh[:n]
    mark(acct, kind, [key(p) for p in pick])
    return pick


def mark(acct, kind, keys):
    with open(os.path.join(ROOT, f"state/used_v2_{kind}_{acct}.txt"), "a", encoding="utf-8") as f:
        for k in keys:
            f.write(k + "\n")


def to_utc(date, hhmm, tz):
    h, m = map(int, hhmm.split(":"))
    local = datetime.datetime(date.year, date.month, date.day, h, m, tzinfo=ZoneInfo(tz))
    return local.astimezone(datetime.timezone.utc).isoformat()


def produce(date, offline=False, only=None, keep=None):
    accounts = json.load(open(os.path.join(ROOT, "config/accounts.json")))
    if only:
        accounts = {k: v for k, v in accounts.items() if k in only}
    base_url = os.environ.get("MEDIA_BASE_URL", "https://claudeweg.vercel.app")
    plan_path = os.path.join(ROOT, f"content/plan/{date.isoformat()}.json")
    plan = json.load(open(plan_path)) if os.path.exists(plan_path) else {}
    schedule = list(keep or [])
    for acct, cfg in accounts.items():
        lang, handle, tz = cfg["lang"], cfg["handle"], cfg["tz"]
        mo = mono(handle, cfg)
        pd = dict(cfg.get("per_day") or {})
        # Anlaufphase: neue Seiten die ersten ramp_days Tage 1/1/1, danach ramp_after (Standard 3/3/3)
        if cfg.get("live_since"):
            age = (date - datetime.date.fromisoformat(cfg["live_since"])).days
            if age >= cfg.get("ramp_days", 7):
                pd = dict(cfg.get("ramp_after") or {"car": 3, "reel": 3, "story": 3})
        n_car, n_reel, n_story = pd.get("car", 3), pd.get("reel", 3), pd.get("story", 3)
        tagpool = cfg.get("tags") or HASHTAGS[lang]
        rng = random.Random(f"{acct}{date}")
        outdir = os.path.join(ROOT, f"site/m/{date.isoformat()}/{acct}")
        os.makedirs(outdir, exist_ok=True)
        p = plan.get(acct, {})

        # Karussells
        # Kein Kommentar Aufruf mehr (ab 2026-12-24): Karussells mit AUTOPILOT Aufforderung überspringen
        cars = [c for c in (p.get("carousels") or []) if "AUTOPILOT" not in json.dumps(c, ensure_ascii=False)][:n_car]
        if cars:
            mark(acct, "car", [plain(c["title"]) for c in cars])
        if len(cars) < n_car:
            bank = [c for c in json.load(open(bank_path(cfg, "carousels.json"), encoding="utf-8"))
                    if "AUTOPILOT" not in json.dumps(c, ensure_ascii=False)]
            cars += take(acct, "car", bank, lambda c: plain(c["title"]), n_car - len(cars))
        for i, item in enumerate(cars[:n_car]):
            cdir = os.path.join(outdir, f"car{i+1}")
            os.makedirs(cdir, exist_ok=True)
            files = design.carousel(item, mo, handle, cdir, lang, seed=rng.randint(1, 10**6), offline=offline)
            # Viral Regelbuch (2026-12-29): 3 bis 5 Hashtags, eigene aus dem Plan bevorzugt
            tags = " ".join((item.get("tags") or [])[:5]) or " ".join(rng.sample(tagpool, min(5, len(tagpool))))
            cap = item.get("caption") or CAP[lang]["car"].format(t=plain(item["title"]), s=plain(item.get("sub", "")), h=handle)
            schedule.append({"acct": acct, "kind": "carousel", "url": f"{base_url}/m/{date}/{acct}/car{i+1}/{files[0]}",
                             "urls": [f"{base_url}/m/{date}/{acct}/car{i+1}/{fn}" for fn in files],
                             "caption": f"{cap}\n\n{tags}", "at": to_utc(date, cfg["times"]["post"][i], tz)})

        # Reels: Wechsel aus Erfolgszitat und Pitch (2 Zitate, 1 Pitch bei 3 am Tag)
        # Ab 2026-12-24: alle Reels sind Reichweite (Kettenfrage), verkauft wird über Beiträge und Storys
        n_reel = 0  # Reels kommen seit 2026-12-26 nur noch aus dem 3D Studio (tools/studio_plan.py)
        kinds = ["quote"] * n_reel
        hooks = list(p.get("hooks") or [])
        if hooks:
            mark(acct, "hook", hooks)
        n_pitch = kinds.count("pitch")
        if len(hooks) < n_pitch:
            bank = [l.strip() for l in open(os.path.join(ROOT, f"content/v2/hooks_{lang}.txt"), encoding="utf-8") if "|" in l]  # Produkt Reel: immer 27 EUR Story
            hooks += take(acct, "hook", bank, lambda h: h, n_pitch - len(hooks))
        # Kettenfrage Skripte (content/v2/kette/<bank>.json) ersetzen die Zitate, solange Vorrat da ist
        kbank_path = os.path.join(ROOT, f"content/v2/kette/{cfg.get('kette') or cfg.get('niche') or acct}.json")
        kbank = json.load(open(kbank_path, encoding="utf-8")) if os.path.exists(kbank_path) else []
        kettes = take(acct, "kette", kbank, lambda k: k["id"], kinds.count("quote")) if kbank else []
        nk, nkinds = 0, []
        for k in kinds:
            if k == "quote" and nk < len(kettes):
                nkinds.append("kette"); nk += 1
            else:
                nkinds.append(k)
        kinds = nkinds
        qbank = [l.strip() for l in open(os.path.join(ROOT, f"content/v2/quotes_{lang}.txt"), encoding="utf-8") if l.strip()]
        quotes = take(acct, "quote", qbank, lambda q: q, kinds.count("quote"))
        ki = 0
        key = os.environ.get("PEXELS_KEY", "").strip()
        clipq = cfg.get("clip_queries") or CLIPQ
        musicq = cfg.get("music_queries") or MUSICQ
        hi = qi = 0
        for i, kind in enumerate(kinds):
            kscript = None
            if kind == "pitch":
                h = hooks[hi]; hi += 1
                text = h.rsplit("|", 1)[0] if re.search(r"(?<!\|)\|(?!\|)", h) else h
            elif kind == "kette":
                kscript = kettes[ki]; ki += 1
                text = kscript["text"]
            else:
                text = quotes[qi]; qi += 1
            fn = f"reel{i+1}.mp4"
            out = os.path.join(outdir, fn)
            minfo = None
            mpath = None
            pool_path = os.path.join(ROOT, "assets/music/pool.json")
            if os.path.exists(pool_path):
                pool = json.load(open(pool_path, encoding="utf-8"))
                mfile = os.path.join(ROOT, f"state/used_v2_music_{acct}.txt")
                avoid = _used(mfile)
                fresh = [t for t in pool if t["id"] not in avoid]
                if not fresh:
                    open(mfile, "w").close()
                    fresh = pool
                if fresh:
                    minfo = rng.choice(fresh)
                    mpath = os.path.join(ROOT, "assets/music", minfo["file"])
                    mark(acct, "music", [minfo["id"]])
            done = False
            pre = os.path.join(ROOT, f"site/m/kette/{kscript['id']}.mp4") if kscript else ""
            if kscript and os.path.exists(pre):
                bank_id = cfg.get('kette') or cfg.get('niche') or acct
                outro = os.path.join(ROOT, f"site/m/kette/outro_{bank_id}.mp4")
                if os.path.exists(outro):  # Abspann: Kanal läuft KI automatisiert, Bio
                    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", pre, "-i", outro, "-filter_complex",
                                    "[0:v]fps=30,scale=1080:1920,setsar=1[v0];[1:v]fps=30,scale=1080:1920,setsar=1[v1];"
                                    "[0:a]aresample=44100[a0];[1:a]aresample=44100[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]",
                                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], check=True)
                else:
                    shutil.copy(pre, out)  # vorab gerenderte Animation (tools/kette_render.py)
                done = True
                minfo = None
            if kscript and not done:
                try:
                    reel5.build(out, text + (" Dieser Kanal läuft KI automatisiert. Willst du damit Geld verdienen? Dann schau in die Bio."
                                             if lang == "de" else " This channel runs on AI autopilot. Want to make money with it? Check the link in my bio."),
                                lang, seed=rng.randint(1, 10**6), music_path=mpath)
                    done = True
                except Exception as e:
                    print("Kettenfrage Reel", acct, e)
                    kind, text = "quote", (quotes[0] if quotes else qbank[0])
            if not done and key and mpath:
                try:
                    reel4.build(out, text, lang, rng.sample(clipq, min(4, len(clipq))), cta=(kind == "pitch"),
                                music_path=mpath, music_info=minfo)
                    done = True
                except Exception as e:
                    print("reel4", acct, e)
            clip_path = os.path.join(ROOT, "assets/clips/pool.json")
            if not done and mpath and os.path.exists(clip_path):
                try:
                    cl = json.load(open(clip_path, encoding="utf-8"))
                    pick = rng.sample(cl, min(5, len(cl)))
                    reel4.build(out, text, lang, [], cta=(kind == "pitch"), music_path=mpath, music_info=minfo,
                                local=[os.path.join(ROOT, "assets/clips", x["file"]) for x in pick])
                    done = True
                except Exception as e:
                    print("Clip Reel", acct, e)
            lux_path = os.path.join(ROOT, "assets/luxury/pool.json")
            if not done and mpath and os.path.exists(lux_path):
                try:
                    lux = json.load(open(lux_path, encoding="utf-8"))
                    pick = rng.sample(lux, min(5, len(lux)))
                    reel4.build_images(out, text, lang, [os.path.join(ROOT, "assets/luxury", x["file"]) for x in pick],
                                       mpath, cta=(kind == "pitch"))
                    done = True
                except Exception as e:
                    print("Luxus Reel", acct, e)
            if not done:
                design.reel3(text, lang, out, seed=rng.randint(1, 10**6), music=mpath, cta=(kind == "pitch"))
            for x in (out.rsplit(".", 1)[0] + ".json",):
                if x and os.path.exists(x):
                    os.remove(x)
            tags = " ".join(rng.sample(tagpool, 7))
            if kind == "kette" and kscript.get("tags"):
                tags = " ".join(kscript["tags"][:5])
            credit = ""
            if minfo and "BY" in (minfo.get("license") or ""):
                credit = (f"\n\nMusik: {minfo.get('title')} von {minfo.get('by')} ({minfo.get('license')})" if lang == "de"
                          else f"\n\nMusic: {minfo.get('title')} by {minfo.get('by')} ({minfo.get('license')})")
            if kind == "kette":
                src = "; ".join(kscript.get("sources") or [])
                cap = kscript["caption"].strip() + (f"\n\nDieser Kanal läuft KI automatisiert. Willst du damit Geld verdienen? Schau in meine Bio.\n\nFolge {handle} für mehr."
                                                    if lang == "de" else f"\n\nThis channel runs on AI autopilot. Want to make money with it? Check the link in my bio.\n\nFollow {handle} for more.")
                if src:
                    cap += ("\n\nQuelle: " if lang == "de" else "\n\nSource: ") + src
                tagpool_k = kscript.get("tags") or []
            if kind == "kette":
                pass
            elif kind == "pitch":
                cap = (cfg.get("cap_reel") or CAP[lang]["reel"]).format(t=lead(text), h=handle)
            else:
                cap = CAP[lang]["quote"].format(t=plain(text.replace(" || ", " ").replace(" / ", " ")), h=handle)
            schedule.append({"acct": acct, "kind": "reel", "url": f"{base_url}/m/{date}/{acct}/{fn}",
                             "caption": cap + credit + f"\n\n{tags}",
                             "at": to_utc(date, cfg["times"]["reel"][i], tz)})
            if cfg.get("youtube"):
                schedule.append({"acct": acct, "kind": "yt", "url": f"{base_url}/m/{date}/{acct}/{fn}",
                                 "title": plain(text.replace(" || ", " ").replace(" / ", " "))[:88] + " #shorts",
                                 "caption": f"{plain(text)}\n\nThis channel runs 100% on autopilot. Want the same?\n"
                                            f"https://{cfg['product_url']}/en/autopilot/\n\n#shorts #ai #chatgpt #automation #themepage" + credit,
                                 "at": to_utc(date, cfg["times"]["reel"][i], tz)})

        # Storys: Tipp, Beweis, Aufruf
        tips = [l.strip() for l in open(bank_path(cfg, "tips.txt"), encoding="utf-8") if "|" in l]
        tip = p.get("tip") or tips[date.toordinal() % len(tips)]
        tip = plain(" ".join(tip) if isinstance(tip, list) else tip.replace("|", " "))
        simg = design.get_image(cars[0].get("img", "technology"), rng.randint(1, 10**6), offline)
        for i in range(n_story):
            fn = f"story{i+1}.jpg"
            # bei 1 Story am Tag wechseln Tipp, Beweis und Angebot tageweise
            design.story(date.toordinal() % 3 if n_story == 1 else i, lang, tip, mo, os.path.join(outdir, fn), img=simg)
            schedule.append({"acct": acct, "kind": "story", "url": f"{base_url}/m/{date}/{acct}/{fn}",
                             "caption": "", "at": to_utc(date, cfg["times"]["story"][i], tz)})

    os.makedirs(os.path.join(ROOT, "state/schedule"), exist_ok=True)
    with open(os.path.join(ROOT, f"state/schedule/{date.isoformat()}.json"), "w", encoding="utf-8") as f:
        json.dump(sorted(schedule, key=lambda x: x["at"]), f, ensure_ascii=False, indent=1)
    import studio_plan
    studio_plan.apply(date.isoformat())
    mroot = os.path.join(ROOT, "site/m")
    for d in os.listdir(mroot):
        try:
            if (date - datetime.date.fromisoformat(d)).days > KEEP_DAYS:
                shutil.rmtree(os.path.join(mroot, d))
        except ValueError:
            pass
    print(f"ok {date}: {len(schedule)} Einträge")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    day = datetime.date.fromisoformat(args[0]) if args else \
        datetime.datetime.now(ZoneInfo("Europe/Berlin")).date() + datetime.timedelta(days=1)
    spath = os.path.join(ROOT, f"state/schedule/{day.isoformat()}.json")
    if os.path.exists(spath) and "--force" not in sys.argv:
        # Tag schon produziert: nur Konten ergänzen, die im Plan noch fehlen (z. B. neu live gegangene Seiten)
        old = json.load(open(spath, encoding="utf-8"))
        have = {e["acct"] for e in old}
        missing = [a for a in json.load(open(os.path.join(ROOT, "config/accounts.json"))) if a not in have]
        if not missing:
            print(f"{day} ist schon produziert, nichts zu tun (--force erzwingt)")
            sys.exit(0)
        print(f"{day} ergänzt fehlende Konten: {missing}")
        produce(day, offline="--offline" in sys.argv, only=set(missing), keep=old)
        sys.exit(0)
    produce(day, offline="--offline" in sys.argv)
