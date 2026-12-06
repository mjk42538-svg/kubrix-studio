# NOMOREEXCUSES 6 Dec 2026 — "Who keeps the fire?" graphic stickman Short (music-driven, no narration).
# Style from the user's 4 references (6 Dec): thin-line stickmen with round heads on a dark night set, small caps labels,
# monospace header + big DAY counter, warm gold glow for the winner, elimination of personified traits.
# Usage: python3 render.py                -> out/video.mp4 (silent)
#        python3 render.py stills 1,5,9   -> stills/s_<t>.png
import cairo, math, sys, subprocess, random, os
W, H, FPS = 1080, 1920, 30
DUR = 31.0
GROUND = 1420
NF = int(DUR * FPS)
OUT = os.path.dirname(os.path.abspath(__file__))

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(t, t0, d=0.4):
    x = clamp((t - t0) / d); return 1 - (1 - x) ** 3
def lerp(a, b, x): return a + (b - a) * x
def spring(t, t0, k=8.0, w=13.0):
    x = t - t0
    if x <= 0: return 0.0
    return 1 - math.exp(-k * x) * math.cos(w * x)
WHITE = (1, 1, 1); GRAY = (0.55, 0.55, 0.58); DIM = (0.32, 0.32, 0.34); GOLD = (1.0, 0.78, 0.25); RED = (0.95, 0.22, 0.2)

# ---------------- timeline ----------------
T_HYPE_OUT = 4.2; T_RAIN0, T_MOT_OUT, T_RAIN1 = 6.0, 8.6, 10.4
T_WIND, T_EGO_OUT = 11.6, 12.4; T_SLEEP, T_TAL_OUT = 14.0, 16.8
T_DARK0, T_DARK1 = 17.4, 20.6; T_365 = 24.0; T_L1, T_L2, T_ASK = 24.9, 26.4, 28.0
DAYK = [(0, 1), (1.6, 1), (4.2, 4), (6.0, 6), (8.6, 19), (11.0, 30), (12.4, 47), (14.0, 60), (16.8, 120),
        (17.4, 125), (20.6, 200), (T_365, 365)]
def day_at(t):
    if t <= 0: return 1
    for (a, da), (b, db) in zip(DAYK, DAYK[1:]):
        if t <= b:
            x = (t - a) / (b - a) if b > a else 1
            if b == T_365: x = x ** 1.6
            return int(round(lerp(da, db, x)))
    return 365
def candles_at(t):          # DISCIPLINE lights one small candle per "day" from day 6 on (visual: up to 150)
    d = day_at(t)
    return 0 if d < 6 else min(len(SLOTS), int((d - 5) * len(SLOTS) / 360) + 1)

# candle slots: row 0 on the ground line going left from x=840, then rows lower down the ground band
SLOTS = []
for row, (y, x0, x1, sp) in enumerate([(GROUND, 830, 70, 26), (GROUND + 70, 1040, 40, 30), (GROUND + 150, 1050, 30, 30),
                                       (GROUND + 240, 1050, 30, 30)]):
    x = x0
    while x >= x1:
        SLOTS.append((x + (row % 2) * 11, y, 1.0 + row * 0.12)); x -= sp
SLOTS = SLOTS[:150]

# ---------------- drawing helpers ----------------
def font(cr, size, fam='Anton', bold=False):
    cr.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)
def text(cr, s, x, y, size, col=WHITE, a=1.0, fam='Anton', bold=False, anchor='c', outline=0, scale=1.0, glow=0):
    if a <= 0.01 or not s: return 0
    cr.save(); font(cr, size, fam, bold); e = cr.text_extents(s)
    cr.translate(x, y); cr.scale(scale, scale)
    ox = {'c': -e.x_bearing - e.width / 2, 'l': -e.x_bearing, 'r': -e.x_bearing - e.width}[anchor]
    cr.move_to(ox, -e.y_bearing - e.height / 2); cr.text_path(s)
    if glow:
        for k in (glow * 2.4, glow * 1.5, glow * 0.8):
            cr.set_source_rgba(*col, 0.08 * a); cr.set_line_width(k); cr.stroke_preserve()
    if outline:
        cr.set_source_rgba(0, 0, 0, a); cr.set_line_width(outline); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
    cr.set_source_rgba(*col, a); cr.fill(); cr.restore()
    return e.x_advance * scale
