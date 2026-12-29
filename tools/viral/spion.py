"""Viral Spion: holt über die offizielle Instagram Schnittstelle (business_discovery) die öffentlichen Zahlen der Vorbild
Konten, findet Ausreißer und zerlegt die besten Reels (Tempo, Schnitte, erster Satz, Ton). Dazu Trend Sounds.
Gespeichert werden nur Kennzahlen, Links und kurze Anfänge. Videos werden nur zum Messen geladen und gleich gelöscht."""
import collections, datetime as dt, json, os, re, statistics as stc, subprocess, sys, tempfile, urllib.error, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
API, TOKEN = "https://graph.facebook.com/v24.0", os.environ["IG_TOKEN"]
acc = json.load(open(f"{ROOT}/config/accounts.json")); ME = acc["claudeweg"]["ig_user_id"]
NOW = dt.datetime.now(dt.timezone.utc); OUT = f"{ROOT}/state/viral"; os.makedirs(OUT, exist_ok=True)


def get(path, **p):
    p["access_token"] = TOKEN
    try:
        return json.loads(urllib.request.urlopen(f"{API}/{path}?{urllib.parse.urlencode(p)}", timeout=60).read())
    except urllib.error.HTTPError as e:
        b = json.loads(e.read() or b"{}").get("error", {})
        return {"error": f"{b.get('code')}/{b.get('error_subcode')} {b.get('message', '')} {b.get('error_user_msg') or ''}"[:260]}
    except Exception as e:  # noqa: BLE001
        return {"error": type(e).__name__}  # nie die Adresse mit Token ausgeben


CTA = {"folgen": r"\bfolg|\bfollow", "speichern": r"speicher|\bsave", "kommentieren": r"kommentier|\bcomment|schreib.{0,20}kommentare", "teilen": r"\bteil(e|t|en)\b|schick|\bshare|\bsend|\btag ", "link_bio": r"link.{0,12}bio|in (my|der|meiner) bio", "frage_am_ende": r"\?\s*(#\S+\s*)*$"}


def feat(m):
    c = m.get("caption") or ""; tags = re.findall(r"#\w+", c); body = re.sub(r"#\w+", "", c).strip(); first = body.split("\n")[0].strip()
    return {"anfang": first[:90], "zeichen": len(body), "tags": [t.lower() for t in tags], "cta": [k for k, r in CTA.items() if re.search(r, body, re.I | re.S)],
            "hook": [k for k, ok in {"frage": "?" in first, "zahl": bool(re.search(r"\d", first)), "du": bool(re.search(r"\b(du|dein\w*|dir|dich|you|your)\b", first, re.I)), "warum_wie": bool(re.match(r"(warum|wieso|wie|was|why|how|what)\b", first, re.I)), "negativ": bool(re.search(r"\b(nie|nicht|kein\w*|stop\w*|never|don.?t|worst|falsch|wrong|gefähr\w*|danger\w*)\b", first, re.I))}.items() if ok]}


