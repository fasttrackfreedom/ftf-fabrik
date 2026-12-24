"""Rendert Kettenfrage Animationen vorab: content/v2/kette/anim/<id>.json -> site/m/kette/<id>.mp4
Aufruf: python3 tools/kette_render.py [ID ...]   (ohne ID: alle, die noch fehlen)"""
import glob, os, shutil, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site/m/kette")
os.makedirs(OUT, exist_ok=True)
args = [a for a in sys.argv[1:] if not a.startswith("--shard=")]
shard = [a for a in sys.argv[1:] if a.startswith("--shard=")]
ids = args or [os.path.basename(p)[:-5] for p in sorted(glob.glob(os.path.join(ROOT, "content/v2/kette/anim/*.json")))]
if shard:
    k, n = map(int, shard[0].split("=")[1].split("/"))
    ids = [x for j, x in enumerate(ids) if j % n == k]
for i in ids:
    src = os.path.join(ROOT, f"content/v2/kette/anim/{i}.json")
    dst = os.path.join(OUT, f"{i}.mp4")
    if not os.path.exists(src) or (os.path.exists(dst) and os.path.getmtime(dst) > os.path.getmtime(src)):
        continue
    t0 = time.time()
    tmp = f"/tmp/kr_{i}"
    shutil.rmtree(tmp, ignore_errors=True)
    env = dict(os.environ, QWEN_LANG="English" if "_en_" in i else "German")
    r = subprocess.run([sys.executable, os.path.join(ROOT, "youtube/anim/engine.py"), src, tmp, "--only", "short1"], env=env)
    if r.returncode == 0 and os.path.exists(f"{tmp}/short1.mp4"):
        shutil.copy(f"{tmp}/short1.mp4", dst)
        print("FERTIG", i, round(time.time() - t0), "s", flush=True)
    else:
        print("FEHLER", i, flush=True)
