"""Spricht einen Teil der Saetze mit Stimme A. python3 html_tts_chunk.py <root> <slug> <vNN> <index> <anzahl> <out>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, f"{HERE}/../anim/voice")
from html_common import load, jobs
root, slug, v, i, n, out = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
S, K = load(root, slug, v)
os.environ.setdefault("QWEN_LANG", "English" if S["lang"] == "en" else "German")
from qwen_voice import synth
os.makedirs(out, exist_ok=True)
mine = jobs(S, out)[i::n]
print("Teil", i, "von", n, ":", len(mine), "Saetze", flush=True)
synth(mine)
