# TRAZOMENTAL 8 Dec 2026 — "Lo imposible duró 46 días" (Roger Bannister / efecto Bannister)
# Improvement focus (improve.md option c, animation): figures with limbs — a run cycle (arms + legs swing, body bob, lean)
# used for every runner, instead of the limb-less pawn figures.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'engine.py')).read())

KEY.update({'imposible', 'cuatro', 'minutos', 'no', 'podía', 'bannister', 'medicina', 'tres', 'cincuenta', 'nueve', 'segundos', 'roto',
            'loco', 'cuarenta', 'seis', 'días', 'otro', 'cambiado', 'cambió', 'sabían', 'podía', 'efecto', 'ti', 'frena', 'negocio',
            'nadie', 'yo', 'límite', 'milla', 'primero', 'tú', 'romper', 'comentarios', 'sígueme', 'puede'})
build_caps()

# ---------- improvement: limbed runner with a run cycle ----------
def runner(cr, x, base, h, t, col=WHITE, a=1.0, speed=1.0, run=True, face=1, lw_k=1.0):
    if a <= 0.01: return
    ph = t * 9.0 * speed if run else 0.0
    bob = abs(math.sin(ph)) * h * 0.04 if run else 0
    lean = 0.22 * face if run else 0.0
    lw = h * 0.085 * lw_k
    cr.save(); cr.translate(x, base - bob)
    hip = (0, -h * 0.48); neck = (math.sin(lean) * h * 0.34, -h * 0.48 - math.cos(lean) * h * 0.34)
    def limb(origin, a1, a2, l1, l2):
        x0, y0 = origin; x1 = x0 + math.sin(a1) * l1; y1 = y0 + math.cos(a1) * l1
        x2 = x1 + math.sin(a2) * l2; y2 = y1 + math.cos(a2) * l2
        cr.new_path(); cr.move_to(x0, y0); cr.line_to(x1, y1); cr.line_to(x2, y2)
        cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_ROUND); stroke(cr, col, a, lw)
    for side, k in ((-1, 0.55), (1, 1.0)):   # back limbs dimmer for depth
        c_ = tuple(v * k + (1 - k) * 0.1 for v in col)
        s = math.sin(ph + (0 if side > 0 else math.pi)) if run else 0
        # legs: thigh swing ±0.8 rad, knee bends on back-swing
        th = face * 0.75 * s if run else -side * 0.13
        kn = th - face * (0.9 + 0.6 * max(0, -s)) if run else th
        x0, y0 = hip; L = h * 0.25
        x1 = x0 + math.sin(th) * L; y1 = y0 + math.cos(th) * L; x2 = x1 + math.sin(kn) * L; y2 = y1 + math.cos(kn) * L
        cr.new_path(); cr.move_to(x0, y0); cr.line_to(x1, y1); cr.line_to(x2, y2)
        cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_ROUND); stroke(cr, c_, a, lw)
        # arms: opposite phase, elbows bent
        ar = -face * 0.9 * s if run else -side * 0.3
        el = ar + face * 1.4 if run else -side * 0.12
        xa, ya = neck[0], neck[1] + h * 0.05; La = h * 0.18
        xb = xa + math.sin(ar) * La; yb = ya + math.cos(ar) * La; xc = xb + math.sin(el) * La * 0.9; yc = yb + math.cos(el) * La * 0.9
        cr.new_path(); cr.move_to(xa, ya); cr.line_to(xb, yb); cr.line_to(xc, yc); stroke(cr, c_, a, lw * 0.85)
    cr.new_path(); cr.move_to(*hip); cr.line_to(*neck); cr.set_line_cap(cairo.LINE_CAP_ROUND); stroke(cr, col, a, lw * 1.5)
    cr.new_path(); cr.arc(neck[0] + math.sin(lean) * h * 0.1, neck[1] - h * 0.11, h * 0.095, 0, 2 * math.pi); fill(cr, col, a)
    cr.restore()

