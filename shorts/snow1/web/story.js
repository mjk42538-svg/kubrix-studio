// KUBRIX — SNOW CLONES Part 1 (Benny). "Every snowman wakes up at midnight as an exact copy of whoever built it."
import { THREE, scene, camera, PI, clamp, lerp, ss, S, ramp, easeOut, easeIn, back, spring, noise, hash, lerp3, part, P, plastic, glow, group, mesh, canvasTex } from './core.js';
import * as WD from './world.js';
import { Rig } from './rig.js';
import { act, setEnv, env, blinkAt } from './anim.js';
import * as FX from './fx.js';

let T, wS, wE, NW; const SH = []; let C = {}; let st = {};
const Q = new URLSearchParams(location.search);
const yawTo = (f, t) => Math.atan2(t[0] - f[0], t[2] - f[2]);
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const at = (B) => (x, y, z) => [B[0] + x, B[1] + y, B[2] + z];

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

// ---------- props ----------
const COAL = P('#141418'), STICK = P('#5a3a22'), CARROT = plastic('#ff8a1c', { rough: 0.5 });
function snowman(o = {}) {
  const g = group([0, 0, 0]); const M = WD.SNOW; const glowM = glow('#3fd0ff', 4);
  mesh(new THREE.SphereGeometry(1.9, 28, 20), M, [0, 1.7, 0], g);
  const mid = group([0, 4.3, 0], g); mesh(new THREE.SphereGeometry(1.4, 26, 18), M, [0, 0, 0], mid);
  for (const y of [0.55, 0.05, -0.45]) mesh(new THREE.SphereGeometry(0.13, 10, 8), COAL, [0, y, Math.sqrt(1.4 * 1.4 - y * y) - 0.02], mid);
  const arm = (s) => { const a = group([s * 1.15, 0.35, 0], mid); mesh(new THREE.CylinderGeometry(0.06, 0.09, 2.6, 6), STICK, [s * 1.2, 0, 0], a, [0, 0, PI / 2]); const f = group([s * 2.4, 0, 0], a); mesh(new THREE.CylinderGeometry(0.04, 0.05, 0.7, 5), STICK, [s * 0.15, 0.3, 0], f, [0, 0, -s * 0.6]); mesh(new THREE.CylinderGeometry(0.04, 0.05, 0.6, 5), STICK, [s * 0.2, -0.22, 0], f, [0, 0, s * 0.9]); a.rotation.z = s * 0.45; return a; };
  const armL = arm(1), armR = arm(-1);
  const head = group([0, 6.3, 0], g); mesh(new THREE.SphereGeometry(1.0, 26, 18), M, [0, 0, 0], head);
  const eyes = [-1, 1].map(s => mesh(new THREE.SphereGeometry(0.13, 12, 8), COAL, [s * 0.33, 0.22, 0.9], head));
  mesh(new THREE.ConeGeometry(0.15, 1.0, 12), CARROT, [0, 0.0, 1.4], head, [PI / 2, 0, 0]);
  for (let i = 0; i < 5; i++) { const a = -0.5 + i * 0.25; mesh(new THREE.SphereGeometry(0.07, 8, 6), COAL, [Math.sin(a) * 0.5, -0.38 - Math.cos(a * 2) * 0.06 + 0.06, 0.86], head); }
  if (o.scarf) { const sm = P(o.scarf); mesh(new THREE.TorusGeometry(0.95, 0.24, 10, 26), sm, [0, 5.5, 0], g, [PI / 2, 0, 0]); part(0.5, 1.7, 0.2, sm, [0.55, 4.7, 1.15], 0.08, g, [0.2, 0, 0.12]); }
  if (o.hat) { const hm = P(o.hat); mesh(new THREE.CylinderGeometry(1.0, 1.0, 0.12, 20), hm, [0, 0.82, 0], head); mesh(new THREE.CylinderGeometry(0.62, 0.62, 1.1, 20), hm, [0, 1.4, 0], head); }
  const lights = mesh(new THREE.SphereGeometry(0.1, 6, 4), glowM, [0, 0, 0], head); lights.visible = false;
  g.visible = false;
  return { g, head, armL, armR, eyes, mid, awake(k) { for (const e of eyes) { e.material = k > 0.02 ? glowM : COAL; e.scale.setScalar(1 + 0.3 * k); } glowM.emissiveIntensity = 1.5 + 3 * k; } };
}
function snowRig(base) {
  const r = new Rig({ ...base, skin: '#e9f1fb', shirt: '#f2f7fd', pants: '#e2ebf7', shoes: '#d7e2f1', hairColor: '#f6faff', freckles: false, blush: 0, browCol: '#c9d6e8' });
  mesh(new THREE.ConeGeometry(0.11, 0.75, 10), CARROT, [0, -0.02, 0.98], r.head, [PI / 2, 0, 0]);
  const gm = glow('#7fe3ff', 6); r.eyesG = group([0, 0, 0], r.head); for (const s of [-1, 1]) { const e = mesh(new THREE.SphereGeometry(0.085, 10, 8), gm, [s * 0.27, 0.06, 0.64], r.eyesG); e.castShadow = false; e.scale.set(1, 1.3, 0.4); } r.eyesG.visible = false;
  r.isSnow = true; return r;
}
const BEN = { skin: '#F2C9A0', shirt: '#3FA7D6', pants: '#2F3B57', shoes: '#E0453A', soles: '#ffffff', hair: 'messy', hairColor: '#6B3A22', streak: '#2EE6C9', stripe: '#ffffff', badge: '#FFD23F', freckles: true, blush: 0.45, scale: 0.92, seed: 1 };
const HENO = { skin: '#E8B796', shirt: '#2f7a46', sweater: '#c42b2b', pants: '#5a4632', shoes: '#3a2a20', hair: 'bald', hairColor: '#9a9aa0', mustache: '#9a9aa0', longSleeves: true, scale: 1.05, seed: 2, browCol: '#8a8a90' };
const MAYO = { skin: '#F0C8A8', shirt: '#ffffff', jacket: '#2a2350', tie: '#c42b2b', pants: '#2a2350', shoes: '#111', hair: 'toupee', hairColor: '#e0b040', sideColor: '#c9c9cf', sash: '#d4a017', longSleeves: true, cuffs: '#2a2350', scale: 1.12, seed: 3, mustache: '#c9c9cf' };
const DADO = { skin: '#F2C9A0', shirt: '#7a7f8a', hoodie: true, pocket: '#6a6f7a', pants: '#3a4a6a', shoes: '#eeeeee', hair: 'cap', capColor: '#2e5a8a', hairColor: '#6B3A22', stubble: true, longSleeves: true, scale: 1.08, seed: 5 };

// sets
const DOOR = [600, 0, 0]; const dr = at(DOOR);
const LV = WD.LIV; const lv = (x, y, z) => [LV[0] + x, y, LV[2] + z];
const HEN = WD.HEN; const H = WD.HALL;
const YARD = [-41.5, 0, -9.4];
let SM = [], doorMesh;

