// FTF Studio: Bausteine fuer 3D Reels. Jedes Reel importiert von hier (siehe ANLEITUNG.md).
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { makeHuman } from './human.js';
import { glowSprite, sparks, streak } from './props.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';
export { THREE, glowSprite, sparks, streak, kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm };

export const back = t => { t = clamp(t); const c = 1.70158; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2; };
// pop und sfx merken sich ihre Zeitpunkte, core/render.mjs schreibt sie fuer sfx.py heraus
const SFX = (globalThis.__sfx ||= new Map());
export const sfx = (t, a, art = 'pop', d = 0.2) => { if (t >= a && t < a + d) { const g = (globalThis.__shotStart || 0) + a; SFX.set(art + Math.round(g * 10), [art, +g.toFixed(3)]); } };
export const pop = (t, a, d = 0.35) => { if (a > 0.12) sfx(t, a, 'pop'); return Math.max(0.0001, back(range(t, a, a + d))); };

// ---------- Timing ----------
// def: { lang, script: [Satz, ...] } ; Szenen: eine Funktion je Satz, der Abspann kommt automatisch dazu
export async function timeline(url, builders, meta = {}) {
  const base = new URL('.', url);
  const script = await (await fetch(new URL('script.json', base))).json();
  let TM;
  try { const r = await fetch(new URL('audio/timing.json', base)); if (!r.ok) throw 0; TM = await r.json(); }
  catch { let t = 0; TM = { sentences: script.sentences.map(x => { const d = x.length / 17; const s = { text: x, start: t, end: t + d }; t += d + 0.12; return s; }) }; TM.duration = t + 0.4; }
  const S = TM.sentences, n = S.length, DURATION = TM.duration;
  const st = i => (i <= 0 ? 0 : i >= n ? DURATION : (S[i - 1].end + S[i].start) / 2);
  const CAPTIONS = [];
  S.forEach((s, i) => {
    // Anzeige darf von der Aussprache abweichen (script.display)
    const text = script.display?.[i] || s.text;
    const chunks = []; let cur = [];
    for (const w of text.split(/\s+/).filter(Boolean)) {
      if (cur.length && (cur.join(' ') + ' ' + w).length > 17) { chunks.push(cur.join(' ')); cur = []; }
      cur.push(w);
      if (cur.length >= 3 || /[.,:!?]$/.test(w)) { chunks.push(cur.join(' ')); cur = []; }
    }
    if (cur.length) chunks.push(cur.join(' '));
    const total = chunks.reduce((a, c) => a + c.length + 2, 0);
    let t = s.start;
    for (const c of chunks) { CAPTIONS.push([t, c.replace(/[.,:]$/, '')]); t += (s.end - s.start) * (c.length + 2) / total; }
    CAPTIONS.push([s.end + 0.08, '']);
  });
  // Szenen: [Anzahl Saetze, builder]; Rest = Abspann
  const SHOTS = []; let i = 0;
  for (const [cnt, b] of builders) { const a = i, start = st(a), end = st(a + cnt); SHOTS.push({ start, end, build: x => b({ ...x, dur: end - start, at: k => Math.max(0, st(a + k) - start), S: S.slice(a, a + cnt) }) }); i += cnt; }
  if (i < n) { const start = st(i); SHOTS.push({ start, end: DURATION + 1, build: x => outro({ ...x, meta, lang: script.lang, dur: DURATION - start }) }); }
  SHOTS[SHOTS.length - 1].end = DURATION + 1;
  return { SHOTS, CAPTIONS, DURATION, FADES: [], META: meta };
}

// ---------- Material und Grundformen ----------
const cache = new Map();
export const mat = (color, o = {}) => { const k = color + JSON.stringify(o); if (!cache.has(k)) cache.set(k, new THREE.MeshPhysicalMaterial({ color, roughness: 0.55, ...o })); return cache.get(k); };
export const metal = (c = 0xc4c8ce, r = 0.3) => mat(c, { metalness: 0.85, roughness: r });
export const gold = () => mat(0xf6b91f, { metalness: 0.75, roughness: 0.28, clearcoat: 0.5 });
export const shadow = o => { o.traverse(c => { if (c.isMesh && !c.userData.noShadow) { c.castShadow = c.receiveShadow = true; } }); return o; };
const put = (m, p, r) => { m.position.set(...p); if (r) m.rotation.set(...r); m.castShadow = m.receiveShadow = true; return m; };
export const box = (w, h, d, m, p = [0, 0, 0], r, rad = 0.02) => put(new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, Math.min(rad, w / 2.1, h / 2.1, d / 2.1)), m), p, r);
export const cyl = (a, b, h, m, p = [0, 0, 0], r, seg = 40) => put(new THREE.Mesh(new THREE.CylinderGeometry(a, b, h, seg), m), p, r);
export const ball = (r, m, p = [0, 0, 0], s = [1, 1, 1]) => { const x = put(new THREE.Mesh(new THREE.SphereGeometry(r, 36, 26), m), p); x.scale.set(...s); return x; };
export const group = (...c) => { const g = new THREE.Group(); g.add(...c); return g; };

