import pathlib, shutil
root = pathlib.Path("/home/claude/ftf-fabrik/site")
if root.exists(): shutil.rmtree(root)
DL = "download-fec12955"
PAY = open("/home/claude/ftf/paylink_de.txt").read().strip() if pathlib.Path("/home/claude/ftf/paylink_de.txt").exists() else "#"

CSS = """
*{box-sizing:border-box}body{margin:0;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Arial,sans-serif;background:#0d0d18;color:#ecebf5;line-height:1.6}
a{color:#b9a8ff}.wrap{max-width:760px;margin:0 auto;padding:28px 20px}
header{display:flex;justify-content:space-between;align-items:center;padding:18px 20px;max-width:960px;margin:0 auto}
.logo{font-weight:800;letter-spacing:.5px;color:#fff;text-decoration:none}.logo span{color:#8f74ff}
.hero{padding:56px 20px 30px;text-align:center;max-width:820px;margin:0 auto}
.kicker{color:#b9a8ff;font-size:13px;letter-spacing:2px;text-transform:uppercase}
h1{font-size:clamp(30px,5vw,48px);line-height:1.1;margin:12px 0 16px}
h2{font-size:26px;margin:44px 0 12px}
.lead{font-size:19px;color:#c9c6e0}
.btn{display:inline-block;background:#6c4cff;color:#fff;padding:15px 28px;border-radius:12px;font-weight:700;text-decoration:none;font-size:17px;margin-top:18px}
.btn:hover{background:#7d61ff}.btn.ghost{background:transparent;border:1px solid #6c4cff}
.card{background:#15152a;border:1px solid #26264a;border-radius:16px;padding:22px 24px;margin:16px 0}
ul.check{list-style:none;padding:0}ul.check li{padding:6px 0 6px 30px;position:relative}
ul.check li:before{content:"✓";position:absolute;left:0;color:#8f74ff;font-weight:800}
ul.no li:before{content:"✕";color:#ff7a7a}
.price{font-size:44px;font-weight:800}.small{font-size:13px;color:#9a97b8}
footer{border-top:1px solid #22223f;margin-top:60px;padding:24px 20px;text-align:center;font-size:13px;color:#8a87a8}
footer a{color:#8a87a8;margin:0 8px}
details{background:#15152a;border:1px solid #26264a;border-radius:12px;padding:14px 18px;margin:10px 0}summary{cursor:pointer;font-weight:600}
.legal h1{font-size:30px}.legal h2{font-size:20px;margin-top:28px}
"""

def page(title, body, desc="", lang="de"):
    L = lang
    brand = 'Claude<span>weg</span>' if lang=="de" else 'The AI <span>Freeway</span>'
    home = "/" if lang=="de" else "/en/"
    free = ("/gratis/","Gratis Prompt Paket") if lang=="de" else ("/en/free/","Free prompt pack")
    foot = ('<a href="/rechtliches/impressum.html">Impressum</a><a href="/rechtliches/datenschutz.html">Datenschutz</a><a href="/rechtliches/agb.html">AGB und Widerruf</a>') if lang=="de" else ('<a href="/en/legal/notice.html">Legal notice</a><a href="/en/legal/privacy.html">Privacy</a><a href="/en/legal/terms.html">Terms and withdrawal</a>')
    return f"""<!DOCTYPE html><html lang="{L}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><style>{CSS}</style></head><body>
<header><a class="logo" href="{home}">{brand}</a><a href="{free[0]}" class="small">{free[1]}</a></header>
{body}
<footer>A.R FTF LTD · Cyprus<br>{foot}</footer>
</body></html>"""

def w(path, html):
    p = root / path; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(html, encoding="utf-8")

