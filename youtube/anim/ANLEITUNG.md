# Animierte Kettenfrage Kanäle (Stil wie Zack D. Films)

> Pflicht vor dem Schreiben: Skill `anthropic-skills:youtube` laden (hook, shorts, metadata, thumbnail) und youtube/YOUTUBE_REGELN.md lesen. Hook, Titel, Shorts Auswahl und Thumbnail Text danach ausrichten.

Gilt für alle Kanäle mit `"stil": "anim"` in youtube/kanaele.json (zurzeit Akte Vergessen und Das Geldkraftwerk).
Takt wie Top 10 Kurios: 2 lange Videos am Tag (11:00 und 18:00) mit je 6 Shorts, also 12 Shorts am Tag. Vorrat je Kanal: 4 Videos.
Statt script.json schreibt der Skript Agent pro Video eine Datei `youtube/<slug>/vNN/anim.json`.
Die Produktion (GitHub Workflow) erkennt anim.json, zeichnet jedes Bild selbst (keine fremden Bilder, keine Lizenzen),
spricht den Text mit der Stimme ein und baut daraus das lange Video im Querformat und die Shorts im Hochformat.

## Inhalt: Prinzip Kettenfrage

Jede Antwort öffnet sofort die nächste Frage. Der Zuschauer bleibt, weil immer etwas offen ist.
Vorlage ist der Skill Kettenfrage (Projekt A.R FTF LTD, Datei claude/Skill Kettenfrage.md). Kurzfassung:

1. Startfrage: jeder kennt die Situation, kaum einer die Antwort, klingt fast kindisch, lässt sich zeigen, Antwort überrascht und ist belegt
2. Kette aus 4 bis 6 Gliedern, jede Antwort öffnet die nächste Frage, kein Themenwechsel
3. Erster Satz mitten in der Situation, höchstens 12 Wörter, keine Begrüßung. Die Frage spätestens im dritten Satz
4. Ein Satz, ein Bild. Kurze Sätze. Höchstens zwei Fragen wörtlich, die anderen über "aber", "nur", "das Problem"
5. Auflösung im letzten Satz eines Teils, danach Schluss
6. Alle Fakten vorher per Websuche prüfen, Quellen in `sources`. Nichts erfinden, Umstrittenes als umstritten sagen
7. Eigene Inhalte: nie fremde Skripte, Figuren oder Videos nacherzählen
8. Keine Gedankenstriche, keine Klammern, keine Anführungszeichen im Sprechertext. Zahlen im Sprechertext als Wörter, in `cap` als Ziffern

## Aufbau eines Videos

- Ein Video = ein Oberthema aus youtube/<slug>/plan.md, Titel als Frage oder Rätsel
- 15 bis 18 Teile (`parts`). Jeder Teil ist eine eigene Kettenfrage mit eigener Startfrage und eigener Auflösung,
  30 bis 45 Sekunden, 7 bis 11 Szenen. So funktioniert jeder Teil allein als Short
- Der letzte Satz eines Teils darf eine Brücke zum nächsten Teil sein, aber nur, wenn der Teil vorher aufgelöst ist
- Gesamtlänge mindestens 10 Minuten 30: rund 1650 bis 1850 Wörter Sprechertext insgesamt. Die Produktion bricht unter 615 Sekunden ab
- Markiere die 6 stärksten Teile mit `"short": true` (Anzahl = shorts_per_video des Kanals) und gib ihnen einen `short_title` (höchstens 6 Wörter, eine Frage)

## Format anim.json

```json
{
  "title": "Warum verschwinden ganze Schiffe spurlos?",
  "thumb": {"lines": ["SPURLOS", "VERSCHWUNDEN"], "badge": "?"},
  "hook": "Zwei Sätze für den Anfang der Beschreibung.",
  "sources": ["Smithsonian Magazine: Abandoned Ship, The Mary Celeste", "UCL News 2006: Solved, mystery of the Mary Celeste"],
  "props": {"eigeneFigur": "<g>...</g>"},
  "parts": [
    {"title": "Die Mary Celeste", "short": true, "short_title": "Warum verließ die Crew ihr Schiff?",
     "scenes": [
       {"say": "Ein Schiff treibt mitten im Atlantik. Niemand ist an Bord.",
        "cap": ["Ein Schiff treibt im Atlantik.", "Niemand ist an Bord."],
        "svg": "<rect width=\"1000\" height=\"1000\" fill=\"#22406b\"/><g transform=\"translate(0 640)\">{{sea}}</g><g id=\"ship\"><g transform=\"translate(500 600) scale(1.25)\">{{ship}}</g></g>",
        "anim": [{"id": "ship", "p": "float", "f": 10, "t": 2.4}]}
     ]}
  ]
}
```

Ein vollständiges Beispiel mit 10 Szenen liegt in youtube/anim/beispiel_short.json. Vorher ansehen.

### Szene

