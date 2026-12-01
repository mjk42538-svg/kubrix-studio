# NOMOREEXCUSES — "Quit on Day 99" Short. One continuous world (hero vs. a wall) + an always-moving DAY / RESULT / WALL HUD
# (improve.md aspect #2). Reuses the characters-with-faces toolkit (base.py, from the 30 Nov coworkers Short).
# Usage: python3 render.py [stills t1,t2,...] | python3 render.py out.mp4
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import random

KEY = {'quitting', 'ninety-nine', 'never', 'zero', 'laugh', 'comfort', 'week', 'ninety-eight', 'pain', 'nothing', 'quits', 'wall',
       'one', 'thick', 'muscle', 'money', 'skills', 'followers', 'everything', 'fail', 'rent', 'keys', 'number', 'follow', 'day', 'more',
       'result', 'thirty', 'sixty', 'starting', 'starts'}
YELW = {'ninety-nine', 'zero', 'quits', 'thick', 'everything', 'keys', 'number', 'pain', 'nothing'}
def nk(w): return ''.join(ch for ch in w.lower() if ch.isalpha() or ch == '-').strip('-')

def captions(cr, t):
    if t < 1.0: return
    k = max([i for i, s in enumerate(PS) if s - 0.12 <= t] or [-1])
    if k < 0: return
    p = PH[k]
    nxt = PS[k + 1] if k + 1 < len(PS) else DUR + 1
    if t > p['end'] + 0.9 and t < nxt - 0.12: return
    items = []
    for i in range(p['w0'], p['w1'] + 1):
        w = WORDS[i]['w'].strip('"“”')
        key = nk(w) in KEY
        items.append((i, w.upper() if key else w, key))
    lines = []; cur = []; cw = 0
    for it in items:
        size = 92 if it[2] else 60
        font(cr, size, it[2]); wd = cr.text_extents(it[1]).x_advance + 22
        if cw + wd > 960 and cur: lines.append((cur, cw)); cur = []; cw = 0
        cur.append((it, size, wd)); cw += wd
    if cur: lines.append((cur, cw))
    y0 = 270 - (len(lines) - 1) * 55
    for li, (ln, lw) in enumerate(lines):
        x = 540 - lw / 2; y = y0 + li * 110
        for (i, s, key), size, wd in ln:
            st = ws(i)
            if t < st - 0.05: x += wd; continue
            pop = spring(t, st - 0.05, 9, 14)
            sc = 0.7 + 0.3 * pop
            speaking = WORDS[i]['s'] - 0.05 <= t <= WORDS[i]['e'] + 0.1
            col = WHITE if (key or speaking) else (0.78, 0.78, 0.78)
            if key and nk(s) in YELW: col = YEL
            text(cr, s, x + (wd - 22) / 2, y, size, col, clamp(pop * 1.4), bold=key or speaking, glow=key, scale=sc, outline=8)
            x += wd

COMC = (0.86, 0.74, 0.52); GOLD = (1.0, 0.78, 0.2)
HX = 380                      # hero x at the wall
WX0, WX1, WY0 = 600, 1010, 430  # wall box

# ---------------- timeline ----------------
T_START = PS[1] - 0.05          # day 1
T_QUIT = ws(49)                 # "quits"
T_XRAY = ws(54) - 0.1           # "never saw"
T_GRAPH = PS[18] - 0.15
T_BOOM = ws(70) - 0.05          # "everything"
T_RENT = PS[24] - 0.2
T_ASK = PS[25] - 0.2
T_BACK = PS[27] - 0.2
T_LOOP = PS[29] - 0.2
KF = [(T_START, 1), (ws(15), 30), (ws(25), 60), (ws(34), 98), (ws(47) - 0.1, 98), (ws(47) + 0.15, 99)]

