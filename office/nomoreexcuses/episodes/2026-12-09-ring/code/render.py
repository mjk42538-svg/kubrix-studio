# NOMOREEXCUSES 9 Dec 2026 — "5 Fighters Want Your Morning" REFLECTION Short (Titan voiceover + stickman-night world).
# Improvement focus #7: TOURNAMENT format — fighter cards with records, a GUESS-THE-WINNER bracket, K.O. stamps, winner reveal.
import sys, os, json, math, random, subprocess, cairo
import importlib.util
_sp = importlib.util.spec_from_file_location('firekit', os.path.expanduser('~/nme/fire/render.py')); F = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(F)
text, glowdot, stick, ease, spring, clamp, lerp = F.text, F.glowdot, F.stick, F.ease, F.spring, F.clamp, F.lerp
WHITE, GRAY, DIM, GOLD, RED = F.WHITE, F.GRAY, F.DIM, F.GOLD, F.RED
BLUE = (0.35, 0.65, 1.0)
W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(f'{HERE}/work/timing.json'))
WORDS = D['words']; PH = D['phrases']; DUR = D['duration'] + 0.35
NF = int(DUR * FPS)
GROUND = 1480
Z = 1.3
def ws(i): return WORDS[i]['s']
def P(i): return PH[i]['start']
def phrase_at(t):
    k = 0
    for i, p in enumerate(PH):
        if t >= p['start'] - 0.05: k = i
    return k
KEY = {'lose', 'sixty', 'seconds', 'five', 'fighters', 'ring.', 'you.', 'guess', 'snooze.', 'undefeated.', 'thirty,', 'late.', 'phone.',
       'forty', 'own.', 'excuses.', 'punch.', 'down.', 'comfort.', 'most.', 'small.', 'laughs', 'one', 'move:', 'feet', 'floor', 'up!',
       'whole', 'first.', 'always', 'below.', 'follow,', 'corner'}
DIALOG = {8: ('SNOOZE', 8, 8), 17: ('EXCUSES', 17, 19)}   # phrase -> (speaker, first phrase, last phrase)
FIGHTERS = ['SNOOZE', 'PHONE', 'EXCUSES', 'COMFORT', '???']
RECORD = {'SNOOZE': 'RECORD 365-0', 'PHONE': 'AVG FIGHT: 40 MIN', 'EXCUSES': 'NEVER THROWS A PUNCH', 'COMFORT': 'MOST WINS EVER'}
INTRO = {6: 'SNOOZE', 11: 'PHONE', 15: 'EXCUSES', 22: 'COMFORT'}
T_UP = ws(149)          # "Up!"

def rrect(cr, x, y, w, h, r):
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cr.close_path()

