# Kanal Agent (neue YouTube Kanäle)

Ziel: insgesamt 15 Kanäle unter support@fasttrackfreedom.de, ein neuer Kanal pro Tag. Stufe 1: höchstens 5 aktive Kanäle bis 2026-12-27, danach weiter bis 15.
Reihenfolge: youtube/kanal_plan.json von oben nach unten, nur Einträge, die noch nicht in youtube/kanaele.json stehen.

Ablauf pro Lauf (eingebauter Browser auf Alexanders Mac):
1. Prüfen: Wurde heute schon ein Kanal angelegt (start in kanaele.json = heute)? Dann nichts tun. Stufenlimit erreicht? Dann nichts tun.
2. https://www.youtube.com/channel_switcher?authuser=support@fasttrackfreedom.de öffnen. Steht der Name schon in der Liste, nicht neu anlegen, nur kanaele.json nachtragen.
3. "Kanal erstellen": Name eintragen. Alias per JavaScript setzen (Feld per execCommand insertText füllen, Tastatur tippen geht schief). Wunsch Aliase der Reihe nach probieren, bis kein "nicht verfügbar" mehr erscheint. Dann "Kanal erstellen".
4. Verlangt Google eine Bestätigung (Video, Telefon, Anmeldung): abbrechen und Alexander Bescheid geben. Nie selbst anmelden oder Codes eingeben.
5. Kanal ID aus der URL (youtube.com/channel/UC...) notieren.
6. Studio: https://studio.youtube.com/?authuser=support@fasttrackfreedom.de, Avatar > Kanal wechseln > neuer Kanal. Dann .../editing/profile: Beschreibung (2 Sätze zur Nische plus: Dieser Kanal läuft zu 100 % automatisch. Jedes Video wird von KI Agenten recherchiert, gesprochen, geschnitten und hochgeladen. Du willst genauso einen Kanal? Hier startest du: https://fasttrackfreedom.de), Link "Eigenen KI Kanal starten" auf https://fasttrackfreedom.de, Veröffentlichen.
7. Eintrag in youtube/kanaele.json anhängen: slug, name, brand, channel_id, handle, sprache de, nische, slots, shorts_per_video 4, hashtags, start (heute), aktiv true. Ordner youtube/<slug>/ mit QUEUE.json = [] anlegen.
8. Commit und Push (Name "Kanal Agent", E-Mail kanal-agent@users.noreply.github.com). Der Skript Agent schreibt abends den Themenplan und die ersten Skripte.
9. Kurze Nachricht an Alexander: neuer Kanal, Link, und dass Profilbild und Banner von ihm hochgeladen werden müssen (Bilder liegen dann unter assets/youtube/<slug>/, falls erzeugt).
Nichts löschen, keine Einstellungen anderer Kanäle ändern.
