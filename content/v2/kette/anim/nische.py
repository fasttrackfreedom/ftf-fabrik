"""Nischen Themen der deutschen Themenseiten."""
import json, os
from _lib import *

BANK = os.path.join(os.path.dirname(D), "")


def text_of(bank, iid):
    return [x for x in json.load(open(os.path.join(os.path.dirname(D), f"{bank}.json"), encoding="utf-8")) if x["id"] == iid][0]["text"]


SKIN = "#f0a77e"
BONE = "#f7e6c4"


def finger(x, y, s=1.0, bent=False):
    b = (f'<rect x="-60" y="-300" width="120" height="420" rx="60" fill="{SKIN}" {K}/>'
         f'<rect x="-36" y="-290" width="72" height="80" rx="30" fill="#f7c9b0" {K}/>'
         f'<path d="M-30 -40 Q0 -30 30 -40 M-30 -20 Q0 -10 30 -20" fill="none" {K}/>')
    hand = f'<rect x="-230" y="100" width="460" height="300" rx="70" fill="{SKIN}" {K}/>'
    return f'<g transform="translate({x} {y}) rotate(90) scale({s})">{hand}{b}</g>'


def joint(gap=0, bubble=0, dots=True):
    """Gelenk von innen: Knochen oben und unten, blaue Kapsel, Flüssigkeit, Blase."""
    out = (f'<rect x="0" y="0" width="1000" height="1000" fill="#a8322d"/>'
           f'<path d="M330 0 L330 330 Q330 410 400 430 L600 430 Q670 410 670 330 L670 0Z" fill="{BONE}" {K}/>'
           f'<path d="M330 1000 L330 {600 + gap} Q330 {520 + gap} 400 {500 + gap} L600 {500 + gap} Q670 {520 + gap} 670 {600 + gap} L670 1000Z" fill="{BONE}" {K}/>'
           f'<path d="M300 380 Q500 {470 + gap / 2} 700 380 L700 {560 + gap} Q500 {470 + gap / 2} 300 {560 + gap}Z" fill="#3d8fd1" fill-opacity="0.85" {K}/>')
    if dots:
        out += "".join(f'<circle cx="{350 + i * 30}" cy="{465 + gap / 2 + (i % 3) * 8}" r="5" fill="#ffffff"/>' for i in range(11))
    if bubble:
        out += f'<g id="bub"><ellipse cx="500" cy="{465 + gap / 2}" rx="{bubble}" ry="{bubble * 0.32}" fill="#e8f4ff" {K}/></g>'
    return out


def wissen_finger():
    t = text_of("wissenin60sek", "wissenin60sek_finger")
    S = [x.strip() for x in t.replace("? ", "?|").replace(". ", ".|").split("|")]
    # Zieh an deinem Finger und es knackt.|Zieh sofort nochmal, und nichts passiert.|Warum?|Zwischen den Knochen ...|Ziehst du ...|Aber wohin mit dem Gas?|Es springt ...|Beim zweiten Zug ...|Erst nach rund zwanzig Minuten ...|Und dann knackt derselbe Finger wieder.
    return [
        (S[0], ["Zieh am Finger:", "KNACK!"], bg() + g("f", finger(560, 560, 1.0)) + g("k", txt(500, 260, "KNACK!", 150, "#ffd23f")),
         [a_y("f", 0, -40, 0.1, 0.4, "back"), a_pop("k", 0.45, 0.65, 500, 220), a_shake("k", 0.65, 0.9, 6, 9)]),
        (S[1] + " " + S[2], ["Nochmal ziehen:", "nichts. Warum?"], bg() + g("f", finger(560, 560, 1.0)) + g("q", place("question", 760, 260, 0.8)),
         [a_y("f", 0, -40, 0.05, 0.35), a_pop("q", 0.5, 0.75, 760, 260)]),
        (S[3], ["Im Gelenk steckt Flüssigkeit.", "Darin ist Gas gelöst."], g("j", joint()), [{"id": "j", "p": "s", "f": 1.08, "t": 1, "a": 0, "b": 0.6, "ox": 500, "oy": 470}]),
        (S[4], ["Du ziehst: Der Spalt wächst,", "der Druck fällt."], joint(60) + g("ga", place("gauge", 500, 820, 0.9)) + g("ar", place("arrow", 500, 180, 0.6)),
         [a_pop("ga", 0.1, 0.35, 500, 820), {"id": "ar", "p": "y", "f": 30, "t": -20, "a": 0.1, "b": 0.8}]),
        (S[5], ["Aber wohin", "mit dem Gas?"], joint(60) + g("q", place("question", 500, 820, 0.8)), [a_pop("q", 0.1, 0.4, 500, 820)]),
        (S[6], ["Es wird schlagartig zur Blase.", "Genau das hörst du."], joint(60, 150, False) + g("k", txt(500, 240, "KNACK!", 140, "#ffd23f")),
         [a_pop("k", 0.1, 0.3, 500, 200), a_shake("k", 0.3, 0.6, 6, 9)]),
        (S[7], ["Zweiter Zug:", "Die Blase dehnt sich nur."], joint(90, 190, False), [a_float("bub", 6, 1.6)]),
        (S[8], ["Nach rund 20 Minuten", "ist das Gas wieder gelöst."], joint(20, 0) + g("cl", place("clock", 500, 760, 0.8)) + txt(500, 950, "20 Min.", 60, "#2a0f22"),
         [{"id": "cl", "p": "shake", "f": 2, "t": 3}]),
        (S[9], ["Dann knackt", "er wieder."], bg() + g("f", finger(560, 560, 1.0)) + g("k", txt(500, 260, "KNACK!", 150, "#ffd23f")),
         [a_y("f", 0, -40, 0.1, 0.4, "back"), a_pop("k", 0.45, 0.65, 500, 220)]),
    ]


