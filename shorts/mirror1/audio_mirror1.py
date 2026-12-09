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
D = T['duration']
# ===== timeline =====
hitfx(0.04, 1.3); hum(0.1, w(16), 0.6); whoosh(w(9), 0.4, 0.9); [step(w(9) + k * 0.2, 0.7) for k in range(4)]
ting(w(10) - 0.1, 0.8); hitfx(w(18), 0.8); glass(w(18) + 0.05, 0.4); hum(w(18), w(28), 0.8)
heart(w(24), 0.7); heart(w(25) + 0.2, 0.7); shimmer(w(28), w(31), 1.0); sub(w(31), 0.8, 50, 1.4); glass(w(31), 0.5); whoosh(w(31), 0.5, 0.8)
for k in range(5): step(w(33) + k * 0.4, 0.6)
# Henderson
water(w(38), w(45), 0.8); [add(sfx, w(38) + k * 0.33, hp(noise(0.12), 3) * env(int(0.12 * SR), 0.02, 0.05), 0.05) for k in range(12)]
add(sfx, w(48) - 0.1, tone(2600, 0.05, 'sine', 0.0005, 0.02), 0.15); hitfx(w(50), 0.6); heart(w(51), 0.9); heart(w(52), 1.0)
whoosh(w(54), 0.5, 1.0); squeal(w(58) + 0.1, 0.25, 0.8); pop(w(61), 0.8); boing(w(66), 0.4)
# mayor
for i in (68, 83): whoosh(w(i) - 0.05, 0.3, 0.4)
hitfx(w(80), 0.35); cheer(w(83), 1.6, 0.3); hitfx(w(94), 0.35); hitfx(w(95), 0.45); sub(w(97), 0.6, 45, 1.2)
# Tyler
shutter(w(106), 1.0); ping(w(106) + 0.05, 1600, 0.6); squeal(w(110), 0.6, 0.6); hitfx(w(115), 0.4); hum(w(116), w(125), 0.7)
# montage
for i in (125, 128, 137, 142, 148, 151, 160): whoosh(w(i) - 0.05, 0.3, 0.45)
whoosh(w(129), 0.6, 0.5); [beep(w(143) + k * 0.35) for k in range(4)]
sub(w(147), 1.0, 60, 2.0); thud(w(147), 1.2, 70); glass(w(147) + 0.02, 0.3); pop(w(147) + 0.5, 0.6)
for k in range(10): snip(w(152) + k * 0.22, 0.9)
boing(w(162), 0.5)
# rule
wind(w(163), w(184), 0.6); shimmer(w(175), w(178), 0.8); hum(w(178), w(184), 0.9); sub(w(178), 0.5, 40, 0.8)
# Mia setup
pop(w(186), 0.6); ping(w(197), 1760, 0.5); boing(w(206), 0.4)
# last night
clunk(w(216), 1.2); wind(w(216), w(250), 0.5); flick(w(219), 1.0); flick(w(219) + 0.6, 0.7)
hitfx(w(226), 0.35); ting(w(228), 0.6); hum(w(233), w(246), 0.8)
heart(w(243), 1.0); heart(w(244), 1.1); hitfx(w(245), 1.0); glass(w(245) + 0.05, 0.3)
blow(w(248), 1.0); sub(w(248), 0.6, 40, 1.0); flick(w(252), 0.6)
creak(w(256), 1.0, 0.8); hitfx(w(259), 0.5); hitfx(w(276), 0.6)
for k in range(10): bang(w(287) + k * 0.17, 0.8)
creak(w(293), 1.2, 1.0); hitfx(w(299), 0.4); hitfx(w(301), 0.8); [heart(w(302) + k * 0.6, 0.9) for k in range(4)]
for k in range(6): step(w(308) + k * 0.2, 0.9)
rip(w(322) + 0.05, 1.6); whoosh(w(322) + 0.1, 0.5, 1.0); hitfx(w(323), 0.6)
shimmer(w(326), w(337), 1.3); hum(w(326), w(337), 1.0); whoosh(w(332), 1.2, 0.9)
tsc = w(338) - 0.05; scream(tsc, 2.6, 1.4); glass(tsc, 1.0); hitfx(tsc, 1.3); shriek(w(340), 0.6)
scream(w(342), 2.6, 0.7, True); whoosh(w(343), 1.5, 1.0)
pop(w(353), 1.0); glass(w(353), 0.7); sub(w(353), 0.6, 45, 1.2)
shimmer(w(355), w(361), 1.0); thud(w(364), 0.8, 80)
# win
shimmer(w(365), w(378), 1.0); [step(w(371) + k * 0.25, 0.5) for k in range(10)]; cheer(w(374), 2.5, 0.6)
pop(w(381), 0.6); cheer(w(390), 2.0, 0.4); cheer(w(395), D - w(395) if False else w(399) - w(395), 0.9)
for k in range(5): pop(w(395) + k * 0.3, 0.5)
# twist
water(w(399), w(402), 0.4); brushing(w(402), TBR := w(416), 1.0)
ting(w(416) - 0.35, 1.2); brushing(w(418), w(421), 1.0); hitfx(w(420), 0.5); sub(w(422), 0.9, 40, 0.6); hum(w(421), D, 1.2); heart(w(421), 0.8); heart(w(422), 0.9)
write('audio/sfx.wav', sfx)
import subprocess
raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', 'audio/music_raw.wav', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']); m = np.frombuffer(raw, np.float32).astype(np.float64).copy()
tt = np.arange(len(m)) / SR
def duck(a, b, depth, fi=0.15, fo=0.3):
    return 1 - depth * np.clip((tt - a) / fi, 0, 1) * (1 - np.clip((tt - b) / fo, 0, 1))
g = duck(w(243) - 0.2, w(246), 0.6) * duck(w(248), w(250), 0.8) * duck(w(338) - 0.2, w(341), 0.7) * duck(w(416) - 0.3, D, 0.75)
write('audio/music.wav', m * g)
print('sfx ok')
