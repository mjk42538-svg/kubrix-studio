
# ======================= TRAZOMENTAL — "El desconocido que paga tus excusas" =======================
KEY = {'juzgar','existe','tú','diez','años','raro','escáneres','cerebrales','futuro','cerebro','desconocido','fácil','fallarle',
       'lunes','scroll','dos','mí','todo','cuenta','sofá','factura','gracias','página','hoy','paseo','no','decir','atrás',
       'noche','exacta','sonría','recuerda','él'}
YELW = {'gracias','sonría','hoy','recuerda','tú'}
FX = 800; PX = 290  # future self / present self x

def ghost(cr, x, base, h, a=1.0, fill=0.0, dash=True, glow=False):
    """future self: dashed outline pawn, optionally filled."""
    if a <= 0.01: return
    if fill > 0.01: pawn(cr, x, base, h, (0.55 + 0.45 * fill,) * 3 if glow else (0.4, 0.4, 0.4), glow, a * fill)
    cr.save(); cr.translate(x, base)
    w = h * 0.46; r = h * 0.17
    cr.new_path(); cr.move_to(-w / 2, 0)
    cr.curve_to(-w / 2, -h * 0.25, -w * 0.32, -h * 0.5, 0, -h * 0.6)
    cr.curve_to(w * 0.32, -h * 0.5, w / 2, -h * 0.25, w / 2, 0); cr.close_path()
    cr.new_sub_path(); cr.arc(0, -h * 0.6 - r * 0.85, r, 0, 2 * math.pi)
    stroke(cr, WHITE, a, 5, [16, 12] if dash else None)
    cr.restore()

def headpos(x, base, h): return x, base - h * 0.6 - h * 0.17 * 0.85

def qmark(cr, x, y, s, a):
    text(cr, '?', x, y, 120 * s, (0, 0, 0), a, fam='Luckiest Guy')

def smile(cr, x, y, r, p, a=1.0):
    if p <= 0: return
    cr.new_path(); cr.arc(x, y, r, math.pi * (0.5 - 0.38 * p), math.pi * (0.5 + 0.38 * p)); cr.set_line_cap(cairo.LINE_CAP_ROUND); stroke(cr, (0, 0, 0), a, 9)
    for sx in (-1, 1):
        cr.new_path(); cr.arc(x + sx * r * 0.45, y - r * 0.3, 7, 0, 2 * math.pi); cr.set_source_rgba(0, 0, 0, a * clamp(p * 2)); cr.fill()

def card(cr, x, y, w, h, s, label, col=WHITE, size=46, rot=0.0, a=1.0):
    if s <= 0.01: return
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(max(s, 1e-3), max(s, 1e-3))
    rrect(cr, -w / 2, -h / 2, w, h, 18); cr.set_source_rgba(0, 0, 0, a); cr.fill_preserve(); stroke(cr, col, a, 4)
    text(cr, label, 0, 0, size, col, a, fam='Luckiest Guy'); cr.restore()

def phone(cr, x, y, s, a, clock='02:00'):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -55, -95, 110, 190, 18); cr.set_source_rgba(0, 0, 0, a); cr.fill_preserve(); stroke(cr, WHITE, a, 5)
    text(cr, clock, 0, -45, 34, RED, a, fam='Luckiest Guy')
    for k in range(3): rrect(cr, -38, -10 + k * 32, 76, 22, 6); stroke(cr, (0.6, 0.6, 0.6), a, 3)
    cr.restore()

def sofa(cr, x, y, s, a):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -170, -150, 340, 110, 30); stroke(cr, WHITE, a, 5)
    rrect(cr, -200, -70, 400, 70, 22); cr.set_source_rgba(0, 0, 0, a); cr.fill_preserve(); stroke(cr, WHITE, a, 5)
    for sx in (-1, 1): rrect(cr, sx * 200 - 30, -120, 60, 120, 22); cr.set_source_rgba(0, 0, 0, a); cr.fill_preserve(); stroke(cr, WHITE, a, 5)
    cr.restore()

