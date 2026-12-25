"""KI Themen Teil 3 (2026-12-25): qwertz, spam, diskette. claudeweg DE, the.ai.freeway EN. Gleiche Bilder, Sprache getrennt.
Die Sätze hier sind die Quelle für den Bank Text (content/v2/kette/_build.py)."""
from _lib import *

BR = {"de": "CLAUDEWEG", "en": "THE AI FREEWAY"}

TEXTS = {
 "qwertz": {
  "de": ["Schau auf deine Tastatur, oben links steht QWERTZ.", "Warum nicht einfach ABC?",
         "Die Anordnung stammt von einer Schreibmaschine aus den achtzehnhundertsiebziger Jahren.",
         "Die bekannte Geschichte: Die Tasten wurden verteilt, damit sich die Hebel nicht verhaken.",
         "Aber sicher ist das nicht.",
         "Zwei Forscher aus Kyoto meinen, Telegrafisten haben den Aufbau geprägt.",
         "Sie schrieben Morsezeichen mit und brauchten manche Buchstaben nah beieinander.",
         "Und warum steht bei uns Z statt Y?",
         "Im Deutschen kommt das Z viel öfter vor, also bekam es den besseren Platz.",
         "Du tippst also bis heute auf einem Kompromiss von vor rund hundertfünfzig Jahren."],
  "en": ["Look at your keyboard, the top left says QWERTY.", "Why not just ABC?",
         "The layout comes from a typewriter built in the eighteen seventies.",
         "The famous story: keys were spread out so the metal arms wouldn't jam.",
         "But that's not certain.",
         "Two researchers from Kyoto think telegraph operators shaped the layout.",
         "They typed out Morse code and needed certain letters close together.",
         "So why do we still use it?",
         "Because everyone learned it, and switching would cost more than it saves.",
         "You're typing on a compromise that's about one hundred fifty years old."],
 },
 "spam": {
  "de": ["In deinem Postfach liegt Werbung, die keiner bestellt hat.", "Warum heißt das ausgerechnet wie Dosenfleisch?",
         "Neunzehnhundertachtundsiebzig schickte ein Verkäufer einer Computerfirma eine Einladung an Hunderte Nutzer im Arpanet.",
         "Das war der Vorläufer des Internets.", "Viele ärgerten sich darüber.",
         "Aber einen Namen hatte das Ganze noch nicht.", "Der kam aus einem Sketch einer britischen Comedy Gruppe.",
         "Darin singen Gäste in einem Café immer wieder Spam, bis niemand mehr ein Wort versteht.",
         "Genau so fühlte sich Massenwerbung im Netz an.",
         "Also wurde ein Witz über Dosenfleisch zum Wort für ungewollte Nachrichten."],
  "en": ["Your inbox is full of ads nobody asked for.", "So why is it named after canned meat?",
         "In nineteen seventy eight, a computer salesman emailed an invite to hundreds of Arpanet users.",
         "The forerunner of the internet.", "Lots of them were annoyed.",
         "But the whole thing had no name yet.", "That came from a sketch by a British comedy group.",
         "In it, guests in a cafe keep singing spam until nobody can hear a word.",
         "That's exactly what mass ads online felt like.",
         "So a joke about canned meat became the word for unwanted messages."],
 },
 "diskette": {
  "de": ["Du klickst auf Speichern und siehst eine kleine Diskette.", "Wann hast du zuletzt eine echte gesehen?",
         "Warum ist ausgerechnet sie das Symbol?", "Ab neunzehnhunderteinundsiebzig gab es die ersten Laufwerke.",
         "In den Neunzigern war die kleine Diskette mit eins Komma vier vier Megabyte überall.",
         "Darauf trug man Dateien mit sich.", "Deshalb wurde sie zum Bild für Speichern.",
         "Aber warum blieb das Bild, als die Diskette verschwand?",
         "Weil wir das Symbol aus Programmen kennen, nicht mehr vom Gegenstand.",
         "In einer US Studie mit Erwachsenen deuteten dreiundachtzig Prozent es sofort als Speichern.",
         "Das Symbol hat die Diskette überlebt."],
  "en": ["You hit save and see a tiny floppy disk.", "When did you last see a real one?",
         "So why is it the symbol?", "The first drives went on sale in nineteen seventy one.",
         "In the nineties, the small disk was everywhere.",
         "You carried your files on it.", "That's why it became the picture for saving.",
         "But why did the picture stay?",
         "Because we know the symbol from software, not from the object.",
         "In a US study of adults, eighty three percent read it as save right away.",
         "The symbol simply outlived the thing it shows."],
 },
}

