# Sound design for TrazoMental 'El golpe 101': dark drone + heartbeat pulse, whooshes on scene cuts,
# pops on element entrances, ticks on counters, booms on MONDAY / TODAY / NEVER.
import numpy as np, json, wave, subprocess
SR = 44100
D = json.load(open('work/timing.json')); W = D['words']; P = [p['start'] for p in D['phrases']]
ws = lambda i: W[i]['s']
DUR = D['duration'] + 0.6
N = int(DUR * SR); t = np.arange(N) / SR
rng = np.random.default_rng(7)

def env(n, a=0.005, r=0.2):
    e = np.ones(n); na = int(a * SR); e[:na] = np.linspace(0, 1, na)
    e *= np.exp(-np.arange(n) / (r * SR)); return e

music = np.zeros(N)
# drone (A minor), slow swell
for f, g in [(55, .5), (82.4, .3), (110, .25), (130.8, .12), (164.8, .08)]:
    music += g * np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 0.07 * t))
music *= 0.35 + 0.25 * np.sin(2 * np.pi * 0.05 * t) ** 2
# heartbeat from the math section, faster in the rule section
def kick(at, g=1.0):
    n = int(0.35 * SR); tt = np.arange(n) / SR
    f = 120 * np.exp(-tt * 18) + 45
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9) * g
    i = int(at * SR); m = min(n, N - i)
    if m > 0: music[i:i + m] += s[:m]
bt = P[9]
while bt < P[19]:
    rate = 0.86 if bt < P[13] else 0.66
    kick(bt, 0.8); kick(bt + 0.22, 0.45); bt += rate
# rising pad in the rule section
m = (t > P[13]) & (t < P[23])
music[m] += 0.12 * (np.sin(2 * np.pi * 220 * t[m]) + 0.6 * np.sin(2 * np.pi * 277.2 * t[m]) + 0.5 * np.sin(2 * np.pi * 329.6 * t[m])) * np.clip((t[m] - P[13]) / 6, 0, 1)
music[t > P[23]] *= np.exp(-(t[t > P[23]] - P[23]) * 1.5)

sfx = np.zeros(N)
def add(sig, at, g=1.0):
    i = int(max(0, at) * SR); m = min(len(sig), N - i)
    if m > 0: sfx[i:i + m] += sig[:m] * g
def whoosh(d=0.45):
    n = int(d * SR); x = rng.standard_normal(n)
    # crude band sweep: moving-average lowpass with varying window + envelope
    out = np.zeros(n); k0 = 40
    cs = np.cumsum(np.insert(x, 0, 0))
    for j in range(n):
        k = int(k0 - 34 * (j / n)) + 2
        a = max(0, j - k); out[j] = (cs[j + 1] - cs[a]) / (j + 1 - a)
    e = np.sin(np.pi * np.arange(n) / n) ** 2
    return out * e * 3
def pop(f=880):
    n = int(0.12 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (f + 600 * np.exp(-tt * 40)) * tt) * env(n, 0.002, 0.03)
def tick():
    n = int(0.03 * SR); return rng.standard_normal(n) * env(n, 0.001, 0.006) * 0.8
def boom(d=1.4):
    n = int(d * SR); tt = np.arange(n) / SR
    f = 90 * np.exp(-tt * 3) + 32
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.003, 0.5) +
            0.3 * rng.standard_normal(n) * env(n, 0.001, 0.05))
def scratch():
    n = int(0.25 * SR); return rng.standard_normal(n) * env(n, 0.01, 0.08) * 0.5
def flip():
    n = int(0.18 * SR); x = rng.standard_normal(n); return np.convolve(x, np.ones(25) / 25, 'same') * env(n, 0.005, 0.05) * 4



