# TRAZOMENTAL 6 Dec 2026 — "Los agujeros de bala" (Abraham Wald / sesgo del superviviente)
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'engine.py')).read())

KEY.update({'balazos','agujeros','blindar','blindad','clarísimo','matemático','wald','no','volvieron','motor','ninguno','débil',
            'prueba','golpe','volando','sesgo','superviviente','tú','cicatrices','fracasos','volviste','rasguño','nunca',
            'bala','comentarios','rota','marca'})
build_caps()
ARMOR_BAD = [(-190, -10, 105), (190, -10, 105), (0, 80, 70), (0, 212, 80)]
ARMOR_GOOD = [(-200, -86, 52), (-110, -96, 52), (110, -96, 52), (200, -86, 52), (0, -215, 50)]

def holes_at(t, t0, n0=0, rate=9.0): return n0 + max(0, int((t - t0) * rate))

def S0(cr, t):   # cover + bullets
    y = 1010 - 150 * ease(t, 1.2, 0.8) - 40 * ease(t, 0, 4)
    plane(cr, 540 + 10 * math.sin(t * 1.3), y, 1.28, 0.03 * math.sin(t * 0.9), 1, holes=holes_at(t, 0, 10, 8))
    k = 1 - ease(t, 1.25, 0.25)
    if k > 0.01:
        text(cr, '¿DÓNDE LO', 540, 300, 150, WHITE, k, 'Anton', False)
        text(cr, 'BLINDARÍAS?', 540, 470, 168, RED, k, 'Anton', False)
        bob = math.sin(t * 10) * 12
        arrow(cr, 840, 1260 + bob, 720, 1110 + bob, RED, k, 16, 56)
    a = ease(t, 1.3, 0.3)
    ecg(cr, t, 150, a); label(cr, '1943 · 2ª GUERRA MUNDIAL', 262, a)

def S1(cr, t):   # the generals' plan
    t0 = P[1]
    plane(cr, 540, 690, 0.95, 0, 1, holes=24)
    plane_a = ease(t, ws(16) - 0.1, 0.35)
    if plane_a > 0:
        cr.save(); cr.translate(540, 690); cr.scale(0.95, 0.95); cr.translate(-540, -690)
        for (ax, ay, ar) in ARMOR_BAD:
            cr.new_path(); cr.arc(540 + ax, 690 + ay, ar * (1.5 - 0.5 * plane_a), 0, 2 * math.pi); stroke(cr, RED, plane_a, 8)
        cr.restore()
    for k, x in enumerate((300, 540, 780)):
        figure(cr, x, 1235, 230 + 15 * math.sin(t * 2 + k), GRAY, ease(t, t0 + 0.08 * k, 0.3), cap=True)
    ecg(cr, t, 150); label(cr, 'EL PLAN DEL EJÉRCITO', 262, ease(t, t0, 0.3))
    if plane_a > 0: text(cr, 'BLINDAR AQUÍ', 540, 380, 52, RED, plane_a, 'DejaVu Sans Mono', True)

def S2(cr, t):   # Wald says no
    t0 = P[3]
    cr.save(); cr.translate(540, 640); cr.scale(0.72, 0.72); cr.translate(-540, -640)
    plane(cr, 540, 640, 1.0, 0, 1, holes=24, armor=ARMOR_BAD, armor_a=1.0)
    cr.restore()
    xa = ease(t, ws(34) - 0.1, 0.18)
    if xa > 0:
        L = 330 * xa
        for sgn in (1, -1):
            cr.new_path(); cr.move_to(540 - L, 640 - sgn * L); cr.line_to(540 + L, 640 + sgn * L); cr.set_line_cap(cairo.LINE_CAP_ROUND); stroke(cr, RED, 1, 30)
    for k, x in enumerate((640, 800, 950)):
        figure(cr, x, 1235, 210, GRAY, 1, cap=True, lean=-0.06 * ease(t, ws(34), 0.3))
    wx = lerp(-150, 300, ease(t, t0, 0.6))
    figure(cr, wx, 1235, 250, WHITE, 1, glasses=True)
    ecg(cr, t, 150, fast=t > ws(33)); label(cr, 'ABRAHAM WALD · MATEMÁTICO', 262, ease(t, t0, 0.3), red_word='WALD')

