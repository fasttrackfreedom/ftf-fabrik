"""Auf dem Mac: Stimme je Satz (exakte Zeiten fuer Untertitel und Shorts-Schnitt) plus Bilder."""
import json, os, re, subprocess, sys, wave
B = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else "~/ftf-yt/v2")
S = json.load(open(B + "/script.json"))
V = os.path.expanduser("~/ftf-yt/voices/de_DE-thorsten-high.onnx")
os.makedirs(B + "/audio", exist_ok=True)
timing = {}
for s in S["segments"]:
    sents = [x.strip() for x in re.split(r"(?<=[.!?])\s+", s["text"]) if x.strip()]
    timing[s["id"]] = []
    for i, t in enumerate(sents):
        wav = f"{B}/audio/{s['id']}_{i:02d}.wav"
        if not os.path.exists(wav):
            subprocess.run([sys.executable, "-m", "piper", "-m", V, "-f", wav, "--length-scale", "0.95"],
                           input=t.encode(), check=True, capture_output=True)
        with wave.open(wav) as w:
            d = w.getnframes() / w.getframerate()
        timing[s["id"]].append({"file": os.path.basename(wav), "text": t, "dur": round(d, 3)})
    print(s["id"], len(sents), flush=True)
json.dump(timing, open(B + "/timing.json", "w"), ensure_ascii=False, indent=1)
print("FERTIG")
