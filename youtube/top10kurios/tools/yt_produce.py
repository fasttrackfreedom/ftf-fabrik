"""Produziert ein Top 10 Kurios Video komplett auf Linux (GitHub Actions).
Aufruf: python3 yt_produce.py <repo_root> <vNN>
Eingabe im Repo: youtube/top10kurios/<vNN>/script.json, shorts_plan.json, wiki_titles.json, optional pick.json
Ausgabe: site/yt/<vNN>/ (long.partNN, short1..6.mp4, meta.json), site/yt/thumbs/<vNN>.jpg,
         site/yt/credits/<vNN>.txt, youtube/top10kurios/<vNN>/produced.json, Eintrag in QUEUE.json
"""
import datetime as dt, glob, json, os, re, shutil, subprocess, sys, time, wave, urllib.parse, urllib.request
from PIL import Image

ROOT = os.path.abspath(sys.argv[1])
if len(sys.argv) > 3: SLUG, V = sys.argv[2], sys.argv[3]
else: SLUG, V = "top10kurios", sys.argv[2]
KAN = {k["slug"]: k for k in json.load(open(f"{ROOT}/youtube/kanaele.json"))}.get(SLUG, {}) if os.path.exists(f"{ROOT}/youtube/kanaele.json") else {}
PRE = "" if SLUG == "top10kurios" else SLUG + "/"
CRED = V if SLUG == "top10kurios" else f"{SLUG}_{V}"
os.environ["YT_CRED_NAME"] = CRED
TOOLS = os.path.dirname(os.path.abspath(__file__))
SRC = f"{ROOT}/youtube/{SLUG}/{V}"
W = os.environ.get("YT_WORK", f"/tmp/ytwork/{SLUG}_{V}")
VOICE = os.environ.get("YT_VOICE", os.path.expanduser("~/voices/de_DE-thorsten-high.onnx"))
UA = {"User-Agent": "Top10KuriosBot/1.0 (https://fasttrackfreedom.de)"}
os.makedirs(W, exist_ok=True)
for f in ("script.json", "shorts_plan.json", "wiki_titles.json", "pick.json"):
    if os.path.exists(f"{SRC}/{f}"):
        shutil.copy(f"{SRC}/{f}", W)
for d in ("audio", "img", "small"):
    os.makedirs(f"{W}/{d}", exist_ok=True)
S = json.load(open(f"{W}/script.json"))
if KAN.get("brand") and not S.get("brand"):
    S["brand"] = KAN["brand"]
if KAN.get("hashtags") and not S.get("hashtags"):
    S["hashtags"] = KAN["hashtags"]
json.dump(S, open(f"{W}/script.json", "w"), ensure_ascii=False, indent=1)


def log(*a):
    print(f"[{V}]", *a, flush=True)


# 1. Stimme je Satz
timing = {}
for s in S["segments"]:
    sents = [x.strip() for x in re.split(r"(?<=[.!?])\s+", s["text"]) if x.strip()]
    timing[s["id"]] = []
    for i, t in enumerate(sents):
        wav = f"{W}/audio/{s['id']}_{i:02d}.wav"
        if not os.path.exists(wav):
            subprocess.run([sys.executable, "-m", "piper", "-m", VOICE, "-f", wav, "--length-scale", "0.95"],
                           input=t.encode(), check=True, capture_output=True)
        with wave.open(wav) as w:
            timing[s["id"]].append({"file": os.path.basename(wav), "text": t, "dur": round(w.getnframes() / w.getframerate(), 3)})
json.dump(timing, open(f"{W}/timing.json", "w"), ensure_ascii=False, indent=1)
total = sum(x["dur"] + 0.18 for v in timing.values() for x in v)
log("stimme", round(total / 60, 2), "min")
if total < S.get("min_seconds", 630) - 15:
    sys.exit(f"ZU KURZ: {total:.0f}s, Skript verlängern")

# 2. Bilder aus Wikipedia Artikeln (nur CC BY, CC0, gemeinfrei)
SKIP = re.compile(r"logo|map|karte|flag|icon|symbol|coat|wappen|signature|locator|diagram|chart|\.svg|\.gif|\.tif|"
                  r"nude|naked|nackt|genital|penis|vagina|breast|nipple|sex|porn|corpse|cadaver|autopsy|dissect|"
                  r"wound|surgery|surgical|blood|gore|dead_body|leiche|skull_|execution", re.I)


