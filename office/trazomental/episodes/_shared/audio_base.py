# Shared TrazoMental sound design base: dark drone + heartbeat pulse, whooshes on scene cuts,
# pops on element entrances, ticks on counters, booms on MONDAY / TODAY / NEVER.
import numpy as np, json, wave, subprocess
SR = 44100
import os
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
bt = HB0
while bt < HB1:
    rate = 0.86 if bt < HBF else 0.66
    kick(bt, 0.8); kick(bt + 0.22, 0.45); bt += rate
# rising pad in the rule section
m = (t > PAD0) & (t < PADE)
music[m] += 0.12 * (np.sin(2 * np.pi * 220 * t[m]) + 0.6 * np.sin(2 * np.pi * 277.2 * t[m]) + 0.5 * np.sin(2 * np.pi * 329.6 * t[m])) * np.clip((t[m] - PAD0) / 6, 0, 1)
music[t > PADE] *= np.exp(-(t[t > PADE] - PADE) * 1.5)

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