def discover():
    F = "username,name,biography,website,followers_count,media_count,media.limit(50){id,caption,like_count,comments_count,view_count,media_type,media_product_type,timestamp,permalink,media_url}"
    K, R, bad = {}, [], {}
    for niche, names in json.load(open(f"{ROOT}/config/viral_vorbilder.json")).items():
        for n in dict.fromkeys(names):
            r = get(ME, fields=f"business_discovery.username({n}){{{F}}}")
            b = r.get("business_discovery")
            if not b:
                bad[n] = r.get("error", "leer"); print("--", n, bad[n][:120]); continue
            reels = [m for m in b.get("media", {}).get("data", []) if m.get("media_product_type") == "REELS" and m.get("view_count")]
            # zu junge Reels (unter 24 h) verzerren den Median
            reels = [m for m in reels if (NOW - dt.datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z")).total_seconds() > 86400]
            med = stc.median([m["view_count"] for m in reels]) if len(reels) >= 5 else None
            ts = sorted(m["timestamp"] for m in b.get("media", {}).get("data", []))
            days = max(1, (dt.datetime.strptime(ts[-1], "%Y-%m-%dT%H:%M:%S%z") - dt.datetime.strptime(ts[0], "%Y-%m-%dT%H:%M:%S%z")).days) if len(ts) > 1 else None
            K[n] = {"nische": niche, "follower": b.get("followers_count"), "reels": len(reels), "median_views": med, "posts_pro_tag": round(len(ts) / days, 2) if days else None,
                    "bio": (b.get("biography") or "")[:160], "bio_link": bool(b.get("website")), "letzter_post": ts[-1][:10] if ts else None}
            print("OK", n, b.get("followers_count"), len(reels), med)
            for m in reels:
                if med:
                    R.append({"konto": n, "nische": niche, "views": m["view_count"], "faktor": round(m["view_count"] / med, 2), "likes": m.get("like_count"), "kommentare": m.get("comments_count"), "datum": m["timestamp"][:10], "link": m["permalink"], **feat(m), "_url": m.get("media_url")})
    return K, R, bad


def patterns(R):
    """Median Faktor mit und ohne Merkmal. Innerhalb der Konten normiert, deshalb vergleichbar."""
    out = {}
    for niche in ["alle"] + sorted({r["nische"] for r in R}):
        S = [r for r in R if niche in ("alle", r["nische"])]; o = {}
        def cmp(name, f):
            a, b = [r["faktor"] for r in S if f(r)], [r["faktor"] for r in S if not f(r)]
            if len(a) >= 15 and len(b) >= 15: o[name] = {"mit": round(stc.median(a), 2), "ohne": round(stc.median(b), 2), "quote_ab_3_mit": round(sum(x >= 3 for x in a) / len(a), 3), "quote_ab_3_ohne": round(sum(x >= 3 for x in b) / len(b), 3), "n_mit": len(a)}
        for k in ("frage", "zahl", "du", "warum_wie", "negativ"): cmp("hook_" + k, lambda r: k in r["hook"])
        for k in CTA: cmp("cta_" + k, lambda r: k in r["cta"])
        cmp("caption_unter_150", lambda r: r["zeichen"] < 150); cmp("caption_ueber_600", lambda r: r["zeichen"] > 600)
        cmp("keine_hashtags", lambda r: not r["tags"]); cmp("hashtags_1_bis_5", lambda r: 1 <= len(r["tags"]) <= 5); cmp("hashtags_ueber_10", lambda r: len(r["tags"]) > 10)
        o["top_hashtags_bei_ausreissern"] = collections.Counter(t for r in S if r["faktor"] >= 2 for t in set(r["tags"])).most_common(15); out[niche] = o
    return out


def sh(*a): return subprocess.run(a, capture_output=True, text=True, timeout=240)


PEERS = ("fakten_max", "haiwayakte", "zackdfilms")  # gleiches 3D Format wie wir, werden immer zerlegt


def deep(r, W):
    """Ein Reel messen: Länge, Schnitte, erster Satz, Sprechtempo, Ton in den ersten Sekunden, Text im ersten Bild."""
    import numpy as np, librosa
    with tempfile.TemporaryDirectory() as d:
        f = d + "/v.mp4"
        try: urllib.request.urlretrieve(r["_url"], f)
        except Exception: return None  # noqa: BLE001
        dur = float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f).stdout or 0)
        if not 3 < dur < 200: return None
        cuts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", sh("ffmpeg", "-hide_banner", "-i", f, "-vf", "scale=320:-1,select='gt(scene,0.3)',showinfo", "-an", "-f", "null", "-").stderr)]
        o = {"laenge": round(dur, 1), "schnitte_pro_10s": round(len(cuts) / dur * 10, 1), "erster_schnitt": round(cuts[0], 1) if cuts else None}
        sh("ffmpeg", "-v", "error", "-y", "-i", f, "-frames:v", "1", "-vf", "scale=1080:-1", d + "/a.png")
        t = re.findall(r"[A-Za-zÄÖÜäöüß]{3,}", sh("tesseract", d + "/a.png", "-", "-l", "deu+eng", "--psm", "11").stdout); o["text_im_ersten_bild"] = len(t)
        sh("ffmpeg", "-v", "error", "-y", "-i", f, "-vn", "-ac", "1", "-ar", "16000", d + "/a.wav")
        if os.path.exists(d + "/a.wav"):
            y, sr = librosa.load(d + "/a.wav", sr=16000)
            seg = [s for s in W.transcribe(y, beam_size=2, vad_filter=True)[0]]; words = sum(len(s.text.split()) for s in seg); sp = sum(s.end - s.start for s in seg)
            o["stimme"] = words > 12
            if words > 12:
                txt = " ".join(s.text.strip() for s in seg); S = re.split(r"(?<=[.!?])\s+", txt)
                o.update(sprich_start=round(seg[0].start, 1), woerter_pro_min=round(words / max(sp, 1) * 60), sprechanteil=round(sp / dur, 2), erster_satz=" ".join(S[0].split()[:14]), worte_erster_satz=len(S[0].split()), du_im_ersten_satz=bool(re.search(r"\b(du|dein\w*|dir|dich|you|your)\b", S[0], re.I)), erste_frage_sek=next((round(s.start, 1) for s in seg if "?" in s.text), None), letzter_satz=" ".join(S[-1].split()[:14]), fragen=txt.count("?"), anzahl_saetze=len(S))
            on = librosa.onset.onset_detect(y=y, sr=sr, units="time"); rms = librosa.feature.rms(y=y)[0]
            o["ton_akzente_erste_3s"] = int((on < 3).sum()); o["ton_akzente_pro_10s"] = round(len(on) / dur * 10, 1); o["leise_stellen_db_unter_stimme"] = round(float(20 * np.log10((np.percentile(rms, 5) + 1e-6) / (np.percentile(rms, 80) + 1e-6))), 1); o["laut_start"] = round(float(20 * np.log10((rms[:30].mean() + 1e-6) / (rms.mean() + 1e-6))), 1)
        return {k: r[k] for k in ("konto", "nische", "views", "faktor", "datum", "link", "anfang", "cta")} | o


