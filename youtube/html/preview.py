"""Pflicht Kontrolle vor dem Commit (ohne Stimme, Dauer geschaetzt).
python3 preview.py <root> <slug> <vNN>  ->  /tmp/preview/<slug>_<vNN>/sheet_long_N.jpg und sheet_short_N.jpg
Prueft Laenge, Format, Fehler in der Seite. Die Bilder danach mit dem Read Werkzeug ansehen."""
import json, os, subprocess, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from html_common import load, timing
root, slug, v = sys.argv[1:4]
S, K = load(root, slug, v); T = timing(S)
out = f"/tmp/preview/{slug}_{v}"; os.makedirs(out, exist_ok=True); json.dump(T, open(f"{out}/timing.json", "w"))
words = sum(len(l.split()) for p in S["parts"] for l in p["lines"])
print(f"Teile {len(S['parts'])}, Woerter {words}, geschaetzte Laenge {T['total']:.0f}s (Pflicht 615s), Shorts {len(T['shorts'])}")
if T["total"] < 615: print("WARNUNG: zu kurz, mehr Text schreiben")
html = f"{root}/youtube/{slug}/{v}/index.html"
def sheet(asp, ts, name, cols):
    pre = f"{out}/{name}_"
    r = subprocess.run(["node", f"{HERE}/stills.js", html, f"{out}/timing.json", asp, pre, ",".join(f"{t:.2f}" for t in ts)], capture_output=True, text=True)
    print(r.stdout.strip(), r.stderr.strip()[-500:])
    ims = [Image.open(f"{pre}{i:03d}.jpg") for i in range(len(ts))]
    tw = 480 if asp == "16:9" else 270; th = int(tw * ims[0].height / ims[0].width)
    for page in range(0, len(ims), cols * 4):
        chunk = ims[page:page + cols * 4]; rows = (len(chunk) + cols - 1) // cols
        sh = Image.new("RGB", (cols * tw, rows * th), "white")
        for k, im in enumerate(chunk): sh.paste(im.resize((tw, th)), ((k % cols) * tw, (k // cols) * th))
        sh.save(f"{out}/sheet_{name}_{page // (cols * 4) + 1}.jpg", quality=82); print("Bogen", f"{out}/sheet_{name}_{page // (cols * 4) + 1}.jpg")
ts = []
for p in T["parts"]:
    d = p["end"] - p["start"]; ts += [p["start"] + d * 0.15, p["start"] + d * 0.6]
sheet("16:9", ts, "long", 4)
st = []
for s in T["shorts"][:3]:
    d = s["to"] - s["from"]; st += [s["from"] + d * f for f in (0.1, 0.4, 0.7, 0.95)]
sheet("9:16", st, "short", 4)
