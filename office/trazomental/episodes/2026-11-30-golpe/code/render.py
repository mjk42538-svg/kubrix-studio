# NOMOREEXCUSES — "Monday" Short. Stickman design system (black bg, dashed ground y=1350,
# glowing white protagonist pawn, gray NPC pawns, top karaoke captions, 1.5px-style white strokes).
# Usage: python3 render.py [stills t1,t2,...]  -> renders frames to ffmpeg (video only)
import cairo, json, math, sys, subprocess, random
W, H, FPS = 1080, 1920, 30
GROUND = 1350
D = json.load(open('work/timing.json'))
WORDS = D['words']; PH = D['phrases']; DUR = D['duration']
PS = [p['start'] for p in PH]
def ws(i): return WORDS[i]['s']
NF = int(math.ceil((DUR + 0.25) * FPS))

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def spring(t, t0, k=7.0, w=10.0):
    x = t - t0
    if x <= 0: return 0.0
    return 1 - math.exp(-k * x) * math.cos(w * x)
def ease(t, t0, d=0.4):
    x = clamp((t - t0) / d); return 1 - (1 - x) ** 3
def lerp(a, b, x): return a + (b - a) * x

WHITE = (1, 1, 1); GRAY = (0.333, 0.333, 0.333); DIM = (0.2, 0.2, 0.2); YEL = (1.0, 0.86, 0.1); RED = (1, 0.25, 0.2)

def rgba(c, a): return (*c, a)

def pawn(cr, x, base, h, col, glow=False, a=1.0, sy=1.0, sx=1.0):
    if a <= 0.01: return
    cr.save(); cr.translate(x, base); cr.scale(sx, sy)
    w = h * 0.46; r = h * 0.17
    def path():
        cr.new_path()
        cr.move_to(-w / 2, 0)
        cr.curve_to(-w / 2, -h * 0.25, -w * 0.32, -h * 0.5, 0, -h * 0.6)
        cr.curve_to(w * 0.32, -h * 0.5, w / 2, -h * 0.25, w / 2, 0)
        cr.close_path()
        cr.new_sub_path(); cr.arc(0, -h * 0.6 - r * 0.85, r, 0, 2 * math.pi)
    if glow:
        for k in range(7, 0, -1):
            path(); cr.set_source_rgba(1, 1, 1, 0.035 * a); cr.set_line_width(k * 7); cr.stroke()
    path(); cr.set_source_rgba(*col, a); cr.fill()
    cr.restore()

def font(cr, size, bold=True, fam='Inter'):
    cr.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)

def text(cr, s, x, y, size, col=WHITE, a=1.0, fam='Inter', bold=True, outline=0, glow=False, anchor='c', scale=1.0):
    if a <= 0.01: return
    cr.save(); font(cr, size, bold, fam)
    ext = cr.text_extents(s)
    cr.translate(x, y); cr.scale(scale, scale)
    ox = -ext.x_bearing - ext.width / 2 if anchor == 'c' else (-ext.x_bearing if anchor == 'l' else -ext.x_bearing - ext.width)
    oy = -ext.y_bearing - ext.height / 2
    cr.move_to(ox, oy); cr.text_path(s)
    if glow:
        for k in (14, 9, 5):
            cr.set_source_rgba(*col, 0.07 * a); cr.set_line_width(k); cr.stroke_preserve()
    if outline:
        cr.set_source_rgba(0, 0, 0, a); cr.set_line_width(outline); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
    cr.set_source_rgba(*col, a); cr.fill()
    cr.restore()
    return ext.width * scale

def rrect(cr, x, y, w, h, r):
    cr.new_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cr.close_path()

def stroke(cr, col=WHITE, a=1.0, lw=3.0, dash=None):
    cr.set_source_rgba(*col, a); cr.set_line_width(lw)
    cr.set_dash(dash or []); cr.stroke(); cr.set_dash([])

def calendar(cr, cx, cy, w, h, label, a=1.0, sub=None, scale_y=1.0, col=WHITE):
    cr.save(); cr.translate(cx, cy); cr.scale(1, max(0.001, scale_y))
    rrect(cr, -w / 2, -h / 2, w, h, 18); cr.set_source_rgba(0, 0, 0, a); cr.fill_preserve(); stroke(cr, col, a, 4)
    rrect(cr, -w / 2, -h / 2, w, h * 0.28, 18); cr.set_source_rgba(*col, a); cr.fill()
    for rx in (-w * 0.25, w * 0.25):
        cr.new_path(); cr.arc(rx, -h / 2, 10, 0, 2 * math.pi); cr.set_source_rgba(0, 0, 0, a); cr.fill()
    fs = min(h * 0.17, w * 0.8 / max(1, len(label)) * 1.45)
    text(cr, label, 0, -h / 2 + h * 0.14, fs, (0, 0, 0), a)
    if sub:
        cr.save(); font(cr, h * 0.32, True, 'Luckiest Guy'); sw = cr.text_extents(sub).width; cr.restore()
        fs2 = h * 0.32 * min(1.0, w * 0.86 / max(1, sw))
        text(cr, sub, 0, h * 0.14, fs2, col, a, fam='Luckiest Guy')
    cr.restore()

