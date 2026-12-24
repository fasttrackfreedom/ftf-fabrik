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


def books(x, y, n=5, cut=False):
    cols = ["#e94b3c", "#8fd3ff", "#ffd23f", "#a6e3a1", "#ff9ec7", "#c9a0ff"]
    out = ""
    for i in range(n):
        out += f'<rect x="{x - 170 + (i % 2) * 20}" y="{y - (i + 1) * 70}" width="320" height="62" rx="10" fill="{cols[i % 6]}" {K}/>'
    return out


def stichtag(lang):
    de = lang == "de"
    T = (["Frag eine KI ohne Internet nach dem Datum von heute.", "Oft liegt sie daneben, manchmal um Jahre.",
          "Warum weiß sie das nicht?", "Ein Modell lernt aus Texten bis zu einem Stichtag.", "Danach lernt es nichts mehr dazu.",
          "Aber wie kann sie dann über Neues sprechen?", "Nur wenn sie eine Websuche bekommt oder das Datum mitgeliefert wird.",
          "Ohne das lebt sie für immer am Tag ihres Trainings.", "Wenn es um Aktuelles geht, lass die KI also immer suchen."] if de else
         ["Ask an AI without internet what today's date is.", "It's often wrong, sometimes by years.", "Why doesn't it know?",
          "A model learns from text up to a cutoff date.", "After that, it learns nothing new.",
          "But then how can it talk about recent news?", "Only if it gets a web search, or someone hands it the date.",
          "Without that, it lives forever on the day its training ended.", "So for anything current, always let the AI search first."])
    C = ([["Welcher Tag", "ist heute?"], ["Oft daneben,", "manchmal um Jahre"], ["Warum weiß", "sie das nicht?"],
          ["Sie lernt bis zu", "einem Stichtag"], ["Danach:", "nichts Neues"], ["Wie dann", "über Neues reden?"],
          ["Nur mit Websuche", "oder Datum"], ["Sonst lebt sie", "am Tag ihres Trainings"], ["Bei Aktuellem:", "immer suchen lassen"]] if de else
         [["What day", "is it today?"], ["Often wrong,", "sometimes by years"], ["Why doesn't", "it know?"],
          ["It learns up to", "a cutoff date"], ["After that:", "nothing new"], ["Then how can it", "talk about news?"],
          ["Only with search", "or the date"], ["Otherwise it lives", "on its training day"], ["For anything current:", "let it search"]])
    sv = [
        bg() + robot(330, 660, 0.95) + g("cal", place("calendar", 730, 420, 1.3)) + g("q", place("question", 730, 700, 0.7)),
        bg() + g("a", place("calendar", 300, 450, 1.3)) + txt(300, 510, "?", 120, "#2a0f22") + g("x", place("cross", 300, 720, 0.6))
        + g("b", place("calendar", 700, 450, 1.3)) + txt(700, 510, "!", 120, "#2a0f22"),
        bg() + robot(500, 660, 1.0) + g("q", place("question", 500, 210, 1.0)),
        bg() + g("bk", books(420, 820, 6)) + g("st", '<line x1="700" y1="150" x2="700" y2="850" stroke="#ffd23f" stroke-width="16" stroke-dasharray="40 26"/>') + place("calendar", 840, 400, 0.9),
        bg() + books(420, 820, 6) + '<line x1="700" y1="150" x2="700" y2="850" stroke="#ffd23f" stroke-width="16" stroke-dasharray="40 26"/>' + g("x", place("cross", 850, 520, 0.9)),
        bg() + robot(330, 660, 0.95) + g("g", place("globe", 740, 450, 1.3)) + g("q", place("question", 740, 760, 0.6)),
        bg() + g("g", place("globe", 330, 450, 1.4)) + g("m", place("magnifier", 380, 500, 1.2)) + g("cal", place("calendar", 760, 460, 1.1)),
        bg() + robot(330, 660, 0.95) + g("clk", place("clock", 730, 450, 1.4)),
        bg() + robot(330, 660, 0.95) + g("m", place("magnifier", 730, 430, 1.5)) + g("c", place("check", 760, 760, 0.7)),
    ]
    an = [[a_pop("cal", 0.05, 0.35, 730, 420), a_pop("q", 0.4, 0.6, 730, 700)],
          [a_pop("a", 0.02, 0.3, 300, 450), a_pop("b", 0.15, 0.45, 700, 450), a_pop("x", 0.5, 0.7, 300, 720)],
          [a_pop("q", 0.05, 0.35, 500, 210), a_shake("q", 0.5, 0.9, 5, 6)],
          [a_y("bk", 300, 0, 0.02, 0.5, "back"), {"id": "st", "p": "o", "f": 0, "t": 1, "a": 0.5, "b": 0.7}],
          [a_pop("x", 0.2, 0.45, 850, 520)],
          [a_pop("g", 0.05, 0.35, 740, 450), a_pop("q", 0.45, 0.65, 740, 760)],
          [a_x("m", -100, 120, 0.05, 0.9), a_pop("cal", 0.4, 0.7, 760, 460)],
          [{"id": "clk", "p": "shake", "f": 3, "t": 3, "a": 0, "b": 1}],
          [a_pop("m", 0.05, 0.35, 730, 430), a_pop("c", 0.5, 0.75, 760, 760)]]
    return [(T[i], C[i], sv[i], an[i]) for i in range(9)]