def runner(x, y, s=1.0, c="#4d7cc7"):
    return place("person", x, y, s).replace("{{person}}", "{{person}}")


def mindset_quitter():
    t = text_of("mindsetfabrik", "mindsetfabrik_quitter")
    S = [x.strip() for x in t.replace("? ", "?|").replace(". ", ".|").split("|")]
    line = '<polyline id="ln" points="120,330 260,300 400,290 520,560 660,600 860,610" fill="none" stroke="#ffd23f" stroke-width="18" stroke-linejoin="round" stroke-linecap="round"/>'
    return [
        (S[0], ["1. Januar:", "Millionen starten Sport"], bg() + g("cal", place("calendar", 300, 420, 1.3)) + txt(300, 480, "1.1.", 90, "#2a0f22")
         + "".join(g(f"p{i}", place("person", 560 + i * 120, 700, 0.6)) for i in range(3)),
         [a_pop("cal", 0.02, 0.3, 300, 420)] + [a_pop(f"p{i}", 0.25 + i * 0.12, 0.45 + i * 0.12, 560 + i * 120, 700) for i in range(3)]),
        (S[1], ["Zwei Wochen später:", "viele sind weg"], bg() + g("p0", place("person", 300, 700, 0.6)) + g("p1", place("person", 500, 700, 0.6)) + g("p2", place("person", 700, 700, 0.6)),
         [a_fade("p1", 0, 0.01), {"id": "p1", "p": "o", "f": 1, "t": 0, "a": 0.3, "b": 0.6}, {"id": "p2", "p": "o", "f": 1, "t": 0, "a": 0.5, "b": 0.8}]),
        (S[2], ["Warum", "genau dann?"], bg() + g("q", place("question", 500, 500, 1.4)), [a_pop("q", 0.05, 0.35, 500, 500), a_shake("q", 0.5, 0.9, 4, 6)]),
        (S[3], ["Strava wertet Millionen", "Trainings aus"], bg() + g("ch", place("chart", 500, 500, 1.8)), [a_pop("ch", 0.05, 0.35, 500, 500)]),
        (S[4] + " " + S[5], ["Mitte Januar", "bricht es ein"], bg() + box(80, 150, 840, 600, "#f4ead5") + line + txt(560, 860, "Mitte Januar", 70, "#ffd23f"),
         [{"id": "ln", "p": "draw", "f": 0, "t": 1, "len": 1100, "a": 0.05, "b": 0.8}]),
        (S[6], ["Aber was unterscheidet", "die, die bleiben?"], bg() + g("p", place("person", 500, 650, 0.9)) + g("q", place("question", 720, 300, 0.8)),
         [a_pop("q", 0.2, 0.5, 720, 300)]),
        (S[7], ["Mit klarem Ziel", "öfter dabei"], bg() + g("tg", '<circle cx="500" cy="480" r="260" fill="#e94b3c" ' + K + '/><circle cx="500" cy="480" r="170" fill="#ffffff" ' + K + '/><circle cx="500" cy="480" r="80" fill="#e94b3c" ' + K + '/>') + g("c", place("check", 760, 760, 0.8)),
         [a_pop("tg", 0.05, 0.35, 500, 480), a_pop("c", 0.5, 0.75, 760, 760)]),
        (S[8], ["Mit anderen", "aktiver"], bg() + "".join(g(f"q{i}", place("person", 300 + i * 200, 680, 0.75)) for i in range(3)),
         [a_pop(f"q{i}", 0.05 + i * 0.12, 0.3 + i * 0.12, 300 + i * 200, 680) for i in range(3)]),
        (S[9] + " " + S[10], ["Motivation trägt zwei Wochen.", "Den Rest trägt ein Plan."], bg() + g("s", sheet(250, 160, 500, 620)) + g("c", place("check", 700, 760, 0.8)),
         [a_pop("s", 0.02, 0.3, 500, 470), a_pop("c", 0.55, 0.8, 700, 760)]),
    ]