def receipt(cr, x, y, w, h, a, lines, total, col=RED):
    if h < 4: return
    cr.save(); cr.translate(x, y)
    cr.new_path(); cr.move_to(-w / 2, 0); cr.line_to(w / 2, 0); cr.line_to(w / 2, h)
    n = 8
    for k in range(n): cr.line_to(w / 2 - (k + 0.5) * w / n, h - 14); cr.line_to(w / 2 - (k + 1) * w / n, h)
    cr.close_path(); cr.set_source_rgba(0.95, 0.95, 0.95, a); cr.fill()
    cr.rectangle(-w / 2, 0, w, h); cr.clip()
    text(cr, 'FACTURA', 0, 40, 46, (0, 0, 0), a, fam='Luckiest Guy')
    for i, l in enumerate(lines):
        text(cr, l, -w / 2 + 24, 100 + i * 50, 30, (0.15, 0.15, 0.15), a, anchor='l')
    text(cr, total, 0, 100 + len(lines) * 50 + 30, 44, col, a, fam='Luckiest Guy')
    cr.restore()

def check(cr, x, y, s, p, a=1.0, col=YEL):
    if p <= 0: return
    pts = [(-s, 0), (-s * 0.3, s * 0.7), (s, -s * 0.7)]
    L1 = math.dist(pts[0], pts[1]); L2 = math.dist(pts[1], pts[2]); d = p * (L1 + L2)
    cr.new_path(); cr.move_to(x + pts[0][0], y + pts[0][1])
    if d <= L1:
        f = d / L1; cr.line_to(x + lerp(pts[0][0], pts[1][0], f), y + lerp(pts[0][1], pts[1][1], f))
    else:
        cr.line_to(x + pts[1][0], y + pts[1][1]); f = (d - L1) / L2
        cr.line_to(x + lerp(pts[1][0], pts[2][0], f), y + lerp(pts[1][1], pts[2][1], f))
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND); stroke(cr, col, a, 14)

def timeline(cr, a, p, y=1420, label=True):
    if a <= 0.01: return
    cr.new_path(); cr.move_to(PX, y); cr.line_to(lerp(PX, FX, p), y); stroke(cr, WHITE, a, 4, [10, 10])
    if p > 0.98:
        cr.new_path(); cr.move_to(FX - 22, y - 16); cr.line_to(FX + 2, y); cr.line_to(FX - 22, y + 16); stroke(cr, WHITE, a, 4)
    if label:
        text(cr, 'HOY', PX, y + 50, 40, WHITE, a, fam='Luckiest Guy')
        text(cr, '+10 AÑOS', FX, y + 50, 40, YEL, a * clamp(p * 3 - 2), fam='Luckiest Guy')

def stars(cr, t, a):
    rnd = random.Random(3)
    for k in range(40):
        x = rnd.uniform(40, 1040); y = rnd.uniform(420, 1250); r = rnd.uniform(1.5, 4)
        tw = 0.5 + 0.5 * math.sin(t * rnd.uniform(1, 3) + k)
        cr.new_path(); cr.arc(x, y, r, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, a * (0.3 + 0.6 * tw)); cr.fill()

def moon(cr, x, y, r, a):
    cr.new_path(); cr.arc(x, y, r, 0, 2 * math.pi); cr.set_source_rgba(*YEL, a); cr.fill()
    cr.new_path(); cr.arc(x + r * 0.45, y - r * 0.2, r * 0.9, 0, 2 * math.pi); cr.set_source_rgb(0, 0, 0); cr.fill()

