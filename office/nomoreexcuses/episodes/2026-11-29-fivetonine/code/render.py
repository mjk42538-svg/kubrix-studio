# NOMOREEXCUSES — "Five-to-Nine" Short. Stickman design system (black bg, dashed ground y=1350,
# glowing white protagonist pawn, gray NPC pawns, top karaoke captions, 1.5px-style white strokes).
# Usage: python3 render.py [stills t1,t2,...]  -> renders frames to ffmpeg (video only)
import cairo, json, math, sys, subprocess, random
W, H, FPS = 1080, 1920, 30
GROUND = 1350
D = json.load(open('work/timing.json'))
WORDS = D['words']; PH = D['phrases']; DUR = D['duration']
PS = [p['start'] for p in PH]
def ws(i): return WORDS[i]['s']
NF = int(math.ceil((DUR + 0.6) * FPS))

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
KEY = {'ninetofive','fivetonine','trap','boss','day','nobody','evening','average','american','two','half','hours','tv','every','thousand','year','five','months','fulltime','job','free','lucky','same','seven','nine','nobody','yet','overnight','success','twist','never','quit','changed','evenings','stopped','mattering','tonight','clock','end','starts'}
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
            if key and norm(s) in ('fivetonine', 'trap', 'evening', 'evenings', 'yet', 'starts', 'free'): col = YEL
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


KEY -= {'day','job','same','five','nine'}
KEY |= {'fivetonine'}
ORANGE = (1.0, 0.55, 0.15)

def badge(cr, cx, cy, label, col, a=1.0, sc=1.0, sy=1.0, w=620, h=230):
    if a <= 0.01: return
    cr.save(); cr.translate(cx, cy); cr.scale(sc, sc * max(0.001, sy))
    rrect(cr, -w / 2, -h / 2, w, h, 40); cr.set_source_rgba(0, 0, 0, a); cr.fill_preserve(); stroke(cr, col, a, 8)
    text(cr, label, 0, 4, h * 0.62, col, a, fam='Luckiest Guy')
    cr.restore()

def busy_flip(cr, t, t_flip, cy=900):
    """BUSY badge that flips into LAZY at t_flip."""
    f = clamp((t - t_flip) / 0.3)
    sy = abs(math.cos(f * math.pi)) if 0 < f < 1 else 1.0
    lab, col = ('BUSY', YEL) if f < 0.5 else ('LAZY', RED)
    dx, dy = shake(t, t_flip + 0.15, 22, 0.45)
    badge(cr, 540 + dx, cy + dy, lab, col, 1, 1, sy)

def sweat(cr, x, y, t, a=1.0):
    for k in range(3):
        ph = (t * 1.6 + k / 3) % 1
        px = x + (k - 1) * 70; py = y + ph * 120
        cr.new_path(); cr.move_to(px, py - 18); cr.curve_to(px + 12, py, px + 10, py + 12, px, py + 12)
        cr.curve_to(px - 10, py + 12, px - 12, py, px, py - 18); cr.set_source_rgba(0.5, 0.75, 1, a * (1 - ph)); cr.fill()

def envelope(cr, x, y, s, col=WHITE, a=1.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -50, -34, 100, 68, 8); cr.set_source_rgba(0, 0, 0, a); cr.fill_preserve(); stroke(cr, col, a, 4 / max(s, .2))
    cr.new_path(); cr.move_to(-50, -30); cr.line_to(0, 8); cr.line_to(50, -30); stroke(cr, col, a, 4 / max(s, .2))
    cr.restore()

def phone(cr, x, y, s, a=1.0, ring=0.0, col=WHITE):
    cr.save(); cr.translate(x, y); cr.scale(s, s); cr.rotate(math.sin(ring * 60) * 0.2 * (ring > 0))
    rrect(cr, -40, -72, 80, 144, 14); cr.set_source_rgba(0, 0, 0, a); cr.fill_preserve(); stroke(cr, col, a, 5)
    cr.new_path(); cr.arc(0, 56, 6, 0, 2 * math.pi); cr.set_source_rgba(*col, a); cr.fill()
    cr.restore()

