# Music + sound design for "Who's still burning?" (no narration; music-driven like the user's refs).
# Dark minor trap beat (Am-F-C-G piano, 808, claps, hats) -> drops to heartbeat in the dark test -> riser -> boom + major lift at DAY 365.
import numpy as np, wave, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
SR = 44100; DUR = R.DUR
N = int(DUR * SR); t = np.arange(N) / SR
rng = np.random.default_rng(3)
mus = np.zeros(N); sfx = np.zeros(N)
def put(buf, sig, at, g=1.0):
    i = int(max(0, at) * SR); m = min(len(sig), N - i)
    if m > 0: buf[i:i + m] += sig[:m] * g
def env(n, a=0.004, r=0.2):
    e = np.exp(-np.arange(n) / (r * SR)); na = max(1, int(a * SR)); e[:na] *= np.linspace(0, 1, na); return e
def tone(f, d, r=0.5, harm=(1, .5, .25, .12)):
    n = int(d * SR); tt = np.arange(n) / SR
    return sum(g * np.sin(2 * np.pi * f * (k + 1) * tt) for k, g in enumerate(harm)) * env(n, 0.003, r)
def kick808(d=0.6, f0=55):
    n = int(d * SR); tt = np.arange(n) / SR
    f = f0 + 90 * np.exp(-tt * 30)
    return np.tanh(1.6 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(n, 0.002, 0.35)
def noise(d, r=0.05, a=0.001):
    n = int(d * SR); return rng.standard_normal(n) * env(n, a, r)
def hp(x, k=0.95):
    y = np.copy(x); y[1:] = x[1:] - k * x[:-1]; return y
def lp(x, k=0.1):
    y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)): acc += k * (x[i] - acc); y[i] = acc
    return y
clap = hp(noise(0.2, 0.06), 0.9); hat = hp(noise(0.05, 0.012), 0.98)

