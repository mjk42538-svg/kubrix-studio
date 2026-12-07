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
tHic = e(158) + 0.5; tScrape = w(82) + 0.1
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

# HOOK
hitfx(0.04, 1.3); hum(0.1, w(16) - 0.1, 1.2); [click(0.6 + k * 0.23, 0.8) for k in range(10)]; hitfx(w(13), 0.6)
wind(0, w(42), 1.0); wind(w(75), w(111), 1.0)
whoosh(w(16) - 0.07, 0.4, 0.6); whoosh(w(19) - 0.07, 0.4, 0.5)
for k in range(12): click(w(19) + 0.3 + k * 0.31, 0.5)
hum(w(28), w(42), 0.9); hitfx(w(36), 0.5)
whoosh(w(42) - 0.07); thud(w(48) - 0.05, 0.4); thud(w(54) - 0.05, 0.4)
rip(w(68)); thud(w(68), 0.5)
# Henderson
scrape(tScrape, 0.8, 1.2); scrape(tScrape + 0.9, 0.8, 1.1)
hitfx(w(86), 1.1); hum(w(85), w(99), 1.2); [click(w(87) + k * 0.27, 0.7) for k in range(18)]
sub(w(94), 0.8, 45, 1.0)
# Mia + rule
hiccup(w(126) + 0.1, 0.9)
# blackout
clunk(w(130) + 0.05, 1.0)
for i in (146, 147, 148): click(w(i), 1.6); click(w(i) + 0.06, 1.0)
for k in range(10): click(w(149) + k * 0.33, 0.6)
hum(w(141), tHic, 0.8)
# climax
hiccup(tHic, 1.5); hitfx(tHic + 0.12, 1.6); shriek(tHic + 0.15, 1.0); hum(tHic, T['duration'], 1.6)
for k in range(14): click(tHic + 0.3 + k * 0.16, 0.8)
write('audio/sfx.wav', sfx)
# music: duck to near-silence for the "And then..." pause, back in after the hit
import subprocess
raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', 'audio/music_raw.wav', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']); m = np.frombuffer(raw, np.float32).astype(np.float64).copy()
tt = np.arange(len(m)) / SR; g = 1 - 0.9 * np.clip((tt - e(156)) / 0.4, 0, 1) * (1 - np.clip((tt - tHic - 0.1) / 0.3, 0, 1))
g *= 1 - 0.6 * np.clip((tt - (w(130))) / 0.1, 0, 1) * (1 - np.clip((tt - w(131) - 0.6) / 0.4, 0, 1))
write('audio/music.wav', m * g)
print('sfx ok', round(tHic, 2))
