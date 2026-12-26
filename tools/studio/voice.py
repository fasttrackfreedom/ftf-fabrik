"""Stimme A fuer ein Studio Reel: script.json -> audio/vo.wav + audio/timing.json.
Jeder Satz wird mit Whisper gegengehoert (Text und Tempo), bis zu 4 Versuche, sonst Abbruch."""
import json, os, sys, re, difflib
P = sys.argv[1]; D = json.load(open(f"{P}/script.json", encoding="utf-8")); LANG = D.get("lang", "de")
os.environ["QWEN_LANG"] = "English" if LANG == "en" else "German"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "youtube", "anim", "voice"))
import qwen_voice, librosa, soundfile as sf, numpy as np
from faster_whisper import WhisperModel
W = WhisperModel("small", device="cpu", compute_type="int8")
norm = lambda s: re.sub(r"[^a-zäöüß0-9]", "", s.lower())
os.makedirs(f"{P}/audio/s", exist_ok=True)
def trim(w, sr):
    nz = np.where(np.abs(w) > 0.01)[0]
    return w[max(0, nz[0] - int(.03 * sr)): nz[-1] + int(.07 * sr)] if len(nz) else w
parts, timing, t = [], [], 0.0
for i, text in enumerate(D["sentences"]):
    disp = D.get("display", {}).get(str(i), text); best = None
    for k in range(4):
        f = f"{P}/audio/s/{i:02d}_{k}.wav"; qwen_voice.synth([(text, f)])
        w, sr = sf.read(f); w = trim(w.mean(1) if w.ndim > 1 else w, sr); sec = len(w) / sr; rate = len(text) / max(sec, .1)
        heard = " ".join(s.text for s in W.transcribe(librosa.resample(w.astype(np.float32), orig_sr=sr, target_sr=16000), language=LANG, beam_size=3)[0])
        sim = max(difflib.SequenceMatcher(None, norm(heard), norm(x)).ratio() for x in (text, disp))
        score = sim - (0 if 8 <= rate <= 26 else .5)
        print(f"{i}.{k} sim {sim:.2f} tempo {rate:.0f} | {heard}", flush=True)
        if best is None or score > best[0]: best = (score, w, sr)
        if score >= .88: break
    if best[0] < .6: sys.exit(f"Satz {i} klingt falsch, Abbruch: {text}")
    _, w, sr = best; w = w / max(1e-4, np.sqrt(np.mean(w ** 2))) * .09  # gleiche Lautheit je Satz
    timing.append({"text": text, "start": round(t, 3), "end": round(t + len(w) / sr, 3)}); gap = np.zeros(int(.12 * sr))
    parts += [np.clip(w, -1, 1), gap]; t += (len(w) + len(gap)) / sr
sf.write(f"{P}/audio/vo.wav", np.concatenate(parts + [np.zeros(int(.4 * sr))]), sr, subtype="PCM_16")
json.dump({"duration": round(t + .4, 3), "sentences": timing}, open(f"{P}/audio/timing.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
