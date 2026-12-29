# Upload Ablauf Top 10 Kurios (YouTube Studio, eingebauter Browser)
Konto: Hat ein Kanal in youtube/kanaele.json das Feld "konto", überall statt authuser=support@fasttrackfreedom.de genau dieses Konto nehmen (zum Beispiel Megabuilt 3D: authuser=office@rwxconsultingllc.com). Nie anmelden, nie Passwörter eingeben.

1. Studio öffnen: https://studio.youtube.com/channel/UCHZ2sOWW_i9nH7xCwvhjrAQ/videos/short?authuser=support@fasttrackfreedom.de
   (immer mit authuser, sonst landet man im Impera Konto. Nicht neu laden ohne authuser)
2. Inhalt von tools/studio_helpers.js per javascript_tool in die Seite einfügen (eval ist durch Trusted Types blockiert, also den Code direkt einfügen). Die letzte Zeile 'helpers loaded' muss zurückkommen.
3. Dateien liegen temporär unter https://claudeweg.vercel.app/yt/<vNN>/ (long.part00.., short1..6.mp4, meta.json mit title, description, shorts, parts). Quelle im Repo: site/yt/<vNN>/
4. Aufruf: runSet('v04',2026,12,21,'11:00',['11:20','11:30','11:40','11:50','12:00','12:10']) ohne await starten, dann alle 40 Sekunden JSON.stringify(JOB) abfragen, bis done true ist. Ein Lauf dauert länger als das Zeitlimit des Tools.
   Parameter: doLong=false und start=Index um nur Shorts ab Index hochzuladen.
5. Jeder Eintrag in JOB.log muss "ok" sein. Bei "DISABLED" oder "bad" stoppt der Lauf. Dann Screenshot ansehen. "Tägliches Upload Limit erreicht" heißt: ohne Identitätsbestätigung ca. 10 Uploads pro 24 Stunden.
6. Danach in der Shorts und Videos Liste prüfen, dass alles "Geplant" ist, und site/yt/<vNN> im Repo wieder löschen.

Zeiten: lange Videos 11:00 und 18:00 (Europe/Madrid), Shorts im 20 Minuten Takt danach (seit 30.12.2026, Wunsch Alexander, alle Kanäle).
Uhrzeit eintippen (Pflicht bei Zeiten, die keine Viertelstunde sind): Das Auswahlmenü bietet nur Viertelstunden, und Text per Script setzen nimmt Studio nicht an. So geht es pro Video: Upload und Datum per Script erledigen (bis das Zeitfeld fokussiert und markiert ist: inp.click(); inp.focus(); inp.select()), dann mit dem computer Werkzeug die Zeit tippen (type "20:25"), danach key Return, dann per Script prüfen, dass das Feld die Zeit zeigt und #done-button nicht disabled ist, und finishSched() ausführen. runSet geht nur noch, wenn alle Zeiten Viertelstunden sind.
Lange Videos mit mehr als 3 Teilen: Teile nach meta.parts holen (long.part00 bis long.partNN), nicht fest drei.

## Warteschlange (QUEUE.json)
Jeder Eintrag ist ein Video mit Datum, Uhrzeit des langen Videos und 6 Shorts Zeiten. done_long und done_shorts zeigen, was schon eingeplant ist.
Pro Lauf: Einträge der Reihe nach abarbeiten mit runSet(v, Jahr, Monat, Tag, long, shorts, !done_long, done_shorts).
Nach jedem Lauf done_long und done_shorts anhand von JOB.log aktualisieren und QUEUE.json committen.
Liegt eine geplante Zeit weniger als 30 Minuten in der Zukunft oder in der Vergangenheit, den Eintrag um so viele Tage verschieben, bis sie in der Zukunft liegt (Reihenfolge bleibt gleich, nachfolgende Einträge ebenfalls entsprechend verschieben, nie zwei lange Videos zur gleichen Zeit).
Wenn das Upload Limit erreicht ist: aufhören, Stand committen, beim nächsten Lauf weitermachen.
Fertig eingeplante Ordner site/yt/<vNN> erst löschen, wenn das Video und alle 6 Shorts eingeplant sind.

## Thumbnails (seit 2026-12-20, Telefonnummer bestätigt)
Thumbnails liegen unter https://claudeweg.vercel.app/yt/thumbs/<vNN>.jpg (Generator tools/thumb.py).
Nach dem Einplanen eines langen Videos die Video ID aus dem Link in JOB.log nehmen, https://studio.youtube.com/video/<ID>/edit?authuser=support@fasttrackfreedom.de öffnen, Helfer erneut einfügen und upThumb('<vNN>') ausführen. Ergebnis muss "Änderungen gespeichert" sein. Shorts bekommen kein eigenes Thumbnail.
Nachholen (Pflicht bei jedem Lauf, alle Kanäle): Für jeden Eintrag mit done_long true, einer id und done_thumb false das Thumbnail erneut mit upThumb setzen, solange die Thumbnail Datei noch unter site/yt existiert. Klappt es nicht, weil der Kanal noch nicht per Telefon bestätigt ist, done_thumb false lassen und in der Zusammenfassung an Alexander nennen, welcher Kanal die Bestätigung braucht. Ordner site/yt/<v> und das Thumbnail erst löschen, wenn done_thumb true ist.
Seit der Bestätigung sollten mehr als 10 Uploads pro Tag möglich sein.

## Shorts mit dem langen Video verknüpfen (Pflicht, seit 2026-12-21)
Nach dem Einplanen eines Videos samt Shorts: Shorts Liste öffnen (https://studio.youtube.com/channel/UCHZ2sOWW_i9nH7xCwvhjrAQ/videos/short?authuser=support@fasttrackfreedom.de), Helfer einfügen, linkAll('<Anfang des Titels des langen Videos>') ohne await starten, LINKJOB pollen bis done. Jeder Eintrag muss ok oder gesetzt sein. Das lange Video muss dafür schon hochgeladen sein (auch geplant geht).
Nie zwei Abläufe gleichzeitig im selben Browser laufen lassen. Vor dem Start prüfen, ob in der Videos Liste das Video schon existiert (Titel), dann nicht erneut hochladen, sondern QUEUE.json nachziehen.

## Mehrere Kanäle (seit 2026-12-21)
Alle Kanäle stehen in youtube/kanaele.json (slug, name, channel_id, slots, shorts_per_video). Jeder Kanal hat seine eigene Warteschlange youtube/<slug>/QUEUE.json. Top 10 Kurios nutzt weiter youtube/top10kurios/QUEUE.json.
Pro Kanal: Studio öffnen (https://studio.youtube.com/?authuser=support@fasttrackfreedom.de), Helfer einfügen, switchChannel('<name>') ausführen, warten bis die URL die channel_id enthält, Helfer erneut einfügen, dann Warteschlange wie oben abarbeiten. Bei neuen Kanälen ist v in der Warteschlange schon "slug/vNN", runSet und upThumb nehmen das direkt.
Reihenfolge: Top 10 Kurios zuerst, dann die übrigen Kanäle in der Reihenfolge von kanaele.json.


## Kanäle nur mit Shorts (stil "sim", z. B. Circle)
Die Warteschlange youtube/<slug>/QUEUE.json hat pro Tag einen Eintrag mit nur_shorts true, v = <slug>/dJJJJ-MM-TT, long null und 12 Shorts Zeiten.
Aufruf: runSet('<slug>/dJJJJ-MM-TT', Jahr, Monat, Tag, null, shorts, false, done_shorts). Kein Thumbnail, kein Verknüpfen. Titel und Beschreibungen sind auf Englisch und stehen in meta.json.