# Sales page
w("index.html", page("KI Autopilot Bauplan | Claudeweg", f"""
<section class="hero"><div class="kicker">KI Autopilot Bauplan</div>
<h1>Baue eine Themenseite, die für dich Content produziert und digitale Produkte verkauft</h1>
<p class="lead">Mit KI Agenten, ohne Kamera, ohne Programmierkenntnisse und ohne laufende Kosten zum Start.</p>
<a class="btn" href="{PAY}">Bauplan für 27 € holen</a><p class="small">Sofort als PDF · 22 Seiten · 15 Agenten Prompts</p></section>
<div class="wrap">
<h2>Kennst du das?</h2>
<p>Du weißt, dass mit KI und Social Media gerade Geld verdient wird. Du hast ChatGPT schon ausprobiert, vielleicht sogar ein paar Beiträge gepostet. Aber es fehlt das System: Was soll ich posten? Was soll ich verkaufen? Wie läuft das, ohne dass ich jeden Tag Stunden investiere?</p>
<p>Die meisten "Geld verdienen mit KI" E-Books liefern dir 300 Ideen. Du setzt keine davon um.</p>
<h2>Die Lösung: ein System statt Ideen</h2>
<p>Der KI Autopilot Bauplan ist die Bauanleitung für genau ein System: eine Themenseite auf Instagram, TikTok und YouTube, die von KI Agenten betrieben wird und ein eigenes digitales Produkt verkauft. Ich baue dieses System gerade selbst und öffentlich auf dieser Seite. Du kannst jeden Schritt mitverfolgen.</p>
<div class="card"><h3 style="margin-top:0">Das steckt drin</h3><ul class="check">
<li>Nische finden mit dem 3 Kreise Test und einem fertigen Analyse Prompt</li>
<li>Ein digitales Produkt in 48 Stunden bauen, inklusive Preisstrategie</li>
<li>Die Profil Formel: Name, Bio, Link und Story Highlights, die verkaufen</li>
<li>Das Content System: 4 Säulen, 5 Formate, 20 Hook Vorlagen</li>
<li>Die KI Fabrik: 6 Agenten Rollen mit Tagesablauf und Regeln</li>
<li>Kostenlose Werkzeuge und Planer für alle drei Plattformen</li>
<li>Automatisierung in 4 Stufen, von Wochenplanung bis volle Fabrik</li>
<li>Kommentar zu DM, Gratis Paket und Verkaufsseite in 7 Blöcken</li>
<li>Die 5 Zahlen, die zählen, und die 7 Tage Regel</li>
<li>30 Tage Startplan, Tag für Tag</li>
<li>15 Prompts für alle Agenten Rollen, zum Kopieren</li>
</ul></div>
<h2>Für wen ist das?</h2>
<div class="card"><ul class="check">
<li>Du willst ein Nebeneinkommen mit digitalen Produkten aufbauen</li>
<li>Du willst nicht vor die Kamera</li>
<li>Du bist bereit, einige Stunden in den Aufbau zu stecken</li></ul>
<ul class="check no"><li>Du suchst schnelles Geld ohne jede Arbeit</li><li>Du erwartest feste Einkommensgarantien</li></ul></div>
<h2>Ehrlich gesagt</h2>
<p>Es gibt keine Einkommensversprechen. Wie viel du verdienst, hängt von deiner Nische, deinem Angebot und deiner Ausdauer ab. Neue Seiten brauchen oft 4 bis 8 Wochen, bis die Reichweite kommt. Dafür bekommst du ein System, das du Schritt für Schritt umsetzen kannst.</p>
<div class="card" style="text-align:center"><div class="kicker">Einmalzahlung</div><div class="price">27 €</div>
<p class="small">Sofortiger Download als PDF · inkl. MwSt. sofern anfallend</p><a class="btn" href="{PAY}">Jetzt kaufen</a></div>
<h2>Häufige Fragen</h2>
<details><summary>Brauche ich Programmierkenntnisse?</summary><p>Nein. Der Bauplan zeigt einen Weg komplett ohne Code. Die volle Automatisierung ist optional.</p></details>
<details><summary>Kostet mich der Start etwas?</summary><p>Alle Werkzeuge im Bauplan haben kostenlose Stufen. Gebühren fallen erst an, wenn du selbst verkaufst.</p></details>
<details><summary>Wie bekomme ich den Bauplan?</summary><p>Direkt nach der Zahlung wirst du zur Download Seite weitergeleitet.</p></details>
<details><summary>Kann ich widerrufen?</summary><p>Da es sich um einen digitalen Inhalt handelt, der sofort bereitgestellt wird, erlischt das Widerrufsrecht mit Beginn des Downloads, wenn du dem beim Kauf ausdrücklich zustimmst. Details in den AGB.</p></details>
<p style="text-align:center"><a class="btn ghost" href="/gratis/">Erst mal das Gratis Paket</a></p>
</div>""", "Der KI Autopilot Bauplan: Themenseite mit KI Agenten aufbauen und digitale Produkte verkaufen."))