// Text oder Zeichnung als Flaeche. draw(ctx, w, h) oder String
export function panel(w, h, content, o = {}) {
  const px = o.px || 512, cv = document.createElement('canvas'); cv.width = px; cv.height = Math.round(px * h / w);
  const x = cv.getContext('2d');
  if (o.bg) { x.fillStyle = o.bg; x.fillRect(0, 0, cv.width, cv.height); }
  if (typeof content === 'function') content(x, cv.width, cv.height);
  else {
    const lines = String(content).split('\n'); let fs = cv.height / lines.length * 0.78; x.font = `800 ${fs}px Cap, sans-serif`;
    const mw = Math.max(...lines.map(l => x.measureText(l).width)); fs *= Math.min(1, cv.width * 0.92 / mw);
    x.font = `800 ${fs}px Cap, sans-serif`; x.textAlign = 'center'; x.textBaseline = 'middle';
    lines.forEach((l, i) => { const y = cv.height / 2 + (i - (lines.length - 1) / 2) * fs * 1.12 + fs * 0.04; if (o.stroke) { x.lineWidth = fs * 0.16; x.lineJoin = 'round'; x.strokeStyle = o.stroke; x.strokeText(l, cv.width / 2, y); } x.fillStyle = o.color || '#111'; x.fillText(l, cv.width / 2, y); });
  }
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), o.lit ? new THREE.MeshStandardMaterial({ map: tex, transparent: !o.bg, roughness: 0.6 }) : new THREE.MeshBasicMaterial({ map: tex, transparent: true, toneMapped: false, depthWrite: !!o.bg }));
  m.userData.noShadow = true; return m;
}
// grosse schwebende Zahl, schaut immer zur Kamera: label.face(cam)
export function label(text, h = 0.4, color = '#ffffff', o = {}) {
  const L = Math.max(...text.split('\n').map(l => l.length)), n = text.split('\n').length;
  const m = panel(h * L * 0.72 + h * 0.4, h * n * 1.15, text, { color, stroke: o.stroke || '#101828', px: 768 });
  m.material.depthTest = false; m.renderOrder = 20; m.face = c => m.quaternion.copy(c.quaternion); return m;
}

