# NOMOREEXCUSES 9 Dec 2026 13:00 — "Who makes it across the ice?" GRAPHIC stickman Short (music-driven, no narration).
# Style: office/style_refs/stickman_night.md. Improvement focus #6 SOUND PUNCH (see audio.py): a hit on every counter jump,
# crack/splash on every elimination, stick taps on every careful step, wind + heartbeat low point, riser + boom on the far shore.
# Helpers from kit.py (= the 6 Dec fire renderer).  Usage: python3 render.py | python3 render.py stills 1,5,9
import cairo, math, sys, subprocess, random, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import clamp, ease, lerp, spring, text, glowdot, stick, label, bubble, WHITE, GRAY, DIM, GOLD, RED

W, H, FPS = 1080, 1920, 30
DUR = 33.0
NF = int(DUR * FPS)
OUT = os.path.dirname(os.path.abspath(__file__))
ICE_TOP, ICE_FRONT = 1060, 1680
X0, X1 = 170, 950            # left shore edge -> far shore edge
ICE = (0.62, 0.72, 0.80)

# ---------------- timeline ----------------
T_GO = 1.2
T_HYPE_CRACK, T_HYPE_FALL = 3.3, 3.6
T_EGO_JUMP, T_EGO_FALL = 6.0, 6.8
T_SELFIE, T_TAL_CRACK, T_TAL_FALL = 8.6, 10.4, 11.6
T_LOW0, T_FLAT, T_LOW1 = 13.0, 15.6, 18.8
T_TURN0, T_TURN1 = 19.0, 21.3
T_SHORE = 24.4
T_L1, T_L2 = 25.0, 26.3
T_ASK = 28.4
DAYK = [(0, 1), (T_GO, 1), (T_HYPE_CRACK, 5), (T_EGO_FALL, 40), (T_TAL_FALL, 120), (T_LOW0, 130), (T_LOW1, 200),
        (T_TURN1, 202), (T_SHORE, 365)]
def day_at(t):
    if t <= 0: return 1
    for (a, da), (b, db) in zip(DAYK, DAYK[1:]):
        if t <= b:
            x = (t - a) / (b - a) if b > a else 1
            return int(round(lerp(da, db, x)))
    return 365
def kf(keys, t):
    if t <= keys[0][0]: return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t <= b:
            x = (t - a) / (b - a) if b > a else 1
            return lerp(va, vb, x)
    return keys[-1][1]

# lanes (base y, height) — back to front
LANE = dict(hype=(1130, 250), ego=(1270, 285), tal=(1420, 320), pat=(1600, 380))
HYPEX = [(T_GO, 230), (T_HYPE_CRACK, 520)]
EGOX = [(T_GO, 300), (T_EGO_JUMP, 430)]
TALX = [(T_GO, 260), (T_SELFIE - 0.4, 640), (T_SELFIE, 650)]
PATX = [(T_GO, 190), (T_LOW0, 420), (T_FLAT, 470), (T_LOW1, 540), (T_TURN1, 555), (T_SHORE, X1 - 40)]
TAPS = []   # tap times of PATIENCE's stick (one per careful step) — used by audio.py
_tt = T_GO + 0.5
while _tt < T_SHORE:
    if not (T_FLAT - 0.2 < _tt < T_TURN1): TAPS.append(round(_tt, 3))
    _tt += 0.85 if _tt < T_TURN1 else 0.42

