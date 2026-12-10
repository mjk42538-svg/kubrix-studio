import numpy as np, wave, json
SR = 44100
T = json.load(open('work/timing_v2.json'))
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

def knock(t, g=1):
    thud(t, 1.3 * g, 150); add(sfx, t, lp_fast(np.concatenate([noise(0.06), np.zeros(10)]), 4)[:int(0.06 * SR)] * env(int(0.06 * SR), 0.0005, 0.015), 0.6 * g)
def buzz(t, dur=0.32, g=1):
    n = int(dur * SR); tt = np.arange(n) / SR; s = np.sign(np.sin(2 * np.pi * 165 * tt)) * 0.5 + np.sin(2 * np.pi * 330 * tt) * 0.3
    add(sfx, t, lp_fast(np.concatenate([s, np.zeros(8)]), 6)[:n] * np.minimum(1, tt / 0.01) * np.minimum(1, (dur - tt) / 0.02), 0.22 * g)
def ping(t, f=1320, g=1): add(sfx, t, tone(f, 0.5, 'bell', 0.001, 0.15), 0.12 * g); add(sfx, t + 0.09, tone(f * 1.5, 0.5, 'bell', 0.001, 0.15), 0.1 * g)
def beep(t, g=1): add(sfx, t, tone(990, 0.12, 'sine', 0.002, 0.08), 0.15 * g)
def squawk(t, g=1):
    n = int(0.45 * SR); tt = np.arange(n) / SR; f = 1400 + 500 * np.sin(2 * np.pi * 28 * tt) - 700 * tt
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.4 + hp(noise(0.45), 2) * 0.3
    add(sfx, t, lp_fast(np.concatenate([s, np.zeros(4)]), 3)[:n] * env(n, 0.01, 0.25), 0.25 * g)
def scream(t, dur=1.9, g=1, tinny=False):  # the Echo's REAL voice: a warped, descending, many-throated howl (no words)
    n = int(dur * SR); tt = np.arange(n) / SR
    s = np.zeros(n)
    for k, (f0, f1, a) in enumerate([(620, 230, 1), (930, 340, 0.6), (410, 150, 0.8), (1500, 600, 0.3)]):
        f = (f0 + (f1 - f0) * (tt / dur) ** 0.7) * (1 + 0.04 * np.sin(2 * np.pi * (7 + k) * tt))
        ph = 2 * np.pi * np.cumsum(f) / SR; s += a * sum(np.sin(h * ph) / h for h in range(1, 7))
    s = np.tanh(1.8 * s / 2.5) + hp(noise(dur), 2) * 0.35 * np.exp(-tt * 1.5)
    s *= np.minimum(1, tt / 0.06) * np.minimum(1, (dur - tt) / 0.5) * (0.85 + 0.15 * np.sin(2 * np.pi * 13 * tt))
    if tinny: s = hp(s, 12); s = lp_fast(np.concatenate([s, np.zeros(3)]), 3)[:n]; s = np.clip(s * 2.2, -0.8, 0.8)
    add(sfx, t, s, 0.32 * g)
def water(t0, t1, g=1):
    n = int((t1 - t0) * SR); tt = np.arange(n) / SR; x = hp(noise(t1 - t0), 3) * (0.8 + 0.2 * np.sin(tt * 13))
    add(sfx, t0, x * np.minimum(1, tt / 0.2) * np.minimum(1, (t1 - t0 - tt) / 0.2), 0.07 * g)
def heart(t, g=1): thud(t, 0.9 * g, 48); thud(t + 0.22, 0.6 * g, 45)
def boing(t, g=1):
    n = int(0.5 * SR); tt = np.arange(n) / SR; f = 180 + 500 * (1 - np.exp(-tt * 12)) + 40 * np.sin(2 * np.pi * 18 * tt); add(sfx, t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 6), 0.25 * g)
def creak(t, dur=1.2, g=1):
    n = int(dur * SR); tt = np.arange(n) / SR; f = 90 + 60 * np.sin(2 * np.pi * 1.3 * tt)
    pulses = (np.sin(2 * np.pi * np.cumsum(f) / SR) > 0.97).astype(float); x = lp_fast(np.concatenate([pulses + 0.05 * noise(dur), np.zeros(20)]), 12)[:n]
    add(sfx, t, x / (np.abs(x).max() + 1e-9) * np.sin(np.pi * tt / dur), 0.35 * g)
def ting(t, g=1):  # glass ting (the twist cue)
    for m, a in [(88, 1), (95, 0.5), (100, 0.3)]: add(sfx, t, tone(NOTE(m), 2.2, 'bell', 0.001, 0.9), 0.1 * g * a)
def brushing(t0, t1, g=1):
    n = int((t1 - t0) * SR); tt = np.arange(n) / SR; x = hp(noise(t1 - t0), 2) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 6.5 * tt / 2)))
    add(sfx, t0, x * np.minimum(1, tt / 0.1) * np.minimum(1, (t1 - t0 - tt) / 0.1), 0.06 * g)
def flick(t, g=1):  # match strike / candle
    add(sfx, t, hp(noise(0.25), 2) * env(int(0.25 * SR), 0.003, 0.08), 0.25 * g); add(sfx, t + 0.05, lp_fast(np.concatenate([noise(0.6), np.zeros(40)]), 30)[:int(0.6 * SR)] * env(int(0.6 * SR), 0.05, 0.3), 0.3 * g)
