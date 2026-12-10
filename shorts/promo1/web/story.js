// KUBRIX — GAME PROMO "EVERYONE PLAYS CONQUER THE MULTIVERSE… EXCEPT ME" (10 Dec 2026). User order 9 Dec: promote the user's own
// Roblox game "Conquer the Multiverse" by OMGB044. Only the name, the creator and the worlds/portals idea are shown (game_promo.md).
// Architecture (refs_7dec): rule hook -> examples (Henderson, mayor, Tyler, Mia) -> "Hollowbrook changed" montage -> setup (I don't do
// portals; Henderson: every world needs someone brave) -> last night: midnight knock, the whole town in the snow, faces glowing blue ->
// Mia: "We saved you a spot" -> the portal opens -> the town plays together till sunrise -> CTA -> twist ("One more world").
import { THREE, scene, camera, PI, clamp, lerp, ss, S, ramp, easeOut, easeIn, back, spring, noise, hash, lerp3, part, P, plastic, glow, group, mesh, canvasTex } from './core.js';
import * as WD from './world.js';
import { Rig } from './rig.js';
import { act, setEnv, env, blinkAt } from './anim.js';
import * as FX from './fx.js';

let T, wS, wE, NW; const SH = []; let C = {}; let st = {};
const Q = new URLSearchParams(location.search);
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

const BEN = { skin: '#F2C9A0', shirt: '#3FA7D6', pants: '#2F3B57', shoes: '#E0453A', soles: '#ffffff', hair: 'messy', hairColor: '#6B3A22', streak: '#2EE6C9', stripe: '#ffffff', badge: '#FFD23F', scarf: '#E0453A', freckles: true, blush: 0.45, scale: 0.92, seed: 1 };
const MIA = { skin: '#F2C9A0', shirt: '#ff7eb6', pants: '#7a4fa0', shoes: '#ffffff', hair: 'bun', hairColor: '#6B3A22', freckles: true, blush: 0.7, scale: 0.7, seed: 7 };
const HENO = { skin: '#E8B796', shirt: '#2f7a46', sweater: '#c42b2b', pants: '#5a4632', shoes: '#3a2a20', hair: 'bald', hairColor: '#9a9aa0', mustache: '#9a9aa0', longSleeves: true, scale: 1.05, seed: 2, browCol: '#8a8a90' };
const MAYO = { skin: '#F0C8A8', shirt: '#ffffff', jacket: '#2a2350', tie: '#c42b2b', pants: '#2a2350', shoes: '#111', hair: 'toupee', hairColor: '#e0b040', sideColor: '#c9c9cf', sash: '#d4a017', longSleeves: true, cuffs: '#2a2350', scale: 1.12, seed: 3, mustache: '#c9c9cf' };
const DADO = { skin: '#F2C9A0', shirt: '#7a7f8a', hoodie: true, pocket: '#6a6f7a', pants: '#3a4a6a', shoes: '#eeeeee', hair: 'cap', capColor: '#2e5a8a', hairColor: '#6B3A22', stubble: true, longSleeves: true, scale: 1.08, seed: 5 };
const MOMO = { skin: '#F2C9A0', shirt: '#e07a9a', longSleeves: true, pants: '#3a3a5a', shoes: '#f2f2f2', hair: 'bob', hairColor: '#6B3A22', scale: 1.04, seed: 6, browCol: '#5a3020' };
const TYL = { skin: '#F5D3B8', shirt: '#47b04b', pants: '#2f3b57', shoes: '#ffffff', soles: '#ff8a3d', hair: 'messy', hairColor: '#e0702a', freckles: true, scale: 0.88, seed: 41 };
const TEACH = { skin: '#C68E6A', shirt: '#7b2fbe', pants: '#2a2a3a', shoes: '#111', hair: 'bob', hairColor: '#2b1d14', longSleeves: true, scale: 1.04, seed: 23 };

const LV = WD.LIV; const lv = (x, y, z) => [LV[0] + x, y, LV[2] + z];
const CL = WD.CLS; const cl = (x, y, z) => [CL[0] + x, y, CL[2] + z];
const H = WD.HALL;
const DOOR = [600, 0, 0]; const dr = (x, y, z) => [DOOR[0] + x, y, DOOR[2] + z];
const SHP = [700, 0, 0]; const sp = (x, y, z) => [SHP[0] + x, y, SHP[2] + z];
const BR = [800, 0, 0]; const br = (x, y, z) => [BR[0] + x, y, BR[2] + z];
const RV = [900, 0, 0]; const rv = (x, y, z) => [RV[0] + x, y, RV[2] + z];
const STR = [-46, 0, -1];
const SIT = { from: 'sit' };
const SITPH = { from: 'sit', ikR: { t: [-0.3, 3.35, 1.55], k: 1, pole: [1, -0.8, 0] }, ikL: { t: [0.2, 3.25, 1.55], k: 1, pole: [1, -0.8, 0] }, neck: [0.32, 0, 0] };
const HUG = { shL: [-1.35, 0, 0.55], shR: [-1.35, 0, -0.55], elL: [-1.1, 0.6, 0], elR: [-1.1, -0.6, 0] };
const OFFER = { shR: [-1.55, 0, -0.15], elR: [-0.15, 0, 0] };
const HIGH5 = { shR: [-0.4, 0, -2.75], elR: [-0.3, 0, 0] };
const HANDLE = { shR: [-1.25, 0, -0.1], elR: [-0.35, 0, 0], wrR: [-0.2, 0, 0] };
const PURPLE = '#b06bff', BLUEG = '#4f8bff';

