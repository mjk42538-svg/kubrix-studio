# TRAZOMENTAL 7 Dec 2026 — "Lo dejaba A MEDIAS" (efecto Zeigarnik / Hemingway)
# Improvement focus (improve.md option b, retention): a "TAREA COMPLETADA" progress HUD that runs the whole video and freezes
# at 99 % on the last (cut-off) line, plus the open loop planted at 0 s ("a propósito") paid off by ending mid-sentence.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'engine.py')).read())

KEY.update({'hemingway', 'mejor', 'propósito', 'zeigarnik', 'camarero', 'berlín', 'memoria', 'nada', 'pagaba', 'todo', 'olvidaba',
            'doble', 'medias', 'efecto', 'soporta', 'terminar', 'después', 'mano', 'tú', 'contrario', 'ganas', 'tiempo', 'perfecto',
            'nunca', 'línea', 'flexión', 'página', 'déjalo', 'paz', 'vuelvas', 'comentarios', 'sígueme', 'vídeo', 'porque'})
build_caps()

# ---------- props ----------
def typewriter(cr, cx, cy, s=1.0, a=1.0, lines=3, frac=0.55, t=0.0, cursor=True, page_shift=0.0):
    """Paper sheet + typewriter body. Last typed line stops at `frac` with a blinking red cursor."""
    if a <= 0.01: return
    cr.save(); cr.translate(cx, cy); cr.scale(s, s)
    # paper
    rrect(cr, -190, -420 + page_shift, 380, 430, 8); fill(cr, (0.82, 0.82, 0.8), a)
    for k in range(lines):
        y = -360 + page_shift + k * 52; L = 300 if k < lines - 1 else 300 * frac
        cr.new_path(); cr.move_to(-150, y); cr.line_to(-150 + L, y); stroke(cr, (0.02, 0.02, 0.03), a, 12)
        if k == lines - 1 and cursor and (math.sin(t * 9) > -0.2):
            rrect(cr, -150 + L + 10, y - 24, 18, 48, 3); fill(cr, RED, a)
    # body
    rrect(cr, -300, -40, 600, 70, 20); fill(cr, (0.75, 0.75, 0.76), a)        # platen
    cr.new_path(); cr.move_to(-280, 30); cr.line_to(280, 30); cr.line_to(330, 240); cr.line_to(-330, 240); cr.close_path(); fill(cr, WHITE, a)
    for r in range(3):                                                          # keys
        for c in range(9 - r):
            kx = -230 + r * 26 + c * 56; ky = 90 + r * 50
            cr.new_path(); cr.arc(kx, ky, 17, 0, 2 * math.pi); fill(cr, DARK, a)
    cr.restore()

def slip(cr, x, y, txt, a=1.0, sc=1.0, col=WHITE, border=GRAY):
    if a <= 0.01: return
    font(cr, 32, 'DejaVu Sans Mono', True); tw = cr.text_extents(txt).x_advance
    cr.save(); cr.translate(x, y); cr.scale(sc, sc)
    rrect(cr, -tw / 2 - 20, -32, tw + 40, 64, 10); fill(cr, (0.05, 0.05, 0.06), a * 0.95)
    rrect(cr, -tw / 2 - 20, -32, tw + 40, 64, 10); stroke(cr, border, a, 3)
    text(cr, txt, 0, 0, 32, col, a, 'DejaVu Sans Mono', True)
    cr.restore()

def tray_waiter(cr, x, base, h, a=1.0):
    figure(cr, x, base, h, WHITE, a)
    # bow tie + tray on a raised arm
    cr.new_path(); cr.move_to(x + h * 0.12, base - h * 0.5); cr.line_to(x + h * 0.32, base - h * 0.78); stroke(cr, WHITE, a, h * 0.05)
    cr.save(); cr.translate(x + h * 0.32, base - h * 0.8); cr.scale(1, 0.25); cr.new_path(); cr.arc(0, 0, h * 0.2, 0, 2 * math.pi); cr.restore(); fill(cr, (0.75, 0.75, 0.76), a)
    hy = base - h * 0.62
    cr.new_path(); cr.move_to(x - 16, hy - 10); cr.line_to(x + 16, hy + 10); cr.line_to(x + 16, hy - 10); cr.line_to(x - 16, hy + 10); cr.close_path(); fill(cr, RED, a)

