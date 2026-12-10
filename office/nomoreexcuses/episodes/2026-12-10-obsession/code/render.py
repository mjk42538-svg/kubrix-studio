# NOMOREEXCUSES 10 Dec 2026 — "Obsession Got There First" REFLECTION Short = PART 2 of the climb cliffhanger (DoQLD9eGmO4).
# Improvement focus #8 SERIES PAYOFF: answer the viewers' guesses (their comments on screen), letter-by-letter OBSESSION reveal,
# Part-1 picture-in-picture recap, new question + new cliffhanger ("one more climber").
# World: one giant night mountain (the one revealed at the end of Part 1). Helpers from the goup kit (= fire kit).
# Usage: python3 render.py | python3 render.py stills 1,5,9
import sys, os, json, math, random, subprocess, cairo, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
GOUP = os.path.join(HERE, '..', '..', '2026-12-08-goup', 'code')
sys.path.insert(0, GOUP)
from kit import clamp, ease, lerp, spring, text, glowdot, stick, font, WHITE, GRAY, DIM, GOLD, RED
_sp = importlib.util.spec_from_file_location('goup_render', os.path.join(GOUP, 'render.py'))
G1 = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(G1)

W, H, FPS = 1080, 1920, 30
D = json.load(open(f'{HERE}/work/timing.json'))
WORDS = D['words']; PH = D['phrases']; DUR = D['duration'] + 0.4
NF = int(DUR * FPS)
OBS_C = (0.42, 0.12, 0.12)
def ws(i): return WORDS[i]['s']
def P(i): return PH[i]['start'] if i < len(PH) else DUR
def phrase_at(t):
    k = 0
    for i, p in enumerate(PH):
        if t >= p['start'] - 0.05: k = i
    return k
KEY = {'top', 'thirty', 'four', 'guessed', 'discipline', 'cliff', 'obsession.', 'obsession', 'month.', 'sleep.', 'friends.', 'rest',
       'more.', 'winner.', 'nobody', 'climb.', 'sprints.', 'works...', 'human.', 'forty,', 'shaking.', 'fifty,', 'why', 'sixty,',
       'up.', 'discipline?', 'still', 'climbing.', 'pace.', 'rope.', 'every', 'first.', 'standing', 'year', 'later.', 'really',
       'mountain?', 'below.', 'follow,', 'climber', 'yet.'}

def rrect(cr, x, y, w, h, r):
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cr.close_path()

# ---------------- world: one giant mountain, peak at (540, 0), base at y = 2600 ----------------
BASE = 2600; HALF = 900
def lpos(p): y = BASE * (1 - p); return 540 - HALF * (1 - p) + 70 * (1 - p) ** 0.5 + 40, y   # discipline, left face
def rpos(p): y = BASE * (1 - p); return 540 + HALF * (1 - p) - 70 * (1 - p) ** 0.5 - 40, y   # obsession, right face

