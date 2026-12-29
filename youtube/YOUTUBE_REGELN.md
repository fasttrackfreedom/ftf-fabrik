# YouTube Regeln für alle Agenten (aus dem YouTube Skill)

Jeder Agent, der Skripte, Titel, Shorts oder Thumbnails schreibt, lädt vorher den Skill `anthropic-skills:youtube`
(Unterteile hook, shorts, metadata, thumbnail) und hält sich zusätzlich an diese Regeln.
Ist der Skill in einem Lauf nicht verfügbar, gelten diese Regeln allein. Quelle der Zahlen: references im YouTube Skill
(shorts-playbook, retention-scripting-guide, seo-playbook).

## Viral Radar zuerst (Wunsch Alexander, ab 29.12.2026)
Bevor ein Thema, Skript, Titel, Thumbnail, Beschreibung oder Short geschrieben wird: youtube/radar/AKTUELL.md lesen (täglich 18:47 neu, Muster der viralsten YouTube Creator je Nische).
Übernehmen: Hook Formel und erstes Bild, Story Aufbau und psychologische Auslöser, Tempo und Schnitt, Texteinblendungen, Titel und Thumbnail Muster, Call to Action, Hashtags, Art der Musik und Soundeffekte (nur selbst erzeugt, nie fremde Songs).
Nie übernehmen: Texte, Bilder, Figuren, Musik oder Videos anderer. Fehlt die Datei, normal weiter.

## Viral Pflicht (Alexanders Skills, ab 26.12.2026)
Vor jedem Themenplan, Skript oder Format lädt jeder Agent zusätzlich diese gespeicherten Skills mit dem Skill Werkzeug:
- `anthropic-skills:viral-chef`: auf Gewinnern aufbauen. Lernbuch youtube/<slug>/lernbuch.md lesen, Hook Prüfung (alle 4 Fragen Ja, sonst Thema verwerfen),
  Plan Verteilung 7 Gewinner Muster, 2 Gewinner mit einer Änderung, 1 neues Format. Zahlen nur aus youtube/<slug>/analytics/, nie schätzen.
- `anthropic-skills:youtube-outliers`: vor der Themenwahl, Ausreißer ab 3 mal Kanalschnitt in der Nische. Format übernehmen, nie Text, Bilder, Figuren.
- `anthropic-skills:youtube-packaging`: für jedes Video und jeden Short 5 Paare aus Titel und Thumbnail, das stärkste nehmen.
- `anthropic-skills:youtube-script`: Hook, Aufbau mit Spannung und Auflösung für jeden Teil.
- `anthropic-skills:youtube-retention` und `anthropic-skills:youtube-comments-to-ideas`: sobald in youtube/<slug>/analytics/ Haltekurven oder Kommentare liegen.
Unsere festen Regeln (Länge, keine Gedankenstriche, Zahlen als Wörter, KI Hinweis, eigene Designs) gehen vor.

## 3D Vorrang (Wunsch Alexander)
Wo die Technik es erlaubt, bewegte Tiefe statt flacher Bilder: Kamerafahrten, Parallax, 3D Szenen (three.js aus youtube/html/lib),
Zoom und Drehung. Jede Szene braucht ein starkes erstes Bild.

## Shorts (wichtigstes Signal: wie viele schauen bis zum Ende)
- Hook in den ersten 1 bis 3 Sekunden: der erste Satz ist sofort die überraschende Behauptung oder Frage. Nie mit Platzierung,
  Kanalname, Begrüßung oder Einleitung anfangen
- Ab 70 Prozent Wiedergabe bis zum Ende pusht YouTube stark. Unter 60 Prozent "angesehen statt weggewischt" ist der Hook kaputt
- Ziel Länge 20 bis 40 Sekunden. Jeder Satz muss etwas Neues bringen, Füllsätze streichen
- Alle 2 bis 3 Sekunden etwas Neues im Bild (neues Bild, Zoom, Bewegung, Texteinblendung)
- Offene Schleife: die Frage vom Anfang wird erst im letzten Satz aufgelöst. Der letzte Satz darf zurück zum Anfang führen (Loop)
- Titel 4 bis 6 Wörter, 20 bis 40 Zeichen, das spannendste Wort nach vorne, keine Lüge (YouTube vergleicht Titel und Inhalt)
- 3 bis 5 Hashtags. Die ersten 125 Zeichen der Beschreibung sind die Vorschau
- Keine Musik mit Rechten (jede Fremdmusik halbiert den Anteil an den Shorts Einnahmen)
- Shorts verlieren nach etwa 28 bis 30 Tagen den Schub: lieber jeden Tag frisch als alte Shorts aufwärmen

## Lange Videos
- 0 bis 5 Sekunden: stärkste Behauptung oder Bild, das Versprechen aus dem Titel sofort einlösen
- 5 bis 15 Sekunden: klar sagen, was der Zuschauer bekommt. 15 bis 30 Sekunden: warum es wichtig ist
- Etwa alle 30 Sekunden eine Unterbrechung des Musters (überraschender Fakt, Wechsel im Bild, neue Frage)
- Offene Schleifen über das ganze Video (Suspension Bridge): am Ende jedes Abschnitts die Frage stellen, die der nächste beantwortet
- Starkes Ende mit Auflösung, damit die Leute bis zum Schluss bleiben
- Der Hinweis auf den KI Kanal (Link in der Bio) kommt einmal früh nach dem ersten echten Inhalt und am Ende. Am Ende allein sehen ihn nur etwa 16 Prozent
- Titel: Zahl im Titel hilft, wichtigstes Wort in den ersten 40 Zeichen, auf dem Handy werden etwa 40 bis 50 Zeichen gezeigt
- Beschreibung: Hook und Hauptbegriff in den ersten 25 Wörtern, dann Kapitel, dann Text, Links, 3 Hashtags

## Thumbnails
- Höchstens 3 bis 4 Wörter groß, ein klares Motiv, starker Kontrast, passt zum Titel ohne ihn zu wiederholen

## Lernen aus Zahlen
- Wenn Zahlen vorliegen (youtube/<slug>/analytics/*.json): Shorts mit den meisten Aufrufen und der höchsten Wiedergabe als Muster für Hook,
  Thema und Länge nehmen, schwache Muster nicht wiederholen