def S3(cr, t):   # armor where there are NO holes
    t0 = P[4]
    plane(cr, 540, 760, 1.25, 0, 1, holes=24, hole_a=0.3)
    cr.save(); cr.translate(540, 760); cr.scale(1.25, 1.25); cr.translate(-540, -760)
    for k, (ax, ay, ar) in enumerate(ARMOR_GOOD):
        a = ease(t, t0 + 0.25 + 0.22 * k, 0.25)
        if a > 0:
            cr.new_path(); cr.arc(540 + ax, 760 + ay, ar * (1.6 - 0.6 * a), 0, 2 * math.pi); stroke(cr, RED, a, 8)
    cr.restore()
    ecg(cr, t, 150, fast=True); label(cr, 'BLINDAD DONDE NO HAY AGUJEROS', 262, ease(t, t0, 0.3), red_word='NO')

def S4(cr, t):   # those planes came back
    t0 = P[5]
    cr.new_path(); cr.move_to(540, 1000); cr.line_to(540, 1250); stroke(cr, GRAY, 1, 6, [26, 22])
    rrect(cr, 380, 1180, 320, 70, 12); stroke(cr, WHITE, 0.8, 3); text(cr, 'BASE', 540, 1215, 40, WHITE, 0.9, 'DejaVu Sans Mono', True)
    for k, x in enumerate((300, 540, 780)):
        u = ease(t, t0 + 0.25 * k, 2.2)
        plane(cr, x + (540 - x) * u * 0.3, lerp(380, 980, u), 0.5, math.pi, 1, holes=24 - 4 * k)
    ecg(cr, t, 150); label(cr, 'LOS QUE VOLVIERON', 262, ease(t, t0, 0.3))

def S5(cr, t):   # engine hit: none came back
    t0 = P[6]; fall = ease(t, ws(52), 1.6)
    x = 540 + 260 * fall ** 1.5; y = 900 - 200 * ease(t, t0, 1.2) + 700 * fall ** 2
    rot = 2.4 * fall ** 1.4; s = 0.95 * (1 - 0.55 * fall)
    for k in range(18):   # smoke trail
        tt = t - k * 0.09
        if tt < ws(49): break
        sx = 540 + 260 * ease(tt, ws(52), 1.6) ** 1.5 - 120 * math.sin(rot); sy = 900 - 200 * ease(tt, t0, 1.2) + 700 * ease(tt, ws(52), 1.6) ** 2 + 70 + k * 14
        cr.new_path(); cr.arc(sx - 100, sy, 16 + k * 2.2, 0, 2 * math.pi); fill(cr, GRAY, 0.5 * (1 - k / 18))
    plane(cr, x, y, s, rot, 1 - 0.4 * fall, hit_engine=1 if t > ws(49) - 0.05 else None)
    ecg(cr, t, 150, flat=t > ws(54)); label(cr, 'IMPACTO EN EL MOTOR', 262, ease(t, t0, 0.3), red_word='MOTOR')
    ca = ease(t, ws(54), 0.2)
    if ca > 0:
        text(cr, 'VOLVIERON', 540, 600, 70, WHITE, ca, 'DejaVu Sans Mono', True)
        text(cr, '0', 540, 800, 300 * (0.8 + 0.2 * spring(t, ws(54), 9, 14)), RED, ca, 'Anton', False)

def S6(cr, t):   # holes = proof you can take a hit and keep flying
    t0 = P[7]
    for k in range(10):   # speed lines
        yy_ = (k * 197 + t * 900) % 1500 + 200; xx_ = 120 + (k * 331) % 840
        cr.new_path(); cr.move_to(xx_, yy_); cr.line_to(xx_, yy_ + 90); stroke(cr, GRAY, 0.6, 3)
    up = ease(t, ws(73), 1.4)
    plane(cr, 540 + 6 * math.sin(t * 2), 820 - 260 * up, 1.2 - 0.25 * up, 0, 1, holes=24)
    g = ease(t, ws(65) - 0.1, 0.4)
    if g > 0:
        cr.save(); cr.translate(540 + 6 * math.sin(t * 2), 820 - 260 * up); s = 1.2 - 0.25 * up; cr.scale(s, s)
        for k, (hx, hy) in enumerate(HOLES):
            pp = 0.6 + 0.4 * math.sin(t * 6 + k)
            cr.new_path(); cr.arc(hx, hy, 18 + 6 * pp, 0, 2 * math.pi); stroke(cr, WHITE, g * pp, 4)
        cr.restore()
    ecg(cr, t, 150); label(cr, 'NO SON PUNTOS DÉBILES', 262, ease(t, t0, 0.3), red_word='DÉBILES')

