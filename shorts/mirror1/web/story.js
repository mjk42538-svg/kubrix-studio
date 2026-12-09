// KUBRIX — HORROR TOWN "THE MIRROR THING" (9 Dec 2026). Original creature; rule: if your reflection stops copying you, run.
// Architecture (refs_7dec/analysis.md): rule hook -> examples (Henderson, mayor, Tyler) -> "Hollowbrook changed" montage -> elder's rule
// (two mirrors face to face = it gets lost forever) + setup (Mia's heart sticker on her RIGHT cheek, dino in her LEFT hand) -> last night:
// power out, the black TV is a mirror -> fake Mia (flipped) -> two mirrors face to face -> the town wins -> twist (my reflection didn't stop).
// Mirrors are real planar reflections (three Reflector). Layers: 0 = everywhere, 1 = ONLY inside mirrors (reflection doubles), 2 = ONLY in the room.
import { THREE, scene, camera, PI, clamp, lerp, ss, S, ramp, easeOut, easeIn, back, spring, noise, hash, lerp3, part, P, plastic, glow, group, mesh, canvasTex } from './core.js';
import * as WD from './world.js';
import { Rig } from './rig.js';
import { act, setEnv, env, blinkAt } from './anim.js';
import * as FX from './fx.js';
import { Reflector } from 'three/addons/objects/Reflector.js';

let T, wS, wE, NW; const SH = []; let C = {}; let st = {};
const Q = new URLSearchParams(location.search);
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
camera.layers.enable(2);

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
const mtg = (pos, head, mz, dy = 0) => { const img = [head[0], head[1] + dy, 2 * mz - head[2]]; const f = (mz - pos[2]) / (img[2] - pos[2]); return lerp3(pos, img, f); };
function mcam(t, head, mz, keys, o) { cam(t, keys.map(k => [k[0], k[1], mtg(k[1], head, mz, k[4] || 0), k[2], 0, k[3]]), o); }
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
const TYL = { skin: '#F5D3B8', shirt: '#47b04b', pants: '#2f3b57', shoes: '#ffffff', soles: '#ff8a3d', hair: 'messy', hairColor: '#e0702a', freckles: true, scale: 0.88, seed: 41 };
const TEACH = { skin: '#C68E6A', shirt: '#7b2fbe', pants: '#2a2a3a', shoes: '#111', hair: 'bob', hairColor: '#2b1d14', longSleeves: true, scale: 1.04, seed: 23 };

const LV = WD.LIV; const lv = (x, y, z) => [LV[0] + x, y, LV[2] + z];
const CL = WD.CLS; const cl = (x, y, z) => [CL[0] + x, y, CL[2] + z];
const H = WD.HALL;
const BA = [700, 0, 0]; const ba = (x, y, z) => [BA[0] + x, y, BA[2] + z];
const RM = [800, 0, 0]; const rm = (x, y, z) => [RM[0] + x, y, RM[2] + z];
const TU = [900, 0, 0]; const tu = (x, y, z) => [TU[0] + x, y, TU[2] + z];
const STR = [-46, 0, -1];
const EAR = { ikR: { t: [-0.9, 5.4, 0.3], k: 1, pole: [1, 0.3, 0] } };
const HUG = { shL: [-1.35, 0, 0.55], shR: [-1.35, 0, -0.55], elL: [-1.1, 0.6, 0], elR: [-1.1, -0.6, 0] };
const PHONEUP = { shR: [-2.4, 0, -0.25], elR: [-0.5, 0, 0] };
const SIT = { from: 'sit' };
const BRUSH = { shR: [-1.75, 0, -0.55], elR: [-1.6, 0.0, 0], wrR: [0, 0, 0] };
const POUND = { shL: [-2.0, 0, 0.25], shR: [-2.0, 0, -0.25], elL: [-0.6, 0, 0], elR: [-0.6, 0, 0] };
const GRIN = { open: 1.05, pupil: 0, smile: 1, mouthOpen: 0.25, teeth: 1, browH: -0.2, browA: 0.5, stare: 1 };
const wideGrin = (k) => ({ ...GRIN, mouthW: 1 + 0.9 * k, mouthOpen: 0.25 + 0.3 * k, smile: 1 + 0.6 * k });
// rig-wide flip: whatever comes out of the mirror is mirrored (heart on the other cheek, dino in the other hand)
const FLIP = (ft, rig) => { rig.root.scale.x *= -1; rig.root.updateMatrixWorld(true); };

// ---------- layers ----------
const LAY = new Map();
function setLayer(obj, n) { if (LAY.get(obj) === n) return; LAY.set(obj, n); obj.traverse(x => x.layers.set(n)); }
const inMirror = (r) => setLayer(r.root, 1), roomOnly = (r) => setLayer(r.root, 2);

// ---------- mirrors ----------
const MIRRORS = [];
function mirror(w, h, pos, rotY, color, parent = scene, res = 1024) {
  const m = new Reflector(new THREE.PlaneGeometry(w, h), { textureWidth: res, textureHeight: Math.round(res * h / w), color, multisample: 2 });
  m.position.set(...pos); m.rotation.y = rotY; m.camera.layers.enable(1); m.userData.noDepth = true; m.visible = false; parent.add(m); MIRRORS.push(m); return m;
}

// ---------- THE MIRROR THING (original design): a too-thin figure of polished mirror shards, a smooth chrome egg head,
// two pin-light eyes and a crack for a smile that splits wider and wider; long shard fingers ----------
const CHROME = plastic('#dfe7f0', { metal: 1, rough: 0.07, env: 1.8 });
const CHROME2 = plastic('#a9b6c6', { metal: 1, rough: 0.16, env: 1.5 });
const CRACK = plastic('#07070c', { rough: 0.9 });
const PIN = glow('#e9fbff', 6);
let MT = null;
function buildMT() {
  const g = group([0, -100, 0]);
  const legs = [-1, 1].map(s => { const l = group([s * 0.45, 4.8, 0], g); mesh(new THREE.CylinderGeometry(0.16, 0.1, 2.6, 6), CHROME2, [0, -1.3, 0], l); const kn = group([0, -2.6, 0], l); mesh(new THREE.CylinderGeometry(0.1, 0.06, 2.4, 6), CHROME2, [0, -1.2, 0], kn); mesh(new THREE.ConeGeometry(0.16, 0.7, 4), CHROME, [0, -2.45, 0.2], kn, [PI / 2, 0, 0]); return { l, kn }; });
  const torso = group([0, 4.9, 0], g);
  const tb = mesh(new THREE.OctahedronGeometry(1, 0), CHROME, [0, 1.9, 0], torso); tb.scale.set(0.95, 2.1, 0.55);
  for (let i = 0; i < 14; i++) { const sh = mesh(new THREE.TetrahedronGeometry(0.42 + hash(i) * 0.3, 0), hash(i + 3) > 0.5 ? CHROME : CHROME2, [(hash(i + 1) - 0.5) * 1.4, 0.6 + hash(i + 2) * 2.8, 0.25 + hash(i + 4) * 0.25], torso, [hash(i + 5) * 6, hash(i + 6) * 6, hash(i + 7) * 6]); }
  const neck = group([0, 4.0, 0], torso); mesh(new THREE.CylinderGeometry(0.12, 0.16, 0.9, 6), CHROME2, [0, 0.45, 0], neck);
  const head = group([0, 0.9, 0], neck);
  const hm = mesh(new THREE.SphereGeometry(1, 28, 20), CHROME, [0, 0.75, 0], head); hm.scale.set(0.7, 1.0, 0.72);
  const eyes = [-1, 1].map(s => { const e = mesh(new THREE.SphereGeometry(0.075, 10, 8), PIN, [s * 0.24, 0.95, 0.66], head); e.castShadow = false; return e; });
  // the crack smile: a dark arc that can widen and open
  const smile = group([0, 0.42, 0.62], head);
  const arc = mesh(new THREE.TorusGeometry(0.32, 0.045, 6, 24, PI), CRACK, [0, 0, 0], smile, [0, 0, PI]);
  const gape = mesh(new THREE.CircleGeometry(0.3, 24, 0, PI), CRACK, [0, 0.0, 0.01], smile, [0, 0, PI]); gape.castShadow = false;
  const arms = [-1, 1].map(s => { const a = group([s * 1.05, 3.6, 0], torso); mesh(new THREE.CylinderGeometry(0.13, 0.09, 3.2, 6), CHROME2, [0, -1.6, 0], a);
    const el = group([0, -3.2, 0], a); mesh(new THREE.CylinderGeometry(0.09, 0.06, 3.0, 6), CHROME2, [0, -1.5, 0], el);
    const hand = group([0, -3.0, 0], el); const fing = [-1, -0.33, 0.33, 1].map(k => { const f = group([k * 0.12, 0, 0], hand, [0, 0, k * 0.15]); mesh(new THREE.ConeGeometry(0.06, 1.3, 4), CHROME, [0, -0.65, 0], f, [PI, 0, 0]); return f; });
    a.rotation.z = s * 0.12; return { a, el, fing, s }; });
  MT = { g, legs, torso, neck, head, smile, arc, gape, arms, eyes };
}
// o: { pos, yaw, s, scream (0..1), grin (0..1 widen), reach [[sh, el],[sh, el]], float, tilt, nod, turn, twitch }
function mo(t, o) {
  const M = MT; M.g.visible = true; M.g.position.set(...o.pos); M.g.rotation.set(o.pitch ?? 0, o.yaw ?? 0, o.roll ?? 0); M.g.scale.setScalar(o.s ?? 1);
  if (o.float) M.g.position.y += 0.3 + Math.sin(t * 2.1) * 0.25 * o.float;
  const sc = o.scream ?? 0;
  M.torso.rotation.set(-0.25 * sc + (o.lean ?? 0), 0, noise(t * 0.5, 2) * 0.04);
  M.neck.rotation.set((o.nod ?? 0) - 0.45 * sc, o.turn ?? 0, (o.tilt ?? 0) + noise(t * 0.4, 9) * 0.04);
  const gw = 1 + 0.9 * (o.grin ?? 0) + 0.5 * sc; M.smile.scale.set(gw, 1 + 0.4 * (o.grin ?? 0), 1);
  M.gape.scale.set(1, 0.05 + 1.6 * sc * (0.85 + 0.15 * Math.sin(t * 40)) + 0.4 * (o.grin ?? 0), 1);
  M.arms.forEach((A, j) => { const r = (o.reach && o.reach[j]) || [0, 0]; A.a.rotation.x = r[0] + noise(t * 0.8, j + 3) * 0.05; A.a.rotation.z = A.s * (0.12 + 0.5 * sc); A.el.rotation.x = r[1] - 0.15;
    A.fing.forEach((f, k) => { f.rotation.x = 0.15 + (o.twitch ? Math.max(0, Math.sin(t * 7 + k + j * 2)) ** 4 * 0.7 : 0); }); });
  M.legs.forEach((L, j) => { L.l.rotation.x = (o.dangle ? 0.3 * Math.sin(t * 3 + j * 2) : 0); L.kn.rotation.x = o.dangle ? 0.4 : 0; });
}

// ---------- set lighting ----------
const strBase = (o = {}) => night(STR, { dark: true, li: 45, key: [-43, 6, 3], ki: 22, keyC: '#ffe0c0', ...o });
const bathNight = (o = {}) => { warm(BA, [[ba(0, 10.4, -3.8), '#dff0ff', o.ki ?? 34, 20], [ba(-5, 8, 5), '#7f9fff', 14, 22], [ba(5, 6, 3), '#ffcf9a', 12, 20]]); st.exposure = o.exp ?? 0.92; };
const bathMorning = () => { warm(BA, [[ba(0, 10.4, -3.8), '#fff6e8', 40, 22], [ba(6, 9, 4), '#ffe2a8', 34, 26], [ba(-5, 7, 5), '#bfe0ff', 18, 22]]); st.exposure = 1.0; };
const roomBase = (o = {}) => { warm(RM, [[rm(-4, 10, 2), '#ffd9a8', o.ki ?? 36, 24], [rm(5, 8, 4), '#c9b8ff', 18, 22], [rm(0, 6, 6), '#ffe6c4', 16, 20]]); st.exposure = o.exp ?? 0.95; };
const livWarm = () => { warm(LV, [[lv(-8, 6.5, -8), '#ffcf8a', 30, 25], [lv(0, 9, 2), '#ffe6c4', 26, 30], [lv(6, 10, 6), '#ffd9a8', 22, 26]]); st.exposure = 0.95; };
const CANDLES = [[-4.2, 2.62, 9.5], [4.2, 2.62, 9.5], [-3.4, 2.62, 9.2]];
function livDark(t, on = 1, o = {}) {
  WD.setLight('warm', LV); WD.sky.visible = false; WD.stars.visible = false; WD.moon.visible = false;
  WD.hemi.intensity = 0.12; WD.moonLight.intensity = 0.15; WD.moonLight.color.set('#7f9fff');
  const fl = (s) => 0.85 + 0.15 * noise(t * 7, s);
  WD.lamp(0, lv(-4.2, 4.0, 8.4), '#ff9a40', 16 * on * fl(1), 20); WD.lamp(1, lv(4.2, 4.0, 8.4), '#ff9a40', 14 * on * fl(2), 20);
  WD.lamp(2, lv(9, 8, -9), '#6f8fe8', o.moon ?? 10, 22); if (o.key) WD.lamp(3, o.key, o.keyC || '#ffb070', o.ki ?? 10, 12);
  st.exposure = o.exp ?? 1.05; if (P_.shade) P_.shade.visible = false;
  P_.flames.forEach((f, i) => { f.visible = on > 0.05; f.scale.set(1, 0.8 + 0.4 * fl(i + 4), 1); });
}
const tunBase = () => { WD.setLight('night2', TU); WD.sky.visible = false; WD.stars.visible = false; WD.moon.visible = false; WD.hemi.intensity = 0.15; WD.moonLight.intensity = 0.2; WD.lamp(0, tu(0, 5, -4), '#bfe6ff', 30, 30); st.exposure = 0.95; st.bloom = 1.0; };

