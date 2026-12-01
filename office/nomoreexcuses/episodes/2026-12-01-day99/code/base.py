# NOMOREEXCUSES toolkit (stickman design system, faces, tags, bubbles)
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

