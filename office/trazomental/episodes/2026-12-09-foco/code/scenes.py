# TRAZOMENTAL 9 Dec 2026 — "Nadie se fijó en su camiseta" (efecto foco · Gilovich et al., Cornell 2000)
# Format: real story -> "esto tiene nombre: efecto foco" -> "y tú lo haces" -> comment/follow/share. Glow-noir engine.
# Improvement focus: captions word-by-word synced to REAL ElevenLabs/Scribe word timings (current word slams in, earlier words dim).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'engine.py')).read())

KEY.update({'camiseta', 'vergonzosa', 'nadie', 'fijó', 'cornell', 'psicólogos', 'enorme', 'cantante', 'sala', 'compañeros',
            'cuánta', 'doble', 'verdad', 'foco', 'efecto', 'fallo', 'grano', 'frase', 'mano', 'vídeo', 'gimnasio',
            'incómoda', 'liberadora', 'tanto', 'propia', 'ridículo', 'hoy', 'semana', 'mirando', 'comentarios', 'sígueme',
            'envíaselo', 'pensar', 'fijaron', 'mil'})
build_caps()

# ---------- improved captions: word-by-word with real timings ----------
def captions(cr, t):
    if t < CAP_FROM: return
    k = max([i for i, c in enumerate(CAP) if c['start'] - 0.06 <= t] or [-1])
    if k < 0: return
    c = CAP[k]; nxt = CAP[k + 1]['start'] if k + 1 < len(CAP) else DUR + 1
    if t > c['end'] + 0.6 and t < nxt - 0.06: return
    items = [(i, WORDS[i]['w'].strip('"“”').upper(), norm(WORDS[i]['w']) in KEY) for i in range(c['w0'], c['w1'] + 1)]
    size = 80; font(cr, size, 'Inter', True)
    wds = [cr.text_extents(s).x_advance * 1.08 + 30 for _, s, _ in items]; tw = sum(wds) - 30
    sc = min(1.0, 960 / max(1, tw)); x = 540 - tw * sc / 2
    cur = max([i for i, _, _ in items if WORDS[i]['s'] - 0.05 <= t] or [items[0][0]])
    for (i, s, key), wd in zip(items, wds):
        st = WORDS[i]['s'] - 0.05
        if t >= st:
            is_cur = i == cur
            pop = spring(t, st, 12, 18)
            s_w = sc * ((0.78 + 0.3 * pop) if is_cur else 1.0)
            col = RED if key else WHITE
            a = 1.0 if is_cur else 0.62
            cx = x + (wd - 30) * sc / 2
            if is_cur:   # dark plate behind the live word for punch
                font(cr, size, 'Inter', True); ww = cr.text_extents(s).width * s_w
                rrect(cr, cx - ww / 2 - 16, CAP_Y - 58 * s_w, ww + 32, 116 * s_w, 18); fill(cr, (0.02, 0.02, 0.03), 0.55)
            text(cr, s, cx, CAP_Y, size, col, a, 'Inter', True, scale=s_w)
        x += wd * sc

BASE = 1240
SHIRT = (0.88, 0.13, 0.17)

def tee_figure(cr, x, base, h, a=1.0, col=WHITE, print_a=1.0, lean=0.0, sy=1.0, bounce=0.0):
    """Protagonist with the embarrassing T-shirt: a big cartoon face printed on the torso (generic, invented)."""
    if a <= 0.01: return
    cr.save(); cr.translate(0, -bounce)
    figure(cr, x, base, h, col, a, lean=lean, sy=sy)
    if print_a > 0.01:
        cr.save(); cr.translate(x, base); cr.rotate(lean); cr.scale(1, sy)
        r = h * 0.12; cy = -h * 0.3
        cr.new_path(); cr.arc(-r * 0.75, cy - r * 0.75, r * 0.55, 0, 2 * math.pi); fill(cr, (0.15, 0.15, 0.17), a * print_a)   # hair puffs
        cr.new_path(); cr.arc(r * 0.75, cy - r * 0.75, r * 0.55, 0, 2 * math.pi); fill(cr, (0.15, 0.15, 0.17), a * print_a)
        cr.new_path(); cr.arc(0, cy - r * 0.95, r * 0.6, 0, 2 * math.pi); fill(cr, (0.15, 0.15, 0.17), a * print_a)
        cr.new_path(); cr.arc(0, cy, r, 0, 2 * math.pi); fill(cr, SHIRT, a * print_a)
        for ex in (-0.38, 0.38):
            cr.new_path(); cr.arc(ex * r, cy - r * 0.2, r * 0.14, 0, 2 * math.pi); fill(cr, DARK, a * print_a)
        cr.new_path(); cr.arc(0, cy + r * 0.1, r * 0.5, 0.15 * math.pi, 0.85 * math.pi); stroke(cr, DARK, a * print_a, r * 0.13)
        cr.restore()
    cr.restore()