H0 = 380
def scene_A(cr, t):  # phrases 0-3 hook
    pawn(cr, PX, GROUND, H0 * spring(t, -0.3), WHITE, True)
    fill = ease(t, ws(14) - 0.1, 0.5) if t > ws(14) - 0.1 else 0
    ghost(cr, FX, GROUND, H0, 1.0, fill, glow=True)
    hx, hy = headpos(FX, GROUND, H0)
    if fill > 0.3: qmark(cr, hx, hy + 6, 0.7, fill)
    ca = 1 - ease(t, 1.1, 0.35)
    text(cr, 'TU PEOR JUEZ', 540, 500, 130, WHITE, ca, fam='Luckiest Guy', outline=18)
    text(cr, 'AÚN NO EXISTE', 540, 1560, 128, YEL, ca, fam='Luckiest Guy', outline=18)
    if t > ws(7) - 0.2 and t < ws(14):
        s = spring(t, ws(7) - 0.2, 8, 12)
        # gavel over the ghost
        cr.save(); cr.translate(FX + 40, 640); cr.rotate(-0.5 + 0.5 * abs(math.sin((t - ws(7)) * 4))); cr.scale(max(s, 1e-3), max(s, 1e-3))
        rrect(cr, -70, -32, 140, 64, 12); cr.set_source_rgba(*WHITE, 1); cr.fill()
        cr.rectangle(-8, 30, 16, 150); cr.fill(); cr.restore()
    if t > ws(11) and t < ws(14):
        text(cr, 'NO EXISTE... AÚN', FX, 1520, 44, (0.7, 0.7, 0.7), ease(t, ws(11), 0.3), fam='Luckiest Guy')
    if t > ws(14) - 0.1:
        k = ease(t, ws(14), 0.3)
        cr.new_path(); cr.move_to(PX + 120, 700); cr.curve_to(450, 560, 640, 560, FX - 110, 700); stroke(cr, YEL, k, 5, [12, 10])
        text(cr, 'ERES TÚ', FX, 600, 64, YEL, k, fam='Luckiest Guy', outline=8)
    if t > ws(16) - 0.1:
        timeline(cr, ease(t, ws(16) - 0.1, 0.3), ease(t, ws(18) - 0.2, 0.6))
        yr = 2026 + int(round(10 * ease(t, ws(18) - 0.2, 0.8)))
        text(cr, str(yr), 540, 920, 120, WHITE, ease(t, ws(16), 0.3), fam='Luckiest Guy', glow=yr == 2036)

def scene_B(cr, t):  # phrases 4-7 brain scan study
    s = spring(t, PS[4] - 0.15, 8, 12)
    text(cr, 'LO RARO', 540, 820, 140, YEL, clamp(s) * (1 - ease(t, PS[5] - 0.1, 0.3)), fam='Luckiest Guy')
    # scanner frame
    sa = ease(t, ws(29) - 0.1, 0.35)
    if sa > 0:
        for k, (x, lab, col) in enumerate(((290, 'TÚ HOY', YEL), (790, 'TÚ +10', GRAY))):
            rrect(cr, x - 210, 620, 420, 420, 30); stroke(cr, WHITE, sa, 4)
            on = col
            lit = ease(t, ws(33) - 0.1, 0.4) if k == 0 else ease(t, ws(37) - 0.1, 0.4)
            c = (lerp(1, on[0], lit), lerp(1, on[1], lit), lerp(1, on[2], lit))
            brain(cr, x, 820, 100, c, sa, 5, glow=lit > 0.5 and k == 0)
            # scan line
            if t < ws(40):
                yy = 640 + ((t * 0.9 + k * 0.5) % 1) * 380
                cr.new_path(); cr.move_to(x - 200, yy); cr.line_to(x + 200, yy); stroke(cr, YEL, sa * 0.6, 3)
            text(cr, lab, x, 1090, 46, WHITE, sa, fam='Luckiest Guy')
    if True:
        k = 1.0; ph = 1 - ease(t, ws(29) - 0.1, 0.4)
        pawn(cr, 290, GROUND, lerp(200, 330, ph), WHITE, True, k)
        pawn(cr, 790, GROUND, lerp(200, 330, ph), GRAY, False, k)
        hx, hy = headpos(790, GROUND, lerp(200, 330, ph)); qmark(cr, hx, hy + 4, lerp(0.38, 0.6, ph), k)
    if t > ws(48) - 0.1:
        dx, dy = shake(t, ws(48), 18)
        text(cr, 'DESCONOCIDO', 540 + dx, 1560 + dy, 120, RED, ease(t, ws(48) - 0.1, 0.2), fam='Luckiest Guy', outline=10, glow=True,
             scale=lerp(1.4, 1, clamp(spring(t, ws(48) - 0.1, 9, 12))))

