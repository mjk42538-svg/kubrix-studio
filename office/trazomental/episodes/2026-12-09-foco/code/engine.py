# TrazoMental engine v2 — "glow noir" look (user reference: the snake/saw Short, 6 Dec 2026).
# Charcoal radial background, glowing white flat vector figures, ONE red accent, 1–3 word captions low-centre
# with the key word in red, monospace HUD labels at the top, ECG HUD, red radial flashes on beats, real bloom.
import cairo, json, math, sys, subprocess, os
import numpy as np
from PIL import Image, ImageFilter
W, H, FPS = 1080, 1920, 30
D = json.load(open('work/timing.json'))
WORDS = D['words']; PH = D['phrases']; DUR = D['duration']
P = [p['start'] for p in PH]
def ws(i): return WORDS[i]['s']
def we(i): return WORDS[i]['e']
NF = int(math.ceil((DUR + 0.35) * FPS))

WHITE = (0.96, 0.96, 0.95); GRAY = (0.36, 0.36, 0.38); DIM = (0.22, 0.22, 0.24)
RED = (0.88, 0.13, 0.17); DARK = (0.07, 0.07, 0.08)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, x): return a + (b - a) * x
def ease(t, t0, d=0.4):
    x = clamp((t - t0) / d); return 1 - (1 - x) ** 3
def spring(t, t0, k=7.0, w=10.0):
    x = t - t0
    if x <= 0: return 0.0
    return 1 - math.exp(-k * x) * math.cos(w * x)
def pulse(t, t0, d=0.5):
    x = (t - t0) / d
    return 0.0 if x < 0 or x > 1 else (1 - x) ** 2

# ---------- background (precomputed) ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.42) / (H * 0.55)) ** 2)
_g = np.clip(1 - _r, 0, 1) ** 1.6
BG = np.stack([0.018 + 0.085 * _g, 0.018 + 0.085 * _g, 0.022 + 0.09 * _g], -1)       # charcoal spotlight
REDBG = np.stack([0.02 + 0.55 * _g, 0.01 + 0.03 * _g, 0.012 + 0.04 * _g], -1)        # red radial flash
del yy, xx, _r

# ---------- drawing helpers ----------
def font(cr, size, fam='Inter', bold=True):
    cr.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)

def text(cr, s, x, y, size, col=WHITE, a=1.0, fam='Inter', bold=True, anchor='c', scale=1.0, spacing=0):
    if a <= 0.01 or not s: return 0
    cr.save(); font(cr, size, fam, bold)
    if spacing:
        widths = [cr.text_extents(ch).x_advance for ch in s]; tw = sum(widths) + spacing * (len(s) - 1)
        x0 = x - tw / 2 if anchor == 'c' else (x if anchor == 'l' else x - tw)
        ext = cr.text_extents('H'); oy = -ext.y_bearing / 2
        cr.set_source_rgba(*col, a)
        for ch, wd in zip(s, widths):
            cr.move_to(x0, y + oy); cr.show_text(ch); x0 += wd + spacing
        cr.restore(); return tw
    ext = cr.text_extents(s)
    cr.translate(x, y); cr.scale(scale, scale)
    ox = -ext.x_bearing - ext.width / 2 if anchor == 'c' else (-ext.x_bearing if anchor == 'l' else -ext.x_bearing - ext.width)
    oy = -ext.y_bearing - ext.height / 2
    cr.move_to(ox, oy); cr.set_source_rgba(*col, a); cr.show_text(s)
    cr.restore(); return ext.x_advance * scale

def rrect(cr, x, y, w, h, r):
    cr.new_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cr.close_path()

def stroke(cr, col=WHITE, a=1.0, lw=3.0, dash=None):
    cr.set_source_rgba(*col, a); cr.set_line_width(lw); cr.set_dash(dash or []); cr.stroke(); cr.set_dash([])

