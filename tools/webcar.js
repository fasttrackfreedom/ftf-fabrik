window.__mk = async function (item, mono, seed) {
  const W = 1080, H = 1350, YEL = '#FFD400', GREY = '#AAAAAA';
  const HEAD = 'Impact, "Arial Black", sans-serif', BODY = '"Helvetica Neue", Helvetica, Arial, sans-serif';
  let s = seed || 1;
  const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const hue = Math.floor(rnd() * 360);
  const nodes = [];
  for (let i = 0; i < 60; i++) nodes.push([rnd() * W, rnd() * H]);
  function bg(ctx, strong) {
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, `hsl(${hue},45%,${strong ? 16 : 9}%)`);
    g.addColorStop(1, '#050507');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = `hsla(${hue},70%,70%,${strong ? 0.16 : 0.07})`; ctx.lineWidth = 2;
    for (let i = 0; i < nodes.length; i++) for (let j = i + 1; j < nodes.length; j++) {
      const dx = nodes[i][0] - nodes[j][0], dy = nodes[i][1] - nodes[j][1];
      if (dx * dx + dy * dy < 200 * 200) { ctx.beginPath(); ctx.moveTo(...nodes[i]); ctx.lineTo(...nodes[j]); ctx.stroke(); }
    }
    ctx.fillStyle = `hsla(${hue},80%,75%,${strong ? 0.5 : 0.22})`;
    for (const n of nodes) { ctx.beginPath(); ctx.arc(n[0], n[1], 5, 0, 7); ctx.fill(); }
  }
  function toks(t) { const out = []; let hl = false; for (const part of t.split('*')) { for (const w of part.split(/\s+/)) if (w) { if (/^[.,!?:;]+$/.test(w) && out.length) out[out.length-1][0] += w; else out.push([w, hl]); } hl = !hl; } return out; }
  function wrap(ctx, text, maxw) {
    const lines = []; let cur = [], cw = 0; const sp = ctx.measureText(' ').width;
    for (const [w, hl] of toks(text)) { const ww = ctx.measureText(w).width;
      if (cur.length && cw + sp + ww > maxw) { lines.push(cur); cur = []; cw = 0; }
      cw += (cur.length ? sp : 0) + ww; cur.push([w, hl]); }
    if (cur.length) lines.push(cur); return lines;
  }
  function fit(ctx, text, fam, maxw, maxh, start, min, lhf) {
    for (let sz = start; sz >= min; sz -= 2) { ctx.font = `${sz}px ${fam}`; const L = wrap(ctx, text, maxw);
      if (L.length * sz * lhf <= maxh) return [sz, L]; }
    ctx.font = `${min}px ${fam}`; return [min, wrap(ctx, text, maxw)];
  }
  function draw(ctx, L, sz, fam, y, lhf, base, align, x0) {
    ctx.font = `${sz}px ${fam}`; ctx.textBaseline = 'top'; const sp = ctx.measureText(' ').width;
    for (const line of L) { const lw = line.reduce((a, [w]) => a + ctx.measureText(w).width, 0) + sp * (line.length - 1);
      let x = align === 'center' ? (W - lw) / 2 : x0;
      for (const [w, hl] of line) { ctx.fillStyle = hl ? YEL : base; ctx.fillText(w, x, y); x += ctx.measureText(w).width + sp; }
      y += sz * lhf; }
    return y;
  }
  function divider(ctx, y) {
    ctx.font = `bold 30px ${BODY}`; const tw = ctx.measureText(mono).width;
    ctx.strokeStyle = '#fff'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(60, y); ctx.lineTo(W / 2 - tw / 2 - 18, y); ctx.moveTo(W / 2 + tw / 2 + 18, y); ctx.lineTo(W - 60, y); ctx.stroke();
    ctx.fillStyle = '#fff'; ctx.textBaseline = 'middle'; ctx.fillText(mono, W / 2 - tw / 2, y);
  }
  function center(ctx, txt, font, y, col) { ctx.font = font; ctx.fillStyle = col; ctx.textBaseline = 'top'; ctx.fillText(txt, (W - ctx.measureText(txt).width) / 2, y); }
  const canv = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; return [c, c.getContext('2d')]; };
  const files = [];
  const save = async (c, n) => { const b = await new Promise(r => c.toBlob(r, 'image/jpeg', 0.92)); files.push(new File([b], n, { type: 'image/jpeg' })); };
  const slides = item.slides.slice(0, 8), total = slides.length + 2;
  // Deckblatt
  let [c, ctx] = canv(); bg(ctx, true);
  divider(ctx, 120);
  let [sz, L] = fit(ctx, item.title.toUpperCase(), HEAD, W - 120, 640, 130, 60, 1.08);
  let blockH = L.length * sz * 1.08;
  let y = Math.max(260, (H - blockH) / 2 - 80);
  y = draw(ctx, L, sz, HEAD, y, 1.08, '#fff', 'center');
  if (item.sub) { const [s2, L2] = fit(ctx, item.sub.toUpperCase(), HEAD, W - 140, 200, 48, 34, 1.2); y = draw(ctx, L2, s2, HEAD, y + 30, 1.2, '#ddd', 'center'); }
  center(ctx, 'WISCHE FÜR MEHR →', `bold 26px ${BODY}`, H - 80, '#fff');
  await save(c, 's01.jpg');
  // Inhalt
  for (let i = 0; i < slides.length; i++) {
    [c, ctx] = canv(); bg(ctx, false);
    const head = slides[i][0].replace(/^\s*\d+[.)]\s*/, ''), body = slides[i][1];
    ctx.textBaseline = 'top'; ctx.font = `150px ${HEAD}`; ctx.fillStyle = YEL; ctx.fillText(String(i + 1).padStart(2, '0'), 70, 90);
    ctx.font = `600 28px ${BODY}`; ctx.fillStyle = GREY; const pg = `${i + 2}/${total}`; ctx.fillText(pg, W - 70 - ctx.measureText(pg).width, 110);
    const [hs, HL] = fit(ctx, head.toUpperCase(), HEAD, W - 140, 330, 96, 56, 1.08);
    const [bs, BL] = fit(ctx, body, BODY, W - 140, 600, 52, 32, 1.4);
    const block = HL.length * hs * 1.08 + 40 + BL.length * bs * 1.4;
    y = Math.max(300, 300 + (H - 420 - 300 - block) / 2);
    y = draw(ctx, HL, hs, HEAD, y, 1.08, '#fff', 'left', 70);
    y = draw(ctx, BL, bs, BODY, y + 40, 1.4, '#e6e6e6', 'left', 70);
    divider(ctx, H - 110);
    center(ctx, 'WISCHE FÜR MEHR →', `bold 24px ${BODY}`, H - 72, GREY);
    await save(c, `s${String(i + 2).padStart(2, '0')}.jpg`);
  }
  // Abschluss
  [c, ctx] = canv(); bg(ctx, true);
  [sz, L] = fit(ctx, 'Hat dir das *geholfen*?', HEAD, W - 140, 300, 110, 60, 1.08);
  y = draw(ctx, L, sz, HEAD, 330, 1.08, '#fff', 'center');
  ctx.font = `600 46px ${BODY}`;
  y = draw(ctx, wrap(ctx, 'Speicher dir den Beitrag und folge der Seite. Jeden Tag kommt neues Wissen dazu.', W - 180), 46, BODY, y + 50, 1.35, '#e6e6e6', 'center');
  ctx.font = `600 40px ${BODY}`;
  y = draw(ctx, wrap(ctx, 'Kommentiere *AUTOPILOT*, wenn du wissen willst, wie diese Seite von allein läuft.', W - 180), 40, BODY, y + 60, 1.35, '#cfcfcf', 'center');
  center(ctx, 'Speichern. Teilen. Folgen.', `600 30px ${BODY}`, H - 190, '#fff');
  divider(ctx, H - 110);
  await save(c, `s${String(total).padStart(2, '0')}.jpg`);
  return files;
};
window.__attach = function (files) {
  const inp = [...document.querySelectorAll('input[type=file]')].find(i => i.accept && i.accept.includes('image')) || document.querySelector('input[type=file]');
  if (!inp) return 'kein input';
  const dt = new DataTransfer(); files.forEach(f => dt.items.add(f));
  inp.files = dt.files; inp.dispatchEvent(new Event('change', { bubbles: true }));
  return 'ok ' + files.length;
};
window.__P = {"techfakten": {"item": {"title": "7 versteckte iPhone Funktionen, die *kaum jemand kennt*.", "sub": "Nummer 4 benutzt du ab heute jeden Tag:", "slides": [["1. Rückseite antippen", "Einstellungen, Bedienungshilfen, Tippen, Auf Rückseite tippen. Doppelt tippen startet z. B. einen Screenshot."], ["2. Text aus Fotos", "Halte den Finger auf Text in einem Foto. Du kannst ihn kopieren, übersetzen oder die Nummer direkt anrufen."], ["3. Rechner korrigieren", "Im Taschenrechner nach links oder rechts über die Zahl wischen. Die letzte Ziffer verschwindet."], ["4. Cursor steuern", "Leertaste gedrückt halten. Die Tastatur wird zum Trackpad und du setzt den Cursor genau dorthin, wo du willst."], ["5. Schütteln zum Widerrufen", "Aus Versehen Text gelöscht? Handy kurz schütteln und Widerrufen tippen."], ["6. Motiv freistellen", "Finger lange auf das Motiv in einem Foto halten. Der Hintergrund ist weg, das Motiv lässt sich direkt teilen."], ["7. Wasserwaage", "Öffne die App Maßband und tippe auf Wasserwaage. Perfekt zum Bilder aufhängen."]]}, "mono": "TF"}, "wissenin60sek": {"item": {"title": "7 Fakten, die so verrückt klingen, dass sie *erfunden wirken*.", "sub": "Alle sind wahr:", "slides": [["1. Ewiger Honig", "Honig verdirbt praktisch nie. In ägyptischen Gräbern fand man jahrtausendealten Honig."], ["2. Drei Herzen", "Ein Oktopus hat drei Herzen und blaues Blut."], ["3. Beeren", "Botanisch ist die Banane eine Beere. Die Erdbeere ist keine."], ["4. Venus", "Ein Tag auf der Venus dauert länger als ein ganzes Venusjahr."], ["5. Würfel", "Wombats machen würfelförmigen Kot."], ["6. Kleopatra", "Sie lebte zeitlich näher an der Mondlandung als am Bau der Cheops Pyramide."], ["7. Haie", "Haie gibt es schon länger auf der Erde als Bäume."]]}, "mono": "60"}, "mindsetfabrik": {"item": {"title": "7 Gewohnheiten von Menschen, die *nie aufgeben*.", "sub": "Nummer 5 ändert alles:", "slides": [["1. Sie planen Rückschläge ein", "Sie wissen vorher, dass es schwer wird. Deshalb wirft sie ein schlechter Tag nicht um."], ["2. Kleine Schritte", "Lieber jeden Tag 1 % als einmal im Monat 100 %."], ["3. Prozess statt Ergebnis", "Sie messen sich an dem, was sie heute tun, nicht an dem, was noch fehlt."], ["4. Fokus auf Kontrolle", "Sie stecken ihre Energie in das, was sie beeinflussen können."], ["5. Vergleich mit gestern", "Nicht mit anderen. Nur mit der Person, die sie gestern waren."], ["6. Das richtige Umfeld", "Sie umgeben sich mit Menschen, die sie ziehen statt bremsen."], ["7. Bewusste Pausen", "Durchhalten heißt nicht, nie Pause zu machen. Es heißt, danach weiterzumachen."]]}, "mono": "MF"}, "dasgeldkraftwerk": {"item": {"title": "7 Geldregeln, die dir *niemand in der Schule* beigebracht hat.", "sub": "Speicher dir das:", "slides": [["1. Zahl dich zuerst", "Leg am Monatsanfang einen festen Betrag zur Seite, bevor du irgendetwas ausgibst."], ["2. Notgroschen", "Viele empfehlen drei bis sechs Monatsausgaben als Reserve für unerwartete Kosten."], ["3. Teure Schulden", "Dispo und Ratenkäufe kosten oft hohe Zinsen. Sie zuerst loszuwerden spart viel Geld."], ["4. Inflation", "Geld, das nur herumliegt, verliert jedes Jahr an Kaufkraft."], ["5. Fixkosten prüfen", "Einmal im Jahr Handy, Strom, Versicherungen und Abos vergleichen."], ["6. 24 Stunden Regel", "Bei Spontankäufen einen Tag warten. Oft ist der Wunsch dann weg."], ["7. Mehr verdienen", "Sparen hat eine Grenze nach unten. Einkommen hat keine Grenze nach oben."]]}, "mono": "GK"}, "geldwissenkompakt": {"item": {"title": "7 Finanzbegriffe, die *jeder Erwachsene* kennen sollte.", "sub": "In je einem Satz erklärt:", "slides": [["1. Inflation", "Preise steigen, dein Geld kauft dir dadurch jedes Jahr etwas weniger."], ["2. Brutto und Netto", "Brutto ist dein Gehalt laut Vertrag, Netto das, was nach Steuern und Abgaben ankommt."], ["3. Zinseszins", "Du bekommst Zinsen auf deine bisherigen Zinsen."], ["4. ETF", "Ein Fonds, der an der Börse gehandelt wird und meist einen ganzen Index abbildet."], ["5. Dividende", "Ein Teil des Gewinns, den eine Firma an ihre Aktionäre ausschüttet."], ["6. Rendite", "Wie viel eine Geldanlage im Verhältnis zum Einsatz abwirft."], ["7. Liquidität", "Wie schnell du an dein Geld kommst, wenn du es brauchst."]]}, "mono": "GW"}, "psychofakten": {"item": {"title": "7 psychologische Effekte, die *dein Verhalten* steuern.", "sub": "Ohne dass du es merkst:", "slides": [["1. Ankereffekt", "Die erste Zahl, die du hörst, beeinflusst, was du danach für fair hältst."], ["2. Bestätigungsfehler", "Wir suchen Informationen, die unsere Meinung bestätigen."], ["3. Halo Effekt", "Ein positives Merkmal färbt auf unser ganzes Bild einer Person ab."], ["4. Mere Exposure", "Was wir öfter sehen, mögen wir tendenziell mehr."], ["5. Soziale Bewährtheit", "Wenn viele etwas tun, halten wir es eher für richtig."], ["6. Verlustaversion", "Ein Verlust fühlt sich meist stärker an als ein gleich großer Gewinn."], ["7. Spotlight Effekt", "Wir glauben, andere achten viel mehr auf uns, als sie es tun."]]}, "mono": "PF"}};
window.__C = {"techfakten": "7 versteckte iPhone Funktionen, die kaum jemand kennt.\n\nNummer 4 benutzt du ab heute jeden Tag:\n\nSpeicher dir den Beitrag, damit du ihn wiederfindest.\n\nKommentiere AUTOPILOT und ich schicke dir per DM, wie du eine Seite wie diese aufbaust, die zu 100 % automatisch läuft.\n\nFolge @techfakten.de für mehr.\n\n#tech #technik #iphone #iphonetipps #handytipps #kitools #gadgets #techtipps #smartphone #digital", "wissenin60sek": "7 Fakten, die so verrückt klingen, dass sie erfunden wirken.\n\nAlle sind wahr:\n\nSpeicher dir den Beitrag, damit du ihn wiederfindest.\n\nKommentiere AUTOPILOT und ich schicke dir per DM, wie du eine Seite wie diese aufbaust, die zu 100 % automatisch läuft.\n\nFolge @wissen.in.60.sek für mehr.\n\n#wissen #fakten #funfacts #wusstestdu #allgemeinwissen #lernen #geschichte #wissenschaft #interessant #faktencheck", "mindsetfabrik": "7 Gewohnheiten von Menschen, die nie aufgeben.\n\nNummer 5 ändert alles:\n\nSpeicher dir den Beitrag, damit du ihn wiederfindest.\n\nKommentiere AUTOPILOT und ich schicke dir per DM, wie du eine Seite wie diese aufbaust, die zu 100 % automatisch läuft.\n\nFolge @die.mindsetfabrik für mehr.\n\n#mindset #motivation #disziplin #erfolg #selbstbewusstsein #gewohnheiten #stoizismus #persönlichkeitsentwicklung #ziele #fokus", "dasgeldkraftwerk": "7 Geldregeln, die dir niemand in der Schule beigebracht hat.\n\nSpeicher dir das:\n\nSpeicher dir den Beitrag, damit du ihn wiederfindest.\n\nKommentiere AUTOPILOT und ich schicke dir per DM, wie du eine Seite wie diese aufbaust, die zu 100 % automatisch läuft.\n\nFolge @dasgeldkraftwerk für mehr.\n\n#geld #finanzen #sparen #geldsparen #budget #vermögen #finanzielleFreiheit #zinseszins #geldtipps #finanzwissen", "geldwissenkompakt": "7 Finanzbegriffe, die jeder Erwachsene kennen sollte.\n\nIn je einem Satz erklärt:\n\nSpeicher dir den Beitrag, damit du ihn wiederfindest.\n\nKommentiere AUTOPILOT und ich schicke dir per DM, wie du eine Seite wie diese aufbaust, die zu 100 % automatisch läuft.\n\nFolge @geld.wissenkompakt für mehr.\n\n#finanzwissen #finanzen #etf #inflation #schufa #geld #börse #aktien #steuern #geldanlage", "psychofakten": "7 psychologische Effekte, die dein Verhalten steuern.\n\nOhne dass du es merkst:\n\nSpeicher dir den Beitrag, damit du ihn wiederfindest.\n\nKommentiere AUTOPILOT und ich schicke dir per DM, wie du eine Seite wie diese aufbaust, die zu 100 % automatisch läuft.\n\nFolge @psychofaktende für mehr.\n\n#psychologie #psychologiefakten #fakten #wissen #mindset #verhalten #kommunikation #menschenkenntnis #denkfehler #lernen"};
'geladen';