def blow(t, g=1): add(sfx, t, lp_fast(np.concatenate([noise(0.5), np.zeros(20)]), 10)[:int(0.5 * SR)] * env(int(0.5 * SR), 0.03, 0.15), 0.4 * g)
def bang(t, g=1): thud(t, 0.9 * g, 95); add(sfx, t, hp(noise(0.05), 2) * env(int(0.05 * SR), 0.0005, 0.02), 0.15 * g)
def snip(t, g=1): add(sfx, t, tone(4200, 0.04, 'sine', 0.0005, 0.01), 0.15 * g); add(sfx, t, hp(noise(0.03), 2) * env(int(0.03 * SR), 0.0005, 0.008), 0.2 * g)
def shutter(t, g=1): add(sfx, t, hp(noise(0.05), 2) * env(int(0.05 * SR), 0.0005, 0.01), 0.35 * g); add(sfx, t + 0.07, hp(noise(0.05), 2) * env(int(0.05 * SR), 0.0005, 0.01), 0.25 * g)
def shimmer(t0, t1, g=1):
    k = t0
    while k < t1: add(sfx, k, tone(NOTE(84 + int(rng.random() * 12)), 0.8, 'bell', 0.001, 0.3), 0.035 * g); k += 0.09 + rng.random() * 0.1
def clap(t, g=1): add(sfx, t, hp(noise(0.08), 2) * env(int(0.08 * SR), 0.0005, 0.02), 0.45 * g); thud(t, 0.3 * g, 200)
D = T['duration']
# ===== timeline =====
hitfx(0.04, 1.0); ping(w(4), 1320, 0.7); shimmer(w(4), w(10), 0.9); sub(w(10), 0.7, 50, 1.6); thud(w(10), 0.8, 70)
for i in (12, 32, 53, 73, 93, 101, 113, 124, 149, 263): whoosh(w(i) - 0.05, 0.3, 0.45)
# Henderson / milk
[beep(w(13) + k * 0.5, 0.5) for k in range(4)]; ping(w(26), 1760, 0.5); boing(w(30), 0.4)
# mayor
hitfx(w(45), 0.5); cheer(w(45), 1.6, 0.6); for_ = [pop(w(45) + 0.2 + k * 0.25, 0.5) for k in range(4)]; cheer(w(50), 2.0, 0.7); [clap(w(50) + k * 0.13 + rng.random() * 0.05, 0.4) for k in range(14)]
# Tyler
[beep(w(54) + k * 0.4, 0.4) for k in range(4)]; squeal(w(64), 0.4, 0.7); boing(w(69), 0.4)
# Mia
pop(w(80), 0.7); boing(w(83), 0.5); bang(w(91), 0.6); thud(w(91) + 0.2, 0.5, 70)
# montage
hitfx(w(99), 0.3); hitfx(w(100), 0.35); ping(w(111), 1320, 0.5); boing(w(112), 0.4)
# room / revolving door flashback
wind(w(124), w(135), 0.4); whoosh(w(135) - 0.05, 0.5, 0.6)
k = w(137)
while k < w(149) - 0.4: whoosh(k + 0.3, 0.45, 0.5); k += 0.55
boing(w(146), 0.6)
wind(w(149), w(159), 0.5); shimmer(w(152), w(155), 0.6)
# midnight
for k in range(3): beep(w(162) + k * 0.25, 0.9)
wind(w(159), w(222), 0.6)
[step(w(165) + k * 0.4, 0.6) for k in range(6)]
for i in (169, 170, 171): knock(w(i), 1.3)
creak(w(172), 1.3, 0.9); heart(w(175), 0.8); heart(w(176) + 0.3, 0.8); hum(w(183), w(193), 0.8)
hitfx(w(193), 0.9); sub(w(193), 0.6, 42, 1.0)
[step(w(198) + k * 0.45, 0.5) for k in range(5)]; ping(w(206), 1320, 0.4)
[heart(w(215) + k * 0.55, 0.8 + k * 0.1) for k in range(4)]
beep(w(220) + 0.1, 1.5); clap(w(220) + 0.1, 0.4)
tp = w(222) + 0.25; hitfx(tp, 1.0); glass(tp, 0.4); whoosh(tp + 0.2, 1.0, 1.0); shimmer(tp, w(239), 1.4); hum(tp, w(239), 1.0)
cheer(w(231), 2.8, 0.8)
# dawn
cheer(w(246), 1.6, 0.6); clap(w(251), 1.2); pop(w(251), 0.6); ping(w(259), 1760, 0.6); ping(w(259) + 0.18, 2200, 0.5)
# CTA
[click(w(275) + 0.15 + k * 0.06, 0.5) for k in range(22)]; ping(w(279), 1320, 0.5); pop(w(283), 0.6)
# twist
ting(w(289) - 0.25, 0.9); hum(w(289), D, 0.8); shimmer(w(290), D - 0.3, 0.6)
write('audio/sfx.wav', sfx)
import subprocess
raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', 'audio/music_raw.wav', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']); m = np.frombuffer(raw, np.float32).astype(np.float64).copy()
tt = np.arange(len(m)) / SR
def duck(a, b, depth, fi=0.15, fo=0.3):
    return 1 - depth * np.clip((tt - a) / fi, 0, 1) * (1 - np.clip((tt - b) / fo, 0, 1))
g = duck(w(169) - 0.2, w(172), 0.6) * duck(w(193) - 0.2, w(197), 0.6) * duck(w(289) - 0.3, D, 0.5)
write('audio/music.wav', m * g)
print('sfx ok')
