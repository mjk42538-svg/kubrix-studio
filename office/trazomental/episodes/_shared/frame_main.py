
# caption chunks: <=5 words, break on punctuation (keeps captions to 1-2 lines)
CAP = []
for p in PH:
    c0 = p['w0']
    for i in range(p['w0'], p['w1'] + 1):
        w = WORDS[i]['w']
        if i == p['w1'] or i - c0 >= 4 or (w[-1] in ',.:?…' and i - c0 >= 1):
            CAP.append({'w0': c0, 'w1': i, 'start': WORDS[c0]['s'], 'end': WORDS[i]['e']}); c0 = i + 1
def captions(cr, t):
    if t < 1.2: return
    k = max([i for i, c in enumerate(CAP) if c['start'] - 0.12 <= t] or [-1])
    if k < 0: return
    p = CAP[k]; nxt = CAP[k + 1]['start'] if k + 1 < len(CAP) else DUR + 1
    if t > p['end'] + 0.9 and t < nxt - 0.12: return
    items = []
    for i in range(p['w0'], p['w1'] + 1):
        w = WORDS[i]['w'].strip('"“”')
        key = norm(w) in KEY
        items.append((i, w.upper() if key else w, key))
    lines = []; cur = []; cw = 0
    for it in items:
        size = 96 if it[2] else 64
        font(cr, size, it[2]); wd = cr.text_extents(it[1]).x_advance + 22
        if cw + wd > 980 and cur: lines.append((cur, cw)); cur = []; cw = 0
        cur.append((it, size, wd)); cw += wd
    if cur: lines.append((cur, cw))
    y0 = 300 - (len(lines) - 1) * 55
    for li, (ln, lw) in enumerate(lines):
        x = 540 - lw / 2; y = y0 + li * 110
        for (i, s, key), size, wd in ln:
            st = WORDS[i]['s']
            if t < st - 0.05: x += wd; continue
            pop = spring(t, st - 0.05, 9, 14); sc = 0.7 + 0.3 * pop
            speaking = WORDS[i]['s'] - 0.05 <= t <= WORDS[i]['e'] + 0.1
            col = WHITE if (key or speaking) else (0.78, 0.78, 0.78)
            if key and norm(s) in YELW: col = YEL
            text(cr, s, x + (wd - 22) / 2, y, size, col, clamp(pop * 1.4), bold=key or speaking, glow=key, scale=sc, outline=6)
            x += wd

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    cr = cairo.Context(surf); cr.set_source_rgb(0, 0, 0); cr.paint()
    idx = 0
    def st(e): return (PS[e[0]] - 0.25) if e[0] else 0
    for j, e in enumerate(SCENES):
        if t >= st(e): idx = j
    fn = SCENES[idx][1]; start = st(SCENES[idx])
    ground(cr)
    off = (1 - ease(t, start, 0.3)) * 120 if idx else 0
    cr.save(); cr.translate(off, 0); fn(cr, t); cr.restore()
    captions(cr, t)
    return surf

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'stills':
        import os; D_ = os.environ.get('SD', 'stills'); os.makedirs(D_, exist_ok=True)
        for s in sys.argv[2].split(','):
            frame(float(s)).write_to_png(f'{D_}/s_{float(s):05.2f}.png')
        sys.exit()
    out = sys.argv[1] if len(sys.argv) > 1 else 'out/video.mp4'
    ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in range(NF):
        surf = frame(f / FPS); ff.stdin.write(bytes(surf.get_data()))
        if f % 300 == 0: print(f, '/', NF, flush=True)
    ff.stdin.close(); ff.wait()