# ---------------- captions ----------------
KEY = {'cerebro','triunfes','sobrevivas','dos','veinte','ciento','energía','mañana','pereza','ahorro','nadie','ganas',
       'después','antes','martes','siete','espera','esperando','zapatillas','minutos','parar','motivación','chispa','humo',
       'fuego','pequeño','hoy','recuerda','gimnasio','estudiar','proyecto','personas'}
YELW = {'mañana','hoy','después','fuego','ahorro'}
def norm(w): return ''.join(ch for ch in w.lower() if ch.isalpha())

def captions(cr, t):
    if t < 1.2: return
    k = max([i for i, s in enumerate(PS) if s - 0.12 <= t] or [-1])
    if k < 0: return
    p = PH[k]
    nxt = PS[k + 1] if k + 1 < len(PS) else DUR + 1
    if t > p['end'] + 0.9 and t < nxt - 0.12: return
    items = []
    for i in range(p['w0'], p['w1'] + 1):
        w = WORDS[i]['w'].strip('"“”')
        key = norm(w) in KEY
        items.append((i, w.upper() if key else w, key))
    # layout lines
    lines = []; cur = []; cw = 0
    for it in items:
        size = 92 if it[2] else 60
        font(cr, size, it[2]); wd = cr.text_extents(it[1]).x_advance + 22
        if cw + wd > 960 and cur: lines.append((cur, cw)); cur = []; cw = 0
        cur.append((it, size, wd)); cw += wd
    if cur: lines.append((cur, cw))
    y0 = 300 - (len(lines) - 1) * 55
    for li, (ln, lw) in enumerate(lines):
        x = 540 - lw / 2; y = y0 + li * 110
        for (i, s, key), size, wd in ln:
            st = ws(i)
            if t < st - 0.05: x += wd; continue
            pop = spring(t, st - 0.05, 9, 14)
            sc = 0.7 + 0.3 * pop
            speaking = WORDS[i]['s'] - 0.05 <= t <= WORDS[i]['e'] + 0.1
            col = WHITE if (key or speaking) else (0.78, 0.78, 0.78)
            if key and norm(s) in YELW: col = YEL
            text(cr, s, x + (wd - 22) / 2, y, size, col, clamp(pop * 1.4), bold=key or speaking, glow=key, scale=sc, outline=0)
            x += wd

def ground(cr, a=1.0):
    cr.new_path(); cr.move_to(0, GROUND); cr.line_to(W, GROUND)
    stroke(cr, (0.2, 0.2, 0.2), a, 3, [12, 12])

# ---------------- scenes ----------------
def shake(t, t0, amp=18, d=0.35):
    x = t - t0
    if x < 0 or x > d: return 0, 0
    f = (1 - x / d) * amp
    return f * math.sin(x * 90), f * math.cos(x * 77)

# ======================= TRAZOMENTAL — "Tu cerebro no quiere que triunfes" =======================
ORANGE = (1.0, 0.55, 0.1)
def shake(t, t0, amp=18, d=0.35):
    x = t - t0
    if x < 0 or x > d: return 0, 0
    f = (1 - x / d) * amp
    return f * math.sin(x * 90), f * math.cos(x * 77)

def brain(cr, cx, cy, r, col=WHITE, a=1.0, lw=6, glow=False, pulse=0.0):
    if a <= 0.01: return
    cr.save(); cr.translate(cx, cy); s = 1 + 0.05 * pulse; cr.scale(s, s)
    def outline():
        cr.new_path(); n = 14
        for i in range(n + 1):
            ang = math.pi + i * math.pi * 2 / n
            rr = r * (1 + 0.09 * math.cos(i * 2.0))
            x = rr * math.cos(ang) * 1.18; y = rr * math.sin(ang) * 0.92
            if i == 0: cr.move_to(x, y)
            else:
                pa = math.pi + (i - 0.5) * math.pi * 2 / n
                cr.curve_to(r * 1.38 * math.cos(pa) * 1.12, r * 1.3 * math.sin(pa) * 0.9, r * 1.38 * math.cos(pa) * 1.12, r * 1.3 * math.sin(pa) * 0.9, x, y)
        cr.close_path()
    if glow:
        for k in range(6, 0, -1):
            outline(); cr.set_source_rgba(*col, 0.04 * a); cr.set_line_width(lw + k * 8); cr.stroke()
    outline(); cr.set_source_rgba(0, 0, 0, a); cr.fill_preserve(); cr.set_source_rgba(*col, a); cr.set_line_width(lw); cr.stroke()
    cr.new_path(); cr.move_to(0, -r * 0.95); cr.curve_to(-r * 0.15, -r * 0.4, r * 0.15, r * 0.2, 0, r * 0.85)
    for sx in (-1, 1):
        cr.move_to(sx * r * 0.75, -r * 0.35); cr.curve_to(sx * r * 0.3, -r * 0.5, sx * r * 0.5, 0, sx * r * 0.2, r * 0.05)
        cr.move_to(sx * r * 0.85, r * 0.3); cr.curve_to(sx * r * 0.55, r * 0.15, sx * r * 0.45, r * 0.55, sx * r * 0.15, r * 0.5)
    cr.set_source_rgba(*col, a); cr.set_line_width(lw * 0.7); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
    cr.restore()