CAPS = {
 "qwertz": {
  "de": [["Oben links:", "QWERTZ"], ["Warum nicht", "ABC?"], ["Von einer", "Schreibmaschine"], ["Die Legende:", "Hebel verhaken"],
         ["Sicher ist", "das nicht"], ["Kyoto Forscher:", "Telegrafisten"], ["Morsezeichen", "mitschreiben"],
         ["Warum Z", "statt Y?"], ["Z ist im Deutschen", "viel häufiger"], ["Ein Kompromiss", "von vor 150 Jahren"]],
  "en": [["Top left:", "QWERTY"], ["Why not", "ABC?"], ["From a", "typewriter"], ["The legend:", "arms jamming"],
         ["That's not", "certain"], ["Kyoto researchers:", "telegraph operators"], ["Typing out", "Morse code"],
         ["So why keep", "using it?"], ["Everyone learned it", "switching costs"], ["A compromise", "150 years old"]],
 },
 "spam": {
  "de": [["Werbung, die keiner", "bestellt hat"], ["Warum wie", "Dosenfleisch?"], ["1978: Einladung", "an Hunderte"],
         ["Das Arpanet:", "Vorläufer des Internets"], ["Viele", "ärgerten sich"], ["Noch ohne", "Namen"],
         ["Ein britischer", "Comedy Sketch"], ["Spam, Spam,", "Spam, Spam"], ["Genau so:", "Massenwerbung"],
         ["Ein Witz wird", "zum Wort"]],
  "en": [["Ads nobody", "asked for"], ["Why named after", "canned meat?"], ["1978: an invite", "to hundreds"],
         ["The Arpanet:", "before the internet"], ["Lots were", "annoyed"], ["No name", "yet"],
         ["A British", "comedy sketch"], ["Spam, spam,", "spam, spam"], ["Exactly that:", "mass ads"],
         ["A joke became", "a word"]],
 },
 "diskette": {
  "de": [["Speichern =", "Diskette"], ["Wann zuletzt", "eine echte?"], ["Warum", "gerade sie?"], ["1971: erste", "Laufwerke"],
         ["90er: 1,44 MB", "überall"], ["Dateien", "zum Mitnehmen"], ["Darum das Bild", "für Speichern"],
         ["Diskette weg,", "Bild bleibt?"], ["Bekannt aus Programmen,", "nicht vom Ding"], ["US Studie:", "83% sagen Speichern"],
         ["Das Symbol hat", "überlebt"]],
  "en": [["Save =", "floppy disk"], ["When did you last", "see one?"], ["Why", "this one?"], ["1971: first", "drives"],
         ["90s: the small disk", "everywhere"], ["Files to", "carry around"], ["So it became", "the save picture"],
         ["Disk gone,", "picture stays?"], ["Known from software,", "not the object"], ["US study:", "83% say save"],
         ["The symbol", "outlived it"]],
 },
}


def keyboard(x, y, s=1.0, first="QWERTZ", ids=False, hl=()):
    rows = [first + ("UIOP" if first.startswith("QWERTZ") else "UIOP"), "ASDFGHJKL", "YXCVBNM" if first == "QWERTZ" else "ZXCVBNM"]
    out = f'<rect x="-470" y="-200" width="940" height="400" rx="34" fill="#5a6478" {K}/>'
    for r, row in enumerate(rows):
        for i, ch in enumerate(row[:10]):
            kx, ky = -440 + r * 40 + i * 88, -170 + r * 120
            fill = "#ffd23f" if (r, i) in hl else "#f4ead5"
            key = f'<rect x="{kx}" y="{ky}" width="76" height="100" rx="14" fill="{fill}" {K}/>' + txt(kx + 38, ky + 70, ch, 52, "#2a0f22")
            out += g(f"k{r}{i}", key) if ids else key
    return f'<g transform="translate({x} {y}) scale({s})">{out}</g>'