def sky(cr, t, warm):
    g = cairo.LinearGradient(0, 0, 0, ICE_TOP)
    g.add_color_stop_rgb(0, lerp(0.02, 0.45, warm), lerp(0.02, 0.28, warm), lerp(0.05, 0.15, warm))
    g.add_color_stop_rgb(1, lerp(0.05, 0.98, warm), lerp(0.06, 0.62, warm), lerp(0.09, 0.3, warm))
    cr.set_source(g); cr.rectangle(-200, -200, W + 400, ICE_TOP + 200); cr.fill()
    rnd = random.Random(2)
    for i in range(80):
        sx, sy = rnd.uniform(0, W), rnd.uniform(380, 1150)
        cr.arc(sx, sy, rnd.uniform(1, 2.6), 0, 2 * math.pi)
        cr.set_source_rgba(1, 1, 1, (0.25 + 0.4 * abs(math.sin(t * 1.3 + i))) * (1 - warm)); cr.fill()
    ma = 1 - warm; mx, my = 830, 560
    glowdot(cr, mx, my, 170, (1, 0.96, 0.85), 0.25 * ma)
    for i in range(16):
        ang = i * math.pi / 8 + t * 0.05
        cr.move_to(mx + math.cos(ang) * 55, my + math.sin(ang) * 55); cr.line_to(mx + math.cos(ang) * 95, my + math.sin(ang) * 95)
    cr.set_source_rgba(1, 0.97, 0.85, 0.35 * ma); cr.set_line_width(3); cr.stroke()
    cr.arc(mx, my, 40, 0, 2 * math.pi); cr.set_source_rgba(1, 0.98, 0.88, ma); cr.fill()
    if warm > 0:   # sunrise over the far shore
        glowdot(cr, 960, ICE_TOP - 40, 520, (1, 0.8, 0.35), 0.6 * warm)
        cr.arc(960, ICE_TOP - 10, 90, math.pi, 2 * math.pi); cr.set_source_rgba(1, 0.85, 0.45, warm); cr.fill()
    # far mountains
    cr.move_to(-10, ICE_TOP)
    for x, y in ((90, 1060), (210, 1150), (330, 990), (470, 1130), (600, 1040), (760, 1160), (880, 1080), (1090, 1180)):
        cr.line_to(x, y)
    cr.line_to(1090, ICE_TOP); cr.close_path(); cr.set_source_rgba(0.08 + 0.2 * warm, 0.09 + 0.12 * warm, 0.12, 1); cr.fill()
    # snow caps
    for x, y in ((330, 990), (600, 1040), (90, 1060)):
        cr.move_to(x - 40, y + 45); cr.line_to(x, y); cr.line_to(x + 40, y + 45); cr.close_path()
        cr.set_source_rgba(0.85, 0.88, 0.92, 0.8); cr.fill()

HOLES = []   # (x, lane, t_open)
def hole_list():
    return [(520, 'hype', T_HYPE_CRACK + 0.25), (440, 'ego', T_EGO_FALL), (650, 'tal', T_TAL_FALL)]

def cracks(cr, x, y, t, t0, size=1.0, col=(1, 1, 1), a=0.9, seed=1):
    if t < t0: return
    k = ease(t, t0, 0.25); rnd = random.Random(seed)
    cr.set_line_width(5); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(7):
        ang = rnd.uniform(-math.pi, 0.1) if i % 2 else rnd.uniform(0, math.pi)
        ln = rnd.uniform(100, 230) * size * k
        px, py = x, y
        cr.move_to(px, py)
        for j in range(3):
            ang += rnd.uniform(-0.5, 0.5); px += math.cos(ang) * ln / 3; py += math.sin(ang) * ln / 3 * 0.35
            cr.line_to(px, py)
    cr.set_source_rgba(*col, a); cr.stroke()

