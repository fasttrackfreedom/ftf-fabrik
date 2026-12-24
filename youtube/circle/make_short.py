"""Erzeugt einen Circle Short: Physik Simulation, Klang aus den Abprallern, fertiges MP4.
Aufruf: python3 make_short.py <ausgabe.mp4> [modus 1|2|3] [seed]
Schreibt daneben <ausgabe>.json mit Titel, Beschreibung und Laenge."""
import json, os, random, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.environ.get("CIRCLE_SIM", "/tmp/circle_sim")
SR = 44100
COLORS = [("ff3fbf", "9dff3f"), ("37e2ff", "ffd23f"), ("9dff3f", "ff4fd8"), ("ff8a2b", "37e2ff"), ("b06bff", "6bffcf"), ("ffd23f", "ff3f6b")]
MODES = {
    1: dict(titles=["Every bounce = +1 ball", "Can it fill the circle?", "One ball. Will it survive?"], sub="Blades destroy balls", maxc=[999, 1500, 1999, 2222], p=1.0),
    2: dict(titles=["Can it escape every ring?", "Will this ball get out?", "12 rings. One ball."], sub="Find the gap", maxc=[10, 12, 14], p=None),
    3: dict(titles=["Every bounce makes it bigger", "Will it fill the circle?", "Grow until it fits"], sub="", maxc=[0], p=None),
}


def build():
    src = f"{HERE}/sim.c"
    if not os.path.exists(SIM) or os.path.getmtime(SIM) < os.path.getmtime(src):
        cflags = subprocess.check_output(["pkg-config", "--cflags", "--libs", "cairo"], text=True).split()
        subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-o", SIM, src] + cflags + ["-lm"], check=True)


def probe(mode, seed, p, col, maxc):
    r = subprocess.run([SIM, str(mode), str(seed), str(p), "probe", "/tmp/circle_probe.txt", "t", "u", col[0], str(maxc), col[1]],
                       capture_output=True, text=True)
    w = r.stderr.split()
    return float(w[1]), int(w[3]), int(w[5])


def pluck(freq, dur=0.5, vol=0.25):
    t = np.arange(int(SR * dur)) / SR
    env = np.exp(-t * 7) * np.minimum(1, t / 0.004)
    s = np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(4 * np.pi * freq * t) * np.exp(-t * 12) + 0.15 * np.sin(6 * np.pi * freq * t) * np.exp(-t * 18)
    return (s * env * vol).astype(np.float32)


def audio(events, total, mode, rnd):
    tr = np.zeros(int(SR * (total + 1.5)), dtype=np.float32)
    root = rnd.choice([220.0, 246.94, 261.63, 196.0])
    scale = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24]
    melody = [rnd.choice(range(len(scale))) for _ in range(16)]
    last = -1; k = 0
    cache = {}
    for t, typ, val in events:
        if typ == 1:
            if t - last < (0.05 if mode == 1 else 0.0):
                continue
            last = t
            if mode == 3:
                step = min(len(scale) - 1, int(val / 40))
                n = scale[step]
            else:
                n = scale[melody[k % 16]] + (12 if mode == 2 and val > 6 else 0); k += 1
            f = root * 2 ** (n / 12)
            key = round(f, 1)
            if key not in cache:
                cache[key] = pluck(f, 0.6, 0.22 if mode != 1 else 0.14)
            s = cache[key]
        elif typ == 2:
            if t - last < 0.03:
                continue
            s = pluck(root / 2, 0.15, 0.05)
        else:
            s = sum(pluck(root * 2 ** (i / 12), 1.4, 0.18) for i in (0, 4, 7, 12))
        i = int(t * SR)
        tr[i:i + len(s)] += s[:len(tr) - i]
    m = np.max(np.abs(tr)) or 1
    tr = np.tanh(tr / m * 1.6) * 0.8
    return tr


def main():
    out = sys.argv[1]
    rnd = random.Random(int(sys.argv[3]) if len(sys.argv) > 3 else None)
    mode = int(sys.argv[2]) if len(sys.argv) > 2 else rnd.choice([1, 1, 2, 3])
    build()
    M = MODES[mode]; col = rnd.choice(COLORS)
    maxc = rnd.choice(M["maxc"])
    best = None
    for _ in range(60):
        seed = rnd.randint(1, 10 ** 9)
        p = M["p"] if M["p"] else (round(rnd.uniform(0.85, 1.05), 2) if mode == 2 else round(rnd.uniform(3.4, 4.4), 1))
        dur, done, cnt = probe(mode, seed, p, col, maxc)
        ok = done == 1 and 30 <= dur <= 58
        if mode == 1:
            ok = ok and (cnt >= maxc or rnd.random() < 0.15)   # meist voll, manchmal stirbt alles
        if ok:
            best = (seed, p); break
    if not best:
        sys.exit("keine passende Simulation gefunden")
    seed, p = best
    title = rnd.choice(M["titles"])
    ev = out + ".events.txt"
    W, H = 1080, 1920
    sim = subprocess.Popen([SIM, str(mode), str(seed), str(p), "render", ev, title, M["sub"], col[0], str(maxc), col[1]], stdout=subprocess.PIPE)
    vid = out + ".video.mp4"
    ff = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", vid], stdin=sim.stdout)
    sim.wait()
    events = [(float(a), int(b), float(c)) for a, b, c in (l.split() for l in open(ev))]
    total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", vid], text=True))
    tr = audio(events, total, mode, rnd)
    tr.astype("<f4").tofile(out + ".f32")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", out + ".f32",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], check=True)
    for f in (vid, out + ".f32", ev):
        os.remove(f)
    end = {1: "Did it make it? Watch till the end.", 2: "Did it escape? Watch till the end.", 3: "Did it fill the circle?"}[mode] + "\n\nThis channel runs 100% on AI. Want to earn money with your own YouTube channel? Link in bio: https://fasttrackfreedom.de"
    meta = {"title": f"{title} #shorts", "description": f"{end}\n\nThis channel runs 100% automatically. Every video is simulated and uploaded by AI agents. Want your own automated channel? https://fasttrackfreedom.de\n\n#shorts #satisfying #physics #simulation",
            "seconds": round(total, 1), "mode": mode, "seed": seed, "param": p, "color": col, "max": maxc}
    json.dump(meta, open(out[:-4] + ".json", "w"), ensure_ascii=False, indent=1)
    print("ok", out, meta["title"], meta["seconds"], "s")


if __name__ == "__main__":
    main()