def stopwatch(cr, cx, cy, r, txt, a=1.0, hand=0.0, col_txt=WHITE, ring_col=WHITE):
    if a <= 0.01: return
    rrect(cr, cx - r * 0.18, cy - r * 1.32, r * 0.36, r * 0.22, r * 0.05); fill(cr, ring_col, a)
    cr.new_path(); cr.move_to(cx, cy - r * 1.1); cr.line_to(cx, cy - r); stroke(cr, ring_col, a, r * 0.12)
    cr.new_path(); cr.arc(cx, cy, r, 0, 2 * math.pi); fill(cr, (0.05, 0.05, 0.06), a)
    cr.new_path(); cr.arc(cx, cy, r, 0, 2 * math.pi); stroke(cr, ring_col, a, r * 0.09)
    for k in range(12):
        an = k * math.pi / 6
        cr.new_path(); cr.move_to(cx + r * 0.82 * math.sin(an), cy - r * 0.82 * math.cos(an)); cr.line_to(cx + r * 0.9 * math.sin(an), cy - r * 0.9 * math.cos(an)); stroke(cr, GRAY, a, r * 0.03)
    cr.new_path(); cr.move_to(cx, cy); cr.line_to(cx + r * 0.7 * math.sin(hand), cy - r * 0.7 * math.cos(hand)); stroke(cr, RED, a, r * 0.04)
    text(cr, txt, cx, cy + r * 0.38, r * 0.42, col_txt, a, 'Anton', False)

def wall(cr, cx, base, w, h, a=1.0, label_txt='4:00', broken=0.0, t=0.0, col=WHITE):
    """Brick wall; broken in 0..1 sends the bricks flying."""
    if a <= 0.01: return
    bw, bh = w / 4, h / 6
    for r in range(6):
        off = (bw / 2) if r % 2 else 0
        for c in range(-1, 5):
            x = cx - w / 2 + c * bw + off; y = base - (r + 1) * bh
            if x + bw <= cx - w / 2 - 1 or x >= cx + w / 2 + 1: continue
            x0 = max(x, cx - w / 2); x1 = min(x + bw, cx + w / 2)
            dx = dy = rot = 0
            if broken > 0:
                seed = (r * 7 + c * 13) % 11
                dx = (x0 - cx + 30) * 2.2 * broken + (seed - 5) * 30 * broken
                dy = -(380 - 40 * r) * broken + 1400 * broken ** 2 * 0.6
                rot = (seed - 5) * 0.4 * broken
            cr.save(); cr.translate((x0 + x1) / 2 + dx, y + bh / 2 + dy); cr.rotate(rot)
            rrect(cr, -(x1 - x0) / 2 + 3, -bh / 2 + 3, (x1 - x0) - 6, bh - 6, 4); fill(cr, col, a * (1 - broken) ** 1.5 * (0.85 + 0.15 * ((r + c) % 2)))
            cr.restore()
    if label_txt and broken < 0.05:
        text(cr, label_txt, cx, base - h / 2, h * 0.34, RED, a, 'Anton', False)

def track(cr, a=1.0, y=1240):
    for k in range(4):
        cr.new_path(); cr.move_to(0, y - 60 + k * 30); cr.line_to(1080, y - 60 + k * 30); stroke(cr, DIM, a, 3, [30, 18] if k else None)

def speedlines(cr, t, a=0.6):
    for k in range(10):
        xx_ = 1180 - ((k * 211 + t * 1500) % 1400); yy_ = 520 + (k * 97) % 640
        cr.new_path(); cr.move_to(xx_, yy_); cr.line_to(xx_ + 120, yy_); stroke(cr, GRAY, a, 3)

def mmss(sec): return f'{int(sec // 60)}:{sec % 60:04.1f}'

