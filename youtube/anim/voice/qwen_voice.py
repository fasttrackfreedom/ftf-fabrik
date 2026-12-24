"""Spricht viele Texte mit Stimme A (Qwen3-TTS Klon). synth([(text, wav_pfad), ...])"""
import os, time
HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.environ.get("QWEN_MODEL", "Qwen/Qwen3-TTS-12Hz-1.7B-Base")
_m = None; _p = None


def _load():
    global _m, _p
    if _m is None:
        import torch
        from qwen_tts import Qwen3TTSModel
        torch.set_num_threads(os.cpu_count() or 2)
        _m = Qwen3TTSModel.from_pretrained(MODEL, device_map="cpu", dtype=torch.float32)
        _p = _m.create_voice_clone_prompt(ref_audio=f"{HERE}/stimme_a.wav",
                                          ref_text=open(f"{HERE}/stimme_a.txt").read().strip())
    return _m, _p


def synth(jobs):
    import soundfile as sf
    jobs = [(t, p) for t, p in jobs if not os.path.exists(p)]
    if not jobs:
        return
    m, p = _load()
    t0 = time.time(); done = 0
    for text, path in jobs:
        w, sr = m.generate_voice_clone(text=text, language=os.environ.get("QWEN_LANG", "German"), voice_clone_prompt=p)
        sf.write(path, w[0], sr, subtype="PCM_16")
        done += 1
        if done % 10 == 0 or done == len(jobs):
            print(f"  stimme {done}/{len(jobs)} ({time.time() - t0:.0f}s)", flush=True)