def typewriter(x, y, s=1.0):
    b = (f'<rect x="-300" y="-40" width="600" height="260" rx="40" fill="#2a0f22" {K}/>'
         f'<rect x="-340" y="-160" width="680" height="70" rx="35" fill="#9aa3b5" {K}/>'
         f'<rect x="-200" y="-330" width="400" height="200" fill="#ffffff" {K}/>'
         + "".join(f'<circle cx="{-240 + (i % 7) * 80}" cy="{30 + (i // 7) * 70}" r="26" fill="#f4ead5" {K}/>' for i in range(21)))
    return f'<g transform="translate({x} {y}) scale({s})">{b}</g>'


def arms(x, y, s=1.0):
    b = "".join(f'<line x1="{-200 + i * 50}" y1="150" x2="{-30 + i * 8}" y2="-120" stroke="#9aa3b5" stroke-width="16" stroke-linecap="round"/>' for i in range(9))
    b += f'<circle cx="0" cy="-130" r="40" fill="#e94b3c" {K}/>'
    return f'<g transform="translate({x} {y}) scale({s})">{b}</g>'


def morse(x, y, ids="mo"):
    out = ""
    seq = [1, 0, 1, 1, 0, 0, 1, 0, 1]
    cx = x
    for i, d in enumerate(seq):
        w = 130 if d else 50
        out += g(f"{ids}{i}", f'<rect x="{cx}" y="{y}" width="{w}" height="50" rx="25" fill="#ffd23f" {K}/>')
        cx += w + 30
    return out


def envelope(x, y, s=1.0, fill="#f4ead5"):
    b = (f'<rect x="-200" y="-130" width="400" height="260" rx="20" fill="{fill}" {K}/>'
         f'<path d="M-200 -130 L0 30 L200 -130" fill="none" {K}/>')
    return f'<g transform="translate({x} {y}) scale({s})">{b}</g>'


def can(x, y, s=1.0):
    b = (f'<rect x="-170" y="-120" width="340" height="240" rx="40" fill="#5c8fd6" {K}/>'
         f'<rect x="-120" y="-60" width="240" height="120" rx="20" fill="#ffd23f" {K}/>'
         f'<ellipse cx="0" cy="-120" rx="170" ry="30" fill="#9aa3b5" {K}/>')
    return f'<g transform="translate({x} {y}) scale({s})">{b}</g>'


def network(x, y, s=1.0, ids=False):
    pts = [(-300, -150), (0, -250), (300, -150), (-250, 150), (250, 150), (0, 50)]
    lines = "".join(f'<line x1="{pts[5][0]}" y1="{pts[5][1]}" x2="{a}" y2="{b}" stroke="#8fd3ff" stroke-width="10"/>' for a, b in pts[:5])
    nodes = ""
    for i, (a, b) in enumerate(pts):
        n = f'<rect x="{a - 60}" y="{b - 45}" width="120" height="90" rx="14" fill="#9aa3b5" {K}/>'
        nodes += g(f"n{i}", n) if ids else n
    return f'<g transform="translate({x} {y}) scale({s})">{lines}{nodes}</g>'


def floppy(x, y, s=1.0, col="#2a0f22"):
    b = (f'<path d="M-170 -200 L130 -200 L170 -160 L170 200 L-170 200 Z" fill="{col}" {K}/>'
         f'<rect x="-100" y="-200" width="200" height="120" fill="#9aa3b5" {K}/>'
         f'<rect x="30" y="-180" width="40" height="80" fill="{col}"/>'
         f'<rect x="-120" y="20" width="240" height="160" rx="10" fill="#f4ead5" {K}/>'
         + "".join(f'<rect x="-90" y="{55 + i * 40}" width="180" height="14" rx="7" fill="#c9b9a6"/>' for i in range(3)))
    return f'<g transform="translate({x} {y}) scale({s})">{b}</g>'


