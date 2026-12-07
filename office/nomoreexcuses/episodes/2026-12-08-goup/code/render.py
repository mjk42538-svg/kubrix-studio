# NOMOREEXCUSES 8 Dec 2026 — "Stay here or go up?" GRAPHIC stickman Short (music-driven, no narration).
# Style: office/style_refs/stickman_night.md. Improvement focus #4 STORY ARC: question hook -> rivals mock -> low point
# (storm + red doubt rocks, hanging by one hand) -> turning line -> letter-by-letter name reveal -> cliffhanger question (Part 2).
# Helpers (stick, text, flame, glowdot, label, bubble) come from kit.py (= the 6 Dec fire renderer).
# Usage: python3 render.py | python3 render.py stills 1,5,9
import cairo, math, sys, subprocess, random, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import clamp, ease, lerp, spring, text, glowdot, stick, label, bubble, WHITE, GRAY, DIM, GOLD, RED

W, H, FPS = 1080, 1920, 30
DUR = 33.0
NF = int(DUR * FPS)
OUT = os.path.dirname(os.path.abspath(__file__))
GROUND = 1660; SUMMIT = 560
CH = GROUND - SUMMIT
HC = 200   # climber height

# ---------------- timeline ----------------
T_START = 1.3
T_MOCK = 3.6
T_RAIN0, T_MOT_SLIP, T_RAIN1 = 6.0, 6.6, 10.0
T_FLEX, T_EGO_HIT = 9.6, 10.6
T_NAP = 12.8
T_LOW0, T_DANGLE, T_LOW1 = 14.8, 16.9, 19.4
T_TURN0, T_TURN1 = 19.5, 21.7
T_REVEAL0, T_REVEAL1 = 21.9, 23.7
T_TOP = 24.6
T_L1, T_L2 = 25.4, 26.7
T_NEXT = 28.4
DAYK = [(0, 1), (T_START, 1), (T_MOT_SLIP, 21), (T_EGO_HIT, 60), (T_NAP, 110), (T_LOW0, 120), (T_LOW1, 199),
        (T_TURN1, 201), (T_TOP, 365)]

def day_at(t):
    if t <= 0: return 1
    for (a, da), (b, db) in zip(DAYK, DAYK[1:]):
        if t <= b:
            x = (t - a) / (b - a) if b > a else 1
            if b == T_TOP: x = x ** 1.5
            return int(round(lerp(da, db, x)))
    return 365

def kf(keys, t):
    if t <= keys[0][0]: return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t <= b:
            x = (t - a) / (b - a) if b > a else 1
            return lerp(va, vb, x)
    return keys[-1][1]

X = dict(com=120, ego=330, tal=545, mot=740, dis=935)
DISK = [(T_START, 0), (6, 0.12), (10, 0.22), (T_LOW0, 0.33), (T_DANGLE - 0.2, 0.37), (T_DANGLE, 0.34), (T_TURN1, 0.34),
        (T_TURN1 + 0.6, 0.40), (T_TOP - 0.25, 1.0)]
MOTK = [(T_START, 0), (5.0, 0.30), (T_MOT_SLIP, 0.32)]
EGOK = [(T_START, 0), (T_FLEX, 0.50), (T_EGO_HIT, 0.52)]
TALK = [(T_START, 0), (T_NAP - 0.3, 0.52)]
LEDGE = 0.52

def fy(frac): return GROUND - frac * CH

def climber(cr, x, frac, t, col, phase=0.0, moving=True, glow=0.0, a=1.0):
    base = fy(frac)
    s = math.sin(t * 9 + phase) if moving else 0
    return stick(cr, x, base, HC, col, t, arms=(168 + 14 * s, 168 - 14 * s), legs=(22 * s + 8, -22 * s - 8), glow=glow, a=a)