def api(params, host="en.wikipedia.org"):
    u = f"https://{host}/w/api.php?" + urllib.parse.urlencode(dict(params, format="json"))
    for i in range(4):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read())
        except Exception as e:
            log("api", e); time.sleep(5 * (i + 1))
    return {}


cf = f"{W}/credits.json"
credits = json.load(open(cf)) if os.path.exists(cf) else []
T = json.load(open(f"{W}/wiki_titles.json")) if os.path.exists(f"{W}/wiki_titles.json") else {}
for seg in [s["id"] for s in S["segments"]]:
    titles = T.get(seg) or [n for n in [next((s.get("name") for s in S["segments"] if s["id"] == seg), None)] if n]
    have = len(glob.glob(f"{W}/small/{seg}_*.jpg"))
    if have >= 4 or not titles or os.environ.get("YT_NOWIKI"):
        continue
    files = []
    for t in titles:
        for host in ("en.wikipedia.org", "de.wikipedia.org"):
            d = api({"action": "query", "titles": t, "prop": "images", "imlimit": 50, "redirects": 1}, host)
            for p in d.get("query", {}).get("pages", {}).values():
                files += [i["title"].replace("Datei:", "File:") for i in p.get("images", []) if not SKIP.search(i["title"])]
            if files:
                break
            time.sleep(1)
    files = list(dict.fromkeys(files))
    k = have
    for i in range(0, len(files), 20):
        if k >= 6:
            break
        d = api({"action": "query", "titles": "|".join(files[i:i + 20]), "prop": "imageinfo",
                 "iiprop": "url|extmetadata|size", "iiurlwidth": 1280})
        for p in d.get("query", {}).get("pages", {}).values():
            if k >= 6:
                break
            ii = (p.get("imageinfo") or [{}])[0]; m = ii.get("extmetadata", {})
            lic = m.get("LicenseShortName", {}).get("value") or ""
            if not re.search(r"CC0|Public domain|CC BY", lic, re.I) or re.search(r"NC|ND", lic):
                continue
            if ii.get("width", 0) < 900 or ii.get("width", 0) < ii.get("height", 1) * 0.9:
                continue
            desc = (m.get("ImageDescription", {}).get("value") or "") + " " + (m.get("Categories", {}).get("value") or "")
            if SKIP.search(desc):
                continue
            fn = f"{seg}_{k:02d}.jpg"
            try:
                data = urllib.request.urlopen(urllib.request.Request(ii["thumburl"], headers=UA), timeout=60).read()
                open(f"{W}/img/{fn}", "wb").write(data)
                im = Image.open(f"{W}/img/{fn}").convert("RGB"); im.thumbnail((2400, 2400)); im.save(f"{W}/small/{fn}", quality=88)
            except Exception as e:
                log("dl", e); time.sleep(3); continue
            artist = re.sub("<[^>]+>", "", m.get("Artist", {}).get("value") or "unbekannt").strip()[:60]
            credits.append({"file": fn, "creator": artist, "license": lic, "license_version": "",
                            "url": ii.get("descriptionurl"), "source": "wikimedia"})
            k += 1; time.sleep(1.2)
    log(seg, "bilder", k)
json.dump(credits, open(cf, "w"), ensure_ascii=False, indent=1)

# 3. Bildauswahl
if not os.path.exists(f"{W}/pick.json"):
    allimg = sorted(os.path.basename(p)[:-4] for p in glob.glob(f"{W}/small/*.jpg"))
    pick = {}
    for s in S["segments"]:
        own = [i for i in allimg if i.startswith(s["id"] + "_")][:5]
        if len(own) < 2:
            other = [i for i in allimg if i.startswith("intro_")] or allimg
            own = (own + other)[:4]
        while len(own) < 4:
            own = own + own[:4 - len(own)]
        pick[s["id"]] = own
    json.dump(pick, open(f"{W}/pick.json", "w"), indent=1)

