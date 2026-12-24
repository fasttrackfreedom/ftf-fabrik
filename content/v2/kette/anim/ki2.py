"""KI Themen Teil 2 (2026-12-24): captcha, bug, zufall. claudeweg DE, the.ai.freeway EN. Gleiche Bilder, Sprache getrennt.
Die Sätze hier sind die Quelle für den Bank Text (content/v2/kette/_build.py übernimmt sie über TEXTS)."""
from _lib import *

BR = {"de": "CLAUDEWEG", "en": "THE AI FREEWAY"}

TEXTS = {
 "captcha": {
  "de": ["Du klickst auf Ampeln, damit eine Webseite dir glaubt.", "Aber wozu eigentlich?",
         "Früher musstest du zwei verzerrte Wörter abtippen.", "Eines davon kannte der Computer schon.",
         "Das andere stammte aus einem gescannten alten Buch, das keine Software lesen konnte.",
         "Du hast also nebenbei Bücher abgeschrieben.", "Google kaufte das System 2009 auch genau dafür.",
         "Und warum dann Fotos von der Straße?", "Später kamen Bilder aus Street View dazu, zuerst Hausnummern.",
         "Heute achtet das System vor allem darauf, wie du dich auf der Seite bewegst.",
         "Deshalb reicht oft schon ein Klick ins Kästchen."],
  "en": ["You click on traffic lights so a website will believe you.", "But what for?",
         "You used to type two warped words.", "The computer already knew one of them.",
         "The other came from an old scanned book no software could read.",
         "So you were quietly copying books.", "Google bought the system in 2009 partly for exactly that.",
         "So why the street photos later?", "Images from Street View were added, starting with house numbers.",
         "Today the system mostly watches how you move around the page.",
         "That's why one click in the box is often enough."],
 },
 "bug": {
  "de": ["Dein Handy hängt, und alle sagen: ein Bug.", "Warum heißt ein Fehler eigentlich Käfer?",
         "1947 streikte in Harvard ein riesiger Rechner, der Mark II.", "Das Team suchte den Grund und fand ihn in einem Relais.",
         "Dort klemmte eine echte Motte.", "Sie klebten das Tier ins Logbuch und schrieben: erster echter Fall eines gefundenen Bugs.",
         "Aber warum erster echter Fall?", "Weil Ingenieure Fehler schon im neunzehnten Jahrhundert Bugs nannten.",
         "Die Motte war nur der Beweis für den Witz.", "Das Logbuch mit der Motte liegt heute in einem Museum in Washington."],
  "en": ["Your phone freezes, and everyone says: a bug.", "Why is an error named after an insect?",
         "In 1947, a giant computer at Harvard, the Mark II, stopped working.", "The team searched for the cause and found it in a relay.",
         "A real moth was stuck inside.", "They taped it into the logbook and wrote: first actual case of bug being found.",
         "But why first actual case?", "Engineers were calling faults bugs back in the eighteen hundreds.",
         "The moth was just proof of the joke.", "That logbook, moth included, is now in a museum in Washington."],
 },
 "zufall": {
  "de": ["Stell einer KI zweimal dieselbe Frage.", "Du bekommst zwei verschiedene Antworten.", "Ist sie launisch? Nein.",
         "Sie berechnet für jedes nächste Wort, wie wahrscheinlich es ist.",
         "Dann nimmt sie nicht immer das wahrscheinlichste, sondern würfelt ein bisschen.", "Aber warum würfeln?",
         "Ohne Zufall wiederholen sich Texte schnell und klingen hölzern.",
         "Wie stark gewürfelt wird, regelt ein Wert namens Temperatur.", "Niedrig heißt vorhersehbar, hoch heißt überraschend.",
         "Im normalen Chat kannst du ihn meist nicht einstellen.",
         "Willst du ähnliche Ergebnisse, gib ihr also ein festes Beispiel vor."],
  "en": ["Ask an AI the same question twice.", "You get two different answers.", "Is it moody? No.",
         "For every next word, it calculates how likely each option is.",
         "Then it doesn't always take the most likely one, it rolls the dice a little.", "But why roll dice?",
         "Without randomness, text quickly repeats itself and sounds stiff.",
         "How much it rolls is set by a value called temperature.", "Low means predictable, high means surprising.",
         "In a normal chat you usually can't change it.",
         "So if you want similar results, give it a fixed example."],
 },
}

