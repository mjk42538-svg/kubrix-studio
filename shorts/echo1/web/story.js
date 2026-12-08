// KUBRIX — HORROR TOWN "THE ECHO" (8 Dec 2026): a creature that copies the voices of the people you love.
// Built on the niche references' architecture (refs_7dec/analysis.md): rule hook -> examples -> "town changed" montage ->
// family rule (password) + setup (Mia says "Bunny") -> last night at the door -> clever solution (its own voice) -> town wins -> twist.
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

// ---------- cast ----------
const BEN = { skin: '#F2C9A0', shirt: '#3FA7D6', pants: '#2F3B57', shoes: '#E0453A', soles: '#ffffff', hair: 'messy', hairColor: '#6B3A22', streak: '#2EE6C9', stripe: '#ffffff', badge: '#FFD23F', scarf: '#E0453A', freckles: true, blush: 0.45, scale: 0.92, seed: 1 };
const MIA = { skin: '#F2C9A0', shirt: '#ff7eb6', pants: '#7a4fa0', shoes: '#ffffff', hair: 'bun', hairColor: '#6B3A22', freckles: true, blush: 0.7, scale: 0.7, seed: 7 };
const HENO = { skin: '#E8B796', shirt: '#2f7a46', sweater: '#c42b2b', pants: '#5a4632', shoes: '#3a2a20', hair: 'bald', hairColor: '#9a9aa0', mustache: '#9a9aa0', longSleeves: true, scale: 1.05, seed: 2, browCol: '#8a8a90' };
const MAYO = { skin: '#F0C8A8', shirt: '#ffffff', jacket: '#2a2350', tie: '#c42b2b', pants: '#2a2350', shoes: '#111', hair: 'toupee', hairColor: '#e0b040', sideColor: '#c9c9cf', sash: '#d4a017', longSleeves: true, cuffs: '#2a2350', scale: 1.12, seed: 3, mustache: '#c9c9cf' };
const DADO = { skin: '#F2C9A0', shirt: '#7a7f8a', hoodie: true, pocket: '#6a6f7a', pants: '#3a4a6a', shoes: '#eeeeee', hair: 'cap', capColor: '#2e5a8a', hairColor: '#6B3A22', stubble: true, longSleeves: true, scale: 1.08, seed: 5 };
const MOMO = { skin: '#F2C9A0', shirt: '#e07a9a', longSleeves: true, pants: '#3a3a5a', shoes: '#f2f2f2', hair: 'bob', hairColor: '#6B3A22', scale: 1.04, seed: 6, browCol: '#5a3020' };
const GABW = { skin: '#F5D3B8', shirt: '#9a6ad6', longSleeves: true, pants: '#4a3a6a', shoes: '#ff9ac8', hair: 'bun', hairColor: '#b8b8c0', scale: 1.0, seed: 31 };
const GABM = { skin: '#E8B796', shirt: '#f2f2f2', pants: '#3a3a5a', shoes: '#222', hair: 'bald', hairColor: '#7a5a3a', mustache: '#7a5a3a', scale: 1.04, seed: 32 };
const COACH = { skin: '#8D5A3B', shirt: '#d8332f', longSleeves: true, pants: '#d8332f', shoes: '#ffffff', soles: '#ffffff', hair: 'cap', capColor: '#1d2a44', hairColor: '#1a1a1a', stripe: '#ffffff', scale: 1.08, seed: 33 };
const TEACH = { skin: '#C68E6A', shirt: '#7b2fbe', pants: '#2a2a3a', shoes: '#111', hair: 'bob', hairColor: '#2b1d14', longSleeves: true, scale: 1.04, seed: 23 };

const LV = WD.LIV; const lv = (x, y, z) => [LV[0] + x, y, LV[2] + z];
const CL = WD.CLS; const cl = (x, y, z) => [CL[0] + x, y, CL[2] + z];
const H = WD.HALL;
const DOOR = [600, 0, 0]; const dr = (x, y, z) => [DOOR[0] + x, y, DOOR[2] + z];
const BA = [700, 0, 0]; const ba = (x, y, z) => [BA[0] + x, y, BA[2] + z];
const STR = [-46, 0, -1];
const COVER = { ikL: { t: [0.15, 4.95, 0.9], k: 1, pole: [-1, -0.6, 0.2] }, ikR: { t: [-0.15, 4.85, 0.95], k: 1, pole: [1, -0.6, 0.2] } };
const SHH = { ikR: { t: [-0.05, 5.15, 0.95], k: 1, pole: [1, -0.6, 0.2] } };
const EAR = { ikR: { t: [-0.9, 5.4, 0.3], k: 1, pole: [1, 0.3, 0] } };
const HUG = { shL: [-1.35, 0, 0.55], shR: [-1.35, 0, -0.55], elL: [-1.1, 0.6, 0], elR: [-1.1, -0.6, 0] };
const HANDLE = { shR: [-1.25, 0, -0.1], elR: [-0.35, 0, 0], wrR: [-0.2, 0, 0] };
const PHONEUP = { shR: [-2.4, 0, -0.25], elR: [-0.5, 0, 0] };
const SIT = { from: 'sit' };

// ---------- THE ECHO (original design): a very tall, thin figure in a long ragged coat; long arms with three long fingers;
// a bone-white elongated head with pinhole eyes and a big vertical mouth that GLOWS orange whenever it speaks; its neck stretches ----------
const MOUTH = plastic('#ffb24a', { emissive: '#ff9a2a', ei: 2, rough: 0.6 });
const EYEM = plastic('#fff0c8', { emissive: '#ffcf8a', ei: 2 });
const BONE = plastic('#ddd6c6', { rough: 0.35, env: 1.1 });
const COAT = plastic('#262a33', { rough: 0.8 });
const SKIN2 = plastic('#34363e', { rough: 0.6 });
let EC = null, MGLOW = 0;
function buildEcho() {
  const g = group([0, -100, 0]);
  const legs = [-1, 1].map(s => { const l = group([s * 0.5, 5.4, 0], g); mesh(new THREE.CylinderGeometry(0.2, 0.14, 2.8, 8), SKIN2, [0, -1.4, 0], l); const kn = group([0, -2.8, 0], l); mesh(new THREE.SphereGeometry(0.2, 8, 6), SKIN2, [0, 0, 0], kn); mesh(new THREE.CylinderGeometry(0.14, 0.1, 2.6, 8), SKIN2, [0, -1.3, 0], kn); const ft = mesh(new THREE.BoxGeometry(0.35, 0.18, 1.0), SKIN2, [0, -2.6, 0.3], kn); return { l, kn }; });
  const coat = mesh(new THREE.CylinderGeometry(0.85, 1.75, 5.6, 14, 1, true), COAT, [0, 7.4, 0], g); coat.material.side = THREE.DoubleSide;
  for (let i = 0; i < 9; i++) { const a = i / 9 * PI * 2 + 0.2; const r = mesh(new THREE.BoxGeometry(0.5, 0.9 + hash(i) * 0.9, 0.06), COAT, [Math.sin(a) * 1.68, 4.4 - hash(i) * 0.4, Math.cos(a) * 1.68], g, [0, a, 0]); }
  const torso = group([0, 6.0, 0], g);
  mesh(new THREE.CylinderGeometry(1.0, 0.75, 4.4, 12), COAT, [0, 2.2, 0], torso);
  const sh = mesh(new THREE.SphereGeometry(1, 14, 10), COAT, [0, 4.35, 0], torso); sh.scale.set(1.25, 0.42, 0.7);
  const neck = group([0, 4.6, 0], torso); const nk = mesh(new THREE.CylinderGeometry(0.17, 0.22, 1, 10), SKIN2, [0, 0.5, 0], neck);
  const ring = []; for (let i = 0; i < 6; i++) ring.push(mesh(new THREE.TorusGeometry(0.22, 0.05, 6, 12), SKIN2, [0, 0, 0], neck, [PI / 2, 0, 0]));
  const head = group([0, 1.2, 0], neck);
  const hm = mesh(new THREE.SphereGeometry(1, 26, 20), BONE, [0, 0.55, 0], head); hm.scale.set(0.62, 1.05, 0.66);
  for (const s of [-1, 1]) { mesh(new THREE.SphereGeometry(0.16, 10, 8), P('#0b0a0d'), [s * 0.24, 0.92, 0.55], head); const e = mesh(new THREE.SphereGeometry(0.05, 8, 6), EYEM, [s * 0.24, 0.93, 0.7], head); e.castShadow = false; }
  const rim = mesh(new THREE.TorusGeometry(0.22, 0.06, 8, 20), plastic('#1a1418', { rough: 0.7 }), [0, 0.15, 0.62], head); rim.scale.set(0.8, 1.4, 1);
  const mouth = mesh(new THREE.CircleGeometry(0.2, 20), MOUTH, [0, 0.15, 0.645], head); mouth.castShadow = false;
  const arms = [-1, 1].map(s => { const a = group([s * 1.15, 10.2, 0], g); mesh(new THREE.SphereGeometry(0.26, 8, 6), COAT, [0, 0, 0], a); mesh(new THREE.CylinderGeometry(0.2, 0.13, 3.6, 8), COAT, [0, -1.8, 0], a);
    const el = group([0, -3.6, 0], a); mesh(new THREE.SphereGeometry(0.14, 8, 6), SKIN2, [0, 0, 0], el); mesh(new THREE.CylinderGeometry(0.11, 0.08, 3.2, 8), SKIN2, [0, -1.6, 0], el);
    const hand = group([0, -3.25, 0], el); mesh(new THREE.SphereGeometry(0.18, 8, 6), SKIN2, [0, 0, 0], hand);
    const fing = [-1, 0, 1].map(k => { const f = group([k * 0.1, -0.12, 0], hand, [0, 0, k * 0.12]); mesh(new THREE.CylinderGeometry(0.045, 0.015, 1.4, 6), SKIN2, [0, -0.7, 0], f); return f; });
    a.rotation.z = s * 0.1; return { a, el, hand, fing, s }; });
  EC = { g, legs, torso, neck, nk, ring, head, mouth, rim, arms };
}
// o: { pos, yaw, s, neck (extra stretch), talk:[t0,t1] or number, scream (0..1), reach [[sh, el],[sh, el]], walk phase, lean, nod, tilt, turn, cover (0..1), lamp }
function eo(t, o) {
  const E = EC; E.g.visible = true; E.g.position.set(...o.pos); E.g.rotation.set(0, o.yaw ?? 0, 0); E.g.scale.setScalar(o.s ?? 1);
  const ph = o.walk ?? 0, wa = o.walk != null ? 1 : 0, run = o.run ? 1.6 : 1;
  E.legs.forEach((L, j) => { const sg = j ? -1 : 1; L.l.rotation.x = Math.sin(ph) * 0.35 * wa * sg * run; L.kn.rotation.x = Math.max(0, -Math.sin(ph) * sg) * 0.6 * wa * run; });
  E.g.position.y += Math.abs(Math.cos(ph)) * 0.18 * wa * run;
  E.torso.rotation.set((o.lean ?? 0) + (o.scream ? -0.25 * o.scream : 0), 0, noise(t * 0.4, 3) * 0.03);
  const L = 1.2 + (o.neck ?? 0); E.nk.scale.y = L; E.ring.forEach((r, i) => r.position.y = L * (i + 0.5) / 6); E.head.position.y = L;
  E.neck.rotation.set((o.nod ?? 0) * 0.5 + (o.scream ? -0.5 * o.scream : 0) + noise(t * 0.5, 5) * 0.05, (o.turn ?? 0) * 0.5, (o.tilt ?? 0) * 0.5);
  E.head.rotation.set((o.nod ?? 0) * 0.5 + noise(t * 0.6, 7) * 0.06, (o.turn ?? 0) * 0.5 + noise(t * 0.45, 8) * 0.08, (o.tilt ?? 0) * 0.5 + noise(t * 0.35, 9) * 0.05);
  let open = 0.25;
  if (o.talk) { const on = typeof o.talk === 'number' ? o.talk : (t >= o.talk[0] && t <= o.talk[1] ? 1 : 0); open = Math.max(open, 0.25 + on * clamp(env(t) * 1.3) * 1.1); }
  if (o.scream) open = Math.max(open, 0.6 + 1.2 * o.scream * (0.85 + 0.15 * Math.sin(t * 40)));
  E.mouth.scale.set(0.8 + open * 0.25, 0.5 + open, 1); E.rim.scale.set(0.8 + open * 0.25, (0.5 + open) * 1.05, 1);
  MGLOW = Math.max(MGLOW, (o.glow ?? 0.3) + open * 0.8);
  E.arms.forEach((A, j) => { const r = (o.reach && o.reach[j]) || [0, 0]; const cv = o.cover ?? 0;
    A.a.rotation.x = lerp(r[0] + Math.sin(ph + j * PI) * 0.3 * wa * run, -2.7, cv) + noise(t * 0.7, j + 1) * 0.04; A.a.rotation.z = A.s * lerp(0.1, 0.5, cv);
    A.el.rotation.x = lerp(r[1] - 0.12, -1.6, cv);
    A.fing.forEach((f, k) => { f.rotation.x = 0.2 + Math.max(0, Math.sin(t * 6 + k + j * 2)) ** 4 * 0.6 * (o.twitch ? 1 : 0.3); }); });
  if (o.lamp !== false) { E.g.updateMatrixWorld(true); const hp2 = new THREE.Vector3(0, -0.2, 2.8).applyMatrix4(E.head.matrixWorld); WD.lamp(3, [hp2.x, hp2.y, hp2.z], '#ff9a3a', (o.li ?? 30) * 0.55 * (0.35 + 0.65 * clamp(open / 1.2)), 14); }
}
const echoHead = () => { EC.g.updateMatrixWorld(true); const v = new THREE.Vector3(0, 0.5, 0).applyMatrix4(EC.head.matrixWorld); return [v.x, v.y, v.z]; };