def glowdot(cr, x, y, r, col, a):
    if a <= 0.005: return
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(0.35, *col, a * 0.35); g.add_color_stop_rgba(1, *col, 0)
    cr.set_source(g); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()

def flame(cr, x, y, s, t, seed=0, a=1.0, gold=False):
    """teardrop flame whose base sits at (x, y); s = height in px"""
    if a <= 0.01 or s < 1: return
    fl = 1 + 0.10 * math.sin(t * 17 + seed) + 0.06 * math.sin(t * 29 + seed * 2)
    sway = 0.12 * math.sin(t * 9 + seed)
    glowdot(cr, x, y - s * 0.45, s * 2.6, (1, 0.6, 0.2), 0.32 * a)
    for k, (col, sc) in enumerate([((1, 0.45, 0.1), 1.0), ((1, 0.78, 0.25), 0.72), ((1, 0.97, 0.8), 0.42)]):
        h = s * sc * fl; w = s * 0.42 * sc
        cr.save(); cr.translate(x, y - (s - s * sc) * 0.1)
        cr.new_path(); cr.move_to(0, 0)
        cr.curve_to(-w, -h * 0.05, -w * 0.9, -h * 0.6, sway * s, -h)
        cr.curve_to(w * 0.9, -h * 0.6, w, -h * 0.05, 0, 0); cr.close_path()
        cr.set_source_rgba(*col, a); cr.fill(); cr.restore()

def smoke(cr, x, y, t, t0, a=1.0):
    if t < t0 or t > t0 + 2.5: return
    for i in range(6):
        k = (t - t0) * 1.0 - i * 0.18
        if k < 0: continue
        cr.arc(x + math.sin(k * 4 + i) * 14, y - k * 120, 8 + k * 20, 0, 2 * math.pi)
        cr.set_source_rgba(0.6, 0.6, 0.6, clamp(0.35 - k * 0.15) * a); cr.fill()

def stick(cr, x, base, h, col, t=0, arms=(200, -20), legs=(8, -8), walk=0.0, lean=0.0, a=1.0, lying=False, sit=False,
          elbows=None, glow=0.0, headtilt=0.0):
    """thin-line stickman. arms = angles (deg) of left/right arm from straight down (+ = towards that side's outside).
    returns dict of hand points."""
    cr.save(); cr.translate(x, base)
    if lying: cr.rotate(-math.pi / 2); cr.translate(0, 0)
    cr.rotate(math.radians(lean))
    lw = h * 0.055
    leg = h * 0.45; body = h * 0.33; hr = h * 0.11; arm = h * 0.34
    hip = (0, -leg) if not sit else (0, -leg * 0.55)
    if walk:
        ph = math.sin(walk); legs = (20 * ph, -20 * ph); arms = (arms[0], arms[1]) if arms != (200, -20) else (200, -20)
    pts = []
    def seg(p, ang, ln):
        r = math.radians(ang); return (p[0] + math.sin(r) * ln, p[1] + math.cos(r) * ln)
    if sit:
        k1 = (hip[0] + leg * 0.5, hip[1]); f1 = (k1[0], 0); k2 = (hip[0] + leg * 0.45, hip[1] - 4); f2 = (k2[0] + 6, 0)
        L = [(hip, k1, f1), (hip, k2, f2)]
    else:
        L = [(hip, seg(hip, legs[0], leg)), (hip, seg(hip, legs[1], leg))]
    neck = (hip[0], hip[1] - body); sh = (neck[0], neck[1] + body * 0.12)
    hands = {}
    AR = []
    for side, ang in (('l', arms[0]), ('r', arms[1])):
        a2 = -ang if side == 'l' else ang
        if elbows and side in elbows:
            e = seg(sh, a2, arm * 0.5); hnd = seg(e, a2 + (elbows[side] if side == 'r' else -elbows[side]), arm * 0.5)
            AR.append((sh, e, hnd))
        else:
            hnd = seg(sh, a2, arm); AR.append((sh, hnd))
        hands[side] = hnd
    head = (neck[0] + math.sin(math.radians(headtilt)) * hr, neck[1] - hr * 1.05)
    def draw_all(color, alpha, width):
        cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
        for chain in L + AR:
            cr.move_to(*chain[0])
            for p in chain[1:]: cr.line_to(*p)
        cr.move_to(*hip); cr.line_to(*neck)
        cr.set_source_rgba(*color, alpha); cr.set_line_width(width); cr.stroke()
        cr.arc(*head, hr, 0, 2 * math.pi); cr.fill()
    if glow > 0 and a > 0.01:
        for k in (6, 4, 2.5):
            draw_all(GOLD if col == GOLD else col, 0.06 * glow * a, lw * k)
    if a > 0.01: draw_all(col, a, lw)
    # face dots (eyes) for character
    cr.restore()
    # map hands to world coords
    out = {}
    for k, (hx, hy) in hands.items():
        if lying:
            hx, hy = hy * -1, hx  # rotate -90: (x,y)->(y,-x)
            hx, hy = -hy, hx
        c, s = math.cos(math.radians(lean)), math.sin(math.radians(lean))
        out[k] = (x + hx * c - hy * s, base + hx * s + hy * c)
    out['head'] = (x + head[0], base + head[1])
    return out