# ---------- scenes ----------
def S0(cr, t):   # cover: stopwatch at 4:00 and a wall
    stopwatch(cr, 540, 860 - 20 * ease(t, 0, 4), 230, '4:00', 1, hand=0.0, col_txt=RED)
    runner(cr, 220 + 40 * t, 1240, 260, t, GRAY, 0.9)
    wall(cr, 900, 1240, 200, 240, 1, label_txt=None)
    k = 1 - ease(t, 1.3, 0.25)
    if k > 0.01:
        text(cr, 'LO IMPOSIBLE', 540, 260, 140, WHITE, k, 'Anton', False)
        text(cr, 'DURÓ 46 DÍAS', 540, 420, 140, RED, k, 'Anton', False)
    a = ease(t, 1.35, 0.3)
    label(cr, '1 MILLA · 1609 METROS', 262, a); ecg(cr, t, 150, a)

def S1(cr, t):   # everybody believed the body couldn't
    t0 = P[1]
    wall(cr, 720, 1240, 260, 560, ease(t, t0 - 0.1, 0.3))
    for k in range(3):
        u = ((t - t0) * 0.5 + k * 0.33) % 1
        x = lerp(80, 520, min(1, u * 1.4))
        stopped = u * 1.4 >= 1
        runner(cr, x, 1240, 220, t + k, GRAY, 0.9, run=not stopped)
    label(cr, 'EL LÍMITE HUMANO', 262, ease(t, t0, 0.3), red_word='LÍMITE'); ecg(cr, t, 150)

def S2(cr, t):   # 6 May 1954, Bannister, medical student
    t0 = P[2]; track(cr)
    a1 = ease(t, t0, 0.3)
    text(cr, '6 · MAYO · 1954', 540, 520, 96, WHITE, a1, 'Anton', False)
    text(cr, 'OXFORD', 540, 620, 40, (0.6, 0.6, 0.62), a1, 'DejaVu Sans Mono', True, spacing=6)
    ra = ease(t, ws(31) - 0.1, 0.4)
    runner(cr, 540, 1240, 340, t, WHITE, ra, run=t > ws(37))
    if ra > 0:
        text(cr, 'R. BANNISTER', 540, 760, 52, RED, ra, 'DejaVu Sans Mono', True, spacing=3)
        text(cr, 'ESTUDIANTE DE MEDICINA', 540, 830, 30, WHITE, ease(t, ws(34), 0.3), 'DejaVu Sans Mono', True, spacing=2)
    label(cr, 'EL INTENTO', 262, a1); ecg(cr, t, 150, fast=t > ws(37))

def S3(cr, t):   # 3:59
    t0 = P[4] - 0.15; track(cr); speedlines(cr, t)
    u = ease(t, t0, (ws(44) - t0) * 0.95)
    sec = lerp(225.0, 239.4, u)
    stopwatch(cr, 540, 640, 200, mmss(sec)[:4] if sec < 239.4 else '3:59.4', 1, hand=sec * 2 * math.pi / 60, col_txt=RED if sec >= 239.3 else WHITE)
    runner(cr, 540, 1240, 320, t, WHITE, 1, speed=1.3)
    label(cr, 'CRONÓMETRO', 262, ease(t, t0, 0.3)); ecg(cr, t, 150, fast=True)

def S4(cr, t):   # impossible, broken
    t0 = P[5]; hit = ws(46) - 0.08
    wall(cr, 540, 1240, 300, 560, 1, broken=ease(t, hit, 1.2))
    runner(cr, lerp(-100, 700, ease(t, t0 - 0.3, (hit - t0) + 0.6)), 1240, 320, t, WHITE, 1, speed=1.4)
    a = ease(t, t0, 0.2)
    text(cr, 'IMPOSIBLE', 540, 500, 130, WHITE, a * (1 - 0.6 * ease(t, hit, 0.2)), 'Anton', False)
    if t > hit:
        cr.new_path(); cr.move_to(170, 520); cr.line_to(910, 480); stroke(cr, RED, ease(t, hit, 0.15), 22)
    label(cr, '3:59.4', 262, ease(t, t0, 0.3), red_word='3:59.4')

