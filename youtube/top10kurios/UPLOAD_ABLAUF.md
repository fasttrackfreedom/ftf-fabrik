# Upload Ablauf Top 10 Kurios (YouTube Studio, eingebauter Browser)

1. Studio öffnen: https://studio.youtube.com/channel/UCHZ2sOWW_i9nH7xCwvhjrAQ/videos/short?authuser=support@fasttrackfreedom.de
   (immer mit authuser, sonst landet man im Impera Konto. Nicht neu laden ohne authuser)
2. Inhalt von tools/studio_helpers.js per javascript_tool in die Seite einfügen (eval ist durch Trusted Types blockiert, also den Code direkt einfügen). Die letzte Zeile 'helpers loaded' muss zurückkommen.
3. Dateien liegen temporär unter https://claudeweg.vercel.app/yt/<vNN>/ (long.part00.., short1..6.mp4, meta.json mit title, description, shorts, parts). Quelle im Repo: site/yt/<vNN>/
4. Aufruf: runSet('v04',2026,12,21,'11:00',['11:20','11:30','11:40','11:50','12:00','12:10']) ohne await starten, dann alle 40 Sekunden JSON.stringify(JOB) abfragen, bis done true ist. Ein Lauf dauert länger als das Zeitlimit des Tools.
   Parameter: doLong=false und start=Index um nur Shorts ab Index hochzuladen.
5. Jeder Eintrag in JOB.log muss "ok" sein. Bei "DISABLED" oder "bad" stoppt der Lauf. Dann Screenshot ansehen. "Tägliches Upload Limit erreicht" heißt: ohne Identitätsbestätigung ca. 10 Uploads pro 24 Stunden.
6. Danach in der Shorts und Videos Liste prüfen, dass alles "Geplant" ist, und site/yt/<vNN> im Repo wieder löschen.

Zeiten: lange Videos 11:00 und 18:00 (Europe/Madrid), Shorts ab 20 Minuten danach im 10 Minuten Takt.
