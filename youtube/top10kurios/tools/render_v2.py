"""Render v2: langes Video (mind. 10:30) plus 6 Shorts als Ausschnitte daraus.
Aufruf: python3 render_v2.py <ordner mit script.json, timing.json, audio/, small/> <pick.json> <ausgabe>
"""
import json, os, re, subprocess, sys

D, PICKF, OUT = [os.path.abspath(x) for x in sys.argv[1:4]]
TMP = OUT + "/tmp"; os.makedirs(TMP, exist_ok=True)
S = json.load(open(D + "/script.json")); T = json.load(open(D + "/timing.json"))
PICK = json.load(open(PICKF)); PLAN = json.load(open(D + "/shorts_plan.json"))
FPS, GAP, SEGPAD = 30, 0.18, 0.5
FONT = "Poppins"


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(" ".join(cmd)[:300]); print(r.stderr[-1500:]); sys.exit(1)


def ts(t):
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def clip(img, d, out, w, h, idx):
    sw, sh = int(w * 1.12), int(h * 1.12)
    x = f"(iw-ow)*t/{d:.3f}" if idx % 2 == 0 else f"(iw-ow)*(1-t/{d:.3f})"
    run(["ffmpeg", "-y", "-loop", "1", "-t", f"{d:.3f}", "-i", f"{D}/small/{img}.jpg", "-vf",
         f"scale={sw}:{sh}:force_original_aspect_ratio=increase,crop={sw}:{sh},crop={w}:{h}:x='{x}':y='(ih-oh)/2',"
         f"eq=brightness=-0.04:saturation=1.08,format=yuv420p", "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "20", "-an", out])


PROMO = os.environ.get("YT_PROMO", "Übrigens, dieser Kanal läuft komplett automatisch mit KI. Wie du mit deinem eigenen YouTube Kanal Geld verdienen kannst, erfährst du über den Link in der Bio.")


PROMO_SHORT = "Dieser Kanal läuft komplett mit KI. Eigenen Kanal starten? Link in der Bio."


def promo(short=False):
    """Gesprochener Hinweis auf den KI Kanal, wird an jedes Video angehaengt (kurz bei Shorts)."""
    import wave
    text = PROMO_SHORT if short else PROMO
    f = f"{D}/audio/promo_short.wav" if short else f"{D}/audio/promo.wav"
    if not os.path.exists(f):
        voice = os.environ.get("YT_VOICE", os.path.expanduser("~/voices/de_DE-thorsten-high.onnx"))
        subprocess.run([sys.executable, "-m", "piper", "-m", voice, "-f", f, "--length-scale", "0.95"], input=text.encode(), check=True, capture_output=True)
    with wave.open(f) as w:
        return {"file": os.path.basename(f), "text": text, "dur": round(w.getnframes() / w.getframerate(), 3), "promo": True}


def words(text, n):
    w = text.split(); return [" ".join(w[i:i + n]) for i in range(0, len(w), n)]


def render(name, parts, W, H, title=None, styles=None, capw=6):
    """parts: [(seg_id, [sentence dicts], images, label, display_name)]"""
    clips, audio, ev, t = [], [], [], 0.0
    sil = f"{TMP}/gap.wav"
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=22050:cl=mono", "-t", str(GAP), sil])
    for k, (sid, sents, imgs, label, disp) in enumerate(parts):
        start = t
        for s in sents:
            if s.get("promo"):
                ev.append(("Promo", t, t + s["dur"] + GAP, "Dieser Kanal läuft mit KI\\NEigener Kanal? Link in der Bio"))
            ch = words(s["text"], capw); tot = sum(len(c) for c in ch)
            a = t
            for c in ch:
                d = s["dur"] * len(c) / tot; ev.append(("Cap", a, a + d, c)); a += d
            audio += [f"{D}/audio/{s['file']}", sil]; t += s["dur"] + GAP
        if k < len(parts) - 1 or len(parts) > 1:
            t += SEGPAD; audio.append(f"{TMP}/pad.wav")
        segd = t - start
        if label:
            ev.append(("Num", start, t, "#" + label)); ev.append(("Name", start + 0.2, start + 5.5, disp.upper()))
        if H > W:   # Short: alle 3 Sekunden ein Bildwechsel
            n = max(len(imgs), int(segd // 3) + 1); imgs = [imgs[i % len(imgs)] for i in range(n)]
        per = segd / len(imgs)
        for i, im in enumerate(imgs):
            o = f"{TMP}/{name}_{sid}_{i}.mp4"; clips.append(o)
            if not os.path.exists(o): clip(im, per, o, W, H, i)
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=22050:cl=mono", "-t", str(SEGPAD), f"{TMP}/pad.wav"])
    if title: ev.append(("Title", 0.2, 5.0 if W > H else t, title))
    ev.append(("Mark", 0, t, S.get("brand", "TOP 10 KURIOS")))
    hdr = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "", "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding"]
    lines = hdr + styles + ["", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for st, a, b, txt in ev:
        fx = "{\\fad(250,200)}" if st in ("Num", "Name", "Title", "Promo") else ""
        lines.append(f"Dialogue: 0,{ts(a)},{ts(b)},{st},,0,0,0,,{fx}{txt}")
    open(f"{TMP}/{name}.ass", "w").write("\n".join(lines))
    open(f"{TMP}/{name}_v.txt", "w").write("".join(f"file '{c}'\n" for c in clips))
    open(f"{TMP}/{name}_a.txt", "w").write("".join(f"file '{a}'\n" for a in audio))
    aud = f"{TMP}/{name}.wav"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/{name}_a.txt", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", aud])
    out = f"{OUT}/{name}.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/{name}_v.txt", "-i", aud, "-vf", f"ass={TMP}/{name}.ass",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-shortest", "-movflags", "+faststart", out])
    return out, t


def sty(n, size, col, bold, bs, ol, sh, al, ml, mv, back="&H96000000"):
    return f"Style: {n},{FONT},{size},{col},&H00FFFFFF,&H00000000,{back},{bold},0,0,0,100,100,0,0,{bs},{ol},{sh},{al},{ml},{ml},{mv},1"


LONG = [sty("Cap", 66, "&H00FFFFFF", -1, 1, 4, 1, 2, 140, 70), sty("Num", 150, "&H0000CCFF", -1, 1, 7, 2, 7, 70, 50),
        sty("Name", 64, "&H00FFFFFF", -1, 3, 14, 0, 7, 80, 230, "&HC0000000"), sty("Title", 100, "&H00FFFFFF", -1, 1, 7, 3, 5, 120, 0),
        sty("Mark", 30, "&H80FFFFFF", -1, 1, 2, 0, 9, 40, 30), sty("Promo", 64, "&H0000D7FF", -1, 3, 18, 0, 8, 120, 90, "&HD0000000")]
SHORT = [sty("Cap", 104, "&H00FFFFFF", -1, 1, 6, 2, 5, 70, 0), sty("Num", 1, "&H00FFFFFF", 0, 1, 0, 0, 7, 0, 0),
         sty("Name", 1, "&H00FFFFFF", 0, 1, 0, 0, 7, 0, 0), sty("Title", 84, "&H0000CCFF", -1, 3, 22, 0, 8, 60, 230, "&HC0000000"),
         sty("Mark", 40, "&H90FFFFFF", -1, 1, 2, 0, 2, 40, 180), sty("Promo", 70, "&H0000D7FF", -1, 3, 20, 0, 2, 60, 300, "&HD0000000")]

if __name__ == "__main__":
    parts = [(s["id"], T[s["id"]], PICK[s["id"]], s.get("label"), s.get("name", "")) for s in S["segments"]]
    PR = promo(); PRS = promo(True)
    parts[-1] = (parts[-1][0], parts[-1][1] + [PR], parts[-1][2], parts[-1][3], parts[-1][4])
    out, length = render("long", parts, 1920, 1080, S.get("title_card"), LONG, 6)
    print(out, round(length))
    if length < S.get("min_seconds", 630):
        sys.exit(f"ZU KURZ: {length:.0f} s, Regel: lange Videos mindestens 10:30")
    for n, p in enumerate(PLAN["picks"][:PLAN["per_video"]], 1):
        sents, tot = [], 0.0
        for s in T[p["seg"]][1:]:  # Satz "Platz X." weglassen
            if tot + s["dur"] + GAP > PLAN["max_seconds"]: break
            sents.append(s); tot += s["dur"] + GAP
        imgs = PICK.get("short_" + p["seg"], PICK[p["seg"]])
        print(render(f"short{n}", [(p["seg"], sents + [PRS], imgs, None, "")], 1080, 1920, p["hook"], SHORT, 3))