def trophy(cr, cx, cy, sc, col, a):
    cr.save(); cr.translate(cx, cy); cr.scale(sc, sc)
    cr.new_path(); cr.move_to(-80, -70); cr.line_to(80, -70); cr.curve_to(80, 40, 30, 50, 0, 60)
    cr.curve_to(-30, 50, -80, 40, -80, -70); cr.close_path(); cr.set_source_rgba(*col, a); cr.fill()
    cr.new_path(); cr.arc(-80, -30, 30, math.pi / 2, 1.5 * math.pi); cr.move_to(80, -60); cr.arc(80, -30, 30, -math.pi / 2, math.pi / 2)
    stroke(cr, col, a, 8)
    cr.rectangle(-12, 58, 24, 40); cr.rectangle(-55, 96, 110, 22); cr.set_source_rgba(*col, a); cr.fill()
    cr.restore()

def xmark(cr, cx, cy, s, p, a=1.0):
    for k, (dx0, dy0) in enumerate(((-1, -1), (1, -1))):
        q = clamp(p * 2 - k)
        if q <= 0: continue
        cr.new_path(); cr.move_to(cx + dx0 * s, cy + dy0 * s); cr.line_to(cx + dx0 * s - 2 * dx0 * s * q, cy + dy0 * s + 2 * s * q)
        cr.set_line_cap(cairo.LINE_CAP_ROUND); stroke(cr, RED, a, 16)

def ecg(cr, t, t0, y, a):
    p = ease(t, t0, 1.2)
    if p <= 0: return
    cr.new_path(); pts = []
    for i in range(0, 1081, 6):
        u = (i % 360) / 360
        v = 0
        if 0.40 < u < 0.45: v = -40 * math.sin((u - 0.40) / 0.05 * math.pi)
        elif 0.47 < u < 0.52: v = 150 * math.sin((u - 0.47) / 0.05 * math.pi) * (1 if u < 0.495 else -0.6)
        pts.append((i, y - v))
    n = int(len(pts) * p)
    for i, (x, yy) in enumerate(pts[:max(2, n)]): (cr.move_to if i == 0 else cr.line_to)(x, yy)
    cr.set_line_join(cairo.LINE_JOIN_ROUND); stroke(cr, YEL, a, 6)

def battery(cr, cx, cy, w, h, frac, col, a=1.0, label=None):
    rrect(cr, cx - w / 2, cy - h / 2, w, h, 16); stroke(cr, WHITE, a, 5)
    cr.rectangle(cx + w / 2 + 2, cy - h * 0.2, 16, h * 0.4); cr.set_source_rgba(1, 1, 1, a); cr.fill()
    if frac > 0.002:
        rrect(cr, cx - w / 2 + 10, cy - h / 2 + 10, max(14, (w - 20) * frac), h - 20, 9); cr.set_source_rgba(*col, a); cr.fill()
    if label: text(cr, label, cx, cy + h / 2 + 46, 36, (0.75, 0.75, 0.75), a)

def bubble(cr, x, y, w, h, s, lines, col=WHITE, tcol=WHITE, size=40, tail=True, dashed=False, a=1.0):
    if s <= 0.01: return
    cr.save(); cr.translate(x, y); cr.scale(max(s, 1e-3), max(s, 1e-3))
    rrect(cr, -w / 2, -h / 2, w, h, 26); cr.set_source_rgba(0, 0, 0, a); cr.fill_preserve(); stroke(cr, col, a, 4, [14, 10] if dashed else None)
    if tail:
        cr.new_path(); cr.move_to(-14, h / 2); cr.line_to(0, h / 2 + 30); cr.line_to(16, h / 2); stroke(cr, col, a, 4)
    for li, l in enumerate(lines):
        text(cr, l, 0, (li - (len(lines) - 1) / 2) * size * 1.15, size, tcol, a)
    cr.restore()

def dumbbell(cr, x, y, s, a):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.rectangle(-60, -6, 120, 12); cr.set_source_rgba(1, 1, 1, a); cr.fill()
    for sx in (-1, 1):
        rrect(cr, sx * 60 - 14, -40, 28, 80, 8); cr.fill(); rrect(cr, sx * 84 - 10, -28, 20, 56, 6); cr.set_source_rgba(1, 1, 1, a); cr.fill()
    cr.restore()
def book(cr, x, y, s, a):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.new_path(); cr.move_to(0, -40); cr.curve_to(-30, -55, -60, -55, -80, -45); cr.line_to(-80, 45); cr.curve_to(-60, 35, -30, 35, 0, 50)
    cr.curve_to(30, 35, 60, 35, 80, 45); cr.line_to(80, -45); cr.curve_to(60, -55, 30, -55, 0, -40); cr.line_to(0, 50)
    stroke(cr, WHITE, a, 5); cr.restore()
def laptop(cr, x, y, s, a):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -70, -55, 140, 90, 8); stroke(cr, WHITE, a, 5)
    cr.new_path(); cr.move_to(-95, 48); cr.line_to(95, 48); cr.set_line_cap(cairo.LINE_CAP_ROUND); stroke(cr, WHITE, a, 9)
    text(cr, '0%', 0, -10, 34, YEL, a); cr.restore()