def day_at(t):
    if t < T_START: return 99
    if t >= T_LOOP: return 99
    if t >= T_BACK: return 98 if t < ws(110) else 99
    if t >= T_ASK: return None
    if t >= KF[-1][0]: return 99
    for (a, da), (b, db) in zip(KF, KF[1:]):
        if a <= t < b:
            x = (t - a) / (b - a)
            return int(round(da + (db - da) * x))
    return 1

SWING = 0.72
def swing_phase(t): return (t % SWING) / SWING
def impacts(t0, t1):
    k0 = int(math.ceil(t0 / SWING)); k1 = int(math.floor(t1 / SWING))
    return [k * SWING for k in range(k0, k1 + 1)]
def swinging(t):
    return t < T_START or (T_START <= t < T_QUIT - 0.3) or (T_BACK + 0.6 <= t)

random.seed(4)
CRACKS = []
for c in range(7):
    y = WY0 + 90 + c * 125 + random.uniform(-30, 30)
    pts = [(WX0, y)]
    x = WX0
    while x < WX1 - 4:
        x += random.uniform(26, 48); y += random.uniform(-34, 34)
        pts.append((min(x, WX1 - 4), y))
    CRACKS.append(pts)

def hand_pos(x, base, h, arm, side=1):
    r = h * 0.15; neck = -h + 2 * r; sh = neck + h * 0.07
    a1, a2 = arm
    ex = side * h * 0.2 * math.sin(a1); ey = sh + h * 0.2 * math.cos(a1)
    hx = ex + side * h * 0.19 * math.sin(a2); hy = ey + h * 0.19 * math.cos(a2)
    return x + hx, base + hy, x + ex, base + ey

def hammer(cr, hx, hy, ang, a=1.0, L=200):
    if a <= 0.01: return
    cx, cy = hx + math.cos(ang) * L, hy + math.sin(ang) * L
    line(cr, hx - math.cos(ang) * 20, hy - math.sin(ang) * 20, cx, cy, (0.75, 0.6, 0.4), a, 13)
    cr.save(); cr.translate(cx, cy); cr.rotate(ang)
    rrect(cr, -26, -50, 52, 100, 8); cr.set_source_rgba(0.85, 0.85, 0.88, a); cr.fill_preserve(); stroke(cr, WHITE, a, 3)
    cr.restore()

def hammer_floor(cr, a=1.0):
    hammer(cr, 300, GROUND - 22, 0.0, a)

def hero_with_hammer(cr, t, x=HX, mood='angry', a=1.0, sweat=False):
    h = 340
    ph = swing_phase(t)
    u = ease(ph, 0, 0.75) if ph < 0.75 else 1 - (ph - 0.75) / 0.25
    u = clamp(u)
    arm = (lerp(1.75, 3.0, u), lerp(1.95, 3.7, u))
    stick(cr, x, GROUND, h, WHITE, True, mood=mood, a=a, arms=((0.35, 0.2), arm), lean=lerp(0.08, -0.06, u), t=t, sweat_on=sweat, look=1)
    hx, hy, ex, ey = hand_pos(x, GROUND, h, arm)
    hammer(cr, hx, hy, math.atan2(hy - ey, hx - ex), a)

def hero_plain(cr, t, x, mood, a=1.0, arms=((0.3, 0.2), (0.3, 0.2)), sy=1.0, lean=0.0, sweat=False):
    stick(cr, x, GROUND, 340, WHITE, True, mood=mood, a=a, arms=arms, sy=sy, lean=lean, t=t, sweat_on=sweat, look=1)

