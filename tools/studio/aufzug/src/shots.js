import * as THREE from 'three';
import { makeHuman } from './human.js';
import { glowSprite, sparks, streak, rippleOverlay } from './props.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';

// ---------- Timing aus der Stimme (audio/timing.json) ----------
let TM;
try { TM = await (await fetch('./audio/timing.json')).json(); }
catch { TM = { duration: 30, sentences: Array.from({ length: 8 }, (_, i) => ({ text: '', start: i * 3.7, end: i * 3.7 + 3.4 })) }; }
const S = TM.sentences;
export const DURATION = TM.duration;
const st = i => (i === 0 ? 0 : (S[i - 1].end + S[i].start) / 2);
const en = i => (i === S.length - 1 ? DURATION + 1 : st(i + 1));

// Untertitel: 1 bis 3 Woerter, nach Zeichenlaenge verteilt
export const CAPTIONS = [];
for (const s of S) {
  const words = s.text.split(/\s+/).filter(Boolean), chunks = [];
  let cur = [];
  for (const w of words) {
    cur.push(w);
    const L = cur.join(' ').length;
    if (cur.length >= 3 || L >= 13 || /[.,:!?]$/.test(w)) { chunks.push(cur.join(' ')); cur = []; }
  }
  if (cur.length) chunks.push(cur.join(' '));
  const total = chunks.reduce((a, c) => a + c.length + 2, 0);
  let t = s.start;
  for (const c of chunks) { CAPTIONS.push([t, c.replace(/[.,:]$/, '')]); t += (s.end - s.start) * (c.length + 2) / total; }
  CAPTIONS.push([s.end + 0.05, '']);
}
export const FADES = [[st(2) - 0.16, st(2) - 0.04, st(2) + 0.04, st(2) + 0.2]];

