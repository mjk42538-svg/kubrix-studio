// KUBRIX — "MY POWER IS SWIPE" (standalone). Inspired by the r/WritingPrompts premise
// "on your birthday you get a superpower based on what you did the most". Benny + little sister Mia.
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
let SM = null, MON = null, HW = null, PLATE = null, PILLOW = null;
const COAL = P('#141418'), STICK = P('#5a3a22'), CARROT = plastic('#ff8a1c', { rough: 0.5 });
function snowman(o = {}) {
  const g = group([0, 0, 0]); const M = WD.SNOW;
  mesh(new THREE.SphereGeometry(1.9, 28, 20), M, [0, 1.7, 0], g);
  const mid = group([0, 4.3, 0], g); mesh(new THREE.SphereGeometry(1.4, 26, 18), M, [0, 0, 0], mid);
  for (const y of [0.55, 0.05, -0.45]) mesh(new THREE.SphereGeometry(0.13, 10, 8), COAL, [0, y, Math.sqrt(1.4 * 1.4 - y * y) - 0.02], mid);
  const arm = (s) => { const a = group([s * 1.15, 0.35, 0], mid); mesh(new THREE.CylinderGeometry(0.06, 0.09, 2.6, 6), STICK, [s * 1.2, 0, 0], a, [0, 0, PI / 2]); a.rotation.z = s * 0.45; return a; };
  const armL = arm(1), armR = arm(-1);
  const head = group([0, 6.3, 0], g); mesh(new THREE.SphereGeometry(1.0, 26, 18), M, [0, 0, 0], head);
  for (const s of [-1, 1]) mesh(new THREE.SphereGeometry(0.13, 12, 8), COAL, [s * 0.33, 0.22, 0.9], head);
  mesh(new THREE.ConeGeometry(0.15, 1.0, 12), CARROT, [0, 0.0, 1.4], head, [PI / 2, 0, 0]);
  for (let i = 0; i < 5; i++) { const a = -0.5 + i * 0.25; mesh(new THREE.SphereGeometry(0.07, 8, 6), COAL, [Math.sin(a) * 0.5, -0.38 - Math.cos(a * 2) * 0.06 + 0.06, 0.86], head); }
  // pink bow + skirt = "a sister who's a snowman"
  const pk = P('#ff7eb6'); for (const s of [-1, 1]) mesh(new THREE.ConeGeometry(0.35, 0.7, 10), pk, [s * 0.38, 1.0, 0], head, [0, 0, s * PI / 2]); mesh(new THREE.SphereGeometry(0.2, 10, 8), pk, [0, 1.0, 0], head);
  mesh(new THREE.TorusGeometry(0.95, 0.2, 10, 26), pk, [0, 5.5, 0], g, [PI / 2, 0, 0]);
  g.visible = false; return { g, head, armL, armR };
}
function monday() {
  const g = group([0, 0, 0]); const pageT = canvasTex(512, 640, (c, w, h) => { c.fillStyle = '#f7f3ea'; c.fillRect(0, 0, w, h); c.fillStyle = '#d22a2a'; c.fillRect(0, 0, w, 170); c.fillStyle = '#fff'; c.font = '900 110px "DejaVu Sans"'; c.textAlign = 'center'; c.fillText('MON', w / 2, 125); c.fillStyle = '#1b1b22'; c.font = '900 300px "DejaVu Sans"'; c.fillText('1', w / 2, 520); c.strokeStyle = '#d9d2c2'; c.lineWidth = 4; for (let y = 560; y < 640; y += 24) { c.beginPath(); c.moveTo(30, y); c.lineTo(w - 30, y); c.stroke(); } });
  part(16, 20, 1.6, plastic('#ffffff', { map: pageT, rough: 0.6 }), [0, 10, 0], 0.4, g);
  for (const x of [-5, -1.6, 1.6, 5]) mesh(new THREE.TorusGeometry(0.7, 0.18, 8, 20), plastic('#9aa0aa', { metal: 0.8, rough: 0.3 }), [x, 20.2, 0], g);
  const eyeM = glow('#ff2a2a', 7); g.eyes = [-1, 1].map(s => { const e = mesh(new THREE.SphereGeometry(1.1, 18, 12), eyeM, [s * 3.6, 12.6, 0.9], g); e.scale.set(1, 0.55, 0.3); e.castShadow = false; return e; });
  for (const s of [-1, 1]) part(3.6, 0.7, 0.4, P('#1b1b22'), [s * 3.4, 14.0, 1.0], 0.1, g, [0, 0, s * -0.38]);
  const mouth = part(7, 1.2, 0.4, P('#1b1b22'), [0, 6.6, 1.0], 0.3, g); g.mouth = mouth;
  for (const s of [-1, 1]) { const a = part(1.0, 7, 1.0, plastic('#f7f3ea', { rough: 0.6 }), [s * 9.2, 9, 0], 0.4, g, [0, 0, s * 0.6]); }
  g.visible = false; return g;
}

