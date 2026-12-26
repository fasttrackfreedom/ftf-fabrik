# HTML Stil Videos (Kanäle mit "stil": "html")

Jeder dieser Kanäle hat in youtube/kanaele.json ein Feld "skill" (zum Beispiel "whiteboard-animation").
Lade zuerst diesen Skill mit dem Skill Werkzeug (anthropic-skills:<skill>) und baue die Bilder mit seinen Techniken.
Zusätzlich anthropic-skills:youtube laden und youtube/YOUTUBE_REGELN.md lesen. Unsere Regeln hier gehen immer vor.

## Ein Video = zwei Dateien in youtube/<slug>/vNN/
1. script.json (Text, wird mit Stimme A gesprochen)
2. index.html (Bilder, wird Bild für Bild gerendert)
Der Push startet den Workflow "YouTube HTML Stil produzieren": Stimme, Rendern in 18 parallelen Jobs, Schluss Hinweis, Thumbnail, Warteschlange.

## script.json
```json
{"title":"…","hook":"1 bis 2 Sätze für die Beschreibung","thumb":{"lines":["ZEILE EINS","ZEILE ZWEI"],"badge":"?","time":12.5},
 "sources":["Quelle mit Link"],"hashtags":"#…",
 "parts":[{"title":"Kapitel Titel","short":true,"short_title":"4 bis 6 Wörter","lines":["Satz eins.","Satz zwei."]}]}
```
- 15 bis 18 Teile, zusammen mindestens 1650 Wörter (sonst unter 10 Minuten, der Workflow bricht ab).
- Jeder Teil funktioniert allein als Short: Hook im ersten Satz, offene Frage, Auflösung am Ende des Teils.
- Genau 6 Teile mit "short": true und "short_title". Die besten Teile, 20 bis 50 Sekunden gesprochen.
- Ein Satz pro Eintrag in "lines", höchstens 20 Wörter. Zahlen als Wörter. Keine Gedankenstriche, Klammern oder Anführungszeichen.
- Sprache wie "sprache" im Kanal (de oder en). Fakten im Netz prüfen und in "sources" belegen. Keine echten Personen als Figuren, keine fremden Figuren, Marken oder Logos.
- Den KI Hinweis am Ende NICHT schreiben: Schluss und Hinweis hängt der Workflow selbst an.

## index.html (Vertrag)
```html
<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../../html/lib/base.css"></head><body><canvas id="c"></canvas>
<script src="../../html/lib/kit.js"></script><script>
const c=document.getElementById('c'),g=c.getContext('2d');
window.setup=async(T,o)=>{K.T=T;c.width=o.width;c.height=o.height; /* Bilder vorbereiten */};
window.seek=t=>{ const P=K.part(t), L=K.line(t); /* Zeitpunkt t zeichnen */ K.caption(g,t); };
</script></body></html>
```
- T enthält parts[i].start/end und parts[i].lines[j].start/end/text (Sekunden). K.part(t) und K.line(t) liefern den aktuellen Teil und Satz.
- seek(t) muss eine reine Funktion von t sein: kein Math.random (K.rng(seed) nutzen), kein Date, kein requestAnimationFrame, keine CSS Animationen, keine Netzwerk Zugriffe, keine CDN Links.
- Dieselbe Seite wird für das lange Video in 1920x1080 und für die Shorts in 1080x1920 gerendert. Layout immer über c.width und c.height berechnen (K.portrait()).
- Pro Satz mindestens ein sichtbarer Wechsel, spätestens alle 3 Sekunden Bewegung. Jeder Teil hat eigene Motive.
- Untertitel mit K.caption(g,t) immer zeigen (Wort für Wort Hervorhebung), außer der Skill verlangt eigene Texteinblendungen.
- Schriften: "Archivo Black", "DM Sans", "Comic Relief" (aus lib/fonts). 3D: `import * as THREE from '../../html/lib/three.module.js'` in einem script type="module", Renderer mit preserveDrawingBuffer:true und setPixelRatio(1), wenig Polygone.
- Ein Bild muss in unter 60 ms gezeichnet sein, sonst dauert das Rendern zu lange.
- Kein Nachbau bekannter Kanäle (Look, Figuren, Intros, Logos), auch wenn ein Skill Stile nach Kanälen benennt. Eigene Farben aus "palette" des Kanals.

## Pflicht Prüfung vor dem Commit
```
cd youtube/html && npm i --silent && cd ../..
python3 youtube/html/preview.py . <slug> vNN
```
Ausgabe: geschätzte Länge, Fehler in der Seite und Kontaktbögen /tmp/preview/<slug>_vNN/sheet_long_*.jpg und sheet_short_*.jpg.
Alle Bögen mit dem Read Werkzeug ansehen: nichts abgeschnitten, Text lesbar, kein leeres Bild, Shorts im Hochformat sauber. Fehler beheben und neu prüfen.
