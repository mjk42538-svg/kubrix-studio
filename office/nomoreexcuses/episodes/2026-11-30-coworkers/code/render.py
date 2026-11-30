# NOMOREEXCUSES — "Three Coworkers" Short (characters with faces). Stickman design system (black bg, dashed ground y=1350,
# glowing white protagonist pawn, gray NPC pawns, top karaoke captions, 1.5px-style white strokes).
# Usage: python3 render.py [stills t1,t2,...]  -> renders frames to ffmpeg (video only)
import cairo, json, math, sys, subprocess, random
W, H, FPS = 1080, 1920, 30
GROUND = 1350
D = json.load(open('/home/claude/nme/work/timing.json'))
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
KEY = {'three','coworkers','never','goal','fear','meeting','hand','excuses','calendar','tomorrow','comfort','chair','break','ten','years','perfect','attendance','late','sick','quit','nobody','company','you','pay','friday','payday','new','job','fire','somebody','one','before'}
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
            if key and norm(s) in ('fear', 'excuses', 'comfort', 'tomorrow', 'payday', 'fire', 'somebody'): col = YEL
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


# ======================= THREE COWORKERS: characters with faces =======================
KEY -= {'you', 'one', 'new'}
FEARC = (0.45, 0.62, 0.95); EXCC = (0.98, 0.55, 0.18); COMC = (0.86, 0.74, 0.52); SIL = (0.24, 0.24, 0.26)
GREEN = (0.35, 0.9, 0.45); PINK = (1.0, 0.55, 0.7)
BLACK = (0, 0, 0)

def P(k): return PS[k]

def line(cr, x0, y0, x1, y1, col, a, lw):
    cr.new_path(); cr.move_to(x0, y0); cr.line_to(x1, y1)
    cr.set_line_cap(cairo.LINE_CAP_ROUND); stroke(cr, col, a, lw)

def face(cr, r, mood, a, fc=BLACK, t=0.0, look=0.0):
    """Face on a head of radius r centred at (0,0)."""
    ex, ey = r * 0.38, -r * 0.05
    lx = look * r * 0.12
    lw = max(3, r * 0.1)
    def dot(x, y, rr):
        cr.new_path(); cr.arc(x, y, rr, 0, 2 * math.pi); cr.set_source_rgba(*fc, a); cr.fill()
    if mood == 'glow':
        for s in (-1, 1):
            for k, al in ((r * 0.26, 0.18), (r * 0.17, 0.4), (r * 0.11, 1)):
                cr.save(); cr.translate(s * ex + lx, ey); cr.scale(1.0, 0.65)
                cr.new_path(); cr.arc(0, 0, k, 0, 2 * math.pi); cr.restore()
                cr.set_source_rgba(1, 0.86, 0.2, a * al); cr.fill()
        return
    if mood in ('scared', 'shock'):
        for s in (-1, 1):
            cr.new_path(); cr.arc(s * ex, ey, r * 0.2, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, a); cr.fill_preserve(); stroke(cr, fc, a, lw * 0.7)
            dot(s * ex + lx * 0.8, ey + r * 0.03, r * 0.08)
        if mood == 'scared':
            for s in (-1, 1):  # worried brows: inner end up
                line(cr, s * (ex + r * 0.22), ey - r * 0.3, s * (ex - r * 0.16), ey - r * 0.45, fc, a, lw)
            cr.new_path(); n = 6
            for k in range(n + 1):
                x = -r * 0.32 + k * r * 0.64 / n; y = r * 0.5 + (r * 0.07 if k % 2 else -r * 0.07)
                (cr.move_to if k == 0 else cr.line_to)(x, y)
            stroke(cr, fc, a, lw * 0.8)
        else:
            cr.new_path(); cr.save(); cr.translate(0, r * 0.5); cr.scale(0.8, 1); cr.arc(0, 0, r * 0.16, 0, 2 * math.pi); cr.restore()
            cr.set_source_rgba(*fc, a); cr.fill()
            for s in (-1, 1):
                line(cr, s * (ex + r * 0.2), ey - r * 0.42, s * (ex - r * 0.18), ey - r * 0.42, fc, a, lw)
        return
    if mood == 'smug':
        for s in (-1, 1):
            dot(s * ex + lx, ey + r * 0.04, r * 0.09)
            line(cr, s * ex - r * 0.17, ey - r * 0.06, s * ex + r * 0.17, ey - r * 0.06, fc, a, lw)  # heavy lids
        line(cr, -ex - r * 0.18, ey - r * 0.36, -ex + r * 0.16, ey - r * 0.3, fc, a, lw)
        line(cr, ex - r * 0.16, ey - r * 0.42, ex + r * 0.18, ey - r * 0.5, fc, a, lw)  # raised brow
        cr.new_path(); cr.move_to(-r * 0.3, r * 0.42); cr.curve_to(-r * 0.05, r * 0.5, r * 0.2, r * 0.48, r * 0.38, r * 0.28)
        stroke(cr, fc, a, lw)
        return
    if mood == 'sleepy':
        for s in (-1, 1):
            cr.new_path(); cr.arc(s * ex, ey - r * 0.02, r * 0.16, 0.15 * math.pi, 0.85 * math.pi); stroke(cr, fc, a, lw)
        cr.new_path(); cr.arc(0, r * 0.22, r * 0.28, 0.2 * math.pi, 0.8 * math.pi); stroke(cr, fc, a, lw)
        # blush
        for s in (-1, 1):
            cr.new_path(); cr.arc(s * r * 0.6, r * 0.25, r * 0.12, 0, 2 * math.pi); cr.set_source_rgba(1, 0.5, 0.45, a * 0.5); cr.fill()
        return
    if mood == 'laugh':
        for s in (-1, 1):
            cr.new_path(); cr.move_to(s * ex - r * 0.15, ey + r * 0.05); cr.line_to(s * ex, ey - r * 0.12); cr.line_to(s * ex + r * 0.15, ey + r * 0.05)
            stroke(cr, fc, a, lw)
        cr.new_path(); cr.arc(0, r * 0.28, r * 0.3, 0, math.pi); cr.close_path(); cr.set_source_rgba(*fc, a); cr.fill()
        return
    if mood == 'angry':
        for s in (-1, 1):
            dot(s * ex + lx, ey + r * 0.05, r * 0.1)
            line(cr, s * (ex + r * 0.22), ey - r * 0.36, s * (ex - r * 0.18), ey - r * 0.18, fc, a, lw * 1.2)
        line(cr, -r * 0.24, r * 0.48, r * 0.24, r * 0.48, fc, a, lw)
        return
    if mood == 'happy':
        for s in (-1, 1): dot(s * ex + lx, ey, r * 0.1)
        cr.new_path(); cr.arc(0, r * 0.18, r * 0.3, 0.15 * math.pi, 0.85 * math.pi); stroke(cr, fc, a, lw)
        return
    if mood == 'sad':
        for s in (-1, 1):
            dot(s * ex + lx, ey + r * 0.05, r * 0.09)
            line(cr, s * (ex + r * 0.2), ey - r * 0.25, s * (ex - r * 0.15), ey - r * 0.35, fc, a, lw)
        cr.new_path(); cr.arc(0, r * 0.62, r * 0.22, 1.15 * math.pi, 1.85 * math.pi); stroke(cr, fc, a, lw)
        return
    # neutral
    for s in (-1, 1): dot(s * ex + lx, ey, r * 0.1)
    line(cr, -r * 0.18, r * 0.42, r * 0.18, r * 0.42, fc, a, lw)

