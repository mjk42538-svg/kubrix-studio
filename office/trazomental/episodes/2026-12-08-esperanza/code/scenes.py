# TRAZOMENTAL 8 Dec 2026 — "Nadó HORAS por una mano" (Curt Richter, ratas nadadoras, 1957 — esperanza)
# Format: real story -> "lo resumió en una palabra" -> "y tú estás nadando" -> comment/follow/share. Glow-noir engine.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'engine.py')).read())

KEY.update({'minutos', 'horas', 'mano', 'fuerza', 'richter', 'agua', 'salida', 'nadar', 'hunden', 'una', 'sola', 'saca', 'vuelve',
            'pasa', 'tanque', 'cansancio', 'existía', 'esperanza', 'tú', 'nadando', 'examen', 'trabajo', 'racha', 'siempre',
            'prueba', 'salir', 'saliste', 'otra', 'comentarios', 'sígueme', 'solo', 'cincuenta'})
build_caps()

WATER = (0.55, 0.62, 0.70)

def tank(cr, cx, base, w, h, a=1.0, back=True):
    if a <= 0.01: return
    if back:
        rrect(cr, cx - w / 2, base - h, w, h, 14); fill(cr, (0.05, 0.05, 0.06), 0.6 * a)

def water(cr, cx, base, w, h, level, t, a=1.0, glass=True):
    """Front water layer (drawn over the swimmer) + glass outline."""
    if a <= 0.01: return
    top = base - h * level
    cr.new_path(); cr.move_to(cx - w / 2, base)
    for i in range(41):
        x = cx - w / 2 + w * i / 40
        cr.line_to(x, top + 6 * math.sin(i * 0.9 + t * 4))
    cr.line_to(cx + w / 2, base); cr.close_path(); fill(cr, WATER, 0.26 * a)
    cr.new_path()
    for i in range(41):
        x = cx - w / 2 + w * i / 40
        (cr.move_to if i == 0 else cr.line_to)(x, top + 6 * math.sin(i * 0.9 + t * 4))
    stroke(cr, (0.8, 0.85, 0.9), 0.8 * a, 3)
    if glass:
        rrect(cr, cx - w / 2, base - h, w, h, 14); stroke(cr, WHITE, 0.75 * a, 4)
        cr.new_path(); cr.move_to(cx - w / 2 + 22, base - h + 30); cr.line_to(cx - w / 2 + 22, base - h + 140); stroke(cr, WHITE, 0.25 * a, 6)
    return top

def rat(cr, x, y, s, a=1.0, col=WHITE, t=0.0, swim=True, rot=0.0, face=1, tired=0.0):
    """Side-view rat, (x,y) = waterline point under the head/back. tired 0..1 slows paddling."""
    if a <= 0.01: return
    pad = (1 - tired) if swim else 0
    bob = math.sin(t * 7) * 6 * s * pad
    cr.save(); cr.translate(x, y + bob); cr.rotate(rot); cr.scale(s * face, s)
    # tail
    cr.new_path(); cr.move_to(-70, 10); cr.curve_to(-130, 20 + 10 * math.sin(t * 5), -170, -10, -210, 15 + 12 * math.sin(t * 4))
    cr.set_line_cap(cairo.LINE_CAP_ROUND); stroke(cr, col, a * 0.9, 7)
    # body
    cr.save(); cr.scale(1, 0.55); cr.new_path(); cr.arc(-10, 10, 80, 0, 2 * math.pi); cr.restore(); fill(cr, col, a)
    # head (pointed snout)
    cr.new_path(); cr.move_to(40, -30); cr.curve_to(80, -45, 105, -25, 128, -8); cr.curve_to(110, 6, 80, 18, 45, 22); cr.close_path(); fill(cr, col, a)
    # ear + eye + nose
    cr.new_path(); cr.arc(58, -40, 17, 0, 2 * math.pi); fill(cr, col, a)
    cr.new_path(); cr.arc(58, -40, 9, 0, 2 * math.pi); fill(cr, (0.75, 0.7, 0.7), a)
    cr.new_path(); cr.arc(86, -18, 5.5, 0, 2 * math.pi); fill(cr, DARK, a)
    cr.new_path(); cr.arc(129, -8, 6, 0, 2 * math.pi); fill(cr, RED, a)
    # paddling legs (under water)
    for k, lx in enumerate((-50, 30)):
        sw = math.sin(t * 11 + k * math.pi) * pad
        cr.new_path(); cr.move_to(lx, 30); cr.line_to(lx + 28 * sw, 62); stroke(cr, col, a, 9)
    cr.restore()

