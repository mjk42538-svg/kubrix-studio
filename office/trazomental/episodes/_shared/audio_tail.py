def read(fn):
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', fn, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'])
    return np.frombuffer(raw, np.int16).astype(np.float64) / 32768
v = read('audio/voice.wav'); vv = np.zeros(N); vv[:min(N, len(v))] = v[:N]
vv /= np.abs(vv).max() + 1e-9; vv *= 0.89
# duck music under voice
ve = np.convolve(np.abs(vv), np.ones(2205) / 2205, 'same'); duck = 1 - 0.5 * np.clip(ve / 0.08, 0, 1)
music = music / (np.abs(music).max() + 1e-9) * 0.16 * duck
sfx = sfx / (np.abs(sfx).max() + 1e-9) * 0.42
mix = vv + music + sfx
mix /= max(1.0, np.abs(mix).max() / 0.97)
mix[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR))
with wave.open('audio/mix.wav', 'wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype(np.int16).tobytes())
print('ok', DUR)