// ---------- game screen art (only the title, the creator and the worlds/portals idea; no Roblox UI) ----------
function portalArt(c, cx, cy, R, rot) {
  const g = c.createRadialGradient(cx, cy, 0, cx, cy, R); g.addColorStop(0, '#ffffff'); g.addColorStop(0.18, '#e2b8ff'); g.addColorStop(0.5, '#8a3dff'); g.addColorStop(0.8, '#2a1a7a'); g.addColorStop(1, 'rgba(20,10,60,0)');
  c.fillStyle = g; c.beginPath(); c.arc(cx, cy, R, 0, 7); c.fill();
  c.lineCap = 'round'; for (let k = 0; k < 7; k++) { c.strokeStyle = k % 2 ? 'rgba(120,230,255,0.85)' : 'rgba(255,170,255,0.85)'; c.lineWidth = R * 0.05; c.beginPath(); c.arc(cx, cy, R * (0.25 + k * 0.1), rot * (1 + k * 0.15) + k, rot * (1 + k * 0.15) + k + 2.2); c.stroke(); }
}
function planet(c, x, y, r, col, ring) { const g = c.createRadialGradient(x - r * 0.3, y - r * 0.3, r * 0.1, x, y, r); g.addColorStop(0, '#ffffff'); g.addColorStop(0.25, col); g.addColorStop(1, '#10082a'); c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); if (ring) { c.strokeStyle = 'rgba(255,220,140,0.8)'; c.lineWidth = r * 0.12; c.beginPath(); c.ellipse(x, y, r * 1.6, r * 0.4, -0.3, 0, 7); c.stroke(); } }
function titleArt(c, x, y, w, h, rot, o = {}) {
  const bg = c.createLinearGradient(x, y, x, y + h); bg.addColorStop(0, '#0b0628'); bg.addColorStop(0.55, '#2a0f5c'); bg.addColorStop(1, '#07142e'); c.fillStyle = bg; c.fillRect(x, y, w, h);
  for (let i = 0; i < 70; i++) { c.fillStyle = `rgba(255,255,255,${0.3 + hash(i) * 0.7})`; c.fillRect(x + hash(i + 3) * w, y + hash(i + 9) * h, 2 + hash(i) * 3, 2 + hash(i) * 3); }
  planet(c, x + w * 0.18, y + h * 0.2, w * 0.09, '#ff7a3d', true); planet(c, x + w * 0.85, y + h * 0.32, w * 0.07, '#3fd6a0'); planet(c, x + w * 0.8, y + h * 0.86, w * 0.1, '#4f8bff', true);
  portalArt(c, x + w / 2, y + h * (o.py ?? 0.56), w * 0.36, rot);
  const L = (txt, ty, size, fill) => { c.font = `${size}px Lucky, "DejaVu Sans"`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round'; c.lineWidth = size * 0.2; c.strokeStyle = '#120626'; c.strokeText(txt, x + w / 2, ty); c.fillStyle = fill; c.fillText(txt, x + w / 2, ty); };
  const s = w / 512;
  L('CONQUER THE', y + h * 0.14, 64 * s, '#ffe24a'); L('MULTIVERSE', y + h * 0.23, 80 * s, '#ffe24a');
  c.font = `800 ${30 * s}px "DejaVu Sans"`; c.textAlign = 'center'; c.fillStyle = '#d9c8ff'; c.fillText('by OMGB044', x + w / 2, y + h * 0.305);
}
let GAMET, TVT;
function drawGameTex(t) {
  const c = GAMET.userData.ctx; titleArt(c, 0, 0, 512, 1024, t * 2.2); GAMET.needsUpdate = true;
  const d = TVT.userData.ctx; const bg = d.createLinearGradient(0, 0, 0, 576); bg.addColorStop(0, '#0b0628'); bg.addColorStop(1, '#2a0f5c'); d.fillStyle = bg; d.fillRect(0, 0, 1024, 576);
  for (let i = 0; i < 60; i++) { d.fillStyle = `rgba(255,255,255,${0.3 + hash(i) * 0.7})`; d.fillRect(hash(i + 3) * 1024, hash(i + 9) * 576, 3, 3); }
  planet(d, 140, 150, 60, '#ff7a3d', true); planet(d, 900, 420, 70, '#3fd6a0', true); portalArt(d, 512, 330, 190, t * 2.2);
  d.font = '92px Lucky, "DejaVu Sans"'; d.textAlign = 'center'; d.textBaseline = 'middle'; d.lineJoin = 'round'; d.lineWidth = 18; d.strokeStyle = '#120626'; d.strokeText('CONQUER THE MULTIVERSE', 512, 90); d.fillStyle = '#ffe24a'; d.fillText('CONQUER THE MULTIVERSE', 512, 90);
  d.font = '800 34px "DejaVu Sans"'; d.fillStyle = '#d9c8ff'; d.fillText('by OMGB044', 512, 150); TVT.needsUpdate = true;
}

let P_ = {}, doorMesh;
export async function setupStory() {
  T = await (await fetch('../work/' + (Q.get('timing') || 'timing_v2.json'))).json();
  try { setEnv(await (await fetch('../work/' + (Q.get('env') || 'env_v2.json'))).json()); } catch (e) { }
  wS = (i) => T.words[Math.min(i, T.words.length - 1)].s; wE = (i) => T.words[Math.min(i, T.words.length - 1)].e; NW = T.words.length;
  C.benny = new Rig(BEN); C.kid = new Rig({ ...BEN, scale: 0.62, seed: 31 }); C.mia = new Rig(MIA);
  C.hen = new Rig(HENO); C.mayor = new Rig(MAYO); C.dad = new Rig(DADO); C.mom = new Rig(MOMO); C.tyler = new Rig(TYL); C.teach = new Rig(TEACH);
  const SK = ['#F2C9A0', '#C68E6A', '#8D5A3B', '#F5D3B8', '#E8B796', '#8D5A3B', '#C68E6A', '#F2C9A0'], SHC = ['#f2b630', '#e94f4f', '#7cc24a', '#c3aed6', '#3fa7d6', '#ff8a3d', '#2ec4b6', '#ffffff'];
  const FOLK = SK.map((s, i) => ({ skin: s, shirt: SHC[i], pants: ['#2f3b57', '#4b3a2a', '#3d5a80', '#5a4a6a', '#3a3a3a', '#2f5a3a', '#4a2f57', '#2f3b57'][i], shoes: ['#d9cbb0', '#c94b4b', '#9fb8d9', '#e8e2d0', '#d9cbb0', '#e8e2d0', '#ffffff', '#c94b4b'][i], soles: '#e8e2d0', hair: ['bob', 'cap', 'beanie', 'buzz', 'messy', 'bun', 'beanie', 'cap'][i], hairColor: ['#2b1d14', '#7a4a28', '#e3b04b', '#1a1a1a', '#3a2a1a', '#e3b04b', '#1a1a1a', '#7a4a28'][i], capColor: ['#e0453a', '#3f6e9e', '#7b2fbe', '#2e8b57', '#e0453a', '#3f6e9e', '#ff8a3d', '#2e8b57'][i], longSleeves: i % 2 === 0, scale: i > 3 && i < 6 ? 0.78 : 1, seed: 10 + i }));
  C.folk = FOLK.map(f => new Rig(f));
  C.allR = [C.benny, C.kid, C.mia, C.hen, C.mayor, C.dad, C.mom, C.tyler, C.teach, ...C.folk];
  GAMET = canvasTex(512, 1024, () => { }); TVT = canvasTex(1024, 576, () => { }); drawGameTex(0);
  const mk = (fn) => { const g = group([0, -60, 0]); fn(g); g.visible = false; return g; };
  const mkPhone = () => mk(g => { part(0.5, 0.95, 0.07, plastic('#15161c', { rough: 0.25 }), [0, 0, 0], 0.05, g); const sc = mesh(new THREE.PlaneGeometry(0.44, 0.86), new THREE.MeshBasicMaterial({ map: GAMET, color: new THREE.Color(1.5, 1.5, 1.5) }), [0, 0, 0.04], g); sc.castShadow = false; });
  P_.ph = Array.from({ length: 16 }, mkPhone);
  P_.milk = mk(g => { part(0.8, 1.3, 0.8, P('#ffffff'), [0, 0.65, 0], 0.05, g); part(0.8, 0.4, 0.8, plastic('#3f7fd6'), [0, 1.45, 0], 0.08, g); part(0.82, 0.3, 0.82, plastic('#3f7fd6'), [0, 0.6, 0], 0.02, g); });
  P_.chair = group([0, -60, 0]); { const wd = P('#8a5a3c'); part(2.6, 0.3, 2.6, wd, [0, 2.3, 0], 0.08, P_.chair); part(2.6, 3, 0.3, wd, [0, 3.8, -1.2], 0.08, P_.chair); for (const [x, z] of [[-1.1, -1.1], [1.1, -1.1], [-1.1, 1.1], [1.1, 1.1]]) part(0.25, 2.3, 0.25, wd, [x, 1.15, z], 0.04, P_.chair); }
  P_.chairs = [0, 1, 2].map(() => P_.chair.clone()); P_.chairs.forEach(c => scene.add(c));
  P_.table = group([0, -60, 0]); { part(6, 0.3, 4, P('#c48a52'), [0, 2.8, 0], 0.08, P_.table); for (const [x, z] of [[-2.6, -1.7], [2.6, -1.7], [-2.6, 1.7], [2.6, 1.7]]) part(0.25, 2.8, 0.25, P('#8a5a3c'), [x, 1.4, z], 0.04, P_.table);
    for (const [x, z] of [[-1.6, 0.9], [1.6, 0.9], [-1.6, -0.9], [1.6, -0.9]]) mesh(new THREE.CylinderGeometry(0.6, 0.5, 0.15, 18), P('#ffffff'), [x, 3.02, z], P_.table);
    mesh(new THREE.CylinderGeometry(0.12, 0.15, 0.55, 10), P('#ffffff'), [0.2, 3.2, 0], P_.table); mesh(new THREE.SphereGeometry(0.14, 10, 8), P('#7a7a80'), [0.2, 3.55, 0], P_.table); }
  // TV shows the game
  WD.liv.traverse(x => { if (x.isMesh && x.geometry?.type === 'PlaneGeometry' && Math.abs(x.position.z - 9.78) < 0.01) { x.material = new THREE.MeshBasicMaterial({ map: TVT, color: new THREE.Color(1.3, 1.3, 1.3) }); } });
  // HOLLOWBROOK on the plaza arch
  { const bt = WD.textTex('HOLLOWBROOK', { bg: '#1d2a44', color: '#e8f4ff', size: 150, border: '#ffb24a', bw: 16, w: 1400, h: 260 }); WD.arch.traverse(x => { if (x.isMesh && Array.isArray(x.material)) { for (const k of [4, 5]) x.material[k] = plastic('#ffffff', { map: bt, emissive: '#ffffff', emissiveMap: bt, ei: 0.45 }); } }); }
  // ---- DOOR set (entryway; wall along z at x=0, inside x<0 warm, outside x>0 snow) ----
  { const D = group(DOOR); const inW = P('#9fb7a8'), outW = P('#c9604a'), trim = P('#f2efe8');
    part(14, 0.4, 30, plastic('#7a5236', { rough: 0.45 }), [-7, -0.2, -6], 0.02, D).castShadow = false;
    part(40, 0.4, 50, WD.SNOW, [20, -0.15, -6], 0.1, D).castShadow = false;
    for (const [z0, z1] of [[-20, -3.1], [0.1, 9]]) { const w = z1 - z0, zc = (z0 + z1) / 2; part(0.3, 12, w, inW, [-0.2, 6, zc], 0.02, D); part(0.3, 12, w, outW, [0.2, 6, zc], 0.02, D); }
    part(0.6, 4.4, 3.2, inW, [0, 9.8, -1.5], 0.02, D); part(0.7, 4.4, 3.2, outW, [0.05, 9.8, -1.5], 0.02, D);
    part(0.8, 0.35, 3.8, trim, [0, 7.75, -1.5], 0.04, D); part(0.8, 7.6, 0.35, trim, [0, 3.8, -3.3], 0.04, D); part(0.8, 7.6, 0.35, trim, [0, 3.8, 0.3], 0.04, D);
    doorMesh = group([0, 0, -3.0], D); part(0.3, 7.4, 2.95, P('#2e5a8a'), [0, 3.7, 1.5], 0.06, doorMesh); for (const s of [-1, 1]) part(0.4, 0.2, 0.2, plastic('#f4c430', { metal: 0.8, rough: 0.2 }), [s * 0.25, 3.6, 2.6], 0.05, doorMesh);
    const pw = part(0.34, 1.0, 0.9, plastic('#a8c8ff', { emissive: '#ffd590', ei: 0.6 }), [0, 6.0, 1.5], 0.04, doorMesh); pw.castShadow = false;
    const pl = part(0.5, 0.7, 0.5, glow('#ffd28a', 4), [0.6, 8.6, 1.2], 0.08, D); pl.castShadow = false;
    part(6, 0.5, 9, P('#8a6a4a'), [3, 0.25, -1.5], 0.05, D);
    for (let i = 0; i < 22; i++) WD.pine(DOOR[0] + 22 + hash(i) * 24, DOOR[2] - 30 + hash(i + 3) * 44, 1.0 + hash(i + 7) * 0.6);
    for (let i = 0; i < 3; i++) WD.house(DOOR[0] + 40, -30 + i * 22, -PI / 2, { color: ['#5f8fc4', '#e2b04a', '#6aa36f'][i], w: 12 });
    part(3, 2.4, 0.15, plastic('#ffffff', { map: WD.textTex('HOME', { bg: '#f2d6a0', color: '#7a4a2a', size: 150, w: 512, h: 384 }) }), [-0.45, 7.2, -9], 0.04, D, [0, -PI / 2, 0]);
    part(1.2, 6, 3, P('#6e4a30'), [-0.9, 3, -12], 0.1, D);
  }
  // ---- PORTAL (opens in the snow outside the door) ----
  P_.swirlT = canvasTex(512, 512, () => { });
  P_.portal = group([0, -80, 0]); { const ring = mesh(new THREE.TorusGeometry(3.2, 0.32, 14, 48), glow('#c78bff', 5), [0, 0, 0], P_.portal); ring.castShadow = false;
    const ring2 = mesh(new THREE.TorusGeometry(3.6, 0.1, 8, 48), glow('#7fe3ff', 6), [0, 0, 0], P_.portal); ring2.castShadow = false;
    P_.disc = mesh(new THREE.CircleGeometry(3.1, 48), new THREE.MeshBasicMaterial({ map: P_.swirlT, transparent: true, side: THREE.DoubleSide, color: new THREE.Color(1.6, 1.6, 1.6) }), [0, 0, 0], P_.portal); P_.disc.castShadow = false; P_.disc.userData.noDepth = true; }
  // ---- SHOP set (Henderson's store) ----
  { const G = group(SHP); const wall = plastic('#f2e3c4', { rough: 0.8 });
    part(26, 0.4, 20, plastic('#c9b79a', { rough: 0.5 }), [0, -0.2, 0], 0.02, G).castShadow = false;
    for (let x = -12; x <= 12; x += 2) for (let z = -9; z <= 9; z += 2) if ((x + z) % 4 === 0) part(2, 0.05, 2, P('#e8dcc4'), [x, 0.02, z], 0.01, G).castShadow = false;
    part(26, 15, 0.4, wall, [0, 7.5, -7], 0.02, G); part(0.4, 15, 20, wall, [-12, 7.5, 0], 0.02, G); part(0.4, 15, 20, wall, [12, 7.5, 0], 0.02, G); part(26, 0.4, 20, P('#fbf6ea'), [0, 15, 0], 0.02, G);
    const sh = P('#8a5a3c'); const cols = ['#e94f4f', '#f2b630', '#7cc24a', '#3fa7d6', '#ff8a3d', '#c3aed6'];
    for (let r = 0; r < 4; r++) { part(18, 0.25, 1.6, sh, [0, 2 + r * 2.4, -6.1], 0.04, G); for (let i = 0; i < 16; i++) { const hgt = 0.9 + hash(i + r * 20) * 0.8; part(0.8, hgt, 0.9, plastic(cols[(i + r) % 6], { rough: 0.6 }), [-8.2 + i * 1.1, 2.1 + r * 2.4 + hgt / 2, -6.0], 0.06, G); } }
    // milk fridge (left)
    part(4, 9, 3, plastic('#dfe8ef', { rough: 0.3 }), [-9.6, 4.5, -4.5], 0.15, G); const fg = part(3.4, 7.6, 0.12, plastic('#bfe3ff', { emissive: '#bfe8ff', ei: 0.7, transparent: true, opacity: 0.55 }), [-9.6, 4.8, -2.95], 0.04, G); fg.castShadow = false;
    for (let r = 0; r < 3; r++) for (let i = 0; i < 3; i++) { part(0.7, 1.1, 0.7, P('#ffffff'), [-10.6 + i * 1.0, 2.0 + r * 2.4, -3.6], 0.05, G); part(0.7, 0.3, 0.7, plastic('#3f7fd6'), [-10.6 + i * 1.0, 2.7 + r * 2.4, -3.6], 0.05, G); }
    const mt = WD.textTex('MILK', { bg: '#3f7fd6', color: '#ffffff', size: 120, w: 512, h: 180 }); part(3.4, 1.1, 0.1, plastic('#ffffff', { map: mt, emissive: '#ffffff', emissiveMap: mt, ei: 0.3 }), [-9.6, 9.4, -2.9], 0.02, G);
    // counter + register
    part(9, 3.2, 2.2, plastic('#b0503a', { rough: 0.6 }), [0, 1.6, 0], 0.1, G); part(9.4, 0.25, 2.6, P('#e9dcc0'), [0, 3.3, 0], 0.05, G);
    part(1.8, 1.0, 1.4, plastic('#3a3f4a'), [3, 3.9, -0.2], 0.1, G); part(1.6, 0.7, 0.2, glow('#7fffb0', 1.2), [3, 4.6, 0.3], 0.03, G).castShadow = false;
    const ht = WD.textTex("HENDERSON'S", { bg: '#2f7a46', color: '#fff3c4', size: 120, border: '#ffd35c', bw: 12, w: 1200, h: 220 }); part(9, 1.7, 0.2, plastic('#ffffff', { map: ht, emissive: '#ffffff', emissiveMap: ht, ei: 0.35 }), [0, 12.6, -6.7], 0.04, G);
    // front facade (seen from outside, z>8): wall with window + door + sign
    const fw = plastic('#2f7a46', { rough: 0.7 }); part(9, 15, 0.4, fw, [-7.5, 7.5, 8], 0.02, G); part(9, 15, 0.4, fw, [7.5, 7.5, 8], 0.02, G); part(6, 6.5, 0.4, fw, [0, 11.75, 8], 0.02, G);
    P_.shopDoor = part(5.6, 8.4, 0.3, plastic('#a8c8ff', { emissive: '#ffd590', ei: 0.15, transparent: true, opacity: 0.7 }), [0, 4.2, 8.05], 0.06, G); P_.shopDoor.castShadow = false;
    const wn = part(5.5, 4.5, 0.2, plastic('#ffe6b0', { emissive: '#ffd590', ei: 0.35 }), [-7.5, 5.5, 8.15], 0.05, G); wn.castShadow = false;
    const ct = WD.textTex('CLOSED.\nCONQUERING.', { bg: '#fff8e0', color: '#c42020', size: 92, border: '#c42020', bw: 14, w: 900, h: 420 }); P_.sign = part(4.2, 2.0, 0.12, plastic('#ffffff', { map: ct, emissive: '#ffffff', emissiveMap: ct, ei: 0.06 }), [0, 5.6, 8.35], 0.03, G);
    part(26, 1.6, 0.4, plastic('#ffffff', { map: ht, emissive: '#ffffff', emissiveMap: ht, ei: 0.35 }), [0, 14.2, 8.3], 0.04, G);
    part(40, 0.4, 20, WD.SNOW, [0, -0.15, 18.4], 0.1, G).castShadow = false;
    for (let i = 0; i < 10; i++) WD.pine(SHP[0] - 20 + i * 4.5, SHP[2] + 30 + hash(i) * 6, 1.1);
  }
  // ---- BEDROOM set ----
  { const G = group(BR); const wall = plastic('#4f6fa8', { rough: 0.8 });
    part(24, 0.4, 20, plastic('#7a5236', { rough: 0.45 }), [0, -0.2, 0], 0.02, G).castShadow = false; part(8, 0.08, 6, P('#e0453a'), [1, 0.03, 2], 0.02, G).castShadow = false;
    part(24, 15, 0.4, wall, [0, 7.5, -7], 0.02, G); part(0.4, 15, 20, wall, [-10, 7.5, 0], 0.02, G); part(0.4, 15, 20, wall, [10, 7.5, 0], 0.02, G); part(24, 0.4, 20, P('#efe8dc'), [0, 15, 0], 0.02, G);
    for (let i = 0; i < 40; i++) { const s = mesh(new THREE.SphereGeometry(0.06, 6, 4), glow('#fff6c0', 3), [-9.7, 4 + hash(i) * 10, -6 + hash(i + 4) * 14], G); s.castShadow = false; }
    // bed
    part(5, 1.6, 8.5, P('#6e4a30'), [-6, 0.8, -2.5], 0.15, G); part(4.6, 0.9, 8, plastic('#ffffff', { rough: 0.9 }), [-6, 2.0, -2.5], 0.3, G); part(4.7, 0.5, 5.4, plastic('#3fa7d6', { rough: 0.95 }), [-6, 2.6, -1.0], 0.2, G); part(3.2, 0.7, 1.6, P('#f6f6f6'), [-6, 2.8, -5.8], 0.3, G); part(5, 4, 0.4, P('#6e4a30'), [-6, 2.5, -6.8], 0.15, G);
    // window (night)
    const win = part(5, 5, 0.2, plastic('#2b4a88', { emissive: '#2b4a88', ei: 0.6 }), [3, 8, -6.75], 0.05, G); win.castShadow = false; part(5.4, 0.3, 0.4, P('#fff'), [3, 10.5, -6.6], 0.04, G); part(5.4, 0.3, 0.4, P('#fff'), [3, 5.5, -6.6], 0.04, G); part(0.3, 5.3, 0.4, P('#fff'), [0.4, 8, -6.6], 0.04, G); part(0.3, 5.3, 0.4, P('#fff'), [5.6, 8, -6.6], 0.04, G); part(0.2, 5.0, 0.3, P('#fff'), [3, 8, -6.6], 0.03, G);
    for (let i = 0; i < 10; i++) { const f = mesh(new THREE.SphereGeometry(0.07, 6, 4), glow('#ffffff', 2), [1 + hash(i) * 4, 6 + hash(i + 2) * 4, -6.6], G); f.castShadow = false; }
    // desk + alarm clock 12:00
    part(5, 0.3, 2.6, P('#c48a52'), [5.5, 3.1, -5.4], 0.08, G); for (const x of [3.3, 7.7]) part(0.3, 3.1, 2.4, P('#8a5a3c'), [x, 1.55, -5.4], 0.04, G);
    P_.clockT = canvasTex(512, 256, (c, w, h) => { c.fillStyle = '#0b0b10'; c.fillRect(0, 0, w, h); c.fillStyle = '#ff2a2a'; c.font = '900 170px "DejaVu Sans Mono", monospace'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('12:00', w / 2, h / 2 + 6); c.font = '800 34px "DejaVu Sans"'; c.fillText('AM', w - 50, 40); });
    part(2.0, 1.1, 0.9, plastic('#222'), [5.0, 3.8, -5.2], 0.15, G); const cf = mesh(new THREE.PlaneGeometry(1.8, 0.9), new THREE.MeshBasicMaterial({ map: P_.clockT, color: new THREE.Color(1.6, 1.6, 1.6) }), [5.0, 3.8, -4.74], G); cf.castShadow = false;
    const lp = mesh(new THREE.CylinderGeometry(0.5, 0.8, 0.9, 12, 1, true), glow('#ffdca0', 1.5), [7.2, 5.0, -5.6], G); lp.castShadow = false; part(0.15, 1.6, 0.15, P('#555'), [7.2, 4.0, -5.6], 0.03, G);
    const pt = WD.textTex('PORTALS\n= NOPE', { bg: '#ffd23f', color: '#111', size: 120, w: 600, h: 800 }); part(2.6, 3.4, 0.1, plastic('#ffffff', { map: pt }), [-1.5, 8.5, -6.75], 0.02, G);
  }
  // ---- REVOLVING DOOR set (flashback) ----
  { const G = group(RV); part(30, 0.4, 24, plastic('#e8e2d0', { rough: 0.3 }), [0, -0.2, 0], 0.02, G).castShadow = false;
    for (let x = -14; x <= 14; x += 2.5) part(0.08, 0.05, 24, P('#cfc7b0'), [x, 0.02, 0], 0.01, G).castShadow = false;
    part(30, 14, 0.4, plastic('#d9c8a8'), [0, 7, -10], 0.02, G);
    const mt = WD.textTex('MALL', { bg: '#c42b2b', color: '#fff', size: 160, w: 700, h: 260 }); part(7, 2.4, 0.2, plastic('#ffffff', { map: mt, emissive: '#ffffff', emissiveMap: mt, ei: 0.3 }), [0, 11, -9.7], 0.04, G);
    const gl = plastic('#bfe3ff', { transparent: true, opacity: 0.22, rough: 0.05, env: 1.2 }), fr = plastic('#c9cdd4', { metal: 0.8, rough: 0.25 });
    mesh(new THREE.CylinderGeometry(4.2, 4.2, 0.4, 32), fr, [0, 8.6, 0], G); mesh(new THREE.CylinderGeometry(4.2, 4.2, 0.1, 32), P('#9a9ea6'), [0, 0.05, 0], G);
    mesh(new THREE.CylinderGeometry(0.25, 0.25, 8.4, 12), fr, [0, 4.3, 0], G);
    P_.rev = group([0, 0, 0], G); for (let i = 0; i < 4; i++) { const wing = group([0, 0, 0], P_.rev, [0, i * PI / 2, 0]); const pg = part(3.9, 8, 0.12, gl, [2.05, 4.2, 0], 0.03, wing); pg.userData.noDepth = true; pg.castShadow = false; part(0.15, 8, 0.2, fr, [3.95, 4.2, 0], 0.03, wing); part(3.9, 0.2, 0.2, fr, [2.05, 1.0, 0], 0.03, wing); }
    for (const s of [-1, 1]) part(0.4, 8.4, 3.2, gl, [s * 4.3, 4.2, 0], 0.03, G);
  }
  buildShots();
  window.shotList = () => SH.map((s, i) => [i, s.name, s.i0, +start(i).toFixed(2)]);
}
function start(i) { return i === 0 ? 0 : wS(SH[i].i0) - 0.07; }
function shot(i0, name, fn, indoor = true) { SH.push({ i0, name, fn, indoor }); }
let phI = 0;
function hideAll() {
  for (const r of C.allR) r.hide(); phI = 0;
  for (const o of [...P_.ph, P_.milk]) { o.visible = false; if (o.parent !== scene) scene.attach(o); o.position.y = -60; }
  P_.chair.position.y = -60; P_.chairs.forEach(c => c.position.y = -60); P_.table.position.y = -60; P_.portal.position.y = -80;
  doorMesh.rotation.y = 0;
}
function hold(obj, rig, side = 'R', pos = [0, 0, 0], rot = [0, 0, 0]) { const g = (side === 'R' ? rig.R : rig.L).grip; if (obj.parent !== g) g.add(obj); obj.position.set(...pos); obj.rotation.set(...rot); obj.scale.setScalar(1 / rig.sc); obj.visible = true; }
const phone = (rig, side = 'R') => { const p = P_.ph[phI++ % P_.ph.length]; hold(p, rig, side, [0, 0.1, 0.1], [-1.2, PI, 0]); return p; };
// someone playing: two-handed phone pose + game phone
const play = (rig, t, o) => { act(rig, t, { keys: [[0, o.sit ? SITPH : 'phone']], faces: o.faces || [[0, 'happy']], look: [0, 0.6], ...o, extra: (tt, p) => ({ ...p, ...(o.extra ? o.extra(tt, p) : {}), neck: [0.32 + 0.03 * Math.sin(tt * 3 + rig.seed), 0, 0] }) }); phone(rig); };
const cu = (t, rig, i0, i1, o = {}) => { const hb = rig.headWorld(); const off = o.off || [0.5, 0, 4.4], tg = o.tg || [0, -0.15, 0]; const d = o.d ?? 0.85; cam(t, [[wS(i0) - 0.1, add(hb, off), add(hb, tg), o.fov || 34, o.roll || 0], [wE(i1) + 0.3, add(hb, off.map(v => v * d)), add(hb, tg), o.fov || 34, o.roll || 0, 'lin']], { ap: o.ap ?? 0.55 }); };
function drawSwirl(t) { const c = P_.swirlT.userData.ctx; c.clearRect(0, 0, 512, 512); portalArt(c, 256, 256, 256, t * 3); P_.swirlT.needsUpdate = true; }
function portalAt(t, pos, yaw, k) { P_.portal.position.set(...pos); P_.portal.rotation.set(0, yaw, 0); const s = Math.max(0.001, back(clamp(k))); P_.portal.scale.setScalar(s); P_.disc.rotation.z = -t * 1.5; drawSwirl(t); }
const knock = (t, times) => { let k = 0; for (const tk of times) { const d = t - tk; if (d >= 0 && d < 0.2) k = Math.max(k, 1 - d / 0.2); } doorMesh.position.x = -0.07 * k; return k; };

// ---------- set lighting ----------
const strNight = (o = {}) => night(o.c || [0, 0, 0], { li: 60, key: o.key || [0, 10, 6], ki: o.ki ?? 35, keyC: '#ffe0c0', ...o });
const shopL = (o = {}) => { warm(SHP, [[sp(-3, 11, 4), '#fff0d0', o.ki ?? 42, 30], [sp(5, 9, 5), '#ffe0b0', 30, 26], [sp(-9, 6, -1), '#bfe8ff', 18, 16], [sp(3, 5, 1.5), '#7fffb0', 6, 8]]); st.exposure = o.exp ?? 1.0; };
const livWarm = (o = {}) => { warm(LV, [[lv(-8, 6.5, -8), '#ffcf8a', 30, 25], [lv(0, 9, 2), '#ffe6c4', o.ki ?? 26, 30], [lv(6, 10, 6), '#ffd9a8', 22, 26], [lv(0, 5, 8), '#9a7bff', o.tv ?? 14, 16]]); st.exposure = o.exp ?? 0.95; };
const clsBase = () => warm(CL, [[cl(-6, 12, 4), '#ffe6c4', 40, 30], [cl(6, 10, 6), '#ffd9a8', 30, 28], [cl(10, 8, -1), '#7fb2ff', 20, 20]]);
const brL = (o = {}) => { warm(BR, [[br(3, 8, -4), '#7f9fff', o.moon ?? 22, 22], [br(7, 6, -4), '#ffcf8a', o.ki ?? 18, 14], [br(-4, 9, 4), '#ffd9a8', o.fill ?? 10, 24]]); WD.hemi.intensity = 0.35; st.exposure = o.exp ?? 0.95; };
const inside = (o = {}) => { warm(DOOR, [[dr(-6, 9, -4), '#ffcf8a', o.ki ?? 40, 30], [dr(-3, 6, 3), '#ffe6c4', 20, 20], [dr(-9, 7, -8), '#ffd9a8', 18, 18]]); st.exposure = o.exp ?? 0.95; };
const outside = (o = {}) => { WD.setLight('night2', DOOR, [0.4, 0.8, 0.3]); WD.lamp(0, dr(8.5, 2.6, -1.5), BLUEG, o.b ?? 28, 10); WD.lamp(1, dr(12.5, 2.6, -5.5), BLUEG, o.b ?? 28, 10); WD.lamp(2, dr(12.5, 2.6, 3.0), BLUEG, o.b ?? 28, 10); WD.lamp(3, dr(1.2, 8.4, -1.5), '#ffd28a', o.porch ?? 30, 16); st.exposure = o.exp ?? 1.0; };
const hallL = (o = {}) => night([H[0], 0, H[2] + 6], { li: 60, key: [H[0] - 4, 9, H[2] + 9], ki: 50, keyC: '#ffe6c8', rim: [H[0] + 5, 8, H[2] - 5], ri: 40, rimC: '#9fb8ff', ...o });
const dawn = (c, o = {}) => { WD.setLight('night', c, [0.95, 0.18, 0.25]); WD.hemi.color.set('#ffd2b0'); WD.hemi.groundColor.set('#f6e2d0'); WD.hemi.intensity = 1.25; WD.moonLight.color.set('#ffb070'); WD.moonLight.intensity = 2.6; WD.scene?.fog; WD.lamp(0, add(c, [6, 6, 8]), '#ffc890', 30, 30); st.exposure = o.exp ?? 1.12; st.tint = '#fff0e0'; };
// the town in the snow at midnight (crowd outside Benny's door)
const CROWD = () => [[C.hen, 9.0, -4.2], [C.mayor, 9.4, 1.4], [C.tyler, 8.6, -1.4], [C.mom, 11.6, -2.6], [C.dad, 11.8, 0.6], [C.teach, 12.2, -6.4], [C.folk[0], 12.0, 4.2], [C.folk[1], 14.6, -4.6], [C.folk[2], 14.8, -1.2], [C.folk[3], 14.6, 2.2], [C.folk[4], 10.4, 3.6], [C.folk[5], 10.6, -6.8], [C.folk[6], 17.2, -2.8], [C.folk[7], 17.0, 0.8]];
function crowdNight(t, o = {}) {
  CROWD().forEach(([r, x, z], i) => { const up = o.up ? S(o.up + i * 0.02, o.up + 0.35 + i * 0.02, t) : 0;
    act(r, t, { pos: dr(x, 0, z), yaw: -PI / 2 + (z > 0 ? -0.12 : 0.12), keys: [[0, 'phone']], faces: [[0, o.face || 'neutral']], look: [0, 0.6 - up], noBlink: !!o.stare,
      extra: (tt, p) => ({ ...p, neck: [0.32 - 0.38 * up, 0, (o.tilt ? 0.12 * Math.sin(i) : 0)] }) }); phone(r); });
}
// the town at City Hall listening to the mayor
const hallCrowd = (t, faces, opt = {}) => { const spots = [[-4.5, 7.5], [-1.5, 8.5], [1.5, 8.2], [4.5, 7.6], [-3, 11], [3, 11]]; const rigs = [C.hen, C.folk[0], C.folk[2], C.folk[3], C.folk[4], C.folk[5]];
  spots.forEach(([x, z], i) => act(rigs[i], t, { pos: [H[0] + x, 0, H[2] + z], yaw: PI + (x > 0 ? 0.2 : -0.2), keys: [[0, opt.keys ? opt.keys(i) : 'idle']], faces: faces(i), extra: opt.extra })); };
// town street: everyone playing on the sidewalk
const STREET = () => [[C.hen, -6, -6.4, 0.3], [C.mayor, -2.2, -6.6, -0.2], [C.mom, 2.2, -6.5, 0.1], [C.dad, 5.6, -6.4, -0.3], [C.tyler, -9.4, -6.2, 0.4], [C.folk[0], 9.2, -6.6, -0.1], [C.folk[1], -13, -6.4, 0.2], [C.folk[4], 12.8, -6.2, -0.4], [C.teach, 16, -6.5, 0], [C.folk[2], -16.2, -6.5, 0.1]];

function buildShots() {
  const w = wS, e = wE;
  // ===== HOOK: everyone on the street is playing… except Benny =====
  shot(0, 'hook street everyone playing', (t) => {
    strNight({ ki: 45 });
    STREET().forEach(([r, x, z, y]) => play(r, t, { pos: [x, 0, z + 1.2], yaw: y, faces: [[0, 'joy']] }));
    act(C.benny, t, { pos: [0, 0, -4.2], yaw: 0, keys: [[0, 'idle'], [0.2, 'shrug', 'io', 0.4]], faces: [[0, 'confused']], look: [0.5, 0] });
    hit(0.03, { z: 0.12, sh: 0.7, ds: 0.2, ca: 1.0 });
    cam(t, [[0, [1.2, 5.0, 8.0], [0, 4.2, -5], 44], [w(3), [0.8, 5.0, 6.6], [0, 4.4, -5], 42, 0, 'lin']], { ap: 0.25 });
  }, false);
  shot(3, 'everybody plays phones glow', (t) => {
    strNight({ ki: 30 }); WD.lamp(2, [-2, 4, -2], BLUEG, 30, 12);
    STREET().forEach(([r, x, z, y]) => play(r, t, { pos: [x, 0, z + 1.2], yaw: y, faces: [[0, 'joy']] }));
    cam(t, [[w(3) - 0.1, [-14, 4.4, 1.2], [-4, 4.2, -5.4], 40], [w(10), [-10, 4.4, 0.8], [0, 4.2, -5.4], 40, 0, 'lin']], { ap: 0.3 });
  }, false);
  shot(10, 'except me', (t) => {
    strNight({ ki: 45 });
    STREET().forEach(([r, x, z, y]) => play(r, t, { pos: [x, 0, z + 1.2], yaw: y, faces: [[0, 'joy']] }));
    act(C.benny, t, { pos: [0, 0, -4.2], yaw: 0, keys: [[0, 'idle'], [w(10), 'cross', 'io', 0.3]], faces: [[0, 'deadpan']] });
    hit(w(10), { z: 0.08, sh: 0.3, ca: 0.6, ds: 0 });
    cu(t, C.benny, 10, 11, { off: [0.4, 0.1, 4.6], fov: 36, d: 0.8 });
  }, false);
  // ===== EXAMPLES =====
  shot(12, 'henderson plays behind the counter', (t) => {
    shopL();
    play(C.hen, t, { pos: sp(0, 0, -2.0), yaw: 0, faces: [[0, 'joy']] });
    cam(t, [[w(12) - 0.1, sp(-5, 6.5, 9), sp(0, 4.5, -2), 42], [w(19), sp(-4, 6.2, 7.6), sp(0, 4.6, -2), 40]], { ap: 0.2 });
  });
  shot(19, 'i asked him for milk', (t) => {
    shopL();
    play(C.hen, t, { pos: sp(0, 0, -2.0), yaw: 0, faces: [[0, 'joy']] });
    act(C.benny, t, { pos: sp(0.8, 0, 2.6), yaw: PI, keys: [[0, 'idle'], [w(20), 'point', 'io', 0.3]], faces: [[0, 'happy']], talk: [[w(19), e(23), 0.6]] });
    cam(t, [[w(19) - 0.1, sp(-11.2, 7.0, 0.4), sp(0.4, 4.6, 0.3), 50], [w(24), sp(-10.6, 6.8, 0.4), sp(0.4, 4.6, 0.3), 50]], { ap: 0.12 });
  });
  shot(24, 'he said one more world', (t) => {
    shopL();
    play(C.hen, t, { pos: sp(0, 0, -2.0), yaw: 0, faces: [[0, 'happy']], talk: [[w(26), e(28), 0.8]] });
    cu(t, C.hen, 24, 28, { off: [0.9, -0.2, 4.2], tg: [0, -0.4, 0], fov: 36 });
  });
  shot(29, 'that was tuesday', (t) => {
    shopL({ ki: 34 });
    play(C.hen, t, { pos: sp(0, 0, -2.0), yaw: 0, faces: [[0, 'joy']] });
    act(C.benny, t, { pos: sp(0.8, 0, 2.6), yaw: PI, keys: [[0, 'lean'], [w(30), { from: 'lean', shR: [-1.6, 0, -0.3], elR: [-1.9, 0, 0] }, 'io', 0.4]], faces: [[0, 'bored']] });
    cu(t, C.benny, 29, 31, { off: [1.6, 0.1, -4.4], fov: 38 });
  });
  shot(32, 'mayor played it during his speech', (t) => {
    hallL();
    act(C.mayor, t, { pos: [H[0], 0, H[2]], yaw: 0, keys: [[0, 'podium']], faces: [[0, 'proud']], talk: [[w(32), e(41), 0.4]] });
    hallCrowd(t, () => [[0, 'neutral']]);
    cam(t, [[w(32) - 0.1, [H[0] + 2, 10, H[2] + 22], [H[0], 4.6, H[2]], 42], [w(42), [H[0] + 1.5, 9.5, H[2] + 18], [H[0], 5.0, H[2]], 40]], { ap: 0.15 });
  }, false);
  shot(42, 'my fellow citizens', (t) => {
    hallL();
    play(C.mayor, t, { pos: [H[0], 0, H[2]], yaw: 0, faces: [[0, 'proud']], talk: [[w(42), e(44), 0.9]], look: [0, 0.5] });
    cu(t, C.mayor, 42, 44, { off: [-0.9, -0.3, 4.4], tg: [0, -0.5, 0], fov: 36 });
  }, false);
  shot(45, 'no way i conquered it', (t) => {
    hallL(); const tk = w(45);
    act(C.mayor, t, { pos: [H[0], 0, H[2]], yaw: 0, keys: [[0, 'phone'], [tk, 'cheer', 'back', 0.25]], faces: [[0, 'proud'], [tk, 'joy']], talk: [[w(45), e(49), 1]], extra: (tt, p) => ({ ...p, hy: (p.hy || 0) + (tt > tk ? 0.5 * Math.abs(Math.sin((tt - tk) * 7)) : 0) }) }); hold(P_.ph[15], C.mayor, 'R', [0, 0.1, 0.1], [-0.4, PI, 0]);
    hit(tk, { z: 0.14, sh: 0.9, ca: 1.0, ds: 0 });
    for (let i = 0; i < 4; i++) FX.sparkBurst(add(C.mayor.headWorld(), [0, 2, 0]), t, tk + i * 0.25, 18, 3.2, 0.9, 20 + i, ['#ffd23f', '#ff5fa8', '#7fe3ff', '#9cff6a'][i]);
    cam(t, [[w(45) - 0.1, [H[0] + 1.5, 6.5, H[2] + 12], [H[0], 5.6, H[2]], 40], [w(50), [H[0] + 1.2, 6.5, H[2] + 10.5], [H[0], 5.8, H[2]], 40]], { ap: 0.25 });
  }, false);
  shot(50, 'he got re-elected', (t) => {
    hallL();
    act(C.mayor, t, { pos: [H[0], 0, H[2]], yaw: 0, keys: [[0, 'cheer']], faces: [[0, 'proud']] });
    hallCrowd(t, (i) => [[0, 'joy']], { keys: () => 'cheer', extra: (tt, p) => ({ ...p, hy: (p.hy || 0) + 0.35 * Math.abs(Math.sin(tt * 6 + p.yaw * 3)) }) });
    for (let i = 0; i < 3; i++) FX.sparkBurst([H[0], 9, H[2] + 4], t, w(51) + i * 0.3, 24, 5, 1.0, 30 + i, ['#ffd23f', '#ff5fa8', '#7fe3ff'][i]);
    cam(t, [[w(50) - 0.1, [H[0] - 3, 4.5, H[2] + 20], [H[0], 5.0, H[2] + 2], 46], [w(53), [H[0] - 2.4, 4.8, H[2] + 18], [H[0], 5.0, H[2] + 2], 46]], { ap: 0.15 });
  }, false);
  shot(53, 'tyler plays under his desk', (t) => {
    clsBase(); WD.drawSlide(2);
    P_.chair.position.set(...cl(0, 0, 8.3)); P_.chair.rotation.set(0, PI, 0);
    act(C.tyler, t, { pos: cl(0, 1.45, 8.0), yaw: PI, keys: [[0, { from: 'sit', ikR: { t: [-0.3, 2.55, 1.2], k: 1, pole: [1, -0.8, 0] }, ikL: { t: [0.2, 2.5, 1.2], k: 1, pole: [1, -0.8, 0] }, neck: [0.6, 0, 0] }]], faces: [[0, 'joy']], look: [0, 0.8] }); phone(C.tyler);
    act(C.teach, t, { pos: cl(-3, 0, -8.5), yaw: 0.2, keys: [[0, 'present']], faces: [[0, 'neutral']], talk: [[w(53), e(61), 0.5]] });
    cam(t, [[w(53) - 0.1, cl(2.6, 5.2, 2.2), cl(0, 3.4, 8), 40], [w(62), cl(2.2, 5.0, 3.2), cl(0, 3.4, 8), 38]], { ap: 0.3 });
  });
  shot(62, 'the teacher caught him', (t) => {
    clsBase(); WD.drawSlide(2);
    P_.chair.position.set(...cl(0, 0, 8.3)); P_.chair.rotation.set(0, PI, 0);
    act(C.tyler, t, { pos: cl(0, 1.45, 8.0), yaw: PI, keys: [[0, { from: 'sit', ikR: { t: [-0.3, 2.55, 1.2], k: 1, pole: [1, -0.8, 0] }, ikL: { t: [0.2, 2.5, 1.2], k: 1, pole: [1, -0.8, 0] }, neck: [0.6, 0, 0] }], [w(64), { neck: [-0.1, 0, 0] }, 'snap', 0.2]], faces: [[0, 'joy'], [w(64), 'shock']] }); phone(C.tyler);
    act(C.teach, t, { keys: [[0, 'idle'], [w(64), 'hips', 'io', 0.3]], faces: [[0, 'suspicious']], walk: { path: [[CL[0] - 3, 1.5], [CL[0] - 0.4, 4.6]], t0: w(62) - 0.1, t1: w(64) } });
    cam(t, [[w(62) - 0.1, cl(-3.5, 6.8, 15), cl(-1.2, 4.2, 4), 44], [w(66), cl(-3.2, 6.6, 14), cl(-1.0, 4.2, 4), 44]], { ap: 0.2 });
  });
  shot(66, 'asked which world he was on', (t) => {
    clsBase(); WD.drawSlide(2);
    P_.chair.position.set(...cl(0, 0, 8.3)); P_.chair.rotation.set(0, PI, 0);
    act(C.tyler, t, { pos: cl(0, 1.45, 8.0), yaw: PI, keys: [[0, { from: 'sit', ikR: { t: [-0.3, 2.55, 1.2], k: 1, pole: [1, -0.8, 0] }, ikL: { t: [0.2, 2.5, 1.2], k: 1, pole: [1, -0.8, 0] }, neck: [0.1, 0, 0] }]], faces: [[0, 'shock'], [w(70), 'confused']] }); phone(C.tyler);
    act(C.teach, t, { pos: cl(-0.4, 0, 4.6), yaw: 0.25, keys: [[0, 'hips'], [w(67), 'lean', 'io', 0.4]], faces: [[0, 'suspicious'], [w(68), 'happy']], talk: [[w(68), e(72), 0.7]] });
    cam(t, [[w(66) - 0.1, cl(7.5, 5.6, 6.6), cl(-0.2, 4.4, 6.3), 40], [w(73), cl(6.6, 5.5, 6.6), cl(-0.2, 4.4, 6.3), 38]], { ap: 0.3 });
  });
  shot(73, 'even mia plays it', (t) => {
    livWarm();
    play(C.mia, t, { pos: lv(1.2, 1.45, -6.9), yaw: 0, sit: true, faces: [[0, 'joy']] });
    cam(t, [[w(73) - 0.1, lv(-3.5, 4.5, 2), lv(1.0, 3.2, -6.8), 40], [w(80), lv(-2.8, 4.3, 0.8), lv(1.0, 3.2, -6.8), 38]], { ap: 0.3 });
  });
  shot(80, 'shes five', (t) => {
    livWarm();
    act(C.mia, t, { pos: lv(1.5, 0, -2), yaw: 0, keys: [[0, 'cheer']], faces: [[0, 'joy']], extra: (tt, p) => ({ ...p, hy: (p.hy || 0) + 0.5 * Math.abs(Math.sin(tt * 6.5)) }) });
    for (let i = 0; i < 2; i++) FX.sparkBurst(add(C.mia.headWorld(), [0, 1, 0]), t, w(80) + i * 0.3, 12, 1.8, 0.7, 40 + i, '#ffd23f');
    cu(t, C.mia, 80, 81, { off: [0.3, 0.4, 5.6], fov: 40, d: 0.9 });
  });
  shot(82, 'cant even read', (t) => {
    livWarm();
    act(C.mia, t, { pos: lv(1.5, 0, -2), yaw: 0, keys: [[0, 'phone']], faces: [[0, 'confused'], [w(84), 'joy']], look: [0, 0.6] }); const ph = phone(C.mia); ph.rotation.set(-1.2, PI, PI);
    FX.qmark(add(C.mia.headWorld(), [0.9, 1.1, 0]), t, w(82) + 0.1, 1.0, 3);
    cu(t, C.mia, 82, 85, { off: [0.8, 0.9, 4.0], tg: [0, -0.7, 0], fov: 38 });
  });
  shot(86, 'conquered more worlds than dad', (t) => {
    livWarm();
    play(C.mia, t, { pos: lv(1.6, 1.45, -6.9), yaw: -0.2, sit: true, faces: [[0, 'smug']] });
    play(C.dad, t, { pos: lv(-1.8, 1.45, -7.0), yaw: 0.2, sit: true, faces: [[0, 'angry']], extra: (tt) => ({ shL: [-1.0 + 0.2 * Math.sin(tt * 20), 0, 0.2] }) });
    FX.sparkBurst(add(C.dad.headWorld(), [0, 1.2, 0]), t, w(91), 10, 1.4, 0.6, 51, '#ff5a3a');
    cam(t, [[w(86) - 0.1, lv(0, 5.0, 3.6), lv(0, 3.6, -6.9), 42], [w(93), lv(0, 4.8, 2.4), lv(0, 3.6, -6.9), 40]], { ap: 0.3 });
  });
  // ===== HOLLOWBROOK CHANGED =====
  shot(93, 'so hollowbrook changed', (t) => {
    strNight({ c: [0, 0, -2], key: [0, 10, 4], ki: 40, keyC: '#cfe0ff' });
    STREET().slice(0, 6).forEach(([r, x, z, y]) => play(r, t, { pos: [x, 0, z], yaw: y }));
    cam(t, [[w(93) - 0.1, [0, 8, 26], [0, 6.5, -6], 46], [w(96), [0, 7.5, 22], [0, 7, -6], 46]], { ap: 0.12 });
  }, false);
  shot(96, 'hendersons sign closed conquering', (t) => {
    night([SHP[0], 0, SHP[2] + 10], { li: 0, key: sp(0, 9, 14), ki: 14, keyC: '#ffe0c0' }); WD.lamp(0, sp(-4, 7, 12), '#ffb35c', 14, 20); WD.lamp(1, sp(5, 6, 13), '#9fb8ff', 10, 20); st.exposure = 0.85;
    const k = S(w(99) - 0.2, w(99) + 0.3, t);
    cam(t, [[w(96) - 0.1, sp(5, 6, 22), sp(0, 6, 8), 44], [w(99), sp(0.6, 5.8, 21.5), sp(0, 5.6, 8.3), 38], [w(101), sp(0.2, 5.6, 19.5), sp(0, 5.6, 8.3), 38, 0, 'lin']], { ap: 0.2 });
    if (t > w(99)) kick(t, w(99), 0.3, 0.3); if (t > w(100)) kick(t, w(100), 0.3, 0.3);
  }, false);
  shot(101, 'at dinner nobody says pass the salt', (t) => {
    livWarm(); P_.table.position.set(...lv(2, 0, 3)); P_.table.rotation.set(0, 0, 0);
    const seats = [[C.dad, -1.2, 0.8, 0], [C.mom, 1.2, 0.8, 0], [C.mia, -1.2, 5.2, PI], [C.benny, 1.2, 5.2, PI]];
    seats.forEach(([r, x, z, y], i) => { const ch = P_.chairs[i] || P_.chair; ch.position.set(...lv(2 + x, 0, z)); ch.rotation.set(0, y, 0);
      if (r === C.benny) act(r, t, { pos: lv(2 + x, 1.45, z + (y ? 0.3 : -0.3)), yaw: y, keys: [[0, SIT]], faces: [[0, 'bored']] });
      else play(r, t, { pos: lv(2 + x, 1.45, z + (y ? 0.3 : -0.3)), yaw: y, sit: true, faces: [[0, 'joy']] }); });
    cam(t, [[w(101) - 0.1, lv(0.5, 9.8, 9.2), lv(2, 3.4, 2.8), 48], [w(108), lv(0.8, 9.4, 8.6), lv(2, 3.4, 2.8), 46]], { ap: 0.15 });
  });
  shot(108, 'they say pass the portal', (t) => {
    livWarm(); P_.table.position.set(...lv(2, 0, 3));
    const seats = [[C.dad, -1.2, 0.8, 0], [C.mom, 1.2, 0.8, 0]];
    seats.forEach(([r, x, z, y], i) => { P_.chairs[i].position.set(...lv(2 + x, 0, z)); P_.chairs[i].rotation.set(0, y, 0); });
    act(C.dad, t, { pos: lv(0.8, 1.45, 0.5), yaw: 0, keys: [[0, SITPH], [w(110), { from: 'sit', shR: [-1.5, 0.6, -0.3], elR: [-0.2, 0, 0] }, 'io', 0.4]], faces: [[0, 'happy']], talk: [[w(110), e(112), 0.8]] }); const ph = phone(C.dad);
    act(C.mom, t, { pos: lv(3.2, 1.45, 0.5), yaw: 0, keys: [[0, SITPH]], faces: [[0, 'joy']] }); phone(C.mom);
    cam(t, [[w(108) - 0.1, lv(2, 6.0, 9.4), lv(2, 4.2, 0.5), 42], [w(113), lv(2, 5.8, 8.8), lv(2, 4.2, 0.5), 40]], { ap: 0.3 });
  });
  shot(113, 'every night they play together on the couch', (t) => {
    livWarm({ tv: 30, exp: 0.9 });
    play(C.dad, t, { pos: lv(-2.6, 1.45, -7.0), yaw: 0.1, sit: true, faces: [[0, 'joy']] });
    play(C.mia, t, { pos: lv(0, 1.45, -6.9), yaw: 0, sit: true, faces: [[0, 'joy']] });
    play(C.mom, t, { pos: lv(2.6, 1.45, -7.0), yaw: -0.1, sit: true, faces: [[0, 'happy']] });
    cam(t, [[w(113) - 0.1, lv(4.5, 6.2, 9.0), lv(-0.5, 4.2, -6), 44], [w(124), lv(3.5, 6.0, 7.8), lv(-0.5, 4.2, -6), 42]], { ap: 0.2 });
  });
  shot(124, 'and i sit in my room', (t) => {
    brL();
    act(C.benny, t, { pos: br(-6, 1.45 + 0.75, -1.5), yaw: PI / 2, keys: [[0, SIT], [w(127), { from: 'sit', shL: [-1.1, 0, 0.3], elL: [-2.0, 0, 0], neck: [0.3, 0, 0] }, 'io', 0.5]], faces: [[0, 'sad']] });
    cam(t, [[w(124) - 0.1, br(4, 6.2, 6.5), br(-5, 3.8, -1.5), 42], [w(130), br(3, 6.0, 5.5), br(-5, 3.8, -1.5), 40]], { ap: 0.25 });
  });
  shot(130, 'because i dont do portals', (t) => {
    brL();
    act(C.benny, t, { pos: br(-6, 2.2, -1.5), yaw: PI / 2, keys: [[0, SIT], [w(132), { from: 'sit', shL: [-1.4, 0, 0.6], elL: [-0.4, 0, 0], shR: [-1.4, 0, -0.6], elR: [-0.4, 0, 0] }, 'io', 0.3]], faces: [[0, 'worried'], [w(133), 'scared']], talk: [[w(130), e(134), 0.6]] });
    cu(t, C.benny, 130, 134, { off: [3.8, 0.0, 1.4], fov: 36 });
  });
  shot(135, 'stuck in a revolving door forty minutes', (t) => {
    warm(RV, [[rv(-5, 11, 6), '#fff0d0', 40, 30], [rv(6, 9, 5), '#ffe0b0', 30, 26], [rv(0, 6, -6), '#ffffff', 20, 20]]); st.tint = '#ffe2b8'; st.sat = 0.55; st.vign = 0.7;
    const sp0 = 1.6 + S(w(142), w(148), t) * 1.8; const a = (t - w(135)) * sp0; P_.rev.rotation.y = a;
    const ang = a + PI / 4; act(C.kid, t, { pos: rv(Math.cos(ang) * 2.0, 0, -Math.sin(ang) * 2.0), yaw: ang + PI, keys: [[0, 'idle']], faces: [[0, 'panic']], walk: { path: [[0, 0], [0, 30]], t0: w(135), t1: w(148) + 2, run: true, noYaw: true } , extra: (tt, p) => ({ ...p, pos: rv(Math.cos(ang) * 2.0, 0, -Math.sin(ang) * 2.0) }) });
    cam(t, [[w(135) - 0.1, rv(0.5, 10.5, 7.5), rv(0, 2.2, 0), 46], [w(149), rv(0.4, 9.8, 6.5), rv(0, 2.2, 0), 46]], { ap: 0.1 });
    if (t > w(146) && t < w(148)) FX.qmark(rv(0, 9.8, 0), t, w(146), 1.4, 7);
  });
  shot(149, 'henderson kid every world needs someone brave', (t) => {
    night([-24, 0, -26], { dark: true, li: 50, key: [-22, 7, -22], ki: 40, keyC: '#ffd28a' });
    act(C.hen, t, { pos: [-24.5, 0, -27], yaw: 0.45, keys: [[0, 'idle'], [w(151), { shR: [-1.2, 0, -0.6], elR: [-0.6, 0, 0] }, 'io', 0.5]], faces: [[0, 'hopeful']], talk: [[w(149), e(154), 0.8]] });
    act(C.benny, t, { pos: [-23.2, 0, -23.8], yaw: PI + 0.3, keys: [[0, 'idle']], faces: [[0, 'worried']] });
    cam(t, [[w(149) - 0.1, [-14.0, 5.2, -25.4], [-23.8, 4.3, -25.4], 48], [w(155), [-14.8, 5.0, -25.4], [-23.8, 4.3, -25.4], 46]], { ap: 0.25 });
  }, false);
  shot(155, 'one day thats you', (t) => {
    night([-24, 0, -26], { dark: true, li: 50, key: [-22, 7, -22], ki: 40, keyC: '#ffd28a' });
    act(C.hen, t, { pos: [-24.5, 0, -27], yaw: 0.45, keys: [[0, 'idle'], [w(157), 'point', 'io', 0.3]], faces: [[0, 'proud']], talk: [[w(155), e(158), 0.8]] });
    cu(t, C.hen, 155, 158, { off: [2.4, -0.2, 3.4], tg: [0, -0.3, 0], fov: 36 });
  }, false);
  // ===== LAST NIGHT =====
  shot(159, 'last night exactly midnight clock', (t) => {
    brL({ moon: 18, ki: 22 });
    act(C.benny, t, { pos: br(-6, 2.25, -3.2), yaw: 0, pitch: 0, keys: [[0, SIT]], faces: [[0, 'sleep']] });
    cam(t, [[w(159) - 0.1, br(4.4, 5.6, 3.0), br(5.0, 3.8, -4.7), 40], [w(164), br(4.7, 4.9, 0.6), br(5.0, 3.8, -4.7), 40, 0, 'lin']], { ap: 0.4 });
  });
  shot(164, 'someone knocked on my door', (t) => {
    inside({ ki: 26, exp: 0.82 });
    act(C.benny, t, { keys: [[0, 'idle']], faces: [[0, 'scared']], walk: { path: [[DOOR[0] - 8, -5], [DOOR[0] - 2.4, -1.6]], t0: w(164), t1: w(169) - 0.1 } });
    cam(t, [[w(164) - 0.1, dr(-10, 5.4, 4), dr(-2, 4.0, -2), 46], [w(169), dr(-9, 5.2, 3), dr(-1.5, 4.0, -2), 44]], { ap: 0.3 });
  });
  const KN = [w(169), w(170), w(171)];
  shot(169, 'knock knock knock', (t) => {
    inside({ ki: 26, exp: 0.82 }); knock(t, KN); for (const tk of KN) kick(t, tk, 0.55, 0.25);
    act(C.benny, t, { pos: dr(-2.4, 0, -1.6), yaw: PI / 2, keys: [[0, 'idle'], [KN[0], 'recoil', 'snap', 0.15]], faces: [[0, 'terror']] });
    cam(t, [[w(169) - 0.1, dr(-7.5, 4.6, 2.5), dr(0, 4.2, -1.5), 44], [w(172), dr(-6.8, 4.5, 1.8), dr(0, 4.2, -1.5), 42, 0, 'lin']], { ap: 0.3 });
  });
  shot(172, 'i looked outside door opens', (t) => {
    inside({ ki: 30, exp: 0.85 }); const k = S(w(172), w(174) + 0.3, t); doorMesh.rotation.y = -1.35 * k;
    act(C.benny, t, { pos: dr(-1.8, 0, -1.4), yaw: PI / 2, keys: [[0, HANDLE], [w(173), 'idle', 'io', 0.5]], faces: [[0, 'scared']], look: [0.3, 0] });
    outside({ b: 28 * k }); WD.lamp(3, dr(-5, 8, 2), '#ffcf8a', 26, 22);
    crowdNight(t, { face: 'neutral' });
    cam(t, [[w(172) - 0.1, dr(-7.5, 5.0, 1.2), dr(4, 4.2, -1.5), 44], [w(175), dr(-6.5, 5.0, 0.8), dr(4, 4.2, -1.5), 44]], { ap: 0.2 });
  }, true);
  shot(175, 'the whole town standing in the snow', (t) => {
    outside(); doorMesh.rotation.y = -1.35;
    crowdNight(t, { face: 'neutral' });
    act(C.benny, t, { pos: dr(-1.0, 0, -1.4), yaw: PI / 2, keys: [[0, 'idle']], faces: [[0, 'scared']] });
    cam(t, [[w(175) - 0.1, dr(-3.2, 6.6, -0.6), dr(12, 4.0, -1.4), 48], [w(183), dr(-2.2, 6.3, -0.9), dr(12, 4.0, -1.4), 44, 0, 'lin']], { ap: 0.15 });
    st.vign = 0.6;
  }, false);
  shot(183, 'their faces glowing blue', (t) => {
    outside({ b: 34 }); doorMesh.rotation.y = -1.35;
    crowdNight(t, { face: 'neutral' });
    const k = S(w(183) - 0.1, e(186) + 0.3, t);
    cam(t, [[w(183) - 0.1, dr(1.0, 4.6, -5.0), dr(10, 4.3, -2.8), 44], [e(186) + 0.3, dr(1.0, 4.6, 1.2), dr(10, 4.3, 1.0), 44, 0, 'lin']], { ap: 0.3 });
    st.vign = 0.6;
  }, false);
  shot(187, 'every single one holding a phone', (t) => {
    outside({ b: 34 }); doorMesh.rotation.y = -1.35;
    crowdNight(t, { face: 'neutral' });
    cam(t, [[w(187) - 0.1, dr(2.6, 2.6, 4.0), dr(10, 3.4, -2.0), 46], [w(193), dr(3.2, 2.2, 3.0), dr(10, 3.4, -2.4), 44, 0, 'lin']], { ap: 0.3 });
  }, false);
  shot(193, 'benny we need you', (t) => {
    outside({ b: 36 }); doorMesh.rotation.y = -1.35;
    crowdNight(t, { face: 'creepy', up: w(193) - 0.15, stare: true });
    hit(w(193), { z: 0.14, sh: 0.8, ca: 1.2, ds: 0.3 });
    cam(t, [[w(193) - 0.1, dr(0.6, 4.8, -1.2), dr(11, 4.4, -1.2), 52], [w(197), dr(2.0, 4.7, -1.2), dr(11, 4.4, -1.2), 46, 0, 'lin']], { ap: 0.25 });
    st.vign = 0.7;
  }, false);
  shot(197, 'mia stepped out of the crowd', (t) => {
    outside({ b: 60 }); doorMesh.rotation.y = -1.35;
    crowdNight(t, { face: 'neutral', up: 0.001 });
    act(C.mia, t, { keys: [[0, 'idle']], faces: [[0, 'hopeful']], walk: { path: [[DOOR[0] + 9.0, -0.2], [DOOR[0] + 4.4, -1.4]], t0: w(197), t1: w(203) } });
    cam(t, [[w(197) - 0.1, dr(-0.5, 4.8, -1.0), dr(7, 3.2, -1.0), 44], [w(204), dr(0.2, 4.6, -1.1), dr(5.5, 3.0, -1.3), 40]], { ap: 0.3 });
  }, false);
  shot(204, 'held out a second phone', (t) => {
    outside({ b: 60, porch: 40 }); doorMesh.rotation.y = -1.35;
    act(C.mia, t, { pos: dr(4.4, 0, -1.4), yaw: -PI / 2, keys: [[0, 'idle'], [w(205), OFFER, 'io', 0.5]], faces: [[0, 'hopeful']] }); const ph = phone(C.mia); ph.rotation.set(-0.3, 0, 0);
    const gp = C.mia.gripWorld('R');
    cam(t, [[w(204) - 0.1, add(gp, [-3.4, 0.9, 1.8]), add(gp, [0.5, -0.1, 0]), 36], [w(210), add(gp, [-2.6, 0.7, 1.3]), add(gp, [0.5, -0.1, 0]), 34, 0, 'lin']], { ap: 0.6 });
  }, false);
  shot(210, 'we saved you a spot', (t) => {
    outside({ b: 60, porch: 45 }); doorMesh.rotation.y = -1.35;
    act(C.mia, t, { pos: dr(4.4, 0, -1.4), yaw: -PI / 2, keys: [[0, OFFER]], faces: [[0, 'happy']], talk: [[w(210), e(214), 0.8]] }); const ph = phone(C.mia); ph.rotation.set(-0.3, 0, 0);
    cu(t, C.mia, 210, 214, { off: [-4.2, 0.3, 0.9], tg: [0, -0.2, 0], fov: 34 });
  }, false);
  shot(215, 'my hands were shaking', (t) => {
    outside({ b: 60, porch: 45 }); doorMesh.rotation.y = -1.35;
    act(C.benny, t, { pos: dr(1.6, 0, -1.4), yaw: PI / 2, keys: [[0, 'phone']], faces: [[0, 'scared']], extra: (tt, p) => ({ ...p, shR: [(p.shR?.[0] || 0) + 0.06 * Math.sin(tt * 37), p.shR?.[1] || 0, p.shR?.[2] || 0] }) }); phone(C.benny);
    const gp = C.benny.gripWorld('R'); kick(t, w(215), 0.2, 2);
    const hb = C.benny.headWorld(); cam(t, [[w(215) - 0.1, add(hb, [3.4, 0.6, 2.2]), add(lerp3(gp, hb, 0.4), [0, 0, 0]), 38], [w(219), add(hb, [3.0, 0.5, 1.8]), lerp3(gp, hb, 0.4), 36, 0, 'lin']], { ap: 0.5 });
  }, false);
  shot(219, 'i pressed play', (t) => {
    outside({ b: 60, porch: 45 }); doorMesh.rotation.y = -1.35;
    act(C.benny, t, { pos: dr(1.6, 0, -1.4), yaw: PI / 2, keys: [[0, 'phone']], faces: [[0, 'worried'], [w(221), 'think']] }); phone(C.benny);
    cu(t, C.benny, 219, 221, { off: [4.0, 0.2, 1.0], fov: 36 });
  }, false);
  shot(222, 'and the portal opened', (t) => {
    outside({ b: 50, porch: 30 }); doorMesh.rotation.y = -1.35; const tp = w(222) + 0.25;
    portalAt(t, dr(7.2, 4.4, -1.4), PI / 2, (t - tp) / 0.6);
    WD.lamp(0, dr(6, 4.4, -1.4), '#b06bff', 140 * S(tp, tp + 0.4, t), 26);
    crowdNight(t, { face: 'shock', up: tp });
    act(C.benny, t, { pos: dr(1.6, 0, -1.4), yaw: PI / 2, keys: [[0, 'phone'], [tp, 'recoil', 'snap', 0.2]], faces: [[0, 'think'], [tp, 'shock']] }); phone(C.benny);
    act(C.mia, t, { pos: dr(3.6, 0, 1.4), yaw: PI, keys: [[0, 'idle'], [tp, 'cheer', 'back', 0.3]], faces: [[0, 'happy'], [tp, 'joy']] });
    hit(tp, { z: 0.16, sh: 1.0, ca: 1.4, ds: 0 }); if (t > tp && t < tp + 0.1) st.flash = 0.8;
    FX.sparkBurst(dr(7.2, 4.4, -1.4), t, tp, 40, 6, 1.0, 61, '#e2b8ff'); FX.sparkBurst(dr(7.2, 4.4, -1.4), t, tp + 0.2, 30, 5, 1.0, 62, '#7fe3ff');
    cam(t, [[w(222) - 0.1, dr(-1.5, 7.8, -2.4), dr(7, 4.6, -0.8), 50], [w(226), dr(-2.2, 8.0, -2.4), dr(7, 4.8, -0.8), 52]], { ap: 0.12 });
  }, false);
  shot(226, 'it wasnt scary at all', (t) => {
    outside({ b: 30, porch: 20 }); doorMesh.rotation.y = -1.35;
    portalAt(t, dr(7.2, 4.4, -1.4), PI / 2, 1); WD.lamp(0, dr(5, 4.4, -1.4), '#b06bff', 45, 26); WD.lamp(1, dr(-2, 5.0, -1.0), '#ffcf8a', 20, 12);
    act(C.benny, t, { pos: dr(1.6, 0, -1.4), yaw: PI / 2, keys: [[0, 'idle']], faces: [[0, 'shock'], [w(228), 'happy']] });
    cu(t, C.benny, 226, 230, { off: [3.6, 0.3, -1.4], fov: 34 });
  }, false);
  shot(231, 'coolest thing ive ever seen', (t) => {
    outside({ b: 30, porch: 20 }); doorMesh.rotation.y = -1.35;
    portalAt(t, dr(7.2, 4.4, -1.4), PI / 2, 1); WD.lamp(0, dr(6, 4.4, -1.4), '#b06bff', 120, 26);
    crowdNight(t, { face: 'joy', up: 0.001 });
    act(C.benny, t, { pos: dr(3.0, 0, -1.4), yaw: PI / 2, keys: [[0, 'cheer']], faces: [[0, 'joy']], extra: (tt, p) => ({ ...p, hy: (p.hy || 0) + 0.4 * Math.abs(Math.sin(tt * 6)) }) });
    act(C.mia, t, { pos: dr(3.4, 0, 1.4), yaw: PI / 2 + 0.4, keys: [[0, 'cheer']], faces: [[0, 'joy']], extra: (tt, p) => ({ ...p, hy: (p.hy || 0) + 0.4 * Math.abs(Math.sin(tt * 6 + 1)) }) });
    for (let i = 0; i < 3; i++) FX.sparkBurst(dr(7.2, 4.4, -1.4), t, w(231) + i * 0.6, 26, 5, 1.0, 70 + i, i % 2 ? '#7fe3ff' : '#e2b8ff');
    const a = (t - w(231)) * 0.25;
    cam(t, [[w(231) - 0.1, dr(2.0, 7.5, 9.5), dr(7, 4.2, -1.4), 50], [w(239), dr(3.0, 8.0, 11.0), dr(7, 4.4, -1.4), 50]], { ap: 0.1 });
  }, false);
  // ===== RESOLUTION: the whole town plays together until sunrise =====
  const RING = () => [[C.benny, 0, 1.0], [C.mia, 2.4, 0.4], [C.hen, -2.6, 0.2], [C.mayor, 4.6, -1.4], [C.mom, -4.8, -1.2], [C.dad, 6.4, -3.4], [C.tyler, -6.6, -3.2], [C.teach, 1, -4.6], [C.folk[0], -3.4, -5.0], [C.folk[1], 4.2, -5.2]];
  const ringPlay = (t, faces = [[0, 'joy']]) => RING().forEach(([r, x, z]) => play(r, t, { pos: [x, 0, z], yaw: Math.atan2(-x * 0.6, -z - 3), faces, extra: (tt) => ({ hy: 0.12 * Math.abs(Math.sin(tt * 4 + x)) }) }));
  shot(239, 'we played until the sun came up', (t) => {
    dawn([0, 0, 0]);
    ringPlay(t);
    cam(t, [[w(239) - 0.1, [-2, 9.5, 16], [0.5, 3.6, -2], 44], [w(246), [-1, 9.0, 13], [0.5, 3.8, -2], 42]], { ap: 0.12 });
  }, false);
  shot(246, 'the whole town together', (t) => {
    dawn([0, 0, 0]);
    ringPlay(t);
    cam(t, [[w(246) - 0.1, [10, 4.5, 6], [0, 4.0, -2.5], 42], [w(250), [8, 4.4, 8], [0, 4.0, -2.5], 42]], { ap: 0.15 });
  }, false);
  shot(250, 'mia high-fived me', (t) => {
    dawn([0, 0, 0]); const th = w(251);
    act(C.benny, t, { pos: [0.4, 0, 1.0], yaw: PI / 2, keys: [[0, 'idle'], [th - 0.3, HIGH5, 'io', 0.25]], faces: [[0, 'joy']] });
    act(C.mia, t, { pos: [2.0, 0, 1.0], yaw: -PI / 2, keys: [[0, 'idle'], [th - 0.3, HIGH5, 'io', 0.25]], faces: [[0, 'joy']], extra: (tt, p) => ({ ...p, hy: (p.hy || 0) + (tt > th - 0.4 && tt < th + 0.3 ? 0.6 : 0) }) });
    FX.sparkBurst([1.2, 6.6, 1.0], t, th, 24, 2.5, 0.8, 80, '#ffd23f'); hit(th, { z: 0.08, sh: 0.4, ca: 0.4, ds: 0 });
    cam(t, [[w(250) - 0.1, [1.2, 5.2, 11.0], [1.2, 4.6, 1.0], 44], [w(253), [1.2, 5.2, 10.0], [1.2, 4.8, 1.0], 44]], { ap: 0.25 });
  }, false);
  shot(253, 'the mayor cried', (t) => {
    dawn([0, 0, 0]);
    act(C.mayor, t, { pos: [4.6, 0, -1.4], yaw: -0.4, keys: [[0, 'phone'], [w(254), { shL: [-1.7, 0, 0.5], elL: [-2.1, 0, 0] }, 'io', 0.4]], faces: [[0, 'sad']] }); phone(C.mayor);
    const hb = C.mayor.headWorld(); for (let i = 0; i < 5; i++) { FX.sparkBurst(C.mayor.headWorld([-0.25, 0.05, 0.6]), t, w(253) + i * 0.25, 2, 0.25, 0.5, 90 + i, '#9fd8ff'); FX.sparkBurst(C.mayor.headWorld([0.25, 0.05, 0.6]), t, w(253) + 0.12 + i * 0.25, 2, 0.25, 0.5, 95 + i, '#9fd8ff'); }
    cu(t, C.mayor, 253, 255, { off: [-1.6, 0.0, 4.0], fov: 34 });
  }, false);
  shot(256, 'henderson finally sold me the milk', (t) => {
    shopL({ ki: 48, exp: 1.05 }); const tg = w(259);
    act(C.hen, t, { pos: sp(0, 0, -2.0), yaw: 0, keys: [[0, 'idle'], [w(257), OFFER, 'io', 0.5]], faces: [[0, 'happy']] });
    act(C.benny, t, { pos: sp(0.8, 0, 2.6), yaw: PI, keys: [[0, 'idle'], [tg, { shL: [-1.5, 0, 0.2], elL: [-0.3, 0, 0] }, 'io', 0.3], [tg + 0.6, 'cheer', 'back', 0.3]], faces: [[0, 'happy'], [tg + 0.5, 'joy']] });
    if (t < tg + 0.4) hold(P_.milk, C.hen, 'R', [0, -0.3, 0.3], [0, 0, 0]); else hold(P_.milk, C.benny, 'L', [0, -0.3, 0.3], [0, 0, 0]);
    cam(t, [[w(256) - 0.1, sp(-11.2, 7.0, 0.4), sp(0.4, 4.6, 0.3), 50], [w(263), sp(-10.6, 6.8, 0.4), sp(0.4, 4.6, 0.3), 50]], { ap: 0.12 });
  });
  // ===== CTA + TWIST =====
  shot(263, 'so now everybody plays even me', (t) => {
    livWarm({ tv: 30 });
    play(C.dad, t, { pos: lv(-3.4, 1.45, -7.0), yaw: 0.1, sit: true, faces: [[0, 'joy']] });
    play(C.mia, t, { pos: lv(-1.1, 1.45, -6.9), yaw: 0, sit: true, faces: [[0, 'joy']] });
    play(C.benny, t, { pos: lv(1.1, 1.45, -6.9), yaw: 0, sit: true, faces: [[0, 'joy']] });
    play(C.mom, t, { pos: lv(3.4, 1.45, -7.0), yaw: -0.1, sit: true, faces: [[0, 'happy']] });
    cam(t, [[w(263) - 0.1, lv(0, 6.0, 9.2), lv(0, 4.0, -6.5), 44], [w(273), lv(0, 5.6, 6.5), lv(0, 4.0, -6.5), 42]], { ap: 0.2 });
  });
  shot(273, 'even me', (t) => {
    livWarm({ tv: 30 });
    play(C.benny, t, { pos: lv(1.1, 1.45, -6.9), yaw: 0, sit: true, faces: [[0, 'joy']] });
    cu(t, C.benny, 273, 274, { off: [0.6, 0.6, 4.4], tg: [0, -0.4, 0], fov: 36 });
  });
  shot(275, 'search conquer the multiverse', (t) => {
    livWarm({ tv: 30 });
    act(C.benny, t, { pos: lv(1.1, 0, -2.5), yaw: 0, keys: [[0, 'idle'], [w(275), { shR: [-1.75, 0, -0.1], elR: [-0.2, 0, 0] }, 'io', 0.4]], faces: [[0, 'happy']], talk: [[w(275), e(280), 0.6]] }); const ph = phone(C.benny); ph.rotation.set(-0.2, 0, 0);
    cam(t, [[w(275) - 0.1, lv(0.8, 5.2, 6.8), lv(1.0, 4.4, -2.5), 40], [w(281), lv(0.8, 5.0, 5.6), lv(1.0, 4.4, -2.5), 40]], { ap: 0.3 });
  });
  shot(281, 'and save a spot for me', (t) => {
    livWarm({ tv: 30 });
    act(C.benny, t, { pos: lv(1.1, 0, -2.5), yaw: 0, keys: [[0, 'idle'], [w(282), 'point', 'io', 0.3]], faces: [[0, 'happy'], [w(284), 'smug']], talk: [[w(281), e(286), 0.7]] });
    cu(t, C.benny, 281, 286, { off: [0.3, 0.1, 4.8], fov: 38 });
  });
  shot(287, 'mom benny dinner', (t) => {
    livWarm({ tv: 30 });
    act(C.mom, t, { pos: lv(-8, 0, 4), yaw: 1.2, keys: [[0, 'idle'], [w(287), 'shout', 'io', 0.25]], faces: [[0, 'shout']], talk: [[w(287), e(288), 1]] });
    play(C.benny, t, { pos: lv(1.1, 1.45, -6.9), yaw: 0, sit: true, faces: [[0, 'joy']] });
    cam(t, [[w(287) - 0.1, lv(-2.0, 5.6, 8.6), lv(-7.5, 4.6, 3.6), 44], [w(289), lv(-2.6, 5.5, 8.0), lv(-7.5, 4.6, 3.6), 42]], { ap: 0.2 });
  });
  shot(289, 'one more world', (t) => {
    livWarm({ tv: 40, exp: 0.88 }); WD.lamp(1, lv(1.1, 4.2, -4.6), BLUEG, 10, 6);
    play(C.benny, t, { pos: lv(1.1, 1.45, -6.9), yaw: 0, sit: true, faces: [[0, 'smug']], noBlink: true });
    const hb = C.benny.headWorld();
    cam(t, [[w(289) - 0.1, add(hb, [0.5, -0.4, 4.4]), add(hb, [0, -0.3, 0]), 36], [T.duration, add(hb, [0.3, -0.35, 2.9]), add(hb, [0, -0.25, 0]), 34, 0, 'lin']], { ap: 0.6 });
    st.vign = 0.55;
  });
}

export function frameState(f) {
  const t = f / 30; st = { time: t }; hits = []; shake = 0; FX.resetFx(); hideAll();
  let k = 0; while (k < SH.length - 1 && t >= start(k + 1)) k++;
  drawGameTex(t);
  SH[k].fn(t);
  WD.townPower(st.townPower ?? 1); WD.sky.position.set(camera.position.x, 0, camera.position.z); WD.stars.position.set(camera.position.x, 0, camera.position.z);
  const indoor = SH[k].indoor;
  WD.updateSnow(t, !indoor); WD.ground.visible = !indoor;
  st.shot = k; st.bloom = st.bloom ?? 0.7; st.grain = st.grain ?? 0.04; st.name = SH[k].name;
  return st;
}

// ---------- captions: single word at a time, coloured by speaker ----------
export function captionChunk(t) {
  let c = -1; for (let i = 0; i < NW; i++) { const s = wS(i) - 0.04, e2 = i + 1 < NW ? Math.min(wS(i + 1) - 0.04, wE(i) + 0.5) : wE(i) + 0.5; if (t >= s && t < e2) c = i; }
  if (c < 0) return null;
  const wd = T.words[c]; const txt = wd.w.replace(/["“”]/g, '').replace(/[.,:;!?]+$/, '').replace(/\.\.\.$/, '').replace(/\.+$/, '').toUpperCase();
  const inR = (a, b) => c >= a && c <= b;
  const title = /^(CONQUER|THE|MULTIVERSE|OMGB044)$/.test(txt) && (inR(5, 9) || inR(268, 278));
  const col = title ? '#C99BFF' : inR(26, 28) || inR(149, 158) ? '#9CFF6A' : inR(42, 49) ? '#7FE3FF' : inR(193, 196) ? '#8FB4FF' : inR(210, 214) ? '#FF9AD5' : inR(287, 288) ? '#FFB0C8' : '#FFE53E';
  const big = /^(EXCEPT|TUESDAY|RE-ELECTED|KNOCK|BLUE|PLAY|OPENED|TOGETHER|MILK|DINNER|CONQUERING|PORTAL)$/.test(txt) || c === 291;
  return { words: [txt], act: 0, k: t - wd.s, k0: t - wd.s + 0.05, big, color: big ? (c === 291 ? '#C99BFF' : '#FF8A1F') : col, y: 0.72 };
}
function label(ctx, txt, x, y, size, fill, rot = 0, s = 1) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.font = `${size}px Lucky`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round'; ctx.lineWidth = size * 0.22; ctx.strokeStyle = '#0b0710'; ctx.strokeText(txt, 0, 0); ctx.fillStyle = fill; ctx.fillText(txt, 0, 0); ctx.restore(); }
function rr(ctx, x, y, w, h, r, fill) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); ctx.fillStyle = fill; ctx.fill(); }
function phoneUI(ctx, W, Hh, t, t0, t1, drawScreen) {
  const kin = easeOut(clamp((t - t0) / 0.3)), kout = S(t1 - 0.2, t1, t); if (kin <= 0 || kout >= 1) return;
  const pw = W * 0.6, ph = W * 1.06, x = (W - pw) / 2, y = Hh * 0.1 + (1 - kin) * Hh * 0.7 + kout * Hh * 0.7;
  ctx.save(); ctx.translate(x + pw / 2, y + ph / 2); ctx.rotate(-0.04 + noise(t * 0.8, 3) * 0.01); ctx.translate(-pw / 2, -ph / 2);
  ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 40; rr(ctx, 0, 0, pw, ph, 64, '#111318'); ctx.shadowBlur = 0;
  ctx.save(); ctx.beginPath(); ctx.roundRect(22, 22, pw - 44, ph - 44, 46); ctx.clip(); drawScreen(ctx, 22, 22, pw - 44, ph - 44, t - t0); ctx.restore();
  rr(ctx, pw / 2 - 70, 34, 140, 30, 15, '#111318');
  ctx.restore();
}
const F = (s, wgt = 700) => `${wgt} ${s}px "DejaVu Sans", Arial`;
export function overlayFx(t) {
  const out = []; const w = wS;
  if (t < 1.3) out.push((ctx, W, Hh) => { const k = 1 - S(1.05, 1.3, t); ctx.save(); ctx.globalAlpha = k; label(ctx, 'EVERYONE PLAYS IT', W / 2, Hh * 0.1, 112, '#FFFFFF', -0.04); label(ctx, 'EXCEPT ME', W / 2, Hh * 0.2, 190, '#C99BFF', -0.04, 1 + 0.04 * Math.sin(t * 9)); ctx.restore(); });
  // the game's title screen on a phone
  out.push((ctx, W, Hh) => phoneUI(ctx, W, Hh, t, w(4) - 0.1, w(10), (c, x, y, sw, sh, dt) => titleArt(c, x, y, sw, sh, t * 2.2)));
  const KN0 = w(169) - 0.05; if (t >= KN0 && t < w(172) - 0.1) { const k = t - KN0; out.push((ctx, W, Hh) => label(ctx, 'KNOCK KNOCK', W / 2, Hh * 0.2, 130, '#FFFFFF', -0.06, back(clamp(k / 0.15)))); }
  // PLAY
  out.push((ctx, W, Hh) => phoneUI(ctx, W, Hh, t, w(219) - 0.1, w(222) + 0.2, (c, x, y, sw, sh, dt) => {
    titleArt(c, x, y, sw, sh, t * 2.2, { py: 0.5 }); const pr = t > w(220) + 0.1 ? 0.9 : 1; const bx = x + sw / 2, by = y + sh * 0.84;
    c.save(); c.translate(bx, by); c.scale(pr, pr); rr(c, -sw * 0.32, -55, sw * 0.64, 110, 55, t > w(220) + 0.1 ? '#2fd36b' : '#3fe37b'); c.font = '64px Lucky'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#ffffff'; c.fillText('PLAY', 0, 6); c.restore();
    if (t > w(220) + 0.1) { const k = clamp((t - w(220) - 0.1) / 0.4); c.strokeStyle = `rgba(255,255,255,${1 - k})`; c.lineWidth = 8; c.beginPath(); c.arc(bx, by, 40 + 140 * k, 0, 7); c.stroke(); }
  }));
  // search for the game (generic search bar; no Roblox UI)
  out.push((ctx, W, Hh) => phoneUI(ctx, W, Hh, t, w(275) - 0.1, w(282), (c, x, y, sw, sh, dt) => {
    c.fillStyle = '#10121a'; c.fillRect(x, y, sw, sh);
    const q = 'Conquer the Multiverse'; const n = Math.min(q.length, Math.floor(dt * 18)); rr(c, x + 24, y + 90, sw - 48, 80, 40, '#262a36');
    c.fillStyle = '#9aa3b5'; c.font = F(30, 700); c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText('🔍', x + 46, y + 132); c.fillStyle = '#ffffff'; c.font = F(32, 700); c.fillText(q.slice(0, n) + (Math.floor(dt * 3) % 2 && n < q.length ? '|' : ''), x + 96, y + 132);
    if (n >= q.length) { const k = clamp((dt - q.length / 18) / 0.3); c.save(); c.globalAlpha = k; const cy = y + 210, ch = sh - 260; c.save(); c.beginPath(); c.roundRect(x + 24, cy, sw - 48, ch, 30); c.clip(); titleArt(c, x + 24, cy, sw - 48, ch, t * 2.2); c.restore(); c.restore(); }
  }));
  return out;
}
