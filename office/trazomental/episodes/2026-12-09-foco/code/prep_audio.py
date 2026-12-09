# Tighten pauses in the ElevenLabs take + gentle atempo, and write work/timing.json (words + phrases = script lines).
import json, subprocess, numpy as np, wave, sys
SR = 44100; TARGET = float(sys.argv[1]) if len(sys.argv) > 1 else 59.5
raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', 'audio/voice_raw.mp3', '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'])
a = np.frombuffer(raw, np.int16).astype(np.float64) / 32768
W = [w for w in json.load(open('work/words_raw.json'))['words'] if w.get('type') == 'word' and not w['text'].startswith('[')]
lines = [l.strip() for l in open('script.txt', encoding='utf-8') if l.strip()]
counts = [len(l.split()) for l in lines]; assert sum(counts) == len(W), (sum(counts), len(W))
ends = set(np.cumsum(counts) - 1)
# new timeline: keep speech, cap gaps
segs = []; out_t = 0.0; prev_end = 0.0; neww = []
lead = 0.12
segs.append((max(0, W[0]['start'] - lead), W[0]['start'])); out_t = lead
for i, w in enumerate(W):
    if i > 0:
        g = w['start'] - prev_end
        cap = 0.7 if W[i]['text'].startswith('El') and W[i + 1]['text'].startswith('doble.') else (0.36 if (i - 1) in ends else 0.2)
        ng = min(g, cap)
        segs.append((prev_end, prev_end + ng / 2)); segs.append((w['start'] - ng / 2, w['start'])); out_t += ng
    s0 = out_t; segs.append((w['start'], w['end'])); out_t += w['end'] - w['start']
    neww.append({'i': i, 'w': w['text'], 's': s0, 'e': out_t}); prev_end = w['end']
segs.append((prev_end, min(len(a) / SR, prev_end + 0.35))); out_t += 0.35
buf = np.concatenate([a[int(s * SR):int(e * SR)] for s, e in segs if e > s])
f = max(1.0, out_t / TARGET)
tmp = 'audio/voice_tight.wav'
with wave.open(tmp, 'wb') as fh:
    fh.setnchannels(1); fh.setsampwidth(2); fh.setframerate(SR); fh.writeframes((np.clip(buf, -1, 1) * 32767).astype(np.int16).tobytes())
subprocess.check_call(['ffmpeg', '-loglevel', 'error', '-y', '-i', tmp, '-filter:a', f'atempo={f:.4f}', '-ar', str(SR), '-ac', '1', 'audio/voice.wav'])
for w in neww: w['s'] = round(w['s'] / f, 3); w['e'] = round(w['e'] / f, 3)
ph = []; k = 0
for l, c in zip(lines, counts):
    ph.append({'text': l, 'start': neww[k]['s'], 'end': neww[k + c - 1]['e'], 'w0': k, 'w1': k + c - 1}); k += c
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'audio/voice.wav']))
json.dump({'duration': dur, 'words': neww, 'phrases': ph}, open('work/timing.json', 'w'), ensure_ascii=False, indent=0)
print('tight', round(out_t, 2), 'atempo', round(f, 3), 'final', dur)
for p in ph: print(round(p['start'], 2), p['w0'], p['text'][:50])