def S5(cr, t):   # 46 days later, another one
    t0 = P[6]; d0 = P[7]
    nd = int(clamp((t - d0) / 1.4) * 46)
    cr.save(); cr.translate(540, 640); s = 0.9 + 0.1 * spring(t, t0, 8, 12); cr.scale(s, s)
    rrect(cr, -190, -200, 380, 400, 24); fill(cr, (0.06, 0.06, 0.07), 1); rrect(cr, -190, -200, 380, 400, 24); stroke(cr, WHITE, 0.9, 4)
    rrect(cr, -190, -200, 380, 90, 24); fill(cr, RED, 1)
    text(cr, 'DÍA', 0, -155, 44, WHITE, 1, 'DejaVu Sans Mono', True, spacing=4)
    text(cr, str(max(1, nd)) if t > d0 else '1', 0, 50, 200, WHITE, 1, 'Anton', False)
    cr.restore()
    ra = ease(t, ws(59) - 0.1, 0.3)
    if ra > 0:
        runner(cr, lerp(-150, 1250, ease(t, ws(59) - 0.1, 2.4)), 1240, 300, t, (0.75, 0.75, 0.77), 1, speed=1.3)
        text(cr, 'J. LANDY · 3:57.9', 540, 880, 40, RED, ra, 'DejaVu Sans Mono', True, spacing=2)
    label(cr, 'DESPUÉS', 262, ease(t, t0, 0.3)); ecg(cr, t, 150)

def S6(cr, t):   # and another, and another
    t0 = P[8]
    count = 2 + sum(1 for i in (67, 69, 71) if t > ws(i) - 0.1)
    for k, wi in enumerate((65, 67, 69, 71)):
        st = ws(wi) - 0.15
        if t < st: continue
        runner(cr, lerp(-120, 1260, clamp((t - st) / 1.6)), 1240 - 8 * k, 260 + 15 * (k % 2), t + k, (0.6, 0.6, 0.62) if k % 2 else WHITE, 1, speed=1.2 + 0.1 * k)
    text(cr, str(count), 540, 620, 260 * (0.85 + 0.15 * spring(t, ws(71) - 0.1, 9, 14)), RED, ease(t, t0, 0.2), 'Anton', False)
    text(cr, 'BAJO 4:00', 540, 800, 44, WHITE, ease(t, t0, 0.2), 'DejaVu Sans Mono', True, spacing=4)
    label(cr, 'Y OTRO. Y OTRO.', 262, ease(t, t0, 0.3))

def S7(cr, t):   # the body didn't change; only the belief did
    t0 = P[9]; ch = ws(81) - 0.1
    for k, (x, yr) in enumerate(((330, '1953'), (750, '1954'))):
        runner(cr, x, 1240, 300, 0, WHITE, ease(t, t0 + 0.15 * k, 0.3), run=False)
        text(cr, yr, x, 1300 - 640, 40, (0.6, 0.6, 0.62), ease(t, t0 + 0.15 * k, 0.3), 'DejaVu Sans Mono', True)
    text(cr, '=', 540, 1060, 110, WHITE, ease(t, t0 + 0.3, 0.3), 'DejaVu Sans Mono', True)
    a = ease(t, ch, 0.25)
    if a > 0:
        for k, x in enumerate((330, 750)):
            bx, by = x, 780
            rrect(cr, bx - 150, by - 50, 300, 100, 20); fill(cr, (0.05, 0.05, 0.06), a); rrect(cr, bx - 150, by - 50, 300, 100, 20); stroke(cr, RED if k else GRAY, a, 3)
            text(cr, 'SE PUEDE' if k else 'NO SE PUEDE', bx, by, 32, RED if k else GRAY, a, 'DejaVu Sans Mono', True)
    label(cr, 'LO ÚNICO QUE CAMBIÓ', 262, ease(t, t0, 0.3), red_word='CAMBIÓ')

def S8(cr, t):   # the name
    t0 = P[11]
    label(cr, 'EL EFECTO BANNISTER', 262, ease(t, t0, 0.25), red_word='BANNISTER', box=False, underline=ease(t, t0 + 0.3, 0.8))
    stopwatch(cr, 540, 720, 200, '3:59', ease(t, t0, 0.3), hand=5.9, col_txt=RED)
    for k in range(5):
        runner(cr, lerp(-150, 1250, ((t - t0) * 0.35 + k * 0.2) % 1), 1240, 220, t + k, WHITE if k == 0 else GRAY, ease(t, t0 + 0.1 * k, 0.3))