def flame(cr, x, y, h, a=1.0, t=0.0):
    if h < 2: return
    wob = math.sin(t * 17) * 0.06
    for k, (col, sc) in enumerate(((ORANGE, 1.0), (YEL, 0.62), (WHITE, 0.3))):
        hh = h * sc; ww = hh * 0.55
        cr.new_path(); cr.move_to(x, y)
        cr.curve_to(x - ww, y, x - ww * 0.9, y - hh * 0.55, x + ww * wob * 4, y - hh)
        cr.curve_to(x + ww * 0.9, y - hh * 0.55, x + ww, y, x, y)
        if k == 0:
            for g in range(5, 0, -1):
                cr.save(); cr.set_source_rgba(*ORANGE, 0.05 * a); cr.set_line_width(g * 14); cr.stroke_preserve(); cr.restore()
        cr.set_source_rgba(*col, a); cr.fill()

def smoke(cr, x, y, t, t0, a=1.0, n=3, spread=1.0):
    if t < t0: return
    for i in range(n):
        ph = ((t - t0) * 0.5 + i / n) % 1
        cr.new_path()
        for j in range(30):
            u = j / 29; yy = y - u * 420 * spread - ph * 120
            xx = x + math.sin(u * 7 + t * 2 + i * 2) * 40 * u + (i - 1) * 50
            (cr.move_to if j == 0 else cr.line_to)(xx, yy)
        stroke(cr, (0.85, 0.85, 0.85), a * (1 - ph) * ease(t, t0, 0.5), 12)

def spark(cr, x, y, s, a):
    for k in range(8):
        ang = k * math.pi / 4; r0, r1 = (14, 60) if k % 2 == 0 else (10, 34)
        cr.new_path(); cr.move_to(x + r0 * s * math.cos(ang), y + r0 * s * math.sin(ang)); cr.line_to(x + r1 * s * math.cos(ang), y + r1 * s * math.sin(ang))
        cr.set_line_cap(cairo.LINE_CAP_ROUND); stroke(cr, YEL, a, 7)

def clockface(cr, x, y, r, t, a, spin=0.0, label=None):
    cr.new_path(); cr.arc(x, y, r, 0, 2 * math.pi); stroke(cr, WHITE, a, 5)
    for k in range(12):
        ang = k * math.pi / 6
        cr.new_path(); cr.move_to(x + r * 0.82 * math.cos(ang), y + r * 0.82 * math.sin(ang)); cr.line_to(x + r * 0.92 * math.cos(ang), y + r * 0.92 * math.sin(ang)); stroke(cr, WHITE, a, 3)
    hm = -math.pi / 2 + spin * 2 * math.pi; hh = -math.pi / 2 + (7 / 12) * 2 * math.pi + spin * math.pi / 6
    cr.new_path(); cr.move_to(x, y); cr.line_to(x + r * 0.75 * math.cos(hm), y + r * 0.75 * math.sin(hm)); stroke(cr, WHITE, a, 5)
    cr.new_path(); cr.move_to(x, y); cr.line_to(x + r * 0.5 * math.cos(hh), y + r * 0.5 * math.sin(hh)); stroke(cr, YEL, a, 7)
    if label: text(cr, label, x, y + r + 44, 38, WHITE, a)

def shoe(cr, x, y, s, a):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.new_path(); cr.move_to(-70, 0); cr.line_to(-70, -45); cr.curve_to(-50, -50, -30, -48, -20, -40)
    cr.curve_to(0, -20, 40, -20, 70, -12); cr.curve_to(85, -8, 85, 0, 75, 0); cr.close_path()
    cr.set_source_rgba(*YEL, a); cr.fill()
    cr.rectangle(-72, -2, 152, 10); cr.set_source_rgba(1, 1, 1, a); cr.fill()
    for k in range(3):
        cr.new_path(); cr.move_to(-35 + k * 14, -42 + k * 5); cr.line_to(-20 + k * 14, -30 + k * 5); stroke(cr, (0, 0, 0), a, 4)
    cr.restore()


# ======================= TRAZOMENTAL — "El golpe 101" (la piedra del cantero) =======================
KEY = {'golpe','partió','piedra','último','cantero','roca','cien','veces','grieta','tiempo','ciento','uno','dos','no',
       'anteriores','dentro','rota','veía','mismo','gimnasio','espejo','apuntes','proyecto','nadie','funcione','todavía',
       've','mayoría','noventa','siete','justo','antes','mañana','otro','más','recuerda'}
YELW = {'ciento','uno','anteriores','todavía','antes','mañana','recuerda'}

RX = 700; RW = 430; RH = 400   # rock centre x / size
CX = 300; CH = 300              # cantero x / height
ROCK = [(-0.50, 0.0), (-0.47, -0.45), (-0.33, -0.80), (-0.10, -1.0), (0.18, -0.95), (0.40, -0.72), (0.50, -0.35), (0.48, 0.0)]
CRACK = [(0.02, -0.99), (-0.06, -0.78), (0.07, -0.58), (-0.04, -0.40), (0.08, -0.22), (-0.02, 0.0)]
INNER = [[(-0.30, -0.55), (-0.18, -0.42), (-0.24, -0.25)], [(0.28, -0.70), (0.18, -0.55), (0.30, -0.40), (0.22, -0.20)],
         [(-0.15, -0.85), (-0.05, -0.70)], [(0.05, -0.30), (0.20, -0.12)]]

