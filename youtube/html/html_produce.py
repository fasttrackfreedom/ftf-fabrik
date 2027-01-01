"""Setzt ein HTML Video zusammen (Stimme, Bild Stuecke, Schluss, Thumbnail, Warteschlange).
python3 html_produce.py <root> <slug> <vNN> <wavdir> <renderdir>"""
import datetime as dt, glob, json, os, re, shutil, subprocess, sys
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from html_common import load, timing, outro_timing, LEAD
ROOT, SLUG, V, WAV, R = sys.argv[1:6]; ROOT = os.path.abspath(ROOT)
S, KAN = load(ROOT, SLUG, V); T = timing(S, WAV)
W = f"/tmp/htmlwork/{SLUG}_{V}"; os.makedirs(W, exist_ok=True)
SR = 24000
def ff(*a): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)
def log(*a): print(f"[{SLUG}/{V}]", *a, flush=True)
def place(lines, total, off=0.0):
    buf = np.zeros(int((total + 1) * SR), dtype=np.float32)
    for st, path in lines:
        w, sr = sf.read(path, dtype="float32")
        if w.ndim > 1: w = w.mean(1)
        if sr != SR:
            w = np.interp(np.linspace(0, len(w), int(len(w) * SR / sr), endpoint=False), np.arange(len(w)), w).astype(np.float32)
        i = int((st - off) * SR); buf[i:i + len(w)] += w[:len(buf) - i]
    return buf[:int(total * SR)]
if T["total"] < S.get("min_seconds", 615):
    sys.exit(f"ZU KURZ: {T['total']}s")
# 1. Stimme langes Video
voice = place([(l["start"], f"{WAV}/{l['wav']}") for p in T["parts"] for l in p["lines"]], T["total"])
sf.write(f"{W}/voice.wav", voice, SR)
# 2. Bild Stuecke verbinden
segs = sorted(glob.glob(f"{R}/long_*.mp4"))
open(f"{W}/list.txt", "w").write("".join(f"file '{s}'\n" for s in segs))
ff("-f", "concat", "-safe", "0", "-i", f"{W}/list.txt", "-c", "copy", f"{W}/long_v.mp4")
# 3. Schluss rendern (eigene Seite mit Kanalfarben)
pal = dict({"bg": "#121d33", "accent": "#ffd23f"}, **KAN.get("palette", {}))
txt = ["This channel runs on AI.", "Your own channel? Link in bio."] if S["lang"] == "en" else ["Dieser Kanal läuft mit KI.", "Eigener Kanal? Link in Bio."]
o = open(f"{HERE}/outro.html").read()
o = re.sub(r'const PAL=\{.*?\};', 'const PAL=' + json.dumps({"bg": pal["bg"], "accent": pal["accent"]}) + ';', o)
o = re.sub(r'const TXT=\[.*?\];', 'const TXT=' + json.dumps(txt, ensure_ascii=False) + ';', o)
open(f"{HERE}/_outro_run.html", "w").write(o)
OUT_ = {}
for kind, asp in (("long", "16:9"), ("short", "9:16")):
    OT = outro_timing(S, WAV, kind); json.dump(OT, open(f"{W}/ot_{kind}.json", "w"))
    subprocess.run(["node", f"{HERE}/render.js", f"{HERE}/_outro_run.html", f"{W}/ot_{kind}.json", asp, "0", str(OT["total"]), f"{W}/outro_{kind}_v.mp4"], check=True)
    sf.write(f"{W}/outro_{kind}.wav", place([(LEAD, f"{WAV}/promo_{kind}.wav")], OT["total"]), SR)
    OUT_[kind] = (f"{W}/outro_{kind}_v.mp4", f"{W}/outro_{kind}.wav")
