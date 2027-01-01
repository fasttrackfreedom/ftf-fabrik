# 3D Studio Reels

Freigegebener Stil (Alexander, 26.12.2026): bunte 3D Cartoon Welt, Stimme A, Untertitel Wort für Wort, am Ende Roboter mit "Link in Bio".

Ein Reel = ein Ordner `tools/studio/reels/<id>/` mit zwei Dateien:

1. `script.json`: id, acct (Konto aus config/accounts.json), lang, title, caption, tags (5), sources, sentences, display, datum (YYYY-MM-DD-NN, bestimmt die Reihenfolge).
   - sentences: 7 bis 8 Sätze plus die zwei festen Abspann Sätze (DE: "Dieser Kanal läuft KI automatisiert." und "Folg ihm, morgen kommt das nächste Video." EN: "This channel runs on AI autopilot." und "Follow it, the next video drops tomorrow."). Zahlen ausgeschrieben, so wie sie gesprochen werden.
   - display: {"Satznummer ab 0": "Text mit Ziffern"} für die Untertitel.
2. `shots.js`: je Satz eine Szene, `await L.timeline(import.meta.url, [[Anzahl Sätze, szene], ...], { handle, accent, sky })`. Den Abspann hängt timeline selbst an. Vorlagen: alle Ordner unter reels/.

Bausteine in core/src/lib.js: person (kid, long, shirt, hair, seed) mit act() und Posen, walk, robot, phone, coin, coinStack, bill, card, table, chair, clock, floppy, moth, book, brain, arrow, skyline, ground, label (schwebende Zahl), panel (Text oder Zeichnung). Neue Requisiten kommen ins eigene shots.js, bei Wiederverwendung in lib.js.

## Pflicht vor jedem Skript
Erst tools/viral/REGELBUCH.md und das neueste state/viral/briefing/*.md lesen. Jedes script.json bekommt den Block
`"viral": {"muster": "welches Muster", "vorbild": "Link oder eigenes Reel mit Zahl", "schlagzeile": "Text im ersten Bild, genau so in shots.js", "stimmung": "spannend | neugierig | witzig | warm"}`.
`python3 tools/viral/tor.py <id>` muss OK melden, sonst rendert der Workflow nicht. Vorlage für alles zusammen: reels/sektkorken.

## Regeln
- Skill Kettenfrage: erster Satz zieht sofort rein, jede Antwort öffnet die nächste Frage, Auflösung am Schluss. Hook mit dem Skill hook-check prüfen.
- Jeder Fakt per Websuche belegt, Quelle eintragen. Eigene Rechnungen als solche nennen.
- In jeder Szene passiert etwas: Figur reagiert, Gegenstand fällt, wächst oder dreht sich, Kamera bewegt sich.
- Bild zeigt genau das, was der Satz sagt. Breite im Bild etwa x von -0.6 bis 0.6 bei Kameraabstand 4.5. Zahlen (label) über die Köpfe, nie in die Untertitel Zone (unteres Drittel).
- update(t) hängt nur von t ab. Keine echten Personen, Logos oder bekannten Figuren.
- Jedes Konto hat eigene Themen und Farben (accent, sky wie im letzten Reel des Kontos). Kein Thema doppelt.

## Ablauf
1. Bilder prüfen: `REEL=<id> GL=swiftshader CHROME=/opt/pw-browsers/chromium node tools/studio/core/render.mjs stills 1,3,5 /tmp/x` (kit/node_modules nötig: `cd tools/studio/kit && npm install --ignore-scripts`). Je Szene zwei Bilder ansehen, nichts darf abgeschnitten oder verdeckt sein.
2. Push startet den Workflow "3D Studio Reels": Stimme A (jeder Satz wird gegengehört), Rendern, Prüfung, Speichern unter site/m/studio, Einplanung über tools/studio_plan.py.
3. Nur Reels aus dem Studio werden veröffentlicht. Fehlt Nachschub, bleibt der Platz leer. config/reels_pause hält alle Reels an.
