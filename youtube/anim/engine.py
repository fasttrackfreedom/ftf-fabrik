"""Animations Engine fuer die Kettenfrage Kanaele (Stil wie das Finger Video).

Aufruf:
  python3 engine.py <anim.json> <ausgabe_ordner> [--only short1] [--still]

anim.json (vom Skript Agenten geschrieben, Format in ANLEITUNG.md):
  {"title": "...", "brand": "AKTE VERGESSEN", "palette": {...}, "props": {"name": "<g>..</g>"},
   "parts": [{"title": "...", "short": true, "scenes": [
      {"say": "Sprechertext", "cap": ["weisse Zeile", "gelbe Zeile"], "svg": "<g>..</g>",
       "anim": [{"id": "boot", "p": "x", "f": 0, "t": 200, "a": 0, "b": 1, "e": "io"}], "keep": false}]}]}

Ausgabe: long.mp4 (Querformat, alle Teile), short<N>.mp4 (Hochformat, je Teil mit short=true),
         timing.json, still.png (Standbild fuer das Thumbnail)
"""
import json, math, os, re, subprocess, sys, wave
from xml.sax.saxutils import escape

import numpy as np
from lxml import etree
from cairosvg.parser import Tree
from cairosvg.surface import Surface
import cairocffi as cairo

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE = os.environ.get("YT_VOICE", os.path.expanduser("~/voices/de_DE-thorsten-high.onnx"))
FPS = int(os.environ.get("ANIM_FPS", "30"))
PAD = 0.28          # Pause nach jedem Satz
INTRO = 0.32        # Einblenden einer neuen Szene
SVGNS = "http://www.w3.org/2000/svg"
XL = "http://www.w3.org/1999/xlink"

DEFAULT_PAL = {"bg": "#3a1230", "band": "#3a1230", "text": "#ffffff", "accent": "#ffd23f",
               "line": "#2a0f22", "bar": "#ffd23f"}

LAYOUT = {
    # Bildflaeche ist immer ein Quadrat 1000x1000 (viewBox der Szenen)
    "short": {"W": 1080, "H": 1920, "cap_y": 30, "cap_h": 560, "sq_x": 0, "sq_y": 600, "sq": 1080,
              "fs": 76, "maxw": 1000, "brand_y": 1810},
    "long": {"W": 1920, "H": 1080, "cap_y": 0, "cap_h": 1000, "cap_cx": 450, "sq_x": 880, "sq_y": 40, "sq": 1000,
             "fs": 70, "maxw": 760, "brand_y": 1040},
}


class Raw(Surface):
    device_units_per_user_units = 1

    def _create_surface(self, w, h):
        s = cairo.ImageSurface(cairo.FORMAT_RGB24, int(w), int(h))
        return s, w, h


def raster(svg_bytes):
    s = Raw(Tree(bytestring=svg_bytes), None, 96)
    s.cairo.flush()
    return bytes(s.cairo.get_data())


# ---------------------------------------------------------------- Bewegung
def ease(e, x):
    x = min(1.0, max(0.0, x))
    if e == "l":
        return x
    if e == "i":
        return x * x * x
    if e == "o":
        return 1 - (1 - x) ** 3
    if e == "back":
        c = 1.70158; x -= 1
        return 1 + (c + 1) * x ** 3 + c * x ** 2
    if e == "bounce":
        n, d = 7.5625, 2.75
        if x < 1 / d: return n * x * x
        if x < 2 / d: x -= 1.5 / d; return n * x * x + .75
        if x < 2.5 / d: x -= 2.25 / d; return n * x * x + .9375
        x -= 2.625 / d; return n * x * x + .984375
    if e == "pop":   # 0 > 1 > 0
        return math.sin(math.pi * x)
    return x * x * (3 - 2 * x)  # io


def anim_value(a, t, dur):
    """Wert einer Animation zur Szenenzeit t (Sekunden)."""
    p = a.get("p")
    if p in ("shake", "float", "spin", "blink"):
        a0 = a.get("a", 0) * dur
        b0 = a.get("b", 1) * dur
        if t < a0 or t > b0:
            return 0.0 if p != "blink" else 1.0
        tt = t - a0
        if p == "shake":
            return a.get("f", 8) * math.sin(2 * math.pi * a.get("t", 9) * tt) * (1 - (tt / max(.01, b0 - a0)) * 0.6)
        if p == "float":
            return a.get("f", 10) * math.sin(2 * math.pi * tt / a.get("t", 2.5))
        if p == "spin":
            return a.get("f", 90) * tt
        if p == "blink":
            return 1.0 if int(tt / a.get("t", 0.5)) % 2 == 0 else a.get("f", 0.2)
    a0, b0 = a.get("a", 0), a.get("b", 1)
    x = 0 if b0 <= a0 else (t / dur - a0) / (b0 - a0)
    v = ease(a.get("e", "io"), x)
    return a.get("f", 0) + (a.get("t", 0) - a.get("f", 0)) * v