def monitor(x, y, s=1.0, inner=""):
    b = (f'<rect x="-320" y="-230" width="640" height="420" rx="30" fill="#2a0f22" {K}/>'
         f'<rect x="-290" y="-200" width="580" height="360" rx="14" fill="#8fd3ff"/>' + inner
         + f'<rect x="-60" y="190" width="120" height="60" fill="#5a6478" {K}/><rect x="-160" y="250" width="320" height="30" rx="15" fill="#5a6478" {K}/>')
    return f'<g transform="translate({x} {y}) scale({s})">{b}</g>'


def qwertz(lang):
    de = lang == "de"
    first = "QWERTZ" if de else "QWERTY"
    abc = "ABCDEFGHIJ"
    sv = [
        bg() + g("kb", keyboard(500, 520, 0.95, first, True, hl=((0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5)))),
        bg() + keyboard(500, 380, 0.75, first) + g("abc", box(150, 640, 700, 160, "#ffd23f", 30) + txt(500, 750, "A B C ?", 100, "#2a0f22")),
        bg() + g("tw", typewriter(500, 600, 1.1)) + g("cal", place("calendar", 830, 180, 0.7)),
        bg() + g("ar", arms(500, 560, 1.4)) + g("x", place("cross", 780, 260, 0.8)),
        bg() + arms(500, 560, 1.1) + g("q", place("question", 500, 300, 1.3)),
        bg() + g("tw", typewriter(330, 620, 0.7)) + g("pin", place("pin", 760, 380, 1.2)) + txt(760, 620, "2011", 90, "#ffd23f"),
        bg() + morse(130, 300) + g("sh", sheet(260, 450, 480, 400, 4, False)),
        bg() + g("kb", keyboard(500, 520, 0.95, first, True, hl=((0, 5),) if de else ())) + g("q", place("question", 820, 220, 0.8)),
        bg() + (g("z", tile(160, 380, 300, 240, "Z", "#ffd23f", 160)) + g("y", tile(540, 440, 220, 180, "Y", "#9aa3b5", 110)) if de
                else g("z", keyboard(500, 450, 0.75, first)) + g("y", place("check", 500, 820, 0.8))),
        bg() + keyboard(500, 470, 0.85, first) + g("c", place("clock", 500, 820, 0.7)),
    ]
    an = [
        [{"id": f"k0{i}", "p": "s", "f": 0.02, "t": 1, "a": 0.05 + i * 0.08, "b": 0.3 + i * 0.08, "e": "o", "ox": 76 + i * 84, "oy": 400} for i in range(6)],
        [a_pop("abc", 0.15, 0.45, 500, 720), a_shake("abc", 0.55, 0.95, 4, 6)],
        [a_pop("tw", 0.02, 0.35, 500, 600), a_pop("cal", 0.4, 0.65, 830, 180)],
        [a_shake("ar", 0.1, 0.9, 4, 8), a_pop("x", 0.45, 0.7, 780, 260)],
        [a_pop("q", 0.1, 0.4, 500, 300), a_shake("q", 0.5, 0.9, 5, 6)],
        [a_pop("tw", 0.02, 0.3, 330, 620), a_pop("pin", 0.3, 0.6, 760, 380)],
        [a_fade(f"mo{i}", 0.03 + i * 0.07, 0.12 + i * 0.07) for i in range(9)] + [a_pop("sh", 0.6, 0.85, 500, 650)],
        [a_pop("kb", 0.02, 0.3, 500, 520), a_pop("q", 0.4, 0.65, 820, 220)],
        [a_pop("z", 0.05, 0.35, 310, 500), a_y("y", 0, 60, 0.4, 0.9)],
        [a_float("c", 6, 2.4)],
    ]
    return sv, an


