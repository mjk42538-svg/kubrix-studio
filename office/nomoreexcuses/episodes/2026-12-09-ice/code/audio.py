# Music + sound design for "Who makes it across the ice?" (9 Dec), focus #6 SOUND PUNCH (no narration; music-driven like the user's refs).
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

def boom(d=2.0):
    n = int(d * SR); tt = np.arange(n) / SR
    f = 70 * np.exp(-tt * 2.5) + 30
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.7) + 0.5 * noise(d, 0.08)
def whoosh(d=0.5):
    x = lp(rng.standard_normal(int(d * SR)), 0.08); return x * np.sin(np.pi * np.arange(len(x)) / len(x)) ** 2 * 4
def pop():
    n = int(0.1 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (700 + 900 * np.exp(-tt * 50)) * tt) * env(n, 0.002, 0.03)
def click(): return hp(noise(0.02, 0.004), 0.9)
def thunder(d=1.6): return lp(rng.standard_normal(int(d * SR)), 0.03) * env(int(d * SR), 0.01, 0.5) * 5
def slide(d=1.0):
    n = int(d * SR); tt = np.arange(n) / SR
    return hp(rng.standard_normal(n), 0.8) * 0.25 * np.sin(np.pi * tt / d)
def crack(d=0.5, seed=0):
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n)
    for k in range(18):   # a burst of sharp ice snaps
        i = int(r.uniform(0, 0.6) * n * (k / 18) ** 0.7); m = int(r.uniform(0.004, 0.02) * SR)
        if i + m < n: x[i:i + m] += r.standard_normal(m) * np.exp(-np.arange(m) / (0.003 * SR)) * r.uniform(0.5, 1.2)
    return hp(x, 0.7) * 1.6
def splash_s(d=1.2):
    n = int(d * SR); tt = np.arange(n) / SR
    return lp(rng.standard_normal(n), 0.25) * np.exp(-tt * 3) * np.clip(tt / 0.02, 0, 1) * 3 + 0.4 * np.sin(2 * np.pi * (300 - 200 * tt) * tt) * np.exp(-tt * 8)
def tap(): 
    n = int(0.08 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1800 * tt) * 0.5 + hp(rng.standard_normal(n), 0.8)) * np.exp(-tt * 70)
def hit():
    k_ = kick808(0.35, 60) * 0.8; k_[:len(clap)] += clap * 0.5; return k_
# ---- music: intro -> trap section -> low point (heartbeat + wind) -> build -> major lift -> outro
section(0.0, R.T_GO, chords, None, full=False, hats=False)
section(R.T_GO, R.T_LOW0, chords, roots)
hb = R.T_LOW0
while hb < R.T_TURN0:
    put(mus, kick808(0.4, 45), hb, 0.7); put(mus, kick808(0.4, 45), hb + 0.22, 0.4); hb += 0.8
m = (t > R.T_LOW0) & (t < R.T_TURN1)
mus[m] += 0.12 * np.sin(2 * np.pi * 55 * t[m]) * np.clip((t[m] - R.T_LOW0) / 0.5, 0, 1)
section(R.T_TURN1, R.T_SHORE, chords, roots, full=True)
x = R.T_TURN1; sp = 0.25
while x < R.T_SHORE - 0.05:
    put(mus, hat, x, 0.15); x += sp; sp = max(0.05, sp * 0.93)
n = int((R.T_SHORE - R.T_TURN1) * SR); tt = np.arange(n) / SR
riser = rng.standard_normal(n) * (tt / tt[-1]) ** 2 * 0.25 + 0.15 * np.sin(2 * np.pi * (200 + 600 * (tt / tt[-1]) ** 2) * tt) * (tt / tt[-1])
put(sfx, hp(riser, 0.6), R.T_TURN1)
section(R.T_SHORE, DUR, major, [55, 73.4, 82.4, 55])
# ---- sfx (focus #6: every event gets a hit)
put(sfx, boom(), 0.0, 1.0); put(sfx, crack(0.5, 1), 0.05, 0.6); put(sfx, whoosh(0.4), 1.0, 0.6)
put(sfx, hit(), R.T_GO, 0.7)
for at in (R.T_GO + 0.1, 1.6, 4.0, R.T_EGO_JUMP - 0.8, R.T_SELFIE + 0.2, R.T_TAL_FALL + 0.6): put(sfx, pop(), at, 0.4)
put(sfx, crack(0.4, 2), R.T_HYPE_CRACK, 0.9); put(sfx, splash_s(), R.T_HYPE_FALL, 0.8); put(sfx, boom(0.8), R.T_HYPE_FALL, 0.5)
put(sfx, whoosh(0.6), R.T_EGO_JUMP, 0.6); put(sfx, crack(0.5, 3), R.T_EGO_FALL, 1.0); put(sfx, splash_s(), R.T_EGO_FALL + 0.1, 0.8); put(sfx, boom(0.9), R.T_EGO_FALL, 0.6)
for k in range(6): put(sfx, hp(noise(0.03, 0.01), 0.95), R.T_SELFIE + 0.3 + k * 0.33, 0.35)   # camera shutters
for at in (R.T_TAL_CRACK, R.T_TAL_CRACK + 0.5, R.T_TAL_CRACK + 0.9): put(sfx, crack(0.3, int(at * 10)), at, 0.7)
put(sfx, splash_s(), R.T_TAL_FALL, 0.9); put(sfx, boom(1.0), R.T_TAL_FALL, 0.7)
for tp in R.TAPS: put(sfx, tap(), tp, 0.35)
for at in (13.3, 14.1, 15.0, 16.4, 17.4): put(sfx, crack(0.4, int(at * 7)), at, 0.75); put(sfx, boom(0.5), at, 0.25)
for at in (13.4, 14.4, 15.4, 16.6, 17.6): put(sfx, whoosh(0.4), at, 0.4)
wind = lp(rng.standard_normal(N), 0.05) * 1.2
wm = np.clip((t - R.T_LOW0) / 0.6, 0, 1) * np.clip((R.T_TURN1 + 0.3 - t) / 0.5, 0, 1)
sfx += wind * wm * (0.6 + 0.4 * np.sin(2 * np.pi * 0.4 * t))
last = -1; lt = -1
for f in range(int(R.T_SHORE * 30) + 1):
    tt_ = f / 30; d = R.day_at(tt_)
    if d != last and tt_ - lt > 0.07 and tt_ > 1.4: put(sfx, click(), tt_, 0.3); lt = tt_
    last = d
for line_t, L, dd in ((R.T_TURN0, 18, 0.7), (R.T_TURN0 + 0.85, 21, 0.8), (R.T_L1, 24, 0.9), (R.T_L2, 24, 0.9)):
    for k in range(L): put(sfx, click(), line_t + k * dd / L, 0.25)
put(sfx, boom(2.5), R.T_SHORE, 1.0); put(sfx, whoosh(0.8), R.T_SHORE - 0.4, 0.6); put(sfx, hit(), R.T_SHORE + 0.3, 0.6)
put(sfx, boom(1.5), R.T_ASK, 0.7)
for i in range(5): put(sfx, hit() if i == 4 else pop(), R.T_ASK + 0.5 + i * 0.3, 0.5)
mix = mus * 0.9 + sfx
mix = np.tanh(mix * 1.15) * 0.9
fade = np.clip((DUR - t) / 0.5, 0, 1); mix *= fade
pcm = (np.clip(mix, -1, 1) * 32000).astype(np.int16)
with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out/mix_raw.wav'), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok')