# ---------------------------------------------------------------- Stimme
def tts(text, wav):
    if not os.path.exists(wav):
        subprocess.run([sys.executable, "-m", "piper", "-m", VOICE, "-f", wav, "--length-scale",
                        os.environ.get("ANIM_SPEED", "0.93")], input=text.encode(), check=True, capture_output=True)
    with wave.open(wav) as w:
        return w.getnframes() / w.getframerate(), w.getframerate()


def read_wav(path):
    with wave.open(path) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768, w.getframerate()


def blip(sr, f0=880, f1=1320, d=0.07, vol=0.10):
    n = int(sr * d); t = np.arange(n) / sr
    f = f0 + (f1 - f0) * t / d
    return (np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 40) * vol).astype(np.float32)


# ---------------------------------------------------------------- Text
def text_width(s, fs):
    # Poppins Bold, grobe Breiten je Zeichen
    wide = sum(1 for c in s if c in "MWmwÖÄÜOQGD@%")
    narrow = sum(1 for c in s if c in "il.,:;!'|ftjrI ")
    return fs * (0.60 * (len(s) - wide - narrow) + 0.82 * wide + 0.33 * narrow)


def wrap(line, fs, maxw):
    if text_width(line, fs) <= maxw:
        return [line]
    ws = line.split(); out = []; cur = ""
    for w in ws:
        if cur and text_width(cur + " " + w, fs) > maxw:
            out.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    return out + [cur]


def caption_svg(cap, L, pal, k):
    """k = Einblendfortschritt 0..1"""
    if not cap:
        return ""
    fs = L["fs"]
    rows = []
    for i, c in enumerate(cap):
        col = pal["accent"] if (i == len(cap) - 1 and len(cap) > 1) else pal["text"]
        for r in wrap(c, fs, L["maxw"]):
            rows.append((r, col))
    while len(rows) * fs * 1.22 > L["cap_h"] - 40 and fs > 34:
        fs -= 4
        rows = []
        for i, c in enumerate(cap):
            col = pal["accent"] if (i == len(cap) - 1 and len(cap) > 1) else pal["text"]
            rows += [(r, col) for r in wrap(c, fs, L["maxw"])]
    lh = fs * 1.22
    y0 = L["cap_y"] + (L["cap_h"] - lh * len(rows)) / 2 + fs * 0.92 + (1 - k) * 18
    out = [f'<g opacity="{k:.3f}">']
    for i, (r, col) in enumerate(rows):
        out.append(f'<text x="{L.get("cap_cx", L["W"] / 2):.0f}" y="{y0 + i * lh:.1f}" font-family="Poppins" font-weight="bold" '
                   f'font-size="{fs}" fill="{col}" text-anchor="middle">{escape(r)}</text>')
    out.append("</g>")
    return "".join(out)