def stick(cr, x, base, h, col, glow=False, a=1.0, mood='neutral', arms=((0.3, 0.15), (0.3, 0.15)), legs=0.16,
          lean=0.0, blob=False, look=0.0, sy=1.0, t=0.0, tremble=0.0, sweat_on=False, sitting=False):
    if a <= 0.01: return
    cr.save()
    if tremble: x += math.sin(t * 70) * tremble
    cr.translate(x, base); cr.scale(1, sy); cr.rotate(lean)
    r = h * 0.15
    hy = -h + r; neck = -h + 2 * r; hip = -h * 0.42; sh = neck + h * 0.07
    lw = h * 0.05
    def limbs():
        cr.new_path()
        if not blob:
            cr.move_to(0, neck); cr.line_to(0, hip)
        if sitting:
            for s in (-1, 1):
                cr.move_to(0, hip); cr.line_to(s * h * 0.05 + h * 0.2, hip + h * 0.02); cr.line_to(s * h * 0.05 + h * 0.22, 0)
        else:
            for s in (-1, 1):
                cr.move_to(0, hip); cr.line_to(s * h * legs, 0)
        for i, s in enumerate((-1, 1)):
            a1, a2 = arms[i]
            ex_ = s * h * 0.2 * math.sin(a1); ey_ = sh + h * 0.2 * math.cos(a1)
            hx = ex_ + s * h * 0.19 * math.sin(a2); hy2 = ey_ + h * 0.19 * math.cos(a2)
            cr.move_to(0 if not blob else s * h * 0.2, sh if not blob else sh + h * 0.08)
            cr.line_to(ex_ + (s * h * 0.12 if blob else 0), ey_ + (h * 0.06 if blob else 0))
            cr.line_to(hx + (s * h * 0.12 if blob else 0), hy2 + (h * 0.06 if blob else 0))
    def bodyblob():
        cr.new_path(); cr.save(); cr.translate(0, (neck + hip) / 2 + h * 0.05); cr.scale(1, 1.1); cr.arc(0, 0, h * 0.27, 0, 2 * math.pi); cr.restore()
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    if glow:
        for k in range(6, 0, -1):
            limbs(); cr.set_source_rgba(1, 1, 1, 0.04 * a); cr.set_line_width(lw + k * 9); cr.stroke()
            cr.new_path(); cr.arc(0, hy, r + k * 4.5, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.03 * a); cr.fill()
    limbs(); cr.set_source_rgba(*col, a); cr.set_line_width(lw); cr.stroke()
    if blob:
        bodyblob(); cr.set_source_rgba(*col, a); cr.fill()
    cr.new_path(); cr.arc(0, hy, r, 0, 2 * math.pi); cr.set_source_rgba(*col, a); cr.fill()
    cr.save(); cr.translate(0, hy); face(cr, r, mood, a, t=t, look=look); cr.restore()
    if sweat_on:
        ph = (t * 1.3) % 1
        px, py = r * 1.05, hy - r * 0.4 + ph * r * 0.9
        cr.new_path(); cr.move_to(px, py - r * 0.25); cr.curve_to(px + r * 0.16, py, px + r * 0.14, py + r * 0.16, px, py + r * 0.16)
        cr.curve_to(px - r * 0.14, py + r * 0.16, px - r * 0.16, py, px, py - r * 0.25); cr.set_source_rgba(0.55, 0.8, 1, a * (1 - ph * 0.6)); cr.fill()
    cr.restore()