def clockface(cr, x, y, r, frac, col=WHITE, a=1.0, label=None):
    cr.new_path(); cr.arc(x, y, r, 0, 2 * math.pi); stroke(cr, col, a, 5)
    if frac > 0:
        cr.new_path(); cr.move_to(x, y); cr.arc(x, y, r - 10, -math.pi / 2, -math.pi / 2 + 2 * math.pi * frac); cr.close_path()
        cr.set_source_rgba(*col, a * 0.35); cr.fill()
    ang = -math.pi / 2 + 2 * math.pi * frac
    cr.new_path(); cr.move_to(x, y); cr.line_to(x + (r - 18) * math.cos(ang), y + (r - 18) * math.sin(ang)); stroke(cr, col, a, 6)
    if label: text(cr, label, x, y + r + 50, 44, col, a, fam='Luckiest Guy')

def bar(cr, x, y, w, h, frac, col=WHITE, a=1.0, fillcol=None):
    rrect(cr, x, y, w, h, h / 2); stroke(cr, col, a, 4)
    if frac > 0.002:
        rrect(cr, x + 7, y + 7, max(h - 14, (w - 14) * clamp(frac)), h - 14, (h - 14) / 2); cr.set_source_rgba(*(fillcol or col), a); cr.fill()


# ======================= FIVE-TO-NINE scenes =======================
def block(cr, cx, cy, w, h, label, col, a=1.0, sc=1.0, fill=None, cage=0.0, sub=None, lw=7):
    if a <= 0.01 or sc <= 0.001: return
    cr.save(); cr.translate(cx, cy); cr.scale(sc, sc)
    rrect(cr, -w / 2, -h / 2, w, h, 28)
    cr.set_source_rgba(*(fill or (0, 0, 0)), a); cr.fill_preserve(); stroke(cr, col, a, lw)
    text(cr, label, 0, -8 if sub else 4, h * 0.46, col if not fill else (0, 0, 0), a, fam='Luckiest Guy')
    if sub: text(cr, sub, 0, h * 0.3, h * 0.15, col if not fill else (0, 0, 0), a)
    if cage > 0:
        n = 6
        for k in range(n):
            x = -w / 2 + (k + 0.5) * w / n
            y0 = -h / 2 - 40; y1 = lerp(y0, h / 2 + 40, clamp(cage * 1.3 - k * 0.05))
            cr.new_path(); cr.move_to(x, y0); cr.line_to(x, y1); stroke(cr, col, a, 9)
        cr.new_path(); cr.move_to(-w / 2 - 20, -h / 2 - 40); cr.line_to(w / 2 + 20, -h / 2 - 40); stroke(cr, col, a * clamp(cage * 3), 10)
    cr.restore()

def desk(cr, x, a=1.0, col=GRAY):
    cr.new_path(); cr.move_to(x - 170, GROUND - 170); cr.line_to(x + 170, GROUND - 170); stroke(cr, col, a, 8)
    for dx in (-150, 150):
        cr.new_path(); cr.move_to(x + dx, GROUND - 170); cr.line_to(x + dx, GROUND); stroke(cr, col, a, 6)
    rrect(cr, x + 10, GROUND - 300, 150, 110, 8); stroke(cr, col, a, 5)