export async function setupStory() {
  T = await (await fetch('../work/' + (Q.get('timing') || 'timing_v2.json'))).json();
  try { setEnv(await (await fetch('../work/' + (Q.get('env') || 'env_v2.json'))).json()); } catch (e) { }
  wS = (i) => T.words[Math.min(i, T.words.length - 1)].s; wE = (i) => T.words[Math.min(i, T.words.length - 1)].e; NW = T.words.length;
  C.benny = new Rig(BEN);
  C.sBen = snowRig({ ...BEN, scarf: '#E0453A', stripe: '#dfe8f5', badge: '#dfe8f5', seed: 41 });
  C.hen = new Rig(HENO); C.sHen = snowRig({ ...HENO, sweater: '#f2f7fd', mustache: '#ffffff', seed: 42 });
  C.mayor = new Rig(MAYO); C.sMay = [0, 1, 2, 3, 4, 5].map(i => snowRig({ ...MAYO, shirt: '#f2f7fd', jacket: '#eef4fc', cuffs: '#eef4fc', sideColor: '#ffffff', mustache: '#ffffff', seed: 50 + i }));
  C.dad = new Rig(DADO); C.sDad = snowRig({ ...DADO, pocket: '#e2ebf7', capColor: '#f4f8ff', stubble: false, seed: 43 });
  C.mom = new Rig({ skin: '#F2C9A0', shirt: '#e07a9a', longSleeves: true, pants: '#3a3a5a', shoes: '#f2f2f2', hair: 'bob', hairColor: '#6B3A22', scale: 1.04, seed: 6, browCol: '#5a3020' });
  const SK = ['#F2C9A0', '#C68E6A', '#8D5A3B', '#F5D3B8', '#E2B48C', '#A86F4C'], SHC = ['#f2b630', '#e94f4f', '#7cc24a', '#c3aed6', '#ff8fa3', '#f39c4a'];
  const HAIR = ['bob', 'cap', 'beanie', 'buzz', 'bun', 'beanie'], HC = ['#2b1d14', '#7a4a28', '#e3b04b', '#1a1a1a'];
  C.folkO = []; for (let i = 0; i < 6; i++) C.folkO.push({ skin: SK[i], shirt: SHC[i], pants: ['#2f3b57', '#4b3a2a', '#3d5a80', '#5a4a6a'][i % 4], shoes: '#2a2a2a', hair: HAIR[i], hairColor: HC[i % 4], capColor: ['#e0453a', '#3f6e9e', '#7b2fbe', '#2e8b57'][i % 4], longSleeves: i % 2 === 0, scarf: i % 3 === 0 ? ['#ffd23f', '#5dade2'][i % 2] : null, scale: i >= 4 ? 0.9 : 1, seed: 10 + i });
  C.folk = C.folkO.map(o => new Rig(o));
  C.sFolk = C.folkO.slice(0, 4).map((o, i) => snowRig({ ...o, capColor: '#f4f8ff', seed: 60 + i }));
  C.allR = [C.benny, C.sBen, C.hen, C.sHen, C.mayor, ...C.sMay, C.dad, C.sDad, C.mom, ...C.folk, ...C.sFolk];
  for (const r of C.allR) r.ice = null;
  // snowmen
  for (let i = 0; i < 9; i++) SM.push(snowman({ hat: i % 3 === 1 ? '#1a1a22' : null, scarf: i === 0 ? '#E0453A' : i % 3 === 2 ? '#3f8a5a' : null }));
  // props
  C.shovel = group([0, 0, 0]); { const wood = P('#8a5a3c'); part(0.16, 3.6, 0.16, wood, [0, 0.4, 0], 0.05, C.shovel); part(0.9, 0.12, 0.16, P('#222'), [0, 2.2, 0], 0.04, C.shovel); part(1.3, 0.1, 1.2, plastic('#c0c4cc', { metal: 0.7, rough: 0.3 }), [0, -1.5, 0.35], 0.03, C.shovel, [0.35, 0, 0]); }
  C.ph = [0, 1].map(() => { const p = part(0.5, 0.95, 0.07, plastic('#15161c', { rough: 0.25 }), [0, 0, 0], 0.05); mesh(new THREE.PlaneGeometry(0.44, 0.86), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.2, 1.5, 2.2) }), [0, 0, 0.04], p); p.visible = false; return p; });
  // retitle the plaza arch for December
  { const bt = WD.textTex('SNOW NIGHT', { bg: '#b8202a', color: '#ffffff', size: 150, border: '#ffd35c', bw: 18, w: 1400, h: 260 }); WD.arch.traverse(x => { if (x.isMesh && Array.isArray(x.material)) { for (const k of [4, 5]) { x.material[k] = plastic('#ffffff', { map: bt, emissive: '#ffffff', emissiveMap: bt, ei: 0.35 }); } } }); }
  // DOOR set: wall along z at x=0 (inside x<0 warm, outside x>0 snow)
  { const D = group(DOOR); const inW = P('#9fb7a8'), outW = P('#5f8fc4'), trim = P('#f2efe8');
    part(14, 0.4, 30, plastic('#7a5236', { rough: 0.45 }), [-7, -0.2, -6], 0.02, D).castShadow = false;
    part(30, 0.4, 40, WD.SNOW, [15, -0.15, -6], 0.1, D).castShadow = false;
    for (const [z0, z1] of [[-20, -3.1], [0.1, 1.5]]) { const w = z1 - z0, zc = (z0 + z1) / 2; part(0.3, 12, w, inW, [-0.2, 6, zc], 0.02, D); part(0.3, 12, w, outW, [0.2, 6, zc], 0.02, D); }
    part(0.6, 4.4, 3.2, inW, [0, 9.8, -1.5], 0.02, D); part(0.7, 4.4, 3.2, outW, [0.05, 9.8, -1.5], 0.02, D);
    part(0.8, 0.35, 3.8, trim, [0, 7.75, -1.5], 0.04, D); part(0.8, 7.6, 0.35, trim, [0, 3.8, -3.3], 0.04, D); part(0.8, 7.6, 0.35, trim, [0, 3.8, 0.3], 0.04, D);
    doorMesh = group([0, 0, -3.0], D); part(0.3, 7.4, 2.95, P('#8a3b2e'), [0, 3.7, 1.5], 0.06, doorMesh); for (const s of [-1, 1]) part(0.4, 0.2, 0.2, plastic('#f4c430', { metal: 0.8, rough: 0.2 }), [s * 0.25, 3.6, 2.6], 0.05, doorMesh);
    const pw = part(0.34, 1.4, 1.2, plastic('#a8c8ff', { emissive: '#ffd590', ei: 0.8 }), [0, 5.8, 1.5], 0.04, doorMesh); pw.castShadow = false;
    // porch lamp + snowy bits outside
    const pl = part(0.5, 0.7, 0.5, glow('#ffd28a', 4), [0.6, 8.6, 1.2], 0.08, D); pl.castShadow = false;
    for (let i = 0; i < 16; i++) WD.pine(DOOR[0] + 14 + hash(i) * 16, DOOR[2] - 24 + hash(i + 3) * 30, 1.0 + hash(i + 7) * 0.6);
    // inside: picture frame + lamp
    part(3, 2.4, 0.15, plastic('#ffffff', { map: WD.textTex('HOME', { bg: '#f2d6a0', color: '#7a4a2a', size: 150, w: 512, h: 384 }) }), [-0.45, 7.2, -8], 0.04, D, [0, -PI / 2, 0]);
  }
  buildShots();
  window.shotList = () => SH.map((s, i) => [i, s.name, s.i0, +start(i).toFixed(2)]);
}
function start(i) { return i === 0 ? 0 : wS(SH[i].i0) - 0.07; }
function shot(i0, name, fn) { SH.push({ i0, name, fn }); }
function hideAll() {
  for (const r of C.allR) { r.hide(); if (r.eyesG) { r.eyesG.visible = false; for (const c of r.eyesG.children) c.scale.set(1, 1.3, 0.4); } }
  for (const s of SM) { s.g.visible = false; s.awake(0); s.head.rotation.set(0, 0, 0); s.armL.rotation.set(0, 0, 0.45); s.armR.rotation.set(0, 0, -0.45); s.g.scale.setScalar(1); s.g.rotation.set(0, 0, 0); }
  for (const o of [C.shovel, ...C.ph]) { o.visible = false; if (o.parent !== scene) scene.attach(o); }
  doorMesh.rotation.set(0, 0, 0); doorMesh.position.x = 0;
}
function hold(obj, rig, side = 'R', pos = [0, 0, 0], rot = [0, 0, 0]) { const g = (side === 'R' ? rig.R : rig.L).grip; if (obj.parent !== g) g.add(obj); obj.position.set(...pos); obj.rotation.set(...rot); obj.scale.setScalar(1 / rig.sc); obj.visible = true; }
const sm = (i, pos, yaw = 0, awake = 0) => { const s = SM[i]; s.g.visible = true; s.g.position.set(...pos); s.g.rotation.y = yaw; s.awake(awake); return s; };
const eyesOn = (r, on = true) => { r.eyesG.visible = on; };
const SITP = { from: 'sit' };
const WAVE = (tt, t0, p) => (tt > t0 ? { ...p, shR: [-0.3, 0, -2.5], elR: [-0.5 + Math.sin((tt - t0) * 13) * 0.45, 0, 0] } : p);