def tag(cr, x, y, label, col, a=1.0, sc=1.0):
    if a <= 0.01: return
    cr.save(); font(cr, 46, True, 'Luckiest Guy'); w = cr.text_extents(label).x_advance + 50; cr.restore()
    cr.save(); cr.translate(x, y); sc = max(sc, 1e-3); cr.scale(sc, sc)
    rrect(cr, -w / 2, -38, w, 76, 16); cr.set_source_rgba(*col, a); cr.fill()
    text(cr, label, 0, 3, 46, BLACK, a, fam='Luckiest Guy')
    cr.restore()

def bubble(cr, x, y, s, a, tx, ty, size=44, col=WHITE, tcol=BLACK, sc=1.0):
    if a <= 0.01: return
    cr.save(); font(cr, size, True); w = cr.text_extents(s).x_advance + 56; cr.restore()
    h = size * 1.9
    cr.save(); cr.translate(x, y); sc = max(sc, 1e-3); cr.scale(sc, sc)
    rrect(cr, -w / 2, -h / 2, w, h, h * 0.4); cr.set_source_rgba(*col, a); cr.fill()
    dx, dy = (tx - x) / sc, (ty - y) / sc
    cr.new_path(); cr.move_to(-22, h / 2 - 4); cr.line_to(dx, dy); cr.line_to(22, h / 2 - 4); cr.close_path(); cr.fill()
    text(cr, s, 0, 2, size, tcol, a)
    cr.restore()

def sp(t, t0): return clamp(spring(t, t0, 8, 12), 0, 1.25)

def punch_clock(cr, x, y, a, disp, flash=0.0):
    rrect(cr, x - 130, y - 190, 260, 380, 26); cr.set_source_rgba(0.08, 0.08, 0.09, a); cr.fill_preserve(); stroke(cr, WHITE, a, 6)
    rrect(cr, x - 100, y - 160, 200, 90, 12); cr.set_source_rgba(0, 0, 0, a); cr.fill_preserve(); stroke(cr, (0.4, 0.4, 0.4), a, 3)
    text(cr, disp, x, y - 114, 58, RED if 'AM' not in disp else YEL, a, fam='Luckiest Guy')
    rrect(cr, x - 70, y - 30, 140, 22, 8); cr.set_source_rgba(0.4, 0.4, 0.4, a); cr.fill()
    text(cr, 'TIME CLOCK', x, y + 140, 30, (0.6, 0.6, 0.6), a)
    if flash > 0:
        cr.new_path(); cr.arc(x, y - 20, 150 + 120 * (1 - flash), 0, 2 * math.pi); stroke(cr, YEL, a * flash * 0.8, 6)

def card(cr, x, y, s, a, col=WHITE, sc=1.0):
    if a <= 0.01: return
    cr.save(); cr.translate(x, y); sc = max(sc, 1e-3); cr.scale(sc, sc)
    rrect(cr, -70, -95, 140, 190, 10); cr.set_source_rgba(0.94, 0.92, 0.85, a); cr.fill()
    for k in range(5): line(cr, -50, -50 + k * 26, 50, -50 + k * 26, (0.7, 0.7, 0.65), a, 2)
    text(cr, s, 0, -72, 30, (0.75, 0.1, 0.1), a, fam='Luckiest Guy')
    cr.restore()

