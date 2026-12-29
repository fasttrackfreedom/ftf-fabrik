"""Schreibt Instagram Kennzahlen nach state/insights/DATUM.json (für den Chef Agenten).

Pro Konto: Follower, Beitragsanzahl und für die letzten 40 Medien Likes, Kommentare
und, soweit verfügbar, Reichweite, Speicherungen, Shares, Aufrufe.
"""
import json, os, datetime, sys
sys.path.insert(0, os.path.dirname(__file__))
from publish import call, ROOT, TOKEN  # noqa: E402

METRICS = ["reach", "saved", "shares", "views", "total_interactions"]
REEL = ["ig_reels_avg_watch_time", "reels_skip_rate"]  # Haltedauer in ms, Anteil der in den ersten 3 s wegwischt


def media_insights(mid, reel=False):
    out = {}
    for m in METRICS + (REEL if reel else []):
        try:
            r = call("GET", f"{mid}/insights", {"metric": m})
            out[m] = r["data"][0]["values"][0]["value"]
        except Exception:  # noqa: BLE001  Metrik für diesen Medientyp nicht verfügbar
            pass
    return out


def main():
    if not TOKEN:
        print("kein IG_TOKEN"); return
    accounts = json.load(open(os.path.join(ROOT, "config/accounts.json")))
    res = {"generated": datetime.datetime.now(datetime.timezone.utc).isoformat(), "accounts": {}}
    for name, a in accounts.items():
        ig = a["ig_user_id"]
        info = call("GET", ig, {"fields": "username,followers_count,media_count"})
        media = call("GET", f"{ig}/media", {"fields": "id,media_type,media_product_type,caption,timestamp,like_count,comments_count,permalink", "limit": 40}).get("data", [])
        for m in media:
            m["caption"] = (m.get("caption") or "")[:120]
            m["insights"] = media_insights(m["id"], m.get("media_product_type") == "REELS")
        res["accounts"][name] = {"info": info, "media": media}
        print(name, info.get("followers_count"), "Follower,", len(media), "Medien")
    d = os.path.join(ROOT, "state/insights"); os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, datetime.date.today().isoformat() + ".json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
