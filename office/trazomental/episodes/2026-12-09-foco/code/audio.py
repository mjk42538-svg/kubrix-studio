# Sound design — "Nadie se fijó" (efecto foco). Melody bed from the 8 Dec improvement, re-cued for this story.
import json
D = json.load(open('work/timing.json')); _P = [p['start'] for p in D['phrases']]
HB0, HBF, HB1, PAD0, PADE = _P[1], _P[8], _P[10], _P[10], _P[13]
exec(open('../_shared/audio_base.py').read())
music *= 0.5
def pluck(f, d=1.2, g=1.0):
    n = int(d * SR); tt = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(4 * np.pi * f * tt) + 0.12 * np.sin(6 * np.pi * f * tt)) * np.exp(-tt * 3.2)
    s *= np.minimum(1, tt / 0.004); return s * g
def mnote(f, at, d=1.2, g=0.3):
    i = int(at * SR); s = pluck(f, d, g); m = min(len(s), N - i)
    if m > 0: music[i:i + m] += s[:m]
A3, B3, C4, D4, E4, F4, G4, A4, B4, C5, D5, E5, G5 = 220, 246.9, 261.6, 293.7, 329.6, 349.2, 392, 440, 493.9, 523.3, 587.3, 659.3, 784
MINOR = [[A3, C4, E4, A4], [174.6, A3, C4, F4], [196, B3, D4, G4], [164.8, 207.7, B3, E4]]
MAJOR = [[130.8, 196, C4, E4], [196, B3, D4, G4], [A3, C4, E4, A4], [174.6, A3, C4, F4]]
beat = 0.4; x = 0.6; bar = 0; turn = _P[10] + 1.0; endm = D['duration'] + 0.3
while x < endm:
    prog = MAJOR if x >= turn else MINOR; ch = prog[bar % 4]
    for k in range(8):
        at = x + k * beat / 2
        if at >= endm: break
        mnote(ch[[0, 2, 1, 3, 2, 3, 1, 2][k]], at, 1.0, 0.2 if k else 0.3)
    if bar % 2 == 0:
        mot = [E5, D5, C5, A4] if x < turn else [E5, G5, E5, C5]
        for k, f in enumerate(mot): mnote(f, x + k * beat, 1.6, 0.15)
    x += 4 * beat; bar += 1
for k in range(1, 15): add(WH, _P[k] - 0.3, 0.4)
add(boom(1.4), 0.0, 1.0); add(pop(1400), 0.05, 0.4)
add(pop(1100), ws(18) - 0.1, 0.5)                                   # 2000
add(pop(800), ws(29) - 0.1, 0.5); add(pop(1300), ws(36) - 0.15, 0.4)   # shirt, tag
for x in np.arange(ws(43), ws(43) + 0.9, 0.22): add(tick(), x, 0.5)    # footsteps
add(pop(600), ws(54) - 0.1, 0.5)
for x in np.arange(ws(67) - 0.1, ws(67) + 0.7, 0.05): add(tick(), x, 0.3)   # bar rising
add(boom(1.0), ws(67) - 0.1, 0.6)
add(boom(1.6), ws(76) - 0.1, 1.0)                                    # EL DOBLE
add(boom(1.2), ws(82) - 0.1, 0.8)                                    # FOCO
for wi in (96, 98, 100): add(pop(450), ws(wi) - 0.12, 0.5)
for wi in (108, 112, 116): add(scratch(), ws(wi) + 0.23, 0.6); add(pop(350), ws(wi) - 0.12, 0.4)
add(boom(1.4), ws(133) - 0.1, 0.9)                                   # NADIE TE MIRA
for k in range(5): add(pop(900 + 120 * k), ws(141) - 0.15 + 0.08 * k, 0.35)
add(boom(0.8), ws(150) - 0.1, 0.6); add(boom(1.0), ws(152) - 0.1, 0.8)
for k in range(6): add(flip(), ws(153) + 1.1 * k / 6 * 6 / 6 + 0.18 * k, 0.4)
add(pop(1200), _P[13], 0.5); add(pop(1500), ws(174) - 0.1, 0.5); add(pop(700), ws(192) - 0.1, 0.5)
add(boom(1.0), D['duration'] - 0.05, 0.6)
exec(open('../_shared/audio_tail.py').read())
