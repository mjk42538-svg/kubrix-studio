import json
D = json.load(open('work/timing.json')); _P = [p['start'] for p in D['phrases']]
HB0, HBF, HB1, PAD0, PADE = _P[4], _P[7], _P[11], _P[10], _P[13]
exec(open('../audio_base.py').read())
def rise(at, d=1.2, g=0.4, up=True):
    n = int(d * SR); tt = np.arange(n) / SR
    f = (300 + 900 * tt / d) if up else (1000 - 800 * tt / d)
    add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) * 0.5, at, g)
add(boom(1.4), 0.0, 1.0); add(pop(300), 0.02, 0.6); rise(0.15, 3.0, 0.35)                 # hook + curve rising
add(WH, P[1] - 0.3, 0.45); add(boom(1.2), ws(17) - 0.15, 0.9)
for k in range(12): add(tick(), ws(17) - 0.15 + k * 0.08, 0.3)                            # x37 counter
add(WH, P[2] - 0.3, 0.4); add(scratch(), ws(24) - 0.1, 0.5); add(boom(0.8), ws(26) - 0.2, 0.7)
add(WH, P[3] - 0.3, 0.4); add(pop(700), ws(27) - 0.1, 0.4); add(pop(1000), ws(33) - 0.1, 0.4)
for k in range(10): add(tick(), ws(37) - 0.1 + k * 0.1, 0.3)
add(boom(1.0), ws(37) - 0.1, 0.8)
add(WH, ws(45) - 0.4, 0.7); add(boom(1.2), ws(46) - 0.1, 0.8)                             # CARA B flip
add(WH, P[5] - 0.3, 0.4); add(pop(500), ws(54) - 0.1, 0.4); rise(ws(65) - 0.1, 1.2, 0.4, up=False); add(boom(1.6), ws(65) - 0.1, 1.0)
add(WH, P[7] - 0.3, 0.4)
for i in (80, 86, 89): add(pop(800), ws(i) - 0.2, 0.45)
add(WH, P[8] - 0.3, 0.4)
for i in (95, 97, 99): add(pop(1200), ws(i) - 0.15, 0.5)
add(WH, P[9] - 0.3, 0.4)
for i in (110, 113, 116): add(pop(350), ws(i) - 0.15, 0.5); add(scratch(), ws(i) - 0.15, 0.2)
add(WH, P[10] - 0.3, 0.45); rise(P[10], 3.0, 0.3); rise(P[10], 3.0, 0.25, up=False); add(boom(0.9), ws(125) - 0.2, 0.6)
add(WH, P[11] - 0.3, 0.45); add(boom(0.8), P[11] - 0.1, 0.6); add(pop(1300), ws(137) - 0.15, 0.5); add(pop(400), ws(140) - 0.15, 0.5)
add(WH, P[12] - 0.3, 0.4); add(boom(0.7), ws(144) - 0.2, 0.5)
add(WH, P[13] - 0.4, 0.5); add(boom(0.8), P[13] - 0.15, 0.6)
exec(open('../audio_tail.py').read())