// ---------- lights ----------
const strBase = (o = {}) => night(STR, { dark: true, li: 45, key: [-43, 6, 3], ki: 22, keyC: '#ffe0c0', ...o });
const livBase = () => { warm(LV, [[lv(-8, 6.5, -8), '#ffcf8a', 30, 25], [lv(0, 5, 9), '#7fb2ff', 22, 20], [lv(4, 12, 2), '#ffe6c4', 18, 30]]); WD.sky.visible = true; WD.stars.visible = true; st.exposure = 0.92; };
const clsBase = () => warm(CL, [[cl(-6, 12, 4), '#ffe6c4', 40, 30], [cl(6, 10, 6), '#ffd9a8', 30, 28], [cl(10, 8, -1), '#7fb2ff', 20, 20]]);
const hallBase = (o = {}) => night([H[0], 0, H[2] + 6], { dark: o.dark, li: o.li ?? 60, key: [H[0] - 4, 9, H[2] + 9], ki: o.ki ?? 50, keyC: '#ffe6c8', rim: [H[0] + 5, 8, H[2] - 5], ri: 40, rimC: '#9fb8ff' });
const inside = (o = {}) => { warm(DOOR, [[dr(-6, 9, -4), '#ffcf8a', o.ki ?? 40, 30], [dr(-3, 6, 3), '#ffe6c4', 20, 20], [dr(-9, 7, -8), '#ffd9a8', 18, 18]]); st.exposure = o.exp ?? 0.95; };
const outside = (o = {}) => { night(DOOR, { dark: true, li: 0, key: dr(1.2, 8.4, 1.4), ki: o.ki ?? 30, keyC: '#ffd28a', rim: dr(6, 6, -6), ri: 20, ...o }); WD.pl[0].intensity = 0; WD.pl[1].intensity = 0; WD.lamp(0, dr(14, 14, 10), '#8fa8e8', o.moon ?? 22, 40); };
const forest = (o = {}) => night([0, 0, -60], { dark: true, li: 0, key: [4, 12, -50], ki: o.ki ?? 18, keyC: '#9fb8ff' });

let P_ = {}, doorMesh, CLOCKT, CAP;
export async function setupStory() {
  T = await (await fetch('../work/' + (Q.get('timing') || 'timing.json'))).json();
  try { setEnv(await (await fetch('../work/' + (Q.get('env') || 'env_v2.json'))).json()); } catch (e) { }
  wS = (i) => T.words[Math.min(i, T.words.length - 1)].s; wE = (i) => T.words[Math.min(i, T.words.length - 1)].e; NW = T.words.length;
  C.benny = new Rig(BEN); C.mia = new Rig(MIA); C.hen = new Rig(HENO); C.mayor = new Rig(MAYO); C.dad = new Rig(DADO); C.mom = new Rig(MOMO);
  C.gabw = new Rig(GABW); C.gabm = new Rig(GABM); C.coach = new Rig(COACH); C.teach = new Rig(TEACH);
  const SK = ['#F2C9A0', '#C68E6A', '#8D5A3B', '#F5D3B8', '#E8B796', '#8D5A3B'], SHC = ['#f2b630', '#e94f4f', '#7cc24a', '#c3aed6', '#3fa7d6', '#ff8a3d'];
  C.folk = SK.map((s, i) => new Rig({ skin: s, shirt: SHC[i], pants: ['#2f3b57', '#4b3a2a', '#3d5a80', '#5a4a6a', '#3a3a3a', '#2f5a3a'][i], shoes: ['#d9cbb0', '#c94b4b', '#9fb8d9', '#e8e2d0', '#d9cbb0', '#e8e2d0'][i], soles: '#e8e2d0', hair: ['bob', 'cap', 'beanie', 'buzz', 'messy', 'bun'][i], hairColor: ['#2b1d14', '#7a4a28', '#e3b04b', '#1a1a1a', '#3a2a1a', '#e3b04b'][i], capColor: ['#e0453a', '#3f6e9e', '#7b2fbe', '#2e8b57', '#e0453a', '#3f6e9e'][i], longSleeves: i % 2 === 0, scale: i > 3 ? 0.78 : 1, seed: 10 + i }));
  C.allR = [C.benny, C.mia, C.hen, C.mayor, C.dad, C.mom, C.gabw, C.gabm, C.coach, C.teach, ...C.folk];
  buildEcho();
  // shower cap for Mr. Gable
  CAP = mesh(new THREE.SphereGeometry(1.05, 16, 10, 0, PI * 2, 0, PI / 2), plastic('#bfe6ff', { rough: 0.4 }), [0, 0.35, 0], C.gabm.head); CAP.scale.set(1.0, 0.75, 1.0);
  // earmuffs for two townsfolk
  P_.muffs = [0, 3].map(i => { const g = group([0, 0, 0], C.folk[i].head); for (const s of [-1, 1]) { const m = mesh(new THREE.SphereGeometry(0.38, 12, 10), plastic('#ff6fa8', { rough: 0.9 }), [s * 0.95, 0, 0], g); m.scale.set(0.6, 1, 1); } mesh(new THREE.TorusGeometry(0.98, 0.06, 6, 16, PI), P('#555'), [0, 0.05, 0], g); return g; });
  // phones (3D props)
  P_.ph = [0, 1, 2, 3, 4].map(() => { const p = part(0.5, 0.95, 0.07, plastic('#15161c', { rough: 0.25 }), [0, 0, 0], 0.05); const sc = mesh(new THREE.PlaneGeometry(0.44, 0.86), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.2, 1.5, 2.2) }), [0, 0, 0.04], p); sc.castShadow = false; p.visible = false; return p; });
  // pink fuzzy slippers
  P_.slip = [0, 1].map(() => { const g = group([0, -50, 0]); const m = plastic('#ff8fc4', { rough: 0.95 }); const b = part(0.9, 0.4, 2.0, m, [0, 0.2, 0], 0.18, g); mesh(new THREE.SphereGeometry(0.42, 12, 10), plastic('#fff4fa', { rough: 1 }), [0, 0.45, 0.6], g); return g; });
  // pickle jar
  P_.jar = group([0, 0, 0]); { const gl = plastic('#cfeee0', { transparent: true, opacity: 0.35, rough: 0.05, env: 2 }); const j = mesh(new THREE.CylinderGeometry(0.75, 0.75, 1.9, 18), gl, [0, 0, 0], P_.jar); j.userData.noDepth = true;
    for (let i = 0; i < 5; i++) { const p = mesh(new THREE.CapsuleGeometry(0.17, 1.0, 4, 8), plastic('#4f9a3a', { rough: 0.6 }), [Math.sin(i * 1.3) * 0.38, -0.1, Math.cos(i * 1.3) * 0.38], P_.jar, [0.1 * i, 0, 0.15]); }
    mesh(new THREE.CylinderGeometry(0.8, 0.8, 0.3, 18), plastic('#d4302a', { metal: 0.4, rough: 0.4 }), [0, 1.05, 0], P_.jar);
    const lt = WD.textTex('PICKLES', { bg: '#fff3c4', color: '#2f6a2a', size: 120, w: 512, h: 160 }); const lab = mesh(new THREE.CylinderGeometry(0.77, 0.77, 0.7, 18, 1, true, -0.9, 1.8), plastic('#fff', { map: lt }), [0, 0, 0], P_.jar); lab.castShadow = false; }
  P_.jar.visible = false;
  // the mayor's password scroll
  P_.scroll = group([0, 0, 0]); { const tx = canvasTex(256, 1600, (c, w, h) => { c.fillStyle = '#fbf6e8'; c.fillRect(0, 0, w, h); c.fillStyle = '#2a2a3a'; c.font = '700 30px "DejaVu Mono", monospace'; const ch = 'Xk7#Qp!z9MayorR0ck$Lw2&Bv8%'; for (let y = 40; y < h; y += 38) { let s = ''; for (let k = 0; k < 11; k++) s += ch[Math.floor(hash(y * 7 + k) * ch.length)]; c.fillText(s, 14, y); } });
    const m = plastic('#fff', { map: tx, rough: 0.8 }); m.side = THREE.DoubleSide; const a = mesh(new THREE.PlaneGeometry(1.2, 4.2), m, [0, -2.1, 0], P_.scroll); a.castShadow = false; const b2 = mesh(new THREE.PlaneGeometry(1.2, 5), m, [0, -4.2, 2.5], P_.scroll, [-PI / 2, 0, 0]); b2.castShadow = false; }
  P_.scroll.visible = false;
  // parrot
  P_.parrot = group([0, -50, 0]); { const gr = plastic('#2fbf4a', { rough: 0.5 }); const b = mesh(new THREE.SphereGeometry(0.45, 14, 10), gr, [0, 0, 0], P_.parrot); b.scale.set(0.85, 1.2, 0.85); const hd = group([0, 0.62, 0.08], P_.parrot); mesh(new THREE.SphereGeometry(0.33, 14, 10), plastic('#e8332a', { rough: 0.5 }), [0, 0, 0], hd);
    P_.beakT = mesh(new THREE.ConeGeometry(0.13, 0.35, 8), plastic('#f4c430', { rough: 0.4 }), [0, 0.02, 0.36], hd, [PI / 2 + 0.3, 0, 0]); P_.beakB = mesh(new THREE.ConeGeometry(0.09, 0.2, 8), plastic('#e0a820', { rough: 0.4 }), [0, -0.1, 0.3], hd, [PI / 2 - 0.2, 0, 0]);
    for (const s of [-1, 1]) { const e = mesh(new THREE.SphereGeometry(0.07, 8, 6), P('#111'), [s * 0.2, 0.08, 0.24], hd); }
    mesh(new THREE.BoxGeometry(0.25, 0.9, 0.08), plastic('#2a6ad6', { rough: 0.5 }), [0, -0.75, -0.25], P_.parrot, [0.4, 0, 0]);
    for (const s of [-1, 1]) { const wg = mesh(new THREE.SphereGeometry(0.3, 10, 8), plastic('#1f9a3a', { rough: 0.5 }), [s * 0.36, -0.05, -0.05], P_.parrot); wg.scale.set(0.35, 1.0, 0.8); }
    P_.parrotHead = hd; }
  // teddy
  P_.teddy = group([0, 0, 0]); { const br = plastic('#a86a3a', { rough: 0.9 }); mesh(new THREE.SphereGeometry(0.42, 12, 10), br, [0, 0, 0], P_.teddy); mesh(new THREE.SphereGeometry(0.32, 12, 10), br, [0, 0.62, 0], P_.teddy); for (const s of [-1, 1]) mesh(new THREE.SphereGeometry(0.12, 8, 6), br, [s * 0.24, 0.88, 0], P_.teddy); }
  P_.teddy.visible = false;
  // HOLLOWBROOK on the plaza arch
  { const bt = WD.textTex('HOLLOWBROOK', { bg: '#1d2a44', color: '#e8f4ff', size: 150, border: '#ffb24a', bw: 16, w: 1400, h: 260 }); WD.arch.traverse(x => { if (x.isMesh && Array.isArray(x.material)) { for (const k of [4, 5]) x.material[k] = plastic('#ffffff', { map: bt, emissive: '#ffffff', emissiveMap: bt, ei: 0.45 }); } }); }
  // DOOR set (entryway; wall along z at x=0, inside x<0 warm, outside x>0 snow)
  { const D = group(DOOR); const inW = P('#9fb7a8'), outW = P('#c9604a'), trim = P('#f2efe8');
    part(14, 0.4, 30, plastic('#7a5236', { rough: 0.45 }), [-7, -0.2, -6], 0.02, D).castShadow = false;
    part(40, 0.4, 50, WD.SNOW, [20, -0.15, -6], 0.1, D).castShadow = false;
    for (const [z0, z1] of [[-20, -3.1], [0.1, 9]]) { const w = z1 - z0, zc = (z0 + z1) / 2; part(0.3, 12, w, inW, [-0.2, 6, zc], 0.02, D); part(0.3, 12, w, outW, [0.2, 6, zc], 0.02, D); }
    part(0.6, 4.4, 3.2, inW, [0, 9.8, -1.5], 0.02, D); part(0.7, 4.4, 3.2, outW, [0.05, 9.8, -1.5], 0.02, D);
    part(0.8, 0.35, 3.8, trim, [0, 7.75, -1.5], 0.04, D); part(0.8, 7.6, 0.35, trim, [0, 3.8, -3.3], 0.04, D); part(0.8, 7.6, 0.35, trim, [0, 3.8, 0.3], 0.04, D);
    doorMesh = group([0, 0, -3.0], D); part(0.3, 7.4, 2.95, P('#2e5a8a'), [0, 3.7, 1.5], 0.06, doorMesh); for (const s of [-1, 1]) part(0.4, 0.2, 0.2, plastic('#f4c430', { metal: 0.8, rough: 0.2 }), [s * 0.25, 3.6, 2.6], 0.05, doorMesh);
    part(0.42, 0.5, 0.5, plastic('#c9cdd4', { metal: 0.8, rough: 0.25 }), [-0.12, 4.4, 2.6], 0.05, doorMesh); // deadbolt
    const pw = part(0.34, 1.0, 0.9, plastic('#a8c8ff', { emissive: '#ffd590', ei: 0.6 }), [0, 6.0, 1.5], 0.04, doorMesh); pw.castShadow = false;
    part(0.4, 0.25, 1.1, plastic('#c9a24a', { metal: 0.8, rough: 0.3 }), [0, 2.4, 1.5], 0.03, doorMesh); // mail slot
    const pl = part(0.5, 0.7, 0.5, glow('#ffd28a', 4), [0.6, 8.6, 1.2], 0.08, D); pl.castShadow = false;
    // porch: deck, posts, little roof
    part(6, 0.5, 9, P('#8a6a4a'), [3, 0.25, -1.5], 0.05, D); 
    for (let i = 0; i < 18; i++) WD.pine(DOOR[0] + 16 + hash(i) * 20, DOOR[2] - 26 + hash(i + 3) * 36, 1.0 + hash(i + 7) * 0.6);
    
    part(3, 2.4, 0.15, plastic('#ffffff', { map: WD.textTex('HOME', { bg: '#f2d6a0', color: '#7a4a2a', size: 150, w: 512, h: 384 }) }), [-0.45, 7.2, -9], 0.04, D, [0, -PI / 2, 0]);
    CLOCKT = canvasTex(512, 512, (c, w, h) => { c.fillStyle = '#3a2a20'; c.beginPath(); c.arc(256, 256, 250, 0, 7); c.fill(); c.fillStyle = '#fbf6e8'; c.beginPath(); c.arc(256, 256, 222, 0, 7); c.fill(); c.fillStyle = '#2a2a2a'; c.font = '900 54px "DejaVu Sans"'; c.textAlign = 'center'; c.textBaseline = 'middle'; for (let k = 1; k <= 12; k++) { const a = k / 12 * PI * 2; c.fillText(String(k), 256 + Math.sin(a) * 175, 256 - Math.cos(a) * 175); } c.lineCap = 'round'; c.strokeStyle = '#1a1a1a'; c.lineWidth = 16; c.beginPath(); c.moveTo(256, 256); c.lineTo(256 - 110, 256); c.stroke(); c.lineWidth = 10; c.beginPath(); c.moveTo(256, 256); c.lineTo(256, 256 - 165); c.stroke(); c.fillStyle = '#c42b2b'; c.beginPath(); c.arc(256, 256, 16, 0, 7); c.fill(); });
    const ck = mesh(new THREE.CircleGeometry(1.3, 32), plastic('#fff', { map: CLOCKT, emissive: '#ffffff', emissiveMap: CLOCKT, ei: 0.15 }), [-0.4, 8.2, -5.2], D, [0, -PI / 2, 0]); ck.castShadow = false;
    part(1.2, 6, 3, P('#6e4a30'), [-0.9, 3, -12], 0.1, D); // side table / shelf
  }
  // BATHROOM set (Mr. Gable's shower)
  { const B = group(BA); const tile = plastic('#bfe3ef', { rough: 0.3 }), wt = P('#ffffff');
    part(20, 0.4, 16, plastic('#e9f1f4', { rough: 0.3 }), [0, -0.2, 0], 0.02, B).castShadow = false;
    part(20, 14, 0.4, tile, [0, 7, -6], 0.02, B); part(0.4, 14, 16, tile, [-8, 7, 0], 0.02, B); part(0.4, 14, 16, tile, [8, 7, 0], 0.02, B);
    for (let y = 1; y < 14; y += 1.4) part(20, 0.06, 0.06, P('#9ccad8'), [0, y, -5.78], 0.01, B).castShadow = false;
    part(9, 1.8, 4.6, wt, [0, 0.9, -3.6], 0.5, B); part(8.2, 0.3, 3.8, plastic('#9fd8ff', { emissive: '#7fc8ff', ei: 0.2, rough: 0.1 }), [0, 1.7, -3.6], 0.1, B);
    part(9.4, 0.12, 0.12, plastic('#c9cdd4', { metal: 0.8, rough: 0.2 }), [0, 6.3, -1.2], 0.03, B);
    P_.curtain = part(4.8, 4.0, 0.12, plastic('#ff9ad5', { rough: 0.7 }), [-1.9, 3.8, -1.2], 0.05, B); for (let i = 0; i < 6; i++) part(0.12, 0.6, 0.14, P('#c9cdd4'), [-4.1 + i * 0.85, 6.0, -1.2], 0.03, B);
    const ct = WD.textTex('', { bg: '#ffffff' });
    mesh(new THREE.CylinderGeometry(0.25, 0.4, 0.4, 12), plastic('#c9cdd4', { metal: 0.8, rough: 0.2 }), [2.5, 9.6, -4.8], B, [0.5, 0, 0]);
    part(2.6, 3, 2, wt, [-5.5, 1.5, 3], 0.3, B); part(3.4, 4.2, 0.2, plastic('#d8ecff', { metal: 0.9, rough: 0.05 }), [5, 8, -5.7], 0.05, B);
  }
  { const c = WD.slideTex.userData.ctx; c.fillStyle = '#f7f9ff'; c.fillRect(0, 0, 1024, 576); c.fillStyle = '#2a4cc9'; c.fillRect(0, 0, 1024, 120); c.fillStyle = '#fff'; c.font = '900 64px "DejaVu Sans"'; c.textAlign = 'left'; c.fillText('ATTENDANCE', 40, 84); c.fillStyle = '#222'; c.font = '700 46px "DejaVu Sans"'; ['TEXT "HERE" TO ME', 'DO NOT SAY "HERE"', 'DO NOT ANSWER YOUR NAME', '(KEVIN.)'].forEach((l, i) => c.fillText(l, 60, 210 + i * 80)); WD.slideTex.needsUpdate = true; }
  buildShots();
  window.shotList = () => SH.map((s, i) => [i, s.name, s.i0, +start(i).toFixed(2)]);
}
function start(i) { return i === 0 ? 0 : wS(SH[i].i0) - 0.07; }
function shot(i0, name, fn, indoor = false) { SH.push({ i0, name, fn, indoor }); }
function hideAll() {
  for (const r of C.allR) r.hide(); EC.g.visible = false; MGLOW = 0;
  for (const k of ['jar', 'scroll', 'teddy']) { const o = P_[k]; o.visible = false; if (o.parent !== scene) scene.attach(o); }
  for (const p of P_.ph) { p.visible = false; if (p.parent !== scene) scene.attach(p); }
  P_.parrot.position.set(0, -50, 0); P_.slip.forEach(s => { s.position.set(0, -50, 0); s.rotation.set(0, 0, 0); });
  doorMesh.rotation.set(0, 0, 0); doorMesh.position.x = 0; P_.muffs.forEach(m => m.visible = false);
}
function hold(obj, rig, side = 'R', pos = [0, 0, 0], rot = [0, 0, 0]) { const g = (side === 'R' ? rig.R : rig.L).grip; if (obj.parent !== g) g.add(obj); obj.position.set(...pos); obj.rotation.set(...rot); obj.scale.setScalar(1 / rig.sc); obj.visible = true; }
const parrotOn = (rig, t, talk = 0) => { const p = rig.headWorld([1.25, -1.55, -0.2]); P_.parrot.position.set(...p); P_.parrot.rotation.set(0, (rig.root ? rig.root.rotation.y : 0), 0); P_.parrot.scale.setScalar(1.1); const o = talk ? Math.max(0, Math.sin(t * 22)) * 0.6 : 0; P_.beakB.rotation.x = PI / 2 - 0.2 + o; P_.parrotHead.rotation.set(noise(t, 4) * 0.2, noise(t * 0.8, 5) * 0.4, noise(t * 0.7, 6) * 0.3); };
const knock = (t, times) => { let k = 0; for (const tk of times) { const d = t - tk; if (d >= 0 && d < 0.2) k = Math.max(k, 1 - d / 0.2); } doorMesh.position.x = -0.07 * k; return k; };
const MIAI = dr(-9.5, 0, -6.5);

