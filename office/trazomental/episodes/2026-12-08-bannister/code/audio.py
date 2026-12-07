# Sound design — "Lo imposible duró 46 días" (Bannister)
import json
D = json.load(open('work/timing.json')); _P = [p['start'] for p in D['phrases']]
HB0, HBF, HB1, PAD0, PADE = _P[12], _P[14], _P[17], _P[14], _P[17] + 2
exec(open('../_shared/audio_base.py').read())
def beep(f=1000, d=0.09):
    n = int(d * SR); tt = np.arange(n) / SR; return np.sin(2 * np.pi * f * tt) * env(n, 0.003, d / 2)
def step(at, g=0.3):
    n = int(0.06 * SR); x = np.convolve(rng.standard_normal(n), np.ones(30) / 30, 'same') * env(n, 0.002, 0.02) * 5; add(x, at, g)
def crash(at, g=0.8):
    add(boom(1.6), at, g)
    for k in range(14): add(scratch(), at + 0.03 * k + 0.02 * rng.random(), g * 0.35)
def tickclock(t0, t1, g=0.25):
    x = t0
    while x < t1: add(tick(), x, g); x += 0.125
def rise(at, d=1.2, g=0.4):
    n = int(d * SR); tt = np.arange(n) / SR; f = 300 + 900 * tt / d
    add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) * 0.5, at, g)
add(boom(1.4), 0.0, 1.0); tickclock(0.05, 1.2, 0.35)                        # cover
for x in np.arange(0.1, _P[1], 0.32): step(x, 0.25)
add(boom(0.8), ws(20) - 0.05, 0.5)                                           # "no podía"
add(beep(1800, 0.15), ws(37), 0.3)                                           # start
tickclock(_P[4] - 0.15, ws(44), 0.3); rise(_P[4], max(0.5, ws(44) - _P[4]), 0.4)
for x in np.arange(_P[4] - 0.15, ws(46), 0.16): step(x, 0.3)
crash(ws(46) - 0.08, 1.0)
for k in range(10): add(flip(), _P[7] + 0.14 * k, 0.3)                       # calendar pages
for wi in (59, 65, 67, 69, 71): add(WH, ws(wi) - 0.2, 0.5); add(pop(600 + 150 * (wi % 5)), ws(wi) - 0.1, 0.35)
bt = 1.3
while bt < _P[9]:
    if not (_P[5] < bt < _P[6]): add(beep(1000, 0.08), bt, 0.13)
    bt += 1 / (2.2 if _P[3] + 1 < bt < _P[5] else 1.3)
add(pop(1200), ws(81) - 0.1, 0.5); add(boom(0.9), _P[11] - 0.1, 0.7)
for wi in (102, 110, 116): add(pop(350), ws(wi) - 0.1, 0.5); add(boom(0.5), ws(wi) - 0.1, 0.3)
for x in np.arange(_P[15], ws(140), 0.15): step(x, 0.3)
crash(ws(140) - 0.05, 1.0); add(boom(1.2), _P[16] - 0.05, 0.7)
for k in (1, 2, 4, 5, 6, 8, 9, 11, 12, 13, 14, 17, 18): add(WH, _P[k] - 0.3, 0.4)
add(pop(1200), _P[17], 0.5); add(pop(1500), ws(154) - 0.1, 0.5)
add(boom(1.0), D['duration'] - 0.05, 0.6); tickclock(D['duration'] - 0.05, D['duration'] + 0.5, 0.3)
exec(open('../_shared/audio_tail.py').read())