def hand(cr, x, y, s=1.0, a=1.0, grip=0.0):
    """Big glowing hand coming from the top edge; (x,y) = fingertip line."""
    if a <= 0.01: return
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -55, -900, 110, 760, 40); fill(cr, WHITE, a)                        # arm
    rrect(cr, -80, -190, 160, 140, 46); fill(cr, WHITE, a)                         # palm
    for k, fx in enumerate((-58, -20, 18, 56)):
        ln = (110 - abs(fx + 1) * 0.5) * (1 - 0.35 * grip)
        rrect(cr, fx - 17, -80, 34, ln, 17); fill(cr, WHITE, a)
    cr.save(); cr.translate(-85, -120); cr.rotate(0.6 - 0.5 * grip); rrect(cr, -18, 0, 36, 95, 18); fill(cr, WHITE, a); cr.restore()
    cr.restore()

def bubbles(cr, x, y0, t, a=1.0, n=6):
    for k in range(n):
        u = (t * 0.8 + k / n) % 1
        cr.new_path(); cr.arc(x + 18 * math.sin(k * 2.1 + t * 3), y0 - 260 * u, 6 + 5 * (k % 3), 0, 2 * math.pi)
        stroke(cr, (0.8, 0.85, 0.9), a * (1 - u), 3)

def swimmer(cr, x, base, h, t, a=1.0, col=WHITE, lvl=0.55, w=560, wh=520):
    tank(cr, x, base, w, wh, a)
    cr.save(); cr.rectangle(0, 0, 1080, base - 4); cr.clip()
    figure(cr, x, base - wh * lvl + h * 0.45 + 8 * math.sin(t * 3), h, col, a)
    cr.restore()
    for k, side in enumerate((-1, 1)):
        sw = math.sin(t * 5 + k * math.pi)
        cr.new_path(); cr.move_to(x + side * h * 0.2, base - wh * lvl - h * 0.02); cr.line_to(x + side * (h * 0.42 + 30 * sw), base - wh * lvl + 10 + 20 * sw)
        cr.set_line_cap(cairo.LINE_CAP_ROUND); stroke(cr, col, a, h * 0.06)
    water(cr, x, base, w, wh, lvl, t, a)

def clockface(cr, cx, cy, r, a, speed=0.3, t=0.0, txt=None, col=WHITE):
    if a <= 0.01: return
    cr.new_path(); cr.arc(cx, cy, r, 0, 2 * math.pi); fill(cr, (0.05, 0.05, 0.06), a)
    cr.new_path(); cr.arc(cx, cy, r, 0, 2 * math.pi); stroke(cr, col, a, r * 0.07)
    for k in range(12):
        an = k * math.pi / 6
        cr.new_path(); cr.move_to(cx + r * 0.8 * math.sin(an), cy - r * 0.8 * math.cos(an)); cr.line_to(cx + r * 0.9 * math.sin(an), cy - r * 0.9 * math.cos(an)); stroke(cr, GRAY, a, r * 0.03)
    for L, sp, c in ((0.5, speed / 12, WHITE), (0.75, speed, RED)):
        an = t * sp * 2 * math.pi
        cr.new_path(); cr.move_to(cx, cy); cr.line_to(cx + r * L * math.sin(an), cy - r * L * math.cos(an)); cr.set_line_cap(cairo.LINE_CAP_ROUND); stroke(cr, c, a, r * 0.05)
    if txt: text(cr, txt, cx, cy + r * 1.35, r * 0.32, col, a, 'DejaVu Sans Mono', True, spacing=4)