# ---------------------------------------------------------------- Szene
class Scene:
    def __init__(self, sc, props, defs_lib):
        self.sc = sc
        svg = sc.get("svg", "")
        for name, body in props.items():
            svg = svg.replace("{{" + name + "}}", body)
        svg = re.sub(r"\{\{(\w+)\}\}", lambda m: defs_lib.get(m.group(1), ""), svg)
        src = f'<svg xmlns="{SVGNS}" xmlns:xlink="{XL}">{svg}</svg>'
        try:
            self.root = etree.fromstring(src.encode())
        except etree.XMLSyntaxError as e:
            raise SystemExit(f"SVG Fehler in Szene '{sc.get('say', '')[:40]}': {e}")
        self.anims = sc.get("anim", [])
        self.els = {}
        for a in self.anims:
            el = self.root.find(f".//*[@id='{a['id']}']")
            if el is None:
                print("WARNUNG: id fehlt", a["id"], "in", sc.get("say", "")[:40])
                continue
            if a["id"] not in self.els:
                self.els[a["id"]] = (el, el.get("transform", ""), el.get("opacity"), el.text)

    def state(self, t, dur):
        st = {}
        for a in self.anims:
            if a["id"] not in self.els:
                continue
            p = a["p"]
            v = anim_value(a, t, dur)
            d = st.setdefault(a["id"], {})
            if p in ("x", "y", "shake", "float"):
                key = "y" if (p == "y" or (p == "float" and a.get("axis", "y") == "y") or (p == "shake" and a.get("axis") == "y")) else "x"
                if p in ("x", "y") and key in d and a.get("a", 0) * dur > t:
                    continue  # spaetere Animation hat noch nicht begonnen, frueheren Wert behalten
                d[key] = d.get(key, 0) + v if p in ("shake", "float") else v
            elif p in ("s", "r", "o", "draw", "num", "spin", "blink", "sx", "sy"):
                if p == "spin":
                    d["r"] = d.get("r", 0) + v
                elif p == "blink":
                    d["o"] = d.get("o", 1) * v
                else:
                    if p in d and a.get("a", 0) * dur > t:
                        continue
                    d[p] = v
                for k in ("ox", "oy", "len", "fmt"):
                    if k in a:
                        d[k] = a[k]
        return st

    def svg_inner(self, st):
        for i, (el, tr0, op0, tx0) in self.els.items():
            d = st.get(i, {})
            ox, oy = d.get("ox", 500), d.get("oy", 500)
            parts = []
            if d.get("x") or d.get("y"):
                parts.append(f"translate({d.get('x', 0):.2f} {d.get('y', 0):.2f})")
            s, r = d.get("s", 1), d.get("r", 0)
            sx, sy = d.get("sx", 1), d.get("sy", 1)
            if s != 1 or r or sx != 1 or sy != 1:
                parts.append(f"translate({ox} {oy})")
                if r:
                    parts.append(f"rotate({r:.2f})")
                if s != 1 or sx != 1 or sy != 1:
                    parts.append(f"scale({max(0.0001, s * sx):.4f} {max(0.0001, s * sy):.4f})")
                parts.append(f"translate({-ox} {-oy})")
            if tr0:
                parts.append(tr0)
            if parts:
                el.set("transform", " ".join(parts))
            elif "transform" in el.attrib:
                del el.attrib["transform"]
            if "o" in d:
                el.set("opacity", f"{max(0, min(1, d['o'] * (float(op0) if op0 else 1))):.3f}")
            if "draw" in d:
                ln = d.get("len", 1000)
                el.set("stroke-dasharray", f"{ln}")
                el.set("stroke-dashoffset", f"{ln * (1 - d['draw']):.2f}")
            if "num" in d:
                el.text = d.get("fmt", "{:.0f}").format(d["num"])
        return "".join(etree.tostring(c, encoding="unicode") for c in self.root)


def sig(st):
    return json.dumps({k: {kk: (round(vv, 2) if isinstance(vv, float) else vv) for kk, vv in v.items()} for k, v in st.items()}, sort_keys=True)


# ---------------------------------------------------------------- Rendern
def render(items, L, pal, brand, out_mp4, audio, sr, total, lib_defs, progress=True, label=""):
    W, H = L["W"], L["H"]
    sc = L["sq"] / 1000.0
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", audio,
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out_mp4],
                          stdin=subprocess.PIPE)
    nfr = int(math.ceil(total * FPS))
    idx = 0; last_sig = None; last_buf = None
    defs = f'<defs>{lib_defs}</defs>'
    head = (f'<svg xmlns="{SVGNS}" xmlns:xlink="{XL}" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{defs}'
            f'<rect width="{W}" height="{H}" fill="{pal["bg"]}"/>')
    if L is LAYOUT["short"]:
        head += f'<rect width="{W}" height="{L["sq_y"]}" fill="{pal["band"]}"/>'
        foot = (f'<text x="{W / 2}" y="{L["brand_y"]}" font-family="Poppins" font-weight="bold" font-size="34" '
                f'fill="{pal["text"]}" fill-opacity="0.55" text-anchor="middle" letter-spacing="6">{escape(brand)}</text>')
    else:
        foot = (f'<text x="{L["cap_cx"]}" y="{L["brand_y"]}" font-family="Poppins" font-weight="bold" font-size="28" '
                f'fill="{pal["text"]}" fill-opacity="0.45" text-anchor="middle" letter-spacing="6">{escape(brand)}</text>')
    for f in range(nfr):
        t = f / FPS
        while idx + 1 < len(items) and t >= items[idx + 1]["start"]:
            idx += 1
        it = items[idx]; S = it["obj"]
        lt = t - it["start"]; dur = it["dur"]
        st = S.state(lt, dur)
        k_in = 1.0 if it["keep"] else ease("o", lt / INTRO)
        k_cap = ease("o", lt / 0.25) if it["capnew"] else 1.0
        bar = t / total if progress else None
        key = (idx, sig(st), round(k_in, 3), round(k_cap, 3), round(bar * 400) if bar is not None else 0)
        if key == last_sig:
            ff.stdin.write(last_buf); continue
        s_in = 0.94 + 0.06 * k_in
        inner = S.svg_inner(st)
        cx = 500
        g = (f'<g transform="translate({L["sq_x"]} {L["sq_y"]}) scale({sc:.5f}) translate({cx} {cx}) scale({s_in:.4f}) '
             f'translate({-cx} {-cx})" opacity="{k_in:.3f}">'
             f'<svg x="0" y="0" width="1000" height="1000" viewBox="0 0 1000 1000" overflow="hidden">{inner}</svg></g>')
        cap = caption_svg(it["cap"], L, pal, k_cap)
        barsvg = ""
        if bar is not None and L is LAYOUT["short"]:
            barsvg = (f'<rect x="60" y="{H - 40}" width="{W - 120}" height="10" rx="5" fill="{pal["text"]}" fill-opacity="0.15"/>'
                      f'<rect x="60" y="{H - 40}" width="{(W - 120) * bar:.1f}" height="10" rx="5" fill="{pal["bar"]}"/>')
        doc = head + g + cap + barsvg + foot + "</svg>"
        try:
            buf = raster(doc.encode())
        except Exception as e:
            raise SystemExit(f"Render Fehler Szene {idx} ({it['cap']}): {e}")
        ff.stdin.write(buf); last_sig = key; last_buf = buf
        if f % (FPS * 20) == 0:
            print(f"  {label} {t:6.1f}/{total:.0f}s", flush=True)
    ff.stdin.close(); ff.wait()
    if ff.returncode:
        raise SystemExit("ffmpeg Fehler")


