"""KI Themen (claudeweg DE, the.ai.freeway EN). Gleiche Bilder, Sprache getrennt."""
from _lib import *

BR = {"de": "CLAUDEWEG", "en": "THE AI FREEWAY"}
LET = "strawberry"


def letters(y, hl=True, ids=False):
    out = ""
    w = 86
    x0 = 500 - w * len(LET) / 2
    for i, ch in enumerate(LET):
        fill = "#ffd23f" if (hl and ch == "r") else "#f4ead5"
        t = tile(x0 + i * w + 4, y, w - 8, 120, ch, fill, 78)
        out += g(f"l{i}", t) if ids else t
    return out


def tokens(y, ids=True, q=False):
    parts = [("str", 70, "#8fd3ff"), ("aw", 360, "#ff9ec7"), ("berry", 560, "#a6e3a1")]
    out = ""
    for i, (s, x, c) in enumerate(parts):
        w = 90 * len(s) if s != "berry" else 380
        w = {"str": 260, "aw": 170, "berry": 380}[s]
        inner = tile(x, y, w, 150, "?" if q else s, c, 90)
        out += g(f"t{i}", inner) if ids else inner
    return out


def strawberry(lang):
    de = lang == "de"
    S = [
        ("Frag eine KI, wie viele R im englischen Wort strawberry stecken." if de else
         "Ask an AI how many Rs are in the word strawberry.",
         ["Wie viele R hat", "strawberry?"] if de else ["How many Rs in", "strawberry?"],
         bg() + robot(500, 640, 1.1) + g("b", bubble(140, 90, 720, 220) + txt(500, 230, "strawberry", 110, "#2a0f22")),
         [a_pop("b", 0.05, 0.35, 500, 200), a_float("b", 6, 2.6)]),
        ("Viele Modelle sagten lange zwei. Es sind drei." if de else "For a long time, many models said two. It's three.",
         ["Die KI sagte lange: 2", "Richtig ist: 3"] if de else ["AI kept saying: 2", "The answer is: 3"],
         bg() + robot(300, 650, 0.9) + g("two", txt(640, 420, "2", 260, "#ffffff")) + g("x", place("cross", 830, 260, 0.7))
         + g("three", txt(720, 820, "3", 260, "#ffd23f")) + g("ok", place("check", 860, 700, 0.6)),
         [a_pop("two", 0.02, 0.25, 640, 330), a_pop("x", 0.3, 0.45, 830, 260), a_pop("three", 0.55, 0.75, 720, 730),
          a_pop("ok", 0.75, 0.9, 860, 700)]),
        ("Warum scheitert etwas, das Gedichte schreibt, an einem Wort?" if de else
         "So why does something that writes poems fail at one word?",
         ["Gedichte schreiben ja,", "zählen nein?"] if de else ["Writes poems,", "can't count?"],
         bg() + box(180, 120, 640, 520, "#f4ead5")
         + "".join(f'<rect x="240" y="{190 + i * 80}" width="{[480, 380, 450, 300, 420][i]}" height="26" rx="13" fill="#c9b9a6"/>' for i in range(5))
         + g("q", place("question", 760, 720, 1.0)),
         [a_pop("q", 0.2, 0.5, 760, 720), a_shake("q", 0.55, 0.9, 5, 6)]),
        ("Eine KI liest keine Buchstaben." if de else "An AI doesn't read letters.",
         ["Eine KI liest", "keine Buchstaben"] if de else ["AI doesn't", "read letters"],
         bg() + letters(380, hl=False) + g("x", place("cross", 500, 700, 1.2)),
         [a_pop("x", 0.25, 0.5, 500, 700)]),
        ("Sie zerlegt Text in Stücke, sogenannte Tokens." if de else "It chops text into chunks called tokens.",
         ["Sie zerlegt Text", "in Tokens"] if de else ["It chops text", "into tokens"],
         bg() + tokens(400),
         [a_x("t0", 80, -20, 0.15, 0.6, "back"), a_pop("t1", 0.1, 0.5, 445, 475), a_x("t2", -80, 20, 0.15, 0.6, "back")]),
        ("Strawberry ist für sie nur ein paar solcher Stücke." if de else "To the model, strawberry is just a few of those chunks.",
         ["strawberry ist für sie", "nur ein paar Stücke"] if de else ["strawberry is just", "a few chunks"],
         bg() + tokens(400) + g("br", txt(500, 760, "= 1 Wort?" if de else "= 1 word?", 90, "#ffd23f")),
         [a_float("t1", 6, 2.2), a_pop("br", 0.3, 0.6, 500, 730)]),
        ("Aber wie soll sie dann zählen? Sie sieht die einzelnen R gar nicht." if de else
         "But then how is it supposed to count? It never sees the single Rs.",
         ["Die einzelnen R", "sieht sie nicht"] if de else ["It never sees", "the single Rs"],
         bg() + tokens(400) + g("m", place("magnifier", 600, 520, 1.6)),
         [a_x("m", -320, 120, 0.05, 0.9, "io")]),
        ("Sie muss raten, was in den Stücken steckt." if de else "It has to guess what's inside the chunks.",
         ["Also muss sie", "raten"] if de else ["So it has", "to guess"],
         bg() + tokens(400, q=True),
         [a_shake("t0", 0.2, 0.8, 5, 7), a_shake("t1", 0.25, 0.85, 5, 8), a_shake("t2", 0.3, 0.9, 5, 6)]),
        ("Lässt du sie das Wort Buchstabe für Buchstabe schreiben, stimmt es meistens." if de else
         "Ask it to spell the word letter by letter, and it usually gets it right.",
         ["Buchstabe für Buchstabe:", "dann stimmt es meistens"] if de else ["Letter by letter:", "usually right"],
         bg() + letters(330, ids=True) + g("ok", txt(500, 720, "r = 3", 150, "#ffd23f")) + g("c", place("check", 500, 860, 0.7)),
         [a_pop(f"l{i}", 0.03 + i * 0.05, 0.13 + i * 0.05, 120 + i * 86, 390) for i in range(len(LET))]
         + [a_pop("ok", 0.62, 0.78, 500, 670), a_pop("c", 0.8, 0.95, 500, 860)]),
    ]
    return S





