"""Veröffentlicht fällige Einträge aus state/schedule über die Instagram Graph API.

Braucht das GitHub Secret IG_TOKEN (Systemnutzer Token der Meta App "FTF Fabrik").
Bereits veröffentlichte Einträge stehen in state/published.json.
Ohne Token läuft das Skript im Testmodus und zeigt nur an, was fällig wäre.
"""
import json, os, sys, time, glob, datetime, urllib.request, urllib.parse, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
import youtube  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
API = "https://graph.facebook.com/v21.0"
TOKEN = os.environ.get("IG_TOKEN", "")
MAX_TRIES = 3


def call(method, path, params, api=None):
    params = dict({"access_token": TOKEN}, **params)
    data = urllib.parse.urlencode(params).encode()
    if method == "GET":
        req = urllib.request.Request(f"{api or API}/{path}?{data.decode()}")
    else:
        req = urllib.request.Request(f"{api or API}/{path}", data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(e.read().decode()[:500])


def wait_ready(cid, tries=30):
    for _ in range(tries):
        st = call("GET", cid, {"fields": "status_code"}).get("status_code")
        if st == "FINISHED":
            return
        if st == "ERROR":
            raise RuntimeError(f"Container {cid} ERROR")
        time.sleep(10)
    raise RuntimeError(f"Container {cid} nicht fertig")


def already_live(item, ig_id):
    """Meta meldet bei 2207051 einen Fehler, obwohl der Beitrag online ist.
    Vor jedem Feed Versuch prüfen, ob derselbe Text in den letzten 24 h schon live ist."""
    cap = (item.get("caption") or "").strip()
    if item["kind"] == "story" or not cap:
        return None
    since = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=24)
    for m in call("GET", f"{ig_id}/media", {"fields": "id,caption,timestamp", "limit": "25"}).get("data", []):
        ts = datetime.datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z")
        if ts >= since and (m.get("caption") or "").strip() == cap:
            return m["id"]
    return None


def publish(item, ig_id):
    live = already_live(item, ig_id)
    if live:
        print("schon online, kein zweiter Versuch", item["acct"], item["kind"], live)
        return live
    if item["kind"] == "post":
        c = call("POST", f"{ig_id}/media", {"image_url": item["url"], "caption": item["caption"]})
    elif item["kind"] == "carousel":
        kids = []
        for u in item["urls"]:
            k = call("POST", f"{ig_id}/media", {"image_url": u, "is_carousel_item": "true"})
            wait_ready(k["id"])
            kids.append(k["id"])
        c = call("POST", f"{ig_id}/media", {"media_type": "CAROUSEL", "children": ",".join(kids),
                                            "caption": item["caption"]})
    elif item["kind"] == "story":
        c = call("POST", f"{ig_id}/media", {"image_url": item["url"], "media_type": "STORIES"})
    else:
        return reel(item, ig_id)
    wait_ready(c["id"])
    return go_live(c, ig_id)


def reel(item, ig_id, live=True):
    """Reel mit leiser Musik aus dem Instagram Katalog. Klappt der Sound nicht, geht es ohne Musik raus."""
    p = {"video_url": item["url"], "caption": item["caption"], "media_type": "REELS", "share_to_feed": "false"}
    c = None
    if item.get("sound"):
        try:
            snd = item["sound"]
            c = call("POST", f"{ig_id}/media", dict(p, audio_configuration=json.dumps({"audio_id": snd["id"], "audio_volume": snd["laut"], "video_volume": 100})), "https://graph.facebook.com/v24.0")
            wait_ready(c["id"]); print("Sound", snd["titel"])
        except RuntimeError as e:
            print("ohne Sound:", str(e)[:200]); c = None
    if c is None:
        c = call("POST", f"{ig_id}/media", p); wait_ready(c["id"])
    return go_live(c, ig_id) if live else c["id"]


def go_live(c, ig_id):
    for attempt in range(3):  # Meta meldet direkt nach FINISHED manchmal "nicht gefunden"
        try:
            return call("POST", f"{ig_id}/media_publish", {"creation_id": c["id"]})["id"]
        except RuntimeError as e:
            if not any(c in str(e) for c in ("2207006", "2207027")) or attempt == 2:
                raise
            time.sleep(15)


def check(accounts):
    for name, a in accounts.items():
        ig = a["ig_user_id"]
        info = call("GET", ig, {"fields": "username,followers_count,media_count"})
        lim = call("GET", f"{ig}/content_publishing_limit", {"fields": "quota_usage,config"})
        print("OK", name, json.dumps(info), json.dumps(lim))