def tagbox(cr, s_, bx, by, a, sc=1.0, col=RED, size=34):
    if a <= 0.01: return
    font(cr, size, 'DejaVu Sans Mono', True); tw = cr.text_extents(s_).x_advance
    bx = clamp(bx, tw / 2 + 60, 1080 - tw / 2 - 60)
    cr.save(); cr.translate(bx, by); cr.scale(sc, sc)
    rrect(cr, -tw / 2 - 24, -38, tw + 48, 76, 14); fill(cr, (0.05, 0.05, 0.06), a); rrect(cr, -tw / 2 - 24, -38, tw + 48, 76, 14); stroke(cr, col, a, 3)
    text(cr, s_, 0, 0, size, WHITE, a, 'DejaVu Sans Mono', True)
    cr.restore()

BASE = 1240

# ---------- scenes ----------
def cover(cr, t, titles=True, k=1.0):
    # left: sinking (minutes) · right: swimming (hours)
    for cx, sink, lab, col in ((290, 1, 'MINUTOS', GRAY), (790, 0, 'HORAS', RED)):
        tank(cr, cx, BASE, 400, 470)
        top = BASE - 470 * 0.62
        if sink:
            rat(cr, cx - 10, top + 95, 0.85, 0.75, GRAY, t, swim=False, rot=-0.5, tired=1)
            bubbles(cr, cx + 50, top + 60, t, 0.8, 4)
        else:
            rat(cr, cx - 10, top + 6, 0.85, 1, WHITE, t)
        water(cr, cx, BASE, 400, 470, 0.62, t)
        text(cr, lab, cx, BASE - 470 - 40, 44, col, 1, 'DejaVu Sans Mono', True, spacing=5)
    if titles and k > 0.01:
        text(cr, 'NADÓ HORAS', 540, 300, 150, WHITE, k, 'Anton', False)
        text(cr, 'POR UNA MANO', 540, 470, 132, RED, k, 'Anton', False)
        arrow(cr, 900, 560, 860, 660, RED, k, 14, 48)

def S0(cr, t):
    cover(cr, t, True, 1 - ease(t, 1.3, 0.25))
    a = ease(t, 1.35, 0.3); label(cr, 'EXPERIMENTO REAL', 262, a, red_word='REAL'); ecg(cr, t, 150, a)

def S1(cr, t):   # the difference was a hand
    t0 = P[1]
    tank(cr, 540, BASE, 520, 520); top = BASE - 520 * 0.6
    rat(cr, 530, top + 6, 1.0, 1, WHITE, t, tired=0.5)
    water(cr, 540, BASE, 520, 520, 0.6, t)
    a = ease(t, ws(15), 0.3)
    text(cr, 'FUERZA', 540, 560, 90, GRAY, a * (1 - 0.7 * ease(t, ws(16), 0.2)), 'Anton', False)
    if t > ws(16) - 0.05:
        cr.new_path(); cr.move_to(330, 575); cr.line_to(750, 545); stroke(cr, RED, ease(t, ws(16) - 0.05, 0.15), 16)
    hy = lerp(-100, 470, ease(t, ws(17) - 0.2, 0.6))
    hand(cr, 540, hy, 0.85, ease(t, ws(17) - 0.25, 0.2))
    label(cr, 'LA DIFERENCIA', 262, ease(t, t0, 0.3)); ecg(cr, t, 150)

def S2(cr, t):   # 1950s, Richter, tanks
    t0 = P[2]
    a1 = ease(t, t0 - 0.2, 0.2)
    text(cr, 'AÑOS 50', 540, 470, 120, WHITE, a1, 'Anton', False)
    text(cr, 'CURT RICHTER · CIENTÍFICO', 540, 580, 34, RED, ease(t, ws(23) - 0.1, 0.3), 'DejaVu Sans Mono', True, spacing=2)
    for k, cx in enumerate((210, 540, 870)):
        a = ease(t, ws(25) - 0.2 + 0.2 * k, 0.3)
        if a <= 0: continue
        tank(cr, cx, BASE, 280, 380, a); top = BASE - 380 * 0.6
        rat(cr, cx - 5, top + 4, 0.6, a, WHITE if k == 1 else GRAY, t + k)
        water(cr, cx, BASE, 280, 380, 0.6, t + k, a)
    label(cr, 'EL EXPERIMENTO', 262, a1); ecg(cr, t, 150)