def final(video, audio, kind, out, a=None, b=None):
    cut = ["-ss", str(a), "-to", str(b)] if a is not None else []
    ov, oa = OUT_[kind]
    ff("-i", video, *cut, "-i", audio, "-i", ov, "-i", oa, "-filter_complex",
       "[0:v]fps=30,format=yuv420p,setsar=1[v0];[2:v]fps=30,format=yuv420p,setsar=1[v1];[1:a]aresample=48000[a0];[3:a]aresample=48000[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]",
       "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out)
final(f"{W}/long_v.mp4", f"{W}/voice.wav", "long", f"{W}/long.mp4")
shorts = []
for n, s in enumerate(T["shorts"], 1):
    sv = f"{R}/short_{s['part']:02d}.mp4"
    if not os.path.exists(sv): log("Short fehlt", sv); continue
    sf.write(f"{W}/s{n}.wav", voice[int(s["from"] * SR):int(s["to"] * SR)], SR)
    final(sv, f"{W}/s{n}.wav", "short", f"{W}/short{n}.mp4")
    p = S["parts"][s["part"]]; shorts.append((n, p))
sec = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{W}/long.mp4"], capture_output=True, text=True).stdout)
log("laenge", sec)
# 4. Metadaten
en = S["lang"] == "en"
hashtags = S.get("hashtags") or KAN.get("hashtags", "")
ch = "\n".join(f"{int(p['start'] // 60)}:{int(p['start'] % 60):02d} {p['title']}" for p in T["parts"])
hook = S.get("hook") or " ".join(T["parts"][0]["lines"][i]["text"] for i in range(min(2, len(T["parts"][0]["lines"]))))
ki = ("This channel runs 100% automatically. Every video is researched, animated, voiced and uploaded by AI agents. Want a channel like this? Start here: https://fasttrackfreedom.de"
      if en else "Dieser Kanal läuft zu 100 % automatisch. Jedes Video wird von KI Agenten recherchiert, animiert, gesprochen und hochgeladen. Du willst genauso einen Kanal? Hier startest du: https://fasttrackfreedom.de")
desc = f"{hook}\n\n{ki}\n\n{'Chapters' if en else 'Kapitel'}\n{ch}\n\n{'Sources' if en else 'Quellen'}\n" + "\n".join(S.get("sources", [])) + f"\n\n{hashtags}\n"
desc = desc[:4900]
SH = []
for n, p in shorts:
    t = (p.get("short_title") or p.get("title") or S["title"])[:90]
    sd = (f"{p.get('title', '')}\n\n{'Full video' if en else 'Das ganze Video'}: {S['title']}\n\n"
          + ("This channel runs 100% on AI. Want your own channel? https://fasttrackfreedom.de" if en else "Dieser Kanal läuft zu 100 % automatisch. Du willst genauso einen Kanal? https://fasttrackfreedom.de")
          + f"\n\n#shorts {hashtags}")
    SH.append({"file": f"short{n}.mp4", "title": t + " #shorts", "description": sd})
M = {"title": S["title"][:100], "description": desc, "seconds": sec, "shorts": SH}
# 5. Thumbnail aus dem Video
sys.path.insert(0, f"{ROOT}/youtube/top10kurios/tools")
from thumb import make
th = S.get("thumb", {}); tt = th.get("time") or (T["parts"][0]["start"] + T["parts"][0]["end"]) / 2
if not (0 <= float(tt) < T["total"] - 0.5): log("thumb time ausserhalb", tt); tt = (T["parts"][0]["start"] + T["parts"][0]["end"]) / 2
ff("-ss", str(tt), "-i", f"{W}/long.mp4", "-frames:v", "1", "-q:v", "2", f"{W}/thumb_src.jpg")
if not os.path.exists(f"{W}/thumb_src.jpg"): ff("-ss", "3", "-i", f"{W}/long.mp4", "-frames:v", "1", "-q:v", "2", f"{W}/thumb_src.jpg")
lines = th.get("lines") or [S["title"].upper()]
if len(lines) == 1:
    ws = lines[0].split(); lines = [" ".join(ws[:len(ws) // 2]), " ".join(ws[len(ws) // 2:])]
THUMB = f"{ROOT}/site/yt/{SLUG}/{V}.thumb.jpg"; os.makedirs(os.path.dirname(THUMB), exist_ok=True)
make(f"{W}/thumb_src.jpg", lines, th.get("badge", "?"), THUMB)
# 6. Ablage und Warteschlange (wie anim_produce.py)
OUT = f"{ROOT}/site/yt/{SLUG}/{V}"; shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
subprocess.run(["split", "-b", "40m", "-d", f"{W}/long.mp4", f"{OUT}/long.part"], check=True)
for n, _ in shorts: shutil.copy(f"{W}/short{n}.mp4", OUT)
M["parts"] = len(glob.glob(f"{OUT}/long.part*")); M["thumb_url"] = f"https://claudeweg.vercel.app/yt/{SLUG}/{V}.thumb.jpg"
M["kanal"] = SLUG; M["channel_id"] = KAN.get("channel_id")
json.dump(M, open(f"{OUT}/meta.json", "w"), ensure_ascii=False)
SRC = f"{ROOT}/youtube/{SLUG}/{V}"; json.dump(M, open(f"{SRC}/metadaten.json", "w"), ensure_ascii=False, indent=1)
if os.environ.get("HTML_NO_QUEUE") != "1" and os.environ.get("QUEUE_LATER") != "1":
    QF = f"{ROOT}/youtube/{SLUG}/QUEUE.json"; Q = json.load(open(QF)) if os.path.exists(QF) else []
    key = f"{SLUG}/{V}"
    if not any(e["v"] == key for e in Q):
        slots = KAN.get("slots", ["11:00", "18:00"])
        now = dt.datetime.now(dt.timezone(dt.timedelta(hours=1))).replace(tzinfo=None)
        cand = max([dt.datetime.fromisoformat(e["date"] + "T" + e["long"]) for e in Q if e.get("long")] or [now])
        while True:
            nxt = [s for s in slots if s > cand.strftime("%H:%M")]
            cand = (dt.datetime.combine(cand.date(), dt.time.fromisoformat(nxt[0])) if nxt
                    else dt.datetime.combine(cand.date() + dt.timedelta(days=1), dt.time.fromisoformat(slots[0])))
            if cand > now + dt.timedelta(hours=20): break
        sh = [(cand + dt.timedelta(minutes=15 * (i + 1))).strftime("%H:%M") for i in range(len(SH))]
        Q.append({"v": key, "kanal": SLUG, "date": cand.strftime("%Y-%m-%d"), "long": cand.strftime("%H:%M"), "shorts": sh,
                  "done_long": False, "done_shorts": 0, "done_thumb": False})
        json.dump(Q, open(QF, "w"), indent=1)
json.dump({"at": dt.datetime.utcnow().isoformat() + "Z", "seconds": sec, "title": M["title"], "stil": "html"},
          open(f"{SRC}/produced.json", "w"), indent=1)
log("FERTIG", M["title"], sec, "s", len(SH), "Shorts")