def lake(cr, t, warm):
    # far shore (right) and near shore (left)
    # water under the ice front
    g = cairo.LinearGradient(0, ICE_FRONT, 0, H)
    g.add_color_stop_rgb(0, 0.03, 0.08, 0.14); g.add_color_stop_rgb(1, 0.0, 0.01, 0.03)
    cr.set_source(g); cr.rectangle(0, ICE_FRONT, W, H - ICE_FRONT); cr.fill()
    rnd = random.Random(9)
    for i in range(25):   # bubbles / depth specks
        bx = rnd.uniform(0, W); by = (rnd.uniform(ICE_FRONT + 40, H) - t * rnd.uniform(10, 40)) % (H - ICE_FRONT) + ICE_FRONT
        cr.arc(bx, by, rnd.uniform(2, 5), 0, 2 * math.pi); cr.set_source_rgba(0.5, 0.7, 0.9, 0.15); cr.fill()
    # ice sheet (slight perspective band)
    g = cairo.LinearGradient(0, ICE_TOP, 0, ICE_FRONT)
    g.add_color_stop_rgb(0, 0.30 + 0.3 * warm, 0.36 + 0.2 * warm, 0.42 + 0.05 * warm)
    g.add_color_stop_rgb(1, 0.55 + 0.3 * warm, 0.64 + 0.15 * warm, 0.72)
    cr.set_source(g); cr.rectangle(0, ICE_TOP, W, ICE_FRONT - ICE_TOP); cr.fill()
    cr.rectangle(0, ICE_FRONT, W, 26); cr.set_source_rgba(0.75, 0.85, 0.92, 0.9); cr.fill()   # ice edge
    rnd = random.Random(4); cr.set_line_width(1.5)
    for i in range(30):   # surface scratches
        x0 = rnd.uniform(0, W); y0 = rnd.uniform(ICE_TOP + 10, ICE_FRONT - 10)
        cr.move_to(x0, y0); cr.line_to(x0 + rnd.uniform(30, 90), y0 + rnd.uniform(-4, 4))
    cr.set_source_rgba(1, 1, 1, 0.25); cr.stroke()
    # shores (snowy banks)
    for side in (0, 1):
        cr.save()
        if side: cr.translate(W, 0); cr.scale(-1, 1)
        cr.move_to(0, ICE_TOP - 40); cr.curve_to(80, ICE_TOP - 70, 130, ICE_TOP - 10, 160, ICE_TOP + 40)
        cr.line_to(150, ICE_FRONT + 26); cr.line_to(0, ICE_FRONT + 26); cr.close_path()
        cr.set_source_rgba(0.78, 0.82, 0.86, 1); cr.fill()
        cr.restore()
    # holes
    for (hx, ln, t0) in hole_list():
        if t < t0: continue
        y = LANE[ln][0] + 8; k = ease(t, t0, 0.25)
        cr.save(); cr.translate(hx, y); cr.scale(1, 0.32)
        rnd = random.Random(int(hx))
        cr.move_to(70 * k, 0)
        for i in range(1, 14):
            ang = i * 2 * math.pi / 13; r = (110 + rnd.uniform(-20, 20)) * k
            cr.line_to(math.cos(ang) * r, math.sin(ang) * r)
        cr.close_path(); cr.set_source_rgba(0.02, 0.05, 0.1, 1); cr.fill(); cr.restore()

def splash(cr, x, y, t, t0):
    if not (t0 <= t < t0 + 1.0): return
    k = t - t0; rnd = random.Random(int(x))
    for i in range(14):
        vx = rnd.uniform(-260, 260); vy = rnd.uniform(-700, -300)
        px = x + vx * k; py = y + vy * k + 1400 * k * k
        cr.arc(px, py, rnd.uniform(5, 10) * (1 - k), 0, 2 * math.pi); cr.set_source_rgba(0.7, 0.85, 1, 1 - k); cr.fill()

def campfire(cr, x, y, t):
    from kit import flame
    for d in (-1, 1):
        cr.move_to(x - 40 * d, y + 6); cr.line_to(x + 40 * d, y - 6); cr.set_source_rgba(0.4, 0.25, 0.15, 1); cr.set_line_width(10); cr.stroke()
    flame(cr, x, y, 46, t, seed=3)

def snow(cr, t, amt, wind=0.0):
    if amt <= 0: return
    rnd = random.Random(11)
    for i in range(int(240 * amt)):
        x0 = rnd.uniform(-300, W + 300); sp = rnd.uniform(120, 300) * (1 + 3 * wind); off = rnd.uniform(0, 2000)
        y = (off + t * sp) % 2000 - 80
        x = (x0 + y * (0.1 + 1.2 * wind) + math.sin(t + i) * 20) % (W + 200) - 100
        cr.arc(x, y, rnd.uniform(2, 5), 0, 2 * math.pi)
        cr.set_source_rgba(1, 1, 1, 0.7 * min(1, amt * 1.5)); cr.fill()