# Lead magnet
w("gratis/index.html", page("Gratis: 30 Tage Content in 1 Stunde | Claudeweg", f"""
<section class="hero"><div class="kicker">Kostenlos</div><h1>30 Tage Content in 1 Stunde</h1>
<p class="lead">30 KI Prompts, mit denen du einen ganzen Monat Reels, Karussells und Stories planst.</p>
<a class="btn" href="/gratis/30_Tage_Content_Gratis.pdf" download>PDF herunterladen</a>
<p class="small">Kostenlos, ohne Anmeldung</p></section>
<div class="wrap"><div class="card"><h3 style="margin-top:0">Du willst das ganze System dahinter?</h3>
<p>Im KI Autopilot Bauplan zeige ich dir Nische, Angebot, Profil, die sechs KI Agenten, kostenlose Automatisierung und einen 30 Tage Startplan.</p>
<a class="btn" href="/">Zum Bauplan (27 €)</a></div></div>""", "Gratis Prompt Paket für 30 Tage Content."))

# Download page
w(f"{DL}/index.html", page("Danke für deinen Kauf | Claudeweg", f"""
<section class="hero"><div class="kicker">Danke</div><h1>Dein KI Autopilot Bauplan</h1>
<p class="lead">Deine Zahlung ist eingegangen. Hier ist dein Download.</p>
<a class="btn" href="/{DL}/KI_Autopilot_Bauplan.pdf" download>Bauplan herunterladen</a>
<p class="small">Speichere die Datei direkt auf deinem Gerät. Fragen: support@fasttrackfreedom.de</p></section>
<div class="wrap"><div class="card"><b>Dein erster Schritt:</b> Lies Kapitel 1 und 2 und lass heute noch den Nischen Check Prompt laufen. Und hol dir das <a href="/gratis/">Gratis Prompt Paket</a> dazu, falls noch nicht geschehen.</div></div>""").replace("<head>","<head><meta name=\"robots\" content=\"noindex\">"))
shutil.copy("/home/claude/ftf/KI_Autopilot_Bauplan.pdf", root / DL / "KI_Autopilot_Bauplan.pdf")
shutil.copy("/home/claude/ftf/30_Tage_Content_Gratis.pdf", root / "gratis" / "30_Tage_Content_Gratis.pdf")

IMP = """<p><b>A.R FTF LTD</b><br>19, 1st Apriliou Street, Apt. 102<br>Chloraka, 8220 Paphos<br>Zypern</p>
<p>Vertreten durch den Direktor: Alexander Reiswich</p>
<p>E-Mail: support@fasttrackfreedom.de<br>Telefon: +357 94 311160</p>
<p>Handelsregister: Registrar of Companies, Zypern<br>Registernummer: HE 489359</p>
<p>Verantwortlich für den Inhalt: Alexander Reiswich, Anschrift wie oben.</p>
<p>Plattform der EU zur Online Streitbeilegung: https://ec.europa.eu/consumers/odr. Wir sind nicht verpflichtet und nicht bereit, an einem Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle teilzunehmen.</p>"""
w("rechtliches/impressum.html", page("Impressum", f"<div class='wrap legal'><h1>Impressum</h1>{IMP}</div>"))