def S7(cr, t):   # named effect
    t0 = P[9]
    label(cr, 'EL SESGO DEL SUPERVIVIENTE', 262, ease(t, t0, 0.25), red_word='SUPERVIVIENTE', box=False, underline=ease(t, t0 + 0.3, 0.8))
    for k, x in enumerate((280, 540, 800)):
        plane(cr, x, 560, 0.36, 0, ease(t, t0 + 0.1 * k, 0.3), holes=20)
    text(cr, 'LO QUE VES', 540, 720, 34, WHITE, ease(t, t0 + 0.3, 0.3), 'DejaVu Sans Mono', True, spacing=4)
    for k in range(9):
        x = 230 + (k % 3) * 310; y = 860 + (k // 3) * 120
        a = ease(t, t0 + 0.9 + 0.12 * k, 0.3)
        if a > 0: plane_outline(cr, x, y, 0.2, a)
    text(cr, 'LO QUE NO VES', 540, 1185, 34, RED, ease(t, t0 + 1.8, 0.3), 'DejaVu Sans Mono', True, spacing=4)

def spotlight(cr, x, a=1.0):
    pat = cairo.LinearGradient(0, 300, 0, 1240); pat.add_color_stop_rgba(0, 1, 1, 1, 0.0); pat.add_color_stop_rgba(1, 1, 1, 1, 0.13 * a)
    cr.new_path(); cr.move_to(x - 40, 300); cr.line_to(x + 40, 300); cr.line_to(x + 220, 1240); cr.line_to(x - 220, 1240); cr.close_path()
    cr.set_source(pat); cr.fill()
    cr.save(); cr.translate(x, 1240); cr.scale(1, 0.16); cr.new_path(); cr.arc(0, 0, 230, 0, 2 * math.pi); cr.restore(); fill(cr, WHITE, 0.08 * a)

def S8(cr, t):   # you
    t0 = P[10]; spotlight(cr, 540, ease(t, t0, 0.4))
    figure(cr, 540, 1240, 380 * (0.9 + 0.1 * spring(t, t0, 8, 12)), WHITE)
    label(cr, 'TÚ', 262, ease(t, t0, 0.3))

BUBBLES = [('NO.', 90), ('SUSPENSO', 92), ('RECHAZADO', 95), ('NO ERES SUFICIENTE', 99)]
def S9(cr, t):   # scars, failures, every "no"
    t0 = P[11]; spotlight(cr, 540, 0.8)
    marks = sum(1 for i in (89, 90, 92, 94, 97, 99) if t > ws(i))
    weak = ease(t, ws(103), 0.6)
    figure(cr, 540, 1240, 380 * (1 - 0.12 * weak), tuple(lerp(c, g, weak) for c, g in zip(WHITE, (0.55, 0.55, 0.57))), marks=marks)
    pos = [(250, 560), (820, 650), (260, 800), (540, 440)]
    for k, ((s_, wi), (bx, by)) in enumerate(zip(BUBBLES, pos)):
        a = ease(t, ws(wi) - 0.1, 0.18)
        if a <= 0: continue
        font(cr, 36, 'DejaVu Sans Mono', True); tw = cr.text_extents(s_).x_advance
        sc = 0.7 + 0.3 * spring(t, ws(wi) - 0.1, 10, 14)
        cr.save(); cr.translate(bx, by); cr.scale(sc, sc)
        rrect(cr, -tw / 2 - 24, -38, tw + 48, 76, 14); fill(cr, (0.05, 0.05, 0.06), a); rrect(cr, -tw / 2 - 24, -38, tw + 48, 76, 14); stroke(cr, RED, a, 3)
        text(cr, s_, 0, 0, 36, WHITE, a, 'DejaVu Sans Mono', True)
        cr.restore()
    label(cr, 'TUS CICATRICES', 262, ease(t, t0, 0.3), red_word='CICATRICES')

def S10(cr, t):  # every mark = you came back
    t0 = P[13]; hit = ws(113)
    b = ease(t, hit - 0.05, 0.3)
    if b > 0:
        cr.save(); cr.translate(540, 1000); cr.rotate(t * 0.15)
        for k in range(24):
            an = k * math.pi / 12
            cr.new_path(); cr.move_to(140 * math.cos(an), 140 * math.sin(an)); cr.line_to(900 * math.cos(an + 0.05), 900 * math.sin(an + 0.05))
            cr.line_to(900 * math.cos(an - 0.05), 900 * math.sin(an - 0.05)); cr.close_path(); fill(cr, WHITE, 0.05 * b)
        cr.restore()
    spotlight(cr, 540, 1 - b)
    grow = ease(t, hit - 0.1, 0.35)
    figure(cr, 540, 1240, 335 + 90 * grow, WHITE, marks=6, mark_glow=ease(t, t0 + 0.3, 0.8))
    label(cr, 'QUE VOLVISTE', 262, ease(t, t0, 0.3), red_word='VOLVISTE', box=False, underline=ease(t, hit, 0.5))

def S11(cr, t):  # those who never take off
    t0 = P[15]
    for k, x in enumerate((230, 400, 570)):
        figure(cr, x, 1240, 200, GRAY, ease(t, t0 + 0.1 * k, 0.3), sy=0.62)
    plane(cr, 830, 1100, 0.42, -0.4, 0.55, col=GRAY)
    a1 = ease(t, ws(121) - 0.1, 0.25)
    if a1 > 0:
        rrect(cr, 210, 860, 420, 76, 12); stroke(cr, GRAY, a1, 3); text(cr, '0 RASGUÑOS', 420, 898, 40, WHITE, a1, 'DejaVu Sans Mono', True)
    a2 = ease(t, ws(124) - 0.1, 0.25)
    if a2 > 0:
        rrect(cr, 210, 960, 420, 76, 12); stroke(cr, RED, a2, 3); text(cr, '0 VUELOS', 420, 998, 40, RED, a2, 'DejaVu Sans Mono', True)
        u = ease(t, ws(125), 1.6)
        plane(cr, lerp(-200, 1250, u), lerp(700, 420, u), 0.45, 1.25, 1, holes=24)
    label(cr, 'LOS QUE NUNCA DESPEGAN', 262, ease(t, t0, 0.3), red_word='NUNCA')

def S12(cr, t):  # comment trigger
    t0 = P[17]; a = ease(t, t0, 0.3); sc = 0.85 + 0.15 * spring(t, t0, 9, 13)
    cr.save(); cr.translate(540, 760); cr.scale(sc, sc)
    rrect(cr, -440, -170, 880, 340, 30); fill(cr, (0.06, 0.06, 0.07), a); rrect(cr, -440, -170, 880, 340, 30); stroke(cr, WHITE, a * 0.8, 3)
    cr.new_path(); cr.arc(-360, -90, 38, 0, 2 * math.pi); fill(cr, WHITE, a)
    text(cr, '@tú', -300, -90, 38, (0.7, 0.7, 0.7), a, 'DejaVu Sans Mono', True, anchor='l')
    text(cr, '¿CUÁL ES TU', 0, -5, 70, WHITE, a, 'Anton', False)
    text(cr, 'AGUJERO DE BALA?', 0, 85, 70, RED, a, 'Anton', False)
    for k in range(3):
        cr.new_path(); cr.arc(300 + k * 34, -90, 9, 0, 2 * math.pi); fill(cr, WHITE, a * (0.3 + 0.7 * (math.sin(t * 8 - k) > 0)))
    cr.restore()
    plane(cr, 540, 1100, 0.35, 0, a, holes=12)
    label(cr, 'COMENTA', 262, a)

def S13(cr, t):  # share
    t0 = P[18]; a = ease(t, t0, 0.3)
    cr.save(); cr.translate(540, 760); s = 1 + 0.05 * math.sin(t * 5); cr.scale(s, s)
    cr.new_path(); cr.move_to(-200, 160); cr.curve_to(-200, -40, -60, -120, 120, -120)
    cr.set_line_cap(cairo.LINE_CAP_ROUND); stroke(cr, WHITE, a, 70)
    cr.new_path(); cr.move_to(110, -230); cr.line_to(260, -120); cr.line_to(110, -10); cr.close_path(); fill(cr, WHITE, a)
    cr.restore()
    figure(cr, 540, 1240, 220, WHITE, ease(t, ws(141), 0.3), marks=6, mark_glow=0.6)
    label(cr, 'ENVÍASELO', 262, a, red_word='ENVÍASELO')

def SLOOP(cr, t):  # last beat = first image (loop)
    plane(cr, 540, 1010, 1.28, 0, 1, holes=10)

SCENES[:] = [(0, S0), (P[1] - 0.15, S1), (P[3] - 0.15, S2), (P[4] - 0.15, S3), (P[5] - 0.15, S4), (P[6] - 0.15, S5),
             (P[7] - 0.15, S6), (P[9] - 0.15, S7), (P[10] - 0.12, S8), (P[11] - 0.12, S9), (P[13] - 0.15, S10),
             (P[15] - 0.15, S11), (P[17] - 0.15, S12), (P[18] - 0.15, S13), (DUR - 0.05, SLOOP)]
FLASH[:] = [(ws(34) - 0.05, 0.7, 0.9), (ws(54) - 0.05, 0.8, 0.9), (P[9] - 0.1, 0.6, 0.6), (ws(113) - 0.05, 0.9, 1.0), (ws(103) - 0.1, 0.5, 0.4)]
SHAKE[:] = [(0, 0.35, 14), (ws(34) - 0.05, 0.35, 18), (ws(54) - 0.05, 0.4, 16), (ws(113) - 0.05, 0.4, 14)]
if __name__ == '__main__': main()
