// KUBRIX — HORROR TOWN Series 1 "THE HUSH" Part 1 (original creature: the Hushers). Hollowbrook, Benny + Mia.
import { THREE, scene, camera, PI, clamp, lerp, ss, S, ramp, easeOut, easeIn, back, spring, noise, hash, lerp3, part, P, plastic, glow, group, mesh, canvasTex } from './core.js';
import * as WD from './world.js';
import { Rig } from './rig.js';
import { act, setEnv, env, blinkAt } from './anim.js';
import * as FX from './fx.js';

let T, wS, wE, NW; const SH = []; let C = {}; let st = {};
const Q = new URLSearchParams(location.search);
const yawTo = (f, t) => Math.atan2(t[0] - f[0], t[2] - f[2]);
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];

// ---------- camera ----------
let shake = 0, hits = [];
function cam(t, keys, o = {}) {
  let i = 0; while (i < keys.length - 2 && t > keys[i + 1][0]) i++;
  const a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)];
  const k = b[0] === a[0] ? 0 : clamp((t - a[0]) / (b[0] - a[0]));
  const e = b[5] === 'out' ? easeOut(k) : b[5] === 'lin' ? k : b[5] === 'in' ? easeIn(k) : ss(k);
  const pos = lerp3(a[1], b[1], e), tg = lerp3(a[2], b[2], e); let fov = lerp(a[3], b[3], e); const roll = lerp(a[4] || 0, b[4] || 0, e);
  let ca = 0, desat = 0;
  for (const h of hits) { const d = t - h.t; if (d >= 0 && d < 0.9) { const z = h.z ?? 0.22; fov *= 1 - z * easeOut(d / 0.07) * (h.hold ? 1 : (1 - S(0.45, 0.9, d))); ca = Math.max(ca, (h.ca ?? 1) * (1 - d / 0.5)); desat = Math.max(desat, (h.ds ?? 0.5) * (1 - S(0, 0.35, d))); shake = Math.max(shake, (h.sh ?? 0.8) * Math.pow(1 - clamp(d / 0.45), 2)); } }
  const hh = o.hand ?? 0.05; pos[0] += noise(t * 0.9, 1) * hh; pos[1] += noise(t * 0.8, 2) * hh; pos[2] += noise(t * 0.7, 3) * hh;
  camera.position.set(...pos); camera.fov = fov; camera.up.set(0, 1, 0); camera.lookAt(...tg); camera.rotateZ(roll + noise(t * 0.6, 7) * 0.006);
  if (shake > 0) { camera.rotateX(noise(t * 41, 4) * shake * 0.035); camera.rotateY(noise(t * 37, 8) * shake * 0.035); camera.rotateZ(noise(t * 33, 9) * shake * 0.03); }
  st.ca = Math.max(st.ca || 0, ca); st.desat = Math.max(st.desat || 0, desat);
  st.focus = o.focus ?? camera.position.distanceTo(new THREE.Vector3(...tg)); st.aperture = o.ap ?? 0.5;
}
const hit = (t, o = {}) => hits.push({ t, ...o });
const kick = (t, t0, amp = 0.6, dur = 0.4) => { const d = t - t0; if (d >= 0 && d < dur) shake = Math.max(shake, amp * Math.pow(1 - d / dur, 2)); };

// ---------- lights ----------
const LAMPS = []; for (let x = -100; x <= 100; x += 14) { LAMPS.push([x, 7.0, -7.6]); LAMPS.push([x + 7, 7.0, 7.6]); }
function night(center, o = {}) {
  WD.setLight(o.dark ? 'night2' : 'night', center, o.mdir);
  const near = LAMPS.map(p => [p, Math.hypot(p[0] - center[0], p[2] - center[2])]).sort((a, b) => a[1] - b[1]);
  for (let i = 0; i < 2; i++) WD.lamp(i, near[i][0], '#ffb35c', o.li ?? 70, 30);
  if (o.key) WD.lamp(2, o.key, o.keyC || '#9fb8ff', o.ki ?? 25, 18);
  if (o.rim) WD.lamp(3, o.rim, o.rimC || '#7fe3ff', o.ri ?? 30, 16);
}
function warm(center, lamps) { WD.setLight('warm', center); WD.sky.visible = false; WD.stars.visible = false; WD.moon.visible = false; lamps.forEach((l, i) => WD.lamp(i, l[0], l[1] || '#ffd9a8', l[2] ?? 40, l[3] ?? 30)); }

// ---------- cast ----------
const BEN = { skin: '#F2C9A0', shirt: '#3FA7D6', pants: '#2F3B57', shoes: '#E0453A', soles: '#ffffff', hair: 'messy', hairColor: '#6B3A22', streak: '#2EE6C9', stripe: '#ffffff', badge: '#FFD23F', scarf: '#E0453A', freckles: true, blush: 0.45, scale: 0.92, seed: 1 };
const MIA = { skin: '#F2C9A0', shirt: '#ff7eb6', pants: '#7a4fa0', shoes: '#ffffff', hair: 'bun', hairColor: '#6B3A22', freckles: true, blush: 0.7, scale: 0.7, seed: 7 };
const HENO = { skin: '#E8B796', shirt: '#2f7a46', sweater: '#c42b2b', pants: '#5a4632', shoes: '#3a2a20', hair: 'bald', hairColor: '#9a9aa0', mustache: '#9a9aa0', longSleeves: true, scale: 1.05, seed: 2, browCol: '#8a8a90' };
const MAYO = { skin: '#F0C8A8', shirt: '#ffffff', jacket: '#2a2350', tie: '#c42b2b', pants: '#2a2350', shoes: '#111', hair: 'toupee', hairColor: '#e0b040', sideColor: '#c9c9cf', sash: '#d4a017', longSleeves: true, cuffs: '#2a2350', scale: 1.12, seed: 3, mustache: '#c9c9cf' };
const DADO = { skin: '#F2C9A0', shirt: '#7a7f8a', hoodie: true, pocket: '#6a6f7a', pants: '#3a4a6a', shoes: '#eeeeee', hair: 'cap', capColor: '#2e5a8a', hairColor: '#6B3A22', stubble: true, longSleeves: true, scale: 1.08, seed: 5 };
const MOMO = { skin: '#F2C9A0', shirt: '#e07a9a', longSleeves: true, pants: '#3a3a5a', shoes: '#f2f2f2', hair: 'bob', hairColor: '#6B3A22', scale: 1.04, seed: 6, browCol: '#5a3020' };