def world(cr, t, warm=0.0):
    g = cairo.LinearGradient(0, -1400, 0, BASE)
    g.add_color_stop_rgb(0, lerp(0.02, 0.45, warm), lerp(0.02, 0.28, warm), lerp(0.05, 0.12, warm))
    g.add_color_stop_rgb(1, lerp(0.05, 0.8, warm), lerp(0.05, 0.5, warm), lerp(0.08, 0.22, warm))
    cr.set_source(g); cr.rectangle(-3000, -3000, 7000, 7000); cr.fill()
    rnd = random.Random(4)
    for i in range(160):
        sx, sy = rnd.uniform(-1400, 2500), rnd.uniform(-1400, 1600)
        cr.arc(sx, sy, rnd.uniform(1.5, 4), 0, 2 * math.pi)
        cr.set_source_rgba(1, 1, 1, (0.2 + 0.45 * abs(math.sin(t * 1.2 + i))) * (1 - warm)); cr.fill()
    mx, my = -150, -500
    glowdot(cr, mx, my, 380, (1, 0.96, 0.85), 0.22 * (1 - warm))
    for i in range(16):
        ang = i * math.pi / 8 + t * 0.05
        cr.move_to(mx + math.cos(ang) * 120, my + math.sin(ang) * 120); cr.line_to(mx + math.cos(ang) * 190, my + math.sin(ang) * 190)
    cr.set_source_rgba(1, 1, 0.9, 0.18 * (1 - warm)); cr.set_line_width(4); cr.stroke()
    cr.arc(mx, my, 80, 0, 2 * math.pi); cr.set_source_rgba(1, 0.98, 0.88, 1 - warm); cr.fill()
    if warm > 0: glowdot(cr, 540, -200, 1500, (1, 0.8, 0.4), 0.5 * warm)
    # far ridges
    cr.move_to(-1500, BASE); cr.line_to(-900, 900); cr.line_to(-500, 1500); cr.line_to(-200, 1100); cr.line_to(100, BASE); cr.close_path()
    cr.move_to(900, BASE); cr.line_to(1300, 1000); cr.line_to(1700, 1400); cr.line_to(2100, 800); cr.line_to(2600, BASE); cr.close_path()
    cr.set_source_rgba(0.06, 0.06, 0.08, 1); cr.fill()
    # main mountain
    cr.move_to(540 - HALF - 60, BASE); cr.line_to(330, 700); cr.line_to(400, 140); cr.line_to(430, 0); cr.line_to(660, 0); cr.line_to(690, 150)
    cr.line_to(760, 760); cr.line_to(540 + HALF + 60, BASE); cr.close_path()
    mg = cairo.LinearGradient(0, 0, 0, BASE)
    mg.add_color_stop_rgb(0, 0.2 + 0.2 * warm, 0.19 + 0.12 * warm, 0.19 + 0.05 * warm); mg.add_color_stop_rgb(1, 0.07, 0.07, 0.075)
    cr.set_source(mg); cr.fill()
    # snow cap
    cr.move_to(430, 0); cr.line_to(660, 0); cr.line_to(690, 150); cr.line_to(700, 330); cr.line_to(640, 280); cr.line_to(590, 350); cr.line_to(530, 290)
    cr.line_to(470, 360); cr.line_to(400, 300); cr.line_to(400, 140); cr.close_path(); cr.set_source_rgba(0.62, 0.64, 0.7, 0.6); cr.fill()
    rnd = random.Random(11); cr.set_line_width(3)
    for i in range(110):
        y0 = rnd.uniform(380, BASE); half = HALF * y0 / BASE
        x0 = rnd.uniform(540 - half * 0.9, 540 + half * 0.9)
        cr.move_to(x0, y0); cr.line_to(x0 + rnd.uniform(-70, 70), y0 + rnd.uniform(-40, 40))
    cr.set_source_rgba(0.02, 0.02, 0.02, 0.5); cr.stroke()
    # ropes from the peak down both faces
    for f in (lpos, rpos):
        cr.move_to(540, 10)
        for j in range(1, 21):
            x, y = f(1 - j / 20); cr.line_to(x + (14 if f is lpos else -14), y - 20)
        cr.set_source_rgba(0.85, 0.82, 0.75, 0.45); cr.set_line_width(4); cr.stroke()
    cr.rectangle(522, -6, 36, 22); cr.set_source_rgba(0.6, 0.6, 0.6, 1); cr.fill()
    # ground
    cr.rectangle(-3000, BASE, 7000, 2000); cr.set_source_rgba(0.1, 0.1, 0.1, 1); cr.fill()
    cr.move_to(-3000, BASE); cr.line_to(4000, BASE); cr.set_source_rgba(0.45, 0.43, 0.4, 0.7); cr.set_line_width(3); cr.stroke()

def eyes(cr, head, h, a=1.0, t=0.0):
    hx, hy = head
    if a <= 0.01: return
    twitch = 3 * math.sin(t * 23) if a > 0.5 else 0
    for ex in (-0.045, 0.045):
        glowdot(cr, hx + ex * h + twitch, hy, h * 0.12, RED, 0.8 * a)
        cr.arc(hx + ex * h + twitch, hy, h * 0.022, 0, 2 * math.pi); cr.set_source_rgba(1, 0.35, 0.3, a); cr.fill()

def obsession(cr, t, k, lt):
    """returns (head, h) of the figure for overlays"""
    h = 230
    if 6 <= k <= 11:          # flashback: sprinting up the right face, DAY 1 -> 30
        p = ease(t, P(6) + 0.2, P(12) - P(6) - 0.9) ** 1.1
        x, y = rpos(p)
        s = math.sin(t * 26)
        hd = stick(cr, x, y, h, OBS_C, t, arms=(165 + 25 * s, 165 - 25 * s), legs=(30 * s + 10, -30 * s - 10), glow=0.8, lean=-8)
        for j in range(6):    # speed lines
            cr.move_to(x + 60 + j * 8, y - 40 - j * 30); cr.line_to(x + 200 + j * 20, y + 40 - j * 30)
        cr.set_source_rgba(*RED, 0.5); cr.set_line_width(5); cr.stroke()
        eyes(cr, hd['head'], h, 1, t); return hd['head'], h
    x, y = 560, 2
    burned = clamp((t - ws(118)) / 0.6) if t >= ws(118) else 0.0     # "sits down" (day 60)
    shake = 0
    if k >= 20: shake = 4 + 4 * (k >= 21)
    if burned < 1:
        col = tuple(lerp(c, g, burned) for c, g in zip(OBS_C, (0.3, 0.3, 0.32)))
        if 12 <= k <= 14:  arms = (40, 150)                               # one fist up: "I did it in 30"
        elif k >= 20:      arms = (60 + 8 * math.sin(t * 40), 60 + 8 * math.cos(t * 43))
        else:              arms = (25, 25)
        hd = stick(cr, x + random.uniform(-shake, shake), y, h, col, t, arms=arms, glow=0.7 * (1 - burned),
                   lean=lerp(0, 8, burned), headtilt=lerp(0, 25, burned))
    else:
        hd = stick(cr, x + 70, y, 170, (0.3, 0.3, 0.32), t, arms=(30, 20), sit=True, headtilt=30)
    eyes(cr, hd['head'], h, 1 - burned, t)
    return hd['head'], h