def fill(cr, col=WHITE, a=1.0): cr.set_source_rgba(*col, a); cr.fill()

def figure(cr, x, base, h, col=WHITE, a=1.0, cap=False, glasses=False, marks=0, mark_glow=0.0, lean=0.0, sy=1.0):
    """Ref-style figure: rounded body + round head (no limbs)."""
    if a <= 0.01: return
    cr.save(); cr.translate(x, base); cr.rotate(lean); cr.scale(1, sy)
    w = h * 0.42; r = h * 0.16
    cr.new_path(); cr.move_to(-w / 2, 0)
    cr.curve_to(-w / 2, -h * 0.3, -w * 0.36, -h * 0.58, 0, -h * 0.62)
    cr.curve_to(w * 0.36, -h * 0.58, w / 2, -h * 0.3, w / 2, 0); cr.close_path()
    fill(cr, col, a)
    hy = -h * 0.62 - r * 1.05
    cr.new_path(); cr.arc(0, hy, r, 0, 2 * math.pi); fill(cr, col, a)
    if cap:
        rrect(cr, -r * 1.05, hy - r * 1.05, r * 2.1, r * 0.55, r * 0.15); fill(cr, DIM, a)
        rrect(cr, -r * 1.35, hy - r * 0.6, r * 2.7, r * 0.18, r * 0.09); fill(cr, DIM, a)
    if glasses:
        for gx in (-r * 0.42, r * 0.42):
            cr.new_path(); cr.arc(gx, hy + r * 0.05, r * 0.3, 0, 2 * math.pi); stroke(cr, DARK, a, r * 0.12)
        cr.new_path(); cr.move_to(-r * 0.12, hy); cr.line_to(r * 0.12, hy); stroke(cr, DARK, a, r * 0.1)
    MK = [(-0.12, -0.25, 0.5), (0.1, -0.4, -0.4), (0.05, -0.12, 0.2), (-0.06, -0.5, -0.8), (0.14, -0.2, 0.9), (-0.15, -0.38, 0.1)]
    for k in range(min(marks, len(MK))):
        mx, my, an = MK[k]
        cr.save(); cr.translate(mx * h, my * h); cr.rotate(an)
        cr.new_path(); cr.move_to(-h * 0.06, 0); cr.line_to(h * 0.06, 0)
        stroke(cr, RED, a, h * 0.022)
        if mark_glow > 0:
            cr.new_path(); cr.move_to(-h * 0.06, 0); cr.line_to(h * 0.06, 0); stroke(cr, (1, 0.5, 0.4), a * mark_glow, h * 0.05)
        cr.restore()
    cr.restore()

# ---- bomber, top view. local units: wingspan 600, nose y=-260, tail y=+240 ----
HOLES = [(-150, -22), (152, -18), (-238, -2), (240, 2), (-92, 4), (95, 6), (-182, -34), (186, -30), (-262, 8), (265, 10),
         (2, 40), (10, 92), (-12, 124), (6, -6), (-8, 66), (-72, 206), (78, 210), (-102, 214), (104, 216), (2, 196),
         (-122, -10), (124, -6), (-210, -18), (212, -14)]
ENGINES = [(-200, -78), (-110, -88), (110, -88), (200, -78)]