function buildShots() {
  const w = wS, e = wE;
  const KN = [w(204) - 0.05, w(204) + 0.22, w(205) + 0.15];
  // ===== HOOK =====
  shot(0, 'hook echo behind benny', (t) => {
    strBase({ li: 30 });
    act(C.benny, t, { pos: STR, yaw: 0.25, keys: [[0, COVER]], faces: [[0, 'terror']], look: [-0.5, 0.15] });
    eo(t, { pos: [-49.5, 0, -7.2], yaw: 0.35, neck: 0.6 + 0.5 * S(0.5, 3, t), nod: 0.55, reach: [[-0.5, -0.6], [-0.15, -0.2]], talk: [0, 9], glow: 0.6, li: 40, twitch: true });
    hit(0.04, { z: 0.14, sh: 0.9, ds: 0.2, ca: 1.2 });
    cam(t, [[0, [-44.2, 3.0, 7.4], [-47.6, 7.4, -3], 58], [w(9), [-44.5, 3.0, 6.4], [-47.8, 7.8, -3], 56, 0, 'lin']], { ap: 0.25 });
  });
  shot(9, 'copy the voice of anyone CU mouth', (t) => {
    night([0, 0, -50], { dark: true, li: 0, key: [3, 16, -44], ki: 5, keyC: '#cfe0ff' }); st.exposure = 0.75;
    eo(t, { pos: [0, 0, -50], yaw: 0, talk: [w(9), e(15)], glow: 0.5, li: 26 });
    const hp = echoHead();
    cam(t, [[w(9) - 0.1, add(hp, [1.6, -0.6, 8.5]), add(hp, [0, -0.6, 0]), 30], [w(16), add(hp, [0.8, -0.6, 6.8]), add(hp, [0, -0.5, 0]), 30, 0, 'lin']], { ap: 0.6 });
  });
  shot(16, 'calls your name you answer gone', (t) => {
    strBase({ li: 40 }); const tg = w(27);
    if (t < tg) act(C.folk[3], t, { pos: [-30, 0, -6.0], yaw: lerp(-1.6, 0.5, S(w(18), w(20), t)), keys: [[0, 'idle'], [w(24), { shR: [-2.4, 0, -0.3], elR: [-0.5, 0, 0] }, 'out', 0.25]], faces: [[0, 'neutral'], [w(20), 'confused'], [w(24), 'happy']], talk: [[w(24), w(26), 0.8]] });
    FX.poof([-30, 3.5, -6.0], t, tg, 0.6, 3, 0.6); FX.sparkBurst([-30, 3.5, -6.0], t, tg, 26, 3, 0.8, 4, '#ffb24a');
    if (t > tg) { P_.slip[0].position.set(-30, 0.32, -6.0); }
    hit(tg, { z: 0.16, sh: 0.9, ds: 0.4, ca: 1.4 });
    cam(t, [[w(16) - 0.1, [-24.5, 4.4, 5.5], [-30, 3.8, -6], 44], [w(28), [-25.5, 4.2, 4.2], [-30, 3.6, -6], 44]], { ap: 0.25 });
  });
  shot(28, 'taller than a street lamp', (t) => {
    strBase({ li: 60 });
    eo(t, { pos: [-40.5, 0, -6.6], yaw: 0.25, walk: (t - w(28)) * 2.0, glow: 0.4, li: 25 });
    cam(t, [[w(28) - 0.1, [-37, 1.0, 9], [-40, 9, -6], 54], [w(34), [-37.5, 1.2, 8], [-40, 9.4, -6], 52, 0, 'lin']], { ap: 0.15 });
  });
  shot(34, 'neck can stretch', (t) => {
    strBase({ li: 50 }); const k = S(w(35), w(37) + 0.3, t);
    eo(t, { pos: [-40.5, 0, -6.6], yaw: 0.6, neck: 5.5 * k, tilt: 0.4 * k, nod: -0.2 * k, glow: 0.4, li: 25 });
    kick(t, w(35), 0.25, 0.5);
    cam(t, [[w(34) - 0.1, [-33, 2, 6], [-40, 12, -6], 56], [w(38), [-33.5, 2, 5], [-40, 15.5, -6], 58]], { ap: 0.15 });
  });
  shot(38, 'mouth glows when it talks', (t) => {
    night([0, 0, -50], { dark: true, li: 0, key: [3, 16, -44], ki: 3, keyC: '#cfe0ff' }); st.exposure = 0.7;
    eo(t, { pos: [0, 0, -50], yaw: 0, talk: [w(38), e(45)], glow: 0.2 + 0.8 * S(w(40), w(42), t), li: 40 });
    const hp = echoHead();
    cam(t, [[w(38) - 0.1, add(hp, [-2.4, -0.6, 6.0]), add(hp, [0, -0.5, 0]), 32], [w(46), add(hp, [-1.2, -0.5, 4.8]), add(hp, [0, -0.5, 0]), 30, 0, 'lin']], { ap: 0.8 });
  });
  shot(46, 'we call it the echo', (t) => {
    night([0, 0, -2], { dark: true, li: 25, key: [8, 10, -40], ki: 10, keyC: '#9fb8ff' });
    eo(t, { pos: [6, 0, -44], yaw: PI + 0.2, glow: 0.7, li: 50, neck: 1.2 });
    cam(t, [[w(46) - 0.1, [-2, 2.2, 14], [3, 8, -40], 34], [w(51), [-2, 2.0, 12], [3, 8.5, -40], 32]], { ap: 0.1 });
  });
  // ===== EXAMPLES =====
  const GB = [-62, 0, -19.3]; // back door of a north-side house (back faces -z)
  shot(51, 'mrs gable hears husband backyard', (t) => {
    night([-62, 0, -24], { dark: true, li: 0, key: [-62, 4, -21], ki: 30, keyC: '#ffd28a' });
    act(C.gabw, t, { pos: [-60.5, 0, -20.4], yaw: PI, keys: [[0, 'idle'], [w(57), EAR, 'io', 0.3]], faces: [[0, 'neutral'], [w(57), 'confused']] });
    cam(t, [[w(51) - 0.1, [-55.5, 3.8, -33], [-60.5, 3.6, -20.4], 40], [w(62), [-56, 3.8, -32], [-60.5, 3.8, -20.4], 38]], { ap: 0.25 });
  });
  shot(62, 'honey come help me echo in yard', (t) => {
    night([-62, 0, -34], { dark: true, li: 0, key: [-60, 10, -30], ki: 6, keyC: '#9fb8ff' });
    eo(t, { pos: [-63, 0, -38], yaw: 0.1, talk: [w(62), e(67)], glow: 0.5, nod: 0.3, reach: [[-0.9, -0.4], [-0.2, -0.1]], li: 45 });
    cam(t, [[w(62) - 0.1, [-60, 5, -24], [-63, 9, -38], 42], [w(68), [-60.4, 5.2, -26], [-63, 9.4, -38], 40, 0, 'lin']], { ap: 0.3 });
  });
  shot(68, 'she went outside', (t) => {
    night([-62, 0, -26], { dark: true, li: 0, key: [-62, 4, -21], ki: 30, keyC: '#ffd28a' });
    act(C.gabw, t, { keys: [[0, 'idle']], faces: [[0, 'happy']], walk: { path: [[-60.5, -20.6], [-62, -28]], t0: w(68), t1: w(71) + 0.4 } });
    eo(t, { pos: [-63, 0, -38], yaw: 0.1, glow: 0.3, nod: 0.3, reach: [[-1.1, -0.4], [-0.9, -0.4]], li: 25 });
    cam(t, [[w(68) - 0.1, [-53, 4.5, -16], [-62, 4.5, -32], 50], [w(71), [-53.5, 4.5, -17], [-62, 4.8, -32], 50]], { ap: 0.2 });
  });
  shot(71, 'mr gable in the shower', (t) => {
    warm(BA, [[ba(-2, 11, 4), '#fff2e0', 50, 30], [ba(3, 6, 4), '#bfe6ff', 25, 20]]);
    act(C.gabm, t, { pos: ba(0.9, 1.85, -3.4), yaw: 0, keys: [[0, 'idle'], [w(73), { shL: [-2.6, 0, 0.6], elL: [-0.4, 0, 0], shR: [-0.3, 0, -0.4] }, 'io', 0.3]], faces: [[0, 'joy']], talk: [[w(71), e(76), 0.4]] });
    for (let k = 0; k < 6; k++) FX.sparkBurst(ba(1.6, 7.5, -3.4), t, w(71) + k * 0.4, 8, 1.6, 1.2, 80 + k, '#ffffff');
    cam(t, [[w(71) - 0.1, ba(-2.5, 6.2, 7.5), ba(1.2, 6, -3.2), 44], [w(77), ba(-2, 6.4, 6.4), ba(1.4, 6.2, -3.2), 42]], { ap: 0.3 });
  }, true);
  shot(77, 'one fuzzy slipper in the snow', (t) => {
    night([-62, 0, -30], { dark: true, li: 0, key: [-62, 6, -26], ki: 25, keyC: '#cfe0ff' });
    P_.slip[0].position.set(-62, 0.05, -29.5); P_.slip[0].rotation.set(0, 0.6, 0.15);
    cam(t, [[w(77) - 0.1, [-60, 3.2, -24], [-62, 0.4, -29.5], 40], [w(87), [-61, 1.8, -26.5], [-62, 0.3, -29.5], 36, 0, 'lin']], { ap: 0.5 });
    st.vign = 0.55;
  });
  shot(87, 'coach rick hears mom woods', (t) => {
    forest({ ki: 14 }); WD.lamp(0, [-8, 7, -42], '#ffb35c', 40, 26);
    act(C.coach, t, { pos: [-6, 0, -44], yaw: PI - 0.3, keys: [[0, 'idle'], [w(90), EAR, 'io', 0.3]], faces: [[0, 'neutral'], [w(91), 'happy']] });
    eo(t, { pos: [2, 0, -60], yaw: -0.4, talk: [w(92), e(97)], glow: 0.4, li: 40, nod: 0.2 });
    cam(t, [[w(87) - 0.1, [-15, 4.5, -38], [-2, 6, -54], 50], [w(98), [-14, 4.6, -39.5], [-2, 6.4, -54], 48]], { ap: 0.25 });
  });
  shot(98, 'his mom lives in florida', (t) => {
    forest({ ki: 22 }); WD.lamp(0, [-6, 6, -40], '#ffb35c', 50, 26);
    act(C.coach, t, { pos: [-6, 0, -44], yaw: 0.2, keys: [[0, 'phone1']], faces: [[0, 'confused']] }); hold(P_.ph[0], C.coach, 'R', [0, 0.1, 0.1], [-1.2, PI, 0]);
    const hb = C.coach.headWorld();
    cam(t, [[w(98) - 0.1, add(hb, [1.2, -0.6, 5.2]), add(hb, [0, -0.8, 0]), 40], [w(103), add(hb, [0.8, -0.6, 4.4]), add(hb, [0, -0.8, 0]), 40]], { ap: 0.5 });
  });
  // ===== HOLLOWBROOK CHANGED =====
  shot(103, 'so hollowbrook changed', (t) => {
    night([0, 0, -2], { li: 70, key: [0, 10, 4], ki: 40, keyC: '#cfe0ff' });
    cam(t, [[w(103) - 0.1, [0, 8, 26], [0, 6.5, -6], 46], [w(106), [0, 7.5, 22], [0, 7, -6], 46]], { ap: 0.12 });
  });
  shot(106, 'nobody answers name earmuffs', (t) => {
    night([0, 0, 0], { li: 70, key: [0, 6, 6], ki: 40, keyC: '#ffe0c0' });
    const t0 = w(106) - 0.3, t1 = w(112) + 0.3; const x = lerp(-6, 3, clamp((t - t0) / (t1 - t0)));
    act(C.folk[0], t, { keys: [[0, 'idle']], faces: [[0, 'smug']], walk: { path: [[-6, 0.5], [3, 0.5]], t0, t1, ease: 'lin' } });
    act(C.folk[3], t, { keys: [[0, 'idle']], faces: [[0, 'deadpan']], walk: { path: [[-9, -2], [0, -2]], t0, t1, ease: 'lin' } });
    P_.muffs.forEach(m => m.visible = true);
    act(C.folk[2], t, { pos: [x + 6, 0, -5.5], yaw: -1.2, keys: [[0, { shR: [-2.4, 0, -0.3], elR: [-0.4, 0, 0] }]], faces: [[0, 'shout']], talk: [[t0, t1, 0.8]] });
    cam(t, [[w(106) - 0.1, [x - 1.5, 4.0, 17], [x + 0.5, 3.6, -1.5], 42], [w(112), [x - 1.5, 4.0, 17], [x + 0.5, 3.6, -1.5], 42]], { ap: 0.25 });
  });
  shot(112, 'attendance by text', (t) => {
    clsBase();
    act(C.teach, t, { pos: cl(-5.5, 0, -7), yaw: 0.5, keys: [[0, 'phone1']], faces: [[0, 'deadpan']] }); hold(P_.ph[0], C.teach, 'R', [0, 0.1, 0.1], [-1.2, PI, 0]);
    [[-1.5, -1], [2.2, -1.5], [5.6, -1], [-4.2, 1.2]].forEach(([x, z], i) => { act(C.folk[i], t, { pos: cl(x, 0, z), yaw: PI + 0.4, keys: [[0, 'idle'], [w(114) + i * 0.12, PHONEUP, 'back', 0.3]], faces: [[0, 'bored'], [w(114), 'happy']] }); if (t > w(114) + i * 0.12) hold(P_.ph[i + 1], C.folk[i], 'R', [0, 0.1, 0.1], [-0.3, PI, 0]); });
    cam(t, [[w(112) - 0.1, cl(3, 7.5, 12), cl(-2, 4.4, -4), 50], [w(117), cl(2.5, 7.2, 11), cl(-2, 4.4, -4), 50]], { ap: 0.15 });
  }, true);
  const MYD = [-30.8, 0, -7.6]; // door of the north house at x=-28
  shot(117, 'mayor password scroll', (t) => {
    night([-30, 0, -6], { li: 60, key: [-29, 7, -3], ki: 40, keyC: '#ffe0c0' });
    act(C.mayor, t, { pos: add(MYD, [0, 0, 1.2]), yaw: 0, keys: [[0, { shL: [-1.3, 0, 0.3], elL: [-0.9, 0, 0], shR: [-1.3, 0, -0.3], elR: [-0.9, 0, 0] }]], faces: [[0, 'proud'], [w(123), 'worried']], talk: [[w(117), w(125), 0.9]] });
    P_.scroll.visible = true; const gp = lerp3(C.mayor.gripWorld('L'), C.mayor.gripWorld('R'), 0.5); P_.scroll.position.set(gp[0], gp[1], gp[2] + 0.3); P_.scroll.rotation.set(0, 0, 0);
    const hb = C.mayor.headWorld();
    cam(t, [[w(117) - 0.1, add(hb, [3.0, -1.2, 9.5]), add(hb, [0, -2.0, 0]), 46], [w(125), add(hb, [2.2, -1.4, 8.0]), add(hb, [0, -2.0, 0]), 46]], { ap: 0.4 });
  });
  shot(125, 'mayor locked out sits in snow', (t) => {
    night([-30, 0, -6], { li: 60, key: [-29, 7, -3], ki: 40, keyC: '#ffe0c0' });
    act(C.mayor, t, { pos: [MYD[0] + 0.4, 0.55, MYD[2] + 1.6], yaw: 0, keys: [[0, SIT], [w(128), { from: 'sit', ...{ shL: [0.1, 0, 0.35], shR: [0.1, 0, -0.35], elL: [-1.5, 0.6, 0], elR: [-1.5, -0.6, 0] } }, 'io', 0.3]], faces: [[0, 'sad']] });
    P_.scroll.visible = true; P_.scroll.position.set(MYD[0] + 2.2, 0.1, MYD[2] + 2.5); P_.scroll.rotation.set(-PI / 2, 0, 0.6);
    cam(t, [[w(125) - 0.1, [MYD[0] + 3, 4.2, 9], [MYD[0] + 0.5, 3, -6], 46], [w(132), [MYD[0] + 2.5, 4.0, 7.5], [MYD[0] + 0.5, 3, -6], 46]], { ap: 0.25 });
    for (let k = 0; k < 2; k++) FX.sparkBurst([MYD[0] + 0.4, 6, MYD[2] + 2], t, w(127) + k * 1.2, 6, 1.2, 1.2, 90 + k, '#ffffff');
  });
  shot(132, 'henderson parrot', (t) => {
    night([-24, 0, -26], { li: 50, key: [-21, 8, -21], ki: 45, keyC: '#ffe0c0' });
    act(C.hen, t, { pos: WD.HEN, yaw: 0.15, keys: [[0, 'idle'], [w(135), 'thumb', 'back', 0.3]], faces: [[0, 'proud'], [w(138), 'smug']], talk: [[w(132), w(137), 0.6]] });
    parrotOn(C.hen, t, t > w(139));
    const hb = C.hen.headWorld();
    cam(t, [[w(132) - 0.1, add(hb, [2.6, -0.8, 7.5]), add(hb, [0.6, -0.9, 0]), 42], [w(144), add(hb, [1.9, -0.8, 6.0]), add(hb, [0.6, -0.9, 0]), 42]], { ap: 0.45 });
  });
  // ===== FAMILY RULE + SETUP =====
  shot(144, 'secret password pickles', (t) => {
    livBase();
    act(C.dad, t, { pos: lv(-1.4, 0, 0.4), yaw: 0.6, keys: [[0, 'idle'], [w(150) - 0.3, { shR: [-1.6, 0, -0.5], elR: [-0.6, 0, 0] }, 'back', 0.35]], faces: [[0, 'neutral'], [w(151), 'proud']] });
    if (t > w(150) - 0.2) hold(P_.jar, C.dad, 'R', [0, 0.6, 0.2], [0, 0.4, 0]);
    act(C.benny, t, { pos: lv(2.2, 0, 1.4), yaw: -1.2, keys: [[0, 'idle']], faces: [[0, 'neutral'], [w(152), 'deadpan']] });
    act(C.mia, t, { pos: lv(3.4, 0, -0.6), yaw: -1.0, keys: [[0, 'idle']], faces: [[0, 'happy']] });
    cam(t, [[w(144) - 0.1, lv(0.8, 4.6, 8.5), lv(0.8, 3.8, 0.4), 56], [w(153), lv(0.6, 4.4, 7.6), lv(0.6, 3.8, 0.4), 54]], { ap: 0.3 });
  }, true);
  shot(153, 'dad if it cant say password', (t) => {
    livBase();
    act(C.dad, t, { pos: lv(-1.4, 0, 0.4), yaw: 0.9, keys: [[0, 'pointUp'], [w(162), 'stop', 'io', 0.3]], faces: [[0, 'worried'], [w(162), 'deadpan']], talk: [[w(153), e(165), 1]] });
    const hb = C.dad.headWorld();
    cam(t, [[w(153) - 0.1, add(hb, [3.2, -0.2, 2.8]), add(hb, [0, -0.4, 0]), 38], [w(166), add(hb, [2.6, -0.2, 2.2]), add(hb, [0, -0.4, 0]), 38]], { ap: 0.6 });
  }, true);
  shot(166, 'mia cant say my name', (t) => {
    livBase();
    act(C.benny, t, { pos: lv(0.6, 0, 1.6), yaw: 0.3, keys: [[0, 'idle'], [w(171), 'present', 'io', 0.3]], faces: [[0, 'neutral'], [w(175), 'deadpan']], talk: [[w(166), e(178), 0.5]] });
    act(C.mia, t, { pos: lv(2.6, 0, 2.0), yaw: -0.4, keys: [[0, 'idle']], faces: [[0, 'happy']] }); hold(P_.teddy, C.mia, 'L', [0, 0, 0.3], [0, 0, 0]);
    cam(t, [[w(166) - 0.1, lv(1.4, 3.8, 8.6), lv(1.6, 3.2, 1.6), 46], [w(179), lv(1.6, 3.6, 7.8), lv(1.6, 3.2, 1.6), 46]], { ap: 0.35 });
  }, true);
  shot(179, 'mia BUNNY', (t) => {
    livBase();
    act(C.mia, t, { pos: lv(2.6, 0, 2.0), yaw: -0.2, keys: [[0, 'cheer']], faces: [[0, 'joy']], talk: [[w(179), e(179), 1.2]], extra: (tt, p) => ({ ...p, hy: (p.hy || 0) + 0.4 * Math.abs(Math.sin((tt - w(179)) * 8)) }) });
    const hb = C.mia.headWorld();
    hit(w(179), { z: 0.12, sh: 0.4, ca: 0.6, ds: 0 });
    cam(t, [[w(179) - 0.1, add(hb, [-0.6, -0.3, 4.0]), add(hb, [0, -0.5, 0]), 40], [w(180), add(hb, [-0.4, -0.3, 3.2]), add(hb, [0, -0.5, 0]), 40]], { ap: 0.6 });
  }, true);
  shot(180, 'she calls me bunny deadpan', (t) => {
    livBase();
    act(C.benny, t, { pos: lv(0.6, 0, 1.6), yaw: 0.1, keys: [[0, 'idle']], faces: [[0, 'deadpan']], talk: [[w(180), e(183), 0.4]] });
    const hb = C.benny.headWorld();
    cam(t, [[w(180) - 0.1, add(hb, [0.48, -0.40, 7.36]), add(hb, [0, -0.4, 0]), 38], [w(184), add(hb, [0.32, -0.40, 6.08]), add(hb, [0, -0.4, 0]), 38]], { ap: 0.5 });
  }, true);
  // ===== LAST NIGHT =====
  shot(184, 'mom and dad leave for meeting', (t) => {
    outside({ ki: 40 }); doorMesh.rotation.y = 1.3;
    act(C.mom, t, { keys: [[0, 'idle']], faces: [[0, 'happy']], walk: { path: [[DOOR[0] + 1.6, -1.0], [DOOR[0] + 8, 3]], t0: w(184), t1: w(193) } });
    act(C.dad, t, { keys: [[0, 'idle']], faces: [[0, 'happy']], walk: { path: [[DOOR[0] + 1.6, -2.4], [DOOR[0] + 9, 1.5]], t0: w(184) + 0.3, t1: w(193) + 0.3 } });
    act(C.benny, t, { pos: dr(-0.8, 0, -1.9), yaw: PI / 2, keys: [[0, 'idle'], [w(188), { shR: [-2.6, 0, -0.5], elR: [-0.3, 0, 0] }, 'io', 0.3]], faces: [[0, 'happy']], extra: (tt, p) => ({ ...p, elR: [-0.3 + 0.4 * Math.sin(tt * 9), 0, 0] }) });
    act(C.mia, t, { pos: dr(-1.0, 0, -0.6), yaw: PI / 2, keys: [[0, 'idle']], faces: [[0, 'happy']] });
    cam(t, [[w(184) - 0.1, dr(19, 7, 13), dr(2, 3.5, -1), 46], [w(194), dr(18, 7, 12), dr(4, 3.5, 1), 46]], { ap: 0.2 });
  });
  shot(194, 'stayed home with mia couch', (t) => {
    livBase(); WD.lamp(1, lv(0, 5, 8), '#7fb2ff', 30, 20);
    act(C.benny, t, { pos: lv(-1.0, 1.45, -7.0), yaw: 0.1, keys: [[0, SIT]], faces: [[0, 'bored']] });
    act(C.mia, t, { pos: lv(1.6, 1.45, -6.8), yaw: -0.1, keys: [[0, SIT]], faces: [[0, 'happy']] }); hold(P_.teddy, C.mia, 'L', [0, 0, 0.3], [0, 0, 0]);
    cam(t, [[w(194) - 0.1, lv(0.2, 5.6, 7), lv(0.2, 3.8, -7), 46], [w(199), lv(0.2, 5.4, 6), lv(0.2, 3.8, -7), 46]], { ap: 0.3 });
  }, true);
  shot(199, 'nine oclock clock', (t) => {
    inside({ ki: 30 });
    cam(t, [[w(199) - 0.1, dr(-5, 8.2, -5.2), dr(-0.4, 8.2, -5.2), 34], [w(202), dr(-4, 8.2, -5.2), dr(-0.4, 8.2, -5.2), 34, 0, 'lin']], { ap: 0.6 });
  }, true);
  shot(202, 'there was a knock', (t) => {
    inside({ ki: 30 }); knock(t, KN); for (const tk of KN) kick(t, tk, 0.55, 0.25);
    cam(t, [[w(202) - 0.1, dr(-8, 4.6, 1.5), dr(0, 4, -1.5), 46], [w(206), dr(-7, 4.5, 0.8), dr(0, 4, -1.5), 44, 0, 'lin']], { ap: 0.3 });
  }, true);
  shot(206, 'benny sweetie its mom', (t) => {
    inside({ ki: 34 });
    act(C.benny, t, { keys: [[0, 'idle']], faces: [[0, 'happy']], walk: { path: [[DOOR[0] - 7, -5], [DOOR[0] - 2.2, -1.9]], t0: w(206), t1: w(212) } });
    cam(t, [[w(206) - 0.1, dr(-10, 5.4, 4), dr(-2, 4.0, -2), 46], [w(214), dr(-9, 5.2, 3), dr(-1.5, 4.0, -2), 44]], { ap: 0.3 });
  }, true);
  shot(214, 'almost opened then remembered', (t) => {
    inside({ ki: 34 }); const tr = w(220);
    act(C.benny, t, { pos: dr(-2.0, 0, -1.9), yaw: PI / 2, keys: [[0, 'idle'], [w(215), HANDLE, 'io', 0.4], [tr, 'idle', 'snap', 0.3]], faces: [[0, 'happy'], [tr, 'think']] });
    cam(t, [[w(214) - 0.1, dr(-5.5, 5.4, 4.5), dr(-0.6, 4.0, -1.6), 42], [w(221), dr(-5.0, 5.2, 3.8), dr(-0.8, 4.2, -1.8), 42]], { ap: 0.45 });
  }, true);
  shot(221, 'whats the password', (t) => {
    inside({ ki: 34 });
    act(C.benny, t, { pos: dr(-2.0, 0, -1.9), yaw: PI / 2, keys: [[0, 'idle']], faces: [[0, 'suspicious']], talk: [[w(221), e(223), 0.8]] });
    const hb = C.benny.headWorld();
    cam(t, [[w(221) - 0.1, add(hb, [2.08, -0.20, 5.44]), add(hb, [0, -0.3, 0]), 36], [w(224), add(hb, [1.76, -0.20, 4.64]), add(hb, [0, -0.3, 0]), 36]], { ap: 0.6 });
  }, true);
  shot(224, 'pickles outside door shadow', (t) => {
    outside({ ki: 30, moon: 10 });
    eo(t, { pos: dr(4.6, 0.5, -1.6), yaw: -PI / 2, nod: 0.9, neck: 0.4, talk: [w(224), e(224)], glow: 0.4, li: 45, reach: [[-1.2, -0.6], [-0.1, 0]] });
    cam(t, [[w(224) - 0.1, dr(9, 1.2, 4), dr(1.6, 5.5, -1.5), 50], [w(225), dr(8.6, 1.2, 3.6), dr(1.6, 6, -1.5), 50, 0, 'lin']], { ap: 0.2 });
  });
  shot(225, 'it was right reached for lock', (t) => {
    inside({ ki: 34 });
    act(C.benny, t, { pos: dr(-2.0, 0, -1.9), yaw: PI / 2, keys: [[0, 'idle'], [w(228), { shR: [-1.7, 0, -0.1], elR: [-0.4, 0, 0] }, 'io', 0.6]], faces: [[0, 'neutral'], [w(229), 'happy']] });
    cam(t, [[w(225) - 0.1, dr(-4.8, 6.2, 2.4), dr(-0.3, 4.0, -1.6), 40], [w(233), dr(-4.2, 6.0, 1.8), dr(-0.3, 4.0, -1.6), 38, 0, 'lin']], { ap: 0.6 });
  }, true);
  shot(233, 'phone buzzed text from mom', (t) => {
    inside({ ki: 34 }); const tb = w(236);
    act(C.benny, t, { pos: dr(-3.0, 0, -1.9), yaw: PI / 2 - 0.7, keys: [[0, 'idle'], [tb - 0.2, 'phone1', 'io', 0.35]], faces: [[0, 'neutral'], [tb, 'confused']] });
    if (t > tb - 0.1) { hold(P_.ph[0], C.benny, 'R', [0, 0.1, 0.1], [-1.2, PI, 0]); P_.ph[0].position.x += Math.sin(t * 60) * 0.03 * (1 - S(tb, tb + 0.8, t)); }
    for (let k = 0; k < 3; k++) kick(t, tb + k * 0.25, 0.15, 0.15);
    const hb = C.benny.headWorld();
    cam(t, [[w(233) - 0.1, add(hb, [2.56, 0.30, 5.44]), add(hb, [0, -1.0, 0]), 40], [w(241), add(hb, [2.08, 0.30, 4.64]), add(hb, [0, -1.0, 0]), 40]], { ap: 0.5 });
  }, true);
  shot(241, 'text message dont open', (t) => {
    inside({ ki: 26, exp: 0.8 });
    act(C.benny, t, { pos: dr(-3.0, 0, -1.9), yaw: PI / 2 - 0.7, keys: [[0, 'phone1']], faces: [[0, 'confused'], [w(244), 'scared']] }); hold(P_.ph[0], C.benny, 'R', [0, 0.1, 0.1], [-1.2, PI, 0]);
    const hb = C.benny.headWorld();
    cam(t, [[w(241) - 0.1, add(hb, [2.56, 0.20, 5.12]), add(hb, [0, -0.6, 0]), 42], [w(250), add(hb, [2.08, 0.20, 4.48]), add(hb, [0, -0.6, 0]), 42]], { ap: 0.5 });
    st.vign = 0.5;
  }, true);
  shot(250, 'stepped back hit record', (t) => {
    inside({ ki: 30 });
    act(C.benny, t, { keys: [[0, 'phone1']], faces: [[0, 'scared']], walk: { path: [[DOOR[0] - 2.0, -1.9], [DOOR[0] - 4.6, -1.9]], t0: w(250), t1: w(252) + 0.3, noYaw: true }, yaw: PI / 2 });
    hold(P_.ph[0], C.benny, 'R', [0, 0.1, 0.1], [-1.2, PI, 0]);
    cam(t, [[w(250) - 0.1, dr(-9, 4.6, 3.8), dr(-2, 4.2, -1.6), 44], [w(259), dr(-9.5, 4.6, 3), dr(-2.5, 4.2, -1.6), 44]], { ap: 0.3 });
  }, true);
  shot(259, 'neck stretched over porch', (t) => {
    outside({ ki: 34, moon: 26 }); const k = S(w(263), w(268), t);
    eo(t, { pos: dr(8.5, 0, -1.4), yaw: -PI / 2, neck: 1 + 5.5 * k, nod: 0.3 + 0.9 * k, glow: 0.5, li: 50, reach: [[-0.4, -0.3], [-0.4, -0.3]] });
    cam(t, [[w(259) - 0.1, dr(20, 4, 14), dr(4, 9, -1.5), 52], [w(270), dr(19, 4.4, 12.5), dr(4, 10, -1.5), 52]], { ap: 0.1 });
  });
  shot(270, 'mouth was glowing', (t) => {
    outside({ ki: 20, moon: 12 });
    eo(t, { pos: dr(8.5, 0, -1.4), yaw: -PI / 2, neck: 6.5, nod: 0.5, glow: 0.4 + 0.9 * S(w(271), w(273), t), li: 60, talk: 0.6 });
    const hp = echoHead();
    cam(t, [[w(270) - 0.1, add(hp, [-6.5, -0.6, 2.5]), add(hp, [0, -0.5, 0]), 34], [w(274), add(hp, [-5.4, -0.5, 2.0]), add(hp, [0, -0.5, 0]), 34, 0, 'lin']], { ap: 0.6 });
  });
  shot(274, 'listening for weeks at window', (t) => {
    night([LV[0] + 9, 0, -16], { dark: true, li: 0, key: lv(9, 8, -7), ki: 45, keyC: '#ffcf8a' }); WD.lamp(1, lv(4, 7, -2), '#ffcf8a', 40, 20);
    act(C.benny, t, { pos: lv(0.6, 1.45, -7.0), yaw: 0.1, keys: [[0, SIT]], faces: [[0, 'happy']], talk: [[w(274), w(282), 0.5]] });
    act(C.mia, t, { pos: lv(3.0, 1.45, -6.8), yaw: -0.2, keys: [[0, SIT]], faces: [[0, 'joy']] });
    eo(t, { pos: lv(14, 0, -14.5), yaw: -0.75, lean: 0.35, nod: 0.6, tilt: 0.35, glow: 0.2, li: 14, reach: [[-1.0, -0.6], [-0.2, -0.1]] });
    cam(t, [[w(274) - 0.1, lv(3, 7, -31), lv(11, 7.5, -11), 48], [w(282), lv(4, 7, -29.5), lv(11, 7.5, -11), 46]], { ap: 0.2 });
  });
  shot(282, 'new voice came from outside', (t) => {
    inside({ ki: 26 });
    act(C.benny, t, { pos: dr(-4.6, 0, -1.9), yaw: PI / 2, keys: [[0, 'phone1']], faces: [[0, 'scared'], [w(285), 'terror']] }); hold(P_.ph[0], C.benny, 'R', [0, 0.1, 0.1], [-1.2, PI, 0]);
    const hb = C.benny.headWorld();
    cam(t, [[w(282) - 0.1, add(hb, [3.4, 0.4, 4.6]), add(hb, [0, -0.6, 0]), 38], [w(289), add(hb, [2.9, 0.3, 3.9]), add(hb, [0, -0.3, 0]), 38, 0, 'lin']], { ap: 0.6 });
  }, true);
  shot(289, 'echo uses mias voice', (t) => {
    outside({ ki: 30, moon: 18 });
    eo(t, { pos: dr(4.6, 0.5, -1.4), yaw: -PI / 2, neck: 0.3, nod: 1.0, lean: 0.35, talk: [w(289), e(295)], glow: 0.3, li: 55, reach: [[-1.4, -0.5], [-0.9, -0.8]], twitch: true });
    cam(t, [[w(289) - 0.1, dr(17, 8, 12), dr(3, 10, -1.5), 50], [w(296), dr(16, 8, 11), dr(3, 10.2, -1.5), 48]], { ap: 0.3 });
  });
  shot(296, 'grabbed the handle', (t) => {
    inside({ ki: 34 });
    act(C.benny, t, { keys: [[0, 'idle'], [w(299), HANDLE, 'out', 0.2]], faces: [[0, 'panic']], walk: { path: [[DOOR[0] - 4.6, -1.9], [DOOR[0] - 2.0, -1.9]], t0: w(296), t1: w(299) + 0.1, run: true, noYaw: true }, yaw: PI / 2 });
    cam(t, [[w(296) - 0.1, dr(-4.2, 4.8, 6), dr(-1.5, 3.8, -1.8), 46], [w(303), dr(-3.8, 4.6, 5.2), dr(-1.2, 3.8, -1.8), 44]], { ap: 0.4 });
  }, true);
  shot(303, 'and stopped', (t) => {
    inside({ ki: 30 });
    act(C.benny, t, { pos: dr(-2.0, 0, -1.9), yaw: PI / 2, keys: [[0, HANDLE]], faces: [[0, 'frozen']], freeze: w(303) + 0.15, noBlink: true });
    hit(w(304), { z: 0.08, sh: 0.2, ds: 0.4, ca: 0.6, hold: true });
    const hb = C.benny.headWorld();
    cam(t, [[w(303) - 0.1, add(hb, [1.76, -0.30, 4.16]), add(hb, [0, -0.3, 0]), 36], [w(305), add(hb, [1.60, -0.30, 3.84]), add(hb, [0, -0.3, 0]), 36]], { ap: 0.6 });
  }, true);
  shot(305, 'she called me benny', (t) => {
    inside({ ki: 28 });
    act(C.benny, t, { pos: dr(-2.0, 0, -1.9), yaw: PI / 2, keys: [[0, HANDLE], [w(306), 'idle', 'io', 0.4]], faces: [[0, 'frozen'], [w(307), 'think']] });
    const hb = C.benny.headWorld();
    cam(t, [[w(305) - 0.1, add(hb, [1.92, 0.00, 5.76]), add(hb, [0, -0.3, 0]), 36], [w(309), add(hb, [1.44, 0.00, 4.16]), add(hb, [0, -0.3, 0]), 36, 0, 'lin']], { ap: 0.7 });
  }, true);
  shot(309, 'mia cant say benny', (t) => {
    inside({ ki: 28 });
    act(C.benny, t, { pos: dr(-2.0, 0, -1.9), yaw: lerp(PI / 2, PI / 2 + 2.2, S(w(311), w(312) + 0.3, t)), keys: [[0, 'idle']], faces: [[0, 'shock']] });
    const hb = C.benny.headWorld();
    cam(t, [[w(309) - 0.1, add(hb, [-4.16, 0.20, 5.44]), add(hb, [0, -0.3, 0]), 40], [w(313), add(hb, [-3.84, 0.20, 4.80]), add(hb, [0, -0.3, 0]), 40]], { ap: 0.5 });
  }, true);
  shot(313, 'mia sleepy who is at the door', (t) => {
    inside({ ki: 24 }); WD.lamp(2, add(MIAI, [1, 4, 3]), '#ffe6c4', 22, 14);
    act(C.mia, t, { pos: MIAI, yaw: 0.9, keys: [[0, 'idle']], faces: [[0, 'sleep'], [w(313) + 0.2, 'bored']], talk: [[w(313), e(317), 0.6]] }); hold(P_.teddy, C.mia, 'L', [0, 0, 0.3], [0, 0, 0]);
    const hb = C.mia.headWorld();
    cam(t, [[w(313) - 0.1, add(hb, [3.6, 0.4, 3.0]), add(hb, [0, -0.7, 0]), 40], [w(318), add(hb, [3.0, 0.4, 2.4]), add(hb, [0, -0.7, 0]), 40]], { ap: 0.5 });
  }, true);
  shot(318, 'voice outside stopped', (t) => {
    outside({ ki: 30, moon: 16 }); const ts = w(320);
    eo(t, { pos: dr(4.6, 0.5, -1.4), yaw: -PI / 2, neck: lerp(0.3, 1.6, S(ts, ts + 0.8, t)), nod: lerp(1.0, 0.1, S(ts, ts + 0.8, t)), lean: lerp(0.35, 0, S(ts, ts + 0.8, t)), glow: 0.2, li: 25, twitch: true });
    cam(t, [[w(318) - 0.1, dr(21, 5.0, 12), dr(4.5, 12, -1.5), 54], [w(322), dr(20.5, 5.0, 11.5), dr(4.5, 12.5, -1.5), 54, 0, 'lin']], { ap: 0.2 });
  });
  shot(322, 'echo screams real voice', (t) => {
    outside({ ki: 30, moon: 16 }); const ts = w(325);
    const sc = S(ts - 0.1, ts + 0.15, t) * (1 - S(w(330) - 0.4, w(330), t) * 0.3);
    eo(t, { pos: dr(4.6, 0.5, -1.4), yaw: lerp(-PI / 2, 0.5, S(ts - 0.3, ts + 0.2, t)), neck: 1.6 + 1.5 * sc, scream: sc, glow: 0.4, li: 80, reach: [[-2.2 * sc, -0.4], [-2.2 * sc, -0.4]], twitch: true });
    hit(ts, { z: 0.24, sh: 1.6, ca: 2.2, ds: 0.2 }); kick(t, ts + 0.4, 0.8, 0.8);
    for (let k = 0; k < 4; k++) FX.sparkBurst(echoHead(), t, ts + k * 0.3, 18, 3 + k, 0.6, 30 + k, '#ffb24a');
    const hq = echoHead(); cam(t, [[w(322) - 0.1, add(hq, [6.5, -3, 5.5]), add(hq, [0, -1.2, 0]), 46], [ts, add(hq, [5.8, -1.4, 5]), add(hq, [0, -0.8, 0]), 46], [w(330), add(hq, [4.6, -1.0, 4]), add(hq, [0, -1, 0]), 52, 0, 'out']], { ap: 0.25 });
  });
  shot(330, 'it was on my phone', (t) => {
    inside({ ki: 30 });
    act(C.benny, t, { pos: dr(-2.6, 0, -1.9), yaw: PI / 2 - 0.7, keys: [[0, 'phone1']], faces: [[0, 'shock'], [w(333), 'think']] }); hold(P_.ph[0], C.benny, 'R', [0, 0.1, 0.1], [-1.2, PI, 0]);
    const hb = C.benny.headWorld();
    cam(t, [[w(330) - 0.1, add(hb, [2.56, 0.20, 5.12]), add(hb, [0, -0.6, 0]), 42], [w(335), add(hb, [2.08, 0.20, 4.48]), add(hb, [0, -0.6, 0]), 42]], { ap: 0.5 });
  }, true);
  shot(335, 'flashback parrot scares echo', (t) => {
    night([-24, 0, -30], { dark: true, li: 30, key: [-21, 8, -24], ki: 40, keyC: '#ffe0c0' });
    act(C.hen, t, { pos: WD.HEN, yaw: 0.6, keys: [[0, 'idle']], faces: [[0, 'scared']] }); parrotOn(C.hen, t, true);
    const tr = w(336);
    eo(t, { pos: [-17, 0, -31], yaw: -PI / 2 - 0.3, talk: [w(335), tr], glow: 0.4, li: 40, cover: S(tr, tr + 0.25, t), lean: 0.3 * S(tr, tr + 0.3, t) });
    cam(t, [[w(335) - 0.1, [-20, 5, -13], [-20.5, 6, -30], 56], [w(337), [-20, 5, -14], [-20.5, 6, -30], 56]], { ap: 0.2 });
    st.desat = 0.45; st.tint = '#ffe8c8';
  });
  shot(337, 'cant stand hearing itself', (t) => {
    inside({ ki: 30 });
    act(C.benny, t, { pos: dr(-2.6, 0, -1.9), yaw: PI / 2 - 0.4, keys: [[0, 'chin'], [w(345), 'idle', 'io', 0.3]], faces: [[0, 'think'], [w(345), 'angry']] });
    const hb = C.benny.headWorld();
    cam(t, [[w(337) - 0.1, add(hb, [2.24, 0.00, 5.12]), add(hb, [0, -0.4, 0]), 38], [w(348), add(hb, [1.76, 0.00, 4.16]), add(hb, [0, -0.4, 0]), 38, 0, 'lin']], { ap: 0.6 });
  }, true);
  shot(348, 'played it back at the door', (t) => {
    inside({ ki: 34 }); const tp = w(358);
    act(C.benny, t, { pos: dr(-1.6, 0, -1.6), yaw: PI / 2, keys: [[0, 'phone1'], [w(352), { shR: [-1.5, 0, -0.1], elR: [-0.3, 0, 0] }, 'io', 0.4]], faces: [[0, 'angry']] }); hold(P_.ph[0], C.benny, 'R', [0, 0.1, 0.1], [-0.2, -PI / 2, 0]);
    if (t > tp) { for (let k = 0; k < 6; k++) FX.sparkBurst(add(C.benny.gripWorld('R'), [0.4, 0.2, 0]), t, tp + k * 0.25, 16, 2 + k * 0.2, 0.6, 40 + k, '#ffb24a'); kick(t, tp, 0.5, 0.5); }
    cam(t, [[w(348) - 0.1, dr(-2.6, 4.8, 5.8), dr(-0.6, 3.8, -1.6), 46], [w(361), dr(-2.4, 4.6, 5.2), dr(-0.6, 3.8, -1.6), 46]], { ap: 0.3 });
  }, true);
  shot(361, 'it heard itself recoil', (t) => {
    outside({ ki: 30, moon: 16 });
    eo(t, { pos: dr(4.6, 0.5, -1.4), yaw: -PI / 2, neck: 1.0, cover: S(w(361), w(361) + 0.3, t), lean: 0.4, glow: 0.3, li: 30, twitch: true });
    for (let k = 0; k < 5; k++) FX.sparkBurst(dr(0.6, 2.5, -1.5), t, w(361) + k * 0.22, 14, 2.5, 0.6, 60 + k, '#ffb24a');
    hit(w(362), { z: 0.12, sh: 0.8, ca: 1.2 });
    cam(t, [[w(361) - 0.1, dr(20, 6, 11), dr(4.5, 11, -1.5), 52], [w(364), dr(19.5, 6, 10.5), dr(4.5, 11, -1.5), 52]], { ap: 0.25 });
  });
  shot(364, 'and it ran', (t) => {
    outside({ ki: 30, moon: 22 }); const x = lerp(3.8, 30, S(w(364), w(367) + 0.5, t));
    eo(t, { pos: dr(x, 0, lerp(-1.4, 10, S(w(364), w(367) + 0.5, t))), yaw: 1.1, walk: (t - w(364)) * 7, run: true, cover: 0.6, glow: 0.2, li: 20 });
    cam(t, [[w(364) - 0.1, dr(1, 5, -16), dr(10, 7, 2), 50], [w(367), dr(1.5, 5, -16), dr(16, 7, 6), 50]], { ap: 0.15 });
  });
  shot(367, 'town group chat', (t) => {
    inside({ ki: 30 });
    act(C.benny, t, { pos: dr(-3.2, 0, -1.9), yaw: PI / 2 - 0.7, keys: [[0, 'phone1']], faces: [[0, 'smug']] }); hold(P_.ph[0], C.benny, 'R', [0, 0.1, 0.1], [-1.2, PI, 0]);
    const hb = C.benny.headWorld();
    cam(t, [[w(367) - 0.1, add(hb, [2.56, 0.40, 5.44]), add(hb, [0, -0.8, 0]), 46], [w(376), add(hb, [2.08, 0.40, 4.80]), add(hb, [0, -0.8, 0]), 46]], { ap: 0.4 });
  }, true);
  shot(376, 'every phone in hollowbrook', (t) => {
    night([-20, 0, 0], { li: 60, key: [-20, 10, 6], ki: 30, keyC: '#ffe0c0' });
    const spots = [[-22, -6.6], [-27, -6.9], [-32, -6.6], [-37, -6.9], [-42, -6.6], [-47, -6.9]];
    const rigs = [C.hen, C.mayor, C.folk[0], C.folk[1], C.teach, C.folk[4]];
    spots.forEach(([x, z], i) => { act(rigs[i], t, { pos: [x, 0, z], yaw: 0.5, keys: [[0, 'idle'], [w(376) + i * 0.15, PHONEUP, 'back', 0.3]], faces: [[0, 'angry']] }); if (t > w(376) + i * 0.15) { hold(P_.ph[i % 5], rigs[i], 'R', [0, 0.1, 0.1], [-0.3, PI, 0]); FX.sparkBurst(add(rigs[i].gripWorld('R'), [0, 0.4, 0]), t, w(380) + (i % 3) * 0.2 + Math.floor((t - w(380)) / 0.6) * 0.6, 10, 2.2, 0.6, 10 + i, '#ffb24a'); } });
    cam(t, [[w(376) - 0.1, [-16, 4.4, 3.5], [-36, 3.8, -6.6], 50], [w(384), [-17, 4.2, 3], [-36, 3.8, -6.6], 48]], { ap: 0.1 });
  });
  shot(384, 'echo flees into woods', (t) => {
    forest({ ki: 22 }); WD.lamp(0, [0, 7, -44], '#ffb35c', 40, 30);
    const k = S(w(384), w(390), t);
    eo(t, { pos: [lerp(-4, 6, k), 0, lerp(-44, -66, k)], yaw: PI - 0.3, walk: (t - w(384)) * 7, run: true, cover: 0.7, glow: 0.2, li: 20 });
    act(C.gabw, t, { keys: [[0, 'idle']], faces: [[0, 'confused']], walk: { path: [[6, -66], [2, -50]], t0: w(391), t1: w(396) + 0.5 } });
    act(C.coach, t, { keys: [[0, 'idle']], faces: [[0, 'confused']], walk: { path: [[9, -68], [6, -51]], t0: w(392), t1: w(396) + 0.8 } });
    act(C.folk[3], t, { keys: [[0, 'idle']], faces: [[0, 'confused']], walk: { path: [[3, -68], [-1, -52]], t0: w(393), t1: w(396) + 0.9 } });
    cam(t, [[w(384) - 0.1, [-6, 4.5, -30], [2, 5, -55], 46], [w(396), [-4, 4.2, -36], [3, 4, -55], 46]], { ap: 0.2 });
  });
  shot(396, 'mrs gable coach rick other slipper', (t) => {
    forest({ ki: 30 }); WD.lamp(0, [2, 7, -42], '#ffe0c0', 50, 30);
    act(C.gabw, t, { pos: [1, 0, -49], yaw: 0.2, keys: [[0, 'cheer']], faces: [[0, 'joy']] });
    act(C.coach, t, { pos: [5.2, 0, -50], yaw: -0.3, keys: [[0, 'idle'], [w(398), 'cheer', 'back', 0.3]], faces: [[0, 'joy']] });
    act(C.folk[3], t, { pos: [-2.6, 0, -50.5], yaw: 0.3, keys: [[0, 'cheer']], faces: [[0, 'joy']] });
    const tl = w(401); const k = clamp((t - tl) / 0.7); const hb = C.gabw.headWorld([0, 1.1, 0]);
    if (t > tl) { P_.slip[1].position.set(lerp(hb[0] + 2, hb[0], k), lerp(14, hb[1], k * k), hb[2]); P_.slip[1].rotation.set(k * 6, 0.5, 0); }
    if (k >= 1) FX.poof(hb, t, tl + 0.7, 0.4, 7, 0.4);
    cam(t, [[w(396) - 0.1, [1.5, 4.4, -37], [1.5, 4, -50], 44], [w(404), [1.5, 4.6, -39], [1.5, 4.4, -50], 44]], { ap: 0.25 });
  });
  // ===== HOME + TWIST =====
  shot(404, 'mom and dad come home hug', (t) => {
    inside({ ki: 36 }); doorMesh.rotation.y = 1.3 * S(w(404), w(406), t);
    act(C.dad, t, { keys: [[0, 'idle']], faces: [[0, 'happy']], walk: { path: [[DOOR[0] + 1.5, -2.4], [DOOR[0] - 1.5, -4.2]], t0: w(406), t1: w(411) } });
    act(C.mom, t, { keys: [[0, 'idle'], [w(412), HUG, 'io', 0.4]], faces: [[0, 'happy']], walk: { path: [[DOOR[0] + 1.5, -1.0], [DOOR[0] - 2.4, -1.2]], t0: w(406), t1: w(412) } });
    act(C.benny, t, { pos: dr(-4.0, 0, -1.3), yaw: PI / 2, keys: [[0, 'idle'], [w(412) + 0.2, HUG, 'io', 0.4]], faces: [[0, 'hopeful'], [w(413), 'joy']] });
    cam(t, [[w(404) - 0.1, dr(-10, 5.8, 8), dr(-1.5, 4.0, -1.6), 46], [w(417), dr(-7, 5.4, 6.5), dr(-3.0, 4.2, -1.4), 44]], { ap: 0.3 });
  }, true);
  shot(417, 'oh bunny i was so worried', (t) => {
    inside({ ki: 36 });
    act(C.mom, t, { pos: dr(-2.4, 0, -1.2), yaw: -PI / 2, keys: [[0, { shL: [-0.5, 0, 0.25], shR: [-0.5, 0, -0.25], elL: [-0.9, 0, 0], elR: [-0.9, 0, 0] }]], faces: [[0, 'joy']], talk: [[w(417), e(422), 1]] });
    act(C.benny, t, { pos: dr(-4.1, 0, -0.3), yaw: PI / 2, keys: [[0, { shL: [-0.5, 0, 0.25], shR: [-0.5, 0, -0.25], elL: [-0.9, 0, 0], elR: [-0.9, 0, 0] }]], faces: [[0, 'joy']] });
    const hb = C.mom.headWorld();
    cam(t, [[w(417) - 0.1, add(hb, [-3.6, 0.5, -3.6]), add(hb, [0, -0.3, 0]), 38], [w(423), add(hb, [-3.0, 0.4, -3.0]), add(hb, [0, -0.4, 0]), 38]], { ap: 0.6 });
  }, true);
  shot(423, 'mom never calls me bunny', (t) => {
    inside({ ki: 22, exp: 0.85 });
    act(C.mom, t, { pos: dr(-2.4, 0, -1.2), yaw: -PI / 2, keys: [[0, { shL: [-0.5, 0, 0.25], shR: [-0.5, 0, -0.25], elL: [-0.9, 0, 0], elR: [-0.9, 0, 0] }]], faces: [[0, 'creepy']], noBlink: true });
    act(C.benny, t, { pos: dr(-4.1, 0, -0.3), yaw: PI / 2 - 0.8, keys: [[0, { shL: [-0.5, 0, 0.25], shR: [-0.5, 0, -0.25], elL: [-0.9, 0, 0], elR: [-0.9, 0, 0] }]], faces: [[0, 'joy'], [w(424), 'terror']], look: [-0.7, 0.1] });
    hit(w(424), { z: 0.12, sh: 0.5, ds: 0.4, ca: 1.0, hold: true });
    const hb = C.benny.headWorld();
    cam(t, [[w(423) - 0.1, add(hb, [0.6, 0.6, 5.4]), add(hb, [0, -0.3, 0]), 36], [w(428), add(hb, [0.5, 0.5, 4.5]), add(hb, [0, -0.3, 0]), 36, 0, 'lin']], { ap: 0.7 });
    st.vign = 0.6; st.desat = Math.max(st.desat || 0, 0.3);
  }, true);
  shot(428, 'end mom creepy mouth glow', (t) => {
    inside({ ki: 14, exp: 0.75 });
    act(C.mom, t, { pos: dr(-2.4, 0, -1.2), yaw: -PI / 2 - 0.55, keys: [[0, { shL: [-0.5, 0, 0.25], shR: [-0.5, 0, -0.25], elL: [-0.9, 0, 0], elR: [-0.9, 0, 0] }]], faces: [[0, 'creepy']], noBlink: true, extra: (tt, p) => ({ ...p, neck: add(p.neck || [0, 0, 0], [0, 0, 0.25 * S(w(429), w(432), tt)]) }) });
    act(C.benny, t, { pos: dr(-4.1, 0, -0.3), yaw: PI / 2, keys: [[0, { shL: [-0.5, 0, 0.25], shR: [-0.5, 0, -0.25], elL: [-0.9, 0, 0], elR: [-0.9, 0, 0] }]], faces: [[0, 'terror']] });
    const hb = C.mom.headWorld();
    WD.lamp(3, add(hb, [-1.3, -0.9, -1.3]), '#ff9a3a', 9 + 3 * Math.sin(t * 6), 5);
    cam(t, [[w(428) - 0.1, add(hb, [-3.8, 0.6, -3.9]), add(hb, [0, -0.2, 0]), 34], [T.duration, add(hb, [-3.2, 0.5, -3.3]), add(hb, [0, -0.2, 0]), 32, 0, 'lin']], { ap: 0.8, hand: 0.03 });
    st.vign = 0.65; st.fade = S(T.duration - 0.15, T.duration, t);
  }, true);
}