# 4. Schnitt, Meta, Thumbnail
subprocess.run([sys.executable, f"{TOOLS}/render_v2.py", W, f"{W}/pick.json", f"{W}/out"], check=True)
subprocess.run([sys.executable, f"{TOOLS}/make_meta.py", W], check=True)
P = json.load(open(f"{W}/pick.json"))
th = S.get("thumb", {})
hero = th.get("image") or (P.get("p1") or P["intro"])[0]
lines = th.get("lines") or [w for w in [S.get("title_card", S["title"]).upper()]]
if len(lines) == 1:
    ws = lines[0].split(); lines = [" ".join(ws[:len(ws) // 2]), " ".join(ws[len(ws) // 2:])]
sys.path.insert(0, TOOLS)
from thumb import make
os.makedirs(f"{ROOT}/site/yt/thumbs", exist_ok=True)
THUMB = f"{ROOT}/site/yt/thumbs/{V}.jpg" if not PRE else f"{ROOT}/site/yt/{PRE}{V}.thumb.jpg"
os.makedirs(os.path.dirname(THUMB), exist_ok=True)
make(f"{W}/small/{hero}.jpg", lines, th.get("badge", "TOP 10"), THUMB)

# 5. Veröffentlichen ins Repo (Vercel) und Warteschlange
OUT = f"{ROOT}/site/yt/{PRE}{V}"
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
subprocess.run(["split", "-b", "40m", "-d", f"{W}/out/long.mp4", f"{OUT}/long.part"], check=True)
for f in glob.glob(f"{W}/out/short*.mp4"):
    shutil.copy(f, OUT)
M = json.load(open(f"{W}/metadaten.json"))
M["parts"] = len(glob.glob(f"{OUT}/long.part*")); M["thumb_url"] = "https://claudeweg.vercel.app/yt/" + (f"thumbs/{V}.jpg" if not PRE else f"{PRE}{V}.thumb.jpg"); M["kanal"] = SLUG; M["channel_id"] = KAN.get("channel_id", "UCHZ2sOWW_i9nH7xCwvhjrAQ")
json.dump(M, open(f"{OUT}/meta.json", "w"), ensure_ascii=False)
os.makedirs(f"{ROOT}/site/yt/credits", exist_ok=True)
shutil.copy(f"{W}/credits.txt", f"{ROOT}/site/yt/credits/{CRED}.txt")
for f in ("pick.json", "credits.json", "metadaten.json"):
    shutil.copy(f"{W}/{f}", SRC)

QF = f"{ROOT}/youtube/{SLUG}/QUEUE.json"
Q = json.load(open(QF)) if os.path.exists(QF) else []
if not any(e["v"] in (V, PRE + V) for e in Q):
    slots = KAN.get("slots", ["11:00", "18:00"])
    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=1)))
    last = max([dt.datetime.fromisoformat(e["date"] + "T" + e["long"]) for e in Q if e.get("long")] or [now.replace(tzinfo=None)])
    cand = last
    while True:
        cand_s = cand.strftime("%H:%M")
        nxt = [s for s in slots if s > cand_s]
        cand = (dt.datetime.combine(cand.date(), dt.time.fromisoformat(nxt[0])) if nxt
                else dt.datetime.combine(cand.date() + dt.timedelta(days=1), dt.time.fromisoformat(slots[0])))
        if cand > now.replace(tzinfo=None) + dt.timedelta(hours=20):
            break
    sh = [(cand + dt.timedelta(minutes=15 * (i + 1))).strftime("%H:%M") for i in range(KAN.get("shorts_per_video", 6))]
    Q.append({"v": PRE + V, "kanal": SLUG, "date": cand.strftime("%Y-%m-%d"), "long": cand.strftime("%H:%M"), "shorts": sh,
              "done_long": False, "done_shorts": 0, "done_thumb": False})
    json.dump(Q, open(QF, "w"), indent=1)
json.dump({"at": dt.datetime.utcnow().isoformat() + "Z", "seconds": M["seconds"], "title": M["title"]},
          open(f"{SRC}/produced.json", "w"), indent=1)
log("FERTIG", M["title"], M["seconds"], "s")