def walker(cr, name, x, t, col, walk=True, glow=0.0, a=1.0, sink=0.0, **kw):
    by, h = LANE[name]
    if sink > 0:
        cr.save(); cr.rectangle(0, 0, W, by + 4); cr.clip()
    hands = stick(cr, x, by + sink * h * 1.1, h, col, t, walk=(t * 10) if walk else 0, a=a, glow=glow, **kw)
    if sink > 0: cr.restore()
    return hands

def scene(cr, t):
    warm = ease(t, T_SHORE - 0.4, 2.2)
    sky(cr, t, warm)
    lake(cr, t, warm)
    # COMFORT on the near shore by a fire, never steps on the ice
    campfire(cr, 120, ICE_TOP - 18, t)
    stick(cr, 60, ICE_TOP - 30, 230, GRAY, t, sit=True, arms=(40, -70))
    label(cr, 'COMFORT', 115, ICE_TOP - 300, GRAY, 1, 34)
    bubble(cr, "too cold...", 150, ICE_TOP - 360, t, 1.6, 3.6, GRAY, 30)
    bubble(cr, "told you.", 150, ICE_TOP - 360, t, T_TAL_FALL + 0.6, T_TAL_FALL + 2.2, GRAY, 30)
    # HYPE: sprints, the ice breaks
    by, h = LANE['hype']
    if t < T_HYPE_FALL:
        x = kf(HYPEX, t)
        walker(cr, 'hype', x, t * 1.6, WHITE, arms=(150, -150), lean=14)
        label(cr, 'HYPE', x, by - h - 80, WHITE, 1, 38)
        bubble(cr, "LET'S GOOO!", x + 20, by - h - 120, t, T_GO + 0.1, T_GO + 1.4, WHITE)
        cracks(cr, x, by + 6, t, T_HYPE_CRACK, 1.2, seed=2)
    else:
        sk = ease(t, T_HYPE_FALL, 0.5)
        if sk < 1: walker(cr, 'hype', 520, t, GRAY, walk=False, sink=sk, arms=(160, -160))
        splash(cr, 520, by, t, T_HYPE_FALL)
        label(cr, 'HYPE · DAY 5', 520, by - 150, GRAY, clamp((T_HYPE_FALL + 2.5 - t) / 0.4) * ease(t, T_HYPE_FALL + 0.3, 0.2), 36)
    # EGO: shows off with a jump, lands through the ice
    by, h = LANE['ego']
    if t < T_EGO_FALL + 0.1:
        if t < T_EGO_JUMP:
            x = kf(EGOX, t); walker(cr, 'ego', x, t, WHITE, arms=(25, -25))
            yo = 0
        else:
            k = clamp((t - T_EGO_JUMP) / (T_EGO_FALL - T_EGO_JUMP)); x = lerp(430, 440, k); yo = -math.sin(k * math.pi) * 240
            stick(cr, x, by + yo, h, WHITE, t, arms=(160, -160), legs=(30, -30))
        cx, cy = x, by + yo - h - 30
        cr.move_to(cx - 26, cy); cr.line_to(cx - 30, cy - 34); cr.line_to(cx - 12, cy - 16); cr.line_to(cx, cy - 40)
        cr.line_to(cx + 12, cy - 16); cr.line_to(cx + 30, cy - 34); cr.line_to(cx + 26, cy); cr.close_path()
        cr.set_source_rgba(*GOLD, 1); cr.fill()
        label(cr, 'EGO', x, by + yo - h - 95, WHITE, 1, 38)
        bubble(cr, "WATCH THIS!", x + 40, by - h - 160, t, T_EGO_JUMP - 0.8, T_EGO_JUMP + 0.6, WHITE)
        bubble(cr, "HA HA! TOO SLOW!", x + 120, by - h - 220, t, 4.0, 5.6, WHITE, 32)
    else:
        sk = ease(t, T_EGO_FALL + 0.1, 0.4)
        if sk < 1: walker(cr, 'ego', 440, t, GRAY, walk=False, sink=sk, arms=(160, -160))
        splash(cr, 440, by, t, T_EGO_FALL)
        label(cr, 'EGO · DAY 40', 440, by - 160, GRAY, clamp((T_EGO_FALL + 2.5 - t) / 0.4) * ease(t, T_EGO_FALL + 0.3, 0.2), 36)
    # TALENT: glides on skates, stops for a selfie in the middle, the ice gives way
    by, h = LANE['tal']
    if t < T_TAL_FALL:
        x = kf(TALX, t)
        glide = t < T_SELFIE - 0.4
        hands = stick(cr, x, by, h, WHITE, t, arms=(200, -60) if glide else (20, 150), legs=(18, -18) if glide else (6, -6), lean=10 if glide else 0)
        for d in (-1, 1):   # skate blades
            cr.move_to(x + d * 16 - 22, by + 4); cr.line_to(x + d * 16 + 22, by + 4)
        cr.set_source_rgba(*WHITE, 1); cr.set_line_width(4); cr.stroke()
        for i in range(3):   # sparkles
            sx = x - 60 + 40 * i; sy = by - h - 40 + 12 * math.sin(t * 7 + i)
            text(cr, '+', sx, sy, 34, GOLD, 0.8, fam='DejaVu Sans', bold=True)
        label(cr, 'TALENT', x, by - h - 75, WHITE, 1, 38)
        if t >= T_SELFIE:
            px, py = hands['r']
            cr.rectangle(px - 14, py - 46, 28, 46); cr.set_source_rgba(0.15, 0.15, 0.18, 1); cr.fill()
            if int(t * 3) % 2 == 0 and t < T_TAL_CRACK + 0.6:
                glowdot(cr, px, py - 30, 70, (1, 1, 1), 0.7)
            bubble(cr, "I'll catch up...", x + 30, by - h - 130, t, T_SELFIE + 0.2, T_TAL_FALL - 0.1, WHITE)
        cracks(cr, x, by + 6, t, T_TAL_CRACK, 0.6, seed=5); cracks(cr, x + 40, by + 6, t, T_TAL_CRACK + 0.5, 1.0, seed=6)
        cracks(cr, x - 30, by + 6, t, T_TAL_CRACK + 0.9, 1.3, seed=7)
    else:
        sk = ease(t, T_TAL_FALL, 0.45)
        if sk < 1: walker(cr, 'tal', 650, t, GRAY, walk=False, sink=sk, arms=(160, -160))
        splash(cr, 650, by, t, T_TAL_FALL)
        label(cr, 'TALENT · DAY 120', 650, by - 160, GRAY, clamp((T_TAL_FALL + 2.5 - t) / 0.4) * ease(t, T_TAL_FALL + 0.3, 0.2), 36)
    # PATIENCE: slow, tests every step with a stick
    by, h = LANE['pat']
    x = kf(PATX, t)
    gold = t > T_TURN1 + 1.0
    col = GOLD if gold else WHITE
    flat = T_FLAT <= t < T_TURN1 - 0.2
    if flat:
        stick(cr, x, by - 14, h, col, t, lying=True, arms=(150, -150), legs=(10 * math.sin(t * 4), -10 * math.sin(t * 4)))
        label(cr, 'PATIENCE', x, by - 150, col, 1, 44)
    else:
        moving = t > T_GO and not (T_TURN1 - 0.2 <= t < T_TURN1 + 0.2)
        hands = stick(cr, x, by, h, col, t, walk=(t * 6) if moving else 0, arms=(25, -40), glow=1.0 if gold else 0.4)
        # walking stick tapping ahead
        hx, hy = hands['r']
        tap = 0
        for tp in TAPS:
            if tp <= t < tp + 0.25: tap = 1 - (t - tp) / 0.25
        tipx = x + 150; tipy = by - 6 - 22 * (1 - tap)
        cr.move_to(hx, hy); cr.line_to(tipx, tipy); cr.set_source_rgba(0.75, 0.6, 0.4, 1); cr.set_line_width(10); cr.stroke()
        if tap > 0.6:
            cr.arc(tipx, by - 2, 18 * (1.6 - tap), 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.5 * tap); cr.set_line_width(3); cr.stroke()
        # hood
        hd = hands['head']
        cr.arc(hd[0], hd[1], h * 0.135, math.pi * 0.95, math.pi * 2.05); cr.set_source_rgba(*col, 1); cr.set_line_width(7); cr.stroke()
        label(cr, 'PATIENCE', x, by - h - 85, col, 1, 44)
    if T_GO < t < T_GO + 2.5:
        bubble(cr, "...", x + 30, by - h - 130, t, T_GO + 0.3, T_GO + 2.0, WHITE)
    # low point: cracks all around him + doubt words
    low = clamp((t - T_LOW0) / 0.5) * clamp((T_TURN1 - t) / 0.4)
    if low > 0:
        for i, (dx, t0, sd) in enumerate(((-120, 13.3, 11), (130, 14.1, 12), (40, 15.0, 13), (-60, 16.4, 14), (190, 17.4, 15))):
            cracks(cr, x + dx, by + 6, t, t0, 1.2, RED if i % 2 else (1, 1, 1), 0.8 * low, seed=sd)
        for i, (s, px, py, t0) in enumerate((('TOO SLOW', 300, 820, 13.4), ("IT'S TOO THIN", 760, 930, 14.4), ('GO BACK', 280, 1040, 15.4),
                                             ('EVERYONE FELL', 740, 1130, 16.6), ('YOU WILL TOO', 420, 900, 17.6))):
            if t > t0:
                text(cr, s, px, py - (t - t0) * 12, 50, RED, low * clamp((t - t0) / 0.2), fam='DejaVu Sans Mono', bold=True, outline=5)
    snow(cr, t, 0.35 + 0.65 * low - 0.35 * warm, wind=0.8 * low)
    if low > 0:
        cr.set_source_rgba(0.02, 0.03, 0.06, 0.35 * low); cr.paint()
    # far shore: flag + gold flash
    if t > T_SHORE:
        fx = X1 + 30; fy = LANE['pat'][0] - 30
        k = ease(t, T_SHORE + 0.3, 0.4)
        cr.move_to(fx + 40, fy); cr.line_to(fx + 40, fy - 260 * k); cr.set_source_rgba(1, 1, 1, 1); cr.set_line_width(6); cr.stroke()
        cr.move_to(fx + 40, fy - 260 * k); cr.line_to(fx + 40 - 110 * k, fy - 220 * k); cr.line_to(fx + 40, fy - 180 * k)
        cr.close_path(); cr.set_source_rgba(*GOLD, 1); cr.fill()
        if t < T_SHORE + 0.5:
            cr.set_source_rgba(1, 0.92, 0.7, 0.6 * (1 - (t - T_SHORE) / 0.5)); cr.paint()