let P_ = {}, M = {};
export async function setupStory() {
  T = await (await fetch('../work/' + (Q.get('timing') || 'timing_v2.json'))).json();
  try { setEnv(await (await fetch('../work/' + (Q.get('env') || 'env_v2.json'))).json()); } catch (e) { }
  wS = (i) => T.words[Math.min(i, T.words.length - 1)].s; wE = (i) => T.words[Math.min(i, T.words.length - 1)].e; NW = T.words.length;
  C.benny = new Rig(BEN); C.bennyR = new Rig(BEN);
  C.mia = new Rig(MIA); C.miaR = new Rig(MIA);
  C.hen = new Rig(HENO); C.henR = new Rig(HENO);
  C.mayor = new Rig(MAYO); C.mayorR = new Rig(MAYO);
  C.dad = new Rig(DADO); C.dad2 = new Rig({ ...DADO, hair: 'bald', capColor: undefined }); C.mom = new Rig(MOMO);
  C.tyler = new Rig(TYL); C.teach = new Rig(TEACH);
  C.mia.faceOpt.heart = 'R'; C.miaR.faceOpt.heart = 'R';
  const SK = ['#F2C9A0', '#C68E6A', '#8D5A3B', '#F5D3B8', '#E8B796', '#8D5A3B'], SHC = ['#f2b630', '#e94f4f', '#7cc24a', '#c3aed6', '#3fa7d6', '#ff8a3d'];
  const FOLK = SK.map((s, i) => ({ skin: s, shirt: SHC[i], pants: ['#2f3b57', '#4b3a2a', '#3d5a80', '#5a4a6a', '#3a3a3a', '#2f5a3a'][i], shoes: ['#d9cbb0', '#c94b4b', '#9fb8d9', '#e8e2d0', '#d9cbb0', '#e8e2d0'][i], soles: '#e8e2d0', hair: ['bob', 'cap', 'beanie', 'buzz', 'messy', 'bun'][i], hairColor: ['#2b1d14', '#7a4a28', '#e3b04b', '#1a1a1a', '#3a2a1a', '#e3b04b'][i], capColor: ['#e0453a', '#3f6e9e', '#7b2fbe', '#2e8b57', '#e0453a', '#3f6e9e'][i], longSleeves: i % 2 === 0, scale: i > 3 ? 0.78 : 1, seed: 10 + i }));
  C.folk = FOLK.map(f => new Rig(f)); C.folkR = new Rig(FOLK[1]);
  C.allR = [C.benny, C.bennyR, C.mia, C.miaR, C.hen, C.henR, C.mayor, C.mayorR, C.dad, C.dad2, C.mom, C.tyler, C.teach, ...C.folk, C.folkR];
  inMirror(C.bennyR); inMirror(C.miaR); inMirror(C.henR); inMirror(C.mayorR); inMirror(C.folkR);
  buildMT();
  // ---- props ----
  const mk = (fn) => { const g = group([0, -60, 0]); fn(g); g.visible = false; return g; };
  P_.razor = mk(g => { part(0.16, 0.9, 0.16, plastic('#3f7fd6', { rough: 0.4 }), [0, -0.1, 0], 0.05, g); part(0.55, 0.14, 0.2, plastic('#d9dee6', { metal: 0.8, rough: 0.2 }), [0, 0.4, 0], 0.04, g); });
  const BRS = g => { part(0.13, 1.3, 0.13, plastic('#2ec4d6', { rough: 0.4 }), [0, 0, 0], 0.05, g); part(0.2, 0.36, 0.22, plastic('#ffffff', { rough: 0.9 }), [0, 0.6, 0.1], 0.04, g); };
  P_.brush = mk(BRS); P_.brush2 = mk(BRS);
  const DINO = (g => { const gr = plastic('#4fc35a', { rough: 0.85 }); const b = mesh(new THREE.SphereGeometry(0.42, 14, 10), gr, [0, 0, 0], g); b.scale.set(0.9, 1.1, 0.85); const hd = mesh(new THREE.SphereGeometry(0.3, 14, 10), gr, [0, 0.55, 0.22], g); hd.scale.set(0.9, 0.85, 1.25);
    for (const s of [-1, 1]) { mesh(new THREE.SphereGeometry(0.06, 8, 6), P('#111'), [s * 0.14, 0.66, 0.5], g); mesh(new THREE.SphereGeometry(0.11, 8, 6), gr, [s * 0.32, -0.42, 0.15], g); }
    mesh(new THREE.ConeGeometry(0.18, 0.8, 8), gr, [0, -0.2, -0.5], g, [-1.2, 0, 0]); for (let i = 0; i < 4; i++) mesh(new THREE.ConeGeometry(0.08, 0.2, 6), plastic('#ff9a3a'), [0, 0.55 - i * 0.22, -0.32 + i * 0.03], g, [-0.5, 0, 0]); });
  P_.dino = mk(DINO); P_.dino2 = mk(DINO);
  P_.spoon = mk(g => { const m = plastic('#9a9ea6', { rough: 0.95, metal: 0.2 }); part(0.14, 1.2, 0.06, m, [0, -0.3, 0], 0.03, g); const b = mesh(new THREE.SphereGeometry(0.22, 12, 8), m, [0, 0.42, 0], g); b.scale.set(1, 1.35, 0.35); });
  P_.scis = mk(g => { const m = plastic('#d9dee6', { metal: 0.9, rough: 0.15 }); P_.bl = [part(0.1, 1.0, 0.04, m, [0, 0.45, 0], 0.02, g), part(0.1, 1.0, 0.04, m, [0, 0.45, 0.05], 0.02, g)]; for (const s of [-1, 1]) mesh(new THREE.TorusGeometry(0.14, 0.04, 6, 12), plastic('#e0453a'), [s * 0.12, -0.15, 0], g); });
  P_.hm = [0, 1].map(() => mk(g => { mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.08, 24), plastic('#ffffff', { metal: 1, rough: 0.03, env: 2.2 }), [0, 0, 0], g, [PI / 2, 0, 0]); mesh(new THREE.TorusGeometry(0.58, 0.07, 8, 24), plastic('#c9a24a', { metal: 0.8, rough: 0.3 }), [0, 0, 0], g); part(0.16, 0.8, 0.12, plastic('#c9a24a', { metal: 0.8, rough: 0.3 }), [0, -0.95, 0], 0.04, g); }));
  P_.phone = mk(g => { part(0.5, 0.95, 0.07, plastic('#15161c', { rough: 0.25 }), [0, 0, 0], 0.05, g); const sc = mesh(new THREE.PlaneGeometry(0.44, 0.86), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.2, 1.5, 2.2) }), [0, 0, 0.04], g); sc.castShadow = false; });
  P_.foam = [C.hen, C.henR].map(r => { const g = group([0, 0, 0], r.head); for (let i = 0; i < 7; i++) { const s = mesh(new THREE.SphereGeometry(0.16 + hash(i) * 0.08, 10, 8), plastic('#ffffff', { rough: 0.95 }), [-0.45 + i * 0.15, -0.42 + Math.abs(i - 3) * 0.05, 0.64], g); s.scale.z = 0.6; } g.visible = false; return g; });
  P_.tufts = mk(g => { for (const [x, y, z] of [[0.3, 0.68, 0.1], [-0.25, 0.7, -0.2], [0.05, 0.72, 0.35]]) part(0.22, 0.34, 0.22, P('#6B3A22'), [x, y, z], 0.08, g); });
  C.dad2.head.add(P_.tufts); P_.tufts.position.set(0, 0, 0); P_.tufts.visible = true;
  P_.hair = mk(() => { });
  // snowman + car
  P_.snowman = mk(g => { mesh(new THREE.SphereGeometry(1.3, 16, 12), WD.SNOW, [0, 1.2, 0], g); mesh(new THREE.SphereGeometry(0.95, 16, 12), WD.SNOW, [0, 3.0, 0], g); });
  P_.smHead = mk(g => { mesh(new THREE.SphereGeometry(0.7, 16, 12), WD.SNOW, [0, 0, 0], g); mesh(new THREE.ConeGeometry(0.13, 0.7, 8), plastic('#ff7a1a'), [0, 0, 0.75], g, [PI / 2, 0, 0]); for (const s of [-1, 1]) mesh(new THREE.SphereGeometry(0.08, 8, 6), P('#111'), [s * 0.25, 0.2, 0.62], g); part(1.1, 0.9, 1.1, P('#222'), [0, 0.75, 0], 0.08, g); });
  P_.car = mk(g => { const bl = plastic('#3d7fd9', { rough: 0.3, env: 1.4 }); part(4.4, 1.5, 8.6, bl, [0, 1.45, 0], 0.4, g); const gl = plastic('#9fc4ff', { transparent: true, opacity: 0.16, rough: 0.05, env: 0.6 });
    const cab = part(4.0, 1.7, 4.4, gl, [0, 3.0, -0.6], 0.3, g); cab.userData.noDepth = true; cab.castShadow = false; part(4.1, 0.25, 4.5, bl, [0, 3.9, -0.6], 0.15, g);
    for (const [x, z] of [[-2.2, 2.8], [2.2, 2.8], [-2.2, -2.8], [2.2, -2.8]]) mesh(new THREE.CylinderGeometry(0.85, 0.85, 0.7, 18), P('#1b1b20'), [x, 0.85, z], g, [0, 0, PI / 2]);
    for (const s of [-1, 1]) { const hl = part(0.9, 0.45, 0.2, glow('#fff6d0', 4), [s * 1.4, 1.6, 4.3], 0.08, g); hl.castShadow = false; const tl = part(0.9, 0.4, 0.2, glow('#ff2a2a', 3), [s * 1.4, 1.7, -4.3], 0.08, g); tl.castShadow = false; } });
  // ---- BATHROOM set (sink mirror) ----
  { const B = group(BA); const tile = plastic('#bfe3ef', { rough: 0.3 }), wt = P('#ffffff');
    part(22, 0.4, 18, plastic('#e9f1f4', { rough: 0.3 }), [0, -0.2, 0], 0.02, B).castShadow = false;
    part(22, 14, 0.4, tile, [0, 7, -6], 0.02, B); part(0.4, 14, 18, tile, [-9, 7, 0], 0.02, B); part(0.4, 14, 18, tile, [9, 7, 0], 0.02, B); part(22, 0.4, 18, P('#f4f6f8'), [0, 14, 0], 0.02, B);
    for (let y = 1; y < 14; y += 1.4) part(22, 0.06, 0.06, P('#9ccad8'), [0, y, -5.78], 0.01, B).castShadow = false;
    part(6.4, 3.0, 2.8, wt, [0, 1.5, -4.6], 0.3, B); const basin = part(3.2, 0.25, 1.6, plastic('#d8eef6', { rough: 0.1 }), [0, 3.02, -4.5], 0.2, B); basin.castShadow = false;
    part(0.25, 0.9, 0.25, plastic('#c9cdd4', { metal: 0.9, rough: 0.15 }), [0, 3.4, -5.4], 0.06, B); part(0.2, 0.2, 0.8, plastic('#c9cdd4', { metal: 0.9, rough: 0.15 }), [0, 3.8, -5.1], 0.06, B);
    mesh(new THREE.CylinderGeometry(0.3, 0.25, 0.7, 12), plastic('#ffd23f'), [2.3, 3.35, -5.0], B);
    part(22, 14, 0.4, tile, [0, 7, 9], 0.02, B); part(4, 8, 0.3, P('#f2efe8'), [3, 4, 8.7], 0.05, B);
    const fm = plastic('#2a2f3a', { rough: 0.4 }); part(5.6, 0.3, 0.3, fm, [0, 4.15, -5.7], 0.06, B); part(5.6, 0.3, 0.3, fm, [0, 8.85, -5.7], 0.06, B); part(0.3, 5.0, 0.3, fm, [-2.65, 6.5, -5.7], 0.06, B); part(0.3, 5.0, 0.3, fm, [2.65, 6.5, -5.7], 0.06, B);
    M.bath = mirror(5.0, 4.4, [0, 6.5, -5.66], 0, '#80858d', B, 1024);
    const lb = part(4.4, 0.35, 0.4, glow('#f2f8ff', 2.2), [0, 9.6, -5.6], 0.1, B); lb.castShadow = false;
    part(1.8, 3.0, 0.2, plastic('#ff8fb0', { rough: 0.9 }), [-6.5, 6.2, -5.6], 0.08, B); part(2.4, 0.15, 0.15, plastic('#c9cdd4', { metal: 0.8 }), [-6.5, 7.8, -5.6], 0.04, B);
    P_.bathBlanket = part(5.9, 5.3, 0.35, plastic('#b84a5a', { rough: 0.95 }), [0, 6.5, -5.45], 0.12, B); P_.bathBlanket.visible = false;
    // morning window
    const win = part(3.5, 4.5, 0.2, glow('#fff4d6', 1.6), [6.2, 8.5, -5.75], 0.05, B); win.castShadow = false; P_.bathWin = win;
  }
  // ---- ROOM set (tall dressing mirror) ----
  { const R = group(RM); const wall = plastic('#6a4f8f', { rough: 0.8 });
    part(24, 0.4, 18, plastic('#6e4a30', { rough: 0.45 }), [0, -0.2, 0], 0.02, R).castShadow = false; part(10, 0.08, 7, P('#b4434a'), [0, 0.03, 0], 0.02, R).castShadow = false;
    part(24, 15, 0.4, wall, [0, 7.5, -6], 0.02, R); part(0.4, 15, 18, wall, [-10, 7.5, 0], 0.02, R); part(0.4, 15, 18, wall, [10, 7.5, 0], 0.02, R); part(24, 0.4, 18, P('#efe8dc'), [0, 15, 0], 0.02, R);
    for (let x = -11; x <= 11; x += 1.6) part(0.12, 15, 0.05, plastic('#7d62a3', { rough: 0.8 }), [x, 7.5, -5.78], 0.01, R).castShadow = false;
    const gold = plastic('#d4a017', { metal: 0.8, rough: 0.25 }); part(4.4, 0.45, 0.45, gold, [0, 0.35, -5.65], 0.1, R); part(4.4, 0.45, 0.45, gold, [0, 9.15, -5.65], 0.1, R); part(0.45, 9.2, 0.45, gold, [-2.0, 4.75, -5.65], 0.1, R); part(0.45, 9.2, 0.45, gold, [2.0, 4.75, -5.65], 0.1, R);
    mesh(new THREE.SphereGeometry(0.45, 12, 10), gold, [0, 9.7, -5.6], R);
    part(24, 15, 0.4, wall, [0, 7.5, 10], 0.02, R);
    M.room = mirror(3.6, 8.4, [0, 4.75, -5.6], 0, '#80858d', R, 768);
    part(0.2, 6, 0.2, plastic('#c9a24a', { metal: 0.6 }), [-6.5, 3, -4.5], 0.05, R); const sh = mesh(new THREE.CylinderGeometry(0.9, 1.4, 1.6, 16, 1, true), glow('#ffdca0', 1.6), [-6.5, 6.5, -4.5], R); sh.castShadow = false;
    mesh(new THREE.CylinderGeometry(0.8, 0.6, 1.6, 12), plastic('#c9603a'), [6.5, 0.8, -4.2], R); for (let i = 0; i < 6; i++) mesh(new THREE.ConeGeometry(0.5, 2.6, 6), plastic('#2f8a4a'), [6.5 + Math.sin(i) * 0.4, 2.6, -4.2 + Math.cos(i) * 0.4], R, [Math.sin(i) * 0.3, 0, Math.cos(i) * 0.3]);
    P_.roomBlanket = part(4.8, 9.6, 0.4, plastic('#4a7ab8', { rough: 0.95 }), [0, 4.75, -5.35], 0.15, R); P_.roomBlanket.visible = false;
  }
  // ---- LIVING ROOM changes: black reflective TV, covered mirror above the couch, candles ----
  WD.liv.traverse(x => { if (!x.isMesh) return; const p = x.position; if (Math.abs(p.x + 3) < 0.01 && Math.abs(p.y - 8.5) < 0.01) x.visible = false; if (x.geometry?.type === 'PlaneGeometry' && Math.abs(p.z - 9.78) < 0.01) x.visible = false; });
  M.tv = mirror(7.5, 4.1, [0, 5.0, 9.77], PI, '#6a7078', WD.liv, 1024);
  P_.tvOn = mesh(new THREE.PlaneGeometry(7.5, 4.1), new THREE.MeshBasicMaterial({ color: new THREE.Color('#5aa0ff').multiplyScalar(1.4) }), [0, 5.0, 9.76], WD.liv, [0, PI, 0]); P_.tvOn.castShadow = false; P_.tvOn.visible = false;
  { const fm = plastic('#3a2a20', { rough: 0.5 }); part(5.8, 0.35, 0.35, fm, [0, 6.6, -9.6], 0.06, WD.liv); part(5.8, 0.35, 0.35, fm, [0, 11.4, -9.6], 0.06, WD.liv); part(0.35, 5.1, 0.35, fm, [-2.75, 9, -9.6], 0.06, WD.liv); part(0.35, 5.1, 0.35, fm, [2.75, 9, -9.6], 0.06, WD.liv); }
  part(32, 16, 0.5, P('#9fb7a8'), [0, 8, 14], 0.02, WD.liv);
  M.liv = mirror(5.2, 4.5, [0, 9.0, -9.72], 0, '#80858d', WD.liv, 1024);
  P_.livBlanket = group([LV[0], 9.0, LV[2] - 9.45]); { const cloth = plastic('#3f6e5a', { rough: 0.95 }); part(6.2, 5.6, 0.3, cloth, [0, 0, 0], 0.12, P_.livBlanket); for (let i = 0; i < 5; i++) part(0.12, 5.6, 0.34, plastic('#d9c26a', { rough: 0.9 }), [-2.4 + i * 1.2, 0, 0], 0.03, P_.livBlanket); }
  WD.liv.traverse(x => { if (x.isMesh && x.geometry?.type === 'CylinderGeometry' && Math.abs(x.position.x + 8) < 0.01 && Math.abs(x.position.y - 6.5) < 0.01) P_.shade = x; });
  P_.candles = CANDLES.map(c => { const g = group(lv(...c)); mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.8, 12), plastic('#fff4e0', { rough: 0.7 }), [0, 0.4, 0], g); return g; });
  P_.flames = CANDLES.map(c => { const f = mesh(new THREE.SphereGeometry(0.11, 10, 8), glow('#ffb347', 9), [0, 1.0, 0], scene); f.position.set(...lv(c[0], c[1] + 0.98, c[2])); f.scale.y = 1.6; f.castShadow = false; return f; });
  P_.chair = group([0, -60, 0]); { const wd = P('#8a5a3c'); part(2.6, 0.3, 2.6, wd, [0, 2.3, 0], 0.08, P_.chair); part(2.6, 3, 0.3, wd, [0, 3.8, -1.2], 0.08, P_.chair); for (const [x, z] of [[-1.1, -1.1], [1.1, -1.1], [-1.1, 1.1], [1.1, 1.1]]) part(0.25, 2.3, 0.25, wd, [x, 1.15, z], 0.04, P_.chair); }
  P_.table = group([0, -60, 0]); { part(5, 0.3, 3.4, P('#c48a52'), [0, 2.8, 0], 0.08, P_.table); for (const [x, z] of [[-2.2, -1.4], [2.2, -1.4], [-2.2, 1.4], [2.2, 1.4]]) part(0.25, 2.8, 0.25, P('#8a5a3c'), [x, 1.4, z], 0.04, P_.table); mesh(new THREE.CylinderGeometry(0.7, 0.6, 0.2, 18), P('#ffffff'), [0.6, 3.05, 0.4], P_.table); }
  // ---- TUNNEL set: two mirrors face to face (faked endless frames) ----
  { const G = group(TU); P_.frames = [];
    for (let i = 0; i < 34; i++) { const z = -i * 3.2, x = Math.sin(i * 0.22) * 0.9, y = 5 + Math.sin(i * 0.17) * 0.5; const f = group([x, y, z], G); const k = Math.pow(0.9, i);
      const m = plastic('#cfe6ff', { emissive: '#bfe0ff', ei: 2.6 * k + 0.05, metal: 0.6, rough: 0.2 }); for (const [w, h, px, py] of [[7, 0.3, 0, 4.4], [7, 0.3, 0, -4.4], [0.3, 9, 3.5, 0], [0.3, 9, -3.5, 0]]) part(w, h, 0.3, m, [px, py, 0], 0.05, f);
      const gl = mesh(new THREE.PlaneGeometry(6.8, 8.6), plastic('#9fb8d8', { transparent: true, opacity: 0.06 + 0.04 * k, metal: 1, rough: 0.05, env: 2 }), [0, 0, -0.2], f); gl.userData.noDepth = true; gl.castShadow = false; P_.frames.push({ f, m, k }); }
  }
  // ---- standing glowing mirrors on the street (everyone walks out) ----
  P_.gates = [[-14, -6.8], [-6, -7.2], [3, -6.9], [11, -7.1]].map(([x, z], i) => { const g = group([x, 0, z]); const gold = plastic('#d4a017', { metal: 0.8, rough: 0.25 }); part(4, 0.4, 0.4, gold, [0, 0.2, 0], 0.08, g); part(4, 0.4, 0.4, gold, [0, 8.2, 0], 0.08, g); part(0.4, 8.2, 0.4, gold, [-1.9, 4.2, 0], 0.08, g); part(0.4, 8.2, 0.4, gold, [1.9, 4.2, 0], 0.08, g);
    const pl = mesh(new THREE.PlaneGeometry(3.4, 7.6), glow('#d8f0ff', 3), [0, 4.2, 0], g); pl.castShadow = false; g.userData.pl = pl; g.visible = false; return g; });
  // HOLLOWBROOK on the plaza arch
  { const bt = WD.textTex('HOLLOWBROOK', { bg: '#1d2a44', color: '#e8f4ff', size: 150, border: '#ffb24a', bw: 16, w: 1400, h: 260 }); WD.arch.traverse(x => { if (x.isMesh && Array.isArray(x.material)) { for (const k of [4, 5]) x.material[k] = plastic('#ffffff', { map: bt, emissive: '#ffffff', emissiveMap: bt, ei: 0.45 }); } }); }
  buildShots();
  window.shotList = () => SH.map((s, i) => [i, s.name, s.i0, +start(i).toFixed(2)]);
}
// classroom board text (normal or mirrored)
let boardKey = '';
function board(lines, flip, hl) {
  const key = lines.join('|') + flip + hl; if (key === boardKey) return; boardKey = key;
  const c = WD.slideTex.userData.ctx; c.save(); c.fillStyle = '#f7f9ff'; c.fillRect(0, 0, 1024, 576); c.fillStyle = '#2a4cc9'; c.fillRect(0, 0, 1024, 110);
  c.fillStyle = '#fff'; c.font = '900 60px "DejaVu Sans"'; c.textAlign = 'left'; c.fillText('SPELLING TEST', 40, 78);
  c.translate(flip ? 1024 : 0, 0); c.scale(flip ? -1 : 1, 1);
  lines.forEach((l, i) => { c.fillStyle = i === hl ? '#d81e1e' : '#222'; c.font = i === hl ? '900 120px "DejaVu Sans"' : '700 70px "DejaVu Sans"'; c.textAlign = 'center'; c.fillText(l, 512, i === hl ? 400 : 200 + i * 90); });
  c.restore(); WD.slideTex.needsUpdate = true;
}
function start(i) { return i === 0 ? 0 : wS(SH[i].i0) - 0.07; }
function shot(i0, name, fn, indoor = true) { SH.push({ i0, name, fn, indoor }); }
function hideAll() {
  for (const r of C.allR) r.hide(); MT.g.visible = false;
  for (const k of ['razor', 'brush', 'brush2', 'dino', 'dino2', 'spoon', 'scis', 'phone', 'snowman', 'smHead', 'car', 'hm']) { const arr = Array.isArray(P_[k]) ? P_[k] : [P_[k]]; for (const o of arr) { o.visible = false; if (o.parent !== scene) scene.attach(o); } }
  P_.foam.forEach(f => f.visible = false); P_.chair.position.y = -60; P_.table.position.y = -60;
  for (const m of MIRRORS) m.visible = false; P_.bathBlanket.visible = false; P_.roomBlanket.visible = false; P_.livBlanket.visible = true; P_.livBlanket.position.set(LV[0], 9.0, LV[2] - 9.45); P_.livBlanket.rotation.set(0, 0, 0);
  P_.flames.forEach(f => f.visible = false); if (P_.shade) P_.shade.visible = true; P_.gates.forEach(g => g.visible = false); P_.tvOn.visible = false; P_.bathWin.visible = false;
  for (const r of [C.benny, C.mia, C.hen, C.mayor, C.folk[1], C.tyler]) setLayer(r.root, 0);
  C.hen.faceOpt.halfMus = null; C.mia.faceOpt.heart = 'R';
}
function hold(obj, rig, side = 'R', pos = [0, 0, 0], rot = [0, 0, 0]) { const g = (side === 'R' ? rig.R : rig.L).grip; if (obj.parent !== g) g.add(obj); obj.position.set(...pos); obj.rotation.set(...rot); obj.scale.setScalar(1 / rig.sc); obj.visible = true; setLayer(obj, LAY.get(rig.root) ?? 0); }
const dinoL = (r) => hold(r === C.miaR ? P_.dino2 : P_.dino, r, 'L', [0, -0.1, 0.45], [0, 0, 0]);