def rock_face(cr, t, warm):
    # sky
    g = cairo.LinearGradient(0, 0, 0, GROUND)
    g.add_color_stop_rgb(0, lerp(0.02, 0.55, warm), lerp(0.02, 0.32, warm), lerp(0.05, 0.12, warm))
    g.add_color_stop_rgb(1, lerp(0.04, 0.95, warm), lerp(0.04, 0.6, warm), lerp(0.06, 0.25, warm))
    cr.set_source(g); cr.rectangle(-W, -2600, 3 * W, GROUND + 2600); cr.fill()
    rnd = random.Random(2)
    for i in range(70):   # stars
        sx, sy = rnd.uniform(0, W), rnd.uniform(-900, 1200)
        cr.arc(sx, sy, rnd.uniform(1, 2.6), 0, 2 * math.pi)
        cr.set_source_rgba(1, 1, 1, (0.25 + 0.4 * abs(math.sin(t * 1.3 + i))) * (1 - warm)); cr.fill()
    # moon with rays
    ma = 1 - warm
    mx, my = 150, 520
    glowdot(cr, mx, my, 170, (1, 0.96, 0.85), 0.25 * ma)
    for i in range(16):
        ang = i * math.pi / 8 + t * 0.05
        cr.move_to(mx + math.cos(ang) * 58, my + math.sin(ang) * 58); cr.line_to(mx + math.cos(ang) * 90, my + math.sin(ang) * 90)
    cr.set_source_rgba(1, 1, 0.9, 0.18 * ma); cr.set_line_width(2); cr.stroke()
    cr.arc(mx, my, 36, 0, 2 * math.pi); cr.set_source_rgba(1, 0.98, 0.88, ma); cr.fill()
    # sun rising at the end
    if warm > 0:
        glowdot(cr, 600, SUMMIT + 40 - 160 * warm, 700, (1, 0.8, 0.4), 0.55 * warm)
    # the giant mountain behind (cliffhanger), appears at T_NEXT
    nk = ease(t, T_NEXT - 0.2, 1.6)
    if nk > 0:
        top = lerp(SUMMIT, -760, nk)
        cr.move_to(150, SUMMIT + 20); cr.line_to(430, top + 260); cr.line_to(560, top); cr.line_to(700, top + 300)
        cr.line_to(1080, SUMMIT - 150); cr.line_to(1080, SUMMIT + 20); cr.close_path()
        cr.set_source_rgba(0.07, 0.05, 0.06, 1); cr.fill()
        if nk > 0.85:   # tiny dark figure on the peak with red eyes
            fa = clamp((t - T_NEXT - 1.4) / 0.4)
            stick(cr, 560, top + 2, 130, (0.02, 0.02, 0.02), t, arms=(25, 25), a=1)
            for ex in (-9, 9):
                glowdot(cr, 560 + ex, top - 112, 30, RED, 0.9 * fa)
                cr.arc(560 + ex, top - 112, 4.5, 0, 2 * math.pi); cr.set_source_rgba(1, 0.3, 0.25, fa); cr.fill()
    # cliff: one big rock wall from x=240 to the right edge
    cr.move_to(250, GROUND); cr.line_to(235, 1400); cr.line_to(262, 1180); cr.line_to(240, 950); cr.line_to(270, 760)
    cr.line_to(255, SUMMIT); cr.line_to(1100, SUMMIT); cr.line_to(1100, GROUND); cr.close_path()
    cg = cairo.LinearGradient(0, SUMMIT, 0, GROUND)
    cg.add_color_stop_rgb(0, 0.16 + 0.2 * warm, 0.15 + 0.12 * warm, 0.15 + 0.04 * warm); cg.add_color_stop_rgb(1, 0.08, 0.08, 0.085)
    cr.set_source(cg); cr.fill()
    rnd = random.Random(9); cr.set_line_width(2)
    for i in range(90):
        x0 = rnd.uniform(270, W); y0 = rnd.uniform(SUMMIT + 20, GROUND)
        cr.move_to(x0, y0); cr.line_to(x0 + rnd.uniform(-50, 50), y0 + rnd.uniform(-30, 30))
    cr.set_source_rgba(0.03, 0.03, 0.03, 0.55); cr.stroke()
    cr.move_to(255, SUMMIT); cr.line_to(1100, SUMMIT); cr.set_source_rgba(0.55, 0.52, 0.48, 0.8); cr.set_line_width(3); cr.stroke()
    # talent's ledge
    ly = fy(LEDGE)
    cr.move_to(X['tal'] - 20, ly); cr.line_to(X['tal'] + 190, ly); cr.line_to(X['tal'] + 150, ly + 30); cr.line_to(X['tal'] - 10, ly + 26)
    cr.close_path(); cr.set_source_rgba(0.24, 0.23, 0.22, 1); cr.fill()
    # ropes
    for k in ('ego', 'tal', 'mot', 'dis'):
        x = X[k] + 14
        cr.move_to(x, SUMMIT - 4); cr.curve_to(x + 3, SUMMIT + 400, x - 3, GROUND - 400, x + 1, GROUND)
        cr.set_source_rgba(0.85, 0.82, 0.75, 0.55); cr.set_line_width(3); cr.stroke()
        cr.rectangle(x - 8, SUMMIT - 14, 16, 12); cr.set_source_rgba(0.6, 0.6, 0.6, 1); cr.fill()
    # ground band
    gg = cairo.LinearGradient(0, GROUND, 0, H + 900)
    gg.add_color_stop_rgb(0, 0.22, 0.21, 0.19); gg.add_color_stop_rgb(0.4, 0.1, 0.1, 0.1); gg.add_color_stop_rgb(1, 0.02, 0.02, 0.02)
    cr.set_source(gg); cr.rectangle(-W, GROUND, 3 * W, 1400); cr.fill()
    cr.move_to(-W, GROUND); cr.line_to(2 * W, GROUND); cr.set_source_rgba(0.45, 0.43, 0.4, 0.7); cr.set_line_width(2); cr.stroke()

