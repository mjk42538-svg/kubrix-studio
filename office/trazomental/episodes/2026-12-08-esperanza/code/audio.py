# Sound design — "Nadó horas por una mano" (Richter / esperanza)
# Improvement focus (improve.md option d, sound): a real MUSIC BED with a melody — soft plucked-piano arpeggios in A minor that
# turn to C major at "esperanza", with a simple 4-note motif on top, instead of only the drone.
import json
D = json.load(open('work/timing.json')); _P = [p['start'] for p in D['phrases']]
HB0, HBF, HB1, PAD0, PADE = _P[2], _P[6], _P[11], _P[11], _P[16]
exec(open('../_shared/audio_base.py').read())
music *= 0.55   # drone lower, melody carries
def pluck(f, d=1.2, g=1.0):
    n = int(d * SR); tt = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(4 * np.pi * f * tt) + 0.12 * np.sin(6 * np.pi * f * tt)) * np.exp(-tt * 3.2)
    s *= np.minimum(1, tt / 0.004); return s * g
def mnote(f, at, d=1.2, g=0.3):
    i = int(at * SR); s = pluck(f, d, g); m = min(len(s), N - i)
    if m > 0: music[i:i + m] += s[:m]
A3, C4, D4, E4, F4, G4, A4, B4, C5, D5, E5, G5 = 220, 261.6, 293.7, 329.6, 349.2, 392, 440, 493.9, 523.3, 587.3, 659.3, 784
MINOR = [[A3, C4, E4, A4], [174.6, A3, C4, F4], [196, 246.9, D4, G4], [164.8, 207.7, B4 / 2, E4]]
MAJOR = [[C4 / 2, G4 / 2, C4, E4], [174.6, A3, C4, F4], [A3 / 2 * 2 / 2 * 2, C4, E4, A4], [196, 246.9, D4, G4]]
beat = 0.42; tt0 = 0.6; bar = 0; turn = _P[11] + 1.2; endm = D['duration'] + 0.3
x = tt0
while x < endm:
    prog = MAJOR if x >= turn else MINOR
    ch = prog[bar % 4]
    for k in range(8):
        at = x + k * beat / 2
        if at >= endm: break
        mnote(ch[[0, 2, 1, 3, 2, 3, 1, 2][k]] * (1 if x < turn else 1), at, 1.0, 0.20 if k else 0.3)
    # motif on top every other bar
    if bar % 2 == 0:
        mot = [E5, D5, C5, A4] if x < turn else [E5, G5, E5, C5]
        for k, f in enumerate(mot): mnote(f, x + k * beat, 1.6, 0.16)
    x += 4 * beat; bar += 1
for k in (1, 3, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16, 17): add(WH, _P[k] - 0.3, 0.4)
add(boom(1.4), 0.0, 1.0); add(pop(1400), 0.05, 0.4)
def splash(at, g=0.5):
    n = int(0.5 * SR); xx = rng.standard_normal(n); xx = np.convolve(xx, np.ones(8) / 8, 'same') * env(n, 0.005, 0.12) * 2.5; add(xx, at, g)
def blub(at, g=0.3):
    for k in range(4): add(pop(300 + 120 * k), at + 0.09 * k, g)
for x in np.arange(_P[2] + 1.2, _P[4], 1.1): splash(x, 0.25)
add(boom(0.8), ws(17) - 0.1, 0.6)                                    # "una mano"
add(pop(900), ws(33) - 0.1, 0.4)
for x in np.arange(ws(43), ws(46) + 1.2, 0.5): blub(x, 0.25)          # sinking
add(boom(0.9), ws(49) - 0.1, 0.6)                                    # "1"
splash(ws(59) - 0.1, 0.8); add(pop(700), ws(63), 0.3); splash(ws(68) + 0.3, 0.8)
add(boom(0.6), _P[7] - 0.05, 0.5)
for x in np.arange(ws(79) - 0.1, ws(79) + 1.6, 0.06): add(tick(), x, 0.35)  # clock spin
add(boom(1.2), ws(79) - 0.1, 0.8)
for wi in (82, 84, 86): add(pop(500), ws(wi) - 0.25, 0.45)
add(boom(1.6), ws(101) - 0.1, 1.0)                                   # ESPERANZA
for wi in (109, 111, 116): add(pop(350), ws(wi) - 0.15, 0.5)
add(pop(1200), ws(132) - 0.1, 0.5); add(boom(0.5), ws(129) - 0.05, 0.4)
add(boom(0.8), ws(146) - 0.1, 0.6); splash(ws(146), 0.5); add(boom(1.0), ws(149) - 0.1, 0.8)
add(pop(1200), _P[16], 0.5); add(pop(1500), ws(160) - 0.1, 0.5)
add(boom(1.0), D['duration'] - 0.05, 0.6)
exec(open('../_shared/audio_tail.py').read())
