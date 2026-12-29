# Viral Regelbuch
Stand: 2026-12-29
Pflichtlektüre vor jedem Skript, jeder Beschreibung und jedem Karussell. Pflege: täglich durch den Viral Spion Agenten.
Übernommen wird die Vorgehensweise, nie Clips, Texte, Figuren oder Stimmen anderer.
Datenbasis: rund 1.700 Reels von rund 60 Konten (state/viral/muster.json), 30 starke und 15 schwache Reels zerlegt, 14 Reels eines kleinen deutschen 3D Kontos, eigene Haltedauer. Faktor = Aufrufe geteilt durch Median des Kontos.

## Was wirklich trägt (nach Beleg sortiert)
1. **Thema schlägt alles.** Beschreibung, Hashtags, Frage oder Zahl im ersten Satz verändern den Median über alle Konten kaum (0,96 bis 1,04). Was die Ausreißer trennt, ist das Thema: einer konkreten Person passiert gerade etwas, oder es könnte dir heute passieren.
   - Größtes 3D Konto der Welt, letzte 43 Reels: oben stehen Missgeschick, Körper und "Was wäre, wenn du" (Faktor 3,4 bis 5,7). Unten stehen Namensherkunft, Gebäude und reine Geschichte (0,4 bis 0,7).
   - Bei uns gleich: Aufzug (Gefahr, du) 580 Aufrufe. Disketten, Kartenzahlung, Seekabel, Münzrand deutlich darunter.
2. **Kalender.** Das kleine deutsche 3D Konto (749 Follower) hat 672.000 Aufrufe mit einem Silvester Thema am 24.12. geholt, zwei weitere Silvester Reels Faktor 5 und 6. Themen 5 bis 10 Tage vor dem Anlass bringen.
3. **Die ersten 3 Sekunden.** Eigene Wegwischquote: Aufzug 35 Prozent, Motte 31, gratis 32. Disketten 63, Karte 60, Regel 72 55. Ziel unter 35. Über 50 heißt: Einstieg verworfen, Muster nicht wiederholen.
4. **Weiterleiten.** Laut Instagram Chef zählen Haltedauer, Likes und Weiterleitungen je Reichweite, Weiterleitungen vor allem bei Leuten, die dir nicht folgen. Unsere 3D Reels wurden bisher praktisch nie geteilt. Alle drei Silvester Hits des Vorbilds enden mit oder tragen den Satz "schick das dem Freund, der".

## Bauplan für ein Reel
- **Bild 1 (Sekunde 0):** Die Gefahr oder das Kuriose ist schon mitten im Gange, nicht erst die Vorstellung. Dazu eine große Schlagzeile im Bild ab dem ersten Bild (label ohne pop): 1 bis 4 Worte oder eine Zahl. Starke Reels haben im Median 6 erkannte Wörter im ersten Bild, schwache 2,5.
- **Satz 1:** höchstens 10 Wörter (starke Reels 9, schwache 13), Gegenwart, du oder eine konkrete Person, Handlung statt Behauptung. Gut: "Du wirfst ...", "Dieser Pilot wird gerade ...". Schlecht: "Mit Karte zahlst du oft mehr", "Ein Handy mit 128 Gigabyte Speicher".
- **Sprechstart 0,0 Sekunden**, keine Pause, Tempo 160 bis 190 Wörter pro Minute.
- **Satz 2 bis 3:** Einsatz erhöhen (was kann schiefgehen), noch keine Lösung.
- **Mitte:** alle 4 bis 6 Sekunden eine neue Wendung mit "aber", "das Problem", "und jetzt". Eine einzige offene Frage durchs ganze Video. Bild bewegt sich ständig, harte Schnitte sind nicht der Hebel (starke 1,4 und schwache 1,3 Schnitte je 10 Sekunden).
- **Auflösung:** erst im letzten Drittel.
- **Letzter Inhaltssatz: Weiterleiten.** "Schick das dem, der ...", so konkret, dass jedem sofort eine Person einfällt. Danach nur noch der feste Abspann.
- **Länge:** 25 bis 45 Sekunden mit Abspann.

## Psychologie, die zu nutzen ist
Eigene Gefahr (könnte mir passieren), falscher Glaube, der kippt, konkrete Person statt Allgemeinheit, Ekel oder Schmerz angedeutet aber nicht gezeigt, soziale Zuordnung ("der Freund, der immer"), Serie mit festem Namen und Nummer, Zeitdruck nur wenn er echt ist.
Nicht nutzen: erfundene Verknappung, erfundene Zahlen, Anleitungen für Gefährliches.

## Beschreibung
- Zeile 1: Hook in höchstens 10 Wörtern plus ein Emoji. Danach höchstens 2 kurze Sätze, einer davon Weiterleiten.
- 3 bis 5 Hashtags, nie mehr (Instagram begrenzt auf 5, sie bringen laut Instagram Chef keine Reichweite, sie sortieren nur ein). Mix: 1 Anlass, 2 Thema, 1 bis 2 Nische. Beschreibungen mit über 10 Hashtags kamen nur auf 3 Prozent Ausreißer statt 15.
- Hinweis auf den Link in der Bio gehört ans Ende: Beschreibungen damit hatten seltener Ausreißer (10 statt 15 Prozent) und Median 0,89.
- Nie zum Kommentieren eines Schlüsselworts auffordern (Vorgabe Alexander). Verkauf nur über die Bio.

## Ton
- Geräusche setzen Betonungen: Einschlag oder Knall auf Sekunde 0, Spannung bis zur Wendung, Plopp bei Zahlen. Im Reel mit sfx(t, zeit, 'knall' | 'einschlag' | 'spannung' | 'glocke' | 'muenze' | 'wusch'). Schnitte und Einblendungen vertont sfx.py von selbst. Höchstens 6 starke Geräusche pro Reel.
- Musik kommt aus dem Instagram Katalog leise dazu (config/sound_pool.json), Feld "stimmung" im Skript: spannend, neugierig, witzig oder warm.

## Bio (Muster der großen Konten)
Zeile 1 Versprechen, Zeile 2 Takt oder Beweis, Zeile 3 Pfeil auf den Link. Unter 150 Zeichen.

## Themenliste je Konto (Richtung, kein Skript)
- claudeweg: Alltagsgefahr und falscher Filmglaube (Muster Aufzug, Flugzeugtür, Treibsand).
- theaifreeway: kuriose Technik, die schiefging, mit einer handelnden Person (Muster Motte, Schachroboter). Reine Erfinder Geschichte meiden.
- mindsetfabrik: Experimente mit Menschen und Wendung (Muster Marshmallow). Tipps nur als Experiment erzählen.
- dasgeldkraftwerk: Du wirst gerade ausgetrickst, konkrete Szene im Laden (Muster gratis, hungrig einkaufen).
- geldwissenkompakt: Was passiert mit deinem Geld, wenn (Verlust, Fund, Fehler). Reine Rechenregeln meiden.
- psychofakten: Was andere gerade über dich denken, was dein Kopf dir vormacht (Muster Glücksrad, Fleck).
Kalender als Nächstes: Silvester und Neujahr (bis 1.1.), gute Vorsätze und Fitness (1. bis 10.1.), Kälte, Glatteis, Erkältung (Januar), Valentinstag (ab 5.2.), Karneval (ab Anfang Februar).
