"""Shared 2D cast framework: rig drawing, period head/hat fx, feminine + masculine face features, idle life,
hand springs, per-frame PNG + hands.json writer. The film's cast.py sets OUTFIT, pose(), optional HAND_PROP / DRAW_EXTRA,
then calls main().   python3 cast.py OUT [who ...]   |   SHEET=1 python3 cast.py sheet.png"""
import sys, os, math, json, random, copy
import numpy as np, cairo
import rig as R, stickman as S
from lipsync import analyse

CW, CH, CX = 768, 1024, 384
MPP = 2.25 / CH
INK = R.INK
OPEN, VIS = analyse(np.frombuffer(open(os.path.join(FILMDIR, 'vo16.raw'), 'rb').read(), np.int16), FPS, NF + 2)
GREY = (0.7, 0.7, 0.77)
def sm(a, b, t): t = min(1, max(0, (t - a) / (b - a))); return t * t * (3 - 2 * t)
def talking(who, t): return any(w == who and a <= t <= b for w, a, b in DIALOGUE)


# ---------------------------------------------------------------- 2D period details
def bun_hair(col, messy=0.0):
    def fx(c, hx, hy, r):
        c.save(); c.translate(hx, hy)
        c.new_path(); c.arc(0, -r * 1.05, r * 0.42, 0, 6.3); S.stroke_fill(c, col, 7)                     # the bun
        c.set_source_rgba(0.5, 0.5, 0.6, 0.5); c.set_line_width(3)
        for k in range(3): c.new_path(); c.arc(0, -r * 1.05, r * (0.15 + 0.09 * k), 3.6, 5.8); c.stroke()
        for s in (-1, 1):                                                                                  # swept-back sides
            c.new_path(); c.move_to(0, -r * 0.98); c.curve_to(s * r * 0.7, -r * 1.0, s * r * 1.06, -r * 0.6, s * r * 1.06, -r * 0.05)
            c.line_to(s * r * 0.86, -r * 0.1); c.curve_to(s * r * 0.84, -r * 0.5, s * r * 0.45, -r * 0.72, 0, -r * 0.8); c.close_path()
            S.stroke_fill(c, col, 6)
        if messy:
            c.set_source_rgb(*INK); c.set_line_width(4)
            for x, a in ((-0.3, -2.0), (0.2, -1.2), (0.5, -0.9)):
                c.move_to(x * r, -r * 0.95); c.curve_to(x * r + math.cos(a) * r * 0.3, -r * 1.3, x * r + math.cos(a) * r * 0.5, -r * 1.35, x * r + math.cos(a) * r * 0.6, -r * 1.15); c.stroke()
        c.restore()
    return fx


def wrinkles(c, hx, hy, r):
    c.set_source_rgba(*INK, 0.55); c.set_line_width(3.5)
    for s in (-1, 1):
        for k in range(2):
            c.new_path(); c.arc(hx + s * r * 0.62, hy + r * 0.2, r * (0.1 + 0.06 * k), (0.4 if s > 0 else 2.2), (1.0 if s > 0 else 2.8)); c.stroke()
    c.new_path(); c.move_to(hx - r * 0.2, hy - r * 0.55); c.line_to(hx + r * 0.2, hy - r * 0.55); c.stroke()


def lace_collar(c, hx, hy, r):
    y = hy + r * 0.98
    for k in range(-3, 4):
        c.new_path(); c.arc(hx + k * r * 0.14, y, r * 0.1, 0, math.pi); S.stroke_fill(c, (0.98, 0.96, 0.9), 3)
    c.new_path(); c.arc(hx, y + r * 0.12, r * 0.07, 0, 6.3); S.stroke_fill(c, (0.98, 0.8, 0.3), 3)        # cameo brooch


def specs(c, hx, hy, r):
    ey = hy + 0.18 * r; ex = 0.36 * r
    c.set_source_rgb(0.75, 0.6, 0.2); c.set_line_width(6)
    for s in (-1, 1): c.new_path(); c.arc(hx + s * ex, ey, 0.19 * r, 0, 6.3); c.stroke()
    c.move_to(hx - ex + 0.19 * r, ey); c.line_to(hx + ex - 0.19 * r, ey); c.stroke()