def bricks(cr, xray=0.0, crack_frac=0.0, shatter=0.0):
    if shatter >= 1: return
    A = 1 - shatter
    body_a = A * (1 - 0.72 * xray)
    rrect(cr, WX0, WY0, WX1 - WX0, GROUND - WY0, 6); cr.set_source_rgba(0.13, 0.13, 0.14, body_a); cr.fill_preserve(); stroke(cr, WHITE, A, 4)
    bh = 70; bw = 136
    for r in range(int((GROUND - WY0) / bh) + 1):
        y = WY0 + r * bh
        if y >= GROUND: break
        if r: line(cr, WX0, y, WX1, y, (0.42, 0.42, 0.42), body_a, 3)
        xx = WX0 + (0 if r % 2 == 0 else bw / 2)
        while xx < WX1:
            if xx > WX0 + 4: line(cr, xx, y, xx, min(y + bh, GROUND), (0.42, 0.42, 0.42), body_a, 3)
            xx += bw
    for pts in CRACKS:  # surface chips: all he can see
        cr.new_path(); cr.move_to(*pts[0])
        for p in pts[1:3]: cr.line_to(*p)
        stroke(cr, (0.75, 0.75, 0.75), A * clamp(crack_frac * 4), 3)
    if xray > 0:
        cr.save(); cr.rectangle(WX0, WY0, WX1 - WX0, GROUND - WY0); cr.clip()
        for pts in CRACKS:
            L = max(2, int(round(len(pts) * crack_frac)))
            cr.new_path(); cr.move_to(*pts[0])
            for p in pts[1:L]: cr.line_to(*p)
            for k in (16, 9):
                cr.set_source_rgba(*GOLD, 0.12 * xray * A); cr.set_line_width(k); cr.stroke_preserve()
            stroke(cr, GOLD, xray * A, 4)
        cr.restore()

def debris(cr, t, t0):
    x = t - t0
    if x < 0 or x > 2.5: return
    rnd = random.Random(11)
    for k in range(46):
        vx = rnd.uniform(-200, 900); vy = rnd.uniform(-1300, -300); x0 = rnd.uniform(WX0, WX1); y0 = rnd.uniform(WY0, GROUND)
        s = rnd.uniform(24, 60); rot = rnd.uniform(-6, 6)
        px = x0 + vx * x * 0.6; py = y0 + vy * x + 1600 * x * x
        if py > GROUND: continue
        cr.save(); cr.translate(px, py); cr.rotate(x * rot)
        rrect(cr, -s / 2, -s / 3, s, s * 0.66, 4); cr.set_source_rgba(0.35, 0.35, 0.37, clamp(1 - x / 2.5)); cr.fill()
        cr.restore()

def sparks(cr, t):
    for im in impacts(t - 0.25, t):
        x = t - im
        rnd = random.Random(int(im * 100))
        for k in range(9):
            ang = rnd.uniform(-2.6, -0.6) + math.pi
            d = 30 + 260 * x
            px = WX0 - 8 + math.cos(ang) * d * 0.4; py = 1030 + math.sin(ang) * d * 0.5 + 300 * x * x
            rr = max(0.5, 7 * (1 - x * 3))
            cr.new_path(); cr.arc(px, py, rr, 0, 2 * math.pi); cr.set_source_rgba(*GOLD, clamp(1 - x * 4)); cr.fill()