def S3(cr, t):   # no exit, only swim
    t0 = P[3]
    tank(cr, 540, BASE, 620, 640); top = BASE - 640 * 0.55
    rat(cr, 530, top + 4, 1.15, 1, WHITE, t * 1.3)
    water(cr, 540, BASE, 620, 640, 0.55, t)
    a = ease(t, ws(33) - 0.1, 0.2)
    for side in (-1, 1):
        x = 540 + side * 310
        cr.new_path(); cr.move_to(x, BASE - 640); cr.line_to(x, BASE); stroke(cr, RED, a * (0.6 + 0.4 * math.sin(t * 10)), 10)
    text(cr, 'SIN SALIDA', 540, 470, 110, WHITE, a, 'Anton', False)
    label(cr, 'SOLO NADAR', 262, ease(t, t0, 0.3), red_word='NADAR'); ecg(cr, t, 150, fast=True)

def S4(cr, t):   # many give up within minutes and sink
    t0 = P[4]; sk = ease(t, ws(43), 1.6)
    tank(cr, 540, BASE, 620, 640); top = BASE - 640 * 0.55
    rat(cr, 530, top + 4 + 230 * sk, 1.1, 1 - 0.4 * sk, WHITE if sk < 0.3 else GRAY,
        t, swim=sk < 0.2, rot=-0.6 * sk, tired=clamp((t - t0) / 3))
    if sk > 0.1: bubbles(cr, 580, top + 200 * sk, t, sk, 5)
    water(cr, 540, BASE, 620, 640, 0.55, t)
    m = int(clamp((t - t0) / 3.2) * 4)
    text(cr, f'0{m}:{int((t * 37) % 60):02d}', 540, 500, 120, RED if sk > 0.2 else WHITE, ease(t, t0, 0.3), 'Anton', False)
    label(cr, 'POCOS MINUTOS', 262, ease(t, t0, 0.3), red_word='MINUTOS'); ecg(cr, t, 150, flat=sk > 0.5)

def S5(cr, t):   # one single change
    t0 = P[5]
    pat = cairo.RadialGradient(540, 720, 10, 540, 720, 420); pat.add_color_stop_rgba(0, 1, 1, 1, 0.12); pat.add_color_stop_rgba(1, 1, 1, 1, 0)
    cr.set_source(pat); cr.paint()
    text(cr, '1', 540, 720, 480 * (0.85 + 0.15 * spring(t, ws(49) - 0.1, 9, 13)), RED, ease(t, ws(49) - 0.1, 0.2), 'Anton', False)
    text(cr, 'SOLA COSA', 540, 1060, 70, WHITE, ease(t, ws(50) - 0.1, 0.2), 'Anton', False)
    label(cr, 'ENTONCES', 262, ease(t, t0, 0.3)); ecg(cr, t, 150)

def S6(cr, t):   # the hand lifts it out, holds it, puts it back
    t0 = P[6]; up0 = ws(59) - 0.15; hold = ws(63); down0 = ws(68) - 0.2
    tank(cr, 540, BASE, 600, 560); top = BASE - 560 * 0.55
    hy_water = top - 20
    if t < up0:
        d = lerp(-150, hy_water - 10, ease(t, t0, up0 - t0)); ry = top + 4 + 40 * clamp((t - t0) / (up0 - t0)); g = 0
    elif t < down0:
        u = ease(t, up0, 0.6); d = lerp(hy_water - 10, 520, u); ry = lerp(top + 44, 590, u); g = 1
    else:
        u = ease(t, down0, 0.6); d = lerp(520, hy_water - 10, u) - 400 * ease(t, down0 + 0.7, 0.6); ry = lerp(590, top + 4, u); g = 1 - ease(t, down0 + 0.6, 0.2)
    lifted = up0 <= t < down0 + 0.5
    rat(cr, 530, ry, 1.0, 1, WHITE, t, swim=not lifted or t > down0 + 0.5, rot=(-0.15 if lifted else 0), tired=0 if t > down0 else 0.7)
    water(cr, 540, BASE, 600, 560, 0.55, t)
    hand(cr, 540 + 10, d, 0.8, ease(t, t0, 0.3), grip=g)
    tag = 'LA SACA' if t < hold else ('LA SOSTIENE' if t < down0 else 'Y LA VUELVE A METER')
    label(cr, tag, 262, ease(t, t0, 0.3), red_word='SACA' if t < hold else ('SOSTIENE' if t < down0 else 'METER'))
    ecg(cr, t, 150, fast=lifted)

