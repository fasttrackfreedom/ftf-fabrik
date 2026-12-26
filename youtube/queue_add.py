"""Traegt ein fertiges Video in youtube/<slug>/QUEUE.json ein (idempotent). python3 youtube/queue_add.py <root> <slug> <vNN>"""
import datetime as dt, json, os, sys
root, slug, v = sys.argv[1:4]
K = {k["slug"]: k for k in json.load(open(f"{root}/youtube/kanaele.json"))}.get(slug, {})
M = json.load(open(f"{root}/site/yt/{slug}/{v}/meta.json"))
QF = f"{root}/youtube/{slug}/QUEUE.json"; Q = json.load(open(QF)) if os.path.exists(QF) else []
key = f"{slug}/{v}"
if any(e["v"] == key for e in Q):
    print("schon in der Warteschlange", key); sys.exit(0)
slots = K.get("slots", ["11:00", "18:00"])
now = dt.datetime.now(dt.timezone(dt.timedelta(hours=1))).replace(tzinfo=None)
cand = max([dt.datetime.fromisoformat(e["date"] + "T" + e["long"]) for e in Q if e.get("long")] or [now])
while True:
    nxt = [s for s in slots if s > cand.strftime("%H:%M")]
    cand = (dt.datetime.combine(cand.date(), dt.time.fromisoformat(nxt[0])) if nxt
            else dt.datetime.combine(cand.date() + dt.timedelta(days=1), dt.time.fromisoformat(slots[0])))
    if cand > now + dt.timedelta(hours=20): break
sh = [(cand + dt.timedelta(minutes=15 * (i + 1))).strftime("%H:%M") for i in range(len(M.get("shorts", [])))]
Q.append({"v": key, "kanal": slug, "date": cand.strftime("%Y-%m-%d"), "long": cand.strftime("%H:%M"), "shorts": sh,
          "done_long": False, "done_shorts": 0, "done_thumb": False})
json.dump(Q, open(QF, "w"), indent=1); print("eingeplant", key, cand)
