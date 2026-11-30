// Monkey King Part 5 sets/props: Buddha's giant hand (the five pillars), signature, Five Elements Mountain, nest + birds, brush, flight clouds
import { THREE, scene, PI, hash, part, P, plastic, glow, group, mesh, canvasTex } from './core.js';
import * as WD from './mworld.js';
export const SETS5 = {};

// ---------- the giant hand (palm up, fingers rising like pillars) ----------
export const HND = [-600, 400, 400];
export const SKIN = plastic('#f2bc5a', { rough: 0.42, metal: 0.25, emissive: '#ffb030', ei: 0.06 });
const KN = plastic('#e0a648', { rough: 0.5, metal: 0.2 });
export const sigTex = canvasTex(512, 1024, () => {});
export function drawSig(k = 1) {
  const c = sigTex.userData.ctx, w = 512, h = 1024; c.clearRect(0, 0, w, h);
  c.save(); c.beginPath(); c.rect(0, 0, w, h * Math.min(1, k)); c.clip();
  c.fillStyle = '#1a0e08'; c.textAlign = 'center'; c.textBaseline = 'middle';
  c.font = '900 150px "Noto Serif CJK SC", "Noto Sans CJK SC", serif';
  const zh = ['齐', '天', '大', '圣']; zh.forEach((ch, i) => c.fillText(ch, w / 2, 110 + i * 170));
  c.font = '64px Lucky, "DejaVu Sans", sans-serif'; c.fillText('GREAT SAGE', w / 2, 820); c.fillText('WAS HERE', w / 2, 900);
  c.restore(); sigTex.needsUpdate = true;
}
drawSig(1);
export const hand = group(HND); SETS5.hand = hand;
export const fingers = [];
{
  part(36, 6, 34, SKIN, [0, -1, 0], 2.8, hand);                 // palm (top surface y = 2)
  part(26, 6, 18, SKIN, [0, -1.4, 22], 2.6, hand);              // wrist
  mesh(new THREE.CylinderGeometry(15, 15, 3, 32), plastic('#e88a20', { rough: 0.6 }), [0, -1.2, 30], hand, [PI / 2, 0, 0]); // sleeve cuff
  // palm lines
  for (const [x, z, l, r] of [[-3, -4, 20, 0.3], [2, 4, 16, -0.4], [-6, 8, 12, 0.9]]) part(l, 0.25, 0.5, KN, [x, 2.0, z], 0.1, hand, [0, r, 0]);
  const F = [[-13, 34, 3.0], [-4.4, 42, 3.4], [4.4, 39, 3.3], [13, 30, 2.9]];
  F.forEach(([x, L, r], i) => {
    const g = group([x, 0, -15], hand, [-0.08, 0, (x / 13) * -0.05]);
    mesh(new THREE.CylinderGeometry(r, r * 1.08, L, 20), SKIN, [0, L / 2, 0], g);
    mesh(new THREE.SphereGeometry(r, 20, 14), SKIN, [0, L, 0], g);
    for (const f of [0.36, 0.68]) mesh(new THREE.TorusGeometry(r * 1.02, 0.28, 8, 24), KN, [0, L * f, 0], g, [PI / 2, 0, 0]);
    mesh(new THREE.SphereGeometry(r * 0.7, 14, 10), plastic('#ffe6b0', { rough: 0.25 }), [0, L - 0.4, r * 0.55], g).scale.set(1, 1.2, 0.35); // nail
    g.userData.L = L; g.userData.r = r; fingers.push(g);
  });
  const th = group([19, 0, 2], hand, [0, 0, -0.75]); mesh(new THREE.CylinderGeometry(3.4, 3.8, 24, 20), SKIN, [0, 12, 0], th); mesh(new THREE.SphereGeometry(3.4, 20, 14), SKIN, [0, 24, 0], th); mesh(new THREE.TorusGeometry(3.5, 0.28, 8, 24), KN, [0, 12, 0], th, [PI / 2, 0, 0]); fingers.push(th);
  // signature on the middle finger, facing the palm (+z)
  const mf = fingers[1]; const sp = mesh(new THREE.PlaneGeometry(5.0, 10.0), new THREE.MeshStandardMaterial({ map: sigTex, transparent: true, roughness: 0.8 }), [0, 10, mf.userData.r * 1.1 + 0.08], mf); sp.castShadow = false; hand.userData.sig = sp;
  hand.visible = false;
}
// palm-top surface point (local x,z) -> world
export const palm = (x, z, dy = 0) => [HND[0] + x, HND[1] + 2 + dy, HND[2] + z];
export const fingerBase = (i) => { const g = fingers[i]; g.updateMatrixWorld(true); const v = new THREE.Vector3(0, 0, 0); g.localToWorld(v); return [v.x, v.y, v.z]; };
export const onFinger = (i, y, out = 0.2) => { const g = fingers[i]; hand.updateMatrixWorld(true); const v = new THREE.Vector3(0, y, g.userData.r + out); g.localToWorld(v); return [v.x, v.y, v.z]; };