export async function setupStory() {
  T = await (await fetch('../work/' + (Q.get('timing') || 'timing.json'))).json();
  try { setEnv(await (await fetch('../work/' + (Q.get('env') || 'env_v2.json'))).json()); } catch (e) { }
  wS = (i) => T.words[Math.min(i, T.words.length - 1)].s; wE = (i) => T.words[Math.min(i, T.words.length - 1)].e; NW = T.words.length;
  C.benny = new Rig(BEN); C.mia = new Rig(MIA); C.hen = new Rig(HENO); C.mayor = new Rig(MAYO); C.dad = new Rig(DADO); C.mom = new Rig(MOMO);
  const SK = ['#F2C9A0', '#C68E6A', '#8D5A3B', '#F5D3B8'], SHC = ['#f2b630', '#e94f4f', '#7cc24a', '#c3aed6'];
  C.folk = SK.map((s, i) => new Rig({ skin: s, shirt: SHC[i], pants: ['#2f3b57', '#4b3a2a', '#3d5a80', '#5a4a6a'][i], shoes: '#2a2a2a', hair: ['bob', 'cap', 'beanie', 'buzz'][i], hairColor: ['#2b1d14', '#7a4a28', '#e3b04b', '#1a1a1a'][i], capColor: ['#e0453a', '#3f6e9e', '#7b2fbe', '#2e8b57'][i], longSleeves: i % 2 === 0, scale: 1, seed: 10 + i }));
  C.allR = [C.benny, C.mia, C.hen, C.mayor, C.dad, C.mom, ...C.folk];
  SM = snowman(); MON = monday();
  C.shovel = group([0, 0, 0]); { const wood = P('#8a5a3c'); part(0.16, 3.6, 0.16, wood, [0, 0.4, 0], 0.05, C.shovel); part(0.9, 0.12, 0.16, P('#222'), [0, 2.2, 0], 0.04, C.shovel); part(1.3, 0.1, 1.2, plastic('#c0c4cc', { metal: 0.7, rough: 0.3 }), [0, -1.5, 0.35], 0.03, C.shovel, [0.35, 0, 0]); } C.shovel.visible = false;
  // props
  C.ph = part(0.5, 0.95, 0.07, plastic('#15161c', { rough: 0.25 }), [0, 0, 0], 0.05); { const sc = mesh(new THREE.PlaneGeometry(0.44, 0.86), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.2, 1.5, 2.2) }), [0, 0, 0.04], C.ph); sc.castShadow = false; } C.ph.visible = false;
  HW = group([0, 0, 0]); { const hwT = WD.textTex('HOMEWORK', { bg: '#ffffff', color: '#d22a2a', size: 90, w: 512, h: 380 }); for (let i = 0; i < 9; i++) part(2.6, 0.22, 1.9, i === 8 ? plastic('#ffffff', { map: hwT }) : P(i % 2 ? '#f4f4f0' : '#e8e8e2'), [hash(i) * 0.3 - 0.15, 0.11 + i * 0.24, hash(i + 5) * 0.3 - 0.15], 0.03, HW, [0, hash(i + 9) * 0.3 - 0.15, 0]); } HW.visible = false;
  PLATE = group([0, 0, 0]); { mesh(new THREE.CylinderGeometry(0.8, 0.6, 0.1, 24), P('#ffffff'), [0, 0, 0], PLATE); const gB = plastic('#2f8f3a', { rough: 0.8 }), sB = P('#7bbf5a'); for (let i = 0; i < 4; i++) { const x = (hash(i) - 0.5) * 0.7, z = (hash(i + 3) - 0.5) * 0.7; mesh(new THREE.CylinderGeometry(0.07, 0.09, 0.35, 6), sB, [x, 0.22, z], PLATE); for (let j = 0; j < 5; j++) mesh(new THREE.SphereGeometry(0.14, 8, 6), gB, [x + (hash(i * 9 + j) - 0.5) * 0.25, 0.45 + hash(j + i) * 0.1, z + (hash(i * 7 + j) - 0.5) * 0.25], PLATE); } } PLATE.visible = false;
  PILLOW = part(1.6, 1.0, 0.6, P('#ff7eb6'), lv(-2.6, 2.9, -8.0), 0.3, scene, [0.2, 0, 0.1]); { const bear = group(lv(-1.4, 2.6, -7.2)); mesh(new THREE.SphereGeometry(0.55, 14, 10), P('#b57a4a'), [0, 0.3, 0], bear); mesh(new THREE.SphereGeometry(0.4, 14, 10), P('#b57a4a'), [0, 1.0, 0], bear); for (const s of [-1, 1]) mesh(new THREE.SphereGeometry(0.15, 8, 6), P('#b57a4a'), [s * 0.3, 1.35, 0], bear); C.bear = bear; }
  { const c = WD.slideTex.userData.ctx; c.fillStyle = '#f7f9ff'; c.fillRect(0, 0, 1024, 576); c.fillStyle = '#2a4cc9'; c.fillRect(0, 0, 1024, 120); c.fillStyle = '#fff'; c.font = '900 64px "DejaVu Sans"'; c.fillText('MATH: 300 PROBLEMS', 40, 84); c.fillStyle = '#222'; c.font = '700 48px "DejaVu Sans"'; ['DUE: TOMORROW', '1) 7 x 8 = ?', '2) 12 x 12 = ?', '3) ...'].forEach((l, i) => c.fillText(l, 60, 210 + i * 80)); WD.slideTex.needsUpdate = true; }
  buildShots();
  window.shotList = () => SH.map((s, i) => [i, s.name, s.i0, +start(i).toFixed(2)]);
}
function start(i) { return i === 0 ? 0 : wS(SH[i].i0) - 0.07; }
function shot(i0, name, fn) { SH.push({ i0, name, fn }); }
function hideAll() {
  for (const r of C.allR) r.hide();
  SM.g.visible = false; MON.visible = false; HW.visible = false; PLATE.visible = false;
  for (const o of [C.ph, PLATE, C.shovel]) { o.visible = false; if (o.parent !== scene) scene.attach(o); }
}
function hold(obj, rig, side = 'R', pos = [0, 0, 0], rot = [0, 0, 0]) { const g = (side === 'R' ? rig.R : rig.L).grip; if (obj.parent !== g) g.add(obj); obj.position.set(...pos); obj.rotation.set(...rot); obj.scale.setScalar(1 / rig.sc); obj.visible = true; }

// swipe gesture keys (right arm flicks up; dir -1 = swipe down / back)
const ARM_F = { shR: [-1.35, 0, -0.35], elR: [-0.45, 0, 0], wrR: [0, 0, 0] };
const ARM_U = { shR: [-2.65, 0, -0.2], elR: [-0.1, 0, 0] };
const ARM_D = { shR: [-0.6, 0, -0.3], elR: [-0.2, 0, 0] };
function swipeKeys(t0, dir = 1, base = 'idle') { return [[t0 - 0.28, dir > 0 ? ARM_F : ARM_U, 'out', 0.18], [t0, dir > 0 ? ARM_U : ARM_D, 'out', 0.12], [t0 + 0.45, base, 'io', 0.35]]; }
const SWIPES = []; // [t, dir, x, y] for the 2D streak overlay

// ---------- interior bases ----------
const livBase = () => { warm(LV, [[lv(-8, 6.5, -8), '#ffcf8a', 30, 25], [lv(0, 5, 9), '#7fb2ff', 22, 20], [lv(4, 12, 2), '#ffe6c4', 18, 30]]); WD.sky.visible = true; WD.stars.visible = true; st.exposure = 0.92; };
const clsBase = () => warm(CL, [[cl(-6, 12, 4), '#ffe6c4', 40, 30], [cl(6, 10, 6), '#ffd9a8', 30, 28], [cl(10, 8, -1), '#7fb2ff', 20, 20]]);
const strBase = (o = {}) => night(STR, { key: [-43, 6, 3], ki: 35, keyC: '#ffe0c0', rim: [-49, 7, -6], ri: 40, rimC: '#7fa8ff', ...o });