// ---------- Bausteine ----------
const shadow = o => { o.traverse(c => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } }); return o; };
const box = (w, h, d, mat, p = [0, 0, 0]) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(...p); return m; };
const MAT = {
  wall: new THREE.MeshStandardMaterial({ color: 0xc7ccd3, metalness: 0.55, roughness: 0.32 }),
  floor: new THREE.MeshStandardMaterial({ color: 0x5a5f66, metalness: 0.3, roughness: 0.6 }),
  frame: new THREE.MeshStandardMaterial({ color: 0x8e959e, metalness: 0.7, roughness: 0.3 }),
  lamp: new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xfff4dc, emissiveIntensity: 2.2 }),
  steelY: new THREE.MeshStandardMaterial({ color: 0xf2b630, metalness: 0.35, roughness: 0.45 }),
  rail: new THREE.MeshStandardMaterial({ color: 0x3b4048, metalness: 0.8, roughness: 0.35 }),
  red: new THREE.MeshStandardMaterial({ color: 0xe8262b, emissive: 0x6a0608, emissiveIntensity: 0.6, roughness: 0.4 }),
  green: new THREE.MeshStandardMaterial({ color: 0x2fd36b, emissive: 0x0a5a24, emissiveIntensity: 0.6, roughness: 0.4 }),
  cable: new THREE.MeshStandardMaterial({ color: 0x222428, metalness: 0.6, roughness: 0.5 }),
  brake: new THREE.MeshStandardMaterial({ color: 0xd8342c, metalness: 0.5, roughness: 0.35 }),
};
const CH = 2.35;
function cabin(CW = 1.4, CD = 1.4) {
  const g = new THREE.Group();
  const fl = box(CW, 0.08, CD, MAT.floor, [0, 0.04, 0]); g.add(fl); g.userData.floor = fl;
  g.add(box(CW, CH, 0.05, MAT.wall, [0, CH / 2, -CD / 2]));
  g.add(box(0.05, CH, CD, MAT.wall, [-CW / 2, CH / 2, 0]));
  g.add(box(0.05, CH, CD, MAT.wall, [CW / 2, CH / 2, 0]));
  const roof = box(CW + 0.1, 0.1, CD + 0.1, MAT.frame, [0, CH + 0.05, 0]); g.add(roof);
  const lamp = box(0.7, 0.02, 0.5, MAT.lamp, [0, CH - 0.01, 0]); g.add(lamp); g.userData.top = [roof, lamp];
  for (const s of [-1, 1]) g.add(box(0.1, CH, 0.1, MAT.frame, [s * (CW / 2), CH / 2, CD / 2]));
  g.add(box(0.06, 0.6, 0.06, MAT.cable, [0, CH + 0.4, 0]));
  const l = new THREE.PointLight(0xfff1da, 1.6, 4); l.position.set(0, CH - 0.25, 0.1); g.add(l);
  return shadow(g);
}
// offenes Gerüst (Schacht), floors Etagen zu je 3 m, nach unten ab y=0
function tower(floors) {
  const g = new THREE.Group(), H = floors * 3;
  for (const x of [-1.05, 1.05]) for (const z of [-1.05, 1.05]) g.add(box(0.12, H, 0.12, MAT.steelY, [x, H / 2, z]));
  for (const x of [-0.82, 0.82]) g.add(box(0.06, H, 0.06, MAT.rail, [x, H / 2, -0.1]));
  for (let i = 0; i <= floors; i++) {
    const y = i * 3;
    g.add(box(2.22, 0.12, 0.12, MAT.steelY, [0, y, -1.05]));
    g.add(box(0.12, 0.12, 2.22, MAT.steelY, [-1.05, y, 0]));
    g.add(box(0.12, 0.12, 2.22, MAT.steelY, [1.05, y, 0]));
    const d = box(2.9, 0.18, 0.18, MAT.steelY, [0, y + 1.5, -1.05]); d.rotation.z = 0.9; g.add(d);
  }
  return shadow(g);
}
function arrow(mat, len = 1) {
  const g = new THREE.Group();
  const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 1, 20), mat);
  const head = new THREE.Mesh(new THREE.ConeGeometry(0.17, 0.32, 24), mat);
  g.add(shaft, head);
  g.setLen = L => { shaft.scale.y = Math.max(L, 0.01); shaft.position.y = L / 2; head.position.y = L + 0.16; };
  g.setLen(len);
  return shadow(g);
}
const noGround = scene => scene.traverse(o => { if (o.material?.isShadowMaterial) o.visible = false; });
const SHIRT = 0x2f6fd6;
const STAND = { lSh: [0.05, 0, 0.16], rSh: [0.05, 0, -0.16], lEl: [-0.25, 0, 0], rEl: [-0.25, 0, 0], lHip: [0, 0, 0.07], rHip: [0, 0, -0.07], lAn: [0, 0, -0.07], rAn: [0, 0, 0.07] };
const SCARED = { ...STAND, lSh: [-0.2, 0, 0.6], rSh: [-0.2, 0, -0.6], lEl: [-1.4, 0, 0], rEl: [-1.4, 0, 0], neck: [-0.15, 0, 0], drop: -0.02 };
const CROUCH = { lHip: [-0.95, 0, 0.12], rHip: [-0.95, 0, -0.12], lKn: [1.6, 0, 0], rKn: [1.6, 0, 0], lAn: [-0.6, 0, 0], rAn: [-0.6, 0, 0], spine: [0.35, 0, 0], lSh: [0.7, 0, 0.25], rSh: [0.7, 0, -0.25], lEl: [-0.3, 0, 0], rEl: [-0.3, 0, 0], drop: -0.34 };
const AIR = { lHip: [-0.55, 0, 0.12], rHip: [-0.55, 0, -0.12], lKn: [0.9, 0, 0], rKn: [0.9, 0, 0], lAn: [0.2, 0, 0], rAn: [0.2, 0, 0], lSh: [-2.7, 0, 0.3], rSh: [-2.7, 0, -0.3], lEl: [-0.2, 0, 0], rEl: [-0.2, 0, 0], neck: [-0.2, 0, 0] };
const mix = (a, b, k) => { const o = {}; for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) { const x = a[key] ?? (key === 'drop' ? 0 : [0, 0, 0]), y = b[key] ?? (key === 'drop' ? 0 : [0, 0, 0]); o[key] = Array.isArray(x) ? x.map((v, i) => lerp(v, y[i], k)) : lerp(x, y, k); } return o; };
function jumpPose(h, k) { // 0 stehen, 0.5 hocken, 1 in der Luft
  h.setPose(k < 0.5 ? mix(SCARED, CROUCH, smooth(k * 2)) : mix(CROUCH, AIR, easeOut((k - 0.5) * 2)));
}
const dofOn = (c, p, a = 0.004) => ({ focus: c.position.distanceTo(p), aperture: a, maxblur: 0.01 });

