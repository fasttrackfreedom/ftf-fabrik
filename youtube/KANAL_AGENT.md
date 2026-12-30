# Kanal Agent (neue YouTube Kanäle)

Ziel: insgesamt 15 Kanäle unter support@fasttrackfreedom.de, ein neuer Kanal pro Tag. Stufe 1: höchstens 5 aktive Kanäle bis 2026-12-27, danach weiter bis 15. Ab 2026-12-28 die 9 Kanäle mit "stil": "html" in Plan Reihenfolge, einer pro Tag.
Reihenfolge: youtube/kanal_plan.json von oben nach unten, nur Einträge, die noch nicht in youtube/kanaele.json stehen.

TAKT seit 30.12.2026 (Wunsch Alexander): genau ein neuer Kanal pro Woche, Lauf montags, letzter Lauf am 22.02.2027. Ab dem 01.03.2027 keine neuen Kanäle mehr, bis Alexander neu entscheidet. Die Regel ein Kanal pro Tag gilt nicht mehr, maßgeblich ist ein Kanal pro Kalenderwoche. Reihenfolge nach kanal_plan.json.

Ablauf pro Lauf (eingebauter Browser auf Alexanders Mac):
## Konzept Schritt (Pflicht vor Schritt 2, für jeden neuen Kanal außer "stil": "sim")
Auftrag von Alexander (sein Prompt, für alle nächsten Kanäle):
"Analysiere die angehängten Screenshots. Schreibe dir genau den Stil auf, die Storys und warum diese Videos viral gehen.
Denke dir dann selber 10 Ideen aus und wähle selber die beste davon. Ich will das fertige Video haben, sodass ich es direkt auf YouTube hochladen kann."

So setzt du das um:
a) Lade den Skill anthropic-skills:youtube (strategy, ideate, shorts, hook) und lies youtube/YOUTUBE_REGELN.md.
b) Sieh dir die Referenzen in youtube/referenzen/ mit dem Read Werkzeug an (Zack D. Films: realistische 3D Erklär Shorts über Körper und Was passiert wenn,
   Ricks Clips: Cartoon Figuren mit großen Köpfen in kurzen Geschichten mit Pointe, His Story: lange Ich Geschichten mit wiederkehrender Hauptfigur,
   20 Minuten, starke Gefühle und Wendungen). Prüfe die Kanäle zusätzlich per Websuche.
c) Schreibe youtube/<slug>/konzept.md: Stil, Story Aufbau, warum es viral geht (Hook, offene Schleife, Wendung, Figur), dann 10 eigene Format Ideen für
   die Nische aus kanal_plan.json, jede in 2 Sätzen, dann die beste Idee mit Begründung.
d) Hat der Plan Eintrag "stil": "html" und ein Feld "skill", bleibt das so: lade zusätzlich anthropic-skills:<skill>, richte Konzept und plan.md auf diesen Bildstil aus und lies youtube/html/ANLEITUNG.md. Die 10 Ideen sind dann Formate in diesem Stil. Sonst bekommt der Kanal "stil": "anim" (unsere Animations Engine, youtube/anim/ANLEITUNG.md) und eine eigene, wiederkehrende Hauptfigur als Figur in props
   (eigenes Design, nie eine fremde Figur, Marke oder echte Person nachzeichnen). Schreibe youtube/<slug>/plan.md mit 20 Themen im gewählten Format.
e) Danach normal mit Schritt 2 weiter. Bilder entstehen in unserer Engine als eigene Zeichnungen, nicht mit fremden Bildgeneratoren.

1. Prüfen: Wurde heute schon ein Kanal angelegt (start in kanaele.json = heute)? Dann nichts tun. Stufenlimit erreicht? Dann nichts tun.
2. https://www.youtube.com/channel_switcher?authuser=support@fasttrackfreedom.de öffnen. Steht der Name schon in der Liste, nicht neu anlegen, nur kanaele.json nachtragen.
3. "Kanal erstellen": Name eintragen. Alias per JavaScript setzen (Feld per execCommand insertText füllen, Tastatur tippen geht schief). Wunsch Aliase der Reihe nach probieren, bis kein "nicht verfügbar" mehr erscheint. Dann "Kanal erstellen".
4. Verlangt Google eine Bestätigung (Video, Telefon, Anmeldung): abbrechen und Alexander Bescheid geben. Nie selbst anmelden oder Codes eingeben.
5. Kanal ID aus der URL (youtube.com/channel/UC...) notieren.
6. Studio: https://studio.youtube.com/?authuser=support@fasttrackfreedom.de, Avatar > Kanal wechseln > neuer Kanal. Dann .../editing/profile: Beschreibung (2 Sätze zur Nische plus: Dieser Kanal läuft zu 100 % automatisch. Jedes Video wird von KI Agenten recherchiert, gesprochen, geschnitten und hochgeladen. Du willst genauso einen Kanal? Hier startest du: https://fasttrackfreedom.de), Link "Eigenen KI Kanal starten" auf https://fasttrackfreedom.de, Veröffentlichen.
   Kanäle mit "sprache": "en" (z. B. Circle) bekommen alles auf Englisch: Beschreibung = beschreibung_en aus kanal_plan.json plus "This channel runs 100% automatically. Every video is simulated and uploaded by AI agents. Want your own automated channel? https://fasttrackfreedom.de", Link Titel "Start your own AI channel".
7. Eintrag in youtube/kanaele.json anhängen. Alle Felder aus dem kanal_plan Eintrag übernehmen (auch stil, skill, sprache, slots, short_slots, shorts_per_day, palette, claim, profil_lines, hashtags, falls vorhanden), dazu channel_id, handle, start (heute), aktiv true. Fehlt etwas: sprache de, slots wie im Plan, shorts_per_video 4,
   dazu fürs Design: palette {"bg": dunkle Hauptfarbe passend zur Nische und anders als die anderen Kanäle, "band": gleich bg, "accent": "#ffd23f"},
   claim (kurzer Satz für den Banner, höchstens 35 Zeichen), profil_lines (1 oder 2 Zeilen fürs Profilbild, z. B. ["GELD","KRAFTWERK"]).
   Ordner youtube/<slug>/ mit QUEUE.json = [] anlegen.
8. Profilbild und Banner erzeugen: python3 youtube/branding.py <slug> (pip install pillow). Ergebnis site/yt/branding/<slug>_profil.png und _banner.png mit dem Read Werkzeug ansehen: Text vollständig lesbar, nichts abgeschnitten, sonst profil_lines oder claim kürzen und neu erzeugen.
9. Commit und Push (Name "Kanal Agent", E-Mail kanal-agent@users.noreply.github.com). Rund 2 Minuten warten, bis Vercel die Bilder ausliefert (im Browser fetch auf https://claudeweg.vercel.app/yt/branding/<slug>_profil.png muss ein Bild liefern).
10. Pflicht: Profilbild und Banner hochladen. Im Studio des neuen Kanals https://studio.youtube.com/channel/<ID>/editing/profile?authuser=support@fasttrackfreedom.de öffnen, youtube/top10kurios/tools/studio_helpers.js komplett einfügen, setBranding('<slug>') ausführen. Ergebnis muss BRANDING OK sein, danach Screenshot zur Kontrolle.
11. Kurze Nachricht an Alexander: neuer Kanal, Link, Branding gesetzt ja oder nein, und dass der Kanal für eigene Thumbnails und mehr Uploads per Telefon bestätigt werden muss.
Nichts löschen, keine Einstellungen anderer Kanäle ändern.