def crowd(cr, n, y, h, a=1.0, t=0.0, away=0.0, x0=120, x1=960, col=GRAY, lights=0.0):
    pos = []
    for k in range(n):
        x = lerp(x0, x1, k / max(1, n - 1)); hh = h * (0.92 + 0.08 * ((k * 37) % 5) / 4)
        lean = (0.18 if k % 2 else -0.18) * away
        if lights > 0.01:
            spot(cr, x, y, hh * 0.75, a * lights * 0.6, top=y - hh * 1.6)
        figure(cr, x, y, hh, col, a, lean=lean)
        pos.append((x, y - hh * 0.62 - hh * 0.17))
    return pos

def spot(cr, x, base, w, a=1.0, top=0):
    if a <= 0.01: return
    pat = cairo.LinearGradient(0, top, 0, base)
    pat.add_color_stop_rgba(0, 1, 1, 0.95, 0.0); pat.add_color_stop_rgba(1, 1, 1, 0.95, 0.22 * a)
    cr.new_path(); cr.move_to(x - w * 0.12, top); cr.line_to(x + w * 0.12, top); cr.line_to(x + w, base); cr.line_to(x - w, base); cr.close_path()
    cr.set_source(pat); cr.fill()
    cr.save(); cr.translate(x, base); cr.scale(1, 0.16); cr.new_path(); cr.arc(0, 0, w, 0, 2 * math.pi); cr.restore(); fill(cr, (1, 1, 0.95), 0.14 * a)

def sightlines(cr, pts, tx, ty, a=1.0, t=0.0):
    if a <= 0.01: return
    for k, (x, y) in enumerate(pts):
        cr.new_path(); cr.move_to(x, y); cr.line_to(tx, ty); cr.set_dash([14, 12], -t * 60); cr.set_source_rgba(*RED, a * 0.7); cr.set_line_width(3); cr.stroke(); cr.set_dash([])
        cr.new_path(); cr.arc(x, y, 7, 0, 2 * math.pi); fill(cr, RED, a)

def tagbox(cr, s_, bx, by, a, sc=1.0, col=RED, size=34, strike=0.0):
    if a <= 0.01: return
    font(cr, size, 'DejaVu Sans Mono', True); tw = cr.text_extents(s_).x_advance
    bx = clamp(bx, tw / 2 + 60, 1080 - tw / 2 - 60)
    cr.save(); cr.translate(bx, by); cr.scale(sc, sc)
    rrect(cr, -tw / 2 - 24, -38, tw + 48, 76, 14); fill(cr, (0.05, 0.05, 0.06), a); rrect(cr, -tw / 2 - 24, -38, tw + 48, 76, 14); stroke(cr, col, a, 3)
    text(cr, s_, 0, 0, size, WHITE, a, 'DejaVu Sans Mono', True)
    if strike > 0:
        cr.new_path(); cr.move_to(-tw / 2 - 30, 6); cr.line_to(-tw / 2 - 30 + (tw + 60) * strike, -6); stroke(cr, RED, a, 9)
    cr.restore()

def floor(cr, y=BASE, a=1.0):
    cr.new_path(); cr.move_to(60, y + 2); cr.line_to(1020, y + 2); stroke(cr, (0.3, 0.3, 0.32), a, 2, [6, 6])

# ---------------- scenes ----------------
def cover(cr, t, titles=True, k=1.0):
    pts = crowd(cr, 6, BASE, 230, 1, t, away=1.0)
    spot(cr, 540, BASE - 10, 260, 1.0, top=520)
    tee_figure(cr, 540, BASE - 10, 470, 1)
    floor(cr)
    if titles and k > 0.01:
        text(cr, 'NADIE', 540, 300, 170, WHITE, k, 'Anton', False)
        text(cr, 'SE FIJÓ', 540, 470, 150, RED, k, 'Anton', False)
        arrow(cr, 830, 640, 640, 1040 - 60, RED, k, 14, 48)

def S0(cr, t):
    cover(cr, t, True, 1 - ease(t, 1.3, 0.25))
    a = ease(t, 1.35, 0.3); label(cr, 'EXPERIMENTO REAL', 262, a, red_word='REAL'); ecg(cr, t, 150, a)

