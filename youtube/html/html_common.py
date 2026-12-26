"""Gemeinsame Logik fuer HTML Videos (stil "html"). Format siehe ANLEITUNG.md."""
import json, os
PROMO = {"de": ("Übrigens, dieser Kanal läuft komplett automatisch mit KI. Wie du mit deinem eigenen YouTube Kanal "
                "Geld verdienen kannst, erfährst du über den Link in der Bio.",
                "Dieser Kanal läuft komplett mit KI. Eigenen Kanal starten? Link in der Bio."),
         "en": ("By the way, this channel runs completely automatically with AI. Want to earn money with your own "
                "YouTube channel? Find out through the link in the bio.",
                "This channel runs entirely on AI. Want your own channel? Link in bio.")}
LEAD, GAP, PART_GAP, WPS = 0.4, 0.3, 0.8, 2.6


def kanal(root, slug):
    return {k["slug"]: k for k in json.load(open(f"{root}/youtube/kanaele.json"))}.get(slug, {"slug": slug})


def load(root, slug, v):
    S = json.load(open(f"{root}/youtube/{slug}/{v}/script.json"))
    K = kanal(root, slug)
    n = K.get("shorts_per_video", 6)
    marked = [i for i, p in enumerate(S["parts"]) if p.get("short")]
    if len(marked) < n:
        marked += [i for i in range(len(S["parts"])) if i not in marked][:n - len(marked)]
    for i, p in enumerate(S["parts"]):
        p["short"] = i in marked[:n]
    S["lang"] = K.get("sprache", "de")
    return S, K


def jobs(S, wavdir):
    """(text, wav) fuer alle Saetze plus die beiden Schluss Hinweise."""
    j = [(l.strip(), f"{wavdir}/p{pi:02d}_l{li:02d}.wav")
         for pi, p in enumerate(S["parts"]) for li, l in enumerate(p["lines"]) if l.strip()]
    pl, ps = PROMO.get(S["lang"], PROMO["de"])
    return j + [(pl, f"{wavdir}/promo_long.wav"), (ps, f"{wavdir}/promo_short.wav")]


def dur(wav, text):
    if wav and os.path.exists(wav):
        import soundfile as sf
        return sf.info(wav).duration
    return max(0.8, len(text.split()) / WPS)


def timing(S, wavdir=None):
    t = LEAD; parts = []
    for pi, p in enumerate(S["parts"]):
        start = t; lines = []
        for li, l in enumerate(p["lines"]):
            d = dur(wavdir and f"{wavdir}/p{pi:02d}_l{li:02d}.wav", l)
            lines.append({"start": round(t, 3), "end": round(t + d, 3), "text": l,
                          "wav": f"p{pi:02d}_l{li:02d}.wav"})
            t += d + GAP
        parts.append({"title": p.get("title", ""), "short": p["short"], "start": round(start, 3),
                      "end": round(t - GAP, 3), "lines": lines})
        t += PART_GAP - GAP
    T = {"parts": parts, "total": round(t + 0.6, 3), "lang": S["lang"]}
    # Shorts: Zeitfenster im langen Video
    T["shorts"] = [{"part": i, "from": round(max(0, p["start"] - LEAD), 3), "to": round(p["end"] + 0.6, 3)}
                   for i, p in enumerate(parts) if p["short"]]
    return T


def outro_timing(S, wavdir, kind):
    pl, ps = PROMO.get(S["lang"], PROMO["de"])
    text = pl if kind == "long" else ps
    d = dur(wavdir and f"{wavdir}/promo_{kind}.wav", text)
    return {"parts": [{"title": "", "short": False, "start": LEAD, "end": LEAD + d,
                       "lines": [{"start": LEAD, "end": LEAD + d, "text": text}]}],
            "total": round(LEAD + d + 1.4, 3), "lang": S["lang"]}


def segments(T, n_long):
    """Zeitfenster der Render Jobs: n_long Stuecke des langen Videos, dann ein Job je Short."""
    step = T["total"] / n_long
    seg = [("long", k, round(k * step, 3), round(T["total"] if k == n_long - 1 else (k + 1) * step, 3))
           for k in range(n_long)]
    seg += [("short", s["part"], s["from"], s["to"]) for s in T["shorts"]]
    return seg
