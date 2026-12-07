# Sound design — "Lo dejaba a medias" (Zeigarnik)
import json
D = json.load(open('work/timing.json')); _P = [p['start'] for p in D['phrases']]
HB0, HBF, HB1, PAD0, PADE = _P[10], _P[13], _P[17], _P[13], _P[17] + 2
exec(open('../_shared/audio_base.py').read())
def beep(f=1000, d=0.09):
    n = int(d * SR); tt = np.arange(n) / SR; return np.sin(2 * np.pi * f * tt) * env(n, 0.003, d / 2)
def key(at, g=0.35):   # typewriter key clack
    add(tick(), at, g); add(pop(2400), at, g * 0.25)
def ding(at, g=0.4):
    n = int(1.2 * SR); tt = np.arange(n) / SR
    add((np.sin(2 * np.pi * 2093 * tt) + 0.4 * np.sin(2 * np.pi * 3140 * tt)) * env(n, 0.002, 0.35), at, g)
def rise(at, d=1.2, g=0.4):
    n = int(d * SR); tt = np.arange(n) / SR; f = 300 + 900 * tt / d
    add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) * 0.5, at, g)
# cover: boom + a burst of typing that stops dead
add(boom(1.4), 0.0, 1.0)
for k in range(9): key(0.05 + k * 0.085, 0.5)
# café murmur (filtered noise) during the Berlin scenes
m = (t > _P[1]) & (t < _P[4])
nz = np.convolve(rng.standard_normal(N), np.ones(60) / 60, 'same'); music[m] += 0.5 * nz[m]
for k in range(8): add(pop(700 + 90 * k), _P[2] + 0.18 * k, 0.35)          # order slips
add(pop(1500), ws(38) - 0.05, 0.5); ding(ws(38), 0.35)                       # coin / paid
for k in range(8): add(flip(), ws(40) + 0.07 * k, 0.35)                      # slips vanish
add(boom(1.0), ws(41) - 0.05, 0.7)
# ECG beeps while monitor is on screen
bt = 1.3
while bt < _P[10]:
    if not (ws(41) < bt < _P[4]): add(beep(1000, 0.08), bt, 0.14)
    bt += 1 / (2.2 if _P[7] < bt < _P[8] else 1.3)
rise(ws(48), max(0.4, ws(51) - ws(48)), 0.35)
add(boom(1.2), ws(51) - 0.05, 0.8)
add(boom(0.9), _P[6] - 0.1, 0.7)
for k in range(5): key(_P[8] + 0.2 + k * 0.09, 0.4)                          # Hemingway types, stops
for k in (1, 2, 3, 4, 6, 7, 8, 10, 11, 13, 14, 16, 17): add(WH, _P[k] - 0.3, 0.4)
for wi in (103, 106, 110): add(pop(500), ws(wi) - 0.15, 0.4)
add(beep(1000, 1.2), ws(112), 0.16); add(boom(0.8), ws(112) - 0.1, 0.6)
for wi in (114, 117, 120): add(pop(900), ws(wi) - 0.12, 0.45)
add(scratch(), ws(128) - 0.12, 0.6); add(boom(1.6), ws(128) - 0.1, 1.0)    # A MEDIAS stamp
add(pop(1200), _P[16], 0.5); add(pop(1500), ws(156) - 0.1, 0.5)
for k in range(6): key(_P[17] + 0.4 + k * 0.1, 0.35)
# hard cut at the very end (the sentence never finishes)
exec(open('../_shared/audio_tail.py').read())