w("rechtliches/datenschutz.html", page("Datenschutzerklärung", """<div class='wrap legal'><h1>Datenschutzerklärung</h1>
<h2>1. Verantwortlicher</h2><p>A.R FTF LTD, 19, 1st Apriliou Street, Apt. 102, Chloraka, 8220 Paphos, Zypern, E-Mail: support@fasttrackfreedom.de</p>
<h2>2. Hosting</h2><p>Diese Website wird bei Vercel Inc. gehostet. Beim Aufruf werden technisch notwendige Daten (IP Adresse, Zeitpunkt, aufgerufene Seite, Browserinformationen) in Server Logs verarbeitet, um die Seite auszuliefern und abzusichern (Art. 6 Abs. 1 lit. f DSGVO). Eine Übermittlung in die USA erfolgt auf Grundlage der Standardvertragsklauseln bzw. des EU US Data Privacy Framework.</p>
<h2>3. Keine Cookies, kein Tracking</h2><p>Diese Website setzt keine Cookies zu Analyse oder Werbezwecken und nutzt keine Tracking Dienste.</p>
<h2>4. Zahlungsabwicklung</h2><p>Zahlungen werden über Stripe Payments Europe Ltd., Dublin, Irland abgewickelt. Dabei verarbeitet Stripe die für die Zahlung nötigen Daten (Name, E-Mail, Zahlungsdaten, Rechnungsadresse) zur Vertragserfüllung (Art. 6 Abs. 1 lit. b DSGVO) und zur Erfüllung gesetzlicher Pflichten (Art. 6 Abs. 1 lit. c DSGVO). Datenschutz bei Stripe: https://stripe.com/de/privacy</p>
<h2>5. Kontakt</h2><p>Wenn du uns per E-Mail kontaktierst, verarbeiten wir deine Angaben zur Bearbeitung der Anfrage (Art. 6 Abs. 1 lit. b bzw. f DSGVO).</p>
<h2>6. Social Media</h2><p>Auf unseren Profilen bei Instagram, Facebook, TikTok und YouTube gelten zusätzlich die Datenschutzbestimmungen der jeweiligen Plattform. Wenn du unsere Beiträge kommentierst oder uns schreibst, verarbeiten wir diese Daten, um dir zu antworten und Inhalte zuzusenden, die du angefordert hast.</p>
<h2>7. Speicherdauer</h2><p>Wir speichern personenbezogene Daten nur so lange, wie es für den Zweck nötig ist oder gesetzliche Aufbewahrungspflichten bestehen (z. B. steuerliche Pflichten für Rechnungsdaten).</p>
<h2>8. Deine Rechte</h2><p>Du hast das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung, Datenübertragbarkeit und Widerspruch sowie das Recht, dich bei einer Datenschutzaufsichtsbehörde zu beschweren. Schreib uns dazu an support@fasttrackfreedom.de.</p>
<p class="small">Stand: November 2026</p></div>"""))

