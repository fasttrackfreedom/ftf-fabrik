"""Reel v4: echte Stock Clips (Pexels, sonst Wikimedia Commons) + freie Musik (Openverse, CC0/CC BY)
+ Schnitt auf den Beat + Text Vorlage aus design._reel_text.

Aufruf: python3 tools/reel4.py OUT.mp4 "HOOK" de "dubai skyline,luxury car,yacht" "hip hop beat"
Schreibt OUT.json mit Quellen und Lizenzen (für die Caption, CC BY braucht Namensnennung).
"""
import json, os, random, re, subprocess, sys, tempfile, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(__file__))
import design  # noqa: E402

UA = {"User-Agent": "FTF-Fabrik/1.0 (https://fasttrackfreedom.de)"}
W, H, FPS = 1080, 1920, 30


def get(url, headers=None, raw=False):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=90) as r:
        data = r.read()
    return data if raw else json.loads(data)


def pexels_clips(query, n, key):
    js = get("https://api.pexels.com/videos/search?" + urllib.parse.urlencode(
        {"query": query, "orientation": "portrait", "per_page": 15}), {"Authorization": key})
    out = []
    for v in js.get("videos", []):
        files = [f for f in v["video_files"] if (f.get("height") or 0) >= 1280 and (f.get("width") or 0) < (f.get("height") or 0)]
        if not files:
            continue
        f = min(files, key=lambda f: abs(f["height"] - 1920))
        out.append({"url": f["link"], "src": v["url"], "license": "Pexels License", "by": v["user"]["name"]})
    random.shuffle(out)
    return out[:n]


def commons_clips(query, n):
    js = get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query", "format": "json", "generator": "search", "gsrnamespace": 6, "gsrlimit": 30,
        "gsrsearch": f"filetype:video {query}", "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata"}))
    out = []
    for p in (js.get("query", {}).get("pages", {}) or {}).values():
        ii = (p.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata", {})
        lic = md.get("LicenseShortName", {}).get("value", "")
        if not any(x in lic for x in ("CC0", "Public domain", "CC BY")):
            continue
        if (ii.get("height") or 0) < 700 or (ii.get("size") or 0) > 150_000_000:
            continue
        by = re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", "")).strip()[:60]
        out.append({"url": ii["url"], "src": ii.get("descriptionurl", ""), "license": lic, "by": by})
    random.shuffle(out)
    return out[:n]


def music(query, avoid=()):
    js = get("https://api.openverse.org/v1/audio/?" + urllib.parse.urlencode({
        "q": query, "license": "cc0,by", "category": "music", "page_size": 20}))
    cands = [a for a in js.get("results", []) if a.get("url") and 40000 <= (a.get("duration") or 0) <= 400000
             and a.get("id") not in avoid]
    random.shuffle(cands)
    for a in cands:
        try:
            data = get(a["url"], raw=True)
            if len(data) > 200000:
                return data, {"id": a.get("id"), "title": a.get("title"), "by": a.get("creator"),
                              "license": f"CC {a.get('license', '').upper()}", "src": a.get("foreign_landing_url")}
        except Exception:
            continue
    raise RuntimeError("keine Musik gefunden")


def beats(path):
    import librosa
    y, sr = librosa.load(path, sr=22050, mono=True, offset=1, duration=40)
    tempo, bt = librosa.beat.beat_track(y=y, sr=sr)
    t = librosa.frames_to_time(bt, sr=sr) + 1
    tempo = float(tempo[0]) if hasattr(tempo, "__len__") else float(tempo)
    return tempo, [float(x) for x in t]


def run(cmd):
    subprocess.run(cmd, check=True)


def bright(src, t):
    from PIL import Image, ImageStat
    p = src + ".png"
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", src, "-frames:v", "1",
                        "-vf", "scale=160:-1", p])
    if r.returncode or not os.path.exists(p):
        return 0
    return ImageStat.Stat(Image.open(p).convert("L")).mean[0]


def good_offset(src):
    best = (0, 1.0)
    for t in (0.5, 1.5, 3, 6, 10, 15, 22, 30):
        b = bright(src, t)
        if b > best[0]:
            best = (b, t)
        if b > 70:
            return t, b
    return best[1], best[0]