def main():
    mode = os.environ.get("MODE", "")
    accounts = json.load(open(os.path.join(ROOT, "config/accounts.json")))
    pub_path = os.path.join(ROOT, "state/published.json")
    done = json.load(open(pub_path)) if os.path.exists(pub_path) else {}
    now = datetime.datetime.now(datetime.timezone.utc)
    if TOKEN and mode.startswith("soundtest"):  # soundtest:<reel id>  legt nur einen Entwurf an, veröffentlicht nichts
        sp = json.load(open(os.path.join(ROOT, "config/sound_pool.json")))
        for k in ("spannend", "neugierig", "witzig", "warm"):
            for sid, titel in sp[k]:
                try:
                    c = call("POST", f"{accounts['claudeweg']['ig_user_id']}/media", {"video_url": f"https://claudeweg.vercel.app/m/studio/{mode.split(':')[1]}.mp4", "caption": "Test", "media_type": "REELS", "audio_configuration": json.dumps({"audio_id": sid, "audio_volume": 9, "video_volume": 100})}, "https://graph.facebook.com/v24.0")
                    wait_ready(c["id"]); print("SOUND OK", k, titel)
                except RuntimeError as e:
                    print("SOUND FEHLER", k, titel, str(e)[:300])
        return
    if TOKEN and mode.startswith("highlights"):
        # highlights  oder  highlights:konto:TITEL,TITEL
        parts = mode.split(":")
        only_acct = parts[1] if len(parts) > 1 else None
        only_t = parts[2].split(",") if len(parts) > 2 else None
        base = os.environ.get("MEDIA_BASE_URL", "https://claudeweg.vercel.app")
        order = {"de": ["START", "GRATIS", "BAUPLAN", "FAQ"], "en": ["START", "FREE", "BLUEPRINT", "FAQ"]}
        for name, a in accounts.items():
            if only_acct and name != only_acct:
                continue
            for t in order[a["lang"]]:
                if only_t and t not in only_t:
                    continue
                it = {"kind": "story", "url": f"{base}/brand/hl/{a['lang']}_story_{t}.jpg"}
                print("Highlight Story", name, t, publish(it, a["ig_user_id"]))
                time.sleep(20)
        return
    if TOKEN and mode == "seiten":
        r = call("GET", "me/accounts", {"fields": "id,name,instagram_business_account{id,username}", "limit": 100})
        for pg in r.get("data", []):
            print("SEITE", pg.get("name"), pg.get("id"), (pg.get("instagram_business_account") or {}).get("id"),
                  (pg.get("instagram_business_account") or {}).get("username"))
        return
    if TOKEN and mode == "igpruef":
        r = call("GET", "me/accounts", {"fields": "id,name,access_token", "limit": 100})
        for pg in r.get("data", []):
            try:
                q = urllib.parse.urlencode({
                    "fields": "instagram_business_account{id,username},connected_instagram_account{id,username}",
                    "access_token": pg.get("access_token") or TOKEN})
                try:
                    x = json.loads(urllib.request.urlopen(f"https://graph.facebook.com/v21.0/{pg['id']}?{q}", timeout=30).read())
                except urllib.error.HTTPError as he:
                    x = json.loads(he.read() or b"{}")
            except Exception as e:
                x = {"err": str(e)}
            print("IGP", pg.get("name"), pg.get("id"), json.dumps(x)[:300])
        return
    if TOKEN and mode == "pruefen":
        check(accounts)
        return
    files = sorted(glob.glob(os.path.join(ROOT, "state/schedule/*.json")))[-3:]
    due = []
    for f in files:
        for it in json.load(open(f, encoding="utf-8")):
            if it["kind"] == "yt" and not youtube.enabled():
                continue
            key = it["url"] + ("#yt" if it["kind"] == "yt" else "")
            st = done.get(key, {})
            if st.get("media_id") or st.get("tries", 0) >= MAX_TRIES:
                continue
            if it.get("acct") not in accounts:  # Konto pausiert oder gesperrt (config/accounts_pending.json)
                continue
            # Reels: nur geprüfte 3D Studio Reels gehen raus (tools/studio_plan.py). config/reels_pause hält alles an.
            if it["kind"] == "reel" and (not it.get("studio") or os.path.exists(os.path.join(ROOT, "config/reels_pause"))):
                continue
            at = datetime.datetime.fromisoformat(it["at"])
            if mode == "yt_jetzt" and it["kind"] == "yt" and youtube.enabled() and not any(d["kind"] == "yt" for d in due):
                due.append(it)
                continue
            if mode == "yt_jetzt":
                continue
            if mode == "jetzt" and it["kind"] in ("post", "carousel") and not any(d["acct"] == it["acct"] for d in due):
                due.append(it)
                continue
            if mode == "jetzt":
                continue
            if at <= now and (now - at).total_seconds() < 6 * 3600:
                due.append(it)
    if not TOKEN:
        print(f"Testmodus, kein IG_TOKEN. Fällig: {len(due)}")
        for it in due:
            print(" ", it["acct"], it["kind"], it["at"], it["url"])
        return
    for it in due:
        key = it["url"] + ("#yt" if it["kind"] == "yt" else "")
        st = done.setdefault(key, {"tries": 0})
        try:
            if it["kind"] == "yt":
                st["media_id"] = youtube.upload(it["url"], it["title"], it["caption"], ["ai", "chatgpt", "claude", "automation", "shorts"])
            else:
                st["media_id"] = publish(it, accounts[it["acct"]]["ig_user_id"])
            st["published_at"] = now.isoformat()
            st.pop("error", None)
            print("veröffentlicht", it["acct"], it["kind"], st["media_id"])
        except Exception as e:  # noqa: BLE001
            st["tries"] = st.get("tries", 0) + 1
            st["error"] = str(e)[:300]
            if "2207051" in str(e):  # Sperre durch Meta: nicht wiederholen, sonst Doppelposts
                try:
                    live = already_live(it, accounts[it["acct"]]["ig_user_id"])
                except Exception:  # noqa: BLE001
                    live = None
                if live:
                    st["media_id"] = live
                    st["published_at"] = now.isoformat()
                    st.pop("error", None)
                else:
                    st["tries"] = MAX_TRIES
            if st.get("media_id"):
                print("trotz Fehler 2207051 online", it["acct"], it["kind"], st["media_id"])
            else:
                print("Fehler", it["acct"], it["kind"], st.get("error", ""), file=sys.stderr)
        with open(pub_path, "w") as f:
            json.dump(done, f, indent=1)


if __name__ == "__main__":
    main()
