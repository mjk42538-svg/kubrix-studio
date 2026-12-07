// KUBRIX — HORROR TOWN "THE HUSH" (full episode remake, 7 Dec): rebuilt on the niche references' architecture.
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
const H = WD.HALL;
const BK = [500, 0, 0]; const bk = (x, y, z) => [BK[0] + x, y, BK[2] + z];
const MH = [0, 0, 28]; // Miller house (front faces -z)
const STR = [-46, 0, -1];
const SHH = { ikR: { t: [-0.05, 5.15, 0.95], k: 1, pole: [1, -0.6, 0.2] } };
const COVER = { ikL: { t: [0.15, 4.95, 0.9], k: 1, pole: [-1, -0.6, 0.2] }, ikR: { t: [-0.15, 4.85, 0.95], k: 1, pole: [1, -0.6, 0.2] } };
const CHEEKS = { ikL: { t: [0.6, 5.05, 0.8], k: 1, pole: [1, -0.5, 0] }, ikR: { t: [-0.6, 5.05, 0.8], k: 1, pole: [1, -0.5, 0] } };
const SIGNS = ['point', 'pointUp', 'thumb', 'chin', 'present', 'stop', 'shrug'];
const SIT = { from: 'sit' };
const PETE = { skin: '#E8B796', shirt: '#ffffff', pants: '#4a4a5a', shoes: '#222', hair: 'cap', capColor: '#f4f4f4', hairColor: '#5a3a22', mustache: '#5a3a22', longSleeves: true, scale: 1.05, seed: 21 };
const TEACH = { skin: '#C68E6A', shirt: '#7b2fbe', pants: '#2a2a3a', shoes: '#111', hair: 'bob', hairColor: '#2b1d14', longSleeves: true, scale: 1.04, seed: 23 };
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
const bkBase = (o = {}) => { warm(BK, [[bk(-4, 9, 3), '#ffdcb0', o.ki ?? 38, 30], [bk(5, 8, 5), '#ffe8c8', 26, 26], [bk(0, 6, -6), '#ffc890', 18, 18]]); };
const hallBase = (o = {}) => night([H[0], 0, H[2] + 6], { dark: o.dark, li: o.li ?? 60, key: [H[0] - 4, 9, H[2] + 9], ki: o.ki ?? 50, keyC: '#ffe6c8', rim: [H[0] + 5, 8, H[2] - 5], ri: 40, rimC: '#9fb8ff' });
const squareDark = () => night([H[0], 0, -18], { dark: true, li: 0, key: [H[0], 18, -14], ki: 14, keyC: '#9fb8ff' });