// ============ 1: Kabine stuerzt, Mann springt ============
function shotFall(variant) {
  return ({ makeStage }) => {
    const scene = makeStage({ shadowSize: 3, sun: 2.4 }); noGround(scene);
    const tw = tower(40); scene.add(tw);
    const cb = cabin(); scene.add(cb);
    const man = makeHuman('casual', { shirt: SHIRT }); man.root.rotation.y = 0.15; cb.add(man.root);
    const lines = []; for (let i = 0; i < 14; i++) { const s = streak(0xffffff); scene.add(s); lines.push(s); }
    const c = cam(variant ? 30 : 36);
    return {
      scene, camera: c,
      update(t) {
        const L = en(variant) - st(variant);
        tw.position.y = -110 + t * 9;                      // Gerüst rauscht nach oben = Kabine faellt
        const jk = variant === 0 ? range(t, L * 0.45, L * 0.95) : range(t, 0.2, L * 0.7);
        jumpPose(man, jk);
        man.root.position.y = jk > 0.5 ? 0.35 * Math.sin(Math.PI * (jk - 0.5) * 2) * 0.6 : 0;
        man.setMouth(variant ? 0.2 : 0.7);
        lines.forEach((s, i) => { const x = ((i * 0.37) % 1 - 0.5) * 2.6, z = (((i * 0.61) % 1) - 0.5) * 2 + 0.6, y = ((i * 1.7 - t * 14) % 6 + 6) % 6 - 1; s.set(V(x, y, z), V(x, y + 1.2, z), 0.004, 0.35); });
        const sh = shake(t * 3, 4, variant);
        if (variant === 0) place(c, [0.2 + sh[0] * 3, 1.5 + sh[1] * 3, 4.2], [0, 1.15, 0]);
        else place(c, [0.9 + sh[0], 1.55 + sh[1], 2.4 - t * 0.12], [0, 1.35, 0]);
        return { dof: dofOn(c, V(0, 1.3, 0)), bloom: 0.5 };
      },
    };
  };
}

// ============ 3: gleich schnell, zwei gleich lange rote Pfeile ============
function shotSame({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 }); noGround(scene);
  const tw = tower(40); scene.add(tw);
  const cb = cabin(); scene.add(cb);
  const man = makeHuman('casual', { shirt: SHIRT }); man.root.rotation.y = 0.35; cb.add(man.root);
  const a1 = arrow(MAT.red), a2 = arrow(MAT.red);
  a1.rotation.z = Math.PI; a2.rotation.z = Math.PI; a1.position.set(-1.5, 2.2, 1.25); a2.position.set(0.42, 2.6, 0.95);
  scene.add(a1, a2);
  const c = cam(40);
  return {
    scene, camera: c,
    update(t) {
      tw.position.y = -110 + t * 9;
      man.setPose(SCARED); man.setMouth(0.4);
      const k = easeOut(range(t, 0.3, 1.2));
      a1.setLen(1.4 * k); a2.setLen(1.4 * k);
      a1.position.y = 1.0 + 1.4 * k + 0.32; a2.position.y = 0.6 + 1.4 * k + 0.32;
      place(c, [1.3, 1.8, 5.6], [-0.35, 1.35, 0]);
      return { dof: dofOn(c, V(0, 1.3, 0), 0.002), bloom: 0.45 };
    },
  };
}

// ============ 4: kleiner gruener Pfeil hoch gegen riesigen roten runter ============
function shotArrows({ makeStage }) {
  const scene = makeStage({ shadowSize: 2.5 });
  const man = makeHuman('casual', { shirt: SHIRT }); scene.add(man.root);
  const up = arrow(MAT.green), dn = arrow(MAT.red);
  up.position.set(-0.75, 0.2, 0.2); dn.rotation.z = Math.PI; dn.position.set(0.75, 4.2, 0.2);
  scene.add(up, dn);
  const c = cam(36);
  return {
    scene, camera: c,
    update(t) {
      const jk = range(t, 0.1, 1.1);
      jumpPose(man, jk); man.root.position.y = jk > 0.5 ? 0.28 * Math.sin(Math.PI * (jk - 0.5) * 2) : 0;
      man.setMouth(0.3);
      up.setLen(0.5 * easeOut(range(t, 0.5, 1.2)));
      const L = 3.4 * easeOut(range(t, 1.0, 2.0)); dn.setLen(L); dn.position.y = 0.3 + L + 0.32;
      place(c, [0, 1.6 + t * 0.05, 5.4 + t * 0.15], [0, 1.6, 0]);
      return { dof: dofOn(c, V(0, 1.2, 0), 0.002), bloom: 0.4 };
    },
  };
}