CAPS = {
 "captcha": {
  "de": [["Ampeln anklicken", "damit sie dir glaubt"], ["Aber wozu?"], ["Früher: 2 verzerrte", "Wörter abtippen"],
         ["Eins kannte", "der Computer"], ["Das andere: aus einem", "alten Buch"], ["Du hast Bücher", "abgeschrieben"],
         ["2009: Google", "kauft das System"], ["Und die Fotos", "von der Straße?"], ["Street View:", "zuerst Hausnummern"],
         ["Heute zählt:", "wie du dich bewegst"], ["Oft reicht", "ein Klick"]],
  "en": [["Click the traffic lights", "so it believes you"], ["But what for?"], ["It used to be:", "type 2 warped words"],
         ["The computer", "knew one"], ["The other: from", "an old book"], ["You were", "copying books"],
         ["2009: Google", "buys the system"], ["So why the", "street photos?"], ["Street View:", "house numbers first"],
         ["Today it watches", "how you move"], ["Often one click", "is enough"]],
 },
 "bug": {
  "de": [["Handy hängt:", "ein Bug"], ["Warum heißt Fehler", "Käfer?"], ["1947: Rechner", "in Harvard streikt"],
         ["Der Grund:", "in einem Relais"], ["Eine echte", "Motte"], ["Ins Logbuch geklebt:", "erster echter Bug"],
         ["Warum erster", "echter Fall?"], ["Bug hieß schon", "im 19. Jahrhundert Fehler"], ["Die Motte war", "nur der Beweis"],
         ["Das Logbuch:", "heute im Museum"]],
  "en": [["Phone freezes:", "a bug"], ["Why name errors", "after insects?"], ["1947: a Harvard", "computer stops"],
         ["The cause:", "inside a relay"], ["A real", "moth"], ["Taped in the logbook:", "first actual bug"],
         ["Why first", "actual case?"], ["Bug meant fault", "in the 1800s already"], ["The moth was", "just the proof"],
         ["The logbook:", "now in a museum"]],
 },
 "zufall": {
  "de": [["Zweimal", "dieselbe Frage"], ["Zwei verschiedene", "Antworten"], ["Launisch?", "Nein."],
         ["Jedes nächste Wort:", "eine Wahrscheinlichkeit"], ["Nicht immer das", "wahrscheinlichste"], ["Warum", "würfeln?"],
         ["Ohne Zufall:", "hölzern"], ["Der Regler heißt", "Temperatur"], ["Niedrig: vorhersehbar", "Hoch: überraschend"],
         ["Im Chat meist", "nicht einstellbar"], ["Gleiche Ergebnisse:", "festes Beispiel geben"]],
  "en": [["Same question", "twice"], ["Two different", "answers"], ["Moody?", "No."], ["Every next word:", "a probability"],
         ["Not always the", "most likely one"], ["Why roll", "dice?"], ["No randomness:", "stiff"], ["The dial is called", "temperature"],
         ["Low: predictable", "High: surprising"], ["In chat: usually", "not adjustable"], ["Similar results:", "give an example"]],
 },
}


def checkbox(x, y, on=False, idc="tick"):
    out = box(x, y, 120, 120, "#ffffff", 18)
    tick = f'<path d="M{x + 25} {y + 62} l30 30 l45 -60" fill="none" stroke="#59b85c" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/>'
    return out + (g(idc, tick) if on else "")


