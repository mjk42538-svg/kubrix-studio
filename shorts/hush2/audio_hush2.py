import numpy as np, wave, json
SR = 44100
T = json.load(open('work/timing.json'))
DUR = T['duration'] + 0.3
N = int(DUR * SR)
W = {w['i']: w['s'] for w in T['words']}
rng = np.random.default_rng(7)

def write(path, x):
    x = np.clip(x, -1, 1)
    st = np.stack([x, x], 1) if x.ndim == 1 else x
    with wave.open(path, 'wb') as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((st * 32767).astype(np.int16).tobytes())

def add(buf, t, sig, g=1.0):
    i = int(t * SR)
    if i >= len(buf): return
    if i < 0: sig = sig[-i:]; i = 0
    n = min(len(sig), len(buf) - i); buf[i:i + n] += sig[:n] * g

def env(n, a=0.005, d=0.3, curve=1.0):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d * curve)

def tone(f, dur, kind='sine', a=0.005, d=0.4):
    n = int(dur * SR); t = np.arange(n) / SR
    if kind == 'sine': s = np.sin(2 * np.pi * f * t)
    elif kind == 'bell': s = np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6) + 0.25 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 12)
    elif kind == 'pluck': s = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) * np.exp(-t * 10) + 0.2 * np.sin(6 * np.pi * f * t) * np.exp(-t * 18)
    elif kind == 'pad': s = sum(np.sin(2 * np.pi * f * (1 + dt) * t + p) for dt, p in [(0, 0), (0.004, 1), (-0.005, 2)]) / 3 + 0.25 * np.sin(4 * np.pi * f * t)
    elif kind == 'brass': s = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.3 for k in range(1, 7))
    return s * env(n, a, d)

def noise(dur): return rng.standard_normal(int(dur * SR))
def lp(x, a):  # one-pole lowpass, a in 0..1 (smaller = darker)
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y
def lp_fast(x, k):
    # moving-average lowpass (vectorised)
    c = np.cumsum(np.concatenate([[0], x])); return (c[k:] - c[:-k]) / k
def hp(x, k): return x - np.concatenate([lp_fast(x, k), np.zeros(k - 1)])[:len(x)]

NOTE = lambda m: 440 * 2 ** ((m - 69) / 12)



sfx = np.zeros(N)
w = lambda i: T['words'][i]['s']; e = lambda i: T['words'][i]['e']
tHic = e(207) + 0.35
def sub(t, g=1, f0=55, d=1.6):
    n = int(2.5 * SR); tt = np.arange(n) / SR; f = f0 * (1 + 1.5 * np.exp(-tt * 9))
    add(sfx, t, np.tanh(2.5 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-tt * d), 0.55 * g)
def thud(t, g=1, f0=80):
    n = int(0.5 * SR); tt = np.arange(n) / SR; f = f0 * (1 + 2 * np.exp(-tt * 30))
    add(sfx, t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 18), 0.4 * g)
def hitfx(t, g=1):  # horror stinger: sub boom + metallic noise burst
    sub(t, g); add(sfx, t, hp(noise(0.9), 2) * env(int(0.9 * SR), 0.002, 0.18), 0.22 * g)
    for m in (49, 50, 61): add(sfx, t, tone(NOTE(m + 12), 1.6, 'bell', 0.002, 0.6), 0.06 * g)
def click(t, g=1):  # porcelain finger click
    add(sfx, t, tone(3100 + rng.random() * 600, 0.05, 'sine', 0.0005, 0.008), 0.28 * g); add(sfx, t, hp(noise(0.03), 2) * env(int(0.03 * SR), 0.0005, 0.006), 0.28 * g)
def scrape(t, dur=0.75, g=1):
    n = int(dur * SR); tt = np.arange(n) / SR; x = noise(dur); x = hp(x, 3) * 0.6 + lp_fast(np.concatenate([x, np.zeros(30)]), 5)[:n]
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 38 * tt) * np.sin(2 * np.pi * 3 * tt)
    add(sfx, t, x * am * np.sin(np.pi * np.clip(tt / dur, 0, 1)) ** 0.6, 0.5 * g)
def hum(t0, t1, g=1):  # crack glow hum
    n = int((t1 - t0) * SR); tt = np.arange(n) / SR
    s = (np.sin(2 * np.pi * 110 * tt) + 0.5 * np.sin(2 * np.pi * 220.7 * tt) + 0.3 * np.sin(2 * np.pi * 331 * tt)) * (0.7 + 0.3 * np.sin(2 * np.pi * 6 * tt))
    add(sfx, t0, s * np.minimum(1, tt / 0.3) * np.minimum(1, (t1 - t0 - tt) / 0.3), 0.06 * g)
