"""Stimme A fuer ein Studio Projekt: script.json (Liste von Saetzen) -> audio/vo.wav + audio/timing.json"""
import json, os, sys, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "youtube", "anim", "voice"))
import qwen_voice
import soundfile as sf, numpy as np
P = sys.argv[1]
os.makedirs(f"{P}/audio/s", exist_ok=True)
sents = json.load(open(f"{P}/script.json"))
qwen_voice.synth([(t, f"{P}/audio/s/{i:02d}.wav") for i, t in enumerate(sents)])
parts, timing, t, sr0 = [], [], 0.0, None
for i, text in enumerate(sents):
    w, sr = sf.read(f"{P}/audio/s/{i:02d}.wav"); sr0 = sr
    if w.ndim > 1: w = w.mean(1)
    nz = np.where(np.abs(w) > 0.01)[0]
    if len(nz): w = w[max(0, nz[0] - int(.03 * sr)): nz[-1] + int(.06 * sr)]
    gap = np.zeros(int(0.12 * sr))
    timing.append({"text": text, "start": round(t, 3), "end": round(t + len(w) / sr, 3)})
    parts += [w, gap]; t += (len(w) + len(gap)) / sr
sf.write(f"{P}/audio/vo.wav", np.concatenate(parts + [np.zeros(int(.4 * sr0))]), sr0, subtype="PCM_16")
json.dump({"duration": round(t + 0.4, 3), "sentences": timing}, open(f"{P}/audio/timing.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(timing, ensure_ascii=False, indent=1))
