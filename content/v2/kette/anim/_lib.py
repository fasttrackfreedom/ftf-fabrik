"""Bausteine für Kettenfrage Animationen (Format youtube/anim/ANLEITUNG.md). Flach, dunkle Kontur, Poppins."""
import json, os

D = os.path.dirname(os.path.abspath(__file__))
K = 'stroke="#2a0f22" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"'
BG = "#3a1230"


def bg(c=BG):
    return f'<rect width="1000" height="1000" fill="{c}"/>'


def txt(x, y, s, size=90, fill="#ffffff", anchor="middle", op=1, id_=""):
    s = s.replace("&", "&amp;")
    i = f' id="{id_}"' if id_ else ""
    return (f'<text{i} x="{x}" y="{y}" font-family="Poppins" font-weight="bold" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" fill-opacity="{op}">{s}</text>')


def g(id_, inner, tr=""):
    t = f' transform="{tr}"' if tr else ""
    return f'<g id="{id_}"{t}>{inner}</g>'


def place(name, x, y, s=1.0):
    if name == "person":  # Figur ist klein gezeichnet: größer und etwas höher setzen
        s, y = s * 1.7, y - 110
    return f'<g transform="translate({x} {y}) scale({s})">{{{{{name}}}}}</g>'


def box(x, y, w, h, fill="#f4ead5", rx=26):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {K}/>'


def bubble(x, y, w, h, fill="#ffffff"):
    return (f'<path d="M{x} {y + h} l40 0 l-20 60 l70 -60" fill="{fill}" {K}/>' + box(x, y, w, h, fill, 40))


def tile(x, y, w, h, s, fill="#ffd23f", size=86):
    return box(x, y, w, h, fill, 22) + txt(x + w / 2, y + h / 2 + size * 0.35, s, size, "#2a0f22")


def robot(x, y, s=1.0, face="#8fd3ff"):
    b = (f'<line x1="0" y1="-230" x2="0" y2="-180" {K}/><circle cy="-240" r="18" fill="#ffd23f" {K}/>'
         f'<rect x="-170" y="-180" width="340" height="260" rx="50" fill="#d9dde8" {K}/>'
         f'<rect x="-130" y="-140" width="260" height="170" rx="30" fill="{face}" {K}/>'
         f'<circle cx="-55" cy="-60" r="22" fill="#2a0f22"/><circle cx="55" cy="-60" r="22" fill="#2a0f22"/>'
         f'<path d="M-45 -5 Q0 25 45 -5" fill="none" {K}/>'
         f'<rect x="-120" y="90" width="240" height="150" rx="30" fill="#b8bfd1" {K}/>')
    return f'<g transform="translate({x} {y}) scale({s})">{b}</g>'


def a_pop(id_, a=0.05, b=0.3, ox=500, oy=500):
    return {"id": id_, "p": "s", "f": 0, "t": 1, "a": a, "b": b, "e": "back", "ox": ox, "oy": oy}


def a_fade(id_, a=0.1, b=0.4):
    return {"id": id_, "p": "o", "f": 0, "t": 1, "a": a, "b": b}


def a_float(id_, f=8, t=2.4):
    return {"id": id_, "p": "float", "f": f, "t": t}


def a_x(id_, f, t, a=0.1, b=0.6, e="io"):
    return {"id": id_, "p": "x", "f": f, "t": t, "a": a, "b": b, "e": e}


def a_y(id_, f, t, a=0.1, b=0.6, e="io"):
    return {"id": id_, "p": "y", "f": f, "t": t, "a": a, "b": b, "e": e}


def a_shake(id_, a=0.3, b=0.6, f=6, t=8):
    return {"id": id_, "p": "shake", "f": f, "t": t, "a": a, "b": b}


def save(bid, title, brand, scenes, palette=None, props=None):
    """scenes: Liste (say, cap, svg, anim, keep)."""
    sc = []
    for s in scenes:
        say, cap, svg, anim = s[:4]
        keep = s[4] if len(s) > 4 else False
        d = {"say": say, "cap": cap, "anim": anim}
        if svg:
            d["svg"] = svg
        if keep:
            d["keep"] = True
        sc.append(d)
    A = {"title": title, "brand": brand, "palette": palette or {"bg": BG, "band": BG, "accent": "#ffd23f"},
         "props": props or {}, "parts": [{"title": title, "short": True, "short_title": title, "scenes": sc}]}
    json.dump(A, open(os.path.join(D, f"{bid}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return A


def sheet(x, y, w, h, rows=4, boxes=True):
    out = box(x, y, w, h, "#f4ead5", 20)
    for i in range(rows):
        yy = y + 70 + i * (h - 100) / rows
        if boxes:
            out += f'<rect x="{x + 40}" y="{yy - 28}" width="44" height="44" rx="8" fill="#ffffff" {K}/>'
        out += f'<rect x="{x + 110}" y="{yy - 14}" width="{w - 170}" height="22" rx="11" fill="#c9b9a6"/>'
    return out


def bars(x, y, items, w=520, h=80, gap=40, pct=True):
    """items: (label, anteil 0..1, farbe)"""
    out = ""
    for i, (lab, v, c) in enumerate(items):
        yy = y + i * (h + gap)
        out += txt(x - 20, yy + h * 0.7, lab, 56, "#ffffff", "end")
        out += f'<rect x="{x}" y="{yy}" width="{w}" height="{h}" rx="18" fill="#5a2a4c" {K}/>'
        out += g(f"bar{i}", f'<rect x="{x}" y="{yy}" width="{max(30, w * v)}" height="{h}" rx="18" fill="{c}" {K}/>')
        if pct:
            out += txt(x + w + 20, yy + h * 0.7, f"{round(v * 100)}%", 52, "#ffd23f", "start")
    return out


def dice(x, y, s=1.0):
    pip = "".join(f'<circle cx="{a}" cy="{b}" r="16" fill="#2a0f22"/>' for a, b in [(-45, -45), (0, 0), (45, 45), (45, -45), (-45, 45)])
    return f'<g transform="translate({x} {y}) scale({s})"><rect x="-90" y="-90" width="180" height="180" rx="30" fill="#ffffff" {K}/>{pip}</g>'