def bonnet(col, ribbon):
    def fx(c, hx, hy, r):
        c.new_path(); c.arc(hx, hy - r * 0.15, r * 1.16, math.pi * 1.02, math.pi * 1.98); c.line_to(hx + r * 1.12, hy + r * 0.1)
        c.curve_to(hx + r * 0.6, hy - r * 0.6, hx - r * 0.6, hy - r * 0.6, hx - r * 1.12, hy + r * 0.1); c.close_path(); S.stroke_fill(c, col, 7)
        c.set_source_rgb(*ribbon); c.set_line_width(9)
        c.move_to(hx - r * 1.05, hy + r * 0.1); c.curve_to(hx - r * 0.9, hy + r * 0.8, hx - r * 0.3, hy + r * 1.05, hx, hy + r * 1.05); c.stroke()
        c.move_to(hx + r * 1.05, hy + r * 0.1); c.curve_to(hx + r * 0.9, hy + r * 0.8, hx + r * 0.3, hy + r * 1.05, hx, hy + r * 1.05); c.stroke()
        for s in (-1, 1): c.new_path(); c.arc(hx + s * r * 0.15, hy + r * 1.08, r * 0.12, 0, 6.3); S.stroke_fill(c, ribbon, 4)
    return fx


def tophat(col, band, h=1.0, brim=1.25):
    def fx(c, hx, hy, r):
        c.new_path(); c.rectangle(hx - r * 0.62, hy - r * (0.85 + 1.0 * h), r * 1.24, r * 1.0 * h); S.stroke_fill(c, col, 7)
        c.new_path(); c.rectangle(hx - r * 0.62, hy - r * 1.05, r * 1.24, r * 0.2); S.stroke_fill(c, band, 5)
        c.new_path(); c.save(); c.translate(hx, hy - r * 0.86); c.scale(r * brim, r * 0.16); c.arc(0, 0, 1, 0, 6.3); c.restore(); S.stroke_fill(c, col, 7)
    return fx


def boater(c, hx, hy, r):
    c.new_path(); c.rectangle(hx - r * 0.6, hy - r * 1.32, r * 1.2, r * 0.42); S.stroke_fill(c, (0.95, 0.85, 0.5), 6)
    c.new_path(); c.rectangle(hx - r * 0.6, hy - r * 1.06, r * 1.2, r * 0.14); S.stroke_fill(c, (0.85, 0.12, 0.15), 4)
    c.new_path(); c.save(); c.translate(hx, hy - r * 0.9); c.scale(r * 1.4, r * 0.15); c.arc(0, 0, 1, 0, 6.3); c.restore(); S.stroke_fill(c, (0.95, 0.85, 0.5), 6)


def flatcap(col):
    def fx(c, hx, hy, r):
        c.new_path(); c.arc(hx, hy - r * 0.55, r * 0.98, math.pi * 1.05, math.pi * 1.95); c.close_path(); S.stroke_fill(c, col, 7)
        c.new_path(); c.save(); c.translate(hx + r * 0.35, hy - r * 0.58); c.scale(r * 0.75, r * 0.14); c.arc(0, 0, 1, 0, 6.3); c.restore(); S.stroke_fill(c, col, 6)
    return fx


def mustache(col, curl=False):
    def fx(c, hx, hy, r):
        for s in (-1, 1):
            c.new_path(); c.move_to(hx, hy + r * 0.36)
            c.curve_to(hx + s * r * 0.2, hy + r * 0.24, hx + s * r * 0.45, hy + r * 0.3, hx + s * r * 0.55, hy + r * (0.22 if curl else 0.42))
            if curl: c.curve_to(hx + s * r * 0.66, hy + r * 0.1, hx + s * r * 0.5, hy + r * 0.05, hx + s * r * 0.5, hy + r * 0.16)
            c.curve_to(hx + s * r * 0.35, hy + r * 0.45, hx + s * r * 0.15, hy + r * 0.45, hx, hy + r * 0.42); c.close_path(); S.stroke_fill(c, col, 4)
    return fx


def cut_fx(c, hx, hy, r):
    c.set_source_rgb(0.9, 0.12, 0.12); c.set_line_width(7)
    c.move_to(hx + r * 0.25, hy - r * 0.62); c.line_to(hx + r * 0.55, hy - r * 0.48); c.stroke()
    c.new_path(); c.arc(hx + r * 0.6, hy - r * 0.42, r * 0.05, 0, 6.3); c.fill()


