# NOMOREEXCUSES 10 Dec — Obsession (Part 2) REFLECTION mix: ducked dark trap bed + mountain SFX
# (wind, sprint footsteps, stamp hits, heartbeat while Obsession burns out, typing, summit lift, ominous drone for the cliffhanger).
import numpy as np, wave, sys, os, subprocess, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
SR = 44100; DUR = R.DUR; N = int(DUR * SR); t = np.arange(N) / SR
rng = np.random.default_rng(10)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'audio/voice.wav', '-ar', str(SR), '-ac', '1', 'audio/voice44.wav'])
v, _ = sf.read('audio/voice44.wav'); voice = np.zeros(N); voice[:min(N, len(v))] = v[:N]
mus = np.zeros(N); sfx = np.zeros(N)
def put(buf, sig, at, g=1.0):
    i = int(max(0, at) * SR); m = min(len(sig), N - i)
    if m > 0: buf[i:i + m] += sig[:m] * g
def env(n, a=0.004, r=0.2):
    e = np.exp(-np.arange(n) / (r * SR)); na = max(1, int(a * SR)); e[:na] *= np.linspace(0, 1, na); return e
def tone(f, d, r=0.5, harm=(1, .5, .25, .12)):
    n = int(d * SR); tt = np.arange(n) / SR
    return sum(g * np.sin(2 * np.pi * f * (k + 1) * tt) for k, g in enumerate(harm)) * env(n, 0.003, r)
