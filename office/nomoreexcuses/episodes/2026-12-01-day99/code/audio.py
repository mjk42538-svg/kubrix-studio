# Sound design for the "Quit on Day 99" Short: dark drone + heartbeat bed that builds to the wall break, hammer thuds synced
# to every swing, counter ticks, stamps, a riser into the x-ray, a crash + gold chord on "everything", chimes on the key / +1 DAY.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, wave, subprocess
import render as R
SR = 44100
ws = R.ws; P = R.PS
DUR = R.DUR + 0.6
N = int(DUR * SR); t = np.arange(N) / SR
rng = np.random.default_rng(9)

def env(n, a=0.005, r=0.2):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    e *= np.exp(-np.arange(n) / (r * SR)); return e

music = np.zeros(N)
for f, g in [(55, .5), (82.4, .3), (110, .25), (130.8, .12), (164.8, .08)]:
    music += g * np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 0.07 * t))
music *= 0.35 + 0.25 * np.sin(2 * np.pi * 0.05 * t) ** 2
def kick(at, g=1.0):
    n = int(0.35 * SR); tt = np.arange(n) / SR
    f = 120 * np.exp(-tt * 18) + 45
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9) * g
    i = int(at * SR); m = min(n, N - i)
    if m > 0: music[i:i + m] += s[:m]
bt = P[1]
while bt < R.T_QUIT - 0.3:          # heartbeat speeds up from day 1 to day 98
    rate = np.interp(bt, [P[1], R.T_QUIT], [0.9, 0.55])
    kick(bt, 0.7); kick(bt + 0.2, 0.4); bt += rate
m = (t > R.T_BOOM) & (t < R.T_ASK)  # gold chord after the break
for f in (220, 277.2, 329.6, 440):
    music[m] += 0.18 * np.sin(2 * np.pi * f * t[m]) * np.clip((t[m] - R.T_BOOM) / 0.4, 0, 1)
bt = R.T_BACK
while bt < R.DUR:                   # driving pulse for the comeback + loop
    kick(bt, 0.8); bt += 0.48
qm = (t > R.T_QUIT - 0.1) & (t < R.T_XRAY)
music[qm] *= 0.25                   # near-silence when he quits

sfx = np.zeros(N)
def add(sig, at, g=1.0):
    i = int(max(0, at) * SR); m = min(len(sig), N - i)
    if m > 0: sfx[i:i + m] += sig[:m] * g
def whoosh(d=0.45):
    n = int(d * SR); x = rng.standard_normal(n)
    out = np.zeros(n); cs = np.cumsum(np.insert(x, 0, 0))
    for j in range(n):
        k = int(40 - 34 * (j / n)) + 2; a = max(0, j - k); out[j] = (cs[j + 1] - cs[a]) / (j + 1 - a)
    return out * np.sin(np.pi * np.arange(n) / n) ** 2 * 3
def pop(f=880):
    n = int(0.12 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (f + 600 * np.exp(-tt * 40)) * tt) * env(n, 0.002, 0.03)
def tick():
    n = int(0.03 * SR); return rng.standard_normal(n) * env(n, 0.001, 0.006) * 0.8
def boom(d=1.4):
    n = int(d * SR); tt = np.arange(n) / SR
    f = 90 * np.exp(-tt * 3) + 32
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.003, 0.5) + 0.3 * rng.standard_normal(n) * env(n, 0.001, 0.05)
def thud():
    n = int(0.3 * SR); tt = np.arange(n) / SR
    f = 160 * np.exp(-tt * 30) + 50
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.08) + 0.5 * rng.standard_normal(n) * env(n, 0.001, 0.015)
def crash(d=1.8):
    n = int(d * SR); x = rng.standard_normal(n)
    return x * env(n, 0.002, 0.35) + np.convolve(x, np.ones(60) / 60, 'same') * 3 * env(n, 0.002, 0.6)
def riser(d=1.2):
    n = int(d * SR); tt = np.arange(n) / SR
    f = 200 + 900 * (tt / d) ** 2
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * (tt / d) ** 2 * 0.6 + rng.standard_normal(n) * (tt / d) ** 3 * 0.3
def chime(f=1320):
    n = int(1.0 * SR); tt = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * k * tt) / k for k in (1, 2, 3)) * env(n, 0.002, 0.25) * 0.6

TH = thud()
for im in R.impacts(0.0, R.DUR):    # hammer impacts while swinging
    if R.swinging(im): add(TH, im, 0.55 if (im < R.T_START or im > R.T_BACK) else 0.4)
add(boom(1.2), 0.0, 1.0)            # frame-0 hit
WH = whoosh()
for at in (R.T_START, R.T_XRAY, R.T_GRAPH, R.T_RENT, R.T_ASK, R.T_BACK, R.T_LOOP):
    add(WH, at - 0.3, 0.5)
prev = None                         # one tick per day on the counter
for k in range(int(R.T_START * 30), int(R.T_QUIT * 30)):
    d = R.day_at(k / 30)
    if d != prev and prev is not None: add(tick(), k / 30, 0.35)
    prev = d
for i in (14, 17, 27, 37): add(pop(300), ws(i) - 0.05, 0.4)          # "zero"
for k in range(3): add(pop(900 + 120 * k), ws(20) + k * 0.15, 0.25)   # ha ha
add(pop(500), ws(28) - 0.2, 0.4); add(pop(700), ws(30) - 0.1, 0.3)   # comfort
add(boom(0.9), P[13] - 0.1, 0.5)                                     # 98 days
add(boom(1.6), R.T_QUIT - 0.05, 1.0); add(thud(), R.T_QUIT - 0.2, 0.7)  # QUIT stamp + hammer drop
add(riser(1.3), R.T_XRAY - 1.2, 0.5); add(boom(1.0), R.T_XRAY, 0.6)
add(boom(0.6), ws(57) - 0.1, 0.6)                                    # one day thick
for wi in (62, 63, 64, 65): add(pop(650), ws(wi) - 0.1, 0.3)
for wi in (66, 67, 68): add(pop(260), ws(wi) - 0.05, 0.5)
add(riser(0.9), R.T_BOOM - 0.85, 0.6)
add(crash(), R.T_BOOM, 0.9); add(boom(1.8), R.T_BOOM, 1.0)           # EVERYTHING
for k in range(6): add(pop(1000 + 60 * k), ws(79) + k * 0.12, 0.2)   # receipt lines
add(chime(1320), ws(90) - 0.2, 0.6)                                  # the key
add(pop(600), ws(99) - 0.1, 0.4)                                     # comment your day
add(chime(1760), ws(106) - 0.1, 0.5); add(tick(), ws(110), 0.8)      # +1 DAY

def read(fn):
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', fn, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'])
    return np.frombuffer(raw, np.int16).astype(np.float64) / 32768
v = read('/home/claude/nme/audio/voice_t.wav'); vv = np.zeros(N); vv[:min(N, len(v))] = v[:N]
vv /= np.abs(vv).max() + 1e-9; vv *= 0.89
ve = np.convolve(np.abs(vv), np.ones(2205) / 2205, 'same'); duck = 1 - 0.5 * np.clip(ve / 0.08, 0, 1)
music = music / (np.abs(music).max() + 1e-9) * 0.18 * duck
sfx = sfx / (np.abs(sfx).max() + 1e-9) * 0.45
mix = vv + music + sfx
mix /= max(1.0, np.abs(mix).max() / 0.97)
mix[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR))
with wave.open('/home/claude/nme/audio/mix.wav', 'wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype(np.int16).tobytes())
print('ok', DUR)