def _hits():
    h = []; x = ws(12)
    while x < ws(16) - 0.1: h.append(x); x += 0.6
    n0 = len(h); x = ws(16)
    while x < ws(18): h.append(x); x += 0.12
    x = ws(18) + 0.3
    while x < PS[7] - 0.5: h.append(x); x += 0.62
    return h
HITS = _hits(); H101 = ws(33) - 0.15; SPLIT = ws(38) - 0.1

def count_at(t):
    if t >= H101: return 101
    if t < ws(16): return sum(1 for x in HITS if x <= t)
    if t < ws(18): return int(lerp(sum(1 for x in HITS if x < ws(16)), 100, clamp((t - ws(16)) / (ws(18) - ws(16)))))
    return 100

def rock_path(cr, cx, base, side=0):
    pts = [(cx + px * RW, base + py * RH) for px, py in ROCK]
    cr.new_path()
    if side == 0:
        cr.move_to(*pts[0])
        for p in pts[1:]: cr.line_to(*p)
        cr.close_path(); return
    cp = [(cx + px * RW, base + py * RH) for px, py in CRACK]
    if side < 0:  # left half: left outline from bottom-left to top, then down the crack
        cr.move_to(*pts[0]); cr.line_to(*pts[1]); cr.line_to(*pts[2]); cr.line_to(*pts[3])
        for p in cp: cr.line_to(*p)
    else:
        cr.move_to(*cp[0]); cr.line_to(*pts[4]); cr.line_to(*pts[5]); cr.line_to(*pts[6]); cr.line_to(*pts[7])
        for p in reversed(cp): cr.line_to(*p)
    cr.close_path()

def rock(cr, cx, base, a=1.0, crack=0.0, inner=0.0, split=0.0, glow_inner=False):
    if split > 0:
        for side in (-1, 1):
            cr.save(); cr.translate(side * 90 * split, 0)
            cr.translate(cx, base); cr.rotate(side * 0.12 * split); cr.translate(-cx, -base)
            rock_path(cr, cx, base, side); cr.set_source_rgba(0.08, 0.08, 0.08, a); cr.fill_preserve(); stroke(cr, WHITE, a, 6)
            cr.restore()
        return
    rock_path(cr, cx, base); cr.set_source_rgba(0.08, 0.08, 0.08, a); cr.fill_preserve(); stroke(cr, WHITE, a, 6)
    # texture specks
    for px, py in ((-0.3, -0.3), (0.25, -0.5), (-0.1, -0.15), (0.3, -0.2), (-0.2, -0.7)):
        cr.new_path(); cr.arc(cx + px * RW, base + py * RH, 6, 0, 2 * math.pi); cr.set_source_rgba(0.35, 0.35, 0.35, a); cr.fill()
    if inner > 0:
        col = YEL if glow_inner else (0.6, 0.6, 0.6)
        for ln in INNER:
            cr.new_path(); cr.move_to(cx + ln[0][0] * RW, base + ln[0][1] * RH)
            for px, py in ln[1:]: cr.line_to(cx + px * RW, base + py * RH)
            if glow_inner:
                cr.save(); cr.set_source_rgba(*YEL, 0.15 * a * inner); cr.set_line_width(18); cr.stroke_preserve(); cr.restore()
            stroke(cr, col, a * inner, 5, [14, 10])
    if crack > 0:
        cp = [(cx + px * RW, base + py * RH) for px, py in CRACK]
        n = (len(cp) - 1) * clamp(crack); k = int(n); f = n - k
        cr.new_path(); cr.move_to(*cp[0])
        for p in cp[1:k + 1]: cr.line_to(*p)
        if k < len(cp) - 1: cr.line_to(lerp(cp[k][0], cp[k + 1][0], f), lerp(cp[k][1], cp[k + 1][1], f))
        cr.save(); cr.set_source_rgba(*YEL, 0.25 * a); cr.set_line_width(22); cr.stroke_preserve(); cr.restore()
        stroke(cr, YEL, a, 7)

def hammer_angle(t, hits):
    up = -1.75; down = -0.05
    last = max([h for h in hits if h <= t] or [-99]); nxt = min([h for h in hits if h > t] or [99])
    rise = clamp((t - last) / 0.18); fall = clamp((nxt - t) / 0.14)
    return lerp(down, up, min(rise, fall))

def cantero(cr, t, x=CX, h=CH, hits=(), a=1.0, glow=True, col=WHITE):
    pawn(cr, x, GROUND, h, col, glow, a)
    ang = hammer_angle(t, hits) if hits else -1.2
    px, py = x + h * 0.12, GROUND - h * 0.45
    cr.save(); cr.translate(px, py); cr.rotate(ang)
    cr.new_path(); cr.move_to(0, 0); cr.line_to(230, 0); cr.set_line_cap(cairo.LINE_CAP_ROUND); stroke(cr, col, a, 12)
    rrect(cr, 205, -45, 60, 90, 10); cr.set_source_rgba(*col, a); cr.fill()
    cr.restore()

def impact(cr, t, x, y, t0, big=False):
    d = t - t0
    if d < 0 or d > 0.35: return
    p = d / 0.35; r = (60 if not big else 160) * (0.4 + p)
    for k in range(8):
        an = k * math.pi / 4 + 0.3
        cr.new_path(); cr.move_to(x + math.cos(an) * r * 0.5, y + math.sin(an) * r * 0.5); cr.line_to(x + math.cos(an) * r, y + math.sin(an) * r)
        stroke(cr, YEL if big else WHITE, 1 - p, 6 if big else 4)