def S7(cr, t):   # do you know what happens?
    t0 = P[7]
    text(cr, '?', 540, 760, 620 * (0.85 + 0.15 * spring(t, t0, 8, 12)), RED, ease(t, t0, 0.2), 'Anton', False)
    label(cr, '¿Y SABES QUÉ PASA?', 262, ease(t, t0, 0.3)); ecg(cr, t, 150, fast=True)

def S8(cr, t):   # not minutes: hours
    t0 = P[8]; hh = ws(79) - 0.1
    tank(cr, 540, BASE, 600, 380); top = BASE - 380 * 0.6
    rat(cr, 530, top + 4, 0.9, 1, WHITE, t * 1.4)
    water(cr, 540, BASE, 600, 380, 0.6, t)
    clockface(cr, 540, 600, 170, ease(t, t0, 0.3), speed=(0.2 if t < hh else 6.0), t=t, col=WHITE)
    a = ease(t, ws(78) - 0.1, 0.2)
    text(cr, 'MINUTOS', 540, 330 + 50, 70, GRAY, a * (1 - ease(t, hh, 0.3)), 'Anton', False)
    if t > hh:
        text(cr, 'HORAS', 540, 380, 120 * (0.85 + 0.15 * spring(t, hh, 9, 13)), RED, ease(t, hh, 0.15), 'Anton', False)
    label(cr, 'NADA Y NADA', 262, ease(t, t0, 0.3), red_word='NADA'); ecg(cr, t, 150, fast=True)

def S9(cr, t):   # same tank, same water, same fatigue
    t0 = P[9]
    for k, (cx, col) in enumerate(((290, GRAY), (790, WHITE))):
        tank(cr, cx, BASE, 400, 470); top = BASE - 470 * 0.6
        rat(cr, cx - 10, top + 6, 0.8, 1, col, t + k, tired=0.3)
        water(cr, cx, BASE, 400, 470, 0.6, t + k)
    for k, (wi, s_) in enumerate(((82, 'MISMO TANQUE'), (84, 'MISMA AGUA'), (86, 'MISMO CANSANCIO'))):
        a = ease(t, ws(wi) - 0.25, 0.2)
        if a > 0:
            text(cr, '=', 540, 420 + 120 * k, 80, RED, a, 'DejaVu Sans Mono', True)
            text(cr, s_, 540, 470 + 120 * k, 34, WHITE, a, 'DejaVu Sans Mono', True, spacing=3)
    label(cr, 'IGUALES', 262, ease(t, t0, 0.3)); ecg(cr, t, 150)

def S10(cr, t):  # it knew the way out existed
    t0 = P[10]
    tank(cr, 540, BASE, 600, 560); top = BASE - 560 * 0.55
    rat(cr, 530, top + 4, 1.0, 1, WHITE, t, rot=-0.18)
    water(cr, 540, BASE, 600, 560, 0.55, t)
    a = ease(t, ws(92) - 0.1, 0.4)
    # ghost of the hand = memory
    cr.push_group(); hand(cr, 550, 470, 0.8, 1); g = cr.pop_group(); cr.set_source(g); cr.paint_with_alpha(0.18 * ease(t, t0, 0.5))
    cr.new_path(); cr.move_to(560, top - 40); cr.curve_to(640, top - 200, 640, 640, 560, 520); stroke(cr, RED, a, 6, [18, 14])
    arrow(cr, 562, 560, 560, 500, RED, a, 8, 34)
    text(cr, 'LA SALIDA EXISTE', 540, 420, 70, WHITE, a, 'Anton', False)
    label(cr, 'LO ÚNICO NUEVO', 262, ease(t, t0, 0.3), red_word='NUEVO'); ecg(cr, t, 150)