# ---------------- world: night arena with one ring ----------------
def bg(cr, t, warm=0.0, spot=None, dark=0.0):
    cr.set_source_rgb(0.03, 0.03, 0.035); cr.paint()
    if warm > 0:
        g = cairo.LinearGradient(0, 300, 0, GROUND + 200)
        g.add_color_stop_rgba(0, 0.5, 0.33, 0.08, 0); g.add_color_stop_rgba(1, 0.6, 0.4, 0.1, 0.55 * warm)
        cr.set_source(g); cr.paint()
    # moon through the arena roof window
    glowdot(cr, 880, 560, 140, (1, 0.96, 0.85), 0.2)
    cr.arc(880, 560, 30, 0, 2 * math.pi); cr.set_source_rgba(1, 0.98, 0.88, 1); cr.fill()
    # crowd silhouettes (rows of gray heads) behind the ring
    rnd = random.Random(3)
    for row in range(3):
        y = GROUND - 330 + row * 40
        for i in range(24):
            x = i * 48 + (row % 2) * 24 + rnd.uniform(-6, 6)
            bob = math.sin(t * 3 + i + row) * 3
            c = 0.07 + row * 0.02
            cr.arc(x, y + bob, 15, 0, 2 * math.pi); cr.set_source_rgba(c, c, c + 0.01, 1); cr.fill()
            cr.rectangle(x - 18, y + 12 + bob, 36, 60); cr.fill()
    # ring floor
    cr.move_to(30, GROUND); cr.line_to(1050, GROUND); cr.line_to(1080, GROUND + 160); cr.line_to(0, GROUND + 160); cr.close_path()
    cr.set_source_rgba(0.16, 0.155, 0.15, 1); cr.fill()
    cr.rectangle(0, GROUND + 160, W, H - GROUND - 160); cr.set_source_rgba(0.04, 0.04, 0.04, 1); cr.fill()
    cr.move_to(0, GROUND + 160); cr.line_to(W, GROUND + 160); cr.set_source_rgba(0.5, 0.48, 0.44, 0.7); cr.set_line_width(3); cr.stroke()
    # posts + ropes
    for px, col in ((50, RED), (1030, (0.3, 0.45, 0.9))):
        cr.rectangle(px - 12, GROUND - 330, 24, 330); cr.set_source_rgba(*col, 0.9); cr.fill()
    for j in range(3):
        y = GROUND - 90 - j * 95
        cr.move_to(50, y); cr.curve_to(400, y + 14, 680, y + 14, 1030, y)
        cr.set_source_rgba(0.9, 0.9, 0.9, 0.55); cr.set_line_width(5); cr.stroke()
    # spotlight cone
    if spot is not None:
        sx, sa = spot
        g = cairo.LinearGradient(0, 0, 0, GROUND)
        g.add_color_stop_rgba(0, 1, 0.97, 0.85, 0.0); g.add_color_stop_rgba(1, 1, 0.97, 0.85, 0.22 * sa)
        cr.move_to(sx - 40, 0); cr.line_to(sx + 40, 0); cr.line_to(sx + 210, GROUND + 40); cr.line_to(sx - 210, GROUND + 40); cr.close_path()
        cr.set_source(g); cr.fill()
        cr.save(); cr.translate(sx, GROUND + 30); cr.scale(1, 0.18); cr.arc(0, 0, 210, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(1, 0.97, 0.85, 0.18 * sa); cr.fill()
    if dark > 0:
        cr.set_source_rgba(0, 0, 0, dark); cr.paint()

def gloves(cr, hands, col=RED, a=1.0, r=17):
    for k in ('l', 'r'):
        cr.arc(*hands[k], r, 0, 2 * math.pi); cr.set_source_rgba(*col, a); cr.fill()

def fighter(cr, kind, x, base, h, t, col=GRAY, a=1.0, ko=False, glow=0.0, talk=False):
    if a <= 0.01: return
    if ko:
        hd = stick(cr, x, base - 8, h, DIM, t, lying=True, arms=(10, 10), legs=(3, -3), a=a)
        text(cr, 'K.O.', x, base - 90, 46, RED, a, outline=6)
        return
    if kind == 'COMFORT':
        # fluffy blanket blob with sleepy eyes
        cr.save(); cr.translate(x, base)
        sq = 1 + 0.03 * math.sin(t * 3)
        cr.scale(1, sq)
        for (bx, by, br) in ((-h * 0.28, -h * 0.25, h * 0.26), (h * 0.28, -h * 0.25, h * 0.26), (0, -h * 0.45, h * 0.32), (0, -h * 0.2, h * 0.3)):
            cr.arc(bx, by, br, 0, 2 * math.pi); cr.set_source_rgba(0.62, 0.55, 0.75, a); cr.fill()
        for ex in (-h * 0.12, h * 0.12):
            cr.move_to(ex - 16, -h * 0.5); cr.curve_to(ex - 8, -h * 0.46, ex + 8, -h * 0.46, ex + 16, -h * 0.5)
        cr.set_source_rgba(0.1, 0.1, 0.12, a); cr.set_line_width(5); cr.stroke()
        cr.arc(-h * 0.42, -h * 0.28, 18, 0, 2 * math.pi); cr.arc(h * 0.42, -h * 0.28, 18, 0, 2 * math.pi); cr.set_source_rgba(*RED, a); cr.fill()
        cr.restore()
        return
    bounce = abs(math.sin(t * 6)) * 8
    arms = (120 + 20 * math.sin(t * 6), 120 + 20 * math.cos(t * 6)) if kind != 'EXCUSES' else (30, 100 + 25 * math.sin(t * 7))
    hd = stick(cr, x, base - bounce, h, col, t, arms=arms, elbows={'l': 90, 'r': 90} if kind != 'EXCUSES' else None, a=a, glow=glow)
    gloves(cr, hd, RED if kind != '???' else WHITE, a, r=h * 0.06)
    hx, hy = hd['head']
    if kind == 'SNOOZE':
        cr.move_to(hx - h * 0.1, hy - h * 0.07); cr.line_to(hx + h * 0.16, hy - h * 0.26); cr.line_to(hx + h * 0.11, hy - h * 0.04); cr.close_path()
        cr.set_source_rgba(0.4, 0.45, 0.8, a); cr.fill()
        cr.arc(hx + h * 0.17, hy - h * 0.27, h * 0.03, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, a); cr.fill()
        for i in range(3):
            k = (t * 0.8 + i / 3) % 1
            text(cr, 'z', hx + h * 0.2 + k * 60, hy - h * 0.2 - k * 120, 30 + 20 * k, WHITE, a * (1 - k), fam='DejaVu Sans', bold=True)
    elif kind == 'PHONE':
        glowdot(cr, hx, hy, h * 0.35, BLUE, 0.35 * a)
        rrect(cr, hx - h * 0.09, hy - h * 0.15, h * 0.18, h * 0.3, 8); cr.set_source_rgba(0.08, 0.08, 0.1, a); cr.fill_preserve()
        cr.set_source_rgba(*BLUE, a); cr.set_line_width(4); cr.stroke()
        rrect(cr, hx - h * 0.07, hy - h * 0.12, h * 0.14, h * 0.22, 4); cr.set_source_rgba(*BLUE, 0.8 * a); cr.fill()
    elif kind == 'EXCUSES':
        if talk or True:
            for i in range(3):
                k = (t * 1.6 + i / 3) % 1
                cr.arc(hx + h * 0.16 + i * 22, hy - 10 - 6 * math.sin(t * 8 + i), 7, 0, 2 * math.pi)
                cr.set_source_rgba(1, 1, 1, a * (0.4 + 0.6 * (k > 0.5))); cr.fill()

def bed(cr, x, base, a=1.0, tilt=0.0):
    cr.save(); cr.translate(x, base); cr.rotate(tilt)
    cr.rectangle(-170, -70, 340, 50); cr.set_source_rgba(0.3, 0.24, 0.2, a); cr.fill()
    cr.rectangle(-180, -170, 22, 170); cr.rectangle(158, -110, 22, 110); cr.fill()
    cr.rectangle(-160, -92, 320, 24); cr.set_source_rgba(0.85, 0.85, 0.82, a); cr.fill()
    cr.restore()

def you_in_bed(cr, x, base, t, state='lie', a=1.0, cover=1.0, blue=0.0):
    """state: lie / sit. head is on the left (pillow)."""
    if state == 'lie':
        stick(cr, x + 120, base - 105, 230, WHITE, t, lying=True, arms=(10, 10), legs=(3, -3), a=a)
    else:
        stick(cr, x - 60, base - 85, 250, WHITE, t, sit=True, arms=(30, -60), headtilt=-8, a=a)
    if cover > 0:
        rrect(cr, x - 70, base - 125, 250 * cover, 58, 22); cr.set_source_rgba(0.62, 0.55, 0.75, a); cr.fill()
    if blue > 0:
        hx = x - 105 if state == 'lie' else x - 60
        glowdot(cr, hx, base - (130 if state == 'lie' else 300), 170, BLUE, 0.5 * blue * a)

def clockface(cr, x, y, r, hh, mm, a=1.0, ring=False, t=0, col=WHITE):
    sh = (math.sin(t * 60) * 6) if ring else 0
    cr.save(); cr.translate(x + sh, y)
    for bx in (-r * 0.7, r * 0.7):
        cr.arc(bx, -r * 0.95, r * 0.28, 0, 2 * math.pi); cr.set_source_rgba(*RED, a); cr.fill()
    cr.arc(0, 0, r, 0, 2 * math.pi); cr.set_source_rgba(0.95, 0.94, 0.9, a); cr.fill_preserve()
    cr.set_source_rgba(*RED, a); cr.set_line_width(r * 0.1); cr.stroke()
    text(cr, f'{hh}:{mm:02d}', 0, 0, r * 0.62, (0.08, 0.08, 0.08), a, fam='DejaVu Sans Mono', bold=True)
    cr.restore()
    if ring:
        for d in (-1, 1):
            for j in range(3):
                ang = math.radians(-60 + j * 30) if d > 0 else math.radians(-120 - j * 30)
                cr.move_to(x + math.cos(ang) * r * 1.25, y + math.sin(ang) * r * 1.25)
                cr.line_to(x + math.cos(ang) * r * 1.55, y + math.sin(ang) * r * 1.55)
        cr.set_source_rgba(1, 1, 1, a); cr.set_line_width(7); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()

def stamp(cr, s, x, y, t, t0, col=RED, size=110, rot=-12):
    if t < t0: return
    sc = 1 + 1.4 * (1 - ease(t, t0, 0.18))
    cr.save(); cr.translate(x, y); cr.rotate(math.radians(rot)); cr.scale(sc, sc)
    F.font(cr, size, 'Anton'); e = cr.text_extents(s)
    rrect(cr, -e.width / 2 - 30, -size * 0.62, e.width + 60, size * 1.24, 16)
    cr.set_source_rgba(*col, clamp((t - t0) / 0.1)); cr.set_line_width(10); cr.stroke()
    text(cr, s, 0, 0, size, col, clamp((t - t0) / 0.1))
    cr.restore()

def label(cr, s, x, y, col=WHITE, a=1.0, size=30):
    text(cr, s, x, y, size, col, a, fam='DejaVu Sans', bold=True, outline=5)

def fighter_card(cr, t, name, t0, num):
    """tournament fighter card: FIGHTER n pill + big name + record line"""
    s = min(1.08, spring(t, t0 - 0.1))
    cr.save(); cr.translate(W / 2, 640); cr.scale(max(s, 0.02), max(s, 0.02))
    rrect(cr, -430, -150, 860, 300, 30); cr.set_source_rgba(0.06, 0.06, 0.07, 0.92); cr.fill_preserve()
    cr.set_source_rgba(*RED, 1); cr.set_line_width(6); cr.stroke()
    rrect(cr, -150, -182, 300, 64, 20); cr.set_source_rgba(*RED, 1); cr.fill()
    text(cr, f'FIGHTER {num}', 0, -150, 40, WHITE, 1)
    text(cr, name, 0, -10, 140, WHITE, 1, outline=8)
    if name in RECORD:
        text(cr, RECORD[name], 0, 100, 40, GOLD, ease(t, t0 + 0.5, 0.3), fam='DejaVu Sans Mono', bold=True)
    cr.restore()

def bracket(cr, t, t0, a=1.0, winner=False, ko_n=0, y0=520):
    """GUESS THE WINNER board: 5 rows."""
    s = min(1.06, spring(t, t0))
    cr.save(); cr.translate(W / 2, y0); cr.scale(max(s, 0.02), max(s, 0.02))
    rrect(cr, -420, -60, 840, 560, 28); cr.set_source_rgba(0.05, 0.05, 0.06, 0.93 * a); cr.fill_preserve()
    cr.set_source_rgba(1, 1, 1, 0.4 * a); cr.set_line_width(3); cr.stroke()
    text(cr, 'WHO WINS YOUR MORNING?', 0, -10, 46, WHITE, a, fam='DejaVu Sans Mono', bold=True)
    for i, n in enumerate(FIGHTERS):
        y = 70 + i * 92
        isw = winner and i == 4
        nm = 'YOU' if isw else n
        col = GOLD if isw else (DIM if i < ko_n else WHITE)
        rrect(cr, -380, y - 38, 760, 76, 16); cr.set_source_rgba(*(col if isw else (0.14, 0.14, 0.16)), a); cr.fill()
        text(cr, f'{i + 1}', -340, y, 44, (0.05, 0.05, 0.05) if isw else GRAY, a)
        text(cr, nm, -290, y, 52, (0.05, 0.05, 0.05) if isw else col, a, anchor='l')
        if i < ko_n and not isw:
            text(cr, 'K.O.', 320, y, 44, RED, a)
            cr.move_to(-290, y); cr.line_to(140, y); cr.set_source_rgba(*RED, a); cr.set_line_width(6); cr.stroke()
        elif isw:
            text(cr, 'WINNER', 300, y, 44, (0.05, 0.05, 0.05), a)
        elif not winner:
            text(cr, '?', 320, y, 50, GOLD, a * (0.5 + 0.5 * abs(math.sin(t * 4 + i))))
    cr.restore()

def dialog_box(cr, t, spk, k0, k1):
    col = {'SNOOZE': (0.6, 0.65, 1.0), 'EXCUSES': WHITE}[spk]
    ws_ = WORDS[PH[k0]['w0']:PH[k1]['w1'] + 1]
    s = min(1.08, spring(t, P(k0) - 0.12)); y = 700
    lines = []; cur = []
    for w in ws_:
        if sum(len(x['w']) + 1 for x in cur) + len(w['w']) > 18 and cur: lines.append(cur); cur = []
        cur.append(w)
    if cur: lines.append(cur)
    bh = 90 + 92 * len(lines)
    cr.save(); cr.translate(W / 2, y); cr.scale(max(s, 0.02), max(s, 0.02))
    rrect(cr, -470, -bh / 2, 940, bh, 34); cr.set_source_rgba(0.06, 0.06, 0.07, 0.94); cr.fill_preserve()
    cr.set_source_rgba(*col, 1); cr.set_line_width(6); cr.stroke()
    tx = 240
    cr.move_to(tx - 30, bh / 2 - 2); cr.line_to(tx + 20, bh / 2 + 70); cr.line_to(tx + 30, bh / 2 - 2)
    cr.set_source_rgba(0.06, 0.06, 0.07, 0.94); cr.fill_preserve(); cr.set_source_rgba(*col, 1); cr.stroke()
    F.font(cr, 40, 'Anton'); e = cr.text_extents(spk)
    rrect(cr, -440, -bh / 2 - 34, e.width + 50, 68, 20); cr.set_source_rgba(*col, 1); cr.fill()
    text(cr, spk, -440 + 25, -bh / 2, 40, (0.05, 0.05, 0.05), 1, anchor='l')
    yy = -bh / 2 + 45 + 46
    for L in lines:
        F.font(cr, 64, 'DejaVu Sans', True); widths = [cr.text_extents(w['w'] + ' ').x_advance for w in L]
        x = -sum(widths) / 2
        for w, wd in zip(L, widths):
            on = t >= w['s'] - 0.04
            text(cr, w['w'], x, yy, 64, col if on else DIM, 1, fam='DejaVu Sans', bold=True, anchor='l')
            x += wd
        yy += 92
    cr.restore()

def captions(cr, t, y=330):
    k = phrase_at(t); p = PH[k]
    ws_ = WORDS[p['w0']:p['w1'] + 1]
    lines = []; cur = []
    for w in ws_:
        if sum(len(x['w']) + 1 for x in cur) + len(w['w']) > 16 and cur: lines.append(cur); cur = []
        cur.append(w)
    if cur: lines.append(cur)
    li = 0
    for i, L in enumerate(lines):
        if t >= L[0]['s'] - 0.05: li = i
    show = lines[max(0, li - 1): li + 1] if li > 0 else lines[:1]
    for L in show:
        F.font(cr, 92, 'Anton'); widths = [cr.text_extents(w['w'].upper() + ' ').x_advance for w in L]
        x = W / 2 - sum(widths) / 2
        for w, wd in zip(L, widths):
            if t >= w['s'] - 0.04:
                key = w['w'].lower() in KEY or w['w'].lower().strip(',.!?:') in KEY
                sc = 1 + 0.25 * (1 - ease(t, w['s'] - 0.04, 0.15))
                text(cr, w['w'].upper(), x, y, 92, GOLD if key else WHITE, 1, anchor='l', outline=9, scale=sc)
            x += wd
        y += 112

BX = 380   # bed x
FX = 790   # fighter x
def scene(cr, t):
    k = phrase_at(t); lt = t - P(k)
    warm = 0.0; spot = None; dark = 0.0
    if 6 <= k <= 31: spot = (FX, 1.0)
    if k in (3, 4): spot = (BX, 1.0)
    if 32 <= k <= 37: dark = 0.25 * (1 - clamp((t - T_UP) / 0.3))
    if t >= T_UP: warm = min(1, (t - T_UP) / 1.5) * (0.6 if k < 46 else 0.3); spot = (BX + 60, 1.0)
    bg(cr, t, warm, spot, dark)

    # bed + YOU (always present until Up!)
    if t < T_UP:
        state = 'sit' if 17 <= k <= 20 and not (k == 20 and lt > 0.6) else 'lie'
        cover = 1.0
        if 24 <= k <= 31: cover = 1.0
        blue = 1.0 if 13 <= k <= 14 else 0.0
        bed(cr, BX, GROUND)
        you_in_bed(cr, BX, GROUND, t, state, cover=cover, blue=blue)
        if k >= 24:   # comfort's heavy blanket piled on top
            g = ease(t, P(24), 0.6)
            rrect(cr, BX - 200, GROUND - 165 - 40 * g, 400, 90 + 40 * g, 40); cr.set_source_rgba(0.62, 0.55, 0.75, g); cr.fill()
        if k <= 1 or k == 46:
            clockface(cr, BX + 20, GROUND - 330, 70, 6, 0, ring=True, t=t)
        label(cr, 'YOU', BX, GROUND - 230 if state == 'lie' else GROUND - 400, WHITE, 1, 34)
    else:
        bed(cr, BX - 60, GROUND + 40, 1.0, tilt=math.radians(-25 * ease(t, T_UP, 0.25)))
        s = ease(t, T_UP, 0.3)
        hgt = 300 if k < 41 else lerp(300, 360, ease(t, P(41), 0.6))
        stick(cr, BX + 60, GROUND - 40 * (1 - s), hgt, GOLD, t, arms=(150, 150) if k < 39 else (25, 25), a=1, glow=1.2)
        if k < 41:
            label(cr, '???', BX + 60, GROUND - hgt - 70, GOLD, 1, 38)

    # fighters lined up in the ring (k 2..5), or the current fighter under the spotlight
    if 2 <= k <= 5:
        n = 5 if k >= 2 else 0
        for i, nm in enumerate(FIGHTERS):
            x = 540 + i * 90
            a = ease(t, P(2) + 0.25 * i, 0.3)
            fighter(cr, nm, x, GROUND, (230 if nm != 'COMFORT' else 150) if nm != '???' else 120, t, GRAY if nm != '???' else WHITE, a)
            label(cr, nm, x, GROUND - (330 if nm != '???' else 190) - (i % 2) * 36, WHITE, a, 22)
    elif 6 <= k <= 26:
        cur = INTRO[max(i for i in INTRO if i <= k)]
        fighter(cr, cur, FX, GROUND, 330 if cur != 'COMFORT' else 330, t, GRAY, 1, talk=(17 <= k <= 21))
        label(cr, cur, FX, GROUND - 420, WHITE, 1, 36)
    elif 27 <= k <= 31:
        # the 4 rivals laugh at tiny fighter five
        for i, nm in enumerate(FIGHTERS[:4]):
            x = 590 + i * 92
            fighter(cr, nm, x, GROUND, 200 if nm != 'COMFORT' else 140, t, GRAY, 1)
            if k >= 29 and int(t * 4 + i) % 2 == 0:
                text(cr, 'HA HA', x, GROUND - 300 - (i % 2) * 40, 34, GRAY, 1, fam='DejaVu Sans', bold=True, outline=5)
        x5 = 500
        stick(cr, x5, GROUND, 120, WHITE, t, arms=(25, 25), glow=0.5)
        label(cr, '???', x5, GROUND - 175, WHITE, 1, 30)
        if k >= 30:
            # FEET -> FLOOR arrow
            a = ease(t, ws(135), 0.2)
            cr.move_to(x5, GROUND - 260); cr.line_to(x5, GROUND - 160); cr.set_source_rgba(*GOLD, a); cr.set_line_width(12); cr.stroke()
            cr.move_to(x5 - 30, GROUND - 190); cr.line_to(x5, GROUND - 145); cr.line_to(x5 + 30, GROUND - 190); cr.close_path(); cr.fill()
            text(cr, 'FEET → FLOOR', W / 2, 1000, 90, GOLD, a, outline=8)
    elif 32 <= k <= 37:
        if t < T_UP:
            for i, nm in enumerate(FIGHTERS[:4]):
                fighter(cr, nm, 590 + i * 92, GROUND, 200 if nm != 'COMFORT' else 140, t, GRAY, 1)
            stick(cr, 500, GROUND, 120, WHITE, t, arms=(150, 150), glow=0.8)
    if t >= T_UP and k < 41:
        # rivals knocked out one by one
        for i, nm in enumerate(FIGHTERS[:4]):
            tk = T_UP + 0.12 * i
            x = 600 + i * 95
            if t < tk: fighter(cr, nm, x, GROUND, 200 if nm != 'COMFORT' else 140, t, GRAY, 1)
            else:
                fly = ease(t, tk, 0.35)
                fighter(cr, nm, x + 40 * fly, GROUND, 200, t, GRAY, 1, ko=True)
def wx(x): return W / 2 + (x - W / 2) * Z
def wy(y): return GROUND + (y - GROUND) * Z

def overlay(cr, t):
    k = phrase_at(t); lt = t - P(k)
    # countdown numbers
    if 32 <= k <= 37:
        if k < 37:
            n = 5 - (k - 32)
            s = min(1.1, spring(t, P(k) - 0.03))
            text(cr, str(n), W / 2, 800, 380, WHITE if n > 1 else GOLD, 1, outline=12, scale=0.4 + 0.6 * s)
        else:
            s = min(1.15, spring(t, P(37) - 0.03))
            text(cr, 'UP!', W / 2, 800, 330, GOLD, 1, outline=12, scale=0.4 + 0.6 * s, glow=20)

    # phrase-specific overlays
    if k in (3, 4):
        if t > ws(31) - 0.05:
            s = min(1.1, spring(t, ws(31) - 0.05))
            text(cr, 'THE PRIZE', wx(BX), wy(GROUND - 420), 70, GOLD, 1, outline=8, scale=0.5 + 0.5 * s)
            cr.move_to(wx(BX), wy(GROUND - 370)); cr.line_to(wx(BX), wy(GROUND - 290)); cr.set_source_rgba(*GOLD, 1); cr.set_line_width(10); cr.stroke()
    if k in (6, 7, 11, 12, 15, 16, 22, 23):
        num = {6: 1, 7: 1, 11: 2, 12: 2, 15: 3, 16: 3, 22: 4, 23: 4}[k]
        nm = FIGHTERS[num - 1]
        t0 = P({1: 6, 2: 11, 3: 15, 4: 22}[num])
        fighter_card(cr, t, nm, t0, num)
    if k in (9, 10):
        # snooze presses: 6:00 -> 6:09 -> 6:18 -> 6:30
        fl = clamp((t - ws(48)) / max(0.2, ws(51) - ws(48)))
        mm = 0 if t < ws(48) else (9 if fl < 0.33 else 18 if fl < 0.66 else 30)
        clockface(cr, W / 2, 760, 150, 6, mm, ring=False, t=t)
        if t > ws(48): text(cr, '+9 MIN', W / 2 + 230, 600, 54, (0.6, 0.65, 1.0), 1, outline=6)
        stamp(cr, 'LATE', W / 2, 980, t, ws(57) + 0.05, RED, 120)
    if k in (13, 14):
        mins = int(clamp((t - ws(67)) / 2.0) * 40) if t > ws(67) else 0
        text(cr, f'SCREEN TIME: {mins} MIN', W / 2, 620, 58, BLUE, 1, fam='DejaVu Sans Mono', bold=True, outline=6)
        if k == 14:
            # other people's lives floating out of the phone
            items = [('GYM', 230, 800), ('BEACH', 540, 760), ('NEW CAR', 840, 820), ('PROMOTION', 380, 960), ('TRIP', 720, 980)]
            for j, (s_, x, y) in enumerate(items):
                tj = P(14) + 0.35 * j
                if t > tj:
                    s = min(1.1, spring(t, tj))
                    cr.save(); cr.translate(x, y); cr.scale(max(s, .02), max(s, .02))
                    rrect(cr, -120, -48, 240, 96, 20); cr.set_source_rgba(0.1, 0.12, 0.18, 0.95); cr.fill_preserve()
                    cr.set_source_rgba(*BLUE, 1); cr.set_line_width(4); cr.stroke()
                    text(cr, s_, 0, 0, 40, WHITE, 1, fam='DejaVu Sans', bold=True); cr.restore()
            if t > ws(75) - 0.05:
                s = min(1.1, spring(t, ws(75) - 0.05))
                cr.save(); cr.translate(wx(BX), wy(GROUND - 330)); cr.scale(max(s, .02), max(s, .02))
                rrect(cr, -130, -50, 260, 100, 20); cr.set_source_rgba(0.1, 0.1, 0.1, 0.95); cr.fill_preserve()
                cr.set_source_rgba(*RED, 1); cr.set_line_width(5); cr.stroke()
                text(cr, 'YOUR LIFE', 0, 0, 40, GRAY, 1, fam='DejaVu Sans', bold=True)
                cr.move_to(-110, 0); cr.line_to(110, 0); cr.set_source_rgba(*RED, 1); cr.set_line_width(8); cr.stroke(); cr.restore()
    if k in (20, 21):
        text(cr, 'NO PUNCHES.', W / 2, 700, 110, WHITE, ease(t, P(20), 0.2), outline=8)
        text(cr, 'JUST TALK.', W / 2, 830, 110, GOLD, ease(t, ws(93), 0.2), outline=8)
    if k in (24, 25, 26):
        if k == 26:
            s = min(1.1, spring(t, ws(118) - 0.2))
            cr.save(); cr.translate(W / 2, 720); cr.scale(max(s, .02), max(s, .02))
            rrect(cr, -330, -80, 660, 160, 70); cr.set_source_rgba(*GOLD, 1); cr.fill()
            cr.arc(0, 0, 60, 0, 2 * math.pi); cr.set_source_rgba(0.85, 0.6, 0.15, 1); cr.fill()
            text(cr, 'MOST WINS', 0, 0, 70, (0.08, 0.08, 0.08), 1)
            cr.restore()
    if k in (27, 28, 29):
        if k >= 28:
            text(cr, 'NO NAME TAG', W / 2, 700, 96, GRAY, 1, outline=8)
    if 38 <= k <= 40:
        l1 = "THE MORNING DOESN'T GO"; l1b = 'TO THE STRONGEST.'; l2 = 'IT GOES TO WHOEVER'; l2b = 'MOVES FIRST.'
        tt1 = P(39); tt2 = P(40)
        def typed(s, t0, d): return s[:int(clamp((t - t0) / d) * len(s))]
        text(cr, typed(l1, tt1, 0.8), 60, 580, 56, WHITE, 1, fam='DejaVu Sans Mono', bold=True, anchor='l')
        text(cr, typed(l1b, tt1 + 0.8, 0.6), 60, 660, 56, WHITE, 1, fam='DejaVu Sans Mono', bold=True, anchor='l')
        text(cr, typed(l2, tt2, 0.7), 60, 790, 56, GOLD, 1, fam='DejaVu Sans Mono', bold=True, anchor='l', glow=8)
        text(cr, typed(l2b, tt2 + 0.7, 0.5), 60, 870, 56, GOLD, 1, fam='DejaVu Sans Mono', bold=True, anchor='l', glow=8)
    if k in (41, 42):
        # name tag reveal: ??? -> YOU
        s = min(1.08, spring(t, P(41)))
        cr.save(); cr.translate(W / 2, 760); cr.scale(max(s, .02), max(s, .02))
        rrect(cr, -330, -120, 660, 240, 30); cr.set_source_rgba(0.06, 0.06, 0.07, 0.94); cr.fill_preserve()
        cr.set_source_rgba(*GOLD, 1); cr.set_line_width(6); cr.stroke()
        rrect(cr, -150, -152, 300, 64, 20); cr.set_source_rgba(*GOLD, 1); cr.fill()
        text(cr, 'FIGHTER 5', 0, -120, 40, (0.05, 0.05, 0.05), 1)
        rv = clamp((t - ws(173) + 0.05) / 0.4)
        nm = '???' if t < ws(173) - 0.05 else 'YOU'[:max(1, int(rv * 3 + 0.999))]
        text(cr, nm, 0, 10, 170, GOLD if nm != '???' else WHITE, 1, outline=8, glow=(16 if nm != '???' else 0))
        cr.restore()
        if t > ws(173):
            glowdot(cr, W / 2, 770, 420, GOLD, 0.25 * ease(t, ws(173), 0.4))
    if k in (43, 44):
        bracket(cr, t, P(43) - 0.1, winner=True, ko_n=4, y0=520)
        if k == 44:
            s = min(1.1, spring(t, P(44)))
            cr.save(); cr.translate(W / 2, 1150); cr.scale(max(s, .02), max(s, .02))
            rrect(cr, -440, -70, 880, 140, 30); cr.set_source_rgba(0.13, 0.13, 0.15, 1); cr.fill_preserve()
            cr.set_source_rgba(1, 1, 1, 0.5); cr.set_line_width(3); cr.stroke()
            cr.arc(-370, 0, 40, 0, 2 * math.pi); cr.set_source_rgba(0.4, 0.4, 0.45, 1); cr.fill()
            msg = 'SNOOZE won today...'
            n = int(clamp((t - P(44) - 0.3) / 0.8) * len(msg))
            text(cr, 'Add a comment...' if n == 0 else msg[:n], -300, 0, 54 if n else 44, GOLD if n else GRAY, 1, fam='DejaVu Sans', bold=True, anchor='l')
            cr.restore()
    if k == 45:
        s = min(1.1, spring(t, P(45)))
        tap = t > ws(183) + 0.35
        cr.save(); cr.translate(W / 2, 700); cr.scale(max(s, 0.02) * (0.92 if abs(t - ws(183) - 0.4) < 0.08 else 1), max(s, 0.02))
        rrect(cr, -260, -70, 520, 140, 70); cr.set_source_rgba(*((0.25, 0.25, 0.27) if tap else RED), 1); cr.fill()
        text(cr, 'FOLLOWING' if tap else 'FOLLOW', 0, 0, 70, WHITE, 1)
        cr.restore()
        if t > ws(186):
            text(cr, 'IN YOUR CORNER', W / 2, 870, 80, GOLD, ease(t, ws(186), 0.2), outline=8)
        if t > ws(190):
            clockface(cr, W / 2, 1060, 90, 6, 0, ring=True, t=t)
    if k == 46:
        clockface(cr, W / 2, 800, 160, 6, 0, ring=True, t=t, a=ease(t, P(46), 0.25))
    if k == 5:
        bracket(cr, t, P(5) - 0.1, y0=470)
        text(cr, 'GUESS THE WINNER', W / 2, 1110, 70, GOLD, ease(t, ws(35), 0.2), outline=8)

def cover(cr, t):
    k = ease(t, 1.1, 0.4)
    if k >= 1: return False
    a = 1 - k
    cr.set_source_rgba(0, 0, 0, 0.6 * a); cr.rectangle(0, 140, W, 520); cr.fill()
    text(cr, '5 FIGHTERS', W / 2, 290, 170, WHITE, a, outline=10, scale=1 + 0.03 * math.sin(t * 8))
    text(cr, 'WANT YOU', W / 2, 480, 190, GOLD, a, outline=10, glow=18, scale=1 + 0.03 * math.sin(t * 8 + 1))
    ax, ay = BX + 40, 700 + 18 * math.sin(t * 9)
    cr.move_to(ax, ay); cr.line_to(ax, ay + 280); cr.set_source_rgba(*RED, a); cr.set_line_width(16); cr.stroke()
    cr.move_to(ax - 40, ay + 250); cr.line_to(ax, ay + 310); cr.line_to(ax + 40, ay + 250); cr.close_path(); cr.fill()
    return True

def hud(cr, t):
    k = phrase_at(t)
    if k <= 8 or k == 46: mm = 0
    elif k <= 10:
        fl = clamp((t - ws(48)) / max(0.2, ws(51) - ws(48))); mm = 0 if t < ws(48) else (9 if fl < 0.33 else 18 if fl < 0.66 else 30)
    elif k <= 14: mm = 30 + (int(clamp((t - ws(67)) / 2.0) * 40) if k == 14 and t > ws(67) else 0)
    elif k <= 31: mm = 70 + (k - 15)
    else: mm = 0
    hh = 6 + mm // 60; m = mm % 60
    late = mm >= 30
    text(cr, f'{hh}:{m:02d} AM', 40, 110, 50, RED if late else WHITE, 1, fam='DejaVu Sans Mono', bold=True, anchor='l')
    left = 5
    if t >= T_UP: left = 1
    rnd = 1 if k < 11 else 2 if k < 15 else 3 if k < 22 else 4 if k < 27 else 5
    text(cr, f'ROUND {rnd}/5' if k < 41 else 'WINNER: YOU', W - 40, 110, 50, GOLD if t >= T_UP else WHITE, 1, fam='DejaVu Sans Mono', bold=True, anchor='r')

def frame(t):
    sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); cr = cairo.Context(sf)
    k = phrase_at(t)
    z = 1 + 0.035 * (1 - ease(t, P(k), 0.35))
    shake = 0
    for th in [T_UP] + [P(i) for i in range(32, 37)]:
        if th <= t < th + 0.25: shake = 12 * (1 - (t - th) / 0.25)
    cr.save(); cr.translate(W / 2 + random.uniform(-shake, shake), H / 2 + random.uniform(-shake, shake)); cr.scale(z, z); cr.translate(-W / 2, -H / 2)
    cr.translate(W / 2, GROUND); cr.scale(Z, Z); cr.translate(-W / 2, -GROUND)
    scene(cr, t); cr.restore()
    overlay(cr, t)
    if not cover(cr, t):
        if k in DIALOG or k in (18, 19):
            kk = 8 if k == 8 else 17
            spk, k0, k1 = DIALOG[kk]; dialog_box(cr, t, spk, k0, k1)
        elif k not in (5, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44) and not (k in (6, 7, 11, 12, 15, 16, 22, 23)):
            captions(cr, t)
        elif k in (6, 7, 11, 12, 15, 16, 22, 23):
            captions(cr, t, y=1700)
        hud(cr, t)
    if t > DUR - 0.5:
        cr.set_source_rgba(0, 0, 0, (t - (DUR - 0.5)) / 0.5 * 0.6); cr.paint()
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
