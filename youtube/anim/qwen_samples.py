import time, json, torch, soundfile as sf
from qwen_tts import Qwen3TTSModel
T = open("youtube/anim/voice_samples.txt").read().strip()
V = {
 "A_tief_ruhig": "Tiefe, ruhige, warme Männerstimme, Erzähler einer Dokumentation, mittleres Alter, langsam und selbstbewusst, klare deutsche Aussprache",
 "B_kraeftig_spannend": "Kräftige, tiefe Männerstimme, spannender Geschichtenerzähler für ein Mystery Video, energisch und packend, klare deutsche Aussprache",
 "C_rau_dramatisch": "Tiefe, leicht raue Männerstimme um die vierzig, dramatisch und fesselnd, wie ein Kinotrailer, klare deutsche Aussprache",
}
out = {}
t0 = time.time()
d = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.float32)
print("geladen", round(time.time() - t0), "s", flush=True)
for k, ins in V.items():
    t = time.time()
    w, sr = d.generate_voice_design(text=T, language="German", instruct=ins)
    sf.write(f"site/yt/voice/{k}.wav", w[0], sr)
    out[k] = {"sek_rechnen": round(time.time() - t), "sek_audio": round(len(w[0]) / sr, 1)}
    print(k, out[k], flush=True)
json.dump(out, open("site/yt/voice/qwen_zeiten.json", "w"), indent=1)
# lauf 2