# ---------- A: three shadows clock in (also the loop, b = word offset) ----------
def scene_A(cr, t, b=0, cover_a=0.0):
    clicks = [ws(b + 4) - 0.05, ws(b + 5) + 0.05, ws(b + 6) + 0.05]
    times = ['6:57 AM', '6:58 AM', '6:59 AM']
    k = sum(1 for c in clicks if t >= c)
    disp = times[k - 1] if k else '6:56 AM'
    hero_t = ws(b + 7) - 0.1
    if t >= hero_t: disp = '9:04 AM'
    fl = 0.0
    for c in clicks:
        if c <= t < c + 0.4: fl = 1 - (t - c) / 0.4
    punch_clock(cr, 860, 1010, 1, disp, fl)
    xs = [640, 470, 300]
    for i in range(3):
        bump = 0.0
        if t >= clicks[i]: bump = 1 - clamp((t - clicks[i]) / 0.25)
        walk = math.sin(t * 9 + i) * 3
        stick(cr, xs[i] + 30 * bump, GROUND, 330 + i * 10, SIL, mood='glow', a=1, look=1,
              arms=((0.25, 0.1), (1.1 + 0.5 * bump, 1.4 + 0.3 * bump)) , lean=0.03 * walk / 3)
    for i, c in enumerate(clicks):
        if t >= c:
            s = sp(t, c)
            card(cr, 560 + i * 170 - 170, 600, ws(b) and times[i] or times[i], clamp(s), sc=0.8 * s)
    if t >= hero_t:
        s = sp(t, hero_t)
        stick(cr, 120 + 40 * clamp(s), GROUND, 300, WHITE, True, mood='shock', a=clamp(s), look=1)
        card(cr, 140, 850, '9:04', clamp(s), sc=0.7 * clamp(s))
    if cover_a > 0:
        cr.set_source_rgba(0, 0, 0, 0.45 * cover_a); cr.paint()
        text(cr, '3 COWORKERS', 540, 470, 150, YEL, cover_a, fam='Luckiest Guy', outline=14)
        text(cr, 'YOU NEVER MET', 540, 630, 112, WHITE, cover_a, fam='Luckiest Guy', outline=12)

def desk(cr, x, a=1.0, w=360):
    rrect(cr, x - w / 2, 1120, w, 26, 8); cr.set_source_rgba(0.5, 0.5, 0.5, a); cr.fill()
    line(cr, x - w / 2 + 30, 1146, x - w / 2 + 30, GROUND, (0.5, 0.5, 0.5), a, 10)
    line(cr, x + w / 2 - 30, 1146, x + w / 2 - 30, GROUND, (0.5, 0.5, 0.5), a, 10)

# ---------- B: they read your goals ----------
def scene_B(cr, t):
    shadows = ease(t, ws(13) - 0.2, 0.6)
    desk(cr, 330)
    stick(cr, 250, GROUND, 300, WHITE, True, mood='neutral' if t < ws(13) else 'scared', look=-0.5 if t < ws(13) else 1,
          arms=((0.4, 0.3), (1.3, 1.7 + 0.15 * math.sin(t * 14))), t=t, sweat_on=t > ws(17))
    # notepad
    rrect(cr, 150, 470, 520, 330, 16); cr.set_source_rgba(0.95, 0.93, 0.86, 1); cr.fill()
    text(cr, 'MY GOALS', 410, 515, 44, BLACK, 1, fam='Luckiest Guy')
    goals = [('1. START THE BUSINESS', ws(15)), ('2. GET IN SHAPE', ws(17)), ('3. ASK FOR THE RAISE', ws(19))]
    for i, (g, t0) in enumerate(goals):
        text(cr, g, 180, 590 + i * 70, 34, (0.1, 0.1, 0.4), ease(t, t0 - 0.1, 0.25), anchor='l')
    for i, x in enumerate((690, 830, 970)):
        a = 0.35 + 0.65 * shadows
        stick(cr, x, GROUND, 360, SIL, mood='glow', a=a, look=-1, lean=-0.12 * shadows,
              arms=((0.2, 0.1), (0.2, 0.1)))
    if t > ws(9) and t < ws(13):
        text(cr, '?', 330, 860, 90, WHITE, ease(t, ws(10), 0.2), fam='Luckiest Guy')

# ---------- C: FEAR ----------
def scene_C(cr, t):
    if t < P(4) - 0.1:
        s = sp(t, ws(25) - 0.15)
        stick(cr, 540, GROUND, 420 * clamp(s, 0.01), FEARC, mood='scared', t=t, tremble=5, sweat_on=True,
              arms=((0.5, 0.9), (0.5, 0.9)), legs=0.12)
        tag(cr, 540, 760, 'FEAR', FEARC, clamp(s), sc=clamp(s))
        for i, x in enumerate((140, 940)):
            stick(cr, x, GROUND, 330, SIL, mood='glow', a=0.6)
        return
    # meeting
    rrect(cr, 60, 1130, 960, 30, 10); cr.set_source_rgba(0.45, 0.45, 0.45, 1); cr.fill()
    rrect(cr, 640, 470, 360, 210, 14); cr.set_source_rgba(0, 0, 0, 1); cr.fill_preserve(); stroke(cr, WHITE, 1, 4)
    text(cr, 'ANY IDEAS?', 820, 575, 56, WHITE, 1, fam='Luckiest Guy')
    stick(cr, 880, GROUND, 360, GRAY, mood='neutral', arms=((0.3, 0.2), (2.4, 2.6)), look=-1)
    stick(cr, 700, GROUND, 300, GRAY, mood='neutral', look=-1)
    up = 0.0
    if t > ws(31) - 0.2:
        x = t - (ws(31) - 0.2)
        up = clamp(x / 0.35) * (1 - clamp((x - 0.7) / 0.3)) + clamp((x - 1.2) / 0.25) * (1 - clamp((x - 1.6) / 0.3)) * 0.6
    hero_mood = 'scared' if t > ws(31) - 0.2 else 'neutral'
    stick(cr, 300, GROUND, 310, WHITE, True, mood=hero_mood, t=t, sweat_on=t > ws(33),
          arms=((0.35, 0.25), (0.4 + 2.3 * up, 0.5 + 2.4 * up)), look=1)
    # FEAR sits beside, pressing the arm down
    press = up > 0.05 or t > ws(34)
    stick(cr, 480, GROUND, 330, FEARC, mood='scared', t=t, tremble=3, sweat_on=True, look=-1,
          arms=((1.2 if press else 0.4, 1.6 if press else 0.3), (0.3, 0.2)))
    tag(cr, 480, 940, 'FEAR', FEARC, 1, 0.75)
    if t > ws(33) - 0.1:
        bubble(cr, 430, 760, 'What if they laugh?', clamp(sp(t, ws(33) - 0.1)), 470, 880, 42, sc=clamp(sp(t, ws(33) - 0.1)))
    if t > ws(36):
        s = clamp(sp(t, ws(36)))
        text(cr, 'HAND DOWN', 300, 1460, 80, RED, s, fam='Luckiest Guy', scale=s)