def label(cr, s, x, y, col=WHITE, a=1.0, size=27):
    text(cr, s, x, y, size, col, a, fam='DejaVu Sans', bold=True)

def bubble(cr, s, x, y, t, t0, t1, col=WHITE, size=34):
    if not (t0 <= t <= t1): return
    k = spring(t, t0); a = clamp((t1 - t) / 0.2)
    text(cr, s, x, y, size, col, a, fam='DejaVu Sans', bold=True, scale=0.6 + 0.4 * min(1.2, k), outline=6)

# ---------------- characters ----------------
X = dict(hype=150, ego=345, tal=545, mot=740, dis=930)
H0 = 300

def scene(cr, t):
    # background
    dark = clamp((t - T_DARK0) / 0.6) * clamp((T_DARK1 - t) / 0.6)
    gold = ease(t, T_365 - 0.3, 1.2)
    cr.set_source_rgb(0.03, 0.03, 0.035); cr.paint()
    # warm ambient from candles
    nc = candles_at(t)
    warm = min(1.0, nc / 150) * (1 - dark * 0.7)
    g = cairo.LinearGradient(0, GROUND - 700, 0, GROUND + 300)
    g.add_color_stop_rgba(0, 0.5, 0.33, 0.08, 0); g.add_color_stop_rgba(1, 0.55, 0.36, 0.1, 0.35 * warm + 0.4 * gold)
    cr.set_source(g); cr.rectangle(0, 0, W, H); cr.fill()
    # moon
    ma = 1 - dark
    glowdot(cr, 860, 520, 170, (1, 0.96, 0.85), 0.25 * ma)
    for i in range(16):
        ang = i * math.pi / 8 + t * 0.05
        cr.move_to(860 + math.cos(ang) * 60, 520 + math.sin(ang) * 60); cr.line_to(860 + math.cos(ang) * 92, 520 + math.sin(ang) * 92)
    cr.set_source_rgba(1, 1, 0.9, 0.18 * ma); cr.set_line_width(2); cr.stroke()
    cr.arc(860, 520, 38, 0, 2 * math.pi); cr.set_source_rgba(1, 0.98, 0.88, ma); cr.fill()
    # mountain silhouette
    cr.move_to(560, GROUND); cr.line_to(640, 820); cr.line_to(700, 760); cr.line_to(790, 780); cr.line_to(860, GROUND); cr.close_path()
    cr.set_source_rgba(0.13, 0.13, 0.14, 1); cr.fill()
    cr.move_to(-20, GROUND); cr.line_to(120, 1060); cr.line_to(260, 1150); cr.line_to(380, GROUND); cr.close_path()
    cr.set_source_rgba(0.09, 0.09, 0.1, 1); cr.fill()
    # ground band with stone cracks
    gg = cairo.LinearGradient(0, GROUND, 0, H)
    gg.add_color_stop_rgb(0, 0.22, 0.21, 0.19); gg.add_color_stop_rgb(0.5, 0.12, 0.115, 0.11); gg.add_color_stop_rgb(1, 0.02, 0.02, 0.02)
    cr.set_source(gg); cr.rectangle(0, GROUND, W, H - GROUND); cr.fill()
    rnd = random.Random(4)
    cr.set_line_width(1.6)
    for i in range(70):
        x0 = rnd.uniform(0, W); y0 = rnd.uniform(GROUND + 10, GROUND + 330)
        cr.move_to(x0, y0); cr.line_to(x0 + rnd.uniform(-60, 60), y0 + rnd.uniform(-14, 14))
    cr.set_source_rgba(0.05, 0.05, 0.05, 0.6); cr.stroke()
    cr.move_to(0, GROUND); cr.line_to(W, GROUND); cr.set_source_rgba(0.45, 0.43, 0.4, 0.7); cr.set_line_width(2); cr.stroke()

    # rain
    if T_RAIN0 - 0.3 < t < T_RAIN1 + 0.4:
        ra = clamp((t - T_RAIN0 + 0.3) / 0.4) * clamp((T_RAIN1 + 0.4 - t) / 0.4)
        rnd = random.Random(7)
        cr.set_line_width(2)
        for i in range(160):
            x0 = rnd.uniform(-100, W + 50); sp = rnd.uniform(1500, 2300); off = rnd.uniform(0, 2000)
            y0 = (off + t * sp) % 2000 - 80
            cr.move_to(x0 + y0 * 0.08, y0); cr.line_to(x0 + y0 * 0.08 + 5, y0 + 46)
        cr.set_source_rgba(0.7, 0.75, 0.85, 0.35 * ra); cr.stroke()
        cr.rectangle(0, 0, W, 180); cr.set_source_rgba(0.12, 0.12, 0.14, 0.9 * ra); cr.fill()
    # wind
    if T_WIND - 0.4 < t < T_EGO_OUT + 1.0:
        wa = clamp((t - T_WIND + 0.4) / 0.3) * clamp((T_EGO_OUT + 1.0 - t) / 0.4)
        rnd = random.Random(11)
        cr.set_line_width(3)
        for i in range(26):
            y0 = rnd.uniform(800, 1300); sp = rnd.uniform(1800, 2600); off = rnd.uniform(0, 1600)
            x0 = (off + t * sp) % 1600 - 300
            cr.move_to(x0, y0); cr.curve_to(x0 + 80, y0 - 10, x0 + 160, y0 + 10, x0 + 240, y0)
        cr.set_source_rgba(0.85, 0.85, 0.9, 0.35 * wa); cr.stroke()

    # DISCIPLINE's candle row (behind characters)
    for i in range(nc):
        cx, cy, sc = SLOTS[i]
        born = i  # pop-in for the newest candles
        newest = i >= nc - 2 and t < T_365
        cr.rectangle(cx - 4 * sc, cy - 16 * sc, 8 * sc, 16 * sc); cr.set_source_rgba(0.93, 0.9, 0.82, 1); cr.fill()
        fa = 1.0 if not (T_DARK0 < t < T_DARK1) else 0.55 + 0.45 * abs(math.sin(t * 3 + i))
        flame(cr, cx, cy - 16 * sc, 17 * sc * (1.25 if newest else 1), t, seed=i * 1.7, a=fa)

    # ---- HYPE: huge torch, jumps, burns out on day 4, walks off left
    x = X['hype']; base = GROUND
    if t < T_HYPE_OUT + 3.2:
        out_k = ease(t, T_HYPE_OUT + 0.9, 2.0)
        x = X['hype'] - out_k * 420
        jump = abs(math.sin(t * 7)) * 34 if t < T_HYPE_OUT - 0.4 else 0
        walking = t > T_HYPE_OUT + 0.9
        hn = stick(cr, x, base - jump, H0, GRAY if t > T_HYPE_OUT else WHITE, t,
                   arms=(150 if t < T_HYPE_OUT else 20, 160 if t < T_HYPE_OUT else 15),
                   walk=t * 9 if walking else 0, lean=(0 if t < T_HYPE_OUT else -8), headtilt=(0 if t < T_HYPE_OUT else 25))
        hx, hy = hn['r']
        # torch stick
        cr.move_to(hx, hy + 30); cr.line_to(hx + 6, hy - 70); cr.set_source_rgba(0.6, 0.45, 0.3, 1); cr.set_line_width(10); cr.stroke()
        size = 140 if t < T_HYPE_OUT - 0.6 else lerp(140, 0, clamp((t - (T_HYPE_OUT - 0.6)) / 0.6))
        size *= 1 + 0.25 * math.sin(t * 11) if t < T_HYPE_OUT - 0.6 else 1
        flame(cr, hx + 6, hy - 70, size, t, 1)
        smoke(cr, hx + 6, hy - 80, t, T_HYPE_OUT)
        label(cr, 'HYPE', x, base - jump - H0 - 40, WHITE if t < T_HYPE_OUT else GRAY)
        bubble(cr, "LET'S GOOO!", x + 70, base - H0 - 160, t, 1.7, 3.6, WHITE, 36)
        bubble(cr, 'out of fuel...', x + 40, base - H0 - 110, t, T_HYPE_OUT + 0.1, T_HYPE_OUT + 2.0, GRAY, 30)

    # ---- EGO: torch held high with crown, flexes, wind blows it out, blames wind, walks off left
    if t < T_EGO_OUT + 3.6:
        x = X['ego']; out_k = ease(t, T_EGO_OUT + 1.3, 2.2); x -= out_k * 620
        lit = t < T_EGO_OUT
        flex = T_WIND - 1.6 < t < T_EGO_OUT
        hn = stick(cr, x, GROUND, H0, WHITE if lit else GRAY, t,
                   arms=(130 if flex else 40, 170 if flex or t < T_WIND - 1.6 else 160) if lit else (30, 70 if t < T_EGO_OUT + 1.3 else 15),
                   elbows={'l': -90} if flex else None,
                   walk=t * 9 if t > T_EGO_OUT + 1.3 else 0, lean=(-6 if lit else 0))
        hx, hy = hn['r']; hdx, hdy = hn['head']
        # crown
        if True:
            cx, cy = hdx, hdy - 30
            cr.move_to(cx - 22, cy + 10); cr.line_to(cx - 22, cy - 10); cr.line_to(cx - 11, cy); cr.line_to(cx, cy - 16)
            cr.line_to(cx + 11, cy); cr.line_to(cx + 22, cy - 10); cr.line_to(cx + 22, cy + 10); cr.close_path()
            cr.set_source_rgba(*GOLD, 1 if lit else 0.5); cr.fill()
        cr.move_to(hx, hy + 20); cr.line_to(hx, hy - 55); cr.set_source_rgba(0.6, 0.45, 0.3, 1); cr.set_line_width(9); cr.stroke()
        wind_k = clamp((t - T_WIND) / (T_EGO_OUT - T_WIND))
        sz = 80 * (1 - wind_k ** 2) if t < T_EGO_OUT else 0
        cr.save(); cr.translate(hx, hy - 55); cr.rotate(math.radians(70 * wind_k)); flame(cr, 0, 0, sz, t, 3); cr.restore()
        smoke(cr, hx, hy - 60, t, T_EGO_OUT)
        label(cr, 'EGO', x, GROUND - H0 - 115, WHITE if lit else GRAY)
        bubble(cr, 'LOOK AT ME', x + 40, GROUND - H0 - 190, t, T_WIND - 1.5, T_WIND + 0.3, WHITE, 36)
        bubble(cr, 'UNFAIR!!', x + 30, GROUND - H0 - 170, t, T_EGO_OUT + 0.2, T_EGO_OUT + 1.6, RED, 44)

    # ---- TALENT: lantern + sparkles, lies down "I'll catch up", lantern dies, sleeps; wakes at 365
    x = X['tal']
    lying = T_SLEEP + 0.5 < t
    lant = 1.0 if t < T_SLEEP + 0.5 else clamp(1 - (t - (T_SLEEP + 0.5)) / (T_TAL_OUT - T_SLEEP - 0.5))
    tal_col = WHITE if lant > 0.3 else GRAY
    if t > T_365 + 0.4:
        # wakes and sits up, confused
        stick(cr, x - 40, GROUND, H0, GRAY, t, arms=(40, 30), sit=True, headtilt=20)
        label(cr, 'TALENT', x - 40, GROUND - H0 * 0.75 - 70, GRAY)
        bubble(cr, '???', x - 20, GROUND - H0 - 60, t, T_365 + 0.6, T_ASK + 3, WHITE, 40)
    elif lying:
        stick(cr, x - 10, GROUND - 14, H0, tal_col, t, lying=True, arms=(20, 20), legs=(4, -4))
        label(cr, 'TALENT', x + 70, GROUND - 90, tal_col)
        if t > T_SLEEP + 0.8:
            for i in range(3):
                k = ((t - T_SLEEP) * 0.7 + i / 3) % 1
                text(cr, 'z', x - 160 + k * 40, GROUND - 60 - k * 140, 30 + 20 * k, WHITE, 1 - k, fam='DejaVu Sans', bold=True)
    else:
        stick(cr, x, GROUND, H0, tal_col, t, arms=(20, 35))
        label(cr, 'TALENT', x, GROUND - H0 - 40, tal_col)
        for i in range(3):   # sparkles
            ang = t * 2 + i * 2.1
            sx, sy = x + math.cos(ang) * 70, GROUND - H0 - 10 + math.sin(ang) * 20
            text(cr, '*', sx, sy, 34, WHITE, 0.8, fam='DejaVu Sans', bold=True)
    bubble(cr, "I'll catch up...", x, GROUND - H0 - 120, t, T_SLEEP - 0.1, T_SLEEP + 1.6, WHITE, 32)
    # lantern next to talent
    lx = x + 95 if not lying else x + 150
    if t <= T_365 + 0.4 or True:
        cr.rectangle(lx - 18, GROUND - 52, 36, 50); cr.set_source_rgba(0.4, 0.4, 0.42, 1); cr.set_line_width(4); cr.stroke()
        cr.move_to(lx - 12, GROUND - 52); cr.curve_to(lx - 12, GROUND - 78, lx + 12, GROUND - 78, lx + 12, GROUND - 52); cr.stroke()
        flame(cr, lx, GROUND - 10, 34 * lant, t, 5, a=lant)

    # ---- MOTIVATION: medium candle in hand, rain drowns it on day 19, sits down and fades
    x = X['mot']
    mot_out = t > T_MOT_OUT
    if t < T_MOT_OUT + 4.5:
        fade = 1 - ease(t, T_MOT_OUT + 2.0, 1.5)
        if not mot_out:
            hn = stick(cr, x, GROUND, H0, WHITE, t, arms=(25, 60), elbows={'r': 60})
        else:
            hn = stick(cr, x, GROUND, H0, GRAY, t, arms=(20, 25), sit=True, headtilt=30, a=fade)
        hx, hy = hn['r']
        cr.rectangle(hx - 7, hy - 40, 14, 40); cr.set_source_rgba(0.93, 0.9, 0.82, fade); cr.fill()
        drown = clamp((t - T_RAIN0) / (T_MOT_OUT - T_RAIN0))
        sz = 46 * (1 - drown ** 3) if not mot_out else 0
        flame(cr, hx, hy - 40, sz, t, 7)
        smoke(cr, hx, hy - 45, t, T_MOT_OUT, fade)
        label(cr, 'MOTIVATION', x, GROUND - (H0 if not mot_out else H0 * 0.75) - 85, WHITE if not mot_out else GRAY, fade)
        bubble(cr, 'not today...', x - 10, GROUND - H0 - 120, t, T_MOT_OUT + 0.2, T_MOT_OUT + 1.8, GRAY, 32)

    # ---- DISCIPLINE: tiny candle, shields it from rain/wind/dark, gold at 365
    x = X['dis']
    shield = (T_RAIN0 < t < T_RAIN1) or (T_WIND - 0.3 < t < T_EGO_OUT + 0.5) or (T_DARK0 < t < T_DARK1)
    col = GOLD if t > T_365 - 0.1 else WHITE
    hn = stick(cr, x, GROUND, H0, col, t, arms=(70 if shield else 25, 60), elbows={'r': 70, 'l': 80} if shield else {'r': 70},
               glow=(1.0 if t > T_365 - 0.1 else 0.35), lean=(-4 if shield else 0))
    hx, hy = hn['r']
    cr.rectangle(hx - 5, hy - 20, 10, 20); cr.set_source_rgba(0.93, 0.9, 0.82, 1); cr.fill()
    dsz = 22
    if T_DARK0 < t < T_DARK1:   # nearly dies in the dark test
        k = (t - T_DARK0) / (T_DARK1 - T_DARK0)
        dsz = 22 * (1 - 0.8 * math.sin(math.pi * min(1, k * 1.2)) * (0.75 + 0.25 * math.sin(t * 23)))
    if t > T_365 - 0.1: dsz = 26
    flame(cr, hx, hy - 20, dsz, t, 9)
    label(cr, 'DISCIPLINE', x, GROUND - H0 - 40, col)

    # dark test overlay: vignette + doubts
    if dark > 0:
        cr.set_source_rgba(0, 0, 0, 0.55 * dark); cr.rectangle(0, 0, W, H); cr.fill()
        glowdot(cr, hx, hy - 30, 260, (1, 0.7, 0.3), 0.18 * dark)
        for i, (s, px, py, t0) in enumerate([('WHY BOTHER?', 300, 1000, 17.8), ('NOBODY CARES', 620, 880, 18.5),
                                              ("IT'S NOT WORKING", 380, 760, 19.2)]):
            if t > t0:
                text(cr, s, px, py - (t - t0) * 15, 42, RED, dark * clamp((t - t0) / 0.2), fam='DejaVu Sans Mono', bold=True,
                     scale=0.8 + 0.2 * spring(t, t0))
    # gold bloom at 365
    if gold > 0:
        glowdot(cr, hx, GROUND - 200, 1400, (1, 0.75, 0.3), 0.35 * gold * (1 - 0.4 * ease(t, T_365 + 0.4, 1.0)))
        if t < T_365 + 0.25:
            cr.set_source_rgba(1, 0.92, 0.7, 0.6 * (1 - (t - T_365 + 0.3) / 0.55)); cr.rectangle(0, 0, W, H); cr.fill()

