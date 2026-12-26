import * as L from '../../core/src/lib.js';
const { V, cam, place, person, floppy, pop, range, smooth, easeInOut, easeOut, lerp, dof, label, mat, box, THREE } = L;
const P = () => person({ shirt: 0xff7a3c, hair: 0x2b1c12, beard: false });
const handy = () => L.phone((x, w, h) => { const g = x.createLinearGradient(0, 0, w, h); g.addColorStop(0, '#5b3df0'); g.addColorStop(1, '#35c5ff'); x.fillStyle = g; x.fillRect(0, 0, w, h); x.fillStyle = '#fff'; x.textAlign = 'center'; x.font = `800 ${w * 0.4}px Cap`; x.fillText('128', w / 2, h * 0.47); x.font = `800 ${w * 0.2}px Cap`; x.fillText('GB', w / 2, h * 0.6); }, 1.5);
function s1({ makeStage, dur }) { // Handy riesig neben Mann, dann regnen Disketten
  const s = makeStage(), h = P(), p = handy(); h.root.position.set(-0.5, 0, 0); s.add(h.root, p); const c = cam(36);
  return { scene: s, camera: c, update(t) {
    h.act(t, [[0, 'stand'], [0.35, 'point']], { mood: 0.6, talk: 0.35 }); h.root.rotation.y = 0.55;
    p.scale.setScalar(pop(t, 0, 0.45)); p.position.set(0.4, 1.05 + Math.sin(t * 2) * 0.02, 0.1); p.rotation.y = lerp(-1.6, -0.25, easeOut(range(t, 0, 0.7)));
    place(c, [0.15, 1.3, lerp(4.7, 3.9, smooth(t / dur))], [0, 1.02, 0]); return { dof: dof(c, [0, 1.1, 0], 0.002) }; } };
}
function s2({ makeStage, dur }) { // Disketten regnen
  const s = makeStage(), h = P(); s.add(h.root); const C = [0x2b5fd0, 0xe2483d, 0x22252d, 0xf2b630, 0x2fa866];
  const F = Array.from({ length: 34 }, (_, i) => { const f = floppy(C[i % 5]); f.scale.setScalar(0.42); s.add(f); return f; }); const c = cam(38);
  return { scene: s, camera: c, update(t) { h.act(t, 'shrug', { mood: 1, talk: 0.5 });
    F.forEach((f, i) => { const x = ((i * 0.618) % 1 - 0.5) * 3, z = ((i * 0.37) % 1 - 0.65) * 2.2, a = t + 0.25 - i * 0.045, y = Math.max(0.03, 4.2 - 4.4 * a * a); f.visible = a > 0; const fl = y <= 0.03; f.position.set(x + (Math.abs(x) < 0.4 && z > -0.4 ? Math.sign(x || 1) * 0.5 : 0), y + (fl ? (i % 4) * 0.012 : 0), z); f.rotation.set(fl ? -Math.PI / 2 : a * 3 + i, fl ? 0 : a * 2, i); });
    place(c, [0.4, 1.7, 4.4 - t * 0.2], [0, 1.0, 0]); return { dof: dof(c, [0, 1.2, 0], 0.003) }; } };
}
function s3({ makeStage, dur }) { // eine Diskette nah
  const s = makeStage({ shadowSize: 2 }), f = floppy(); s.add(f); const l = label('1,44 MB', 0.2, '#ffc400'); s.add(l); const c = cam(32);
  return { scene: s, camera: c, update(t) { f.position.set(0, 1.0 + Math.sin(t * 2) * 0.02, 0); f.rotation.set(0.06, lerp(-2.4, 0.18, easeOut(range(t, 0, 0.9))) + Math.sin(t) * 0.1, 0); f.scale.setScalar(1.25);
    l.position.set(0, 1.92, 0.1); l.scale.setScalar(pop(t, 0.8)); place(c, [0.3, 1.15, 4.0 - t * 0.2], [0, 1.1, 0]); l.face(c); return {}; } };
}
// Stapel aus vielen Disketten (instanziert)
function tower(n, w = 0.9, th = 0.055) { const g = new THREE.InstancedMesh(new THREE.BoxGeometry(w, th * 0.86, w), new THREE.MeshPhysicalMaterial({ roughness: 0.4, clearcoat: 0.3 }), n), m = new THREE.Matrix4(), C = [0x2b5fd0, 0xe2483d, 0x22252d, 0xf2b630, 0x2fa866, 0xe9e6dc].map(c => new THREE.Color(c)); const e = new THREE.Euler();
  for (let i = 0; i < n; i++) { m.makeRotationFromEuler(e.set(0, Math.sin(i * 12.9) * 0.09, 0)); m.setPosition(Math.sin(i * 7.1) * 0.02, th * (i + 0.5), Math.cos(i * 3.7) * 0.02); g.setMatrixAt(i, m); g.setColorAt(i, C[(i * 7 + (i % 3)) % 6]); } g.castShadow = g.receiveShadow = true; g.frustumCulled = false; g.th = th; return g; }