# ---------- D: EXCUSES ----------
def scene_D(cr, t):
    s = sp(t, ws(41) - 0.15)
    ex_x = 200
    stamping = 0.0
    hits = [ws(47), ws(48) + 0.05, ws(49) + 0.1]
    for h in hits:
        if h - 0.15 <= t < h + 0.25: stamping = 1 - abs(t - h) / 0.25
    stick(cr, ex_x, GROUND, 400 * clamp(s, 0.01), EXCC, mood='smug', t=t, look=1,
          arms=((0.3, 0.2), (1.4 + 0.9 * stamping, 1.9 + 0.6 * stamping)), lean=-0.05)
    tag(cr, ex_x, 1460, 'EXCUSES', EXCC, clamp(s), clamp(s))
    if t > ws(43) - 0.2:
        ca = ease(t, ws(43) - 0.2, 0.3)
        rrect(cr, 400, 460, 600, 640, 22); cr.set_source_rgba(0, 0, 0, ca); cr.fill_preserve(); stroke(cr, WHITE, ca, 5)
        rrect(cr, 400, 460, 600, 90, 22); cr.set_source_rgba(1, 1, 1, ca); cr.fill()
        text(cr, 'YOUR CALENDAR', 700, 506, 46, BLACK, ca, fam='Luckiest Guy')
        items = ['THE GYM', 'SIDE PROJECT', 'HARD TALK']
        for i, it in enumerate(items):
            y = 640 + i * 150
            rrect(cr, 440, y - 55, 520, 110, 14); stroke(cr, (0.5, 0.5, 0.5), ca, 3)
            text(cr, it, 700, y, 50, WHITE, ca, fam='Luckiest Guy')
            if t > hits[i]:
                d = sp(t, hits[i])
                dx, dy = shake(t, hits[i], 10, 0.25)
                cr.save(); cr.translate(700 + dx, y + dy); cr.rotate(-0.12); cr.scale(lerp(1.6, 1, clamp(d)), lerp(1.6, 1, clamp(d)))
                rrect(cr, -210, -42, 420, 84, 10); cr.set_source_rgba(0.12, 0, 0, clamp(d)); cr.fill_preserve(); stroke(cr, RED, clamp(d), 7)
                text(cr, 'TOMORROW', 0, 2, 60, RED, clamp(d), fam='Luckiest Guy')
                cr.restore()
    if t > ws(53) - 0.1:
        b = clamp(sp(t, ws(53) - 0.1))
        bubble(cr, 330, 600 if t < ws(43) else 1220, 'Tomorrow.', b, 230, 1080 if t >= ws(43) else 960, 50, col=EXCC, sc=b)

# ---------- E: COMFORT ----------
def chair(cr, x, a=1.0, warm=0.0):
    col = (lerp(0.5, 1.0, warm), lerp(0.5, 0.6, warm), lerp(0.5, 0.3, warm))
    rrect(cr, x - 130, 980, 40, 200, 14); cr.set_source_rgba(*col, a); cr.fill()
    rrect(cr, x - 130, 1150, 280, 36, 14); cr.fill()
    line(cr, x + 10, 1186, x + 10, 1300, col, a, 14)
    line(cr, x - 90, GROUND - 6, x + 110, GROUND - 6, col, a, 12)
    if warm > 0:
        for k in range(3):
            ph = (cr_t[0] * 0.7 + k / 3) % 1
            cr.new_path(); xx = x - 60 + k * 70; y0 = 1120 - ph * 260
            cr.move_to(xx, y0)
            for j in range(1, 8): cr.line_to(xx + 14 * math.sin(j * 1.2 + ph * 8), y0 - j * 14)
            stroke(cr, (1, 0.6, 0.3), a * warm * (1 - ph), 5)

cr_t = [0.0]

