"""Ein Render Job. python3 html_render_job.py <root> <slug> <vNN> <job> <n_long> <wavdir> <outdir>"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from html_common import load, timing, segments
root, slug, v, job, nl, wav, out = sys.argv[1:8]
S, K = load(root, slug, v); T = timing(S, wav)
os.makedirs(out, exist_ok=True); json.dump(T, open(f"{out}/timing.json", "w"))
seg = segments(T, int(nl))
if int(job) >= len(seg):
    print("kein Stueck fuer diesen Job"); sys.exit(0)
kind, k, a, b = seg[int(job)]
asp = "16:9" if kind == "long" else "9:16"
name = f"{kind}_{int(k):02d}.mp4"
print("Job", job, kind, k, a, b, flush=True)
subprocess.run(["node", f"{HERE}/render.js", f"{root}/youtube/{slug}/{v}/index.html", f"{out}/timing.json", asp,
                str(a), str(b), f"{out}/{name}"], check=True)