def counter(cr, n, a=1.0, y=560, col=WHITE, size=170):
    text(cr, str(n), 540, y, size, col, a, fam='Luckiest Guy', outline=10, glow=col == YEL)

def npc_walk(cr, t, t0, x0, x1, dur, h=230, a=1.0):
    p = clamp((t - t0) / dur); x = lerp(x0, x1, p); bob = abs(math.sin((t - t0) * 9)) * 10 if 0 < p < 1 else 0
    pawn(cr, x, GROUND - bob, h, GRAY, False, a); return x

def ground_shake(t, t0, amp=18):
    return shake(t, t0, amp)

def scene_A(cr, t):  # 0-1 hook + cover
    sx, sy = shake(t, ws(3) - 0.05, 22, 0.4)
    cr.save(); cr.translate(sx, sy)
    sp = ease(t, ws(3) - 0.05, 0.5)
    rock(cr, RX, GROUND, 1, crack=0 if t < ws(3) - 0.05 else 1, inner=1 - sp if t > 0 else 1, glow_inner=True, split=sp if t > ws(3) - 0.05 else 0)
    cantero(cr, t, hits=[ws(3) - 0.05] if t > 0.3 else [])
    impact(cr, t, RX - RW * 0.4, GROUND - RH * 0.45, ws(3) - 0.05, True)
    cr.restore()
    k = 1 - ease(t, 2.0, 0.3)
    text(cr, 'NO FUE EL', 540, 560, 110, WHITE, k, fam='Luckiest Guy', outline=10)
    text(cr, 'ÚLTIMO GOLPE', 540, 710, 118, YEL, k, fam='Luckiest Guy', outline=12, glow=True)
    if t > ws(6) - 0.1:
        s = spring(t, ws(6) - 0.1, 8, 12)
        text(cr, '101', 540, 640, 200, YEL, clamp(s), fam='Luckiest Guy', outline=12, glow=True, scale=lerp(1.6, 1, clamp(s)))
        if t > ws(9) - 0.2:
            p = ease(t, ws(9) - 0.2, 0.25)
            cr.new_path(); cr.move_to(400, 560); cr.line_to(lerp(400, 680, p), lerp(560, 720, p)); stroke(cr, RED, 1, 16)

def scene_B(cr, t):  # 2-6: 100 hits, nothing, people laugh
    hb = [h for h in HITS if h <= t]
    sx, sy = shake(t, hb[-1], 6, 0.15) if hb else (0, 0)
    cr.save(); cr.translate(sx, sy)
    rock(cr, RX, GROUND)
    cantero(cr, t, hits=HITS)
    for h in HITS[-30:]: impact(cr, t, RX - RW * 0.45, GROUND - RH * 0.4, h)
    cr.restore()
    if t > ws(12) - 0.1:
        n = count_at(t)
        counter(cr, n, ease(t, ws(12) - 0.1, 0.2))
        text(cr, 'GOLPES', 540, 690, 46, (0.7, 0.7, 0.7), ease(t, ws(12), 0.2), fam='Luckiest Guy')
    if PS[4] - 0.1 < t < PS[5] - 0.1:
        s = spring(t, PS[4] - 0.1, 8, 12)
        text(cr, 'GRIETAS: 0', 540, 820, 70, RED, clamp(s), fam='Luckiest Guy', outline=8)
    if t > PS[5] - 0.3:
        for i, (x0, x1) in enumerate(((-150, 1250), (-400, 1000))):
            x = npc_walk(cr, t, PS[5] - 0.3 + i * 0.5, x0, x1, 7.0, h=220 - i * 20)
        if t > ws(27) - 0.15:
            s = spring(t, ws(27) - 0.15, 8, 12)
            bubble(cr, 540, 860, 760, 190, clamp(s), ['«ESTÁS PERDIENDO', 'EL TIEMPO»'], size=52)
        if t > ws(26) - 0.1 and t < ws(27) + 1.0:
            text(cr, 'JA JA', 200, 1020, 60, (0.6, 0.6, 0.6), ease(t, ws(26) - 0.1, 0.2), fam='Luckiest Guy')

def scene_C(cr, t):  # 7-8: hit 101 -> split
    sx, sy = shake(t, H101, 26, 0.45)
    sx2, sy2 = shake(t, SPLIT, 30, 0.5)
    cr.save(); cr.translate(sx + sx2, sy + sy2)
    crack = ease(t, H101, (SPLIT - H101))
    rock(cr, RX, GROUND, crack=crack if t < SPLIT else 1, split=ease(t, SPLIT, 0.45) if t >= SPLIT else 0)
    cantero(cr, t, hits=[H101])
    impact(cr, t, RX - RW * 0.45, GROUND - RH * 0.4, H101, True)
    cr.restore()
    if t < H101: counter(cr, 100)
    else:
        s = spring(t, H101, 8, 12); counter(cr, 101, 1, col=YEL, size=170 * lerp(1.5, 1, clamp(s)))
    if t > H101: text(cr, 'GOLPE', 540, 400 + 0 * t, 1, WHITE, 0)
    # flash
    if 0 <= t - SPLIT < 0.25:
        cr.rectangle(0, 0, W, H); cr.set_source_rgba(1, 1, 1, 0.5 * (1 - (t - SPLIT) / 0.25)); cr.fill()
    if t > ws(40) - 0.1:
        text(cr, 'EN DOS', 540, 800, 110, WHITE, ease(t, ws(40) - 0.1, 0.25), fam='Luckiest Guy', outline=10)