def scene_E(cr, t):
    cr_t[0] = t
    s = sp(t, ws(59) - 0.15)
    warm = ease(t, ws(67), 0.8)
    chair(cr, 560, 1, warm)
    lounge = ease(t, P(11) - 0.2, 0.5)
    cx = lerp(820, 600, lounge)
    by = lerp(GROUND, 1150, lounge)
    stick(cr, cx, by, 380 * clamp(s, 0.01), COMC, blob=True, mood='sleepy' if t > ws(59) else 'happy', t=t,
          arms=((0.6 + 1.6 * lounge, 1.0 + 1.9 * lounge), (0.6 + 1.6 * lounge, 1.0 + 1.9 * lounge)), legs=0.2,
          lean=-0.12 * lounge, sitting=lounge > 0.5)
    tag(cr, lerp(820, 560, lounge), lerp(760, 700, lounge), 'COMFORT', COMC, clamp(s), clamp(s))
    if t > ws(63) - 0.1 and t < ws(70):
        for k in range(3):
            ph = (t * 0.8 + k / 3) % 1
            text(cr, 'Z', 700 + ph * 120 + k * 10, 860 - ph * 200, 40 + 30 * ph, WHITE, (1 - ph) * ease(t, ws(63) - 0.1, 0.3), fam='Luckiest Guy')
    # hero gets sleepy
    sink = ease(t, ws(72), 1.2)
    stick(cr, 220, GROUND, 310, WHITE, True, mood='sleepy' if t > ws(72) else ('shock' if t > ws(60) else 'neutral'), t=t, look=1,
          sy=lerp(1, 0.88, sink), lean=-0.08 * sink, arms=((0.2 + 0.2 * sink, 0.1), (0.2 + 0.2 * sink, 0.1)))
    if t > ws(70) - 0.05:
        b = clamp(sp(t, ws(70) - 0.05))
        bubble(cr, 470, 560, "you've earned a break...", b, 600, 680, 40, col=COMC, sc=b)

# ---------- F: perfect attendance ----------
def portrait(cr, x, y, col, mood, a, name, blob=False, t=0.0):
    rrect(cr, x - 130, y - 150, 260, 300, 16); cr.set_source_rgba(0.06, 0.06, 0.06, a); cr.fill_preserve(); stroke(cr, YEL, a, 6)
    cr.save(); cr.rectangle(x - 127, y - 147, 254, 294); cr.clip()
    stick(cr, x, y + 260, 360, col, mood=mood, a=a, blob=blob, t=t)
    cr.restore()
    tag(cr, x, y + 190, name, col, a, 0.62)

def scene_F(cr, t):
    a = ease(t, P(13) - 0.2, 0.3)
    mood = 'laugh' if t > ws(83) + 0.2 else 'happy'
    portrait(cr, 220, 740, FEARC, mood, a, 'FEAR', t=t)
    portrait(cr, 540, 740, EXCC, mood, a, 'EXCUSES', t=t)
    portrait(cr, 860, 740, COMC, 'sleepy' if mood != 'laugh' else 'laugh', a, 'COMFORT', blob=True, t=t)
    yrs = clamp((t - ws(75)) / 1.0)
    text(cr, f'{int(10 * yrs)} YEARS', 540, 500, 84, WHITE, ease(t, ws(75) - 0.1, 0.2), fam='Luckiest Guy')
    if t > ws(77) - 0.1:
        s = clamp(sp(t, ws(77) - 0.1))
        text(cr, 'PERFECT ATTENDANCE', 540, 1015, 62, YEL, s, fam='Luckiest Guy', scale=s, glow=True)
    for i, (lab, wi) in enumerate((('NEVER LATE', 79), ('NEVER SICK', 81), ('NEVER QUIT', 83))):
        if t > ws(wi) - 0.1:
            s = clamp(sp(t, ws(wi) - 0.1))
            y = 1110 + i * 80
            text(cr, '✓', 330, y, 56, GREEN, s, fam='Inter')
            text(cr, lab, 380, y, 56, WHITE, s, fam='Luckiest Guy', anchor='l')
    if t > ws(84) + 0.3:
        for i, x in enumerate((220, 540, 860)):
            text(cr, 'HA HA', x + 30, 560 + 10 * math.sin(t * 20 + i), 38, WHITE, ease(t, ws(84) + 0.3, 0.2), fam='Luckiest Guy')

# ---------- G: the twist: they work for YOU ----------
def coin(cr, x, y, a, r=22):
    cr.new_path(); cr.arc(x, y, r, 0, 2 * math.pi); cr.set_source_rgba(*YEL, a); cr.fill()
    text(cr, '$', x, y + 1, r * 1.3, BLACK, a, fam='Luckiest Guy')