def plane(cr, cx, cy, s=1.0, rot=0.0, a=1.0, holes=0, hole_a=1.0, armor=None, armor_a=0.0, hit_engine=None, col=WHITE):
    if a <= 0.01: return
    cr.save(); cr.translate(cx, cy); cr.rotate(rot); cr.scale(s, s)
    # wings
    cr.new_path(); cr.move_to(-32, -72); cr.line_to(-300, -14); cr.curve_to(-312, -6, -312, 14, -298, 18)
    cr.line_to(-32, 26); cr.line_to(32, 26); cr.line_to(298, 18); cr.curve_to(312, 14, 312, -6, 300, -14)
    cr.line_to(32, -72); cr.close_path(); fill(cr, col, a)
    # tailplane
    cr.new_path(); cr.move_to(-20, 182); cr.line_to(-128, 212); cr.curve_to(-136, 222, -130, 234, -120, 234)
    cr.line_to(120, 234); cr.curve_to(130, 234, 136, 222, 128, 212); cr.line_to(20, 182); cr.close_path(); fill(cr, col, a)
    # fuselage
    cr.save(); cr.scale(1, 7.2); cr.new_path(); cr.arc(0, -1.5, 36, 0, 2 * math.pi); cr.restore(); fill(cr, col, a)
    # engines + props
    for ex, ey in ENGINES:
        rrect(cr, ex - 15, ey - 40, 30, 78, 13); fill(cr, col, a)
        cr.new_path(); cr.move_to(ex - 34, ey - 44); cr.line_to(ex + 34, ey - 44); stroke(cr, GRAY, a, 5)
    # cockpit glass
    cr.save(); cr.scale(1, 1.6); cr.new_path(); cr.arc(0, -138, 17, 0, 2 * math.pi); cr.restore(); fill(cr, DIM, a)
    # panel lines
    for yl in (-60, 30, 120):
        cr.new_path(); cr.move_to(-30, yl); cr.line_to(30, yl); stroke(cr, (0.75, 0.75, 0.75), a, 2)
    if armor and armor_a > 0:
        for (ax, ay, ar) in armor:
            cr.new_path(); cr.arc(ax, ay, ar, 0, 2 * math.pi); stroke(cr, RED, a * armor_a, 7)
            cr.new_path(); cr.arc(ax, ay, ar + 14, 0, 2 * math.pi); stroke(cr, RED, a * armor_a * 0.35, 3, [10, 10])
    if hit_engine is not None:
        ex, ey = ENGINES[hit_engine]
        cr.new_path(); cr.arc(ex, ey - 6, 12, 0, 2 * math.pi); fill(cr, RED, a)
    for k in range(min(holes, len(HOLES))):
        hx, hy = HOLES[k]
        cr.new_path(); cr.arc(hx, hy, 9, 0, 2 * math.pi); fill(cr, RED, a * hole_a)
        cr.new_path(); cr.arc(hx, hy, 4, 0, 2 * math.pi); fill(cr, DARK, a * hole_a)
    cr.restore()

def plane_outline(cr, cx, cy, s, a, rot=0.0):
    cr.save(); cr.translate(cx, cy); cr.rotate(rot); cr.scale(s, s)
    cr.new_path(); cr.move_to(-32, -72); cr.line_to(-300, -14); cr.line_to(-298, 18); cr.line_to(-32, 26)
    cr.line_to(-20, 182); cr.line_to(-128, 212); cr.line_to(-120, 234); cr.line_to(120, 234); cr.line_to(128, 212)
    cr.line_to(20, 182); cr.line_to(32, 26); cr.line_to(298, 18); cr.line_to(300, -14); cr.line_to(32, -72)
    cr.line_to(20, -230); cr.curve_to(10, -262, -10, -262, -20, -230); cr.close_path()
    cr.restore(); stroke(cr, (0.6, 0.6, 0.62), a, 4, [12, 10])