def idea_fx(k):
    def fx(c, hx, hy, r):
        if k <= 0: return
        s = 0.6 + 0.5 * min(1, k * 1.5); y = hy - r * (1.85 + 0.2 * k)
        c.new_path(); c.arc(hx + r * 0.9, y, r * 0.42 * s, 0, 6.3); S.stroke_fill(c, (1.0, 0.92, 0.3), 6)
        c.set_source_rgb(*INK); c.set_line_width(10); c.move_to(hx + r * 0.9, y - r * 0.24 * s); c.line_to(hx + r * 0.9, y + r * 0.06 * s); c.stroke()
        c.new_path(); c.arc(hx + r * 0.9, y + r * 0.2 * s, 5, 0, 6.3); c.fill()
        c.set_line_width(5)
        for a in range(6):
            aa = -math.pi / 2 + (a - 2.5) * 0.45
            c.move_to(hx + r * 0.9 + math.cos(aa) * r * 0.55 * s, y + math.sin(aa) * r * 0.55 * s); c.line_to(hx + r * 0.9 + math.cos(aa) * r * 0.75 * s, y + math.sin(aa) * r * 0.75 * s); c.stroke()
    return fx


def drips(c, hx, hy, r, t):
    for k in range(5):
        x = hx + (k - 2) * r * 0.35; y = hy + r * 0.6 + ((t * 2.2 + k * 0.37) % 1.0) * r * 1.2
        c.new_path(); c.move_to(x, y - 9); c.curve_to(x + 7, y, x + 6, y + 8, x, y + 8); c.curve_to(x - 6, y + 8, x - 7, y, x, y - 9); S.stroke_fill(c, (0.6, 0.85, 1.0), 3)


FAM = {'happy': ['happy', 'grin', 'happy'], 'shock': ['shock', 'gasp', 'shock'], 'worried': ['worried', 'gasp', 'worried'],
       'tired': ['tired', 'worried', 'tired'], 'confused': ['confused', 'skeptic', 'confused'], 'proud': ['proud', 'happy'],
       'grin': ['grin', 'happy'], 'skeptic': ['skeptic', 'bored', 'skeptic'], 'sad': ['tired', 'worried', 'tired']}


