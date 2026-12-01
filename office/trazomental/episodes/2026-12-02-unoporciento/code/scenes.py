# ======================= TRAZOMENTAL — "1% al día" (la cara B del 1%) =======================
KEY = {'uno','ciento','mejor','treinta','siete','veces','motivación','matemáticas','ocho','cara','b','nadie','empeoras',
       'cero','tres','nada','peor','nota','segundo','décimo','página','diez','flexiones','cinco','móvil','menos','mañana',
       'vídeo','excusa','hunde','grande','lado','más','sumar','conmigo','recuerda','eras'}
YELW = {'treinta','siete','veces','matemáticas','grande','sumar','recuerda','más','mejor'}
GREEN = (0.35, 1.0, 0.5)

def curve(cr, p, up=True, x0=140, x1=940, ybase=1250, hgt=650, col=YEL, a=1.0, lw=10):
    if p <= 0: return (x0, ybase)
    cr.new_path(); n = 120; last = None
    for i in range(int(n * p) + 1):
        u = i / n; v = (1.01 ** (365 * u) - 1) / 36.78 if up else (1 - 0.99 ** (365 * u)) / 0.974
        x = lerp(x0, x1, u); y = ybase - v * hgt if up else (ybase - hgt * 0.5) + v * hgt * 0.5
        (cr.move_to if i == 0 else cr.line_to)(x, y); last = (x, y)
    cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.save(); cr.set_source_rgba(*col, 0.15 * a); cr.set_line_width(lw * 3); cr.stroke_preserve(); cr.restore()
    stroke(cr, col, a, lw); return last

def axes(cr, a=1.0, x0=140, x1=940, y0=600, y1=1250):
    cr.new_path(); cr.move_to(x0, y0); cr.line_to(x0, y1); cr.line_to(x1 + 20, y1); stroke(cr, (0.45, 0.45, 0.45), a, 4)
    text(cr, 'DÍA 1', x0 + 40, y1 + 40, 34, (0.6, 0.6, 0.6), a, fam='Luckiest Guy')
    text(cr, 'DÍA 365', x1 - 40, y1 + 40, 34, (0.6, 0.6, 0.6), a, fam='Luckiest Guy')

def arrow(cr, x0, y0, x1, y1, col=YEL, a=1.0, lw=16):
    cr.new_path(); cr.move_to(x0, y0); cr.line_to(x1, y1); cr.set_line_cap(cairo.LINE_CAP_ROUND); stroke(cr, col, a, lw)
    an = math.atan2(y1 - y0, x1 - x0)
    for d in (2.5, -2.5):
        cr.new_path(); cr.move_to(x1, y1); cr.line_to(x1 + 60 * math.cos(an + d), y1 + 60 * math.sin(an + d)); stroke(cr, col, a, lw)

def phone(cr, x, y, s, a, play=False, crossed=False):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -45, -80, 90, 160, 14); stroke(cr, WHITE, a, 5)
    if play:
        cr.new_path(); cr.move_to(-14, -22); cr.line_to(22, 0); cr.line_to(-14, 22); cr.close_path(); cr.set_source_rgba(*RED, a); cr.fill()
    cr.restore()
    if crossed:
        cr.new_path(); cr.move_to(x - 70 * s, y + 90 * s); cr.line_to(x + 70 * s, y - 90 * s); stroke(cr, RED, a, 10)

def scene_A(cr, t):  # 0: cover + exponential curve
    axes(cr, 1)
    p = 0.15 + 0.85 * ease(t, 0.15, 3.4)
    end = curve(cr, p)
    pawn(cr, end[0], end[1] - 6, 120, WHITE, True)
    k = 1 - ease(t, 1.6, 0.3)
    text(cr, '1% AL DÍA', 540, 560, 130, WHITE, k, fam='Luckiest Guy', outline=12)
    text(cr, 'x37 EN 1 AÑO', 540, 710, 120, YEL, k, fam='Luckiest Guy', outline=12, glow=True)
    if k > 0:
        bob = math.sin(t * 9) * 14; arrow(cr, 700, 820 + bob, 860, 980 + bob, YEL, k)
    if t > ws(11) - 0.15:
        s = spring(t, ws(11) - 0.15, 8, 12)
        text(cr, 'NO "UN POCO"', 540, 620, 96, WHITE, clamp(s), fam='Luckiest Guy', outline=10)

