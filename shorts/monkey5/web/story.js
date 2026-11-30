// THE MONKEY KING — Part 5: The Palm (Buddha's bet, five pillars, 500 years under the mountain)
import { THREE, scene, camera, PI, clamp, lerp, ss, S, easeOut, easeIn, back, spring, noise, hash, lerp3, part, P, plastic, glow, group, mesh, canvasTex } from './core.js';
import * as WD from "./mworld.js";
import * as W2 from "./mworld2.js";
import * as W3 from "./mworld3.js";
import * as W4 from "./mworld4.js";
import * as W5 from "./mworld5.js";
import { makeCast } from './cast.js';
import { act, setEnv } from './anim.js';
import * as FX from './fx.js';

let T, wS, wE, NW; const SH = []; let C = {}; let st = {};
const Q = new URLSearchParams(location.search);
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const Y = 30.2;
const su = (x, z, dy = 0) => [x, Y + dy, z];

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
  st.focus = o.focus ?? camera.position.distanceTo(new THREE.Vector3(...tg)); st.aperture = o.ap ?? 0.45;
}
const hit = (t, o = {}) => hits.push({ t, ...o });
const kick = (t, t0, amp = 0.6, dur = 0.4) => { const d = t - t0; if (d >= 0 && d < dur) shake = Math.max(shake, amp * Math.pow(1 - d / dur, 2)); };
const L = (name, c, lamps = []) => { WD.setLight(name, c); lamps.forEach((l, i) => WD.lamp(i, l[0], l[1] || '#ffd9a8', l[2] ?? 40, l[3] ?? 30)); };
const headCam = (r, off, look = [0, 0, 0]) => { const h = r.headWorld(look); return [add(h, off), h]; };
const at = (B) => (x, y, z) => [B[0] + x, B[1] + y, B[2] + z];
const hv = at(WD.HEAV), lb = at(W3.LAB), mr = at(W3.MAR), tm = at(WD.TEM), fi = at(W4.FURN);
const SEA = [260, 0, -260]; const se = at(SEA);
const BUD = [-600, 400, 0]; const bd = at(BUD);
const pm = W5.palm; const pc = (x, y, z) => W5.palm(x, z, y); const mt = at(W5.MTN); const FLYC = W5.FLY;

// ---------- setup ----------
let FUR, LID0, KNOB0, beams = [], eye3;
export async function setupStory() {
  T = await (await fetch('../work/' + (Q.get('timing') || 'timing_v2.json'))).json();
  try { setEnv(await (await fetch('../work/' + (Q.get('env') || 'env_v2.json'))).json()); } catch (e) { }
  wS = (i) => T.words[Math.min(i, T.words.length - 1)].s; wE = (i) => T.words[Math.min(i, T.words.length - 1)].e; NW = T.words.length;
  C = makeCast();
  C.staff = W2.staff(9); C.staff.visible = false;
  C.needle = W2.staff(9); C.needle.visible = false;
  C.spear = W2.spear(7); C.spear.visible = false;
  C.hal = W2.halberd(9); C.hal.visible = false;
  C.sw = [0, 1, 2].map(() => { const s = W2.sword(3.2); s.visible = false; return s; });
  C.peach = W3.bigPeach(1);
  // Erlang's third eye
  eye3 = group([0, 0.36, 0.635], C.erl.head); mesh(new THREE.SphereGeometry(0.14, 14, 10), P('#ffffff'), [0, 0, 0], eye3).scale.set(0.55, 1, 0.25); const pup = mesh(new THREE.SphereGeometry(0.07, 10, 8), glow('#ff3a2a', 2), [0, 0, 0.04], eye3); pup.scale.set(0.7, 1, 0.3); eye3.userData.pup = pup;
  // laser beams
  for (let i = 0; i < 2; i++) { const b = mesh(new THREE.CylinderGeometry(0.07, 0.07, 1, 8), glow('#ffcc33', 8), [0, 0, 0]); b.castShadow = false; b.visible = false; beams.push(b); }
  FUR = W3.lab.userData.fur; LID0 = FUR.children[1].position.clone(); KNOB0 = FUR.children[2].position.clone();
  // clouds for the Buddha's sky
  C.budClouds = group(BUD); for (let i = 0; i < 26; i++) { const a = i / 26 * PI * 2, r = 10 + hash(i) * 26; WD.cloudPuff(Math.cos(a) * r, -2 + hash(i + 1) * 2, Math.sin(a) * r, 2.5 + hash(i + 2) * 2, C.budClouds); } C.budClouds.visible = false;
  C.palmMist = group([0, 0, 0]); const mm = plastic('#ffffff', { rough: 0.9, emissive: '#fff6e0', ei: 0.12 }); for (let i = 0; i < 30; i++) { const x = -20 + hash(i + 31) * 40, z = -12 + hash(i + 32) * 34; if (Math.abs(x) < 9) continue; WD.cloudPuff(...pm(x, z, -0.6), 0.5 + hash(i + 33) * 0.4, C.palmMist, mm); } C.palmMist.visible = false;
  buildShots();
  window.shotList = () => SH.map((s, i) => [i, s.name, s.i0, +start(i).toFixed(2)]);
}
function start(i) { return i === 0 ? 0 : wS(SH[i].i0) - 0.07; }
function shot(i0, name, fn) { SH.push({ i0, name, fn }); }
const PROPS = () => [C.spear, C.staff, C.needle, C.hal, C.peach, ...C.sw, WD.nimbus, W3.flag, W3.gourd, W5.nest, ...W5.birds, W5.brush];
let sigK = 1; const sig = (k) => { k = Math.round(clamp(k) * 60) / 60; if (k !== sigK) { W5.drawSig(k); sigK = k; } };
function hideAll() {
  for (const r of C.all) r.hide(); for (const o of PROPS()) { o.visible = false; if (o.parent !== scene) scene.attach(o); o.scale.setScalar(1); o.rotation.set(0, 0, 0); }
  W3.hideSets(); W4.hideSets4(); W5.hideSets5(); C.palmMist.visible = false; W5.hand.position.set(...W5.HND); W5.hand.rotation.set(0, 0, 0); W5.hand.scale.setScalar(1); W5.mtn.scale.setScalar(1); C.budClouds.visible = false; W3.desk.visible = false;
  FUR.children[1].position.copy(LID0); FUR.children[1].rotation.set(0, 0, 0); FUR.children[2].position.copy(KNOB0);
  for (const b of beams) b.visible = false; C.wkR.faceOpt.eyeCol = null; sig(1); eye3.userData.pup.material.emissiveIntensity = 2;
}
function hold(obj, rig, side = 'R', pos = [0, 0, 0], rot = [0, 0, 0], s = 1) { const g = (side === 'R' ? rig.R : rig.L).grip; if (obj.parent !== g) g.add(obj); obj.position.set(...pos); obj.rotation.set(...rot); obj.scale.setScalar(s / rig.sc); obj.visible = true; }
function onHead(obj, rig, pos = [0, 0.85, 0], rot = [0, 0, 0], s = 1) { if (obj.parent !== rig.head) rig.head.add(obj); obj.position.set(...pos); obj.rotation.set(...rot); obj.scale.setScalar(s); obj.visible = true; }
function free(obj, pos, rot = [0, 0, 0], s = 1) { if (obj.parent !== scene) scene.attach(obj); obj.position.set(...pos); obj.rotation.set(...rot); obj.scale.setScalar(s); obj.visible = true; }
const bob = (amp = 0.3, sp = 9) => (tt, p, i = 0) => ({ ...p, hy: (p.hy || 0) + Math.abs(Math.sin(tt * sp + i)) * amp, shL: add(p.shL || [0, 0, 0], [0, 0, Math.abs(Math.sin(tt * sp + i)) * 1.2]), shR: add(p.shR || [0, 0, 0], [0, 0, -Math.abs(Math.sin(tt * sp + i + 1)) * 1.2]) });
const laugh = (tt, p) => ({ ...p, waist: add(p.waist || [0, 0, 0], [0.15 + 0.12 * Math.abs(Math.sin(tt * 13)), 0, 0]), neck: [-0.35, 0, 0] });
const laughF = { happy: 1, smile: 1, mouthOpen: 0.95, teeth: 1, browH: 0.5, browA: 0.4 };
const calmF = { happy: 0.7, smile: 0.5, open: 0.45, browH: 0.1 };
function beam(i, a, b) { const m = beams[i]; const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b); const d = B.clone().sub(A); m.position.copy(A.clone().add(B).multiplyScalar(0.5)); m.scale.set(1, d.length(), 1); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); m.visible = true; }
function goldEyes(r, t, lasers = null, glowS = 0.9) {
  r.faceOpt.eyeCol = '#ffb000';
  for (const ex of [-0.27, 0.27]) { const p = r.headWorld([ex, 0.1, 0.7]); FX.sprite(FX.TEX.spark, p, glowS * 0.45 * (1 + 0.15 * Math.sin(t * 20 + ex)), 0.85, t * 3, '#ffc830', true, 2); }
  if (lasers) [-0.27, 0.27].forEach((ex, i) => { const p = r.headWorld([ex, 0.1, 0.72]); beam(i, p, add(lasers, [ex * 2, 0, 0])); FX.sprite(FX.TEX.spark, add(lasers, [ex * 2, 0, 0]), 2.2, 1, t * 5 + i, '#ffd040', true, 3); });
}
function fireAround(c, t, n = 30, R = 3, H = 5, col = '#ff7a2a') { for (let i = 0; i < n; i++) { const y = (t * (2 + hash(i) * 2) + hash(i + 3) * H) % H; const a = hash(i + 1) * PI * 2, r = R * (0.6 + 0.4 * hash(i + 2)); FX.sprite(FX.TEX.spark, [c[0] + Math.cos(a) * r, c[1] + y, c[2] + Math.sin(a) * r], (1.4 - y / H) * 1.1, 1 - y / H, i + t, col, true, 2.2); } }
function wind(c, t, n = 14) { for (let i = 0; i < n; i++) { const a = t * 4 + i * 0.9; const r = 1.4 + 0.3 * Math.sin(i); FX.sprite(FX.TEX.spark, [c[0] + Math.cos(a) * r, c[1] + 0.6 + (i % 5) * 0.6, c[2] + Math.sin(a) * r], 0.35, 0.8, a, '#9ad8ff', true, 1.6); } }
const nimbusUnder = (rig, t, s = 1.25) => { const n = WD.nimbus; n.visible = true; n.position.set(...add(rig.root.position.toArray(), [0, 0.2, 0])); n.rotation.set(0, rig.root.rotation.y + PI / 2, Math.sin(t * 3) * 0.05); n.scale.setScalar(s); };

