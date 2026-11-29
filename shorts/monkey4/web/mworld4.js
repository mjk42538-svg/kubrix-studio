// Monkey King Part 4 sets/props: Erlang's dog, hawk, fish, temple face + tail flagpole, furnace interior, ropes, lightning, Buddha halo
import { THREE, scene, PI, hash, part, P, plastic, glow, group, mesh } from './core.js';
import * as WD from './mworld.js';
export const SETS4 = {};
const FUR = plastic('#a8682a', { rough: 0.9 });

// ---------- Erlang's dog (black, angry) ----------
export const dog = group([0, 0, 0]); {
  const m = plastic('#2a2a30', { rough: 0.6 }), w = P('#f4f4f4'), red = P('#e0453a');
  part(1.2, 1.1, 2.4, m, [0, 1.6, 0], 0.45, dog);
  for (const [lx, lz] of [[-0.38, 0.8], [0.38, 0.8], [-0.38, -0.8], [0.38, -0.8]]) part(0.34, 1.2, 0.34, m, [lx, 0.6, lz], 0.12, dog);
  const hd = group([0, 2.35, 1.35], dog); dog.userData.head = hd;
  part(1.0, 0.95, 1.0, m, [0, 0, 0], 0.35, hd); part(0.6, 0.5, 0.7, m, [0, -0.15, 0.7], 0.2, hd);
  mesh(new THREE.SphereGeometry(0.12, 8, 6), P('#111'), [0, 0.02, 1.06], hd);
  for (const ex of [-0.25, 0.25]) { mesh(new THREE.SphereGeometry(0.14, 10, 8), glow('#ff3a2a', 2.5), [ex, 0.18, 0.5], hd); part(0.32, 0.08, 0.06, P('#111'), [ex, 0.36, 0.5], 0.02, hd, [0, 0, ex > 0 ? 0.5 : -0.5]); }
  for (const ex of [-0.32, 0.32]) mesh(new THREE.ConeGeometry(0.2, 0.55, 6), m, [ex, 0.65, -0.1], hd, [0, 0, ex > 0 ? -0.3 : 0.3]);
  const jaw = group([0, -0.38, 0.5], hd); dog.userData.jaw = jaw; part(0.55, 0.16, 0.6, m, [0, 0, 0.15], 0.06, jaw); part(0.3, 0.05, 0.3, red, [0, 0.08, 0.15], 0.02, jaw);
  for (const tx of [-0.18, 0.18]) mesh(new THREE.ConeGeometry(0.06, 0.18, 5), w, [tx, -0.42, 1.02], hd, [PI, 0, 0]);
  const tl = group([0, 2.0, -1.2], dog, [-0.8, 0, 0]); part(0.18, 1.0, 0.18, m, [0, 0.5, 0], 0.08, tl); dog.userData.tail = tl;
  part(1.3, 0.2, 0.25, P('#c8222a'), [0, 2.05, 1.0], 0.08, dog);
  dog.visible = false;
}
export function dogAnim(t, growl = 1) { const d = dog.userData; d.jaw.rotation.x = growl * (0.25 + 0.15 * Math.abs(Math.sin(t * 14))); d.head.rotation.z = 0.06 * Math.sin(t * 30) * growl; d.tail.rotation.z = 0.5 * Math.sin(t * 12); }

// ---------- hawk ----------
export const hawk = group([0, 0, 0]); {
  const b = plastic('#8a96a8', { rough: 0.5 }), wh = P('#f4f4f4'), gold = plastic('#e0b040', { metal: 0.5, rough: 0.3 });
  mesh(new THREE.SphereGeometry(1, 14, 10), b, [0, 0, 0], hawk).scale.set(0.9, 0.8, 1.8);
  mesh(new THREE.SphereGeometry(0.7, 12, 10), wh, [0, 0.35, 1.5], hawk);
  mesh(new THREE.ConeGeometry(0.22, 0.6, 8), gold, [0, 0.25, 2.25], hawk, [PI / 2 + 0.4, 0, 0]);
  for (const ex of [-0.34, 0.34]) mesh(new THREE.SphereGeometry(0.13, 8, 6), P('#111'), [ex, 0.5, 2.0], hawk);
  mesh(new THREE.SphereGeometry(0.1, 8, 6), glow('#7fe3ff', 3), [0, 0.8, 2.05], hawk);
  const wl = group([-0.7, 0.3, 0.2], hawk), wr = group([0.7, 0.3, 0.2], hawk);
  part(3.4, 0.15, 1.6, b, [-1.7, 0, 0], 0.06, wl); part(3.4, 0.15, 1.6, b, [1.7, 0, 0], 0.06, wr);
  part(1.4, 0.1, 1.2, b, [0, 0, -2.0], 0.05, hawk);
  hawk.userData.w = [wl, wr]; hawk.visible = false;
}
export function flap(t, sp = 10) { const a = Math.sin(t * sp) * 0.7; hawk.userData.w[0].rotation.z = a; hawk.userData.w[1].rotation.z = -a; }