def label(cr, s, y=250, a=1.0, red_word=None, box=True, underline=0.0):
    """Monospace HUD label at the top, optional box and red underline (ref: 'EL EFECTO DEL CABALLO SALVAJE')."""
    if a <= 0.01: return
    font(cr, 34, 'DejaVu Sans Mono', True)
    sp = 6; widths = [cr.text_extents(ch).x_advance for ch in s]; tw = sum(widths) + sp * (len(s) - 1)
    x0 = 540 - tw / 2
    if box:
        rrect(cr, x0 - 26, y - 34, tw + 52, 68, 10); fill(cr, (0.04, 0.04, 0.05), 0.85 * a); rrect(cr, x0 - 26, y - 34, tw + 52, 68, 10); stroke(cr, (0.55, 0.55, 0.55), a, 2.5)
    x = x0; ext = cr.text_extents('H')
    words = s.split(' '); idx = 0
    for wi, wd_ in enumerate(words):
        col = WHITE if wd_ != red_word else RED
        for ch in wd_:
            cr.move_to(x, y - ext.y_bearing / 2); cr.set_source_rgba(*col, a); cr.show_text(ch); x += widths[idx] + sp; idx += 1
        if wi < len(words) - 1: x += widths[idx] + sp; idx += 1
    if underline > 0:
        cr.new_path(); cr.move_to(x0, y + 34); cr.line_to(x0 + tw * underline, y + 34); stroke(cr, RED, a, 5)

def ecg(cr, t, y=150, a=1.0, flat=False, fast=False):
    """Heart-monitor HUD (ref uses it for tension)."""
    if a <= 0.01: return
    rrect(cr, 380, y - 38, 320, 76, 12); fill(cr, (0.03, 0.03, 0.04), 0.9 * a); rrect(cr, 380, y - 38, 320, 76, 12); stroke(cr, (0.5, 0.5, 0.5), a, 2.5)
    # heart
    hx, hy = 412, y; beat = 1 + 0.18 * pulse((t * (2.2 if fast else 1.3)) % 1, 0, 0.35) * (0 if flat else 1)
    cr.save(); cr.translate(hx, hy); cr.scale(beat, beat); cr.new_path()
    cr.move_to(0, 12); cr.curve_to(-22, -4, -12, -22, 0, -10); cr.curve_to(12, -22, 22, -4, 0, 12); cr.close_path(); fill(cr, RED, a); cr.restore()
    cr.new_path(); x0, x1 = 440, 684
    for i in range(0, 121):
        x = lerp(x0, x1, i / 120)
        ph = ((x - x0) / 80 - t * (2.2 if fast else 1.3)) % 1
        v = 0 if flat else (-22 if 0.45 < ph < 0.5 else (16 if 0.5 < ph < 0.55 else (-6 if 0.3 < ph < 0.36 else 0)))
        (cr.move_to if i == 0 else cr.line_to)(x, y + v)
    stroke(cr, RED, a, 3)

def arrow(cr, x0, y0, x1, y1, col=RED, a=1.0, lw=12, head=44):
    cr.new_path(); cr.move_to(x0, y0); cr.line_to(x1, y1); cr.set_line_cap(cairo.LINE_CAP_ROUND); stroke(cr, col, a, lw)
    an = math.atan2(y1 - y0, x1 - x0)
    cr.new_path(); cr.move_to(x1 + 8 * math.cos(an), y1 + 8 * math.sin(an))
    cr.line_to(x1 + head * math.cos(an + 2.6), y1 + head * math.sin(an + 2.6)); cr.line_to(x1 + head * math.cos(an - 2.6), y1 + head * math.sin(an - 2.6))
    cr.close_path(); fill(cr, col, a)

# ---------------- captions: 1–3 words, low centre, key word red ----------------
KEY = set(); CAP = []
def build_caps():
    for p in PH:
        c0 = p['w0']
        for i in range(p['w0'], p['w1'] + 1):
            w = WORDS[i]['w']
            if i == p['w1'] or i - c0 >= 2 or (w[-1] in ',.:?…' and i - c0 >= 0 and len(w) > 3):
                CAP.append({'w0': c0, 'w1': i, 'start': WORDS[c0]['s'], 'end': WORDS[i]['e']}); c0 = i + 1