def rain(cr, t, ra):
    if ra <= 0: return
    rnd = random.Random(7); cr.set_line_width(2)
    for i in range(170):
        x0 = rnd.uniform(-100, W + 50); sp = rnd.uniform(1500, 2300); off = rnd.uniform(0, 2600)
        y0 = (off + t * sp) % 2600 - 500
        cr.move_to(x0 + y0 * 0.08, y0); cr.line_to(x0 + y0 * 0.08 + 5, y0 + 46)
    cr.set_source_rgba(0.7, 0.75, 0.85, 0.35 * ra); cr.stroke()

def couch(cr, x):
    cr.rectangle(x - 95, GROUND - 60, 230, 60); cr.set_source_rgba(0.35, 0.18, 0.18, 1); cr.fill()
    cr.rectangle(x - 95, GROUND - 120, 230, 60); cr.set_source_rgba(0.28, 0.14, 0.14, 1); cr.fill()
    cr.rectangle(x - 110, GROUND - 85, 26, 85); cr.rectangle(x + 125, GROUND - 85, 26, 85)
    cr.set_source_rgba(0.4, 0.2, 0.2, 1); cr.fill()

def scene(cr, t):
    warm = ease(t, T_TOP - 0.2, 2.0)
    low = clamp((t - T_LOW0) / 0.6) * clamp((T_TURN1 + 0.3 - t) / 0.5)
    rock_face(cr, t, warm)

    # ---- COMFORT on a couch at the bottom, never moves
    couch(cr, X['com'] + 20)
    stick(cr, X['com'], GROUND - 55, 150, GRAY, t, arms=(30, 70), sit=True, headtilt=(-25 if t > T_TOP + 0.5 else 8))
    label(cr, 'COMFORT', X['com'] + 10, GROUND - 230, GRAY, size=27)
    bubble(cr, 'we could stay here...', X['com'] + 190, GROUND - 420, t, 1.5, 3.4, WHITE, 32)
    bubble(cr, 'stay with us!', X['com'] + 150, GROUND - 300, t, T_MOT_SLIP + 2.4, T_MOT_SLIP + 3.8, GRAY, 30)

    # ---- MOTIVATION: fastest start, rain makes him slip on day 21, slides down, joins the couch
    if t < T_MOT_SLIP:
        f = kf(MOTK, t); climber(cr, X['mot'], f, t, WHITE, 1.3, moving=t > T_START)
        label(cr, 'MOTIVATION', X['mot'], fy(f) - HC - 40, WHITE, size=27)
    elif t < T_MOT_SLIP + 1.0:
        k = clamp((t - T_MOT_SLIP) / 1.0) ** 2; f = lerp(0.32, 0, k)
        stick(cr, X['mot'], fy(f), HC, GRAY, t, arms=(175, 175), legs=(30, -30))
        label(cr, 'MOTIVATION', X['mot'], fy(f) - HC - 40, GRAY, size=27)
    else:
        wk = ease(t, T_MOT_SLIP + 1.4, 1.6)
        if wk < 1:
            x = lerp(X['mot'], X['com'] + 140, wk)
            stick(cr, x, GROUND, HC, GRAY, t, walk=t * 9 if t > T_MOT_SLIP + 1.4 else 0, arms=(15, 15), headtilt=25)
            label(cr, 'MOTIVATION', x, GROUND - HC - 40, GRAY, size=27)
        else:
            stick(cr, X['com'] + 140, GROUND - 55, 150, GRAY, t, arms=(20, 20), sit=True, headtilt=(-25 if t > T_TOP + 0.5 else 30))
            label(cr, 'MOTIVATION', X['com'] + 150, GROUND - 270, GRAY, size=27)
    bubble(cr, "LET'S GOOO!", X['mot'] - 30, fy(0.2) - HC - 90, t, 1.6, 3.3, WHITE, 34)
    bubble(cr, 'too slippery...', X['mot'] - 40, fy(0.3) - HC - 90, t, T_MOT_SLIP + 0.1, T_MOT_SLIP + 1.4, GRAY, 30)

    # ---- EGO: crown, climbs fast, mocks, lets go with one hand to flex, SETBACK rock knocks him off
    if t < T_EGO_HIT:
        f = kf(EGOK, t); flex = t > T_FLEX
        if flex:
            hn = stick(cr, X['ego'], fy(f), HC, WHITE, t, arms=(172, 100), elbows={'r': -80}, legs=(15, -10))
        else:
            hn = climber(cr, X['ego'], f, t, WHITE, 0.4, moving=t > T_START)
        col = WHITE; hdx, hdy = hn['head']
    else:
        k = clamp((t - T_EGO_HIT) / 0.7) ** 2; f = lerp(0.52, 0, k)
        lying = t > T_EGO_HIT + 0.7
        hn = stick(cr, X['ego'] + (60 if lying else 0), (GROUND - 12) if lying else fy(f), HC, GRAY, t,
                   arms=(150, 150) if not lying else (20, 20), legs=(30, -30), lying=lying, lean=(0 if lying else 25 * k))
        col = GRAY; hdx, hdy = hn['head']
    cx, cy = hdx, hdy - 26   # crown
    cr.move_to(cx - 18, cy + 8); cr.line_to(cx - 18, cy - 8); cr.line_to(cx - 9, cy); cr.line_to(cx, cy - 14)
    cr.line_to(cx + 9, cy); cr.line_to(cx + 18, cy - 8); cr.line_to(cx + 18, cy + 8); cr.close_path()
    cr.set_source_rgba(*GOLD, 1 if col == WHITE else 0.45); cr.fill()
    if t < T_EGO_HIT + 0.7:
        label(cr, 'EGO', X['ego'], hdy - 70, col, size=27)
    else:
        label(cr, 'EGO', X['ego'] + 60, GROUND - 120, GRAY, size=27)
    bubble(cr, 'HA HA! TOO SLOW!', X['ego'] + 120, fy(0.22) - HC - 100, t, T_MOCK, T_MOCK + 1.7, WHITE, 34)
    bubble(cr, 'LOOK AT ME', X['ego'] + 80, fy(0.5) - HC - 90, t, T_FLEX, T_EGO_HIT, WHITE, 34)
    bubble(cr, 'UNFAIR!!', X['ego'] + 110, GROUND - 230, t, T_EGO_HIT + 0.8, T_EGO_HIT + 2.2, RED, 44)
    # SETBACK rock
    if T_FLEX + 0.3 < t < T_EGO_HIT + 0.9:
        ry = lerp(SUMMIT - 300, fy(0.52) - HC, clamp((t - T_FLEX - 0.3) / (T_EGO_HIT - T_FLEX - 0.3)) ** 2)
        if t > T_EGO_HIT: ry += (t - T_EGO_HIT) * 900
        cr.save(); cr.translate(X['ego'] + 10, ry); cr.rotate(t * 5)
        cr.move_to(-40, -10); cr.line_to(-15, -38); cr.line_to(30, -30); cr.line_to(42, 10); cr.line_to(5, 38); cr.line_to(-35, 25)
        cr.close_path(); cr.set_source_rgba(0.5, 0.12, 0.1, 1); cr.fill(); cr.restore()
        text(cr, 'SETBACK', X['ego'] + 10, ry - 70, 34, RED, 1, fam='DejaVu Sans Mono', bold=True, outline=5)

    # ---- TALENT: smooth climber, stops on a comfy ledge on day 110, naps
    if t < T_NAP:
        f = kf(TALK, t)
        if t < T_NAP - 0.3: climber(cr, X['tal'], f, t, WHITE, 2.2, moving=t > T_START)
        else: stick(cr, X['tal'] + 40, fy(LEDGE), HC, WHITE, t, arms=(20, 30))
        label(cr, 'TALENT', X['tal'], fy(f) - HC - 40, WHITE, size=27)
        for i in range(3):
            ang = t * 2 + i * 2.1
            text(cr, '*', X['tal'] + math.cos(ang) * 60, fy(f) - HC + math.sin(ang) * 16, 30, WHITE, 0.8, fam='DejaVu Sans', bold=True)
    elif t < T_TOP + 0.6:
        stick(cr, X['tal'] + 70, fy(LEDGE) - 10, HC, GRAY, t, lying=True, arms=(20, 20), legs=(4, -4))
        label(cr, 'TALENT', X['tal'] + 90, fy(LEDGE) - 80, GRAY, size=27)
        for i in range(3):
            k = ((t - T_NAP) * 0.7 + i / 3) % 1
            text(cr, 'z', X['tal'] - 20 + k * 40, fy(LEDGE) - 50 - k * 120, 26 + 18 * k, WHITE, 1 - k, fam='DejaVu Sans', bold=True)
    else:
        stick(cr, X['tal'] + 40, fy(LEDGE), 150, GRAY, t, arms=(40, 30), sit=True, headtilt=-20)
        label(cr, 'TALENT', X['tal'] + 40, fy(LEDGE) - 200, GRAY, size=27)
        bubble(cr, '???', X['tal'] + 60, fy(LEDGE) - 260, t, T_TOP + 0.7, T_NEXT, WHITE, 40)
    bubble(cr, "I'll catch up...", X['tal'] + 40, fy(LEDGE) - HC - 110, t, T_NAP - 0.2, T_NAP + 1.6, WHITE, 32)

    # ---- THE HERO (??? -> DISCIPLINE): slow, steady; dangles by one hand in the storm; reveal; summit
    x = X['dis']
    gold = t > T_REVEAL1
    col = GOLD if gold else WHITE
    if t < T_TOP - 0.25:
        f = kf(DISK, t)
        if T_DANGLE <= t < T_TURN1:
            sw = math.sin(t * 3.2) * 9
            hn = stick(cr, x + sw * 0.6, fy(f), HC, col, t, arms=(178, 30 + sw), legs=(8 + sw, -4 + sw), lean=sw * 0.4)
        else:
            sp = 6.0 if t < T_TURN1 else 13.0
            hn = stick(cr, x, fy(f), HC, col, t, arms=(168 + 14 * math.sin(t * sp), 168 - 14 * math.sin(t * sp)),
                       legs=(22 * math.sin(t * sp) + 8, -22 * math.sin(t * sp) - 8), glow=(1.0 if gold else 0.35))
        hy = fy(f) - HC - 40
    else:
        k = ease(t, T_TOP - 0.25, 0.4)
        x = 800
        hn = stick(cr, x, SUMMIT, HC * 1.05, GOLD, t, arms=(150, 150), glow=1.0)
        hy = SUMMIT - HC - 50
    # label: ??? until the reveal, then letter by letter
    name = 'DISCIPLINE'
    if t < T_REVEAL0:
        label(cr, '???', x, hy, WHITE, size=26)
    else:
        n = int(clamp((t - T_REVEAL0) / (T_REVEAL1 - T_REVEAL0 - 0.3)) * len(name))
        s = name[:n] + '_' * (len(name) - n)
        rk = spring(t, T_REVEAL1) if gold else 0
        if gold:
            glowdot(cr, x, hy, 130, GOLD, 0.35 * (1 - 0.5 * ease(t, T_REVEAL1 + 0.5, 1)))
            cr.arc(x, hy, 40 + 90 * min(1, (t - T_REVEAL1) * 2), 0, 2 * math.pi)
            cr.set_source_rgba(*GOLD, clamp(1 - (t - T_REVEAL1) * 1.5)); cr.set_line_width(5); cr.stroke()
        text(cr, s, min(x, 960), hy, 34 if not gold else 36 + 8 * (1 - ease(t, T_REVEAL1, 0.4)),
             col, 1, fam='DejaVu Sans Mono', bold=True, outline=6)
    bubble(cr, '...one more grip.', x - 140, fy(0.12) - HC - 90, t, 7.2, 8.8, WHITE, 30)

    # storm overlay: rain, lightning, red doubt rocks falling past the hero
    ra = clamp((t - T_RAIN0 + 0.3) / 0.4) * clamp((T_RAIN1 + 0.4 - t) / 0.4) + low
    rain(cr, t, min(1, ra))
    if low > 0:
        cr.set_source_rgba(0, 0, 0.02, 0.5 * low); cr.rectangle(-W, -2600, 3 * W, 5000); cr.fill()
        hx = X['dis']; hyy = fy(kf(DISK, t)) - HC * 0.6
        glowdot(cr, hx, hyy, 240, (0.8, 0.85, 1), 0.12 * low)
        for i, (s, px, t0) in enumerate([('TOO HARD', 700, 15.2), ('WHO DO YOU THINK YOU ARE?', 560, 16.1),
                                          ('GIVE UP', 860, 17.0), ("YOU'LL NEVER MAKE IT", 600, 18.0)]):
            if t0 < t < t0 + 1.8:
                ry = SUMMIT - 100 + (t - t0) ** 2 * 520
                text(cr, s, px, ry, 40, RED, clamp((t - t0) / 0.15) * low, fam='DejaVu Sans Mono', bold=True, outline=6)
        for lt in (15.6, 17.0, 18.5):
            if lt < t < lt + 0.25:
                a = 1 - (t - lt) / 0.25
                cr.set_source_rgba(0.9, 0.92, 1, 0.45 * a); cr.rectangle(-W, -2600, 3 * W, 5000); cr.fill()
                rnd = random.Random(int(lt * 10)); px, py = rnd.uniform(60, 220), -200
                cr.move_to(px, py)
                while py < 900:
                    px += rnd.uniform(-50, 50); py += rnd.uniform(60, 120); cr.line_to(px, py)
                cr.set_source_rgba(1, 1, 1, a); cr.set_line_width(5); cr.stroke()
    # summit gold flash
    if T_TOP - 0.1 < t < T_TOP + 0.45:
        cr.set_source_rgba(1, 0.92, 0.7, 0.6 * (1 - (t - T_TOP + 0.1) / 0.55)); cr.rectangle(-W, -2600, 3 * W, 5000); cr.fill()