def S1(cr, t):   # Cornell, 2000
    t0 = P[1]
    a = ease(t, t0, 0.3)
    # simple university building
    cr.save(); cr.translate(540, 1120)
    cr.new_path(); cr.move_to(-330, -360); cr.line_to(0, -520); cr.line_to(330, -360); cr.close_path(); fill(cr, WHITE, a)
    rrect(cr, -340, -360, 680, 40, 6); fill(cr, WHITE, a)
    for kx in range(5):
        x = -260 + kx * 130
        rrect(cr, x - 26, -310, 52, 300, 8); fill(cr, WHITE, a * ease(t, t0 + 0.08 * kx, 0.25))
    rrect(cr, -370, -10, 740, 40, 6); fill(cr, WHITE, a)
    cr.restore()
    text(cr, '2000', 540, 470, 170 * (0.85 + 0.15 * spring(t, ws(18) - 0.1, 9, 13)), RED, ease(t, ws(18) - 0.1, 0.2), 'Anton', False)
    label(cr, 'UNIVERSIDAD DE CORNELL', 262, a, red_word='CORNELL'); ecg(cr, t, 150)

def S2(cr, t):   # psychologists put the shirt on a student
    t0 = P[2]; on = ws(29) - 0.1
    for k, x in enumerate((210, 870)):
        figure(cr, x, BASE, 300, GRAY, ease(t, ws(22) - 0.2 + 0.1 * k, 0.3), glasses=True)
    pa = ease(t, on, 0.25)
    tee_figure(cr, 540, BASE, 440, 1, print_a=pa, sy=1 + 0.06 * pulse(t, on, 0.35))
    if t > ws(33) - 0.1:
        sc = 1 + 0.25 * pulse(t, ws(33) - 0.1, 0.4)
        cr.new_path(); cr.arc(540, BASE - 440 * 0.3, 440 * 0.12 * 1.6 * sc, 0, 2 * math.pi); stroke(cr, RED, ease(t, ws(33) - 0.1, 0.2), 6, [14, 10])
    tagbox(cr, 'CANTANTE PASADO DE MODA', 540, 560, ease(t, ws(36) - 0.15, 0.2), 0.8 + 0.2 * spring(t, ws(36) - 0.15, 10, 14), RED, 32)
    floor(cr)
    label(cr, 'LA CAMISETA', 262, ease(t, t0, 0.3), red_word='CAMISETA'); ecg(cr, t, 150)

def S3(cr, t):   # walks into a room full of classmates
    t0 = P[3]
    crowd(cr, 6, BASE, 220, ease(t, ws(46) - 0.2, 0.3), t, x0=440, x1=1010)
    # door on the left
    rrect(cr, 40, BASE - 420, 180, 420, 8); stroke(cr, WHITE, 0.6, 4)
    x = lerp(130, 260, ease(t, ws(43) - 0.1, 0.9))
    tee_figure(cr, x, BASE, 360, 1, bounce=8 * abs(math.sin(t * 7)) * (1 - ease(t, ws(43) + 0.8, 0.2)))
    floor(cr)
    label(cr, 'UNA SALA LLENA', 262, ease(t, t0, 0.3), red_word='LLENA'); ecg(cr, t, 150, fast=True)

def S4(cr, t):   # how many do you think noticed?
    t0 = P[4]; q = ws(54) - 0.1
    tee_figure(cr, 380, BASE, 400, 1)
    a = ease(t, q, 0.25)
    # thought bubble
    for k, (bx, by, r) in enumerate(((470, 800, 16), (510, 740, 26))):
        cr.new_path(); cr.arc(bx, by, r, 0, 2 * math.pi); fill(cr, WHITE, a)
    cr.save(); cr.translate(700, 560); cr.scale(1, 0.72); cr.new_path(); cr.arc(0, 0, 250, 0, 2 * math.pi); cr.restore(); fill(cr, (0.06, 0.06, 0.07), a)
    cr.save(); cr.translate(700, 560); cr.scale(1, 0.72); cr.new_path(); cr.arc(0, 0, 250, 0, 2 * math.pi); cr.restore(); stroke(cr, WHITE, a, 5)
    text(cr, '¿CUÁNTOS', 700, 520, 74, WHITE, a, 'Anton', False)
    text(cr, 'SE FIJARON?', 700, 610, 74, RED, a, 'Anton', False)
    floor(cr)
    label(cr, 'AL SALIR', 262, ease(t, t0, 0.3)); ecg(cr, t, 150)

