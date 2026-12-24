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
   Kanäle mit "sprache": "en" (z. B. Circle) bekommen alles auf Englisch: Beschreibung = beschreibung_en aus kanal_plan.json plus "This channel runs 100% automatically. Every video is simulated and uploaded by AI agents. Want your own automated channel? https://fasttrackfreedom.de", Link Titel "Start your own AI channel".
7. Eintrag in youtube/kanaele.json anhängen. Alle Felder aus dem kanal_plan Eintrag übernehmen (auch stil, sprache, slots, short_slots, shorts_per_day, palette, claim, profil_lines, hashtags, falls vorhanden), dazu channel_id, handle, start (heute), aktiv true. Fehlt etwas: sprache de, slots wie im Plan, shorts_per_video 4,
   dazu fürs Design: palette {"bg": dunkle Hauptfarbe passend zur Nische und anders als die anderen Kanäle, "band": gleich bg, "accent": "#ffd23f"},
   claim (kurzer Satz für den Banner, höchstens 35 Zeichen), profil_lines (1 oder 2 Zeilen fürs Profilbild, z. B. ["GELD","KRAFTWERK"]).
   Ordner youtube/<slug>/ mit QUEUE.json = [] anlegen.
8. Profilbild und Banner erzeugen: python3 youtube/branding.py <slug> (pip install pillow). Ergebnis site/yt/branding/<slug>_profil.png und _banner.png mit dem Read Werkzeug ansehen: Text vollständig lesbar, nichts abgeschnitten, sonst profil_lines oder claim kürzen und neu erzeugen.
9. Commit und Push (Name "Kanal Agent", E-Mail kanal-agent@users.noreply.github.com). Rund 2 Minuten warten, bis Vercel die Bilder ausliefert (im Browser fetch auf https://claudeweg.vercel.app/yt/branding/<slug>_profil.png muss ein Bild liefern).
10. Pflicht: Profilbild und Banner hochladen. Im Studio des neuen Kanals https://studio.youtube.com/channel/<ID>/editing/profile?authuser=support@fasttrackfreedom.de öffnen, youtube/top10kurios/tools/studio_helpers.js komplett einfügen, setBranding('<slug>') ausführen. Ergebnis muss BRANDING OK sein, danach Screenshot zur Kontrolle.
11. Kurze Nachricht an Alexander: neuer Kanal, Link, Branding gesetzt ja oder nein, und dass der Kanal für eigene Thumbnails und mehr Uploads per Telefon bestätigt werden muss.
Nichts löschen, keine Einstellungen anderer Kanäle ändern.