def table(cr, x, base, a=1.0):
    cr.save(); cr.translate(x, base - 120); cr.scale(1, 0.22); cr.new_path(); cr.arc(0, 0, 110, 0, 2 * math.pi); cr.restore(); fill(cr, GRAY, a)
    cr.new_path(); cr.move_to(x, base - 115); cr.line_to(x, base); stroke(cr, GRAY, a, 10)

def ring(cr, cx, cy, r, gap, a=1.0, lw=34, col=RED, rot=0.0):
    """An open circle (the unfinished loop)."""
    cr.new_path(); cr.arc(cx, cy, r, rot + gap / 2 - math.pi / 2, rot - gap / 2 + 3 * math.pi / 2)
    cr.set_line_cap(cairo.LINE_CAP_ROUND); stroke(cr, col, a, lw)

def brain(cr, cx, cy, s, a=1.0):
    cr.save(); cr.translate(cx, cy); cr.scale(s, s)
    cr.new_path()
    for (bx, by, br) in [(-80, -40, 90), (10, -80, 95), (95, -30, 85), (60, 50, 80), (-50, 55, 80), (-110, 20, 60)]:
        cr.new_sub_path(); cr.arc(bx, by, br, 0, 2 * math.pi)
    fill(cr, WHITE, a * 0.12)
    for (bx, by, br) in [(-80, -40, 90), (10, -80, 95), (95, -30, 85), (60, 50, 80), (-50, 55, 80), (-110, 20, 60)]:
        cr.new_path(); cr.arc(bx, by, br, 0, 2 * math.pi); stroke(cr, WHITE, a * 0.75, 6)
    cr.restore()

def progress_hud(cr, t):
    """Improvement: task-progress HUD, runs the whole video, never reaches 100 %."""
    a = ease(t, 1.3, 0.3)
    if a <= 0.01: return
    end = P[17] + 1.0
    pct = 99 * clamp(t / end) ** 0.9
    x0, x1, y = 150, 930, 1450
    rrect(cr, x0, y - 9, x1 - x0, 18, 9); fill(cr, (0.16, 0.16, 0.18), a)
    w = (x1 - x0) * pct / 100
    if w > 18: rrect(cr, x0, y - 9, w, 18, 9); fill(cr, RED, a)
    text(cr, 'TAREA', x0, y - 36, 24, (0.55, 0.55, 0.57), a, 'DejaVu Sans Mono', True, anchor='l')
    text(cr, f'{int(pct)}%', x1, y - 36, 26, RED if pct > 98 else WHITE, a, 'DejaVu Sans Mono', True, anchor='r')

# ---------- scenes ----------
def S0(cr, t):   # cover: typewriter stopped mid-line
    typewriter(cr, 540, 1040 - 30 * ease(t, 0, 4), 1.0, 1, lines=5, frac=0.45, t=t)
    k = 1 - ease(t, 1.3, 0.25)
    if k > 0.01:
        text(cr, 'LO DEJABA', 540, 250, 150, WHITE, k, 'Anton', False)
        text(cr, 'A MEDIAS', 540, 420, 180, RED, k, 'Anton', False)
        bob = math.sin(t * 10) * 12
        arrow(cr, 940, 800 + bob, 610, 880, RED, k, 16, 56)
    a = ease(t, 1.35, 0.3)
    label(cr, 'ERNEST HEMINGWAY', 262, a, red_word='HEMINGWAY'); ecg(cr, t, 150, a)

