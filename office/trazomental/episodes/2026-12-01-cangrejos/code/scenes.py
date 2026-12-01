# ======================= TRAZOMENTAL — "El cubo sin tapa" (mentalidad de cangrejo) =======================
KEY = {'cangrejo','cubo','escapa','diez','ninguno','tapa','trepa','borde','agarran','pata','bajan','maldad','miedo','solos',
       'ti','entrenar','tú','semana','tuyo','seguro','ríen','pinchan','bajas','fondo','odiar','nadie','permiso','trepar',
       'comentarios','frase','trepando','noche','recuerda'}
YELW = {'permiso','trepar','trepando','miedo','recuerda','ti'}
BX, RIM, BOT, TW, BW = 540, 930, 1340, 660, 500   # bucket
def wall_x(y, side):  # x of bucket wall at height y
    p = (y - RIM) / (BOT - RIM); return BX + side * lerp(TW / 2, BW / 2, p)

def bucket(cr, a=1.0, front=False):
    cr.new_path(); cr.move_to(BX - TW / 2, RIM); cr.line_to(BX - BW / 2, BOT); cr.line_to(BX + BW / 2, BOT); cr.line_to(BX + TW / 2, RIM)
    if not front:
        cr.close_path(); cr.set_source_rgba(1, 1, 1, 0.04 * a); cr.fill(); return
    cr.set_line_join(cairo.LINE_JOIN_ROUND); stroke(cr, WHITE, a, 7)
    cr.save(); cr.translate(BX, RIM); cr.scale(1, 0.12); cr.new_path(); cr.arc(0, 0, TW / 2, 0, 2 * math.pi); cr.restore(); stroke(cr, WHITE, a, 6)
    for k in (0.35, 0.7):  # bands
        y = lerp(RIM, BOT, k); cr.new_path(); cr.move_to(wall_x(y, -1), y); cr.line_to(wall_x(y, 1), y); stroke(cr, (0.4, 0.4, 0.4), a, 3, [10, 10])
    # handle
    cr.new_path(); cr.arc(BX, RIM + 10, TW / 2 + 10, math.pi * 1.05, math.pi * 1.95); stroke(cr, (0.5, 0.5, 0.5), a * 0.6, 4)

def crab(cr, x, y, s, col=GRAY, glow=False, a=1.0, t=0.0, rot=0.0, claws=0.0, ph=0.0):
    if a <= 0.01: return
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    wig = math.sin(t * 14 + ph) * 0.25
    def body():
        cr.new_path(); cr.save(); cr.scale(1, 0.62); cr.arc(0, 0, 62, 0, 2 * math.pi); cr.restore()
    if glow:
        for k in range(6, 0, -1):
            body(); cr.set_source_rgba(1, 1, 1, 0.045 * a); cr.set_line_width(k * 9); cr.stroke()
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for side in (-1, 1):
        for j in range(3):  # legs
            bx = side * (30 + j * 10); by = 18
            ang = side * (0.5 + j * 0.35) + wig * (1 if j % 2 else -1)
            cr.new_path(); cr.move_to(bx, by); kx = bx + side * 30; ky = by + 18
            cr.line_to(kx, ky); cr.line_to(kx + side * 14 + 10 * math.sin(ang), ky + 26); stroke(cr, col, a, 8)
        # claw arm + pincer
        cr.new_path(); cr.move_to(side * 45, -20); cr.line_to(side * 78, -58 - 10 * claws); stroke(cr, col, a, 10)
        op = 0.35 + 0.3 * abs(math.sin(t * 6 + ph)) + 0.3 * claws
        cr.save(); cr.translate(side * 82, -66 - 10 * claws)
        for q in (-1, 1):
            cr.new_path(); cr.move_to(0, 0); cr.curve_to(side * 10, -20, side * 6 + q * 12 * op, -40, side * 2 + q * 14 * op, -44)
            stroke(cr, col, a, 11)
        cr.restore()
        # eye stalks
        cr.new_path(); cr.move_to(side * 14, -30); cr.line_to(side * 18, -58); stroke(cr, col, a, 6)
        cr.new_path(); cr.arc(side * 18, -64, 9, 0, 2 * math.pi); cr.set_source_rgba(*col, a); cr.fill()
        cr.new_path(); cr.arc(side * 19, -64, 4, 0, 2 * math.pi); cr.set_source_rgba(0, 0, 0, a); cr.fill()
    body(); cr.set_source_rgba(*col, a); cr.fill()
    cr.restore()