def discipline(cr, t, k):
    h = 230
    if k < 24:
        p = 0.03 if k < 12 else lerp(0.03, 0.14, clamp((t - P(12)) / (P(24) - P(12))))
    elif k < 29:
        p = lerp(0.14, 0.985, clamp((t - P(24)) / (P(29) - P(24) - 0.2)) ** 1.15)
    else:
        p = 1.0
    gold = t > P(24)
    col = GOLD if gold else WHITE
    if p < 0.99:
        x, y = lpos(p); s = math.sin(t * 7)
        hd = stick(cr, x, y, h, col, t, arms=(165 + 14 * s, 165 - 14 * s), legs=(22 * s + 8, -22 * s - 8), glow=0.5 + 0.6 * gold, lean=6)
    else:
        x, y = 470, 0
        reach = ease(t, ws(146), 0.5)       # offers a hand to the burned-out climber
        hd = stick(cr, x, y, h * 1.05, GOLD, t, arms=(25, lerp(25, 95, reach)), glow=1.2)
    label_y = hd['head'][1] - 95
    text(cr, 'DISCIPLINE', hd['head'][0], label_y, 38, col, 1, fam='DejaVu Sans', bold=True, outline=6)
    return hd

# camera: (cx, cy, zoom) world point drawn at screen (540, 1150)
def cam_at(t, k):
    peak = (545, 60, 1.55)
    whole = (540, 1250, 0.43)
    if k <= 1: return peak
    if k == 2: return peak
    if k == 3:
        x = ease(t, P(3) + 0.1, 1.2); return (540, lerp(2300, 60, x), lerp(0.7, 1.2, x))
    if k in (4, 5): return (545, 40, lerp(1.2, 1.8, ease(t, P(4), 1.5)))
    if 6 <= k <= 11: return whole
    if 12 <= k <= 14: return (545, 60, 1.3)
    if 15 <= k <= 17: return (545, 60, 1.3)
    if 18 <= k <= 23: return (545, 40, lerp(1.4, 1.7, ease(t, P(18), 6)))
    if 24 <= k <= 28:
        p = lerp(0.14, 0.985, clamp((t - P(24)) / (P(29) - P(24) - 0.2)) ** 1.15)
        x, y = lpos(p); z = 1.0
        return (lerp(x, 520, p ** 3), y - 120, z)
    if 29 <= k <= 33: return (540, -170, 1.35)
    if k == 34:
        x = ease(t, ws(171), 1.0); return (lerp(520, 420, x), lerp(40, 2450, x), lerp(1.35, 1.0, x))
    return peak

# ---------------- overlays ----------------
def captions(cr, t, y=330):
    k = phrase_at(t); p = PH[k]
    wsl = WORDS[p['w0']:p['w1'] + 1]
    lines = []; cur = []
    for w in wsl:
        if sum(len(x['w']) + 1 for x in cur) + len(w['w']) > 16 and cur: lines.append(cur); cur = []
        cur.append(w)
    if cur: lines.append(cur)
    li = 0
    for i, L in enumerate(lines):
        if t >= L[0]['s'] - 0.05: li = i
    show = lines[max(0, li - 1): li + 1] if li > 0 else lines[:1]
    for L in show:
        font(cr, 92, 'Anton'); widths = [cr.text_extents(w['w'].upper() + ' ').x_advance for w in L]
        x = W / 2 - sum(widths) / 2
        for w, wd in zip(L, widths):
            if t >= w['s'] - 0.04:
                key = w['w'].lower() in KEY or w['w'].lower().strip(',.!?:"') in KEY
                isobs = 'obsess' in w['w'].lower()
                sc = 1 + 0.25 * (1 - ease(t, w['s'] - 0.04, 0.15))
                text(cr, w['w'].upper(), x, y, 92, RED if isobs else (GOLD if key else WHITE), 1, anchor='l', outline=9, scale=sc)
            x += wd
        y += 112

def typed(t, s, t0, d): return s[:int(clamp((t - t0) / d) * len(s))]