// ---------- Figur ----------
export const POSE = {
  stand: { lSh: [0.05, 0, 0.16], rSh: [0.05, 0, -0.16], lEl: [-0.25, 0, 0], rEl: [-0.25, 0, 0], lHip: [0, 0, 0.07], rHip: [0, 0, -0.07], lAn: [0, 0, -0.07], rAn: [0, 0, 0.07] },
  shrug: { lSh: [-0.35, 0, 0.55], rSh: [-0.35, 0, -0.55], lEl: [-1.5, 0.7, 0], rEl: [-1.5, -0.7, 0], neck: [0, 0, 0.16], lHip: [0, 0, 0.09], rHip: [0, 0, -0.09], lAn: [0, 0, -0.09], rAn: [0, 0, 0.09] },
  cheer: { lSh: [-2.75, 0, 0.4], rSh: [-2.75, 0, -0.4], lEl: [-0.3, 0, 0], rEl: [-0.3, 0, 0], neck: [-0.15, 0, 0], lHip: [0, 0, 0.12], rHip: [0, 0, -0.12], lAn: [0, 0, -0.12], rAn: [0, 0, 0.12] },
  point: { rSh: [-1.45, 0, -0.15], rEl: [-0.12, 0, 0], lSh: [0.05, 0, 0.16], lEl: [-0.3, 0, 0], lHip: [0, 0, 0.09], rHip: [0, 0, -0.09], lAn: [0, 0, -0.09], rAn: [0, 0, 0.09] },
  think: { rSh: [-0.95, 0.25, 0.1], rEl: [-2.15, 0, 0], lSh: [-0.45, 0, -0.1], lEl: [-1.45, -0.7, 0], neck: [0.08, 0, -0.1], lHip: [0, 0, 0.07], rHip: [0, 0, -0.07], lAn: [0, 0, -0.07], rAn: [0, 0, 0.07] },
  lookUp: { neck: [-0.35, 0, 0], head: [-0.35, 0, 0], chest: [-0.12, 0, 0], lSh: [0.15, 0, 0.3], rSh: [0.15, 0, -0.3], lEl: [-0.5, 0, 0], rEl: [-0.5, 0, 0], lHip: [0, 0, 0.09], rHip: [0, 0, -0.09], lAn: [0, 0, -0.09], rAn: [0, 0, 0.09] },
  hold: { lSh: [-0.75, 0, 0.05], rSh: [-0.75, 0, -0.05], lEl: [-0.95, -0.15, 0], rEl: [-0.95, 0.15, 0], neck: [0.12, 0, 0], lHip: [0, 0, 0.08], rHip: [0, 0, -0.08], lAn: [0, 0, -0.08], rAn: [0, 0, 0.08] },
  sit: { drop: -0.42, lHip: [-1.5, 0, 0.12], rHip: [-1.5, 0, -0.12], lKn: [1.5, 0, 0], rKn: [1.5, 0, 0], lSh: [-0.5, 0, 0.12], rSh: [-0.5, 0, -0.12], lEl: [-0.95, 0, 0], rEl: [-0.95, 0, 0] },
  panic: { lSh: [-2.2, 0, 0.75], rSh: [-2.2, 0, -0.75], lEl: [-1.75, 0.5, 0], rEl: [-1.75, -0.5, 0], neck: [-0.08, 0, 0], lHip: [0, 0, 0.13], rHip: [0, 0, -0.13], lAn: [0, 0, -0.13], rAn: [0, 0, 0.13] },
};
export const mix = (a, b, k) => { const o = {}; for (const q of new Set([...Object.keys(a), ...Object.keys(b)])) { const z = q === 'drop' ? 0 : [0, 0, 0], x = a[q] ?? z, y = b[q] ?? z; o[q] = Array.isArray(x) ? x.map((v, i) => lerp(v, y[i], k)) : lerp(x, y, k); } return o; };
// Figur mit Leben: act(t, [[zeit, pose], ...], {mood, talk})
export function person(o = {}) {
  const h = makeHuman('casual', { shirt: 0x2f6fd6, pants: 0x23262e, ...o });
  if (o.kid) { h.root.scale.setScalar(o.kid === true ? 0.62 : o.kid); h.j.head.scale.setScalar(1.45); } else h.j.head.scale.setScalar(1.22);
  const seed = o.seed || 0;
  h.act = (t, keys, { mood = 0.3, talk = 0.1, amp = 1, turn = 0 } = {}) => {
    let a = typeof keys === 'string' ? [[0, keys]] : keys, p = a[0][1];
    p = typeof p === 'string' ? POSE[p] : p;
    for (const [at, q] of a.slice(1)) p = mix(p, typeof q === 'string' ? POSE[q] : q, easeInOut(range(t, at, at + 0.38)));
    const b = Math.sin(t * 2.4 + seed) * 0.02 * amp, w = Math.sin(t * 1.3 + seed * 2) * 0.035 * amp;
    const add = (k, v) => { const c = p[k] || [0, 0, 0]; return [c[0] + v[0], c[1] + v[1], c[2] + v[2]]; };
    h.setPose({ ...p, chest: add('chest', [b, w * 0.6, 0]), neck: add('neck', [-b, turn + w, w * 0.5]), lSh: add('lSh', [b * 2, 0, b]), rSh: add('rSh', [-b * 2, 0, -b]) });
    h.setMood(mood); h.setMouth(talk);
  };
  return h;
}
export function walk(h, t, speed = 1) { // Laufzyklus
  const p = t * 5.2 * speed, s = Math.sin(p), c = Math.cos(p);
  h.setPose({ drop: -0.03 + Math.abs(c) * 0.03, lHip: [-0.55 * s, 0, 0.03], rHip: [0.55 * s, 0, -0.03], lKn: [0.25 + 0.6 * Math.max(0, c), 0, 0], rKn: [0.25 + 0.6 * Math.max(0, -c), 0, 0], lSh: [0.6 * s, 0, 0.12], rSh: [-0.6 * s, 0, -0.12], lEl: [-0.6, 0, 0], rEl: [-0.6, 0, 0], chest: [0.05, 0.12 * s, 0] });
}

