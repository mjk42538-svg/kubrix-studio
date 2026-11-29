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