def header(cr, t):
    # frame-0 cover: big title, shrinks into the header at ~1.3 s
    k = ease(t, 1.0, 0.5)
    if k < 1:
        a = 1 - k
        cr.set_source_rgba(0, 0, 0, 0.45 * a); cr.rectangle(0, 120, W, 560); cr.fill()
        text(cr, "WHO'S STILL", W / 2, 260, 150, WHITE, a, outline=10, scale=1 + 0.03 * math.sin(t * 8))
        text(cr, 'BURNING?', W / 2, 430, 190, GOLD, a, outline=10, glow=18, scale=1 + 0.03 * math.sin(t * 8 + 1))
        text(cr, 'DAY 365', W / 2, 600, 80, WHITE, a, outline=8)
        # arrow pointing down at the tiny candle
        ax, ay = X['dis'] - 20, 760 + 18 * math.sin(t * 9)
        cr.move_to(ax, ay); cr.line_to(ax, ay + 200); cr.set_source_rgba(*RED, a); cr.set_line_width(16); cr.stroke()
        cr.move_to(ax - 40, ay + 170); cr.line_to(ax, ay + 230); cr.line_to(ax + 40, ay + 170); cr.close_path(); cr.fill()
    a = k
    if t < T_L1 - 0.2:
        text(cr, "WHO'S STILL BURNING ON DAY 365?", W / 2, 150, 44, WHITE, a, fam='DejaVu Sans Mono', bold=True)
        d = day_at(t)
        pulse = 1 + 0.06 * max(0, math.sin(t * 20)) if t < T_365 else 1 + 0.25 * (1 - ease(t, T_365, 0.5))
        text(cr, f'DAY {d}', W / 2, 270, 120 if t < T_365 else 150, GOLD if t >= T_365 else WHITE, a, outline=8, scale=pulse,
             glow=(16 if t >= T_365 else 0))
    else:
        # payoff lines, typed like ref 3
        l1 = 'THE BIGGEST FIRE DIES FIRST.'; l2 = 'THE SMALLEST ONE NEVER STOPS.'
        n1 = int(clamp((t - T_L1) / 0.9) * len(l1)); n2 = int(clamp((t - T_L2) / 0.9) * len(l2))
        text(cr, l1[:n1], 60, 150, 50, WHITE, 1, fam='DejaVu Sans Mono', bold=True, anchor='l')
        text(cr, l2[:n2], 60, 225, 50, GOLD, 1, fam='DejaVu Sans Mono', bold=True, anchor='l')
        if t > T_ASK:
            s = spring(t, T_ASK)
            cr.set_source_rgba(0, 0, 0, 0.55); cr.rectangle(0, 330, W, 330); cr.fill()
            text(cr, 'WHICH FLAME', W / 2, 420, 110, WHITE, 1, outline=8, scale=0.5 + 0.5 * min(1.15, s))
            text(cr, 'ARE YOU?', W / 2, 560, 130, GOLD, 1, outline=8, scale=0.5 + 0.5 * min(1.15, s), glow=14)
            text(cr, 'comment below', W / 2, 640, 34, WHITE, clamp((t - T_ASK - 0.6) / 0.3), fam='DejaVu Sans', bold=True)