def S5(cr, t):   # his answer: double
    t0 = P[5]; g = ease(t, ws(67) - 0.15, 0.8); g2 = ease(t, ws(72) - 0.15, 0.6)
    base = 1150; Hb = 560
    for x, hh, lab, col, gg in ((330, Hb, 'ÉL CREÍA', RED, g), (750, Hb / 2, 'REALIDAD', WHITE, g2)):
        rrect(cr, x - 120, base - hh * gg, 240, max(1, hh * gg), 16); fill(cr, col, 0.95)
        text(cr, lab, x, base + 60, 36, col, ease(t, t0 + (0 if col == RED else 1.2), 0.3), 'DejaVu Sans Mono', True, spacing=3)
    if g > 0.98:
        text(cr, '×2', 330, base - Hb - 80, 110, RED, ease(t, ws(67) + 0.6, 0.2), 'Anton', False)
    cr.new_path(); cr.move_to(150, base); cr.line_to(930, base); stroke(cr, GRAY, 1, 3)
    label(cr, 'SU RESPUESTA', 262, ease(t, t0, 0.3), red_word='RESPUESTA'); ecg(cr, t, 150)

def S6(cr, t):   # "El doble."
    t0 = P[6]
    pat = cairo.RadialGradient(540, 760, 10, 540, 760, 460); pat.add_color_stop_rgba(0, 1, 0.2, 0.2, 0.14); pat.add_color_stop_rgba(1, 1, 1, 1, 0)
    cr.set_source(pat); cr.paint()
    text(cr, '×2', 540, 780, 560 * (0.85 + 0.15 * spring(t, ws(76) - 0.1, 9, 13)), RED, ease(t, ws(76) - 0.1, 0.15), 'Anton', False)
    label(cr, 'EL DOBLE', 262, ease(t, t0, 0.3), red_word='DOBLE')

def S7(cr, t):   # it has a name: spotlight effect
    t0 = P[7]; nm = ws(81) - 0.1
    spot(cr, 540, BASE - 10, 300, ease(t, nm, 0.2), top=560)
    tee_figure(cr, 540, BASE - 10, 420, 1)
    floor(cr)
    text(cr, 'EFECTO', 540, 380, 130, WHITE, ease(t, nm, 0.2), 'Anton', False)
    text(cr, 'FOCO', 540, 520, 170 * (0.85 + 0.15 * spring(t, ws(82) - 0.1, 9, 13)), RED, ease(t, ws(82) - 0.1, 0.15), 'Anton', False)
    label(cr, 'ESTO TIENE NOMBRE', 262, ease(t, t0, 0.3), red_word='NOMBRE', box=True, underline=ease(t, t0 + 0.3, 0.8))

TAGS8 = [('FALLO', 96, 230, 620), ('GRANO', 98, 850, 560), ('FRASE MAL', 100, 540, 440)]
def S8(cr, t):   # you think you live under a spotlight
    t0 = P[8]
    pts = crowd(cr, 6, BASE, 200, 1, t, x0=110, x1=970)
    spot(cr, 540, BASE - 10, 230, 1, top=480)
    tee_figure(cr, 540, BASE - 10, 380, 1, sy=1 - 0.06 * ease(t, ws(92), 2.0))
    sightlines(cr, [(x, y) for x, y in pts], 540, BASE - 250, ease(t, ws(93) - 0.1, 0.3), t)
    floor(cr)
    for s_, wi, bx, by in TAGS8:
        tagbox(cr, s_, bx, by, ease(t, ws(wi) - 0.12, 0.18), 0.7 + 0.3 * spring(t, ws(wi) - 0.12, 10, 14))
    label(cr, 'BAJO UN FOCO', 262, ease(t, t0, 0.3), red_word='FOCO'); ecg(cr, t, 150, fast=True)

TAGS9 = [('LEVANTAR LA MANO', 108, 520), ('SUBIR ESE VÍDEO', 112, 680), ('GIMNASIO DÍA 1', 116, 840)]
def S9(cr, t):   # so you don't raise your hand, post the video, go to the gym
    t0 = P[9]
    spot(cr, 540, BASE - 10, 200, 1, top=900)
    tee_figure(cr, 540, BASE - 10, 300, 1, sy=0.92)
    floor(cr)
    for s_, wi, by in TAGS9:
        st = ws(wi) - 0.12
        tagbox(cr, s_, 540, by, ease(t, st, 0.18), 0.75 + 0.25 * spring(t, st, 10, 14), RED, 36, strike=ease(t, st + 0.35, 0.25))
    label(cr, 'Y POR ESO', 262, ease(t, t0, 0.3)); ecg(cr, t, 150, fast=True)