def spotlight(cr, x, a=1.0):
    pat = cairo.LinearGradient(0, 300, 0, 1240); pat.add_color_stop_rgba(0, 1, 1, 1, 0.0); pat.add_color_stop_rgba(1, 1, 1, 1, 0.13 * a)
    cr.new_path(); cr.move_to(x - 40, 300); cr.line_to(x + 40, 300); cr.line_to(x + 220, 1240); cr.line_to(x - 220, 1240); cr.close_path()
    cr.set_source(pat); cr.fill()
    cr.save(); cr.translate(x, 1240); cr.scale(1, 0.16); cr.new_path(); cr.arc(0, 0, 230, 0, 2 * math.pi); cr.restore(); fill(cr, WHITE, 0.08 * a)

def S9(cr, t):   # you
    t0 = P[12]; spotlight(cr, 540, ease(t, t0, 0.4))
    runner(cr, 540, 1240, 400 * (0.9 + 0.1 * spring(t, t0, 8, 12)), 0, WHITE, run=False)
    label(cr, 'TÚ', 262, ease(t, t0, 0.3))

WALLS = [('NO SOY DE ESOS', 102, 250, 520), ('NADIE EN MI FAMILIA', 110, 830, 640), ('GENTE COMO YO...', 116, 540, 420)]
def S10(cr, t):  # your own 4-minute walls
    t0 = P[13]; spotlight(cr, 540, 0.7)
    runner(cr, 540, 1240, 380 * (1 - 0.1 * ease(t, ws(120), 0.5)), 0, (0.8, 0.8, 0.82), run=False)
    for k, wx in enumerate((190, 890)):
        wa = ease(t, ws(WALLS[k][1]) - 0.1, 0.3)
        if wa > 0: wall(cr, wx, 1240, 150, 340, wa * 0.8, label_txt=None, col=GRAY)
    for s_, wi, bx, by in WALLS:
        a = ease(t, ws(wi) - 0.1, 0.18)
        if a <= 0: continue
        font(cr, 34, 'DejaVu Sans Mono', True); tw = cr.text_extents(s_).x_advance
        sc = 0.7 + 0.3 * spring(t, ws(wi) - 0.1, 10, 14); bx = clamp(bx, tw / 2 + 60, 1080 - tw / 2 - 60)
        cr.save(); cr.translate(bx, by); cr.scale(sc, sc)
        rrect(cr, -tw / 2 - 24, -38, tw + 48, 76, 14); fill(cr, (0.05, 0.05, 0.06), a); rrect(cr, -tw / 2 - 24, -38, tw + 48, 76, 14); stroke(cr, RED, a, 3)
        text(cr, s_, 0, 0, 34, WHITE, a, 'DejaVu Sans Mono', True)
        cr.restore()
    label(cr, 'TUS MUROS', 262, ease(t, t0, 0.3), red_word='MUROS')

def S11(cr, t):  # it's not a limit, it's your 4-minute mile — someone has to be first. Why not you?
    t0 = P[14]; go = P[15]; hit = ws(140) - 0.05
    wall(cr, 800, 1240, 240, 480, 1, label_txt='4:00', broken=ease(t, hit, 1.2))
    if t < go: runner(cr, 300, 1240, 320, 0, WHITE, run=False)
    else: runner(cr, lerp(300, 1100, ease(t, go, (hit - go) + 0.9) ** 1.2), 1240, 320, t, WHITE, 1, speed=1.4)
    q = ease(t, P[16], 0.25)
    if q > 0:
        text(cr, '¿POR QUÉ', 540, 520, 130, WHITE, q, 'Anton', False)
        text(cr, 'NO TÚ?', 540, 680, 150 * (0.85 + 0.15 * spring(t, P[16], 9, 13)), RED, q, 'Anton', False)
    label(cr, 'EL PRIMERO' if t > go else 'TU MILLA', 262, ease(t, t0, 0.3), red_word='PRIMERO')