def geld_frueh():
    t = text_of("dasgeldkraftwerk", "dasgeldkraftwerk_frueh")
    S = [x.strip() for x in t.replace("? ", "?|").replace(". ", ".|").split("|")]
    stack = lambda x, n, id_: g(id_, "".join(f'<ellipse cx="{x}" cy="{860 - i * 34}" rx="90" ry="30" fill="#ffc83d" {K}/>' for i in range(n)))
    two = place("person", 320, 680, 0.9) + place("person", 680, 680, 0.9)
    return [
        (S[0], ["Zwei Freunde,", "je 100 € im Monat"], bg() + two + g("c1", place("coin", 320, 300, 0.7)) + g("c2", place("coin", 680, 300, 0.7)),
         [a_pop("c1", 0.1, 0.35, 320, 300), a_pop("c2", 0.2, 0.45, 680, 300)]),
        (S[1], ["Einer ab 25,", "einer ab 35"], bg() + two + g("a", txt(320, 320, "25", 160, "#ffd23f")) + g("b", txt(680, 320, "35", 160, "#ffffff")),
         [a_pop("a", 0.05, 0.3, 320, 270), a_pop("b", 0.3, 0.55, 680, 270)]),
        (S[2], ["Beide hören", "mit 65 auf"], bg() + g("cal", place("calendar", 500, 450, 1.6)) + txt(500, 510, "65", 120, "#2a0f22"), [a_pop("cal", 0.05, 0.35, 500, 450)]),
        (S[3], ["Wie groß ist", "der Unterschied?"], bg() + two + g("q", place("question", 500, 300, 0.9)), [a_pop("q", 0.05, 0.35, 500, 300)]),
        (S[4], ["Der Frühe zahlt", "nur 12.000 € mehr ein"], bg() + g("n", txt(500, 540, "+12.000 €", 150, "#ffd23f")) + place("bill", 500, 760, 1.0),
         [a_pop("n", 0.05, 0.35, 500, 500)]),
        (S[5], ["Bei angenommenen 7 %:", "rund 262.000 €"], bg() + stack(320, 16, "s1") + txt(320, 230, "262.000 €", 70, "#ffd23f") + stack(680, 7, "s2") + txt(680, 560, "122.000 €", 70, "#ffffff"),
         [a_y("s1", 300, 0, 0.05, 0.6, "back")]),
        (S[6], ["Der Späte:", "rund 122.000 €"], None, [a_shake("s2", 0.1, 0.5, 4, 6)], True),
        (S[7] + " " + S[8], ["Wie kann das sein?", "Zinsen auf Zinsen"], bg() + "".join(g(f"k{i}", place("coin", 200 + i * 150, 700 - i * 90, 0.5 + i * 0.12)) for i in range(5)),
         [a_pop(f"k{i}", 0.05 + i * 0.12, 0.25 + i * 0.12, 200 + i * 150, 700 - i * 90) for i in range(5)]),
        (S[9], ["Am Ende wächst es", "vor allem dadurch"], bg() + g("ch", place("chart", 500, 500, 1.8)) + g("ar", place("arrow", 760, 300, 0.6)), [a_pop("ch", 0.02, 0.3, 500, 500), a_pop("ar", 0.4, 0.7, 760, 300)]),
        (S[10], ["Die ersten 10 Jahre", "bezahlen die letzten 10"], bg() + place("calendar", 300, 450, 1.2) + txt(300, 500, "25", 100, "#2a0f22") + '<g transform="translate(520 450) rotate(90) scale(0.5)">{{arrow}}</g>' + g("c", place("calendar", 740, 450, 1.2)) + txt(740, 500, "65", 100, "#2a0f22"),
         [a_pop("c", 0.3, 0.6, 740, 450)]),
    ]