ORDERS = ['CAFÉ', 'STRUDEL', 'CERVEZA', 'SOPA', 'TÉ', 'VINO', 'PAN', 'TARTA']
SLOTS = [(250, 470), (820, 470), (180, 640), (900, 640), (330, 340), (740, 340), (210, 820), (880, 820)]
def S1(cr, t):   # Berlin café, 1927
    t0 = P[1]
    for k, x in enumerate((180, 900)):
        table(cr, x, 1240, ease(t, t0 + 0.1 * k, 0.3))
        figure(cr, x + (60 if k == 0 else -60), 1240, 170, GRAY, ease(t, t0 + 0.15 * k, 0.3))
    tray_waiter(cr, lerp(-150, 540, ease(t, ws(20), 0.8)), 1240, 300)
    label(cr, 'BERLÍN · 1927', 262, ease(t, t0, 0.3))
    a2 = ease(t, ws(15), 0.3)
    if a2 > 0: text(cr, 'BLUMA ZEIGARNIK', 540, 380, 44, RED, a2, 'DejaVu Sans Mono', True, spacing=3)
    ecg(cr, t, 150)

def S2(cr, t):   # remembers every order, writes nothing
    t0 = P[2]
    tray_waiter(cr, 540, 1240, 300)
    for k, ((x, y), o) in enumerate(zip(SLOTS, ORDERS)):
        a = ease(t, t0 + 0.18 * k, 0.2)
        slip(cr, x + 8 * math.sin(t * 2 + k), y + 10 * math.cos(t * 1.7 + k), o, a, 0.7 + 0.3 * spring(t, t0 + 0.18 * k, 10, 14))
    na = ease(t, ws(30) - 0.1, 0.25)
    if na > 0:   # crossed notebook
        rrect(cr, 760, 1010, 150, 190, 10); stroke(cr, WHITE, na, 5)
        for k in range(4):
            cr.new_path(); cr.move_to(785, 1050 + k * 36); cr.line_to(885, 1050 + k * 36); stroke(cr, GRAY, na, 4)
        cr.new_path(); cr.move_to(740, 990); cr.line_to(930, 1220); stroke(cr, RED, na, 14)
    label(cr, 'DE MEMORIA', 262, ease(t, t0, 0.3), red_word='MEMORIA'); ecg(cr, t, 150)

def S3(cr, t):   # client pays -> everything forgotten
    t0 = P[3]; pay = ws(38) - 0.05
    tray_waiter(cr, 540, 1240, 300)
    for k, ((x, y), o) in enumerate(zip(SLOTS, ORDERS)):
        gone = ease(t, ws(40) + 0.07 * k, 0.18)
        slip(cr, x, y - 40 * gone, o, 1 - gone, 1 + 0.3 * gone)
    ca = ease(t, pay, 0.25)
    if ca > 0:
        cr.save(); cr.translate(860, 1060); cr.scale(0.6 + 0.4 * spring(t, pay, 10, 14), 0.6 + 0.4 * spring(t, pay, 10, 14))
        cr.new_path(); cr.arc(0, 0, 70, 0, 2 * math.pi); fill(cr, WHITE, ca)
        cr.new_path(); cr.arc(0, 0, 52, 0, 2 * math.pi); stroke(cr, DIM, ca, 5)
        text(cr, 'PAGADO', 0, 120, 40, RED, ca, 'DejaVu Sans Mono', True)
        cr.restore()
    fa = ease(t, ws(41) - 0.1, 0.3)
    if fa > 0: text(cr, '?', 540, 700, 220 * (0.8 + 0.2 * spring(t, ws(41) - 0.1, 9, 14)), RED, fa, 'Anton', False)
    label(cr, 'CUENTA PAGADA', 262, ease(t, t0, 0.3)); ecg(cr, t, 150, flat=t > ws(41))