const LV = WD.LIV; const lv = (x, y, z) => [LV[0] + x, y, LV[2] + z];
const CL = WD.CLS; const cl = (x, y, z) => [CL[0] + x, y, CL[2] + z];
const HEN = WD.HEN; const hen = (x, y, z) => [HEN[0] + x, y, HEN[2] + z];
const H = WD.HALL;
const STR = [-46, 0, -2];
const SHH = { ikR: { t: [-0.05, 5.15, 0.95], k: 1, pole: [1, -0.6, 0.2] } };
const COVER = { ikL: { t: [0.15, 4.95, 0.9], k: 1, pole: [-1, -0.6, 0.2] }, ikR: { t: [-0.15, 4.85, 0.95], k: 1, pole: [1, -0.6, 0.2] } };
const POSE_CHEEKS = { ikL: { t: [0.6, 5.05, 0.8], k: 1, pole: [1, -0.5, 0] }, ikR: { t: [-0.6, 5.05, 0.8], k: 1, pole: [1, -0.5, 0] } };
const SIGNS = ['point', 'pointUp', 'thumb', 'chin', 'present', 'stop', 'shrug'];

// ---------- THE HUSHERS (original design): cracked white porcelain, smooth mask (no eyes/mouth), long clicking fingers,
// a blue crack down the chest that brightens with sound ----------
const CRACK = plastic('#5fe0ff', { emissive: '#3fd0ff', ei: 1, rough: 0.5 });
const PORC = plastic('#e9ecef', { rough: 0.16, env: 1.4 });
const PORC2 = plastic('#d5d9de', { rough: 0.22 });
let HU = [];
function husher(seed) {
  const g = group([0, -100, 0]);
  const legs = [-1, 1].map(s => { const l = group([s * 0.45, 6.2, 0], g); mesh(new THREE.CylinderGeometry(0.2, 0.15, 6.2, 10), PORC, [0, -3.1, 0], l); mesh(new THREE.SphereGeometry(0.24, 10, 8), PORC2, [0, -3.0, 0], l); return l; });
  const hp = mesh(new THREE.SphereGeometry(0.75, 16, 12), PORC, [0, 6.4, 0], g); hp.scale.set(1.15, 0.6, 0.8);
  const torso = mesh(new THREE.CylinderGeometry(0.95, 0.55, 4.6, 18), PORC, [0, 8.7, 0], g); torso.scale.set(1, 1, 0.72);
  const sh = mesh(new THREE.SphereGeometry(1, 18, 12), PORC, [0, 10.95, 0], g); sh.scale.set(1.65, 0.45, 0.72);
  mesh(new THREE.CylinderGeometry(0.2, 0.24, 1.1, 10), PORC2, [0, 11.5, 0], g);
  const head = group([0, 12.6, 0], g); const hm = mesh(new THREE.SphereGeometry(0.85, 26, 20), PORC, [0, 0, 0], head); hm.scale.set(0.82, 1.22, 0.9);
  // crack: zigzag down the chest front + a hairline up the mask
  const zz = (pts, parent, zf) => { for (let i = 0; i < pts.length - 1; i++) { const [x0, y0] = pts[i], [x1, y1] = pts[i + 1]; const L = Math.hypot(x1 - x0, y1 - y0); const m = mesh(new THREE.BoxGeometry(0.11, L + 0.06, 0.06), CRACK, [(x0 + x1) / 2, (y0 + y1) / 2, zf((y0 + y1) / 2)], parent, [0, 0, Math.atan2(x0 - x1, y1 - y0)]); m.castShadow = false; } };
  const pts = []; for (let i = 0; i <= 9; i++) pts.push([(i % 2 ? 0.22 : -0.18) * (0.6 + hash(i + seed) * 0.8), 10.6 - i * 0.42]);
  zz(pts, g, (y) => 0.72 * (0.55 + (y - 6.4) / 4.6 * 0.4) + 0.02);
  zz([[0.05, 1.0], [-0.08, 0.6], [0.1, 0.2], [-0.02, -0.15]], head, (y) => 0.78 * Math.sqrt(Math.max(0, 1 - (y / 1.04) ** 2)) + 0.01);
  const arms = [-1, 1].map(s => { const a = group([s * 1.45, 10.85, 0], g); mesh(new THREE.SphereGeometry(0.28, 10, 8), PORC2, [0, 0, 0], a); mesh(new THREE.CylinderGeometry(0.15, 0.12, 3.4, 8), PORC, [0, -1.7, 0], a);
    const el = group([0, -3.4, 0], a); mesh(new THREE.SphereGeometry(0.17, 8, 6), PORC2, [0, 0, 0], el); mesh(new THREE.CylinderGeometry(0.12, 0.09, 3.0, 8), PORC, [0, -1.5, 0], el);
    const hand = group([0, -3.05, 0], el); const pm = mesh(new THREE.SphereGeometry(0.22, 10, 8), PORC, [0, 0, 0], hand); pm.scale.set(1, 1.2, 0.6);
    const fing = [-1.5, -0.5, 0.5, 1.5].map((k, i) => { const f = group([k * 0.1, -0.15, 0], hand, [0, 0, k * 0.08]); mesh(new THREE.CylinderGeometry(0.045, 0.02, 1.5, 6), PORC, [0, -0.75, 0], f); return f; });
    a.rotation.z = s * 0.12; return { a, el, hand, fing, s }; });
  return { g, legs, head, arms, seed };
}
// pose a husher: o = { pos, yaw, glow(0..1), reach:[shx, elx] per arm, walk phase, tilt }
function hu(i, t, o) {
  const h = HU[i]; h.g.visible = true; h.g.position.set(...o.pos); h.g.rotation.set(0, o.yaw ?? 0, 0); h.g.scale.setScalar(o.s ?? 1);
  const sd = h.seed; const ph = o.walk ?? 0; const wa = o.walk != null ? 1 : 0;
  h.legs[0].rotation.x = Math.sin(ph) * 0.3 * wa; h.legs[1].rotation.x = -Math.sin(ph) * 0.3 * wa; h.g.position.y += Math.abs(Math.cos(ph)) * 0.15 * wa;
  h.head.rotation.set(noise(t * 0.5, sd) * 0.08 + (o.nod ?? 0), noise(t * 0.4, sd + 2) * 0.15 + (o.turn ?? 0), (o.tilt ?? 0) + noise(t * 0.3, sd + 5) * 0.06);
  h.arms.forEach((A, j) => { const r = (o.reach && o.reach[j]) || [0, 0]; A.a.rotation.x = r[0] + Math.sin(ph + j * PI) * 0.25 * wa + noise(t * 0.7, sd + j) * 0.04; A.el.rotation.x = r[1] - 0.1;
    A.fing.forEach((f, k) => { const click = o.click ? Math.max(0, Math.sin(t * 9 + k * 0.9 + j)) ** 6 * 0.9 : 0; f.rotation.x = 0.15 + click + noise(t * 2 + k, sd + j * 4) * 0.08; }); });
}
let GLOW = 0;
function setGlow(k, lampPos, li = 40) { GLOW = Math.max(GLOW, k); if (lampPos) WD.lamp(3, lampPos, '#4fd8ff', li * (0.15 + 0.55 * k), 18); }

