import os, html
T = {
 "de": dict(lang="de", out="site/autopilot/index.html", title="Eine Themenseite, die sich selbst betreibt | FAST TRACK FREEDOM",
   badge="Diese Seite läuft zu 100 % automatisch", h1="Eine Themenseite, die <em>sich selbst betreibt</em>.",
   sub="KI-Agenten finden Ideen, schreiben, gestalten, posten 9x am Tag und beantworten sogar DMs. Du schaust nur noch auf die Zahlen.",
   cta="Tarife ansehen", more="Mehr über FAST TRACK FREEDOM", url="https://fasttrackfreedom.de",
   how="So funktioniert es", steps=[("Ideen","Ein Agent findet täglich Themen, die in deiner Nische funktionieren."),("Texte","Karussells, Hooks und Captions im Stil deiner Seite."),("Design","Fertige Beiträge, Reels und Storys im gleichen Look."),("Planung","Alles wird automatisch auf die besten Uhrzeiten verteilt."),("Posting","Instagram, TikTok, YouTube, Facebook, LinkedIn und Threads."),("DMs","Interessenten bekommen automatisch die passende Antwort."),("Optimierung","Jeden Abend werden die Zahlen geprüft und der Plan angepasst.")],
   proof_h="Der Beweis", proof="Du bist gerade über genau so eine Seite hier gelandet. @claudeweg postet jeden Tag 3 Karussells, 3 Reels und 3 Storys, ohne dass ein Mensch daran arbeitet.",
   plans_h="Die Tarife", per="/Monat", note="Monatlich kündbar. Sichere Zahlung über Stripe mit Karte, SEPA, PayPal oder Klarna.",
   plans=[("Influencer Starter","97 €",["1 Marke","1 Post täglich pro Kanal","Automatisches Posting auf allen Kanälen","Dashboard und Analyse"]),
          ("Influencer Pro","197 €",["3 Marken","3 Posts täglich pro Kanal","Content-Planer","Themenseiten und digitale Produkte","DM Automatisierung"]),
          ("Influencer Unlimited","497 €",["Unbegrenzte Marken","Unbegrenzte Posts","Alle Funktionen","Alle KI-Agenten"])],
   faq_h="Häufige Fragen", faq=[("Brauche ich Erfahrung?","Nein. Du koppelst deine Accounts an, den Rest übernehmen die Agenten."),("Muss ich mein Gesicht zeigen?","Nein. Themenseiten funktionieren komplett ohne Gesicht."),("Wie viel Zeit kostet mich das?","Wenige Minuten pro Woche für den Blick auf die Zahlen.")],
   legal=[("Impressum","/rechtliches/impressum.html"),("Datenschutz","/rechtliches/datenschutz.html"),("AGB","/rechtliches/agb.html")]),
 "en": dict(lang="en", out="site/en/autopilot/index.html", title="A theme page that runs itself | FAST TRACK FREEDOM",
   badge="This page runs 100% on autopilot", h1="A theme page that <em>runs itself</em>.",
   sub="AI agents find ideas, write, design, post 9x a day and even answer DMs. You just look at the numbers.",
   cta="See plans", more="More about FAST TRACK FREEDOM", url="https://fasttrackfreedom.de",
   how="How it works", steps=[("Ideas","An agent finds topics that work in your niche every day."),("Copy","Carousels, hooks and captions in your page's style."),("Design","Finished posts, reels and stories in one consistent look."),("Scheduling","Everything is spread across the best times automatically."),("Posting","Instagram, TikTok, YouTube, Facebook, LinkedIn and Threads."),("DMs","Interested people automatically get the right reply."),("Optimization","Every evening the numbers are checked and the plan adjusted.")],
   proof_h="The proof", proof="You just landed here through exactly this kind of page. @the.ai.freeway posts 3 carousels, 3 reels and 3 stories every day without a human working on it.",
   plans_h="Plans", per="/month", note="Cancel anytime. Secure checkout via Stripe. Prices in USD.",
   plans=[("Influencer Starter","$97",["1 brand","1 post per day per channel","Automatic posting on all channels","Dashboard and analytics"]),
          ("Influencer Pro","$197",["3 brands","3 posts per day per channel","Content planner","Theme pages and digital products","DM automation"]),
          ("Influencer Unlimited","$497",["Unlimited brands","Unlimited posts","All features","All AI agents"])],
   faq_h="FAQ", faq=[("Do I need experience?","No. You connect your accounts, the agents handle the rest."),("Do I have to show my face?","No. Theme pages work completely faceless."),("How much time does it take?","A few minutes a week to check the numbers.")],
   legal=[("Legal notice","/en/legal/notice.html"),("Privacy","/en/legal/privacy.html"),("Terms","/en/legal/terms.html")]),
}
LINKS_EN = {'starter': 'https://buy.stripe.com/fZu7sNaTYaJEe4S1w3gIo0o', 'pro': 'https://buy.stripe.com/bJe14p3rwdVQbWK8YvgIo0p', 'unlimited': 'https://buy.stripe.com/9B6eVfaTY0505ym0rZgIo0q'}
LINKS = {'starter': 'https://buy.stripe.com/dRmdRb4vAg3Yf8W6QngIo09', 'pro': 'https://buy.stripe.com/5kQ00l3rw5pk1i65MjgIo0a', 'unlimited': 'https://buy.stripe.com/6oUdRb2ns8Bw4ui8YvgIo0b'}
REF = {"de": "ig_claudeweg", "en": "ig_theaifreeway"}
BUY = {"de": "Jetzt starten", "en": "Start now"}
CSS = """*{box-sizing:border-box;margin:0;padding:0}body{background:#0a0a0a;color:#eee;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Arial,sans-serif;line-height:1.55}
.w{max-width:960px;margin:0 auto;padding:0 22px}header{padding:70px 0 50px;text-align:center}
.badge{display:inline-block;border:1px solid #d4af37;color:#d4af37;border-radius:30px;padding:7px 16px;font-size:14px;font-weight:600;margin-bottom:26px}
h1{font-size:clamp(34px,6vw,58px);line-height:1.08;font-weight:800;letter-spacing:-.02em}h1 em{font-style:normal;color:#d4af37}
.sub{font-size:19px;color:#bbb;max-width:640px;margin:22px auto 30px}
.btn{display:inline-block;background:linear-gradient(135deg,#f3d27a,#d4af37);color:#111;font-weight:800;padding:17px 30px;border-radius:12px;text-decoration:none;font-size:17px}
section{padding:46px 0;border-top:1px solid #1d1d1d}h2{font-size:28px;margin-bottom:24px;text-align:center}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px}.step{background:#121212;border:1px solid #1f1f1f;border-radius:14px;padding:18px}
.step b{color:#d4af37;display:block;margin-bottom:4px}.proof{text-align:center;max-width:680px;margin:0 auto;font-size:18px;color:#ccc}
.plans{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px}.plan{background:#121212;border:1px solid #2a2a2a;border-radius:16px;padding:24px}
.plan.hl{border-color:#d4af37}.plan h3{font-size:19px}.price{font-size:36px;font-weight:800;color:#d4af37;margin:8px 0 14px}.price small{font-size:15px;color:#999;font-weight:500}
.plan li{list-style:none;padding:6px 0;border-bottom:1px solid #1d1d1d;color:#ccc}.plan li:before{content:'✓ ';color:#d4af37}
.note{text-align:center;color:#999;margin-top:14px}.faq div{background:#121212;border-radius:12px;padding:16px 18px;margin-bottom:10px}.faq b{display:block;margin-bottom:4px}
.buy{display:block;text-align:center;margin-top:18px}.c{text-align:center;padding:40px 0}footer{padding:30px 0 50px;text-align:center;color:#777;font-size:14px}footer a{color:#999;margin:0 8px}"""
for k, t in T.items():
    steps = "".join(f'<div class="step"><b>{i+1}. {html.escape(a)}</b>{html.escape(b)}</div>' for i, (a, b) in enumerate(t["steps"]))
    keys = ["starter", "pro", "unlimited"]
    plans = "".join(f'<div class="plan{" hl" if i==1 else ""}"><h3>{html.escape(n)}</h3><div class="price">{p}<small>{t["per"]}</small></div><ul>' +
                    "".join(f"<li>{html.escape(x)}</li>" for x in fs) +
                    f'</ul><a class="btn buy" href="{(LINKS_EN if k == 'en' else LINKS)[keys[i]]}?client_reference_id={REF[k]}">{BUY[k]}</a></div>'
                    for i, (n, p, fs) in enumerate(t["plans"]))
    faq = "".join(f"<div><b>{html.escape(q)}</b>{html.escape(a)}</div>" for q, a in t["faq"])
    legal = "".join(f'<a href="{u}">{html.escape(n)}</a>' for n, u in t["legal"])
    page = f"""<!DOCTYPE html><html lang="{t['lang']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(t['title'])}</title><meta name="description" content="{html.escape(t['sub'])}"><style>{CSS}</style></head><body>
<header class="w"><div class="badge">{t['badge']}</div><h1>{t['h1']}</h1><p class="sub">{html.escape(t['sub'])}</p><a class="btn" href="#tarife">{t['cta']}</a></header>
<section class="w"><h2>{t['how']}</h2><div class="steps">{steps}</div></section>
<section class="w"><h2>{t['proof_h']}</h2><p class="proof">{html.escape(t['proof'])}</p></section>
<section class="w" id="tarife"><h2>{t['plans_h']}</h2><div class="plans">{plans}</div><p class="note">{t['note']}</p><div class="c"><a class="btn" href="{t['url']}" style="background:#1a1a1a;color:#d4af37;border:1px solid #d4af37">{t['more']}</a></div></section>
<section class="w faq"><h2>{t['faq_h']}</h2>{faq}</section>
<footer class="w">A.R FTF LTD · {legal}</footer></body></html>"""
    os.makedirs(os.path.dirname(t["out"]), exist_ok=True)
    open(t["out"], "w", encoding="utf-8").write(page)
    print("ok", t["out"])