def norm(w): return ''.join(ch for ch in w.lower() if ch.isalpha() or ch in 'áéíóúñü')
CAP_Y = 1330; CAP_FROM = 1.35
def captions(cr, t):
    if t < CAP_FROM: return
    k = max([i for i, c in enumerate(CAP) if c['start'] - 0.08 <= t] or [-1])
    if k < 0: return
    c = CAP[k]; nxt = CAP[k + 1]['start'] if k + 1 < len(CAP) else DUR + 1
    if t > c['end'] + 0.7 and t < nxt - 0.08: return
    items = [(i, WORDS[i]['w'].strip('"“”').upper(), norm(WORDS[i]['w']) in KEY) for i in range(c['w0'], c['w1'] + 1) if t >= WORDS[i]['s'] - 0.08]
    if not items: return
    size = 76; font(cr, size, 'Inter', True)
    wds = [cr.text_extents(s).x_advance + 22 for _, s, _ in items]; tw = sum(wds) - 22
    sc = min(1.0, 960 / max(1, tw)); x = 540 - tw * sc / 2
    pop = spring(t, c['start'] - 0.08, 10, 16); s_all = (0.82 + 0.18 * pop) * sc
    for (i, s, key), wd in zip(items, wds):
        vis = t >= WORDS[i]['s'] - 0.08
        if vis:
            text(cr, s, x + (wd - 22) * sc / 2, CAP_Y, size, RED if key else WHITE, clamp((t - WORDS[i]['s'] + 0.08) * 12), 'Inter', True, scale=s_all)
        x += wd * sc

def watermark(cr):
    text(cr, 'TRAZOMENTAL', 540, 1560, 24, (0.42, 0.42, 0.44), 0.9, 'Inter', True, spacing=7)

# ---------------- compositor ----------------
SCENES = []   # list of (start_time, fn)
FLASH = []    # list of (t0, dur, strength) red radial flashes
SHAKE = []    # list of (t0, dur, amp)
def frame_np(t):
    idx = 0
    for j, (st, fn) in enumerate(SCENES):
        if t >= st: idx = j
    st, fn = SCENES[idx]
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); cr = cairo.Context(surf)
    cr.set_source_rgb(0, 0, 0); cr.paint()
    sh = sum(amp * pulse(t, t0, d) for t0, d, amp in SHAKE)
    punch = 1 + 0.05 * (1 - ease(t, st, 0.22)) if idx else 1.0
    zoom = punch * (1 + 0.012 * (t - st))
    cr.save(); cr.translate(540 + sh * math.sin(t * 91), 820 + sh * math.cos(t * 77)); cr.scale(zoom, zoom); cr.translate(-540, -820)
    fn(cr, t); cr.restore()
    captions(cr, t); watermark(cr)
    buf = np.frombuffer(surf.get_data(), np.uint8).reshape(H, W, 4)[:, :, :3][:, :, ::-1].astype(np.float32) / 255
    # bloom
    small = Image.fromarray((buf * 255).astype(np.uint8)).resize((W // 6, H // 6), Image.BILINEAR)
    g1 = np.asarray(small.filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR), np.float32) / 255
    g2 = np.asarray(small.filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BILINEAR), np.float32) / 255
    fl = clamp(sum(s * (1 - (1 - pulse(t, t0, d)) ** 0.6) for t0, d, s in FLASH))
    bg = BG * (1 - fl) + REDBG * fl
    out = 1 - (1 - bg) * (1 - buf)
    out = out + 0.55 * g1 + 0.45 * g2
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)

def main():
    if len(sys.argv) > 2 and sys.argv[1] == 'stills':
        os.makedirs('stills', exist_ok=True)
        for s in sys.argv[2].split(','):
            Image.fromarray(frame_np(float(s))).save(f'stills/s_{float(s):05.2f}.png')
        return
    out = sys.argv[1] if len(sys.argv) > 1 else 'out/video.mp4'
    f0, f1 = 0, NF
    if len(sys.argv) > 3: f0, f1 = int(sys.argv[2]), int(sys.argv[3])
    ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        ff.stdin.write(frame_np(f / FPS).tobytes())
        if f % 150 == 0: print(f, '/', f1, flush=True)
    ff.stdin.close(); ff.wait()