function buildShots() {
  const w = wS, e = wE;
  const H = WD.HEAV;
  // ---------- lights / helpers ----------
  const labL = (t, boost = 0) => { L('lair', W3.LAB, [[lb(-4, 3, -3), '#ff8a3a', 90 + 20 * Math.sin(t * 13) + boost * 200, 25 + boost * 10], [lb(4, 9, 3), '#ffd8a8', 70, 30], [lb(5, 5, -1), '#ffe0a0', 40, 12]]); W3.lab.visible = true; st.exposure = 1.15; W3.fireMat.emissiveIntensity = 2.6 + 0.6 * Math.sin(t * 17) + boost * 4; };
  const heavL = (c = H) => L('heaven', c);
  const budL = (t) => { L('heaven', BUD, [[bd(0, 30, 20), '#fff0c0', 50, 80]]); W4.lotus.visible = true; W4.lotus.position.set(...bd(0, 0, 0)); W4.lotus.scale.setScalar(2.2); W4.halo.visible = true; W4.halo.position.set(...bd(0, 24, -3)); W4.halo.rotation.set(0, 0, t * 0.15); W4.halo.scale.setScalar(1.3); st.bloom = 0.7; st.exposure = 0.85; st.tint = '#fff2d0'; };
  const buddha = (t, keys = [[0, 'sit']], talk = null, faces = [[0, calmF]]) => act(C.bud, t, { pos: bd(0, 2.4, 0), yaw: 0, keys, faces, talk });
  // the giant hand in golden heaven light (mist = hide the palm so the fingers read as pillars)
  const handL = (t, mist = false) => { L(mist ? 'misty' : 'heaven', W5.HND, [[pm(0, 10, 20), '#fff0c0', 40, 80]]); W5.hand.visible = true; C.palmMist.visible = mist; W4.halo.visible = !mist; W4.halo.position.set(...pm(0, -150, 70)); W4.halo.rotation.set(0, 0, t * 0.1); W4.halo.scale.setScalar(9); st.tint = mist ? '#f4f0ff' : '#fff2d0'; st.bloom = 0.65; st.exposure = mist ? 1.0 : 0.9; };
  const mtnL = (name = 'day') => { L(name, W5.MTN); W5.mtn.visible = true; W5.ground.visible = true; };
  const SINK = 4.2; const HP = add(W5.HEADP, [0, -SINK, 0]);
  const trapped = (t, faces, o = {}) => act(C.wkR, t, { pos: HP, yaw: 0, keys: [[0, { from: 'idle', shL: [0.04, 0, 0.3], shR: [0.04, 0, -0.3] }]], faces, look: o.look, noSacc: o.noSacc, noBlink: o.noBlink, talk: o.talk });
  const nestOn = (t, k = 1) => { if (k <= 0) return; onHead(W5.nest, C.wkR, [0, 0.98, -0.05], [0, 0, 0], 0.62 * Math.max(0.01, back(clamp(k)))); };
  const birdsOn = (t, k = 1) => { W5.birds.forEach((b, i) => { const hp = C.wkR.headWorld([i ? 0.35 : -0.35, 1.25, i ? -0.2 : 0.15]); const kk = clamp(k * 1.4 - i * 0.4); const from = add(hp, [i ? 8 : -8, 6, 4]); const p = lerp3(from, hp, easeOut(kk)); free(b, add(p, [0, kk >= 1 ? Math.abs(Math.sin(t * 6 + i)) * 0.12 : 0, 0]), [0, i ? -2.2 : 2.0 + Math.sin(t * 2) * 0.3, 0], 0.62); W5.flapB(b, t + i, kk < 1 ? 26 : 6, kk < 1 ? 0.9 : 0.12); }); };
  const nimbusUnder = (rig, t, s = 1.25) => { const n = WD.nimbus; n.visible = true; n.position.set(...add(rig.root.position.toArray(), [0, 0.2, 0])); n.rotation.set(0, rig.root.rotation.y + PI / 2, Math.sin(t * 3) * 0.05); n.scale.setScalar(s); };

  // ===== HOOK: head sticking out of a mountain, birds nesting on it =====
  shot(0, 'HOOK head under the mountain + nest', (t) => {
    mtnL('day');
    trapped(t, [[0, { open: 0.7, smile: -0.6, browH: 0.5, browA: -0.8, lookY: 0.4 }]], { look: [0, 0.3] });
    nestOn(t, 1); birdsOn(t, 1);
    const [cp, h] = headCam(C.wkR, [1.3, 0.9, 5.6]); cam(t, [[0, cp, add(h, [0, 0.35, 0]), 40, 0.03], [w(4), add(cp, [0.2, 0.1, -0.6]), add(h, [0, 0.35, 0]), 40, 0.03, 'out']], { ap: 0.45 });
    st.bloom = 0.6;
  });
  shot(4, 'cost me 500 years (crane up: the mountain)', (t) => {
    mtnL('day');
    trapped(t, [[0, 'sad']]); nestOn(t, 1); birdsOn(t, 1);
    const k = S(w(4) - 0.1, w(14), t);
    cam(t, [[w(4) - 0.1, mt(4, 4, 24), mt(0, 2.4, 18), 44], [w(10), mt(28, 30, 80), mt(0, 14, 0), 46, 0, 'io'], [w(14), mt(30, 34, 88), mt(0, 15, 0), 46]], { ap: 0.0 });
  });
  // ===== RECAP =====
  shot(14, 'Last time: burst out of the furnace (gold eyes)', (t) => {
    labL(t, 1);
    act(C.wkR, t, { pos: lb(-4, 0, -0.5), yaw: 0.1, keys: [[0, { from: 'cheer', shL: [-0.3, 0, 1.6], shR: [-0.3, 0, -1.6] }]], faces: [[0, 'shout']], extra: (tt, p) => ({ ...p, hy: (p.hy || 0) + 0.1 * Math.sin(tt * 9) }) });
    goldEyes(C.wkR, t, null, 1.1);
    FUR.children[1].position.set(LID0.x + 1.5, LID0.y + 9 + Math.sin(t * 2) * 0.3, LID0.z); FUR.children[1].rotation.set(0.6 + t * 0.4, 0, 0.4); FUR.children[2].position.set(KNOB0.x - 2, KNOB0.y + 12, KNOB0.z);
    fireAround(lb(-4, 0, -2), t, 46, 4, 7);
    hold(C.staff, C.wkR, 'R', [0, 0, 0], [PI / 2, t * 10, 0], 0.9);
    cam(t, [[w(14) - 0.1, lb(1.5, 3.0, 9.5), lb(-4, 4.8, -1), 52, 0.04], [w(26), lb(1.1, 3.2, 8.4), lb(-4, 5.0, -1), 50, 0.04, 'out']], { ap: 0.15 });
    st.bloom = 0.95;
  });
  shot(26, 'smashed my way to the throne', (t) => {
    heavL(); WD.updatePetals(t, true, 'spark');
    const k = clamp((t - w(26)) / (w(33) - w(26)));
    act(C.wkR, t, { pos: hv(0, 0.4, 6 - 10 * k), yaw: PI, keys: [[0, { from: 'cheer', shL: [0.04, 0, 0.3] }]], faces: [[0, 'shout']] });
    hold(C.staff, C.wkR, 'R', [0, 0, 0], [PI / 2, t * 16, 0]); goldEyes(C.wkR, t, null, 0.6);
    C.sold.forEach((s, i) => { const t0 = w(27) + i * 0.25; const kk = Math.max(0, t - t0); const x = (i % 2 ? 1 : -1) * (2 + i); act(s, t, { pos: hv(x * (1 + kk * 2), 0.4 + 10 * kk - 5 * kk * kk, -2 - i * 1.5 + 3 * kk), yaw: PI, pitch: Math.min(PI, kk * 6), keys: [[0, 'recoil']], faces: [[0, 'panic']] }); FX.sparkBurst(hv(x, 3, -2 - i * 1.5), t, t0, 14, 1.8, 0.5, i, '#ffffff'); hit(t0, { z: 0.08, sh: 0.5, ds: 0, ca: 0.6 }); });
    jadeSitT(t);
    cam(t, [[w(26) - 0.1, hv(-4.5, 7.5, 9), hv(0, 4, -4), 52], [w(33), hv(-4, 6.5, 4), hv(0, 5, -10), 50]], { ap: 0.1 });
  });
  function jadeSitT(t) { act(C.jade, t, { pos: [H[0], H[1] + 1.0, H[2] - 10.6], yaw: 0, keys: [[0, { from: 'sit', shL: [-2.0, 0, 0.6], shR: [-2.0, 0, -0.6] }]], faces: [[0, 'terror']] }); }
  // ===== THE BUDDHA =====
  shot(33, 'a giant golden Buddha floated in on a lotus', (t) => {
    budL(t);
    const k = S(w(33) - 0.1, w(40), t); const dy = 30 * (1 - k);
    W4.lotus.position.set(...bd(0, dy, 0)); W4.halo.position.set(...bd(0, 24 + dy, -3));
    act(C.bud, t, { pos: bd(0, 2.4 + dy, 0), yaw: 0, keys: [[0, 'sit']], faces: [[0, calmF]] });
    act(C.wkR, t, { pos: bd(-2, 1, 28), yaw: PI, keys: [[0, 'idle']], faces: [[0, 'shock']], look: [0, 0.7] }); nimbusUnder(C.wkR, t); hold(C.staff, C.wkR, 'R', [0, 0, 0], [PI / 2, 0.3, 0]);
    for (let i = 0; i < 16; i++) FX.sprite(FX.TEX.spark, bd((hash(i) - 0.5) * 30, 2 + ((t * 2 + hash(i + 1) * 30) % 30) + dy, (hash(i + 2) - 0.5) * 10), 0.7, 0.8, i, '#ffe08a', true, 2);
    cam(t, [[w(33) - 0.1, bd(5, 4, 50), bd(0, 16, 0), 46, 0.03], [w(43), bd(4, 5, 44), bd(0, 14, 0), 46, 0.03]], { ap: 0.0 });
  });
  shot(43, 'Super calm. (Buddha face)', (t) => {
    budL(t); buddha(t, [[0, 'sit']], null, [[0, { happy: 0.9, smile: 0.6, open: 0.3, browH: 0.1 }]]);
    const [cp, h] = headCam(C.bud, [0.0, 0.2, 9.5]); cam(t, [[w(43) - 0.1, cp, h, 40], [w(45), add(cp, [0, 0, -1.2]), h, 40]], { ap: 0.5 });
  });
  shot(45, 'Way too calm (Wukong suspicious)', (t) => {
    budL(t); buddha(t);
    act(C.wkR, t, { pos: bd(-2, 1, 28), yaw: PI, keys: [[0, { from: 'chin' }]], faces: [[0, 'suspicious']], look: [0.2, 0.5] }); nimbusUnder(C.wkR, t);
    const [cp, h] = headCam(C.wkR, [-1.0, 0.2, -4.2]); cam(t, [[w(45) - 0.1, cp, h, 38], [w(48), add(cp, [0, 0, 0.6]), h, 36]], { ap: 0.7 });
  });
  shot(48, '"Monkey. If you can jump out of my hand..."', (t) => {
    budL(t); buddha(t, [[0, 'sit'], [w(52), { from: 'sit', shR: [-1.3, 0, -0.2], elR: [-0.6, 0, 0], wrR: [-0.6, 0, 0] }, 'io', 0.5]], [[w(48), e(59), 0.6]]);
    const [cp, h] = headCam(C.bud, [2.5, -2.5, 24]); cam(t, [[w(48) - 0.1, cp, add(h, [0, -3, 0]), 44], [w(55), add(cp, [-1, 0, -2]), add(h, [0, -3, 0]), 44]], { ap: 0.2 });
  });
  shot(55, '...heaven is yours (the giant palm)', (t) => {
    handL(t);
    act(C.wkR, t, { pos: pm(0, 42, 10), yaw: PI, keys: [[0, 'idle']], faces: [[0, 'shock']], look: [0, 0.4] }); nimbusUnder(C.wkR, t);
    cam(t, [[w(55) - 0.1, pc(3, 17, 58), pc(0, 14, -10), 50], [w(60), pc(2, 16, 54), pc(0, 16, -10), 50]], { ap: 0.0 });
    st.bloom = 0.75;
  });
  shot(60, 'I laughed. His hand?', (t) => {
    budL(t);
    act(C.wkR, t, { pos: bd(-2, 1, 28), yaw: PI + 0.3, keys: [[0, 'hips'], [w(62), { from: 'point' }, 'out', 0.25]], faces: [[0, laughF], [w(62), 'smug']], extra: t < w(62) ? laugh : null }); nimbusUnder(C.wkR, t);
    const [cp, h] = headCam(C.wkR, [-2.2, -0.4, -6.0]); cam(t, [[w(60) - 0.1, cp, add(h, [0, -0.6, 0]), 42], [w(64), add(cp, [0.5, 0, 0.8]), add(h, [0, -0.6, 0]), 42]], { ap: 0.3 });
  });
  shot(64, '108,000 miles in one flip', (t) => {
    L('day', FLYC);
    const fk = clamp((t - w(72)) / 0.7);
    act(C.wkR, t, { pos: add(FLYC, [0, 3 * Math.sin(PI * fk), 0]), yaw: 0, pitch: -fk * PI * 2, keys: [[0, 'hips'], [w(71), { from: 'cheer' }, 'back', 0.25]], faces: [[0, 'smug'], [w(71), 'joy']] }); if (t < w(72)) nimbusUnder(C.wkR, t);
    W5.flyClouds.visible = true; W5.flyUpdate(t, 12);
    for (let i = 0; i < 12; i++) if (fk > 0 && fk < 1) FX.sprite(FX.TEX.spark, C.wkR.headWorld([0, -1.5 + i * 0.2, 0]), 0.4, 1 - fk, i, '#ffe07a', true, 2);
    const [cp, h] = headCam(C.wkR, [0.8, -0.6, 9.0]); cam(t, [[w(64) - 0.1, add(FLYC, [1.2, 4, 10]), add(FLYC, [0, 3.5, 0]), 44], [w(76), add(FLYC, [0.8, 4.4, 12.5]), add(FLYC, [0, 4, 0]), 46]], { ap: 0.2 });
  });
  // ===== THE BET =====
  shot(76, 'So I jumped on his palm', (t) => {
    handL(t);
    const ld = w(78) + 0.1, k = clamp((t - (ld - 0.5)) / 0.5);
    act(C.wkR, t, { pos: add(pm(0, 6), [0, 8 * (1 - easeOut(k)), 0]), yaw: PI, keys: [[0, { from: 'cheer', hipL: [-1.2, 0, 0], knL: [1.4, 0, 0] }], [ld, { from: 'hips' }, 'back', 0.25]], faces: [[0, 'joy'], [ld, 'smug']] });
    FX.sparkBurst(pm(0, 6, 0.3), t, ld, 18, 2.5, 0.6, 3, '#fff0c0'); hit(ld, { z: 0.06, sh: 0.4, ds: 0, ca: 0.4 });
    cam(t, [[w(76) - 0.1, pc(14, 40, 30), pc(0, 4, 0), 48], [w(82), pc(12, 32, 26), pc(0, 4, 2), 48]], { ap: 0.0 });
  });
  shot(82, 'And I flipped. Once. Twice.', (t) => {
    handL(t);
    const f1 = w(85) - 0.15, f2 = w(86) - 0.15;
    const fk = clamp((t - f1) / 0.5) + clamp((t - f2) / 0.5);
    const up = 4 * Math.sin(PI * (fk % 1)) * (fk > 0 && fk < 2 ? 1 : 0);
    act(C.wkR, t, { pos: add(pm(0, 6), [0, up, 0]), yaw: PI, pitch: -fk * PI * 2, keys: [[0, 'hips'], [f1, { from: 'cheer' }, 'back', 0.2]], faces: [[0, 'smug'], [f1, 'joy']] });
    for (const tt of [f1, f2]) FX.sparkBurst(pm(0, 6, 3), t, tt + 0.25, 12, 2, 0.5, tt, '#ffe07a');
    cam(t, [[w(82) - 0.1, pc(-4, 7, 22), pc(0, 4.5, 6), 46], [w(87), pc(-3, 6.5, 19), pc(0, 5, 6), 46]], { ap: 0.15 });
  });
  shot(87, 'GONE (streak into the sky)', (t) => {
    handL(t);
    const g0 = w(87) - 0.05;
    FX.poof(pm(0, 6, 3), t, g0, 1.6, 9, 0.6); hit(g0, { z: 0.14, sh: 0.8, ds: 0, ca: 1.2 }); st.flash = 0.4 * Math.max(0, 1 - Math.abs(t - g0) / 0.1);
    for (let i = 0; i < 30; i++) { const k = clamp((t - g0) / 0.5); if (k <= 0) break; FX.sprite(FX.TEX.spark, add(pm(0, 6, 3), [i * 0.4 * k, i * 1.4 * k, -i * 2.5 * k]), 1.0 - i * 0.02, 1 - k * 0.5, i, '#ffe07a', true, 2.5); }
    cam(t, [[w(87) - 0.1, pc(-3, 6.5, 19), pc(0, 5, 6), 46], [w(88), pc(-3, 6, 17), pc(0, 9, 0), 48]], { ap: 0.0 });
  });
  shot(88, 'I flew past clouds', (t) => {
    L('day', FLYC);
    act(C.wkR, t, { pos: FLYC, yaw: PI, keys: [[0, { from: 'point', waist: [0.35, 0, 0] }]], faces: [[0, 'joy']], extra: (tt, p) => ({ ...p, hy: (p.hy || 0) + 0.2 * Math.sin(tt * 8) }) }); nimbusUnder(C.wkR, t, 1.4);
    W5.flyClouds.visible = true; W5.flyUpdate(t, 140); W5.streaks.visible = true; W5.streakUpdate(t, 260);
    cam(t, [[w(88) - 0.1, add(FLYC, [2.5, 4.5, -10]), add(FLYC, [0, 3.2, 0]), 52], [w(92), add(FLYC, [2, 4, -9]), add(FLYC, [0, 3.2, 0]), 54]], { ap: 0.1, hand: 0.15 });
    st.bloom = 0.7;
  });
  shot(92, 'past stars', (t) => {
    L('night', FLYC); st.exposure = 1.15;
    act(C.wkR, t, { pos: FLYC, yaw: PI, keys: [[0, { from: 'cheer', waist: [0.3, 0, 0] }]], faces: [[0, 'joy']] }); nimbusUnder(C.wkR, t, 1.4);
    W5.streaks.visible = true; W5.streakUpdate(t, 320);
    for (let i = 0; i < 30; i++) { const z = 40 - ((hash(i) * 120 + t * 200) % 120); FX.sprite(FX.TEX.spark, add(FLYC, [(hash(i + 1) - 0.5) * 40, (hash(i + 2) - 0.5) * 30, z]), 0.8, 1, i, '#cfe8ff', true, 3); }
    cam(t, [[w(92) - 0.1, add(FLYC, [-3, 2.5, -9]), add(FLYC, [0, 3.5, 0]), 54, -0.1], [w(94), add(FLYC, [-2.5, 2.2, -8]), add(FLYC, [0, 3.5, 0]), 56, -0.12]], { ap: 0.0, hand: 0.2 });
  });
  shot(94, 'all the way to the end of the world', (t) => {
    handL(t, true);
    const k = clamp((t - w(94)) / (w(103) - w(94)));
    act(C.wkR, t, { pos: lerp3(pm(-30, 60, 30), pm(0, 4, 2), easeOut(k)), yaw: PI, keys: [[0, { from: 'point', waist: [0.3, 0, 0] }]], faces: [[0, 'joy'], [w(99), 'shock']] }); nimbusUnder(C.wkR, t, 1.4);
    cam(t, [[w(94) - 0.1, pc(6, 12, 34), pc(0, 14, -15), 54], [w(103), pc(4, 6, 20), pc(0, 18, -15), 54]], { ap: 0.0 });
  });
  shot(103, 'Five giant pillars (low angle)', (t) => {
    handL(t, true);
    act(C.wkR, t, { pos: pm(0, 2), yaw: PI, keys: [[0, 'idle']], faces: [[0, 'shock']], look: [0, 0.8] });
    cam(t, [[w(103) - 0.1, pc(1.5, 1.2, 12), pc(0, 30, -18), 62, 0.05], [w(106), pc(1.2, 1.0, 10), pc(0, 34, -18), 64, 0.05]], { ap: 0.0 });
  });
  shot(106, 'I wrote my name on one', (t) => {
    handL(t, true);
    const wk = S(w(108), w(112), t); sig(wk);
    const sp = W5.onFinger(1, 10 + 4 - 8 * wk, 1.3);
    act(C.wkR, t, { pos: add(pm(-4.4, -15 + 5), [0, 4.2, 0]), yaw: PI, keys: [[0, { from: 'idle', ikR: { t: [0, 0, 0], k: 0 } }]], faces: [[0, { open: 0.6, smirk: 1, smile: 0.6, browH: 0.4, browTilt: 1 }]], world: [['R', add(sp, [0.3 * Math.sin(t * 18), 0, 0]), 1, [1, -0.5, 0]]] }); nimbusUnder(C.wkR, t, 1.3);
    hold(W5.brush, C.wkR, 'R', [0, -0.2, 0.2], [0.4, 0, 0], 1.4);
    cam(t, [[w(106) - 0.1, pc(3, 8.5, 2), pc(-4.4, 10, -13), 46], [w(112), pc(2, 9, 0), pc(-4.4, 10, -13), 46]], { ap: 0.2 });
  });
  shot(112, '"The Great Sage was here." (the signature)', (t) => {
    handL(t, true); sig(1);
    act(C.wkR, t, { pos: add(pm(3, -7), [0, 4.2, 0]), yaw: PI - 0.5, keys: [[0, 'hips']], faces: [[0, 'proud']] }); nimbusUnder(C.wkR, t, 1.3);
    const fp = W5.onFinger(1, 10, 0); cam(t, [[w(112) - 0.1, add(fp, [-1.5, 0.5, 11]), add(fp, [0, 0, 0]), 44], [w(117), add(fp, [-1.8, 0.6, 13.5]), add(fp, [0.5, -0.5, 0]), 44]], { ap: 0.1 });
  });
  shot(117, 'Proof. (thumbs up wink)', (t) => {
    handL(t, true);
    act(C.wkR, t, { pos: add(pm(3, -7), [0, 4.2, 0]), yaw: 0.3, keys: [[0, 'thumb']], faces: [[0, { happy: 1, smile: 1, mouthOpen: 0.3, teeth: 1, blush: 0.6, wink: 1 }]] }); nimbusUnder(C.wkR, t, 1.3);
    const [cp, h] = headCam(C.wkR, [0.8, -0.4, 5.8]); cam(t, [[w(117) - 0.1, cp, add(h, [0, -0.6, 0]), 40], [w(118), add(cp, [0, 0, -0.4]), add(h, [0, -0.6, 0]), 40]], { ap: 0.6 });
  });
  shot(118, 'Then I flipped back. "I won."', (t) => {
    budL(t); buddha(t);
    const ld = w(120) + 0.1, k = clamp((t - (ld - 0.5)) / 0.5);
    act(C.wkR, t, { pos: add(bd(-2, 1, 28), [0, 12 * (1 - easeOut(k)), 0]), yaw: PI, pitch: -(1 - k) * PI * 2, keys: [[0, 'cheer'], [ld, { from: 'hips' }, 'back', 0.25]], faces: [[0, 'joy'], [ld, 'smug']], talk: [[w(122), e(123), 1]] }); if (t > ld) nimbusUnder(C.wkR, t);
    FX.sparkBurst(bd(-2, 2, 28), t, ld, 20, 3, 0.6, 2, '#ffe07a'); hit(ld, { z: 0.06, sh: 0.4, ds: 0, ca: 0.4 });
    cam(t, [[w(118) - 0.1, bd(-8, 6, 44), bd(-1, 6, 20), 46], [w(124), bd(-6, 5, 40), bd(-1, 6, 20), 46]], { ap: 0.0 });
  });
  shot(124, '"Give me the throne."', (t) => {
    budL(t); buddha(t);
    act(C.wkR, t, { pos: bd(-2, 1, 28), yaw: PI, keys: [[0, { from: 'present' }]], faces: [[0, 'smug']], talk: [[w(124), e(127), 1]] }); nimbusUnder(C.wkR, t);
    const [cp, h] = headCam(C.wkR, [-1.4, -0.3, -4.6]); cam(t, [[w(124) - 0.1, cp, add(h, [0, -0.3, 0]), 40], [w(128), add(cp, [0, 0, 0.6]), add(h, [0, -0.3, 0]), 40]], { ap: 0.6 });
  });
  shot(128, 'Buddha smiled', (t) => {
    budL(t); buddha(t, [[0, 'sit']], null, [[0, calmF], [w(129), { happy: 1, smile: 1, open: 0.2, browH: 0.2 }]]);
    const [cp, h] = headCam(C.bud, [0.0, 0.1, 8.5]); cam(t, [[w(128) - 0.1, cp, h, 38], [w(130), add(cp, [0, 0, -1.4]), h, 36]], { ap: 0.5 });
  });
  shot(130, 'And lifted his finger', (t) => {
    budL(t);
    buddha(t, [[0, 'sit'], [w(131), { from: 'sit', shR: [-2.4, 0, -0.1], elR: [-0.2, 0, 0], wrR: [0, 0, 0] }, 'io', 0.6]], null, [[0, { happy: 1, smile: 1, open: 0.2, browH: 0.2 }]]);
    const fp = C.bud.headWorld([0, 0, 0]);
    for (let i = 0; i < 8; i++) { const k = S(w(131) + 0.3, w(133), t); FX.sprite(FX.TEX.spark, add(fp, [-4 + Math.cos(t * 3 + i) * 1.5, 3 + Math.sin(t * 4 + i) * 1.5, 2]), 0.7, k, i, '#ffe08a', true, 2); }
    cam(t, [[w(130) - 0.1, bd(3, 8, 40), bd(-2, 15, 0), 42], [w(134), bd(2, 9, 36), bd(-2, 17, 0), 42]], { ap: 0.0 });
  });
  // ===== THE TWIST =====
  shot(134, 'My name. On his finger.', (t) => {
    handL(t); sig(1);
    act(C.wkR, t, { pos: pm(3, -4), yaw: PI + 0.5, keys: [[0, 'idle']], faces: [[0, 'shock']], look: [0, 0.8] });
    const fp = W5.onFinger(1, 10, 0); const k = S(w(134), w(139), t);
    cam(t, [[w(134) - 0.1, add(fp, [0.8, -3, 16]), add(fp, [0, -1, 0]), 46], [w(139), add(fp, [0.5, -0.5, 8.5]), add(fp, [0, 0, 0]), 40, 0, 'in']], { ap: 0.2 });
  });
  shot(139, 'In my handwriting (Wukong shock)', (t) => {
    handL(t);
    act(C.wkR, t, { pos: pm(3, -4), yaw: PI + 0.5, keys: [[0, { from: 'cheeks' }]], faces: [[0, 'terror']], look: [0, 0.6], noSacc: true });
    const [cp, h] = headCam(C.wkR, [0.0, 0.2, -3.6]); cam(t, [[w(139) - 0.1, cp, h, 36], [w(142), add(cp, [0, 0, 0.9]), h, 32, 0, 'lin']], { ap: 0.8, hand: 0.02 });
    kick(t, w(141), 0.4, 0.4);
  });
  shot(142, 'The five pillars were his five fingers (pull back)', (t) => {
    handL(t);
    act(C.wkR, t, { pos: pm(3, -4), yaw: PI + 0.5, keys: [[0, 'headHands']], faces: [[0, 'panic']] });
    cam(t, [[w(142) - 0.1, pc(5, 4, 6), pc(-3, 8, -12), 50], [w(149), pc(-30, 120, 150), pc(0, 14, 0), 44, 0, 'io']], { ap: 0.0 });
    hit(w(147), { z: 0.08, sh: 0.4, ds: 0, ca: 0.6 });
    st.bloom = 0.75;
  });
  shot(149, 'I never left his hand (top-down)', (t) => {
    handL(t);
    act(C.wkR, t, { pos: pm(-4.4, -2), yaw: 0.6, keys: [[0, 'headHands']], faces: [[0, 'sad']] });
    cam(t, [[w(149) - 0.1, pc(-4, 13, 3), pc(-4.4, 0, -2), 50], [w(154), pc(-4, 18, 4), pc(-4.4, 0, -2), 50]], { ap: 0.0 });
  });
  shot(154, 'I tried to run', (t) => {
    handL(t);
    { const k = clamp((t - w(154)) / (w(158) + 0.3 - w(154))); act(C.wkR, t, { pos: add(lerp3(pm(-4.4, -2), pm(4, 26), k), [0, Math.abs(Math.sin(t * 14)) * 0.5, 0]), yaw: Math.atan2(8.4, 28), keys: [[0, { from: 'headHands', hipL: [-0.9 * Math.sin(t * 14), 0, 0], hipR: [0.9 * Math.sin(t * 14), 0, 0], knL: [0.8, 0, 0], knR: [0.8, 0, 0] }]], faces: [[0, 'panic']] }); }
    cam(t, [[w(154) - 0.1, pc(-16, 6, 16), pc(-3, 3, 0), 44], [w(158), pc(-14, 6, 26), pc(2, 3, 18), 44]], { ap: 0.15 });
  });
  const HAND_UP = 150;
  shot(158, 'His palm flipped over (from below)', (t) => {
    mtnL('day'); W5.mtn.visible = false; st.exposure = 1.0;
    const k = S(w(158), w(162), t);
    W5.hand.visible = true; W5.hand.position.set(...mt(0, HAND_UP - 60 * k, 18 + 20 * (1 - k))); W5.hand.rotation.set(0, 0, PI * k);
    act(C.wkR, t, { pos: W5.HEADP, yaw: 0, keys: [[0, 'headHands']], faces: [[0, 'terror']], look: [0, 0.9], noSacc: true });
    const sh = S(w(159), w(162), t); st.vign = 0.4 + 0.5 * sh; st.exposure = 1.0 - 0.35 * sh;
    cam(t, [[w(158) - 0.1, add(W5.HEADP, [2.5, 1.2, 6.5]), add(W5.HEADP, [0, 22, -4]), 62, 0.06], [w(162), add(W5.HEADP, [2.2, 1.0, 6.0]), add(W5.HEADP, [0, 24, -4]), 64, 0.06]], { ap: 0.0 });
  });
  shot(162, 'And became a mountain (SLAM)', (t) => {
    mtnL('day');
    const sl = w(162) + 0.25, k = clamp((t - (sl - 0.3)) / 0.3);
    if (t < sl) { W5.mtn.visible = false; W5.hand.visible = true; W5.hand.position.set(...mt(0, 90 - 75 * easeIn(k), 6)); W5.hand.rotation.set(0, 0, PI); act(C.wkR, t, { pos: W5.HEADP, yaw: 0, keys: [[0, 'headHands']], faces: [[0, 'terror']] }); }
    else { W5.mtn.scale.setScalar(1 + 0.15 * Math.max(0, 1 - (t - sl) / 0.4)); trapped(t, [[0, 'shock']]); }
    FX.poof(mt(0, 6, 4), t, sl, 9, 4, 1.2); FX.poof(mt(-15, 4, 10), t, sl + 0.05, 7, 5, 1.1); FX.poof(mt(15, 4, 10), t, sl + 0.05, 7, 6, 1.1);
    hit(sl, { z: 0.2, sh: 1.4, ds: 0.3, ca: 1.6 }); st.flash = 0.6 * Math.max(0, 1 - Math.abs(t - sl) / 0.12);
    cam(t, [[w(162) - 0.1, mt(30, 26, 92), mt(0, 18, 0), 48], [w(166), mt(32, 28, 98), mt(0, 15, 0), 48]], { ap: 0.0 });
  });
  shot(166, 'Right on top of me (head out, dust)', (t) => {
    mtnL('day'); W5.mtn.scale.setScalar(1);
    trapped(t, [[0, 'shock'], [w(168), { open: 1.2, smile: -0.7, browH: 0.8, browA: -0.9, mouthOpen: 0.3, sweat: 1 }]]);
    for (let i = 0; i < 14; i++) FX.sprite(FX.TEX.spark, mt((hash(i) - 0.5) * 8, 0.5 + ((t * 0.8 + hash(i + 1) * 3) % 3), 13 + hash(i + 2) * 3), 0.6, 0.35, i, '#d8c8a8', false, 1);
    const [cp, h] = headCam(C.wkR, [0.6, 0.4, 5.0]); cam(t, [[w(166) - 0.1, cp, add(h, [0, 0.2, 0]), 40], [w(171), add(cp, [0, 0.1, -0.8]), add(h, [0, 0.2, 0]), 40]], { ap: 0.5 });
  });
  // ===== 500 YEARS =====
  const LAPSE = ['day', 'golden', 'night', 'morning'];
  shot(171, 'Five hundred years (time-lapse)', (t) => {
    const ph = Math.floor((t - w(171)) / 0.16) % 4; mtnL(t < w(174) ? LAPSE[ph] : 'misty'); if (t >= w(174)) st.exposure = 1.0;
    trapped(t, [[0, 'bored'], [w(174), 'sad']]);
    if (LAPSE[ph] === 'night' && t < w(174)) for (let i = 0; i < 40; i++) FX.sprite(FX.TEX.spark, mt((hash(i) - 0.5) * 20, 12 - ((t * 4 + hash(i + 1) * 12) % 12), 6 + hash(i + 2) * 14), 0.25, 0.9, i, '#ffffff', false, 1);
    cam(t, [[w(171) - 0.1, mt(5, 6, 30), mt(0, 2.5, 18), 40], [w(179), mt(4, 4.5, 24), mt(0, 2.2, 18), 40]], { ap: 0.2 });
  });
  shot(179, 'Birds built a nest on my hair', (t) => {
    mtnL('day');
    trapped(t, [[0, 'bored'], [w(182), { open: 0.5, smile: -0.5, browH: -0.2, browA: 0.4 }]], { look: [0, 0.5] });
    nestOn(t, (t - w(181)) / 0.3); birdsOn(t, (t - w(182)) / 0.9);
    const [cp, h] = headCam(C.wkR, [-1.6, 1.2, 5.6]); cam(t, [[w(179) - 0.1, cp, add(h, [0, 0.5, 0]), 40], [w(186), add(cp, [0.2, 0.2, -0.8]), add(h, [0, 0.6, 0]), 40]], { ap: 0.4 });
  });
  // ===== THE MONK =====
  shot(186, 'Then one day, a monk walked up the mountain', (t) => {
    mtnL('morning'); st.tint = '#fff0d8';
    trapped(t, [[0, 'sleep'], [w(193), 'hopeful']], { noBlink: t < w(193) }); nestOn(t, 1); birdsOn(t, 1);
    act(C.monk, t, { faces: [[0, 'neutral']], walk: { path: [[mt(0, 0, 70)[0], mt(0, 0, 70)[2]], [mt(2.5, 0, 21.5)[0], mt(2.5, 0, 21.5)[2]]], t0: w(186) - 0.5, t1: w(195) + 0.6, y: 0 } });
    cam(t, [[w(186) - 0.1, mt(-3.5, 4.0, 9.5), mt(0, 3, 40), 40], [w(195), mt(-3.0, 3.8, 10.5), mt(0, 3.2, 30), 40]], { ap: 0.3, focus: 14 });
  });
  shot(195, 'and looked right at me', (t) => {
    mtnL('morning'); st.tint = '#fff0d8';
    trapped(t, [[0, 'hopeful']]); nestOn(t, 1); birdsOn(t, 1);
    act(C.monk, t, { pos: mt(2.5, 0, 21.5), yaw: -2.45, keys: [[0, 'idle'], [w(196), { from: 'idle', waist: [0.25, 0, 0], neck: [0.3, 0, 0] }, 'io', 0.5]], faces: [[0, { open: 1.15, smile: 0.4, browH: 0.6, browA: -0.2, pupil: 1 }]], look: [0, -0.4], noSacc: true });
    const [cp, h] = headCam(C.monk, [0.3, -1.2, -5.2]); cam(t, [[w(195) - 0.1, cp, h, 40], [w(200), add(cp, [0, 0, 1.2]), h, 36]], { ap: 0.6 });
  });
  shot(200, 'A whole new adventure (end card)', (t) => {
    mtnL('morning'); st.tint = '#fff0d8';
    trapped(t, [[0, 'hopeful'], [w(203), { happy: 0.6, smile: 0.8, open: 1.1, browH: 0.6 }]]); nestOn(t, 1); birdsOn(t, 1);
    act(C.monk, t, { pos: mt(2.5, 0, 21.5), yaw: -2.45, keys: [[0, { from: 'idle', waist: [0.25, 0, 0], neck: [0.3, 0, 0] }]], faces: [[0, { open: 1.0, smile: 0.7, browH: 0.4 }]] });
    cam(t, [[w(200) - 0.1, mt(-5, 3.2, 27), mt(1, 3.6, 19.5), 46], [T.duration, mt(-10, 7, 35), mt(1, 4, 19.5), 48]], { ap: 0.0 });
    st.fade = S(T.duration - 0.25, T.duration, t);
  });
}