def S10(cr, t):  # truth: nobody watches you that much
    t0 = P[10]; off = ws(133) - 0.1
    pts = crowd(cr, 6, BASE, 200, 1, t, away=ease(t, off, 0.4), x0=110, x1=970)
    spot(cr, 540, BASE - 10, 230, 1 - 0.85 * ease(t, off, 0.3), top=480)
    tee_figure(cr, 540, BASE - 10, 380, 1)
    sightlines(cr, pts, 540, BASE - 250, 1 - ease(t, t0 + 0.2, 0.8), t)
    floor(cr)
    a = ease(t, ws(127) - 0.1, 0.2)
    text(cr, 'INCÓMODA', 540, 440, 84, GRAY, a * (1 - ease(t, ws(129) - 0.1, 0.3)), 'Anton', False)
    text(cr, 'LIBERADORA', 540, 440, 100, WHITE, ease(t, ws(129) - 0.1, 0.2) * (1 - ease(t, off, 0.2)), 'Anton', False)
    if t > off:
        text(cr, 'NADIE TE MIRA', 540, 420, 110, WHITE, ease(t, off, 0.15), 'Anton', False)
        text(cr, 'TANTO', 540, 560, 150 * (0.85 + 0.15 * spring(t, ws(136) - 0.1, 9, 13)), RED, ease(t, ws(136) - 0.1, 0.15), 'Anton', False)
    label(cr, 'LA VERDAD', 262, ease(t, t0, 0.3), red_word='VERDAD'); ecg(cr, t, 150)

def S11(cr, t):  # everyone is busy worrying about their own shirt
    t0 = P[11]; li = ease(t, ws(139) - 0.1, 0.8)
    crowd(cr, 5, BASE, 260, 1, t, x0=140, x1=940, col=(0.6, 0.6, 0.62), lights=li)
    for k, x in enumerate(np.linspace(140, 940, 5)):
        a = ease(t, ws(141) - 0.15 + 0.08 * k, 0.2)
        if a > 0:
            cr.new_path(); cr.arc(x, BASE - 260 * 0.3, 26, 0, 2 * math.pi); fill(cr, RED, a)
            text(cr, '?', x, BASE - 260 * 1.15 - 30 * a, 60, RED, a, 'Anton', False)
    floor(cr)
    text(cr, 'SU PROPIA', 540, 440, 100, WHITE, ease(t, ws(143) - 0.1, 0.2), 'Anton', False)
    text(cr, 'CAMISETA', 540, 570, 120, RED, ease(t, ws(145) - 0.1, 0.2), 'Anton', False)
    label(cr, 'TODOS', 262, ease(t, t0, 0.3)); ecg(cr, t, 150)

def S12(cr, t):  # make a fool of yourself, today; in a week, almost nobody remembers
    t0 = P[12]; hz = ws(151) - 0.1; wk = ws(153) - 0.1
    j = abs(math.sin((t - t0) * 6.5)) * 90 * (1 - ease(t, wk, 0.3))
    tee_figure(cr, 540, BASE, 400, 1, lean=0.25 * math.sin((t - t0) * 6.5) * (1 - ease(t, wk, 0.3)), bounce=j)
    floor(cr)
    if t < hz:
        text(cr, 'HAZ EL', 540, 400, 100, WHITE, ease(t, ws(148) - 0.1, 0.2), 'Anton', False)
        text(cr, 'RIDÍCULO', 540, 530, 140, RED, ease(t, ws(150) - 0.1, 0.15), 'Anton', False)
    elif t < wk:
        text(cr, 'HOY', 540, 480, 230 * (0.85 + 0.15 * spring(t, ws(152) - 0.1, 9, 13)), RED, ease(t, ws(152) - 0.1, 0.15), 'Anton', False)
    else:
        # calendar: 7 days flip, then the memory fades
        a = ease(t, wk, 0.2)
        rrect(cr, 340, 330, 400, 380, 26); fill(cr, (0.06, 0.06, 0.07), a); rrect(cr, 340, 330, 400, 380, 26); stroke(cr, WHITE, a, 4)
        rrect(cr, 340, 330, 400, 90, 26); fill(cr, RED, a)
        d = 1 + int(clamp((t - wk) / 1.1) * 6)
        text(cr, f'DÍA {d}', 540, 375, 46, WHITE, a, 'DejaVu Sans Mono', True)
        text(cr, '?' if t > ws(157) - 0.1 else str(d), 540, 560, 200, RED if t > ws(157) - 0.1 else WHITE, a, 'Anton', False)
    label(cr, 'ASÍ QUE', 262, ease(t, t0, 0.3)); ecg(cr, t, 150, fast=t < wk)

