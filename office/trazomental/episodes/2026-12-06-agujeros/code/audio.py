# Sound design — "Los agujeros de bala"
import json
D = json.load(open('work/timing.json')); _P = [p['start'] for p in D['phrases']]
HB0, HBF, HB1, PAD0, PADE = _P[10], _P[13], _P[17], _P[13], _P[17] + 2
exec(open('../_shared/audio_base.py').read())
def beep(f=1000, d=0.09):
    n = int(d * SR); tt = np.arange(n) / SR; return np.sin(2 * np.pi * f * tt) * env(n, 0.003, d / 2)
def burst(at, n=10, gap=0.07, g=0.5):
    for k in range(n): add(tick(), at + k * gap, g); add(pop(180), at + k * gap, g * 0.4)
def whistle(at, d=1.6, g=0.35):
    n = int(d * SR); tt = np.arange(n) / SR; f = 1400 - 900 * tt / d
    add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) * 0.5, at, g)
def rise(at, d=1.2, g=0.4):
    n = int(d * SR); tt = np.arange(n) / SR; f = 300 + 900 * tt / d
    add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) * 0.5, at, g)
# propeller hum during the story (0 -> P9)
m = t < _P[9]
music[m] += 0.25 * np.sin(2 * np.pi * 48 * t[m]) * (0.6 + 0.4 * np.sin(2 * np.pi * 14 * t[m]))
# ECG beeps while the monitor is on screen (S0..S6 except flatline)
bt = 1.3
while bt < _P[9]:
    if not (ws(54) < bt < _P[7]): add(beep(1000, 0.08), bt, 0.16)
    bt += 1 / (2.2 if _P[3] + 2 < bt < _P[5] else 1.3)
add(beep(1000, 1.3), ws(54), 0.18)                                   # flatline
add(boom(1.4), 0.0, 1.0); burst(0.05, 12, 0.065, 0.5)                # cover: hit + machine-gun
for k in (1, 3, 4, 5, 6, 7, 9, 10, 11, 13, 15, 17, 18): add(WH, _P[k] - 0.3, 0.4)
add(pop(600), ws(16) - 0.1, 0.5); add(pop(500), ws(21) - 0.1, 0.4)
add(scratch(), ws(34) - 0.12, 0.6); add(boom(1.2), ws(34) - 0.05, 0.9)
for k in range(5): add(pop(900 + 120 * k), _P[4] + 0.25 + 0.22 * k, 0.45)
add(pop(300), ws(49) - 0.05, 0.6); whistle(ws(52), 1.6, 0.4); add(boom(1.6), ws(54) - 0.05, 1.0)
add(boom(0.9), _P[9] - 0.1, 0.7)
for i in (89, 90, 92, 95, 99): add(pop(350), ws(i) - 0.1, 0.5)
add(boom(0.7), ws(103) - 0.1, 0.5)
rise(ws(105), ws(113) - ws(105), 0.35); add(boom(1.6), ws(113) - 0.05, 1.0)
add(pop(800), ws(121) - 0.1, 0.4); add(pop(400), ws(124) - 0.1, 0.4); add(WH, ws(125), 0.6)
add(pop(1200), _P[17], 0.5); add(boom(0.8), _P[18] - 0.1, 0.5)
add(boom(1.0), D['duration'] - 0.05, 0.6)
exec(open('../_shared/audio_tail.py').read())
