# NOMOREEXCUSES 7 Dec 2026 13:00 — "One push-up a day" reflection Short (voiceover + stickman world from the user's refs).
import sys, os, json, math, random, subprocess, cairo
import importlib.util
_sp = importlib.util.spec_from_file_location('firekit', '/home/claude/nme/fire/render.py'); F = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(F)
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
KEY = {'one', 'push-up', 'strongest', 'hundred', 'machines.', 'nobody', 'embarrassing', 'one.', 'one?', 'every', 'skip.',
       'ten.', 'thirty.', 'rule.', 'zero.', 'never', 'sixty-five', 'row.', 'too', 'big.', 'shrink', 'now.', 'laughed.', 'small', 'zero'}

def bg(cr, t, warm=0.0, moon=True):
    cr.set_source_rgb(0.03, 0.03, 0.035); cr.paint()
    if warm > 0:
        g = cairo.LinearGradient(0, GROUND - 800, 0, GROUND + 200)
        g.add_color_stop_rgba(0, 0.5, 0.33, 0.08, 0); g.add_color_stop_rgba(1, 0.55, 0.36, 0.1, 0.45 * warm)
        cr.set_source(g); cr.paint()
    if moon:
        glowdot(cr, 870, 640, 150, (1, 0.96, 0.85), 0.22)
        cr.arc(870, 640, 34, 0, 2 * math.pi); cr.set_source_rgba(1, 0.98, 0.88, 1); cr.fill()
    cr.move_to(600, GROUND); cr.line_to(680, 900); cr.line_to(740, 850); cr.line_to(820, 870); cr.line_to(900, GROUND); cr.close_path()
    cr.set_source_rgba(0.12, 0.12, 0.13, 1); cr.fill()
    gg = cairo.LinearGradient(0, GROUND, 0, H)
    gg.add_color_stop_rgb(0, 0.22, 0.21, 0.19); gg.add_color_stop_rgb(0.5, 0.12, 0.115, 0.11); gg.add_color_stop_rgb(1, 0.02, 0.02, 0.02)
    cr.set_source(gg); cr.rectangle(0, GROUND, W, H - GROUND); cr.fill()
    rnd = random.Random(4); cr.set_line_width(1.6)
    for i in range(60):
        x0 = rnd.uniform(0, W); y0 = rnd.uniform(GROUND + 10, GROUND + 330)
        cr.move_to(x0, y0); cr.line_to(x0 + rnd.uniform(-60, 60), y0 + rnd.uniform(-14, 14))
    cr.set_source_rgba(0.05, 0.05, 0.05, 0.6); cr.stroke()
    cr.move_to(0, GROUND); cr.line_to(W, GROUND); cr.set_source_rgba(0.45, 0.43, 0.4, 0.7); cr.set_line_width(2); cr.stroke()

def pushup(cr, x, base, L, col, phase, a=1.0, glow=0.0, face=1):
    """plank stickman facing `face` (+1 right). phase 0 = up, 1 = down. L = body length."""
    if a <= 0.01: return
    lw = L * 0.05
    sh_h = lerp(L * 0.42, L * 0.14, phase)       # shoulder height
    foot = (x - face * L * 0.55, base)
    sh = (x + face * L * 0.45, base - sh_h)
    hand = (sh[0], base)
    elbow = (sh[0] - face * L * 0.12 * phase, (sh[1] + base) / 2 - L * 0.02)
    ang = math.atan2(sh[1] - foot[1], sh[0] - foot[0])
    head = (sh[0] + math.cos(ang) * L * 0.16, sh[1] + math.sin(ang) * L * 0.16 - L * 0.02)
    def draw(c, al, w):
        cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
        cr.move_to(*foot); cr.line_to(*sh); cr.move_to(*sh); cr.line_to(*elbow); cr.line_to(*hand)
        cr.set_source_rgba(*c, al); cr.set_line_width(w); cr.stroke()
        cr.arc(*head, L * 0.085, 0, 2 * math.pi); cr.fill()
    if glow:
        for k in (6, 4, 2.5): draw(col, 0.06 * glow * a, lw * k)
    draw(col, a, lw)
    return head

