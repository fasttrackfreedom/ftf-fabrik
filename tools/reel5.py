"""Reel v5: Kettenfrage. Sprecherstimme (edge-tts) + Untertitel Wort für Wort + Clips aus assets/clips + leise Musik.

Aufruf (Test): python3 tools/reel5.py OUT.mp4 de "Zieh an deinem Finger und es knackt. ..."
Gibt die Länge in Sekunden zurück. Keine Netzquellen außer der Stimme.
"""
import asyncio, json, os, random, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
_S = json.load(open(os.path.join(ROOT, "config/stimme.json"), encoding="utf-8"))
VOICE = {"de": _S["de"], "en": _S["en"]}
RATE = _S.get("rate", "+12%")
FONTS = os.path.join(ROOT, "assets/fonts")


def run(cmd):
    subprocess.run(cmd, check=True)


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    return float(out or 0)


async def _tts(text, voice, mp3):
    import edge_tts
    words = []
    com = edge_tts.Communicate(text, voice, rate=RATE, boundary="WordBoundary")
    with open(mp3, "wb") as f:
        async for ch in com.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append((ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7, ch["text"]))
    return words


def _qwen(text, lang, mp3):
    """Stimme A (Qwen3-TTS Klon aus youtube/anim/voice). Satzweise sprechen, Wortzeiten nach Zeichenlänge verteilen."""
    import soundfile as sf
    import numpy as np
    sys.path.insert(0, os.path.join(ROOT, "youtube/anim/voice"))
    import qwen_voice
    m, pr = qwen_voice._load()
    sents = [x.strip() for x in re.split(r"(?<=[.!?])\s+", text) if x.strip()]
    speed = 1 + float(RATE.strip("%+")) / 100 if RATE else 1.0
    parts, words, t, sr = [], [], 0.25, 24000
    for snt in sents:
        best = None
        for versuch in range(3):
            w, sr = m.generate_voice_clone(text=snt, language="German" if lang == "de" else "English", voice_clone_prompt=pr)
            a = np.asarray(w[0], dtype=np.float32)
            # Stille vorn und hinten kappen
            nz = np.where(np.abs(a) > 0.01)[0]
            if len(nz):
                a = a[max(0, nz[0] - int(0.03 * sr)): nz[-1] + int(0.05 * sr)]
            cps = len(snt) / max(0.1, len(a) / sr)
            print(f"  Satz {len(parts) // 2 + 1}: {len(a) / sr:.1f}s, {cps:.0f} Zeichen/s", flush=True)
            if best is None or abs(cps - 16) < abs(best[1] - 16):
                best = (a, cps)
            if 7 <= cps <= 27 or versuch == 1:
                break
        a = best[0]
        d = len(a) / sr / speed
        toks = snt.split()
        tot = sum(len(x) + 1 for x in toks)
        c = t
        for x in toks:
            dd = d * (len(x) + 1) / tot
            words.append((c, c + dd, re.sub(r"[^\wäöüÄÖÜß%€$,.]", "", x).strip(".,")))
            c += dd
        parts.append(a)
        parts.append(np.zeros(int(0.22 * sr * speed), dtype=np.float32))
        t += d + 0.22
    tmpw = mp3 + ".wav"
    sf.write(tmpw, np.concatenate([np.zeros(int(0.25 * sr * speed), dtype=np.float32)] + parts), sr, subtype="PCM_16")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmpw, "-af", f"atempo={speed:.3f}", "-b:a", "160k", mp3])
    return words


def tts(text, lang, mp3):
    if _S.get("engine") == "qwen":
        try:
            return _qwen(text, lang, mp3)
        except Exception as e:
            print("Qwen Stimme fehlgeschlagen, nehme edge-tts:", e)
    return asyncio.run(_tts(text, VOICE[lang], mp3))


def _ass_time(t):
    t = max(0.0, t)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def _clean(w):
    return w.replace("{", "").replace("}", "").replace("\\", "")