// ---------- Five Elements Mountain (ground set) ----------
export const MTN = [900, 0, -900];
export const mtn = group(MTN); SETS5.mtn = mtn;
export const ground = group(MTN); SETS5.ground = ground;
{
  mesh(new THREE.CylinderGeometry(160, 160, 1, 40), WD.GRASS, [0, -0.5, 0], ground).castShadow = false;
  for (let i = 0; i < 30; i++) { const a = hash(i + 50) * PI * 2, r = 30 + hash(i + 51) * 90; const tx = Math.cos(a) * r, tz = Math.sin(a) * r; if (tz > 5 && Math.abs(tx) < 60) continue; if (Math.abs(tx) < 30 && tz > -40) continue; WD.pineTree(Math.cos(a) * r, 0, Math.sin(a) * r, 1.6 + hash(i) * 1.2, ground); }
  // stone path up to the head (toward +z)
  for (let i = 0; i < 14; i++) part(3.2, 0.3, 2.2, WD.STONE, [Math.sin(i * 0.5) * 2, 0.1, 26 + i * 3.4], 0.3, ground, [0, hash(i) * 0.4, 0]);
  // mountain: big mound + five rock "fingers"
  const m = mesh(new THREE.SphereGeometry(22, 28, 18), WD.ROCK, [0, 2, -8], mtn); m.scale.set(1.15, 0.85, 1.0);
  const R = [[-13, 30, 4.5], [-4.5, 40, 5.2], [4.5, 37, 5.0], [13, 28, 4.4], [21, 20, 4.2]];
  R.forEach(([x, h, r], i) => { const g = group([x, 6, -12 + (i === 4 ? 10 : 0)], mtn, [-0.12, 0, i === 4 ? -0.6 : x * -0.006]); const c = mesh(new THREE.CylinderGeometry(r * 0.55, r, h, 10, 3), WD.ROCK, [0, h / 2, 0], g); mesh(new THREE.SphereGeometry(r * 0.6, 10, 8), WD.GRASS, [0, h, 0], g).scale.y = 0.5; WD.pineTree(r * 0.3, h - 0.5, 0, 0.8, g); });
  // the slab right on top of him + rocks around the head
  part(14, 5, 10, WD.ROCK, [0, 1.5, 9.5], 2.0, mtn, [0.12, 0, 0]);
  for (let i = 0; i < 9; i++) { const a = PI * (1.05 + 0.9 * i / 8); mesh(new THREE.DodecahedronGeometry(0.6 + hash(i) * 0.6, 0), WD.ROCK, [Math.cos(a) * 3.0, 0.1, 18 + Math.sin(a) * 1.6], mtn); }
  // seal tag on the peak (the Buddha's seal)
  const tag = canvasTex(256, 512, (c) => { c.fillStyle = '#f2e2b0'; c.fillRect(0, 0, 256, 512); c.strokeStyle = '#b0302a'; c.lineWidth = 14; c.strokeRect(12, 12, 232, 488); c.fillStyle = '#b0302a'; c.font = '900 96px "Noto Serif CJK SC", serif'; c.textAlign = 'center'; ['唵', '嘛', '呢', '叭'].forEach((s, i) => c.fillText(s, 128, 110 + i * 110)); });
  const tp = mesh(new THREE.PlaneGeometry(4, 8), new THREE.MeshStandardMaterial({ map: tag, roughness: 0.8, side: THREE.DoubleSide }), [-4.5, 34, -9], mtn); tp.castShadow = false; mtn.userData.tag = tp;
  mtn.visible = false; ground.visible = false;
}
export const HEADP = [MTN[0], MTN[1], MTN[2] + 18]; // where the trapped monkey's feet go (sunk below ground)