- `say`: Sprechertext, 1 bis 2 kurze Sätze, höchstens 22 Wörter
- `cap`: Bildtext oben, 1 bis 3 Zeilen, je höchstens 30 Zeichen. Die letzte Zeile erscheint gelb. Kurze Zusammenfassung des Satzes, nicht der ganze Satz
- `svg`: Zeichnung im Quadrat 1000 x 1000 (Koordinaten 0 bis 1000). Immer zuerst ein Hintergrund `<rect width="1000" height="1000" .../>`
- `anim`: Bewegungen, siehe unten
- `keep: true`: Szene übernimmt die Zeichnung der vorherigen Szene ohne Einblenden (für fortlaufende Bilder wie im Finger Video). `svg` darf dann fehlen
- `hold`: zusätzliche Sekunden am Ende (selten)

### Zeichenstil

- Flach, kräftige Farben, dunkle Kontur: `stroke="#2a0f22" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"`
- Wenige große Formen, gut lesbar auf dem Handy. Lieber eine klare Figur als zehn kleine
- Fertige Figuren aus youtube/anim/props.json einsetzen mit `{{name}}`. Jede Figur ist um den Punkt 0,0 gezeichnet,
  etwa 250 breit. Platzieren mit `<g transform="translate(x y) scale(s)">{{name}}</g>`.
  Vorhanden: ship, sea (Meer 1000 breit, oben bei 0), barrel, crate, lifeboat, flame, spark, vapor, person, magnifier,
  question, clock, calendar, pin, coin, bill, chart, bulb, folder, globe, house, lighthouse, island, cloud, storm,
  plane, arrow, check, cross, gauge, stars. Vorschau: youtube/anim/props.png
- Eigene Figuren für das Video in `props` anlegen und genauso mit `{{name}}` nutzen
- Text in der Zeichnung nur kurz (Zahlen, ein Wort), `font-family="Poppins" font-weight="bold"`
- Keine Bilder, keine Logos, keine echten Personen nachzeichnen, keine Marken, keine Gewalt, kein Blut
- Gültiges XML: jede id nur einmal pro Szene, `&` als `&amp;`

### Bewegung (`anim`)

Jeder Eintrag bewegt das Element mit der `id`. Am besten eine äußere `<g id="...">` um die platzierte Figur legen.
`a` und `b` sind Start und Ende als Anteil der Szenendauer (0 bis 1). `f` = von, `t` = bis.

| p | Wirkung | Beispiel |
|---|---|---|
| x, y | verschieben | `{"id":"boot","p":"x","f":0,"t":-300,"a":0.1,"b":1}` |
| s | skalieren um ox, oy | `{"id":"q","p":"s","f":0,"t":1,"a":0.1,"b":0.4,"e":"back","ox":500,"oy":330}` |
| r | drehen um ox, oy (Grad) | `{"id":"zeiger","p":"r","f":0,"t":270,"ox":500,"oy":500}` |
| o | Deckkraft | `{"id":"dampf","p":"o","f":0,"t":1,"a":0.3,"b":0.6}` |
| draw | Linie zeichnen, `len` = Länge | `{"id":"weg","p":"draw","f":0,"t":1,"len":1400}` |
| num | Zahl hochzählen in einem `<text id>` | `{"id":"cnt","p":"num","f":0,"t":1701,"fmt":"{:.0f}"}` |
| float | sanftes Schweben, f = Weite, t = Periode s | `{"id":"ship","p":"float","f":10,"t":2.4}` |
| shake | Zittern, f = Weite, t = Frequenz | `{"id":"fass","p":"shake","f":5,"t":7,"a":0.3,"b":0.5}` |
| spin | Dauerdrehung, f = Grad pro Sekunde | `{"id":"rad","p":"spin","f":120,"ox":500,"oy":500}` |
| blink | Blinken | `{"id":"licht","p":"blink","t":0.4,"f":0.2}` |

`e` = Kurve: `io` (Standard), `o` (schnell rein, weich aus), `i`, `l` (linear), `back` (überschwingen, gut für Auftauchen), `bounce`, `pop`.
In jeder Szene soll sich etwas bewegen. Neues erscheint mit `s` von 0 auf 1 und `e: back`.

## Prüfen vor dem Commit (Pflicht)

```bash
pip install --break-system-packages cairosvg cairocffi lxml pillow numpy
mkdir -p ~/.fonts && cp assets/fonts/Poppins-Bold.ttf ~/.fonts/ && fc-cache -f
python3 youtube/anim/engine.py youtube/<slug>/vNN/anim.json /tmp/sheet --sheet
```

Das erzeugt Kontaktbögen /tmp/sheet/sheet1.jpg, sheet2.jpg ... mit jeder Szene. Alle Seiten mit dem Read Werkzeug ansehen.
Prüfe: ist jede Szene klar lesbar, passt das Bild zum Satz, nichts abgeschnitten, keine leeren Szenen, kein Fehler im Lauf.
Fehler beheben und erneut prüfen. Wörter zählen (Summe aller `say`): mindestens 1650.