def chunks(words, text):
    """Gruppen von 2 bis 4 Wörtern, Satzende beendet eine Gruppe. Satzzeichen aus dem Originaltext übernehmen."""
    toks = text.split()
    out, cur, ti = [], [], 0
    for (a, b, w) in words:
        disp = w
        # passendes Token mit Satzzeichen suchen
        for j in range(ti, min(ti + 3, len(toks))):
            if re.sub(r"[^\wäöüÄÖÜß%€$]", "", toks[j]).lower() == re.sub(r"[^\wäöüÄÖÜß%€$]", "", w).lower():
                disp, ti = toks[j], j + 1
                break
        cur.append([a, b, disp])
        end = disp[-1:] in ".?!:" or (disp[-1:] == "," and len(cur) >= 2)
        if end or len(cur) >= 3 or len(" ".join(x[2] for x in cur)) > 16:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def ass(words, text, path):
    head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
            "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
            "Alignment, MarginL, MarginR, MarginV, Encoding\n"
            "Style: K,FreeMono,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,7,3,5,90,90,0,1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    lines = []
    groups = chunks(words, text)
    for gi, g in enumerate(groups):
        g_end = groups[gi + 1][0][0] if gi + 1 < len(groups) else g[-1][1] + 0.6
        for wi, (a, b, w) in enumerate(g):
            nxt = g[wi + 1][0] if wi + 1 < len(g) else g_end
            parts = []
            for k, (_, _, ww) in enumerate(g):
                ww = _clean(ww)
                parts.append("{\\c&H00D7FF&}" + ww + "{\\c&HFFFFFF&}" if k == wi else ww)
            txt = " ".join(parts)
            pop = "{\\fscx108\\fscy108\\t(0,90,\\fscx100\\fscy100)}" if wi == 0 else ""
            lines.append(f"Dialogue: 0,{_ass_time(a)},{_ass_time(nxt)},K,,0,0,0,,{{\\pos(540,880)}}{pop}{txt}")
    open(path, "w", encoding="utf-8").write(head + "\n".join(lines) + "\n")


def build(out, text, lang, seed=0, music_path=None):
    rng = random.Random(seed)
    tmp = tempfile.mkdtemp()
    mp3 = os.path.join(tmp, "v.mp3")
    words = tts(text, lang, mp3)
    if not words:
        raise RuntimeError("keine Wortzeiten von der Stimme")
    dur = probe(mp3) + 0.7
    # Clips: Schnitt alle ~2,8 s
    pool = json.load(open(os.path.join(ROOT, "assets/clips/pool.json"), encoding="utf-8"))
    files = [os.path.join(ROOT, "assets/clips", x["file"]) for x in pool]
    rng.shuffle(files)
    n = max(3, int(dur / 2.8) + 1)
    step = dur / n
    segs = []
    for i in range(n):
        src = files[i % len(files)]
        seg = os.path.join(tmp, f"s{i}.mp4")
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{rng.uniform(0, 2.5):.2f}", "-stream_loop", "-1", "-i", src,
             "-t", f"{step:.3f}", "-an", "-vf",
             f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},format=yuv420p",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", seg])
        segs.append(seg)
    lst = os.path.join(tmp, "l.txt")
    open(lst, "w").write("".join(f"file '{s}'\n" for s in segs))
    sub = os.path.join(tmp, "k.ass")
    ass(words, text, sub)
    if not music_path:
        mp = json.load(open(os.path.join(ROOT, "assets/music/pool.json"), encoding="utf-8"))
        music_path = os.path.join(ROOT, "assets/music", rng.choice(mp)["file"])
    subesc = sub.replace(":", "\\:")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", mp3,
         "-stream_loop", "-1", "-i", music_path, "-filter_complex",
         f"[0:v]setpts=N/(30*TB),drawbox=x=0:y=0:w=iw:h=ih:color=black@0.42:t=fill,"
         f"subtitles='{subesc}':fontsdir='{FONTS}',format=yuv420p[v];"
         f"[1:a]loudnorm=I=-15:TP=-1.5,apad[vo];[2:a]volume=0.10,afade=t=out:st={dur - 1:.2f}:d=1[mu];"
         f"[vo][mu]amix=inputs=2:duration=first:normalize=0[a]",
         "-map", "[v]", "-map", "[a]", "-t", f"{dur:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
         "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out])
    return dur


if __name__ == "__main__":
    o, lang, text = sys.argv[1:4]
    print(build(o, text, lang))