INSIDE = [(-170, 1300), (-60, 1310), (60, 1305), (170, 1300), (-120, 1225), (0, 1235), (120, 1228), (-60, 1160), (60, 1165), (0, 1100)]
def crowd(cr, t, a=1.0, skip=(), s=0.72, claws=0.0):
    for i, (dx, y) in enumerate(INSIDE):
        if i in skip: continue
        crab(cr, BX + dx, y, s, GRAY, False, a, t, claws=claws, ph=i * 1.7)

def arrow(cr, x0, y0, x1, y1, col=YEL, a=1.0, lw=16):
    cr.new_path(); cr.move_to(x0, y0); cr.line_to(x1, y1); cr.set_line_cap(cairo.LINE_CAP_ROUND); stroke(cr, col, a, lw)
    an = math.atan2(y1 - y0, x1 - x0)
    for d in (2.5, -2.5):
        cr.new_path(); cr.move_to(x1, y1); cr.line_to(x1 + 60 * math.cos(an + d), y1 + 60 * math.sin(an + d)); stroke(cr, col, a, lw)

def scene_A(cr, t):  # 0: cover + one crab escapes
    bucket(cr)
    solo = t > 1.45
    k = 1 - ease(t, 1.3, 0.3)
    crowd(cr, t, k, skip=(9,))
    # white crab: in the top spot; after 1.45 hops out over the rim to the right at 'escapa'
    j = ease(t, ws(8) - 0.35, 0.7)
    x = lerp(BX, 900, j); y = lerp(1100, 1290, j) - math.sin(j * math.pi) * 380
    crab(cr, x, y, 0.62 if not solo else lerp(0.62, 0.8, ease(t, 1.45, 0.3)), WHITE, True, 1, t, rot=j * 0.6, claws=j)
    bucket(cr, front=True)
    text(cr, '10 CANGREJOS', 540, 560, 112, WHITE, k, fam='Luckiest Guy', outline=12)
    text(cr, 'NINGUNO SALE', 540, 700, 122, YEL, k, fam='Luckiest Guy', outline=12, glow=True)
    if k > 0:
        bob = math.sin(t * 9) * 14
        arrow(cr, 200, 820 + bob, 330, 1000 + bob, YEL, k)
    if t > ws(8) - 0.1:
        s = spring(t, ws(8) - 0.1, 8, 12)
        text(cr, 'UNO SOLO: SE ESCAPA', 540, 640, 84, WHITE, clamp(s), fam='Luckiest Guy', outline=10)

def scene_B(cr, t):  # 1: ten -> none escape
    bucket(cr)
    n = 1 + int(9 * ease(t, ws(11) - 0.1, 0.6))
    for i, (dx, y) in enumerate(INSIDE[:9]):
        if i < n - 1:
            s = spring(t, ws(11) - 0.1 + i * 0.05, 9, 13)
            crab(cr, BX + dx, y, max(0.01, 0.72 * clamp(s)), GRAY, False, 1, t, ph=i * 1.7)
    crab(cr, BX, 1100, 0.8, WHITE, True, 1, t)
    bucket(cr, front=True)
    if t > ws(11) - 0.1:
        s = spring(t, ws(11) - 0.1, 8, 12)
        text(cr, '10', 540, 600, 200, WHITE, clamp(s), fam='Luckiest Guy', outline=12, scale=lerp(1.5, 1, clamp(s)))
    if t > ws(15) - 0.1:
        s = spring(t, ws(15) - 0.1, 8, 12)
        text(cr, 'ESCAPAN: 0', 540, 780, 96, RED, clamp(s), fam='Luckiest Guy', outline=10)