# ---------------- HUD (always moving) ----------------
def hud(cr, t):
    y0 = 1430
    rrect(cr, 40, y0, 1000, 330, 26); cr.set_source_rgba(0.05, 0.05, 0.06, 1); cr.fill_preserve(); stroke(cr, (0.35, 0.35, 0.35), 1, 3)
    d = day_at(t)
    text(cr, 'DAY', 210, y0 + 62, 44, (0.7, 0.7, 0.7), 1, fam='Luckiest Guy')
    quit_on = T_QUIT - 0.05 <= t < T_ASK
    if d is None:
        s = str(random.Random(int(t * 12)).randint(1, 365))
        text(cr, s, 210, y0 + 190, 150, YEL, 1, fam='Luckiest Guy', glow=True)
        text(cr, 'YOU?', 210, y0 + 292, 46, WHITE, 1, fam='Luckiest Guy')
    else:
        col = RED if quit_on else (YEL if d >= 98 else WHITE)
        text(cr, f'{d}', 210, y0 + 190, 170, col, 1, fam='Luckiest Guy', glow=d >= 98)
        if quit_on:
            s = clamp(sp(t, T_QUIT - 0.05))
            cr.save(); cr.translate(210, y0 + 190); cr.rotate(-0.2); k = lerp(1.8, 1, s); cr.scale(k, k)
            rrect(cr, -130, -48, 260, 96, 12); cr.set_source_rgba(0.15, 0, 0, 0.85 * s); cr.fill_preserve(); stroke(cr, RED, s, 7)
            text(cr, 'QUIT', 0, 3, 78, RED, s, fam='Luckiest Guy')
            cr.restore()
    line(cr, 390, y0 + 30, 390, y0 + 300, (0.3, 0.3, 0.3), 1, 3)
    boom = T_BOOM <= t < T_ASK
    text(cr, 'RESULT', 430, y0 + 70, 46, (0.7, 0.7, 0.7), 1, fam='Luckiest Guy', anchor='l')
    text(cr, 'EVERYTHING' if boom else '0', 1000, y0 + 70, 56 if boom else 64, GOLD if boom else RED, 1, fam='Luckiest Guy', anchor='r', glow=boom)
    rrect(cr, 430, y0 + 112, 570, 34, 17); stroke(cr, (0.5, 0.5, 0.5), 1, 3)
    fill = ease(t, T_BOOM, 0.35) if boom else 0.0
    if fill > 0:
        rrect(cr, 434, y0 + 116, max(30, 562 * fill), 26, 13); cr.set_source_rgba(*GOLD, 1); cr.fill()
    text(cr, 'WALL', 430, y0 + 205, 46, (0.7, 0.7, 0.7), 1, fam='Luckiest Guy', anchor='l')
    xr = 0.0
    if T_XRAY <= t < T_ASK: xr = ease(t, T_XRAY, 0.4)
    if t >= T_BACK or t < T_START: xr = 1.0
    if xr > 0:
        dd = 99 if d is None else d
        pct = 100 if boom else dd
        text(cr, f'{pct}% BROKEN', 1000, y0 + 205, 52, GOLD, xr, fam='Luckiest Guy', anchor='r')
        rrect(cr, 430, y0 + 245, 570, 34, 17); stroke(cr, (0.5, 0.5, 0.5), 1, 3)
        rrect(cr, 434, y0 + 249, 562 * pct / 100 * xr, 26, 13); cr.set_source_rgba(*GOLD, xr); cr.fill()
    else:
        text(cr, 'HIDDEN', 1000, y0 + 205, 52, (0.4, 0.4, 0.4), 1, fam='Luckiest Guy', anchor='r')
        rrect(cr, 430, y0 + 245, 570, 34, 17); stroke(cr, (0.3, 0.3, 0.3), 1, 3, [10, 10])