def hiccup(t, g=1):
    n = int(0.16 * SR); tt = np.arange(n) / SR; f = 420 * (1 + 0.5 * np.exp(-tt * 40)) * (1 - 0.25 * tt / 0.16)
    ph = 2 * np.pi * np.cumsum(f) / SR; s = sum(np.sin(k * ph) / k ** 0.8 for k in range(1, 9))
    add(sfx, t, s * env(n, 0.004, 0.05), 0.35 * g); add(sfx, t, hp(noise(0.03), 2) * env(int(0.03 * SR), 0.0005, 0.008) * 1.5, 0.35 * g)
def clunk(t, g=1):  # power out
    thud(t, 1.2 * g, 60); add(sfx, t, tone(120, 0.6, 'sine', 0.001, 0.25) * np.sign(np.sin(2 * np.pi * 60 * np.arange(int(0.6 * SR)) / SR)) * 0.3, 0.2 * g)
def rip(t, g=1):  # tape
    n = int(0.35 * SR); tt = np.arange(n) / SR; add(sfx, t, hp(noise(0.35), 2) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 70 * tt))) * env(n, 0.002, 0.12), 0.25 * g)
def whoosh(t, dur=0.4, g=1):
    n = int(dur * SR); tt = np.arange(n) / SR; x = noise(dur)
    add(sfx, t - dur * 0.7, (hp(x, 3) * 0.3 + lp_fast(np.concatenate([x, np.zeros(40)]), 6)[:n]) * np.sin(np.pi * np.clip(tt / dur, 0, 1)) ** 1.5, 0.22 * g)
def wind(t0, t1, g=1):
    n = int((t1 - t0) * SR); x = lp_fast(np.concatenate([noise(t1 - t0), np.zeros(200)]), 120)[:n]; tt = np.arange(n) / SR
    add(sfx, t0, x / (np.abs(x).max() + 1e-9) * (0.6 + 0.4 * np.sin(tt * 0.9)) * np.minimum(1, tt / 0.5) * np.minimum(1, (t1 - t0 - tt) / 0.5), 0.12 * g)
def shriek(t, g=1):  # porcelain screech at the climax (glassy, no voice)
    n = int(1.4 * SR); tt = np.arange(n) / SR; f = 1800 + 900 * np.sin(2 * np.pi * 5 * tt) + 600 * tt
    add(sfx, t, (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + hp(noise(1.4), 2) * 0.4) * env(n, 0.01, 0.5), 0.2 * g)


def clang(t, g=1):
    for m, a in [(76, 1), (83, 0.6), (88, 0.4), (95, 0.3)]: add(sfx, t, tone(NOTE(m), 1.6, 'bell', 0.001, 0.5), 0.12 * g * a)
    add(sfx, t, hp(noise(0.2), 2) * env(int(0.2 * SR), 0.001, 0.04), 0.3 * g)
def glass(t, g=1):
    for i in range(16): add(sfx, t + rng.random() * 0.4, tone(2200 + rng.random() * 2800, 0.4, 'bell', 0.001, 0.12), 0.06 * g)
    add(sfx, t, hp(noise(0.6), 2) * env(int(0.6 * SR), 0.002, 0.2), 0.25 * g)
def sneeze(t, g=1):
    n = int(0.35 * SR); tt = np.arange(n) / SR; add(sfx, t, hp(noise(0.35), 2) * np.exp(-((tt - 0.12) / 0.06) ** 2), 0.25 * g)
def step(t, g=1): thud(t, 0.25 * g, 110)
def cheer(t, dur=2.0, g=1):
    n = int(dur * SR); tt = np.arange(n) / SR; x = lp_fast(np.concatenate([noise(dur), np.zeros(30)]), 8)[:n]
    add(sfx, t, x / (np.abs(x).max() + 1e-9) * np.minimum(1, tt / 0.2) * np.minimum(1, (dur - tt) / 0.5) * (0.7 + 0.3 * np.sin(tt * 7)), 0.25 * g)
def pop(t, g=1):
    n = int(0.12 * SR); tt = np.arange(n) / SR; fr = 700 * (1 + 2 * np.exp(-tt * 40)); add(sfx, t, np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tt * 30), 0.3 * g)
def squeal(t, dur=0.6, g=1):
    n = int(dur * SR); tt = np.arange(n) / SR; add(sfx, t, np.sin(2 * np.pi * (2400 + 300 * tt) * tt) * np.minimum(1, tt / 0.15) * np.minimum(1, (dur - tt) / 0.1), 0.08 * g)