def stack_items(t):
    return [(ws(56) - 0.15, 'LUNES', None), (ws(66) - 0.15, None, 'phone'), (ws(73) - 0.15, 'NO ES PARA MÍ', None)]

def scene_C(cr, t):  # phrases 8-13: you hand everything to him
    pawn(cr, PX, GROUND, 330, WHITE, True)
    load = sum(1 for st, _, _ in stack_items(t) if t > st + 0.4)
    sq = 1 - 0.06 * load - (0.1 * ease(t, ws(78), 0.4) if t > ws(78) else 0)
    pawn(cr, FX, GROUND, 330, GRAY, False, sy=sq)
    hx, hy = headpos(FX, GROUND, 330 * sq); qmark(cr, hx, hy + 4, 0.6, 1)
    if t < PS[9] - 0.1:
        k = ease(t, ws(53) - 0.1, 0.3)
        text(cr, 'FÁCIL FALLARLE', 540, 640, 90, WHITE, k, fam='Luckiest Guy', outline=8)
        cr.new_path(); cr.move_to(PX + 110, 1000); cr.line_to(FX - 120, 1000); stroke(cr, WHITE, k, 5, [12, 10])
    top = GROUND - 330 * sq - 20
    for i, (st, lab, kind) in enumerate(stack_items(t)):
        if t < st: continue
        p = ease(t, st, 0.55)
        y_end = top - 60 - i * 110
        x = lerp(PX, FX, p); y = lerp(800, y_end, p) - math.sin(p * math.pi) * 220
        rot = (i - 1) * 0.08 * p
        if kind == 'phone': phone(cr, x, y - 30, 0.75, 1)
        else: card(cr, x, y, 380 if len(lab) > 6 else 260, 90, 1, lab, YEL if i == 0 else WHITE, 50, rot)
    if t > ws(78) - 0.1:
        s = spring(t, ws(78) - 0.1, 8, 12)
        text(cr, 'TODO A SU CUENTA', 540, 1560, 76, RED, clamp(s), fam='Luckiest Guy', outline=8)

def scene_D(cr, t):  # phrases 14-15: sofa vs bill
    s = spring(t, PS[14] - 0.15, 8, 12)
    sofa(cr, PX, GROUND, 0.62 * max(s, 1e-3), 1)
    pawn(cr, PX, GROUND - 50, 240, WHITE, True, sy=0.9)
    text(cr, 'TÚ: EL SOFÁ', PX, 1520, 52, WHITE, clamp(s), fam='Luckiest Guy')
    pawn(cr, FX, GROUND, 330, GRAY, False)
    hx, hy = headpos(FX, GROUND, 330); qmark(cr, hx, hy + 4, 0.6, 1)
    if t > ws(87) - 0.15:
        p = ease(t, ws(87) - 0.15, 1.1)
        receipt(cr, FX, 520, 360, 760 * p, 1, ['Lunes x 52', 'Scroll 02:00 x 365', '"No es para mí"', 'Sueños aplazados'], 'TOTAL: 10 AÑOS')
        text(cr, 'ÉL: LA FACTURA', FX, 1520, 52, RED, ease(t, ws(87), 0.3), fam='Luckiest Guy')
    if t > ws(91) - 0.05:
        dx, dy = shake(t, ws(91), 14)