// ============ 5: weit, viele Etagen, Kabine faellt ============
function shotWide({ makeStage }) {
  const scene = makeStage({ shadowSize: 6, sunDir: [-4, 10, 5] });
  const tw = tower(18); scene.add(tw);
  const cb = cabin(); scene.add(cb);
  const s1 = streak(0xffffff), s2 = streak(0xffffff); scene.add(s1, s2);
  const c = cam(42);
  return {
    scene, camera: c,
    update(t) {
      const y = Math.max(0.1, 45 - 4.5 * (t + 1) ** 2);
      cb.position.y = y;
      s1.set(V(-0.5, y + CH, 0.75), V(-0.5, y + CH + 4, 0.75), 0.012, 0.5); s2.set(V(0.5, y + CH, 0.75), V(0.5, y + CH + 3, 0.75), 0.012, 0.5);
      place(c, [9, y * 0.6 + 6, 20], [0, y + 1, 0]);
      return { bloom: 0.4 };
    },
  };
}

// ============ 6: falsches Timing, Aufprall ============
function shotImpact({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 });
  const tw = tower(4); scene.add(tw);
  const cb = cabin(); scene.add(cb);
  const man = makeHuman('casual', { shirt: SHIRT }); man.root.rotation.y = 0.2; cb.add(man.root);
  const sp = sparks(140, { speed: 3, spread: 1.6, dir: V(0, 0.3, 1), seed: 4 }); scene.add(sp);
  const sp2 = sparks(120, { speed: 3, spread: 1.6, dir: V(0, 0.3, -1), seed: 7 }); scene.add(sp2);
  const rip = rippleOverlay(cb.userData.floor);
  const c = cam(38);
  const TI = 1.1; // Aufprall
  return {
    scene, camera: c,
    update(t) {
      const y = t < TI ? 6 * (1 - t / TI) ** 2 * 1.0 + 0.0 : 0; cb.position.y = Math.max(0, y);
      const jk = range(t, 0.0, 0.7); jumpPose(man, jk);
      man.root.position.y = jk > 0.5 ? Math.max(0, 0.3 * Math.sin(Math.PI * (jk - 0.5) * 2)) : 0;
      if (t > TI) { man.setPose(mix(CROUCH, SCARED, smooth(range(t, TI + 0.4, TI + 1.4)))); man.root.position.y = 0; }
      man.setMouth(t > TI ? 0.9 : 0.5);
      sp.update(t - TI); sp2.update(t - TI);
      sp.position.set(0, 0.05, 0.7); sp2.position.set(0, 0.05, -0.7);
      const it = t - TI;
      rip.material.uniforms.uCenter.value.set(0, 0, 0); rip.material.uniforms.uRadius.value = it > 0 ? easeOut(range(it, 0, 0.6)) * 1.2 : 0;
      rip.material.uniforms.uAmp.value = it > 0 ? 1 - range(it, 0.6, 1.6) : 0; rip.material.uniforms.uTime.value = t;
      const sh = it > 0 && it < 0.5 ? shake(t * 6, 14 * (1 - it / 0.5), 3) : [0, 0, 0];
      place(c, [1.6 + sh[0] * 4, 1.3 + sh[1] * 4, 3.6], [0, 0.9, 0]);
      return { dof: dofOn(c, V(0, 0.9, 0), 0.003), bloom: 0.6 };
    },
  };
}