def stamp(cr, s, x, y, t, t0, col=RED, size=110, rot=-10):
    if t < t0: return
    sc = 1 + 1.4 * (1 - ease(t, t0, 0.18))
    cr.save(); cr.translate(x, y); cr.rotate(math.radians(rot)); cr.scale(sc, sc)
    font(cr, size, 'Anton'); e = cr.text_extents(s)
    rrect(cr, -e.width / 2 - 30, -size * 0.62, e.width + 60, size * 1.24, 16)
    cr.set_source_rgba(*col, clamp((t - t0) / 0.1)); cr.set_line_width(10); cr.stroke()
    text(cr, s, 0, 0, size, col, clamp((t - t0) / 0.1))
    cr.restore()

GUESSES = ['Obsession', 'obsession or maddness or mania', 'Its obsess... tion']
def guesses_panel(cr, t, t0, y0=1330, right=False):
    text(cr, 'YOUR GUESSES:', W / 2, y0 - 70, 54, GOLD, ease(t, t0, 0.2), outline=7)
    for i, g in enumerate(GUESSES):
        ti = t0 + 0.25 + 0.35 * i
        if t < ti: continue
        s = min(1.08, spring(t, ti))
        cr.save(); cr.translate(W / 2, y0 + 30 + i * 140); cr.scale(max(s, .02), max(s, .02))
        rrect(cr, -460, -55, 920, 110, 26); cr.set_source_rgba(0.1, 0.1, 0.12, 0.95); cr.fill_preserve()
        cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(3); cr.stroke()
        cr.arc(-395, 0, 34, 0, 2 * math.pi); cr.set_source_rgba(0.35, 0.35, 0.4, 1); cr.fill()
        text(cr, g, -340, 0, 46, WHITE, 1, fam='DejaVu Sans', bold=True, anchor='l')
        if right: text(cr, '✓', 410, 0, 60, GOLD, 1, fam='DejaVu Sans', bold=True)
        cr.restore()

_pip_cache = {}
def part1_pip(cr, t, src_t, scale_k, a=1.0):
    key = round(src_t * 30)
    if key not in _pip_cache:
        _pip_cache.clear(); _pip_cache[key] = G1.frame(key / 30.0)
    sf = _pip_cache[key]
    sc = 0.5 * scale_k
    cr.save(); cr.translate(W / 2, 1060); cr.rotate(math.radians(-3 * (1 - scale_k + 0.5)))
    cr.scale(sc, sc)
    rrect(cr, -W / 2 - 18, -H / 2 - 18, W + 36, H + 36, 30); cr.set_source_rgba(1, 1, 1, a); cr.fill()
    cr.rectangle(-W / 2, -H / 2, W, H); cr.clip()
    cr.set_source_surface(sf, -W / 2, -H / 2); cr.paint_with_alpha(a)
    cr.restore()
    cr.save(); cr.translate(W / 2 - 230 * scale_k, 1060 - 500 * scale_k - 40); cr.rotate(math.radians(-6))
    rrect(cr, -120, -44, 240, 88, 18); cr.set_source_rgba(*RED, a); cr.fill()
    text(cr, 'PART 1', 0, 0, 52, WHITE, a); cr.restore()

def dialog_box(cr, t, spk, k0, k1, col=RED, y=1500):
    wsl = WORDS[PH[k0]['w0']:PH[k1]['w1'] + 1]
    s = min(1.08, spring(t, P(k0) - 0.12))
    lines = []; cur = []
    for w in wsl:
        if sum(len(x['w']) + 1 for x in cur) + len(w['w']) > 18 and cur: lines.append(cur); cur = []
        cur.append(w)
    if cur: lines.append(cur)
    bh = 90 + 92 * len(lines)
    cr.save(); cr.translate(W / 2, y); cr.scale(max(s, 0.02), max(s, 0.02))
    rrect(cr, -470, -bh / 2, 940, bh, 34); cr.set_source_rgba(0.06, 0.06, 0.07, 0.94); cr.fill_preserve()
    cr.set_source_rgba(*col, 1); cr.set_line_width(6); cr.stroke()
    tx = 60
    cr.move_to(tx - 30, -bh / 2 + 2); cr.line_to(tx + 20, -bh / 2 - 80); cr.line_to(tx + 40, -bh / 2 + 2)
    cr.set_source_rgba(0.06, 0.06, 0.07, 0.94); cr.fill_preserve(); cr.set_source_rgba(*col, 1); cr.stroke()
    font(cr, 40, 'Anton'); e = cr.text_extents(spk)
    rrect(cr, -440, -bh / 2 - 34, e.width + 50, 68, 20); cr.set_source_rgba(*col, 1); cr.fill()
    text(cr, spk, -440 + 25, -bh / 2, 40, WHITE, 1, anchor='l')
    yy = -bh / 2 + 45 + 46
    for L in lines:
        font(cr, 64, 'DejaVu Sans', True); widths = [cr.text_extents(w['w'].strip('"') + ' ').x_advance for w in L]
        x = -sum(widths) / 2
        for w, wd in zip(L, widths):
            on = t >= w['s'] - 0.04
            text(cr, w['w'].strip('"'), x, yy, 64, WHITE if on else DIM, 1, fam='DejaVu Sans', bold=True, anchor='l')
            x += wd
        yy += 92
    cr.restore()