# ---------------- world ----------------
def world(cr, t, cover=0.0):
    d = day_at(t)
    dd = 99 if d is None else d
    xray = 0.0
    if T_XRAY <= t < T_ASK: xray = ease(t, T_XRAY, 0.5)
    if t >= T_BACK: xray = ease(t, T_BACK, 0.4)
    if t < T_START or t >= T_LOOP: xray = 1.0
    shatter = 0.0
    if T_BOOM <= t < T_ASK: shatter = ease(t, T_BOOM, 0.25)
    if shatter > 0:
        for k in range(8, 0, -1):
            cr.new_path(); cr.arc(805, 900, 60 + k * 55, 0, 2 * math.pi); cr.set_source_rgba(*GOLD, 0.05 * shatter); cr.fill()
    bricks(cr, xray, dd / 100, shatter)
    if T_BOOM <= t < T_ASK: debris(cr, t, T_BOOM)

    if t < T_START or t >= T_LOOP:          # cover / loop: day 99, one swing left
        hero_with_hammer(cr, t, mood='angry', sweat=True)
        sparks(cr, t)
        if cover > 0:
            ax = 985; ay = 760 + 14 * math.sin(t * 8)
            cr.save(); cr.translate(ax, ay)
            cr.new_path(); cr.move_to(-20, -150); cr.line_to(20, -150); cr.line_to(20, -60); cr.line_to(52, -60); cr.line_to(0, 0); cr.line_to(-52, -60); cr.line_to(-20, -60); cr.close_path()
            cr.set_source_rgba(*RED, cover); cr.fill_preserve(); stroke(cr, WHITE, cover, 4); cr.restore()
            tag(cr, 860, 1250, '1 DAY LEFT', RED, cover, 0.85)
        return
    if t < T_QUIT - 0.3:                    # grinding: day 1 -> 98
        mood = 'sad' if ws(17) <= t < ws(25) else 'angry'
        hero_with_hammer(cr, t, mood=mood, sweat=t > ws(34))
        sparks(cr, t)
        fa = ease(t, ws(18) - 0.2, 0.3) * (1 - ease(t, PS[8] - 0.3, 0.3))
        if fa > 0:
            for i, x in enumerate((80, 200)):
                stick(cr, x, GROUND, 280, GRAY, mood='laugh', a=fa, t=t, look=1, arms=((0.3, 0.2), (2.6, 2.8)) if i else ((2.6, 2.8), (0.3, 0.2)))
                text(cr, 'HA HA', x, 960 + 8 * math.sin(t * 20 + i), 40, WHITE, fa * ease(t, ws(20) - 0.1, 0.2), fam='Luckiest Guy')
            if t > ws(21) - 0.1:
                b = clamp(sp(t, ws(21) - 0.1)) * fa
                bubble(cr, 300, 790, 'Still doing that?', b, 170, 900, 44, sc=max(b, 0.01))
        ca = ease(t, ws(28) - 0.2, 0.3) * (1 - ease(t, PS[11] - 0.3, 0.3))
        if ca > 0:
            s = clamp(sp(t, ws(28) - 0.2))
            stick(cr, 140, GROUND, 330 * max(s, 0.01), COMC, blob=True, mood='sleepy', a=ca, t=t, look=1, arms=((0.6, 1.0), (1.4, 2.2)))
            tag(cr, 140, 930, 'COMFORT', COMC, ca, 0.7)
            if t > ws(30) - 0.1:
                b = clamp(sp(t, ws(30) - 0.1)) * ca
                bubble(cr, 320, 760, 'Take a week off...', b, 190, 900, 42, col=COMC, sc=max(b, 0.01))
        if PS[13] - 0.1 <= t:
            pa = ease(t, PS[13] - 0.1, 0.3)
            text(cr, '98 DAYS', 300, 640, 110, YEL, pa, fam='Luckiest Guy', outline=10)
            text(cr, 'FOR NOTHING?', 300, 760, 70, WHITE, ease(t, ws(43) - 0.1, 0.25), fam='Luckiest Guy', outline=8)
        return
    if t < T_XRAY:                          # he quits: drops the hammer, walks away
        q = ease(t, T_QUIT - 0.3, 0.4)
        walk = ease(t, T_QUIT + 0.4, 1.4)
        hammer_floor(cr)
        hero_plain(cr, t, lerp(HX, 120, walk), 'sad', sy=lerp(1, 0.9, q), lean=-0.06 * q, arms=((0.15, 0.1), (0.15, 0.1)))
        return
    if t < T_GRAPH:                         # x-ray: the wall was one day thick
        hammer_floor(cr)
        hero_plain(cr, t, 120, 'sad', sy=0.9, lean=-0.06)
        text(cr, 'X-RAY', 805, 480, 60, GOLD, ease(t, T_XRAY, 0.3), fam='Luckiest Guy')
        if t > ws(57) - 0.1:
            s = clamp(sp(t, ws(57) - 0.1))
            sx = WX1 - 34
            rrect(cr, sx, WY0 + 4, 28, GROUND - WY0 - 8, 8); cr.set_source_rgba(*RED, 0.4 * s); cr.fill_preserve(); stroke(cr, RED, s, 4)
            tag(cr, 790, 1250, '1 DAY THICK', RED, s, max(s * 0.9, 0.01))
        return
    if t < T_RENT:                          # flat ... flat ... then everything
        hero_plain(cr, t, 120, 'shock' if t >= T_BOOM else 'sad', sy=1.0 if t >= T_BOOM else 0.9)
        hammer_floor(cr)
        ga = ease(t, T_GRAPH, 0.3) * (1 - ease(t, T_RENT - 0.3, 0.3))
        gx0, gx1, gyb = 190, 1000, 1180
        rrect(cr, 160, 520, 880, 700, 20); cr.set_source_rgba(0, 0, 0, 0.82 * ga); cr.fill_preserve(); stroke(cr, (0.3, 0.3, 0.3), ga, 3)
        line(cr, gx0, gyb, gx1, gyb, (0.6, 0.6, 0.6), ga, 4); line(cr, gx0, gyb, gx0, 600, (0.6, 0.6, 0.6), ga, 4)
        cur = None
        for wi, lab in ((62, 'MUSCLE'), (63, 'MONEY'), (64, 'SKILLS'), (65, 'FOLLOWERS')):
            if t >= ws(wi) - 0.1: cur = lab
        if cur: text(cr, cur, 600, 590, 64, WHITE, ga, fam='Luckiest Guy')
        flat = 0.15 + 0.57 * clamp((t - ws(66) + 0.2) / (T_BOOM - ws(66) + 0.2)) if t >= ws(66) - 0.2 else 0.15
        fx = gx0 + (gx1 - gx0) * flat
        cr.new_path(); cr.move_to(gx0, gyb - 8); cr.line_to(fx, gyb - 12)
        up = ease(t, T_BOOM, 0.35)
        if up > 0:
            cr.curve_to(fx + 110 * up, gyb - 30 * up, fx + 160 * up, gyb - 300 * up, fx + 210 * up, gyb - 520 * up)
        stroke(cr, GOLD if up > 0 else RED, ga, 9)
        for k, wi in enumerate((66, 67, 68)):
            if t >= ws(wi) - 0.05:
                s = clamp(sp(t, ws(wi) - 0.05))
                text(cr, '0', gx0 + 120 + k * 170, gyb - 70, 70, RED, ga * s, fam='Luckiest Guy', scale=max(s, 0.01))
        if up > 0:
            sx, sy = shake(t, T_BOOM, 20, 0.45)
            text(cr, 'ALL AT ONCE', 560 + sx, 760 + sy, 100, GOLD, ga * clamp(sp(t, T_BOOM)), fam='Luckiest Guy', outline=10, glow=True)
        return
    if t < T_ASK:                           # rent paid, keys never collected
        a = ease(t, T_RENT, 0.3)
        hero_plain(cr, t, lerp(120, -160, ease(t, ws(84) - 0.2, 1.2)), 'sad', sy=0.9)
        rrect(cr, 120, 520, 400, 470, 12); cr.set_source_rgba(0.95, 0.94, 0.88, a); cr.fill()
        text(cr, 'RENT PAID', 320, 575, 52, BLACK, a, fam='Luckiest Guy')
        for k in range(6):
            yy = 640 + k * 44
            if t > ws(79) + k * 0.12:
                text(cr, f'DAY {1 + k * 19 if k < 5 else 98}', 160, yy, 32, (0.25, 0.25, 0.25), a, anchor='l', fam='Luckiest Guy')
                text(cr, 'PAID', 480, yy, 32, (0.1, 0.5, 0.2), a, anchor='r', fam='Luckiest Guy')
        text(cr, 'TOTAL: 98 DAYS', 320, 940, 40, (0.7, 0.1, 0.1), a * ease(t, ws(82), 0.2), fam='Luckiest Guy')
        if t > ws(90) - 0.2:
            s = max(clamp(sp(t, ws(90) - 0.2)), 0.01)
            ky = 820 + 10 * math.sin(t * 4)
            cr.save(); cr.translate(800, ky); cr.scale(1.7 * s, 1.7 * s); cr.rotate(-0.5)
            cr.new_path(); cr.arc(-70, 0, 46, 0, 2 * math.pi); cr.set_line_width(22); cr.set_source_rgba(*GOLD, 1); cr.stroke()
            rrect(cr, -26, -12, 180, 24, 8); cr.fill()
            rrect(cr, 110, 10, 22, 40, 4); cr.fill(); rrect(cr, 70, 10, 22, 30, 4); cr.fill()
            cr.restore()
            tag(cr, 820, 1020, 'DAY 100', GOLD, min(s, 1), s)
        return
    if t < T_BACK:                          # what day are you on?
        a = ease(t, T_ASK, 0.3)
        bricks(cr, 0, 0, 0)  # wall back as it looks from outside
        hero_plain(cr, t, HX, 'neutral', a=a, arms=((0.3, 0.2), (2.4, 2.9)))
        text(cr, 'WHAT DAY', 540, 600, 120, WHITE, a, fam='Luckiest Guy', outline=10)
        text(cr, 'ARE YOU ON?', 540, 740, 104, YEL, a, fam='Luckiest Guy', outline=10)
        if t > ws(99) - 0.1:
            s = max(clamp(sp(t, ws(99) - 0.1)), 0.01)
            text(cr, 'COMMENT YOUR DAY', 540, 1250, 64, WHITE, min(s, 1), fam='Luckiest Guy', outline=8, scale=s)
            bob = 10 * math.sin(t * 9)
            cr.save(); cr.translate(540, 1340 + bob)
            cr.new_path(); cr.move_to(-16, -36); cr.line_to(16, -36); cr.line_to(16, 0); cr.line_to(40, 0); cr.line_to(0, 40); cr.line_to(-40, 0); cr.line_to(-16, 0); cr.close_path()
            cr.set_source_rgba(*YEL, min(s, 1)); cr.fill(); cr.restore()
        return
    if t < T_BACK + 0.6:                    # back at the wall: 98 -> 99
        s = ease(t, T_BACK, 0.5)
        hero_plain(cr, t, lerp(160, HX, s), 'angry', arms=((0.3, 0.2), (1.4, 1.6)))
        hammer_floor(cr, 1 - s)
    else:
        hero_with_hammer(cr, t, mood='angry', sweat=True)
        sparks(cr, t)
    if t > ws(106) - 0.1:
        s = max(clamp(sp(t, ws(106) - 0.1)), 0.01)
        tag(cr, 805, 490, '+1 DAY', GOLD, min(s, 1), s * 1.1)

