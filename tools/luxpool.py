"""Legt einen Pool mit Luxus Bildern an (Openverse, nur CC0 und Public Domain, also ohne Namensnennung).
Jedes Bild wird auf 1080x1920 zugeschnitten. Ergebnis: assets/luxury/*.jpg + assets/luxury/pool.json
Aufruf: python3 tools/luxpool.py [Anzahl]
"""
import io, json, os, sys, time, urllib.parse

sys.path.insert(0, os.path.dirname(__file__))
from reel4 import get  # noqa: E402
from PIL import Image, ImageOps, ImageStat  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "assets/luxury")
QUERIES = ["luxury car", "sports car", "supercar", "yacht", "dubai skyline", "private jet", "penthouse",
           "luxury watch", "mansion pool", "luxury hotel", "skyscraper night", "lamborghini", "ferrari",
           "rolls royce", "porsche", "monaco harbor", "city lights night", "infinity pool"]


def main(n=80):
    os.makedirs(DIR, exist_ok=True)
    pp = os.path.join(DIR, "pool.json")
    pool = json.load(open(pp)) if os.path.exists(pp) else []
    have = {t["id"] for t in pool}
    per_q = max(3, n // len(QUERIES) + 1)
    for q in QUERIES:
        if len(pool) >= n:
            break
        try:
            js = get("https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(
                {"q": q, "license": "cc0,pdm", "size": "large", "mature": "false", "page_size": 20}))
        except Exception as e:
            print("Suche", q, e); time.sleep(30); continue
        time.sleep(4)
        got = 0
        for a in js.get("results", []):
            if got >= per_q or len(pool) >= n:
                break
            if a["id"] in have or not a.get("url"):
                continue
            w, h = a.get("width") or 0, a.get("height") or 0
            if w and w < 1000:
                continue
            try:
                data = get(a["url"], raw=True)
                im = Image.open(io.BytesIO(data)).convert("RGB")
            except Exception as e:
                print("Download", e); time.sleep(3); continue
            time.sleep(2)
            if min(im.size) < 800:
                continue
            b = ImageStat.Stat(im.convert("L")).mean[0]
            if b < 35 or b > 225:
                continue
            im = ImageOps.fit(im, (1080, 1920), Image.LANCZOS, centering=(0.5, 0.5))
            fn = f"{a['id']}.jpg"
            im.save(os.path.join(DIR, fn), quality=86)
            pool.append({"id": a["id"], "file": fn, "q": q, "license": a.get("license"), "src": a.get("foreign_landing_url")})
            have.add(a["id"])
            got += 1
            print("ok", q, a.get("title"))
    json.dump(pool, open(pp, "w"), ensure_ascii=False, indent=1)
    print(len(pool), "Bilder im Pool")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 80)