def S4(cr, t):   # lab: unfinished remembered ~2x
    t0 = P[4]
    label(cr, 'EL EXPERIMENTO', 262, ease(t, t0, 0.3))
    base = 1180
    cr.new_path(); cr.move_to(170, base); cr.line_to(910, base); stroke(cr, GRAY, 1, 4)
    h1 = 300 * ease(t, ws(48), 0.6); h2 = 600 * ease(t, ws(51) - 0.1, 0.7)
    rrect(cr, 250, base - h1, 220, max(h1, 1), 12); fill(cr, (0.6, 0.6, 0.62), ease(t, ws(48), 0.2))
    rrect(cr, 610, base - h2, 220, max(h2, 1), 12); fill(cr, RED, ease(t, ws(51) - 0.1, 0.2))
    text(cr, 'TERMINADAS', 360, base + 50, 32, WHITE, ease(t, ws(48), 0.3), 'DejaVu Sans Mono', True)
    text(cr, 'A MEDIAS', 720, base + 50, 32, RED, ease(t, ws(51), 0.3), 'DejaVu Sans Mono', True)
    da = ease(t, ws(51), 0.3)
    if da > 0: text(cr, 'x2', 720, base - h2 - 80, 110 * (0.8 + 0.2 * spring(t, ws(51), 9, 14)), WHITE, da, 'Anton', False)
    ecg(cr, t, 150, fast=t > ws(51))

def S5(cr, t):   # the name
    t0 = P[6]
    label(cr, 'EL EFECTO ZEIGARNIK', 262, ease(t, t0, 0.25), red_word='ZEIGARNIK', box=False, underline=ease(t, t0 + 0.3, 0.8))
    brain(cr, 540, 760, 1.6, ease(t, t0, 0.4))
    g = 1.2 - 0.9 * ease(t, t0 + 0.3, 1.2)
    ring(cr, 540, 760, 150, max(0.35, g), ease(t, t0 + 0.2, 0.3), rot=t * 0.6)

def S6(cr, t):   # the brain can't stand unfinished things
    t0 = P[7]
    brain(cr, 540, 760, 1.6, 1)
    jit = 6 * math.sin(t * 40) * ease(t, ws(67) - 0.1, 0.2)
    ring(cr, 540 + jit, 760, 150, 0.55 + 0.12 * math.sin(t * 7), 1, rot=0.0)
    for k in range(3):
        a = ease(t, ws(67) + 0.12 * k, 0.15) * (0.5 + 0.5 * math.sin(t * 9 + k))
        an = -0.4 + 0.4 * k
        cr.new_path(); cr.move_to(540 + 250 * math.sin(an), 760 - 250 * math.cos(an)); cr.line_to(540 + 320 * math.sin(an), 760 - 320 * math.cos(an)); stroke(cr, RED, a, 10)
    label(cr, 'SIN TERMINAR', 262, ease(t, t0, 0.3), red_word='TERMINAR'); ecg(cr, t, 150, fast=True)

def S7(cr, t):   # Hemingway's trick: stop when you know what's next -> next day it pulls you
    t0 = P[8]; nd = P[9]
    sun = ease(t, nd, 0.8)
    if sun > 0:
        cr.new_path(); cr.arc(860, 520 + 120 * (1 - sun), 70, 0, 2 * math.pi); fill(cr, WHITE, 0.5 * sun)
        text(cr, 'DÍA SIGUIENTE', 540, 380, 40, WHITE, sun, 'DejaVu Sans Mono', True, spacing=3)
    typewriter(cr, 360, 1040, 0.8, 1, lines=4, frac=0.5, t=t)
    pull = ease(t, ws(90) - 0.1, 0.6)
    fx = lerp(920, 700, pull)
    figure(cr, fx, 1240, 300, WHITE, 1, lean=-0.25 * pull)
    if t > ws(88) - 0.2:   # red thread from the unfinished line to his hand
        tx, ty = 360 - 0.8 * 150 + 0.8 * 300 * 0.5 + 18, 1040 + 0.8 * (-360 + 3 * 52)
        hx, hy = fx - 60, 1240 - 180
        sag = 80 * (1 - pull)
        cr.new_path(); cr.move_to(tx, ty); cr.curve_to(tx + 80, ty + sag, hx - 80, hy + sag, hx, hy); stroke(cr, RED, ease(t, ws(88) - 0.2, 0.3), 6)
    label(cr, 'SU TRUCO', 262, ease(t, t0, 0.3), red_word='TRUCO'); ecg(cr, t, 150)