// ============ 7: flach hinlegen, Aufprall verteilt sich ============
function shotFlat({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-1, 8, 2] });
  const cb = cabin(2.0, 2.3); scene.add(cb); cb.userData.top.forEach(o => (o.visible = false));
  const man = makeHuman('casual', { shirt: SHIRT });
  man.root.rotation.x = -Math.PI / 2; man.root.position.set(0, 0.2, 0.85); cb.add(man.root);
  man.setPose({ lSh: [0, 0, 0.9], rSh: [0, 0, -0.9], lHip: [0, 0, 0.15], rHip: [0, 0, -0.15] });
  const rip = rippleOverlay(cb.userData.floor);
  const c = cam(40);
  return {
    scene, camera: c,
    update(t) {
      man.setMouth(0.1);
      const k = range(t, 0.8, 2.6);
      rip.material.uniforms.uCenter.value.set(0, 0, 0); rip.material.uniforms.uRadius.value = easeOut(k) * 1.6;
      rip.material.uniforms.uAmp.value = k > 0 ? 0.9 : 0; rip.material.uniforms.uTime.value = t; rip.material.uniforms.uRings.value = 60;
      c.position.set(0.35, 3.3 - t * 0.12, 0.6); c.up.set(0, 0, -1); c.lookAt(0, 0, -0.05);
      return { bloom: 0.45 };
    },
  };
}

// ============ 8: Fangbremse greift, Mann erleichtert ============
function shotBrake({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 }); noGround(scene);
  const tw = tower(40); scene.add(tw);
  const cb = cabin(); scene.add(cb);
  const man = makeHuman('casual', { shirt: SHIRT }); man.root.rotation.y = 0.25; cb.add(man.root);
  const jaws = [];
  for (const x of [-0.82, 0.82]) for (const s of [-1, 1]) { const j = box(0.08, 0.22, 0.1, MAT.brake); j.position.set(x + s * 0.12, 0.05, -0.1); cb.add(j); jaws.push([j, x, s]); }
  const sps = [-0.82, 0.82].map((x, i) => { const p = sparks(90, { speed: 2.2, spread: 1.2, dir: V(0, -1, 0.6), seed: 11 + i, gravity: -5 }); p.position.set(x, 0.05, -0.05); scene.add(p); return p; });
  const c = cam(38);
  const TB = 0.9;
  return {
    scene, camera: c,
    update(t) {
      // Geschwindigkeit sinkt nach dem Greifen auf 0
      const v = t < TB ? 9 : Math.max(0, 9 * (1 - (t - TB) / 0.7));
      const pos = t < TB ? t * 9 : TB * 9 + 9 * Math.min(t - TB, 0.7) - 9 * Math.min(t - TB, 0.7) ** 2 / (2 * 0.7);
      tw.position.y = -110 + pos;
      const k = easeOut(range(t, TB - 0.15, TB));
      jaws.forEach(([j, x, s]) => { j.position.x = x + s * lerp(0.12, 0.07, k); });
      sps.forEach(p => p.update(v > 0.2 && t > TB ? (t - TB) % 0.5 : -1));
      const calm = smooth(range(t, TB + 0.8, TB + 1.8));
      man.setPose(mix(SCARED, { ...STAND, neck: [0.05, 0, 0], drop: 0 }, calm)); man.setMouth(lerp(0.6, 0.15, calm));
      const sh = t > TB && t < TB + 0.7 ? shake(t * 6, 8, 5) : [0, 0, 0];
      const k2 = smooth(range(t, TB + 1.2, TB + 3));
      const look = [lerp(0.82, 0, k2), lerp(0.08, 1.45, k2), lerp(-0.1, 0, k2)];
      place(c, [lerp(1.45, 0.45, k2) + sh[0] * 3, lerp(0.3, 1.55, k2) + sh[1] * 3, lerp(0.85, 2.9, k2)], look);
      return { dof: dofOn(c, V(...look)), bloom: 0.6 };
    },
  };
}

export const SHOTS = [
  { start: st(0), end: en(0), build: shotFall(0) },
  { start: st(1), end: en(1), build: shotFall(1) },
  { start: st(2), end: en(2), build: shotSame },
  { start: st(3), end: en(3), build: shotArrows },
  { start: st(4), end: en(4), build: shotWide },
  { start: st(5), end: en(5), build: shotImpact },
  { start: st(6), end: en(6), build: shotFlat },
  { start: st(7), end: en(7), build: shotBrake },
];
