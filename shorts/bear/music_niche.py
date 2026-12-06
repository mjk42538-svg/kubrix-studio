# Kubrix background music in the style of the Roblox-story niche (user order 6 Dec 2026).
# Measured on the user's reference Shorts: the bed is SOFT and BRIGHT (spectral centroid ~1.1-2 kHz, almost no bass),
# CONTINUOUS (never silent), and sits 10-19 dB UNDER the voice. Ours was dark, drum/bass-heavy and only 6 dB under.
# So: piano / music box / pizzicato / airy string pads, no kick drums, one mood per story act, swells only into drops.
# Usage: python3 ../bear/music_niche.py work/timing.json cues.json audio/music.wav
#   cues.json = [[start_word_index, "mood"], ...]  moods: playful, mystery, emotional, tense, hopeful, creepy
# Mix with: MUS=0.22 python3 mix.py audio/voice.wav audio/music.wav audio/sfx.wav audio/mix.wav   (≈ -13 dB under voice)
import numpy as np, json, sys, wave
SR = 44100
T = json.load(open(sys.argv[1])); cues = json.load(open(sys.argv[2])); out = sys.argv[3]
D = T['duration'] + 0.4; N = int(D * SR); W = [w['s'] for w in T['words']]
mus = np.zeros(N); rng = np.random.default_rng(3)
NOTE = lambda m: 440 * 2 ** ((m - 69) / 12)
def add(t, s, g=1.0):
    i = int(t * SR)
    if i >= N or i + len(s) <= 0: return
    if i < 0: s = s[-i:]; i = 0
    n = min(len(s), N - i); mus[i:i + n] += s[:n] * g
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def piano(m, t, g=1, d=1.4):
    f = NOTE(m); n = int(min(4, d * 3) * SR); tt = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * k * tt * (1 + 0.0004 * k * k)) * (0.6 ** (k - 1)) * np.exp(-tt * k * 0.9 / d) for k in range(1, 6))
    add(t, s * env(n, 0.003, d * 1.5), 0.10 * g)
def musicbox(m, t, g=1):
    f = NOTE(m); n = int(1.6 * SR); tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 3.01 * tt) * np.exp(-tt * 8) + 0.15 * np.sin(2 * np.pi * f * 5.2 * tt) * np.exp(-tt * 14)
    add(t, s * env(n, 0.001, 0.5), 0.07 * g)
def pizz(m, t, g=1):
    f = NOTE(m); n = int(0.5 * SR); tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(4 * np.pi * f * tt) * np.exp(-tt * 20) + 0.25 * np.sin(6 * np.pi * f * tt) * np.exp(-tt * 30)
    add(t, s * env(n, 0.002, 0.12), 0.11 * g)
def strings(m, t, dur, g=1):
    n = int(dur * SR); tt = np.arange(n) / SR; f = NOTE(m)
    s = sum(np.sin(2 * np.pi * f * (1 + dt) * tt + 6 * np.sin(2 * np.pi * 5 * tt) * 0.0006 * f / 50 + p) for dt, p in [(0, 0), (0.003, 1.3), (-0.004, 2.1), (0.0015, 4)])
    s += 0.3 * np.sin(4 * np.pi * f * tt)
    add(t, s / 4 * np.minimum(1, tt / 0.8) * np.minimum(1, (dur - tt) / 0.8), 0.045 * g)
def tick(t, g=1):
    n = int(0.03 * SR); add(t, np.sin(2 * np.pi * 3200 * np.arange(n) / SR) * env(n, 0.0005, 0.006), 0.05 * g)
def shaker(t, g=1):
    n = int(0.06 * SR); x = rng.standard_normal(n); x = x - np.convolve(x, np.ones(4) / 4, 'same'); add(t, x * env(n, 0.004, 0.02), 0.025 * g)
def swell(t, dur=1.2, g=1):  # reverse-cymbal style riser into a drop
    n = int(dur * SR); tt = np.arange(n) / SR; x = rng.standard_normal(n); x = x - np.convolve(x, np.ones(6) / 6, 'same')
    add(t - dur, x * (tt / dur) ** 3, 0.05 * g)
# chord progressions (MIDI roots) per mood
PROG = {'playful': ([60, 67, 69, 65], 'maj'), 'hopeful': ([65, 67, 64, 69], 'maj'), 'mystery': ([57, 53, 55, 52], 'min'),
        'emotional': ([57, 53, 60, 55], 'min'), 'tense': ([50, 50, 51, 50], 'min'), 'creepy': ([49, 50, 49, 48], 'dim')}
def triad(r, q): return [r, r + (4 if q == 'maj' else 3), r + (7 if q != 'dim' else 6)]
def section(t0, t1, mood):
    roots, q = PROG[mood]; bpm = {'playful': 112, 'hopeful': 96, 'mystery': 84, 'emotional': 72, 'tense': 100, 'creepy': 70}[mood]
    b = 60 / bpm; bar = 4 * b; i = 0; t = t0
    while t < t1 - 0.05:
        r = roots[(i // 4) % 4]; ch = triad(r, q); bi = i % 16
        if bi % 4 == 0: strings(ch[0] - 12, t, min(bar + 0.6, t1 - t + 0.6), 0.9 if mood in ('emotional', 'hopeful', 'mystery') else 0.6); strings(ch[1], t, min(bar + 0.6, t1 - t + 0.6), 0.5)
        if mood == 'playful':
            pizz(ch[bi % 3] + (12 if bi % 4 == 3 else 0), t); shaker(t + b / 2)
            if bi % 2 == 0: musicbox(ch[(bi // 2) % 3] + 24, t + b / 2, 0.8)
        elif mood == 'hopeful':
            piano(ch[bi % 3] + 12, t, 0.8); piano(ch[(bi + 1) % 3] + 12, t + b / 2, 0.55)
        elif mood == 'mystery':
            musicbox([ch[0], ch[2], ch[1], ch[2] + 5][bi % 4] + 24, t, 0.9); tick(t + b / 2, 0.8)
        elif mood == 'emotional':
            piano(ch[bi % 3] + 12, t, 0.9, 1.8); piano(ch[(bi + 2) % 3] + 12, t + b / 2, 0.5, 1.8)
            if bi % 8 == 0: piano(ch[2] + 24, t, 0.6, 2.2)
        elif mood == 'tense':
            pizz(ch[0], t, 0.9); pizz(ch[0], t + b / 2, 0.6); tick(t, 1.0); tick(t + b / 2, 0.6)
            if bi % 4 == 2: musicbox(ch[0] + 25, t, 0.6)
        elif mood == 'creepy':
            if bi % 2 == 0: musicbox(ch[bi % 3] + 24 + (1 if bi % 8 == 6 else 0), t, 0.9)
            tick(t + b / 2, 0.5)
        t += b / 2 if mood in ('playful', 'tense') else b; i += 1
    swell(t1, 1.0, 0.8)
st = [[W[min(i, len(W) - 1)] if i > 0 else 0.0, m] for i, m in cues] + [[D, None]]
for (a, m), (b, _) in zip(st, st[1:]): section(a, b, m)
mus = mus / (np.abs(mus).max() + 1e-9) * 0.9
st2 = np.stack([mus, mus], 1)
with wave.open(out, 'wb') as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(st2, -1, 1) * 32767).astype(np.int16).tobytes())
print('music', round(D, 2), 's,', len(cues), 'sections')