export function frameState(f) {
  const t = f / 30; st = { time: t }; hits = []; shake = 0; FX.resetFx(); hideAll();
  WD.egg.visible = false;
  let k = 0; while (k < SH.length - 1 && t >= start(k + 1)) k++;
  WD.updatePetals(t, false);
  SH[k].fn(t);
  WD.sky.position.copy(camera.position); WD.stars.position.copy(camera.position);
  WD.updateSea(t); WD.updateWater(t);
  st.shot = k; st.bloom = st.bloom ?? 0.55; st.grain = st.grain ?? 0.03;
  return st;
}
// ---------- captions ----------
const SOLO = new Set([85, 86, 117, 135]);
const BIG = new Set([87, 148]);
let CH = null;
function chunks() { if (CH) return CH; CH = []; let cur = []; const flush = () => { if (cur.length) CH.push(cur); cur = []; };
  for (let i = 0; i < NW; i++) { if (SOLO.has(i) || BIG.has(i)) { flush(); CH.push([i]); continue; } cur.push(i); const w = T.words[i].w; if (/[.,!?:;]["”]?$|\.\.\.$/.test(w) || cur.length >= 3) flush(); } flush(); return CH; }
const clean = (w) => w.replace(/["“”]/g, '').toUpperCase().replace(/[.,:;?!]+$/, '').replace(/\.\.\.$/, '');
export function captionChunk(t) {
  if (t < wS(4) - 0.05) return null;
  const L2 = chunks(); let c = null;
  for (const ch of L2) { const s = wS(ch[0]) - 0.05; const e2 = Math.max(wE(ch[ch.length - 1]) + 0.12, s + 0.35); if (t >= s && t < e2) c = ch; }
  if (!c) return null; let a = 0; c.forEach((i, j) => { if (t >= wS(i) - 0.03) a = j; });
  return { words: c.map(i => clean(T.words[i].w)), act: a, k: t - wS(c[a]), k0: t - wS(c[0]) + 0.05, big: BIG.has(c[0]) && c.length === 1, color: BIG.has(c[0]) ? '#FF3B3B' : null };
}
// ---------- overlays ----------
function badge(ctx, txt, sub, x, y, s = 1, rot = -0.04, bg = '#FFD23F') { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.font = '64px Lucky'; let w = ctx.measureText(txt).width; if (sub) { ctx.font = '40px "Noto Sans CJK SC"'; w = Math.max(w, ctx.measureText(sub).width); } w += 60; ctx.fillStyle = bg; ctx.beginPath(); ctx.roundRect(0, 0, w, 100 + (sub ? 52 : 0), 18); ctx.fill(); ctx.lineWidth = 8; ctx.strokeStyle = '#0b0710'; ctx.stroke(); ctx.fillStyle = '#0b0710'; ctx.textBaseline = 'middle'; ctx.font = '64px Lucky'; ctx.fillText(txt, 30, 56); if (sub) { ctx.font = '700 40px "Noto Sans CJK SC"'; ctx.fillStyle = '#B0302A'; ctx.fillText(sub, 30, 120); } ctx.restore(); }
function bigText(ctx, W, H, lines, y, size, colors, rot = -0.05, s = 1) { ctx.save(); ctx.translate(W / 2, y); ctx.rotate(rot); ctx.scale(s, s); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round'; lines.forEach((l, i) => { const sz = size[i]; ctx.font = `${sz}px Lucky`; const yy = i ? size.slice(0, i).reduce((a, b) => a + b * 1.0, 0) : 0; ctx.lineWidth = sz * 0.17; ctx.strokeStyle = '#0b0710'; ctx.strokeText(l, 0, yy); ctx.fillStyle = colors[i]; ctx.fillText(l, 0, yy); }); ctx.restore(); }
export function overlayFx(t) {
  const out = [];
  const B = 'MONKEY KING · PART 5 · FINALE';
  if (t < wS(4)) { const pop = 1 + 0.04 * Math.sin(t * 12); out.push((ctx, W, H) => bigText(ctx, W, H, ['I LOST A BET', '500 YEARS STUCK'], H * 0.17, [170, 100], ['#FFE53E', '#FFFFFF'], -0.05, pop)); out.push((ctx, W, H) => badge(ctx, B, null, 40, H * 0.06, 0.6, -0.03)); }
  else out.push((ctx, W, H) => badge(ctx, B, null, 40, 120, 0.6, -0.03));
  const slide = (i0, i1, a, b, col) => { if (t >= wS(i0) && t < wS(i1)) { const k = t - wS(i0); out.push((ctx, W, H) => badge(ctx, a, b, -900 + 960 * easeOut(clamp(k / 0.25)), H * 0.19, 0.95, -0.04, col)); } };
  slide(36, 43, 'THE BUDDHA', '如来佛祖 · NEVER LOSES A BET', '#FFE08A');
  if (t >= wS(4) + 0.3 && t < wS(14)) { const n = Math.floor(500 * easeOut(clamp((t - wS(8)) / 1.2))); if (t > wS(8)) out.push((ctx, W, H) => bigText(ctx, W, H, [n + ' YEARS'], H * 0.22, [150], ['#FFE53E'], 0.04)); }
  if (t >= wS(66) && t < wS(76)) { const n = Math.floor(108000 * easeOut(clamp((t - wS(67)) / 1.2))); out.push((ctx, W, H) => bigText(ctx, W, H, [n.toLocaleString('en-US'), 'MILES · 1 FLIP'], H * 0.2, [140, 70], ['#FFE53E', '#FFFFFF'], 0.05)); }
  if (t >= wS(52) && t < wS(60)) out.push((ctx, W, H) => bigText(ctx, W, H, ['JUMP OUT', 'OF MY HAND'], H * 0.2, [120, 90], ['#FFFFFF', '#FFE53E'], -0.04));
  if (t >= wS(171) && t < wS(179)) { const n = Math.max(1, Math.floor(500 * clamp((t - wS(171)) / (wS(174) - wS(171))))); out.push((ctx, W, H) => bigText(ctx, W, H, ['YEAR ' + n], H * 0.2, [160], [n >= 500 ? '#FF5A3A' : '#FFE53E'], 0.04)); }
  if (t >= wS(200)) { const k = t - wS(200); out.push((ctx, W, H) => { const s = Math.max(0.01, back(clamp(k / 0.35))); bigText(ctx, W, H, ['THE END?', 'NEW ADVENTURE SOON'], H * 0.27, [190, 84], ['#FFD23F', '#FFFFFF'], -0.06, s); }); }
  return out;
}