// ---------- lights ----------
const strBase = (o = {}) => night(STR, { dark: true, li: 45, key: [-43, 6, 3], ki: 22, keyC: '#ffe0c0', ...o });
const livBase = () => { warm(LV, [[lv(-8, 6.5, -8), '#ffcf8a', 30, 25], [lv(0, 5, 9), '#7fb2ff', 22, 20], [lv(4, 12, 2), '#ffe6c4', 18, 30]]); WD.sky.visible = true; WD.stars.visible = true; st.exposure = 0.92; };
const darkLiv = () => { warm(LV, [[lv(9, 8, -6), '#6f8fff', 34, 24], [lv(-2, 9, 2), '#4a5f9f', 14, 26]]); WD.hemi.intensity = 0.12; WD.moonLight.intensity = 0.25; WD.sky.visible = true; WD.stars.visible = true; st.exposure = 0.95; st.vign = 0.55; st.tint = '#c8d6ff'; };
const clsBase = () => warm(CL, [[cl(-6, 12, 4), '#ffe6c4', 40, 30], [cl(6, 10, 6), '#ffd9a8', 30, 28], [cl(10, 8, -1), '#7fb2ff', 20, 20]]);
const henBase = () => { night(HEN, { dark: true, li: 40, key: [HEN[0] + 5, 6, HEN[2] + 7], ki: 22, keyC: '#ffd9b0' }); WD.lamp(1, [HEN[0] + 4, 3.6, -32.6], '#ffb35c', 30, 14); };
const hallBase = () => night([H[0], 0, H[2] + 6], { key: [H[0] - 4, 9, H[2] + 9], ki: 60, keyC: '#ffe6c8', rim: [H[0] + 5, 8, H[2] - 5], ri: 40, rimC: '#9fb8ff' });

let SIGN = null, TAPE = null;
export async function setupStory() {
  T = await (await fetch('../work/' + (Q.get('timing') || 'timing.json'))).json();
  try { setEnv(await (await fetch('../work/' + (Q.get('env') || 'env_v2.json'))).json()); } catch (e) { }
  wS = (i) => T.words[Math.min(i, T.words.length - 1)].s; wE = (i) => T.words[Math.min(i, T.words.length - 1)].e; NW = T.words.length;
  C.benny = new Rig(BEN); C.mia = new Rig(MIA); C.hen = new Rig(HENO); C.mayor = new Rig(MAYO); C.dad = new Rig(DADO); C.mom = new Rig(MOMO);
  const SK = ['#F2C9A0', '#C68E6A', '#8D5A3B', '#F5D3B8'], SHC = ['#f2b630', '#e94f4f', '#7cc24a', '#c3aed6'];
  C.folk = SK.map((s, i) => new Rig({ skin: s, shirt: SHC[i], pants: ['#2f3b57', '#4b3a2a', '#3d5a80', '#5a4a6a'][i], shoes: ['#d9cbb0', '#c94b4b', '#9fb8d9', '#e8e2d0'][i], soles: ['#d9cbb0', '#c94b4b', '#9fb8d9', '#e8e2d0'][i], hair: ['bob', 'cap', 'beanie', 'buzz'][i], hairColor: ['#2b1d14', '#7a4a28', '#e3b04b', '#1a1a1a'][i], capColor: ['#e0453a', '#3f6e9e', '#7b2fbe', '#2e8b57'][i], longSleeves: i % 2 === 0, scale: 1, seed: 10 + i }));
  C.allR = [C.benny, C.mia, C.hen, C.mayor, C.dad, C.mom, ...C.folk];
  for (let i = 0; i < 4; i++) HU.push(husher(i * 11 + 3));
  TAPE = part(1.1, 0.34, 0.08, plastic('#d8d2c4', { rough: 0.8 }), [0, -0.3, 0.68], 0.03, C.mayor.head, [0, 0, 0.08]);
  C.shovel = group([0, 0, 0]); { const wood = P('#8a5a3c'); part(0.16, 3.6, 0.16, wood, [0, 0.4, 0], 0.05, C.shovel); part(0.9, 0.12, 0.16, P('#222'), [0, 2.2, 0], 0.04, C.shovel); part(1.3, 0.1, 1.2, plastic('#c0c4cc', { metal: 0.7, rough: 0.3 }), [0, -1.5, 0.35], 0.03, C.shovel, [0.35, 0, 0]); } C.shovel.visible = false;
  // town sign on the plaza arch: HOLLOWBROOK
  { const tt = WD.textTex('HOLLOWBROOK', { bg: '#1d2a44', color: '#e8f4ff', size: 150, border: '#7fe3ff', bw: 16, w: 1400, h: 260 }); const m = plastic('#ffffff', { map: tt, emissive: '#ffffff', emissiveMap: tt, ei: 0.45 });
    SIGN = mesh(new THREE.PlaneGeometry(14, 2.6), m, [0, 7.85, -6.25]); SIGN.castShadow = false; const b2 = mesh(new THREE.PlaneGeometry(14, 2.6), m, [0, 7.85, -6.75], scene, [0, PI, 0]); b2.castShadow = false; }
  { const c = WD.slideTex.userData.ctx; c.fillStyle = '#f7f9ff'; c.fillRect(0, 0, 1024, 576); c.fillStyle = '#2a4cc9'; c.fillRect(0, 0, 1024, 120); c.fillStyle = '#fff'; c.font = '900 64px "DejaVu Sans"'; c.textAlign = 'left'; c.fillText('SIGN LANGUAGE 101', 40, 84); c.fillStyle = '#222'; c.font = '700 48px "DejaVu Sans"'; ['• NO TALKING', '• NO SNEEZING', '• NO BURPING (KEVIN)', '• WINTER RULES'].forEach((l, i) => c.fillText(l, 60, 210 + i * 80)); WD.slideTex.needsUpdate = true; }
  buildShots();
  window.shotList = () => SH.map((s, i) => [i, s.name, s.i0, +start(i).toFixed(2)]);
}
function start(i) { return i === 0 ? 0 : wS(SH[i].i0) - 0.07; }
function shot(i0, name, fn) { SH.push({ i0, name, fn }); }
function hideAll() { for (const r of C.allR) r.hide(); for (const h of HU) h.g.visible = false; C.shovel.visible = false; if (C.shovel.parent !== scene) scene.attach(C.shovel); GLOW = 0; }
function hold(obj, rig, side = 'R', pos = [0, 0, 0], rot = [0, 0, 0]) { const g = (side === 'R' ? rig.R : rig.L).grip; if (obj.parent !== g) g.add(obj); obj.position.set(...pos); obj.rotation.set(...rot); obj.scale.setScalar(1 / rig.sc); obj.visible = true; }
let tHic = 0, tScrape = 0;

