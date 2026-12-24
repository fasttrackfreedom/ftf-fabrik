"""Produziert die Shorts eines Tages fuer alle Kanaele mit "stil": "sim" (Circle).
Aufruf: python3 youtube/circle/circle_day.py <repo>   (fuellt den Vorrat auf 2 Tage)
Ausgabe je Tag: site/yt/<slug>/dJJJJ-MM-TT/short1..N.mp4 + meta.json, Eintrag in youtube/<slug>/QUEUE.json"""
import datetime as dt, json, os, random, subprocess, sys
ROOT = os.path.abspath(sys.argv[1]); HERE = os.path.dirname(os.path.abspath(__file__))
TZ = dt.timezone(dt.timedelta(hours=1))
for K in json.load(open(f"{ROOT}/youtube/kanaele.json")):
    if K.get("stil") != "sim" or not K.get("aktiv", True):
        continue
    slug = K["slug"]; times = K.get("short_slots") or ["08:00", "09:15", "10:30", "11:45", "13:00", "14:15", "15:30", "16:45", "18:00", "19:15", "20:30", "21:45"]
    QF = f"{ROOT}/youtube/{slug}/QUEUE.json"; os.makedirs(os.path.dirname(QF), exist_ok=True)
    Q = json.load(open(QF)) if os.path.exists(QF) else []
    now = dt.datetime.now(TZ).replace(tzinfo=None)
    have = {e["date"] for e in Q}
    open_days = [e for e in Q if e.get("done_shorts", 0) < len(e.get("shorts", []))]
    day = now.date()
    made = 0; guard = 0
    while len(open_days) + made < 2 and made < 3 and guard < 10:
        guard += 1
        ds = day.isoformat()
        if ds in have:
            day += dt.timedelta(days=1); continue
        slots = [t for t in times if dt.datetime.combine(day, dt.time.fromisoformat(t)) > now + dt.timedelta(hours=2)]
        if len(slots) < min(4, len(times)):
            day += dt.timedelta(days=1); continue
        v = f"d{ds}"; OUT = f"{ROOT}/site/yt/{slug}/{v}"; os.makedirs(OUT, exist_ok=True)
        rnd = random.Random(f"{slug}-{ds}")
        modes = [1, 2, 3] * 4; rnd.shuffle(modes)
        shorts = []
        for i, t in enumerate(slots, 1):
            f = f"{OUT}/short{i}.mp4"
            subprocess.run([sys.executable, f"{HERE}/make_short.py", f, str(modes[i - 1]), str(rnd.randint(1, 10 ** 9))], check=True)
            m = json.load(open(f[:-4] + ".json")); os.remove(f[:-4] + ".json")
            shorts.append({"file": f"short{i}.mp4", "title": m["title"], "description": m["description"]})
        json.dump({"title": "", "description": "", "shorts": shorts, "parts": 0, "kanal": slug, "channel_id": K.get("channel_id")},
                  open(f"{OUT}/meta.json", "w"), ensure_ascii=False)
        Q.append({"v": f"{slug}/{v}", "kanal": slug, "date": ds, "long": None, "shorts": slots, "nur_shorts": True,
                  "done_long": True, "done_shorts": 0, "done_thumb": True})
        json.dump(Q, open(QF, "w"), indent=1)
        made += 1; have.add(ds); day += dt.timedelta(days=1)
        print(slug, ds, len(slots), "Shorts", flush=True)
