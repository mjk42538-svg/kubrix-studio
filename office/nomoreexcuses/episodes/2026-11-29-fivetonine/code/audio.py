# Sound design for the "Busy" Short: dark drone + heartbeat pulse, whooshes on scene cuts,
# pops on element entrances, ticks on counters, booms on MONDAY / TODAY / NEVER.
import numpy as np, json, wave, subprocess
SR = 44100
D = json.load(open('work/timing.json')); W = D['words']; P = [p['start'] for p in D['phrases']]; 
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
bt = P[2]
while bt < P[24]:
    rate = 0.86 if bt < P[18] else 0.62
    kick(bt, 0.8); kick(bt + 0.22, 0.45); bt += rate
m = (t > P[18]) & (t < P[25])
music[m] += 0.12 * np.sin(2 * np.pi * 220 * t[m]) * np.clip((t[m] - P[18]) / 6, 0, 1)
music[t > P[25] + 1.5] *= np.exp(-(t[t > P[25] + 1.5] - P[25] - 1.5) * 0.8)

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
for k in (2, 6, 9, 11, 15, 17, 18, 22, 24):
    add(WH, P[k] - 0.3, 0.5)
add(pop(), 0.7, 0.35)                        # 9 TO 5 block
add(boom(), ws(6) + 0.2, 0.9)                # 5 TO 9 drops
for k in range(6): add(tick(), ws(6) + 0.25 + k * 0.09, 0.5)   # cage bars
add(pop(600), ws(12) - 0.1, 0.35)            # BOSS
add(boom(0.8), ws(17) - 0.1, 0.6)            # NOBODY
add(boom(0.9), ws(34) - 0.1, 0.6)            # 2.5 HRS
for k in range(20): add(tick(), ws(43) + k * 0.05, 0.25)      # day counter
for k in range(24): add(tick(), ws(48) - 0.2 + k * 0.05, 0.3) # 912 counter
add(boom(0.8), ws(51), 0.6)
for k in range(5): add(pop(700 + k * 90), ws(55) + k * 0.12, 0.3)  # months
add(WH, ws(61), 0.5)                          # sucked into TV
add(boom(), ws(63) - 0.1, 0.9)                # $0
add(pop(1000), ws(70) - 0.1, 0.35)           # LUCKY tag
for i in (71, 73, 75): add(pop(800), ws(i) - 0.1, 0.35)
for k in range(7): add(pop(500 + k * 80), ws(84) + k * 0.3, 0.25)  # staircase
add(boom(1.2), ws(90) - 0.05, 0.9); add(scratch(), ws(90), 0.4)   # YET stamp
add(boom(0.7), ws(91), 0.4)                   # 1 year later
add(pop(), ws(98) - 0.15, 0.4); add(scratch(), ws(99) + 0.25, 0.5)  # newspaper + crossout
add(boom(1.6), ws(102), 0.9)                  # twist
add(boom(0.8), ws(115) - 0.1, 0.6)            # 5 TO 9 grows
for k in range(12): add(tick(), ws(125) - 0.2 + k * 0.075, 0.4)  # clock spin
add(boom(1.2), ws(127) - 0.1, 0.8)            # 5:00
add(scratch(), ws(131), 0.5)                  # day over crossed
add(boom(), ws(133) - 0.1, 1.0)               # IT STARTS
add(pop(), P[24] - 0.15, 0.35)
add(boom(), ws(141) + 0.2, 0.9)               # loop: 5 TO 9 drops
for k in range(6): add(tick(), ws(141) + 0.25 + k * 0.09, 0.5)

def read(fn):
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', fn, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'])
    return np.frombuffer(raw, np.int16).astype(np.float64) / 32768
v = read('audio/voice_t.wav'); vv = np.zeros(N); vv[:min(N, len(v))] = v[:N]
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