def scene_B(cr, t):  # 1: x37
    g = ease(t, ws(17) - 0.2, 1.2)
    pawn(cr, 300, GROUND, 160, GRAY); text(cr, 'HOY', 300, GROUND + 50, 40, (0.6, 0.6, 0.6), 1, fam='Luckiest Guy')
    pawn(cr, 720, GROUND, lerp(160, 620, g), WHITE, True); text(cr, 'EN 1 AÑO', 720, GROUND + 50, 40, YEL, g, fam='Luckiest Guy')
    s = spring(t, ws(17) - 0.15, 8, 12)
    text(cr, 'x' + str(max(1, int(37 * ease(t, ws(17) - 0.15, 1.0)))), 540, 560, 210, YEL, clamp(s), fam='Luckiest Guy', outline=14, glow=True)

def scene_C(cr, t):  # 2: not motivation, maths
    s = spring(t, ws(24) - 0.3, 8, 12)
    text(cr, 'MOTIVACIÓN', 540, 640, 110, (0.6, 0.6, 0.6), clamp(s), fam='Luckiest Guy', outline=8)
    if t > ws(24) - 0.1:
        p = ease(t, ws(24) - 0.1, 0.3); cr.new_path(); cr.move_to(190, 640); cr.line_to(lerp(190, 890, p), 640); stroke(cr, RED, 1, 14)
    if t > ws(26) - 0.2:
        s2 = spring(t, ws(26) - 0.2, 8, 12)
        text(cr, 'MATEMÁTICAS', 540, 840, 116, YEL, clamp(s2), fam='Luckiest Guy', outline=10, glow=True, scale=lerp(1.4, 1, clamp(s2)))
        for i, sym in enumerate('+×÷=%'):
            text(cr, sym, 160 + i * 190, 1100 + 30 * math.sin(t * 3 + i), 90, (0.35, 0.35, 0.35), ease(t, ws(26) + i * 0.08, 0.3), fam='Luckiest Guy')

def formula(cr, t, base, exp, res, t0, t1, t2, col, resval, fmt, y=760):
    a0 = ease(t, t0, 0.25); a1 = ease(t, t1, 0.25); a2 = ease(t, t2, 0.25)
    text(cr, base, 400, y, 150, WHITE, a0, fam='Luckiest Guy', outline=12)
    text(cr, exp, 700, y - 90, 100, col, a1, fam='Luckiest Guy', outline=10)
    if t > t2 - 0.05:
        v = lerp(1.0, resval, ease(t, t2, 1.0))
        s = spring(t, t2, 8, 12)
        text(cr, fmt(v), 600, y + 230, 190, col, clamp(s), fam='Luckiest Guy', outline=14, glow=True); text(cr, '=', 250, y + 230, 170, col, clamp(s), fam='Inter', outline=10)

def scene_D(cr, t):  # 3: 1,01^365 = 37,8
    formula(cr, t, '1,01', '365', '', ws(27) - 0.1, ws(33) - 0.1, ws(37) - 0.1, YEL, 37.8, lambda v: f'{v:.1f}'.replace('.', ','))

def scene_E(cr, t):  # 4: the B side
    p = ease(t, ws(45) - 0.4, 0.6)
    cr.save(); cr.translate(540, 820); cr.scale(max(0.02, abs(math.cos(p * math.pi))), 1)
    cr.new_path(); cr.arc(0, 0, 230, 0, 2 * math.pi)
    col = YEL if p < 0.5 else RED
    cr.set_source_rgba(0.08, 0.08, 0.08, 1); cr.fill_preserve(); stroke(cr, col, 1, 12)
    text(cr, '+1%' if p < 0.5 else '-1%', 0, 0, 150, col, 1, fam='Luckiest Guy', outline=10)
    cr.restore()
    if p >= 1:
        s = spring(t, ws(46) - 0.1, 8, 12)
        text(cr, 'CARA B', 540, 520, 140, RED, clamp(s), fam='Luckiest Guy', outline=12)