def bar(cr, x, y, w, h, frac, col, lab, a=1.0):
    rrect(cr, x, y, w, h, h / 2); cr.set_source_rgba(0.12, 0.12, 0.14, 0.95 * a); cr.fill_preserve()
    cr.set_source_rgba(1, 1, 1, 0.4 * a); cr.set_line_width(3); cr.stroke()
    if frac > 0.01:
        rrect(cr, x + 6, y + 6, max(h - 12, (w - 12) * frac), h - 12, (h - 12) / 2); cr.set_source_rgba(*col, a); cr.fill()
    text(cr, lab, x + w / 2, y + h / 2, h * 0.55, WHITE, a, fam='DejaVu Sans Mono', bold=True, outline=5)

def day_hud(t, k):
    if k <= 5: return None
    if 6 <= k <= 11: return max(1, min(30, int(1 + 29 * ease(t, P(6) + 0.2, P(12) - P(6) - 0.9) ** 1.1)))
    if k <= 19: return 30
    if k == 20: return 40
    if k == 21: return 50
    if k in (22, 23): return 60
    if 24 <= k <= 28: return int(lerp(61, 365, clamp((t - P(24)) / (P(29) - P(24) - 0.2)) ** 1.15))
    if k <= 33: return 365
    return None

def hud(cr, t, k):
    rrect(cr, 36, 70, 190, 70, 20); cr.set_source_rgba(*RED, 1); cr.fill()
    text(cr, 'PART 2', 131, 105, 44, WHITE, 1)
    d = day_hud(t, k)
    if d is not None:
        col = GOLD if k >= 24 else (RED if k <= 23 else WHITE)
        who = 'DISCIPLINE' if k >= 24 else 'OBSESSION'
        text(cr, who, W - 40, 88, 30, col, 1, fam='DejaVu Sans Mono', bold=True, anchor='r')
        pulse = 1 + 0.2 * (1 - ease(t, P(k), 0.3)) if k in (20, 21, 22) else 1
        text(cr, f'DAY {d}', W - 40, 140, 64, col, 1, anchor='r', outline=6, scale=pulse)