function s4({ makeStage, dur }) { // Stapel waechst neben ihm hoch
  const s = makeStage({ shadowSize: 4 }), h = P(), tw = tower(400), l = label('87.000', 0.34, '#ffc400'); h.root.position.set(-0.7, 0, 0.3); tw.position.x = 0.35; s.add(h.root, tw, l); const c = cam(40);
  return { scene: s, camera: c, update(t) { const k = range(t, 0.1, dur), n = Math.floor(400 * k * k); tw.count = Math.max(1, n); const H = n * tw.th;
    h.act(t, [[0, 'stand'], [0.5, 'lookUp']], { mood: 1, talk: 0.7 }); h.root.rotation.y = 0.7; l.scale.setScalar(pop(t, 0.9)); const cy = 1.2 + Math.max(0, H - 2.4) * 0.35; l.position.set(0, cy + 1.0, 1);
    place(c, [0.6, 1.0 + t * 0.1, 4.4 + k * 1.2], [0, cy, 0]); l.face(c); return {}; } };
}
function eiffel(H) { // vereinfachter Gitterturm
  const g = new THREE.Group(), m = mat(0x9a6b45, { roughness: 0.6, metalness: 0.3 }), W = y => H * 0.19 * Math.pow(1 - y / H, 2.1) + H * 0.006, N = 26;
  for (let i = 0; i < N; i++) { const y0 = H * i / N, y1 = H * (i + 1) / N, a = W(y0), b = W(y1); const bar = (p, q, r) => { const A = V(...p), B = V(...q), d = B.clone().sub(A), x = new THREE.Mesh(new THREE.CylinderGeometry(r, r, d.length(), 6), m); x.position.copy(A).add(B).multiplyScalar(0.5); x.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); x.castShadow = true; g.add(x); };
    const r = H * 0.0045 * (1.7 - i / N); for (const [x, z] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) bar([a * x, y0, a * z], [b * x, y1, b * z], r * 1.5);
    if (i < N - 1) for (const z of [1, -1]) { if (i > 3) { bar([-a, y0, a * z], [b, y1, b * z], r * 0.7); bar([a, y0, a * z], [-b, y1, b * z], r * 0.7); bar([a * z, y0, -a], [b * z, y1, b], r * 0.7); bar([a * z, y0, a], [b * z, y1, -b], r * 0.7); } } }
  for (const y of [0.17, 0.35, 0.84]) { const a = W(H * y) * 1.15; g.add(box(a * 2, H * 0.014, a * 2, m, [0, H * y, 0])); } return g;
}
function s5({ makeStage, dur, at }) { // Stapel gegen Turm, Kamera faehrt hoch
  const s = makeStage({ shadowSize: 14, sunDir: [-6, 14, 9] }); L.noGround(s); s.add(L.ground(0x8ccf7a)); s.add(L.skyline(28, -9)); const e = eiffel(16.5); e.position.set(2.3, 0, -0.5); s.add(e);
  const tw = tower(286, 0.75, 0.05); tw.position.set(-2.1, 0, 0.6); s.add(tw); const l = label('280 m', 1.05, '#ffc400'), l2 = label('330 m', 1.05, '#ffffff'); s.add(l, l2); const c = cam(44);
  return { scene: s, camera: c, update(t) { const k = easeInOut(range(t, 0.2, dur * 0.72)); tw.count = Math.max(1, Math.floor(286 * Math.min(1, range(t, 0, dur * 0.62)))); l.position.set(-2.1, 15.4, 0.8); l.scale.setScalar(pop(t, dur * 0.6)); l2.position.set(2.3, 17.4, 0.5); l2.scale.setScalar(pop(t, dur * 0.74));
    place(c, [lerp(-3, 1.2, k), lerp(1.2, 9.5, k), lerp(9, 27, k)], [0, lerp(1.6, 7.0, k), 0]); l.face(c); l2.face(c); return {}; } };
}
function s6({ makeStage, dur }) { // Bildschirm mit Speichern Taste
  const s = makeStage(), h = P(); h.root.position.set(0.5, 0, 0.5); h.root.rotation.y = -0.6; s.add(h.root); const g = new THREE.Group(); g.add(box(2.2, 1.4, 0.08, mat(0x1c1f28, { clearcoat: 1, roughness: 0.3 }), [0, 0, 0], null, 0.05)); const p = L.panel(2.08, 1.28, (x, w, H) => { x.fillStyle = '#eef2fa'; x.fillRect(0, 0, w, H); x.fillStyle = '#5b3df0'; x.fillRect(0, 0, w, H * 0.13); x.fillStyle = '#c9d2e4'; for (let i = 0; i < 6; i++) x.fillRect(w * 0.06, H * (0.24 + i * 0.12), w * (0.42 - (i % 3) * 0.08), H * 0.04); }, { px: 900 }); p.position.z = 0.045; g.add(p);
  const f = floppy(); f.scale.setScalar(0.72); f.position.set(-0.12, 0.0, 0.16); g.add(f); g.position.set(-0.25, 1.35, -0.4); s.add(g); const c = cam(38);
  return { scene: s, camera: c, update(t) { h.act(t, [[0, 'stand'], [0.2, 'think']], { mood: 0.5, talk: 0.25 }); f.scale.setScalar(0.72 * (1 + 0.09 * Math.sin(t * 5))); f.rotation.y = Math.sin(t * 2.2) * 0.35; g.rotation.y = 0.12; place(c, [0.1 + t * 0.06, 1.4, 4.4 - t * 0.12], [0, 1.15, 0]); return { dof: dof(c, [0, 1.2, 0], 0.002) }; } };
}
function s7({ makeStage }) { // laeuft mit Diskette durch die Stadt
  const s = makeStage({ shadowSize: 4 }); L.noGround(s); s.add(L.ground(0xb9c2cc)); const sk = L.skyline(30, -6, 3); s.add(sk); const h = P(); s.add(h.root); h.root.rotation.y = Math.PI / 2 - 0.35; const f = floppy(0xe2483d); f.scale.setScalar(0.5); s.add(f); const c = cam(36);
  return { scene: s, camera: c, update(t) { L.walk(h, t, 1.15); h.setMood(0.4); h.setMouth(0.15); sk.position.x = 6 - t * 1.3; const u = Math.sin(t * 6) * 0.03; h.j.rSh.rotation.set(-1.25, 0, -0.1); h.j.rEl.rotation.set(-0.75, 0, 0); h.root.updateMatrixWorld(true); const w = h.j.rWr.getWorldPosition(V(0, 0, 0)); f.position.copy(w).add(V(0.06, 0.12 + u, 0.12)); f.rotation.set(0, 0.25, 0.1); place(c, [0.5, 1.25, 4.0], [0.1, 1.0, 0]); return { dof: dof(c, [0, 1.1, 0], 0.004) }; } };
}
function s8({ makeStage, dur, at }) { // Diskette wird blass, Kind klickt
  const s = makeStage(), k = person({ kid: true, shirt: 0xffc93c, hair: 0x7a4a22, beard: false, seed: 3 }), f = floppy(); s.add(k.root, f); k.root.position.set(-0.45, 0, 0.3); k.root.rotation.y = 0.65; const l = label('?', 0.45, '#ffc400'); s.add(l); const c = cam(34);
  return { scene: s, camera: c, update(t) { const m = dur * 0.4; k.act(t, [[0, 'stand'], [0.2, 'point'], [m + 0.5, 'shrug']], { mood: 0.9, talk: 0.2 }); f.scale.setScalar(0.85 * (1 - 0.12 * Math.max(0, Math.sin(range(t, m, m + 0.3) * Math.PI)))); f.position.set(0.36, 1.0 + Math.sin(t * 2) * 0.03, 0); f.rotation.y = -0.35 + Math.sin(t * 1.5) * 0.3; l.position.set(-0.5, 1.58 + Math.sin(t * 3) * 0.02, 0.3); l.scale.setScalar(pop(t, m + 0.6)); place(c, [0.1, 1.1, 4.3 - t * 0.1], [0, 0.88, 0]); l.face(c); return { dof: dof(c, [0, 1, 0.1], 0.002) }; } };
}
export const { SHOTS, CAPTIONS, DURATION, FADES, META } = await L.timeline(import.meta.url, [[1, s1], [1, s2], [1, s3], [1, s4], [1, s5], [1, s6], [1, s7], [1, s8]], { handle: '@claudeweg', accent: 0xff7a3c });