def scene_F(cr, t):  # 5-6: 0,99^365 = 0,03
    formula(cr, t, '0,99', '365', '', ws(54) - 0.1, ws(56) - 0.1, ws(65) - 0.1, RED, 0.03, lambda v: f'{v:.2f}'.replace('.', ','), y=620)
    g = ease(t, ws(65) - 0.1, 1.2)
    pawn(cr, 540, GROUND, lerp(300, 34, g), WHITE, True, a=lerp(1, 0.5, g))
    if t > ws(69) - 0.15:
        text(cr, 'CASI NADA', 540, 1460, 84, RED, ease(t, ws(69) - 0.15, 0.25), fam='Luckiest Guy', outline=8)

def scene_G(cr, t):  # 7: day 1, 2, 10 you can't tell
    marks = [(ws(80) - 0.2, 'DÍA 1'), (ws(86) - 0.2, 'DÍA 2'), (ws(89) - 0.2, 'DÍA 10')]
    lab = [m for m in marks if t > m[0]]
    pawn(cr, 330, GROUND, 330, WHITE, True); pawn(cr, 750, GROUND, 330, (0.75, 0.75, 0.75))
    text(cr, '+1%', 330, GROUND + 60, 50, YEL, 1, fam='Luckiest Guy'); text(cr, '-1%', 750, GROUND + 60, 50, RED, 1, fam='Luckiest Guy')
    if lab:
        s = spring(t, lab[-1][0], 9, 13)
        text(cr, lab[-1][1], 540, 600, 140, WHITE, clamp(s), fam='Luckiest Guy', outline=12, scale=lerp(1.4, 1, clamp(s)))
        text(cr, 'SE VEN IGUAL', 540, 760, 80, (0.75, 0.75, 0.75), ease(t, marks[0][0] + 0.3, 0.3), fam='Luckiest Guy', outline=8)

def item_row(cr, t, i, t0, draw, label, col, sign):
    if t < t0: return
    s = spring(t, t0, 8, 13); y = 620 + i * 280
    cr.save(); cr.translate(540, y); cr.scale(max(1e-3, s), max(1e-3, s))
    rrect(cr, -430, -110, 860, 220, 28); cr.set_source_rgba(0, 0, 0, 1); cr.fill_preserve(); stroke(cr, col, 1, 4)
    draw(cr); text(cr, label, 20, 0, 54, WHITE, 1, fam='Luckiest Guy')
    text(cr, sign, 345, 0, 64, col, 1, fam='Luckiest Guy', glow=True)
    cr.restore()

def scene_H(cr, t):  # 8: +1% items
    item_row(cr, t, 0, ws(95) - 0.15, lambda c: book(c, -300, 0, 0.9, 1), 'UNA PÁGINA', YEL, '+1%')
    item_row(cr, t, 1, ws(97) - 0.15, lambda c: dumbbell(c, -300, 0, 0.9, 1), '10 FLEXIONES', YEL, '+1%')
    item_row(cr, t, 2, ws(99) - 0.15, lambda c: phone(c, -300, 0, 0.8, 1, crossed=True), '5 MIN SIN MÓVIL', YEL, '+1%')

def scene_I(cr, t):  # 9: -1% items
    item_row(cr, t, 0, ws(110) - 0.15, lambda c: calendar(c, -300, 0, 140, 150, 'MAÑANA'), '"YA MAÑANA"', RED, '-1%')
    item_row(cr, t, 1, ws(113) - 0.15, lambda c: phone(c, -300, 0, 0.8, 1, play=True), 'UN VÍDEO MÁS', RED, '-1%')
    item_row(cr, t, 2, ws(116) - 0.15, lambda c: bubble(c, -300, 0, 150, 90, 1, ['...'], col=RED, size=50), 'UNA EXCUSA', RED, '-1%')