let SIGN = null, TAPE = null, POWER = 1, P_ = {};
export async function setupStory() {
  T = await (await fetch('../work/' + (Q.get('timing') || 'timing.json'))).json();
  try { setEnv(await (await fetch('../work/' + (Q.get('env') || 'env_v2.json'))).json()); } catch (e) { }
  wS = (i) => T.words[Math.min(i, T.words.length - 1)].s; wE = (i) => T.words[Math.min(i, T.words.length - 1)].e; NW = T.words.length;
  C.benny = new Rig(BEN); C.mia = new Rig(MIA); C.hen = new Rig(HENO); C.mayor = new Rig(MAYO); C.dad = new Rig(DADO); C.mom = new Rig(MOMO); C.pete = new Rig(PETE); C.teach = new Rig(TEACH);
  const SK = ['#F2C9A0', '#C68E6A', '#8D5A3B', '#F5D3B8', '#E8B796', '#8D5A3B'], SHC = ['#f2b630', '#e94f4f', '#7cc24a', '#c3aed6', '#3fa7d6', '#ff8a3d'];
  C.folk = SK.map((s, i) => new Rig({ skin: s, shirt: SHC[i], pants: ['#2f3b57', '#4b3a2a', '#3d5a80', '#5a4a6a', '#3a3a3a', '#2f5a3a'][i], shoes: ['#d9cbb0', '#c94b4b', '#9fb8d9', '#e8e2d0', '#d9cbb0', '#e8e2d0'][i], soles: '#e8e2d0', hair: ['bob', 'cap', 'beanie', 'buzz', 'messy', 'bun'][i], hairColor: ['#2b1d14', '#7a4a28', '#e3b04b', '#1a1a1a', '#3a2a1a', '#e3b04b'][i], capColor: ['#e0453a', '#3f6e9e', '#7b2fbe', '#2e8b57', '#e0453a', '#3f6e9e'][i], longSleeves: i % 2 === 0, scale: i > 3 ? 0.78 : 1, seed: 10 + i }));
  C.allR = [C.benny, C.mia, C.hen, C.mayor, C.dad, C.mom, C.pete, C.teach, ...C.folk];
  for (let i = 0; i < 12; i++) HU.push(husher(i * 11 + 3));
  TAPE = part(1.1, 0.34, 0.08, plastic('#d8d2c4', { rough: 0.8 }), [0, -0.3, 0.68], 0.03, C.mayor.head, [0, 0, 0.08]);
  const metal = plastic('#c9cdd4', { metal: 0.8, rough: 0.25 });
  P_.tray = part(2.2, 0.08, 1.4, metal, [0, 0, 0], 0.03); P_.tray.visible = false;
  P_.shovel = group([0, 0, 0]); { const wood = P('#8a5a3c'); part(0.16, 3.6, 0.16, wood, [0, 0.4, 0], 0.05, P_.shovel); part(0.9, 0.12, 0.16, P('#222'), [0, 2.2, 0], 0.04, P_.shovel); part(1.3, 0.1, 1.2, metal, [0, -1.5, 0.35], 0.03, P_.shovel, [0.35, 0, 0]); } P_.shovel.visible = false;
  P_.pot = group([0, 0, 0]); { mesh(new THREE.CylinderGeometry(0.55, 0.5, 0.6, 16, 1, true), metal, [0, 0, 0], P_.pot); part(0.9, 0.08, 0.12, P('#222'), [0.8, 0.2, 0], 0.03, P_.pot); } P_.pot.visible = false;
  P_.pot2 = P_.pot.clone(); scene.add(P_.pot2); P_.pot2.visible = false;
  P_.flash = group([0, 0, 0]); { mesh(new THREE.CylinderGeometry(0.16, 0.14, 1.1, 10), P('#2a2a30'), [0, 0, 0], P_.flash, [PI / 2, 0, 0]); const tip = mesh(new THREE.CylinderGeometry(0.22, 0.18, 0.25, 12), glow('#fff6d0', 6), [0, 0, 0.65], P_.flash, [PI / 2, 0, 0]); tip.castShadow = false; } P_.flash.visible = false;
  P_.pizza = part(1.6, 0.25, 1.6, plastic('#fff', { map: WD.textTex('PIZZA', { bg: '#f2e6cf', color: '#c42b2b', size: 120, w: 512, h: 512 }) }), [0, 0, 0], 0.04); P_.pizza.visible = false;
  P_.mic = group([0, 0, 0]); { part(0.1, 1.2, 0.1, P('#222'), [0, 0, 0], 0.03, P_.mic); mesh(new THREE.SphereGeometry(0.22, 12, 10), P('#333'), [0, 0.7, 0], P_.mic); } P_.mic.visible = false;
  P_.can = group([0, 0, 0]); { mesh(new THREE.CylinderGeometry(0.85, 0.75, 2.2, 16), plastic('#7a8290', { metal: 0.6, rough: 0.35 }), [0, 1.1, 0], P_.can); mesh(new THREE.CylinderGeometry(0.95, 0.95, 0.15, 16), plastic('#8a92a0', { metal: 0.6, rough: 0.3 }), [0, 2.28, 0], P_.can); } P_.can.position.set(31, 0, -12);
  // HOLLOWBROOK sign on the plaza arch
  { const tt = WD.textTex('HOLLOWBROOK', { bg: '#1d2a44', color: '#e8f4ff', size: 150, border: '#7fe3ff', bw: 16, w: 1400, h: 260 }); const m = plastic('#ffffff', { map: tt, emissive: '#ffffff', emissiveMap: tt, ei: 0.45 });
    SIGN = mesh(new THREE.PlaneGeometry(14, 2.6), m, [0, 7.85, -6.25]); SIGN.castShadow = false; const b2 = mesh(new THREE.PlaneGeometry(14, 2.6), m, [0, 7.85, -6.75], scene, [0, PI, 0]); b2.castShadow = false; }
  // BAKERY set (new)
  { const g = group(BK); const wall = P('#f3e3c6'), wood = plastic('#8a5a3c', { rough: 0.5 }), tile = plastic('#e9e4da', { rough: 0.4 });
    part(26, 0.4, 22, tile, [0, -0.2, 0], 0.02, g).castShadow = false;
    for (let i = -6; i <= 6; i++) for (let j = -5; j <= 5; j++) if ((i + j) % 2 === 0) { const t = part(2, 0.02, 2, P('#2a2a30'), [i * 2, 0.01, j * 2], 0.01, g); t.castShadow = false; }
    part(9, 16, 0.5, wall, [-8.5, 8, -9], 0.02, g); part(9, 16, 0.5, wall, [8.5, 8, -9], 0.02, g); part(8, 4, 0.5, wall, [0, 2, -9], 0.02, g); part(8, 7, 0.5, wall, [0, 12.5, -9], 0.02, g);
    const win = mesh(new THREE.PlaneGeometry(8, 5), plastic('#a8c8ff', { transparent: true, opacity: 0.1, rough: 0.05, env: 2 }), [0, 6.5, -8.8], g); win.castShadow = false; win.userData.noDepth = true;
    part(8.4, 0.35, 0.6, P('#fff'), [0, 9.1, -8.7], 0.04, g); part(8.4, 0.35, 0.6, P('#fff'), [0, 4.0, -8.7], 0.04, g); part(0.3, 5.4, 0.6, P('#fff'), [0, 6.5, -8.7], 0.04, g);
    part(0.5, 16, 22, P('#ead6b4'), [-13, 8, 0], 0.02, g); part(0.5, 16, 22, P('#ead6b4'), [13, 8, 0], 0.02, g); part(26, 0.5, 22, P('#fff6e6'), [0, 16, 0], 0.02, g);
    part(16, 3.2, 2.4, wood, [0, 1.6, -2.5], 0.1, g); part(16.4, 0.3, 2.8, P('#efe7da'), [0, 3.35, -2.5], 0.05, g);
    const bread = plastic('#d18b3c', { rough: 0.55 }), bread2 = plastic('#b8732e', { rough: 0.6 });
    for (let i = 0; i < 9; i++) { const l = mesh(new THREE.SphereGeometry(0.55, 14, 10), i % 2 ? bread : bread2, [-6.5 + i * 1.6, 3.85, -2.5 + (i % 3 - 1) * 0.5], g); l.scale.set(1.5, 0.75, 0.9); }
    for (const [x0] of [[-8.5], [8.5]]) for (let r = 0; r < 3; r++) { part(7.6, 0.25, 1.6, wood, [x0, 4 + r * 3, -8.1], 0.04, g); for (let i = 0; i < 5; i++) { const l = mesh(new THREE.SphereGeometry(0.5, 12, 8), (i + r) % 2 ? bread : bread2, [x0 - 3 + i * 1.5, 4.55 + r * 3, -8.1], g); l.scale.set(1.3, 0.7, 0.9); } }
    const st2 = WD.textTex("PETE'S BAKERY", { bg: '#7a2e2e', color: '#ffe9c0', size: 110, w: 1024, h: 200 }); part(9, 1.8, 0.2, plastic('#fff', { map: st2 }), [0, 14.2, -8.6], 0.04, g);
    for (let i = 0; i < 6; i++) pine(BK[0] - 10 + i * 4, BK[2] - 22 - hash(i) * 6, 1.2);
    part(60, 0.4, 30, WD.SNOW, [BK[0], -0.1, BK[2] - 26], 0.1).castShadow = false; }
  // Miller house (own window material so it can go dark on its own)
  P_.mwin = glow('#ffc76b', 2.6);
  WD.house(MH[0], MH[2], PI, { color: '#e6e1d3', roof: '#3a3f5a', w: 13, wins: [] });
  for (const wx of [-2.4, 2.6]) { const p = part(1.8, 1.7, 0.2, P_.mwin, [MH[0] - wx, 3.6, MH[2] - 5.12], 0.04); p.castShadow = false; part(2.2, 2.1, 0.18, P('#f2efe8'), [MH[0] - wx, 3.6, MH[2] - 5.04], 0.05); }
  { const c = WD.slideTex.userData.ctx; c.fillStyle = '#f7f9ff'; c.fillRect(0, 0, 1024, 576); c.fillStyle = '#2a4cc9'; c.fillRect(0, 0, 1024, 120); c.fillStyle = '#fff'; c.font = '900 64px "DejaVu Sans"'; c.textAlign = 'left'; c.fillText('WINTER RULES', 40, 84); c.fillStyle = '#222'; c.font = '700 48px "DejaVu Sans"'; ['1. NO TALKING', '2. NO SNEEZING', '3. NO BURPING (KEVIN)', '4. BELL = FLASHLIGHT'].forEach((l, i) => c.fillText(l, 60, 210 + i * 80)); WD.slideTex.needsUpdate = true; }
  buildShots();
  window.shotList = () => SH.map((s, i) => [i, s.name, s.i0, +start(i).toFixed(2)]);
}
function pine(x, z, s) { const g = group([x, 0, z]); g.scale.setScalar(s); part(0.7, 2.2, 0.7, P('#5b3d2b'), [0, 1.1, 0], 0.1, g); [[4.2, 3.2, 2.4], [3.4, 2.9, 4.4], [2.5, 2.5, 6.2]].forEach(([r, h, y]) => mesh(new THREE.ConeGeometry(r, h, 7), P('#1f5e44'), [0, y, 0], g)); }
function start(i) { return i === 0 ? 0 : wS(SH[i].i0) - 0.07; }
function shot(i0, name, fn) { SH.push({ i0, name, fn }); }
function hideAll() { for (const r of C.allR) r.hide(); for (const h of HU) h.g.visible = false; for (const k of ['tray', 'shovel', 'pot', 'pot2', 'flash', 'pizza', 'mic']) { const o = P_[k]; o.visible = false; if (o.parent !== scene) scene.attach(o); } P_.can.visible = true; P_.can.position.set(31, 0, -12); P_.can.rotation.set(0, 0, 0); GLOW = 0; POWER = 1; P_.mwin.emissiveIntensity = 2.6; P_.mwin.color.set('#ffc76b'); TAPE.visible = true; TAPE.scale.setScalar(1); }
function hold(obj, rig, side = 'R', pos = [0, 0, 0], rot = [0, 0, 0]) { const g = (side === 'R' ? rig.R : rig.L).grip; if (obj.parent !== g) g.add(obj); obj.position.set(...pos); obj.rotation.set(...rot); obj.scale.setScalar(1 / rig.sc); obj.visible = true; }
let tHic = 0;
const SQ = []; for (let i = 0; i < 12; i++) { const a = -0.9 + i * (1.8 / 11); SQ.push([H[0] + Math.sin(a) * 14, 0, -34 + Math.cos(a) * 11 + (i % 2) * 2.5]); }
function squareHushers(t, o = {}) { for (let i = 1; i < 12; i++) { const p = SQ[i]; if (o.shatter != null && t > o.shatter + i * 0.06 + 0.05) continue; hu(i, t, { pos: p, yaw: Math.atan2(H[0] - p[0], -34 - p[2]) + PI, reach: [[0, 0], [0, 0]], click: true, nod: o.flinch ? 0.4 * Math.max(0, Math.sin(t * 13 + i)) : 0, tilt: o.flinch ? 0.3 * Math.sin(t * 9 + i) : 0 }); } }