def scene_G(cr, t):
    xs = (230, 540, 850)
    cols = (FEARC, EXCC, COMC)
    names = ('FEAR', 'EXCUSES', 'COMFORT')
    swap = ease(t, ws(97) - 0.1, 0.35)
    payday = t > ws(112) - 0.1
    mood = 'laugh' if payday else ('smug' if t > ws(101) else 'neutral')
    for i, x in enumerate(xs):
        stick(cr, x, GROUND, 330, cols[i], blob=(i == 2), mood=mood if i != 0 or payday else 'happy', t=t,
              arms=((0.3, 0.2), (1.2, 2.0)) if t > ws(102) else ((0.3, 0.2), (0.3, 0.2)))
        tag(cr, x, 1440, names[i], cols[i], 1, 0.62)
    top_y = 600
    if t < P(22) - 0.2:
        # org chart lines
        for x in xs:
            line(cr, 540, top_y + 90, x, 980, (0.5, 0.5, 0.5), 1, 4)
        if swap < 1:
            a = 1 - swap
            rrect(cr, 290, top_y - 90, 500, 180, 18); cr.set_source_rgba(0, 0, 0, a); cr.fill_preserve(); stroke(cr, WHITE, a, 5)
            text(cr, 'THE COMPANY', 540, top_y, 64, WHITE, a, fam='Luckiest Guy')
            if t > ws(96):
                d = ease(t, ws(96), 0.25)
                line(cr, 300, top_y - 80, 300 + 480 * d, top_y - 80 + 160 * d, RED, a, 12)
                line(cr, 780, top_y - 80, 780 - 480 * d, top_y - 80 + 160 * d, RED, a, 12)
        if swap > 0:
            s = clamp(sp(t, ws(97) - 0.1))
            stick(cr, 540, top_y + 110, 260 * s + 1, WHITE, True, mood='shock' if t < ws(101) else 'neutral', t=t, a=s,
                  arms=((0.3, 0.2), (1.3, 1.5)) if t > ws(102) else ((0.3, 0.2), (0.3, 0.2)))
            text(cr, 'BOSS: YOU', 540, top_y + 160, 54, YEL, s, fam='Luckiest Guy')
        if t > ws(102):
            for i, x in enumerate(xs):
                for k in range(4):
                    ph = ((t - ws(102)) * 1.2 + k / 4 + i * 0.13) % 1
                    cx = lerp(620, x, ph); cy = lerp(top_y + 10, 870, ph) - 160 * math.sin(ph * math.pi)
                    coin(cr, cx, cy, 1 - ph * 0.4)
    else:
        # Fridays saying "next week", each paying out
        for k in range(5):
            t0 = ws(105) + k * 0.28
            if t < t0: continue
            s = clamp(sp(t, t0))
            x = 140 + k * 200
            rrect(cr, x - 85, 470, 170, 200, 14); cr.set_source_rgba(0, 0, 0, s); cr.fill_preserve(); stroke(cr, WHITE, s, 4)
            rrect(cr, x - 85, 470, 170, 56, 14); cr.set_source_rgba(1, 1, 1, s); cr.fill()
            text(cr, 'FRI', x, 498, 38, BLACK, s, fam='Luckiest Guy')
            text(cr, 'NEXT', x, 575, 40, RED, s * ease(t, ws(108), 0.2), fam='Luckiest Guy')
            text(cr, 'WEEK', x, 625, 40, RED, s * ease(t, ws(109), 0.2), fam='Luckiest Guy')
            for j in range(2):
                ph = ((t - t0) * 0.9 + j / 2) % 1
                tx = xs[k % 3]
                coin(cr, lerp(x, tx, ph), lerp(690, 900, ph) - 60 * math.sin(ph * math.pi), (1 - ph) * s, 18)
        if payday:
            s = clamp(sp(t, ws(112) - 0.1))
            dx, dy = shake(t, ws(112), 18, 0.4)
            text(cr, 'PAYDAY', 540 + dx, 800 + dy, 150, YEL, s, fam='Luckiest Guy', outline=12, glow=True, scale=lerp(1.5, 1, s))