def cover_layer(cr, a):
    if a <= 0.01: return
    text(cr, 'QUIT ON', 540, 300, 150, WHITE, a, fam='Luckiest Guy', outline=14)
    text(cr, 'DAY 99?', 540, 470, 190, YEL, a, fam='Luckiest Guy', outline=16, glow=True)

def frame(t, loop=True):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    cr = cairo.Context(surf); cr.set_source_rgb(0, 0, 0); cr.paint()
    ground(cr)
    dx = dy = 0
    for t0 in (0.0, T_BOOM, T_QUIT):
        sx, sy = shake(t, t0, 22, 0.4); dx += sx; dy += sy
    cr.save(); cr.translate(dx, dy)
    cov = 1 - ease(t, 0.95, 0.3)
    world(cr, t, cover=cov)
    cr.restore()
    hud(cr, t)
    cover_layer(cr, cov)
    if t < DUR + 0.05: captions(cr, t)
    c = ease(t, DUR + 0.05, 0.45) if loop else 0
    if c > 0:
        cr.set_source_surface(frame0(), 0, 0); cr.paint_with_alpha(c)
    return surf

_F0 = []
def frame0():
    if not _F0: _F0.append(frame(0.0, loop=False))
    return _F0[0]

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'stills':
        os.makedirs('/home/claude/nme/stills', exist_ok=True)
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