def label(cr, s, x, y, col=WHITE, a=1.0, size=30):
    text(cr, s, x, y, size, col, a, fam='DejaVu Sans', bold=True)

def captions(cr, t):
    k = phrase_at(t); p = PH[k]
    if t > p['end'] + 0.35 and k == len(PH) - 1: pass
    ws_ = WORDS[p['w0']:p['w1'] + 1]
    # wrap to lines of max ~15 chars
    lines = []; cur = []
    for w in ws_:
        if sum(len(x['w']) + 1 for x in cur) + len(w['w']) > 16 and cur: lines.append(cur); cur = []
        cur.append(w)
    if cur: lines.append(cur)
    # show only the current 2 lines (the line being spoken + previous)
    li = 0
    for i, L in enumerate(lines):
        if t >= L[0]['s'] - 0.05: li = i
    show = lines[max(0, li - 1): li + 1] if li > 0 else lines[:1]
    y = 300
    for L in show:
        F.font(cr, 92, 'Anton'); widths = [cr.text_extents(w['w'].upper() + ' ').x_advance for w in L]
        x = W / 2 - sum(widths) / 2
        for w, wd in zip(L, widths):
            if t >= w['s'] - 0.04:
                key = w['w'].lower().strip(',') in KEY
                sc = 1 + 0.25 * (1 - ease(t, w['s'] - 0.04, 0.15))
                text(cr, w['w'].upper(), x, y, 92, GOLD if key else WHITE, 1, anchor='l', outline=9, scale=sc)
            x += wd
        y += 112

def crowd(cr, t, n=5, x0=150, sp=140, col=GRAY, arms=(20, -20), pose='stand', a=1.0, laugh=False, phase_off=0.0):
    for i in range(n):
        x = x0 + i * sp
        if pose == 'push':
            pushup(cr, x, GROUND, 190, col, 0.5 + 0.5 * math.sin(t * 14 + i), a)
        elif pose == 'lie':
            stick(cr, x, GROUND - 12, 230, col, t, lying=True, arms=(10, 10), legs=(3, -3), a=a)
        else:
            hj = abs(math.sin(t * 10 + i)) * 10 if laugh else 0
            stick(cr, x, GROUND - hj, 230, col, t, arms=(30, 120) if laugh else arms, a=a, headtilt=(-15 if laugh else 0))
            if laugh:
                text(cr, 'HA', x + 10, GROUND - 330 - (i % 2) * 40 - hj, 40, WHITE, a, fam='DejaVu Sans', bold=True)