def life(P, who, f, L):
    t = f / FPS; ph = (sum(map(ord, who)) % 97) / 15.0
    P['bob'] = P.get('bob', 0.0) + 3.0 * math.sin(2 * math.pi * 0.32 * t + ph)
    P['breath'] = 0.012 * math.sin(2 * math.pi * 0.32 * t + ph)
    P['head_tilt'] = P.get('head_tilt', 0.0) + 0.04 * math.sin(0.7 * t + ph) + 0.02 * math.sin(1.9 * t)
    if f >= L['next']:
        rr = random.Random(f * 13 + len(who)); L['sacc'] = (rr.uniform(-0.3, 0.3), rr.uniform(-0.15, 0.15)); L['next'] = f + rr.randint(14, 40)
    lx, ly = P.get('look', (0, 0))
    P['look'] = (max(-1, min(1, lx + L['sacc'][0])), max(-1, min(1, ly + L['sacc'][1])))
    fam = P.get('fam')
    if P.get('expr_fix'): P['expr'] = P['expr_fix']
    elif fam:
        if fam != L['fam']: L['fam'] = fam; L['cur'] = FAM.get(fam, [fam])[0]; L['since'] = f; L['hold'] = 30
        elif f - L['since'] >= L['hold']:
            rr = random.Random(f * 7 + len(who)); opts = [x for x in FAM.get(fam, [fam]) if x != L['cur']] or [L['cur']]
            L['cur'] = rr.choice(opts); L['since'] = f; L['hold'] = rr.randint(24, 48)
        P['expr'] = L['cur']
    if P.get('blink') is None:
        bp = (f + 23 * len(who)) % 97
        P['blink'] = 1.0 if (bp < 3 or (bp in (8, 9) and (f // 97) % 3 == 0)) else 0.0


class Spring:
    def __init__(s, v, k=0.3, d=0.58): s.x = v; s.v = 0.0; s.k = k; s.d = d
    def step(s, t): s.v = s.v * s.d + (t - s.x) * s.k; s.x += s.v; return s.x




# ---------------------------------------------------------------- gendered faces (eyes sit at hx +- 0.36R, hy + 0.18R, r = 0.14R)
def fem_face(lip=(0.85, 0.25, 0.35), earring=(1.0, 0.82, 0.3)):
    """lashes, rosy cheeks, soft lip tint and earrings so women read as women."""
    def fx(c, hx, hy, r):
        ey = hy + 0.18 * r
        c.set_source_rgb(*INK); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for s in (-1, 1):
            ex = hx + s * 0.36 * r
            for k, a in enumerate((0.55, 0.85, 1.15)):                       # three lash flicks on the outer upper rim
                aa = (math.pi / 2 - a) if s > 0 else (math.pi / 2 + a)
                x0 = ex + math.cos(aa) * 0.15 * r * (1 if s > 0 else 1); y0 = ey - abs(math.sin(aa)) * 0.15 * r
                c.set_line_width(5); c.move_to(x0, y0); c.line_to(x0 + s * 0.09 * r * (0.6 + 0.3 * k), y0 - 0.08 * r * (1.2 - 0.25 * k)); c.stroke()
            g = cairo.RadialGradient(hx + s * 0.58 * r, hy + 0.48 * r, 0, hx + s * 0.58 * r, hy + 0.48 * r, 0.2 * r)
            g.add_color_stop_rgba(0, 1.0, 0.45, 0.55, 0.55); g.add_color_stop_rgba(1, 1.0, 0.45, 0.55, 0.0)
            c.set_source(g); c.arc(hx + s * 0.58 * r, hy + 0.48 * r, 0.2 * r, 0, 6.3); c.fill()
            c.new_path(); c.arc(hx + s * 1.0 * r, hy + 0.42 * r, 0.075 * r, 0, 6.3); S.stroke_fill(c, earring, 3)
        c.set_source_rgba(*lip, 0.35); c.new_path(); c.save(); c.translate(hx, hy + 0.66 * r); c.scale(0.2 * r, 0.07 * r); c.arc(0, 0, 1, 0, 6.3); c.restore(); c.fill()
    return fx


def long_hair(col, length=1.0, wave=0.0):
    """flowing hair behind the head and over the shoulders (draw as a 'pre' layer)."""
    def fx(c, hx, hy, r):
        c.new_path(); c.move_to(hx - r * 1.05, hy - r * 0.2)
        c.curve_to(hx - r * 1.35, hy + r * 0.9 * length, hx - r * 1.2 + wave * r * 0.2, hy + r * 1.6 * length, hx - r * 0.75, hy + r * 1.75 * length)
        c.line_to(hx + r * 0.75, hy + r * 1.75 * length)
        c.curve_to(hx + r * 1.2 - wave * r * 0.2, hy + r * 1.6 * length, hx + r * 1.35, hy + r * 0.9 * length, hx + r * 1.05, hy - r * 0.2)
        c.curve_to(hx + r * 1.0, hy - r * 1.3, hx - r * 1.0, hy - r * 1.3, hx - r * 1.05, hy - r * 0.2); c.close_path(); S.stroke_fill(c, col, 7)
        c.set_source_rgba(*INK, 0.35); c.set_line_width(3)
        for k in (-0.5, 0.0, 0.5): c.move_to(hx + k * r * 1.6, hy + r * 0.6); c.curve_to(hx + k * r * 1.7, hy + r * 1.1, hx + k * r * 1.5, hy + r * 1.4, hx + k * r * 1.6, hy + r * 1.7 * length); c.stroke()
    return fx


def fringe(col):
    """front bangs / parted fringe over the forehead (draw in head fx)."""
    def fx(c, hx, hy, r):
        c.new_path(); c.move_to(hx - r * 0.98, hy - r * 0.15); c.curve_to(hx - r * 0.9, hy - r * 1.1, hx + r * 0.9, hy - r * 1.1, hx + r * 0.98, hy - r * 0.15)
        c.curve_to(hx + r * 0.6, hy - r * 0.55, hx + r * 0.1, hy - r * 0.62, hx - r * 0.05, hy - r * 0.45)
        c.curve_to(hx - r * 0.3, hy - r * 0.6, hx - r * 0.7, hy - r * 0.5, hx - r * 0.98, hy - r * 0.15); c.close_path(); S.stroke_fill(c, col, 6)
    return fx


def masc_face(stubble=0.35, sideburn=None, jaw=True):
    """stubble shadow, sideburns and a jaw line so men read as men."""
    def fx(c, hx, hy, r):
        if stubble:
            c.save(); c.new_path(); c.arc(hx, hy, r * 0.97, 0, 6.3); c.clip()
            c.set_source_rgba(0.25, 0.22, 0.28, stubble * 0.55); c.new_path(); c.save(); c.translate(hx, hy + 0.72 * r); c.scale(0.86 * r, 0.42 * r); c.arc(0, 0, 1, 0, 6.3); c.restore(); c.fill()
            rr = random.Random(int(hx) % 7); c.set_source_rgba(*INK, 0.35)
            for k in range(26):
                a = rr.uniform(0.25, 2.9); d = rr.uniform(0.62, 0.92) * r; c.arc(hx + math.cos(a) * d, hy + 0.2 * r + math.sin(a) * d * 0.75, 2.2, 0, 6.3); c.fill()
            c.restore()
        if sideburn:
            for s in (-1, 1):
                c.new_path(); c.move_to(hx + s * r * 0.98, hy - r * 0.3); c.line_to(hx + s * r * 0.98, hy + r * 0.35); c.line_to(hx + s * r * 0.84, hy + r * 0.3); c.line_to(hx + s * r * 0.84, hy - r * 0.3); c.close_path()
                S.stroke_fill(c, sideburn, 3)
        if jaw:
            c.set_source_rgba(*INK, 0.5); c.set_line_width(4)
            for s in (-1, 1): c.move_to(hx + s * r * 0.55, hy + r * 0.86); c.curve_to(hx + s * r * 0.3, hy + r * 0.98, hx + s * r * 0.12, hy + r * 1.0, hx, hy + r * 1.0); c.stroke()
    return fx


def beard(col, full=True):
    def fx(c, hx, hy, r):
        c.new_path(); c.move_to(hx - r * 0.92, hy + r * 0.05)
        c.curve_to(hx - r * 0.9, hy + r * (1.2 if full else 0.95), hx - r * 0.3, hy + r * (1.45 if full else 1.1), hx, hy + r * (1.48 if full else 1.12))
        c.curve_to(hx + r * 0.3, hy + r * (1.45 if full else 1.1), hx + r * 0.9, hy + r * (1.2 if full else 0.95), hx + r * 0.92, hy + r * 0.05)
        c.curve_to(hx + r * 0.7, hy + r * 0.62, hx + r * 0.3, hy + r * 0.5, hx, hy + r * 0.52); c.curve_to(hx - r * 0.3, hy + r * 0.5, hx - r * 0.7, hy + r * 0.62, hx - r * 0.92, hy + r * 0.05)
        c.close_path(); S.stroke_fill(c, col, 6)
    return fx


def cap_fx(col, peak=(0.1, 0.1, 0.12), badge=None):
    """peaked cap (guards, pilots, workers)."""
    def fx(c, hx, hy, r):
        c.new_path(); c.move_to(hx - r * 1.0, hy - r * 0.55); c.curve_to(hx - r * 1.05, hy - r * 1.45, hx + r * 1.05, hy - r * 1.45, hx + r * 1.0, hy - r * 0.55); c.close_path(); S.stroke_fill(c, col, 7)
        c.new_path(); c.rectangle(hx - r * 1.0, hy - r * 0.72, r * 2.0, r * 0.2); S.stroke_fill(c, peak, 5)
        c.new_path(); c.move_to(hx - r * 0.9, hy - r * 0.55); c.curve_to(hx - r * 0.4, hy - r * 0.32, hx + r * 0.4, hy - r * 0.32, hx + r * 0.9, hy - r * 0.55); c.close_path(); S.stroke_fill(c, peak, 5)
        if badge: c.new_path(); c.arc(hx, hy - r * 0.95, r * 0.14, 0, 6.3); S.stroke_fill(c, badge, 4)
    return fx


def bowler_fx(col):
    def fx(c, hx, hy, r):
        c.new_path(); c.arc(hx, hy - r * 0.78, r * 0.72, math.pi, 2 * math.pi); c.close_path(); S.stroke_fill(c, col, 7)
        c.new_path(); c.save(); c.translate(hx, hy - r * 0.78); c.scale(r * 1.12, r * 0.15); c.arc(0, 0, 1, 0, 6.3); c.restore(); S.stroke_fill(c, col, 6)
    return fx


def headscarf(col):
    def fx(c, hx, hy, r):
        c.new_path(); c.arc(hx, hy - r * 0.1, r * 1.08, math.pi * 1.0, math.pi * 2.0); c.line_to(hx + r * 1.0, hy + r * 0.2); c.curve_to(hx + r * 0.6, hy - r * 0.55, hx - r * 0.6, hy - r * 0.55, hx - r * 1.0, hy + r * 0.2); c.close_path()
        S.stroke_fill(c, col, 7)
    return fx


# ---------------------------------------------------------------- per-frame writer
HAND_PROP = {}          # kind -> fn(c, x, y, t)
DRAW_EXTRA = None       # fn(who, f, t, P, c) after the body


def draw_one(who, f, t, P, c):
    P['outfit'] = OUTFIT[who]
    pre = P.pop('pre', []); hprops = P.pop('hprops', {}); post = P.pop('post', [])
    P['head_fx_back'] = P.pop('back', []); P['head_fx'] = P.pop('fx', [])
    if pre:
        Q = copy.deepcopy({k: v for k, v in P.items() if not callable(v) and k not in ('head_fx', 'head_fx_back', 'foot_fx')})
        Q['outfit'] = P['outfit']; R.draw(cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 8, 8)), Q)
        hx, hy = Q['_head']; rot = Q['_head_rot']
        c.save(); c.translate(hx, hy); c.rotate(rot); c.translate(-hx, -hy)
        for fx in pre: fx(c, hx, hy, R.R_HEAD)
        c.restore()
    R.draw(c, P)
    for fx in post: fx(c, P)
    for h, kind in hprops.items():
        if h in P.get('_hands', {}) and kind in HAND_PROP: HAND_PROP[kind](c, *P['_hands'][h], t)
    if DRAW_EXTRA: DRAW_EXTRA(who, f, t, P, c)


def run(who):
    d = os.path.join(OUT, who); os.makedirs(d, exist_ok=True)
    blank = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW, CH)
    info, sp = {}, {}
    L = dict(next=0, sacc=(0, 0), fam=None, cur='happy', since=0, hold=30)
    for f in range(1, NF + 1):
        t = (f - 1) / FPS
        path = os.path.join(d, '%04d.png' % f)
        S.TALK.update(mouth=0.0, vis='X', brow=0.0)
        P, prop = pose(who, f)
        if P is None:
            blank.write_to_png(path); sp.clear(); continue
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW, CH); c = cairo.Context(s)
        if callable(P):
            P(c, t); s.write_to_png(path); continue
        hard = prop.get('hard')
        for h in list(P['hand']):
            if hard: continue
            if h not in sp: sp[h] = (Spring(P['hand'][h][0], 0.22, 0.6), Spring(P['hand'][h][1], 0.26, 0.58))
            P['hand'][h] = (sp[h][0].step(P['hand'][h][0]), sp[h][1].step(P['hand'][h][1]))
        for h in list(sp):
            if h not in P['hand']: sp.pop(h)
        life(P, who, f, L)
        if talking(who, t): S.TALK['mouth'] = float(OPEN[f - 1]); S.TALK['vis'] = VIS[f - 1]; P['expr'] = P.get('talk_expr', 'talk_deadpan')
        draw_one(who, f, t, P, c)
        s.write_to_png(path)
        hx, hy = P['_head']; hd = P['_hands']
        info[f] = dict(hands={h: ((x - CX) * MPP, (CH - y) * MPP) for h, (x, y) in hd.items()}, prop=prop,
                       head=((hx - CX) * MPP, (CH - hy) * MPP, P['_head_rot'], R.R_HEAD * MPP))
    json.dump(info, open(os.path.join(d, 'hands.json'), 'w'))