function buildShots() {
  const w = wS, e = wE;
  tHic = e(158) + 0.5; tScrape = w(82) + 0.1;
  // ===== HOOK =====
  shot(0, 'hook husher behind benny', (t) => {
    strBase(); const tf = w(13);
    act(C.benny, t, { pos: STR, yaw: 0.15, keys: [[0, COVER]], faces: [[0, 'terror']], look: [-0.4, 0.1] });
    const g = 0.35 + 0.65 * S(tf - 0.1, tf + 0.25, t);
    hu(0, t, { pos: [-48.6, 0, -6.5], yaw: 0.2, reach: [[-0.25 - 0.4 * S(0, 2.5, t), -0.5], [0.1, -0.2]], click: true, tilt: 0.25 * S(1, 2.2, t) }); setGlow(g, [-48.2, 9, -4.8], 40);
    hit(0.04, { z: 0.14, sh: 0.9, ds: 0.2, ca: 1.2 }); hit(tf, { z: 0.12, sh: 0.6, ca: 1.0 });
    cam(t, [[0, [-44.8, 3.4, 6.8], [-47.2, 6.4, -3], 56], [w(16), [-45.0, 3.2, 5.6], [-47.4, 6.8, -3], 56, 0, 'lin']], { ap: 0.25 });
  });
  shot(16, 'welcome to hollowbrook', (t) => {
    night([0, 0, -2], { li: 70, key: [0, 10, 4], ki: 40, keyC: '#cfe0ff' });
    [[-5, 0], [2, 1.5], [5.5, -1]].forEach(([x, z], i) => act(C.folk[i], t, { keys: [[0, SHH]], faces: [[0, 'worried']], walk: { path: [[x, z], [x + (i % 2 ? -3 : 3), z - 1]], t0: w(16), t1: w(19) + 0.5 } }));
    cam(t, [[w(16) - 0.1, [0, 4.0, 27], [0, 6.6, -6], 44], [w(19), [0, 4.4, 23], [0, 7.0, -6], 44]], { ap: 0.15 });
  });
  shot(19, 'first snow hushers come', (t) => {
    night([0, 0, -50], { dark: true, li: 0, key: [0, 12, -38], ki: 20, keyC: '#9fb8ff' });
    const k = S(w(19), w(28), t);
    [[-6, -54, 0.1], [2.5, -58, -0.05], [9, -52, -0.2]].forEach(([x, z, y], i) => hu(i, t, { pos: [x, 0, z + 4 * k], yaw: y, walk: (t - w(19)) * 2.2 + i, reach: [[0, 0], [0, 0]], click: true }));
    setGlow(0.5, [2, 9, -46], 50);
    cam(t, [[w(19) - 0.1, [1, 3.0, -30], [2, 8, -55], 46], [w(28), [1, 2.4, -34], [2, 9, -55], 46]], { ap: 0.2 });
  });
  shot(28, 'no eyes no mouth crack', (t) => {
    night([0, 0, -50], { dark: true, li: 0, key: [3, 14, -44], ki: 4, keyC: '#cfe0ff' }); st.exposure = 0.62;
    const tg = w(36); const g = 0.25 + 0.75 * S(tg - 0.1, tg + 0.3, t);
    hu(0, t, { pos: [0, 0, -50], yaw: 0, reach: [[0, 0], [0, 0]], click: true }); setGlow(g, [0, 9.5, -47], 50);
    cam(t, [[w(28) - 0.1, [1.2, 12.9, -42.5], [0, 12.6, -50], 26], [w(34), [0.8, 12.2, -43.2], [0, 11.8, -50], 28, 0, 'lin'], [w(42), [0.6, 10.2, -42.0], [0, 9.4, -50], 34, 0, 'io']], { ap: 0.5 });
    hit(tg, { z: 0.1, sh: 0.4, ca: 0.8 });
  });
  // ===== SILENT TOWN =====
  shot(42, 'whole town goes silent', (t) => {
    night([0, 0, 0], { li: 70, key: [0, 10, 6], ki: 35, keyC: '#ffe0c0' });
    [[-5.5, 1.5, 0.3], [-2, 3.5, 0], [1.5, 1.0, -0.3], [5, 3.2, -0.1]].forEach(([x, z, y], i) => act(C.folk[i], t, { pos: [x, 0, z], yaw: y, keys: [[0, 'idle'], [w(44) + i * 0.1, SHH, 'out', 0.3]], faces: [[0, 'worried']] }));
    cam(t, [[w(42) - 0.1, [0, 5.0, 27], [0, 4.6, 0], 40], [w(48), [0, 4.6, 23], [0, 4.4, 0], 40]], { ap: 0.25 });
  });
  shot(48, 'socks over shoes', (t) => {
    night([0, 0, 0], { li: 70, key: [0, 6, 6], ki: 40, keyC: '#ffe0c0' });
    const t0 = w(48) - 0.3, t1 = w(54) + 0.3; const xk = (tt) => lerp(-6, 3, clamp((tt - t0) / (t1 - t0)));
    act(C.folk[0], t, { keys: [[0, SHH]], faces: [[0, 'worried']], walk: { path: [[-6, 0], [3, 0]], t0, t1, ease: 'lin' } });
    act(C.folk[3], t, { keys: [[0, SHH]], faces: [[0, 'worried']], walk: { path: [[-9, -2.5], [0, -2.5]], t0, t1, ease: 'lin' } });
    const x = xk(t);
    cam(t, [[w(48) - 0.1, [x - 0.5, 1.4, 11], [x, 1.6, 0], 34], [w(54), [x - 0.5, 1.4, 11], [x, 1.6, 0], 34]], { ap: 0.3 });
  });
  shot(54, 'sign language school', (t) => {
    clsBase();
    [[-2.8, -6.2], [-0.9, -7.6], [0.9, -6.2], [2.8, -7.4]].forEach(([x, z], i) => { const ks = [[0, SIGNS[i]]]; for (let j = 1; j < 6; j++) ks.push([w(54) + j * 0.32 + i * 0.07, SIGNS[(i + j) % SIGNS.length], 'out', 0.15]); act(i === 3 ? C.benny : C.folk[i], t, { pos: cl(x, 0, z), yaw: x > 0 ? -0.2 : 0.2, keys: ks, faces: [[0, i === 3 ? 'think' : 'happy']] }); });
    cam(t, [[w(54) - 0.1, cl(0, 6.4, 3.4), cl(0, 5.2, -7), 54], [w(60), cl(0, 6.2, 2.4), cl(0, 5.2, -7), 54]], { ap: 0.15 });
  });
  shot(60, 'mayor taped mouth', (t) => {
    hallBase(); const tt = w(68);
    act(C.mayor, t, { pos: H, yaw: 0, keys: [[0, 'podium'], [w(63), 'present', 'io', 0.3], [tt, 'headHands', 'snap', 0.2], [tt + 0.8, 'cross', 'io', 0.3]], faces: [[0, 'proud'], [tt, 'shock'], [tt + 0.6, 'angry']], talk: [[w(60), tt - 0.05, 1.2]] });
    TAPE.visible = t > tt; TAPE.scale.setScalar(t > tt ? back(clamp((t - tt) / 0.2)) : 0.01);
    hit(tt, { z: 0.14, sh: 0.6, ca: 1.0 });
    const hb = C.mayor.headWorld();
    cam(t, [[w(60) - 0.1, add(hb, [1.8, 0.2, 9.5]), add(hb, [0, -1.2, 0]), 42], [w(72), add(hb, [1.0, 0.1, 7.0]), add(hb, [0, -0.9, 0]), 42]], { ap: 0.5 });
  });
  shot(72, 'best winter ever', (t) => {
    strBase({ dark: false, ki: 40 });
    act(C.benny, t, { pos: STR, yaw: 0.05, keys: [[0, 'idle'], [w(72) + 0.1, 'thumb', 'back', 0.3]], faces: [[0, 'smug']], talk: [[w(72), e(74), 0.5]] });
    const hb = C.benny.headWorld();
    cam(t, [[w(72) - 0.1, add(hb, [0.3, -0.6, 5.5]), add(hb, [0, -0.6, 0]), 42], [w(75), add(hb, [0.2, -0.6, 4.6]), add(hb, [0, -0.6, 0]), 42]], { ap: 0.4 });
  });
  // ===== HENDERSON =====
  shot(75, 'henderson forgot', (t) => {
    henBase();
    act(C.hen, t, { pos: hen(0, 0, 1), yaw: 0.4, keys: [[0, 'idle'], [w(79), 'shrug', 'io', 0.3]], faces: [[0, 'bored']] });
    cam(t, [[w(75) - 0.1, hen(6, 5, 11), hen(0, 3.5, 1), 46], [w(81), hen(5, 4.6, 9.5), hen(0, 3.5, 1), 46]], { ap: 0.3 });
  });
  shot(81, 'he shoveled scrape', (t) => {
    henBase(); const ph = Math.max(0, t - tScrape) * 7;
    act(C.hen, t, { pos: hen(0, 0, 1), yaw: 0.5, keys: [[0, 'shovel']], faces: [[0, 'bored']], extra: (tt, p) => ({ ...p, waist: [0.25 + 0.3 * Math.max(0, Math.sin(ph)), Math.sin(ph) * 0.2, 0] }) }); hold(C.shovel, C.hen, 'R', [0, -0.2, 0], [1.2, 0, 0]);
    for (let k = 0; k < 3; k++) FX.sparkBurst(hen(1.5, 0.8, 2.5), t, tScrape + k * 0.9, 14, 2, 0.6, 5 + k, '#ffffff');
    hit(tScrape, { z: 0.08, sh: 0.4, ca: 0.6 });
    cam(t, [[w(81) - 0.1, hen(6.5, 3.0, 9.5), hen(0.8, 2.8, 1.5), 46], [w(85), hen(5.6, 2.8, 8.5), hen(0.8, 2.6, 1.5), 46]], { ap: 0.4 });
  });
  shot(85, 'blue light behind him', (t) => {
    henBase(); const tg = w(86); const g = S(tg - 0.15, tg + 0.25, t);
    act(C.hen, t, { pos: hen(0, 0, 1), yaw: 0.5, keys: [[0, 'shovel']], faces: [[0, 'bored'], [w(90), 'scared']] }); hold(C.shovel, C.hen, 'R', [0, -0.2, 0], [1.2, 0, 0]);
    hu(0, t, { pos: hen(-1.8, 0, -3.2), yaw: 0.35, reach: [[-0.5, -0.6], [0, 0]], click: true, nod: 0.25 }); setGlow(0.2 + 0.8 * g, hen(-1.4, 9, -1.8), 55);
    hit(tg, { z: 0.16, sh: 0.9, ds: 0.2, ca: 1.4 });
    cam(t, [[w(85) - 0.1, hen(7, 3.0, 13), hen(-0.5, 6.5, -1), 52], [w(93), hen(6, 2.4, 11.5), hen(-0.5, 7.0, -1), 52]], { ap: 0.2 });
  });
  shot(93, 'he froze', (t) => {
    henBase(); const tf = w(94);
    act(C.hen, t, { pos: hen(0, 0, 1), yaw: 0.5, keys: [[0, 'shovel']], faces: [[0, 'scared'], [tf, 'frozen']], freeze: tf, freezeFace: true, noBlink: true }); hold(C.shovel, C.hen, 'R', [0, -0.2, 0], [1.2, 0, 0]);
    hu(0, t, { pos: hen(-1.8, 0, -3.2), yaw: 0.35, reach: [[-0.9 - 0.25 * S(tf, w(99), t), -0.9], [0, 0]], click: true, nod: 0.45, tilt: 0.3 }); setGlow(0.75, hen(-1.4, 9, -1.8), 55);
    st.desat = 0.35 * S(tf, tf + 0.3, t);
    const hb = C.hen.headWorld();
    cam(t, [[w(93) - 0.1, add(hb, [1.8, 0.0, 3.6]), add(hb, [-0.4, 0.3, 0]), 38], [w(99), add(hb, [1.4, 0.0, 3.0]), add(hb, [-0.5, 0.4, 0]), 38, 0, 'lin']], { ap: 0.6 });
  });
  shot(99, 'it walked away', (t) => {
    henBase(); const k = (t - w(99));
    act(C.hen, t, { pos: hen(0, 0, 1), yaw: 0.5, keys: [[0, 'shovel']], faces: [[0, 'frozen']], freeze: w(99), freezeFace: true, noBlink: true }); hold(C.shovel, C.hen, 'R', [0, -0.2, 0], [1.2, 0, 0]);
    hu(0, t, { pos: hen(-1.8 - k * 2.6, 0, -3.2 - k * 1.0), yaw: -PI / 2 - 0.4, walk: k * 2.5, click: true }); setGlow(0.4 * (1 - S(0, 1.2, k)), hen(-3, 9, -2), 40);
    cam(t, [[w(99) - 0.1, hen(6.5, 4.2, 10), hen(-2.5, 5, -2), 50], [w(103), hen(6.5, 4.6, 11), hen(-3.5, 5, -2), 50]], { ap: 0.2 });
  });
  shot(103, 'thats the rule', (t) => {
    strBase({ dark: false, ki: 40 });
    act(C.benny, t, { pos: STR, yaw: 0.05, keys: [[0, 'idle'], [w(105), 'pointUp', 'back', 0.3], [w(106), SHH, 'io', 0.3]], faces: [[0, 'neutral'], [w(108), 'smug']], talk: [[w(103), w(106), 0.6]] });
    const hb = C.benny.headWorld();
    cam(t, [[w(103) - 0.1, add(hb, [0.4, -0.8, 6.5]), add(hb, [0, -0.6, 0]), 44], [w(111), add(hb, [0.2, -0.6, 5.2]), add(hb, [0, -0.5, 0]), 44]], { ap: 0.4 });
  });
  // ===== MIA =====
  shot(111, 'easy for me mia', (t) => {
    livBase();
    act(C.benny, t, { pos: lv(2.2, 0, 0.2), yaw: -1.1, keys: [[0, 'idle'], [w(114), 'point', 'io', 0.3]], faces: [[0, 'smug'], [w(114), 'worried']], talk: [[w(111), e(113), 0.6]] });
    act(C.mia, t, { pos: lv(-1.6, 0, 0.6), yaw: 0.4, keys: [[0, 'idle']], faces: [[0, 'happy']], extra: (tt, p) => ({ ...p, hy: (p.hy || 0) + 0.25 * Math.abs(Math.sin(tt * 5)) }) });
    cam(t, [[w(111) - 0.1, lv(-0.4, 4.0, 9.4), lv(-0.2, 2.9, 0.4), 54], [w(120), lv(-0.4, 3.9, 8.8), lv(-0.2, 2.9, 0.4), 54]], { ap: 0.35 });
  });
  shot(120, 'when scared she hiccups', (t) => {
    livBase(); const th = w(126) + 0.1;
    act(C.mia, t, { pos: lv(-0.8, 0, 0.4), yaw: 0.2, keys: [[0, 'cheeks']], faces: [[0, 'scared'], [th, 'shock'], [th + 0.4, 'scared']], extra: (tt, p) => { const d = tt - th; return d > 0 && d < 0.35 ? { ...p, hy: (p.hy || 0) + 0.9 * Math.sin(d / 0.35 * PI) } : p; } });
    hit(th, { z: 0.1, sh: 0.4, ca: 0.6 });
    const hb = C.mia.headWorld();
    cam(t, [[w(120) - 0.1, add(hb, [0.8, -0.2, 4.6]), add(hb, [0, -0.3, 0]), 40], [w(127), add(hb, [0.5, -0.2, 3.8]), add(hb, [0, -0.2, 0]), 40]], { ap: 0.5 });
  });
  // ===== POWER OUT =====
  shot(127, 'power went out', (t) => {
    const to = w(130) + 0.05; if (t < to) livBase(); else darkLiv();
    const SIT = { from: 'sit' };
    act(C.dad, t, { pos: lv(0.8, 1.45, -7.0), yaw: 0, keys: [[0, SIT]], faces: [[0, 'happy'], [to, 'scared']] });
    act(C.mom, t, { pos: lv(-1.6, 1.45, -7.0), yaw: 0, keys: [[0, SIT]], faces: [[0, 'happy'], [to, 'scared']] });
    act(C.mia, t, { pos: lv(2.9, 1.45, -6.8), yaw: -0.2, keys: [[0, SIT]], faces: [[0, 'happy'], [to, 'scared']] });
    act(C.benny, t, { pos: lv(-3.9, 1.45, -7.0), yaw: 0.15, keys: [[0, SIT]], faces: [[0, 'happy'], [to, 'scared']] });
    st.flash = t > to && t < to + 0.06 ? 0.0 : 0; hit(to, { z: 0.06, sh: 0.3, ds: 0.6, ca: 0.5 });
    cam(t, [[w(127) - 0.1, lv(0, 6.0, 8.5), lv(0, 4.4, -7), 50], [w(132), lv(0, 5.8, 7.5), lv(0, 4.4, -7), 50]], { ap: 0.25 });
  });
  shot(132, 'dead quiet family', (t) => {
    darkLiv(); const SIT = { from: 'sit' };
    act(C.dad, t, { pos: lv(0.8, 1.45, -7.0), yaw: 0.25, keys: [[0, SIT], [w(138), { from: 'sit', ikL: { t: [1.2, 3.6, 0.8], k: 1, pole: [0, -1, 0] } }, 'io', 0.4]], faces: [[0, 'scared']] });
    act(C.mom, t, { pos: lv(-1.6, 1.45, -7.0), yaw: 0, keys: [[0, SIT], [w(134), { from: 'sit', ...COVER }, 'io', 0.3]], faces: [[0, 'scared']] });
    act(C.mia, t, { pos: lv(2.6, 1.45, -6.6), yaw: -0.5, keys: [[0, SIT]], faces: [[0, 'scared']] });
    act(C.benny, t, { pos: lv(-3.9, 1.45, -7.0), yaw: 0.15, keys: [[0, SIT]], faces: [[0, 'scared']], look: [0.4, 0] });
    cam(t, [[w(132) - 0.1, lv(-0.5, 5.6, 6.5), lv(0, 4.4, -7), 46], [w(141), lv(-0.2, 5.4, 5.2), lv(0.3, 4.4, -7), 46]], { ap: 0.45 });
  });
  const WINP = lv(9, 0, -13.2);
  shot(141, 'fingers click window', (t) => {
    darkLiv();
    hu(0, t, { pos: WINP, yaw: 0, s: 0.85, reach: [[-1.35, -0.55], [-1.2, -0.6]], click: t > w(145), nod: 0.35 }); setGlow(0.35 + 0.25 * S(w(146), w(148), t), [WINP[0], 8, WINP[2] + 1.2], 40);
    for (const i of [146, 147, 148]) kick(t, w(i), 0.25, 0.2);
    cam(t, [[w(141) - 0.1, lv(7.5, 7.6, -2.5), lv(9, 8.2, -10), 40], [w(149), lv(8, 7.8, -4.5), lv(9, 8.4, -10), 40, 0, 'lin']], { ap: 0.5 });
  });
  shot(149, 'right outside our window', (t) => {
    darkLiv(); const SIT = { from: 'sit' };
    act(C.dad, t, { pos: lv(0.8, 1.45, -7.0), yaw: 0.25, keys: [[0, { from: 'sit', ikL: { t: [1.2, 3.6, 0.8], k: 1, pole: [0, -1, 0] } }]], faces: [[0, 'terror']], look: [0.6, 0.2] });
    act(C.mia, t, { pos: lv(2.6, 1.45, -6.6), yaw: -0.5, keys: [[0, SIT]], faces: [[0, 'terror']], look: [0.6, 0.2] });
    act(C.mom, t, { pos: lv(-1.6, 1.45, -7.0), yaw: 0, keys: [[0, { from: 'sit', ...COVER }]], faces: [[0, 'terror']], look: [0.6, 0.2] });
    act(C.benny, t, { pos: lv(-3.9, 1.45, -7.0), yaw: 0.15, keys: [[0, SIT]], faces: [[0, 'terror']], look: [0.6, 0.2] });
    hu(0, t, { pos: WINP, yaw: -0.3, s: 0.85, reach: [[-1.75, -0.35], [-1.6, -0.4]], click: true, nod: 0.45, turn: -0.3 }); setGlow(0.55, [WINP[0], 8, WINP[2] + 1.2], 45);
    cam(t, [[w(149) - 0.1, lv(-4, 5.5, 8), lv(4, 5, -8), 52], [w(153), lv(-3.4, 5.3, 7), lv(4, 5, -8), 52]], { ap: 0.2 });
  });
  shot(153, 'mia covers mouth', (t) => {
    darkLiv(); WD.lamp(2, lv(4, 5, -4), '#4fd8ff', 8, 8);
    act(C.mia, t, { pos: lv(2.6, 1.45, -6.6), yaw: -0.3, keys: [[0, { from: 'sit' }], [w(154), { from: 'sit', ...POSE_CHEEKS }, 'io', 0.35]], faces: [[0, 'terror']], look: [0.5, 0.1], extra: (tt, p) => { const d = tt - tHic; return d > 0 && d < 0.35 ? { ...p, hy: (p.hy || 0) + 0.7 * Math.sin(d / 0.35 * PI) } : p; } });
    if (t > tHic) { hu(0, t, { pos: WINP, yaw: -0.5, s: 0.85, reach: [[-1.75, -0.35], [-1.6, -0.4]], click: true, nod: 0.3, turn: -0.5 }); setGlow(1, [WINP[0], 8, WINP[2] + 1.2], 80); }
    hit(tHic, { z: 0.22, sh: 1.2, ds: 0.2, ca: 2.0 });
    const hb = C.mia.headWorld();
    cam(t, [[w(153) - 0.1, add(hb, [-1.6, 0.2, 5.4]), add(hb, [0, -0.4, 0]), 36], [tHic, add(hb, [-1.3, 0.1, 4.4]), add(hb, [0, -0.3, 0]), 36, 0, 'lin']], { ap: 0.6, hand: 0.03 });
    if (t > tHic) { st.tint = '#a8e8ff'; st.exposure = 0.95; }
  });
  shot(159, 'end husher at window', (t) => {
    darkLiv();
    hu(0, t, { pos: lv(9, 0, -12.2), yaw: 0, s: 0.85, reach: [[-1.75, -0.35], [-1.6, -0.4]], click: true, nod: 0.5 }); setGlow(1, lv(9, 9, -10.8), 90);
    cam(t, [[w(159) - 0.1, lv(9, 8.6, -2.5), lv(9, 9.6, -12), 50], [T.duration, lv(9, 8.8, -4.5), lv(9, 9.8, -12), 50]], { ap: 0.3 });
    st.tint = '#a8e8ff'; st.fade = S(T.duration - 0.15, T.duration, t);
  });
}