def spam(lang):
    de = lang == "de"
    sv = [
        bg() + g("e1", envelope(330, 380, 0.8)) + g("e2", envelope(670, 420, 0.8)) + g("e3", envelope(500, 700, 0.8)),
        bg() + g("cn", can(500, 540, 1.4)) + g("q", place("question", 820, 220, 0.8)),
        bg() + g("cal", place("calendar", 230, 220, 0.8)) + txt(230, 280, "1978", 70, "#2a0f22") + g("e", envelope(560, 560, 0.9)),
        bg() + g("net", network(500, 540, 1.1, True)),
        bg() + network(500, 540, 1.1) + g("f", place("flame", 500, 600, 1.2)),
        bg() + g("e", envelope(500, 520, 1.2)) + g("q", place("question", 500, 520, 0.9)),
        bg() + g("tv", monitor(500, 520, 1.1, '<rect x="-200" y="-120" width="400" height="200" rx="20" fill="#f4ead5"/>')) + g("st", place("stars", 820, 200, 0.7)),
        bg() + box(100, 600, 800, 60, "#c97b3c", 20) + "".join(g(f"b{i}", bubble(110 + i * 270, 220 + (i % 2) * 120, 240, 140) + txt(230 + i * 270, 310 + (i % 2) * 120, "SPAM", 54, "#2a0f22")) for i in range(3)),
        bg() + "".join(g(f"e{i}", envelope(220 + (i % 3) * 280, 300 + (i // 3) * 300, 0.55)) for i in range(6)),
        bg() + can(330, 560, 0.9) + g("ar", place("arrow", 560, 560, 0.7)) + g("e", envelope(760, 560, 0.55)),
    ]
    an = [
        [a_pop("e1", 0.02, 0.3, 330, 380), a_pop("e2", 0.25, 0.5, 670, 420), a_pop("e3", 0.5, 0.75, 500, 700)],
        [a_pop("cn", 0.02, 0.35, 500, 540), a_shake("q", 0.4, 0.9, 5, 6)],
        [a_pop("cal", 0.02, 0.3, 230, 220), a_x("e", -300, 0, 0.3, 0.8, "back")],
        [a_pop(f"n{i}", 0.05 + i * 0.1, 0.3 + i * 0.1, 500, 540) for i in range(6)],
        [a_pop("f", 0.1, 0.4, 500, 600), a_shake("f", 0.45, 0.95, 4, 6)],
        [a_float("e", 8, 2.2), a_shake("q", 0.3, 0.9, 5, 6)],
        [a_pop("tv", 0.02, 0.35, 500, 520), a_pop("st", 0.4, 0.65, 820, 200)],
        [a_pop(f"b{i}", 0.05 + i * 0.2, 0.3 + i * 0.2, 230 + i * 270, 290) for i in range(3)],
        [a_pop(f"e{i}", 0.03 + i * 0.1, 0.25 + i * 0.1, 220 + (i % 3) * 280, 300 + (i // 3) * 300) for i in range(6)],
        [a_pop("ar", 0.1, 0.35, 560, 560), a_pop("e", 0.4, 0.7, 760, 560)],
    ]
    return sv, an


def diskette(lang):
    de = lang == "de"
    sv = [
        bg() + g("mn", monitor(500, 460, 1.0, '<g transform="translate(0 -20) scale(0.5)">' + floppy(0, 0, 1.0) + "</g>")) + g("cur", place("arrow", 700, 640, 0.6)),
        bg() + g("fl", floppy(500, 500, 1.4)) + g("q", place("question", 820, 220, 0.8)),
        bg() + floppy(500, 500, 1.1) + g("q", place("question", 500, 500, 1.0)),
        bg() + g("cal", place("calendar", 260, 260, 0.9)) + txt(260, 320, "1971", 70, "#2a0f22") + g("dr", box(450, 460, 440, 200, "#9aa3b5", 24) + f'<rect x="500" y="540" width="340" height="24" rx="12" fill="#2a0f22"/>'),
        bg() + "".join(g(f"f{i}", floppy(250 + i * 250, 520, 0.6, ["#2a0f22", "#5c8fd6", "#e94b3c"][i])) for i in range(3)) + txt(500, 860, "1,44 MB" if de else "1.44 MB", 80, "#ffd23f"),
        bg() + g("fl", floppy(330, 520, 0.8)) + g("bg", box(560, 380, 320, 280, "#c97b3c", 30)),
        bg() + g("fl", floppy(500, 500, 1.2)) + g("c", place("check", 780, 780, 0.8)),
        bg() + g("fl", floppy(500, 500, 1.2, "#5a2a4c")) + g("q", place("question", 820, 220, 0.8)),
        bg() + g("mn", monitor(500, 460, 1.0, '<g transform="translate(-150 -20) scale(0.35)">' + floppy(0, 0, 1.0) + '</g><rect x="0" y="-80" width="200" height="40" rx="20" fill="#2a0f22"/>')) + g("x", place("cross", 820, 800, 0.7)),
        bg() + g("br", bars(300, 380, [("83%", 0.83, "#ffd23f")], 520, 120, 40, False)) + g("p", place("person", 500, 800, 0.5)),
        bg() + g("fl", floppy(500, 480, 1.0)) + g("st", place("stars", 500, 840, 0.8)),
    ]
    an = [
        [a_pop("mn", 0.02, 0.3, 500, 460), a_x("cur", 200, -60, 0.3, 0.9)],
        [a_pop("fl", 0.02, 0.35, 500, 500), a_pop("q", 0.4, 0.65, 820, 220)],
        [a_pop("q", 0.1, 0.4, 500, 500), a_shake("q", 0.5, 0.9, 5, 6)],
        [a_pop("cal", 0.02, 0.3, 260, 260), a_pop("dr", 0.35, 0.65, 670, 560)],
        [a_pop(f"f{i}", 0.05 + i * 0.15, 0.3 + i * 0.15, 250 + i * 250, 520) for i in range(3)],
        [a_x("fl", 0, 300, 0.2, 0.8, "io")],
        [a_float("fl", 8, 2.4), a_pop("c", 0.4, 0.7, 780, 780)],
        [a_fade("fl", 0.1, 0.8), a_pop("q", 0.4, 0.65, 820, 220)],
        [a_pop("mn", 0.02, 0.3, 500, 460), a_pop("x", 0.45, 0.7, 820, 800)],
        [{"id": "bar0", "p": "s", "f": 0.02, "t": 1, "a": 0.1, "b": 0.6, "e": "o", "ox": 300, "oy": 440}, a_pop("p", 0.5, 0.75, 500, 800)],
        [a_float("fl", 6, 2.4), a_pop("st", 0.3, 0.6, 500, 840)],
    ]
    return sv, an


TITLES = {"qwertz": ("Warum deine Tastatur QWERTZ heißt", "Why your keyboard says QWERTY"),
          "spam": ("Warum Spam wie Dosenfleisch heißt", "Why spam is named after canned meat"),
          "diskette": ("Warum Speichern eine Diskette ist", "Why the save icon is a floppy disk")}
EN_ID = {"qwertz": "qwerty", "spam": "spam", "diskette": "floppy"}
FN = {"qwertz": qwertz, "spam": spam, "diskette": diskette}

if __name__ == "__main__":
    for key in TEXTS:
        for lang in ("de", "en"):
            T, C = TEXTS[key][lang], CAPS[key][lang]
            sv, an = FN[key](lang)
            assert len(T) == len(C) == len(sv) == len(an), (key, lang, len(T), len(C), len(sv), len(an))
            bid = f"ki_{lang}_" + (key if lang == "de" else EN_ID[key])
            save(bid, TITLES[key][0 if lang == "de" else 1], BR[lang], [(T[i], C[i], sv[i], an[i]) for i in range(len(T))])
            print(bid, len(" ".join(T).split()), "Wörter")
    print("ok")