function buildShots() {
  const w = wS, e = wE;
  // ===== HOOK: snow-Benny wakes =====
  shot(0, 'hook snow clone eyes', (t) => {
    night(DOOR, { key: dr(6, 7, 4), ki: 40, keyC: '#ffd9b0', rim: dr(1, 6, -5), ri: 50 });
    const op = 0.55 + 0.45 * S(0.05, 0.35, t);
    act(C.sBen, t, { pos: dr(3.2, 0, -1.4), yaw: -PI / 2 + 1.2, keys: [[0, 'idle']], faces: [[0, 'creepy']], look: [0, 0], noBlink: true, extra: (tt, p) => ({ ...p, neck: add(p.neck || [0, 0, 0], [0.05, 0.25 - 0.25 * S(0.1, 0.9, tt), 0]) }) });
    eyesOn(C.sBen, op > 0.02); for (const c of C.sBen.eyesG.children) c.scale.set(0.6 + 0.6 * op, 0.8 + 0.7 * op, 0.4);
    hit(0.12, { z: 0.2, sh: 1.1, ds: 0.3, ca: 1.6 });
    const hb = C.sBen.headWorld();
    cam(t, [[0, add(hb, [-1.5, 0.3, 4.4]), hb, 38], [w(3), add(hb, [-1.2, 0.1, 3.4]), hb, 38, 0, 'lin']], { ap: 0.9 });
    st.vign = 0.55;
  });
  const STREET = [[-37, -9.8], [-51, -9.8], [-65, -9.8], [-30, 9.8], [-44, 9.8], [-58, 9.8], [-72, -9.8]];
  shot(3, 'street of snowmen wake', (t) => {
    night([-48, 0, 0], { dark: true, key: [-44, 9, 0], ki: 30 });
    const tw = w(8);
    STREET.forEach(([x, z], i) => { const s = sm(i + 1, [x, 0, z], z < 0 ? 0 : PI, S(tw + i * 0.06, tw + i * 0.06 + 0.15, t)); });
    hit(tw, { z: 0.16, sh: 0.7, ds: 0.4, ca: 1.0 });
    cam(t, [[w(3) - 0.1, [-31, 3.4, 2.5], [-62, 4.0, -9.8], 42, 0.04], [w(9), [-34, 3.9, 1.5], [-62, 4.4, -9.8], 42, 0.0]], { ap: 0.12 });
  });
  shot(9, 'poof copy of builder', (t) => {
    night([-37, 0, -8], { key: [-33, 7, -3], ki: 35, keyC: '#ffe0c0' });
    const tp = w(11);
    if (t < tp + 0.12) sm(1, [-37, 0, -9.8], 0, 1);
    else { act(C.sFolk[0], t, { pos: [-37, 0, -9.8], yaw: 0.5, keys: [[0, 'idle'], [tp + 0.3, WAVE({}, 0, {}) && { shR: [-0.3, 0, -2.5], elR: [-0.5, 0, 0] }, 'back', 0.3]], faces: [[0, 'creepy']], noBlink: true, extra: (tt, p) => WAVE(tt, tp + 0.4, p) }); eyesOn(C.sFolk[0]); }
    FX.poof([-37, 3.5, -9.8], t, tp, 1.2, 3, 0.55);
    act(C.folk[0], t, { pos: [-33.4, 0, -8.4], yaw: -1.1, keys: [[0, 'idle'], [tp + 0.1, 'recoil', 'snap', 0.25]], faces: [[0, 'proud'], [tp + 0.1, 'shock']] });
    hit(tp, { z: 0.15, sh: 0.8, ds: 0.3, ca: 1.0 });
    cam(t, [[w(9) - 0.1, [-28.5, 5.2, 3.5], [-35.8, 3.8, -9.2], 46], [w(17), [-29.5, 5.0, 2.0], [-35.8, 3.8, -9.2], 46]], { ap: 0.3 });
  });
  shot(17, 'Im Benny Im eleven', (t) => {
    night([-46, 0, -2], { key: [-43, 6, 3], ki: 35, keyC: '#ffe0c0', rim: [-49, 7, -6], ri: 40, rimC: '#7fa8ff' });
    act(C.benny, t, { pos: [-46, 0, -2], yaw: 0.1, keys: [[0, 'idle'], [w(17), { shR: [-0.2, 0, -2.4], elR: [-0.6, 0, 0] }, 'back', 0.3], [w(20), 'idle', 'io', 0.3]], faces: [[0, 'happy'], [w(19), 'joy']], talk: [[w(17), e(20), 0.8]], extra: (tt, p) => (tt > w(17) && tt < w(20) ? { ...p, elR: [-0.5 + Math.sin(tt * 14) * 0.3, 0, 0] } : p) });
    cam(t, [[w(17) - 0.1, [-45.6, 4.8, 4.2], [-46, 4.6, -2], 40], [w(21), [-45.7, 4.8, 3.4], [-46, 4.6, -2], 40]], { ap: 0.5 });
  });
  shot(21, 'whole street building', (t) => {
    night([-52, 0, -4], { key: [-50, 8, 2], ki: 30 });
    [[-51, -9.8, 1], [-65, -9.8, 2], [-44, 9.8, 4]].forEach(([x, z, si], j) => { sm(si, [x, 0, z], z < 0 ? 0 : PI, 0); const pos = [x + 2.6, 0, z + (z < 0 ? 1.4 : -1.4)]; act(C.folk[j + 1], t, { pos, yaw: yawTo(pos, [x, 0, z]), keys: [[0, { from: 'crouch', shR: [-1.3, 0, -0.3], elR: [-0.4 + Math.sin(t * 9 + j) * 0.35, 0, 0], shL: [-1.2, 0, 0.3], elL: [-0.4 + Math.cos(t * 9 + j) * 0.35, 0, 0] }]], faces: [[0, 'happy']] }); });
    cam(t, [[w(21) - 0.1, [-43, 6.5, 3.5], [-50.5, 3, -9.5], 44], [w(28), [-44, 6, 2], [-50.5, 3, -9.5], 44]], { ap: 0.3 });
  });
  // ===== HENDERSON =====
  const hen = (x, z) => [HEN[0] + x, 0, HEN[2] + z]; const hen3 = (x, y, z) => [HEN[0] + x, y, HEN[2] + z];
  const henBase = () => { night(HEN, { key: [HEN[0] + 5, 6, HEN[2] + 7], ki: 35, keyC: '#ffd9b0', rim: [HEN[0] - 3, 7, HEN[2] - 4], ri: 40 }); WD.lamp(1, [HEN[0] + 4, 3.6, -32.6], '#ffb35c', 30, 14); };
  shot(28, 'snow henderson steals shovel', (t) => {
    henBase(); const ts = w(33);
    act(C.sHen, t, { pos: hen(2.5, 0), yaw: -0.3, keys: [[0, 'idle'], [ts - 0.1, 'shovel', 'out', 0.25]], faces: [[0, 'creepy'], [ts, 'smug']], noBlink: true, pitch: -0.25 * (1 - S(w(29), w(31), t)), extra: (tt, p) => ({ ...p, hy: (p.hy || 0) - 1.2 * (1 - S(w(29), w(31) + 0.1, tt)) }) }); eyesOn(C.sHen);
    act(C.hen, t, { pos: hen(-2.2, 1.0), yaw: 0.9, keys: [[0, 'shovel'], [ts, 'recoil', 'snap', 0.25]], faces: [[0, 'neutral'], [w(30), 'shock']] });
    if (t < ts) hold(C.shovel, C.hen, 'R', [0, -0.2, 0], [1.2, 0, 0]); else hold(C.shovel, C.sHen, 'R', [0, -0.2, 0], [1.2, 0, 0]);
    hit(ts, { z: 0.14, sh: 0.7, ds: 0.3, ca: 0.8 });
    cam(t, [[w(28) - 0.1, hen3(7.5, 5.5, 10), hen3(0.3, 3.6, 0.5), 46], [w(36), hen3(6.5, 5.2, 8.5), hen3(0.3, 3.8, 0.5), 46]], { ap: 0.35 });
  });
  shot(36, 'snow henderson shovels fast', (t) => {
    henBase(); const ph = (t - w(36)) * 11;
    act(C.sHen, t, { pos: lerp3(hen(2.5, 0), hen(2.5, 3), (t - w(36)) / 2.5), yaw: 0.2, keys: [[0, 'shovel']], faces: [[0, 'joy']], noBlink: true, extra: (tt, p) => ({ ...p, waist: [0.25 + 0.3 * Math.max(0, Math.sin(ph)), Math.sin(ph) * 0.2, 0] }) }); eyesOn(C.sHen);
    hold(C.shovel, C.sHen, 'R', [0, -0.2, 0], [1.2, 0, 0]);
    for (let k = 0; k < 4; k++) FX.sparkBurst(C.sHen.headWorld([-1.5, -3.5, 1.5]), t, w(36) + k * 0.4, 14, 2.5, 0.6, 5 + k, '#ffffff');
    const hb = C.sHen.headWorld([0, -1.5, 0]);
    cam(t, [[w(36) - 0.1, add(hb, [5.5, 1.0, 2.5]), hb, 44], [w(40), add(hb, [5, 0.5, 3.5]), hb, 44]], { ap: 0.45 });
  });
  shot(40, 'better than him', (t) => {
    henBase();
    act(C.hen, t, { pos: hen(-2.2, 1.0), yaw: 0.9, keys: [[0, 'cross']], faces: [[0, 'deadpan']], look: [0.4, 0] });
    hit(w(40), { z: 0.1, sh: 0.3, ds: 0.2, ca: 0.4 });
    const hb = C.hen.headWorld(); cam(t, [[w(40) - 0.1, add(hb, [3.0, 0.1, 2.6]), hb, 38], [w(43), add(hb, [2.7, 0.1, 2.2]), hb, 38]], { ap: 0.7 });
  });
  // ===== MAYOR =====
  const ROW = [-9, -6, -3, 3, 6, 9];
  const hallBase = () => night([H[0], 0, H[2] + 6], { key: [H[0] - 4, 9, H[2] + 9], ki: 70, keyC: '#ffe6c8', rim: [H[0] + 5, 8, H[2] - 5], ri: 50, rimC: '#9fb8ff' });
  shot(43, 'mayor built six snowmen', (t) => {
    hallBase();
    act(C.mayor, t, { pos: H, yaw: 0, keys: [[0, 'podium'], [w(45), { shR: [-0.3, 0, -2.5], elR: [-0.3, 0, 0] }, 'back', 0.3]], faces: [[0, 'proud']], talk: [[w(43), e(46), 0.8]] });
    ROW.forEach((x, i) => { if (S(w(44) + i * 0.08, w(44) + i * 0.08 + 0.2, t) > 0) { const s = sm(1 + (i % 7), [H[0] + x, 0, H[2] - 0.5], 0, 0); s.g.scale.setScalar(back(S(w(44) + i * 0.08, w(44) + i * 0.08 + 0.3, t))); s.g.visible = true; } });
    if (t > w(44)) { const s = SM[8]; s.g.visible = false; }
    hit(w(46), { z: 0.15, sh: 0.6, ds: 0.2, ca: 0.8 });
    cam(t, [[w(43) - 0.1, [H[0], 7.5, H[2] + 16], [H[0], 5, H[2]], 52], [w(47), [H[0], 7, H[2] + 13.5], [H[0], 5, H[2]], 52]], { ap: 0.2 });
  });
  shot(47, 'seven mayors speeches', (t) => {
    hallBase();
    const POINTCH = { shR: [-1.45, -0.6, -0.75], elR: [-0.1, 0, 0] };
    act(C.mayor, t, { pos: H, yaw: 0, keys: [[0, 'podium']], faces: [[0, 'angry']], talk: [[w(47), e(58), 1]] });
    ROW.forEach((x, i) => { const r = C.sMay[i]; act(r, t, { pos: [H[0] + x, 0, H[2] - 0.5], yaw: -x * 0.03, keys: [[0, 'idle'], [w(48) + i * 0.05, i % 2 ? POINTCH : 'present', 'back', 0.3], [w(53) + i * 0.07, i % 2 ? 'present' : POINTCH, 'io', 0.3]], faces: [[0, i % 2 ? 'proud' : 'happy']], talk: [[w(47), e(58), 1]], noBlink: true }); eyesOn(r); FX.poof([H[0] + x, 3.5, H[2] - 0.5], t, w(47) - 0.07 + i * 0.03, 1.1, i, 0.5); });
    [[-12.5, 8, 0], [-11.5, 12, 1], [11.5, 8, 2], [12.5, 12, 3]].forEach(([x, z, i]) => { const pos = [H[0] + x, 0, H[2] + z]; act(C.folk[i], t, { pos, yaw: yawTo(pos, H), keys: [[0, i % 2 ? 'headHands' : 'cheeks']], faces: [[0, i % 2 ? 'panic' : 'confused']] }); });
    hit(w(50), { z: 0.18, sh: 0.8, ds: 0.3, ca: 1.0 });
    cam(t, [[w(47) - 0.1, [H[0] + 2, 12, H[2] + 21], [H[0], 4.6, H[2]], 50], [w(59), [H[0] - 2, 11, H[2] + 18], [H[0], 4.8, H[2]], 50]], { ap: 0.2 });
  });
  // ===== DAD =====
  const livBase = () => { warm(LV, [[lv(-8, 6.5, -8), '#ffcf8a', 30, 25], [lv(0, 5, 9), '#7fb2ff', 22, 20], [lv(4, 12, 2), '#ffe6c4', 14, 30]]); WD.sky.visible = true; WD.stars.visible = true; st.exposure = 0.88; };
  const DADSIT = { from: 'sit', ikR: { t: [-0.3, 4.2, 1.6], k: 1, pole: [1, -0.8, 0] }, neck: [0.3, 0, 0] };
  const dads = (t, o = {}) => {
    act(C.dad, t, { pos: lv(2.0, 1.55, -7.0), yaw: 0, keys: [[0, DADSIT], ...(o.k1 || [])], faces: o.f1 || [[0, 'deadpan']], look: o.l1 || [0, -0.5] }); hold(C.ph[0], C.dad, 'R', [0, 0.05, 0.05], [-1.2, PI, 0]);
    act(C.sDad, t, { pos: lv(-2.0, 1.55, -7.0), yaw: 0, keys: [[0, DADSIT], ...(o.k2 || [])], faces: o.f2 || [[0, 'deadpan']], look: o.l2 || [0, -0.5], noBlink: true }); hold(C.ph[1], C.sDad, 'R', [0, 0.05, 0.05], [-1.2, PI, 0]);
  };
  shot(59, 'dad and snow dad on couch', (t) => {
    livBase(); dads(t);
    cam(t, [[w(59) - 0.1, lv(3, 6.6, 6), lv(0, 4, -7), 46], [w(69), lv(1.5, 6.0, 3.6), lv(0, 4.2, -7), 46]], { ap: 0.3 });
  });
  shot(69, 'which dad is real', (t) => {
    livBase(); const tl = w(72);
    dads(t, { k1: [[tl, { neck: [0, 0, 0] }, 'io', 0.3]], k2: [[tl + 0.05, { neck: [0, 0, 0] }, 'io', 0.3]], l1: [0, 0.2], l2: [0, 0.2] });
    hit(w(76), { z: 0.12, sh: 0.4, ds: 0.2, ca: 0.6 });
    cam(t, [[w(69) - 0.1, lv(0, 6.4, 5.5), lv(0, 5.6, -7), 50], [w(77), lv(0, 6.3, 4.2), lv(0, 5.6, -7), 50]], { ap: 0.25 });
  });
  // ===== EVERYONE / EXCEPT ME =====
  shot(77, 'everyone got a snow clone', (t) => {
    night([0, 0, -18], { key: [0, 12, -8], ki: 50, keyC: '#d0e2ff' });
    [[-7, -16], [-2.5, -20], [2.5, -17], [7, -21]].forEach(([x, z], i) => { const a = [x - 1.2, 0, z], b = [x + 1.2, 0, z]; act(C.folk[i], t, { pos: a, yaw: 0.3, keys: [[0, 'idle'], [w(77) + i * 0.06, 'cheer', 'back', 0.35]], faces: [[0, 'joy']] }); act(C.sFolk[i], t, { pos: b, yaw: -0.3, keys: [[0, 'idle'], [w(77) + i * 0.06 + 0.1, 'cheer', 'back', 0.35]], faces: [[0, 'joy']], noBlink: true }); eyesOn(C.sFolk[i]); });
    act(C.hen, t, { pos: [-10, 0, -23], yaw: 0.4, keys: [[0, 'cross']], faces: [[0, 'deadpan']] }); act(C.sHen, t, { pos: [-12.5, 0, -24], yaw: 0.4, keys: [[0, 'shovel']], faces: [[0, 'joy']], noBlink: true }); eyesOn(C.sHen); hold(C.shovel, C.sHen, 'R', [0, -0.2, 0], [1.2, 0, 0]);
    cam(t, [[w(77) - 0.1, [0, 5.5, -9], [0, 3, -19], 52], [w(82), [0, 17, -7], [0, 0, -19], 52, 0, 'out']], { ap: 0.15 });
  });
  shot(82, 'except me alone', (t) => {
    night([-46, 0, -1], { dark: true, key: [-43, 6, 3], ki: 22, keyC: '#ffe0c0', li: 45 });
    act(C.benny, t, { pos: [-46, 0, -1], yaw: 0.15, keys: [[0, 'idle'], [w(84), 'cross', 'io', 0.35], [w(88) - 0.1, { from: 'cross', neck: [0, -0.4, 0] }, 'snap', 0.25]], faces: [[0, 'sad'], [w(84), 'deadpan'], [w(88), 'angry']], talk: [[w(84), e(88), 0.7]] });
    hit(w(88), { z: 0.15, sh: 0.6, ds: 0.3, ca: 0.8 });
    const hb = C.benny.headWorld();
    cam(t, [[w(82) - 0.1, add(hb, [0, 3, 12]), add(hb, [0, -1, 0]), 44], [w(89), add(hb, [0.5, 0.2, 4.2]), hb, 40]], { ap: 0.45 });
    st.vign = 0.5;
  });
  // ===== FRONT YARD =====
  shot(89, 'snowman in my front yard', (t) => {
    night([-44, 0, -6], { dark: true, key: [-40, 7, -3], ki: 30, keyC: '#cfe0ff', rim: [-42, 6, -13], ri: 25 });
    sm(0, YARD, 0.25, 0);
    act(C.benny, t, { keys: [[0, 'idle']], faces: [[0, 'neutral'], [w(94), 'suspicious']], walk: { path: [[-47.5, 3], [-46, -3.4]], t0: w(89) - 0.3, t1: w(93) } });
    cam(t, [[w(89) - 0.1, [-48.5, 5.5, 8.5], [-43, 3.8, -8], 46], [w(99), [-47.6, 5.4, 1.5], [-42, 4.6, -9], 44]], { ap: 0.3 });
  });
  shot(99, 'wearing MY red scarf', (t) => {
    night([-41, 0, -9], { dark: true, key: [-38, 7, -4], ki: 40, keyC: '#ffd9b0', rim: [-44, 7, -13], ri: 25 });
    sm(0, YARD, 0.25, 0);
    const tg = [YARD[0] + 0.1, 5.3, YARD[2] + 0.6];
    hit(w(102), { z: 0.2, sh: 0.9, ds: 0.4, ca: 1.2, hold: true });
    cam(t, [[w(99) - 0.1, add(tg, [2.0, 1.4, 5.5]), tg, 40], [w(103), add(tg, [1.0, 0.6, 3.6]), tg, 40, 0, 'in']], { ap: 0.6 });
  });
  // ===== MIDNIGHT AT THE WINDOW =====
  const SNP = lv(9, 0, -17); const winBase = (t, glowK = 0) => { livBase(); WD.lamp(3, lv(9, 7, -13), '#7fe3ff', 20 + 40 * glowK, 14); };
  shot(103, 'window midnight eyes open', (t) => {
    const to = w(106); const k = S(to, to + 0.25, t); winBase(t, k);
    const s = sm(0, SNP, 0, k); s.head.rotation.y = 1.2;
    act(C.benny, t, { pos: lv(8.6, 0, -6.2), yaw: PI, keys: [[0, 'cheeks']], faces: [[0, 'scared']] });
    hit(to, { z: 0.2, sh: 0.8, ds: 0.3, ca: 1.4 });
    cam(t, [[w(103) - 0.1, lv(6.6, 6.4, -1.4), lv(9, 6.6, -16), 38], [w(108), lv(7.2, 6.6, -3.0), lv(9, 6.8, -16), 34]], { ap: 0.35, focus: 13 });
  });
  shot(108, 'head turns looks at me', (t) => {
    winBase(t, 1); const s = sm(0, SNP, 0, 1); s.head.rotation.y = 1.2 * (1 - S(w(109), w(112), t)); s.head.rotation.x = -0.08 * S(w(113), w(116), t);
    hit(w(115), { z: 0.22, sh: 1.0, ds: 0.4, ca: 1.6, hold: true });
    const hb = [SNP[0], 6.45, SNP[2]];
    cam(t, [[w(108) - 0.1, add(hb, [0.6, 0.3, 6.5]), hb, 36], [w(117), add(hb, [0.1, 0.3, 4.3]), hb, 36, 0, 'in']], { ap: 0.7, hand: 0.03 });
    st.vign = 0.55;
  });
  shot(117, 'it waved', (t) => {
    winBase(t, 1); const s = sm(0, SNP, 0, 1); const k = S(w(117), w(118), t); s.armL.rotation.z = 0.45 + 1.4 * k + Math.sin((t - w(117)) * 12) * 0.35 * k;
    act(C.benny, t, { pos: lv(8.6, 0, -6.2), yaw: PI, keys: [[0, 'cheeks']], faces: [[0, 'terror']] });
    cam(t, [[w(117) - 0.1, lv(7.4, 6.2, -2.4), lv(9, 6.0, -16), 40], [w(120), lv(7.6, 6.2, -3.0), lv(9, 6.0, -16), 40]], { ap: 0.3, focus: 13 });
  });
  shot(120, 'benny mirrors the wave', (t) => {
    winBase(t, 1); sm(0, SNP, 0, 1);
    act(C.benny, t, { pos: lv(8.6, 0, -6.2), yaw: PI, keys: [[0, 'idle'], [w(120), { shR: [-0.3, 0, -2.5], elR: [-0.5, 0, 0] }, 'io', 0.5]], faces: [[0, 'terror']], extra: (tt, p) => WAVE(tt, w(121), p) });
    const hb = C.benny.headWorld();
    cam(t, [[w(120) - 0.1, add(hb, [-0.6, 0.2, -3.6]), add(hb, [0, -0.4, 0]), 44], [w(125), add(hb, [-0.4, 0.1, -3.0]), add(hb, [0, -0.4, 0]), 44]], { ap: 0.5 });
  });
  // ===== MOM =====
  const MOMP = lv(-6, 0, -1);
  shot(125, 'ran to mom shout', (t) => {
    livBase();
    act(C.mom, t, { pos: MOMP, yaw: PI / 2, keys: [[0, 'cross'], [w(130), 'idle', 'io', 0.3]], faces: [[0, 'neutral'], [w(130), 'shock']] });
    act(C.benny, t, { keys: [[0, 'idle'], [w(130), 'shout', 'back', 0.25]], faces: [[0, 'panic'], [w(130), 'shout']], talk: [[w(130), e(136), 1.2]], walk: { path: [[LV[0] + 8, -4], [LV[0] - 2.4, -1]], t0: w(125) - 0.1, t1: w(129) + 0.2, run: true } });
    hit(w(130), { z: 0.15, sh: 0.6, ds: 0.2, ca: 0.8 });
    cam(t, [[w(125) - 0.1, lv(0, 6.5, 8.6), lv(4, 4.2, -2), 50], [w(130), lv(-4.2, 6.4, 8.6), lv(-4.2, 4.8, -1), 60], [w(137), lv(-4.2, 6.2, 8.2), lv(-4.2, 4.8, -1), 60]], { ap: 0.35 });
  });
  shot(137, 'mom weirdest look', (t) => {
    livBase();
    act(C.mom, t, { pos: MOMP, yaw: PI / 2, keys: [[0, 'idle']], faces: [[0, 'confused']], extra: (tt, p) => ({ ...p, neck: add(p.neck || [0, 0, 0], [0, 0, 0.18 * S(w(138), w(140), tt)]) }) });
    const hb = C.mom.headWorld(); cam(t, [[w(137) - 0.1, add(hb, [3.4, -0.2, 0.6]), hb, 36], [w(143), add(hb, [2.8, -0.2, 0.5]), hb, 36]], { ap: 0.65 });
  });
  shot(143, 'mom YOU did last winter', (t) => {
    livBase();
    act(C.mom, t, { pos: MOMP, yaw: PI / 2, keys: [[0, 'idle'], [w(144), 'point', 'back', 0.3]], faces: [[0, 'worried'], [w(146), 'sad']], talk: [[w(143), e(147), 0.8]] });
    act(C.benny, t, { pos: lv(-2.4, 0, -1), yaw: -PI / 2, keys: [[0, 'idle']], faces: [[0, 'shock']] });
    hit(w(144), { z: 0.2, sh: 0.9, ds: 0.4, ca: 1.3 });
    cam(t, [[w(143) - 0.1, lv(-4.0, 6.4, 8.6), lv(-4.2, 4.8, -1), 60], [w(148), lv(-4.0, 6.2, 8.2), lv(-4.2, 4.8, -1), 60]], { ap: 0.35 });
  });
  shot(148, 'i dont remember', (t) => {
    livBase();
    act(C.benny, t, { pos: lv(-2.4, 0, -1), yaw: -PI / 2 + 0.5, keys: [[0, 'idle'], [w(149), 'headHands', 'back', 0.35]], faces: [[0, 'worried'], [w(150), 'panic']], talk: [[w(148), e(155), 0.8]] });
    const hb = C.benny.headWorld();
    cam(t, [[w(148) - 0.1, add(hb, [-4.0, 0.6, 2.4]), hb, 40, 0.05], [w(156), add(hb, [-3.0, 0.2, 1.8]), hb, 40, -0.05]], { ap: 0.5 });
    st.desat = Math.max(st.desat || 0, 0.35 * S(w(152), w(155), t)); st.vign = 0.55;
  });
  // ===== THE KNOCK =====
  const inside = () => warm(DOOR, [[dr(-6, 9, -4), '#ffcf8a', 40, 30], [dr(-3, 6, 3), '#ffe6c4', 20, 20], [dr(3, 8, -1.5), '#7fe3ff', 25, 14]]);
  const knock = (t) => { let k = 0; for (const tk of [w(158), w(158) + 0.28, w(159) + 0.2]) { const d = t - tk; if (d >= 0 && d < 0.2) k = Math.max(k, 1 - d / 0.2); } doorMesh.position.x = -0.07 * k; return k; };
  shot(156, 'knock on the door', (t) => {
    inside(); knock(t);
    for (const tk of [w(158), w(158) + 0.28, w(159) + 0.2]) kick(t, tk, 0.6, 0.25);
    act(C.benny, t, { pos: dr(-4.2, 0, -4.6), yaw: 0.9, keys: [[0, 'idle'], [w(158), 'recoil', 'snap', 0.25]], faces: [[0, 'worried'], [w(158), 'terror']] });
    act(C.mom, t, { pos: dr(-6.4, 0, -6.6), yaw: 1.0, keys: [[0, 'cheeks']], faces: [[0, 'scared']] });
    cam(t, [[w(156) - 0.1, dr(-12, 5.6, 5), dr(-1.5, 4.0, -2.5), 50], [w(162), dr(-10, 5.0, 3.5), dr(-1.5, 4.0, -2.5), 48]], { ap: 0.3 });
  });
  shot(162, 'outside: a voice, my voice', (t) => {
    night(DOOR, { dark: true, key: dr(5, 8.6, 1), ki: 40, keyC: '#ffd28a', rim: dr(8, 6, -6), ri: 30 });
    act(C.sBen, t, { pos: dr(2.4, 0, -1.4), yaw: -PI / 2, keys: [[0, 'idle']], faces: [[0, 'creepy']], noBlink: true, extra: (tt, p) => ({ ...p, neck: add(p.neck || [0, 0, 0], [0, -0.9 * S(w(165), w(166) + 0.2, tt), 0]) }) }); eyesOn(C.sBen);
    cam(t, [[w(162) - 0.1, dr(11, 5.0, 4), dr(2.4, 4.2, -1.4), 42], [w(168), dr(8.5, 4.8, 1.4), dr(2.4, 4.6, -1.4), 40]], { ap: 0.35 });
  });
  shot(168, 'let me in CU', (t) => {
    night(DOOR, { dark: true, key: dr(5, 8.6, 1), ki: 45, keyC: '#ffd28a', rim: dr(6, 6, -6), ri: 30 });
    act(C.sBen, t, { pos: dr(2.4, 0, -1.4), yaw: -PI / 2 + 0.9, keys: [[0, 'idle']], faces: [[0, 'whisper'], [w(171), 'smug']], talk: [[w(168), e(174), 0.7]], noBlink: true }); eyesOn(C.sBen);
    const hb = C.sBen.headWorld();
    hit(w(173), { z: 0.15, sh: 0.5, ds: 0.3, ca: 1.0 });
    cam(t, [[w(168) - 0.1, add(hb, [-1.4, 0.3, 4.4]), hb, 38], [w(175), add(hb, [-1.2, 0.1, 3.4]), hb, 38, 0, 'lin']], { ap: 0.8 });
    st.vign = 0.55;
  });
  shot(175, 'cutaway: which Benny is real', (t) => {
    night(DOOR, { dark: true, key: dr(5, 8.6, 1), ki: 35, keyC: '#ffd28a', rim: dr(6, 6, -6), ri: 25, li: 0 });
    WD.lamp(0, dr(-5, 8, -2), '#ffcf8a', 45, 22); WD.lamp(1, dr(-2, 5, 4), '#ffe6c4', 20, 16);
    const tf = w(186);
    act(C.benny, t, { pos: dr(-2.6, 0, -1.4), yaw: PI / 2, keys: [[0, 'cheeks']], faces: [[0, 'terror']] });
    act(C.sBen, t, { pos: dr(2.6, 0, -1.4), yaw: -PI / 2, keys: [[0, 'idle']], faces: [[0, 'creepy'], [tf, 'smug']], noBlink: true, extra: (tt, p) => ({ ...p, neck: add(p.neck || [0, 0, 0], [0, -1.3 * S(tf, tf + 0.35, tt), 0]) }) }); eyesOn(C.sBen); for (const c of C.sBen.eyesG.children) c.scale.set(1 + 0.6 * S(tf, tf + 0.3, t), 1.3 + 0.8 * S(tf, tf + 0.3, t), 0.4);
    hit(tf + 0.1, { z: 0.18, sh: 0.8, ds: 0.3, ca: 1.4, hold: true });
    cam(t, [[w(175) - 0.1, dr(0, 5.2, 19), dr(0, 4.0, -1.4), 44], [tf, dr(0, 5.0, 15), dr(0, 4.0, -1.4), 44, 0, 'lin'], [T.duration, dr(0.8, 4.9, 6.0), C.sBen.headWorld(), 38, 0, 'in']], { ap: 0.2 });
    st.frost = S(w(184), T.duration - 0.1, t) * 0.9; st.vign = 0.55; st.fade = S(T.duration - 0.12, T.duration, t);
  });
}