def sounds(W):
    import librosa
    res = {}
    for typ in ("music", "original_sound"):
        r = get("ig_audio", audio_type=typ, user_id=ME); L = r.get("audio") or r.get("data") or []
        print("SOUNDS", typ, len(L), r.get("error", "")); res[typ] = []
        if r.get("error"): res[typ + "_fehler"] = r["error"]
        if typ == "music":
            for q in ("suspense instrumental", "curious instrumental", "mystery beat", "documentary background", "phonk instrumental", "playful pizzicato"):
                x = get("ig_audio", audio_type="music", user_id=ME, search_query=q); L = L + [dict(a, _q=q) for a in (x.get("audio") or x.get("data") or [])[:6]]
        for a in L[:60]:
            e = {"id": a.get("audio_id") or a.get("id"), "titel": a.get("title"), "von": a.get("display_artist") or a.get("ig_username"), "sek": round((a.get("duration_in_ms") or 0) / 1000), "suche": a.get("_q", "trend"), "werbung_ok": a.get("is_ads_eligible")}
            u = a.get("download_url")
            if u and typ == "music":
                try:
                    with tempfile.TemporaryDirectory() as t:
                        urllib.request.urlretrieve(u, t + "/a"); sh("ffmpeg", "-v", "error", "-y", "-i", t + "/a", "-t", "45", "-ac", "1", "-ar", "16000", t + "/a.wav"); y, sr = librosa.load(t + "/a.wav", sr=16000)
                    w = " ".join(s.text for s in W.transcribe(y, beam_size=1, vad_filter=True)[0]).split(); e["gesang"] = len(w) > 6
                    e["start_leise"] = bool(abs(y[:sr]).max() < 0.05); e["bpm"] = round(float(librosa.feature.tempo(y=y, sr=sr)[0]))
                except Exception as x: e["fehler"] = type(x).__name__  # noqa: BLE001
            res[typ].append(e)
    return res


def main():
    from faster_whisper import WhisperModel
    W = WhisperModel("base", device="cpu", compute_type="int8")
    K, R, bad = discover(); R.sort(key=lambda r: -r["faktor"])
    cut = (NOW - dt.timedelta(days=90)).date().isoformat(); per, D = collections.Counter(), []
    for r in R:
        if len(D) >= int(os.environ.get("TIEFE", "30")) or r["faktor"] < 2: break
        if r["_url"] and r["datum"] >= cut and per[r["konto"]] < 2 and per["n:" + r["nische"]] < 8:
            x = deep(r, W)
            if x: D.append(x); per[r["konto"]] += 1; per["n:" + r["nische"]] += 1; print("TIEF", x["konto"], x["faktor"], x["laenge"], x.get("erster_satz"))
    P = [x for x in (deep(r, W) for r in [r for r in R if r["konto"] in PEERS and r["_url"]][:36]) if x]
    for x in P: print("PEER", x["konto"], x["views"], x["faktor"], x["laenge"])
    # Gegenprobe: gleiche Messung bei schwachen Reels derselben Konten
    G = []
    for r in reversed(R):
        if len(G) >= len(D) // 2: break
        if r["_url"] and r["faktor"] < .7 and r["datum"] >= cut and per[r["konto"]] and per["g:" + r["konto"]] < 1:
            x = deep(r, W)
            if x: G.append(x); per["g:" + r["konto"]] += 1
    top = [{k: v for k, v in r.items() if k != "_url"} for r in R if r["faktor"] >= 2 and r["datum"] >= cut][:80]
    J = lambda n, o: json.dump(o, open(f"{OUT}/{n}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    J("konten", {"stand": NOW.isoformat(), "konten": K, "nicht_abrufbar": bad}); J("ausreisser", top); J("muster", {"stand": NOW.isoformat(), "reels": len(R), **patterns(R)})
    J("zerlegt", {"stark": D, "schwach": G, "vorbilder_3d": P, "vorbilder_3d_alle": [{k: v for k, v in r.items() if k != "_url"} for r in R if r["konto"] in PEERS]}); J("eigene_bios", {a: {k: x.get(k) for k in ("username", "biography", "website", "followers_count")} for a, x in ((a, get(c["ig_user_id"], fields="username,biography,website,followers_count")) for a, c in acc.items())}); J("sounds", {"stand": NOW.isoformat(), **sounds(W)})
    print(len(K), "Konten", len(R), "Reels", len(top), "Ausreißer", len(D), "zerlegt")


main()