function buildShots() {
  const w = wS, e = wE;
  // ===== HOOK: Benny swipes Mia away =====
  shot(0, 'hook swipe sister', (t) => {
    livBase(); const tp = w(5) + 0.05;
    act(C.benny, t, { pos: lv(2.2, 0, 0.5), yaw: -PI / 2 + 0.35, keys: [[0, ARM_F], [tp - 0.05, ARM_U, 'out', 0.12], [tp + 0.6, 'idle', 'io', 0.4]], faces: [[0, 'angry'], [tp + 0.3, 'shock']] });
    if (t < tp + 0.08) { act(C.mia, t, { pos: lv(-1.6, 0, 0.2), yaw: PI / 2 - 0.3, keys: [[0, 'phone1']], faces: [[0, 'smug']], look: [0.3, 0] }); hold(C.ph, C.mia, 'R', [0, 0.05, 0.05], [-1.2, PI, 0]); }
    else { C.ph.visible = true; C.ph.position.set(...lv(-1.6, 0.06, 0.4)); C.ph.rotation.set(-PI / 2, 0, 0.4); }
    FX.poof(lv(-1.6, 2.6, 0.2), t, tp, 0.45, 3, 0.5); FX.sparkBurst(lv(-1.6, 2.6, 0.2), t, tp, 26, 3, 0.7, 2, '#7fe3ff');
    hit(tp, { z: 0.2, sh: 1.0, ds: 0.3, ca: 1.6 }); hit(0.05, { z: 0.12, sh: 0.6, ds: 0.1, ca: 0.8 });
    cam(t, [[0, lv(0.3, 3.8, 9.2), lv(0.3, 3.3, 0.3), 58], [w(9), lv(0.3, 3.7, 8.0), lv(0.3, 3.3, 0.3), 58, 0, 'lin']], { ap: 0.35 });
  });
  shot(9, 'she didnt come back', (t) => {
    livBase(); C.ph.visible = true; C.ph.position.set(...lv(-1.6, 0.06, 0.4)); C.ph.rotation.set(-PI / 2, 0, 0.4);
    act(C.benny, t, { pos: lv(2.2, 0, 0.5), yaw: -PI / 2 + 0.2, keys: [[0, 'idle'], [w(11), 'cheeks', 'io', 0.4]], faces: [[0, 'shock'], [w(12), 'scared']] });
    const hb = C.benny.headWorld(); st.vign = 0.55;
    cam(t, [[w(9) - 0.1, add(hb, [-3.4, 0.4, 1.6]), hb, 38], [w(14), add(hb, [-2.6, 0.2, 1.2]), hb, 38, 0, 'lin']], { ap: 0.7 });
  });
  // ===== THE RULE =====
  shot(14, 'my town birthday superpower', (t) => {
    night([-52, 0, -4], { key: [-50, 8, 2], ki: 40 });
    const tb = w(24);
    [[-55, -3], [-51, -5], [-47, -3.4], [-43, -5.2]].forEach(([x, z], i) => act(C.folk[i], t, { pos: [x, 0, z], yaw: 0.2 - i * 0.12, keys: [[0, 'idle'], [tb + i * 0.07, 'cheer', 'back', 0.35]], faces: [[0, 'happy'], [tb, 'joy']] }));
    for (let i = 0; i < 4; i++) FX.sparkBurst([-55 + i * 4, 6.5, -4], t, tb + i * 0.07, 20, 3.2, 0.9, 10 + i, ['#ffd23f', '#7fe3ff', '#ff7eb6', '#9cff6a'][i]);
    hit(tb, { z: 0.12, sh: 0.5, ds: 0.1, ca: 0.6 });
    cam(t, [[w(14) - 0.1, [-49, 4.2, 10], [-49, 3.6, -4], 46], [w(25), [-49, 5.4, 6.5], [-49, 4.2, -4], 46]], { ap: 0.25 });
  });
  shot(25, 'based on what you did most', (t) => {
    strBase();
    act(C.benny, t, { pos: STR, yaw: 0.1, keys: [[0, 'chin']], faces: [[0, 'think']], talk: [[w(25), e(31), 0.5]] });
    const hb = C.benny.headWorld(); FX.qmark(add(hb, [0.9, 1.4, 0]), t, w(28), 1.2, 1);
    cam(t, [[w(25) - 0.1, add(hb, [0.2, 0.2, 4.6]), hb, 40], [w(32), add(hb, [0.1, 0.1, 3.6]), hb, 40]], { ap: 0.5 });
  });
  // ===== HENDERSON: super strength =====
  const henBase = () => { night(HEN, { key: [HEN[0] + 5, 6, HEN[2] + 7], ki: 35, keyC: '#ffd9b0', rim: [HEN[0] - 3, 7, HEN[2] - 4], ri: 40 }); WD.lamp(1, [HEN[0] + 4, 3.6, -32.6], '#ffb35c', 30, 14); };
  shot(32, 'henderson shoveled 40 years', (t) => {
    henBase(); const ph = (t - w(32)) * 9;
    act(C.hen, t, { pos: hen(0, 0, 1), yaw: 0.5, keys: [[0, 'shovel']], faces: [[0, 'bored']], extra: (tt, p) => ({ ...p, waist: [0.25 + 0.3 * Math.max(0, Math.sin(ph)), Math.sin(ph) * 0.2, 0] }) }); hold(C.shovel, C.hen, 'R', [0, -0.2, 0], [1.2, 0, 0]);
    for (let k = 0; k < 4; k++) FX.sparkBurst(hen(1.5, 1.0, 2.5), t, w(32) + k * 0.6, 12, 2, 0.6, 5 + k, '#ffffff');
    cam(t, [[w(32) - 0.1, hen(7, 5, 10), hen(0, 3, 1), 44], [w(39), hen(6, 4.6, 8.5), hen(0, 3.2, 1), 44]], { ap: 0.35 });
  });
  shot(39, 'super strength lifts snowman', (t) => {
    henBase(); const tl = w(39) + 0.1; const k = S(tl, tl + 0.35, t);
    act(C.hen, t, { pos: hen(0, 0, 1), yaw: 0.25, keys: [[0, 'idle'], [tl, 'cheer', 'back', 0.3]], faces: [[0, 'proud']] });
    SM.g.visible = true; SM.g.position.set(...hen(0.2, lerp(0, 6.6, back(k)), 0.4)); SM.g.rotation.set(0, 0.3, 0); SM.g.scale.setScalar(0.85);
    hit(tl + 0.3, { z: 0.15, sh: 0.9, ds: 0.2, ca: 0.8 }); kick(t, tl + 0.3, 0.8, 0.4);
    cam(t, [[w(39) - 0.1, hen(5, 2.5, 11), hen(0, 6.5, 1), 52], [w(41), hen(4.5, 2.2, 10), hen(0, 8, 1), 52]], { ap: 0.25 });
  });
  // ===== MAYOR: windows explode =====
  const hallBase = () => night([H[0], 0, H[2] + 6], { key: [H[0] - 4, 9, H[2] + 9], ki: 70, keyC: '#ffe6c8', rim: [H[0] + 5, 8, H[2] - 5], ri: 50, rimC: '#9fb8ff' });
  shot(41, 'mayor never stops talking', (t) => {
    hallBase();
    act(C.mayor, t, { pos: H, yaw: 0, keys: [[0, 'podium'], [w(44), 'present', 'io', 0.3]], faces: [[0, 'proud']], talk: [[w(41), e(45), 1]] });
    const hb = C.mayor.headWorld();
    cam(t, [[w(41) - 0.1, add(hb, [1.5, 0.3, 5.5]), hb, 40], [w(46), add(hb, [1.2, 0.2, 4.6]), hb, 40]], { ap: 0.5 });
  });
  shot(46, 'so loud windows explode', (t) => {
    hallBase(); const tx = w(50);
    act(C.mayor, t, { pos: H, yaw: 0, keys: [[0, 'podium'], [tx - 0.2, 'shout', 'back', 0.2]], faces: [[0, 'proud'], [tx - 0.2, 'shout']], talk: [[w(46), e(51), 1.3]] });
    [[-12, 6], [-10, 9], [11, 7], [12.5, 10]].forEach(([x, z], i) => { const pos = [H[0] + x, 0, H[2] + z]; act(C.folk[i], t, { pos, yaw: yawTo(pos, H), keys: [[0, 'idle'], [tx + i * 0.05, 'headHands', 'snap', 0.25]], faces: [[0, 'bored'], [tx, 'panic']] }); });
    [19, 23, 33, 37].forEach((x, i) => FX.shatter([x, 5, -33.7], t, tx + i * 0.04, 12, 0.8, i * 7, 0.8));
    hit(tx, { z: 0.22, sh: 1.3, ds: 0.3, ca: 1.8 });
    cam(t, [[w(46) - 0.1, [H[0] + 1, 7, H[2] + 18], [H[0], 4.8, H[2] - 3], 54], [w(52), [H[0] - 1, 7.5, H[2] + 15], [H[0], 5, H[2] - 3], 56]], { ap: 0.15 });
  });
  // ===== DAD: sleeps anywhere =====
  shot(52, 'dad sleeps mid sentence', (t) => {
    livBase(); const ts = w(59), tm = w(64);
    const asleep = (tt) => (tt > ts && tt < w(62)) || tt > tm;
    act(C.dad, t, { pos: lv(-1.0, 0, -2.0), yaw: 0.2, keys: [[0, 'present'], [ts, { from: 'idle', neck: [0.55, 0, 0.15], waist: [0.1, 0, 0] }, 'io', 0.3], [w(62), 'present', 'snap', 0.25], [tm, { from: 'idle', neck: [0.6, 0, -0.15], waist: [0.1, 0, 0] }, 'io', 0.25]],
      faces: [[0, 'happy'], [ts, 'sleep'], [w(62), 'happy'], [tm, 'sleep']], talk: [[w(52), ts - 0.05, 0.8], [w(62), tm - 0.05, 0.8]], extra: (tt, p) => (asleep(tt) ? { ...p, waist: [0.1 + 0.03 * Math.sin(tt * 2.2), 0, 0] } : p) });
    st.zzz = asleep(t) ? C.dad.headWorld([0.6, 0.9, 0]) : null;
    const hb = C.dad.headWorld();
    cam(t, [[w(52) - 0.1, add(hb, [2.4, -0.6, 10.5]), add(hb, [0, -1.6, 0]), 42], [w(65), add(hb, [1.6, -0.4, 8.5]), add(hb, [0, -1.2, 0]), 42]], { ap: 0.4 });
  });
  // ===== ME: watched Shorts the most =====
  const DSIT = { from: 'sit', ikR: { t: [-0.3, 4.2, 1.6], k: 1, pole: [1, -0.8, 0] }, neck: [0.3, 0, 0] };
  shot(65, 'i watched shorts the most', (t) => {
    livBase(); WD.lamp(3, lv(0.3, 4.3, -5.5), '#7fc8ff', 25, 6);
    act(C.benny, t, { pos: lv(0, 1.45, -7.0), yaw: 0, keys: [[0, DSIT]], faces: [[0, 'happy'], [w(68), 'joy']], look: [0, -0.5] }); hold(C.ph, C.benny, 'R', [0, 0.05, 0.05], [-1.2, PI, 0]);
    const hb = C.benny.headWorld();
    cam(t, [[w(65) - 0.1, add(hb, [2.4, 0.6, 8.5]), add(hb, [0, -1.0, 0]), 44], [w(72), add(hb, [1.2, 0.3, 5.6]), add(hb, [0, -0.8, 0]), 42]], { ap: 0.5 });
  });
  shot(72, 'my power is SWIPE', (t) => {
    strBase({ ki: 45 }); const ts = w(76);
    act(C.benny, t, { pos: STR, yaw: 0.05, keys: [[0, 'idle'], ...swipeKeys(ts)], faces: [[0, 'smug'], [ts, 'joy']], talk: [[w(72), e(75), 0.6]] });
    FX.sparkBurst(C.benny.gripWorld('R'), t, ts, 30, 3.5, 0.8, 4, '#7fe3ff');
    hit(ts, { z: 0.2, sh: 0.9, ds: 0.2, ca: 1.6 });
    const hb = C.benny.headWorld();
    cam(t, [[w(72) - 0.1, add(hb, [0.4, -0.8, 7]), add(hb, [0, -0.6, 0]), 44], [ts, add(hb, [0.2, -1.2, 5.6]), add(hb, [0, -0.3, 0]), 44], [w(77), add(hb, [0.2, -1.6, 4.6]), add(hb, [0, 0.2, 0]), 46, 0, 'out']], { ap: 0.4 });
  });
  // ===== SWIPE MONTAGE =====
  shot(77, 'homework swipe', (t) => {
    clsBase(); const ts = w(78) + 0.05;
    const desk = cl(0, 3.25, -1); HW.visible = t < ts + 0.08; HW.position.set(...desk); HW.scale.setScalar(1 + 0.06 * Math.sin(t * 20) * (t < ts ? 1 : 0));
    FX.poof(add(desk, [0, 1.2, 0]), t, ts, 0.4, 2, 0.5);
    act(C.benny, t, { pos: cl(2.8, 0, -0.3), yaw: -PI / 2 + 0.7, keys: [[0, 'idle'], ...swipeKeys(ts)], faces: [[0, 'deadpan'], [ts + 0.2, 'smug']] });
    hit(ts, { z: 0.14, sh: 0.6, ds: 0.1, ca: 1.0 });
    const hb = C.benny.headWorld(); const tg = lerp3(hb, add(desk, [0, 1, 0]), 0.5); cam(t, [[w(77) - 0.1, add(tg, [-2.0, 1.4, 7.5]), tg, 46], [w(80), add(tg, [-1.7, 1.2, 6.6]), tg, 46]], { ap: 0.4 });
  });
  shot(80, 'broccoli swipe', (t) => {
    livBase(); const ts = w(81) + 0.05;
    act(C.benny, t, { pos: lv(1, 0, 1), yaw: 0.25, keys: [[0, { shL: [-1.2, 0, 0.2], elL: [-0.9, 0, 0] }], ...swipeKeys(ts, 1, { shL: [-1.2, 0, 0.2], elL: [-0.9, 0, 0] })], faces: [[0, 'deadpan'], [ts + 0.2, 'joy']] });
    if (t < ts + 0.08) hold(PLATE, C.benny, 'L', [0, 0.15, 0.2], [0, 0, 0]);
    FX.poof(C.benny.gripWorld('L'), t, ts, 0.3, 5, 0.5);
    hit(ts, { z: 0.14, sh: 0.6, ds: 0.1, ca: 1.0 });
    const hb = C.benny.headWorld();
    const gl = C.benny.gripWorld('L'); const mid = lerp3(hb, gl, 0.5); cam(t, [[w(80) - 0.1, add(mid, [-1.0, 0.4, 6.0]), mid, 42], [w(82), add(mid, [-0.8, 0.3, 5.2]), mid, 42]], { ap: 0.4 });
  });
  shot(82, 'monday swipe saturday', (t) => {
    strBase({ ki: 50 }); const ts = w(83) + 0.05;
    act(C.benny, t, { pos: STR, yaw: 0.1, keys: [[0, 'idle'], ...swipeKeys(ts), [w(85), 'cheer', 'back', 0.3]], faces: [[0, 'bored'], [ts + 0.2, 'joy']] });
    hit(ts, { z: 0.14, sh: 0.6, ds: 0.1, ca: 1.0 });
    for (let i = 0; i < 3; i++) FX.sparkBurst(add(C.benny.headWorld(), [0, 1, 0]), t, w(85) + i * 0.15, 20, 3, 0.8, 30 + i, ['#ffd23f', '#ff7eb6', '#7fe3ff'][i]);
    const hb = C.benny.headWorld();
    cam(t, [[w(82) - 0.1, add(hb, [0.3, 0.6, 9.5]), add(hb, [0, -1.5, 0]), 44], [w(87), add(hb, [0.1, 0.3, 7.5]), add(hb, [0, -1.0, 0]), 44]], { ap: 0.3 });
  });
  // ===== MIA TAKES THE PHONE =====
  shot(87, 'i was unstoppable strut', (t) => {
    strBase({ ki: 45 });
    act(C.benny, t, { keys: [[0, 'idle']], faces: [[0, 'smug']], walk: { path: [[-47, -6], [-46.5, 0.5]], t0: w(87) - 0.1, t1: w(90) + 0.2 } });
    const hb = C.benny.headWorld();
    cam(t, [[w(87) - 0.1, [-46.5, 2.2, 6.5], add(hb, [0, -0.8, 0]), 46], [w(90), [-46.5, 2.4, 8.0], add(hb, [0, -0.8, 0]), 46]], { ap: 0.3 });
  });
  shot(90, 'mia grabbed my phone', (t) => {
    livBase(); const tg = w(95) - 0.05;
    act(C.benny, t, { pos: lv(1.6, 0, 0.5), yaw: -PI / 2 + 0.3, keys: [[0, 'phone1'], [tg + 0.1, 'recoil', 'snap', 0.25]], faces: [[0, 'happy'], [tg + 0.1, 'shock']] });
    act(C.mia, t, { keys: [[0, 'idle'], [tg - 0.1, { shR: [-1.5, 0, -0.1], elR: [-0.2, 0, 0] }, 'out', 0.12], [tg + 0.25, 'phone1', 'io', 0.25]], faces: [[0, 'smug'], [tg + 0.3, 'joy']], walk: { path: [[LV[0] - 5, 1.5], [LV[0] + 0.2, 0.4]], t0: w(90), t1: tg - 0.1, run: true }, post: () => {} });
    if (t < tg) hold(C.ph, C.benny, 'R', [0, 0.05, 0.05], [-1.2, PI, 0]); else hold(C.ph, C.mia, 'R', [0, 0.05, 0.05], [-1.2, PI, 0]);
    hit(tg, { z: 0.15, sh: 0.6, ds: 0.2, ca: 1.0 });
    cam(t, [[w(90) - 0.1, lv(-0.5, 4.6, 9.2), lv(-0.5, 3.0, 0.5), 50], [w(98), lv(-0.2, 4.4, 8.2), lv(0.2, 3.0, 0.5), 50]], { ap: 0.35 });
  });
  shot(98, 'i got so mad i swiped', (t) => {
    livBase(); const ts = w(103);
    act(C.benny, t, { pos: lv(1.6, 0, 0.5), yaw: -PI / 2 + 0.3, keys: [[0, 'idle'], ...swipeKeys(ts)], faces: [[0, 'angry'], [w(101), 'shout']], talk: [[w(98), e(102), 0.7]] });
    hit(ts, { z: 0.2, sh: 1.0, ds: 0.3, ca: 1.6 });
    const hb = C.benny.headWorld(); st.vign = 0.5;
    cam(t, [[w(98) - 0.1, add(hb, [-3.2, 0.1, 1.2]), hb, 40], [w(104), add(hb, [-2.2, 0.0, 0.8]), hb, 40, 0, 'in']], { ap: 0.6 });
  });
  shot(104, 'and she was gone', (t) => {
    livBase(); const tp = w(104) + 0.05;
    if (t < tp + 0.06) { act(C.mia, t, { pos: lv(-1.4, 0, 0.3), yaw: PI / 2 - 0.3, keys: [[0, 'phone1']], faces: [[0, 'shock']] }); hold(C.ph, C.mia, 'R', [0, 0.05, 0.05], [-1.2, PI, 0]); }
    else { const k = clamp((t - tp) / 0.35); C.ph.visible = true; C.ph.position.set(...lv(-1.4, lerp(3.2, 0.06, k * k), 0.5)); C.ph.rotation.set(-PI / 2 * k, 0, 0.4 * k); }
    FX.poof(lv(-1.4, 2.4, 0.3), t, tp, 0.45, 8, 0.6); FX.sparkBurst(lv(-1.4, 2.4, 0.3), t, tp, 26, 3, 0.7, 9, '#7fe3ff');
    act(C.benny, t, { pos: lv(2.4, 0, 0.6), yaw: -PI / 2 + 0.3, keys: [[0, ARM_U], [tp + 0.4, 'idle', 'io', 0.5]], faces: [[0, 'shock']] });
    hit(tp, { z: 0.18, sh: 0.8, ds: 0.4, ca: 1.4 });
    cam(t, [[w(104) - 0.1, lv(0.4, 6.5, 8.0), lv(0.4, 2.0, 0.4), 50], [w(108), lv(0.4, 9.0, 8.8), lv(0.4, 1.4, 0.4), 50, 0, 'out']], { ap: 0.2 });
    st.desat = Math.max(st.desat || 0, 0.4 * S(tp + 0.3, w(108), t));
  });
  // ===== EMPTY =====
  shot(108, 'her bed was empty', (t) => {
    livBase(); WD.lamp(3, lv(-2.2, 6, -4), '#ffffff', 25, 10);
    cam(t, [[w(108) - 0.1, lv(-2.0, 4.0, -1.0), lv(-2.0, 2.8, -7.6), 44], [w(112), lv(-2.0, 3.8, -3.2), lv(-2.0, 2.8, -7.6), 44]], { ap: 0.6 });
    st.desat = 0.5; st.vign = 0.6;
  });
  shot(112, 'mom didnt remember', (t) => {
    livBase();
    act(C.mom, t, { pos: lv(-2.5, 0, 0), yaw: PI / 2 - 0.2, keys: [[0, 'idle'], [w(114), 'shrug', 'io', 0.3]], faces: [[0, 'confused']], talk: [[w(112), e(116), 0.6]] });
    act(C.benny, t, { pos: lv(1.6, 0, 0.4), yaw: -PI / 2 + 0.2, keys: [[0, 'cheeks']], faces: [[0, 'scared']] });
    FX.qmark(C.mom.headWorld([0, 1.6, 0]), t, w(114), 1.3, 2);
    cam(t, [[w(112) - 0.1, lv(-0.4, 5.0, 9.2), lv(-0.4, 4.0, 0.2), 48], [w(117), lv(-0.4, 4.9, 8.4), lv(-0.4, 4.0, 0.2), 48]], { ap: 0.35 });
    st.desat = 0.3;
  });
  // ===== SWIPE BACK =====
  const BEN_BK = lv(2.4, 0, 1.6), SPOT = lv(-0.9, 0, 0.0);
  shot(117, 'i swiped back', (t) => {
    livBase(); const ts = w(126) + 0.05;
    act(C.benny, t, { pos: BEN_BK, yaw: 0.25, keys: [[0, 'idle'], [w(120), 'cross', 'io', 0.3], ...swipeKeys(ts, -1)], faces: [[0, 'worried'], [w(119), 'think'], [w(124), 'angry']], talk: [[w(117), e(127), 0.5]] });
    hit(ts, { z: 0.16, sh: 0.7, ds: 0.2, ca: 1.2 });
    const hb = C.benny.headWorld();
    cam(t, [[w(117) - 0.1, add(hb, [-1.6, 0.2, 7.0]), add(hb, [-0.4, -1.0, 0]), 42], [w(128), add(hb, [-1.2, 0.0, 6.0]), add(hb, [-0.4, -0.9, 0]), 42]], { ap: 0.45 });
  });
  const backShot = (tp, who) => (t) => {
    livBase(); const tsw = tp - 0.05;
    act(C.benny, t, { pos: BEN_BK, yaw: -PI / 2 + 0.4, keys: [[0, 'idle'], ...swipeKeys(tsw, -1)], faces: who === 'mia' ? [[0, 'worried'], [tp + 0.4, 'joy']] : [[0, 'worried'], [tp + 0.3, 'deadpan']] });
    if (t > tp) {
      if (who === 'snow') { SM.g.visible = true; SM.g.position.set(...SPOT); SM.g.rotation.set(0, 0.5, 0); SM.g.scale.setScalar(0.62 * back(clamp((t - tp) / 0.3))); SM.armL.rotation.z = 0.45 + (t > tp + 0.4 ? 1.2 + Math.sin(t * 12) * 0.3 : 0); }
      if (who === 'hen') act(C.hen, t, { pos: SPOT, yaw: 0.5, keys: [[0, 'idle'], [tp + 0.3, { shR: [-0.3, 0, -2.5], elR: [-0.5, 0, 0] }, 'back', 0.3]], faces: [[0, 'deadpan']], extra: (tt, p) => (tt > tp + 0.5 ? { ...p, elR: [-0.5 + Math.sin(tt * 12) * 0.4, 0, 0] } : p) });
      if (who === 'mia') act(C.mia, t, { pos: SPOT, yaw: 0.5, keys: [[0, 'idle']], faces: [[0, 'confused'], [w(145), 'happy']] });
    }
    FX.poof(add(SPOT, [0, 2.6, 0]), t, tp, 1.0, who.length, 0.6);
    hit(tp, { z: 0.15, sh: 0.6, ds: 0.2, ca: 1.0 });
    return { tp };
  };
  shot(128, 'swipe sister snowman', (t) => { backShot(w(128) + 0.05, 'snow')(t); cam(t, [[w(128) - 0.1, lv(0.6, 5.0, 9.4), lv(0.6, 3.4, 0.6), 50], [w(134), lv(0.6, 4.9, 8.8), lv(0.6, 3.6, 0.6), 50]], { ap: 0.3 }); });
  shot(134, 'swipe sister hen', (t) => { backShot(w(134) + 0.05, 'hen')(t); cam(t, [[w(134) - 0.1, lv(0.6, 5.2, 9.4), lv(0.6, 3.8, 0.6), 52], [w(140), lv(0.6, 5.1, 8.8), lv(0.6, 4.0, 0.6), 52]], { ap: 0.3 }); });
  shot(140, 'swipe 47 the real mia', (t) => {
    backShot(w(142) + 0.05, 'mia')(t);
    cam(t, [[w(140) - 0.1, lv(0.8, 4.6, 9.0), lv(0.2, 3.2, 0.6), 46], [w(143), lv(0.4, 4.0, 6.4), lv(-0.6, 2.8, 0.4), 44], [w(147), lv(0.0, 3.8, 5.6), lv(-0.8, 2.8, 0.4), 44]], { ap: 0.35 });
  });
  shot(147, 'hugged her so hard', (t) => {
    livBase();
    const mp = lv(-1.0, 0, 0.3), bp = lv(0.5, 0, 0.4);
    act(C.mia, t, { pos: mp, yaw: 0.35, keys: [[0, 'cheer']], faces: [[0, 'joy'], [w(152), 'neutral']], extra: (tt, p) => ({ ...p, hy: (p.hy || 0) + 0.4 * Math.abs(Math.sin(tt * 7)) }) });
    act(C.benny, t, { pos: bp, yaw: -0.35, keys: [[0, 'cheer']], faces: [[0, 'joy']], extra: (tt, p) => ({ ...p, hy: (p.hy || 0) + 0.4 * Math.abs(Math.sin(tt * 7 + 1)) }) });
    cam(t, [[w(147) - 0.1, lv(-0.25, 4.4, 8.6), lv(-0.25, 3.2, 0.3), 46], [w(155), lv(-0.25, 4.2, 7.6), lv(-0.25, 3.2, 0.3), 46]], { ap: 0.4 });
  });
  shot(155, 'mia whispers i saw everything', (t) => {
    livBase(); WD.lamp(2, lv(-3, 3.5, 3), '#7fe3ff', 30, 10); st.exposure = 0.7;
    act(C.mia, t, { pos: lv(-0.7, 0, 0.3), yaw: PI / 2 - 0.5, keys: [[0, 'idle']], faces: [[0, 'whisper'], [w(158), 'creepy']], talk: [[w(155), e(159), 0.6]], look: [0.3, 0] });
    const hb = C.mia.headWorld(); st.vign = 0.6;
    cam(t, [[w(155) - 0.1, add(hb, [2.6, 0.1, 1.4]), hb, 36], [w(160), add(hb, [2.0, 0.0, 1.0]), hb, 36, 0, 'lin']], { ap: 0.8, hand: 0.03 });
  });
  // ===== MONDAY IS MAD =====
  const MONP = [-48, 0, -27];
  shot(160, 'monday monster rises', (t) => {
    night([-48, 0, -10], { dark: true, key: [-48, 16, -24], ki: 120, keyC: '#ff3b3b', li: 50 });
    const tr = w(161); const k = S(tr - 0.1, tr + 1.2, t);
    MON.visible = true; MON.scale.setScalar(1.5); MON.position.set(MONP[0], lerp(-34, 0, k), MONP[2]); MON.rotation.set(0, 0, Math.sin(t * 3) * 0.03);
    MON.mouth.scale.y = 1 + 1.2 * Math.max(0, Math.sin(t * 7)) * S(w(163), w(164), t);
    kick(t, tr, 1.0, 1.4); hit(w(163), { z: 0.12, sh: 0.8, ds: 0.2, ca: 1.0 }); hit(w(165), { z: 0.16, sh: 1.0, ds: 0.2, ca: 1.4 });
    act(C.benny, t, { pos: [-45.2, 0, -1], yaw: PI + 0.2, keys: [[0, 'recoil']], faces: [[0, 'terror']] });
    act(C.mia, t, { pos: [-51, 0, -1.3], yaw: PI - 0.2, keys: [[0, 'cheeks']], faces: [[0, 'terror']] });
    cam(t, [[w(160) - 0.1, [-48, 1.6, 9], [-48, 12, -24], 62], [w(166), [-48, 1.2, 7.5], [-48, 16, -24], 64]], { ap: 0.15 });
  });
  shot(166, 'end what would you swipe', (t) => {
    night([-48, 0, -10], { dark: true, key: [-48, 16, -24], ki: 120, keyC: '#ff3b3b', li: 50 });
    MON.visible = true; MON.scale.setScalar(1.5); MON.position.set(MONP[0], 0, MONP[2]); MON.rotation.set(0, 0, Math.sin(t * 3) * 0.03);
    act(C.benny, t, { pos: [-47, 0, -1], yaw: 0.25, keys: [[0, 'idle'], [w(169), { shR: [-1.3, 0, -0.35], elR: [-0.45, 0, 0] }, 'io', 0.3]], faces: [[0, 'worried'], [w(171), 'smug']], talk: [[w(166), e(176), 0.6]] });
    act(C.mia, t, { pos: [-49.5, 0, -1.3], yaw: 0.4, keys: [[0, 'cheeks']], faces: [[0, 'scared']] });
    const hb = C.benny.headWorld();
    cam(t, [[w(166) - 0.1, add(hb, [-1.2, -1.5, 7.5]), add(hb, [-1.0, 3.5, 0]), 60], [T.duration, add(hb, [-1.0, -1.8, 6.5]), add(hb, [-1.0, 4.0, 0]), 60]], { ap: 0.3 });
    st.fade = S(T.duration - 0.15, T.duration, t);
  });
}