def overlay(cr, t, k, obs_head):
    lt = t - P(k)
    if k == 1:
        guesses_panel(cr, t, P(1) + 0.2)
    if k == 2:
        a = ease(t, P(2), 0.3)
        cr.set_source_rgba(0, 0, 0, 0.75 * a); cr.paint()
        part1_pip(cr, t, 24.4 + lt * 0.75, 0.2 + 0.8 * min(1.05, spring(t, P(2))), a)
        if t > ws(31) - 0.1: stamp(cr, 'DAY 365', W / 2, 1650, t, ws(31) - 0.1, GOLD, 100)
    if k == 3 and lt < 0.6:
        a = 1 - ease(t, P(3), 0.6)
        cr.set_source_rgba(0, 0, 0, 0.75 * a); cr.paint()
        part1_pip(cr, t, 31.2, 1 + 1.5 * ease(t, P(3), 0.6), a)
    if k in (4, 5):
        name = 'OBSESSION'
        t0, t1 = ws(39) + 0.3, ws(41) + 0.25
        n = int(clamp((t - t0) / (t1 - t0)) * len(name)) if t > t0 else 0
        s = name[:n] + '_' * (len(name) - n)
        done = t > t1
        if done:
            r = 60 + 300 * min(1, (t - t1) * 1.5)
            cr.arc(W / 2, 1520, r, 0, 2 * math.pi); cr.set_source_rgba(*RED, clamp(1 - (t - t1) * 1.4)); cr.set_line_width(8); cr.stroke()
        text(cr, s, W / 2, 1520, 112 + (14 * (1 - ease(t, t1, 0.4)) if done else 0), RED if done else WHITE, 1,
             fam='DejaVu Sans Mono', bold=True, outline=8, glow=(14 if done else 0))
        if done and t > t1 + 0.35:
            stamp(cr, 'YOU WERE RIGHT', W / 2, 1720, t, t1 + 0.35, GOLD, 80, rot=-4)
    if 6 <= k <= 11:
        text(cr, '30 DAYS AGO', W / 2, 600, 58, WHITE, ease(t, P(6), 0.2), fam='DejaVu Sans Mono', bold=True, outline=6)
        for kk, s_, y in ((7, 'NO SLEEP', 1380), (8, 'NO FRIENDS', 1530), (9, 'NO REST DAYS', 1680)):
            if k >= kk: stamp(cr, s_, W / 2 + (kk - 8) * 60, y, t, P(kk), RED, 92, rot=-8 + (kk - 8) * 6)
        if k >= 10:
            s = min(1.12, spring(t, ws(58) - 0.05)) if t > ws(58) - 0.05 else 0
            if s > 0: text(cr, 'JUST... MORE.', W / 2, 900, 150, RED, 1, outline=10, scale=0.4 + 0.6 * s, glow=12)
    if 12 <= k <= 13:
        dialog_box(cr, t, 'OBSESSION', 12, 13)
    if k == 14:
        s = min(1.1, spring(t, ws(75) - 0.1)) if t > ws(75) - 0.1 else 0
        if s > 0: text(cr, 'THE WINNER?', W / 2, 1560, 130, GOLD, 1, outline=10, scale=0.4 + 0.6 * s)
    if 15 <= k <= 17:
        cr.set_source_rgba(0, 0, 0, 0.55 * ease(t, P(15), 0.3)); cr.paint()
        s1 = 'WHAT NOBODY TELLS YOU'
        text(cr, typed(t, s1, P(15), 0.9), 60, 620, 58, WHITE, 1, fam='DejaVu Sans Mono', bold=True, anchor='l')
        text(cr, typed(t, 'ABOUT OBSESSION:', P(15) + 0.9, 0.7), 60, 700, 58, RED, 1, fam='DejaVu Sans Mono', bold=True, anchor='l')
        if k >= 16:   # CLIMB vs SPRINT cards
            for j, (lab, col, t0) in enumerate((('CLIMB', GOLD, P(16)), ('SPRINT', RED, P(17)))):
                s = min(1.08, spring(t, t0 - 0.05))
                cx = 290 + j * 500
                cr.save(); cr.translate(cx, 1150); cr.scale(max(s, .02), max(s, .02))
                rrect(cr, -220, -230, 440, 460, 30); cr.set_source_rgba(0.07, 0.07, 0.08, 0.95); cr.fill_preserve()
                cr.set_source_rgba(*col, 1); cr.set_line_width(6); cr.stroke()
                if j == 0:   # steady staircase
                    cr.move_to(-150, 120)
                    for st in range(5): cr.line_to(-150 + st * 60, 120 - st * 50); cr.line_to(-150 + (st + 1) * 60, 120 - st * 50)
                    cr.set_source_rgba(*GOLD, 1); cr.set_line_width(8); cr.stroke()
                else:        # speed lines
                    for st in range(5):
                        cr.move_to(-160 + st * 15, -60 + st * 40); cr.line_to(150, -100 + st * 40)
                    cr.set_source_rgba(*RED, 1); cr.set_line_width(8); cr.stroke()
                text(cr, lab, 0, 180, 80, col, 1)
                cr.restore()
    if 18 <= k <= 23:
        e0 = 1.0
        if k >= 18: e0 = lerp(1.0, 0.55, clamp((t - ws(93)) / 0.8)) if t > ws(93) else 1.0
        if k >= 19: e0 = lerp(0.55, 0.25, clamp((t - P(19)) / 1.6))
        if k >= 20: e0 = 0.18
        if k >= 21: e0 = 0.09
        if k >= 22: e0 = lerp(0.09, 0.02, clamp((t - P(22)) / 1.0))
        bar(cr, 140, 1560, 800, 96, e0, RED if e0 < 0.5 else (1.0, 0.6, 0.2), f'ENERGY {int(e0 * 100)}%')
        if k >= 19 and t > ws(99) - 0.05:
            text(cr, 'HUMAN.', W / 2, 1760, 90, WHITE, ease(t, ws(99) - 0.05, 0.2), outline=8)
        if k == 21 and obs_head:
            for j in range(3):
                tj = P(21) + 0.35 * j
                if t > tj:
                    kk = (t - tj) * 0.6
                    text(cr, '?', obs_head[0] + 140 + j * 70, obs_head[1] - 120 - kk * 160, 90, WHITE, clamp(1.2 - kk), outline=6)
            text(cr, 'WHY DID I START?', W / 2, 1420, 66, GRAY, ease(t, ws(110), 0.3), fam='DejaVu Sans', bold=True, outline=6)
        if k == 23: stamp(cr, 'BURNED OUT', W / 2, 1400, t, ws(124), GRAY, 110)
    if 24 <= k <= 28:
        if k >= 26: stamp(cr, 'SAME PACE', 300, 1520, t, P(26), GOLD, 74, rot=-6)
        if k >= 27: stamp(cr, 'SAME ROPE', 760, 1640, t, P(27), GOLD, 74, rot=5)
        if k >= 28:
            n = int(clamp((t - P(28)) / 1.0) * 30)
            for j in range(30):
                x = 90 + (j % 15) * 64; y = 1760 + (j // 15) * 60
                cr.arc(x, y, 20, 0, 2 * math.pi); cr.set_source_rgba(*(GOLD if j < n else DIM), 1); cr.fill()
    if 29 <= k <= 30:
        if t < P(29) + 0.45:
            cr.set_source_rgba(1, 0.92, 0.7, 0.55 * (1 - (t - P(29)) / 0.45)); cr.paint()
        l1 = 'OBSESSION GETS YOU'; l1b = 'TO THE TOP FIRST.'
        l2 = 'DISCIPLINE IS STILL'; l2b = 'THERE A YEAR LATER.'
        text(cr, typed(t, l1, P(29), 0.7), 60, 500, 58, WHITE, 1, fam='DejaVu Sans Mono', bold=True, anchor='l', outline=5)
        text(cr, typed(t, l1b, P(29) + 0.7, 0.6), 60, 580, 58, WHITE, 1, fam='DejaVu Sans Mono', bold=True, anchor='l', outline=5)
        text(cr, typed(t, l2, P(30), 0.8), 60, 690, 58, GOLD, 1, fam='DejaVu Sans Mono', bold=True, anchor='l', glow=8, outline=5)
        text(cr, typed(t, l2b, P(30) + 0.8, 0.7), 60, 770, 58, GOLD, 1, fam='DejaVu Sans Mono', bold=True, anchor='l', glow=8, outline=5)
    if 31 <= k <= 33:
        s = min(1.06, spring(t, P(31) - 0.1))
        cr.save(); cr.translate(W / 2, 700); cr.scale(max(s, .02), max(s, .02))
        rrect(cr, -470, -240, 940, 480, 34); cr.set_source_rgba(0.05, 0.05, 0.06, 0.94); cr.fill_preserve()
        cr.set_source_rgba(1, 1, 1, 0.4); cr.set_line_width(3); cr.stroke()
        text(cr, "WHO'S CLIMBING YOUR MOUNTAIN?", 0, -175, 40, WHITE, 1, fam='DejaVu Sans Mono', bold=True)
        for j, (lab, col, wi) in enumerate((('OBSESSION', RED, 161), ('DISCIPLINE', GOLD, 163))):
            y = -60 + j * 150
            on = t > ws(wi) - 0.05
            rrect(cr, -410, y - 55, 820, 110, 26); cr.set_source_rgba(*(col if on else (0.15, 0.15, 0.17)), 1); cr.fill()
            text(cr, lab, 0, y, 70, (0.05, 0.05, 0.05) if on else col, 1)
        cr.restore()
        if k == 33:
            s = min(1.1, spring(t, P(33)))
            cr.save(); cr.translate(W / 2, 1760); cr.scale(max(s, .02), max(s, .02))
            rrect(cr, -440, -66, 880, 132, 30); cr.set_source_rgba(0.13, 0.13, 0.15, 1); cr.fill_preserve()
            cr.set_source_rgba(1, 1, 1, 0.5); cr.set_line_width(3); cr.stroke()
            cr.arc(-370, 0, 38, 0, 2 * math.pi); cr.set_source_rgba(0.4, 0.4, 0.45, 1); cr.fill()
            msg = 'DISCIPLINE. Day 1 today.'
            n = int(clamp((t - P(33) - 0.2) / 0.7) * len(msg))
            text(cr, 'Add a comment...' if n == 0 else msg[:n], -305, 0, 50 if n else 44, GOLD if n else GRAY, 1, fam='DejaVu Sans', bold=True, anchor='l')
            cr.restore()
    if k == 34:
        tap = t > ws(168) + 0.35
        if t < ws(171):
            s = min(1.1, spring(t, P(34)))
            cr.save(); cr.translate(W / 2, 1450); cr.scale(max(s, 0.02) * (0.92 if abs(t - ws(168) - 0.4) < 0.08 else 1), max(s, 0.02))
            rrect(cr, -260, -70, 520, 140, 70); cr.set_source_rgba(*((0.25, 0.25, 0.27) if tap else RED), 1); cr.fill()
            text(cr, 'FOLLOWING' if tap else 'FOLLOW', 0, 0, 70, WHITE, 1)
            cr.restore()
        if t > ws(172):
            s = min(1.1, spring(t, ws(176)))
            if t > ws(176): text(cr, 'PART 3?', W / 2, 1700, 110, GOLD, 1, outline=9, scale=0.4 + 0.6 * s)

def newcomer(cr, t, k):
    """the next climber, tiny, at the base, only in the final phrase"""
    if k < 34: return
    a = ease(t, ws(171) + 0.4, 0.5)
    if a <= 0: return
    x, y = 330, BASE
    hd = stick(cr, x, y, 200, (0.75, 0.75, 0.8), t, arms=(150, 25), a=a, glow=0.4)
    glowdot(cr, hd['l'][0], hd['l'][1], 120, (0.9, 0.95, 1), 0.5 * a)   # headlamp/torch raised
    text(cr, '???', x, y - 300, 44, WHITE, a, fam='DejaVu Sans', bold=True, outline=6)

def cover(cr, t):
    k = ease(t, 1.05, 0.4)
    if k >= 1: return False
    a = 1 - k
    cr.set_source_rgba(0, 0, 0, 0.55 * a); cr.rectangle(0, 150, W, 500); cr.fill()
    text(cr, 'WHO WAS', W / 2, 290, 180, WHITE, a, outline=10, scale=1 + 0.03 * math.sin(t * 8))
    text(cr, 'UP THERE?', W / 2, 480, 190, RED, a, outline=10, glow=18, scale=1 + 0.03 * math.sin(t * 8 + 1))
    text(cr, 'PART 2 · YOU GUESSED IT', W / 2, 610, 50, GOLD, a, fam='DejaVu Sans Mono', bold=True, outline=6)
    ax, ay = 760, 690 + 18 * math.sin(t * 9)
    cr.move_to(ax, ay); cr.line_to(ax - 90, ay + 160); cr.set_source_rgba(*RED, a); cr.set_line_width(16); cr.stroke()
    cr.move_to(ax - 130, ay + 120); cr.line_to(ax - 110, ay + 200); cr.line_to(ax - 50, ay + 150); cr.close_path(); cr.fill()
    return True

NOCAP = {2, 4, 5, 12, 13, 15, 16, 17, 29, 30, 31, 32, 33, 35}
def frame(t):
    sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); cr = cairo.Context(sf)
    k = phrase_at(t)
    cx, cy, z = cam_at(t, k)
    z *= 1 + 0.03 * (1 - ease(t, P(k), 0.35))
    shake = 0
    for th in (ws(41) + 0.25, P(7), P(8), P(9), ws(58), ws(124), P(29)):
        if th <= t < th + 0.25: shake = 12 * (1 - (t - th) / 0.25)
    if k in (20, 21, 22): shake = max(shake, 3)
    warm = ease(t, P(29) - 0.2, 1.5) * 0.7 * (1 - ease(t, ws(171), 0.8))
    cr.save()
    cr.translate(540 + random.uniform(-shake, shake), 1150 + random.uniform(-shake, shake)); cr.scale(z, z); cr.translate(-cx, -cy)
    world(cr, t, warm)
    hd = discipline(cr, t, k)
    oh, oh_h = obsession(cr, t, k, t - P(k))
    lab = 'OBSESSION' if t > ws(41) + 0.25 else '???'
    if not (15 <= k <= 17):
        ly = 60 if t > ws(118) + 0.6 else oh[1] - 95
        text(cr, lab, oh[0], ly, 38, (RED if t < ws(118) + 0.6 else GRAY) if lab != '???' else WHITE, 1, fam='DejaVu Sans', bold=True, outline=6)
    newcomer(cr, t, k)
    # map obsession head to screen coords for overlays
    sx = 540 + (oh[0] - cx) * z; sy = 1150 + (oh[1] - cy) * z
    cr.restore()
    if 6 <= k <= 11:   # red flashback tint
        cr.set_source_rgba(0.4, 0.0, 0.0, 0.18); cr.paint()
    overlay(cr, t, k, (sx, sy))
    if not cover(cr, t):
        if k not in NOCAP:
            captions(cr, t)
        hud(cr, t, k)
    if k == 35:   # loop: back to the frame-0 look
        a = ease(t, P(35), 0.8)
        cr.set_source_rgba(0, 0, 0, 0.55 * a); cr.paint()
        text(cr, 'WHO WAS', W / 2, 290, 180, WHITE, a, outline=10)
        text(cr, 'UP THERE?', W / 2, 480, 190, RED, a, outline=10, glow=18)
    return sf

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'stills':
        os.makedirs(f'{HERE}/stills', exist_ok=True)
        for s in sys.argv[2].split(','):
            frame(float(s)).write_to_png(f'{HERE}/stills/s_{s}.png')
        sys.exit()
    os.makedirs(f'{HERE}/out', exist_ok=True)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', f'{HERE}/out/video.mp4'],
                         stdin=subprocess.PIPE)
    for f in range(NF):
        p.stdin.write(bytes(frame(f / FPS).get_data()))
    p.stdin.close(); p.wait()
