"""Rendert langes Top 10 Video (16:9) und Shorts (9:16) aus Stimme, Bildern und Skript."""
import json, os, subprocess, re, sys

SRC = "/mnt/user-data/uploads/ftf-yt/v1"
OUT = "/home/claude/yt/v1/out"
TMP = "/home/claude/yt/v1/tmp"
os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
FPS = 30
PAD = 0.45

PICK = {
    "intro": ["intro_00", "p1_02", "intro_05", "intro_04"],
    "p10": ["p10_00", "p10_04", "p10_02", "p10_05"],
    "p9": ["p9_00", "p9_01", "p9_06", "p9_04"],
    "p8": ["y8b_00", "y8b_02", "y8b_03", "y8b_00"],
    "p7": ["p7_00", "p7_01", "p7_02"],
    "p6": ["x6_00", "p6_01", "x6_02", "p6_02"],
    "p5": ["p5_00", "p5_01", "p5_04", "p5_02", "p5_06"],
    "p4": ["p4_01", "p4_00", "p4_02"],
    "p3": ["p3_01", "p3_00", "p3_01"],
    "p2": ["p2_02", "p2_00", "p2_01"],
    "p1": ["x1_03", "p1_02", "x1_04", "p1_04"],
    "outro": ["outro_00", "outro_01", "outro_02"],
    "s1": ["x1_03", "p1_02", "x1_04", "p1_04", "p1_03"],
    "s2": ["x6_00", "x6_02", "p6_01", "p6_02", "x6_03"],
}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-2000:]); sys.exit(1)


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))


def clip(img, d, out, w, h, idx):
    # langsamer Schwenk, Richtung wechselt je Bild
    sw, sh = int(w * 1.12), int(h * 1.12)
    xexpr = f"(iw-ow)*t/{d:.3f}" if idx % 2 == 0 else f"(iw-ow)*(1-t/{d:.3f})"
    vf = (f"scale={sw}:{sh}:force_original_aspect_ratio=increase,crop={sw}:{sh},"
          f"crop={w}:{h}:x='{xexpr}':y='(ih-oh)/2',eq=brightness=-0.04:saturation=1.08,format=yuv420p")
    run(["ffmpeg", "-y", "-loop", "1", "-t", f"{d:.3f}", "-i", f"{SRC}/small/{img}.jpg", "-vf", vf, "-r", str(FPS),
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an", out])


def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def chunks(text, maxw):
    words = text.split(); out = []; cur = []
    for wd in words:
        cur.append(wd)
        if len(cur) >= maxw or re.search(r"[.!?]$", wd):
            out.append(" ".join(cur)); cur = []
    if cur: out.append(" ".join(cur))
    return out


def captions(text, start, d, maxw):
    cs = chunks(text, maxw)
    total = sum(len(c) + 6 for c in cs)
    t = start; ev = []
    for c in cs:
        cd = d * (len(c) + 6) / total
        ev.append((t, t + cd, c)); t += cd
    return ev


def build(kind, seg_ids, texts, labels, names, title_card=None):
    long = kind == "long"
    W, H = (1920, 1080) if long else (1080, 1920)
    clips, wavs, events, t = [], [], [], 0.0
    for sid in seg_ids:
        wav = f"{SRC}/audio/{sid}.wav"; ad = dur(wav); d = ad + PAD
        imgs = PICK[sid]; per = d / len(imgs)
        for i, im in enumerate(imgs):
            o = f"{TMP}/{kind}_{sid}_{i}.mp4"
            if not os.path.exists(o): clip(im, per, o, W, H, i)
            clips.append(o)
        wavs.append((wav, ad))
        for a, b, c in captions(texts[sid], t, ad, 6 if long else 3):
            events.append(("Cap", a, b, c))
        if labels.get(sid):
            events.append(("Num", t, t + d, labels[sid]))
            events.append(("Name", t + 0.2, t + 5.5, names[sid].upper()))
        t += d
    if title_card:
        events.append(("Title", 0.3, 5.0 if long else t, title_card))
    events.append(("Mark", 0, t, "TOP 10 KURIOS"))
    # ASS
    if long:
        styles = [
            "Style: Cap,Poppins,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,4,1,2,140,140,70,1",
            "Style: Num,Poppins,150,&H0000CCFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,7,2,7,70,70,50,1",
            "Style: Name,Poppins,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&HC0000000,-1,0,0,0,100,100,1,0,3,14,0,7,80,80,230,1",
            "Style: Title,Poppins,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,7,3,5,120,120,0,1",
            "Style: Mark,Poppins,30,&H80FFFFFF,&H00FFFFFF,&H80000000,&H00000000,-1,0,0,0,100,100,2,0,1,2,0,9,40,40,30,1",
        ]
    else:
        styles = [
            "Style: Cap,Poppins,104,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,6,2,5,70,70,0,1",
            "Style: Num,Poppins,1,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1",
            "Style: Name,Poppins,1,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1",
            "Style: Title,Poppins,84,&H0000CCFF,&H00FFFFFF,&H00000000,&HC0000000,-1,0,0,0,100,100,0,0,3,22,0,8,60,60,230,1",
            "Style: Mark,Poppins,40,&H90FFFFFF,&H00FFFFFF,&H80000000,&H00000000,-1,0,0,0,100,100,2,0,1,2,0,2,40,40,180,1",
        ]
    ass = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "", "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           *styles, "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for st, a, b, txt in events:
        fx = "{\\fad(250,200)}" if st in ("Num", "Name", "Title") else ""
        if st == "Num": txt = "#" + txt
        ass.append(f"Dialogue: 0,{ts(a)},{ts(b)},{st},,0,0,0,,{fx}{txt}")
    assf = f"{TMP}/{kind}.ass"; open(assf, "w").write("\n".join(ass))
    # Video verbinden
    lst = f"{TMP}/{kind}_list.txt"; open(lst, "w").write("".join(f"file '{c}'\n" for c in clips))
    # Audio verbinden mit Pausen
    alist = f"{TMP}/{kind}_alist.txt"; sil = f"{TMP}/sil.wav"
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=22050:cl=mono", "-t", str(PAD), sil])
    open(alist, "w").write("".join(f"file '{w}'\nfile '{sil}'\n" for w, _ in wavs))
    aud = f"{TMP}/{kind}_audio.wav"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", alist, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", aud])
    out = f"{OUT}/{kind}.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", aud, "-vf", f"ass={assf}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-shortest", "-movflags", "+faststart", out])
    return out, t


if __name__ == "__main__":
    S = json.load(open(sys.argv[2] if len(sys.argv)>2 else "/home/claude/yt/v1/script.json"))
    texts = {s["id"]: s["text"] for s in S["segments"]}
    labels = {s["id"]: s.get("label") for s in S["segments"]}
    names = {s["id"]: s.get("name", "") for s in S["segments"]}
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("long", "all"):
        out, length = build("long", [s["id"] for s in S["segments"]], texts, labels, names, "10 TIERE MIT ECHTEN SUPERKRÄFTEN")
        print(out, length)
        if length < S.get("min_seconds", 630):
            sys.exit(f"ZU KURZ: {length:.0f} s, Regel: lange Videos mindestens 10:30")
    if which in ("shorts", "all"):
        SH = json.load(open("/home/claude/yt/v1/shorts.json"))
        st = {s["id"]: s["text"] for s in SH["segments"]}
        print(build("short1", ["s1"], st, {}, {}, "DIESES TIER STIRBT NIE"))
        print(build("short2", ["s2"], st, {}, {}, "LAUTER ALS EIN GEWEHRSCHUSS"))