w("rechtliches/agb.html", page("AGB und Widerrufsbelehrung", """<div class='wrap legal'><h1>Allgemeine Geschäftsbedingungen</h1>
<h2>1. Geltungsbereich</h2><p>Diese AGB gelten für alle Käufe digitaler Produkte auf dieser Website. Anbieter ist die A.R FTF LTD, Chloraka, Zypern (siehe Impressum).</p>
<h2>2. Vertragsschluss</h2><p>Die Darstellung der Produkte ist kein bindendes Angebot. Mit Abschluss des Bezahlvorgangs gibst du ein verbindliches Angebot ab. Der Vertrag kommt mit der Bestätigung der Zahlung und der Weiterleitung zur Download Seite zustande.</p>
<h2>3. Preise und Zahlung</h2><p>Es gelten die zum Zeitpunkt der Bestellung angegebenen Preise. Die Zahlung erfolgt über Stripe mit den dort angebotenen Zahlungsarten.</p>
<h2>4. Lieferung</h2><p>Digitale Produkte werden unmittelbar nach erfolgreicher Zahlung als Download bereitgestellt.</p>
<h2>5. Nutzungsrechte</h2><p>Du erhältst ein einfaches, nicht übertragbares Recht, das Produkt für eigene Zwecke zu nutzen. Weitergabe, Weiterverkauf und Veröffentlichung sind nicht gestattet.</p>
<h2>6. Keine Ergebnisgarantie</h2><p>Die Produkte vermitteln Wissen und Methoden. Ein bestimmter wirtschaftlicher Erfolg wird nicht geschuldet und nicht versprochen.</p>
<h2>7. Haftung</h2><p>Wir haften unbeschränkt bei Vorsatz und grober Fahrlässigkeit sowie bei Verletzung von Leben, Körper und Gesundheit. Im Übrigen ist die Haftung auf vorhersehbare, vertragstypische Schäden begrenzt.</p>
<h1 style="margin-top:50px">Widerrufsbelehrung</h1>
<h2>Widerrufsrecht</h2><p>Verbraucher haben das Recht, binnen vierzehn Tagen ohne Angabe von Gründen diesen Vertrag zu widerrufen. Die Widerrufsfrist beträgt vierzehn Tage ab dem Tag des Vertragsschlusses. Um dein Widerrufsrecht auszuüben, musst du uns (A.R FTF LTD, 19, 1st Apriliou Street, Apt. 102, Chloraka, 8220 Paphos, Zypern, support@fasttrackfreedom.de) mittels einer eindeutigen Erklärung (z. B. E-Mail) über deinen Entschluss informieren.</p>
<h2>Folgen des Widerrufs</h2><p>Wenn du diesen Vertrag widerrufst, erstatten wir dir alle Zahlungen unverzüglich und spätestens binnen vierzehn Tagen ab Eingang des Widerrufs, mit demselben Zahlungsmittel, das du bei der ursprünglichen Transaktion eingesetzt hast.</p>
<h2>Vorzeitiges Erlöschen des Widerrufsrechts</h2><p>Bei Verträgen über digitale Inhalte, die nicht auf einem körperlichen Datenträger geliefert werden, erlischt das Widerrufsrecht, wenn wir mit der Vertragserfüllung begonnen haben, nachdem du ausdrücklich zugestimmt hast, dass wir vor Ablauf der Widerrufsfrist mit der Ausführung beginnen, und du deine Kenntnis davon bestätigt hast, dass du durch deine Zustimmung dein Widerrufsrecht verlierst.</p>
<h2>Muster Widerrufsformular</h2><p>An A.R FTF LTD, support@fasttrackfreedom.de: Hiermit widerrufe ich den von mir abgeschlossenen Vertrag über den Kauf des folgenden digitalen Produkts: ____, bestellt am ____, Name ____, Anschrift ____, Datum ____.</p>
<p class="small">Stand: November 2026</p></div>"""))
print("site ok")