WH = whoosh()
import importlib.util, types
# hit times shared with scenes.py
src = open('scenes.py').read(); hdr = open('header.py').read()
G = {}; exec(compile(hdr.split('# ---------------- captions')[0], 'h', 'exec'), G)
exec(compile(src.split('def count_at')[0].split('def _hits')[0], 's', 'exec'), G)
exec(compile('def _hits' + src.split('def _hits')[1].split('def count_at')[0], 's2', 'exec'), G)
HITS, H101, SPLIT = G['HITS'], G['H101'], G['SPLIT']
def clink(f=1800):
    n = int(0.18 * SR); tt = np.arange(n) / SR
    return (0.6 * np.sin(2 * np.pi * f * tt) * env(n, 0.001, 0.03) + 0.5 * rng.standard_normal(n) * env(n, 0.001, 0.015)
            + 0.8 * np.sin(2 * np.pi * (70 + 60 * np.exp(-tt * 30)) * tt) * env(n, 0.001, 0.06))
for k in (2, 7, 9, 13, 19, 21): add(WH, P[k] - 0.3, 0.45)
add(clink(), ws(3) - 0.05, 0.8); add(boom(1.2), ws(3) - 0.05, 0.8)          # hook split
add(boom(0.6), ws(9) - 0.2, 0.5)                                           # 101 crossed
for i, h in enumerate(HITS):
    fast = ws(16) <= h < ws(18)
    add(clink(1500 + (i % 3) * 200), h, 0.25 if fast else 0.55)
add(pop(500), P[4] - 0.1, 0.35)                                            # GRIETAS 0
add(scratch(), ws(26) - 0.1, 0.3); add(pop(900), ws(27) - 0.15, 0.4)      # laugh / bubble
add(clink(1300), H101, 1.0); add(boom(1.0), H101, 0.7)                     # golpe 101
for k in range(12): add(tick(), H101 + 0.15 + k * (SPLIT - H101 - 0.2) / 12, 0.4)  # crack creeping
add(boom(1.8), SPLIT, 1.0); add(scratch(), SPLIT, 0.6)                     # split
add(pop(400), ws(44) - 0.1, 0.5)                                           # NO
for k in range(20): add(tick(), ws(45) + k * (ws(48) + 0.6 - ws(45)) / 20, 0.3)  # tally lights
add(boom(0.8), ws(47) - 0.1, 0.5)
for k in range(10): add(tick(), ws(49) + k * 0.35, 0.15)                   # x-ray scan
add(boom(1.0), P[12] - 0.15, 0.6)                                          # YA ESTABA ROTA
add(boom(0.7), P[13] - 0.1, 0.5)                                           # TU
for k in (14, 15, 16): add(pop(700 + (k - 14) * 200), P[k] - 0.15, 0.45)
add(WH, ws(90) - 0.1, 0.4); add(boom(1.0), ws(90) - 0.1, 0.6)              # TODAVIA
for k in range(14): add(tick(), P[19] + k * 0.17, 0.25)                    # progress to 97
add(scratch(), ws(103), 0.4); add(boom(1.4), P[20] - 0.15, 0.8)            # JUSTO ANTES
for h in G.get('GH', []) or [ws(111) - 0.1, ws(113) - 0.1]: add(clink(1600), h, 0.9); add(boom(0.6), h, 0.5)
add(boom(0.6), P[23] - 0.15, 0.5)

def read(fn):
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', fn, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'])
    return np.frombuffer(raw, np.int16).astype(np.float64) / 32768
v = read('audio/voice.wav'); vv = np.zeros(N); vv[:min(N, len(v))] = v[:N]
vv /= np.abs(vv).max() + 1e-9; vv *= 0.89
# duck music under voice
ve = np.convolve(np.abs(vv), np.ones(2205) / 2205, 'same'); duck = 1 - 0.5 * np.clip(ve / 0.08, 0, 1)
music = music / (np.abs(music).max() + 1e-9) * 0.16 * duck
sfx = sfx / (np.abs(sfx).max() + 1e-9) * 0.42
mix = vv + music + sfx
mix /= max(1.0, np.abs(mix).max() / 0.97)
mix[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR))
with wave.open('audio/mix.wav', 'wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype(np.int16).tobytes())
print('ok', DUR)