// ---------- Requisiten ----------
export function floppy(color = 0x2b5fd0, text = '1,44 MB') { // 0.9 breit, Front +z, wie eine 3,5 Zoll Diskette
  const g = new THREE.Group();
  g.add(box(0.9, 0.94, 0.05, mat(color, { roughness: 0.45, clearcoat: 0.3 }), [0, 0, 0], null, 0.03));
  g.add(box(0.5, 0.27, 0.062, metal(0xcfd3d8, 0.28), [0.03, 0.335, 0], null, 0.01));
  g.add(box(0.12, 0.2, 0.066, mat(0x20232a), [0.16, 0.335, 0], null, 0.01));
  g.add(box(0.68, 0.46, 0.056, mat(0xf5f3ea, { roughness: 0.8 }), [0, -0.22, 0], null, 0.01));
  const l = panel(0.62, 0.4, (x, w, h) => { x.fillStyle = '#d23b3b'; x.fillRect(0, 0, w, h * 0.16); x.fillStyle = '#1c2230'; x.font = `800 ${h * 0.3}px Cap`; x.textAlign = 'center'; x.fillText(text, w / 2, h * 0.62); x.fillStyle = '#b9bcc4'; x.fillRect(w * 0.06, h * 0.78, w * 0.88, 3); x.fillRect(w * 0.06, h * 0.92, w * 0.88, 3); }, { lit: true });
  l.position.set(0, -0.22, 0.0295); g.add(l); return shadow(g);
}
export function coin(r = 0.16, sign = '€') {
  const g = new THREE.Group(); g.add(cyl(r, r, r * 0.22, gold(), [0, 0, 0], [Math.PI / 2, 0, 0], 48));
  const ring = put(new THREE.Mesh(new THREE.TorusGeometry(r * 0.9, r * 0.07, 12, 48), gold()), [0, 0, r * 0.11]); g.add(ring); const r2 = ring.clone(); r2.position.z *= -1; g.add(r2);
  for (const s of [1, -1]) { const p = panel(r * 1.3, r * 1.3, sign, { color: '#a86a00', lit: true, px: 128 }); p.position.z = s * r * 0.125; if (s < 0) p.rotation.y = Math.PI; g.add(p); }
  return shadow(g);
}
// Muenzstapel mit variabler Hoehe: stack.set(anzahl)
export function coinStack(max = 60, r = 0.2, th = 0.045) {
  const m = new THREE.InstancedMesh(new THREE.CylinderGeometry(r, r, th * 0.86, 40), gold(), max); m.castShadow = m.receiveShadow = true; m.frustumCulled = false;
  const q = new THREE.Matrix4();
  for (let i = 0; i < max; i++) { q.makeTranslation(Math.sin(i * 7.3) * r * 0.05, th * (i + 0.5), Math.cos(i * 5.1) * r * 0.05); m.setMatrixAt(i, q); }
  m.set = n => { m.count = Math.max(0, Math.min(max, Math.round(n))); }; m.h = n => Math.round(n) * th; m.set(0); return m;
}
export function bill(text = '50', color = 0x7cc29a) {
  const g = new THREE.Group(); g.add(box(1, 0.5, 0.014, mat(color, { roughness: 0.8 }), [0, 0, 0], null, 0.006));
  for (const s of [1, -1]) { const p = panel(0.94, 0.45, (x, w, h) => { x.strokeStyle = 'rgba(255,255,255,.75)'; x.lineWidth = 6; x.strokeRect(8, 8, w - 16, h - 16); x.fillStyle = 'rgba(255,255,255,.35)'; x.beginPath(); x.arc(w * 0.5, h * 0.5, h * 0.32, 0, 7); x.fill(); x.fillStyle = '#fff'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = `800 ${h * 0.4}px Cap`; x.fillText(text, w * 0.5, h * 0.53); x.font = `800 ${h * 0.18}px Cap`; x.fillText('€', w * 0.09, h * 0.2); x.fillText('€', w * 0.91, h * 0.82); }, { lit: true }); p.position.z = s * 0.0085; if (s < 0) p.rotation.y = Math.PI; g.add(p); }
  return shadow(g);
}
export function card(color = 0x5b3df0) {
  const g = new THREE.Group(); g.add(box(0.86, 0.54, 0.02, mat(color, { roughness: 0.3, clearcoat: 1 }), [0, 0, 0], null, 0.009));
  g.add(box(0.13, 0.1, 0.024, gold(), [-0.26, 0.03, 0], null, 0.01));
  const p = panel(0.8, 0.48, (x, w, h) => { x.fillStyle = '#fff'; x.font = `800 ${h * 0.13}px Cap`; x.fillText('KARTE', w * 0.05, h * 0.18); x.fillText('••••  ••••  ••••', w * 0.05, h * 0.78); x.lineWidth = 7; x.strokeStyle = '#fff'; for (let i = 1; i < 4; i++) { x.beginPath(); x.arc(w * 0.8, h * 0.2, i * h * 0.05, -0.8, 0.8); x.stroke(); } }, { lit: true }); p.position.z = 0.0125; g.add(p); return shadow(g);
}
export function phone(draw, h = 1.6) {
  const w = h * 0.49, g = new THREE.Group(); g.add(box(w, h, h * 0.05, mat(0x14161c, { roughness: 0.25, clearcoat: 1 }), [0, 0, 0], null, h * 0.045));
  const p = panel(w * 0.92, h * 0.94, draw, { bg: '#ffffff', px: 720 }); p.position.z = h * 0.026; g.add(p); g.screen = p; shadow(g); return g;
}
export function table(w = 1.6, d = 0.9, h = 0.75, color = 0xb67a45) {
  const g = new THREE.Group(), m = mat(color, { roughness: 0.6 }); g.add(box(w, 0.07, d, m, [0, h - 0.035, 0]));
  for (const x of [-1, 1]) for (const z of [-1, 1]) g.add(box(0.07, h - 0.07, 0.07, m, [x * (w / 2 - 0.08), (h - 0.07) / 2, z * (d / 2 - 0.08)])); return shadow(g);
}
export const chair = (color = 0xe8604c) => { const m = mat(color), g = group(box(0.46, 0.06, 0.44, m, [0, 0.45, 0]), box(0.46, 0.55, 0.05, m, [0, 0.76, -0.21])); for (const x of [-1, 1]) for (const z of [-1, 1]) g.add(cyl(0.02, 0.02, 0.44, metal(), [x * 0.19, 0.22, z * 0.18])); return shadow(g); };
export function marshmallow(s = 1) { const g = group(cyl(0.1, 0.1, 0.14, mat(0xfff6f2, { roughness: 0.75, sheen: 1 }), [0, 0.07, 0])); const t = put(new THREE.Mesh(new THREE.TorusGeometry(0.082, 0.022, 14, 40), mat(0xfff6f2, { roughness: 0.75, sheen: 1 })), [0, 0.138, 0], [Math.PI / 2, 0, 0]); g.add(t); g.scale.setScalar(s); return shadow(g); }
export const plate = (r = 0.24) => shadow(group(cyl(r, r * 0.7, 0.025, mat(0x4aa3f0, { clearcoat: 1, roughness: 0.2 }), [0, 0.0125, 0]), cyl(r * 0.72, r * 0.72, 0.006, mat(0xdff0ff), [0, 0.026, 0])));
export function clock(r = 0.6) {
  const g = new THREE.Group(); g.add(cyl(r, r, 0.1, mat(0xe5483d, { clearcoat: 1, roughness: 0.3 }), [0, 0, 0], [Math.PI / 2, 0, 0], 64), cyl(r * 0.88, r * 0.88, 0.11, mat(0xfafafa), [0, 0, 0], [Math.PI / 2, 0, 0], 64));
  for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; g.add(box(r * 0.05, r * (i % 3 ? 0.1 : 0.18), 0.02, mat(0x20242c), [Math.sin(a) * r * 0.74, Math.cos(a) * r * 0.74, 0.056], [0, 0, -a], 0.005)); }
  const hand = (l, w) => { const p = new THREE.Group(); p.add(box(w, l, 0.02, mat(0x20242c), [0, l / 2, 0.075], null, 0.005)); g.add(p); return p; };
  const m = hand(r * 0.7, r * 0.05), h = hand(r * 0.45, r * 0.07); g.add(ball(r * 0.06, mat(0xe5483d), [0, 0, 0.08]));
  g.set = hours => { m.rotation.z = -hours * Math.PI * 2; h.rotation.z = -hours * Math.PI / 6; }; return shadow(g);
}
export function moth(s = 1) {
  const g = new THREE.Group(), b = mat(0x8a6a48, { roughness: 1, sheen: 1 }), w = mat(0xb99a70, { roughness: 1, side: THREE.DoubleSide }), w2 = mat(0x8d7049, { roughness: 1, side: THREE.DoubleSide });
  g.add(ball(0.09, b, [0, 0, 0], [0.8, 0.75, 2.1]), ball(0.085, mat(0xa58560, { roughness: 1 }), [0, 0.01, 0.14]), ball(0.06, b, [0, 0.01, 0.24]));
  for (const x of [-1, 1]) { g.add(ball(0.024, mat(0x141414, { clearcoat: 1, roughness: 0.1 }), [x * 0.04, 0.03, 0.28])); g.add(cyl(0.004, 0.008, 0.2, b, [x * 0.07, 0.07, 0.34], [1.0, 0, x * -0.5], 8)); for (const z of [0.1, 0.16, 0.05]) g.add(cyl(0.006, 0.006, 0.18, b, [x * 0.1, -0.08, z], [0, 0, x * 0.8], 8)); }
  const sh = new THREE.Shape(); sh.moveTo(0, 0.12); sh.bezierCurveTo(0.2, 0.34, 0.5, 0.36, 0.62, 0.26); sh.bezierCurveTo(0.6, 0.02, 0.42, -0.12, 0.3, -0.14); sh.bezierCurveTo(0.3, -0.34, 0.12, -0.36, 0, -0.14);
  const geo = new THREE.ExtrudeGeometry(sh, { depth: 0.008, bevelEnabled: false }); const W = [];
  for (const x of [1, -1]) { const p = new THREE.Group(), m = put(new THREE.Mesh(geo, w), [0, 0, 0], [Math.PI / 2, 0, 0]); m.scale.set(1, 1, 1); p.scale.x = x; p.position.set(x * 0.04, 0.04, 0.03); p.add(m); p.add(ball(0.06, w2, [0.4, 0.004, 0.12], [1, 0.12, 1]), ball(0.028, mat(0x2a1d10), [0.4, 0.008, 0.12], [1, 0.25, 1]), ball(0.045, w2, [0.2, 0.004, -0.14], [1, 0.12, 1])); g.add(p); W.push([p, x]); }
  g.flap = a => W.forEach(([p, x]) => { p.rotation.z = x * a; }); g.scale.setScalar(s); return shadow(g);
}
export function robot(color = 0xf4f6fa, accent = 0x35c5ff) {
  const g = new THREE.Group(), w = mat(color, { roughness: 0.3, clearcoat: 1 }), d = mat(0x20242e, { roughness: 0.25, clearcoat: 1 }), e = new THREE.MeshBasicMaterial({ color: accent, toneMapped: false });
  g.add(box(0.62, 0.66, 0.42, w, [0, 0.62, 0], null, 0.14), box(0.36, 0.24, 0.05, d, [0, 0.68, 0.2], null, 0.03));
  const head = new THREE.Group(); head.position.y = 1.02; g.add(head); head.add(box(0.74, 0.54, 0.5, w, [0, 0.27, 0], null, 0.17), box(0.6, 0.36, 0.06, d, [0, 0.27, 0.235], null, 0.03), cyl(0.012, 0.012, 0.16, metal(), [0, 0.6, 0]), ball(0.045, mat(0xff5a4d, { emissive: 0xff3020, emissiveIntensity: 0.6 }), [0, 0.7, 0]));
  const eyes = [-1, 1].map(x => { const m = new THREE.Mesh(new THREE.CapsuleGeometry(0.038, 0.05, 6, 16), e); m.position.set(x * 0.13, 0.3, 0.27); head.add(m); return m; });
  const sm = new THREE.Mesh(new THREE.TorusGeometry(0.07, 0.013, 8, 24, Math.PI), e); sm.rotation.z = Math.PI; sm.position.set(0, 0.19, 0.27); head.add(sm);
  const arms = [-1, 1].map(x => { const p = new THREE.Group(); p.position.set(x * 0.36, 0.84, 0); p.add(ball(0.09, d), cyl(0.05, 0.05, 0.34, w, [0, -0.2, 0]), ball(0.085, w, [0, -0.4, 0])); g.add(p); return p; });
  for (const x of [-1, 1]) g.add(cyl(0.07, 0.07, 0.24, d, [x * 0.16, 0.2, 0]), box(0.22, 0.12, 0.32, w, [x * 0.16, 0.06, 0.04], null, 0.05));
  g.act = (t, wave = 1) => { const bl = (t * 0.7) % 1 > 0.94 ? 0.1 : 1; eyes.forEach(m => (m.scale.y = bl)); head.rotation.set(Math.sin(t * 2) * 0.04, Math.sin(t * 1.2) * 0.15, Math.sin(t * 1.7) * 0.05); arms[0].rotation.set(0, 0, -0.2 + Math.sin(t * 2) * 0.05); arms[1].rotation.set(0, 0, wave ? 2.5 + Math.sin(t * 9) * 0.3 : 0.2); };
  return shadow(g);
}
export function arrow(color = 0xe8262b) {
  const m = mat(color, { roughness: 0.35, clearcoat: 0.6 }), g = new THREE.Group(), s = cyl(0.07, 0.07, 1, m), h = put(new THREE.Mesh(new THREE.ConeGeometry(0.18, 0.32, 32), m), [0, 0, 0]);
  g.add(s, h); g.setLen = L => { s.scale.y = Math.max(L, 0.01); s.position.y = L / 2; h.position.y = L + 0.14; }; g.setLen(1); return g;
}
export function brain() { // Cartoon Gehirn mit Augen, etwa 0.8 breit, Gesicht nach +z
  const g = new THREE.Group(), m = mat(0xff8fa8, { roughness: 0.45, clearcoat: 0.5 }); for (const s of [-1, 1]) for (let i = 0; i < 26; i++) { const y = 1 - (i + 0.5) / 13, r = Math.sqrt(1 - y * y), a = i * 2.4, b = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.055, 8, 18, 4.2), m); b.position.set(s * 0.17 + Math.cos(a) * r * 0.2, y * 0.27, Math.sin(a) * r * 0.36); b.lookAt(s * 0.17 + Math.cos(a) * r * 2, y * 2.7, Math.sin(a) * r * 3.6); g.add(b); }
  for (const s of [-1, 1]) g.add(ball(0.24, m, [s * 0.16, 0, 0], [0.95, 1.1, 1.5]));
  g.eyes = [-1, 1].map(x => { const e = group(ball(0.1, mat(0xffffff, { clearcoat: 1, roughness: 0.1 })), ball(0.05, mat(0x15181f), [0, 0, 0.07])); e.position.set(x * 0.15, 0.05, 0.42); g.add(e); return e; }); return shadow(g);
}
export function book(w = 1.3, h = 0.95) { // aufgeschlagen, liegt flach (y oben)
  const g = new THREE.Group(); g.add(box(w * 1.05, 0.03, h * 1.05, mat(0x5a3a24), [0, 0.015, 0]));
  for (const x of [-1, 1]) g.add(box(w * 0.5, 0.06, h, mat(0xf3ead2, { roughness: 0.9 }), [x * w * 0.252, 0.055, 0], [0, 0, x * 0.03], 0.015)); return shadow(g);
}
export function skyline(n = 26, z = -14, seed = 1) { // bunte Haeuser im Hintergrund
  const g = new THREE.Group(), C = [0xf28f6b, 0xf5c55a, 0x7cc7d9, 0xe97b8f, 0x9bcf8d, 0xf2efe6]; let r = seed * 9301;
  const R = () => (r = (r * 9301 + 49297) % 233280) / 233280;
  for (let i = 0; i < n; i++) { const w = 1.4 + R() * 1.4, h = 2 + R() * 5, x = (i - n / 2) * 1.9, m = mat(C[i % C.length], { roughness: 0.85 }); g.add(box(w, h, 1.5, m, [x, h / 2, z - R() * 3])); const win = mat(0xdff2ff, { roughness: 0.2 }); for (let y = 0.8; y < h - 0.5; y += 0.8) for (let k = -1; k <= 1; k += 2) g.add(box(0.32, 0.42, 0.05, win, [x + k * w * 0.22, y, z - R() * 0 + 0.77 - 0])); }
  return g;
}
export const ground = (color = 0x8ccf7a, r = 40) => { const m = new THREE.Mesh(new THREE.CircleGeometry(r, 64), mat(color, { roughness: 1 })); m.rotation.x = -Math.PI / 2; m.position.y = 0.002; m.receiveShadow = true; return m; };
export const dof = (c, p, a = 0.003) => ({ focus: c.position.distanceTo(Array.isArray(p) ? V(...p) : p), aperture: a, maxblur: 0.01 });
export const noGround = s => s.traverse(o => { if (o.material?.isShadowMaterial) o.visible = false; });