def grid(x, y, hl=(0, 4, 5), ids=False):
    out = ""
    for i in range(9):
        cx, cy = x + (i % 3) * 190, y + (i // 3) * 190
        fill = "#8fd3ff"
        t = box(cx, cy, 170, 170, fill, 16)
        if i in hl:  # Ampel: Kasten mit drei Lichtern
            t += f'<rect x="{cx + 60}" y="{cy + 25}" width="50" height="120" rx="12" fill="#2a0f22"/>'
            t += "".join(f'<circle cx="{cx + 85}" cy="{cy + 48 + k * 37}" r="14" fill="{c}"/>' for k, c in enumerate(["#e94b3c", "#ffd23f", "#59b85c"]))
        out += g(f"c{i}", t) if ids else t
    return out


def warped(x, y, w, ids="w"):
    return g(ids, box(x - 230, y - 90, 460, 150, "#f4ead5", 20) + f'<g transform="translate({x} {y}) skewX(-14) rotate(-4)">'
             + txt(0, 15, w, 96, "#2a0f22") + "</g>")


def book(x, y, s=1.0, open_=True):
    b = ('<path d="M-220 -140 Q-110 -175 0 -140 L0 150 Q-110 115 -220 150 Z" fill="#f4ead5" ' + K + '/>'
         '<path d="M220 -140 Q110 -175 0 -140 L0 150 Q110 115 220 150 Z" fill="#f4ead5" ' + K + '/>'
         + "".join(f'<rect x="-190" y="{-100 + i * 50}" width="150" height="16" rx="8" fill="#c9b9a6"/>' for i in range(5))
         + "".join(f'<rect x="40" y="{-100 + i * 50}" width="150" height="16" rx="8" fill="#c9b9a6"/>' for i in range(5)))
    return f'<g transform="translate({x} {y}) scale({s})">{b}</g>'


def phone(x, y, s=1.0, scr="#8fd3ff"):
    b = (f'<rect x="-130" y="-240" width="260" height="480" rx="40" fill="#2a0f22" {K}/>'
         f'<rect x="-105" y="-200" width="210" height="380" rx="18" fill="{scr}"/>'
         f'<circle cx="0" cy="212" r="14" fill="#5a2a4c"/>')
    return f'<g transform="translate({x} {y}) scale({s})">{b}</g>'


def moth(x, y, s=1.0):
    b = (f'<path d="M0 0 C-60 -120 -230 -110 -200 -10 C-180 50 -60 40 0 0 Z" fill="#c9a27a" {K}/>'
         f'<path d="M0 0 C60 -120 230 -110 200 -10 C180 50 60 40 0 0 Z" fill="#c9a27a" {K}/>'
         f'<path d="M0 10 C-50 40 -150 110 -110 150 C-70 180 -20 90 0 30 Z" fill="#b08a63" {K}/>'
         f'<path d="M0 10 C50 40 150 110 110 150 C70 180 20 90 0 30 Z" fill="#b08a63" {K}/>'
         f'<ellipse cx="0" cy="30" rx="26" ry="90" fill="#6b4a33" {K}/>'
         f'<path d="M-10 -55 Q-40 -120 -70 -130 M10 -55 Q40 -120 70 -130" fill="none" {K}/>')
    return f'<g transform="translate({x} {y}) scale({s})">{b}</g>'


def computer(x, y, s=1.0):
    b = ""
    for i in range(3):
        bx = -330 + i * 230
        b += f'<rect x="{bx}" y="-260" width="200" height="460" rx="16" fill="#9aa3b5" {K}/>'
        b += "".join(f'<circle cx="{bx + 50 + (k % 3) * 50}" cy="{-200 + (k // 3) * 55}" r="14" fill="{["#ffd23f", "#e94b3c", "#59b85c"][k % 3]}"/>' for k in range(9))
        b += "".join(f'<rect x="{bx + 30}" y="{0 + r * 50}" width="140" height="22" rx="8" fill="#5a6478"/>' for r in range(3))
    return f'<g transform="translate({x} {y}) scale({s})">{b}</g>'


def relay(x, y, s=1.0):
    b = (f'<rect x="-200" y="-120" width="400" height="240" rx="24" fill="#d9dde8" {K}/>'
         f'<rect x="-150" y="-60" width="120" height="120" rx="14" fill="#c97b3c" {K}/>'
         f'<line x1="-30" y1="0" x2="150" y2="-50" {K}/><circle cx="150" cy="-50" r="16" fill="#ffd23f" {K}/>'
         f'<line x1="-180" y1="120" x2="-180" y2="200" {K}/><line x1="180" y1="120" x2="180" y2="200" {K}/>')
    return f'<g transform="translate({x} {y}) scale({s})">{b}</g>'


def logbook(x, y, s=1.0, note=True):
    b = (f'<rect x="-260" y="-300" width="520" height="600" rx="20" fill="#f4ead5" {K}/>'
         + "".join(f'<rect x="-210" y="{-250 + i * 60}" width="{[380, 300, 340, 260][i % 4]}" height="18" rx="9" fill="#c9b9a6"/>' for i in range(3))
         + f'<rect x="-120" y="-40" width="240" height="40" fill="#ffffff" fill-opacity="0.7"/>'
         + (f'<rect x="-210" y="170" width="420" height="18" rx="9" fill="#2a0f22"/>' if note else ""))
    return f'<g transform="translate({x} {y}) scale({s})">{b}</g>'


def dist(x, y, vals, cols, labels, w=110, gap=30, H=420, ids=True):
    out = f'<line x1="{x - 20}" y1="{y}" x2="{x + len(vals) * (w + gap)}" y2="{y}" {K}/>'
    for i, (v, c, l) in enumerate(zip(vals, cols, labels)):
        bx = x + i * (w + gap)
        r = f'<rect x="{bx}" y="{y - H * v}" width="{w}" height="{H * v}" rx="12" fill="{c}" {K}/>'
        out += g(f"d{i}", r) if ids else r
        out += txt(bx + w / 2, y + 70, l, 46, "#ffffff")
    return out


def gauge_dial(x, y, s=1.0):
    b = (f'<path d="M-240 0 A240 240 0 0 1 240 0" fill="none" stroke="#5a2a4c" stroke-width="60"/>'
         f'<path d="M-240 0 A240 240 0 0 1 -120 -208" fill="none" stroke="#8fd3ff" stroke-width="60"/>'
         f'<path d="M120 -208 A240 240 0 0 1 240 0" fill="none" stroke="#e94b3c" stroke-width="60"/>')
    return f'<g transform="translate({x} {y}) scale({s})">{b}</g>'


def captcha(lang):
    de = lang == "de"
    sv = [
        bg() + g("gr", grid(215, 250)) + g("cur", place("arrow", 700, 700, 0.6)),
        bg() + g("gr", grid(215, 250)) + g("q", place("question", 500, 520, 1.3)),
        bg() + warped(500, 360, "morning" if not de else "Morgen", "w1") + warped(500, 660, "overlooks" if not de else "Fahrrad", "w2"),
        bg() + warped(500, 360, "morning" if not de else "Morgen", "w1") + g("ok", place("check", 820, 340, 0.6)) + warped(500, 660, "overlooks" if not de else "Fahrrad", "w2"),
        bg() + g("bk", book(500, 520, 1.3)) + g("m", place("magnifier", 640, 560, 1.4)),
        bg() + book(330, 520, 0.9) + g("ar", place("arrow", 560, 520, 0.7)) + g("pc", box(640, 380, 260, 280, "#f4ead5", 20)
           + "".join(f'<rect x="670" y="{420 + i * 50}" width="200" height="16" rx="8" fill="#2a0f22"/>' for i in range(4))),
        bg() + g("cal", place("calendar", 330, 470, 1.6)) + txt(330, 530, "2009", 90, "#2a0f22") + g("bk", book(720, 520, 0.7)),
        bg() + g("hs", place("house", 500, 560, 2.0)) + g("q", place("question", 760, 260, 0.8)),
        bg() + place("house", 430, 560, 2.0) + g("nr", box(640, 300, 200, 150, "#ffffff", 20) + txt(740, 405, "27", 100, "#2a0f22")),
        bg() + box(150, 150, 700, 600, "#f4ead5", 30) + g("cur", place("arrow", 300, 600, 0.7))
           + g("path", '<path d="M260 640 C380 520 470 700 620 470" fill="none" stroke="#ffd23f" stroke-width="12" stroke-dasharray="30 20"/>'),
        bg() + checkbox(260, 400, True) + txt(560, 485, "OK", 120, "#ffffff") + g("c", place("check", 760, 760, 0.7)),
    ]
    an = [
        [a_pop("gr", 0.02, 0.3, 500, 535), a_x("cur", 80, -260, 0.3, 0.9)],
        [a_pop("q", 0.1, 0.4, 500, 520), a_shake("q", 0.5, 0.9, 5, 6)],
        [a_pop("w1", 0.05, 0.3, 500, 330), a_pop("w2", 0.3, 0.55, 500, 630)],
        [a_pop("ok", 0.15, 0.45, 820, 340), a_shake("w2", 0.55, 0.95, 4, 6)],
        [a_pop("bk", 0.02, 0.3, 500, 520), a_x("m", -240, 40, 0.2, 0.9)],
        [a_pop("ar", 0.1, 0.35, 560, 520), a_pop("pc", 0.35, 0.65, 770, 520)],
        [a_pop("cal", 0.02, 0.3, 330, 470), a_x("bk", 300, 0, 0.3, 0.7, "back")],
        [a_pop("hs", 0.02, 0.3, 500, 560), a_pop("q", 0.4, 0.65, 760, 260)],
        [a_pop("nr", 0.2, 0.5, 740, 375), a_float("nr", 6, 2.4)],
        [{"id": "path", "p": "o", "f": 0, "t": 1, "a": 0.05, "b": 0.6}, a_x("cur", 0, 330, 0.1, 0.9)],
        [a_pop("tick", 0.1, 0.35, 320, 460), a_pop("c", 0.5, 0.75, 760, 760)],
    ]
    return sv, an


def bug(lang):
    de = lang == "de"
    sv = [
        bg() + g("ph", phone(500, 520, 1.3, "#5a6478")) + g("q", place("clock", 500, 480, 0.9)),
        bg() + g("m", moth(500, 470, 1.4)) + g("q", place("question", 800, 780, 0.8)),
        bg() + g("pc", computer(500, 560, 1.15)) + g("cal", place("calendar", 820, 190, 0.7)),
        bg() + relay(500, 520, 1.3) + g("m", place("magnifier", 600, 520, 1.5)),
        bg() + relay(500, 600, 1.3) + g("mo", moth(560, 440, 0.6)),
        bg() + logbook(500, 520, 1.2) + g("mo", moth(500, 500, 0.55)),
        bg() + logbook(500, 520, 1.2) + moth(500, 500, 0.55) + g("q", place("question", 820, 220, 0.8)),
        bg() + g("cal", place("calendar", 330, 470, 1.6)) + txt(330, 530, "18..", 90, "#2a0f22") + g("bk", book(720, 540, 0.7)),
        bg() + g("mo", moth(500, 450, 1.2)) + g("c", place("check", 500, 800, 0.8)),
        bg() + box(180, 160, 640, 640, "#5a2a4c", 30) + g("lb", logbook(500, 480, 0.8)) + moth(500, 470, 0.38)
           + f'<rect x="230" y="830" width="540" height="40" rx="20" fill="#ffd23f" {K}/>',
    ]
    an = [
        [a_pop("ph", 0.02, 0.3, 500, 520), a_shake("q", 0.3, 0.9, 5, 6)],
        [a_float("m", 10, 2.2), a_pop("q", 0.3, 0.6, 800, 780)],
        [a_pop("pc", 0.02, 0.35, 500, 560), a_pop("cal", 0.4, 0.65, 820, 190)],
        [a_x("m", -300, 100, 0.05, 0.9)],
        [a_pop("mo", 0.1, 0.45, 560, 440), a_shake("mo", 0.5, 0.9, 3, 8)],
        [a_y("mo", -300, 0, 0.05, 0.5, "back")],
        [a_pop("q", 0.1, 0.4, 820, 220), a_shake("q", 0.5, 0.9, 5, 6)],
        [a_pop("cal", 0.02, 0.3, 330, 470), a_x("bk", 300, 0, 0.3, 0.7, "back")],
        [a_float("mo", 8, 2.4), a_pop("c", 0.35, 0.6, 500, 800)],
        [a_pop("lb", 0.05, 0.4, 500, 480)],
    ]
    return sv, an


def zufall(lang):
    de = lang == "de"
    a1, a2 = ("Antwort A", "Antwort B") if de else ("Answer A", "Answer B")
    w = ["Hund", "Ball", "Mond"] if de else ["dog", "ball", "moon"]
    sv = [
        bg() + robot(330, 660, 0.95) + g("b1", bubble(430, 120, 480, 160) + txt(670, 225, "?", 100, "#2a0f22"))
           + g("b2", bubble(430, 360, 480, 160) + txt(670, 465, "?", 100, "#2a0f22")),
        bg() + robot(330, 660, 0.95) + g("b1", bubble(430, 120, 480, 160) + txt(670, 225, a1, 64, "#2a0f22"))
           + g("b2", bubble(430, 360, 480, 160) + txt(670, 465, a2, 64, "#2a0f22")),
        bg() + robot(500, 660, 1.0) + g("x", place("cross", 820, 260, 1.0)),
        bg() + dist(260, 760, [0.8, 0.35, 0.12], ["#ffd23f", "#8fd3ff", "#ff9ec7"], w, 140, 50),
        bg() + dist(150, 760, [0.8, 0.35, 0.12], ["#ffd23f", "#8fd3ff", "#ff9ec7"], w, 110, 30) + g("dc", dice(780, 420, 1.0)),
        bg() + g("dc", dice(500, 500, 1.6)) + g("q", place("question", 800, 220, 0.8)),
        bg() + "".join(tile(150 + i * 240, 420, 220, 160, (w[0] if i % 2 == 0 else w[1]), "#f4ead5", 60) for i in range(3))
           + g("x", place("cross", 500, 750, 0.9)),
        bg() + g("gd", gauge_dial(500, 700, 1.4)) + g("nd", '<line x1="500" y1="700" x2="500" y2="420" stroke="#2a0f22" stroke-width="22" stroke-linecap="round"/>')
           + '<circle cx="500" cy="700" r="40" fill="#ffd23f" ' + K + '/>',
        bg() + gauge_dial(500, 700, 1.4) + g("nd", '<line x1="500" y1="700" x2="500" y2="420" stroke="#2a0f22" stroke-width="22" stroke-linecap="round"/>')
           + '<circle cx="500" cy="700" r="40" fill="#ffd23f" ' + K + '/>' + txt(240, 830, "-", 110, "#8fd3ff") + txt(760, 830, "+", 110, "#e94b3c"),
        bg() + g("ph", phone(500, 520, 1.3, "#f4ead5")) + g("x", place("cross", 680, 300, 0.7)),
        bg() + robot(330, 660, 0.95) + g("ex", box(560, 260, 340, 380, "#f4ead5", 24)
           + "".join(f'<rect x="600" y="{310 + i * 70}" width="260" height="20" rx="10" fill="#2a0f22"/>' for i in range(4)))
           + g("c", place("check", 730, 760, 0.7)),
    ]
    an = [
        [a_pop("b1", 0.05, 0.35, 670, 200), a_pop("b2", 0.45, 0.75, 670, 440)],
        [a_pop("b1", 0.02, 0.3, 670, 200), a_pop("b2", 0.3, 0.6, 670, 440)],
        [a_pop("x", 0.3, 0.55, 820, 260)],
        [{"id": f"d{i}", "p": "s", "f": 0.02, "t": 1, "a": 0.05 + i * 0.15, "b": 0.45 + i * 0.15, "e": "o", "ox": 330 + i * 190, "oy": 760} for i in range(3)],
        [{"id": "dc", "p": "spin", "f": 150, "ox": 780, "oy": 420}],
        [a_shake("dc", 0.1, 0.9, 6, 7), a_pop("q", 0.3, 0.6, 800, 220)],
        [a_pop("x", 0.4, 0.65, 500, 750)],
        [{"id": "nd", "p": "r", "f": -60, "t": 60, "a": 0.1, "b": 0.9, "e": "io", "ox": 500, "oy": 700}],
        [{"id": "nd", "p": "r", "f": -70, "t": 70, "a": 0.05, "b": 0.95, "e": "io", "ox": 500, "oy": 700}],
        [a_pop("x", 0.3, 0.55, 680, 300)],
        [a_pop("ex", 0.05, 0.35, 730, 450), a_pop("c", 0.5, 0.75, 730, 760)],
    ]
    return sv, an


TITLES = {"captcha": ("Warum du Ampeln anklickst", "Why you click on traffic lights"),
          "bug": ("Warum ein Fehler Bug heißt", "Why an error is called a bug"),
          "zufall": ("Warum KI jedes Mal anders antwortet", "Why AI answers differently every time")}
EN_ID = {"captcha": "captcha", "bug": "bug", "zufall": "random"}
FN = {"captcha": captcha, "bug": bug, "zufall": zufall}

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