def tally(cr, t, lit_t0, lit_dur, a=1.0, hl101=0.0):
    x0, y0, step = 180, 470, 66
    for i in range(100):
        r, c = divmod(i, 10)
        x = x0 + c * step; y = y0 + r * step
        on = t > lit_t0 + lit_dur * i / 100 if lit_t0 is not None else False
        col = WHITE if on else (0.25, 0.25, 0.25)
        cr.new_path(); cr.move_to(x - 10, y + 16); cr.line_to(x + 10, y - 16); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        if on:
            cr.save(); cr.set_source_rgba(1, 1, 1, 0.15 * a); cr.set_line_width(16); cr.stroke_preserve(); cr.restore()
        stroke(cr, col, a, 7)
    # the 101st mark
    x = x0 + 10 * step + 10; y = y0 + 9 * step
    s = 1 + 0.8 * hl101
    cr.new_path(); cr.move_to(x - 10 * s, y + 16 * s); cr.line_to(x + 10 * s, y - 16 * s); stroke(cr, YEL, a, 8 * s)

def scene_D(cr, t):  # 9-12: was it that hit? no. the 100 before. broken inside.
    if t < PS[11] - 0.25:
        k = 1 - ease(t, PS[11] - 0.5, 0.25)
        hl = ease(t, PS[9] - 0.1, 0.3) * (1 - ease(t, ws(44), 0.4))
        tally(cr, t, ws(45) if t > ws(45) else None, ws(48) + 0.6 - ws(45), k, hl)
        if t > ws(44) - 0.1 and t < PS[10]:
            s = spring(t, ws(44) - 0.1, 8, 12)
            text(cr, 'NO', 540, 1150, 200, RED, clamp(s) * k, fam='Luckiest Guy', outline=12)
        if t > ws(47) - 0.1:
            s = spring(t, ws(47) - 0.1, 8, 12)
            text(cr, '100 ANTERIORES', 540, 1200, 96, YEL, clamp(s) * k, fam='Luckiest Guy', outline=10, glow=True)
    else:
        a = ease(t, PS[11] - 0.25, 0.3)
        inner = ease(t, ws(54), 1.2)
        rock(cr, 540, GROUND, a, inner=inner, glow_inner=True)
        # x-ray scan line
        if ws(49) < t < ws(55) + 0.6:
            y = lerp(GROUND - RH - 20, GROUND + 10, clamp((t - ws(49)) / (ws(55) + 0.6 - ws(49))))
            cr.new_path(); cr.move_to(540 - RW * 0.6, y); cr.line_to(540 + RW * 0.6, y); stroke(cr, YEL, 0.8, 4)
        if t > ws(50) - 0.1:
            text(cr, 'POR DENTRO', 540, 620, 100, WHITE, ease(t, ws(50) - 0.1, 0.25) * (1 - ease(t, PS[12] - 0.15, 0.2)), fam='Luckiest Guy', outline=10)
        if t > PS[12] - 0.15:
            s = spring(t, PS[12] - 0.15, 8, 12)
            text(cr, 'YA ESTABA ROTA', 540, 620, 100, YEL, clamp(s), fam='Luckiest Guy', outline=10, glow=True)
            if t > ws(60) - 0.2:
                text(cr, '(pero no se veía)', 540, 760, 56, (0.75, 0.75, 0.75), ease(t, ws(60) - 0.2, 0.3), bold=False)

def scene_E(cr, t):  # 13-18: you. gym / notes / project. it's not that it doesn't work
    if t < PS[14] - 0.2:
        pawn(cr, 540, GROUND, 360, WHITE, True)
        s = spring(t, PS[13] - 0.1, 8, 12)
        text(cr, 'TÚ', 540, 700, 180, YEL, clamp(s), fam='Luckiest Guy', outline=12, glow=True)
        return
    items = [(PS[14] - 0.15, 'gym', 'ESPEJO: IGUAL'), (PS[15] - 0.15, 'book', 'NO ENTRA'), (PS[16] - 0.15, 'lap', 'NADIE LO VE')]
    reveal = ease(t, ws(90), 1.0)
    for i, (st, kind, lab) in enumerate(items):
        if t < st: continue
        s = spring(t, st, 8, 13); y = 560 + i * 300; x = 540
        cr.save(); cr.translate(x, y); cr.scale(max(1e-3, s), max(1e-3, s))
        rrect(cr, -420, -120, 840, 240, 28); cr.set_source_rgba(0, 0, 0, 1); cr.fill_preserve(); stroke(cr, WHITE, 1, 4)
        if kind == 'gym': dumbbell(cr, -270, 0, 1.0, 1)
        elif kind == 'book': book(cr, -270, 0, 1.0, 1)
        else: laptop(cr, -270, 0, 1.0, 1)
        text(cr, lab, 120, -45, 50, (0.85, 0.85, 0.85), 1, fam='Luckiest Guy')
        # visible progress (0%) vs hidden progress (dashed, fills on reveal)
        rrect(cr, -60, 15, 400, 34, 17); stroke(cr, (0.5, 0.5, 0.5), 1, 3)
        if reveal > 0:
            w = 392 * (0.55 + 0.3 * i / 2) * reveal
            rrect(cr, -56, 19, max(26, w), 26, 13); cr.set_source_rgba(*YEL, 0.9); cr.fill()
        else:
            text(cr, '0%', 140, 32, 34, RED, 1, fam='Luckiest Guy')
        cr.restore()
    if PS[17] - 0.1 < t < PS[18] - 0.1:
        s = spring(t, ws(86) - 0.1, 8, 12)
        text(cr, 'NO ES QUE NO FUNCIONE', 540, 1500, 64, WHITE, clamp(s), fam='Luckiest Guy', outline=8)
    if t > PS[18] - 0.1:
        s = spring(t, ws(90) - 0.1, 8, 12)
        text(cr, 'TODAVÍA NO SE VE', 540, 1500, 84, YEL, clamp(s), fam='Luckiest Guy', outline=8, glow=True)