def frame(t):
    sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); cr = cairo.Context(sf)
    # camera: slight push-in + shake on hits
    cam = 1.0 + 0.04 * ease(t, T_DARK0, 3) - 0.04 * ease(t, T_365, 1)
    shake = 0
    for th in (T_HYPE_OUT, T_MOT_OUT, T_EGO_OUT, T_365):
        if th <= t < th + 0.3: shake = 10 * (1 - (t - th) / 0.3)
    cr.save()
    cr.translate(W / 2 + random.uniform(-shake, shake), GROUND - 300 + random.uniform(-shake, shake)); cr.scale(cam, cam)
    cr.translate(-W / 2, -(GROUND - 300))
    scene(cr, t); cr.restore()
    header(cr, t)
    # loop fade into frame-0 look over the final 0.5 s
    if t > DUR - 0.5:
        cr.set_source_rgba(0, 0, 0, (t - (DUR - 0.5)) / 0.5 * 0.9); cr.paint()
    return sf

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'stills':
        os.makedirs(f'{OUT}/stills', exist_ok=True)
        for s in sys.argv[2].split(','):
            frame(float(s)).write_to_png(f'{OUT}/stills/s_{s}.png')
        sys.exit()
    os.makedirs(f'{OUT}/out', exist_ok=True)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', f'{OUT}/out/video.mp4'],
                         stdin=subprocess.PIPE)
    for f in range(NF):
        p.stdin.write(bytes(frame(f / FPS).get_data()))
    p.stdin.close(); p.wait()