export function frameState(f) {
  const t = f / 30; st = { time: t }; hits = []; shake = 0; FX.resetFx(); hideAll();
  let k = 0; while (k < SH.length - 1 && t >= start(k + 1)) k++;
  SH[k].fn(t);
  WD.townPower(1); WD.sky.position.set(camera.position.x, 0, camera.position.z); WD.stars.position.set(camera.position.x, 0, camera.position.z);
  MOUTH.emissiveIntensity = 0.35 + MGLOW * 1.3 * (0.92 + 0.08 * Math.sin(t * 19));
  const indoor = SH[k].indoor;
  WD.updateSnow(t, !indoor); WD.ground.visible = !indoor;
  st.shot = k; st.bloom = st.bloom ?? 0.7; st.grain = st.grain ?? 0.04; st.name = SH[k].name;
  return st;
}

// ---------- captions: single word at a time, coloured by speaker ----------
const PHONE_SPANS = () => [[wS(98), wS(103)], [wS(241) - 0.1, wS(250)], [wS(330), wS(335)], [wS(367), wS(376)]];
export function captionChunk(t) {
  let c = -1; for (let i = 0; i < NW; i++) { const s = wS(i) - 0.04, e2 = i + 1 < NW ? Math.min(wS(i + 1) - 0.04, wE(i) + 0.5) : wE(i) + 0.5; if (t >= s && t < e2) c = i; }
  if (c < 0) return null;
  const wd = T.words[c]; const txt = wd.w.replace(/["“”]/g, '').replace(/[.,:;!?]+$/, '').replace(/\.\.\.$/, '').toUpperCase();
  const col = { am_michael: '#7FE3FF', am_echo: '#9CFF6A', af_heart: '#FFB0C8', af_sky: '#FF9AD5' }[wd.v] || '#FFE53E';
  const big = /^(GONE|ECHO|KNOCK|PICKLES|BUNNY|SCREAMED|RAN|STOPPED|FLORIDA)$/.test(txt);
  return { words: [txt], act: 0, k: t - wd.s, k0: t - wd.s + 0.05, big, color: big ? (wd.v === 'af_sky' || wd.v === 'af_heart' ? '#FF5FA8' : '#FF8A1F') : col, y: 0.72 };
}
function label(ctx, txt, x, y, size, fill, rot = 0, s = 1) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.font = `${size}px Lucky`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round'; ctx.lineWidth = size * 0.22; ctx.strokeStyle = '#0b0710'; ctx.strokeText(txt, 0, 0); ctx.fillStyle = fill; ctx.fillText(txt, 0, 0); ctx.restore(); }
function rr(ctx, x, y, w, h, r, fill) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); ctx.fillStyle = fill; ctx.fill(); }
// a phone held up to the viewer (diegetic screen, like the references' phone close-ups)
function phone(ctx, W, Hh, t, t0, t1, drawScreen) {
  const kin = easeOut(clamp((t - t0) / 0.3)), kout = S(t1 - 0.2, t1, t); if (kin <= 0 || kout >= 1) return;
  const pw = W * 0.62, ph = W * 0.98, x = (W - pw) / 2, y = Hh * 0.13 + (1 - kin) * Hh * 0.7 + kout * Hh * 0.7;
  ctx.save(); ctx.translate(x + pw / 2, y + ph / 2); ctx.rotate(-0.04 + noise(t * 0.8, 3) * 0.01); ctx.translate(-pw / 2, -ph / 2);
  ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 40; rr(ctx, 0, 0, pw, ph, 64, '#111318'); ctx.shadowBlur = 0;
  ctx.save(); ctx.beginPath(); ctx.roundRect(22, 22, pw - 44, ph - 44, 46); ctx.clip(); drawScreen(ctx, 22, 22, pw - 44, ph - 44, t - t0); ctx.restore();
  rr(ctx, pw / 2 - 70, 34, 140, 30, 15, '#111318');
  ctx.restore();
}
const F = (s, wgt = 700) => `${wgt} ${s}px "DejaVu Sans", Arial`;
function statusBar(ctx, x, y, w, dark) { ctx.fillStyle = dark ? '#fff' : '#111'; ctx.font = F(24, 700); ctx.textAlign = 'left'; ctx.fillText('9:02', x + 34, y + 54); ctx.textAlign = 'right'; ctx.fillText('▮▮▮ 18%', x + w - 30, y + 54); }
export function overlayFx(t) {
  const out = []; const w = wS;
  if (t < 1.3) out.push((ctx, W, Hh) => { const k = 1 - S(1.05, 1.3, t); ctx.save(); ctx.globalAlpha = k; label(ctx, "DON'T", W / 2, Hh * 0.1, 150, '#FFFFFF', -0.04); label(ctx, 'ANSWER', W / 2, Hh * 0.19, 200, '#FF8A1F', -0.04, 1 + 0.04 * Math.sin(t * 9)); ctx.restore(); });
  if (t >= w(49) && t < w(51)) { const k = t - w(49); out.push((ctx, W, Hh) => label(ctx, 'THE ECHO', W / 2, Hh * 0.15, 150, '#FFB24A', -0.03, back(clamp(k / 0.3)))); }
  if (t >= w(179) && t < w(180) + 0.2) { const k = t - w(179); out.push((ctx, W, Hh) => label(ctx, 'BUNNY!', W / 2, Hh * 0.18, 170, '#FF9AD5', -0.08, back(clamp(k / 0.15)))); }
  const KN0 = w(204) - 0.05; if (t >= KN0 && t < KN0 + 1.0) { const k = t - KN0; out.push((ctx, W, Hh) => label(ctx, 'KNOCK KNOCK', W / 2, Hh * 0.2, 130, '#FFFFFF', -0.06, back(clamp(k / 0.15)))); }
  // Florida post
  out.push((ctx, W, Hh) => phone(ctx, W, Hh, t, w(99), w(103), (c, x, y, sw, sh) => {
    c.fillStyle = '#0d0f14'; c.fillRect(x, y, sw, sh); statusBar(c, x, y, sw, true);
    c.fillStyle = '#fff'; c.font = F(30, 800); c.textAlign = 'left'; c.fillText('Mom', x + 110, y + 130); c.fillStyle = '#8b93a5'; c.font = F(22, 500); c.fillText('Miami, Florida · 2h', x + 110, y + 162);
    c.fillStyle = '#e8b796'; c.beginPath(); c.arc(x + 62, y + 140, 32, 0, 7); c.fill();
    const py = y + 195, phh = sh * 0.52; const g = c.createLinearGradient(0, py, 0, py + phh); g.addColorStop(0, '#3fb4ff'); g.addColorStop(1, '#bfe8ff'); c.fillStyle = g; c.fillRect(x, py, sw, phh);
    c.fillStyle = '#ffd23f'; c.beginPath(); c.arc(x + sw * 0.75, py + 90, 55, 0, 7); c.fill(); c.fillStyle = '#2fa0d8'; c.fillRect(x, py + phh * 0.62, sw, phh * 0.15); c.fillStyle = '#f2d59a'; c.fillRect(x, py + phh * 0.77, sw, phh * 0.23);
    c.strokeStyle = '#7a4a28'; c.lineWidth = 14; c.beginPath(); c.moveTo(x + 110, py + phh * 0.92); c.quadraticCurveTo(x + 90, py + phh * 0.5, x + 150, py + 120); c.stroke(); c.fillStyle = '#2f9a3a'; for (let i = 0; i < 6; i++) { c.save(); c.translate(x + 150, py + 120); c.rotate(i * 1.05); c.beginPath(); c.ellipse(55, 0, 60, 16, 0, 0, 7); c.fill(); c.restore(); }
    c.fillStyle = '#fff'; c.font = F(32, 800); c.fillText('Greetings from sunny', x + 30, py + phh + 60); c.fillStyle = '#ffd23f'; c.font = F(46, 900); c.fillText('FLORIDA!', x + 30, py + phh + 118);
  }));
  // text from Mom
  out.push((ctx, W, Hh) => phone(ctx, W, Hh, t, w(241) - 0.1, w(250), (c, x, y, sw, sh, dt) => {
    c.fillStyle = '#f2f2f7'; c.fillRect(x, y, sw, sh); statusBar(c, x, y, sw, false);
    c.fillStyle = '#e5e5ea'; c.fillRect(x, y + 80, sw, 110); c.fillStyle = '#e8b796'; c.beginPath(); c.arc(x + sw / 2, y + 122, 26, 0, 7); c.fill(); c.fillStyle = '#111'; c.font = F(24, 700); c.textAlign = 'center'; c.fillText('Mom', x + sw / 2, y + 176);
    const lines = ["Meeting's running", 'late.', "DON'T open the", 'door for ANYONE.']; const by = y + 260;
    if (dt > 0.15) { rr(c, x + 26, by, sw * 0.8, 70 + lines.length * 46, 30, '#e5e5ea'); c.fillStyle = '#111'; c.font = F(34, 700); c.textAlign = 'left'; lines.forEach((l, i) => { c.fillStyle = i >= 2 ? '#d81e1e' : '#111'; c.fillText(l, x + 56, by + 66 + i * 46); }); c.fillStyle = '#8e8e93'; c.font = F(22, 500); c.fillText('9:02 PM', x + 30, by + 120 + lines.length * 46); }
  }));
  // voice memo with the real scream
  out.push((ctx, W, Hh) => phone(ctx, W, Hh, t, w(330), w(335), (c, x, y, sw, sh, dt) => {
    c.fillStyle = '#0d0f14'; c.fillRect(x, y, sw, sh); statusBar(c, x, y, sw, true);
    c.fillStyle = '#fff'; c.font = F(36, 800); c.textAlign = 'center'; c.fillText('Voice Memo', x + sw / 2, y + 150); c.fillStyle = '#ff3b30'; c.beginPath(); c.arc(x + sw / 2 - 90, y + 215, 13, 0, 7); c.fill(); c.font = F(30, 700); c.fillText('REC  00:21', x + sw / 2 + 10, y + 226);
    const n = 34; for (let i = 0; i < n; i++) { const big = i > 18 && i < 28; const a = (big ? 0.9 : 0.15) * (0.4 + 0.6 * Math.abs(Math.sin(i * 1.7 + dt * 6))); const hh = 20 + a * sh * 0.32; c.fillStyle = big ? '#ffb24a' : '#6b7280'; rr(c, x + 30 + i * (sw - 60) / n, y + sh * 0.5 - hh / 2, (sw - 60) / n - 5, hh, 5, c.fillStyle); }
    c.fillStyle = '#ffb24a'; c.font = F(26, 700); c.fillText('THE ECHO (real voice)', x + sw / 2, y + sh * 0.78);
  }));
  // town group chat
  out.push((ctx, W, Hh) => phone(ctx, W, Hh, t, w(367), w(376), (c, x, y, sw, sh, dt) => {
    c.fillStyle = '#f2f2f7'; c.fillRect(x, y, sw, sh); statusBar(c, x, y, sw, false);
    c.fillStyle = '#e5e5ea'; c.fillRect(x, y + 80, sw, 100); c.fillStyle = '#111'; c.font = F(26, 800); c.textAlign = 'center'; c.fillText('HOLLOWBROOK TOWN CHAT', x + sw / 2, y + 125); c.fillStyle = '#8e8e93'; c.font = F(20, 500); c.fillText('1,284 members', x + sw / 2, y + 156);
    let by = y + 220;
    if (dt > 0.1) { rr(c, x + sw * 0.2, by, sw * 0.75, 150, 30, '#0a84ff'); c.fillStyle = '#fff'; c.font = F(26, 800); c.textAlign = 'left'; c.fillText('Benny', x + sw * 0.2 + 26, by + 40); c.fillText('▶', x + sw * 0.2 + 26, by + 100); for (let i = 0; i < 16; i++) { const hh = 10 + 30 * Math.abs(Math.sin(i * 1.9)); c.fillRect(x + sw * 0.2 + 70 + i * 16, by + 92 - hh / 2, 9, hh); } c.font = F(22, 700); c.fillText('PLAY THIS LOUD!!!', x + sw * 0.2 + 26, by + 136); }
    by += 175; const msgs = [['Mr. Henderson', 'ON IT'], ['Mayor', 'PLAYING!!!'], ['Coach Rick', 'MAX VOLUME']];
    msgs.forEach(([who, m], i) => { if (dt > 0.9 + i * 0.6) { rr(c, x + 26, by, sw * 0.62, 92, 26, '#e5e5ea'); c.fillStyle = '#8e8e93'; c.font = F(20, 700); c.textAlign = 'left'; c.fillText(who, x + 50, by + 34); c.fillStyle = '#111'; c.font = F(28, 800); c.fillText(m, x + 50, by + 72); by += 108; } });
  }));
  return out;
}