def S12(cr, t):  # comment trigger + follow
    t0 = P[17]; a = ease(t, t0, 0.3); sc = 0.85 + 0.15 * spring(t, t0, 9, 13)
    cr.save(); cr.translate(540, 700); cr.scale(sc, sc)
    rrect(cr, -440, -170, 880, 340, 30); fill(cr, (0.06, 0.06, 0.07), a); rrect(cr, -440, -170, 880, 340, 30); stroke(cr, WHITE, a * 0.8, 3)
    cr.new_path(); cr.arc(-360, -90, 38, 0, 2 * math.pi); fill(cr, WHITE, a)
    text(cr, '@tú', -300, -90, 38, (0.7, 0.7, 0.7), a, 'DejaVu Sans Mono', True, anchor='l')
    text(cr, '¿QUÉ IMPOSIBLE', 0, -5, 70, WHITE, a, 'Anton', False)
    text(cr, 'VAS A ROMPER?', 0, 85, 70, RED, a, 'Anton', False)
    for k in range(3):
        cr.new_path(); cr.arc(300 + k * 34, -90, 9, 0, 2 * math.pi); fill(cr, WHITE, a * (0.3 + 0.7 * (math.sin(t * 8 - k) > 0)))
    cr.restore()
    fa = ease(t, ws(154) - 0.1, 0.25)
    if fa > 0:
        s = 0.8 + 0.2 * spring(t, ws(154) - 0.1, 9, 13)
        cr.save(); cr.translate(540, 1080); cr.scale(s, s)
        rrect(cr, -210, -50, 420, 100, 50); fill(cr, RED, fa); text(cr, 'SEGUIR', 0, 2, 52, WHITE, fa, 'Anton', False)
        cr.restore()
    label(cr, 'COMENTA', 262, a)

def S13(cr, t):  # share
    t0 = P[18]; a = ease(t, t0, 0.3)
    cr.save(); cr.translate(540, 700); s = 1 + 0.05 * math.sin(t * 5); cr.scale(s, s)
    cr.new_path(); cr.move_to(-200, 160); cr.curve_to(-200, -40, -60, -120, 120, -120)
    cr.set_line_cap(cairo.LINE_CAP_ROUND); stroke(cr, WHITE, a, 70)
    cr.new_path(); cr.move_to(110, -230); cr.line_to(260, -120); cr.line_to(110, -10); cr.close_path(); fill(cr, WHITE, a)
    cr.restore()
    for k in range(4):
        runner(cr, lerp(-150, 1250, ((t - t0) * 0.4 + k * 0.25) % 1), 1240, 200, t + k, WHITE if k == 0 else GRAY, a)
    label(cr, 'ENVÍASELO', 262, a, red_word='ENVÍASELO')

def SLOOP(cr, t):   # last beat = cover image (loop)
    stopwatch(cr, 540, 860, 230, '4:00', 1, hand=0.0, col_txt=RED)
    wall(cr, 900, 1240, 200, 240, 1, label_txt=None)

SCENES[:] = [(0, S0), (P[1] - 0.15, S1), (P[2] - 0.15, S2), (P[4] - 0.15, S3), (P[5] - 0.15, S4), (P[6] - 0.15, S5),
             (P[8] - 0.15, S6), (P[9] - 0.15, S7), (P[11] - 0.15, S8), (P[12] - 0.12, S9), (P[13] - 0.12, S10),
             (P[14] - 0.15, S11), (P[17] - 0.15, S12), (P[18] - 0.15, S13), (DUR - 0.03, SLOOP)]
FLASH[:] = [(ws(46) - 0.08, 0.9, 1.0), (P[11] - 0.1, 0.6, 0.6), (ws(140) - 0.05, 0.9, 1.0), (P[16] - 0.05, 0.6, 0.6)]
SHAKE[:] = [(0, 0.35, 14), (ws(46) - 0.08, 0.45, 20), (ws(140) - 0.05, 0.45, 20)]
if __name__ == '__main__': main()