def S11(cr, t):  # one word: hope
    t0 = P[11]; hw = ws(101) - 0.1
    label(cr, 'UNA PALABRA', 262, ease(t, t0, 0.25), red_word='PALABRA', box=False, underline=ease(t, t0 + 0.3, 0.8))
    rat(cr, 540, 1060, 0.9, ease(t, t0, 0.3), WHITE, t)
    water(cr, 540, 1240, 1000, 300, 0.6, t, ease(t, t0, 0.3), glass=False)
    if t > hw:
        text(cr, 'ESPERANZA', 540, 680, 170 * (0.85 + 0.15 * spring(t, hw, 8, 12)), RED, ease(t, hw, 0.15), 'Anton', False)
    else:
        text(cr, '...', 540, 680, 120, WHITE, ease(t, t0 + 0.4, 0.3), 'Anton', False)

def S12(cr, t):  # you are swimming right now
    t0 = P[12]
    pat = cairo.LinearGradient(0, 300, 0, BASE); pat.add_color_stop_rgba(0, 1, 1, 1, 0.0); pat.add_color_stop_rgba(1, 1, 1, 1, 0.12)
    cr.new_path(); cr.move_to(500, 300); cr.line_to(580, 300); cr.line_to(800, BASE); cr.line_to(280, BASE); cr.close_path(); cr.set_source(pat); cr.fill()
    swimmer(cr, 540, BASE, 420 * (0.92 + 0.08 * spring(t, t0, 8, 12)), t)
    label(cr, 'TÚ', 262, ease(t, t0, 0.3)); ecg(cr, t, 150)

TAGS = [('ESE EXAMEN', 109, 260, 560), ('EL TRABAJO QUE NO LLEGA', 111, 540, 440), ('LA RACHA QUE NO TERMINA', 116, 540, 680)]
def S13(cr, t):
    t0 = P[13]
    swimmer(cr, 540, BASE, 380, t, 1, (0.85, 0.85, 0.87), lvl=0.55 + 0.08 * clamp((t - t0) / 3.5))
    for s_, wi, bx, by in TAGS:
        a = ease(t, ws(wi) - 0.15, 0.18)
        tagbox(cr, s_, bx, by, a, 0.7 + 0.3 * spring(t, ws(wi) - 0.15, 10, 14))
    label(cr, 'TU AGUA', 262, ease(t, t0, 0.3), red_word='AGUA'); ecg(cr, t, 150, fast=True)

def S14(cr, t):  # you don't need to be saved forever, just one proof
    t0 = P[14]; pr = ws(132) - 0.1
    swimmer(cr, 540, BASE, 380, t, 1, WHITE, lvl=0.6)
    a = ease(t, ws(127) - 0.1, 0.2)
    text(cr, 'PARA SIEMPRE', 540, 460, 90, GRAY, a * (1 - 0.6 * ease(t, ws(129), 0.2)), 'Anton', False)
    if t > ws(129) - 0.05:
        cr.new_path(); cr.move_to(230, 470); cr.line_to(850, 450); stroke(cr, RED, ease(t, ws(129) - 0.05, 0.15), 16)
    if t > pr:
        tagbox(cr, '1 PRUEBA', 540, 640, ease(t, pr, 0.15), 1.4 * (0.8 + 0.2 * spring(t, pr, 9, 13)), RED, 40)
    hand(cr, 600, lerp(-120, 540, ease(t, pr, 0.6)), 0.6, ease(t, pr - 0.1, 0.2))
    label(cr, 'NO NECESITAS', 262, ease(t, t0, 0.3)); ecg(cr, t, 150)

def S15(cr, t):  # remember the last time you got out: once -> again
    t0 = P[15]; o1 = ws(146) - 0.1; o2 = ws(149) - 0.1
    lvl = 0.6 - 0.45 * ease(t, o1, 1.2)
    swimmer(cr, 540, BASE, 380, t, 1, WHITE, lvl=max(0.12, lvl))
    n = 0 if t < o1 else (1 if t < o2 else 2)
    if n:
        text(cr, str(n), 540, 470, 300 * (0.85 + 0.15 * spring(t, o1 if n == 1 else o2, 9, 13)), RED, 1, 'Anton', False)
        text(cr, 'UNA VEZ' if n == 1 else 'OTRA VEZ', 540, 650, 60, WHITE, 1, 'Anton', False)
    label(cr, 'RECUERDA', 262, ease(t, t0, 0.3), red_word='RECUERDA'); ecg(cr, t, 150, fast=n == 2)

