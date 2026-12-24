"""Abspann für jede Seite: Kanal läuft KI automatisiert, Geld verdienen, Bio."""
from _lib import *

BRANDS = {"ki_de": "CLAUDEWEG", "ki_en": "THE AI FREEWAY", "wissenin60sek": "WISSEN IN 60 SEK",
          "mindsetfabrik": "DIE MINDSETFABRIK", "dasgeldkraftwerk": "DAS GELDKRAFTWERK",
          "geldwissenkompakt": "GELDWISSEN KOMPAKT", "psychofakten": "PSYCHOFAKTEN"}


def outro(lang):
    de = lang == "de"
    bio = '<rect x="250" y="700" width="500" height="150" rx="40" fill="#ffd23f" ' + K + '/>' + txt(500, 805, "LINK IN BIO", 80, "#2a0f22")
    return [
        ("Dieser Kanal läuft KI automatisiert." if de else "This channel runs on AI autopilot.",
         ["Dieser Kanal läuft", "KI automatisiert"] if de else ["This channel runs", "on AI autopilot"],
         bg() + robot(500, 600, 1.1) + g("gear", place("gauge", 790, 300, 0.7)),
         [a_pop("gear", 0.1, 0.4, 790, 300), {"id": "gear", "p": "spin", "f": 90, "ox": 790, "oy": 300}]),
        ("Willst du damit Geld verdienen? Dann schau in die Bio." if de else "Want to make money with it? Check the link in my bio.",
         ["Willst du damit Geld verdienen?", "Schau in die Bio"] if de else ["Want to make money with it?", "Check the link in bio"],
         bg() + g("c1", place("coin", 300, 330, 0.9)) + g("c2", place("coin", 500, 260, 1.0)) + g("c3", place("coin", 700, 330, 0.9))
         + g("bio", bio) + g("ar", '<g transform="translate(500 960) rotate(180) scale(0.35)">{{arrow}}</g>'),
         [a_pop("c1", 0.02, 0.2, 300, 330), a_pop("c2", 0.08, 0.26, 500, 260), a_pop("c3", 0.14, 0.32, 700, 330),
          a_pop("bio", 0.3, 0.5, 500, 775), {"id": "ar", "p": "y", "f": -20, "t": 20, "a": 0.5, "b": 1, "e": "bounce"}]),
    ]


if __name__ == "__main__":
    for b, br in BRANDS.items():
        save(f"outro_{b}", "Abspann", br, outro("en" if b.endswith("_en") else "de"))
    print("ok")
