import json
D = json.load(open('work/timing.json')); _P = [p['start'] for p in D['phrases']]; _W = D['words']
HB0, HBF, HB1, PAD0, PADE = _P[3], _P[6], _P[12], _P[10], _P[14]
exec(open('../audio_base.py').read())
def scuttle(at, d=0.6, g=0.25):
    k = at
    while k < at + d: add(tick(), k, g); k += 0.045 + rng.random() * 0.03
# frame-0 hook hit + crab scuttle
add(boom(1.4), 0.0, 1.0); add(pop(300), 0.02, 0.6); scuttle(0.2, 0.9, 0.2)
add(WH, ws(8) - 0.5, 0.5); add(pop(1200), ws(8) - 0.05, 0.5); scuttle(ws(8) - 0.4, 0.6, 0.3)   # escapes
for k in range(9): add(pop(600 + k * 60), ws(11) - 0.1 + k * 0.067, 0.25)                    # ten crabs pop in
add(boom(0.9), ws(15) - 0.1, 0.7)                                                             # ESCAPAN 0
add(WH, P[2] - 0.3, 0.4); add(scratch(), ws(22) - 0.15, 0.5); add(boom(0.6), ws(22) - 0.15, 0.5)  # SIN TAPA
add(WH, P[3] - 0.3, 0.4); scuttle(ws(26) - 0.2, ws(29) - ws(26) + 0.2, 0.25)                 # climb
add(pop(500), ws(29) - 0.1, 0.4); add(scratch(), ws(33) - 0.2, 0.7); add(boom(0.7), ws(33) - 0.2, 0.5)  # grab
add(WH, ws(39) - 0.3, 0.6); add(boom(1.6), ws(39) - 0.15, 1.0)                                # Y LO BAJAN
add(WH, P[5] - 0.3, 0.4); add(boom(0.8), ws(44) - 0.15, 0.6)                                  # ES MIEDO
add(WH, P[6] - 0.3, 0.45); add(boom(1.0), ws(54) - 0.15, 0.7)                                 # TU
add(WH, P[7] - 0.3, 0.4); add(pop(900), ws(63) - 0.15, 0.5); add(pop(800), ws(75) - 0.15, 0.5)
add(WH, P[9] - 0.3, 0.4)
for i in (80, 84, 87): add(pop(450), ws(i) - 0.1, 0.5); add(scratch(), ws(i) - 0.1, 0.25)
add(boom(1.2), ws(91) - 0.2, 0.8)                                                             # AL FONDO
add(WH, P[10] - 0.3, 0.4); add(pop(700), ws(95) - 0.2, 0.35)
scuttle(ws(99) - 0.2, ws(104) - ws(99) + 0.5, 0.3); add(boom(1.4), ws(102) - 0.15, 0.9)      # SIN PERMISO
add(pop(1400), ws(104) + 0.3, 0.6); add(pop(1700), ws(104) + 0.4, 0.5)
add(WH, P[12] - 0.3, 0.45); add(pop(1000), P[12] - 0.1, 0.5); add(pop(600), ws(107) - 0.1, 0.4)
add(WH, P[13] - 0.3, 0.4); add(boom(0.7), ws(121) - 0.2, 0.5)
for k in range(8): add(tick(), ws(125) - 0.2 + k * 0.12, 0.3)
add(WH, P[14] - 0.4, 0.5); add(boom(0.8), P[14] - 0.15, 0.6)
exec(open('../audio_tail.py').read())