def halluzination(lang):
    de = lang == "de"
    T = (["Eine KI erfindet manchmal Fakten und klingt dabei total sicher.", "Warum lügt sie? Sie lügt nicht.",
          "Sie sagt das wahrscheinlichste nächste Wort voraus.",
          "Aber warum sagt sie dann nicht einfach, dass sie es nicht weiß?", "OpenAI hat 2025 genau das untersucht.",
          "Viele Tests bewerten Antworten wie eine Prüfung.", "Raten bringt manchmal Punkte.",
          "Ich weiß es nicht bringt nie Punkte.", "Also lernt das Modell zu raten.",
          "Ehrlichkeit muss man ihm extra beibringen."] if de else
         ["An AI sometimes invents facts and sounds completely sure.", "Why does it lie? It doesn't.",
          "It predicts the most likely next word.", "But then why doesn't it just say it doesn't know?",
          "OpenAI studied exactly that in 2025.", "Many benchmarks grade answers like an exam.",
          "A guess sometimes earns points.", "I don't know never does.", "So the model learns to guess.",
          "Honesty has to be trained in on purpose."])
    C = ([["KI erfindet Fakten", "und klingt sicher"], ["Lügt sie?", "Nein."], ["Sie sagt das wahrscheinlichste", "nächste Wort"],
          ["Warum nicht einfach:", "Ich weiß es nicht?"], ["Studie von OpenAI", "2025"], ["Tests bewerten", "wie eine Prüfung"],
          ["Raten:", "manchmal Punkte"], ["Ich weiß es nicht:", "nie Punkte"], ["Also lernt sie", "zu raten"],
          ["Ehrlichkeit muss", "man extra trainieren"]] if de else
         [["AI invents facts", "and sounds sure"], ["Is it lying?", "No."], ["It predicts the", "most likely next word"],
          ["Why not just say:", "I don't know?"], ["OpenAI study", "2025"], ["Tests grade answers", "like an exam"],
          ["Guessing:", "sometimes points"], ["I don't know:", "never points"], ["So it learns", "to guess"],
          ["Honesty has to", "be trained in"]])
    sky = "Der Himmel ist" if de else "The sky is"
    w1 = [("blau" if de else "blue", 0.92, "#8fd3ff"), ("grau" if de else "grey", 0.06, "#c9c9d6"), ("grün" if de else "green", 0.02, "#a6e3a1")]
    idk = "Weiß ich nicht" if de else "I don't know"
    sv = [
        bg() + robot(330, 660, 0.95) + g("b", bubble(380, 110, 560, 200) + txt(660, 240, "100% sicher!" if de else "100% sure!", 76, "#2a0f22")),
        bg() + robot(500, 680, 1.0) + g("q", place("question", 760, 260, 0.9)) + g("x", txt(300, 300, "LÜGE?" if de else "LIE?", 110, "#ffffff")) + g("c", place("cross", 300, 270, 1.3)),
        bg() + g("b", bubble(130, 90, 740, 170) + txt(500, 205, sky + " ...", 80, "#2a0f22")) + bars(330, 420, w1, 440, pct=False),
        bg() + robot(300, 660, 0.9) + g("b", bubble(380, 160, 560, 180) + txt(660, 275, idk, 66, "#2a0f22", op=0.35)) + g("q", place("question", 760, 520, 0.9)),
        bg() + place("calendar", 330, 470, 1.6) + g("y", txt(330, 530, "2025", 90, "#2a0f22")) + g("m", place("magnifier", 680, 520, 1.5)),
        bg() + g("s", sheet(220, 150, 560, 640)) + g("pen", txt(500, 900, "A  B  C  D", 80, "#ffd23f")),
        bg() + g("s", sheet(120, 200, 420, 520, 3)) + dice(330, 460, 0.8) + g("p", txt(760, 520, "+1", 230, "#59b85c")),
        bg() + g("s", sheet(120, 200, 420, 520, 3)) + txt(330, 480, "?", 200, "#2a0f22") + g("p", txt(760, 520, "0", 260, "#e94b3c")),
        bg() + robot(320, 660, 0.9) + g("d", dice(720, 480, 1.3)),
        bg() + robot(320, 660, 0.9) + g("b", place("bulb", 720, 380, 1.4)) + g("c", place("check", 720, 700, 0.9)),
    ]
    an = [
        [a_pop("b", 0.05, 0.35, 660, 210)], [a_pop("q", 0.05, 0.3, 760, 260), a_pop("c", 0.5, 0.7, 300, 270)],
        [a_pop("b", 0.02, 0.25, 500, 175)] + [{"id": f"bar{i}", "p": "s", "f": 0.02, "t": 1, "a": 0.2 + i * 0.1, "b": 0.6 + i * 0.1, "e": "o", "ox": 330, "oy": 460 + i * 120} for i in range(3)],
        [a_pop("b", 0.05, 0.3, 660, 250), a_pop("q", 0.4, 0.65, 760, 520), a_shake("q", 0.7, 1, 5, 6)],
        [a_pop("y", 0.1, 0.35, 330, 500), a_x("m", 200, 0, 0.2, 0.7, "back")],
        [a_pop("s", 0.02, 0.3, 500, 470), a_float("s", 6, 2.6)],
        [a_pop("p", 0.4, 0.65, 760, 450), {"id": "p", "p": "y", "f": 0, "t": -30, "a": 0.65, "b": 1}],
        [a_pop("p", 0.4, 0.65, 760, 430), a_shake("p", 0.7, 1, 4, 8)],
        [{"id": "d", "p": "spin", "f": 160, "ox": 720, "oy": 480}],
        [a_pop("b", 0.05, 0.35, 720, 380), a_pop("c", 0.55, 0.8, 720, 700)],
    ]
    return [(T[i], C[i], sv[i], an[i]) for i in range(10)]


if __name__ == "__main__":
    for lang in ("de", "en"):
        save(f"ki_{lang}_strawberry", "Warum KI nicht zählen kann" if lang == "de" else "Why AI can't count letters",
             BR[lang], strawberry(lang))
        save(f"ki_{lang}_" + ("halluzination" if lang == "de" else "hallucination"),
             "Warum KI Fakten erfindet" if lang == "de" else "Why AI makes things up", BR[lang], halluzination(lang))
    print("ok")