def sheet(picks, out):
    from PIL import Image
    n = len(picks); cols = 6; rows = (n + cols - 1) // cols
    W = Image.new('RGB', (256 * cols, 341 * rows))
    for i, (w, f) in enumerate(picks):
        S.TALK.update(mouth=0.0, vis='X', brow=0.0)
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW, CH); c = cairo.Context(s); c.set_source_rgb(0.6, 0.8, 0.95); c.paint()
        P, prop = pose(w, f); t = (f - 1) / FPS
        if callable(P): P(c, t)
        elif P is not None:
            L = dict(next=0, sacc=(0, 0), fam=None, cur='happy', since=0, hold=30); life(P, w, f, L)
            if talking(w, t): S.TALK['mouth'] = 0.7; S.TALK['vis'] = 'A'; P['expr'] = P.get('talk_expr', 'talk_deadpan')
            draw_one(w, f, t, P, c)
        im = Image.frombuffer('RGBA', (CW, CH), bytes(s.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB').resize((256, 341), Image.LANCZOS)
        W.paste(im, ((i % cols) * 256, (i // cols) * 341))
    W.save(out)


def main(all_who, picks):
    global OUT
    if os.environ.get('SHEET'): sheet(picks, sys.argv[1]); return
    OUT = sys.argv[1]
    for w in (sys.argv[2:] or all_who): run(w)
    print('cast done', sys.argv[2:] or all_who)