// ---------- fish ----------
export function fish(col, s = 1, crown = false) {
  const g = group([0, 0, 0]); const m = plastic(col, { rough: 0.25, env: 1.4 });
  mesh(new THREE.SphereGeometry(1, 16, 12), m, [0, 0, 0], g).scale.set(0.55, 0.8, 1.4);
  const tail = group([0, 0, -1.25], g); mesh(new THREE.ConeGeometry(0.7, 1.0, 4), m, [0, 0, -0.4], tail, [-PI / 2, 0, 0]).scale.set(0.25, 1, 1.2);
  for (const ex of [-0.42, 0.42]) { mesh(new THREE.SphereGeometry(0.2, 10, 8), P('#ffffff'), [ex, 0.25, 0.8], g); mesh(new THREE.SphereGeometry(0.11, 8, 6), P('#111'), [ex * 1.1, 0.27, 0.92], g); }
  part(0.08, 0.6, 0.9, m, [0, 0.8, -0.1], 0.03, g);
  const mouth = mesh(new THREE.SphereGeometry(0.3, 10, 8), P('#3a0a10'), [0, -0.15, 1.3], g); mouth.scale.set(1, 0.2, 0.4); g.userData.mouth = mouth;
  if (crown) mesh(new THREE.TorusGeometry(0.3, 0.07, 6, 12), plastic('#e0b040', { metal: 0.8, rough: 0.3 }), [0, 0.82, 0.4], g, [PI / 2, 0, 0]);
  g.userData.tail = tail; g.scale.setScalar(s); g.visible = false; return g;
}
export const fishW = fish('#ff9a3a', 1, true), fishE = fish('#5a7ab0', 3.2);

// ---------- temple face (Wukong in disguise) + tail flagpole ----------
const TEM = WD.TEM;
export const tface = group([TEM[0], TEM[1], TEM[2]]); {
  for (const ex of [-5.5, 5.5]) { const e = group([ex, 10.2, -11.85], tface); mesh(new THREE.SphereGeometry(1.3, 16, 12), P('#ffffff'), [0, 0, 0], e).scale.set(1, 1, 0.3); mesh(new THREE.SphereGeometry(0.6, 12, 10), P('#111'), [0, -0.1, 0.32], e).scale.set(1, 1, 0.3); tface.userData[ex < 0 ? 'eL' : 'eR'] = e; }
  const tail = group([7, 0, -23], tface); tail.scale.setScalar(1.5); tface.userData.tail = tail;
  let prev = tail; const segs = []; for (let i = 0; i < 12; i++) { const s = group([0, i === 0 ? 0 : 2.0, 0], prev); part(0.9 - i * 0.04, 2.1, 0.9 - i * 0.04, FUR, [0, 1.0, 0], 0.4, s); segs.push(s); prev = s; }
  mesh(new THREE.SphereGeometry(0.9, 12, 10), plastic('#e0a050', { rough: 0.9 }), [0, 2.2, 0], prev);
  tail.userData.segs = segs; tface.visible = false;
}
export function wagTail(t, curl = 1) { tface.userData.tail.userData.segs.forEach((s, i) => { s.rotation.z = (i > 6 ? curl * 0.18 * (i - 6) : 0) + 0.05 * Math.sin(t * 4 - i * 0.5); s.rotation.x = 0.02 * Math.sin(t * 3 + i); }); }
export function blinkTemple(t) { const k = (t % 2.6) < 0.12 ? 0.1 : 1; tface.userData.eL.scale.y = k; tface.userData.eR.scale.y = k; }

