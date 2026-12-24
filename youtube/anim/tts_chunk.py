"""Spricht einen Teil der Szenen einer anim.json (fuer parallele GitHub Jobs).
Aufruf: python3 tts_chunk.py <anim.json> <index> <anzahl> <ausgabe_ordner>"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, f"{HERE}/voice")
from qwen_voice import synth
sys.path.insert(0, HERE)
from outro import add_outro
A = add_outro(json.load(open(sys.argv[1]))); i, n = int(sys.argv[2]), int(sys.argv[3]); out = sys.argv[4]
os.makedirs(out, exist_ok=True)
jobs = [(sc["say"].strip(), f"{out}/p{pi:02d}_s{si:02d}.wav")
        for pi, p in enumerate(A["parts"]) for si, sc in enumerate(p["scenes"]) if sc.get("say", "").strip()]
mine = jobs[i::n]
print("Teil", i, "von", n, ":", len(mine), "Szenen", flush=True)
synth(mine)