export function frameState(f) {
  const t = f / 30; st = { time: t }; hits = []; shake = 0; FX.resetFx(); hideAll();
  let k = 0; while (k < SH.length - 1 && t >= start(k + 1)) k++;
  SH[k].fn(t);
  const outdoor = /town|based|henderson|strength|mayor|loud|SWIPE|monday|strut|monster|end/.test(SH[k].name);
  WD.updateSnow(t, outdoor);
  st.shot = k; st.bloom = st.bloom ?? 0.6; st.grain = st.grain ?? 0.03; st.name = SH[k].name;
  setZ(t, st.zzz ? toScreen(st.zzz) : null);
  return st;
}
let lastState = null;
function toScreen(p) { const v = new THREE.Vector3(...p); camera.updateMatrixWorld(); v.project(camera); return [(v.x + 1) / 2, (1 - v.y) / 2]; }

// ---------- captions ----------
const SOLO = new Set([5, 76, 78, 81, 83, 103, 107, 128, 134, 143, 165]);
const BIG = new Set([5, 76, 103, 107, 165]);
const BLUEW = new Set([78, 81, 83, 128, 134]);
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
  return { words: c.map(i => clean(T.words[i].w)), act: a, k: t - wS(c[a]), k0: t - wS(c[0]) + 0.05, big, color: BLUEW.has(c[0]) ? '#7FE3FF' : null };
}
// ---------- 2D overlay graphics ----------
function label(ctx, txt, x, y, size, fill, rot = 0, s = 1) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.font = `${size}px Lucky`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round'; ctx.lineWidth = size * 0.22; ctx.strokeStyle = '#0b0710'; ctx.strokeText(txt, 0, 0); ctx.fillStyle = fill; ctx.fillText(txt, 0, 0); ctx.restore(); }
function box(ctx, x, y, w, h, fill, rot = 0) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.fillStyle = fill; ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, 22); ctx.fill(); ctx.lineWidth = 10; ctx.strokeStyle = '#0b0710'; ctx.stroke(); ctx.restore(); }
// swipe streak: finger dot travelling up (dir 1) or down (dir -1) with a glowing trail
function swipeFx(ctx, W, H, k, dir = 1, x = 0.62) {
  if (k < 0 || k > 1) return; const e = easeOut(k); const y0 = dir > 0 ? 0.78 : 0.3, y1 = dir > 0 ? 0.25 : 0.8; const y = lerp(y0, y1, e) * H; const ys = lerp(y0, y1, Math.max(0, e - 0.35)) * H;
  ctx.save(); ctx.globalAlpha = 1 - S(0.6, 1, k); const g = ctx.createLinearGradient(0, ys, 0, y); g.addColorStop(0, 'rgba(127,227,255,0)'); g.addColorStop(1, 'rgba(255,255,255,0.95)');
  ctx.strokeStyle = g; ctx.lineCap = 'round'; ctx.lineWidth = 46; ctx.beginPath(); ctx.moveTo(W * x, ys); ctx.lineTo(W * x, y); ctx.stroke();
  ctx.fillStyle = '#ffffff'; ctx.strokeStyle = '#0b0710'; ctx.lineWidth = 9; ctx.beginPath(); ctx.arc(W * x, y, 46, 0, 7); ctx.fill(); ctx.stroke();
  // chevron
  ctx.lineWidth = 14; ctx.strokeStyle = '#0b0710'; ctx.beginPath(); const cy = y + (dir > 0 ? -95 : 95); ctx.moveTo(W * x - 50, cy + dir * 40); ctx.lineTo(W * x, cy); ctx.lineTo(W * x + 50, cy + dir * 40); ctx.stroke();
  ctx.lineWidth = 7; ctx.strokeStyle = '#7FE3FF'; ctx.stroke(); ctx.restore();
}
export function overlayFx(t) {
  const out = []; const w = wS;
  // cover title (thumbnail) on the first frames
  if (t < w(9)) out.push((ctx, W, H) => { const k = 1 - S(w(9) - 0.25, w(9), t); ctx.save(); ctx.globalAlpha = k; label(ctx, 'I SWIPED MY', W / 2, H * 0.12, 130, '#FFFFFF', -0.04); label(ctx, 'SISTER', W / 2, H * 0.205, 220, '#FFE53E', -0.04, 1 + 0.05 * Math.sin(t * 9));
    ctx.save(); ctx.translate(W * 0.2, H * 0.33); ctx.rotate(0.35 + 0.08 * Math.sin(t * 10)); ctx.fillStyle = '#FF3B3B'; ctx.strokeStyle = '#0b0710'; ctx.lineWidth = 12; ctx.beginPath(); ctx.moveTo(-30, -110); ctx.lineTo(30, -110); ctx.lineTo(30, 10); ctx.lineTo(80, 10); ctx.lineTo(0, 110); ctx.lineTo(-80, 10); ctx.lineTo(-30, 10); ctx.closePath(); ctx.stroke(); ctx.fill(); ctx.restore(); ctx.restore(); });
  // swipe streaks
  const SW = [[w(5) - 0.05, 1], [w(76), 1], [w(78) + 0.05, 1], [w(81) + 0.05, 1], [w(83) + 0.05, 1], [w(103), 1], [w(126) + 0.05, -1], [w(128), -1], [w(134), -1], [w(142), -1]];
  for (const [ts, d] of SW) { const k = (t - ts + 0.12) / 0.45; if (k >= 0 && k <= 1) out.push((ctx, W, H) => swipeFx(ctx, W, H, k, d)); }
  // power card
  if (t >= w(14) && t < w(25)) { const k = t - w(14); out.push((ctx, W, H) => { const s = back(clamp(k / 0.3)); box(ctx, W / 2, H * 0.16, 860, 190, '#FFD23F', -0.03); label(ctx, '13TH BIRTHDAY', W / 2, H * 0.145, 96, '#FFFFFF', -0.03, s); label(ctx, '= SUPERPOWER', W / 2, H * 0.19, 80, '#FF3B3B', -0.03, s); }); }
  if (t >= w(25) && t < w(32)) out.push((ctx, W, H) => { label(ctx, 'WHAT YOU DID', W / 2, H * 0.13, 104, '#FFFFFF', -0.03); label(ctx, 'THE MOST', W / 2, H * 0.195, 120, '#FFE53E', -0.03); });
  // power tags
  const tag = (a, b, txt, col) => { if (t >= a && t < b) { const k = t - a; out.push((ctx, W, H) => { const x = -1000 + 1000 * easeOut(clamp(k / 0.25)); ctx.save(); ctx.translate(x, 0); box(ctx, W / 2, H * 0.15, 820, 150, col, -0.04); label(ctx, txt, W / 2, H * 0.152, 96, '#FFFFFF', -0.04); ctx.restore(); }); } };
  tag(w(39), w(41), 'POWER: STRENGTH', '#E0453A'); tag(w(46), w(52), 'POWER: LOUD', '#7b2fbe'); tag(w(57), w(65), 'POWER: NAPPING', '#2e5a8a'); tag(w(76), w(77), 'POWER: SWIPE', '#16a3c7');
  // screen time
  if (t >= w(65) && t < w(72)) { const k = t - w(65); out.push((ctx, W, H) => { const hrs = Math.min(9, Math.floor(k * 6)); box(ctx, W / 2, H * 0.15, 760, 170, '#0b0710', 0.03); label(ctx, `SCREEN TIME: ${hrs}H 41M`, W / 2, H * 0.152, 80, hrs >= 9 ? '#FF3B3B' : '#7FE3FF', 0.03); }); }
  // calendar flip MONDAY -> SATURDAY
  if (t >= w(82) && t < w(87)) { const flip = w(83) + 0.1; out.push((ctx, W, H) => { const k = clamp((t - flip) / 0.25); const sat = t > flip + 0.125; const sy = Math.abs(Math.cos(k * PI)); ctx.save(); ctx.translate(W / 2, H * 0.17); ctx.scale(1, Math.max(0.02, sy)); box(ctx, 0, 0, 680, 230, '#f7f3ea', 0); ctx.fillStyle = sat ? '#2bb24c' : '#d22a2a'; ctx.fillRect(-335, -110, 670, 70); label(ctx, sat ? 'SATURDAY' : 'MONDAY', 0, 35, 120, sat ? '#2bb24c' : '#d22a2a'); ctx.restore(); }); }
  // name card for Mia
  if (t >= w(94) && t < w(98)) { const k = t - w(94); out.push((ctx, W, H) => { const x = -700 + 760 * easeOut(clamp(k / 0.25)); ctx.save(); ctx.translate(x, H * 0.16); ctx.rotate(-0.04); ctx.fillStyle = '#ff7eb6'; ctx.beginPath(); ctx.roundRect(0, 0, 620, 150, 20); ctx.fill(); ctx.lineWidth = 10; ctx.strokeStyle = '#0b0710'; ctx.stroke(); ctx.fillStyle = '#0b0710'; ctx.font = '96px Lucky'; ctx.textBaseline = 'middle'; ctx.fillText('MIA', 40, 80); ctx.font = '56px Lucky'; ctx.fillStyle = '#ffffff'; ctx.fillText('LITTLE SIS', 250, 84); ctx.restore(); }); }
  // mom: "who's Mia?"
  if (t >= w(114) && t < w(117)) out.push((ctx, W, H) => label(ctx, '"WHO\'S MIA?"', W / 2, H * 0.14, 120, '#FFFFFF', -0.03));
  // swipe counter
  const cnt = t >= w(128) && t < w(134) ? 1 : t >= w(134) && t < w(140) ? 2 : t >= w(140) && t < w(142) ? 3 + Math.floor((t - w(140)) / 0.04) : t >= w(142) && t < w(147) ? 47 : 0;
  if (cnt) out.push((ctx, W, H) => { const n = Math.min(47, cnt); box(ctx, W / 2, H * 0.15, 620, 160, n === 47 ? '#2bb24c' : '#0b0710', -0.03); label(ctx, `SWIPE BACK #${n}`, W / 2, H * 0.152, 92, '#FFFFFF', -0.03); });
  // dad zzz
  out.push((ctx, W, H) => { if (!lastZ || lastZ.t !== t) return; const [x, y] = lastZ.p; for (let i = 0; i < 3; i++) { const ph = ((t * 0.9 + i / 3) % 1); label(ctx, 'Z', W * x + 60 * ph + i * 10, H * y - 220 * ph, 70 + 40 * ph, '#FFFFFF', -0.2, 1); } });
  // end card
  if (t >= w(166)) { const k = t - w(166); out.push((ctx, W, H) => { const s = back(clamp(k / 0.3)); label(ctx, 'WHAT WOULD', W / 2, H * 0.12, 120, '#FFFFFF', -0.05, s); label(ctx, 'YOU SWIPE?', W / 2, H * 0.195, 140, '#FFE53E', -0.05, s); }); }
  return out;
}
let lastZ = null;
export function setZ(t, s) { lastZ = s ? { t, p: s } : null; }