function buildShots() {
  const w = wS, e = wE;
  const SINK = ba(0, 0, -2.3);
  // ===== HOOK =====
  shot(0, 'hook benny vs grinning reflection', (t) => {
    bathNight({ ki: 30 }); M.bath.visible = true;
    roomOnly(C.benny); act(C.benny, t, { pos: ba(1.3, 0, -1.8), yaw: 0.45, keys: [[0, 'recoil']], faces: [[0, 'terror']], look: [-0.7, 0.1] });
    act(C.bennyR, t, { pos: ba(0.2, 0, -2.4), yaw: PI - 0.25, keys: [[0, 'idle'], [0.3, { shR: [-2.5, 0, -0.5], elR: [-0.6, 0, 0] }, 'io', 0.5]], faces: [[0, GRIN]], noBlink: true, look: [0, 0], extra: (tt, p) => ({ ...p, elR: [-0.6 + 0.35 * Math.sin(tt * 5), 0, 0], neck: [0, 0, 0.25] }) });
    hit(0.04, { z: 0.14, sh: 0.9, ds: 0.2, ca: 1.2 });
    cam(t, [[0, ba(4.4, 5.6, 6.2), ba(0.2, 5.4, -3.5), 50], [w(9), ba(4.1, 5.6, 5.4), ba(0.2, 5.5, -3.5), 48, 0, 'lin']], { ap: 0.15 });
  });
  shot(9, 'run', (t) => {
    bathNight({ ki: 30 }); M.bath.visible = true;
    roomOnly(C.benny); act(C.benny, t, { keys: [[0, 'idle']], faces: [[0, 'panic']], walk: { path: [[BA[0] + 1.0, -2.6], [BA[0] + 9, 6]], t0: w(9) - 0.05, t1: w(10) + 0.3, run: true } });
    act(C.bennyR, t, { pos: ba(0.2, 0, -2.4), yaw: PI - 0.25, keys: [[0, 'idle']], faces: [[0, GRIN]], noBlink: true, extra: (tt, p) => ({ ...p, neck: [0, 0, 0.25] }) });
    hit(w(9), { z: 0.1, sh: 0.6, ca: 0.8 });
    cam(t, [[w(9) - 0.1, ba(3.4, 5.0, 2.6), ba(0, 5.4, -4.8), 54], [w(10), ba(3.6, 5.0, 2.4), ba(0, 5.4, -4.8), 54]], { ap: 0.2 });
  });
  shot(10, 'not your reflection anymore', (t) => {
    bathNight({ ki: 22 }); M.bath.visible = true;
    act(C.bennyR, t, { keys: [[0, 'idle']], faces: [[0, GRIN]], noBlink: true, walk: { path: [[BA[0] + 0.2, -1.2], [BA[0] + 0.2, -3.6]], t0: w(10), t1: w(15) + 0.4, noYaw: true }, yaw: PI, extra: (tt, p) => ({ ...p, neck: [0, 0, 0.3 * S(w(13), w(15), tt)] }) });
    cam(t, [[w(10) - 0.1, ba(0.9, 5.0, 1.5), ba(0.2, 5.4, -5.7), 40], [w(16), ba(0.6, 5.1, 0.2), ba(0.2, 5.4, -5.7), 38, 0, 'lin']], { ap: 0.3 });
    st.vign = 0.5;
  });
  shot(16, 'its the mirror thing', (t) => {
    bathNight({ ki: 14, exp: 0.85 }); M.bath.visible = true; setLayer(MT.g, 1);
    mo(t, { pos: ba(0.2, 0, -1.6), yaw: PI, s: 0.62, grin: S(w(18), w(20), t), twitch: true, reach: [[-0.2, -0.3], [-0.1, -0.2]] });
    hit(w(18), { z: 0.14, sh: 0.7, ca: 1.2, ds: 0.4 });
    cam(t, [[w(16) - 0.1, ba(0.5, 5.2, 0.6), ba(0.2, 5.7, -5.7), 38], [w(20), ba(0.4, 5.3, -0.2), ba(0.2, 5.9, -5.7), 34, 0, 'lin']], { ap: 0.3 });
    st.vign = 0.6;
  });
  shot(20, 'look at it for three seconds', (t) => {
    roomBase({ ki: 26 }); M.room.visible = true;
    act(C.folk[1], t, { pos: rm(0, 0, -1.9), yaw: PI, keys: [[0, 'idle']], faces: [[0, 'neutral'], [w(24), 'frozen']] });
    roomOnly(C.folk[1]);
    act(C.folkR, t, { pos: rm(0, 0, -1.9), yaw: PI, keys: [[0, 'idle']], faces: [[0, 'neutral'], [w(24), GRIN]], noBlink: true });
    mcam(t, C.folkR.headWorld(), -5.6, [[w(20) - 0.1, rm(2.8, 6.0, 1.6), 40], [w(28), rm(2.3, 5.9, 0.6), 34, 'lin']], { ap: 0.3 });
  });
  shot(28, 'pulls you into the glass', (t) => {
    roomBase({ ki: 26 }); M.room.visible = true; const k = S(w(28), w(32), t), tg = w(31);
    roomOnly(C.folk[1]);
    if (t < tg) act(C.folk[1], t, { pos: rm(0, lerp(0, 0.6, k), lerp(-1.9, -5.2, k)), yaw: PI, pitch: -0.25 * k, keys: [[0, 'idle'], [w(28), { shL: [-1.8, 0, 0.3], shR: [-1.8, 0, -0.3] }, 'io', 0.4]], faces: [[0, 'terror']], s: lerp(1, 0.6, k) });
    act(C.folkR, t, { pos: rm(0, 0, lerp(-1.9, -3.8, k)), yaw: PI, keys: [[0, 'idle'], [w(28), { shL: [-1.8, 0, 0.3], shR: [-1.8, 0, -0.3] }, 'io', 0.4]], faces: [[0, t < tg ? GRIN : 'terror']], noBlink: true });
    FX.sparkBurst(rm(0, 4.5, -5.6), t, tg, 26, 3.2, 0.8, 5, '#cfefff'); FX.poof(rm(0, 4.5, -5.4), t, tg, 0.6, 2, 0.5);
    hit(tg, { z: 0.12, sh: 0.6, ca: 1.0 });
    cam(t, [[w(28) - 0.1, rm(4.5, 5.0, 4.5), rm(0, 4.6, -4.5), 46], [w(33), rm(4.2, 5.0, 3.6), rm(0, 4.6, -4.5), 44]], { ap: 0.25 });
  });
  shot(33, 'walks out as you', (t) => {
    roomBase({ ki: 20, exp: 0.88 }); M.room.visible = true;
    roomOnly(C.folk[1]);
    act(C.folk[1], t, { keys: [[0, 'idle']], faces: [[0, GRIN]], noBlink: true, post: FLIP, walk: { path: [[RM[0], -5.3], [RM[0] + 0.3, 0.8]], t0: w(33) - 0.1, t1: w(38) } });
    FX.sparkBurst(rm(0, 4.5, -5.4), t, w(33) - 0.1, 20, 2.5, 0.8, 9, '#cfefff');
    cam(t, [[w(33) - 0.1, rm(-1.5, 4.0, 7.5), rm(0.2, 4.8, -2), 42], [w(38), rm(-1.2, 4.4, 6.5), rm(0.2, 5.0, -0.5), 40]], { ap: 0.35 });
    st.vign = 0.5;
  });
  // ===== EXAMPLES =====
  const SHAVE = { shR: [-2.3, 0, -0.75], elR: [-1.7, 0, 0], wrR: [0, 0, 0] };
  const shaveX = (tt, p, amp = 1) => ({ ...p, shR: [-2.3 + 0.12 * Math.sin(tt * 6) * amp, 0, -0.75], elR: [-1.7 + 0.15 * Math.sin(tt * 6 + 1) * amp, 0, 0] });
  shot(38, 'henderson shaving', (t) => {
    bathNight({ ki: 36 }); M.bath.visible = true; P_.foam.forEach(f => f.visible = true);
    act(C.hen, t, { pos: SINK, yaw: PI, keys: [[0, SHAVE]], faces: [[0, 'neutral']], extra: shaveX }); hold(P_.razor, C.hen, 'R', [0, 0.1, 0.2], [0.3, 0, 0]);
    roomOnly(C.hen); act(C.henR, t, { pos: SINK, yaw: PI, keys: [[0, SHAVE]], faces: [[0, 'neutral']], extra: shaveX });
    mcam(t, C.henR.headWorld(), -5.66, [[w(38) - 0.1, ba(-3.6, 6.6, 2.4), 46], [w(45), ba(-3.2, 6.5, 1.6), 44, 'lin']], { ap: 0.25 });
  });
  shot(45, 'reflection put the razor down', (t) => {
    bathNight({ ki: 32 }); M.bath.visible = true; P_.foam.forEach(f => f.visible = true);
    act(C.hen, t, { pos: SINK, yaw: PI, keys: [[0, SHAVE]], faces: [[0, 'neutral']], extra: shaveX }); hold(P_.razor, C.hen, 'R', [0, 0.1, 0.2], [0.3, 0, 0]);
    roomOnly(C.hen); act(C.henR, t, { pos: SINK, yaw: PI, keys: [[0, SHAVE], [w(45) + 0.2, 'idle', 'io', 0.8]], faces: [[0, 'neutral'], [w(48), 'deadpan']], noBlink: true });
    mcam(t, C.henR.headWorld(), -5.66, [[w(45) - 0.1, ba(-2.8, 6.5, 0.4), 36, 0, -0.6], [w(49), ba(-2.5, 6.4, -0.3), 32, 'lin', -0.6]], { ap: 0.35 });
  });
  shot(49, 'and smiled', (t) => {
    bathNight({ ki: 26, exp: 0.88 }); M.bath.visible = true; P_.foam.forEach(f => f.visible = true);
    act(C.hen, t, { pos: SINK, yaw: PI, keys: [[0, SHAVE]], faces: [[0, 'neutral']], extra: shaveX }); roomOnly(C.hen);
    act(C.henR, t, { pos: SINK, yaw: PI, keys: [[0, 'idle']], faces: [[0, 'deadpan'], [w(50), GRIN]], noBlink: true, look: [0, 0] });
    hit(w(50), { z: 0.12, sh: 0.5, ca: 1.0, ds: 0.3 });
    mcam(t, C.henR.headWorld(), -5.66, [[w(49) - 0.1, ba(-2.2, 6.1, -1.0), 26], [w(51), ba(-2.0, 6.0, -1.3), 23, 'lin']], { ap: 0.5 });
    st.vign = 0.55;
  });
  shot(51, 'one two henderson frozen', (t) => {
    bathNight({ ki: 30 }); M.bath.visible = true; P_.foam.forEach(f => f.visible = true);
    roomOnly(C.hen); act(C.hen, t, { pos: SINK, yaw: PI, keys: [[0, SHAVE]], faces: [[0, 'frozen'], [w(52), 'terror']], freeze: w(51) + 0.1 }); hold(P_.razor, C.hen, 'R', [0, 0.1, 0.2], [0.3, 0, 0]);
    act(C.henR, t, { pos: SINK, yaw: PI, keys: [[0, 'idle']], faces: [[0, GRIN]], noBlink: true });
    const hb = C.hen.headWorld();
    for (const tk of [w(51), w(52)]) kick(t, tk, 0.3, 0.3);
    cam(t, [[w(51) - 0.1, add(hb, [-1.8, 0.7, -3.2]), add(hb, [0, 0.15, 0]), 36], [w(53), add(hb, [-1.5, 0.6, -2.8]), add(hb, [0, 0.15, 0]), 32, 0, 'lin']], { ap: 0.6 });
  });
  shot(53, 'spun around so fast', (t) => {
    bathNight({ ki: 34 }); M.bath.visible = true; P_.foam.forEach(f => f.visible = true); const k = S(w(53), w(55) + 0.2, t);
    roomOnly(C.hen); act(C.hen, t, { pos: SINK, yaw: PI + k * PI * 2.0, keys: [[0, SHAVE], [w(54), { shR: [-1.6, 0, -1.2], elR: [-0.3, 0, 0] }, 'snap', 0.2]], faces: [[0, 'panic']] }); hold(P_.razor, C.hen, 'R', [0, 0.1, 0.2], [0.3, 0, 0]);
    act(C.henR, t, { pos: SINK, yaw: PI, keys: [[0, 'idle']], faces: [[0, GRIN]], noBlink: true });
    for (let i = 0; i < 3; i++) FX.sparkBurst(add(C.hen.headWorld(), [0, -0.5, 0]), t, w(54) + i * 0.15, 10, 1.6, 0.5, 30 + i, '#ffffff');
    cam(t, [[w(53) - 0.1, ba(4.2, 5.4, 3.0), ba(0, 5.4, -3.2), 48], [w(58), ba(4.0, 5.4, 2.4), ba(0, 5.4, -3.2), 46]], { ap: 0.2 });
  });
  shot(58, 'shaved off half his mustache', (t) => {
    bathNight({ ki: 38 }); C.hen.faceOpt.halfMus = t > w(61) ? 'L' : null;
    act(C.hen, t, { pos: SINK, yaw: 0.15, keys: [[0, 'idle'], [w(61), 'cheeks', 'back', 0.3]], faces: [[0, 'shock']] }); hold(P_.razor, C.hen, 'R', [0, 0.1, 0.2], [0.3, 0, 0]);
    hit(w(61), { z: 0.1, sh: 0.4, ca: 0.6, ds: 0 });
    const hb = C.hen.headWorld();
    cam(t, [[w(58) - 0.1, add(hb, [0.4, -0.3, 4.6]), add(hb, [0, -0.35, 0]), 34], [w(64), add(hb, [0.3, -0.3, 3.8]), add(hb, [0, -0.35, 0]), 34, 0, 'lin']], { ap: 0.6 });
  });
  shot(64, 'it never grew back', (t) => {
    night([-24, 0, -26], { li: 50, key: [-21, 8, -21], ki: 45, keyC: '#ffe0c0' }); C.hen.faceOpt.halfMus = 'L';
    act(C.hen, t, { pos: WD.HEN, yaw: 0.15, keys: [[0, 'idle'], [w(66), 'hips', 'io', 0.4]], faces: [[0, 'deadpan']] });
    act(C.folk[4], t, { pos: [-20.5, 0, -24.5], yaw: -0.9, keys: [[0, 'point']], faces: [[0, 'joy']] });
    act(C.folk[5], t, { pos: [-19.5, 0, -26.5], yaw: -1.2, keys: [[0, 'cheeks']], faces: [[0, 'joy']] });
    const hb = C.hen.headWorld();
    cam(t, [[w(64) - 0.1, add(hb, [3.8, -1.2, 8.5]), add(hb, [1.2, -1.4, 0]), 40], [w(68), add(hb, [3.2, -1.2, 7.4]), add(hb, [1.2, -1.4, 0]), 40]], { ap: 0.3 });
  }, false);
  const MSPEECH = (tt, p) => ({ ...p, shR: [-1.6 + 0.4 * Math.sin(tt * 3.1), 0, -0.6 + 0.3 * Math.sin(tt * 2.3)], elR: [-0.6 + 0.3 * Math.sin(tt * 4.2), 0, 0] });
  shot(68, 'mayor wasnt so lucky', (t) => {
    roomBase({ ki: 36 }); M.room.visible = true;
    act(C.mayor, t, { pos: rm(0.2, 0, -1.6), yaw: PI, keys: [[0, 'idle']], faces: [[0, 'proud']], talk: [[w(68), e(72), 0.9]], extra: MSPEECH });
    cam(t, [[w(68) - 0.1, rm(5.5, 5.6, 6.5), rm(0, 5.2, -4), 46], [w(73), rm(5.0, 5.6, 5.5), rm(0, 5.2, -4), 44]], { ap: 0.2 });
  });
  shot(73, 'practiced speech in the mirror an hour', (t) => {
    roomBase({ ki: 32 }); M.room.visible = true;
    roomOnly(C.mayor); act(C.mayor, t, { pos: rm(0.2, 0, -1.6), yaw: PI, keys: [[0, 'idle']], faces: [[0, 'proud']], talk: [[w(73), e(82), 0.9]], extra: MSPEECH });
    const stop = w(80);
    act(C.mayorR, t, { pos: rm(0.2, 0, -1.6), yaw: PI, keys: [[0, 'idle']], faces: [[0, 'proud'], [stop, 'creepy']], noBlink: t > stop, talk: [[w(73), stop, 0.9]], extra: (tt, p) => tt < stop ? MSPEECH(tt, p) : p });
    mcam(t, C.mayorR.headWorld(), -5.6, [[w(73) - 0.1, rm(3.0, 6.8, 1.6), 40, 0, -0.8], [w(83), rm(2.5, 6.7, 0.6), 34, 'lin', -0.5]], { ap: 0.3 });
  });
  const crowd = (t, faces, opt = {}) => { const spots = [[-4.5, 7.5], [-1.5, 8.5], [1.5, 8.2], [4.5, 7.6], [-3, 11], [3, 11]]; const rigs = [C.hen, C.folk[0], C.folk[2], C.folk[3], C.folk[4], C.folk[5]];
    spots.forEach(([x, z], i) => act(rigs[i], t, { pos: [H[0] + x, 0, H[2] + z], yaw: PI + (x > 0 ? 0.2 : -0.2), keys: [[0, opt.keys ? opt.keys(i) : 'idle']], faces: faces(i), extra: opt.extra })); };
  shot(83, 'next day best speech of his life', (t) => {
    night([H[0], 0, H[2] + 6], { li: 60, key: [H[0] - 4, 9, H[2] + 9], ki: 50, keyC: '#ffe6c8', rim: [H[0] + 5, 8, H[2] - 5], ri: 40, rimC: '#9fb8ff' }); C.hen.faceOpt.halfMus = 'L';
    act(C.mayor, t, { pos: [H[0], 0.0, H[2]], yaw: 0, keys: [[0, 'podium']], faces: [[0, 'creepy']], noBlink: true, post: FLIP });
    crowd(t, () => [[0, 'happy']]);
    cam(t, [[w(83) - 0.1, [H[0] + 2, 10, H[2] + 22], [H[0], 4.6, H[2]], 42], [w(94), [H[0] + 1.5, 9.5, H[2] + 18], [H[0], 5.0, H[2]], 40]], { ap: 0.15 });
  }, false);
  shot(94, 'short', (t) => {
    night([H[0], 0, H[2] + 6], { li: 60, key: [H[0] - 4, 9, H[2] + 9], ki: 50, keyC: '#ffe6c8' });
    act(C.mayor, t, { pos: [H[0], 0.0, H[2]], yaw: 0, keys: [[0, 'podium']], faces: [[0, 'creepy']], noBlink: true, talk: [[w(94), e(94), 1]], post: FLIP });
    const hb = C.mayor.headWorld();
    cam(t, [[w(94) - 0.1, add(hb, [0.8, -0.3, 5.5]), add(hb, [0, -0.4, 0]), 36], [w(95), add(hb, [0.6, -0.3, 4.8]), add(hb, [0, -0.4, 0]), 36]], { ap: 0.5 });
  }, false);
  shot(95, 'honest', (t) => {
    night([H[0], 0, H[2] + 6], { li: 60, key: [H[0] - 4, 9, H[2] + 9], ki: 40, keyC: '#ffe6c8' });
    act(C.mayor, t, { pos: [H[0], 0.0, H[2]], yaw: 0, keys: [[0, 'podium']], faces: [[0, 'creepy']], noBlink: true, talk: [[w(95), e(95), 1]], post: FLIP, extra: (tt, p) => ({ ...p, neck: [0, 0, 0.2 * S(w(95), w(96), tt)] }) });
    const hb = C.mayor.headWorld();
    cam(t, [[w(95) - 0.1, add(hb, [-1.2, -0.2, 3.6]), add(hb, [0, -0.2, 0]), 30], [w(96), add(hb, [-1.0, -0.2, 3.0]), add(hb, [0, -0.2, 0]), 30, 0, 'lin']], { ap: 0.6 });
    st.vign = 0.5;
  }, false);
  shot(96, 'thats how we knew crowd', (t) => {
    night([H[0], 0, H[2] + 6], { li: 60, key: [H[0], 9, H[2] + 14], ki: 45, keyC: '#ffe6c8' }); C.hen.faceOpt.halfMus = 'L';
    crowd(t, (i) => [[0, 'neutral'], [w(97) + i * 0.05, i % 2 ? 'shock' : 'scared']], { keys: (i) => i % 3 === 0 ? 'cheeks' : 'recoil' });
    cam(t, [[w(96) - 0.1, [H[0] - 0.5, 4.5, H[2] + 1.5], [H[0], 4.0, H[2] + 9], 52], [w(100), [H[0] - 0.5, 4.6, H[2] + 2.5], [H[0], 4.0, H[2] + 9], 50]], { ap: 0.2 });
  }, false);
  shot(100, 'tyler took one selfie', (t) => {
    clsBase(); const tf = w(106);
    act(C.tyler, t, { pos: cl(2, 0, 3.8), yaw: 0.3, keys: [[0, 'idle'], [w(102), PHONEUP, 'back', 0.3]], faces: [[0, 'happy'], [w(104), 'joy']] }); if (t > w(102)) hold(P_.phone, C.tyler, 'R', [0, 0.1, 0.1], [-0.3, PI, 0]);
    if (t > tf && t < tf + 0.12) st.flash = 0.7;
    FX.sparkBurst(add(C.tyler.gripWorld('R'), [0, 0.6, 0]), t, tf, 16, 2, 0.5, 4, '#cfefff');
    const hb = C.tyler.headWorld();
    cam(t, [[w(100) - 0.1, add(hb, [1.4, 0.3, 6.5]), add(hb, [0.4, -0.2, 0]), 40], [w(108), add(hb, [1.0, 0.3, 5.4]), add(hb, [0.4, -0.2, 0]), 40]], { ap: 0.4 });
  });
  const clsBase = () => warm(CL, [[cl(-6, 12, 4), '#ffe6c4', 40, 30], [cl(6, 10, 6), '#ffd9a8', 30, 28], [cl(10, 8, -1), '#7fb2ff', 20, 20]]);
  shot(108, 'now tyler writes backwards', (t) => {
    clsBase(); board(['CAT', 'DOG', 'SNOW'], true, -1);
    act(C.tyler, t, { pos: cl(-4.2, 0, -9.6), yaw: PI - 0.5, keys: [[0, { shL: [-2.4, 0, 0.3], elL: [-0.4, 0, 0] }]], faces: [[0, 'creepy']], post: FLIP, extra: (tt, p) => ({ ...p, shL: [-2.4 + 0.12 * Math.sin(tt * 9), 0, 0.3 + 0.1 * Math.sin(tt * 7)] }) });
    act(C.teach, t, { pos: cl(5.5, 0, -6.5), yaw: -0.9, keys: [[0, 'idle'], [w(110), 'chin', 'io', 0.3]], faces: [[0, 'confused']] });
    cam(t, [[w(108) - 0.1, cl(3, 7, 9), cl(-1, 6.5, -9), 48], [w(112), cl(2.5, 7, 7.5), cl(-1, 6.8, -9), 46]], { ap: 0.15 });
  });
  shot(112, 'everything', (t) => {
    clsBase(); board(['CAT', 'DOG', 'SNOW', 'HOMEWORK'], true, -1);
    cam(t, [[w(112) - 0.1, cl(0.5, 8.2, 2), cl(0, 8.2, -11.4), 46], [w(113), cl(0.4, 8.2, 0.5), cl(0, 8.2, -11.4), 46, 0, 'lin']], { ap: 0.1 });
  });
  shot(113, 'even his name', (t) => {
    clsBase(); board(['', '', '', 'TYLER'], true, 3);
    hit(w(115), { z: 0.08, sh: 0.3, ca: 0.6, ds: 0 });
    cam(t, [[w(113) - 0.1, cl(0, 7.8, 5.5), cl(0, 7.8, -11.4), 50], [w(116), cl(0, 7.8, 3.5), cl(0, 7.8, -11.4), 48, 0, 'lin']], { ap: 0.1 });
  });
  shot(116, 'whatever comes out is flipped', (t) => {
    clsBase(); board(['', '', '', 'TYLER'], true, 3);
    act(C.tyler, t, { pos: cl(-1.5, 0, -8.8), yaw: 0.1, keys: [[0, 'idle'], [w(119), { shL: [-2.6, 0, 0.5], elL: [-0.3, 0, 0] }, 'io', 0.4]], faces: [[0, GRIN]], noBlink: true, post: FLIP, extra: (tt, p) => ({ ...p, elL: [-0.3 + 0.4 * Math.sin(tt * 8), 0, 0], neck: [0, 0, 0.18] }) });
    const hb = C.tyler.headWorld();
    cam(t, [[w(116) - 0.1, add(hb, [0.6, 0.1, 6.0]), add(hb, [0, -0.6, 0]), 38], [w(125), add(hb, [0.4, 0.0, 3.8]), add(hb, [0, -0.3, 0]), 36, 0, 'lin']], { ap: 0.5 });
    st.vign = 0.5;
  });
  // ===== HOLLOWBROOK CHANGED =====
  shot(125, 'so hollowbrook changed', (t) => {
    night([0, 0, -2], { li: 70, key: [0, 10, 4], ki: 40, keyC: '#cfe0ff' });
    cam(t, [[w(125) - 0.1, [0, 8, 26], [0, 6.5, -6], 46], [w(128), [0, 7.5, 22], [0, 7, -6], 46]], { ap: 0.12 });
  }, false);
  shot(128, 'every mirror covered with a blanket', (t) => {
    roomBase({ ki: 34 }); const k = S(w(129), w(133), t);
    P_.roomBlanket.visible = true; P_.roomBlanket.position.set(RM[0], lerp(13.5, 4.75, k), RM[2] - 5.35); if (k < 1) M.room.visible = true;
    act(C.mom, t, { pos: rm(-2.6, 0, -3.6), yaw: PI - 0.6, keys: [[0, 'pointUp'], [w(133), 'thumb', 'back', 0.3]], faces: [[0, 'worried'], [w(134), 'proud']] });
    cam(t, [[w(128) - 0.1, rm(3.5, 5.8, 8), rm(-0.5, 5, -5), 46], [w(137), rm(3.0, 5.6, 7), rm(-0.5, 5, -5), 46]], { ap: 0.2 });
  });
  const CAR0 = [8, 0, 2.6];
  const dadInCar = (t, carPos, o = {}) => { P_.car.visible = true; P_.car.position.set(...carPos); P_.car.rotation.set(0, PI / 2, 0);
    act(C.dad, t, { pos: [carPos[0] + 0.6, -1.25, carPos[2] + 1.05], yaw: PI / 2, keys: [[0, o.pose || SIT]], faces: o.faces || [[0, 'proud']] }); };
  shot(137, 'cars have no side mirrors', (t) => {
    strBase({ li: 60 }); const x = lerp(30, 12, S(w(137), w(142), t, 0));
    dadInCar(t, [x, 0, 2.6], { faces: [[0, 'proud']] });
    cam(t, [[w(137) - 0.1, [x - 12, 6.5, 22], [x, 2.6, 2.6], 40], [w(142), [x - 11, 6.2, 20], [x, 2.6, 2.6], 40]], { ap: 0.15 });
  }, false);
  shot(142, 'so dad parks by sound', (t) => {
    strBase({ li: 60 });
    const x = lerp(12, 5.2, S(w(142), w(147), t));
    dadInCar(t, [x, 0, 2.6], { faces: [[0, 'think']] });
    P_.snowman.visible = true; P_.snowman.position.set(0, 0, 2.6); P_.snowman.scale.set(1, 1, 1); P_.smHead.visible = true; P_.smHead.position.set(0, 4.5, 2.6); P_.smHead.rotation.set(0, PI / 2, 0);
    cam(t, [[w(142) - 0.1, [x + 3.5, 4.2, 12.5], [x - 1.5, 2.8, 2.6], 46], [w(147), [x + 3.0, 4.1, 12], [x - 2.0, 2.8, 2.6], 46]], { ap: 0.15 });
  }, false);
  shot(147, 'crunch', (t) => {
    strBase({ li: 60 }); const tc = w(147);
    dadInCar(t, [5.2 - 0.4 * S(tc, tc + 0.1, t), 0, 2.6], { faces: [[0, 'think'], [tc + 0.1, 'deadpan']] });
    P_.snowman.visible = true; P_.snowman.position.set(0, 0, 2.6); P_.snowman.scale.set(1, 1 - 0.3 * S(tc, tc + 0.1, t), 1);
    const k = clamp((t - tc) / 0.9); P_.smHead.visible = true; P_.smHead.position.set(-6 * k, 4.5 + 8 * k - 14 * k * k, 2.6 + 2 * k); P_.smHead.rotation.set(k * 6, PI / 2 + k * 3, 0);
    FX.poof([0, 3, 2.6], t, tc, 0.55, 4, 0.5); hit(tc, { z: 0.14, sh: 1.0, ca: 1.2, ds: 0 });
    cam(t, [[w(147) - 0.1, [-8, 5, 19], [2, 3.0, 2.6], 44], [w(148), [-8.5, 5.2, 19.5], [1.5, 3.4, 2.6], 44]], { ap: 0.15 });
  }, false);
  shot(148, 'spoons are sanded', (t) => {
    livWarm(); P_.table.position.set(LV[0] + 2, 0, LV[2] + 3);
    act(C.benny, t, { pos: lv(2.0, 0, 5.4), yaw: PI, keys: [[0, { shR: [-1.9, 0, -0.3], elR: [-1.0, 0, 0] }]], faces: [[0, 'deadpan']], look: [0, 0.3] }); hold(P_.spoon, C.benny, 'R', [0, 0.2, 0.1], [0.4, 0, 0]);
    const gp = C.benny.gripWorld('R'), hb = C.benny.headWorld(); const mid = lerp3(gp, hb, 0.5);
    cam(t, [[w(148) - 0.1, add(mid, [1.6, 0.2, -5.6]), mid, 36], [w(151), add(mid, [1.3, 0.2, -4.8]), mid, 34, 0, 'lin']], { ap: 0.5 });
  });
  shot(151, 'mom cuts dads hair eyes closed', (t) => {
    livWarm(); P_.chair.position.set(LV[0] + 3, 0, LV[2] + 1); P_.chair.rotation.y = 0;
    act(C.dad, t, { pos: lv(3, 1.45, 1.1), yaw: 0, keys: [[0, SIT]], faces: [[0, 'worried']] });
    act(C.mom, t, { pos: lv(3.2, 0, -1.6), yaw: 0.1, keys: [[0, { shR: [-2.0, 0, -0.2], elR: [-0.7, 0, 0] }]], faces: [[0, 'happy']], eyesClosed: true, extra: (tt, p) => ({ ...p, shR: [-2.0 + 0.25 * Math.sin(tt * 5), 0, -0.2 + 0.25 * Math.sin(tt * 3.3)] }) });
    hold(P_.scis, C.mom, 'R', [0, 0.2, 0.2], [0.3, 0, 0]); const sn = Math.abs(Math.sin(t * 14)); P_.bl[0].rotation.z = 0.35 * sn; P_.bl[1].rotation.z = -0.35 * sn;
    for (let i = 0; i < 6; i++) FX.sparkBurst(C.dad.headWorld([0, 0.6, 0]), t, w(153) + i * 0.4, 6, 1.6, 0.8, 50 + i, '#6B3A22');
    cam(t, [[w(151) - 0.1, lv(-2.5, 6.0, 9.5), lv(3, 5.0, 0), 44], [w(160), lv(-2.0, 6.0, 8.5), lv(3, 5.0, 0), 42]], { ap: 0.25 });
  });
  shot(160, 'he looks brave', (t) => {
    livWarm(); P_.chair.position.set(LV[0] + 3, 0, LV[2] + 1);
    act(C.dad2, t, { pos: lv(3, 1.45, 1.1), yaw: 0, keys: [[0, { from: 'sit', ...{ shR: [-1.0, 0.3, -0.15], elR: [-1.6, 0, 0] } }]], faces: [[0, 'worried'], [w(162), 'proud']] });
    const hb = C.dad2.headWorld();
    cam(t, [[w(160) - 0.1, add(hb, [0.3, 0.2, 4.6]), add(hb, [0, -0.1, 0]), 36], [w(163), add(hb, [0.2, 0.2, 3.9]), add(hb, [0, -0.1, 0]), 36, 0, 'lin']], { ap: 0.6 });
  });
  // ===== THE RULE =====
  shot(163, 'henderson told me the only thing', (t) => {
    night([-24, 0, -26], { dark: true, li: 50, key: [-22, 7, -22], ki: 40, keyC: '#ffd28a' }); C.hen.faceOpt.halfMus = 'L';
    act(C.hen, t, { pos: [-24.5, 0, -27], yaw: 0.7, keys: [[0, 'idle'], [w(167), 'lean', 'io', 0.5]], faces: [[0, 'whisper']], talk: [[w(165), e(172), 0.3]] });
    act(C.benny, t, { pos: [-22.2, 0, -23.6], yaw: -2.5, keys: [[0, 'idle']], faces: [[0, 'worried']] });
    cam(t, [[w(163) - 0.1, [-14.5, 5.0, -21.5], [-23.4, 4.4, -25.6], 42], [w(173), [-15.5, 5.0, -22], [-23.4, 4.4, -25.6], 40]], { ap: 0.3 });
  }, false);
  shot(173, 'two mirrors face to face', (t) => {
    night([-24, 0, -26], { dark: true, li: 40, key: [-22, 7, -22], ki: 40, keyC: '#ffd28a' }); C.hen.faceOpt.halfMus = 'L';
    act(C.hen, t, { pos: [-24.5, 0, -27], yaw: 0.6, keys: [[0, { shL: [-1.6, 0, 0.35], elL: [-0.8, 0, 0], shR: [-1.6, 0, -0.35], elR: [-0.8, 0, 0] }]], faces: [[0, 'whisper']], talk: [[w(173), e(177), 1]] });
    const hb = C.hen.headWorld();
    for (let i = 0; i < 4; i++) FX.sparkBurst(add(hb, [0.8, -1.6, 1.4]), t, w(176) + i * 0.25, 8, 0.9, 0.6, 60 + i, '#cfefff');
    cam(t, [[w(173) - 0.1, add(hb, [2.6, -0.2, 3.8]), add(hb, [0, -0.5, 0]), 36], [w(178), add(hb, [2.0, -0.2, 3.0]), add(hb, [0, -0.4, 0]), 34, 0, 'lin']], { ap: 0.5 });
  }, false);
  shot(178, 'it gets lost in there forever', (t) => {
    tunBase(); setLayer(MT.g, 0);
    mo(t, { pos: tu(Math.sin(25 * 0.22) * 0.9, 1.2, -80), yaw: 0, s: 0.55, reach: [[-2.4, -0.3], [-2.2, -0.4]], dangle: true, scream: 0.5 });
    cam(t, [[w(178) - 0.1, tu(0, 5, 10), tu(0.6, 5, -40), 46], [w(184), tu(0, 5, 2), tu(0.8, 5, -40), 46, 0, 'lin']], { ap: 0.1 });
    st.vign = 0.6;
  });
  // ===== MIA (setup) =====
  shot(184, 'my little sister mia is five', (t) => {
    livWarm();
    act(C.mia, t, { pos: lv(1.5, 0, 3), yaw: -0.3, keys: [[0, 'idle'], [w(186), 'cheer', 'back', 0.3]], faces: [[0, 'joy']], extra: (tt, p) => ({ ...p, hy: (p.hy || 0) + 0.45 * Math.abs(Math.sin((tt - w(186)) * 6)) * (tt > w(186) ? 1 : 0) }) }); dinoL(C.mia);
    act(C.benny, t, { pos: lv(-2.2, 0, 1.6), yaw: 0.6, keys: [[0, 'idle']], faces: [[0, 'happy']] });
    cam(t, [[w(184) - 0.1, lv(2.6, 4.0, 8.4), lv(0.4, 3.2, 1), 46], [w(190), lv(2.4, 3.8, 7.6), lv(0.6, 3.0, 1.4), 44]], { ap: 0.3 });
  });
  shot(190, 'heart sticker on her right cheek', (t) => {
    livWarm();
    act(C.mia, t, { pos: lv(1.5, 0, 3), yaw: 0, keys: [[0, 'idle']], faces: [[0, 'happy']] }); dinoL(C.mia);
    const hb = C.mia.headWorld(); const cheek = C.mia.headWorld([-0.42, -0.12, 0.66]);
    FX.sparkBurst(add(cheek, [0, 0, 0.15]), t, w(197), 5, 0.35, 0.5, 8, '#ff7aa0');
    cam(t, [[w(190) - 0.1, add(hb, [0.4, 0.0, 3.6]), add(hb, [0, -0.1, 0]), 34], [w(202), add(hb, [0.1, -0.05, 2.5]), add(cheek, [0.1, 0, 0]), 30, 0, 'lin']], { ap: 0.6 });
  });
  shot(202, 'never lets go of mr wiggles', (t) => {
    livWarm(); const k = (t - w(202));
    act(C.mia, t, { pos: lv(1.5, 0, 3), yaw: k * 3.2, keys: [[0, 'idle'], [w(203), { shL: [-1.5, 0, 0.9], elL: [-0.9, 0, 0] }, 'io', 0.3]], faces: [[0, 'joy']] }); dinoL(C.mia);
    act(C.benny, t, { pos: lv(-2.2, 0, 1.6), yaw: 0.6, keys: [[0, 'idle'], [w(209), 'shrug', 'io', 0.3]], faces: [[0, 'deadpan']] });
    cam(t, [[w(202) - 0.1, lv(1.2, 3.8, 8.6), lv(0.2, 3.0, 2.4), 44], [w(212), lv(1.0, 3.6, 7.8), lv(0.2, 3.0, 2.4), 42]], { ap: 0.3 });
  });
  // ===== LAST NIGHT =====
  shot(212, 'last night power went out', (t) => {
    night([0, 0, 0], { li: 60, key: [0, 10, 6], ki: 30, keyC: '#ffe0c0' }); const tp = w(216);
    const on = t < tp ? 1 : (Math.floor((t - tp) * 20) % 3 === 0 && t < tp + 0.35 ? 0.6 : 0);
    WD.townPower(on); if (on < 0.5) { WD.pl[0].intensity = 0; WD.pl[1].intensity = 0; }
    cam(t, [[w(212) - 0.1, [-8, 9, 24], [-4, 6, -10], 48], [w(218), [-8, 9.5, 22], [-4, 6.5, -10], 48, 0, 'lin']], { ap: 0.1 });
    st.townPower = on;
    if (t > tp) kick(t, tp, 0.4, 0.3);
  }, false);
  shot(218, 'mom lit candles', (t) => {
    livDark(t, S(w(219), w(220), t), { exp: 1.1 });
    act(C.mom, t, { pos: lv(-3.2, 0, 7.6), yaw: 0.4, keys: [[0, { shR: [-1.6, 0, -0.3], elR: [-0.6, 0, 0] }]], faces: [[0, 'worried']] });
    act(C.benny, t, { pos: lv(1.6, 0, 4.4), yaw: 0.3, keys: [[0, 'idle']], faces: [[0, 'worried']] });
    act(C.mia, t, { pos: lv(-0.2, 0, 4.0), yaw: 0.1, keys: [[0, 'idle']], faces: [[0, 'neutral']] }); dinoL(C.mia);
    cam(t, [[w(218) - 0.1, lv(4.5, 4.6, -3), lv(-1.5, 3.4, 8.5), 44], [w(221), lv(4.2, 4.6, -2.2), lv(-1.5, 3.4, 8.5), 44]], { ap: 0.2 });
  });
  shot(221, 'and i realized something', (t) => {
    livDark(t, 1, { key: lv(1.0, 5, 7), ki: 8 });
    act(C.benny, t, { pos: lv(1.6, 0, 4.4), yaw: 0.1, keys: [[0, 'idle']], faces: [[0, 'neutral'], [w(223), 'think'], [w(224), 'scared']] });
    const hb = C.benny.headWorld();
    cam(t, [[w(221) - 0.1, add(hb, [0.6, 0.0, 3.8]), add(hb, [0, -0.2, 0]), 36], [w(225), add(hb, [0.5, 0.0, 3.1]), add(hb, [0, -0.2, 0]), 36, 0, 'lin']], { ap: 0.6 });
  });
  shot(225, 'the tv', (t) => {
    livDark(t, 1, { exp: 1.15 }); M.tv.visible = true;
    act(C.benny, t, { pos: lv(1.6, 0, 4.4), yaw: 0.1, keys: [[0, 'idle']], faces: [[0, 'scared']] });
    act(C.mia, t, { pos: lv(-0.2, 0, 4.0), yaw: 0.1, keys: [[0, 'idle']], faces: [[0, 'neutral']] }); dinoL(C.mia);
    hit(w(226), { z: 0.08, sh: 0.3, ca: 0.6, ds: 0 });
    cam(t, [[w(225) - 0.1, lv(-1.8, 5.2, 1.5), lv(0, 5, 9.8), 44], [w(227), lv(-1.4, 5.1, 2.6), lv(0, 5, 9.8), 42, 0, 'lin']], { ap: 0.2 });
  });
  shot(227, 'black shiny', (t) => {
    livDark(t, 1, { exp: 1.2 }); M.tv.visible = true;
    act(C.mia, t, { pos: lv(-0.2, 0, 4.0), yaw: 0.1, keys: [[0, 'idle']], faces: [[0, 'neutral']] }); dinoL(C.mia);
    FX.sparkBurst(lv(2.6, 6.2, 9.6), t, w(228), 6, 0.6, 0.5, 3, '#ffffff');
    cam(t, [[w(227) - 0.1, lv(-0.4, 4.4, 6.0), lv(-2.8, 3.9, 9.8), 36], [w(229), lv(-0.6, 4.3, 6.6), lv(-3.0, 3.9, 9.8), 34, 0, 'lin']], { ap: 0.4 });
  });
  shot(229, 'nobody covers the tv', (t) => {
    livDark(t, 1, { exp: 1.15 }); M.tv.visible = true;
    act(C.mia, t, { pos: lv(-0.2, 0, 6.4), yaw: 0, keys: [[0, 'idle']], faces: [[0, 'neutral']] }); dinoL(C.mia);
    act(C.benny, t, { pos: lv(3.4, 0, 2.0), yaw: 0.4, keys: [[0, 'idle']], faces: [[0, 'worried']] });
    cam(t, [[w(229) - 0.1, lv(-11, 6.5, 1.0), lv(0, 7.5, -9.5), 48], [w(233), lv(-11, 6.0, 1.8), lv(0, 4.8, 9.5), 48]], { ap: 0.15 });
  });
  const MIAT = lv(-0.2, 0, 7.4); // Mia in front of the TV
  shot(233, 'mia staring into it', (t) => {
    livDark(t, 1, { exp: 1.2, key: lv(-0.2, 4.3, 9.2), ki: 9, keyC: '#ffc890' }); M.tv.visible = true;
    roomOnly(C.mia); act(C.mia, t, { pos: MIAT, yaw: 0, keys: [[0, 'idle']], faces: [[0, 'creepy']] }); dinoL(C.mia);
    act(C.miaR, t, { pos: MIAT, yaw: 0, keys: [[0, 'idle']], faces: [[0, 'creepy']], noBlink: true }); dinoL(C.miaR);
    mcam(t, C.miaR.headWorld(), 9.77, [[w(233) - 0.1, lv(2.6, 4.5, 4.4), 40, 0, -0.4], [w(240), lv(2.2, 4.3, 5.2), 34, 'lin', -0.2]], { ap: 0.3 });
  });
  shot(240, 'mia dont look', (t) => {
    livDark(t, 1, { key: lv(1.6, 5, 6), ki: 8, exp: 1.15 });
    act(C.benny, t, { pos: lv(2.6, 0, 2.2), yaw: -0.5, keys: [[0, 'shout'], [w(241), { shR: [-1.6, 0, -0.1], elR: [-0.1, 0, 0] }, 'snap', 0.25]], faces: [[0, 'shout']], talk: [[w(240), e(242), 1.2]] });
    const hb = C.benny.headWorld();
    cam(t, [[w(240) - 0.1, add(hb, [-2.0, 0.2, 4.0]), add(hb, [0, -0.3, 0]), 38], [w(243), add(hb, [-1.6, 0.2, 3.4]), add(hb, [0, -0.3, 0]), 36]], { ap: 0.5 });
  });
  const tvCU = (t, face, o = {}) => {
    livDark(t, o.on ?? 1, { exp: 1.25, key: lv(-0.2, 4.3, 9.2), ki: 9, keyC: '#ffc890' }); M.tv.visible = true;
    roomOnly(C.mia); act(C.mia, t, { pos: MIAT, yaw: 0, keys: [[0, 'idle']], faces: [[0, 'creepy']] }); dinoL(C.mia);
    act(C.miaR, t, { pos: MIAT, yaw: 0, keys: [[0, 'idle']], faces: face, noBlink: true, extra: o.extra }); dinoL(C.miaR);
  };
  shot(243, 'one', (t) => { tvCU(t, [[0, 'creepy']]); kick(t, w(243), 0.25, 0.3);
    mcam(t, C.miaR.headWorld(), 9.77, [[w(243) - 0.1, lv(1.6, 4.1, 6.0), 26], [w(244), lv(1.5, 4.1, 6.2), 24, 'lin']], { ap: 0.4 }); });
  shot(244, 'two', (t) => { tvCU(t, [[0, 'creepy']], { extra: (tt, p) => ({ ...p, neck: [0, 0, 0.12] }) }); kick(t, w(244), 0.3, 0.3);
    mcam(t, C.miaR.headWorld(), 9.77, [[w(244) - 0.1, lv(1.4, 4.05, 6.5), 21], [w(245), lv(1.35, 4.05, 6.6), 20, 'lin']], { ap: 0.4 }); });
  shot(245, 'three', (t) => { tvCU(t, [[0, 'creepy'], [w(245), GRIN]], { extra: (tt, p) => ({ ...p, neck: [0, 0, 0.2] }) }); hit(w(245), { z: 0.16, sh: 0.9, ca: 1.4, ds: 0.5 });
    mcam(t, C.miaR.headWorld(), 9.77, [[w(245) - 0.1, lv(1.25, 4.0, 6.8), 17], [w(246), lv(1.2, 4.0, 6.9), 16, 'lin']], { ap: 0.4 }); st.vign = 0.6; });
  shot(246, 'the candles blew out', (t) => {
    const tb = w(248); livDark(t, 1 - S(tb - 0.05, tb + 0.1, t), { moon: 4, exp: 1.1 });
    for (let i = 0; i < 3; i++) FX.sparkBurst(lv(CANDLES[i][0], 3.7, CANDLES[i][2]), t, tb, 6, 0.8, 0.6, 70 + i, '#9a9aa0');
    cam(t, [[w(246) - 0.1, lv(-1.0, 3.8, 5.0), lv(-3.6, 3.2, 9.4), 40], [w(250), lv(-1.2, 3.8, 5.6), lv(-3.6, 3.2, 9.4), 40]], { ap: 0.4 });
  });
  // the fake (flipped) Mia: heart on the LEFT cheek, dino in the RIGHT hand
  const fake = (t, o = {}) => { roomOnly(C.mia); const r = act(C.mia, t, { pos: MIAT, yaw: o.yaw ?? PI, keys: o.keys || [[0, 'idle']], faces: o.faces || [[0, GRIN]], noBlink: true, post: FLIP, talk: o.talk, extra: o.extra, look: o.look }); dinoL(C.mia); return r; };
  shot(250, 'when they came back on mia turned around', (t) => {
    livDark(t, S(w(250) + 0.1, w(253), t), { exp: 1.15 }); M.tv.visible = true; const k = S(w(255), w(257) + 0.3, t);
    fake(t, { yaw: lerp(0, PI, k), faces: [[0, 'creepy']] });
    act(C.miaR, t, { pos: lv(-0.2, 0, 8.6), yaw: 0, keys: [[0, POUND]], faces: [[0, 'panic']], extra: (tt, p) => ({ ...p, elL: [-0.6 + 0.4 * Math.abs(Math.sin(tt * 9)), 0, 0], elR: [-0.6 + 0.4 * Math.abs(Math.sin(tt * 9 + 1.5)), 0, 0] }) });
    cam(t, [[w(250) - 0.1, lv(1.2, 3.6, 0.5), lv(-0.2, 3.2, 8.5), 40], [w(258), lv(1.0, 3.5, 1.8), lv(-0.2, 3.3, 8.5), 38, 0, 'lin']], { ap: 0.3 });
  });
  shot(258, 'and smiled', (t) => {
    livDark(t, 1, { key: lv(-0.2, 3.5, 4), ki: 6, keyC: '#ffb070', exp: 1.15 });
    fake(t, { faces: [[0, 'creepy'], [w(259), GRIN]] });
    hit(w(259), { z: 0.1, sh: 0.4, ca: 1.0, ds: 0.3 });
    const hb = C.mia.headWorld();
    cam(t, [[w(258) - 0.1, add(hb, [0.3, 0.0, -3.4]), add(hb, [0, -0.1, 0]), 34], [w(260), add(hb, [0.25, 0.0, -2.9]), add(hb, [0, -0.1, 0]), 34, 0, 'lin']], { ap: 0.6 });
    st.vign = 0.55;
  });
  shot(260, 'hi benny', (t) => {
    livDark(t, 1, { key: lv(-0.2, 3.5, 4), ki: 6, keyC: '#ffb070', exp: 1.15 });
    fake(t, { talk: [[w(260), e(261), 1.0]], extra: (tt, p) => ({ ...p, neck: [0, 0, 0.18] }) });
    const hb = C.mia.headWorld();
    cam(t, [[w(260) - 0.1, add(hb, [-0.4, -0.1, -2.6]), add(hb, [0, -0.1, 0]), 32], [w(262), add(hb, [-0.35, -0.1, -2.3]), add(hb, [0, -0.1, 0]), 32, 0, 'lin']], { ap: 0.6 });
  });
  shot(262, 'mr wiggles in her other hand', (t) => {
    livDark(t, 1, { key: lv(1.5, 4, 4), ki: 6, exp: 1.15 });
    fake(t, { keys: [[0, { shL: [-0.9, 0, 0.3], elL: [-0.9, 0, 0] }]] });
    const gp = C.mia.gripWorld('L');
    hit(w(267), { z: 0.06, sh: 0.2, ca: 0.5, ds: 0 });
    cam(t, [[w(262) - 0.1, add(gp, [-1.6, 1.0, -3.6]), add(gp, [0, 0.6, 0]), 38], [w(269), add(gp, [-1.2, 0.8, -2.8]), add(gp, [0, 0.5, 0]), 34, 0, 'lin']], { ap: 0.5 });
  });
  shot(269, 'heart sticker on the wrong cheek', (t) => {
    livDark(t, 1, { key: lv(-0.2, 3.5, 4), ki: 6, keyC: '#ff6a6a', exp: 1.15 });
    fake(t);
    const hb = C.mia.headWorld(); const ch = C.mia.headWorld([-0.42, -0.12, 0.66]);
    hit(w(276), { z: 0.12, sh: 0.6, ca: 1.2, ds: 0.3 }); FX.sparkBurst(ch, t, w(276), 10, 0.6, 0.5, 9, '#ff2d55');
    cam(t, [[w(269) - 0.1, add(hb, [0.0, 0.0, -3.2]), add(hb, [0, -0.1, 0]), 32], [w(278), add(ch, [0.1, 0.05, -1.6]), add(ch, [0, 0, 0]), 30, 0, 'lin']], { ap: 0.7 });
    st.vign = 0.6;
  });
  shot(278, 'behind her inside the tv real mia', (t) => {
    livDark(t, 1, { exp: 1.25, key: lv(-0.2, 4.3, 9.4), ki: 9, keyC: '#ffc890' }); M.tv.visible = true;
    fake(t, { yaw: PI + 0.2 });
    act(C.miaR, t, { pos: lv(-0.2, 0, 8.6), yaw: 0, keys: [[0, POUND]], faces: [[0, 'panic']], extra: (tt, p) => ({ ...p, elL: [-0.6 + 0.4 * Math.abs(Math.sin(tt * 9)), 0, 0], elR: [-0.6 + 0.4 * Math.abs(Math.sin(tt * 9 + 1.5)), 0, 0] }) }); dinoL(C.miaR);
    for (let i = 0; i < 8; i++) kick(t, w(287) + i * 0.17, 0.12, 0.12);
    const rh = C.miaR.headWorld(); cam(t, [[w(278) - 0.1, lv(3.4, 4.4, 3.2), lv(0.6, 3.8, 9.7), 44], [w(283), lv(3.0, 4.3, 4.2), mtg(lv(3.0, 4.3, 4.2), rh, 9.77, -0.3), 36], [w(291), lv(2.4, 4.1, 5.6), mtg(lv(2.4, 4.1, 5.6), rh, 9.77, -0.3), 24, 0, 'lin']], { ap: 0.3 });
  });
  shot(291, 'the thing tilted its head', (t) => {
    livDark(t, 1, { key: lv(-0.2, 3.5, 4), ki: 7, keyC: '#ff6a6a', exp: 1.15 });
    fake(t, { extra: (tt, p) => ({ ...p, neck: [0, 0, 0.9 * S(w(293), w(295) + 0.3, tt)] }) });
    const hb = C.mia.headWorld();
    cam(t, [[w(291) - 0.1, add(hb, [0.2, 0.0, -3.0]), add(hb, [0, -0.1, 0]), 32], [w(296), add(hb, [0.15, 0.0, -2.5]), add(hb, [0, -0.1, 0]), 32, 0, 'lin']], { ap: 0.6 });
    st.vign = 0.6;
  });
  shot(296, 'its smile got wider', (t) => {
    livDark(t, 1, { key: lv(-0.2, 3.5, 4), ki: 8, keyC: '#ff5050', exp: 1.15 });
    fake(t, { faces: [[0, wideGrin(0.4)], [w(299), wideGrin(0.8)], [w(301), wideGrin(1.4)]], extra: (tt, p) => ({ ...p, neck: [0, 0, 0.9] }) });
    hit(w(301), { z: 0.12, sh: 0.6, ca: 1.3, ds: 0.4 });
    const hb = C.mia.headWorld();
    cam(t, [[w(296) - 0.1, add(hb, [0.0, -0.1, -2.4]), add(hb, [0, -0.2, 0]), 30], [w(302), add(hb, [0.0, -0.15, -1.7]), add(hb, [0, -0.25, 0]), 28, 0, 'lin']], { ap: 0.7 });
    st.vign = 0.65;
  });
  shot(302, 'then i remembered hendersons rule', (t) => {
    livDark(t, 1, { key: lv(0.8, 5, 6), ki: 8, exp: 1.15 });
    act(C.benny, t, { pos: lv(0.8, 0, 3.6), yaw: 0.0, keys: [[0, 'idle'], [w(305), 'pointUp', 'back', 0.3]], faces: [[0, 'scared'], [w(304), 'think'], [w(306), 'angry']] });
    const hb = C.benny.headWorld();
    cam(t, [[w(302) - 0.1, add(hb, [0.5, 0.1, 3.6]), add(hb, [0, -0.2, 0]), 36], [w(307), add(hb, [0.4, 0.1, 3.0]), add(hb, [0, -0.2, 0]), 36, 0, 'lin']], { ap: 0.6 });
  });
  shot(307, 'i ran to the hallway mirror', (t) => {
    livDark(t, 1, { exp: 1.15 });
    act(C.benny, t, { keys: [[0, 'idle']], faces: [[0, 'angry']], walk: { path: [[LV[0] + 0.8, 3.6], [LV[0] + 0.4, -5.8]], t0: w(307), t1: w(312) + 0.2, run: true } });
    fake(t, { yaw: PI + 0.6 });
    cam(t, [[w(307) - 0.1, lv(-7, 5.5, 6), lv(0, 5.5, -6), 50], [w(313), lv(-6.5, 5.8, 5), lv(0, 6.5, -8), 50]], { ap: 0.15 });
  });
  shot(313, 'the one right across from the tv', (t) => {
    livDark(t, 1, { exp: 1.2 }); M.tv.visible = true;
    act(C.benny, t, { pos: lv(0.4, 0, -5.8), yaw: PI, keys: [[0, { shL: [-2.6, 0, 0.3], elL: [-0.3, 0, 0], shR: [-2.6, 0, -0.3], elR: [-0.3, 0, 0] }]], faces: [[0, 'angry']] });
    fake(t, { yaw: lerp(PI + 0.6, PI + PI, S(w(314), w(318), t)), faces: [[0, GRIN]] });
    cam(t, [[w(313) - 0.1, lv(4.6, 6.4, 9.2), lv(-0.2, 6.2, -8), 50], [w(320), lv(4.3, 6.4, 8.4), lv(-0.2, 6.4, -8), 48]], { ap: 0.1 });
  });
  shot(320, 'ripped off the blanket', (t) => {
    livDark(t, 1, { exp: 1.2 }); const tr = w(322); const k = clamp((t - tr) / 0.8);
    M.liv.visible = t > tr;
    P_.livBlanket.position.set(LV[0] + 0.3 * k, 9.0 - 7 * k * k, LV[2] - 9.45 + 7 * k); P_.livBlanket.rotation.set(-1.4 * k, 0.3 * k, 0.4 * k);
    act(C.benny, t, { pos: lv(0.4, 0, -5.8), yaw: PI, keys: [[0, { shL: [-2.6, 0, 0.3], elL: [-0.3, 0, 0], shR: [-2.6, 0, -0.3], elR: [-0.3, 0, 0] }], [tr, { shL: [-0.6, 0, 0.5], elL: [-0.3, 0, 0], shR: [-0.6, 0, -0.5], elR: [-0.3, 0, 0] }, 'snap', 0.25]], faces: [[0, 'angry'], [tr, 'shout']] });
    hit(tr + 0.05, { z: 0.14, sh: 0.8, ca: 1.0, ds: 0 });
    cam(t, [[w(320) - 0.1, lv(3.5, 5.0, 2.5), lv(0, 8, -9.6), 46], [w(326), lv(3.2, 5.0, 1.5), lv(0, 8.5, -9.6), 44]], { ap: 0.2 });
  });
  shot(326, 'two mirrors face to face', (t) => {
    livDark(t, 1, { exp: 1.2 }); M.liv.visible = true; M.tv.visible = true; P_.livBlanket.position.y = -50;
    fake(t, { yaw: PI / 2, faces: [[0, GRIN], [w(328), 'shock']] });
    for (let i = 0; i < 6; i++) FX.sparkBurst(lv(0, 6, 1.5), t, w(326) + i * 0.3, 10, 4, 0.8, 80 + i, '#cfefff');
    cam(t, [[w(326) - 0.1, lv(3.8, 6.2, 8.6), lv(0, 8.2, -9.7), 46, 0], [w(331), lv(2.6, 6.8, 4.5), lv(0, 8.8, -9.7), 40, 0, 'lin']], { ap: 0.1 });
  });
  shot(331, 'a tunnel that goes on forever', (t) => {
    tunBase();
    cam(t, [[w(331) - 0.1, tu(0, 5, 8), tu(0.5, 5, -60), 50], [w(337), tu(0.4, 5, -18), tu(1.0, 5, -80), 50, 0, 'lin']], { ap: 0.1 });
  });
  shot(337, 'the mirror thing screamed', (t) => {
    livDark(t, 1, { key: lv(-0.2, 6, 4), ki: 12, keyC: '#bfe6ff', exp: 1.2 }); M.liv.visible = true; P_.livBlanket.position.y = -50; const tr = w(338) - 0.05;
    if (t < tr) fake(t, { yaw: PI });
    else { setLayer(MT.g, 2); mo(t, { pos: lv(-0.2, 0, 7.4), yaw: PI, s: lerp(0.5, 0.75, S(tr, tr + 0.3, t)), scream: S(tr, w(340), t), reach: [[-1.6, -0.4], [-1.5, -0.5]], twitch: true }); }
    FX.shatter(lv(-0.2, 3.6, 7.4), t, tr, 22, 1.4, 3, 0.6); FX.sparkBurst(lv(-0.2, 4, 7.4), t, tr, 30, 4, 0.9, 6, '#dff4ff');
    hit(tr, { z: 0.18, sh: 1.2, ca: 1.6, ds: 0.5 }); hit(w(340), { z: 0.1, sh: 0.8, ca: 1.0 });
    cam(t, [[w(337) - 0.1, lv(0.8, 4.0, 1.5), lv(-0.2, 4.5, 7.4), 44], [w(341), lv(0.6, 4.4, 0.5), lv(-0.2, 6.0, 7.4), 48]], { ap: 0.25 });
  });
  shot(341, 'pulled into the tunnel deeper and deeper', (t) => {
    tunBase(); setLayer(MT.g, 0); const k = S(w(341), w(350), t);
    const z = lerp(-4, -70, Math.pow(k, 1.4)); const i = -z / 3.2;
    mo(t, { pos: tu(Math.sin(i * 0.22) * 0.9, 1.0, z), yaw: 0, pitch: 0.2, s: 0.55, scream: 0.9, reach: [[-2.3, -0.2], [-2.0, -0.3]], dangle: true, twitch: true });
    cam(t, [[w(341) - 0.1, tu(0, 5.5, 8), tu(0, 4.5, -20), 44], [w(350), tu(0, 5.5, 4), tu(0.6, 4.5, -60), 40]], { ap: 0.1 });
  });
  shot(350, 'until it was gone', (t) => {
    tunBase(); setLayer(MT.g, 0); const tg = w(353);
    if (t < tg) mo(t, { pos: tu(Math.sin(24 * 0.22) * 0.9, 1.5, -78), yaw: 0, s: 0.55, scream: 0.7, reach: [[-2.3, -0.2], [-2.0, -0.3]], dangle: true });
    FX.poof(tu(Math.sin(24 * 0.22) * 0.9, 4, -78), t, tg, 2.5, 7, 0.6); FX.sparkBurst(tu(0.8, 4, -78), t, tg, 30, 6, 0.8, 7, '#dff4ff');
    P_.frames.forEach((F, j) => { F.m.emissiveIntensity = (2.6 * F.k + 0.05) * (1 - 0.85 * S(tg, tg + 0.6, t)); });
    cam(t, [[w(350) - 0.1, tu(0, 5.2, 0), tu(0.8, 4.5, -78), 30], [w(354), tu(0, 5.2, -4), tu(0.8, 4.5, -78), 28, 0, 'lin']], { ap: 0.1 });
  });
  shot(354, 'mia fell out of the tv', (t) => {
    livDark(t, 1, { key: lv(0, 6, 6), ki: 14, keyC: '#ffe0c0', exp: 1.2 }); M.tv.visible = true; M.liv.visible = true; P_.livBlanket.position.y = -50;
    const k = S(w(355), w(361) + 0.2, t);
    act(C.mia, t, { pos: lv(-0.2, 3.5 * Math.sin(k * PI) * 0.6 + 0.0, lerp(9.6, 4.6, k)), yaw: PI, pitch: lerp(-0.6, 0, k), keys: [[0, 'cheer']], faces: [[0, 'panic'], [w(359), 'joy']], s: lerp(0.4, 1, S(w(355), w(357), t)) }); dinoL(C.mia);
    act(C.benny, t, { pos: lv(-0.2, 0, 2.6), yaw: 0, keys: [[0, 'idle'], [w(358), HUG, 'io', 0.4]], faces: [[0, 'hopeful']] });
    FX.sparkBurst(lv(-0.2, 5, 9.4), t, w(355), 30, 4, 0.9, 11, '#dff4ff');
    cam(t, [[w(354) - 0.1, lv(4.5, 4.4, -0.5), lv(-0.2, 4.0, 7.0), 46], [w(361), lv(4.0, 4.2, 0.0), lv(-0.2, 3.6, 5.0), 44]], { ap: 0.25 });
  });
  shot(361, 'right into my arms', (t) => {
    livWarm(); WD.lamp(2, lv(0, 6, 4), '#ffe0c0', 20, 20);
    act(C.benny, t, { pos: lv(-0.2, 0, 2.6), yaw: 0, keys: [[0, HUG]], faces: [[0, 'joy']] });
    act(C.mia, t, { pos: lv(-0.2, 1.4, 3.6), yaw: PI, keys: [[0, HUG]], faces: [[0, 'joy']] }); dinoL(C.mia);
    const hb = C.benny.headWorld();
    cam(t, [[w(361) - 0.1, add(hb, [7.0, 0.2, 0.6]), add(hb, [0, -0.8, 0.5]), 40], [w(365), add(hb, [6.2, 0.2, 0.6]), add(hb, [0, -0.8, 0.5]), 40]], { ap: 0.3 });
  });
  // ===== THE TOWN WINS =====
  shot(365, 'that night everyone it ever took', (t) => {
    night([0, 0, -2], { li: 70, key: [0, 10, 4], ki: 30, keyC: '#cfe0ff' });
    P_.gates.forEach((g, i) => { g.visible = true; g.userData.pl.material.emissiveIntensity = 2 + 1.5 * Math.sin(t * 5 + i); });
    for (let i = 0; i < 4; i++) FX.sparkBurst(add(P_.gates[i].position.toArray(), [0, 4.5, 0.5]), t, w(365) + i * 0.2, 14, 3, 1.0, 20 + i, '#dff4ff');
    cam(t, [[w(365) - 0.1, [-2, 6, 18], [-2, 5, -7], 52], [w(371), [-2, 5.6, 15], [-2, 5, -7], 50]], { ap: 0.1 });
  }, false);
  shot(371, 'walked out of every mirror', (t) => {
    night([0, 0, -2], { li: 70, key: [0, 10, 4], ki: 30, keyC: '#cfe0ff' });
    P_.gates.forEach((g, i) => { g.visible = true; g.userData.pl.material.emissiveIntensity = 2 + 1.5 * Math.sin(t * 5 + i); });
    const rigs = [C.folk[1], C.mayor, C.tyler, C.folk[0]];
    rigs.forEach((r, i) => { const [x, z] = [P_.gates[i].position.x, P_.gates[i].position.z]; act(r, t, { keys: [[0, 'idle'], [w(375) + i * 0.1, 'cheer', 'back', 0.3]], faces: [[0, 'confused'], [w(375), 'joy']], walk: { path: [[x, z - 0.5], [x + 0.3, z + 4]], t0: w(371) + i * 0.25, t1: w(375) + i * 0.25 } }); });
    cam(t, [[w(371) - 0.1, [-2, 4.6, 14], [-2, 4, -6], 50], [w(378), [-2, 4.4, 12], [-2, 4, -6], 50]], { ap: 0.15 });
  }, false);
  shot(378, 'tyler wrote his name the right way', (t) => {
    clsBase(); board(['', '', '', 'TYLER'], false, 3);
    act(C.tyler, t, { pos: cl(-5.5, 0, -9.4), yaw: 0.25, keys: [[0, 'idle'], [w(381), 'thumb', 'back', 0.3]], faces: [[0, 'joy']] });
    act(C.teach, t, { pos: cl(6, 0, -8.6), yaw: -0.4, keys: [[0, 'cheer']], faces: [[0, 'joy']] });
    cam(t, [[w(378) - 0.1, cl(0, 7.4, 8), cl(0, 6.6, -11), 54], [w(385), cl(0, 7.2, 6.5), cl(0, 6.6, -11), 52]], { ap: 0.1 });
  });
  shot(385, 'mayor speech three hours', (t) => {
    night([H[0], 0, H[2] + 6], { li: 60, key: [H[0] - 4, 9, H[2] + 9], ki: 50, keyC: '#ffe6c8', rim: [H[0] + 5, 8, H[2] - 5], ri: 40, rimC: '#9fb8ff' }); C.hen.faceOpt.halfMus = 'L';
    act(C.mayor, t, { pos: [H[0], 0.0, H[2]], yaw: 0, keys: [[0, 'podium'], [w(390), 'cheer', 'io', 0.4]], faces: [[0, 'joy']], talk: [[w(385), w(395), 1]] });
    crowd(t, (i) => [[0, i === 0 || i === 4 ? 'sleep' : 'happy']], { keys: (i) => i === 0 || i === 4 ? 'idle' : 'cheer' });
    cam(t, [[w(385) - 0.1, [H[0] + 3, 10, H[2] + 18], [H[0], 4.4, H[2] + 4], 46], [w(395), [H[0] + 2.5, 9.5, H[2] + 15], [H[0], 4.4, H[2] + 4], 44]], { ap: 0.15 });
  }, false);
  shot(395, 'wed never been happier', (t) => {
    night([0, 0, 0], { li: 70, key: [0, 10, 6], ki: 40, keyC: '#ffe0c0' });
    act(C.benny, t, { pos: [-1.2, 0, 2.5], yaw: 0.1, keys: [[0, 'cheer']], faces: [[0, 'joy']], extra: (tt, p) => ({ ...p, hy: (p.hy || 0) + 0.35 * Math.abs(Math.sin(tt * 5)) }) });
    act(C.mia, t, { pos: [0.8, 0, 2.8], yaw: -0.1, keys: [[0, 'cheer']], faces: [[0, 'joy']], extra: (tt, p) => ({ ...p, hy: (p.hy || 0) + 0.35 * Math.abs(Math.sin(tt * 5 + 1)) }) }); dinoL(C.mia);
    act(C.dad2, t, { pos: [-3.6, 0, 1.2], yaw: 0.3, keys: [[0, 'cheer']], faces: [[0, 'joy']] });
    act(C.mom, t, { pos: [3.2, 0, 1.0], yaw: -0.3, keys: [[0, 'cheer']], faces: [[0, 'joy']] });
    act(C.hen, t, { pos: [-6.2, 0, -0.5], yaw: 0.4, keys: [[0, 'thumb']], faces: [[0, 'proud']] }); C.hen.faceOpt.halfMus = 'L';
    for (let i = 0; i < 5; i++) FX.sparkBurst([-4 + i * 2, 9, -2], t, w(395) + i * 0.3, 14, 3, 1.0, 40 + i, ['#ff4a4a', '#4aff7a', '#ffd84a', '#4ab8ff', '#ff6ae0'][i]);
    cam(t, [[w(395) - 0.1, [0, 4.4, 14], [-0.5, 4.0, 1], 44], [w(399), [0, 4.2, 12], [-0.5, 4.2, 1], 44]], { ap: 0.2 });
  }, false);
  // ===== TWIST =====
  const BRX = (amp) => (tt, p) => ({ ...p, shR: [-1.75 + 0.05 * Math.sin(tt * 13) * amp, 0.12 * Math.sin(tt * 13) * amp, -0.55], elR: [-1.6 + 0.1 * Math.sin(tt * 13 + 1) * amp, 0, 0] });
  shot(399, 'this morning brushed my teeth', (t) => {
    bathMorning(); M.bath.visible = true; P_.bathWin.visible = true;
    act(C.benny, t, { pos: SINK, yaw: PI, keys: [[0, BRUSH]], faces: [[0, 'happy']], extra: BRX(1) }); hold(P_.brush, C.benny, 'R', [0, 0.2, 0.15], [1.4, 0, 0]);
    roomOnly(C.benny); act(C.bennyR, t, { pos: SINK, yaw: PI, keys: [[0, BRUSH]], faces: [[0, 'happy']], extra: BRX(1) }); hold(P_.brush2, C.bennyR, 'R', [0, 0.2, 0.15], [1.4, 0, 0]);
    mcam(t, C.bennyR.headWorld(), -5.66, [[w(399) - 0.1, ba(-3.8, 6.6, 3.4), 46, 0, -0.5], [w(415), ba(-2.8, 6.2, 0.8), 36, 'io', -0.3]], { ap: 0.25 });
  });
  const TB = w(416);
  const twistRigs = (t, o = {}) => {
    roomOnly(C.benny); act(C.benny, t, { pos: SINK, yaw: PI, keys: [[0, BRUSH]], faces: [[0, 'happy'], [TB, 'neutral'], [w(419), 'frozen']], freeze: TB, freezeFace: false, extra: BRX(1) });
    act(C.bennyR, t, { pos: SINK, yaw: PI, keys: [[0, BRUSH]], faces: o.rf || [[0, 'happy']], noBlink: t > TB, extra: (tt, p) => BRX(o.stopAt && tt > o.stopAt ? 0 : 1)(tt, p) });
    hold(P_.brush2, C.bennyR, 'R', [0, 0.2, 0.15], [1.4, 0, 0]);
  };
  shot(415, 'i stopped brushing', (t) => {
    bathMorning(); M.bath.visible = true; P_.bathWin.visible = true;
    twistRigs(t); hold(P_.brush, C.benny, 'R', [0, 0.2, 0.15], [1.4, 0, 0]);
    const hb = C.benny.headWorld();
    cam(t, [[w(415) - 0.1, add(hb, [-1.5, 0.1, -2.4]), add(hb, [0, -0.2, 0]), 36], [w(418), add(hb, [-1.2, 0.1, -2.0]), add(hb, [0, -0.2, 0]), 32, 0, 'lin']], { ap: 0.6 });
  });
  shot(418, 'my reflection didnt', (t) => {
    bathMorning(); M.bath.visible = true; P_.bathWin.visible = true; st.desat = 0.15;
    twistRigs(t, { rf: [[0, 'happy']] }); hold(P_.brush, C.benny, 'R', [0, 0.2, 0.15], [1.4, 0, 0]);
    hit(w(420), { z: 0.1, sh: 0.4, ca: 1.0, ds: 0.3 });
    mcam(t, C.bennyR.headWorld(), -5.66, [[w(418) - 0.1, ba(-2.6, 5.9, -0.2), 32, 0, -0.4], [w(421), ba(-2.3, 5.8, -0.8), 28, 'lin', -0.3]], { ap: 0.45 });
  });
  shot(421, 'one two ending', (t) => {
    bathMorning(); M.bath.visible = true; P_.bathWin.visible = true; st.desat = 0.25;
    twistRigs(t, { rf: [[0, 'happy'], [w(421), 'creepy'], [w(422), GRIN]], stopAt: w(421) });
    hold(P_.brush, C.benny, 'R', [0, 0.2, 0.15], [1.4, 0, 0]);
    hit(w(422), { z: 0.08, sh: 0.3, ca: 0.8, ds: 0.3, hold: true });
    mcam(t, C.bennyR.headWorld(), -5.66, [[w(421) - 0.1, ba(-2.0, 5.5, -1.2), 22], [T.duration, ba(-1.8, 5.45, -1.6), 17, 'lin']], { ap: 0.5, hand: 0.03 });
    st.vign = 0.6; st.fade = S(T.duration - 0.25, T.duration, t);
  });
}