def geld_inflation():
    t = text_of("geldwissenkompakt", "geldwissenkompakt_inflation")
    S = [x.strip() for x in t.replace("? ", "?|").replace(". ", ".|").split("|")]
    drawer = box(220, 520, 560, 300, "#8b4a2b", 20) + '<rect x="440" y="640" width="120" height="30" rx="15" fill="#2a0f22"/>'
    return [
        (S[0], ["100 € in die", "Schublade"], bg() + drawer + g("b", place("bill", 500, 360, 1.3) + txt(500, 500, "100 €", 70, "#ffffff")), [a_y("b", -200, 0, 0.05, 0.5, "back")]),
        (S[1], ["Nach 10 Jahren:", "immer noch 100 €"], bg() + drawer + place("bill", 500, 360, 1.3) + txt(500, 500, "100 €", 70, "#ffffff") + g("cal", place("calendar", 820, 220, 0.7)) + txt(820, 250, "+10", 60, "#2a0f22"),
         [a_pop("cal", 0.1, 0.4, 820, 220)]),
        (S[2] + " " + S[3], ["Trotzdem verloren.", "Wie?"], bg() + place("bill", 500, 420, 1.3) + txt(500, 580, "100 €", 70, "#ffffff") + g("q", place("question", 780, 220, 0.8)), [a_pop("q", 0.3, 0.6, 780, 220)]),
        (S[4], ["Preise steigen", "jedes Jahr"], bg() + g("ar", place("arrow", 500, 500, 1.4)) + txt(500, 900, "Preise", 80, "#ffd23f"), [a_y("ar", 200, 0, 0.05, 0.8, "o")]),
        (S[5] + " " + S[6], ["Ziel der EZB:", "2 % pro Jahr"], bg() + g("n", txt(500, 560, "2 %", 300, "#ffd23f")), [a_pop("n", 0.05, 0.35, 500, 460)]),
        (S[7], ["Was heißt das", "nach 10 Jahren?"], bg() + g("q", place("question", 500, 480, 1.3)), [a_pop("q", 0.05, 0.35, 500, 480)]),
        (S[8], ["Bei 2 %:", "Kaufkraft wie 82 €"], bg() + g("bb", place("bill", 500, 420, 1.3)) + txt(500, 640, "100 €", 110, "#ffd23f", id_="n") + txt(500, 780, "Kaufkraft", 70, "#ffffff"),
         [{"id": "bb", "p": "s", "f": 1, "t": 0.82, "a": 0.1, "b": 0.8, "ox": 500, "oy": 420}, {"id": "n", "p": "num", "f": 100, "t": 82, "a": 0.1, "b": 0.8, "fmt": "{:.0f} €"}]),
        (S[9], ["Bei 3 %:", "nur noch 74 €"], bg() + g("bb", place("bill", 500, 420, 1.07)) + txt(500, 640, "82 €", 110, "#ffd23f", id_="n"),
         [{"id": "bb", "p": "s", "f": 1, "t": 0.9, "a": 0.1, "b": 0.8, "ox": 500, "oy": 420}, {"id": "n", "p": "num", "f": 82, "t": 74, "a": 0.1, "b": 0.8, "fmt": "{:.0f} €"}]),
        (S[10] + " " + S[11], ["Der Schein bleibt gleich.", "Was er kauft, schrumpft."], bg() + place("bill", 500, 420, 1.3) + txt(500, 580, "100 €", 70, "#ffffff") + g("cart", place("crate", 500, 800, 1.1)),
         [{"id": "cart", "p": "s", "f": 1, "t": 0.55, "a": 0.1, "b": 0.9, "ox": 500, "oy": 800}]),
    ]