# ---------- English ----------
DLEN = "en/download-a83d61c2"
PAYEN = open("/home/claude/ftf/paylink_en.txt").read().strip()
w("en/index.html", page("The AI Autopilot Blueprint | The AI Freeway", f"""
<section class="hero"><div class="kicker">The AI Autopilot Blueprint</div>
<h1>Build a theme page that creates content and sells digital products for you</h1>
<p class="lead">With AI agents, no camera, no coding and zero running costs to start.</p>
<a class="btn" href="{PAYEN}">Get the blueprint for $27</a><p class="small">Instant PDF · 21 pages · 15 agent prompts</p></section>
<div class="wrap">
<h2>Sound familiar?</h2>
<p>You know people are making money with AI and social media right now. You've tried ChatGPT, maybe posted a few things. But there's no system: What should I post? What should I sell? How does this run without spending hours every day?</p>
<p>Most "make money with AI" ebooks give you 300 ideas. You act on none of them.</p>
<h2>The solution: a system, not ideas</h2>
<p>The AI Autopilot Blueprint is the build guide for exactly one system: a theme page on Instagram, TikTok and YouTube, run by AI agents, selling its own digital product. I'm building this system right now, in public, on this page. You can follow every step.</p>
<div class="card"><h3 style="margin-top:0">What's inside</h3><ul class="check">
<li>Find your niche with the 3 circle test and a ready made analysis prompt</li>
<li>Build a digital product in 48 hours, including pricing</li>
<li>The profile formula: name, bio, link and story highlights that sell</li>
<li>The content system: 4 pillars, 5 formats, 20 hook templates</li>
<li>The AI factory: 6 agent roles with a daily routine and rules</li>
<li>Free tools and schedulers for all three platforms</li>
<li>Automation in 4 levels, from weekly scheduling to the full factory</li>
<li>Comment to DM, free pack and a sales page in 7 blocks</li>
<li>The 5 numbers that matter and the 7 day rule</li>
<li>A 30 day launch plan, day by day</li>
<li>15 copy and paste prompts for every agent role</li></ul></div>
<h2>Who is this for?</h2>
<div class="card"><ul class="check"><li>You want side income from digital products</li><li>You don't want to be on camera</li><li>You're willing to invest a few hours into the setup</li></ul>
<ul class="check no"><li>You want fast money without any work</li><li>You expect guaranteed income</li></ul></div>
<h2>Honestly</h2>
<p>There are no income promises. What you earn depends on your niche, your offer and your persistence. New pages often need 4 to 8 weeks before reach kicks in. In return you get a system you can implement step by step.</p>
<div class="card" style="text-align:center"><div class="kicker">One time payment</div><div class="price">$27</div>
<p class="small">Instant PDF download</p><a class="btn" href="{PAYEN}">Buy now</a></div>
<h2>FAQ</h2>
<details><summary>Do I need to code?</summary><p>No. The blueprint shows a path completely without code. Full automation is optional.</p></details>
<details><summary>Does it cost anything to start?</summary><p>All tools in the blueprint have free tiers. Fees only apply once you sell yourself.</p></details>
<details><summary>How do I get the blueprint?</summary><p>Right after payment you're redirected to the download page.</p></details>
<p style="text-align:center"><a class="btn ghost" href="/en/free/">Start with the free pack</a></p>
</div>""", "The AI Autopilot Blueprint: build a theme page with AI agents that sells digital products.", lang="en"))

w("en/free/index.html", page("Free: 30 Days of Content in 1 Hour | The AI Freeway", """
<section class="hero"><div class="kicker">Free</div><h1>30 Days of Content in 1 Hour</h1>
<p class="lead">30 AI prompts to plan a full month of Reels, carousels and Stories.</p>
<a class="btn" href="/en/free/30_Days_of_Content_Free.pdf" download>Download PDF</a><p class="small">Free, no sign up</p></section>
<div class="wrap"><div class="card"><h3 style="margin-top:0">Want the whole system behind it?</h3>
<p>The AI Autopilot Blueprint shows you niche, offer, profile, the six AI agents, free automation and a 30 day launch plan.</p>
<a class="btn" href="/en/">Get the blueprint ($27)</a></div></div>""", "Free prompt pack for 30 days of content.", lang="en"))

w(f"{DLEN}/index.html", page("Thank you | The AI Freeway", f"""
<section class="hero"><div class="kicker">Thank you</div><h1>Your AI Autopilot Blueprint</h1>
<p class="lead">Your payment went through. Here's your download.</p>
<a class="btn" href="/{DLEN}/AI_Autopilot_Blueprint.pdf" download>Download the blueprint</a>
<p class="small">Save the file to your device. Questions: support@fasttrackfreedom.de</p></section>
<div class="wrap"><div class="card"><b>Your first step:</b> Read chapters 1 and 2 and run the niche check prompt today. And grab the <a href="/en/free/">free prompt pack</a> if you haven't yet.</div></div>""", lang="en").replace("<head>","<head><meta name=\"robots\" content=\"noindex\">"))
shutil.copy("/home/claude/ftf/AI_Autopilot_Blueprint.pdf", root / DLEN / "AI_Autopilot_Blueprint.pdf")
(root/"en"/"free").mkdir(parents=True, exist_ok=True)
shutil.copy("/home/claude/ftf/30_Days_of_Content_Free.pdf", root / "en" / "free" / "30_Days_of_Content_Free.pdf")