// ---------- Haeufige Helfer ----------
// Szene kurz: sc({fov, sh}, (scene, cam, dur, at) => t => {...})
export const sc = (o, f) => ({ makeStage, dur, at }) => { const s = makeStage({ shadowSize: o.sh || 3 }), c = cam(o.fov || 38), u = f(s, c, dur, at); return { scene: s, camera: c, update: t => u(t) || {} }; };
export function cross(sz = 0.8) { const X = new THREE.Group(), m = mat(0xe8262b, { clearcoat: 1, roughness: 0.3 }); for (const r of [0.8, -0.8]) X.add(box(sz, sz * 0.2, 0.1, m, [0, 0, 0], [0, 0, r])); return shadow(X); }
export const room = (s, z = -1.2, wall = 0xbfd9f7, floor = 0xb98a5e) => { s.add(box(9, 5, 0.1, mat(wall, { roughness: 0.9 }), [0, 2.5, z]), box(9, 0.16, 0.06, mat(0xffffff), [0, 0.08, z + 0.07]), ground(floor)); };
// Sprechblase, Spitze unten (tip -1 links, 1 rechts). Schaut nach +z
export function bubble(text, w = 0.9, h = 0.42, color = '#1b2130', tip = -1, bg = 0xffffff) { const g = new THREE.Group(), m = mat(bg, { roughness: 0.5, clearcoat: 0.4 }); g.add(box(w, h, 0.08, m, [0, 0, 0], null, 0.038)); const c = new THREE.Mesh(new THREE.ConeGeometry(0.08, 0.24, 4), m); c.position.set(tip * w * 0.28, -h / 2 - 0.07, 0); c.rotation.z = Math.PI + tip * 0.35; g.add(c); const p = panel(w * 0.9, h * 0.86, text, { color }); p.position.z = 0.045; g.add(p); return shadow(g); }