def spotlight(cr, x, a=1.0):
    pat = cairo.LinearGradient(0, 300, 0, 1240); pat.add_color_stop_rgba(0, 1, 1, 1, 0.0); pat.add_color_stop_rgba(1, 1, 1, 1, 0.13 * a)
    cr.new_path(); cr.move_to(x - 40, 300); cr.line_to(x + 40, 300); cr.line_to(x + 220, 1240); cr.line_to(x - 220, 1240); cr.close_path()
    cr.set_source(pat); cr.fill()
    cr.save(); cr.translate(x, 1240); cr.scale(1, 0.16); cr.new_path(); cr.arc(0, 0, 230, 0, 2 * math.pi); cr.restore(); fill(cr, WHITE, 0.08 * a)

def S8(cr, t):   # you
    t0 = P[10]; spotlight(cr, 540, ease(t, t0, 0.4))
    figure(cr, 540, 1240, 380 * (0.9 + 0.1 * spring(t, t0, 8, 12)), WHITE)
    label(cr, 'TÚ', 262, ease(t, t0, 0.3))

WAIT = [('GANAS', 103, (250, 560)), ('TIEMPO', 106, (820, 600)), ('PERFECTO', 110, (540, 430))]
def spinner(cr, x, y, t, a):
    for k in range(8):
        an = k * math.pi / 4 + t * 5
        cr.new_path(); cr.arc(x + 22 * math.cos(an), y + 22 * math.sin(an), 5, 0, 2 * math.pi); fill(cr, WHITE, a * (k + 1) / 8)

def S9(cr, t):   # waiting for motivation, time, perfection... never start
    t0 = P[11]; spotlight(cr, 540, 0.7)
    never = ease(t, ws(112) - 0.1, 0.5)
    figure(cr, 540, 1240, 380 * (1 - 0.3 * never), tuple(lerp(c, g, never) for c, g in zip(WHITE, (0.5, 0.5, 0.52))), sy=1 - 0.25 * never)
    for s_, wi, (bx, by) in WAIT:
        a = ease(t, ws(wi) - 0.15, 0.2) * (1 - 0.6 * never)
        if a <= 0: continue
        font(cr, 36, 'DejaVu Sans Mono', True); tw = cr.text_extents(s_).x_advance
        rrect(cr, bx - tw / 2 - 70, by - 38, tw + 104, 76, 14); fill(cr, (0.05, 0.05, 0.06), a); rrect(cr, bx - tw / 2 - 70, by - 38, tw + 104, 76, 14); stroke(cr, GRAY, a, 3)
        spinner(cr, bx - tw / 2 - 30, by, t, a); text(cr, s_, bx + 18, by, 36, WHITE, a, 'DejaVu Sans Mono', True)
    if never > 0: text(cr, '0%', 540, 800, 240 * (0.8 + 0.2 * spring(t, ws(112) - 0.1, 9, 14)), RED, never, 'Anton', False)
    label(cr, 'ESPERANDO...', 262, ease(t, t0, 0.3)); ecg(cr, t, 150, flat=t > ws(112))

def pushup(cr, x, y, t, a):
    ph = 0.5 + 0.5 * math.sin(t * 6)
    cr.save(); cr.translate(x, y); cr.rotate(-0.12 - 0.12 * ph)
    rrect(cr, -110, -22, 200, 44, 22); fill(cr, WHITE, a)
    cr.new_path(); cr.arc(115, -10, 28, 0, 2 * math.pi); fill(cr, WHITE, a)
    cr.restore()
    cr.new_path(); cr.move_to(x + 70, y - 20 - 25 * ph); cr.line_to(x + 80, y + 50); stroke(cr, WHITE, a, 14)