w("en/legal/notice.html", page("Legal notice", """<div class='wrap legal'><h1>Legal notice</h1>
<p><b>A.R FTF LTD</b><br>19, 1st Apriliou Street, Apt. 102<br>Chloraka, 8220 Paphos<br>Cyprus</p>
<p>Director: Alexander Reiswich</p><p>Email: support@fasttrackfreedom.de<br>Phone: +357 94 311160</p>
<p>Registrar of Companies, Cyprus · Registration number: HE 489359</p>
<p>EU online dispute resolution platform: https://ec.europa.eu/consumers/odr. We are not obliged and not willing to take part in dispute resolution proceedings before a consumer arbitration board.</p></div>""", lang="en"))

w("en/legal/privacy.html", page("Privacy policy", """<div class='wrap legal'><h1>Privacy policy</h1>
<h2>1. Controller</h2><p>A.R FTF LTD, 19, 1st Apriliou Street, Apt. 102, Chloraka, 8220 Paphos, Cyprus, support@fasttrackfreedom.de</p>
<h2>2. Hosting</h2><p>This website is hosted by Vercel Inc. When you visit, technically necessary data (IP address, time, page, browser information) is processed in server logs to deliver and secure the site (Art. 6(1)(f) GDPR). Transfers to the USA are based on standard contractual clauses or the EU US Data Privacy Framework.</p>
<h2>3. No cookies, no tracking</h2><p>This website sets no analytics or advertising cookies and uses no tracking services.</p>
<h2>4. Payments</h2><p>Payments are processed by Stripe Payments Europe Ltd., Dublin, Ireland, which processes the data required for payment (name, email, payment details, billing address) to perform the contract (Art. 6(1)(b) GDPR) and to meet legal obligations (Art. 6(1)(c) GDPR). Stripe privacy: https://stripe.com/privacy</p>
<h2>5. Contact and social media</h2><p>If you contact us or interact with our Instagram, Facebook, TikTok or YouTube profiles, we process your data to reply and to send you content you requested. The platforms' own privacy policies also apply.</p>
<h2>6. Retention and your rights</h2><p>We keep personal data only as long as needed or legally required. You have the right to access, rectification, erasure, restriction, portability and objection, and to complain to a supervisory authority. Contact support@fasttrackfreedom.de.</p>
<p class="small">Last updated: November 2026</p></div>""", lang="en"))

w("en/legal/terms.html", page("Terms and right of withdrawal", """<div class='wrap legal'><h1>Terms</h1>
<h2>1. Scope</h2><p>These terms apply to all purchases of digital products on this website. Seller: A.R FTF LTD, Chloraka, Cyprus (see legal notice).</p>
<h2>2. Contract</h2><p>Completing checkout is a binding offer. The contract is concluded with the payment confirmation and redirect to the download page.</p>
<h2>3. Delivery</h2><p>Digital products are provided as a download immediately after successful payment.</p>
<h2>4. License</h2><p>You receive a simple, non transferable right to use the product for your own purposes. Sharing, reselling or publishing is not permitted.</p>
<h2>5. No result guarantee</h2><p>The products teach knowledge and methods. No specific financial result is owed or promised.</p>
<h2>6. Liability</h2><p>We are liable without limitation for intent and gross negligence and for injury to life, body and health. Otherwise liability is limited to foreseeable damages typical for the contract.</p>
<h1 style="margin-top:50px">Right of withdrawal</h1>
<p>Consumers in the EU may withdraw from this contract within 14 days without giving reasons by informing us (A.R FTF LTD, support@fasttrackfreedom.de) with a clear statement. We refund all payments within 14 days using the original payment method.</p>
<h2>Early expiry</h2><p>For digital content not supplied on a tangible medium, the right of withdrawal expires once we have begun performance after you expressly consented to performance starting before the end of the withdrawal period and acknowledged that you thereby lose your right of withdrawal.</p>
<p class="small">Last updated: November 2026</p></div>""", lang="en"))
print("en ok")
