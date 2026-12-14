"""Funnel Automatik: Wer AUTOPILOT kommentiert oder per DM schreibt, bekommt automatisch den Link.

Läuft bei jedem Takt nach dem Veröffentlichen (Workflow "Veröffentlichen").
- Kommentare: letzte 15 Medien je Konto. Treffer bekommen eine private Antwort (DM) und eine öffentliche
  Antwort unter dem Kommentar ("Check deine DMs").
- DMs: letzte Unterhaltungen über die verknüpfte Facebook Seite (Instagram Messaging), Antwort innerhalb 24 h.
Gemerkt wird alles in state/dm.json, damit niemand doppelt angeschrieben wird.
Voraussetzung in der Instagram App: Einstellungen > Nachrichten > "Zugriff auf Nachrichten erlauben" an.
"""
import json, os, sys, datetime
sys.path.insert(0, os.path.dirname(__file__))
from publish import call, ROOT, TOKEN  # noqa: E402

KEY = "autopilot"
TEXT = {
    "de": {"dm": "Hey, schön dass du da bist!\n\nDiese Seite läuft komplett automatisch: Ideen, Texte, Design, Posting "
                 "und sogar diese Nachricht. Genau so ein System bekommst du bei FAST TRACK FREEDOM.\n\n"
                 "Hier siehst du, wie es funktioniert: {link}",
           "pub": "Check deine DMs, ich habe dir alles geschickt."},
    "en": {"dm": "Hey, glad you're here!\n\nThis page runs 100% on autopilot: ideas, copy, design, posting and even "
                 "this message. You can get the exact same system with FAST TRACK FREEDOM.\n\n"
                 "Here's how it works: {link}",
           "pub": "Check your DMs, I just sent you everything."},
}
STATE = os.path.join(ROOT, "state/dm.json")


def load():
    return json.load(open(STATE)) if os.path.exists(STATE) else {"comments": {}, "users": {}, "errors": []}


_PAGES = None


def page_token(page_id, ig_id=None):
    """Seiten Token über me/accounts holen (Zuordnung per Instagram Konto), sonst direkt über die Seiten ID."""
    global _PAGES
    if _PAGES is None:
        try:
            _PAGES = call("GET", "me/accounts", {"fields": "id,name,access_token,instagram_business_account",
                                                 "limit": 100}).get("data", [])
            print("Seiten gefunden:", [(p.get("name"), p.get("id"), (p.get("instagram_business_account") or {}).get("id"))
                                       for p in _PAGES])
        except Exception as e:  # noqa: BLE001
            print("me/accounts Fehler:", str(e)[:200])
            _PAGES = []
    for p in _PAGES:
        if (p.get("instagram_business_account") or {}).get("id") == ig_id or p.get("id") == page_id:
            return p["access_token"]
    return call("GET", page_id, {"fields": "access_token"})["access_token"]


def send_dm(page_id, ptok, recipient, text):
    import urllib.request, urllib.parse
    data = urllib.parse.urlencode({"recipient": json.dumps(recipient), "message": json.dumps({"text": text}),
                                   "access_token": ptok}).encode()
    req = urllib.request.Request(f"https://graph.facebook.com/v21.0/{page_id}/messages", data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(e.read().decode()[:400])


def main():
    if not TOKEN:
        print("kein IG_TOKEN"); return
    st = load()
    accounts = json.load(open(os.path.join(ROOT, "config/accounts.json")))
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    for name, a in accounts.items():
        lang, ig, page = a["lang"], a["ig_user_id"], a.get("page_id")
        link = a.get("funnel_url", "https://fasttrackfreedom.de")
        ptok = None
        if page or ig:
            try:
                ptok = page_token(page, ig)
            except Exception as e:  # noqa: BLE001
                st["errors"] = (st["errors"] + [f"{now} {name} page_token: {str(e)[:200]}"])[-30:]
        # Kommentare
        try:
            media = call("GET", f"{ig}/media", {"fields": "id", "limit": 15}).get("data", [])
        except Exception as e:  # noqa: BLE001
            media = []
            st["errors"] = (st["errors"] + [f"{now} {name} media: {str(e)[:200]}"])[-30:]
        for m in media:
            try:
                cs = call("GET", f"{m['id']}/comments", {"fields": "id,text,username,timestamp", "limit": 50}).get("data", [])
            except Exception:  # noqa: BLE001
                continue
            for c in cs:
                if KEY not in (c.get("text") or "").lower() or c["id"] in st["comments"]:
                    continue
                res = {"at": now, "acct": name, "user": c.get("username")}
                if ptok:
                    try:
                        send_dm(page, ptok, {"comment_id": c["id"]}, TEXT[lang]["dm"].format(link=link))
                        res["dm"] = "ok"
                    except Exception as e:  # noqa: BLE001
                        res["dm"] = str(e)[:200]
                try:
                    call("POST", f"{c['id']}/replies", {"message": TEXT[lang]["pub"] if res.get("dm") == "ok"
                                                        else TEXT[lang]["dm"].format(link=link)})
                    res["reply"] = "ok"
                except Exception as e:  # noqa: BLE001
                    res["reply"] = str(e)[:200]
                st["comments"][c["id"]] = res
                print("Kommentar", name, c.get("username"), res)
        # DMs
        if ptok:
            try:
                conv = call("GET", f"{page}/conversations", {
                    "platform": "instagram", "access_token": ptok,
                    "fields": "participants,updated_time,messages.limit(1){message,from,created_time}"}).get("data", [])
            except Exception as e:  # noqa: BLE001
                conv = []
                st["errors"] = (st["errors"] + [f"{now} {name} conversations: {str(e)[:200]}"])[-30:]
            for cv in conv:
                msgs = (cv.get("messages") or {}).get("data", [])
                if not msgs:
                    continue
                last = msgs[0]
                frm = (last.get("from") or {}).get("id")
                if not frm or frm == ig or KEY not in (last.get("message") or "").lower():
                    continue
                key = f"{frm}:{last.get('created_time')}"
                if key in st["users"]:
                    continue
                try:
                    send_dm(page, ptok, {"id": frm}, TEXT[lang]["dm"].format(link=link))
                    st["users"][key] = {"at": now, "acct": name, "dm": "ok"}
                except Exception as e:  # noqa: BLE001
                    st["users"][key] = {"at": now, "acct": name, "dm": str(e)[:200]}
                print("DM", name, st["users"][key])
    json.dump(st, open(STATE, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