def scene_F(cr, t):  # 19-20: most quit at 97, just before
    a = 1
    tx0, tx1, ty = 120, 960, 760
    cr.new_path(); cr.move_to(tx0, ty); cr.line_to(tx1, ty); stroke(cr, (0.4, 0.4, 0.4), a, 6)
    p = clamp((t - (PS[19] - 0.1)) / (ws(103) - PS[19] + 0.1))
    xq = lerp(tx0, tx1, 97 / 101 * p)
    cr.new_path(); cr.move_to(tx0, ty); cr.line_to(xq, ty); stroke(cr, WHITE, a, 10)
    for v in (0, 50, 97, 101):
        x = lerp(tx0, tx1, v / 101)
        col = RED if v == 97 else (YEL if v == 101 else (0.6, 0.6, 0.6))
        if v == 97 and p < 1: col = (0.6, 0.6, 0.6)
        cr.new_path(); cr.move_to(x, ty - 30); cr.line_to(x, ty + 30); stroke(cr, col, a, 6)
        text(cr, str(v), x, ty - 80 if v == 101 else ty + 80, 56 if v >= 97 else 44, col, a, fam='Luckiest Guy')
    # walkers: crowd of gray pawns walking to the right, stopping at 97 and turning back (fading)
    for i in range(5):
        st = PS[19] - 0.1 + i * 0.25
        xs = lerp(-80, 760 - i * 70, clamp((t - st) / 2.0))
        fade = 1 - ease(t, ws(103) + 0.3 + i * 0.1, 0.6)
        pawn(cr, xs, GROUND, 200 - i * 10, GRAY, False, fade * 0.9 + 0.1)
    rock(cr, 920, GROUND, 1, inner=1, glow_inner=True) if False else None
    cr.save(); cr.translate(920, GROUND); cr.scale(0.45, 0.45); cr.translate(-920, -GROUND)
    rock(cr, 920, GROUND, 1, inner=1, glow_inner=True); cr.restore()
    if p >= 1:
        s = spring(t, ws(103), 8, 12)
        text(cr, 'SE RINDEN', 540, 560, 90, RED, clamp(s) * (1 - ease(t, PS[20] - 0.15, 0.2)), fam='Luckiest Guy', outline=8)
    if t > PS[20] - 0.15:
        s = spring(t, PS[20] - 0.15, 8, 12)
        text(cr, 'JUSTO ANTES', 540, 560, 130, YEL, clamp(s), fam='Luckiest Guy', outline=10, glow=True, scale=lerp(1.4, 1, clamp(s)))

GH = [ws(111) - 0.1, ws(113) - 0.1]
def scene_G(cr, t):  # 21-23: tomorrow, one more hit, loop
    hb = [h for h in GH if h <= t]
    sx, sy = shake(t, hb[-1], 12, 0.25) if hb else (0, 0)
    cr.save(); cr.translate(sx, sy)
    rock(cr, RX, GROUND, 1, inner=1, glow_inner=True, crack=0.25 * len(hb))
    cantero(cr, t, hits=GH)
    for h in GH: impact(cr, t, RX - RW * 0.45, GROUND - RH * 0.4, h, True)
    cr.restore()
    if t > ws(108) - 0.1 and t < PS[23] - 0.15:
        s = spring(t, ws(108) - 0.1, 8, 12)
        text(cr, 'MAÑANA', 540, 560, 120, WHITE, clamp(s), fam='Luckiest Guy', outline=10)
        if hb:
            text(cr, f'+{len(hb)} GOLPE' + ('S' if len(hb) > 1 else ''), 540, 720, 110, YEL, ease(t, hb[0], 0.2), fam='Luckiest Guy', outline=10, glow=True)
    if t > PS[23] - 0.15:
        k = ease(t, PS[23] - 0.15, 0.3)
        text(cr, 'RECUERDA:', 540, 640, 140, WHITE, k, fam='Luckiest Guy', outline=12)

SCENES = [(0, scene_A), (2, scene_B), (7, scene_C), (9, scene_D), (13, scene_E), (19, scene_F), (21, scene_G)]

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