// ---------- nest + birds ----------
export const nest = group([0, 0, 0]); {
  const tw = plastic('#8a5a2a', { rough: 0.95 }); mesh(new THREE.TorusGeometry(0.75, 0.32, 8, 18), tw, [0, 0, 0], nest, [PI / 2, 0, 0]);
  for (let i = 0; i < 10; i++) part(1.3, 0.08, 0.08, plastic('#6a4220'), [Math.cos(i) * 0.7, 0.1, Math.sin(i) * 0.7], 0.02, nest, [0, i * 0.7, 0.3]);
  for (let i = 0; i < 3; i++) mesh(new THREE.SphereGeometry(0.22, 10, 8), P('#bfe6ff'), [Math.cos(i * 2.1) * 0.3, 0.12, Math.sin(i * 2.1) * 0.3], nest).scale.y = 1.25;
  nest.visible = false;
}
export function bird(col = '#4aa8e0') {
  const g = group([0, 0, 0]); const b = plastic(col, { rough: 0.5 });
  mesh(new THREE.SphereGeometry(0.42, 12, 10), b, [0, 0, 0], g).scale.set(0.85, 0.85, 1.2);
  mesh(new THREE.SphereGeometry(0.3, 12, 10), b, [0, 0.32, 0.38], g);
  mesh(new THREE.ConeGeometry(0.09, 0.28, 6), P('#ffb020'), [0, 0.3, 0.72], g, [PI / 2, 0, 0]);
  for (const ex of [-0.14, 0.14]) mesh(new THREE.SphereGeometry(0.06, 8, 6), P('#111'), [ex, 0.4, 0.62], g);
  const wl = group([-0.35, 0.1, 0], g), wr = group([0.35, 0.1, 0], g); part(0.7, 0.06, 0.4, b, [-0.35, 0, 0], 0.02, wl); part(0.7, 0.06, 0.4, b, [0.35, 0, 0], 0.02, wr);
  part(0.25, 0.05, 0.5, b, [0, 0.05, -0.55], 0.02, g, [0.3, 0, 0]);
  g.userData.w = [wl, wr]; g.visible = false; return g;
}
export const birds = [bird('#4aa8e0'), bird('#e0653a')];
export function flapB(b, t, sp = 22, amp = 0.8) { const a = Math.sin(t * sp) * amp; b.userData.w[0].rotation.z = a; b.userData.w[1].rotation.z = -a; }

// ---------- brush ----------
export const brush = group([0, 0, 0]); { mesh(new THREE.CylinderGeometry(0.06, 0.06, 1.4, 8), P('#8a5a2a'), [0, 0.5, 0], brush); mesh(new THREE.ConeGeometry(0.11, 0.35, 8), P('#111'), [0, -0.3, 0], brush, [PI, 0, 0]); brush.visible = false; }

// ---------- flight clouds (streamed past the camera) ----------
export const FLY = [1500, 300, 0];
export const flyClouds = group(FLY); SETS5.fly = flyClouds;
const flyM = plastic('#ffffff', { rough: 0.9, emissive: '#ffffff', ei: 0.05 });
const FC = []; for (let i = 0; i < 34; i++) { const s = 1.2 + hash(i + 7) * 2.2; const side = i % 2 ? 1 : -1; const c = WD.cloudPuff(0, 0, 0, s, flyClouds, flyM); c.userData.b = [side * (6 + hash(i + 3) * 22), -10 + hash(i + 4) * 22, hash(i + 5) * 200]; FC.push(c); }
flyClouds.visible = false;
export function flyUpdate(t, speed = 120) { for (const c of FC) { const b = c.userData.b; c.position.set(b[0], b[1], 40 - ((b[2] + t * speed) % 200)); } }
// streak lines for speed
export const streaks = group(FLY); { const sm = new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: 0.55 }); for (let i = 0; i < 26; i++) { const m = mesh(new THREE.BoxGeometry(0.06, 0.06, 18), sm, [0, 0, 0], streaks); m.castShadow = false; m.userData.b = [(hash(i) - 0.5) * 30, (hash(i + 9) - 0.5) * 24, hash(i + 4) * 120]; } streaks.visible = false; }
export function streakUpdate(t, speed = 240) { for (const m of streaks.children) { const b = m.userData.b; m.position.set(b[0], b[1], 40 - ((b[2] + t * speed) % 120)); } }

export function hideSets5() { for (const k in SETS5) SETS5[k].visible = false; for (const o of [nest, ...birds, brush, streaks]) o.visible = false; }
hideSets5();