def build_track(scenes_with_wav, sr, out):
    chunks = []
    pop = blip(sr)
    for sw in scenes_with_wav:
        a, r = read_wav(sw["wav"])
        seg = np.zeros(int(round(sw["dur"] * sr)), dtype=np.float32)
        seg[:len(a)] = a[:len(seg)]
        if not sw["keep"]:
            seg[:len(pop)] += pop
        chunks.append(seg)
    tr = np.concatenate(chunks) if chunks else np.zeros(sr, dtype=np.float32)
    tr = np.clip(tr * 0.95, -1, 1)
    tr.astype("<f4").tofile(out)
    return len(tr) / sr


def main():
    A = json.load(open(sys.argv[1]))
    sys.path.insert(0, HERE)
    from outro import add_outro
    add_outro(A)
    OUT = os.path.abspath(sys.argv[2]); os.makedirs(OUT + "/audio", exist_ok=True)
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    pal = dict(DEFAULT_PAL, **A.get("palette", {}))
    brand = A.get("brand", "")
    props = A.get("props", {})
    lib = json.load(open(f"{HERE}/props.json")) if os.path.exists(f"{HERE}/props.json") else {}
    lib_defs = ""
    if "--sheet" in sys.argv:
        # Kontaktbogen ohne Stimme: jede Szene bei 85 Prozent, zum Pruefen durch den Agenten
        import cairosvg, io
        from PIL import Image, ImageDraw, ImageFont
        tiles = []
        font = ImageFont.truetype(next(p for p in [os.path.expanduser("~/.fonts/Poppins-Bold.ttf"),
                                                   f"{HERE}/../../assets/fonts/Poppins-Bold.ttf"] if os.path.exists(p)), 15)
        for pi, part in enumerate(A["parts"]):
            for si, sc in enumerate(part["scenes"]):
                if sc.get("keep") and not sc.get("svg") and si > 0:
                    sc["svg"] = part["scenes"][si - 1]["svg"]
                o = Scene(sc, props, lib)
                st = o.state(3.4, 4.0)
                svg = (f'<svg xmlns="{SVGNS}" xmlns:xlink="{XL}" width="1000" height="1000" viewBox="0 0 1000 1000">'
                       f'<rect width="1000" height="1000" fill="{pal["bg"]}"/>{o.svg_inner(st)}</svg>')
                im = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=300, output_height=300))).convert("RGB")
                t = Image.new("RGB", (300, 360), pal["bg"]); t.paste(im, (0, 60))
                d = ImageDraw.Draw(t)
                d.text((6, 4), f"T{pi + 1} S{si + 1}", font=font, fill=pal["accent"])
                d.text((6, 22), " / ".join(sc.get("cap", []))[:44], font=font, fill="#ffffff")
                tiles.append(t)
        cols = 6; rows = (len(tiles) + cols - 1) // cols
        for page in range(0, rows, 4):
            sheet = Image.new("RGB", (cols * 300, min(4, rows - page) * 360), "#000000")
            for i, t in enumerate(tiles[page * cols:(page + 4) * cols]):
                sheet.paste(t, ((i % cols) * 300, (i // cols) * 360))
            sheet.save(f"{OUT}/sheet{page // 4 + 1}.jpg", quality=85)
        print("Kontaktbogen:", len(tiles), "Szenen,", (rows + 3) // 4, "Seiten in", OUT)
        return
    # Szenen, Stimme
    flat = []
    sr = 22050
    if os.environ.get("ANIM_TTS", "qwen") == "qwen":
        sys.path.insert(0, f"{HERE}/voice")
        from qwen_voice import synth
        synth([(sc.get("say", "").strip(), f"{OUT}/audio/p{pi:02d}_s{si:02d}.wav")
               for pi, part in enumerate(A["parts"]) for si, sc in enumerate(part["scenes"]) if sc.get("say", "").strip()])
    for pi, part in enumerate(A["parts"]):
        prev_cap = None
        for si, sc in enumerate(part["scenes"]):
            wav = f"{OUT}/audio/p{pi:02d}_s{si:02d}.wav"
            say = sc.get("say", "").strip()
            if not say:
                raise SystemExit(f"Szene ohne say: Teil {pi + 1} Szene {si + 1}")
            d, sr = tts(say, wav)
            keep = bool(sc.get("keep")) and si > 0
            if keep and not sc.get("svg"):
                sc["svg"] = part["scenes"][si - 1]["svg"]
            cap = sc.get("cap") or []
            flat.append({"part": pi, "si": si, "sc": sc, "wav": wav, "dur": round(d + PAD + sc.get("hold", 0), 3),
                         "keep": keep, "cap": cap, "capnew": cap != prev_cap})
            prev_cap = cap
    for f in flat:
        f["obj"] = Scene(f["sc"], props, lib)
    timing = []

    def seq(items):
        t = 0; out = []
        for it in items:
            x = dict(it); x["start"] = t; t += it["dur"]; out.append(x)
        return out, t

    # Standbild fuer Thumbnail: erste Szene, Ende
    first = flat[0]
    st = first["obj"].state(first["dur"], first["dur"])
    still = (f'<svg xmlns="{SVGNS}" xmlns:xlink="{XL}" width="1000" height="1000" viewBox="0 0 1000 1000">'
             f'<rect width="1000" height="1000" fill="{pal["bg"]}"/>{first["obj"].svg_inner(st)}</svg>')
    import cairosvg
    cairosvg.svg2png(bytestring=still.encode(), write_to=f"{OUT}/still.png", output_width=1000, output_height=1000)
    if "--still" in sys.argv:
        return

    # Langes Video
    if not only or only == "long":
        items, total = seq([x for x in flat if A["parts"][x["part"]].get("outro") != "short"])
        build_track(items, sr, f"{OUT}/long.f32")
        print("lang", round(total), "s", flush=True)
        render(items, LAYOUT["long"], pal, brand, f"{OUT}/long.mp4", f"{OUT}/long.f32", sr, total, lib_defs, progress=False, label="lang")
        t = 0
        for pi, part in enumerate(A["parts"]):
            if part.get("outro") == "short":
                continue
            timing.append({"part": pi + 1, "title": part.get("title", ""), "start": round(t, 2)})
            t += sum(x["dur"] for x in flat if x["part"] == pi)
        os.remove(f"{OUT}/long.f32")
    # Shorts
    n = 0
    for pi, part in enumerate(A["parts"]):
        if not part.get("short"):
            continue
        n += 1
        name = f"short{n}"
        if only and only not in (name, "shorts"):
            continue
        its = [dict(x) for x in flat if x["part"] == pi]
        its += [dict(x) for x in flat if A["parts"][x["part"]].get("outro") == "short"]
        its[0]["keep"] = False; its[0]["capnew"] = True
        items, total = seq(its)
        build_track(items, sr, f"{OUT}/{name}.f32")
        render(items, LAYOUT["short"], pal, brand, f"{OUT}/{name}.mp4", f"{OUT}/{name}.f32", sr, total, lib_defs, label=name)
        os.remove(f"{OUT}/{name}.f32")
        print(name, round(total, 1), "s", part.get("title", ""), flush=True)
    json.dump({"parts": timing, "seconds": round(sum(x["dur"] for x in flat if A["parts"][x["part"]].get("outro") != "short"))}, open(f"{OUT}/timing.json", "w"), indent=1)


if __name__ == "__main__":
    main()