function buildShots() {
  const w = wS, e = wE;
  tHic = e(207) + 0.35;
  // ===== HOOK =====
  shot(0, 'hook husher behind benny', (t) => {
    strBase(); const tf = w(10);
    act(C.benny, t, { pos: STR, yaw: 0.15, keys: [[0, COVER]], faces: [[0, 'terror']], look: [-0.4, 0.1] });
    hu(0, t, { pos: [-48.6, 0, -6.5], yaw: 0.2, reach: [[-0.25 - 0.4 * S(0, 2.5, t), -0.5], [0.1, -0.2]], click: true, tilt: 0.25 * S(1, 2.2, t) }); setGlow(0.35 + 0.65 * S(tf - 0.1, tf + 0.25, t), [-48.2, 9, -4.8], 40);
    hit(0.04, { z: 0.14, sh: 0.9, ds: 0.2, ca: 1.2 }); hit(tf, { z: 0.12, sh: 0.6, ca: 1.0 });
    cam(t, [[0, [-44.8, 3.4, 6.8], [-47.2, 6.4, -3], 56], [w(13), [-45.0, 3.2, 5.6], [-47.4, 6.8, -3], 56, 0, 'lin']], { ap: 0.25 });
  });
  shot(13, 'first snow hushers come', (t) => {
    night([0, 0, -50], { dark: true, li: 0, key: [0, 12, -38], ki: 20, keyC: '#9fb8ff' });
    const k = S(w(13), w(22), t);
    [[-6, -54, 0.1], [2.5, -58, -0.05], [9, -52, -0.2]].forEach(([x, z, y], i) => hu(i, t, { pos: [x, 0, z + 4 * k], yaw: y, walk: (t - w(13)) * 2.2 + i, click: true }));
    setGlow(0.5, [2, 9, -46], 50);
    cam(t, [[w(13) - 0.1, [1, 3.0, -30], [2, 8, -55], 46], [w(22), [1, 2.4, -34], [2, 9, -55], 46]], { ap: 0.2 });
  });
  shot(22, 'porcelain no eyes no mouth', (t) => {
    night([0, 0, -50], { dark: true, li: 0, key: [3, 14, -44], ki: 4, keyC: '#cfe0ff' }); st.exposure = 0.62;
    hu(0, t, { pos: [0, 0, -50], yaw: 0, click: true }); setGlow(0.3, [0, 9.5, -47], 40);
    cam(t, [[w(22) - 0.1, [1.6, 13.4, -42.5], [0, 12.7, -50], 26], [w(31), [0.6, 12.6, -43.4], [0, 12.4, -50], 24, 0, 'lin']], { ap: 0.5 });
  });
  shot(31, 'crack glows brighter', (t) => {
    night([0, 0, -50], { dark: true, li: 0, key: [3, 14, -44], ki: 4, keyC: '#cfe0ff' }); st.exposure = 0.7;
    const g = 0.15 + 0.85 * S(w(39), w(45), t);
    hu(0, t, { pos: [0, 0, -50], yaw: 0, click: true }); setGlow(g, [0, 9.5, -47], 55);
    cam(t, [[w(31) - 0.1, [0.4, 8.6, -43.5], [0, 8.8, -50], 30], [w(46), [0.2, 9.0, -44.6], [0, 9.0, -50], 30, 0, 'lin']], { ap: 0.5 });
  });
  shot(46, 'we call them the hushers', (t) => {
    night([0, 0, -50], { dark: true, li: 0, key: [0, 3, -42], ki: 20, keyC: '#7fa8ff' });
    [[-4.5, -51], [0, -53], [4.5, -50.5]].forEach(([x, z], i) => hu(i, t, { pos: [x, 0, z], yaw: (i - 1) * -0.2, click: true, tilt: (i - 1) * 0.15 }));
    setGlow(0.7, [0, 9, -46], 60);
    cam(t, [[w(46) - 0.1, [0, 1.0, -38], [0, 9, -51], 48], [w(51), [0, 0.8, -39.5], [0, 10, -51], 48]], { ap: 0.2 });
  });
  // ===== BAKERY =====
  shot(51, 'pete bakery tray', (t) => {
    bkBase(); const td = w(61) + 0.1; const k = clamp((t - td) / 0.4);
    act(C.pete, t, { pos: bk(-1.5, 0, 1.2), yaw: 0.3, keys: [[0, { shL: [-1.2, 0, 0.2], elL: [-1.1, 0, 0], shR: [-1.2, 0, -0.2], elR: [-1.1, 0, 0] }], [td, 'recoil', 'snap', 0.2]], faces: [[0, 'happy'], [td, 'shock']], walk: { path: [[BK[0] - 5, 1.6], [BK[0] - 1.5, 1.2]], t0: w(51), t1: td - 0.2, noYaw: true } });
    if (t < td) { const gp = lerp3(C.pete.gripWorld('L'), C.pete.gripWorld('R'), 0.5); P_.tray.visible = true; P_.tray.position.set(gp[0], gp[1] + 0.1, gp[2] + 0.3); P_.tray.rotation.set(0, 0.3, 0); }
    else { const p0 = C.pete.gripWorld('R'); P_.tray.visible = true; P_.tray.position.set(p0[0] + 0.8 * k, lerp(p0[1], 0.1, k * k) + Math.abs(Math.sin(t * 18)) * 0.3 * (1 - S(td + 0.4, td + 1.2, t)) * (k >= 1 ? 1 : 0), p0[2] + 1.0 * k); P_.tray.rotation.set(k * 1.2 * (1 - S(td + 0.4, td + 1.0, t)), 0.3, Math.sin(t * 25) * 0.2 * (1 - S(td + 0.4, td + 1.2, t))); }
    hit(td + 0.4, { z: 0.14, sh: 0.9, ca: 1.0 });
    cam(t, [[w(51) - 0.1, bk(3.5, 5.0, 11), bk(-1.5, 3.4, 1), 46], [w(63), bk(2.8, 4.6, 9.5), bk(-1, 3.2, 1), 46]], { ap: 0.3 });
  });
  shot(63, 'clang husher at bakery window', (t) => {
    bkBase({ ki: 26 }); st.exposure = 0.85;
    act(C.pete, t, { pos: bk(-4.5, 0, 2.5), yaw: PI - 0.5, keys: [[0, 'recoil']], faces: [[0, 'terror']] });
    P_.tray.visible = true; P_.tray.position.set(...bk(0.2, 0.1, 2.5)); P_.tray.rotation.set(0, 0.3, 0);
    hu(0, t, { pos: bk(0.5, 0, -12.5), yaw: 0, s: 0.95, click: true, nod: 0.3 }); setGlow(0.9, bk(0.5, 8, -10.5), 60);
    hit(w(63), { z: 0.18, sh: 1.0, ca: 1.6 });
    cam(t, [[w(63) - 0.1, bk(1.5, 4.5, 8.5), bk(0.3, 6.5, -9), 50], [w(64), bk(1.2, 4.3, 7.0), bk(0.3, 6.8, -9), 50, 0, 'out']], { ap: 0.25 });
  });
  shot(64, 'bakery empty bread warm', (t) => {
    bkBase({ ki: 46 }); st.exposure = 1.0;
    P_.tray.visible = true; P_.tray.position.set(...bk(0.2, 0.1, 2.5)); P_.tray.rotation.set(0, 0.3, 0);
    for (let i = 0; i < 4; i++) FX.sparkBurst(bk(-5 + i * 3, 4.6, -2.5), t, w(70) + i * 0.4 + Math.floor((t - w(70)) / 1.6) * 1.6, 6, 1.2, 1.6, 40 + i, '#fff2e0');
    cam(t, [[w(64) - 0.1, bk(-6, 7, 9), bk(0, 3.5, -3), 48], [w(79), bk(4, 5, 6.5), bk(0, 3.6, -2.5), 44]], { ap: 0.3 });
  });
  // ===== MILLER HOUSE =====
  shot(79, 'millers baby sneezed house dark', (t) => {
    night([0, 0, 18], { li: 50, key: [0, 9, 14], ki: 25 }); const ts = w(85), td = w(90);
    P_.mwin.emissiveIntensity = 2.6 * (1 - S(td, td + 0.15, t)); if (t > td + 0.1) P_.mwin.color.set('#2a2f3e');
    hu(0, t, { pos: [lerp(-12, 5, S(ts + 0.4, td + 1.5, t)), 0, 19.5], yaw: PI / 2, walk: t * 2.4, click: true }); setGlow(0.55 + 0.4 * S(ts, ts + 0.2, t), [lerp(-12, 5, S(ts + 0.4, td + 1.5, t)), 9, 18], 45);
    hit(ts, { z: 0.06, sh: 0.3 }); hit(td, { z: 0.1, sh: 0.5, ds: 0.5 });
    cam(t, [[w(79) - 0.1, [3, 3.2, 6.5], [0, 5.2, 24], 50], [w(93), [2, 3.0, 8.0], [0, 5.4, 24], 50]], { ap: 0.15 });
  });
  // ===== HOLLOWBROOK CHANGED =====
  shot(93, 'so hollowbrook changed', (t) => {
    night([0, 0, -2], { li: 70, key: [0, 10, 4], ki: 40, keyC: '#cfe0ff' });
    [[-5, 1], [2, 2.5], [5.5, -1.5]].forEach(([x, z], i) => act(C.folk[i], t, { keys: [[0, SHH]], faces: [[0, 'worried']], walk: { path: [[x, z], [x + (i % 2 ? -3 : 3), z - 1]], t0: w(93), t1: w(96) + 0.5 } }));
    cam(t, [[w(93) - 0.1, [0, 9, 19], [0, 5.5, -6], 44], [w(96), [0, 7.5, 16], [0, 6.2, -6], 46]], { ap: 0.12 });
  });
  shot(96, 'socks over shoes', (t) => {
    night([0, 0, 0], { li: 70, key: [0, 6, 6], ki: 40, keyC: '#ffe0c0' });
    const t0 = w(96) - 0.3, t1 = w(102) + 0.3; const x = lerp(-6, 3, clamp((t - t0) / (t1 - t0)));
    act(C.folk[0], t, { keys: [[0, SHH]], faces: [[0, 'worried']], walk: { path: [[-6, 0], [3, 0]], t0, t1, ease: 'lin' } });
    act(C.folk[3], t, { keys: [[0, SHH]], faces: [[0, 'worried']], walk: { path: [[-9, -2.5], [0, -2.5]], t0, t1, ease: 'lin' } });
    cam(t, [[w(96) - 0.1, [x - 0.5, 1.4, 11], [x, 1.6, 0], 34], [w(102), [x - 0.5, 1.4, 11], [x, 1.6, 0], 34]], { ap: 0.3 });
  });
  shot(102, 'school bell flashlight', (t) => {
    clsBase(); const tf = w(107);
    act(C.teach, t, { pos: cl(-5.5, 0, -7), yaw: 0.5, keys: [[0, 'idle'], [w(104), { shR: [-1.5, 0, -0.3], elR: [-0.2, 0, 0] }, 'out', 0.25]], faces: [[0, 'deadpan']] });
    if (t > w(104)) { hold(P_.flash, C.teach, 'R', [0, 0, 0.2], [0, 0, 0]); const on = Math.sin((t - w(104)) * 18) > 0; WD.lamp(3, add(C.teach.gripWorld('R'), [1, 0, 1.5]), '#fff6d0', on ? 60 : 0, 12); }
    [[-1.5, -1], [2.2, -1.5], [5.6, -1], [-4.2, 1.2]].forEach(([x, z], i) => act(C.folk[i], t, { pos: cl(x, 0, z), yaw: PI + 0.4, keys: [[0, 'idle'], [w(105) + i * 0.08, 'cheer', 'back', 0.3]], faces: [[0, 'bored'], [w(105), 'joy']] }));
    cam(t, [[w(102) - 0.1, cl(3, 7.5, 12), cl(-2, 4.4, -4), 50], [w(108), cl(2.5, 7.2, 11), cl(-2, 4.4, -4), 50]], { ap: 0.15 });
  });
  shot(108, 'pizza sign language', (t) => {
    night([-39, 0, 9], { li: 60, key: [-39, 6, 3], ki: 40, keyC: '#ffe0c0' });
    const door = [-38, 0, 6.6];
    act(C.dad, t, { pos: [door[0], 0, 6.8], yaw: PI, keys: [[0, SIGNS[0]], [w(109), SIGNS[1], 'out', 0.15], [w(110), SIGNS[4], 'out', 0.15], [w(111), SIGNS[2], 'out', 0.15], [w(112), SIGNS[3], 'out', 0.15]], faces: [[0, 'happy']] });
    act(C.folk[1], t, { pos: [door[0] + 1.4, 0, 3.2], yaw: -0.2, keys: [[0, { shL: [-1.2, 0, 0.2], elL: [-1.0, 0, 0] }], [w(110), { shL: [-1.2, 0, 0.2], elL: [-1.0, 0, 0], shR: [-1.6, 0, -0.3], elR: [-0.6, 0, 0] }, 'out', 0.2]], faces: [[0, 'confused'], [w(112), 'happy']] }); hold(P_.pizza, C.folk[1], 'L', [0, 0.1, 0.3], [0, 0, 0]);
    cam(t, [[w(108) - 0.1, [-36.5, 7, -8.5], [-38, 4.4, 5.5], 40], [w(114), [-36.6, 6.8, -7.5], [-38, 4.4, 5.5], 40]], { ap: 0.3 });
  });
  shot(114, 'mayor tapes his own mouth', (t) => {
    hallBase(); const tt = w(124);
    act(C.mayor, t, { pos: H, yaw: 0, keys: [[0, 'podium'], [w(117), 'present', 'io', 0.3], [tt - 0.4, { shR: [-2.2, 0, -0.4], elR: [-1.4, 0, 0] }, 'out', 0.3], [tt + 0.3, 'thumb', 'back', 0.3]], faces: [[0, 'proud'], [tt + 0.2, 'smug']], talk: [[w(114), tt - 0.4, 1.2]] });
    TAPE.visible = t > tt; TAPE.scale.setScalar(t > tt ? back(clamp((t - tt) / 0.2)) : 0.01);
    hit(tt, { z: 0.1, sh: 0.4, ca: 0.6 });
    const hb = C.mayor.headWorld();
    cam(t, [[w(114) - 0.1, add(hb, [1.8, 0.2, 9.5]), add(hb, [0, -1.2, 0]), 42], [w(128), add(hb, [1.0, 0.1, 6.5]), add(hb, [0, -0.8, 0]), 42]], { ap: 0.5 });
  });
  shot(128, 'best winter ever', (t) => {
    strBase({ dark: false, ki: 40 });
    act(C.benny, t, { pos: STR, yaw: 0.05, keys: [[0, 'idle'], [w(128) + 0.1, 'thumb', 'back', 0.3]], faces: [[0, 'smug']], talk: [[w(128), e(130), 0.5]] });
    const hb = C.benny.headWorld();
    cam(t, [[w(128) - 0.1, add(hb, [0.3, -0.6, 5.5]), add(hb, [0, -0.6, 0]), 42], [w(131), add(hb, [0.2, -0.6, 4.6]), add(hb, [0, -0.6, 0]), 42]], { ap: 0.4 });
  });
  // ===== DAD'S RULE =====
  shot(131, 'my dad has one rule', (t) => {
    livBase();
    act(C.dad, t, { pos: lv(-1.4, 0, 0.4), yaw: 0.9, keys: [[0, 'idle'], [w(134), 'pointUp', 'io', 0.3]], faces: [[0, 'neutral']] });
    act(C.benny, t, { pos: lv(1.8, 0, 1.2), yaw: -1.1, keys: [[0, 'idle']], faces: [[0, 'neutral']] });
    cam(t, [[w(131) - 0.1, lv(0.2, 4.4, 10), lv(0.2, 3.6, 0.6), 50], [w(137), lv(0.2, 4.2, 9), lv(0.2, 3.6, 0.6), 50]], { ap: 0.3 });
  });
  shot(137, 'dad dont run freeze', (t) => {
    livBase();
    act(C.dad, t, { pos: lv(-1.4, 0, 0.4), yaw: 0.9, keys: [[0, 'pointUp'], [w(141), 'stop', 'io', 0.3], [w(145), { shL: [-0.6, 0, 0.2], shR: [-0.6, 0, -0.2] }, 'io', 0.3]], faces: [[0, 'worried'], [w(146), 'deadpan']], talk: [[w(137), e(147), 1]] });
    const hb = C.dad.headWorld();
    cam(t, [[w(137) - 0.1, add(hb, [3.2, -0.2, 2.8]), add(hb, [0, -0.4, 0]), 38], [w(148), add(hb, [2.6, -0.2, 2.2]), add(hb, [0, -0.4, 0]), 38]], { ap: 0.6 });
  });
  shot(148, 'they only hear', (t) => {
    night([0, 0, -50], { dark: true, li: 0, key: [3, 14, -44], ki: 6, keyC: '#cfe0ff' }); st.exposure = 0.7;
    hu(0, t, { pos: [0, 0, -50], yaw: 0, click: true, tilt: 0.45 * S(w(150), w(152), t) }); setGlow(0.35, [0, 9.5, -47], 40);
    cam(t, [[w(148) - 0.1, [-2.2, 12.6, -44], [0, 12.6, -50], 30], [w(155), [-1.8, 12.4, -44.8], [0, 12.6, -50], 30]], { ap: 0.5 });
  });
  shot(155, 'safe three years until last night', (t) => {
    night([LV[0], 0, -14], { li: 0, key: [LV[0] + 9, 8, -12], ki: 30, keyC: '#ffcf8a' });
    act(C.benny, t, { pos: lv(9, 0, -6.5), yaw: PI, keys: [[0, 'idle']], faces: [[0, 'neutral']] });
    cam(t, [[w(155) - 0.1, lv(9, 6, -32), lv(9, 7, -10), 44], [w(166), lv(9, 7, -24), lv(9, 7.4, -10), 40]], { ap: 0.2 });
  });
  // ===== BLACKOUT =====
  shot(166, 'power went out', (t) => {
    const to = w(169) + 0.05; if (t < to) livBase(); else darkLiv();
    act(C.dad, t, { pos: lv(0.8, 1.45, -7.0), yaw: 0, keys: [[0, SIT]], faces: [[0, 'happy'], [to, 'scared']] });
    act(C.mom, t, { pos: lv(-1.6, 1.45, -7.0), yaw: 0, keys: [[0, SIT]], faces: [[0, 'happy'], [to, 'scared']] });
    act(C.mia, t, { pos: lv(2.9, 1.45, -6.8), yaw: -0.2, keys: [[0, SIT]], faces: [[0, 'happy'], [to, 'scared']] });
    act(C.benny, t, { pos: lv(-3.9, 1.45, -7.0), yaw: 0.15, keys: [[0, SIT]], faces: [[0, 'happy'], [to, 'scared']] });
    hit(to, { z: 0.06, sh: 0.3, ds: 0.6, ca: 0.5 });
    cam(t, [[w(166) - 0.1, lv(0, 6.0, 8.5), lv(0, 4.4, -7), 50], [w(170), lv(0, 5.8, 7.5), lv(0, 4.4, -7), 50]], { ap: 0.25 });
  });
  shot(170, 'whole street went black', (t) => {
    night([-20, 0, 0], { dark: true, li: 40, key: [-20, 20, 0], ki: 10 }); const tb = w(173);
    POWER = 1 - S(tb - 0.05, tb + 0.1, t); if (t > tb) { WD.pl[0].intensity = 0; WD.pl[1].intensity = 0; }
    cam(t, [[w(170) - 0.1, [-6, 14, 8], [-34, 4, -4], 46], [w(175), [-7, 13, 7], [-34, 4, -4], 46]], { ap: 0.1 });
  });
  shot(175, 'heard click click click', (t) => {
    darkLiv(); POWER = 0;
    act(C.dad, t, { pos: lv(0.8, 1.45, -7.0), yaw: 0.25, keys: [[0, SIT]], faces: [[0, 'scared']], look: [0.6, 0.1] });
    act(C.mom, t, { pos: lv(-1.6, 1.45, -7.0), yaw: 0.1, keys: [[0, SIT]], faces: [[0, 'scared']], look: [0.6, 0.1] });
    act(C.mia, t, { pos: lv(2.6, 1.45, -6.6), yaw: -0.5, keys: [[0, SIT]], faces: [[0, 'scared']], look: [0.6, 0.1] });
    act(C.benny, t, { pos: lv(-3.9, 1.45, -7.0), yaw: 0.15, keys: [[0, SIT]], faces: [[0, 'scared']], look: [0.6, 0.1] });
    for (const i of [179, 180, 181]) kick(t, w(i), 0.25, 0.2);
    cam(t, [[w(175) - 0.1, lv(-0.5, 5.6, 6.5), lv(0, 4.4, -7), 46], [w(182), lv(-0.2, 5.4, 5.2), lv(0.3, 4.4, -7), 46]], { ap: 0.45 });
  });
  const WINP = lv(9, 0, -13.2);
  shot(182, 'fingers tapping window', (t) => {
    darkLiv(); POWER = 0;
    hu(0, t, { pos: WINP, yaw: 0, s: 0.85, reach: [[-1.35, -0.55], [-1.2, -0.6]], click: true, nod: 0.35 }); setGlow(0.45, [WINP[0], 8, WINP[2] + 1.2], 40);
    cam(t, [[w(182) - 0.1, lv(7.5, 7.6, -2.5), lv(9, 8.2, -10), 40], [w(189), lv(8, 7.8, -4.5), lv(9, 8.4, -10), 40, 0, 'lin']], { ap: 0.5 });
  });
  shot(189, 'mom covered mouth dad breath', (t) => {
    darkLiv(); POWER = 0;
    act(C.mom, t, { pos: lv(-1.6, 1.45, -7.0), yaw: 0.2, keys: [[0, SIT], [w(190), { from: 'sit', ...COVER }, 'io', 0.3]], faces: [[0, 'terror']] });
    act(C.dad, t, { pos: lv(0.8, 1.45, -7.0), yaw: -0.1, keys: [[0, SIT]], faces: [[0, 'frozen']], freeze: w(193), freezeFace: true, noBlink: true });
    cam(t, [[w(189) - 0.1, lv(-0.4, 5.6, 2.0), lv(-0.4, 4.6, -7), 44], [w(197), lv(-0.4, 5.4, 1.0), lv(-0.4, 4.6, -7), 44]], { ap: 0.5 });
  });
  shot(197, 'mia hiccups when scared', (t) => {
    darkLiv(); POWER = 0; WD.lamp(2, lv(4, 5, -4), '#4fd8ff', 8, 8);
    act(C.mia, t, { pos: lv(2.6, 1.45, -6.6), yaw: -0.3, keys: [[0, SIT], [w(200), { from: 'sit', ...CHEEKS }, 'io', 0.35]], faces: [[0, 'terror']], look: [0.5, 0.1], extra: (tt, p) => { const d = tt - tHic; return d > 0 && d < 0.35 ? { ...p, hy: (p.hy || 0) + 0.7 * Math.sin(d / 0.35 * PI) } : p; } });
    if (t > tHic) { hu(0, t, { pos: WINP, yaw: -0.5, s: 0.85, reach: [[-1.35, -0.55], [-1.2, -0.6]], click: true, turn: -0.5 }); setGlow(1, [WINP[0], 8, WINP[2] + 1.2], 80); st.tint = '#a8e8ff'; }
    hit(tHic, { z: 0.22, sh: 1.2, ds: 0.2, ca: 2.0 });
    const hb = C.mia.headWorld();
    cam(t, [[w(197) - 0.1, add(hb, [-1.6, 0.2, 5.4]), add(hb, [0, -0.4, 0]), 36], [tHic, add(hb, [-1.3, 0.1, 4.4]), add(hb, [0, -0.3, 0]), 36, 0, 'lin']], { ap: 0.6, hand: 0.03 });
  });
  shot(208, 'glass burst mia gone', (t) => {
    darkLiv(); POWER = 0; const tb = w(208) + 0.1, tg = w(213) + 0.05;
    FX.shatter(lv(9, 8, -9.6), t, tb, 16, 1.4, 3, 1.0); FX.poof(lv(9, 8, -8.5), t, tb, 1.4, 2, 0.8);
    if (t < tg) act(C.mia, t, { pos: lv(2.6, 1.45, -6.6), yaw: -0.3, keys: [[0, { from: 'sit', ...CHEEKS }]], faces: [[0, 'terror']] });
    FX.poof(lv(2.6, 3.5, -6.6), t, tg, 1.2, 5, 0.8); FX.sparkBurst(lv(2.6, 3.5, -6.6), t, tg, 30, 3, 0.8, 6, '#7fe3ff');
    act(C.benny, t, { pos: lv(-3.9, 1.45, -7.0), yaw: 0.3, keys: [[0, SIT], [tg + 0.1, 'recoil', 'snap', 0.25]], faces: [[0, 'terror'], [tg, 'shock']] });
    hit(tb, { z: 0.18, sh: 1.0, ca: 1.6 }); hit(tg, { z: 0.15, sh: 0.8, ds: 0.4 });
    st.desat = 0.4 * S(tg + 0.3, w(217), t);
    cam(t, [[w(208) - 0.1, lv(-1, 7, 8.5), lv(2, 4, -7), 50], [w(217), lv(-1, 8, 9.5), lv(2, 3.4, -7), 50, 0, 'out']], { ap: 0.2 });
  });
  // ===== OUTSIDE =====
  shot(217, 'ran outside in socks', (t) => {
    night([-30, 0, 0], { dark: true, li: 0, key: [-30, 14, 4], ki: 14, keyC: '#9fb8ff' }); POWER = 0;
    act(C.benny, t, { keys: [[0, 'idle']], faces: [[0, 'scared']], walk: { path: [[-44, 0], [-20, 0]], t0: w(217) - 0.1, t1: w(229) + 0.2, run: true, ease: 'lin' } });
    const bp = C.benny.headWorld();
    cam(t, [[w(217) - 0.1, add(bp, [9, -2.5, 6]), add(bp, [0, -1.5, 0]), 44], [w(229), add(bp, [9, -2.5, 6]), add(bp, [0, -1.5, 0]), 44]], { ap: 0.2 });
  });
  shot(229, 'hundreds of hushers city hall', (t) => {
    squareDark(); POWER = 0; squareHushers(t);
    hu(0, t, { pos: [H[0], 0, -20], yaw: PI, click: true }); setGlow(0.7, [H[0], 10, -22], 70);
    cam(t, [[w(229) - 0.1, [H[0] - 6, 22, 6], [H[0], 3, -30], 46], [w(244), [H[0] - 3, 16, 2], [H[0], 4, -30], 46]], { ap: 0.1 });
  });
  shot(244, 'tiny hiccup inside city hall', (t) => {
    squareDark(); POWER = 0; WD.lamp(2, [H[0], 4, -32], '#7fe3ff', 30, 10);
    squareHushers(t);
    const th = w(250);
    cam(t, [[w(244) - 0.1, [H[0] - 7, 4, -16], [H[0], 5, -34], 42], [w(252), [H[0] - 6, 4.2, -18.5], [H[0], 5.2, -34], 42]], { ap: 0.3 });
    if (t > th && t < th + 0.6) kick(t, th, 0.2, 0.3);
  });
  shot(252, 'sneak trash can', (t) => {
    squareDark(); POWER = 0; squareHushers(t); const tk = w(261);
    act(C.benny, t, { keys: [[0, { from: 'crouch' }]], faces: [[0, 'scared']], walk: { path: [[26, -6], [30, -11.3]], t0: w(252), t1: tk, ease: 'lin', amp: 0.5 } });
    if (t > tk) { const k = clamp((t - tk) / 0.35); P_.can.rotation.set(0, 0, -k * PI / 2); P_.can.position.set(31 + k * 1.0, 0.4 * k, -12); }
    cam(t, [[w(252) - 0.1, [23, 3.2, -1], [29, 2, -11], 44], [w(263), [24, 3.0, -3], [30, 2, -11.5], 44]], { ap: 0.3 });
  });
  shot(263, 'bang', (t) => {
    squareDark(); POWER = 0; squareHushers(t, { flinch: true });
    P_.can.rotation.set(0, 0, -PI / 2); P_.can.position.set(32, 0.85, -12);
    act(C.benny, t, { pos: [30, 0, -11.3], yaw: PI - 0.4, keys: [[0, { from: 'crouch' }]], faces: [[0, 'terror']] });
    hit(w(263), { z: 0.22, sh: 1.3, ca: 2.0 });
    cam(t, [[w(263) - 0.1, [37, 3.2, 0.5], [30.8, 1.6, -11.6], 40], [w(264), [37.2, 3.2, 0.8], [30.8, 1.6, -11.6], 40]], { ap: 0.4 });
  });
  shot(264, 'husher spun screamed cracked', (t) => {
    squareDark(); POWER = 0; const ts = w(268), tc = w(271);
    const p = [30, 0, -19]; hu(0, t, { pos: p, yaw: lerp(PI, 0.1, S(w(264), w(266), t)), click: true, nod: t > ts ? -0.3 + 0.15 * Math.sin(t * 30) : 0, tilt: t > ts ? 0.2 * Math.sin(t * 17) : 0, reach: t > ts ? [[-2.4, -0.3], [-2.4, -0.3]] : [[0, 0], [0, 0]] });
    const fl = t > tc ? (Math.sin(t * 40) > 0 ? 1 : 0.3) : 0.8; setGlow(fl, [30, 10, -16], 70);
    for (let k = 0; k < 3; k++) FX.shatter([30, 9 - k * 0.8, -18.4], t, tc + k * 0.4, 10, 0.7, 20 + k, 0.5);
    hit(ts, { z: 0.16, sh: 1.0, ca: 1.6 }); kick(t, tc, 0.6, 0.6);
    cam(t, [[w(264) - 0.1, [32, 6, -7.5], [30, 9, -19], 44], [w(278), [31.4, 7.5, -10.5], [30, 9.5, -19], 40]], { ap: 0.3 });
  });
  shot(278, 'noise was hurting it', (t) => {
    squareDark(); POWER = 0; WD.lamp(2, [30, 6, -15], '#4fd8ff', 30, 12);
    act(C.benny, t, { pos: [30, 0, -11.3], yaw: PI - 0.2, keys: [[0, 'idle'], [w(284), 'chin', 'io', 0.3]], faces: [[0, 'shock'], [w(284), 'think']] });
    const hb = C.benny.headWorld();
    cam(t, [[w(278) - 0.1, add(hb, [-1.4, 0.2, -4.2]), hb, 38], [w(288), add(hb, [-1.0, 0.1, -3.4]), hb, 38]], { ap: 0.6 });
  });
  shot(288, 'scared of sound kept us quiet', (t) => {
    hallBase({ dark: true, li: 0, ki: 25 }); POWER = 0;
    act(C.mayor, t, { pos: H, yaw: 0, keys: [[0, 'podium']], faces: [[0, 'worried']] });
    hu(1, t, { pos: [H[0] + 3, 0, H[2] - 2.5], yaw: -0.6, reach: [[-1.0, -0.5], [0, 0]], click: true, nod: 0.3 }); setGlow(0.6, [H[0] + 2, 9, H[2]], 45);
    st.desat = 0.5; st.tint = '#cfe0ff';
    const hb = C.mayor.headWorld();
    cam(t, [[w(288) - 0.1, add(hb, [3, 1, 10]), add(hb, [1, 1, 0]), 46], [w(302), add(hb, [2, 0.6, 8]), add(hb, [1, 1, 0]), 46]], { ap: 0.3 });
  });
  shot(302, 'one thing nobody did', (t) => {
    squareDark(); POWER = 0; squareHushers(t);
    act(C.benny, t, { pos: [30, 0, -11.3], yaw: PI - 0.1, keys: [[0, 'idle'], [w(310), { waist: [-0.2, 0, 0], neck: [-0.15, 0, 0], shL: [0.3, 0, 0.5], shR: [0.3, 0, -0.5] }, 'io', 0.6]], faces: [[0, 'worried'], [w(310), 'angry']] });
    const hb = C.benny.headWorld();
    cam(t, [[w(302) - 0.1, add(hb, [1, -3, -6]), add(hb, [0, -0.5, 0]), 46], [w(316), add(hb, [0.6, -3.4, -4.4]), add(hb, [0, -0.2, 0]), 46, 0, 'in']], { ap: 0.4 });
  });
  shot(316, 'i screamed', (t) => {
    squareDark(); POWER = 0; squareHushers(t, { flinch: true });
    act(C.benny, t, { pos: [30, 0, -11.3], yaw: PI - 0.1, keys: [[0, 'shout']], faces: [[0, 'panic']] });
    for (let k = 0; k < 4; k++) FX.sparkBurst(C.benny.headWorld([0, -0.3, 0.8]), t, w(316) + k * 0.25, 24, 4 + k, 0.7, 50 + k, '#ffffff');
    hit(w(316) + 0.1, { z: 0.25, sh: 1.6, ca: 2.2 });
    const hb = C.benny.headWorld();
    cam(t, [[w(316) - 0.1, add(hb, [0.4, -0.3, -3.2]), hb, 40], [w(318), add(hb, [0.3, -0.3, -2.4]), hb, 44, 0, 'out']], { ap: 0.5 });
  });
  // ===== THE TOWN FIGHTS BACK =====
  shot(318, 'lights on henderson pots', (t) => {
    const tl = w(318) + 0.1; POWER = S(tl, tl + 0.25, t);
    hallBase({ li: 70, ki: 40 }); if (t < tl) { WD.pl[0].intensity = 0; WD.pl[1].intensity = 0; }
    squareHushers(t, { flinch: true });
    const ph = t * 8;
    act(C.hen, t, { pos: [14, 0, -12], yaw: 0.6, keys: [[0, 'cheer']], faces: [[0, 'angry']], extra: (tt, p) => ({ ...p, shR: [-2.6 + Math.abs(Math.sin(ph)) * 1.2, 0, -0.2] }) }); if (t > w(322)) hold(P_.shovel, C.hen, 'R', [0, -0.2, 0], [1.2, 0, 0]);
    [[9, -9], [12, -6]].forEach(([x, z], i) => act(C.folk[4 + i], t, { pos: [x, 0, z], yaw: 0.5, keys: [[0, 'cheer']], faces: [[0, 'joy']], extra: (tt, p) => ({ ...p, shL: [-2.4 + Math.abs(Math.sin(ph + i)) * 0.8, 0, 0.3], shR: [-2.4 + Math.abs(Math.sin(ph + i + 1.5)) * 0.8, 0, -0.3] }) }));
    if (t > w(326)) { hold(P_.pot, C.folk[4], 'L', [0, 0, 0.3]); hold(P_.pot2, C.folk[5], 'L', [0, 0, 0.3]); }
    for (let k = 0; k < 6; k++) FX.sparkBurst([12, 6, -9], t, w(322) + k * 0.33, 10, 2, 0.4, 60 + k, '#ffd23f');
    cam(t, [[w(318) - 0.1, [4, 5, 2], [16, 4, -12], 48], [w(331), [5, 5.4, 0], [17, 4.4, -12], 48]], { ap: 0.2 });
  });
  shot(331, 'mayor rips tape grabs mic', (t) => {
    hallBase({ li: 70, ki: 60 }); const tr = w(334);
    act(C.mayor, t, { pos: H, yaw: 0, keys: [[0, 'podium'], [tr - 0.3, { shR: [-2.2, 0, -0.4], elR: [-1.4, 0, 0] }, 'out', 0.2], [tr + 0.2, { shR: [-1.0, 0, -1.4], elR: [-0.3, 0, 0] }, 'snap', 0.2], [w(339), { shR: [-1.5, 0, -0.2], elR: [-1.2, 0, 0] }, 'io', 0.3]], faces: [[0, 'angry'], [tr + 0.2, 'shout']] });
    TAPE.visible = t < tr + 0.1; if (t > w(339)) hold(P_.mic, C.mayor, 'R', [0, 0.2, 0.1], [0, 0, 0]);
    hit(tr + 0.1, { z: 0.12, sh: 0.6, ca: 1.0 });
    const hb = C.mayor.headWorld();
    cam(t, [[w(331) - 0.1, add(hb, [1.4, 0.0, 6.0]), add(hb, [0, -0.5, 0]), 42], [w(342), add(hb, [1.0, 0.0, 4.6]), add(hb, [0, -0.4, 0]), 42]], { ap: 0.5 });
  });
  shot(342, 'mayor speech', (t) => {
    hallBase({ li: 80, ki: 70 }); TAPE.visible = false;
    act(C.mayor, t, { pos: H, yaw: 0, keys: [[0, { shR: [-1.5, 0, -0.2], elR: [-1.2, 0, 0] }], [w(346), { shR: [-1.5, 0, -0.2], elR: [-1.2, 0, 0], shL: [-2.6, 0, 0.6], elL: [-0.2, 0, 0] }, 'back', 0.3]], faces: [[0, 'shout']], talk: [[w(342), e(354), 1.4]] });
    hold(P_.mic, C.mayor, 'R', [0, 0.2, 0.1], [0, 0, 0]);
    squareHushers(t, { flinch: true });
    [19, 23, 33, 37].forEach((x, i) => FX.shatter([x, 5, -33.7], t, w(347) + i * 0.08, 12, 0.8, i * 7, 0.8));
    hit(w(342) + 0.1, { z: 0.15, sh: 0.9, ca: 1.2 }); hit(w(347), { z: 0.18, sh: 1.1, ca: 1.6 });
    cam(t, [[w(342) - 0.1, [H[0] + 1.5, 5.6, H[2] + 5.5], [H[0], 5.4, H[2]], 50], [w(355), [H[0] + 1, 5.6, H[2] + 4.5], [H[0], 5.5, H[2]], 52]], { ap: 0.3 });
  });
  shot(355, 'hushers shatter into snow', (t) => {
    hallBase({ li: 80, ki: 60 }); const tsh = w(357);
    squareHushers(t, { flinch: true, shatter: tsh });
    for (let i = 1; i < 12; i++) { const p = SQ[i]; FX.poof([p[0], 7, p[2]], t, tsh + i * 0.06 + 0.05, 0.7, i, 0.6); FX.shatter([p[0], 9, p[2]], t, tsh + i * 0.06 + 0.05, 8, 1.6, i * 3, 1.0); }
    if (t < tsh + 0.4) setGlow(1, [H[0], 10, -26], 80);
    hit(tsh, { z: 0.2, sh: 1.3, ca: 1.8, ds: 0 });
    cam(t, [[w(355) - 0.1, [H[0] - 4, 14, 2], [H[0], 5, -30], 48], [w(362), [H[0] - 2, 11, -2], [H[0], 5, -30], 48]], { ap: 0.1 });
  });
  shot(362, 'mia runs out everyone back', (t) => {
    hallBase({ li: 80, ki: 60 });
    act(C.mia, t, { keys: [[0, 'cheer']], faces: [[0, 'joy']], walk: { path: [[H[0], -33], [H[0] - 1, -20]], t0: w(362), t1: w(366), run: true } });
    act(C.benny, t, { pos: [H[0] - 1.2, 0, -17.5], yaw: PI, keys: [[0, 'idle'], [w(366), 'cheer', 'back', 0.3]], faces: [[0, 'hopeful'], [w(366), 'joy']] });
    act(C.pete, t, { keys: [[0, 'cheer']], faces: [[0, 'joy']], walk: { path: [[H[0] + 3, -34], [H[0] + 5, -22]], t0: w(374), t1: w(377), run: true } });
    [[H[0] - 4, -34, H[0] - 7, -23], [H[0] - 2, -34, H[0] - 4, -24]].forEach(([a, b, c, d], i) => act(C.folk[i + 2], t, { keys: [[0, 'cheer']], faces: [[0, 'joy']], walk: { path: [[a, b], [c, d]], t0: w(377) + i * 0.2, t1: w(380) + i * 0.2, run: true } }));
    act(C.folk[5], t, { keys: [[0, 'cheer']], faces: [[0, 'joy']], walk: { path: [[H[0] - 3, -34], [H[0] - 5.5, -22.5]], t0: w(380), t1: w(382) + 0.4, run: true } });
    cam(t, [[w(362) - 0.1, [H[0] + 4, 4.5, -8], [H[0], 3.5, -26], 46], [w(382), [H[0] + 3, 5.0, -10], [H[0], 3.8, -26], 50]], { ap: 0.2 });
  });
  shot(382, 'never quiet again', (t) => {
    night([0, 0, -2], { li: 80, key: [0, 10, 4], ki: 50, keyC: '#ffe0c0' });
    [[-6, 0.5], [-2.5, 2], [1, 0.2], [4.5, 1.8], [-4, -2], [3, -2.5]].forEach(([x, z], i) => act(i < 4 ? C.folk[i] : [C.benny, C.mia][i - 4], t, { pos: [x, 0, z], yaw: (hash(i) - 0.5) * 0.6, keys: [[0, 'cheer']], faces: [[0, 'joy']], extra: (tt, p) => ({ ...p, hy: (p.hy || 0) + 0.5 * Math.abs(Math.sin(tt * 6 + i)) }) }));
    for (let k = 0; k < 6; k++) FX.sparkBurst([(hash(k) - 0.5) * 16, 9 + hash(k + 3) * 3, -3], t, w(382) + k * 0.35, 24, 3.5, 0.9, 70 + k, ['#ffd23f', '#7fe3ff', '#ff7eb6', '#9cff6a'][k % 4]);
    cam(t, [[w(382) - 0.1, [0, 4.4, 16], [0, 5, -4], 46], [w(387), [0, 4.0, 13], [0, 5.2, -4], 46]], { ap: 0.15 });
  });
  shot(387, 'mia climbed into bed', (t) => {
    darkLiv(); st.tint = '#b8c8ff';
    act(C.benny, t, { pos: lv(-0.8, 1.45, -7.0), yaw: 0.2, keys: [[0, SIT]], faces: [[0, 'sleep'], [w(391), 'neutral']] });
    act(C.mia, t, { pos: lv(1.2, 1.45, -6.8), yaw: -0.6, keys: [[0, SIT]], faces: [[0, 'whisper']], walk: { path: [[LV[0] + 4, -2], [LV[0] + 1.2, -6.8]], t0: w(387), t1: w(391), y: 0 }, post: () => {} });
    cam(t, [[w(387) - 0.1, lv(0.2, 5, 4), lv(0.2, 3.8, -7), 46], [w(397), lv(0.2, 4.8, 2.5), lv(0.2, 3.8, -7), 46]], { ap: 0.4 });
  });
  shot(397, 'mia whisper followed me home', (t) => {
    darkLiv(); WD.lamp(2, lv(-3, 3.5, 3), '#7fe3ff', 30, 10); st.exposure = 0.75;
    act(C.mia, t, { pos: lv(1.2, 1.45, -6.8), yaw: -0.6, keys: [[0, SIT]], faces: [[0, 'whisper'], [w(401), 'creepy']], talk: [[w(397), e(403), 0.6]], look: [0.3, 0] });
    const hb = C.mia.headWorld(); st.vign = 0.65;
    cam(t, [[w(397) - 0.1, add(hb, [-1.8, 0.1, 2.6]), hb, 34], [w(404), add(hb, [-1.3, 0.0, 1.8]), hb, 34, 0, 'lin']], { ap: 0.8, hand: 0.03 });
  });
  shot(404, 'end window blue glow', (t) => {
    darkLiv();
    hu(0, t, { pos: lv(9, 0, -17), yaw: 0, s: 0.85, click: true, nod: 0.3 }); setGlow(0.9 + 0.1 * Math.sin(t * 5), lv(9, 9, -15), 70);
    cam(t, [[w(404) - 0.1, lv(8, 7.4, -1), lv(9, 8.6, -12), 46], [T.duration, lv(8.5, 7.6, -4), lv(9, 8.8, -12), 46]], { ap: 0.3 });
    st.fade = S(T.duration - 0.15, T.duration, t);
  });
}

