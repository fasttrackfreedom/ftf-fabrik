"""Plant fertige 3D Studio Reels in die Reel Zeiten der Konten ein.
python3 tools/studio_plan.py [YYYY-MM-DD ...]   (ohne Angabe: heute und morgen, Berlin)
Regeln: jedes Reel genau einmal, nur Reels des eigenen Kontos, kein Ersatz wenn der Vorrat leer ist."""
import datetime, glob, json, os, sys
from zoneinfo import ZoneInfo
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.environ.get("MEDIA_BASE_URL", "https://claudeweg.vercel.app")


def load(p):
    return json.load(open(p, encoding="utf-8"))


def stock():
    out = {}
    for p in glob.glob(f"{ROOT}/tools/studio/reels/*/script.json"):
        d = load(p)
        if os.path.exists(f"{ROOT}/site/m/studio/{d['id']}.mp4"):
            out[d["id"]] = d
    return out


def caption(d, handle):
    de = d["lang"] != "en"
    kopf, _, rest = d["caption"].strip().partition("\n")
    folgen = f"👉 Folge {handle}, jeden Tag ein neues Video." if de else f"👉 Follow {handle} for a new one every day."
    c = f"{kopf}\n{folgen}" + (f"\n\n{rest.strip()}" if rest.strip() else "")
    c += "\n\nDieser Kanal läuft KI automatisiert." if de else "\n\nThis channel runs on AI autopilot."
    if d.get("sources"):
        c += ("\n\nQuelle: " if de else "\n\nSource: ") + "; ".join(d["sources"])
    return c + "\n\n" + " ".join(d["tags"][:5])


def sound(d):
    sp = load(f"{ROOT}/config/sound_pool.json"); L = sp.get((d.get("viral") or {}).get("stimmung"), sp["neugierig"])
    sid, titel = L[sum(map(ord, d["id"])) % len(L)]
    return {"id": sid, "titel": titel, "laut": sp["lautstaerke"]}


def slots(cfg, day):
    pd = dict(cfg.get("per_day") or {})
    if cfg.get("live_since") and (day - datetime.date.fromisoformat(cfg["live_since"])).days >= cfg.get("ramp_days", 7):
        pd = dict(cfg.get("ramp_after") or {"reel": 3})
    return pd.get("reel", 3)


def apply(day):
    path = f"{ROOT}/state/schedule/{day}.json"
    if not os.path.exists(path):
        return
    acc, st, d0 = load(f"{ROOT}/config/accounts.json"), stock(), datetime.date.fromisoformat(day)
    done = load(f"{ROOT}/state/published.json")
    now = datetime.datetime.now(datetime.timezone.utc)
    used = {e["studio"] for f in glob.glob(f"{ROOT}/state/schedule/*.json") for e in load(f) if e.get("studio")}
    used |= {k.rsplit("/", 1)[1][:-4] for k in done if "/m/studio/" in k}
    # alte Reels ohne Studio raus (veröffentlichte bleiben als Verlauf stehen)
    plan = [e for e in load(path) if e["kind"] != "reel" or e.get("studio") or done.get(e["url"], {}).get("media_id")]
    n = 0
    for a, cfg in acc.items():
        free = sorted((d for d in st.values() if d["acct"] == a and d["id"] not in used), key=lambda d: d.get("datum", ""))
        for hm in cfg["times"]["reel"][:slots(cfg, d0)]:
            h, m = map(int, hm.split(":"))
            at = datetime.datetime(d0.year, d0.month, d0.day, h, m, tzinfo=ZoneInfo(cfg["tz"])).astimezone(datetime.timezone.utc)
            if not free or at < now + datetime.timedelta(minutes=15) or any(e["kind"] == "reel" and e["acct"] == a and e["at"] == at.isoformat() for e in plan):
                continue
            d = free.pop(0); used.add(d["id"]); n += 1
            plan.append({"acct": a, "kind": "reel", "studio": d["id"], "url": f"{BASE}/m/studio/{d['id']}.mp4", "caption": caption(d, cfg["handle"]), "at": at.isoformat(), "sound": sound(d)})
    for e in plan:  # bereits geplante, noch nicht veröffentlichte Reels bekommen auch Musik
        if e.get("studio") in st and not e.get("sound") and not done.get(e["url"], {}).get("media_id"): e["sound"] = sound(st[e["studio"]])
    json.dump(sorted(plan, key=lambda e: e["at"]), open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    rest = {a: sum(1 for d in st.values() if d["acct"] == a and d["id"] not in used) for a in acc}
    print(f"Studio Plan {day}: {n} Reels eingeplant, Vorrat {rest}")


if __name__ == "__main__":
    t = datetime.datetime.now(ZoneInfo("Europe/Berlin")).date()
    for x in sys.argv[1:] or [t.isoformat(), (t + datetime.timedelta(days=1)).isoformat()]:
        apply(x)