def build(out, hook, lang, queries, mquery=None, seconds=10, cta=True, music_path=None, music_info=None, local=None):
    tmp = tempfile.mkdtemp()
    key = os.environ.get("PEXELS_KEY", "").strip()
    clips = [{"path": p, "src": p} for p in (local or [])]
    for q in ([] if local else queries):
        try:
            clips += pexels_clips(q, 2, key) if key else commons_clips(q, 4)
        except Exception as e:
            print("Clipsuche", q, e)
    if len(clips) < 3:
        raise RuntimeError(f"zu wenige Clips: {len(clips)}")
    random.shuffle(clips)
    if music_path:
        mp, minfo = music_path, music_info
    else:
        mdata, minfo = music(mquery)
        mp = os.path.join(tmp, "m.audio")
        open(mp, "wb").write(mdata)
    try:
        tempo, bt = beats(mp)
    except Exception as e:
        print("Beat", e)
        tempo, bt = 0.0, [0.0]
    start = bt[0]
    cuts = [b - start for b in bt[::4] if b - start <= seconds + 0.01]
    if len(cuts) < 3:
        step = max(1.6, seconds / 5)
        cuts = [i * step for i in range(int(seconds / step) + 1)]
    if cuts[-1] < seconds - 0.05:
        cuts.append(seconds)
    good = []
    for j, c in enumerate(clips):
        if len(good) >= 4:
            break
        if c.get("path"):
            src = c["path"]
        else:
            src = os.path.join(tmp, f"c{j}.src")
            try:
                open(src, "wb").write(get(c["url"], raw=True))
            except Exception as e:
                print("Download", e)
                continue
        t, b = good_offset(src)
        print("Clip", c["src"], "Helligkeit", round(b), "ab", t)
        if b >= 45:
            good.append((src, t, c))
    if len(good) < 2:
        raise RuntimeError("zu wenige helle Clips")
    segs, used = [], []
    for i in range(len(cuts) - 1):
        src, t0, c = good[i % len(good)]
        if c not in used:
            used.append(c)
        d = cuts[i + 1] - cuts[i]
        seg = os.path.join(tmp, f"s{i}.mp4")
        ss = (t0 + (i // len(good)) * 2.5) % 3.5
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{ss:.2f}", "-i", src, "-t", f"{d:.3f}", "-an",
             "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},"
                    "eq=saturation=1.15:contrast=1.05,format=yuv420p",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", seg])
        segs.append(seg)
    lst = os.path.join(tmp, "l.txt")
    open(lst, "w").write("".join(f"file '{s}'\n" for s in segs))
    design._reel_text(hook, lang, W, H, cta).save(os.path.join(tmp, "t.png"))
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
         "-loop", "1", "-i", os.path.join(tmp, "t.png"), "-ss", f"{start:.3f}", "-i", mp,
         "-filter_complex",
         "[0:v]setpts=N/(30*TB),drawbox=x=0:y=0:w=iw:h=ih:color=black@0.18:t=fill[d];[d][1:v]overlay=0:0:shortest=1,format=yuv420p[v];"
         f"[2:a]afade=t=in:d=0.3,afade=t=out:st={seconds - 1.2:.2f}:d=1.2[a]",
         "-map", "[v]", "-map", "[a]", "-t", str(seconds), "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "22", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out])
    meta = {"clips": used, "music": minfo, "tempo": tempo, "cuts": cuts}
    json.dump(meta, open(out.rsplit(".", 1)[0] + ".json", "w"), ensure_ascii=False, indent=1)
    return meta


if __name__ == "__main__":
    o, hook, lang, qs, mq = sys.argv[1:6]
    print(json.dumps(build(o, hook, lang, [q.strip() for q in qs.split(",")], mq), ensure_ascii=False, indent=1))


def build_images(out, hook, lang, images, music_path, seconds=10, cta=False):
    """Reel aus Luxus Bildern mit langsamem Zoom (Ken Burns), Schnitt auf den Beat."""
    tmp = tempfile.mkdtemp()
    try:
        tempo, bt = beats(music_path)
        start = bt[0]
        cuts = [b - start for b in bt[::4] if b - start <= seconds + 0.01]
    except Exception:
        start, cuts = 0.0, []
    if len(cuts) < 3:
        cuts = [i * 2.5 for i in range(int(seconds / 2.5) + 1)]
    if cuts[-1] < seconds - 0.05:
        cuts.append(seconds)
    segs = []
    for i in range(len(cuts) - 1):
        img = images[i % len(images)]
        d = cuts[i + 1] - cuts[i]
        frames = max(2, int(round(d * FPS)))
        zin = i % 2 == 0
        z = "min(1+0.0012*on,1.25)" if zin else "max(1.18-0.0012*on,1.0)"
        seg = os.path.join(tmp, f"s{i}.mp4")
        run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", img, "-frames:v", str(frames), "-an",
             "-vf", f"scale=1620:2880,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS},"
                    "eq=saturation=1.1:contrast=1.05,format=yuv420p",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", seg])
        segs.append(seg)
    lst = os.path.join(tmp, "l.txt")
    open(lst, "w").write("".join(f"file '{s}'\n" for s in segs))
    design._reel_text(hook, lang, W, H, cta).save(os.path.join(tmp, "t.png"))
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
         "-loop", "1", "-i", os.path.join(tmp, "t.png"), "-ss", f"{start:.3f}", "-i", music_path,
         "-filter_complex",
         "[0:v]setpts=N/(30*TB),drawbox=x=0:y=0:w=iw:h=ih:color=black@0.45:t=fill[d];[d][1:v]overlay=0:0:shortest=1,format=yuv420p[v];"
         f"[2:a]afade=t=in:d=0.3,afade=t=out:st={seconds - 1.2:.2f}:d=1.2[a]",
         "-map", "[v]", "-map", "[a]", "-t", str(seconds), "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "22", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out])