def scene_E(cr, t):  # phrases 16-19: twist, he can thank you
    k = ease(t, ws(99) - 0.2, 0.6) if t > ws(99) - 0.2 else 0
    pawn(cr, PX, GROUND, 300, WHITE, True)
    c = (lerp(0.33, 1, k),) * 3
    pawn(cr, FX, GROUND, 330, c, k > 0.5)
    hx, hy = headpos(FX, GROUND, 330)
    if k < 0.5: qmark(cr, hx, hy + 4, 0.6, 1 - k * 2)
    if t < PS[17] - 0.1:
        s = spring(t, PS[16] - 0.1, 8, 12)
        text(cr, 'PERO...', 540, 620, 110, WHITE, clamp(s), fam='Luckiest Guy')
        if t > ws(99) - 0.2:
            s2 = spring(t, ws(99) - 0.2, 8, 12)
            text(cr, 'GRACIAS', 540, 860, 150, YEL, clamp(s2), fam='Luckiest Guy', outline=10, glow=True, scale=lerp(1.5, 1, clamp(s2)))
    else:
        items = [(PS[17] - 0.1, 'page', 'UNA PÁGINA', ws(105)), (PS[18] - 0.1, 'shoe', 'UN PASEO', ws(111)), (PS[19] - 0.1, 'no', 'UN «NO»', ws(118))]
        for i, (st, kind, lab, cht) in enumerate(items):
            if t < st: continue
            s = spring(t, st, 8, 13); x = 210 + i * 330; y = 720
            rrect(cr, x - 140, y - 130, 280, 260, 28); stroke(cr, WHITE, clamp(s), 4)
            if kind == 'page': book(cr, x, y - 20, max(1e-3, s), 1)
            elif kind == 'shoe': shoe(cr, x, y, max(1e-3, s) * 1.1, 1)
            else: text(cr, 'NO', x, y - 10, 120 * clamp(s), WHITE, 1, fam='Luckiest Guy')
            text(cr, lab, x, y + 175, 40, (0.85, 0.85, 0.85), clamp(s), fam='Luckiest Guy')
            if t > cht - 0.1: check(cr, x + 100, y - 110, 44, ease(t, cht - 0.1, 0.3))
        # gratitude bar on future self
        g = sum(ease(t, c_, 0.5) for _, _, _, c_ in items if t > c_) / 3
        rrect(cr, FX - 150, 1440, 300, 40, 20); stroke(cr, WHITE, 1, 3)
        if g > 0.01: rrect(cr, FX - 144, 1446, max(28, 288 * g), 28, 14); cr.set_source_rgba(*YEL, 1); cr.fill()
        text(cr, 'GRACIAS', FX, 1530, 40, YEL, 1, fam='Luckiest Guy')

def scene_F(cr, t):  # phrases 20-23: night, look back, smile, loop
    a = ease(t, PS[20] - 0.25, 0.8)
    stars(cr, t, a); moon(cr, 930, 480, 52, a)
    pawn(cr, PX, GROUND, 320, WHITE, True)
    pawn(cr, FX, GROUND, 360, WHITE, True)
    hx, hy = headpos(FX, GROUND, 360)
    if t > ws(126) - 0.1:
        p = ease(t, ws(126) - 0.1, 0.9)
        cr.new_path()
        for j in range(int(40 * p) + 1):
            u = j / 40; x = lerp(FX - 90, PX + 90, u); y = 960 - math.sin(u * math.pi) * 170
            (cr.move_to if j == 0 else cr.line_to)(x, y)
        stroke(cr, YEL, a, 5, [12, 10])
        text(cr, 'MIRA ATRÁS', 540, 640, 64, WHITE, p * (1 - ease(t, ws(128), 0.3)), fam='Luckiest Guy')
    if t > ws(128) - 0.1:
        k = ease(t, ws(128) - 0.1, 0.3)
        text(cr, 'ESTA NOCHE', 540, 640, 110, YEL, k * (1 - ease(t, PS[23] - 0.2, 0.3)), fam='Luckiest Guy', outline=8, glow=True)
    if t > ws(134) - 0.6:
        smile(cr, hx, hy + 6, 34, ease(t, ws(134) - 0.6, 0.6))
    if t > PS[23] - 0.1:
        k = ease(t, PS[23] - 0.1, 0.3)
        text(cr, 'RECUERDA:', 540, 1560, 130, WHITE, k, fam='Luckiest Guy', outline=12)

SCENES = [(0, scene_A), (4, scene_B), (8, scene_C), (14, scene_D), (16, scene_E), (20, scene_F)]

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