export function frameState(f) {
  const t = f / 30; st = { time: t }; hits = []; shake = 0; FX.resetFx(); hideAll();
  let k = 0; while (k < SH.length - 1 && t >= start(k + 1)) k++;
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
  const col = (c >= 173 && c <= 183) ? '#9CFF6A' : (c >= 240 && c <= 242) ? '#7FE3FF' : (c >= 260 && c <= 261) ? '#FF9AD5' : '#FFE53E';
  const big = /^(RUN|CRUNCH|THREE|WRONG|SCREAMED|GONE|DIDN'T|FOREVER|FLIPPED|BRAVE|HONEST)$/.test(txt);
  return { words: [txt], act: 0, k: t - wd.s, k0: t - wd.s + 0.05, big, color: big ? '#FF3B5C' : col, y: 0.72 };
}
function label(ctx, txt, x, y, size, fill, rot = 0, s = 1) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.font = `${size}px Lucky`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round'; ctx.lineWidth = size * 0.22; ctx.strokeStyle = '#0b0710'; ctx.strokeText(txt, 0, 0); ctx.fillStyle = fill; ctx.fillText(txt, 0, 0); ctx.restore(); }
export function overlayFx(t) {
  const out = []; const w = wS;
  if (t < 1.3) out.push((ctx, W, Hh) => { const k = 1 - S(1.05, 1.3, t); ctx.save(); ctx.globalAlpha = k; label(ctx, "IT'S NOT", W / 2, Hh * 0.1, 150, '#FFFFFF', -0.04); label(ctx, 'ME', W / 2, Hh * 0.2, 230, '#7FE3FF', -0.04, 1 + 0.04 * Math.sin(t * 9)); ctx.restore(); });
  if (t >= w(18) && t < w(20) + 0.3) { const k = t - w(18); out.push((ctx, W, Hh) => label(ctx, 'THE MIRROR THING', W / 2, Hh * 0.14, 120, '#BFE6FF', -0.03, back(clamp(k / 0.3)))); }
  if (t >= w(147) && t < w(148)) { const k = t - w(147); out.push((ctx, W, Hh) => label(ctx, 'CRUNCH!', W / 2, Hh * 0.2, 170, '#FFFFFF', -0.08, back(clamp(k / 0.15)))); }
  return out;
}