def S10(cr, t):  # one line, one push-up, one page — each bar stops half way
    t0 = P[13]
    items = [(114, 450), (117, 760), (120, 1070)]
    for k, (wi, y) in enumerate(items):
        a = ease(t, ws(wi) - 0.12, 0.25)
        if a <= 0: continue
        if k == 0:
            rrect(cr, 150, y - 90, 150, 190, 8); fill(cr, WHITE, a)
            cr.new_path(); cr.move_to(175, y - 40); cr.line_to(175 + 100 * ease(t, ws(wi), 0.6), y - 40); stroke(cr, DIM, a, 9)
        elif k == 1:
            pushup(cr, 230, y + 20, t, a)
        else:
            cr.new_path(); cr.move_to(225, y + 70); cr.curve_to(170, y + 40, 140, y + 50, 120, y + 60); cr.line_to(120, y - 70)
            cr.curve_to(150, y - 80, 190, y - 80, 225, y - 50); cr.close_path(); fill(cr, WHITE, a)
            cr.new_path(); cr.move_to(225, y + 70); cr.curve_to(280, y + 40, 310, y + 50, 330, y + 60); cr.line_to(330, y - 70)
            cr.curve_to(300, y - 80, 260, y - 80, 225, y - 50); cr.close_path(); fill(cr, (0.8, 0.8, 0.82), a)
        fillp = 0.5 * ease(t, ws(wi) + 0.1, 0.7)
        rrect(cr, 400, y - 16, 520, 32, 16); fill(cr, (0.16, 0.16, 0.18), a)
        if fillp > 0.02: rrect(cr, 400, y - 16, 520 * fillp, 32, 16); fill(cr, RED, a)
        text(cr, ['1 LÍNEA', '1 FLEXIÓN', '1 PÁGINA'][k], 400, y - 62, 34, WHITE, a, 'DejaVu Sans Mono', True, anchor='l')
    label(cr, 'SOLO EMPIEZA', 262, ease(t, t0, 0.3), red_word='EMPIEZA')

def S11(cr, t):  # leave it half done on purpose — your brain pulls you back
    t0 = P[14]; st = ws(128) - 0.1
    sa = ease(t, st, 0.15)
    if sa > 0:
        cr.save(); cr.translate(540, 560); cr.rotate(-0.12); s = 1 + 0.6 * (1 - ease(t, st, 0.18)); cr.scale(s, s)
        rrect(cr, -330, -95, 660, 190, 18); stroke(cr, RED, sa, 12)
        text(cr, 'A MEDIAS', 0, 4, 130, RED, sa, 'Anton', False)
        cr.restore()
    pb = ease(t, P[15], 0.5)
    if pb > 0:
        brain(cr, 260, 960, 0.8, pb); ring(cr, 260, 960, 80, 0.7, pb, lw=20)
        pull = ease(t, ws(141) - 0.2, 0.8)
        fx = lerp(860, 700, pull)
        figure(cr, fx, 1240, 280, WHITE, pb, lean=-0.2 * pull)
        cr.new_path(); cr.move_to(330, 960); cr.curve_to(470, 1000 + 60 * (1 - pull), fx - 150, 1080, fx - 50, 1080); stroke(cr, RED, pb, 6)
    label(cr, 'A PROPÓSITO', 262, ease(t, t0, 0.3), red_word='PROPÓSITO')

