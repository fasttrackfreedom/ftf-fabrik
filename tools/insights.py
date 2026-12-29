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
    """Alle Kennzahlen in einem Abruf (Instagram begrenzt Abrufe je Stunde, das Posten braucht Reserve)."""
    for ms in ([METRICS + REEL, METRICS] if reel else [METRICS, ["reach", "saved", "shares"]]):
        try:
            return {x["name"]: x["values"][0]["value"] for x in call("GET", f"{mid}/insights", {"metric": ",".join(ms)})["data"]}
        except Exception as e:  # noqa: BLE001
            if "request limit" in str(e):
                raise
    return {}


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
            if m["timestamp"][:10] < (datetime.date.today() - datetime.timedelta(days=12)).isoformat():
                m["insights"] = {}
                continue
            m["insights"] = media_insights(m["id"], m.get("media_product_type") == "REELS")
        res["accounts"][name] = {"info": info, "media": media}
        print(name, info.get("followers_count"), "Follower,", len(media), "Medien")
    d = os.path.join(ROOT, "state/insights"); os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, datetime.date.today().isoformat() + ".json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
