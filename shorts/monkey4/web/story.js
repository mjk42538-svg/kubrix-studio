// THE MONKEY KING — Part 4: War With Heaven (furnace, Erlang, golden eyes, the bet)
import { THREE, scene, camera, PI, clamp, lerp, ss, S, easeOut, easeIn, back, spring, noise, hash, lerp3, part, P, plastic, glow, group, mesh, canvasTex } from './core.js';
import * as WD from "./mworld.js";
import * as W2 from "./mworld2.js";
import * as W3 from "./mworld3.js";
import * as W4 from "./mworld4.js";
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
  buildShots();
  window.shotList = () => SH.map((s, i) => [i, s.name, s.i0, +start(i).toFixed(2)]);
}
function start(i) { return i === 0 ? 0 : wS(SH[i].i0) - 0.07; }
function shot(i0, name, fn) { SH.push({ i0, name, fn }); }
const PROPS = () => [C.spear, C.staff, C.needle, C.hal, C.peach, ...C.sw, WD.nimbus, W3.flag, W3.gourd];
function hideAll() {
  for (const r of C.all) r.hide(); for (const o of PROPS()) { o.visible = false; if (o.parent !== scene) scene.attach(o); o.scale.setScalar(1); o.rotation.set(0, 0, 0); }
  W3.hideSets(); W4.hideSets4(); C.budClouds.visible = false; W3.desk.visible = false;
  FUR.children[1].position.copy(LID0); FUR.children[1].rotation.set(0, 0, 0); FUR.children[2].position.copy(KNOB0);
  for (const b of beams) b.visible = false; C.wkR.faceOpt.eyeCol = null; eye3.userData.pup.material.emissiveIntensity = 2;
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
  const HOME = su(0, 9);
  // ---------- lights ----------
  const labL = (t, boost = 0) => { L('lair', W3.LAB, [[lb(-4, 3, -3), '#ff8a3a', 90 + 20 * Math.sin(t * 13) + boost * 200, 25 + boost * 10], [lb(4, 9, 3), '#ffd8a8', 70, 30], [lb(5, 5, -1), '#ffe0a0', 40, 12]]); W3.lab.visible = true; st.exposure = 1.15; W3.fireMat.emissiveIntensity = 2.6 + 0.6 * Math.sin(t * 17) + boost * 4; };
  const furnL = (t) => { L('under', W4.FURN, [[fi(0, 4, 0), '#ff6a1a', 120 + 30 * Math.sin(t * 11), 30], [add(W4.CORNER, [0, 3, 0]), '#7ac8ff', 50, 10]]); W4.furnIn.visible = true; st.exposure = 1.1; st.tint = '#ffd0b0'; };
  const goldSky = () => { L('golden', su(0, 0), [[su(0, 9, 8), '#ffd9a8', 60, 30]]); st.tint = '#ffe2b8'; st.bloom = 0.75; W3.armyRing.visible = true; W3.ringClouds.visible = true; };
  const heavL = (c = H) => L('heaven', c);
  const seaL = () => { L('day', SEA); };
  const temL = () => { L('day', WD.TEM); W4.tface.visible = true; };
  const jadeSit = (t, keys = [], faces = [[0, 'neutral']], talk = null) => act(C.jade, t, { pos: [H[0], H[1] + 1.0, H[2] - 10.6], yaw: 0, keys: [[0, { from: 'sit', ikR: { t: [-0.4, 4.6, 1.7], k: 1, pole: [1, -0.7, 0] } }], ...keys], faces, talk });
  const erlang = (t, o = {}) => { act(C.erl, t, { pos: o.pos, yaw: o.yaw ?? 0, keys: o.keys || [[0, 'hips']], faces: o.faces || [[0, 'smug']], talk: o.talk, extra: o.extra, look: o.look }); if (!o.noHal) hold(C.hal, C.erl, 'L', [0, 0, 0], [0, 0, 0]); };
  const dogAt = (t, pos, yaw, growl = 1) => { W4.dog.visible = true; W4.dog.position.set(...pos); W4.dog.rotation.set(0, yaw, 0); W4.dog.scale.setScalar(1.1); W4.dogAnim(t, growl); };
  const laoAt = (t, o = {}) => act(C.lao, t, { pos: o.pos || lb(1.5, 0, 4), yaw: o.yaw ?? -0.6, keys: o.keys || [[0, 'idle']], faces: o.faces || [[0, 'neutral']], talk: o.talk, extra: o.extra });
  const tied = { from: 'idle', shL: [0.05, 0, 0.12], shR: [0.05, 0, -0.12], elL: [0, 0, 0], elR: [0, 0, 0] };
  const ropeOn = (r) => { free(W4.ropes, r.root.position.toArray(), [0, 0, 0], r.sc); };

  // ===== HOOK: burst out of the furnace with golden eyes =====
  shot(0, 'HOOK furnace explodes, gold eyes', (t) => {
    labL(t, 1);
    const lp = lb(-4, 0, -0.5);
    act(C.wkR, t, { pos: lp, yaw: 0.1, keys: [[0, { from: 'cheer', shL: [-0.3, 0, 1.6], shR: [-0.3, 0, -1.6] }]], faces: [[0, 'shout']], extra: (tt, p) => ({ ...p, hy: (p.hy || 0) + 0.1 * Math.sin(tt * 9) }) });
    goldEyes(C.wkR, t, null, 1.1);
    FUR.children[1].position.set(LID0.x + 1.5, LID0.y + 9 + Math.sin(t * 2) * 0.3, LID0.z); FUR.children[1].rotation.set(0.6 + t * 0.4, 0, 0.4); FUR.children[2].position.set(KNOB0.x - 2, KNOB0.y + 12, KNOB0.z);
    fireAround(lb(-4, 0, -2), t, 46, 4, 7);
    hold(C.staff, C.wkR, 'R', [0, 0, 0], [PI / 2, t * 10, 0], 0.9);
    cam(t, [[0, lb(1.5, 3.0, 9.5), lb(-4, 4.8, -1), 52, 0.04], [w(6), lb(1.1, 3.2, 8.4), lb(-4, 5.0, -1), 50, 0.04, 'out']], { ap: 0.15 });
    st.bloom = 0.95;
  });
  shot(6, 'On purpose (Laozi shoves tied Wukong in)', (t) => {
    labL(t);
    const k = S(w(6), w(8), t);
    act(C.wkR, t, { pos: lb(-4 + 0.2, 0, -1.6 - k * 1.2), yaw: PI, keys: [[0, tied]], faces: [[0, { open: 0.5, smirk: 1, smile: 0.4, browH: 0.4, browTilt: 1 }]], sq: 0 }); ropeOn(C.wkR);
    laoAt(t, { pos: lb(-3.6, 0, 1.4), yaw: PI, keys: [[0, { from: 'present', shL: [-1.5, 0, 0.2], shR: [-1.5, 0, -0.2] }]], faces: [[0, 'angry']] });
    const [cp, h] = headCam(C.wkR, [6.5, 0.6, 2.0]); cam(t, [[w(6) - 0.1, cp, add(h, [-0.3, -1.0, 1.2]), 46], [w(8), add(cp, [-0.6, 0, 0]), add(h, [-0.3, -1.0, 1.2]), 46]], { ap: 0.3 });
  });
  shot(8, 'And I came out with laser eyes', (t) => {
    labL(t, 0.5);
    act(C.wkR, t, { pos: lb(-2, 0, 3), yaw: 0.25, keys: [[0, 'hips']], faces: [[0, 'smug'], [w(13), { open: 1.0, smile: 0.3, browH: -0.4, browA: 0.6 }]] });
    goldEyes(C.wkR, t, t > w(13) ? lb(14, 3, 16) : null, 0.4);
    if (t > w(13)) { FX.sparkBurst(lb(14, 3, 16), t, w(13), 20, 3, 0.6, 3, '#ffd040'); hit(w(13), { z: 0.12, sh: 0.6, ds: 0, ca: 1.0 }); }
    const [cp, h] = headCam(C.wkR, [1.0, -0.1, 4.6]); cam(t, [[w(8) - 0.1, cp, h, 38], [w(15), add(cp, [0, 0, -1.2]), h, 36]], { ap: 0.7 });
  });
  // ===== RECAP =====
  shot(15, 'Last time: 100,000 soldiers (aerial)', (t) => {
    goldSky(); free(W3.flag, su(-5, 3), [0, 0.5, 0], 1); W3.waveFlag(t);
    act(C.wkR, t, { pos: HOME, yaw: 0, keys: [[0, 'headHands']], faces: [[0, 'panic']] });
    cam(t, [[w(15) - 0.1, [30, 120, 170], su(0, 0, 0), 46], [w(24), [20, 90, 125], su(0, 0, 0), 46, 0, 'out']], { ap: 0.0 });
    st.bloom = 0.8;
  });
  const clonePos = (i) => su(-6 + i * 3, 11 + (i % 2) * 2.5);
  shot(24, 'I sent a thousand hair clones', (t) => {
    goldSky(); free(W3.flag, su(-5, 3), [0, 0.5, 0], 1); W3.waveFlag(t);
    const bl = w(27);
    act(C.wkR, t, { pos: HOME, yaw: 0, keys: [[0, { from: 'idle', ikR: { t: [0.5, 7.2, 0.3], k: 1, pole: [1, 0.5, 0] } }], [w(26), { from: 'idle', ikR: { t: [0.2, 6.0, 1.2], k: 1, pole: [1, 0.5, 0] } }, 'io', 0.2]], faces: [[0, 'smug'], [bl, 'whisper']] });
    C.cl.forEach((c, i) => { const t0 = bl + 0.1 + i * 0.1; if (t < t0) return; const k = Math.max(0.01, back(clamp((t - t0) / 0.3))); act(c, t, { pos: clonePos(i), yaw: 0, s: k, keys: [[0, 'cheer']], faces: [[0, 'joy']], extra: bob(0.3, 10) }); FX.poof(add(clonePos(i), [0, 2, 0]), t, t0, 0.8, i, 0.5); });
    for (let i = 0; i < 16; i++) { const k = clamp((t - bl) / 0.6); if (k <= 0 || k >= 1) break; FX.sprite(FX.TEX.spark, add(HOME, [(hash(i) - 0.5) * 8 * k, 6 + hash(i + 1) * 2, 2 + 6 * k]), 0.3, 1 - k, i, '#ffe07a', true, 2); }
    cam(t, [[w(24) - 0.1, su(3, 26, 7.5), su(0, 11, 5), 54], [w(30), su(2, 24, 7.0), su(0, 11, 5), 54]], { ap: 0.1 });
  });
  shot(30, 'We won (soldiers fly)', (t) => {
    heavL(W3.MAR); W3.march.visible = true; W3.march.userData.squad.position.z = -16;
    [C.wkR, ...C.cl].forEach((c, i) => { act(c, t, { pos: mr(-6 + i * 2.4, 0, 7 + (i % 2) * 1.5), yaw: PI, keys: [[0, 'cheer']], faces: [[0, 'joy']], extra: bob(0.4, 11) }); });
    C.sold.forEach((s, i) => { const t0 = w(30) + i * 0.12; const k = Math.max(0, t - t0); const x = (i - 1.5) * 3.5; act(s, t, { pos: mr(x * (1 + k), 0.5 + 12 * k - 4 * k * k, 0 - 9 * k), yaw: 0, pitch: Math.min(PI, k * 6), keys: [[0, 'recoil']], faces: [[0, 'panic']], extra: (tt, p) => ({ ...p, shL: [-2.6, 0, 0.8], shR: [-2.6, 0, -0.8] }) }); FX.sparkBurst(mr(x, 3, 0), t, t0, 12, 1.5, 0.5, i, '#ffffff'); });
    hit(w(30) + 0.05, { z: 0.12, sh: 0.6, ds: 0, ca: 0.8 });
    cam(t, [[w(30) - 0.1, mr(10, 5, 20), mr(0, 4.5, 3), 56], [w(32), mr(11, 6, 21), mr(0, 6, 1), 58]], { ap: 0.0 });
  });
  shot(32, 'Heaven lost. Again. (facepalm)', (t) => {
    heavL(); WD.updatePetals(t, true, 'spark');
    jadeSit(t, [[0, { from: 'sit', ikR: { t: [-0.05, 5.6, 0.95], k: 1, pole: [1, -0.6, 0] }, neck: [0.25, 0, 0] }]], [[0, 'sad']]);
    cam(t, [[w(32) - 0.1, hv(2.2, 6.4, -0.5), hv(0, 4.8, -10.4), 42], [w(35), hv(1.8, 6.2, -1.8), hv(0, 4.8, -10.4), 42]], { ap: 0.4 });
  });
  shot(35, 'So the Emperor called the one guy nobody beats', (t) => {
    heavL(); WD.updatePetals(t, true, 'spark');
    jadeSit(t, [[0, { from: 'sit', ikR: { t: [0, 0, 0], k: 0 }, shR: [-1.5, 0, -0.1], elR: [-0.1, 0, 0], waist: [0.2, 0, 0] }]], [[0, 'shout']], [[w(35), e(43), 0.8]]);
    const [cp, h] = headCam(C.jade, [-1.6, -0.6, 8.0]); cam(t, [[w(35) - 0.1, cp, add(h, [0, -0.8, 0]), 40], [w(44), add(cp, [0, 0, -1.0]), add(h, [0, -0.8, 0]), 40]], { ap: 0.6 });
  });
  // ===== ERLANG =====
  const EP = hv(0, 0.4, 0.5);
  shot(44, 'ERLANG SHEN (low angle hero)', (t) => {
    heavL(); WD.updatePetals(t, true, 'spark');
    const land = w(44) - 0.05;
    const k = clamp((t - land + 0.3) / 0.3);
    erlang(t, { pos: add(EP, [0, 6 * (1 - easeOut(k)), 0]), yaw: 0, keys: [[0, 'hips']], faces: [[0, 'smug']] });
    dogAt(t, add(EP, [3.4, 0, 1.2]), 0, 0.6);
    FX.sparkBurst(add(EP, [0, 0.3, 0]), t, land, 26, 3.5, 0.7, 2, '#cfe8ff'); hit(land, { z: 0.14, sh: 0.8, ds: 0, ca: 1.0 });
    cam(t, [[w(44) - 0.1, hv(-5.5, 6.8, 6.5), hv(0.6, 4.6, 0.5), 46, -0.03], [w(46), hv(-5.0, 6.6, 6.0), hv(0.6, 4.8, 0.5), 46, -0.03]], { ap: 0.05 });
    st.bloom = 0.75;
  });
  shot(46, 'The god with three eyes', (t) => {
    heavL(); WD.updatePetals(t, true, 'spark');
    erlang(t, { pos: EP, yaw: 0, keys: [[0, 'hips']], faces: [[0, { open: 0.7, smile: 0.1, browH: -0.5, browA: 0.5 }]] });
    const op = S(w(49), w(49) + 0.3, t); eye3.userData.pup.material.emissiveIntensity = 2 + 10 * op;
    FX.sprite(FX.TEX.spark, C.erl.headWorld([0, 0.36, 0.7]), 0.3 + 1.2 * op, op, t * 2, '#ff6a4a', true, 3);
    const [cp, h] = headCam(C.erl, [0.4, 0.3, 3.6]); cam(t, [[w(46) - 0.1, cp, add(h, [0, 0.2, 0]), 40], [w(51), add(cp, [0, 0, -1.4]), add(h, [0, 0.3, 0]), 36]], { ap: 0.8 });
  });
  shot(51, 'And a very angry dog', (t) => {
    heavL();
    dogAt(t, add(EP, [3.4, 0, 1.2]), -0.4, 1);
    erlang(t, { pos: EP, yaw: 0, keys: [[0, 'hips']] });
    const d = add(EP, [3.0, 2.4, 2.2]); cam(t, [[w(51) - 0.1, add(d, [1.5, 1.4, 5.0]), d, 44], [w(56), add(d, [1.2, 1.2, 4.2]), d, 42]], { ap: 0.5 });
    kick(t, w(54), 0.3, 0.4);
  });
  // ===== SHAPESHIFT CHASE =====
  shot(56, 'He turned into a hawk (dive)', (t) => {
    L('day', su(0, 0));
    const k = clamp((t - w(56) + 0.1) / (w(61) - w(56)));
    W4.hawk.visible = true; W4.hawk.position.set(...lerp3(su(-30, -20, 30), su(-4, 0, 14), easeIn(k))); W4.hawk.rotation.set(0.5, 0.9, 0); W4.hawk.scale.setScalar(1.6); W4.flap(t, 12);
    FX.poof(su(-30, -20, 30), t, w(56) - 0.05, 1.2, 3, 0.5);
    cam(t, [[w(56) - 0.1, su(6, 14, 12), su(-14, -6, 22), 54], [w(61), su(5, 13, 12), su(-6, 0, 15), 54]], { ap: 0.0, hand: 0.12 });
  });
  shot(61, 'I turned into a fish (splash)', (t) => {
    seaL();
    const t0 = w(61) + 0.05, k = clamp((t - t0) / 0.9);
    W4.fishW.visible = true; W4.fishW.position.set(...se(-6 + 10 * k, 1 + 6 * Math.sin(PI * k) - 2.2 * k, 0)); W4.fishW.rotation.set(-0.9 + 1.8 * k, PI / 2, 0); W4.fishW.scale.setScalar(1.1); W4.fishW.userData.tail.rotation.y = Math.sin(t * 20) * 0.5;
    FX.poof(se(-6, 1, 0), t, t0 - 0.05, 0.8, 4, 0.4); FX.sparkBurst(se(4, 0, 0), t, t0 + 0.85, 30, 3, 0.7, 5, '#dff6ff'); FX.sparkBurst(se(-6, 0, 0), t, t0, 16, 2, 0.6, 6, '#dff6ff');
    cam(t, [[w(61) - 0.1, se(-1, 3.0, 15), se(-1, 2.5, 0), 48], [w(66), se(0, 2.8, 14), se(0, 2, 0), 48]], { ap: 0.0 });
  });
  shot(66, 'He turned into a bigger fish (mouth open)', (t) => {
    seaL();
    const t0 = w(70) - 0.2, k = clamp((t - t0) / 1.4);
    W4.fishW.visible = true; W4.fishW.position.set(...se(3, 0.6 + 0.3 * Math.sin(t * 6), 4)); W4.fishW.rotation.set(0, PI * 0.95, 0); W4.fishW.userData.tail.rotation.y = Math.sin(t * 26) * 0.6;
    W4.fishE.visible = true; W4.fishE.position.set(...se(-2 + 3 * k, -6 + 11 * Math.sin(PI * clamp(k * 0.8)), -4 + 6 * k)); W4.fishE.rotation.set(-0.7 + 0.6 * k, 0.2, 0); W4.fishE.userData.mouth.scale.set(1, 0.2 + 2.6 * S(0.2, 0.5, k), 0.6); W4.fishE.userData.tail.rotation.y = Math.sin(t * 10) * 0.4;
    FX.sparkBurst(se(-1, 0, -2), t, t0 + 0.25, 40, 5, 0.9, 8, '#dff6ff'); kick(t, t0 + 0.3, 0.5, 0.5);
    cam(t, [[w(66) - 0.1, se(4, 2.2, 14), se(1, 2, 0), 48], [w(72), se(5, 2.0, 13), se(0, 4, -2), 50]], { ap: 0.0 });
  });
  shot(72, 'I turned into a temple', (t) => {
    temL(); W4.blinkTemple(t); W4.wagTail(t);
    FX.poof(tm(0, 6, -14), t, w(72) - 0.02, 3.5, 7, 0.6); hit(w(72), { z: 0.08, sh: 0.4, ds: 0, ca: 0.6 });
    for (let i = 0; i < 8; i++) { const a = t * 2 + i; FX.sprite(FX.TEX.spark, tm(Math.cos(a) * 12, 14 + Math.sin(a * 1.3) * 2, -14), 0.8, 1, a, '#ffe07a', true, 2); }
    cam(t, [[w(72) - 0.1, tm(0, 7, 24), tm(0, 8, -14), 52], [w(77), tm(0, 7.5, 21), tm(0, 8.5, -14), 52]], { ap: 0.0 });
  });
  shot(77, 'But my tail stuck out as the flagpole (reveal)', (t) => {
    temL(); W4.blinkTemple(t); W4.wagTail(t, 1);
    cam(t, [[w(77) - 0.1, tm(18, 16, 20), tm(4, 12, -20), 54], [w(85), tm(26, 20, 0), tm(6, 16, -23), 56, 0, 'io']], { ap: 0.0 });
  });
  shot(85, 'Erlang laughed: nobody builds a flagpole behind a temple', (t) => {
    temL(); W4.blinkTemple(t); W4.wagTail(t, 1);
    erlang(t, { pos: tm(-3, 0, 4), yaw: PI * 0.92, keys: [[0, 'point']], faces: [[0, laughF]], talk: [[w(87), e(93), 1]], extra: laugh });
    dogAt(t, tm(-0.5, 0, 3.5), PI, 0.7);
    const [cp, h] = headCam(C.erl, [-4.6, 0.4, -5.0]); cam(t, [[w(85) - 0.1, cp, add(h, [0.8, -0.9, 0]), 48], [w(94), add(cp, [0.4, 0, 0.5]), add(h, [0.8, -0.9, 0]), 48]], { ap: 0.25 });
  });
  shot(94, 'Then his dog bit me', (t) => {
    temL(); W4.tface.visible = false;
    const bt = w(97);
    act(C.wkR, t, { pos: tm(2, 0, 2), yaw: -1.4, keys: [[0, 'idle'], [bt, { from: 'recoil', hipL: [-0.8, 0, 0], knL: [1.2, 0, 0] }, 'snap', 0.1]], faces: [[0, 'smug'], [bt, 'shock']] });
    const lunge = S(bt - 0.3, bt, t); dogAt(t, tm(2 - 3.2 + 1.0 * lunge, 0, 1.6), PI / 2, 1);
    FX.sparkBurst(tm(1.1, 1.6, 2), t, bt, 14, 1.4, 0.5, 2, '#ffffff'); hit(bt, { z: 0.14, sh: 0.8, ds: 0.2, ca: 1.2 });
    cam(t, [[w(94) - 0.1, tm(0.5, 2.5, 10), tm(1.2, 2.2, 1.8), 44], [w(99), tm(0.6, 2.4, 9), tm(1.2, 2.4, 1.8), 44]], { ap: 0.3 });
  });
  shot(99, 'Right on the leg. Ow. (hop)', (t) => {
    temL(); W4.tface.visible = false;
    act(C.wkR, t, { pos: add(tm(2, 0, 2), [0, Math.abs(Math.sin(t * 9)) * 1.2, 0]), yaw: -0.3, keys: [[0, { from: 'shout', hipL: [-1.3, 0, 0], knL: [1.6, 0, 0], ikL: null }]], faces: [[0, 'shout']], talk: [[w(103), e(103) + 0.3, 1]] });
    dogAt(t, tm(-1.5, 0, 0.5), 0.9, 0.8);
    FX.sprite(FX.TEX.spark, tm(1.8, 1.3, 2.4), 0.9, 0.6 + 0.4 * Math.sin(t * 30), t, '#ff5a5a', true, 2);
    const [cp, h] = headCam(C.wkR, [1.2, -1.0, 7.5]); cam(t, [[w(99) - 0.1, cp, add(h, [0, -1.4, 0]), 44], [w(104), add(cp, [0, 0, -0.6]), add(h, [0, -1.4, 0]), 44]], { ap: 0.3, hand: 0.1 });
  });
  // ===== EXECUTION FAILS =====
  const XP = mr(0, 0, 4);
  const tiedWk = (t, faces) => { act(C.wkR, t, { pos: XP, yaw: 0, keys: [[0, tied]], faces }); ropeOn(C.wkR); };
  shot(104, 'They tied me up and tried everything', (t) => {
    heavL(W3.MAR); W3.march.visible = true; W3.march.userData.squad.position.z = -6;
    tiedWk(t, [[0, 'bored']]);
    C.sold.forEach((s, i) => act(s, t, { pos: mr((i < 2 ? -1 : 1) * (5 + (i % 2) * 2.5), 0, 4 + (i % 2) * 2), yaw: i < 2 ? 1.3 : -1.3, keys: [[0, 'idle']], faces: [[0, 'angry']] }));
    hold(C.spear, C.sold[1], 'L');
    cam(t, [[w(104) - 0.1, mr(6, 5, 18), mr(0, 3.5, 4), 50], [w(111), mr(5, 4.6, 15.5), mr(0, 3.5, 4), 48]], { ap: 0.15 });
  });
  shot(111, 'Swords (bounce off)', (t) => {
    heavL(W3.MAR); W3.march.visible = true;
    tiedWk(t, [[0, 'bored']]);
    C.sw.forEach((s, i) => { const t0 = w(111) + i * 0.12; const k = t - t0; const hp = C.wkR.headWorld([0, 0.8, 0]); if (k < 0) free(s, add(hp, [(i - 1) * 1.5, 6, 0]), [PI, 0, 0], 1); else if (k < 0.15) free(s, add(hp, [(i - 1) * 1.5 * (1 - k / 0.15), 6 * (1 - k / 0.15), 0]), [PI, 0, 0], 1); else { const b = k - 0.15; free(s, add(hp, [(i - 1) * 3 * b + (i - 1) * 0.3, 4 * b - 8 * b * b, 2 * b]), [PI + b * 14, 0, b * 6], 1); } FX.sparkBurst(hp, t, t0 + 0.15, 12, 1.4, 0.4, i, '#ffffff'); });
    const [cp, h] = headCam(C.wkR, [1.4, 0.6, 7]); cam(t, [[w(111) - 0.1, cp, add(h, [0, 0.4, 0]), 44], [w(112), add(cp, [0, 0, -0.5]), add(h, [0, 0.4, 0]), 44]], { ap: 0.3 });
  });
  shot(112, 'Lightning', (t) => {
    L('storm', W3.MAR); W3.march.visible = true;
    tiedWk(t, [[0, 'bored']]);
    const t0 = w(112) + 0.05; if (t > t0 && t < t0 + 0.45) { free(W4.bolt, C.wkR.headWorld([0, 0.6, 0]), [0, 0, PI], 1); st.flash = 0.5 * (1 - (t - t0) / 0.45); }
    FX.sparkBurst(C.wkR.headWorld([0, 0.6, 0]), t, t0, 20, 2, 0.5, 4, '#bfe8ff'); hit(t0, { z: 0.1, sh: 0.7, ds: 0.4, ca: 1.2 });
    cam(t, [[w(112) - 0.1, mr(4, 3, 12), mr(0, 6, 4), 50], [w(113), mr(3.6, 3, 11), mr(0, 6, 4), 50]], { ap: 0.1 });
  });
  shot(113, 'Fire', (t) => {
    heavL(W3.MAR); W3.march.visible = true; st.tint = '#ffc8a0';
    tiedWk(t, [[0, 'bored']]);
    fireAround(XP, t, 40, 2.6, 6);
    cam(t, [[w(113) - 0.1, mr(-4, 3.5, 12), mr(0, 3.5, 4), 48], [w(114), mr(-3.6, 3.5, 11), mr(0, 3.5, 4), 48]], { ap: 0.15 });
  });
  shot(114, 'Nothing even scratched me', (t) => {
    heavL(W3.MAR); W3.march.visible = true;
    tiedWk(t, [[0, { open: 0.5, smirk: 1, smile: 0.5, browH: 0.4, browTilt: 1 }]]);
    for (let i = 0; i < 5; i++) FX.sprite(FX.TEX.spark, C.wkR.headWorld([Math.cos(t * 3 + i) * 1.2, 0.2 + Math.sin(t * 4 + i) * 0.4, Math.sin(t * 3 + i) * 1.2]), 0.35, 0.9, i, '#ffe07a', true, 2);
    const [cp, h] = headCam(C.wkR, [-1.2, 0.0, 4.8]); cam(t, [[w(114) - 0.1, cp, h, 38], [w(118), add(cp, [0, 0, -0.7]), h, 38]], { ap: 0.7 });
  });
  shot(118, 'Thanks, peaches (wink)', (t) => {
    heavL(W3.MAR); W3.march.visible = true;
    act(C.wkR, t, { pos: XP, yaw: 0, keys: [[0, 'thumb']], faces: [[0, { happy: 1, smile: 1, mouthOpen: 0.3, teeth: 1, blush: 0.8, wink: 1 }]] });
    hold(C.peach, C.wkR, 'L', [0, 0.15, 0.3], [0, t, 0], 0.9);
    const [cp, h] = headCam(C.wkR, [0.8, -0.4, 6.0]); cam(t, [[w(118) - 0.1, cp, add(h, [0, -0.6, 0]), 40], [w(120), add(cp, [0, 0, -0.5]), add(h, [0, -0.6, 0]), 40]], { ap: 0.6 });
  });
  // ===== LAOZI & THE FURNACE =====
  shot(120, 'Laozi: put him in my furnace', (t) => {
    labL(t);
    laoAt(t, { pos: lb(1.5, 0, 3), yaw: -0.9, keys: [[0, 'idle'], [w(123), { from: 'point' }, 'out', 0.3]], faces: [[0, 'neutral'], [w(123), 'creepy']], talk: [[w(123), e(127), 0.8]] });
    const [cp, h] = headCam(C.lao, [-3.4, -0.4, 5.6]); cam(t, [[w(120) - 0.1, cp, add(h, [-0.6, -0.8, -1.0]), 44], [w(128), add(cp, [0.4, 0, -0.6]), add(h, [-0.6, -0.8, -1.0]), 44]], { ap: 0.3 });
  });
  shot(128, 'Forty-nine days (door slams)', (t) => {
    labL(t, 0.3);
    const sl = w(129);
    FX.sparkBurst(lb(-4, 3, -3.2), t, sl, 30, 2.5, 0.7, 6, '#ffb040'); hit(sl, { z: 0.1, sh: 0.7, ds: 0, ca: 0.8 });
    cam(t, [[w(128) - 0.1, lb(-1.5, 3.4, 5.5), lb(-4, 3.6, -3), 44], [w(130), lb(-2.2, 3.2, 3.8), lb(-4, 3.4, -3), 44]], { ap: 0.3 });
  });
  shot(130, 'Forty-nine days of fire (inside)', (t) => {
    furnL(t);
    fireAround(fi(0, 0, 0), t, 60, 6.5, 10); fireAround(fi(0, 0, 0), t + 3, 30, 4.5, 8, '#ffb040');
    act(C.wkR, t, { pos: W4.CORNER, yaw: -0.8, keys: [[0, 'crouch']], faces: [[0, 'worried']] }); wind(add(W4.CORNER, [0, 0.3, 0]), t);
    cam(t, [[w(130) - 0.1, fi(5, 9, 5), fi(-2, 1, -2), 60], [w(134), fi(4, 7, 4), fi(-3, 1, -3), 58]], { ap: 0.0 });
    st.bloom = 0.9;
  });
  shot(134, 'I hid in the windy corner and waited', (t) => {
    furnL(t);
    fireAround(fi(0, 0, 0), t, 50, 6.5, 10);
    act(C.wkR, t, { pos: W4.CORNER, yaw: -0.8, keys: [[0, 'crouch']], faces: [[0, 'bored'], [w(139), 'sleep']], noBlink: t > w(139) });
    wind(add(W4.CORNER, [0, 0.3, 0]), t, 20);
    const [cp, h] = headCam(C.wkR, [2.4, 0.6, 5.0]); cam(t, [[w(134) - 0.1, cp, add(h, [0, -0.6, 0]), 42], [w(142), add(cp, [0, 0, -1.0]), add(h, [0, -0.6, 0]), 42]], { ap: 0.5 });
  });
  shot(142, 'Day forty-nine (eyes open)', (t) => {
    furnL(t);
    fireAround(fi(0, 0, 0), t, 50, 6.5, 10);
    act(C.wkR, t, { pos: W4.CORNER, yaw: -0.8, keys: [[0, 'crouch']], faces: [[0, 'sleep'], [w(143), { open: 1.0, smile: 0, browH: -0.4, browA: 0.6 }]], noBlink: true });
    if (t > w(143)) goldEyes(C.wkR, t, null, 0.3);
    const [cp, h] = headCam(C.wkR, [0.6, 0.1, 3.4]); cam(t, [[w(142) - 0.1, cp, h, 34], [w(144), add(cp, [0, 0, -0.6]), h, 34]], { ap: 0.8 });
  });
  shot(144, 'BOOM. I kicked the furnace open', (t) => {
    labL(t, 1);
    const bm = w(144) + 0.02, k = Math.max(0, t - bm);
    if (k > 0) { FUR.children[1].position.set(LID0.x + 2 * k, LID0.y + 18 * k - 6 * k * k, LID0.z + 1.5 * k); FUR.children[1].rotation.set(k * 5, 0, k * 3); FUR.children[2].position.set(KNOB0.x - 3 * k, KNOB0.y + 22 * k - 6 * k * k, KNOB0.z); }
    const fly = clamp(k / 0.5);
    act(C.wkR, t, { pos: lb(-4 + 0.5 * fly, 7.5 * Math.sin(PI * clamp(fly * 0.6)) + (k > 0 ? 0 : -20), -6 + 6.5 * fly), yaw: 0.2, keys: [[0, { from: 'recoil', hipR: [-1.6, 0, 0], knR: [0.1, 0, 0], shL: [-0.4, 0, 1.4], shR: [-0.4, 0, -1.4] }]], faces: [[0, 'shout']] });
    if (k > 0) goldEyes(C.wkR, t, null, 0.9);
    FX.poof(lb(-4, 7, -6), t, bm, 3, 2, 0.8); FX.sparkBurst(lb(-4, 7, -6), t, bm, 50, 8, 1.0, 5, '#ffb040'); fireAround(lb(-4, 4, -6), t, 30, 3, 6);
    hit(bm, { z: 0.22, sh: 1.2, ds: 0.3, ca: 1.8 }); st.flash = 0.6 * Math.max(0, 1 - Math.abs(t - bm) / 0.12);
    cam(t, [[w(144) - 0.1, lb(4, 4, 12), lb(-4, 6, -5), 54], [w(150), lb(5, 3.6, 13.5), lb(-3.5, 7, -3), 56]], { ap: 0.0 });
    st.bloom = 0.9;
  });
  shot(150, 'My eyes were gold', (t) => {
    labL(t, 0.6);
    act(C.wkR, t, { pos: lb(-3.5, 0, 0.5), yaw: 0.15, keys: [[0, 'idle']], faces: [[0, { open: 1.0, smile: 0.1, browH: -0.4, browA: 0.6 }]], noSacc: true });
    goldEyes(C.wkR, t, null, 0.3 + 0.15 * S(w(152), w(153), t));
    fireAround(lb(-3.5, 0, -1.5), t, 26, 3, 5);
    const [cp, h] = headCam(C.wkR, [0.0, 0.05, 2.6]); cam(t, [[w(150) - 0.1, cp, h, 34], [w(154), add(cp, [0, 0, -0.7]), h, 30, 0, 'lin']], { ap: 0.9, hand: 0.01 });
    st.bloom = 1.0;
  });
  shot(154, 'And I could see everything (gold vision)', (t) => {
    heavL(); WD.updatePetals(t, true, 'spark'); st.tint = '#ffd070'; st.vign = 0.7;
    jadeSit(t, [], [[0, 'scared']]);
    C.sold.forEach((s, i) => act(s, t, { pos: hv(-6 + i * 4, 0.4, -3), yaw: PI, keys: [[0, 'idle']], faces: [[0, 'scared']] }));
    for (let i = 0; i < 4; i++) { const p = C.sold[i].headWorld([0, 0, 0]); FX.sprite(FX.TEX.spark, p, 1.4 + 0.2 * Math.sin(t * 8 + i), 0.5, i, '#ff5a3a', true, 1.5); }
    cam(t, [[w(154) - 0.1, hv(0, 7, 16), hv(0, 5, -6), 56], [w(159), hv(0, 6, 9), hv(0, 5, -8), 50, 0, 'in']], { ap: 0.0 });
  });
  shot(159, 'Smashed my way to the throne', (t) => {
    heavL(); WD.updatePetals(t, true, 'spark');
    const k = clamp((t - w(160)) / (w(170) - w(160)));
    act(C.wkR, t, { pos: hv(0, 0.4, 6 - 12 * k), yaw: PI, keys: [[0, { from: 'cheer', shL: [0.04, 0, 0.3] }]], faces: [[0, 'shout']] });
    hold(C.staff, C.wkR, 'R', [0, 0, 0], [PI / 2, t * 16, 0]); goldEyes(C.wkR, t, null, 0.6);
    C.sold.forEach((s, i) => { const t0 = w(163) + i * 0.3; const kk = Math.max(0, t - t0); const x = (i % 2 ? 1 : -1) * (2 + i); act(s, t, { pos: hv(x * (1 + kk * 2), 0.4 + 10 * kk - 5 * kk * kk, -2 - i * 1.5 + 3 * kk), yaw: PI, pitch: Math.min(PI, kk * 6), keys: [[0, 'recoil']], faces: [[0, 'panic']] }); FX.sparkBurst(hv(x, 3, -2 - i * 1.5), t, t0, 14, 1.8, 0.5, i, '#ffffff'); hit(t0, { z: 0.08, sh: 0.5, ds: 0, ca: 0.6 }); });
    jadeSit(t, [[0, { from: 'sit', shL: [-2.0, 0, 0.6], shR: [-2.0, 0, -0.6], ikR: { t: [0, 0, 0], k: 0 } }]], [[0, 'terror']]);
    cam(t, [[w(159) - 0.1, hv(-4.5, 7.5, 9), hv(0, 4, -4), 52], [w(171), hv(-4, 6.5, 3), hv(0, 5, -10), 50]], { ap: 0.1 });
  });
  // ===== THE CALM VOICE =====
  shot(171, 'Then a calm voice (freeze, gold light)', (t) => {
    heavL(); st.tint = '#fff0c8'; st.desat = 0.35;
    act(C.wkR, t, { pos: hv(0, 0.4, -3), yaw: PI, keys: [[0, { from: 'cheer', shL: [0.04, 0, 0.3] }]], faces: [[0, 'shock']], noSacc: true, look: [0, 0.5] });
    hold(C.staff, C.wkR, 'R', [0, 0, 0], [PI / 2, 0.4, 0]);
    jadeSit(t, [[0, { from: 'sit', shL: [-2.0, 0, 0.6], shR: [-2.0, 0, -0.6], ikR: { t: [0, 0, 0], k: 0 } }]], [[0, 'terror']]);
    const L0 = S(w(173), w(176), t); st.flash = 0.25 * L0; st.bloom = 0.7 + 0.5 * L0;
    for (let i = 0; i < 14; i++) FX.sprite(FX.TEX.spark, hv((hash(i) - 0.5) * 14, 2 + ((t * 0.6 + hash(i + 1) * 12) % 12), -4 + (hash(i + 2) - 0.5) * 8), 0.4, 0.8 * L0, i, '#ffe08a', true, 2);
    const [cp, h] = headCam(C.wkR, [1.6, -0.6, -5.5]); cam(t, [[w(171) - 0.1, cp, add(h, [0, 0.3, 0]), 42], [w(176), add(cp, [0, -0.4, 1.2]), add(h, [0, 0.8, 0]), 42]], { ap: 0.5, hand: 0.01 });
  });
  const budL = (t) => { L('heaven', BUD, [[bd(0, 30, 20), '#fff0c0', 50, 80]]); W4.lotus.visible = true; W4.lotus.position.set(...bd(0, 0, 0)); W4.lotus.scale.setScalar(2.2); W4.halo.visible = true; W4.halo.position.set(...bd(0, 24, -3)); W4.halo.rotation.set(0, 0, t * 0.15); W4.halo.scale.setScalar(1.3); st.bloom = 0.7; st.exposure = 0.85; st.tint = '#fff2d0'; };
  const buddha = (t, keys = [[0, 'sit']], talk = null) => act(C.bud, t, { pos: bd(0, 2.4, 0), yaw: 0, keys, faces: [[0, calmF]], talk });
  shot(176, 'Monkey. Want to make a bet? (the Buddha)', (t) => {
    budL(t); buddha(t, [[0, 'sit']], [[w(176), e(181), 0.6]]);
    act(C.wkR, t, { pos: bd(0, 1, 26), yaw: PI, keys: [[0, 'idle']], faces: [[0, 'shock']], look: [0, 0.6] }); nimbusUnder(C.wkR, t);
    cam(t, [[w(176) - 0.1, bd(4, 6, 46), bd(0, 13, 0), 44, 0.03], [w(182), bd(3, 5.5, 42), bd(0, 14, 0), 46, 0.03]], { ap: 0.0 });
  });
  shot(182, 'Part five: the bet (palm opens)', (t) => {
    budL(t);
    const pk = S(w(184), w(186), t);
    buddha(t, [[0, 'sit'], [w(184), { from: 'sit', shR: [-1.3, 0, -0.2], elR: [-0.6, 0, 0], wrR: [-0.6, 0, 0] }, 'io', 0.6]]);
    act(C.wkR, t, { pos: bd(0, 1, 26), yaw: PI, keys: [[0, 'idle'], [w(184), { from: 'hips' }, 'back', 0.3]], faces: [[0, 'shock'], [w(184), 'smug']], look: [0, 0.6] }); nimbusUnder(C.wkR, t);
    hold(C.staff, C.wkR, 'R', [0, 0, 0], [PI / 2, 0.3, 0]);
    cam(t, [[w(182) - 0.1, bd(4, 7, 46), bd(0, 13, 0), 44], [T.duration, bd(6, 10, 56), bd(0, 14, 0), 48]], { ap: 0.0 });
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
const SOLO = new Set([7, 31, 34, 60, 65, 111, 112, 113, 119, 133]);
const BIG = new Set([103, 144]);
let CH = null;
function chunks() { if (CH) return CH; CH = []; let cur = []; const flush = () => { if (cur.length) CH.push(cur); cur = []; };
  for (let i = 0; i < NW; i++) { if (SOLO.has(i) || BIG.has(i)) { flush(); CH.push([i]); continue; } cur.push(i); const w = T.words[i].w; if (/[.,!?:;]["”]?$|\.\.\.$/.test(w) || cur.length >= 3) flush(); } flush(); return CH; }
const clean = (w) => w.replace(/["“”]/g, '').toUpperCase().replace(/[.,:;]+$/, '');
export function captionChunk(t) {
  if (t < wS(6) - 0.05) return null;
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
  if (t < wS(6)) { const pop = 1 + 0.04 * Math.sin(t * 12); out.push((ctx, W, H) => bigText(ctx, W, H, ['LASER EYES', '49 DAYS IN FIRE'], H * 0.18, [190, 96], ['#FFE53E', '#FFFFFF'], -0.05, pop)); out.push((ctx, W, H) => badge(ctx, 'MONKEY KING · PART 4', null, 40, H * 0.06, 0.6, -0.03)); }
  else out.push((ctx, W, H) => badge(ctx, 'MONKEY KING · PART 4', null, 40, 120, 0.6, -0.03));
  const slide = (i0, i1, a, b, col) => { if (t >= wS(i0) && t < wS(i1)) { const k = t - wS(i0); out.push((ctx, W, H) => badge(ctx, a, b, -900 + 960 * easeOut(clamp(k / 0.25)), H * 0.19, 0.95, -0.04, col)); } };
  slide(44, 51, 'ERLANG SHEN', '二郎神 · THE GOD NOBODY BEATS', '#9AD0FF');
  if (t >= wS(26) && t < wS(30)) { const n = Math.floor(1000 * easeOut(clamp((t - wS(27)) / 1.0))); if (t > wS(27)) out.push((ctx, W, H) => bigText(ctx, W, H, ['×' + n, 'HAIR CLONES'], H * 0.22, [150, 70], ['#FFE53E', '#FFFFFF'], 0.05)); }
  slide(120, 128, "LAOZI", '太上老君 · OWNER OF THE FURNACE', '#E8DCC0');
  if (t >= wS(130) && t < wS(144)) { const n = 1 + Math.floor(48 * clamp((t - wS(130)) / (wS(142) - wS(130)))); out.push((ctx, W, H) => bigText(ctx, W, H, ['DAY ' + n], H * 0.2, [160], [n >= 49 ? '#FF5A3A' : '#FFE53E'], 0.04)); }
  if (t >= wS(182)) { const k = t - wS(182); out.push((ctx, W, H) => { const s = Math.max(0.01, back(clamp(k / 0.35))); bigText(ctx, W, H, ['PART 5', 'THE BET'], H * 0.3, [210, 110], ['#FFD23F', '#FFFFFF'], -0.06, s); }); }
  return out;
}