// Hand an einen Punkt fuehren (nach act aufrufen), k = Groesse der Figur. Ergebnis: Weltposition der Faust
export function reach(h, side, p, k = 1, hint = V(0, 0, 1)) { ikArm(h, side, V(...p), V(p[0] + (side === 'l' ? 0.7 : -0.7), 0.3, p[2] - 0.6), hint, 0.3 * k, 0.335 * k); return h.j[side + 'Wr'].localToWorld(V(0, -0.06, 0.01)); }
// Papierflieger fuer den Weiterleiten Satz, Nase nach +x. plane.fly(t, start, ende, [von], [nach])
export function plane(k = 0.42, color = 0xffffff) {
  const g = new THREE.Group(), tri = (v, c) => { const b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); b.computeVertexNormals(); const m = new THREE.Mesh(b, mat(c, { side: THREE.DoubleSide, roughness: 0.7 })); m.castShadow = true; g.add(m); };
  tri([0.6, 0, 0, -0.5, 0.1, 0.42, -0.4, 0, 0.05], color); tri([0.6, 0, 0, -0.5, 0.1, -0.42, -0.4, 0, -0.05], color); tri([0.6, 0, 0, -0.4, 0, 0.05, -0.45, -0.22, 0], 0xb9d4f5); tri([0.6, 0, 0, -0.4, 0, -0.05, -0.45, -0.22, 0], 0xb9d4f5);
  g.scale.setScalar(k);
  g.fly = (t, a, b, A, B, high = 0.35) => { const f = u => V(lerp(A[0], B[0], u), lerp(A[1], B[1], u) + Math.sin(u * Math.PI) * high, lerp(A[2], B[2], u)), u = easeInOut(range(t, a, b)), p = f(u), d = f(Math.min(1, u + 0.02)).sub(f(Math.max(0, u - 0.02))); g.visible = t >= a; g.position.copy(p); g.position.y += u >= 1 ? Math.sin((t - b) * 5) * 0.02 : 0; g.rotation.set(0.5 + Math.sin(t * 6) * 0.12, 0, Math.atan2(d.y, d.x), 'ZYX'); if (d.x < 0) g.rotation.x += Math.PI; };
  return g;
}