def header(cr, t):
    k = ease(t, 1.0, 0.45)
    if k < 1:
        a = 1 - k
        cr.set_source_rgba(0, 0, 0, 0.5 * a); cr.rectangle(0, 110, W, 560); cr.fill()
        text(cr, 'WHO MAKES IT', W / 2, 250, 150, WHITE, a, outline=10, scale=1 + 0.03 * math.sin(t * 8))
        text(cr, 'ACROSS?', W / 2, 440, 200, GOLD, a, outline=10, glow=18, scale=1 + 0.03 * math.sin(t * 8 + 1))
        text(cr, 'THE ICE IS THIN', W / 2, 610, 66, WHITE, a, outline=8)
        ax, ay = 230, 1010 + 18 * math.sin(t * 9)
        cr.move_to(ax + 40, ay); cr.line_to(ax, ay + 220); cr.set_source_rgba(*RED, a); cr.set_line_width(16); cr.stroke()
        cr.move_to(ax - 40, ay + 170); cr.line_to(ax - 5, ay + 250); cr.line_to(ax + 40, ay + 185); cr.close_path(); cr.fill()
    a = k
    if T_TURN0 <= t < T_TURN1:
        s1, s2 = 'EVERYONE ELSE RAN.', 'HE TESTED EVERY STEP.'
        n1 = int(clamp((t - T_TURN0) / 0.7) * len(s1)); n2 = int(clamp((t - T_TURN0 - 0.85) / 0.8) * len(s2))
        fa = clamp((T_TURN1 - t) / 0.25)
        cr.set_source_rgba(0, 0, 0, 0.6 * fa); cr.rectangle(0, 800, W, 300); cr.fill()
        text(cr, s1[:n1], W / 2, 900, 64, WHITE, fa, fam='DejaVu Sans Mono', bold=True, outline=6)
        text(cr, s2[:n2], W / 2, 995, 64, GOLD, fa, fam='DejaVu Sans Mono', bold=True, outline=6)
    if t < T_L1 - 0.2:
        text(cr, 'WHO MAKES IT ACROSS THE ICE?', W / 2, 140, 42, WHITE, a, fam='DejaVu Sans Mono', bold=True)
        d = day_at(t)
        pulse = 1 + 0.06 * max(0, math.sin(t * 20)) if t < T_SHORE else 1 + 0.25 * (1 - ease(t, T_SHORE, 0.5))
        text(cr, f'DAY {d}', W / 2, 260, 118 if t < T_SHORE else 150, GOLD if t >= T_SHORE else WHITE, a, outline=8, scale=pulse,
             glow=(16 if t >= T_SHORE else 0))
    elif t < T_ASK:
        l1 = 'FAST FEET BREAK THE ICE.'; l2 = 'PATIENT ONES GET ACROSS.'
        n1 = int(clamp((t - T_L1) / 0.9) * len(l1)); n2 = int(clamp((t - T_L2) / 0.9) * len(l2))
        fa = clamp((T_ASK - t) / 0.3)
        text(cr, l1[:n1], 60, 150, 54, WHITE, fa, fam='DejaVu Sans Mono', bold=True, anchor='l', outline=5)
        text(cr, l2[:n2], 60, 232, 54, GOLD, fa, fam='DejaVu Sans Mono', bold=True, anchor='l', outline=5)
    if t > T_ASK:
        # recap tags (like the refs' final recap) + the comment question
        cr.set_source_rgba(0, 0, 0, 0.55 * ease(t, T_ASK, 0.3)); cr.rectangle(0, 110, W, 900); cr.fill()
        s = spring(t, T_ASK)
        text(cr, 'WHICH ONE', W / 2, 230, 130, WHITE, 1, outline=8, scale=0.5 + 0.5 * min(1.15, s))
        text(cr, 'ARE YOU?', W / 2, 380, 150, GOLD, 1, outline=8, glow=14, scale=0.5 + 0.5 * min(1.15, s))
        rows = [('COMFORT', 'DAY 0', GRAY), ('HYPE', 'DAY 5', GRAY), ('EGO', 'DAY 40', GRAY), ('TALENT', 'DAY 120', GRAY), ('PATIENCE', 'DAY 365', GOLD)]
        for i, (n, d, c) in enumerate(rows):
            t0 = T_ASK + 0.5 + i * 0.3
            if t > t0:
                aa = ease(t, t0, 0.2)
                text(cr, n, 200, 540 + i * 85, 60, c, aa, anchor='l', outline=6)
                text(cr, d, 880, 540 + i * 85, 60, c, aa, anchor='r', fam='DejaVu Sans Mono', bold=True, outline=6)
        text(cr, 'comment your name 👇' if False else 'comment yours below', W / 2, 990, 40, WHITE, clamp((t - T_ASK - 2.2) / 0.3),
             fam='DejaVu Sans', bold=True)

def frame(t):
    sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); cr = cairo.Context(sf)
    cam = 1.0 + 0.06 * ease(t, T_LOW0, 3) - 0.06 * ease(t, T_TURN1, 1)
    shake = 0
    for th in (T_HYPE_CRACK + 0.25, T_EGO_FALL, T_TAL_FALL, T_SHORE):
        if th <= t < th + 0.3: shake = 12 * (1 - (t - th) / 0.3)
    for lt in (13.3, 15.0, 17.4):
        if lt <= t < lt + 0.2: shake = 6
    rnd = random.Random(int(t * 30))
    cr.save(); cy = 1300
    cr.translate(W / 2 + rnd.uniform(-shake, shake), cy + rnd.uniform(-shake, shake))
    cr.scale(cam, cam); cr.translate(-W / 2, -cy)
    scene(cr, t); cr.restore()
    header(cr, t)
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