# HOOK + creature intro
hitfx(0.04, 1.3); hum(0.1, w(13) - 0.1, 1.2); [click(0.6 + k * 0.23, 0.8) for k in range(10)]; hitfx(w(10), 0.6)
wind(0, w(51), 1.0); whoosh(w(13) - 0.07, 0.4, 0.6)
for k in range(12): click(w(13) + 0.3 + k * 0.31, 0.5)
hum(w(22), w(51), 0.9); hum(w(39), w(51), 0.8); hitfx(w(46), 0.5)
# bakery
td = w(61) + 0.1; whoosh(td + 0.2, 0.3, 0.5); clang(td + 0.4, 1.4); clang(td + 0.75, 0.6); clang(td + 0.95, 0.3)
hitfx(w(63), 0.9); hum(w(63), w(64), 1.0)
# Millers
sneeze(w(85), 1.0); hum(w(86), w(93), 0.8); clunk(w(90), 0.8)
# montage
for i in (93, 96, 102, 108, 114, 128): whoosh(w(i) - 0.05, 0.3, 0.45)
for k in range(6): step(w(96) + k * 0.45, 0.4)
pop(w(104) + 0.05, 0.6); pop(w(104) + 0.3, 0.5); rip(w(124)); thud(w(124), 0.4)
# rule
hum(w(148), w(155), 0.6); wind(w(155), w(166), 0.8)
# blackout
clunk(w(169) + 0.05, 1.0); [clunk(w(173) + k * 0.12, 0.5) for k in range(4)]
for i in (179, 180, 181): click(w(i), 1.6); click(w(i) + 0.06, 1.0)
for k in range(18): click(w(182) + k * 0.33, 0.6)
hum(w(182), tHic, 0.8)
hiccup(tHic, 1.5); hitfx(tHic + 0.12, 1.3)
glass(w(208) + 0.1, 1.2); hitfx(w(208) + 0.1, 0.8); sub(w(213), 0.9, 50, 1.4); whoosh(w(213) + 0.1, 0.5, 0.8)
# outside
wind(w(217), w(302), 1.2)
for k in range(int((w(229) - w(217)) / 0.28)): step(w(217) + k * 0.28, 0.6)
hum(w(229), w(318), 1.3); [click(w(229) + 0.2 + k * 0.19, 0.5) for k in range(40)]
hiccup(w(250), 0.6)
clang(w(261) + 0.1, 0.9); thud(w(261) + 0.15, 1.0, 70); clang(w(263), 1.2); hitfx(w(263), 1.1)
shriek(w(268), 1.2); hitfx(w(268), 0.6); glass(w(271), 0.7); glass(w(272) + 0.3, 0.5)
sub(w(310), 0.5, 40, 0.8)
hitfx(w(316) + 0.1, 1.6); shriek(w(316) + 0.1, 0.6); glass(w(316) + 0.3, 0.5)
# town fights back
hum(w(318), w(319), 0.8); pop(w(318) + 0.1, 0.8)
for k in range(int((w(331) - w(322)) / 0.27)): clang(w(322) + k * 0.27, 0.5)
for k in range(int((w(331) - w(326)) / 0.2)): clang(w(326) + k * 0.2 + 0.05, 0.35)
cheer(w(320), w(331) - w(320), 0.6)
rip(w(334) + 0.1, 1.2); squeal(w(339) + 0.1, 0.6, 1.0)
hitfx(w(342) + 0.1, 0.8); glass(w(347), 1.0); shriek(w(347), 0.5)
glass(w(357), 1.6); glass(w(357) + 0.3, 1.2); hitfx(w(357), 1.4)
cheer(w(362), w(387) - w(362), 0.9)
for k in range(6): pop(w(382) + k * 0.35, 0.7)
# ending
wind(w(387), T['duration'], 0.8); hum(w(397), T['duration'], 1.3)
for k in range(12): click(w(404) + 0.2 + k * 0.3, 0.6)
hitfx(w(401), 0.7)
write('audio/sfx.wav', sfx)
import subprocess
raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', 'audio/music_raw.wav', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']); m = np.frombuffer(raw, np.float32).astype(np.float64).copy()
tt = np.arange(len(m)) / SR
g = 1 - 0.85 * np.clip((tt - e(206)) / 0.3, 0, 1) * (1 - np.clip((tt - tHic - 0.1) / 0.3, 0, 1))
g *= 1 - 0.7 * np.clip((tt - w(169)) / 0.1, 0, 1) * (1 - np.clip((tt - w(170) - 0.6) / 0.4, 0, 1))
g *= 1 - 0.8 * np.clip((tt - w(315)) / 0.2, 0, 1) * (1 - np.clip((tt - w(318)) / 0.2, 0, 1))
write('audio/music.wav', m * g)
print('sfx ok')
