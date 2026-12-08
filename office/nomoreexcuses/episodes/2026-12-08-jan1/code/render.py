# NOMOREEXCUSES 8 Dec 2026 21:00 — "Starting on January 1st is a trap" REFLECTION Short (voiceover + stickman-night world).
# Improvement focus #5: character dialogue boxes with speaker tags + own voices (CROWD am_puck, FRIEND am_michael, HIM am_echo).
import sys, os, json, math, random, subprocess, cairo
import importlib.util
_sp = importlib.util.spec_from_file_location('firekit', os.path.expanduser('~/nme/fire/render.py')); F = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(F)
text, glowdot, stick, ease, spring, clamp, lerp = F.text, F.glowdot, F.stick, F.ease, F.spring, F.clamp, F.lerp
WHITE, GRAY, DIM, GOLD, RED = F.WHITE, F.GRAY, F.DIM, F.GOLD, F.RED
W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(f'{HERE}/work/timing.json'))
WORDS = D['words']; PH = D['phrases']; DUR = D['duration'] + 0.3
NF = int(DUR * FPS)
GROUND = 1380
def ws(i): return WORDS[i]['s']
def P(i): return PH[i]['start']
def phrase_at(t):
    k = 0
    for i, p in enumerate(PH):
        if t >= p['start'] - 0.05: k = i
    return k
KEY = {'january', 'first', 'worst', 'millions', 'same', "quitter's", 'day.', 'two', 'weeks.', "didn't", 'wait.', 'tuesday', 'december.',
       'nobody', 'twenty-four', 'row.', 'already', 'warmed', 'quit.', 'notice.', 'today.', 'january...', 'follow,', 'comment', 'first...'}
DIALOG = {2, 9, 10}

def rrect(cr, x, y, w, h, r):
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cr.close_path()

