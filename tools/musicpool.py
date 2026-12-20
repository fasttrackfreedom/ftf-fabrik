"""Legt einen festen Musikpool an: freie Tracks (CC0/CC BY) aus Openverse, je 45 s Ausschnitt als m4a.
Aufruf: python3 tools/musicpool.py [Anzahl]. Ergebnis: assets/music/*.m4a + assets/music/pool.json
"""
import json, os, subprocess, sys, tempfile, time, urllib.parse

sys.path.insert(0, os.path.dirname(__file__))
from reel4 import get  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "assets/music")
QUERIES = ["hip hop instrumental", "trap beat", "motivational", "cinematic epic", "lofi hip hop",
           "inspirational piano", "electronic beat", "chill beat"]


def main(n=30):
    os.makedirs(DIR, exist_ok=True)
    pp = os.path.join(DIR, "pool.json")
    pool = json.load(open(pp)) if os.path.exists(pp) else []
    have = {t["id"] for t in pool}
    for q in QUERIES:
        if len(pool) >= n:
            break
        try:
            js = get("https://api.openverse.org/v1/audio/?" + urllib.parse.urlencode(
                {"q": q, "license": "cc0,by", "category": "music", "page_size": 20}))
        except Exception as e:
            print("Suche", q, e); time.sleep(20); continue
        time.sleep(4)
        print("Treffer", q, len(js.get("results", [])))
        for a in js.get("results", []):
            if len(pool) >= n or len([t for t in pool if t["mood"] == q]) >= 5:
                break
            dur = a.get("duration") or 0
            if a["id"] in have or not a.get("url") or (dur and not (45000 <= dur <= 600000)):
                print("skip", q, a.get("title"), dur, a.get("filetype"))
                continue
            try:
                data = get(a["url"], raw=True)
            except Exception as e:
                print("Download", e); time.sleep(4); continue
            time.sleep(3)
            src = tempfile.mktemp()
            open(src, "wb").write(data)
            out = os.path.join(DIR, f"{a['id']}.m4a")
            r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "15", "-t", "45", "-i", src,
                                "-vn", "-af", "afade=t=in:d=0.3", "-c:a", "aac", "-b:a", "128k", out])
            os.remove(src)
            if r.returncode or not os.path.exists(out) or os.path.getsize(out) < 100000:
                print("ffmpeg/kurz", q, a.get("title"), r.returncode, len(data))
                continue
            pool.append({"id": a["id"], "file": f"{a['id']}.m4a", "title": a.get("title"), "by": a.get("creator"),
                         "license": f"CC {a.get('license', '').upper()}", "src": a.get("foreign_landing_url"), "mood": q})
            have.add(a["id"])
            print("ok", q, a.get("title"), a.get("creator"))
    json.dump(pool, open(pp, "w"), ensure_ascii=False, indent=1)
    print(len(pool), "Tracks im Pool")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 30)