// ---------- Abspann: Folgen (ab 2027-01-01, kein Verweis auf die Bio mehr im Reel) ----------
function outro({ makeStage, meta, lang, dur }) {
  const de = lang !== 'en', scene = makeStage({ shadowSize: 3 }), hex = meta.accent || 0x35c5ff, col = '#' + new THREE.Color(hex).getHexString();
  const rb = robot(0xf4f6fa, hex); rb.position.set(-0.44, 0, 0.1); rb.scale.setScalar(0.92); rb.rotation.y = 0.25; scene.add(rb);
  const draw = on => (x, w, h) => {
    x.fillStyle = '#f4f6fb'; x.fillRect(0, 0, w, h); x.fillStyle = col; x.beginPath(); x.arc(w / 2, h * 0.2, w * 0.2, 0, 7); x.fill();
    x.fillStyle = '#fff'; x.font = `800 ${w * 0.17}px Cap`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(de ? 'KI' : 'AI', w / 2, h * 0.204);
    x.fillStyle = '#1b2130'; let f = w * 0.085; x.font = `800 ${f}px Cap`; const hd = meta.handle || ''; while (x.measureText(hd).width > w * 0.9) x.font = `800 ${--f}px Cap`; x.fillText(hd, w / 2, h * 0.37);
    x.fillStyle = on ? '#dfe4ee' : '#1877ff'; x.beginPath(); x.roundRect(w * 0.08, h * 0.44, w * 0.84, h * 0.13, h * 0.035); x.fill(); x.fillStyle = on ? '#1b2130' : '#fff'; x.font = `800 ${w * 0.115}px Cap`; x.fillText(on ? (de ? 'GEFOLGT ✓' : 'FOLLOWING ✓') : (de ? 'FOLGEN' : 'FOLLOW'), w / 2, h * 0.508);
    const C = ['#ffd0a8', '#bfe3ff', '#ffc4d0', '#cfeec0', '#ffe59a', '#dccfff']; for (let i = 0; i < 6; i++) { x.fillStyle = C[i]; x.fillRect(w * (0.04 + (i % 3) * 0.31), h * (0.63 + Math.floor(i / 3) * 0.175), w * 0.29, h * 0.16); }
  };
  const ph = new THREE.Group(), off = phone(draw(false), 1.8), on = phone(draw(true), 1.8); ph.add(off, on); scene.add(ph);
  // Tipp Finger
  const fg = new THREE.Group(), sk = mat(0xf0b58c, { roughness: 0.6 }), fi = new THREE.Mesh(new THREE.CapsuleGeometry(0.055, 0.34, 8, 20), sk); fi.position.y = -0.22; fg.add(fi, ball(0.13, sk, [0.03, -0.5, 0], [1.1, 1, 0.9]), cyl(0.14, 0.16, 0.26, mat(hex), [0.05, -0.72, 0])); fg.rotation.z = 0.3; scene.add(shadow(fg));
  const hs = new THREE.Shape(); hs.moveTo(0, -0.1); hs.bezierCurveTo(-0.16, 0.01, -0.1, 0.13, 0, 0.05); hs.bezierCurveTo(0.1, 0.13, 0.16, 0.01, 0, -0.1);
  const hg = new THREE.ExtrudeGeometry(hs, { depth: 0.035, bevelSize: 0.014, bevelThickness: 0.014, bevelSegments: 4 }), hm = mat(0xff3f5f, { clearcoat: 1, roughness: 0.25 });
  const H = Array.from({ length: 16 }, (_, i) => { const m = new THREE.Mesh(hg, hm); m.castShadow = true; scene.add(m); return [m, (i * 0.618) % 1, (i * 0.377) % 1, i]; });
  const c = cam(34), T = dur * 0.6;
  return { scene, camera: c, update(t) {
    sfx(t, T, 'glocke'); const ja = t >= T;
    rb.act(t + 1, 1); rb.position.y = Math.abs(Math.sin(t * (ja ? 7 : 3))) * (ja ? 0.09 : 0.03);
    off.visible = !ja; on.visible = ja; const press = Math.exp(-(((t - T) / 0.09) ** 2));
    ph.scale.setScalar(pop(t, 0.14, 0.45) * (1 - 0.04 * press)); ph.position.set(0.42, 1.05 + Math.sin(t * 1.8) * 0.02, 0.3); ph.rotation.set(0, -0.24 + Math.sin(t * 1.1) * 0.06, 0);
    const k = easeInOut(range(t, T - 0.75, T)), weg = easeIn(range(t, T + 0.35, T + 0.9)); fg.visible = t > T - 0.75; fg.position.set(lerp(0.95, 0.44, k) + weg * 0.5, lerp(0.25, 1.0, k) - weg * 1.1, 0.62 - 0.1 * press);
    H.forEach(([m, x, z, i]) => { const a = t - T - i * 0.05; m.visible = a > 0; m.position.set(0.42 + (x - 0.5) * 1.9 * Math.min(1, a * 1.4), 1.1 + a * (0.9 + z * 0.9), 0.25 - z * 0.7); m.rotation.set(0, Math.sin(a * 4 + i) * 0.6, Math.sin(a * 3 + i) * 0.3); m.scale.setScalar(Math.max(0.0001, Math.min(1, a * 5) * (1 - range(a, 1.1, 1.6)))); });
    place(c, [Math.sin(t * 0.35) * 0.35, 1.25, lerp(5.2, 4.7, smooth(t / dur))], [0, 0.95, 0]); return { dof: dof(c, [0, 1, 0.3], 0.002), bloom: 0.35 };
  } };
}