def psycho_party():
    t = text_of("psychofakten", "psychofakten_party")
    S = [x.strip() for x in t.replace("? ", "?|").replace(". ", ".|").split("|")]
    crowd = "".join(place("person", 150 + i * 175, 760 - (i % 2) * 40, 0.55) for i in range(5))
    noise = "".join(g(f"n{i}", bubble(60 + i * 180, 140 + (i % 2) * 120, 150, 90) + txt(135 + i * 180, 205 + (i % 2) * 120, "bla", 44, "#2a0f22")) for i in range(5))
    return [
        (S[0], ["Laute Party:", "du verstehst nichts"], bg() + crowd + noise, [a_shake(f"n{i}", 0, 1, 4, 5 + i) for i in range(5)]),
        (S[1], ["Aber jemand sagt", "deinen Namen"], bg() + crowd + g("nm", bubble(560, 160, 380, 140) + txt(750, 255, "DEIN NAME", 56, "#2a0f22")) + g("ex", txt(500, 470, "!", 200, "#ffd23f")),
         [a_pop("nm", 0.05, 0.3, 750, 230), a_pop("ex", 0.5, 0.7, 500, 400)]),
        (S[2], ["Wie, ohne", "zuzuhören?"], bg() + g("q", place("question", 500, 480, 1.3)), [a_pop("q", 0.05, 0.35, 500, 480)]),
        (S[3], ["Dein Gehirn", "filtert ständig"], bg() + '<path d="M200 200 L800 200 L580 560 L580 820 L420 820 L420 560Z" fill="#8fd3ff" ' + K + '/>' + noise,
         [a_y(f"n{i}", 0, 120, 0.1, 0.9) for i in range(5)]),
        (S[4], ["1959: verschiedene Texte", "auf beiden Ohren"], bg() + place("person", 500, 700, 1.0) + g("l", txt(220, 420, "A", 150, "#ffd23f")) + g("r", txt(780, 420, "B", 150, "#8fd3ff")),
         [a_pop("l", 0.1, 0.35, 220, 370), a_pop("r", 0.25, 0.5, 780, 370)]),
        (S[5] + " " + S[6], ["Nur einem folgen.", "Vom anderen: fast nichts"], bg() + place("person", 500, 700, 1.0) + txt(220, 420, "A", 150, "#ffd23f") + g("r", txt(780, 420, "B", 150, "#8fd3ff")),
         [{"id": "r", "p": "o", "f": 1, "t": 0.15, "a": 0.3, "b": 0.8}]),
        (S[7], ["Den eigenen Namen bemerkte", "etwa jeder Dritte"], bg() + "".join(place("person", 250 + i * 250, 700, 0.8) for i in range(3)) + g("ex", txt(750, 380, "!", 200, "#ffd23f")),
         [a_pop("ex", 0.2, 0.45, 750, 320)]),
        (S[8], ["Dein Gehirn", "hört also mit"], bg() + g("b", place("bulb", 500, 450, 1.6)), [a_pop("b", 0.05, 0.35, 500, 450)]),
        (S[9], ["Es sortiert nur aus,", "was unwichtig klingt"], bg() + '<path d="M200 200 L800 200 L580 560 L580 820 L420 820 L420 560Z" fill="#8fd3ff" ' + K + '/>' + g("nm", tile(380, 880, 240, 90, "NAME", "#ffd23f", 56)),
         [a_y("nm", -600, 0, 0.1, 0.8, "o")]),
    ]


if __name__ == "__main__":
    save("wissenin60sek_finger", "Warum knackt ein Finger nur einmal?", "WISSEN IN 60 SEK", wissen_finger())
    save("mindsetfabrik_quitter", "Warum Vorsätze im Januar sterben", "DIE MINDSETFABRIK", mindset_quitter())
    save("dasgeldkraftwerk_frueh", "Zehn Jahre, 140.000 Euro Unterschied", "DAS GELDKRAFTWERK", geld_frueh())
    save("geldwissenkompakt_inflation", "Warum 100 Euro schrumpfen", "GELDWISSEN KOMPAKT", geld_inflation())
    save("psychofakten_party", "Warum du deinen Namen überall hörst", "PSYCHOFAKTEN", psycho_party())
    print("ok")
