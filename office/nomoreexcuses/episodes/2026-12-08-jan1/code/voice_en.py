# Free voice: Kokoro-82M (Apache-2.0) via kokoro-onnx. Narrator am_fenrir; dialogue lines in their own voice (4th field) + speaker tag (5th).
import sys, json, numpy as np, soundfile as sf, os
from kokoro_onnx import Kokoro
k = Kokoro(os.path.expanduser('~/kokoro/kokoro-v1.0.int8.onnx'), os.path.expanduser('~/kokoro/voices-v1.0.bin'))
lines = json.load(open(sys.argv[1])); out = sys.argv[2]
SR = 24000; audio = [np.zeros(int(0.12 * SR))]; t = 0.12; words = []; phrases = []
for li, L in enumerate(lines):
    txt, sp, pause = L[:3]; voice = L[3] if len(L) > 3 else 'am_fenrir'; spk = L[4] if len(L) > 4 else None
    s, sr = k.create(txt, voice=voice, speed=sp, lang='en-us')
    a = np.abs(s) > 0.01; i0 = max(0, np.argmax(a) - 240); i1 = min(len(s), len(s) - np.argmax(a[::-1]) + 600)
    s = s[i0:i1]; d = len(s) / sr
    ws_ = txt.split(); wts = [len(w.strip('.,:?!')) + 2 + (6 if w[-1] in '.,:?!' else 0) for w in ws_]
    tot = sum(wts); cur = t; w0 = len(words)
    for w, wt in zip(ws_, wts):
        span = d * wt / tot; letters = (len(w.strip('.,:?!')) + 2) / wt
        words.append({'i': len(words), 'w': w, 's': round(cur, 3), 'e': round(cur + span * letters, 3)}); cur += span
    phrases.append({'text': txt, 'start': round(t, 3), 'end': round(t + d, 3), 'w0': w0, 'w1': len(words) - 1, 'spk': spk})
    audio.append(s); audio.append(np.zeros(int(pause * SR))); t += d + pause
y = np.concatenate(audio); sf.write(out + '/audio/voice.wav', y, SR)
json.dump({'duration': round(t, 3), 'words': words, 'phrases': phrases}, open(out + '/work/timing.json', 'w'), ensure_ascii=False, indent=0)
print('dur', round(t, 2))
for k_, p in enumerate(phrases): print(k_, p['w0'], p['start'], p['text'])
print(' '.join(f"{w['i']}:{w['w']}" for w in words))