export function frameState(f) {
  const t = f / 30; st = { time: t }; hits = []; shake = 0; FX.resetFx(); hideAll();
  let k = 0; while (k < SH.length - 1 && t >= start(k + 1)) k++;
  SH[k].fn(t);
  const indoor = /dad|mom|remember|knock|mirrors|window|head turns|waved/.test(SH[k].name);
  WD.updateSnow(t, !indoor);
  st.shot = k; st.bloom = st.bloom ?? 0.6; st.grain = st.grain ?? 0.03;
  return st;
}
// ---------- captions ----------
const SOLO = new Set([8, 46, 50, 88, 102, 107, 116, 144, 174]);
const BIG = new Set([8, 50, 88, 102, 116, 144]);
const ICEW = new Set([107, 174]);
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
  const L = chunks(); let c = null;
  for (const ch of L) { const s = wS(ch[0]) - 0.05; const e2 = Math.max(wE(ch[ch.length - 1]) + 0.12, s + 0.35); if (t >= s && t < e2) c = ch; }
  if (!c) return null;
  let a = 0; c.forEach((i, j) => { if (t >= wS(i) - 0.03) a = j; });
  const big = BIG.has(c[0]) && c.length === 1;
  return { words: c.map(i => clean(T.words[i].w)), act: a, k: t - wS(c[a]), k0: t - wS(c[0]) + 0.05, big, color: ICEW.has(c[0]) ? '#7FE3FF' : null };
}
// ---------- 2D overlay graphics ----------
function label(ctx, txt, x, y, size, fill, rot = 0, s = 1) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.font = `${size}px Lucky`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round'; ctx.lineWidth = size * 0.22; ctx.strokeStyle = '#0b0710'; ctx.strokeText(txt, 0, 0); ctx.fillStyle = fill; ctx.fillText(txt, 0, 0); ctx.restore(); }
export function overlayFx(t) {
  const out = [];
  // cover title on the first frames (thumbnail)
  if (t < wS(3)) out.push((ctx, W, H) => { const k = 1 - S(wS(3) - 0.25, wS(3), t); ctx.save(); ctx.globalAlpha = k; label(ctx, 'MY SNOW', W / 2, H * 0.13, 170, '#FFFFFF', -0.04); label(ctx, 'CLONE', W / 2, H * 0.225, 210, '#FFE53E', -0.04, 1 + 0.06 * Math.sin(t * 9));
    ctx.save(); ctx.translate(W * 0.2, H * 0.31); ctx.rotate(0.5 + 0.08 * Math.sin(t * 10)); ctx.fillStyle = '#FF3B3B'; ctx.strokeStyle = '#0b0710'; ctx.lineWidth = 12; ctx.beginPath(); ctx.moveTo(-30, -110); ctx.lineTo(30, -110); ctx.lineTo(30, 10); ctx.lineTo(80, 10); ctx.lineTo(0, 110); ctx.lineTo(-80, 10); ctx.lineTo(-30, 10); ctx.closePath(); ctx.stroke(); ctx.fill(); ctx.restore();
    ctx.save(); ctx.translate(W * 0.8, H * 0.3); ctx.rotate(0.08); ctx.fillStyle = '#FF3B3B'; ctx.beginPath(); ctx.roundRect(-120, -48, 240, 96, 18); ctx.fill(); ctx.lineWidth = 9; ctx.strokeStyle = '#0b0710'; ctx.stroke(); ctx.restore(); label(ctx, 'PART 1', W * 0.8, H * 0.302, 70, '#FFFFFF', 0.08); ctx.restore(); });
  // name card
  if (t >= wS(17) && t < wS(21)) { const k = t - wS(17); out.push((ctx, W, H) => { const x = -700 + 760 * easeOut(clamp(k / 0.25)); ctx.save(); ctx.translate(x, H * 0.18); ctx.rotate(-0.04); ctx.fillStyle = '#FFD23F'; ctx.beginPath(); ctx.roundRect(0, 0, 640, 150, 20); ctx.fill(); ctx.lineWidth = 10; ctx.strokeStyle = '#0b0710'; ctx.stroke(); ctx.fillStyle = '#0b0710'; ctx.font = '96px Lucky'; ctx.textBaseline = 'middle'; ctx.fillText('BENNY', 40, 80); ctx.font = '56px Lucky'; ctx.fillStyle = '#E0453A'; ctx.fillText('AGE 11', 390, 84); ctx.restore(); }); }
  // mayor counter
  if (t >= wS(47) && t < wS(59)) { const k = t - wS(47); out.push((ctx, W, H) => { const n = Math.min(7, 1 + Math.floor(k / 0.12)); label(ctx, `MAYORS: ${n}`, W * 0.5, H * 0.17, 120, n === 7 ? '#FF3B3B' : '#FFFFFF', -0.05, 1 + 0.15 * Math.max(0, 1 - (k % 0.12) / 0.1)); }); }
  // which dad?
  if (t >= wS(69) && t < wS(77)) { out.push((ctx, W, H) => { const b = Math.sin(t * 6) * 10; label(ctx, '?', W * 0.27, H * 0.24 + b, 200, '#7FE3FF', -0.15); label(ctx, '?', W * 0.73, H * 0.24 - b, 200, '#7FE3FF', 0.15); label(ctx, 'REAL DAD?', W / 2, H * 0.13, 110, '#FFE53E', -0.03); }); }
  // midnight clock
  if (t >= wS(103) && t < wS(108)) { const k = t - wS(103); out.push((ctx, W, H) => { const mid = k > wS(105) - wS(103); ctx.save(); ctx.translate(W / 2, H * 0.15); ctx.fillStyle = '#0b0710'; ctx.beginPath(); ctx.roundRect(-230, -85, 460, 170, 26); ctx.fill(); ctx.restore(); label(ctx, mid ? '12:00' : '11:59', W / 2, H * 0.153, 140, mid ? '#FF3B3B' : '#7FE3FF', 0, mid ? 1 + 0.2 * Math.max(0, 1 - (k - (wS(105) - wS(103))) / 0.15) : 1); }); }
  // last winter?
  if (t >= wS(146) && t < wS(156)) { out.push((ctx, W, H) => { label(ctx, 'LAST WINTER = ???', W / 2, H * 0.15, 96, '#7FE3FF', -0.04); }); }
  // end card
  if (t >= wS(180)) { const k = t - wS(180); out.push((ctx, W, H) => { const s = back(clamp(k / 0.3)); label(ctx, 'PART 2', W / 2, H * 0.13, 150, '#FFE53E', -0.05, s); label(ctx, 'TOMORROW', W / 2, H * 0.205, 90, '#FFFFFF', -0.05, s); }); }
  return out;
}
