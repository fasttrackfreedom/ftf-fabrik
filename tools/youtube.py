"""Lädt Reels als YouTube Shorts hoch (Kanal The AI Freeway).

Braucht die GitHub Secrets YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN.
Hinweis: Bis Google das API Audit bestätigt, setzt YouTube neue Uploads automatisch auf privat.
"""
import json, os, urllib.request, urllib.parse, uuid

CID = os.environ.get("YT_CLIENT_ID", "")
CSEC = os.environ.get("YT_CLIENT_SECRET", "")
RTOK = os.environ.get("YT_REFRESH_TOKEN", "")


def enabled():
    return bool(CID and CSEC and RTOK)


def _token():
    data = urllib.parse.urlencode({"client_id": CID, "client_secret": CSEC, "refresh_token": RTOK,
                                   "grant_type": "refresh_token"}).encode()
    with urllib.request.urlopen("https://oauth2.googleapis.com/token", data, timeout=60) as r:
        return json.loads(r.read())["access_token"]


def upload(video_url, title, description, tags):
    with urllib.request.urlopen(video_url, timeout=120) as r:
        video = r.read()
    meta = {"snippet": {"title": title[:100], "description": description[:4900], "tags": tags[:15],
                        "categoryId": "27", "defaultLanguage": "en"},
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}}
    b = uuid.uuid4().hex
    body = (f"--{b}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{json.dumps(meta)}\r\n"
            f"--{b}\r\nContent-Type: video/mp4\r\n\r\n").encode() + video + f"\r\n--{b}--".encode()
    req = urllib.request.Request(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=multipart&part=snippet,status",
        data=body, method="POST",
        headers={"Authorization": f"Bearer {_token()}", "Content-Type": f"multipart/related; boundary={b}"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.loads(r.read())["id"]
    except urllib.error.HTTPError as e:
        raise RuntimeError(e.read().decode()[:500])