def S16(cr, t):  # comment trigger + follow
    t0 = P[16]; a = ease(t, t0, 0.3); sc = 0.85 + 0.15 * spring(t, t0, 9, 13)
    cr.save(); cr.translate(540, 680); cr.scale(sc, sc)
    rrect(cr, -440, -170, 880, 340, 30); fill(cr, (0.06, 0.06, 0.07), a); rrect(cr, -440, -170, 880, 340, 30); stroke(cr, WHITE, a * 0.8, 3)
    cr.new_path(); cr.arc(-360, -90, 38, 0, 2 * math.pi); fill(cr, WHITE, a)
    text(cr, '@tú', -300, -90, 38, (0.7, 0.7, 0.7), a, 'DejaVu Sans Mono', True, anchor='l')
    text(cr, '¿CUÁNTO LLEVAS', 0, -5, 70, WHITE, a, 'Anton', False)
    text(cr, 'NADANDO?', 0, 85, 70, RED, a, 'Anton', False)
    for k in range(3):
        cr.new_path(); cr.arc(300 + k * 34, -90, 9, 0, 2 * math.pi); fill(cr, WHITE, a * (0.3 + 0.7 * (math.sin(t * 8 - k) > 0)))
    cr.restore()
    fa = ease(t, ws(160) - 0.1, 0.25)
    if fa > 0:
        s = 0.8 + 0.2 * spring(t, ws(160) - 0.1, 9, 13)
        cr.save(); cr.translate(540, 1060); cr.scale(s, s)
        rrect(cr, -210, -50, 420, 100, 50); fill(cr, RED, fa); text(cr, 'SEGUIR', 0, 2, 52, WHITE, fa, 'Anton', False)
        cr.restore()
    label(cr, 'COMENTA', 262, a)

def S17(cr, t):  # share
    t0 = P[17]; a = ease(t, t0, 0.3)
    cr.save(); cr.translate(540, 640); s = 1 + 0.05 * math.sin(t * 5); cr.scale(s, s)
    cr.new_path(); cr.move_to(-200, 160); cr.curve_to(-200, -40, -60, -120, 120, -120)
    cr.set_line_cap(cairo.LINE_CAP_ROUND); stroke(cr, WHITE, a, 70)
    cr.new_path(); cr.move_to(110, -230); cr.line_to(260, -120); cr.line_to(110, -10); cr.close_path(); fill(cr, WHITE, a)
    cr.restore()
    rat(cr, 520, 1100, 0.7, a, GRAY, t, tired=0.6)
    water(cr, 540, 1240, 1000, 260, 0.55, t, a, glass=False)
    label(cr, 'ENVÍASELO', 262, a, red_word='ENVÍASELO')

def SLOOP(cr, t): cover(cr, t, False)

SCENES[:] = [(0, S0), (P[1] - 0.15, S1), (P[2] - 0.15, S2), (P[3] - 0.15, S3), (P[4] - 0.15, S4), (P[5] - 0.15, S5),
             (P[6] - 0.15, S6), (P[7] - 0.12, S7), (P[8] - 0.15, S8), (P[9] - 0.15, S9), (P[10] - 0.15, S10),
             (P[11] - 0.15, S11), (P[12] - 0.12, S12), (P[13] - 0.12, S13), (P[14] - 0.15, S14), (P[15] - 0.15, S15),
             (P[16] - 0.15, S16), (P[17] - 0.15, S17), (DUR - 0.03, SLOOP)]
FLASH[:] = [(ws(17) - 0.1, 0.6, 0.6), (ws(79) - 0.1, 0.8, 0.9), (ws(101) - 0.1, 0.9, 1.0), (ws(146) - 0.1, 0.5, 0.5), (ws(149) - 0.1, 0.7, 0.8)]
SHAKE[:] = [(0, 0.35, 14), (ws(79) - 0.1, 0.4, 16), (ws(101) - 0.1, 0.45, 20)]
if __name__ == '__main__': main()