def bg(cr, t, warm=0.0, moon=True):
    cr.set_source_rgb(0.03, 0.03, 0.035); cr.paint()
    if warm > 0:
        g = cairo.LinearGradient(0, GROUND - 900, 0, GROUND + 200)
        g.add_color_stop_rgba(0, 0.5, 0.33, 0.08, 0); g.add_color_stop_rgba(1, 0.55, 0.36, 0.1, 0.5 * warm)
        cr.set_source(g); cr.paint()
    if moon:
        glowdot(cr, 870, 600, 150, (1, 0.96, 0.85), 0.22)
        cr.arc(870, 600, 34, 0, 2 * math.pi); cr.set_source_rgba(1, 0.98, 0.88, 1); cr.fill()
    # far city silhouettes
    rnd = random.Random(7); x = 0
    while x < W:
        bw = rnd.uniform(70, 150); bh = rnd.uniform(120, 330)
        cr.rectangle(x, GROUND - bh, bw - 8, bh); cr.set_source_rgba(0.09, 0.09, 0.1, 1); cr.fill()
        for j in range(int(bh // 50)):
            if rnd.random() < 0.3:
                cr.rectangle(x + 14, GROUND - bh + 20 + j * 50, 12, 16); cr.set_source_rgba(1, 0.85, 0.5, 0.25); cr.fill()
        x += bw
    gg = cairo.LinearGradient(0, GROUND, 0, H)
    gg.add_color_stop_rgb(0, 0.22, 0.21, 0.19); gg.add_color_stop_rgb(0.5, 0.12, 0.115, 0.11); gg.add_color_stop_rgb(1, 0.02, 0.02, 0.02)
    cr.set_source(gg); cr.rectangle(0, GROUND, W, H - GROUND); cr.fill()
    rnd = random.Random(4); cr.set_line_width(1.6)
    for i in range(60):
        x0 = rnd.uniform(0, W); y0 = rnd.uniform(GROUND + 10, GROUND + 330)
        cr.move_to(x0, y0); cr.line_to(x0 + rnd.uniform(-60, 60), y0 + rnd.uniform(-14, 14))
    cr.set_source_rgba(0.05, 0.05, 0.05, 0.6); cr.stroke()
    cr.move_to(0, GROUND); cr.line_to(W, GROUND); cr.set_source_rgba(0.45, 0.43, 0.4, 0.7); cr.set_line_width(2); cr.stroke()

def calpage(cr, x, y, w, month, day, sub='', a=1.0, s=1.0, glow=0, col=WHITE):
    if a <= 0.01: return
    h = w * 1.15
    cr.save(); cr.translate(x, y); cr.scale(max(s, 0.02), max(s, 0.02))
    if glow: glowdot(cr, 0, 0, w * 1.2, (1, 0.85, 0.5), 0.25 * glow * a)
    rrect(cr, -w / 2, -h / 2, w, h, w * 0.08); cr.set_source_rgba(0.95, 0.94, 0.9, a); cr.fill()
    cr.rectangle(-w / 2, -h / 2 + w * 0.06, w, h * 0.24); cr.set_source_rgba(*RED, a); cr.fill()
    for rx in (-w * 0.25, w * 0.25):
        cr.arc(rx, -h / 2 + 4, w * 0.035, 0, 2 * math.pi); cr.set_source_rgba(0.2, 0.2, 0.2, a); cr.fill()
    text(cr, month, 0, -h / 2 + w * 0.06 + h * 0.12, w * 0.16, WHITE, a)
    text(cr, str(day), 0, h * 0.08, w * 0.42, (0.08, 0.08, 0.08), a)
    if sub: text(cr, sub, 0, h * 0.38, w * 0.1, (0.3, 0.3, 0.3), a, fam='DejaVu Sans', bold=True)
    cr.restore()

def firework(cr, x, y, t, t0, col=GOLD, r=160, a=1.0):
    k = (t - t0)
    if k < 0 or k > 1.4: return
    al = clamp(1.3 - k) * a; rr = r * (1 - math.exp(-k * 5))
    for i in range(14):
        ang = i * 2 * math.pi / 14
        cr.move_to(x + math.cos(ang) * rr * 0.55, y + math.sin(ang) * rr * 0.55 + k * 30)
        cr.line_to(x + math.cos(ang) * rr, y + math.sin(ang) * rr + k * 40)
    cr.set_source_rgba(*col, al); cr.set_line_width(6); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()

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
    text(cr, s, x, y, size, col, a, fam='DejaVu Sans', bold=True)

def crowd(cr, t, rows=2, col=GRAY, pose='stand', a=1.0, jump=False, dx=0, n=6, h=200, x0=110, sp=170, hats=False):
    for r in range(rows):
        for i in range(n):
            x = x0 + i * sp + (r % 2) * sp / 2 + dx
            base = GROUND - r * 0 + (0 if r == 0 else -40)
            hh = h * (1 if r == 0 else 0.8)
            c = col if r == 0 else tuple(v * 0.6 for v in col)
            if pose == 'lie':
                stick(cr, x, base - 10, hh, c, t, lying=True, arms=(10, 10), legs=(3, -3), a=a)
                continue
            hj = abs(math.sin(t * 9 + i * 1.3 + r)) * 26 if jump else 0
            if pose == 'run':
                stick(cr, x, base - hj, hh, c, t, walk=t * 11 + i, arms=(150, -150) if jump else (200, -20), lean=8, a=a)
            elif pose == 'walkaway':
                stick(cr, x, base, hh, c, t, walk=t * 8 + i, lean=-4, a=a, headtilt=20)
            else:
                stick(cr, x, base - hj, hh, c, t, arms=(150, 150) if jump else (20, -20), a=a)
            if hats and pose != 'lie':
                hx = x; hy = base - hj - hh * 1.0
                cr.move_to(hx - 18, hy); cr.line_to(hx, hy - 50); cr.line_to(hx + 18, hy); cr.close_path()
                cr.set_source_rgba(*(GOLD if (i + r) % 2 else RED), a); cr.fill()

def dialog_box(cr, t, k):
    p = PH[k]; spk = p['spk']; col = {'CROWD': WHITE, 'FRIEND': (0.7, 0.75, 0.85), 'HIM': GOLD}[spk]
    ws_ = WORDS[p['w0']:p['w1'] + 1]
    s = min(1.08, spring(t, p['start'] - 0.12)); y = 760 if spk != 'CROWD' else 640
    lines = []; cur = []
    for w in ws_:
        if sum(len(x['w']) + 1 for x in cur) + len(w['w']) > 20 and cur: lines.append(cur); cur = []
        cur.append(w)
    if cur: lines.append(cur)
    bh = 90 + 92 * len(lines)
    cr.save(); cr.translate(W / 2, y); cr.scale(max(s, 0.02), max(s, 0.02))
    rrect(cr, -470, -bh / 2, 940, bh, 34); cr.set_source_rgba(0.06, 0.06, 0.07, 0.94); cr.fill_preserve()
    cr.set_source_rgba(*col, 1); cr.set_line_width(6); cr.stroke()
    # tail towards speaker
    tx = {'CROWD': 0, 'FRIEND': -260, 'HIM': 220}[spk]
    cr.move_to(tx - 30, bh / 2 - 2); cr.line_to(tx, bh / 2 + 60); cr.line_to(tx + 30, bh / 2 - 2)
    cr.set_source_rgba(0.06, 0.06, 0.07, 0.94); cr.fill_preserve(); cr.set_source_rgba(*col, 1); cr.stroke()
    # speaker tag pill
    F.font(cr, 40, 'Anton'); e = cr.text_extents(spk)
    rrect(cr, -440, -bh / 2 - 34, e.width + 50, 68, 20); cr.set_source_rgba(*col, 1); cr.fill()
    text(cr, spk, -440 + 25, -bh / 2, 40, (0.05, 0.05, 0.05), 1, anchor='l')
    yy = -bh / 2 + 45 + 46
    for L in lines:
        F.font(cr, 62, 'DejaVu Sans', True); widths = [cr.text_extents(w['w'] + ' ').x_advance for w in L]
        x = -sum(widths) / 2
        for w, wd in zip(L, widths):
            on = t >= w['s'] - 0.04
            text(cr, w['w'], x, yy, 62, col if on else DIM, 1, fam='DejaVu Sans', bold=True, anchor='l')
            x += wd
        yy += 92
    cr.restore()

def captions(cr, t):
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
    y = 320
    for L in show:
        F.font(cr, 92, 'Anton'); widths = [cr.text_extents(w['w'].upper() + ' ').x_advance for w in L]
        x = W / 2 - sum(widths) / 2
        for w, wd in zip(L, widths):
            if t >= w['s'] - 0.04:
                key = w['w'].lower().strip(',.!?') in KEY or w['w'].lower() in KEY
                sc = 1 + 0.25 * (1 - ease(t, w['s'] - 0.04, 0.15))
                text(cr, w['w'].upper(), x, y, 92, GOLD if key else WHITE, 1, anchor='l', outline=9, scale=sc)
            x += wd
        y += 112

HX = 760
def scene(cr, t):
    k = phrase_at(t); lt = t - P(k)
    warm = 0.0
    if k == 10: warm = 0.4
    if k >= 13: warm = min(1, (t - P(13)) / 2.5)
    bg(cr, t, warm, moon=True)
    if k in (0, 17):
        crowd(cr, t, 2, GRAY)
        calpage(cr, W / 2, 870, 300, 'JAN', 1, 'NEW YEAR', 1, 1 + 0.02 * math.sin(t * 6), glow=1)
        if k == 0 and t > ws(6) - 0.05:
            sx = ease(t, ws(6) - 0.05, 0.2)
            for d in (1, -1):
                cr.move_to(W / 2 - 200, 870 - 200 * d); cr.line_to(lerp(W / 2 - 200, W / 2 + 200, sx), 870 - 200 * d + 400 * d * sx)
            cr.set_source_rgba(*RED, 1); cr.set_line_width(30); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
    elif k == 1:
        crowd(cr, t, 2, GRAY, n=7, sp=150, x0=80)
        label(cr, 'MILLIONS', W / 2, 600, WHITE, ease(t, ws(13) - 0.05, 0.2), 44)
        calpage(cr, W / 2, 840, 240, 'JAN', 1, 'WAITING...', 1, min(1.1, spring(t, P(1))))
        # countdown dots
        n = int(clamp(lt / 2.5) * 10)
        text(cr, f'00:00:{10 - n:02d}', W / 2, 1050, 60, RED, 1, fam='DejaVu Sans Mono', bold=True)
    elif k == 2:
        crowd(cr, t, 2, WHITE, jump=True, hats=True)
        for j, (fx, fy) in enumerate(((220, 1000), (840, 960), (540, 1100), (330, 1180))):
            firework(cr, fx, fy, t, P(2) + j * 0.25, GOLD if j % 2 else RED)
    elif k == 3:
        # packed gym
        cr.rectangle(120, GROUND - 460, 840, 460); cr.set_source_rgba(0.12, 0.12, 0.13, 1); cr.fill_preserve()
        cr.set_source_rgba(1, 1, 1, 0.4); cr.set_line_width(4); cr.stroke()
        text(cr, 'GYM', W / 2, GROUND - 400, 70, WHITE, 1)
        crowd(cr, t, 2, WHITE, pose='run', n=5, sp=170, x0=200, h=190)
        for i, (s_, wi) in enumerate((('SAME GYM.', 25), ('SAME DAY.', 27), ('SAME PLAN.', 29))):
            if t > ws(wi) - 0.05:
                text(cr, s_, W / 2, 580 + i * 110, 90, GRAY if i < 2 else WHITE, 1, outline=8, scale=0.6 + 0.4 * min(1.1, spring(t, ws(wi) - 0.05)))
    elif k == 4:
        tq = ws(44) - 0.1
        fl = clamp((t - P(4)) / max(0.1, tq - P(4)))
        if t < tq:
            day = 1 + int(fl * 7)
            crowd(cr, t, 2, lerp(1, 0.6, fl) and tuple(lerp(1, 0.55, fl) for _ in range(3)), pose='run', h=190)
            calpage(cr, W / 2, 820, 300, 'JAN', day, '2ND FRIDAY' if day == 8 else '', 1, 1)
        else:
            crowd(cr, t, 2, GRAY, pose='lie')
            calpage(cr, W / 2, 820, 300, 'JAN', 8, '2ND FRIDAY', 1, 1)
            stamp(cr, "QUITTER'S DAY", W / 2, 840, t, ws(44))
    elif k == 5:
        crowd(cr, t, 1, GRAY, pose='walkaway', dx=-(t - P(5)) * 160, n=6)
        s = min(1.1, spring(t, P(5)))
        text(cr, '2 WEEKS', W / 2, 820, 200, RED, 1, outline=10, scale=0.5 + 0.5 * s)
        # 14 day bar
        for i in range(14):
            cr.rectangle(120 + i * 60, 980, 48, 48); cr.set_source_rgba(*(RED if i < int(clamp(lt / 1.2) * 14) else DIM), 1); cr.fill()
    elif k in (6, 7, 8):
        hero_on = ease(t, P(6), 0.4)
        run = k >= 7
        stick(cr, HX if k == 6 else 540, GROUND, 300, WHITE, t, walk=t * 10 if run else 0, lean=6 if run else 0, a=hero_on, glow=0.7,
              arms=(20, -20) if not run else (200, -20))
        label(cr, 'HIM', HX if k == 6 else 540, GROUND - 380, WHITE, hero_on, 36)
        if k == 6:
            for i in range(4):
                stick(cr, 120 + i * 110, GROUND, 200, DIM, t, sit=True, arms=(20, -20))
            label(cr, 'WAITING FOR JAN 1', 290, GROUND - 260, GRAY, 1, 30)
        if k == 7:
            calpage(cr, W / 2, 800, 300, 'DEC', 8, 'TUESDAY', 1, min(1.1, spring(t, ws(65) - 0.1)), glow=0.6)
        if k == 8:
            for i, (s_, wi) in enumerate((('PARTY', 69), ('COUNTDOWN', 71), ('AUDIENCE', 72))):
                if t > ws(wi) - 0.15:
                    y = 640 + i * 140; a = 1
                    text(cr, s_, W / 2, y, 96, GRAY, a, outline=8)
                    sx = ease(t, ws(wi), 0.15)
                    cr.move_to(W / 2 - 280, y); cr.line_to(W / 2 - 280 + 560 * sx, y); cr.set_source_rgba(*RED, 1); cr.set_line_width(16); cr.stroke()
    elif k in (9, 10):
        stick(cr, 260, GROUND, 270, GRAY, t, sit=True, arms=(30, -60), headtilt=-10)
        # couch under friend
        cr.rectangle(140, GROUND - 120, 260, 70); cr.set_source_rgba(0.25, 0.2, 0.18, 1); cr.fill()
        cr.rectangle(120, GROUND - 200, 40, 200); cr.rectangle(380, GROUND - 160, 40, 160); cr.fill()
        label(cr, 'FRIEND', 260, GROUND - 330, GRAY, 1, 30)
        stick(cr, HX, GROUND, 300, GOLD if k == 10 and t > ws(85) else WHITE, t, walk=t * 10, lean=6, glow=0.8 if k == 10 else 0.5)
        label(cr, 'HIM', HX, GROUND - 380, WHITE, 1, 36)
    elif k == 11:
        # 24 dots DEC 8..31
        fill = clamp((t - ws(91)) / max(0.3, ws(97) - ws(91) + 0.3)); n = int(fill * 24)
        text(cr, 'DECEMBER', W / 2, 560, 70, WHITE, 1, fam='DejaVu Sans Mono', bold=True)
        for i in range(24):
            r_, c_ = divmod(i, 6)
            x = 205 + c_ * 134; y = 680 + r_ * 134; on = i < n
            rrect(cr, x - 54, y - 54, 108, 108, 16); cr.set_source_rgba(*(GOLD if on else DIM), 1 if on else 0.6); cr.fill()
            text(cr, str(8 + i), x, y, 44, (0.1, 0.1, 0.1) if on else GRAY, 1)
        if n == 24:
            for j, (fx, fy) in enumerate(((200, 560), (880, 600))):
                firework(cr, fx, fy, t, ws(97) + 0.2 + j * 0.2, GOLD)
        stick(cr, 540, GROUND, 260, WHITE, t, walk=t * 11, lean=6, glow=0.8)
    elif k == 12:
        # crowd arrives at the start line, hero far ahead
        cx = lerp(-500, 0, ease(t, P(12), 1.2))
        cr.move_to(470 + cx * 0, GROUND - 5); cr.line_to(470, GROUND + 120); cr.set_source_rgba(1, 1, 1, 0.6); cr.set_line_width(8); cr.stroke()
        label(cr, 'START', 470, GROUND + 160, WHITE, 1, 30)
        for i in range(4):
            x = 90 + i * 100 + cx
            hj = abs(math.sin(t * 9 + i)) * 20
            stick(cr, x, GROUND - hj, 200, WHITE, t, arms=(150, 150))
        if t > P(12) + 0.6:
            text(cr, "LET'S GOOO!", 230, GROUND - 330, 46, WHITE, ease(t, P(12) + 0.6, 0.2), fam='DejaVu Sans', bold=True, outline=6)
        stick(cr, 880, GROUND, 290, GOLD if t > ws(110) else WHITE, t, walk=t * 12, lean=8, glow=1.0)
        label(cr, 'DAY 25', 880, GROUND - 370, GOLD, 1, 40)
        if t > ws(112) - 0.1:
            text(cr, 'ALREADY', W / 2, 760, 130, GOLD, 1, outline=10, scale=0.5 + 0.5 * min(1.1, spring(t, ws(112) - 0.1)))
            text(cr, 'WARMED UP', W / 2, 900, 130, GOLD, ease(t, ws(113) - 0.05, 0.15), outline=10)
    elif k == 13:
        q = ws(120) - 0.05
        if t < q:
            crowd(cr, t, 1, WHITE, pose='run', n=4, sp=140, x0=90, h=200)
        else:
            crowd(cr, t, 1, GRAY, pose='lie', n=4, sp=140, x0=120, h=200)
        calpage(cr, 300, 820, 240, 'JAN', 8, '', 1, 1)
        stamp(cr, "QUITTER'S DAY", 300, 840, t, ws(117), size=70)
        hx = lerp(700, 900, ease(t, ws(122), 1.5))
        stick(cr, hx, GROUND, 300, GOLD, t, walk=t * 12, lean=8, glow=1.0)
        label(cr, 'DAY 32', hx, GROUND - 380, GOLD, 1, 40)
        if t > ws(123):
            text(cr, '♪', hx + 90, GROUND - 400 - 20 * math.sin(t * 6), 70, GOLD, 1, fam='DejaVu Sans', bold=True)
    elif k == 14:
        stick(cr, 540, GROUND, 320, GOLD, t, arms=(25, 25), glow=1.2)
        l1 = 'MOTIVATION NEEDS A DATE.'; l2 = 'DISCIPLINE JUST NEEDS TODAY.'
        n1 = int(clamp((t - P(14)) / 1.3) * len(l1)); n2 = int(clamp((t - ws(130) + 0.05) / 1.5) * len(l2))
        text(cr, l1[:n1], 60, 620, 54, WHITE, 1, fam='DejaVu Sans Mono', bold=True, anchor='l')
        text(cr, l2[:n2], 60, 720, 54, GOLD, 1, fam='DejaVu Sans Mono', bold=True, anchor='l', glow=8)
        # calendar with no date: TODAY
        if t > ws(133) - 0.05:
            calpage(cr, W / 2, 900, 200, 'TODAY', 'GO', '', 1, min(1.1, spring(t, ws(133) - 0.05)), glow=1)
    elif k == 15:
        s = min(1.1, spring(t, P(15)))
        cr.save(); cr.translate(W / 2, 760); cr.scale(max(s, 0.02), max(s, 0.02))
        rrect(cr, -440, -110, 880, 220, 30); cr.set_source_rgba(0.13, 0.13, 0.15, 1); cr.fill_preserve()
        cr.set_source_rgba(1, 1, 1, 0.5); cr.set_line_width(3); cr.stroke()
        cr.arc(-350, 0, 50, 0, 2 * math.pi); cr.set_source_rgba(0.4, 0.4, 0.45, 1); cr.fill()
        msg = 'I start: TODAY'
        n = int(clamp((t - P(15) - 0.6) / 0.9) * len(msg))
        text(cr, 'Add a comment...' if n == 0 else msg[:n], -270, 0, 64 if n else 46, GOLD if n else GRAY, 1, fam='DejaVu Sans', bold=True, anchor='l')
        cr.restore()
        if t > ws(139) - 0.05:
            text(cr, 'JANUARY 1', W / 2, 1020, 90, GRAY, 1, outline=8)
            stamp(cr, '?!', W / 2 + 300, 1000, t, ws(142), RED, 80)
            sx = ease(t, ws(143), 0.2)
            cr.move_to(W / 2 - 230, 1020); cr.line_to(W / 2 - 230 + 460 * sx, 1020); cr.set_source_rgba(*RED, 1); cr.set_line_width(14); cr.stroke()
        stick(cr, 540, GROUND, 280, WHITE, t, walk=t * 10, lean=6, glow=0.6)
    elif k == 16:
        stick(cr, 540, GROUND, 300, GOLD, t, walk=t * 11, lean=6, glow=1.0)
        # follow pill + bell
        s = min(1.1, spring(t, P(16)))
        tap = t > ws(146) + 0.35
        cr.save(); cr.translate(W / 2, 760); cr.scale(max(s, 0.02) * (0.92 if abs(t - ws(146) - 0.4) < 0.08 else 1), max(s, 0.02))
        rrect(cr, -260, -70, 520, 140, 70); cr.set_source_rgba(*((0.25, 0.25, 0.27) if tap else RED), 1); cr.fill()
        text(cr, 'FOLLOWING' if tap else 'FOLLOW', 0, 0, 70, WHITE, 1)
        cr.restore()
        if t > ws(149):
            calpage(cr, W / 2, 1040, 220, 'JAN', 8, 'CHECK-IN', 1, min(1.1, spring(t, ws(149))), glow=0.6)

def cover(cr, t):
    k = ease(t, 1.1, 0.4)
    if k >= 1: return False
    a = 1 - k
    cr.set_source_rgba(0, 0, 0, 0.6 * a); cr.rectangle(0, 140, W, 520); cr.fill()
    text(cr, 'JANUARY 1st', W / 2, 290, 170, WHITE, a, outline=10, scale=1 + 0.03 * math.sin(t * 8))
    text(cr, 'IS A TRAP', W / 2, 480, 190, GOLD, a, outline=10, glow=18, scale=1 + 0.03 * math.sin(t * 8 + 1))
    ax, ay = 300, 640 + 18 * math.sin(t * 9)
    cr.move_to(ax, ay); cr.line_to(ax + 90, ay + 170); cr.set_source_rgba(*RED, a); cr.set_line_width(16); cr.stroke()
    cr.move_to(ax + 50, ay + 160); cr.line_to(ax + 115, ay + 220); cr.line_to(ax + 130, ay + 130); cr.close_path(); cr.fill()
    return True

DATES = None
def hud(cr, t):
    k = phrase_at(t)
    if k <= 3 or k == 17: d = 'JAN 1'
    elif k == 4: d = f'JAN {1 + int(clamp((t - P(4)) / max(0.1, ws(44) - 0.1 - P(4))) * 7)}'
    elif k == 5: d = 'JAN 14'
    elif k in (6, 7, 8, 9, 10): d = 'DEC 8'
    elif k == 11:
        n = int(clamp((t - ws(91)) / max(0.3, ws(97) - ws(91) + 0.3)) * 24); d = f'DEC {min(31, 7 + max(1, n))}'
    elif k == 12: d = 'JAN 1'
    elif k == 13: d = 'JAN 8'
    else: d = 'TODAY'
    text(cr, d, W - 40, 110, 46, WHITE, 1, fam='DejaVu Sans Mono', bold=True, anchor='r')
    if k >= 7 and k != 17:
        if k <= 10: s = 1
        elif k == 11: s = max(1, int(clamp((t - ws(91)) / max(0.3, ws(97) - ws(91) + 0.3)) * 24))
        elif k == 12: s = 25
        else: s = 32
        text(cr, f'STREAK: {s}', 40, 110, 46, GOLD, 1, fam='DejaVu Sans Mono', bold=True, anchor='l')

def frame(t):
    sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); cr = cairo.Context(sf)
    k = phrase_at(t)
    z = 1 + 0.035 * (1 - ease(t, P(k), 0.35))
    cr.save(); cr.translate(W / 2, H / 2); cr.scale(z, z); cr.translate(-W / 2, -H / 2)
    scene(cr, t); cr.restore()
    if not cover(cr, t):
        if k in DIALOG: dialog_box(cr, t, k)
        elif k not in (3, 14): captions(cr, t)
        hud(cr, t)
    if t > DUR - 0.4:
        cr.set_source_rgba(0, 0, 0, (t - (DUR - 0.4)) / 0.4 * 0.6); cr.paint()
    return sf

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'stills':
        os.makedirs(f'{HERE}/stills', exist_ok=True)
        for s in sys.argv[2].split(','):
            frame(float(s)).write_to_png(f'{HERE}/stills/s_{s}.png')
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', f'{HERE}/out/video.mp4'],
                         stdin=subprocess.PIPE)
    for f in range(NF):
        p.stdin.write(bytes(frame(f / FPS).get_data()))
    p.stdin.close(); p.wait()