def scene_J(cr, t):  # 10: two curves diverge over a year
    axes(cr, 1)
    p = ease(t, PS[10] - 0.1, 3.0)
    e1 = curve(cr, p, True, ybase=1250, hgt=620, col=YEL); e2 = curve(cr, p, False, ybase=1250, hgt=620, col=RED)
    cr.new_path(); cr.move_to(140, 940); cr.line_to(940, 940); stroke(cr, (0.3, 0.3, 0.3), 1, 3, [10, 10])
    if p > 0.95:
        text(cr, '37,8', 780, e1[1] + 10, 70, YEL, ease(t, PS[10] + 2.8, 0.3), fam='Luckiest Guy', outline=6)
        text(cr, '0,03', 880, e2[1] - 60, 70, RED, ease(t, PS[10] + 2.8, 0.3), fam='Luckiest Guy', outline=6)
    if t > ws(120) - 0.2:
        text(cr, 'NADIE SE HUNDE EN UN DÍA', 540, 1440, 62, WHITE, ease(t, ws(120) - 0.2, 0.3) * (1 - ease(t, ws(125) - 0.2, 0.2)), fam='Luckiest Guy', outline=6)
    if t > ws(125) - 0.2:
        text(cr, 'NI SE HACE GRANDE EN UNO', 540, 1440, 60, YEL, ease(t, ws(125) - 0.2, 0.3), fam='Luckiest Guy', outline=6)

def scene_K(cr, t):  # 11: which side are you on today? comment
    s = spring(t, PS[11] - 0.1, 8, 12)
    text(cr, '¿HOY?', 540, 560, 150, WHITE, clamp(s), fam='Luckiest Guy', outline=12)
    for i, (lab, col, tt) in enumerate((('+1', YEL, ws(137) - 0.15), ('-1', RED, ws(140) - 0.15))):
        x = 320 + i * 440; s2 = spring(t, min(tt, PS[11] + 0.4), 8, 12)
        pulse = 1 + 0.08 * math.sin(t * 8) if t > tt else 1
        cr.save(); cr.translate(x, 860); cr.scale(max(1e-3, s2 * pulse), max(1e-3, s2 * pulse))
        cr.new_path(); cr.arc(0, 0, 150, 0, 2 * math.pi); cr.set_source_rgba(0, 0, 0, 1); cr.fill_preserve(); stroke(cr, col, 1, 12)
        text(cr, lab, 0, 0, 150, col, 1, fam='Luckiest Guy', glow=True); cr.restore()
    if t > ws(136) - 0.2:
        bob = math.sin(t * 9) * 16
        arrow(cr, 540, 1080 + bob, 540, 1240 + bob, YEL, 1)
        text(cr, 'COMENTARIOS', 540, 1300, 70, YEL, ease(t, ws(136) - 0.2, 0.2), fam='Luckiest Guy', outline=8)

def scene_L(cr, t):  # 12: subtle follow
    axes(cr, 0.5)
    end = curve(cr, 0.3 + 0.7 * ease(t, PS[12], 3.5), True, col=YEL)
    pawn(cr, end[0], end[1] - 6, 120, WHITE, True)
    pawn(cr, end[0] - 90, end[1] + 40, 90, (0.75, 0.75, 0.75)) if end[0] > 250 else None
    if t > ws(144) - 0.2:
        s = spring(t, ws(144) - 0.2, 8, 12)
        text(cr, '+1% CADA DÍA', 540, 1440, 110, YEL, clamp(s), fam='Luckiest Guy', outline=10, glow=True)

def scene_M(cr, t):  # 13: loop
    axes(cr, 1); curve(cr, 0.15)
    k = ease(t, PS[13] - 0.15, 0.3)
    text(cr, 'RECUERDA:', 540, 640, 140, WHITE, k, fam='Luckiest Guy', outline=12)

SCENES = [(0, scene_A), (1, scene_B), (2, scene_C), (3, scene_D), (4, scene_E), (5, scene_F), (7, scene_G), (8, scene_H),
          (9, scene_I), (10, scene_J), (11, scene_K), (12, scene_L), (13, scene_M)]
