"""Legt eigene, synthetische Geräusche unter die Stimme: Wusch bei Schnitten, Plopp bei Einblendungen, dazu
einschlag, knall, spannung, glocke, muenze ueber sfx(t, zeit, 'art') im Reel. python3 sfx.py reel_ordner ereignisse.json aus.wav
Die Stimme bleibt vorne: Geräusche liegen 9 bis 20 dB darunter und werden beim Sprechen zusätzlich abgesenkt."""
import json, sys
import numpy as np, soundfile as sf
P, E, OUT = sys.argv[1:4]
vo, sr = sf.read(f"{P}/audio/vo.wav"); vo = vo.mean(1) if vo.ndim > 1 else vo
R = np.random.default_rng(7); T = lambda d: np.arange(int(d * sr)) / sr


def band(x, lo, hi):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / sr); f *= 1 / (1 + (lo / np.maximum(q, 1)) ** 4) / (1 + (q / hi) ** 4); return np.fft.irfft(f, len(x))


def wusch():
    t = T(.38); n = R.standard_normal(len(t)); m = np.clip(t / .38, 0, 1)
    return (band(n, 250, 1400) * (1 - m) + band(n, 900, 5200) * m) * np.sin(np.pi * m) ** 2


def plopp(): t = T(.13); return np.sin(2 * np.pi * np.cumsum(330 + 620 * (t / .13) ** .5) / sr) * np.exp(-t * 32) * np.minimum(1, t * 900)
def einschlag(): t = T(.7); return np.sin(2 * np.pi * np.cumsum(48 + 90 * np.exp(-t * 22)) / sr) * np.exp(-t * 6.5) + .35 * band(R.standard_normal(len(t)), 80, 900) * np.exp(-t * 20)
def knall(): t = T(.55); return band(R.standard_normal(len(t)), 150, 6000) * np.exp(-t * 26) + .7 * np.sin(2 * np.pi * np.cumsum(70 + 240 * np.exp(-t * 40)) / sr) * np.exp(-t * 11)
def spannung(): t = T(1.4); m = t / 1.4; return (band(R.standard_normal(len(t)), 400, 5000) * .5 + .4 * np.sin(2 * np.pi * np.cumsum(140 + 520 * m ** 2) / sr)) * m ** 2.4 * np.minimum(1, (1.4 - t) * 60)
def glocke(): t = T(1.1); return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((1318, 1, 4), (2637, .4, 6), (3951, .2, 9))) * np.minimum(1, t * 700)
def muenze(): t = T(.45); return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((2489, 1, 11), (3729, .7, 13), (5274, .4, 17))) * np.minimum(1, t * 900)


ART = {"cut": (wusch, -17), "pop": (plopp, -15), "einschlag": (einschlag, -8), "knall": (knall, -7), "spannung": (spannung, -13), "glocke": (glocke, -15), "muenze": (muenze, -15), "wusch": (wusch, -13)}
ev = json.load(open(E)); mix = np.zeros(len(vo) + sr); last = -9; n = 0
L = [("cut", c - .12) for c in ev["cuts"] if c > .3] + [tuple(x) for x in ev["sfx"]]
# Zeitgleiches entzerren: eigene Geräusche vor Wusch, Plopps mindestens 0,3 s auseinander
stark = [a for k, a in L if k not in ("cut", "pop")]
for k, a in sorted(L, key=lambda x: x[1]):
    if k not in ART or (k == "pop" and a - last < .3) or (k in ("cut", "pop") and any(abs(a - s) < .25 for s in stark)): continue
    f, db = ART[k]; w = f(); w = w / np.abs(w).max() * 10 ** (db / 20)
    if k == "spannung": a -= 1.4  # endet genau auf dem Zeitpunkt
    i = max(0, int(a * sr)); w = w[: len(mix) - i]; mix[i:i + len(w)] += w; n += 1
    if k == "pop": last = a
env = np.convolve(np.abs(vo), np.ones(int(.08 * sr)) / int(.08 * sr), "same"); duck = 1 - .35 * np.clip(env / .06, 0, 1)
out = vo + mix[: len(vo)] * duck * (np.abs(vo).max() / .9 if np.abs(vo).max() < .9 else 1); out = out / max(1, np.abs(out).max() / .98)
sf.write(OUT, out, sr, subtype="PCM_16"); print("Geräusche", n)