def scene_C(cr, t):  # 2: fishermen don't even use a lid
    bucket(cr); crowd(cr, t, skip=(9,)); crab(cr, BX, 1100, 0.8, WHITE, True, 1, t); bucket(cr, front=True)
    pawn(cr, 120 + 40 * ease(t, PS[2], 0.6), GROUND, 300, GRAY)
    # floating lid crossed out
    s = spring(t, ws(17) - 0.1, 8, 12)
    cr.save(); cr.translate(540, 700 + math.sin(t * 3) * 10); cr.scale(max(1e-3, s), max(1e-3, s))
    cr.save(); cr.scale(1, 0.25); cr.new_path(); cr.arc(0, 0, 230, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(0.15, 0.15, 0.15, 1); cr.fill_preserve(); stroke(cr, WHITE, 1, 5)
    rrect(cr, -40, -80, 80, 40, 12); stroke(cr, WHITE, 1, 5)
    cr.restore()
    if t > ws(22) - 0.15:
        xmark(cr, 540, 690, 150, ease(t, ws(22) - 0.15, 0.35))
        text(cr, 'SIN TAPA', 540, 560, 100, YEL, ease(t, ws(22) - 0.1, 0.2), fam='Luckiest Guy', outline=10, glow=True)

def climber(t, t0, t1, y0=1240, y1=RIM + 40):
    p = ease(t, t0, t1 - t0) if t1 > t0 else 1
    y = lerp(y0, y1, p); return wall_x(y, 1) - 40, y, p

def grab_lines(cr, t, cx, cy, p, a=1.0, miss=False):
    for i, src in enumerate((6, 3)):
        sx, sy = BX + INSIDE[src][0] + 40, INSIDE[src][1] - 40
        tx, ty = (cx - 20, cy + 50) if not miss else (lerp(sx, cx, 0.7), lerp(sy, cy, 0.7) + 60)
        q = clamp(p)
        cr.new_path(); cr.move_to(sx, sy); cr.line_to(lerp(sx, tx, q), lerp(sy, ty, q)); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        stroke(cr, GRAY, a, 12)
        cr.new_path(); cr.arc(lerp(sx, tx, q), lerp(sy, ty, q), 16, 0, 2 * math.pi); cr.set_source_rgba(*GRAY, a); cr.fill()

def scene_D(cr, t):  # 3-4: climbs to the rim, others grab its leg, pull it down
    bucket(cr); crowd(cr, t, skip=(9, 6, 3), claws=ease(t, ws(33) - 0.3, 0.3))
    crab(cr, BX + INSIDE[6][0], INSIDE[6][1], 0.72, GRAY, False, 1, t, claws=1)
    crab(cr, BX + INSIDE[3][0], INSIDE[3][1], 0.72, GRAY, False, 1, t, claws=1)
    tdown = ws(39) - 0.15
    if t < tdown:
        x, y, p = climber(t, ws(26) - 0.2, ws(29))
        g = ease(t, ws(33) - 0.2, 0.4)
        if g > 0: grab_lines(cr, t, x, y, g)
        crab(cr, x, y, 0.8, WHITE, True, 1, t * (1 if p < 1 else 0.3), rot=-1.2)
        if p >= 1:
            s = spring(t, ws(29) - 0.1, 8, 12)
            text(cr, 'EL BORDE', 540, 600, 96, WHITE, clamp(s) * (1 - ease(t, ws(33) - 0.2, 0.2)), fam='Luckiest Guy', outline=10)
        if g > 0:
            text(cr, '¡LO AGARRAN!', 540, 600, 100, RED, g, fam='Luckiest Guy', outline=10)
    else:
        q = ease(t, tdown, 0.45)
        x = lerp(wall_x(RIM + 40, 1) - 40, BX + 40, q); y = lerp(RIM + 40, 1110, q)
        grab_lines(cr, t, x, y, 1 - q)
        crab(cr, x, y, 0.8, WHITE, True, 1, t, rot=lerp(-1.2, 3.1, q))
        s = spring(t, tdown, 8, 12)
        text(cr, 'Y LO BAJAN', 540, 620, 130, RED, clamp(s), fam='Luckiest Guy', outline=12, scale=lerp(1.5, 1, clamp(s)))
    bucket(cr, front=True)

def scene_E(cr, t):  # 5: not malice, fear of being alone
    bucket(cr); crowd(cr, t * 0.4, skip=(9,)); crab(cr, BX, 1100, 0.8, WHITE, True, 1, t * 0.4, rot=3.1); bucket(cr, front=True)
    if t < ws(43) - 0.1:
        s = spring(t, ws(42) - 0.2, 8, 12)
        text(cr, 'NO ES MALDAD', 540, 620, 104, WHITE, clamp(s), fam='Luckiest Guy', outline=10)
    else:
        s = spring(t, ws(44) - 0.15, 8, 12)
        text(cr, 'ES MIEDO', 540, 580, 140, YEL, clamp(s), fam='Luckiest Guy', outline=12, glow=True)
        if t > ws(47) - 0.15:
            text(cr, 'a quedarse solos', 540, 720, 64, (0.8, 0.8, 0.8), ease(t, ws(47) - 0.15, 0.3), bold=False)
        # little '?' over gray crabs
        for i in (0, 2, 4, 7):
            dx, y = INSIDE[i]
            text(cr, '?', BX + dx + 30, y - 90 - 8 * math.sin(t * 5 + i), 50, (0.6, 0.6, 0.6), ease(t, ws(44) + i * 0.08, 0.3), fam='Luckiest Guy')

def scene_F(cr, t):  # 6: now think about you
    s = spring(t, PS[6] - 0.1, 7, 10)
    pawn(cr, 540, GROUND, 380 * clamp(s), WHITE, True)
    if t > ws(54) - 0.15:
        s2 = spring(t, ws(54) - 0.15, 8, 12)
        text(cr, 'TÚ', 540, 680, 200, YEL, clamp(s2), fam='Luckiest Guy', outline=12, glow=True, scale=lerp(1.5, 1, clamp(s2)))

def scene_G(cr, t):  # 7-8: what people say
    gym = t < PS[8] - 0.1
    pawn(cr, 330, GROUND, 330, WHITE, True)
    pawn(cr, 820, GROUND, 290, GRAY); pawn(cr, 960, GROUND, 250, GRAY, a=0.7)
    if gym:
        dumbbell(cr, 330, GROUND - 400 - 20 * abs(math.sin(t * 4)), 1.1, 1)
        if t > ws(59) - 0.2: text(cr, 'VOY A ENTRENAR', 330, 840, 56, WHITE, ease(t, ws(59) - 0.2, 0.2), fam='Luckiest Guy', outline=6)
        if t > ws(63) - 0.15:
            s = spring(t, ws(63) - 0.15, 8, 12)
            bubble(cr, 600, 620, 820, 240, clamp(s), ['«¿TÚ? ESO NO TE DURA', 'NI UNA SEMANA»'], col=GRAY, tcol=RED, size=56)
    else:
        laptop(cr, 330, GROUND - 420, 1.2, 1)
        if t > ws(72) - 0.2: text(cr, 'ALGO MÍO', 330, 840, 60, WHITE, ease(t, ws(72) - 0.2, 0.2), fam='Luckiest Guy', outline=6)
        if t > ws(75) - 0.15:
            s = spring(t, ws(75) - 0.15, 8, 12)
            bubble(cr, 600, 620, 800, 200, clamp(s), ['«MEJOR ALGO SEGURO»'], col=GRAY, tcol=RED, size=60)

def scene_H(cr, t):  # 9: they laugh, poke, you sink to the bottom
    # climbing meter on the left, pawn slides down
    mx = 200; top, bot = 520, GROUND - 20
    cr.new_path(); cr.move_to(mx, top); cr.line_to(mx, bot); stroke(cr, (0.35, 0.35, 0.35), 1, 8, [16, 12])
    hits = [ws(80) - 0.1, ws(84) - 0.1, ws(87) - 0.1]
    lvl = 0.75 - 0.2 * sum(ease(t, h, 0.3) for h in hits) - 0.15 * ease(t, ws(91) - 0.2, 0.4)
    y = lerp(bot, top, max(0, lvl))
    pawn(cr, mx + 90, y + 60, 160, WHITE, True)
    cr.new_path(); cr.move_to(mx - 30, y + 60); cr.line_to(mx + 30, y + 60); stroke(cr, YEL, 1, 6)
    for i, (h, lab) in enumerate(zip(hits, ['JA JA', '¿TÚ?', 'BAH'])):
        if t > h:
            s = spring(t, h, 8, 12)
            x = 620 + (i - 1) * 120; yy = 720 + i * 170
            pawn(cr, x + 190, GROUND, 220, GRAY, a=0.8) if i == 0 else None
            bubble(cr, x, yy, 320, 120, clamp(s), [lab], col=GRAY, tcol=(0.75, 0.75, 0.75), size=58)
    if t > ws(91) - 0.2:
        s = spring(t, ws(91) - 0.2, 8, 12)
        text(cr, 'AL FONDO', 600, 560, 120, RED, clamp(s), fam='Luckiest Guy', outline=10)

def scene_I(cr, t):  # 10-11: no need to hate; stop asking permission -> climbs out
    bucket(cr); crowd(cr, t, skip=(9, 6, 3), claws=1)
    crab(cr, BX + INSIDE[6][0], INSIDE[6][1], 0.72, GRAY, False, 1, t, claws=1)
    crab(cr, BX + INSIDE[3][0], INSIDE[3][1], 0.72, GRAY, False, 1, t, claws=1)
    t0 = ws(99) - 0.2; t1 = ws(104) + 0.3
    if t < t0:
        crab(cr, BX, 1100, 0.8, WHITE, True, 1, t)
        if t > ws(95) - 0.2:
            s = spring(t, ws(95) - 0.2, 8, 12)
            text(cr, 'NO HACE FALTA', 540, 560, 90, WHITE, clamp(s), fam='Luckiest Guy', outline=8)
            text(cr, 'ODIAR A NADIE', 540, 680, 90, WHITE, clamp(s), fam='Luckiest Guy', outline=8)
    else:
        p = ease(t, t0, t1 - t0)
        if p < 0.6:
            q = p / 0.6; y = lerp(1100, RIM - 10, q); x = lerp(BX, wall_x(y, 1) - 30, q); rot = -1.2 * q
        else:
            q = (p - 0.6) / 0.4; x = lerp(wall_x(RIM, 1) - 30, 960, q); y = lerp(RIM - 10, GROUND - 40, q) - math.sin(q * math.pi) * 160; rot = lerp(-1.2, 0, q)
        grab_lines(cr, t, x, y, ease(t, t0 + 0.3, 0.5) * (1 - ease(t, t1, 0.5)), miss=True)
        crab(cr, x, y, 0.7, WHITE, True, 1, t, rot=rot, claws=1 if p >= 1 else 0)
        s = spring(t, ws(102) - 0.15, 8, 12)
        text(cr, 'SIN PEDIR', 540, 560, 110, WHITE, clamp(s), fam='Luckiest Guy', outline=10)
        text(cr, 'PERMISO', 540, 700, 140, YEL, clamp(s), fam='Luckiest Guy', outline=12, glow=True)
        if p >= 1:
            for k in range(3): spark(cr, 960 + (k - 1) * 70, GROUND - 160 - 20 * k, 0.8 + 0.3 * math.sin(t * 8 + k), 0.9)
    bucket(cr, front=True)

def scene_J(cr, t):  # 12-13: comment trigger + subtle follow, then loop
    if t < PS[13] - 0.1:
        s = spring(t, PS[12] - 0.1, 8, 12)
        bubble(cr, 540, 640, 900, 300, clamp(s), ['¿QUÉ FRASE', 'TE HA BAJADO', 'DEL BORDE?'], col=YEL, tcol=WHITE, size=72)
        if t > ws(107) - 0.1:
            bob = math.sin(t * 9) * 16
            arrow(cr, 540, 1000 + bob, 540, 1200 + bob, YEL, 1)
            text(cr, 'COMENTARIOS', 540, 1280, 70, YEL, ease(t, ws(107) - 0.1, 0.2), fam='Luckiest Guy', outline=8)
    else:
        bucket(cr, 0.6); crowd(cr, t, 0.5, skip=(9,)); bucket(cr, 0.5, front=True)
        crab(cr, 960, GROUND - 40, 0.7, WHITE, True, 1, t)
        if t > ws(121) - 0.2:
            s = spring(t, ws(121) - 0.2, 8, 12)
            text(cr, 'SIGUE TREPANDO', 540, 560, 104, YEL, clamp(s), fam='Luckiest Guy', outline=10, glow=True)
        if t > ws(125) - 0.2:
            clockface(cr, 540, 760, 90, t, ease(t, ws(125) - 0.2, 0.3), spin=(t - ws(125)) * 0.2, label=None)
            text(cr, 'CADA NOCHE', 540, 900, 64, WHITE, ease(t, ws(126) - 0.2, 0.3), fam='Luckiest Guy', outline=8)

def scene_K(cr, t):  # 14: loop
    bucket(cr); crowd(cr, t, skip=(9,)); crab(cr, BX, 1100, 0.8, WHITE, True, 1, t); bucket(cr, front=True)
    k = ease(t, PS[14] - 0.15, 0.3)
    text(cr, 'RECUERDA:', 540, 640, 140, WHITE, k, fam='Luckiest Guy', outline=12)

SCENES = [(0, scene_A), (1, scene_B), (2, scene_C), (3, scene_D), (5, scene_E), (6, scene_F), (7, scene_G), (9, scene_H),
          (10, scene_I), (12, scene_J), (14, scene_K)]