export function frameState(f) {
  const t = f / 30; st = { time: t }; hits = []; shake = 0; FX.resetFx(); hideAll();
  let k = 0; while (k < SH.length - 1 && t >= start(k + 1)) k++;
  SH[k].fn(t);
  WD.townPower(POWER);
  CRACK.emissiveIntensity = 0.6 + GLOW * 3.2 * (0.92 + 0.08 * Math.sin(t * 23));
  const indoor = /bakery|pete|clang|school|rule|dad|power|click|fingers|mom|mia hiccups|glass|bed|whisper|end window/.test(SH[k].name);
  WD.updateSnow(t, !indoor); WD.ground.visible = !indoor || /bakery|pete|clang/.test(SH[k].name);
  st.shot = k; st.bloom = st.bloom ?? 0.7; st.grain = st.grain ?? 0.04; st.name = SH[k].name;
  return st;
}

// ---------- captions: single word at a time, like the niche references (engine upgrade 7 Dec) ----------
export function captionChunk(t) {
  if (t > tHic - 0.05 && t < wS(208) - 0.05) return null;
  let c = -1; for (let i = 0; i < NW; i++) { const s = wS(i) - 0.04, e2 = i + 1 < NW ? Math.min(wS(i + 1) - 0.04, wE(i) + 0.5) : wE(i) + 0.5; if (t >= s && t < e2) c = i; }
  if (c < 0) return null;
  const wd = T.words[c]; const txt = wd.w.replace(/["“”]/g, '').replace(/[.,:;!?]+$/, '').replace(/\.\.\.$/, '').toUpperCase();
  const col = { am_michael: '#7FE3FF', am_fenrir: '#C9A0FF', af_sky: '#FF9AD5' }[wd.v] || '#FFE53E';
  const big = /^(CLANG|BANG|SCREAMED|HUSHERS|FREEZE|GONE)$/.test(txt);
  return { words: [txt], act: 0, k: t - wd.s, k0: t - wd.s + 0.05, big, color: big ? '#FF3B3B' : col, y: 0.7 };
}
function label(ctx, txt, x, y, size, fill, rot = 0, s = 1) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.font = `${size}px Lucky`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round'; ctx.lineWidth = size * 0.22; ctx.strokeStyle = '#0b0710'; ctx.strokeText(txt, 0, 0); ctx.fillStyle = fill; ctx.fillText(txt, 0, 0); ctx.restore(); }
export function overlayFx(t) {
  const out = []; const w = wS;
  if (t < 1.3) out.push((ctx, W, H) => { const k = 1 - S(1.05, 1.3, t); ctx.save(); ctx.globalAlpha = k; label(ctx, "DON'T MAKE", W / 2, H * 0.11, 130, '#FFFFFF', -0.04); label(ctx, 'A SOUND', W / 2, H * 0.195, 210, '#FF3B3B', -0.04, 1 + 0.04 * Math.sin(t * 9)); ctx.restore(); });
  if (t >= w(48) && t < w(51)) { const k = t - w(48); out.push((ctx, W, H) => label(ctx, 'THE HUSHERS', W / 2, H * 0.15, 130, '#7FE3FF', -0.03, back(clamp(k / 0.3)))); }
  const hic = (ts, size, col) => { if (t >= ts && t < ts + 0.9) { const k = t - ts; out.push((ctx, W, H) => label(ctx, 'HIC!', W * 0.5, H * 0.3, size, col, -0.1, back(clamp(k / 0.15)))); } };
  hic(tHic, 300, '#FF3B3B'); hic(w(250), 140, '#7FE3FF');
  return out;
}