# ---------- H: fire one ----------
def scene_H(cr, t):
    xs = (560, 740, 920); cols = (FEARC, EXCC, COMC); names = ('FEAR', 'EXCUSES', 'COMFORT')
    if t < P(25) - 0.15:
        a = ease(t, P(24) - 0.2, 0.3)
        rrect(cr, 290, 520, 500, 520, 16); cr.set_source_rgba(0.95, 0.93, 0.86, a); cr.fill()
        text(cr, 'NOW HIRING', 540, 600, 64, BLACK, a, fam='Luckiest Guy')
        for k in range(5): line(cr, 340, 690 + k * 60, 740, 690 + k * 60, (0.6, 0.6, 0.6), a, 6)
        if t > ws(118) - 0.1:
            d = ease(t, ws(118) - 0.1, 0.25)
            line(cr, 300, 540, 300 + 480 * d, 540 + 480 * d, RED, 1, 16)
            line(cr, 780, 540, 780 - 480 * d, 540 + 480 * d, RED, 1, 16)
        stick(cr, 150, GROUND, 300, WHITE, True, mood='neutral', t=t, look=1)
        return
    if t < P(27) - 0.15:
        pick = t > ws(125) - 0.1
        hero_arm = ((0.3, 0.2), (1.55, 1.6))
        stick(cr, 220, GROUND, 340, WHITE, True, mood='angry', t=t, arms=hero_arm, look=1)
        # pink slip in hand
        s = max(1e-3, clamp(sp(t, ws(123) - 0.1)))
        cr.save(); cr.translate(440, 1000); cr.rotate(-0.1); cr.scale(s, s)
        rrect(cr, -110, -60, 220, 120, 8); cr.set_source_rgba(*PINK, 1); cr.fill()
        text(cr, "YOU'RE", 0, -22, 40, BLACK, 1, fam='Luckiest Guy'); text(cr, 'FIRED', 0, 26, 48, BLACK, 1, fam='Luckiest Guy')
        cr.restore()
        for i, x in enumerate(xs):
            stick(cr, x, GROUND, 300, cols[i], blob=(i == 2), mood='shock', t=t, tremble=4 if t > ws(123) else 0, sweat_on=t > ws(124), look=-1)
            tag(cr, x, 1440, names[i], cols[i], 1, 0.55)
        if pick:
            # crosshair hops between the three
            u = (t - ws(125)) * 3.2
            i = int(u) % 3; fr = u - int(u)
            x = lerp(xs[i], xs[(i + 1) % 3], ease(fr, 0.6, 0.4))
            cr.new_path(); cr.arc(x, 980, 90, 0, 2 * math.pi); stroke(cr, RED, 1, 6)
            line(cr, x - 120, 980, x + 120, 980, RED, 1, 4); line(cr, x, 860, x, 1100, RED, 1, 4)
            text(cr, 'JUST ONE', 740, 640, 96, RED, ease(t, ws(125), 0.2), fam='Luckiest Guy', outline=8)
            text(cr, '?', x, 760, 90, WHITE, 1, fam='Luckiest Guy')
        return
    # tomorrow: hero clocks in first
    disp = '6:55 AM'
    fl = 0.0
    hit = ws(129) - 0.05
    if hit <= t < hit + 0.4: fl = 1 - (t - hit) / 0.4
    punch_clock(cr, 860, 1010, 1, disp, fl)
    text(cr, 'NEXT MORNING', 540, 560, 96, WHITE, clamp(sp(t, ws(127) - 0.1)), fam='Luckiest Guy', outline=10)
    arrive = ease(t, ws(127), 0.9)
    stick(cr, lerp(200, 650, arrive), GROUND, 340, WHITE, True, mood='angry' if t < hit else 'happy', t=t, look=1,
          arms=((0.3, 0.2), (1.2 + 0.4 * (t > hit), 1.5)))
    if t > hit:
        card(cr, 640, 700, '6:55', clamp(sp(t, hit)), sc=0.8 * clamp(sp(t, hit)))
    if t > ws(130):
        for i, x in enumerate((90, 230, 370)):
            k = clamp((t - ws(130)) / 0.5)
            stick(cr, x - 200 + 200 * k, GROUND, 300, cols[i], blob=(i == 2), mood='shock', t=t, look=1, a=k)

# ---------- I: loop ----------
def scene_I(cr, t):
    if t < P(30) - 0.2:
        a = ease(t, P(29), 0.25)
        stick(cr, 540, GROUND, 330, WHITE, True, mood='sad', t=t, a=a, sy=lerp(1, 0.85, ease(t, ws(135), 0.8)))
        for i, x in enumerate((180, 900)):
            stick(cr, x, GROUND, 330, SIL, mood='glow', a=a * 0.8, look=1 if i == 0 else -1)
        return
    scene_A(cr, t, b=137)
    c = ease(t, DUR + 0.05, 0.45)
    if c > 0:
        cr.set_source_rgba(0, 0, 0, c); cr.paint(); ground(cr, c); scene_A(cr, 0.0, cover_a=1.0) if c > 0.99 else cover_fade(cr, c)

def cover_fade(cr, c):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c2 = cairo.Context(surf)
    c2.set_source_rgb(0, 0, 0); c2.paint(); ground(c2); scene_A(c2, 0.0, cover_a=1.0)
    cr.set_source_surface(surf, 0, 0); cr.paint_with_alpha(c)

SCENES = [(0, scene_A), (1, scene_B), (3, scene_C), (6, scene_D), (10, scene_E), (13, scene_F), (18, scene_G),
          (24, scene_H), (29, scene_I)]
START_OVERRIDE = {29: 0.0}

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    cr = cairo.Context(surf); cr.set_source_rgb(0, 0, 0); cr.paint()
    idx = 0
    for j, (p, fn) in enumerate(SCENES):
        start = PS[p] - START_OVERRIDE.get(p, 0.25) if p else 0
        if t >= start: idx = j
    p, fn = SCENES[idx]
    start = PS[p] - START_OVERRIDE.get(p, 0.25) if p else 0
    ground(cr)
    off = (1 - ease(t, start, 0.3)) * 120 if idx else 0
    cr.save(); cr.translate(off, 0)
    if idx == 0: scene_A(cr, t, cover_a=1 - ease(t, 0.9, 0.3))
    else: fn(cr, t)
    cr.restore()
    if t < DUR + 0.05: captions(cr, t)
    return surf

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'stills':
        import os; os.makedirs('/home/claude/nme/stills', exist_ok=True)
        for s in sys.argv[2].split(','):
            frame(float(s)).write_to_png(f'/home/claude/nme/stills/s_{float(s):05.2f}.png')
        sys.exit()
    out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/nme/out/video.mp4'
    ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in range(NF):
        surf = frame(f / FPS); ff.stdin.write(bytes(surf.get_data()))
        if f % 300 == 0: print(f, '/', NF, flush=True)
    ff.stdin.close(); ff.wait()