def scene(cr, t):
    k = phrase_at(t); lt = t - P(k)
    warm = 0.0
    if k >= 12: warm = min(1, (t - P(12)) / 3)
    bg(cr, t, warm if k < 15 else 0.6, moon=k not in (10, 14, 16, 17))
    hx = 540
    if k == 0:
        reps = t * 2.2
        pushup(cr, hx, GROUND, 380, WHITE, 0.5 - 0.5 * math.cos(reps * 2 * math.pi), glow=0.8)
        crowd(cr, t, 2, 140, 0, GRAY, a=0.0)
        label(cr, '1 / DAY', hx, GROUND - 230, GOLD, 1, 40)
        if lt > 2.5:
            # crowd of big gym guys looking small
            for i, x in enumerate((130, 950)):
                stick(cr, x, GROUND, 220, GRAY, t, arms=(25, 25), headtilt=(10 if i else -10))
            label(cr, '#1', hx, GROUND - 300, GOLD, ease(t, P(0) + 2.5), 70)
    elif k in (1, 2):
        crowd(cr, t, 5, 160, 190, WHITE)
        cr.set_source_rgba(1, 1, 1, 1); F.rrect = None
        bw = 520; by = GROUND - 420
        cr.rectangle(W / 2 - bw / 2, by - 60, bw, 110); cr.set_source_rgba(0.9, 0.2, 0.2, ease(t, P(1), 0.3)); cr.fill()
        text(cr, '100 PUSH-UPS / DAY', W / 2, by - 5, 50, WHITE, ease(t, P(1), 0.3))
        label(cr, 'EVERYONE', W / 2, GROUND - 330, WHITE)
        if k == 2:
            for i in range(5):
                x = 160 + i * 190
                if t > ws(27) - 0.05:   # new shoes sparkle
                    for j in range(2):
                        text(cr, '*', x - 25 + j * 50, GROUND - 10 - 10 * math.sin(t * 9 + i), 36, GOLD, 1, fam='DejaVu Sans', bold=True)
                if t > ws(29) - 0.05:   # phone
                    cr.rectangle(x + 40, GROUND - 260, 34, 58); cr.set_source_rgba(1, 1, 1, 1); cr.set_line_width(4); cr.stroke()
    elif k == 3:
        crowd(cr, t, 5, 160, 190, WHITE, pose='push')
        text(cr, 'WEEK 1', W / 2, GROUND - 420, 90, WHITE, 1, outline=8, scale=0.6 + 0.4 * min(1.1, spring(t, P(3))))
    elif k == 4:
        crowd(cr, t, 5, 160, 190, GRAY, pose='lie')
        text(cr, 'WEEK 3', W / 2, GROUND - 520, 90, GRAY, 1, outline=8)
        # phone notification
        s = min(1.1, spring(t, ws(38)))
        if t > ws(38):
            cr.save(); cr.translate(W / 2, GROUND - 300); cr.scale(max(s, 0.02), max(s, 0.02))
            F.rrect(cr, -330, -70, 660, 140, 30) if hasattr(F, 'rrect') and F.rrect else None
            cr.rectangle(-330, -70, 660, 140); cr.set_source_rgba(0.15, 0.15, 0.17, 1); cr.fill_preserve()
            cr.set_source_rgba(1, 1, 1, 0.6); cr.set_line_width(3); cr.stroke()
            text(cr, 'WORKOUT TIME! (12 unread)', 0, -15, 38, WHITE, 1, fam='DejaVu Sans', bold=True)
            text(cr, 'seen by: nobody', 0, 35, 30, RED, clamp((t - ws(42)) / 0.2), fam='DejaVu Sans', bold=True)
            cr.restore()
    elif k in (5, 6):
        ph = 0.0
        if k == 6: ph = 0.5 - 0.5 * math.cos(clamp((t - ws(53)) / 1.2) * 2 * math.pi)
        pushup(cr, hx, GROUND, 380, WHITE, ph, glow=0.6)
        sz = min(1.1, spring(t, P(5) + 0.3))
        text(cr, '1 PUSH-UP / DAY', W / 2, GROUND - 400, 60, GOLD, 1, outline=8, scale=0.5 + 0.5 * sz)
        label(cr, 'HIM', hx, GROUND - 210)
        if k == 6 and t > ws(55):
            text(cr, 'EVERY. SINGLE. DAY.', W / 2, GROUND - 520, 54, WHITE, ease(t, ws(55), 0.2), outline=6)
    elif k == 7:
        pushup(cr, hx, GROUND, 380, WHITE, 0.0, glow=0.4)
        for i, x in enumerate((130, 280, 800, 950)):
            hj = abs(math.sin(t * 10 + i)) * 12
            stick(cr, x, GROUND - hj, 230, GRAY, t, arms=(30, 120) if x < 540 else (120, 30), headtilt=(-15 if x < 540 else 15))
            text(cr, 'HA', x, GROUND - 330 - (i % 2) * 40 - hj, 44, WHITE, ease(t, P(7) + 0.1 * i, 0.15), fam='DejaVu Sans', bold=True)
        if t > ws(60):
            text(cr, '"ONE?"', W / 2, GROUND - 520, 90, RED, 1, outline=8, scale=0.6 + 0.4 * min(1.1, spring(t, ws(60))))
    elif k in (8, 9):
        # giant 100 wall vs tiny 1 block
        cr.rectangle(80, GROUND - 600, 220, 600); cr.set_source_rgba(0.18, 0.18, 0.2, 1); cr.fill_preserve()
        cr.set_source_rgba(1, 1, 1, 0.5); cr.set_line_width(3); cr.stroke()
        text(cr, '100', 190, GROUND - 300, 110, RED, 1)
        stick(cr, 360, GROUND, 230, GRAY, t, arms=(20, 160), headtilt=-25)   # stuck at the wall
        cr.rectangle(700, GROUND - 50, 70, 50); cr.set_source_rgba(1, 0.8, 0.3, 1); cr.fill()
        text(cr, '1', 735, GROUND - 25, 40, (0, 0, 0), 1)
        # hero steps over the block
        kx = ease(t, P(9), 1.6)
        x = lerp(600, 900, kx); lift = math.sin(kx * math.pi) * 60
        stick(cr, x, GROUND - lift, 250, WHITE, t, walk=t * 9 if 0 < kx < 1 else 0, glow=0.5)
        if k == 9:
            text(cr, 'TOO SMALL', W / 2, GROUND - 760, 90, GOLD, 1, outline=8, scale=0.6 + 0.4 * min(1.1, spring(t, ws(73))))
            text(cr, 'TO SKIP', W / 2, GROUND - 660, 90, GOLD, ease(t, ws(75), 0.15), outline=8)
    elif k == 10:
        # three mini panels: TIRED / SICK / MIDNIGHT, each gets a "1" stamp on "One."
        for i, (lab, wi, si) in enumerate((('TIRED', 77, 78), ('SICK', 79, 80), ('MIDNIGHT', 81, 86))):
            if t < ws(wi) - 0.05: continue
            px = 190 + i * 350; py = GROUND - 360
            a = ease(t, ws(wi) - 0.05, 0.15)
            cr.rectangle(px - 160, py - 230, 320, 460); cr.set_source_rgba(0.1, 0.1, 0.11, 0.95 * a); cr.fill_preserve()
            cr.set_source_rgba(1, 1, 1, 0.5 * a); cr.set_line_width(3); cr.stroke()
            text(cr, lab, px, py - 180, 46, WHITE, a)
            ph = 0.5 - 0.5 * math.cos(clamp((t - ws(si)) / 0.6) * 2 * math.pi)
            pushup(cr, px, py + 160, 200, WHITE, ph, a)
            if i == 0:
                for j in range(3): text(cr, 'z', px + 60 + j * 22, py - 40 - j * 30, 30 + j * 8, WHITE, a, fam='DejaVu Sans', bold=True)
            if i == 1:
                cr.rectangle(px - 70, py - 110, 14, 80); cr.set_source_rgba(1, 1, 1, a); cr.set_line_width(3); cr.stroke()
                cr.arc(px - 63, py - 22, 14, 0, 2 * math.pi); cr.set_source_rgba(*RED, a); cr.fill()
            if i == 2:
                cr.arc(px + 80, py - 90, 26, 0, 2 * math.pi); cr.set_source_rgba(1, 0.97, 0.85, a); cr.fill()
                cr.arc(px + 92, py - 100, 24, 0, 2 * math.pi); cr.set_source_rgba(0.1, 0.1, 0.11, a); cr.fill()
            if t > ws(si):
                s = min(1.15, spring(t, ws(si)))
                text(cr, '1', px, py + 20, 150, GOLD, 1, outline=10, scale=0.4 + 0.6 * s, glow=12)
    elif k == 11:
        n = 1 if t < ws(93) - 0.05 else (10 if t < ws(95) - 0.05 else 30)
        speed = {1: 3, 10: 10, 30: 18}[n]
        pushup(cr, hx, GROUND, 400, WHITE, 0.5 - 0.5 * math.cos(t * speed), glow=0.8)
        text(cr, f'x{n}', W / 2, GROUND - 450, 220, GOLD, 1, outline=12, glow=16, scale=1 + 0.2 * (1 - ease(t, ws(93 if n == 10 else 95) if n > 1 else P(11), 0.2)))
    elif k in (12, 13):
        stick(cr, hx, GROUND, 300, GOLD if k == 13 else WHITE, t, arms=(25, 25), glow=1.0)
        if k == 12 and t > ws(101):
            text(cr, 'RULE:', W / 2, GROUND - 640, 80, WHITE, ease(t, ws(103), 0.2), fam='DejaVu Sans Mono', bold=True)
        if k == 13:
            text(cr, 'RULE:', W / 2, GROUND - 640, 80, WHITE, 1, fam='DejaVu Sans Mono', bold=True)
            s = min(1.12, spring(t, P(13)))
            text(cr, 'NEVER ZERO', W / 2, GROUND - 500, 150, GOLD, 1, outline=10, glow=20, scale=0.4 + 0.6 * s)
    elif k == 14:
        # 365-dot chain filling gold; crowd at zero
        fill = clamp((t - ws(117)) / (ws(125) - ws(117) + 0.3))
        n = int(fill * 365)
        for i in range(365):
            r_, c_ = divmod(i, 19)
            x = 90 + c_ * 47; y = 640 + r_ * 31
            on = i < n
            cr.arc(x, y, 11 if on else 8, 0, 2 * math.pi)
            cr.set_source_rgba(*(GOLD if on else DIM), 1); cr.fill()
        text(cr, f'{n} DAYS', W / 2, 1290, 90, GOLD, ease(t, ws(117), 0.2), outline=8)
        if t < ws(117) + 0.5:
            text(cr, 'THE 100/DAY GUYS: 0', W / 2, 1290, 56, RED, 1 - ease(t, ws(117), 0.3), outline=6)
        pushup(cr, hx, GROUND + 160, 220, WHITE, 0.5 - 0.5 * math.cos(t * 5), glow=0.6)
    elif k == 15:
        # GOAL boulder smashed by bad-day lightning
        hit = t > ws(131)
        if not hit:
            cr.arc(W / 2, GROUND - 260, 260, 0, 2 * math.pi); cr.set_source_rgba(0.3, 0.3, 0.32, 1); cr.fill()
            text(cr, 'HUGE GOAL', W / 2, GROUND - 260, 70, WHITE, 1)
        else:
            rnd = random.Random(2)
            for j in range(9):
                kk = ease(t, ws(131), 0.6)
                ang = rnd.uniform(0, math.pi * 2); dist = 260 * kk
                cr.arc(W / 2 + math.cos(ang) * dist, GROUND - 200 + math.sin(ang) * dist * 0.5 + kk * 120, rnd.uniform(40, 90), 0, 2 * math.pi)
                cr.set_source_rgba(0.3, 0.3, 0.32, 1); cr.fill()
            if t < ws(131) + 0.25:
                cr.set_source_rgba(1, 1, 1, 0.5); cr.paint()
        if t > ws(127) - 0.1:
            # lightning bolt
            a = 1 if t < ws(131) + 0.5 else 0.3
            pts = [(560, 520), (500, 760), (580, 760), (510, 1000)]
            cr.move_to(*pts[0])
            for p in pts[1:]: cr.line_to(*p)
            cr.set_source_rgba(1, 0.9, 0.3, a); cr.set_line_width(18); cr.stroke()
            text(cr, 'BAD DAY', 760, 620, 60, RED, a, outline=6)
        if t > ws(136):
            text(cr, 'TOO BIG', W / 2, GROUND - 640, 110, RED, 1, outline=8, scale=0.5 + 0.5 * min(1.1, spring(t, ws(136))))
    elif k == 16:
        for i, (s_, wi) in enumerate((('1 PAGE', 142), ('1 EMAIL', 144), ('1 PUSH-UP', 146))):
            if t < ws(wi) - 0.05: continue
            s = min(1.12, spring(t, ws(wi) - 0.05))
            y = 720 + i * 210
            cr.save(); cr.translate(W / 2, y); cr.scale(max(s, 0.02), max(s, 0.02))
            cr.rectangle(-380, -85, 760, 170); cr.set_source_rgba(0.1, 0.1, 0.11, 1); cr.fill_preserve()
            cr.set_source_rgba(*GOLD, 1); cr.set_line_width(5); cr.stroke(); cr.restore()
            text(cr, s_, W / 2, y, 100, GOLD if i == 2 else WHITE, 1, scale=s)
        if t < ws(142):
            text(cr, 'SHRINK IT', W / 2, 900, 140, WHITE, 1, outline=10, scale=0.5 + 0.5 * min(1.1, spring(t, ws(140))))
    elif k == 17:
        # comment CTA
        s = min(1.1, spring(t, P(17)))
        cr.save(); cr.translate(W / 2, 800); cr.scale(max(s, 0.02), max(s, 0.02))
        cr.rectangle(-420, -110, 840, 220); cr.set_source_rgba(0.13, 0.13, 0.15, 1); cr.fill_preserve()
        cr.set_source_rgba(1, 1, 1, 0.5); cr.set_line_width(3); cr.stroke()
        cr.arc(-330, 0, 50, 0, 2 * math.pi); cr.set_source_rgba(0.4, 0.4, 0.45, 1); cr.fill()
        n = int(clamp((t - P(17) - 0.3) / 0.3) * 1)
        text(cr, 'Add a comment...' if n == 0 else '1', -240, 0, 60 if n else 44, GOLD if n else GRAY, 1, fam='DejaVu Sans', bold=True, anchor='l')
        cr.restore()
        arrow_y = 1000 + 20 * math.sin(t * 9)
        cr.move_to(W / 2, arrow_y); cr.line_to(W / 2, arrow_y + 110); cr.set_source_rgba(*RED, 1); cr.set_line_width(16); cr.stroke()
        drop = t > ws(153)
        if drop:
            pushup(cr, hx, GROUND, 380, WHITE, 0.5 - 0.5 * math.cos((t - ws(153)) * 6), glow=0.8)
        else:
            stick(cr, hx, GROUND, 300, WHITE, t, arms=(25, 25), glow=0.5)
    else:
        reps = (t - P(18)) * 2.2
        pushup(cr, hx, GROUND, 380, WHITE, 0.5 - 0.5 * math.cos(reps * 2 * math.pi), glow=0.8)
        label(cr, '1 / DAY', hx, GROUND - 230, GOLD, 1, 40)

