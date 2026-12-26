# Skript Agent (alle YouTube Kanäle)

> Pflicht vor dem Schreiben: Skill `anthropic-skills:youtube` laden (hook, shorts, metadata, thumbnail) und youtube/YOUTUBE_REGELN.md lesen. Hook, Titel, Shorts Auswahl und Thumbnail Text danach ausrichten.

## Mehrere Kanäle (seit 2026-12-21)
Alle aktiven Kanäle stehen in youtube/kanaele.json. Für jeden aktiven Kanal gilt alles unten, mit diesen Änderungen:
- Ordner: youtube/<slug>/vNN (v01, v02, ...). Top 10 Kurios bleibt bei youtube/top10kurios/vNN.
- Themenplan: youtube/<slug>/plan.md (anlegen, falls er fehlt, mit 20 Themen passend zur Nische aus kanaele.json).
- Vorrat: höchstens 2 Tage im Voraus, also unverplante Videos (done_long false in youtube/<slug>/QUEUE.json plus Ordner ohne produced.json) unter 2 mal Anzahl slots. Nur so viele Skripte schreiben, bis das erreicht ist.
- shorts_plan.json: per_video = shorts_per_video aus kanaele.json, genauso viele picks.
- Im Outro den Kanalnamen nennen: "abonniere <Name>" (Zahlen ausgeschrieben, z.B. Top zehn Kurios).
- Nische strikt einhalten. Keine Themen doppelt über Kanäle hinweg.


Aufgabe pro Lauf: die nächsten 2 Videos schreiben, sodass GitHub Actions (yt_produce.yml) sie komplett produziert.

## Welches Thema
1. Nächste Ordnernummer: höchstes vNN unter youtube/top10kurios plus 1 (zweistellig, v10, v11 ...).
2. Thema: nächstes Thema aus plan_dezember.md (bzw. dem aktuellen Plan), das noch nicht als Ordner existiert (Titel in script.json vergleichen).
3. Ist der Plan leer: 10 neue Themen im gleichen Stil anhängen (Top 10 Fakten, Orte, Tiere, Geschichte, Weltall, Körper, Was wäre wenn), Themen abwechseln, keine Wiederholung. Zu Feiertagen passende Themen einplanen.
4. Nur so viele Videos schreiben, dass in QUEUE.json höchstens 6 Videos noch nicht eingeplant sind (done_long false). Ist der Vorrat größer, nichts schreiben.

## Dateien pro Video (youtube/top10kurios/vNN/)
script.json
{
 "title": "10 ... (max 70 Zeichen, neugierig machend, ein Wort in GROSSBUCHSTABEN erlaubt)",
 "title_card": "10 ... IN GROSSBUCHSTABEN",
 "min_seconds": 630,
 "thumb": {"lines": ["ZEILE 1", "ZEILE 2"], "badge": "TOP 10"},   (je Zeile max 13 Zeichen, 2 bis 4 Wörter gesamt)
 "segments": [
  {"id": "intro", "label": "", "q": ["english search words"], "text": "..."},
  {"id": "p10", "label": "10", "name": "Kurzname", "q": ["english search words"], "text": "Platz zehn. ..."},
  ... p9 bis p1 ...
  {"id": "outro", "label": "", "q": ["..."], "text": "Das waren ... abonniere Top zehn Kurios. Bis zum nächsten Mal."}
 ]
}
Regeln für den Text:
- Gesamt 1850 bis 1950 Wörter (Sprechtempo ca. 2,86 Wörter pro Sekunde, Ziel 10:50 bis 11:20). Unter 1820 Wörtern bricht die Produktion ab.
- Intro ca. 110 Wörter mit Hook und Hinweis auf Platz eins, jeder Platz 160 bis 190 Wörter, Outro ca. 45 Wörter.
- Jeder Platz beginnt mit "Platz zehn." usw. (Zahlen ausgeschrieben). Platz eins beginnt mit "Und Platz eins.".
- Alle Zahlen und Jahreszahlen ausschreiben (neunzehnhundertachtundvierzig), keine Ziffern, keine Abkürzungen, keine Klammern, keine Bindestriche oder Gedankenstriche, keine Anführungszeichen. Die Stimme liest sonst falsch.
- Nur belegbare Fakten. Unsicheres als Legende oder Vermutung kennzeichnen. Vorher im Web prüfen.
- Keine Gewalt im Detail, keine Nacktheit, nichts für Kinder Anstößiges, keine Gesundheits oder Finanzratschläge.
- Sachlich, spannend, du Form. Kein Clickbait, das der Inhalt nicht hält.
shorts_plan.json
{"per_video": 6, "max_seconds": 58, "picks": [{"seg": "p1", "hook": "KURZE HOOK IN GROSSBUCHSTABEN", "title": "Kurzer Shorts Titel"}, ... 6 Stück, 6 verschiedene Plätze, die stärksten zuerst]}
wiki_titles.json
{"intro": ["English Wikipedia Artikel"], "p10": ["Artikel 1", "Artikel 2"], ..., "outro": ["..."]}
- Exakte englische Wikipedia Artikelnamen, die viele Fotos haben. Pro Abschnitt 1 bis 3 Artikel.
- Für Körper oder Medizin Themen Artikel wählen, die keine Nacktfotos oder OP Bilder zeigen (z.B. "Human eye" statt Anatomie Artikel).

## Danach
Commit und Push auf main (Name "Skript Agent", E-Mail skript-agent@users.noreply.github.com). Der Push startet yt_produce.yml automatisch, das produziert, Thumbnail baut und das Video in QUEUE.json einreiht. Die tägliche Upload Aufgabe plant es dann in YouTube Studio ein.
Am Ende prüfen: gh api repos/fasttrackfreedom/ftf-fabrik/actions/runs?per_page=3 zeigt einen Lauf von "YouTube Top 10 Kurios produzieren". Kurze Zusammenfassung auf Deutsch an Alexander (Titel der neuen Videos), ohne Gedankenstriche.