// ---------- ropes (gold rings around a body) ----------
export const ropes = group([0, 0, 0]); { const rm = plastic('#e0b040', { metal: 0.6, rough: 0.35, emissive: '#ffb020', ei: 0.3 }); for (let i = 0; i < 4; i++) mesh(new THREE.TorusGeometry(1.0, 0.09, 8, 24), rm, [0, 2.4 + i * 0.6, 0], ropes, [PI / 2, 0, 0]); ropes.visible = false; }

// ---------- lightning bolt ----------
export const bolt = group([0, 0, 0]); { const gm = glow('#bfe8ff', 6); let y = 0, x = 0; for (let i = 0; i < 9; i++) { const nx = (hash(i * 7) - 0.5) * 3; const len = 3.4; const ang = Math.atan2(nx - x, len); part(0.28, len + 0.3, 0.28, gm, [(x + nx) / 2, y + len / 2, 0], 0.05, bolt, [0, 0, -ang]); x = nx; y += len; } bolt.visible = false; }

// ---------- furnace interior ----------
export const FURN = [0, 400, 300]; export const furnIn = group(FURN); SETS4.furnIn = furnIn;
export const fireMat2 = glow('#ff5a1a', 2.2);
{ const br = plastic('#8a4a1a', { metal: 0.7, rough: 0.4, emissive: '#ff4a10', ei: 0.35, side: THREE.BackSide });
  mesh(new THREE.CylinderGeometry(9, 9, 16, 24, 1, true), br, [0, 8, 0], furnIn);
  mesh(new THREE.CircleGeometry(9, 24), plastic('#3a1a0a', { rough: 0.8, emissive: '#ff3a10', ei: 0.25 }), [0, 0.01, 0], furnIn, [-PI / 2, 0, 0]).castShadow = false;
  for (let i = 0; i < 9; i++) { const a = i / 9 * PI * 2 + 0.3; if (Math.abs(a - 3.9) < 0.6) continue; part(1.6, 1.2 + hash(i) * 1.6, 1.6, fireMat2, [Math.cos(a) * 6.5, 0.6, Math.sin(a) * 6.5], 0.5, furnIn); }
  // windy cool corner: blue-ish stone ledge
  part(3.2, 0.5, 3.2, plastic('#4a6a8a', { rough: 0.6, emissive: '#3a7ab0', ei: 0.3 }), [Math.cos(3.9) * 6.2, 0.25, Math.sin(3.9) * 6.2], 0.2, furnIn);
  furnIn.visible = false; }
export const CORNER = [FURN[0] + Math.cos(3.9) * 6.0, FURN[1] + 0.5, FURN[2] + Math.sin(3.9) * 6.0];

// ---------- Buddha (giant golden figure: halo + lotus) ----------
export const halo = group([0, 0, 0]); { mesh(new THREE.TorusGeometry(5, 0.35, 10, 48), glow('#ffd46a', 3), [0, 0, 0], halo); mesh(new THREE.CircleGeometry(4.8, 40), new THREE.MeshBasicMaterial({ color: '#fff0b0', transparent: true, opacity: 0.35 }), [0, 0, -0.1], halo); for (let i = 0; i < 24; i++) { const a = i / 24 * PI * 2; part(0.2, 2.2, 0.1, glow('#ffe08a', 2), [Math.cos(a) * 6.4, Math.sin(a) * 6.4, -0.2], 0.05, halo, [0, 0, a - PI / 2]); } halo.visible = false; }
export const lotus = group([0, 0, 0]); { const pm = plastic('#ffb8d0', { rough: 0.4, emissive: '#ff8ab0', ei: 0.3 }); for (let r = 0; r < 2; r++) for (let i = 0; i < 12; i++) { const a = i / 12 * PI * 2 + r * 0.26; mesh(new THREE.SphereGeometry(1.4, 10, 8), pm, [Math.cos(a) * (5 - r * 1.5), 0.8 + r * 0.7, Math.sin(a) * (5 - r * 1.5)], lotus).scale.set(0.6, 0.5, 1.4); } mesh(new THREE.CylinderGeometry(4.5, 4.0, 1.2, 24), plastic('#ffe0a0', { rough: 0.4 }), [0, 0.6, 0], lotus); lotus.visible = false; }

export function hideSets4() { for (const k in SETS4) SETS4[k].visible = false; for (const o of [dog, hawk, fishW, fishE, tface, ropes, bolt, halo, lotus]) o.visible = false; }
hideSets4();
