"""Produziert ein animiertes Kettenfrage Video (langes Video plus Shorts) fuer einen Kanal mit "stil": "anim".
Aufruf: python3 anim_produce.py <repo_root> <slug> <vNN>
Eingabe: youtube/<slug>/<vNN>/anim.json (Format in youtube/anim/ANLEITUNG.md)
Ausgabe wie yt_produce.py: site/yt/<slug>/<vNN>/ (long.partNN, shortN.mp4, meta.json), Thumbnail,
         youtube/<slug>/<vNN>/produced.json und ein Eintrag in youtube/<slug>/QUEUE.json
"""
import datetime as dt, glob, json, os, shutil, subprocess, sys

ROOT = os.path.abspath(sys.argv[1]); SLUG, V = sys.argv[2], sys.argv[3]
HERE = os.path.dirname(os.path.abspath(__file__))
KAN = {k["slug"]: k for k in json.load(open(f"{ROOT}/youtube/kanaele.json"))}[SLUG]
SRC = f"{ROOT}/youtube/{SLUG}/{V}"
W = os.environ.get("YT_WORK", f"/tmp/ytwork/{SLUG}_{V}")
os.makedirs(W, exist_ok=True)
A = json.load(open(f"{SRC}/anim.json"))
A.setdefault("brand", KAN.get("brand", ""))
A["palette"] = dict(KAN.get("palette", {}), **A.get("palette", {}))
N_SHORTS = KAN.get("shorts_per_video", 4)
# hoechstens N_SHORTS Teile als Short, die markierten zuerst
marked = [i for i, p in enumerate(A["parts"]) if p.get("short")]
if len(marked) < N_SHORTS:
    marked += [i for i in range(len(A["parts"])) if i not in marked][:N_SHORTS - len(marked)]
for i, p in enumerate(A["parts"]):
    p["short"] = i in marked[:N_SHORTS]
json.dump(A, open(f"{W}/anim.json", "w"), ensure_ascii=False)


def log(*a):
    print(f"[{SLUG}/{V}]", *a, flush=True)


# 1. Rendern
subprocess.run([sys.executable, f"{HERE}/engine.py", f"{W}/anim.json", f"{W}/out"], check=True)
T = json.load(open(f"{W}/out/timing.json"))
sec = T["seconds"]
log("laenge", sec, "s")
if sec < A.get("min_seconds", 615):
    sys.exit(f"ZU KURZ: {sec}s, Skript verlaengern")

# 2. Metadaten
hashtags = A.get("hashtags") or KAN.get("hashtags", "")
ch = []
for p in T["parts"]:
    s = p["start"]
    ch.append(f"{int(s // 60)}:{int(s % 60):02d} {p['title']}")
hook = A.get("hook") or " ".join(sc["say"] for sc in A["parts"][0]["scenes"][:3])
desc = f"""{hook}

Dieser Kanal läuft zu 100 % automatisch. Jedes Video wird von KI Agenten recherchiert, gezeichnet, gesprochen und hochgeladen. Du willst genauso einen Kanal? Hier startest du: https://fasttrackfreedom.de

Kapitel
{chr(10).join(ch)}

Quellen
{chr(10).join(A.get('sources', []))}

{hashtags}
"""
if len(desc) > 4900:
    desc = desc[:4900].rsplit("\n", 1)[0]
shorts = []
n = 0
for p in A["parts"]:
    if not p["short"]:
        continue
    n += 1
    t = (p.get("short_title") or p.get("title") or A["title"])[:90]
    sdesc = (f"{p.get('title', '')}\n\nDas ganze Video: {A['title']}. Findest du auf dem Kanal.\n\n"
             f"Dieser Kanal läuft zu 100 % automatisch. Du willst genauso einen Kanal? https://fasttrackfreedom.de\n\n#shorts {hashtags}")
    shorts.append({"file": f"short{n}.mp4", "title": t + " #shorts", "description": sdesc})
M = {"title": A["title"][:100], "description": desc, "seconds": sec, "shorts": shorts}

# 3. Thumbnail: Standbild rechts, Text links
sys.path.insert(0, f"{ROOT}/youtube/top10kurios/tools")
from PIL import Image
from thumb import make
pal = A["palette"]
bg = Image.new("RGB", (1280, 720), pal.get("bg", "#121d33"))
st = Image.open(f"{W}/out/still.png").convert("RGB").resize((720, 720))
bg.paste(st, (560, 0))
bg.save(f"{W}/thumb_src.jpg", quality=92)
th = A.get("thumb", {})
lines = th.get("lines") or [A["title"].upper()]
if len(lines) == 1:
    ws = lines[0].split(); lines = [" ".join(ws[:len(ws) // 2]), " ".join(ws[len(ws) // 2:])]
THUMB = f"{ROOT}/site/yt/{SLUG}/{V}.thumb.jpg"
os.makedirs(os.path.dirname(THUMB), exist_ok=True)
make(f"{W}/thumb_src.jpg", lines, th.get("badge", "?"), THUMB)

# 4. Ins Repo (Vercel) und Warteschlange
OUT = f"{ROOT}/site/yt/{SLUG}/{V}"
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
subprocess.run(["split", "-b", "40m", "-d", f"{W}/out/long.mp4", f"{OUT}/long.part"], check=True)
for f in glob.glob(f"{W}/out/short*.mp4"):
    shutil.copy(f, OUT)
M["parts"] = len(glob.glob(f"{OUT}/long.part*"))
M["thumb_url"] = f"https://claudeweg.vercel.app/yt/{SLUG}/{V}.thumb.jpg"
M["kanal"] = SLUG; M["channel_id"] = KAN.get("channel_id")
json.dump(M, open(f"{OUT}/meta.json", "w"), ensure_ascii=False)
json.dump(M, open(f"{SRC}/metadaten.json", "w"), ensure_ascii=False, indent=1)

QF = f"{ROOT}/youtube/{SLUG}/QUEUE.json"
Q = json.load(open(QF)) if os.path.exists(QF) else []
key = f"{SLUG}/{V}"
if os.environ.get("QUEUE_LATER") != "1" and not any(e["v"] == key for e in Q):
    slots = KAN.get("slots", ["16:00"])
    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=1))).replace(tzinfo=None)
    last = max([dt.datetime.fromisoformat(e["date"] + "T" + e["long"]) for e in Q if e.get("long")] or [now])
    cand = last
    while True:
        nxt = [s for s in slots if s > cand.strftime("%H:%M")]
        cand = (dt.datetime.combine(cand.date(), dt.time.fromisoformat(nxt[0])) if nxt
                else dt.datetime.combine(cand.date() + dt.timedelta(days=1), dt.time.fromisoformat(slots[0])))
        if cand > now + dt.timedelta(hours=20):
            break
    sh = [(cand + dt.timedelta(minutes=15 * (i + 1))).strftime("%H:%M") for i in range(len(shorts))]
    Q.append({"v": key, "kanal": SLUG, "date": cand.strftime("%Y-%m-%d"), "long": cand.strftime("%H:%M"), "shorts": sh,
              "done_long": False, "done_shorts": 0, "done_thumb": False})
    json.dump(Q, open(QF, "w"), indent=1)
json.dump({"at": dt.datetime.utcnow().isoformat() + "Z", "seconds": sec, "title": M["title"], "stil": "anim"},
          open(f"{SRC}/produced.json", "w"), indent=1)
log("FERTIG", M["title"], sec, "s", len(shorts), "Shorts")