BPM = 140; beat = 60 / BPM; bar = beat * 4
chords = [(220, 261.6, 329.6), (174.6, 220, 261.6), (261.6, 329.6, 392), (196, 246.9, 293.7)]  # Am F C G
roots = [55, 43.65, 65.4, 49]
major = [(220, 277.2, 329.6), (293.7, 370, 440), (329.6, 415.3, 493.9), (220, 277.2, 329.6)]       # A D E A lift
def section(t0, t1, ch, rt, full=True, hats=True):
    x = t0; i = 0
    while x < t1 - 0.01:
        c = ch[(i // 8) % 4]; r = rt[(i // 8) % 4] if rt else None
        # piano arpeggio 8ths
        put(mus, tone(c[i % 3] * (2 if i % 4 == 3 else 1), 0.5, 0.25), x, 0.16)
        if i % 8 == 0:
            for f in c: put(mus, tone(f / 2, bar * 2, 0.9, (1, .3, .1)), x, 0.07)
        if full:
            if i % 8 in (0, 3, 6) and r: put(mus, kick808(0.6, r), x, 0.55)
            if i % 8 == 4: put(mus, clap, x, 0.35)
        if hats: put(mus, hat, x, 0.12); put(mus, hat, x + beat / 4, 0.06)
        x += beat / 2; i += 1
section(0.0, 1.6, chords, None, full=False, hats=False)
section(1.6, R.T_DARK0, chords, roots)
# dark test: heartbeat + drone
hb = R.T_DARK0
while hb < R.T_DARK1:
    put(mus, kick808(0.4, 45), hb, 0.6); put(mus, kick808(0.4, 45), hb + 0.22, 0.35); hb += 0.85
m = (t > R.T_DARK0) & (t < R.T_DARK1)
mus[m] += 0.12 * np.sin(2 * np.pi * 55 * t[m]) * np.clip((t[m] - R.T_DARK0) / 0.5, 0, 1)
# build 20.6 -> 24: arps + accelerating hats + riser
section(R.T_DARK1, R.T_365, chords, roots, full=False)
x = R.T_DARK1; sp = 0.25
while x < R.T_365 - 0.05:
    put(mus, hat, x, 0.15); x += sp; sp = max(0.05, sp * 0.93)
n = int((R.T_365 - R.T_DARK1) * SR); tt = np.arange(n) / SR
riser = rng.standard_normal(n) * (tt / tt[-1]) ** 2 * 0.25 + 0.15 * np.sin(2 * np.pi * (200 + 600 * (tt / tt[-1]) ** 2) * tt) * (tt / tt[-1])
put(sfx, hp(riser, 0.6), R.T_DARK1)
# 365 lift
section(R.T_365, DUR, major, [55, 73.4, 82.4, 55])
# ---- sfx
def boom(d=2.0):
    n = int(d * SR); tt = np.arange(n) / SR
    f = 70 * np.exp(-tt * 2.5) + 30
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.7) + 0.5 * noise(d, 0.08)
def whoosh(d=0.5):
    x = lp(rng.standard_normal(int(d * SR)), 0.08); return x * np.sin(np.pi * np.arange(len(x)) / len(x)) ** 2 * 4
def hiss(d=0.9):
    return hp(noise(d, 0.35, 0.01), 0.97) * 0.6
def pop():
    n = int(0.1 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (700 + 900 * np.exp(-tt * 50)) * tt) * env(n, 0.002, 0.03)
def click(): return hp(noise(0.02, 0.004), 0.9)
put(sfx, boom(), 0.0, 0.9); put(sfx, whoosh(0.6), 0.0, 0.5)
fire = lp(rng.standard_normal(N), 0.05) * 1.5 * np.clip(1 - (t - R.T_HYPE_OUT + 0.5) / 0.5, 0, 1) * (t < R.T_HYPE_OUT)
sfx += fire * (0.6 + 0.4 * np.abs(np.sin(t * 7)))
put(sfx, whoosh(0.4), 1.05, 0.6)                    # cover -> header
for at in (R.T_HYPE_OUT - 0.3, R.T_MOT_OUT - 0.2, R.T_EGO_OUT - 0.1, R.T_TAL_OUT - 0.4): put(sfx, hiss(), at, 0.7)
for at in (R.T_HYPE_OUT, R.T_MOT_OUT, R.T_EGO_OUT): put(sfx, boom(0.8), at, 0.45)   # elimination thump
for at in (1.7, R.T_HYPE_OUT + 0.1, R.T_MOT_OUT + 0.2, R.T_WIND - 1.5, R.T_EGO_OUT + 0.2, R.T_SLEEP - 0.1, R.T_365 + 0.6):
    put(sfx, pop(), at, 0.35)
rain = hp(rng.standard_normal(N), 0.7) * 0.18
rm = np.clip((t - R.T_RAIN0 + 0.3) / 0.4, 0, 1) * np.clip((R.T_RAIN1 + 0.4 - t) / 0.4, 0, 1)
sfx += rain * rm
wind = lp(rng.standard_normal(N), 0.02) * 3.0
wm = np.clip((t - R.T_WIND + 0.4) / 0.3, 0, 1) * np.clip((R.T_EGO_OUT + 1.0 - t) / 0.4, 0, 1) * (0.6 + 0.4 * np.sin(t * 5))
sfx += wind * wm
# counter ticks on each new day (min gap 70 ms)
last = -1; lt = -1
for f in range(int(R.T_365 * 30) + 1):
    tt_ = f / 30; d = R.day_at(tt_)
    if d != last and tt_ - lt > 0.07 and tt_ > 1.5: put(sfx, click(), tt_, 0.25); lt = tt_
    last = d
put(sfx, boom(2.5), R.T_365, 1.0); put(sfx, whoosh(0.8), R.T_365 - 0.4, 0.6)
for line_t, L in ((R.T_L1, 28), (R.T_L2, 29)):
    for k in range(L): put(sfx, click(), line_t + k * 0.9 / L, 0.2)
put(sfx, boom(1.0), R.T_ASK, 0.5)
mix = mus * 0.9 + sfx
mix = np.tanh(mix * 1.1) * 0.9
fade = np.clip((DUR - t) / 0.5, 0, 1); mix *= fade
pcm = (np.clip(mix, -1, 1) * 32000).astype(np.int16)
with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out/mix_raw.wav'), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok')
