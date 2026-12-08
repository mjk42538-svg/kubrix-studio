import numpy as np, wave, sys, os, subprocess, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
SR = 44100; DUR = R.DUR; N = int(DUR * SR); t = np.arange(N) / SR
rng = np.random.default_rng(5)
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
beat = 60 / 90
chords = [(220, 261.6, 329.6), (174.6, 220, 261.6), (261.6, 329.6, 392), (196, 246.9, 293.7)]
roots = [55, 43.65, 65.4, 49]
x = 0; i = 0
lift = R.P(6)
while x < DUR:
    c = chords[(i // 8) % 4]; r = roots[(i // 8) % 4]
    put(mus, tone(c[i % 3] * (2 if i % 4 == 3 else 1), 0.6, 0.3), x, 0.12)
    if i % 8 == 0:
        for f in c: put(mus, tone(f / 2, beat * 8, 1.2, (1, .3, .1)), x, 0.06)
    if x > R.P(1) - 0.1:
        if i % 8 in (0, 5): put(mus, kick(0.5, r), x, 0.5)
        if i % 8 == 4: put(mus, clap, x, 0.25 if x > lift else 0.15)
        if x > lift: put(mus, hat, x, 0.08); put(mus, hat, x + beat / 4, 0.05)
    x += beat / 2; i += 1
def boom(d=1.5):
    n = int(d * SR); tt = np.arange(n) / SR; f = 70 * np.exp(-tt * 2.5) + 30
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.6) + 0.4 * noise(d, 0.06)
def pop():
    n = int(0.1 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (700 + 900 * np.exp(-tt * 50)) * tt) * env(n, 0.002, 0.03)
def whoosh(d=0.35):
    x = np.convolve(rng.standard_normal(int(d * SR)), np.ones(60) / 60, 'same'); return x * np.sin(np.pi * np.arange(len(x)) / len(x)) ** 2 * 5
put(sfx, boom(), 0, 0.8); put(sfx, whoosh(0.5), 1.1, 0.5)
for k, p in enumerate(R.PH[1:], 1): put(sfx, whoosh(), p['start'] - 0.15, 0.35)
put(sfx, boom(1.2), R.ws(6), 0.6)                       # red X on JAN 1
for j in range(4): put(sfx, boom(0.8), R.P(2) + j * 0.25, 0.25); put(sfx, hp(noise(0.9, 0.3), 0.7), R.P(2) + j * 0.25 + 0.05, 0.12)  # fireworks
for wi in (25, 27, 29, 69, 71, 72, 112, 113, 133): put(sfx, pop(), R.ws(wi), 0.4)
for d in range(7): put(sfx, hp(noise(0.03, 0.01), 0.9), R.P(4) + d * (R.ws(44) - 0.1 - R.P(4)) / 7, 0.3)  # page flips
put(sfx, boom(1.4), R.ws(44), 0.7); put(sfx, boom(1.2), R.P(5), 0.5)   # QUITTER'S DAY stamp, 2 WEEKS
put(sfx, boom(1.0), R.ws(117), 0.5); put(sfx, boom(1.0), R.ws(142), 0.4)
for k in range(24): put(sfx, pop(), R.ws(91) + k * (R.ws(97) - R.ws(91) + 0.3) / 24, 0.18)   # 24 day dots
for k in range(len('MOTIVATION NEEDS A DATE.')): put(sfx, hp(noise(0.02, 0.004), 0.9), R.P(14) + k * 1.3 / 24, 0.2)
for k in range(len('DISCIPLINE JUST NEEDS TODAY.')): put(sfx, hp(noise(0.02, 0.004), 0.9), R.ws(130) + k * 1.5 / 28, 0.2)
rz = np.linspace(0, 1, int(1.2 * SR)) ** 2; put(sfx, rng.standard_normal(len(rz)) * rz * 0.25, R.P(14) - 1.2, 0.5)
put(sfx, boom(1.5), R.P(14), 0.6); put(sfx, boom(1.2), R.ws(130), 0.5)
put(sfx, pop(), R.ws(146) + 0.4, 0.6)
# duck music under voice
ve = np.convolve(np.abs(voice), np.ones(2205) / 2205, 'same'); duck = 1 - 0.55 * np.clip(ve / 0.05, 0, 1)
mix = voice * 1.25 + mus * duck * 0.8 + sfx * 0.7
mix = np.tanh(mix * 1.05) * 0.92 * np.clip((DUR - t) / 0.3, 0, 1)
with wave.open('out/mix_raw.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32000).astype(np.int16).tobytes())
print('ok')