def S12(cr, t):  # comment trigger + follow
    t0 = P[16]; a = ease(t, t0, 0.3); sc = 0.85 + 0.15 * spring(t, t0, 9, 13)
    cr.save(); cr.translate(540, 700); cr.scale(sc, sc)
    rrect(cr, -440, -170, 880, 340, 30); fill(cr, (0.06, 0.06, 0.07), a); rrect(cr, -440, -170, 880, 340, 30); stroke(cr, WHITE, a * 0.8, 3)
    cr.new_path(); cr.arc(-360, -90, 38, 0, 2 * math.pi); fill(cr, WHITE, a)
    text(cr, '@tú', -300, -90, 38, (0.7, 0.7, 0.7), a, 'DejaVu Sans Mono', True, anchor='l')
    text(cr, '¿QUÉ TIENES', 0, -5, 74, WHITE, a, 'Anton', False)
    text(cr, 'A MEDIAS?', 0, 88, 74, RED, a, 'Anton', False)
    for k in range(3):
        cr.new_path(); cr.arc(300 + k * 34, -90, 9, 0, 2 * math.pi); fill(cr, WHITE, a * (0.3 + 0.7 * (math.sin(t * 8 - k) > 0)))
    cr.restore()
    fa = ease(t, ws(156) - 0.1, 0.25)
    if fa > 0:
        s = 0.8 + 0.2 * spring(t, ws(156) - 0.1, 9, 13)
        cr.save(); cr.translate(540, 1080); cr.scale(s, s)
        rrect(cr, -210, -50, 420, 100, 50); fill(cr, RED, fa)
        text(cr, 'SEGUIR', 0, 2, 52, WHITE, fa, 'Anton', False)
        cr.restore()
    label(cr, 'COMENTA', 262, a)

def S13(cr, t):  # "and right now your brain is doing the same with this video, because—"
    t0 = P[17]; a = ease(t, t0, 0.3)
    rrect(cr, 300, 420, 480, 840, 50); stroke(cr, WHITE, a, 6)
    typewriter(cr, 540, 960, 0.5, a, lines=5, frac=0.45, t=t)
    # the phone's own playback bar, frozen near the end
    rrect(cr, 340, 1200, 400, 10, 5); fill(cr, (0.3, 0.3, 0.32), a)
    rrect(cr, 340, 1200, 396, 10, 5); fill(cr, RED, a)
    cr.new_path(); cr.arc(736, 1205, 14, 0, 2 * math.pi); fill(cr, RED, a)
    label(cr, 'ESTE VÍDEO', 262, a, red_word='VÍDEO')

def SLOOP(cr, t):   # last frame = first image (loop)
    typewriter(cr, 540, 1010, 1.0, 1, lines=5, frac=0.45, t=t)

_orig_frame = frame_np
def frame_np(t):   # engine compositor + progress HUD drawn on top (pre-bloom not needed; HUD is crisp)
    return _orig_frame(t)
_captions_orig = captions
def captions(cr, t):
    _captions_orig(cr, t); progress_hud(cr, t)

SCENES[:] = [(0, S0), (P[1] - 0.15, S1), (P[2] - 0.15, S2), (P[3] - 0.15, S3), (P[4] - 0.15, S4), (P[6] - 0.15, S5),
             (P[7] - 0.15, S6), (P[8] - 0.15, S7), (P[10] - 0.12, S8), (P[11] - 0.12, S9), (P[13] - 0.15, S10),
             (P[14] - 0.15, S11), (P[16] - 0.15, S12), (P[17] - 0.15, S13), (DUR - 0.03, SLOOP)]
FLASH[:] = [(ws(41) - 0.05, 0.7, 0.8), (ws(51) - 0.05, 0.6, 0.6), (P[6] - 0.1, 0.6, 0.6), (ws(112) - 0.1, 0.6, 0.6), (ws(128) - 0.1, 0.8, 0.9)]
SHAKE[:] = [(0, 0.35, 14), (ws(41) - 0.05, 0.35, 14), (ws(112) - 0.1, 0.35, 12), (ws(128) - 0.1, 0.4, 18)]
if __name__ == '__main__': main()