def cover(cr, t):
    k = ease(t, 1.1, 0.4)
    if k >= 1: return False
    a = 1 - k
    cr.set_source_rgba(0, 0, 0, 0.55 * a); cr.rectangle(0, 140, W, 600); cr.fill()
    text(cr, '1 PUSH-UP', W / 2, 300, 190, WHITE, a, outline=10, scale=1 + 0.03 * math.sin(t * 8))
    text(cr, 'A DAY?', W / 2, 500, 200, GOLD, a, outline=10, glow=18, scale=1 + 0.03 * math.sin(t * 8 + 1))
    text(cr, 'he beat all of them', W / 2, 660, 50, WHITE, a, fam='DejaVu Sans', bold=True)
    ax, ay = 760, 880 + 18 * math.sin(t * 9)
    cr.move_to(ax, ay); cr.line_to(ax - 90, ay + 250); cr.set_source_rgba(*RED, a); cr.set_line_width(16); cr.stroke()
    cr.move_to(ax - 120, ay + 200); cr.line_to(ax - 100, ay + 280); cr.line_to(ax - 50, ay + 220); cr.close_path(); cr.fill()
    return True

def frame(t):
    sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); cr = cairo.Context(sf)
    k = phrase_at(t)
    # punch-zoom on each phrase start
    z = 1 + 0.035 * (1 - ease(t, P(k), 0.35))
    cr.save(); cr.translate(W / 2, H / 2); cr.scale(z, z); cr.translate(-W / 2, -H / 2)
    scene(cr, t); cr.restore()
    if not cover(cr, t):
        captions(cr, t)
    # streak HUD (kept from improve.md #2) once the hero starts
    if t > P(5):
        d = 1 if t < P(11) else (lerp(1, 120, clamp((t - P(11)) / (P(14) - P(11)))) if t < P(14) else min(365, lerp(120, 365, clamp((t - ws(117)) / 2.5))))
        text(cr, f'STREAK: {int(d)}', 40, 110, 46, GOLD, 1, fam='DejaVu Sans Mono', bold=True, anchor='l')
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
