# NOMOREEXCUSES 9 Dec — ring REFLECTION mix: ducked dark trap bed + boxing-ring SFX (bells, punches, alarm, K.O. hits).
import numpy as np, wave, sys, os, subprocess, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
SR = 44100; DUR = R.DUR; N = int(DUR * SR); t = np.arange(N) / SR
rng = np.random.default_rng(9)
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
hat = hp(noise(0.05, 0.012), 0.98); clap = hp(noise(0.2, 0.06), 0.9)
beat = 60 / 92
chords = [(220, 261.6, 329.6), (174.6, 220, 261.6), (261.6, 329.6, 392), (196, 246.9, 293.7)]
roots = [55, 43.65, 65.4, 49]
x = 0; i = 0
T_UP = R.T_UP
while x < DUR:
    c = chords[(i // 8) % 4]; r = roots[(i // 8) % 4]
    quiet = R.P(32) - 0.1 < x < T_UP          # countdown: drop to heartbeat
    if not quiet:
        put(mus, tone(c[i % 3] * (2 if i % 4 == 3 else 1), 0.6, 0.3), x, 0.12 if x < T_UP else 0.16)
        if i % 8 == 0:
            for f in c: put(mus, tone(f / 2, beat * 8, 1.2, (1, .3, .1)), x, 0.06)
        if x > R.P(2) - 0.1:
            if i % 8 in (0, 5): put(mus, kick(0.5, r), x, 0.5)
            if i % 8 == 4: put(mus, clap, x, 0.22 if x > T_UP else 0.15)
            if x > R.P(6): put(mus, hat, x, 0.07); put(mus, hat, x + beat / 4, 0.04)
    x += beat / 2; i += 1
def boom(d=1.5):
    n = int(d * SR); tt = np.arange(n) / SR; f = 70 * np.exp(-tt * 2.5) + 30
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.6) + 0.4 * noise(d, 0.06)
def pop():
    n = int(0.1 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (700 + 900 * np.exp(-tt * 50)) * tt) * env(n, 0.002, 0.03)
def whoosh(d=0.35):
    x = np.convolve(rng.standard_normal(int(d * SR)), np.ones(60) / 60, 'same'); return x * np.sin(np.pi * np.arange(len(x)) / len(x)) ** 2 * 5
def bell(d=2.0, f=1180):   # boxing ring bell: inharmonic partials, long ring
    n = int(d * SR); tt = np.arange(n) / SR
    return sum(g * np.sin(2 * np.pi * f * m * tt) for m, g in ((1, 1), (2.76, .5), (5.4, .25), (8.9, .12))) * env(n, 0.001, 0.7)
def ding3(at, g=0.35):
    for j in range(3): put(sfx, bell(1.6), at + j * 0.18, g)
def alarm(at, d=1.0, g=0.25):
    n = int(d * SR); tt = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * 2200 * tt)) * (np.sin(2 * np.pi * 8 * tt) > 0) * 0.5
    put(sfx, s * np.clip((d - tt) / 0.05, 0, 1), at, g)
def punch():
    return 0.8 * kick(0.25, 60) + hp(noise(0.25, 0.03), 0.6) * 0.6
def heart(at):
    put(sfx, kick(0.3, 45), at, 0.5); put(sfx, kick(0.3, 40), at + 0.22, 0.35)
put(sfx, boom(), 0, 0.8); alarm(0.05, 1.0, 0.18); put(sfx, whoosh(0.5), 1.1, 0.5)
for k, p in enumerate(R.PH[1:], 1):
    if k < 32 or k > 37: put(sfx, whoosh(), p['start'] - 0.15, 0.3)
ding3(R.P(2) + 0.05, 0.3)                                       # five fighters climb in
for j in range(5): put(sfx, pop(), R.P(2) + 0.25 * j, 0.3)
put(sfx, boom(1.2), R.ws(31), 0.5)                               # "is you" — the prize
for j in range(5): put(sfx, pop(), R.P(5) + 0.1 * j, 0.25)       # bracket rows
for k in (6, 11, 15, 22):                                        # fighter cards: bell + punch
    put(sfx, bell(1.4), R.P(k), 0.3); put(sfx, punch(), R.P(k) + 0.6, 0.5)
fl0, fl1 = R.ws(48), R.ws(51)
for j in range(3): put(sfx, pop(), fl0 + j * (fl1 - fl0) / 3, 0.4)   # snooze presses
put(sfx, boom(1.4), R.ws(57) + 0.05, 0.6)                        # LATE stamp
for j in range(5): put(sfx, pop(), R.P(14) + 0.35 * j, 0.25)     # feed bubbles
put(sfx, boom(1.0), R.ws(75) - 0.05, 0.4)                        # YOUR LIFE crossed
put(sfx, pop(), R.P(20), 0.4); put(sfx, pop(), R.ws(93), 0.4)
put(sfx, boom(1.3), R.ws(118) - 0.2, 0.5)                        # MOST WINS belt
put(sfx, pop(), R.ws(135), 0.4)                                  # FEET -> FLOOR
for k in range(32, 37):                                          # countdown: heartbeat + tick
    heart(R.P(k)); put(sfx, hp(noise(0.03, 0.01), 0.9), R.P(k), 0.4)
rz = np.linspace(0, 1, int(1.0 * SR)) ** 2; put(sfx, rng.standard_normal(len(rz)) * rz * 0.25, T_UP - 1.0, 0.5)
put(sfx, boom(1.8), T_UP, 0.9); ding3(T_UP + 0.05, 0.4)          # UP!
for j in range(4): put(sfx, punch(), T_UP + 0.12 * j, 0.55)      # 4 K.O.s
for j in range(len("THE MORNING DOESN'T GO TO THE STRONGEST.")): put(sfx, hp(noise(0.02, 0.004), 0.9), R.P(39) + j * 1.4 / 40, 0.18)
for j in range(len('IT GOES TO WHOEVER MOVES FIRST.')): put(sfx, hp(noise(0.02, 0.004), 0.9), R.P(40) + j * 1.2 / 30, 0.18)
put(sfx, boom(1.5), R.ws(173), 0.6); put(sfx, bell(2.0, 1400), R.ws(173), 0.25)   # YOU reveal
for j in range(5): put(sfx, pop(), R.P(43) + 0.08 * j, 0.25)
put(sfx, pop(), R.ws(183) + 0.4, 0.6)                            # follow tap
put(sfx, bell(1.4), R.ws(191), 0.3)                              # "bell rings"
alarm(R.P(46) + 0.1, DUR - R.P(46) - 0.1, 0.12)                  # loop: alarm again
ve = np.convolve(np.abs(voice), np.ones(2205) / 2205, 'same'); duck = 1 - 0.55 * np.clip(ve / 0.05, 0, 1)
mix = voice * 1.25 + mus * duck * 0.8 + sfx * 0.7
mix = np.tanh(mix * 1.05) * 0.92 * np.clip((DUR - t) / 0.3, 0, 1)
with wave.open('out/mix_raw.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32000).astype(np.int16).tobytes())
print('ok')