def header(cr, t):
    k = ease(t, 1.0, 0.45)
    if k < 1:   # frame-0 cover
        a = 1 - k
        cr.set_source_rgba(0, 0, 0, 0.5 * a); cr.rectangle(0, 110, W, 560); cr.fill()
        text(cr, 'STAY HERE', W / 2, 250, 160, WHITE, a, outline=10, scale=1 + 0.03 * math.sin(t * 8))
        text(cr, 'OR GO UP?', W / 2, 440, 190, GOLD, a, outline=10, glow=18, scale=1 + 0.03 * math.sin(t * 8 + 1))
        text(cr, 'ONLY ONE MAKES IT', W / 2, 610, 66, WHITE, a, outline=8)
        ax, ay = X['dis'], 1180 + 18 * math.sin(t * 9)
        cr.move_to(ax, ay); cr.line_to(ax, ay + 190); cr.set_source_rgba(*RED, a); cr.set_line_width(16); cr.stroke()
        cr.move_to(ax - 40, ay + 165); cr.line_to(ax, ay + 225); cr.line_to(ax + 40, ay + 165); cr.close_path(); cr.fill()
    a = k
    if T_TURN0 <= t < T_TURN1:   # the turning line, typed big over the storm
        s1, s2 = 'NO ONE IS CLIMBING', 'THIS FOR YOU.'
        n1 = int(clamp((t - T_TURN0) / 0.7) * len(s1)); n2 = int(clamp((t - T_TURN0 - 0.8) / 0.6) * len(s2))
        fa = clamp((T_TURN1 - t) / 0.25)
        cr.set_source_rgba(0, 0, 0, 0.55 * fa); cr.rectangle(0, 820, W, 300); cr.fill()
        text(cr, s1[:n1], W / 2, 920, 66, WHITE, fa, fam='DejaVu Sans Mono', bold=True, outline=6)
        text(cr, s2[:n2], W / 2, 1015, 66, WHITE, fa, fam='DejaVu Sans Mono', bold=True, outline=6)
    if t < T_L1 - 0.2:
        text(cr, 'WE COULD STAY HERE... OR GO UP?', W / 2, 140, 40, WHITE, a, fam='DejaVu Sans Mono', bold=True)
        d = day_at(t)
        pulse = 1 + 0.06 * max(0, math.sin(t * 20)) if t < T_TOP else 1 + 0.25 * (1 - ease(t, T_TOP, 0.5))
        text(cr, f'DAY {d}', W / 2, 260, 118 if t < T_TOP else 150, GOLD if t >= T_TOP else WHITE, a, outline=8, scale=pulse,
             glow=(16 if t >= T_TOP else 0))
    elif t < T_NEXT:
        l1 = 'THE CLIFF NEVER GOT SHORTER.'; l2 = 'HE GOT STRONGER.'
        n1 = int(clamp((t - T_L1) / 0.9) * len(l1)); n2 = int(clamp((t - T_L2) / 0.6) * len(l2))
        fa = clamp((T_NEXT - t) / 0.3)
        text(cr, l1[:n1], 60, 150, 50, WHITE, fa, fam='DejaVu Sans Mono', bold=True, anchor='l', outline=5)
        text(cr, l2[:n2], 60, 228, 58, GOLD, fa, fam='DejaVu Sans Mono', bold=True, anchor='l', outline=5)
    if t > T_NEXT + 1.6:   # cliffhanger
        s = spring(t, T_NEXT + 1.6)
        cr.set_source_rgba(0, 0, 0, 0.6); cr.rectangle(0, 1080, W, 420); cr.fill()
        text(cr, "BUT SOMEONE'S", W / 2, 1160, 80, WHITE, 1, outline=8, scale=0.5 + 0.5 * min(1.15, s))
        text(cr, 'ALREADY UP THERE.', W / 2, 1255, 80, WHITE, 1, outline=8, scale=0.5 + 0.5 * min(1.15, s))
        if t > T_NEXT + 2.4:
            s2 = spring(t, T_NEXT + 2.4)
            text(cr, 'WHO IS IT?', W / 2, 1375, 120, GOLD, 1, outline=8, glow=14, scale=0.5 + 0.5 * min(1.15, s2))
            text(cr, 'guess in the comments  ·  part 2 soon', W / 2, 1465, 32, WHITE, clamp((t - T_NEXT - 2.9) / 0.3),
                 fam='DejaVu Sans', bold=True)

def frame(t):
    sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); cr = cairo.Context(sf)
    cam = 1.0 + 0.05 * ease(t, T_LOW0, 3) - 0.05 * ease(t, T_TURN1, 1)
    pan = 900 * ease(t, T_NEXT - 0.2, 1.8) ** 1.2   # tilt up to reveal the giant mountain
    zoom_out = 1 - 0.18 * ease(t, T_NEXT - 0.2, 1.8)
    shake = 0
    for th in (T_MOT_SLIP + 0.9, T_EGO_HIT, T_EGO_HIT + 0.7, T_TOP):
        if th <= t < th + 0.3: shake = 10 * (1 - (t - th) / 0.3)
    for lt in (15.6, 17.0, 18.5):
        if lt <= t < lt + 0.2: shake = 6
    cr.save()
    cy = 1100
    cr.translate(W / 2 + random.uniform(-shake, shake), cy + random.uniform(-shake, shake) + pan)
    cr.scale(cam * zoom_out, cam * zoom_out)
    cr.translate(-W / 2, -cy)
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