def S13(cr, t):  # comment trigger + follow
    t0 = P[13]; a = ease(t, t0, 0.3); sc = 0.85 + 0.15 * spring(t, t0, 9, 13)
    cr.save(); cr.translate(540, 680); cr.scale(sc, sc)
    rrect(cr, -440, -190, 880, 380, 30); fill(cr, (0.06, 0.06, 0.07), a); rrect(cr, -440, -190, 880, 380, 30); stroke(cr, WHITE, a * 0.8, 3)
    cr.new_path(); cr.arc(-360, -110, 38, 0, 2 * math.pi); fill(cr, WHITE, a)
    text(cr, '@tú', -300, -110, 38, (0.7, 0.7, 0.7), a, 'DejaVu Sans Mono', True, anchor='l')
    text(cr, '¿QUÉ HARÍAS SI', 0, -15, 68, WHITE, a, 'Anton', False)
    text(cr, 'NADIE MIRARA?', 0, 80, 68, RED, a, 'Anton', False)
    for k in range(3):
        cr.new_path(); cr.arc(300 + k * 34, -110, 9, 0, 2 * math.pi); fill(cr, WHITE, a * (0.3 + 0.7 * (math.sin(t * 8 - k) > 0)))
    cr.restore()
    fa = ease(t, ws(174) - 0.1, 0.25)
    if fa > 0:
        s = 0.8 + 0.2 * spring(t, ws(174) - 0.1, 9, 13)
        cr.save(); cr.translate(540, 1080); cr.scale(s, s)
        rrect(cr, -210, -50, 420, 100, 50); fill(cr, RED, fa); text(cr, 'SEGUIR', 0, 2, 52, WHITE, fa, 'Anton', False)
        cr.restore()
    label(cr, 'COMENTA', 262, a)

def S14(cr, t):  # share
    t0 = P[14]; a = ease(t, t0, 0.3)
    cr.save(); cr.translate(540, 560); s = 1 + 0.05 * math.sin(t * 5); cr.scale(s * 0.8, s * 0.8)
    cr.new_path(); cr.move_to(-200, 160); cr.curve_to(-200, -40, -60, -120, 120, -120)
    cr.set_line_cap(cairo.LINE_CAP_ROUND); stroke(cr, WHITE, a, 70)
    cr.new_path(); cr.move_to(110, -230); cr.line_to(260, -120); cr.line_to(110, -10); cr.close_path(); fill(cr, WHITE, a)
    cr.restore()
    figure(cr, 330, BASE, 300, GRAY, a)
    qa = ease(t, ws(192) - 0.1, 0.2)
    if qa > 0:
        rrect(cr, 430, 860, 560, 170, 30); fill(cr, (0.12, 0.12, 0.13), qa)
        cr.new_path(); cr.move_to(470, 1000); cr.line_to(400, 1080); cr.line_to(540, 1020); cr.close_path(); fill(cr, (0.12, 0.12, 0.13), qa)
        text(cr, '¿Y QUÉ VAN', 710, 910, 54, WHITE, qa, 'Anton', False)
        text(cr, 'A PENSAR?', 710, 975, 54, RED, qa, 'Anton', False)
    floor(cr)
    label(cr, 'ENVÍASELO', 262, a, red_word='ENVÍASELO')

def SLOOP(cr, t): cover(cr, t, False)

SCENES[:] = [(0, S0)] + [(P[i] - 0.12, f) for i, f in enumerate([None, S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14]) if i] + [(DUR - 0.03, SLOOP)]
FLASH[:] = [(ws(67) - 0.1, 0.6, 0.6), (ws(76) - 0.1, 0.8, 1.0), (ws(82) - 0.1, 0.7, 0.8), (ws(133) - 0.1, 0.8, 0.9), (ws(152) - 0.1, 0.6, 0.7)]
SHAKE[:] = [(0, 0.35, 14), (ws(76) - 0.1, 0.45, 20), (ws(136) - 0.1, 0.4, 14)]
if __name__ == '__main__': main()