export function frameState(f) {
  const t = f / 30; st = { time: t }; hits = []; shake = 0; FX.resetFx(); hideAll();
  let k = 0; while (k < SH.length - 1 && t >= start(k + 1)) k++;
  SH[k].fn(t);
  CRACK.emissiveIntensity = 0.6 + GLOW * 3.2 * (0.92 + 0.08 * Math.sin(t * 23));
  const indoor = /school|mia|power|quiet|window|mouth|easy|hiccup/.test(SH[k].name);
  WD.updateSnow(t, !indoor);
  st.shot = k; st.bloom = st.bloom ?? 0.7; st.grain = st.grain ?? 0.04; st.name = SH[k].name;
  return st;
}

// ---------- captions ----------
const SOLO = new Set([15, 18, 29, 31, 47, 94, 105, 126, 146, 147, 148, 158]);
const BIG = new Set([15, 47, 94, 126, 158]);
const BLUEW = new Set([18, 29, 31, 146, 147, 148]);
let CH = null;
function chunks() {
  if (CH) return CH; CH = []; let cur = [];
  const flush = () => { if (cur.length) CH.push(cur); cur = []; };
  for (let i = 0; i < NW; i++) {
    if (SOLO.has(i)) { flush(); CH.push([i]); continue; }
    cur.push(i); const w = T.words[i].w;
    if (/[.,!?:;]["”]?$|\.\.\.$/.test(w) || cur.length >= 3) flush();
  }
  flush(); return CH;
}
const clean = (w) => w.replace(/["“”]/g, '').toUpperCase().replace(/[.,:;]+$/, '').replace(/\.\.\.$/, '');
export function captionChunk(t) {
  if (t > tHic - 0.1 && t < wS(159) - 0.05) return null;
  const L = chunks(); let c = null;
  for (const ch of L) { const s = wS(ch[0]) - 0.05; const e2 = Math.max(wE(ch[ch.length - 1]) + 0.12, s + 0.35); if (t >= s && t < e2) c = ch; }
  if (!c) return null;
  let a = 0; c.forEach((i, j) => { if (t >= wS(i) - 0.03) a = j; });
  const big = BIG.has(c[0]) && c.length === 1;
  return { words: c.map(i => clean(T.words[i].w)), act: a, k: t - wS(c[a]), k0: t - wS(c[0]) + 0.05, big, color: BLUEW.has(c[0]) ? '#7FE3FF' : null };
}
// ---------- 2D overlay ----------
function label(ctx, txt, x, y, size, fill, rot = 0, s = 1) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.font = `${size}px Lucky`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round'; ctx.lineWidth = size * 0.22; ctx.strokeStyle = '#0b0710'; ctx.strokeText(txt, 0, 0); ctx.fillStyle = fill; ctx.fillText(txt, 0, 0); ctx.restore(); }
function box(ctx, x, y, w, h, fill, rot = 0) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.fillStyle = fill; ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, 22); ctx.fill(); ctx.lineWidth = 10; ctx.strokeStyle = '#0b0710'; ctx.stroke(); ctx.restore(); }
// NOISE METER: the visible system (improve.md focus for this episode)
function noiseLevel(t) {
  const w = wS; let v = 0.06 + 0.03 * Math.sin(t * 3);
  const spike = (t0, a, d = 0.9) => { const k = t - t0; if (k > -0.1 && k < d) v = Math.max(v, a * (k < 0 ? 1 + k * 10 : 1 - k / d)); };
  spike(tScrape, 0.62, 1.6); spike(tScrape + 0.9, 0.55, 1.2); spike(w(126) + 0.1, 0.5); spike(w(146), 0.3, 0.4); spike(w(147), 0.32, 0.4); spike(w(148), 0.34, 0.4);
  if (t > tHic) v = Math.max(v, 1.0 - 0.04 * Math.sin(t * 30));
  if (t >= w(60) && t < w(68)) v = Math.max(v, 0.45 + 0.1 * Math.sin(t * 17));
  return clamp(v);
}
export function overlayFx(t) {
  const out = []; const w = wS;
  // cover / thumbnail
  if (t < w(16)) out.push((ctx, W, H) => { const k = 1 - S(w(16) - 0.25, w(16), t); ctx.save(); ctx.globalAlpha = k; label(ctx, "DON'T MAKE", W / 2, H * 0.11, 130, '#FFFFFF', -0.04); label(ctx, 'A SOUND', W / 2, H * 0.195, 210, '#FF3B3B', -0.04, 1 + 0.04 * Math.sin(t * 9));
    ctx.save(); ctx.translate(W * 0.8, H * 0.31); ctx.rotate(-0.5 + 0.08 * Math.sin(t * 10)); ctx.fillStyle = '#7FE3FF'; ctx.strokeStyle = '#0b0710'; ctx.lineWidth = 12; ctx.beginPath(); ctx.moveTo(-30, -110); ctx.lineTo(30, -110); ctx.lineTo(30, 10); ctx.lineTo(80, 10); ctx.lineTo(0, 110); ctx.lineTo(-80, 10); ctx.lineTo(-30, 10); ctx.closePath(); ctx.stroke(); ctx.fill(); ctx.restore(); ctx.restore(); });
  // creature name card
  if (t >= w(25) && t < w(28)) { const k = t - w(25); out.push((ctx, W, H) => { const s = back(clamp(k / 0.3)); box(ctx, W / 2, H * 0.15, 760, 170, '#0b0710', -0.03); label(ctx, 'THE HUSHERS', W / 2, H * 0.152, 110, '#7FE3FF', -0.03, s); }); }
  // noise meter HUD from "silent" to the end
  if (t >= w(42) && t < w(159)) out.push((ctx, W, H) => { const v = noiseLevel(t); const x = W * 0.075, y0 = H * 0.30, h = H * 0.3, bw = 58;
    ctx.save(); ctx.fillStyle = 'rgba(11,7,16,0.75)'; ctx.beginPath(); ctx.roundRect(x - bw / 2 - 10, y0 - 10, bw + 20, h + 20, 18); ctx.fill(); ctx.lineWidth = 8; ctx.strokeStyle = '#0b0710'; ctx.stroke();
    const g = ctx.createLinearGradient(0, y0 + h, 0, y0); g.addColorStop(0, '#2bd96b'); g.addColorStop(0.55, '#ffd23f'); g.addColorStop(1, '#ff3b3b'); ctx.fillStyle = g; const fh = h * v; ctx.fillRect(x - bw / 2, y0 + h - fh, bw, fh);
    ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 4; ctx.setLineDash([10, 8]); ctx.beginPath(); ctx.moveTo(x - bw / 2 - 6, y0 + h * 0.3); ctx.lineTo(x + bw / 2 + 6, y0 + h * 0.3); ctx.stroke(); ctx.setLineDash([]);
    ctx.restore(); label(ctx, 'NOISE', x + 4, y0 + h + 52, 44, v > 0.7 ? '#FF3B3B' : '#FFFFFF', 0); if (v > 0.7 && Math.sin(t * 20) > 0) label(ctx, 'DANGER', x + 30, y0 - 40, 46, '#FF3B3B', -0.1); });
  // socks tag, mayor tag
  const tag = (a, b, txt, col) => { if (t >= a && t < b) { const k = t - a; out.push((ctx, W, H) => { const x = -1000 + 1000 * easeOut(clamp(k / 0.25)); ctx.save(); ctx.translate(x, 0); box(ctx, W / 2, H * 0.15, 820, 150, col, -0.04); label(ctx, txt, W / 2, H * 0.152, 92, '#FFFFFF', -0.04); ctx.restore(); }); } };
  tag(w(48) + 0.2, w(54), 'SOCKS > SHOES', '#2e5a8a'); tag(w(56), w(60), 'SIGN LANGUAGE 101', '#2bb24c'); tag(w(68), w(72), 'MAYOR: MUTED', '#7b2fbe'); tag(w(103), w(111), 'RULE: NO SOUND', '#E0453A');
  // SCRAPE onomatopoeia
  for (const ts of [tScrape, tScrape + 0.9]) if (t >= ts && t < ts + 0.7) { const k = t - ts; out.push((ctx, W, H) => label(ctx, 'SCRAAAPE', W * 0.55, H * 0.42, 150, '#FFFFFF', -0.12, back(clamp(k / 0.2)))); }
  // Mia name card
  if (t >= w(117) && t < w(120)) { const k = t - w(117); out.push((ctx, W, H) => { const x = -700 + 760 * easeOut(clamp(k / 0.25)); ctx.save(); ctx.translate(x, H * 0.16); ctx.rotate(-0.04); ctx.fillStyle = '#ff7eb6'; ctx.beginPath(); ctx.roundRect(0, 0, 620, 150, 20); ctx.fill(); ctx.lineWidth = 10; ctx.strokeStyle = '#0b0710'; ctx.stroke(); ctx.fillStyle = '#0b0710'; ctx.font = '96px Lucky'; ctx.textBaseline = 'middle'; ctx.fillText('MIA', 40, 80); ctx.font = '56px Lucky'; ctx.fillStyle = '#ffffff'; ctx.fillText('LITTLE SIS', 250, 84); ctx.restore(); }); }
  // HIC!
  const hic = (ts, size, col) => { if (t >= ts && t < ts + 0.9) { const k = t - ts; out.push((ctx, W, H) => label(ctx, 'HIC!', W * 0.5, H * 0.3, size, col, -0.1, back(clamp(k / 0.15)))); } };
  hic(w(126) + 0.1, 180, '#FFE53E'); hic(tHic, 300, '#FF3B3B');
  // end card
  if (t >= w(159)) { const k = t - w(159); out.push((ctx, W, H) => { const s = back(clamp(k / 0.3)); label(ctx, 'COULD YOU STAY', W / 2, H * 0.11, 108, '#FFFFFF', -0.05, s); label(ctx, 'SILENT?', W / 2, H * 0.185, 170, '#7FE3FF', -0.05, s); if (t > w(167)) { box(ctx, W / 2, H * 0.82, 520, 150, '#FF3B3B', 0.04); label(ctx, 'PART 2', W / 2, H * 0.822, 110, '#FFFFFF', 0.04, back(clamp((t - w(167)) / 0.3))); } }); }
  return out;
}