def tv(cr, x, y, s, a=1.0, glow=0.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    if glow > 0:
        for k in range(6, 0, -1):
            rrect(cr, -150 - k * 14, -95 - k * 14, 300 + k * 28, 190 + k * 28, 20 + k * 6); cr.set_source_rgba(0.55, 0.7, 1, 0.035 * glow * a); cr.fill()
    rrect(cr, -150, -95, 300, 190, 16); cr.set_source_rgba(0.08, 0.1, 0.16, a); cr.fill_preserve(); stroke(cr, WHITE, a, 6)
    cr.new_path(); cr.move_to(-50, 95); cr.line_to(-80, 140); cr.move_to(50, 95); cr.line_to(80, 140); stroke(cr, WHITE, a, 5)
    cr.restore()

def couch(cr, x, a=1.0):
    rrect(cr, x - 200, GROUND - 160, 400, 110, 30); cr.set_source_rgba(0.12, 0.12, 0.12, a); cr.fill_preserve(); stroke(cr, GRAY, a, 5)
    rrect(cr, x - 230, GROUND - 210, 60, 170, 24); stroke(cr, GRAY, a, 5)
    rrect(cr, x + 170, GROUND - 210, 60, 170, 24); stroke(cr, GRAY, a, 5)

def cover(cr, a, t=0.0):
    text(cr, "YOUR 9-5 ISN'T", 540, 640, 120, WHITE, a, fam='Luckiest Guy', outline=16)
    text(cr, 'THE TRAP', 540, 790, 170, YEL, a, fam='Luckiest Guy', outline=18)
    pawn(cr, 330, GROUND, 300, GRAY, False, a)
    tv(cr, 760, GROUND - 200, 0.85, a, 1.0)

# ---------- A: hook ----------
def scene_A(cr, t):
    ca = 1 - ease(t, 0.75, 0.3)
    if ca > 0: cover(cr, ca, t)
    if t > 0.7:
        s1 = spring(t, 0.7, 8, 12)
        block(cr, 540, 740, 640, 200, '9 TO 5', WHITE, 1, clamp(s1), sub='THE JOB')
        if t > ws(2):  # isn't the trap -> crossed "TRAP?" label
            text(cr, 'NOT THE TRAP', 540, 880, 50, (0.6, 0.6, 0.6), ease(t, ws(2), 0.3))
    if t > ws(5) - 0.1:
        u = ease(t, ws(5) - 0.1, 0.35)
        # 9-5 block slides up and dims, 5-9 block drops in caged
        cr.save(); cr.translate(0, -u * 0)
        s2 = spring(t, ws(6) - 0.1, 8, 12)
        dx, dy = shake(t, ws(6) + 0.3, 20, 0.4)
        block(cr, 540 + dx, 1130 + dy + (1 - clamp(s2)) * 600, 640, 200, '5 TO 9', RED, clamp(s2 * 2), 1.0, sub='YOUR EVENINGS', cage=clamp((t - ws(6) - 0.2) / 0.6))
        cr.restore()
    pawn(cr, 160, GROUND, 230, GRAY) if t > 0.7 else None

# ---------- B: who owns what ----------
def scene_B(cr, t):
    a = ease(t, PS[2] - 0.2, 0.3)
    x0, x1, y = 90, 990, 760
    hx = lambda h: x0 + (x1 - x0) * h / 24
    text(cr, 'YOUR 24 HOURS', 540, 620, 48, (0.75, 0.75, 0.75), a)
    rrect(cr, x0, y - 50, x1 - x0, 100, 20); stroke(cr, WHITE, a, 4)
    for h, lab in ((0, '12AM'), (9, '9'), (17, '5'), (21, '9'), (24, '12')):
        text(cr, lab, hx(h), y + 90, 32, (0.6, 0.6, 0.6), a)
    # sleep segments dim
    for h0, h1 in ((0, 7), (23, 24)):
        rrect(cr, hx(h0) + 6, y - 44, hx(h1) - hx(h0) - 12, 88, 14); cr.set_source_rgba(0.15, 0.15, 0.15, a); cr.fill()
    if t > ws(12) - 0.1:
        f = ease(t, ws(12) - 0.1, 0.5)
        rrect(cr, hx(9) + 6, y - 44, (hx(17) - hx(9) - 12) * f, 88, 14); cr.set_source_rgba(*GRAY, 1); cr.fill()
        text(cr, 'BOSS', (hx(9) + hx(17)) / 2, y, 44, WHITE, f, fam='Luckiest Guy')
        # boss pawn (gray, bigger) with tie
        s = spring(t, ws(12) - 0.1, 8, 12)
        pawn(cr, 330, GROUND, 400 * clamp(s), GRAY)
        text(cr, 'BOSS', 330, GROUND - 470, 40, GRAY, clamp(s))
    pawn(cr, 760, GROUND, 300, GRAY if t < ws(17) else WHITE, t >= ws(17))
    if t > ws(17) - 0.1:
        f = ease(t, ws(17) - 0.1, 0.5)
        rrect(cr, hx(17) + 6, y - 44, (hx(21) - hx(17) - 12) * f, 88, 14); cr.set_source_rgba(*YEL, 1); cr.fill()
        text(cr, 'NOBODY', 540, 960, 120, YEL, clamp(spring(t, ws(17) - 0.1, 8, 12)), fam='Luckiest Guy', outline=10, glow=True)
        cr.new_path(); cr.move_to(hx(19), y + 50); cr.curve_to(hx(19), y + 160, 760, 1020, 760, GROUND - 330); stroke(cr, YEL, f * 0.8, 3, [10, 8])
    if t > ws(21) - 0.1:
        text(cr, '?', 860, GROUND - 400, 120, WHITE, ease(t, ws(21) - 0.1, 0.3), fam='Luckiest Guy')

# ---------- C: the TV ----------
def scene_C(cr, t):
    couch(cr, 360)
    sink = ease(t, ws(43), 0.8) * 40
    pawn(cr, 360, GROUND - 90 + sink * 0.5, 300, GRAY, sy=1 - sink / 300)
    tv(cr, 820, GROUND - 260, 0.9, 1, 0.6 + 0.4 * math.sin(t * 13) ** 2)
    # light beam
    cr.new_path(); cr.move_to(690, GROUND - 300); cr.line_to(420, GROUND - 420); cr.line_to(420, GROUND - 200); cr.close_path()
    cr.set_source_rgba(0.55, 0.7, 1, 0.08 + 0.05 * math.sin(t * 13) ** 2); cr.fill()
    if t > ws(34) - 0.1:
        s = spring(t, ws(34) - 0.1, 8, 12)
        text(cr, '2.5 HRS', 540, 620, 170, WHITE, clamp(s), fam='Luckiest Guy', outline=10, scale=lerp(1.4, 1, clamp(s)))
        text(cr, 'A DAY. WATCHING TV.', 540, 740, 46, (0.75, 0.75, 0.75), ease(t, ws(40), 0.3))
    if t > ws(43) - 0.1 and t < PS[8] - 0.05:
        # day counter flicking
        n = int(1 + 364 * ease(t, ws(43), 1.0))
        text(cr, f'DAY {n}', 540, 860, 70, YEL, 1, fam='Luckiest Guy')
    if t > PS[8] - 0.1:
        u = ease(t, ws(48) - 0.2, 1.2)
        n = int(round(912 * u))
        dx, dy = shake(t, ws(51), 16, 0.35)
        text(cr, f'{n:,}', 540 + dx, 880 + dy, 150, YEL, ease(t, PS[8] - 0.1, 0.3), fam='Luckiest Guy', glow=True, outline=10)
        text(cr, 'HOURS / YEAR', 540, 990, 44, WHITE, ease(t, ws(49), 0.3))
    if t > PS[8] - 0.1:
        for k in range(18):
            ph = ((t * 0.9 + k / 18) % 1)
            x = 820 + math.cos(k * 2.3) * 40; y = GROUND - 260
            clockface(cr, x + (k % 3 - 1) * 260 * ph, y - ph * 700, 22, (k / 18), (0.6, 0.6, 0.6), 0.6 * (1 - ph))

# ---------- D: five months for free ----------
def scene_D(cr, t):
    tv(cr, 540, GROUND - 230, 1.1, 1, 0.8 + 0.2 * math.sin(t * 13) ** 2)
    for k in range(5):
        st = ws(55) + k * 0.12
        s = spring(t, st, 9, 13)
        if s <= 0: continue
        x0 = 160 + k * 190; y0 = 760
        # pages fly into TV on "given away"
        g = ease(t, ws(61) + k * 0.12, 0.6)
        x = lerp(x0, 540, g); y = lerp(y0, GROUND - 230, g); sc = max(0.001, clamp(s) * (1 - g * 0.9))
        cr.save(); cr.translate(x, y); cr.rotate(g * 2.5)
        calendar(cr, 0, 0, 160 * sc, 180 * sc, f'MONTH', 1 - g * 0.3, f'{k + 1}')
        cr.restore()
    if t < ws(61):
        text(cr, 'FULL-TIME JOB', 540, 600, 70, WHITE, ease(t, ws(59) - 0.1, 0.3), fam='Luckiest Guy')
    if t > ws(63) - 0.1:
        s = spring(t, ws(63) - 0.1, 8, 12)
        dx, dy = shake(t, ws(64), 22, 0.4)
        text(cr, '$0', 540 + dx, 760 + dy, 260, RED, clamp(s), fam='Luckiest Guy', outline=12, scale=lerp(1.6, 1, clamp(s)))
        text(cr, 'FOR FREE', 540, 930, 70, RED, ease(t, ws(64), 0.3), fam='Luckiest Guy')

# ---------- E: same job, same traffic, same tired ----------
LX, RX = 300, 780
def scene_E(cr, t):
    pawn(cr, LX, GROUND, 320, GRAY); text(cr, 'YOU', LX, GROUND + 70, 40, GRAY)
    pawn(cr, RX, GROUND, 320, WHITE, True)
    if t > ws(70) - 0.1:
        s = spring(t, ws(70) - 0.1, 9, 13)
        cr.save(); cr.translate(RX, GROUND - 470); cr.scale(max(s, 1e-3), max(s, 1e-3)); cr.rotate(-0.08)
        rrect(cr, -130, -45, 260, 90, 16); cr.set_source_rgb(0, 0, 0); cr.fill_preserve(); stroke(cr, YEL, 1, 5)
        text(cr, '"LUCKY"', 0, 4, 52, YEL, fam='Luckiest Guy'); cr.restore()
    rows = [(ws(71), 'JOB'), (ws(73), 'TRAFFIC'), (ws(75), 'TIRED')]
    for k, (st, lab) in enumerate(rows):
        if t < st - 0.1: continue
        s = clamp(spring(t, st - 0.1, 9, 13))
        y = 640 + k * 120
        text(cr, lab, LX, y, 50, WHITE, s, fam='Luckiest Guy'); text(cr, lab, RX, y, 50, WHITE, s, fam='Luckiest Guy')
        text(cr, '=', 540, y, 80, YEL, s)
        if lab == 'TIRED':
            sweat(cr, LX, GROUND - 440, t); sweat(cr, RX, GROUND - 440, t)

# ---------- F: seven to nine ----------
def scene_F(cr, t):
    a = ease(t, PS[15] - 0.2, 0.3)
    # clock 7 -> 9 (arc fill)
    fr = ease(t, ws(80), 1.1)
    cx, cy, r = 260, 720, 130
    cr.new_path(); cr.arc(cx, cy, r, 0, 2 * math.pi); stroke(cr, WHITE, a, 5)
    a0 = -math.pi / 2 + 2 * math.pi * 7 / 12
    cr.new_path(); cr.move_to(cx, cy); cr.arc(cx, cy, r - 12, a0, a0 + 2 * math.pi * 2 / 12 * fr); cr.close_path(); cr.set_source_rgba(*YEL, 0.5 * a); cr.fill()
    ang = a0 + 2 * math.pi * 2 / 12 * fr
    cr.new_path(); cr.move_to(cx, cy); cr.line_to(cx + (r - 25) * math.cos(ang), cy + (r - 25) * math.sin(ang)); stroke(cr, WHITE, a, 7)
    text(cr, '7-9 PM', cx, cy + r + 55, 52, YEL, a, fam='Luckiest Guy')
    # pawn builds a staircase of blocks
    n = int(1 + 6 * ease(t, ws(84), 2.0))
    for k in range(n):
        x = 470 + k * 80; h = 50 + k * 45
        rrect(cr, x, GROUND - h, 70, h, 8); cr.set_source_rgba(1, 1, 1, 0.12 + 0.12 * k); cr.fill_preserve(); stroke(cr, WHITE, 1, 3)
    px = 470 + (n - 1) * 80 + 35; ph = 50 + (n - 1) * 45
    pawn(cr, px, GROUND - ph, 220, WHITE, True)
    if t > ws(85) - 0.1:
        text(cr, 'THE THING', 780, 600, 64, WHITE, ease(t, ws(85) - 0.1, 0.3), fam='Luckiest Guy')
    if t > ws(87) - 0.1:
        s = spring(t, ws(87) - 0.1, 8, 12)
        text(cr, 'PAY: $0', 780, 690, 54, (0.7, 0.7, 0.7), clamp(s), fam='Luckiest Guy')
    if t > ws(90) - 0.1:
        s = spring(t, ws(90) - 0.1, 8, 14)
        dx, dy = shake(t, ws(90) + 0.1, 20, 0.4)
        cr.save(); cr.translate(540 + dx, 1000 + dy); cr.rotate(-0.12); cr.scale(lerp(2.0, 1, clamp(s)), lerp(2.0, 1, clamp(s)))
        rrect(cr, -190, -80, 380, 160, 18); stroke(cr, YEL, clamp(s), 10)
        text(cr, '...YET', 0, 6, 110, YEL, clamp(s), fam='Luckiest Guy'); cr.restore()

# ---------- G: overnight success ----------
def scene_G(cr, t):
    g = ease(t, ws(91), 1.8)
    text(cr, '1 YEAR LATER', 540, 600, 84, YEL, ease(t, ws(91) - 0.1, 0.3), fam='Luckiest Guy')
    text(cr, '2 HRS x 365 = 730 HRS', 540, 690, 46, WHITE, ease(t, ws(93), 0.3))
    pawn(cr, LX, GROUND, 300, GRAY)
    pawn(cr, RX, GROUND, lerp(300, 560, g), WHITE, True)
    cr.new_path(); n = 40
    for i in range(int(n * g) + 1):
        u = i / n; x = lerp(560, 1010, u); y = lerp(1300, 760, u ** 1.8)
        (cr.move_to if i == 0 else cr.line_to)(x, y)
    stroke(cr, WHITE, 0.9, 3, [10, 8])
    if t > ws(98) - 0.15:
        s = spring(t, ws(98) - 0.15, 8, 12)
        cr.save(); cr.translate(540, 900); cr.rotate(0.05); cr.scale(max(s, 1e-3), max(s, 1e-3))
        rrect(cr, -380, -120, 760, 240, 12); cr.set_source_rgb(0.95, 0.95, 0.92); cr.fill()
        text(cr, 'THE DAILY NEWS', 0, -80, 30, (0.2, 0.2, 0.2))
        text(cr, '"OVERNIGHT', 0, -10, 76, (0, 0, 0), fam='Luckiest Guy'); text(cr, 'SUCCESS"', 0, 70, 76, (0, 0, 0), fam='Luckiest Guy')
        cr.restore()
        # cross out "overnight" with 365 days tally
        if t > ws(99) + 0.25:
            d = ease(t, ws(99) + 0.25, 0.25)
            cr.new_path(); cr.move_to(170, 890); cr.line_to(170 + 560 * d, 890); stroke(cr, RED, 1, 10)
            text(cr, '365 NIGHTS', 760, 1080, 60, RED, d, fam='Luckiest Guy')

# ---------- H: the twist ----------
def scene_H(cr, t):
    if t < PS[19]:
        pawn(cr, 540, GROUND, 330, WHITE, True)
        s = spring(t, PS[18] - 0.1, 8, 12)
        text(cr, 'THE TWIST', 540, 760, 150, YEL, clamp(s), fam='Luckiest Guy', outline=12, scale=lerp(1.4, 1, clamp(s)))
        return
    # he's still at the desk (never quit)
    shrink = ease(t, ws(119) - 0.1, 1.2)
    deskA = 1 - 0.7 * shrink
    desk(cr, 320, deskA)
    pawn(cr, 320, GROUND - 0, 290, WHITE, True)
    if t > ws(104) - 0.1 and t < PS[20]:
        a = ease(t, ws(104) - 0.1, 0.3)
        text(cr, 'NEVER QUIT', 540, 660, 110, WHITE, a, fam='Luckiest Guy', outline=10)
        text(cr, 'HIS JOB', 540, 780, 80, (0.7, 0.7, 0.7), a, fam='Luckiest Guy')
    if t > PS[20] - 0.1:
        # 9-5 block shrinks, 5-9 block grows bright
        jb = 1 - 0.55 * shrink
        block(cr, 330, 720, 440, 170, '9 TO 5', GRAY, deskA + 0.3, jb)
        eg = spring(t, ws(115) - 0.1, 8, 12)
        block(cr, 790, 720, 440, 170, '5 TO 9', YEL, clamp(eg), lerp(0.6, 1.15, clamp(eg)) + 0.15 * shrink)
        if t > ws(119) - 0.1:
            text(cr, 'JOB = OPTIONAL', 540, 1000, 70, WHITE, ease(t, ws(120), 0.3))

# ---------- I: the clock hits five ----------
def scene_I(cr, t):
    cx, cy, r = 540, 820, 230
    a = ease(t, PS[22] - 0.2, 0.3)
    spin = ease(t, ws(125) - 0.2, 0.9)
    cr.new_path(); cr.arc(cx, cy, r, 0, 2 * math.pi); stroke(cr, WHITE, a, 7)
    for k in range(12):
        an = -math.pi / 2 + k * math.pi / 6
        cr.new_path(); cr.move_to(cx + (r - 30) * math.cos(an), cy + (r - 30) * math.sin(an)); cr.line_to(cx + (r - 8) * math.cos(an), cy + (r - 8) * math.sin(an)); stroke(cr, WHITE, a, 5)
    hour = lerp(3, 5, spin)
    ah = -math.pi / 2 + hour * math.pi / 6; am = -math.pi / 2 + hour * 2 * math.pi
    cr.new_path(); cr.move_to(cx, cy); cr.line_to(cx + 130 * math.cos(ah), cy + 130 * math.sin(ah)); stroke(cr, WHITE, a, 12)
    cr.new_path(); cr.move_to(cx, cy); cr.line_to(cx + 190 * math.cos(am), cy + 190 * math.sin(am)); stroke(cr, WHITE, a, 6)
    if t > ws(127) - 0.1:
        f = ease(t, ws(127) - 0.1, 0.2)
        for k in range(10):
            rr = ((t - ws(127)) * 1.4 + k / 10) % 1
            cr.new_path(); cr.arc(cx, cy, r + 20 + rr * 260, 0, 2 * math.pi); stroke(cr, YEL, f * (1 - rr) * 0.6, 4)
        text(cr, '5:00', cx, cy, 120, YEL, f, fam='Luckiest Guy', outline=10)
    up = ease(t, ws(133) - 0.1, 0.4)
    pawn(cr, 540, GROUND, lerp(260, 340, up), WHITE if t > ws(133) - 0.1 else GRAY, t > ws(133) - 0.1)
    if t > ws(128) - 0.1 and t < ws(133) - 0.1:
        s = clamp(spring(t, ws(128) - 0.1, 8, 12))
        text(cr, 'DAY OVER?', 540, 1180, 80, (0.7, 0.7, 0.7), s, fam='Luckiest Guy')
        if t > ws(131):
            d = ease(t, ws(131), 0.2)
            cr.new_path(); cr.move_to(330, 1180); cr.line_to(330 + 420 * d, 1180); stroke(cr, RED, 1, 10)
    if t > ws(133) - 0.1:
        s = spring(t, ws(133) - 0.1, 8, 12)
        dx, dy = shake(t, ws(133) + 0.05, 20, 0.4)
        text(cr, 'IT STARTS', 540 + dx, 1180 + dy, 130, YEL, clamp(s), fam='Luckiest Guy', outline=12, glow=True, scale=lerp(1.5, 1, clamp(s)))

# ---------- J: loop ----------
def scene_J(cr, t):
    s1 = spring(t, PS[24] - 0.15, 8, 12)
    pawn(cr, 160, GROUND, 230, GRAY)
    block(cr, 540, 740, 640, 200, '9 TO 5', WHITE, 1, clamp(s1), sub='THE JOB')
    if t > ws(137):
        text(cr, 'NOT THE TRAP', 540, 880, 50, (0.6, 0.6, 0.6), ease(t, ws(137), 0.3))
    if t > ws(141) - 0.1:
        s2 = spring(t, ws(141) - 0.1, 8, 12)
        dx, dy = shake(t, ws(141) + 0.3, 20, 0.4)
        block(cr, 540 + dx, 1130 + dy + (1 - clamp(s2)) * 600, 640, 200, '5 TO 9', RED, clamp(s2 * 2), 1.0, sub='YOUR EVENINGS', cage=clamp((t - ws(141) - 0.2) / 0.6))
    # last 0.5 s: crossfade into the cover (= frame 0) for a seamless loop
    c = ease(t, DUR + 0.05, 0.45)
    if c > 0:
        cr.set_source_rgba(0, 0, 0, c); cr.paint(); ground(cr, c); cover(cr, c, t)

SCENES = [(0, scene_A), (2, scene_B), (6, scene_C), (9, scene_D), (11, scene_E), (15, scene_F), (17, scene_G),
          (18, scene_H), (22, scene_I), (24, scene_J)]

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    cr = cairo.Context(surf); cr.set_source_rgb(0, 0, 0); cr.paint()
    idx = 0
    for j, (p, fn) in enumerate(SCENES):
        start = PS[p] - 0.25 if p else 0
        if t >= start: idx = j
    p, fn = SCENES[idx]
    start = PS[p] - 0.25 if p else 0
    ground(cr)
    off = (1 - ease(t, start, 0.3)) * 120 if idx else 0
    cr.save(); cr.translate(off, 0); fn(cr, t); cr.restore()
    if t < DUR + 0.05: captions(cr, t)
    return surf

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'stills':
        for s in sys.argv[2].split(','):
            frame(float(s)).write_to_png(f'stills3/s_{float(s):05.2f}.png')
        sys.exit()
    out = sys.argv[1] if len(sys.argv) > 1 else 'out/video.mp4'
    ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in range(NF):
        surf = frame(f / FPS); ff.stdin.write(bytes(surf.get_data()))
        if f % 300 == 0: print(f, '/', NF, flush=True)
    ff.stdin.close(); ff.wait()