def kick(d=0.5, f0=50):
    n = int(d * SR); tt = np.arange(n) / SR; f = f0 + 90 * np.exp(-tt * 30)
    return np.tanh(1.5 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(n, 0.002, 0.3)
def noise(d, r=0.05): n = int(d * SR); return rng.standard_normal(n) * env(n, 0.001, r)
def hp(x, k=0.95): y = np.copy(x); y[1:] = x[1:] - k * x[:-1]; return y
def lp(x, n=40): return np.convolve(x, np.ones(n) / n, 'same')
hat = hp(noise(0.05, 0.012), 0.98); clap = hp(noise(0.2, 0.06), 0.9)
P, ws = R.P, R.ws
beat = 60 / 90
# A minor (Am-F-C-G); after the summit (P29) lift to the relative major feel (C-G-Am-F)
chA = [(220, 261.6, 329.6), (174.6, 220, 261.6), (261.6, 329.6, 392), (196, 246.9, 293.7)]; rtA = [55, 43.65, 65.4, 49]
chB = [(261.6, 329.6, 392), (196, 246.9, 293.7), (220, 261.6, 329.6), (174.6, 220, 261.6)]; rtB = [65.4, 49, 55, 43.65]
x = 0; i = 0
T_LOW0, T_LOW1 = P(20) - 0.1, P(24) - 0.05      # burnout: drop to heartbeat
while x < DUR:
    lift = x > P(29) - 0.1
    ch = chB if lift else chA; rt = rtB if lift else rtA
    c = ch[(i // 8) % 4]; r = rt[(i // 8) % 4]
    quiet = T_LOW0 < x < T_LOW1
    if not quiet:
        put(mus, tone(c[i % 3] * (2 if i % 4 == 3 else 1), 0.6, 0.3), x, 0.12 if not lift else 0.15)
        if i % 8 == 0:
            for f in c: put(mus, tone(f / 2, beat * 8, 1.2, (1, .3, .1)), x, 0.06)
        if x > P(2) - 0.1:
            if i % 8 in (0, 5): put(mus, kick(0.5, r), x, 0.5)
            if i % 8 == 4: put(mus, clap, x, 0.18)
            if x > P(6): put(mus, hat, x, 0.07); put(mus, hat, x + beat / 4, 0.04)
            if R.P(6) < x < R.P(12): put(mus, hat, x + beat / 8, 0.05); put(mus, hat, x + 3 * beat / 8, 0.05)  # flashback = faster hats
    x += beat / 2; i += 1
def boom(d=1.5):
    n = int(d * SR); tt = np.arange(n) / SR; f = 70 * np.exp(-tt * 2.5) + 30
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.6) + 0.4 * noise(d, 0.06)
def pop():
    n = int(0.1 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (700 + 900 * np.exp(-tt * 50)) * tt) * env(n, 0.002, 0.03)
def whoosh(d=0.35):
    x = lp(rng.standard_normal(int(d * SR)), 60); return x * np.sin(np.pi * np.arange(len(x)) / len(x)) ** 2 * 5
def stamp_hit(): return 0.8 * kick(0.3, 55) + hp(noise(0.3, 0.04), 0.7) * 0.5
def heart(at):
    put(sfx, kick(0.3, 45), at, 0.55); put(sfx, kick(0.3, 40), at + 0.22, 0.38)
def tick(): return hp(noise(0.02, 0.004), 0.9)
def drone(d, f=55):
    n = int(d * SR); tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.5 * tt + np.sin(tt * 2)) + 0.3 * np.sin(2 * np.pi * f * 2.02 * tt)
    e = np.clip(tt / 0.6, 0, 1) * np.clip((d - tt) / 0.5, 0, 1); return s * e
# wind bed (all video, stronger at the peak)
wind = lp(rng.standard_normal(N), 300) * 6 * (0.6 + 0.4 * np.sin(t * 0.7) ** 2)
sfx += wind * 0.05
# frame 0: boom + drone under the red eyes
put(sfx, boom(), 0, 0.85); put(sfx, drone(3.0, 49), 0, 0.12); put(sfx, whoosh(0.5), 1.05, 0.5)
for k, p in enumerate(R.PH[1:], 1):
    if not (20 <= k <= 23): put(sfx, whoosh(), p['start'] - 0.15, 0.28)
for j in range(3): put(sfx, pop(), P(1) + 0.45 + 0.35 * j, 0.35)            # guess comments pop in
put(sfx, whoosh(0.6), P(2), 0.5); put(sfx, stamp_hit(), ws(31) - 0.1, 0.5)   # Part 1 card + DAY 365
put(sfx, drone(1.6, 49), P(3), 0.18)                                         # "someone was already up there"
t0, t1 = ws(39) + 0.3, ws(41) + 0.25
for j in range(9): put(sfx, tick(), t0 + j * (t1 - t0) / 9, 0.3)              # O-B-S-E-S-S-I-O-N typed
put(sfx, boom(1.8), t1, 0.9); put(sfx, stamp_hit(), t1 + 0.35, 0.5)          # reveal + YOU WERE RIGHT
# flashback sprint: fast footsteps
fx = P(6) + 0.2
while fx < P(12) - 0.7:
    put(sfx, hp(noise(0.05, 0.015), 0.5), fx, 0.25); fx += 0.13
for kk in (7, 8, 9): put(sfx, stamp_hit(), P(kk), 0.6)
put(sfx, boom(1.2), ws(58) - 0.05, 0.6)                                      # JUST... MORE.
put(sfx, pop(), P(12) - 0.1, 0.4); put(sfx, boom(1.0), ws(75) - 0.1, 0.35)
for j in range(len('WHAT NOBODY TELLS YOU')): put(sfx, tick(), P(15) + j * 0.9 / 21, 0.18)
for j in range(len('ABOUT OBSESSION:')): put(sfx, tick(), P(15) + 0.9 + j * 0.7 / 16, 0.18)
put(sfx, pop(), P(16), 0.45); put(sfx, pop(), P(17), 0.45)
# energy draining: descending tone, then heartbeat during the burnout (DAY 40/50/60)
n = int(2.5 * SR); tt = np.arange(n) / SR
put(sfx, np.sin(2 * np.pi * np.cumsum(600 * np.exp(-tt * 0.8)) / SR) * env(n, 0.01, 1.5), ws(93), 0.08)
hb = T_LOW0
while hb < T_LOW1 - 0.2:
    heart(hb); hb += 0.95 if hb < P(22) else 1.25                           # slows down as he burns out
for kk in (20, 21, 22): put(sfx, boom(1.0), P(kk), 0.35)
put(sfx, stamp_hit(), ws(124), 0.7)                                          # BURNED OUT
# discipline climbing: steady rope creaks + stamps + streak dots
for kk in (26, 27): put(sfx, stamp_hit(), P(kk), 0.5)
for j in range(30): put(sfx, pop(), P(28) + j * 1.0 / 30, 0.12)
rz = np.linspace(0, 1, int(1.2 * SR)) ** 2; put(sfx, rng.standard_normal(len(rz)) * rz * 0.22, P(29) - 1.2, 0.5)
put(sfx, boom(1.8), P(29), 0.9)                                              # summit
for j in range(len('OBSESSION GETS YOU TO THE TOP FIRST.')): put(sfx, tick(), P(29) + j * 1.3 / 36, 0.16)
for j in range(len('DISCIPLINE IS STILL THERE A YEAR LATER.')): put(sfx, tick(), P(30) + j * 1.5 / 39, 0.16)
put(sfx, pop(), ws(161), 0.5); put(sfx, pop(), ws(163), 0.5)                 # poll buttons
put(sfx, pop(), ws(168) + 0.4, 0.6)                                          # follow tap
put(sfx, whoosh(0.9), ws(171), 0.5); put(sfx, drone(DUR - ws(171), 41), ws(171) + 0.3, 0.2)   # new climber
put(sfx, boom(1.4), P(35), 0.5)
ve = np.convolve(np.abs(voice), np.ones(2205) / 2205, 'same'); duck = 1 - 0.55 * np.clip(ve / 0.05, 0, 1)
mix = voice * 1.25 + mus * duck * 0.8 + sfx * 0.7
mix = np.tanh(mix * 1.05) * 0.92 * np.clip((DUR - t) / 0.3, 0, 1)
os.makedirs('out', exist_ok=True)
with wave.open('out/mix_raw.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32000).astype(np.int16).tobytes())
print('ok')