def turing(lang):
    de = lang == "de"
    T = (["1950 stellte Alan Turing eine einfache Frage.", "Kann eine Maschine denken?",
          "Weil das niemand messen konnte, erfand er ein Spiel.",
          "Ein Mensch chattet mit zwei Unbekannten und soll erraten, wer die Maschine ist.",
          "Aber hat das je eine Maschine geschafft?", "2025 testeten Forscher aus San Diego moderne Sprachmodelle genau so.",
          "GPT 4.5 mit einer vorgegebenen Rolle wurde in 73 Prozent der Fälle für den Menschen gehalten.",
          "Öfter als der echte Mensch daneben."] if de else
         ["In 1950, Alan Turing asked a simple question.", "Can a machine think?",
          "Since nobody could measure that, he invented a game.",
          "A person chats with two strangers and has to guess which one is the machine.",
          "But has a machine ever pulled it off?", "In 2025, researchers in San Diego tested modern language models exactly that way.",
          "GPT 4.5, given a persona, was picked as the human 73 percent of the time.", "More often than the real human next to it."])
    C = ([["1950:", "eine einfache Frage"], ["Kann eine Maschine", "denken?"], ["Statt messen:", "ein Spiel"],
          ["Wer von beiden", "ist die Maschine?"], ["Hat es je eine", "Maschine geschafft?"], ["2025:", "der Test mit moderner KI"],
          ["73 Prozent hielten", "die KI für den Menschen"], ["Öfter als den", "echten Menschen"]] if de else
         [["1950:", "a simple question"], ["Can a machine", "think?"], ["Instead of measuring:", "a game"],
          ["Which one", "is the machine?"], ["Has a machine", "ever done it?"], ["2025:", "the test with modern AI"],
          ["73 percent picked", "the AI as human"], ["More often than", "the real human"]])
    cur = '<rect x="{x}" y="250" width="300" height="420" rx="30" fill="#5a2a4c" {k}/>'
    sv = [
        bg() + g("cal", place("calendar", 500, 430, 1.8)) + g("y", txt(500, 500, "1950", 110, "#2a0f22")),
        bg() + robot(380, 660, 1.0) + g("b", place("bulb", 760, 330, 1.1)) + g("q", place("question", 780, 600, 0.6)),
        bg() + g("d", dice(330, 500, 1.2)) + g("q", place("question", 700, 500, 1.1)),
        bg() + place("person", 500, 700, 1.0) + cur.format(x=60, k=K) + cur.format(x=640, k=K) + txt(210, 500, "A", 160, "#ffd23f") + txt(790, 500, "B", 160, "#ffd23f")
        + g("q", place("question", 500, 300, 0.7)),
        bg() + robot(500, 660, 1.0) + g("q", place("question", 500, 210, 0.9)),
        bg() + g("cal", place("calendar", 300, 430, 1.3)) + txt(300, 480, "2025", 80, "#2a0f22") + g("r", robot(720, 620, 0.8)),
        bg() + txt(500, 560, "0%", 300, "#ffd23f", id_="n") + g("r", robot(500, 850, 0.45)),
        bg() + g("ai", bars(330, 380, [("KI" if de else "AI", 0.73, "#ffd23f"), ("Mensch" if de else "Human", 0.27, "#8fd3ff")], 460, 110, 70)),
    ]
    an = [[a_pop("cal", 0.02, 0.3, 500, 430)], [a_pop("b", 0.2, 0.5, 760, 330), a_pop("q", 0.5, 0.7, 780, 600)],
          [{"id": "d", "p": "spin", "f": 140, "ox": 330, "oy": 500}, a_pop("q", 0.3, 0.6, 700, 500)],
          [a_pop("q", 0.3, 0.55, 500, 300), a_shake("q", 0.6, 1, 4, 6)],
          [a_pop("q", 0.05, 0.3, 500, 210)], [a_pop("cal", 0.02, 0.3, 300, 430), a_x("r", 300, 0, 0.2, 0.6, "back")],
          [{"id": "n", "p": "num", "f": 0, "t": 73, "a": 0.1, "b": 0.8, "fmt": "{:.0f}%"}, a_pop("r", 0.6, 0.85, 500, 850)],
          [{"id": "bar0", "p": "s", "f": 0.05, "t": 1, "a": 0.05, "b": 0.6, "e": "o", "ox": 330, "oy": 435},
           {"id": "bar1", "p": "s", "f": 0.05, "t": 1, "a": 0.1, "b": 0.6, "e": "o", "ox": 330, "oy": 615}]]
    return [(T[i], C[i], sv[i], an[i]) for i in range(8)]


if __name__ == "__main__":
    for lang in ("de", "en"):
        save(f"ki_{lang}_strawberry", "Warum KI nicht zählen kann" if lang == "de" else "Why AI can't count letters",
             BR[lang], strawberry(lang))
        save(f"ki_{lang}_" + ("halluzination" if lang == "de" else "hallucination"),
             "Warum KI Fakten erfindet" if lang == "de" else "Why AI makes things up", BR[lang], halluzination(lang))
        save(f"ki_{lang}_" + ("stichtag" if lang == "de" else "cutoff"),
             "Warum KI nicht weiß, welcher Tag ist" if lang == "de" else "Why AI doesn't know what day it is", BR[lang], stichtag(lang))
        save(f"ki_{lang}_turing", "Der Test, den KI 2025 bestanden hat" if lang == "de" else "The test AI passed in 2025", BR[lang], turing(lang))
    print("ok")
