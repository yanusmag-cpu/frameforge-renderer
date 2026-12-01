"""Niagara cast: Annie Edson Taylor (63, grey bun, deep-plum Victorian dress with lace), her cat Niagara (tabby),
her friend (bonnet, spectacles), the shifty manager, two rivermen, and six 1901 crowd types for the banks.
Writes OUT/<who>/NNNN.png + hands.json.   python3 niagara_cast.py OUT [who ...]"""
import sys, os, math, json, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'lib'))
import numpy as np, cairo
import rig as R, stickman as S
from niagara_story import *
from lipsync import analyse

OUT = sys.argv[1]
CROWD = ['c1', 'c2', 'c3', 'c4', 'c5', 'c6']
WHO = sys.argv[2:] or ['annie', 'cat', 'friend', 'manager', 'resc1', 'resc2'] + CROWD
CW, CH, CX = 768, 1024, 384
MPP = 2.25 / CH
INK = R.INK
OPEN, VIS = analyse(np.frombuffer(open(os.path.join(HERE, 'vo16.raw'), 'rb').read(), np.int16), FPS, NF + 2)
GREY = (0.7, 0.7, 0.77)

OUTFIT = {
    'annie':   dict(body=(0.36, 0.2, 0.42), details=['robe', 'buttons'], robe_col=(0.3, 0.16, 0.36), trim=(0.97, 0.94, 0.88), button=(0.98, 0.85, 0.4), hat=None),
    'friend':  dict(body=(0.12, 0.48, 0.36), details=['robe'], robe_col=(0.1, 0.42, 0.32), trim=(0.98, 0.92, 0.78), hat=None),
    'manager': dict(body=(0.62, 0.48, 0.3), details=['suit', 'buttons'], button=(0.98, 0.85, 0.3), hat='hair', hat3d=True, hair_col=(0.18, 0.1, 0.05)),
    'resc1':   dict(body=(0.18, 0.3, 0.62), details=['belt'], hat='hair', hair_col=(0.3, 0.18, 0.08)),
    'resc2':   dict(body=(0.75, 0.2, 0.15), details=['belt'], hat='hair', hair_col=(0.12, 0.08, 0.04)),
    'c1': dict(body=(0.15, 0.15, 0.2), details=['suit', 'buttons'], hat='hair', hair_col=(0.2, 0.12, 0.05)),
    'c2': dict(body=(0.95, 0.75, 0.82), details=['robe'], robe_col=(0.92, 0.6, 0.7), trim=(1, 1, 1), hat=None),
    'c3': dict(body=(0.5, 0.36, 0.2), details=['suit'], hat='hair', hair_col=(0.5, 0.3, 0.1)),
    'c4': dict(body=(0.3, 0.55, 0.85), details=['robe'], robe_col=(0.25, 0.45, 0.8), trim=(1, 0.95, 0.8), hat=None),
    'c5': dict(body=(0.85, 0.82, 0.7), details=['belt'], hat='hair', hair_col=(0.15, 0.08, 0.03)),
    'c6': dict(body=(0.58, 0.15, 0.2), details=['robe', 'buttons'], robe_col=(0.5, 0.12, 0.18), trim=(1, 0.85, 0.5), hat=None),
}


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


def purse(open_=True):
    def fx(c, x, y):
        c.save(); c.translate(x, y + 30)
        c.new_path(); c.move_to(-34, 0); c.curve_to(-40, 50, 40, 50, 34, 0); c.close_path(); S.stroke_fill(c, (0.55, 0.3, 0.15), 6)
        c.new_path(); c.arc(0, 0, 34, math.pi, 2 * math.pi); c.set_source_rgb(0.85, 0.7, 0.3); c.set_line_width(7); c.stroke()
        c.restore()
    return fx


def strap_fx(c, P):
    sh = P.get('_shoulders', {})
    if 0 in sh and 1 in sh:
        (ax, ay), (bx, by) = sh[0], sh[1]
        c.set_source_rgb(0.45, 0.25, 0.1); c.set_line_width(16)
        c.move_to(ax, ay); c.line_to(bx + 10, by + 170); c.stroke(); c.move_to(bx, by); c.line_to(ax - 10, ay + 170); c.stroke()
        c.new_path(); c.rectangle((ax + bx) / 2 - 16, (ay + by) / 2 + 70, 32, 26); S.stroke_fill(c, (0.85, 0.75, 0.3), 4)


# ---------------------------------------------------------------- the cat (drawn directly, same ink style)
def draw_cat(c, t, pose, k=0.0):
    """pose: 'walk' | 'hop' | 'peek' | 'climb' | 'shake'. Body centred near CX, feet at ~1000."""
    rr = random.Random(int(t * 7))
    O = (1.0, 0.62, 0.2); D_ = (0.85, 0.42, 0.1); W = (1.0, 0.95, 0.88)
    c.save()
    cx, gy = CX, 1000
    soggy = pose in ('climb', 'shake')
    if pose == 'hop': gy -= 160 * math.sin(math.pi * min(1, k))
    bw, bh = (150, 78) if not soggy else (120, 64)
    by = gy - 110
    # tail
    c.set_line_width(26 if not soggy else 16); c.set_line_cap(cairo.LINE_CAP_ROUND)
    tw = math.sin(t * 5) * 30
    c.new_path(); c.move_to(cx - bw * 0.9, by); c.curve_to(cx - bw * 1.4, by - 30, cx - bw * 1.5 + tw, by - 140, cx - bw * 1.15 + tw, by - 190)
    c.set_source_rgb(*INK); c.set_line_width(36 if not soggy else 26); c.stroke_preserve(); c.set_source_rgb(*O); c.set_line_width(24 if not soggy else 14); c.stroke()
    # legs
    ph = t * 9 if pose == 'walk' else 0
    for i, x0 in enumerate((-0.6, -0.25, 0.3, 0.62)):
        x = cx + x0 * bw + (14 * math.sin(ph + i * 1.6) if pose == 'walk' else 0)
        c.new_path(); c.move_to(cx + x0 * bw, by + 20); c.line_to(x, gy - 6); c.set_source_rgb(*INK); c.set_line_width(30); c.stroke_preserve()
        c.set_source_rgb(*O); c.set_line_width(18); c.stroke()
        c.new_path(); c.arc(x, gy - 6, 14, 0, 6.3); S.stroke_fill(c, W, 5)
    # body
    c.new_path(); c.save(); c.translate(cx, by); c.scale(bw, bh); c.arc(0, 0, 1, 0, 6.3); c.restore(); S.stroke_fill(c, O, 9)
    c.save(); c.save(); c.new_path(); c.translate(cx, by); c.scale(bw, bh); c.arc(0, 0, 1, 0, 6.3); c.restore(); c.clip()
    c.set_source_rgb(*D_); c.set_line_width(14)
    for k2 in range(4): c.move_to(cx - 80 + k2 * 45, by - bh); c.curve_to(cx - 70 + k2 * 45, by - 20, cx - 90 + k2 * 45, by + 10, cx - 75 + k2 * 45, by + 20); c.stroke()
    c.new_path(); c.save(); c.translate(cx + 30, by + 40); c.scale(70, 34); c.arc(0, 0, 1, 0, 6.3); c.restore(); c.set_source_rgb(*W); c.fill()
    c.restore()
    if soggy:                                                     # flattened wet fur spikes
        c.set_source_rgb(*INK); c.set_line_width(5)
        for k2 in range(9):
            x = cx - bw + k2 * bw / 4.0; c.move_to(x, by + bh * 0.6); c.line_to(x + 6, by + bh + 18 + (k2 % 3) * 6); c.stroke()
    # head
    hx, hy = cx + bw * 0.85, by - 100
    if pose == 'shake': hx += 25 * math.sin(t * 40)
    for s in (-1, 1):
        ex = hx + s * 62; c.new_path(); c.move_to(ex - 32, hy - 60); c.line_to(ex + s * 12, hy - 150 + (30 if soggy else 0)); c.line_to(ex + 34 * (-s) * 0 + 32, hy - 60); c.close_path()
        S.stroke_fill(c, O, 8)
        c.new_path(); c.move_to(ex - 16, hy - 70); c.line_to(ex + s * 8, hy - 120 + (25 if soggy else 0)); c.line_to(ex + 16, hy - 70); c.close_path(); c.set_source_rgb(1.0, 0.65, 0.7); c.fill()
    c.new_path(); c.arc(hx, hy, 100, 0, 6.3); S.stroke_fill(c, O, 9)
    c.set_source_rgb(*D_); c.set_line_width(12)
    for k2 in (-1, 0, 1): c.move_to(hx + k2 * 30, hy - 98); c.line_to(hx + k2 * 24, hy - 62); c.stroke()
    c.new_path(); c.save(); c.translate(hx, hy + 42); c.scale(58, 40); c.arc(0, 0, 1, 0, 6.3); c.restore(); c.set_source_rgb(*W); c.fill()
    angry = soggy
    for s in (-1, 1):
        ex = hx + s * 40; ey = hy - 10
        c.new_path(); c.arc(ex, ey, 25, 0, 6.3); S.stroke_fill(c, (0.75, 0.95, 0.35), 6)
        c.new_path(); c.save(); c.translate(ex, ey); c.scale(7, 20); c.arc(0, 0, 1, 0, 6.3); c.restore(); c.set_source_rgb(*INK); c.fill()
        if angry:
            c.set_line_width(10); c.move_to(ex - 30 * s, ey - 46); c.line_to(ex + 26 * s, ey - 26); c.stroke()
    c.new_path(); c.move_to(hx - 12, hy + 24); c.line_to(hx + 12, hy + 24); c.line_to(hx, hy + 38); c.close_path(); S.stroke_fill(c, (1.0, 0.55, 0.65), 4)
    c.set_source_rgb(*INK); c.set_line_width(5)
    if angry:
        c.move_to(hx - 32, hy + 64); c.curve_to(hx - 16, hy + 46, hx + 16, hy + 46, hx + 32, hy + 64); c.stroke()
        c.set_source_rgb(0.9, 0.12, 0.12); c.set_line_width(6); c.move_to(hx + 30, hy - 80); c.line_to(hx + 62, hy - 64); c.stroke()   # little cut
    else:
        c.move_to(hx, hy + 38); c.curve_to(hx - 6, hy + 54, hx - 26, hy + 56, hx - 32, hy + 46); c.stroke()
        c.move_to(hx, hy + 38); c.curve_to(hx + 6, hy + 54, hx + 26, hy + 56, hx + 32, hy + 46); c.stroke()
    c.set_line_width(3)
    for s in (-1, 1):
        for k2 in range(3): c.move_to(hx + s * 40, hy + 34 + k2 * 10); c.line_to(hx + s * 120, hy + 24 + k2 * 16); c.stroke()
    if soggy: drips(c, hx, hy - 60, 100, t); drips(c, cx, by - 60, 120, t + 0.3)
    c.restore()


# ---------------------------------------------------------------- poses
FAM = {'happy': ['happy', 'grin', 'happy'], 'shock': ['shock', 'gasp', 'shock'], 'worried': ['worried', 'gasp', 'worried'],
       'tired': ['tired', 'worried', 'tired'], 'confused': ['confused', 'skeptic', 'confused'], 'proud': ['proud', 'happy'],
       'grin': ['grin', 'happy'], 'skeptic': ['skeptic', 'bored', 'skeptic'], 'sad': ['tired', 'worried', 'tired']}


def pose(who, f):
    t = (f - 1) / FPS; sh = shot_at(t)
    P = dict(cx=CX, expr='happy', look=(0, 0), hand={}, hshape={}, fx=[], back=[], pre=[], hprops={}, post=[])
    prop = {}; cx = CX
    if who == 'cat':
        if sh == 'cattest' and t < CUE['catin'] + 0.25:
            k = (t - (CUE['catin'] - 0.35)) / 0.6
            return ('cat', 'walk' if k < 0 else 'hop', max(0.0, k)), {}
        if sh == 'catfine': return ('cat', 'climb' if t < CUE['catout'] + 0.3 else 'shake', 0.0), {}
        return None, {}
    if who in CROWD:
        if sh not in ('plan', 'cattest', 'friend', 'drift', 'smash', 'rescue', 'alive'): return None, {}
        ph = (sum(map(ord, who)) % 17) / 3.0
        cheer = sh == 'alive'
        P.update(fam='happy' if (cheer or sh in ('plan', 'cattest', 'friend')) else 'shock', look=(math.sin(t * 0.7 + ph) * 0.5, -0.2))
        P['hand'] = {0: (cx - 130, 690), 1: (cx + 130, 690)}
        if sh in ('drift', 'smash', 'rescue'): P['hand'] = {0: (cx - 70, 470), 1: (cx + 70, 470)}; P['hshape'] = {0: 'open', 1: 'open'}       # hands to face
        if cheer:
            j = abs(math.sin(t * 7 + ph)); P['bob'] = -60 * j
            P['hand'] = {0: (cx - 220, 300 - 40 * j), 1: (cx + 220, 300 - 40 * j)}; P['hshape'] = {0: 'open', 1: 'open'}
        if who == 'c2' and not cheer:
            P['hprops'][1] = 'parasol'; P['hand'][1] = (cx + 150, 600)
        if who == 'c5' and sh not in ('drift', 'smash', 'rescue'): P['hprops'][0] = 'paper'; P['hand'][0] = (cx - 90, 620)
        hatfx = {'c1': tophat((0.12, 0.12, 0.15), (0.5, 0.1, 0.1)), 'c2': bonnet((0.98, 0.9, 0.95), (0.95, 0.45, 0.6)), 'c3': tophat((0.3, 0.22, 0.14), (0.15, 0.1, 0.05), 0.45, 1.15),
                 'c4': bonnet((0.95, 0.92, 0.7), (0.3, 0.5, 0.9)), 'c5': flatcap((0.35, 0.3, 0.25)), 'c6': boater}[who]
        if who in ('c2', 'c4', 'c6'): P['pre'].append(bun_hair({'c2': (0.4, 0.22, 0.1), 'c4': (0.9, 0.75, 0.35), 'c6': (0.15, 0.08, 0.04)}[who]))
        P['fx'].append(hatfx)
        if who == 'c1': P['fx'].append(mustache((0.2, 0.12, 0.05)))
        if who == 'c3': P['fx'].append(mustache((0.5, 0.3, 0.1), True))
        return P, prop
    if sh not in STAGE.get(who, {}): return None, {}
    if who == 'annie':
        P['pre'].append(bun_hair(GREY, messy=1.0 if sh in ('alive', 'poor') else 0.0))
        P['fx'] += [wrinkles]; P['back'].append(lace_collar)
        if sh == 'hook':                                         # riding the barrel down the rapids and over the edge, screaming
            P['bob'] = 0.0; P.update(fam='shock', look=(0.0, -0.3) if t < CUE['hookover'] else (0, 0.9))
            fl = t * 7.0
            P['hand'] = {0: (cx - 230 + 40 * math.sin(fl), 280 + 70 * math.cos(fl * 1.2)), 1: (cx + 230 + 40 * math.sin(fl + 2), 260 + 70 * math.cos(fl * 1.1))}
            P['hshape'] = {0: 'open', 1: 'open'}; P['pre'] = [bun_hair(GREY, messy=1.0)]
            if t > CUE['hookover']: P['bob'] = -50
            P['post'].append(lambda c, P_, t=t: drips(c, *P_['_head'], R.R_HEAD, t))
        elif sh == 'broke':
            idea = sm(CUE['plan'] - 0.1, CUE['plan'] + 0.15, t)
            P.update(fam='sad' if idea < 0.5 else 'grin', look=(0.2, 0.8) if idea < 0.5 else (0.6, -0.4))
            P['hand'] = {0: (cx - 60, 640), 1: (cx + 90, 560)}; P['hprops'][1] = 'purse_down'
            if idea > 0.5: P['hand'] = {0: (cx - 160, 680), 1: (cx + 160, 280)}; P['hshape'] = {1: 'point'}; P['hprops'] = {}
            P['fx'].append(idea_fx(idea))
        elif sh == 'plan':
            P.update(fam='grin', look=(-0.8, -0.2))
            P['hand'] = {0: (cx - 150, 690), 1: (cx - 260, 360)}; P['hshape'] = {1: 'point'}
            if t > CUE['survive'] - 0.2: P['fam'] = 'proud'; P['hand'][0] = (cx + 40, 560)
        elif sh == 'cattest':
            P.update(fam='happy', look=(-0.7, 0.6))
            P['hand'] = {0: (cx - 200, 700), 1: (cx - 120, 760)}; P['hshape'] = {0: 'open', 1: 'open'}
            if t > CUE['catin']: P['hand'] = {0: (cx - 170, 720), 1: (cx - 60, 730)}; P['fam'] = 'grin'
        elif sh == 'friend':
            w_ = math.sin(t * 9)
            P.update(fam='grin', look=(0.8, -0.2))
            P['hand'] = {0: (cx - 140, 690), 1: (cx + 210 + 30 * w_, 330)}; P['hshape'] = {1: 'open'}       # waving bye to the kitty
        elif sh == 'straps':
            P['bob'] = 150; P['foot'] = {0: (cx - 80, 1000, 0.0), 1: (cx + 80, 1000, 0.0)}; P['knee'] = {0: 1, 1: -1}
            P.update(fam='worried', look=(0, -0.3)); P['post'].append(strap_fx)
            P['hand'] = {0: (cx - 120, 720), 1: (cx + 120, 720)}
            if t > CUE['mattress']: P['fam'] = 'grin'; P['hand'][1] = (cx + 200, 420); P['hshape'] = {1: 'open'}
        elif sh == 'alive':
            up = sm(CUE['alive'] - 0.05, CUE['alive'] + 0.3, t)
            P['bob'] = 360 * (1 - up)
            P.update(fam='happy' if up > 0.5 else 'shock', look=(0, -0.2))
            P['hand'] = {0: (cx - 130 - 120 * up, 760 - 470 * up), 1: (cx + 130 + 120 * up, 760 - 470 * up)}; P['hshape'] = {0: 'open', 1: 'open'}
            if t > CUE['cut'] - 0.1: P['hand'][1] = (cx + 70, 220); P['fam'] = 'grin'; P['fx'].append(cut_fx)
        elif sh == 'poor':
            P['sit'] = 1; P.update(fam='sad', look=(0.3, 0.9))
            P['hand'] = {0: (cx - 70, 760), 1: (cx + 70, 760)}; P['hprops'][1] = 'purse_open'
        elif sh == 'end':
            turn = sm(T['end'][0], T['end'][0] + 0.4, t)
            P.update(fam='skeptic' if turn > 0.5 else 'happy', look=(0, 0) if turn > 0.5 else (-0.8, 0))
            P['hand'] = {0: (cx - 140, 690), 1: (cx + 60, 520)}; P['hshape'] = {1: 'point'}
            if t > CUE['money'] - 0.2: P['fam'] = 'grin'
    elif who == 'friend':
        P['pre'].append(bun_hair((0.6, 0.45, 0.3))); P['fx'] += [specs, bonnet((0.2, 0.25, 0.35), (0.85, 0.2, 0.25)), wrinkles]
        P.update(fam='skeptic', look=(-0.6, 0.2))
        P['hand'] = {0: (cx - 60, 620), 1: (cx + 60, 620)}                                    # arms folded
        if sh == 'friend':
            P['look'] = (0.5, 0.0)
            if t > CUE['stares']: P['look'] = (0, 0)
    elif who == 'manager':
        P['fx'] += [mustache((0.18, 0.1, 0.05), True)]
        feet, b, hdx, ln, a = R.walk_side(t, cx, 1, 1.4, 80)
        P.update(foot=feet, bob=b + 20, hip_dx=hdx, lean=0.22, fam='skeptic', look=(-0.8, 0.0))
        P['hand'] = {0: (cx + 200, 620), 1: (cx + 230, 640)}; P['hshape'] = {0: 'fist', 1: 'fist'}   # pushing the handcart
        if t > CUE['stole']: P['fam'] = 'grin'; P['look'] = (-1, -0.2)
    elif who in ('resc1', 'resc2'):
        P['sit'] = 1; P['fx'].append(flatcap((0.3, 0.28, 0.25) if who == 'resc1' else (0.15, 0.2, 0.35)))
        if who == 'resc2': P['fx'].append(mustache((0.12, 0.08, 0.04)))
        if who == 'resc1':
            pry = sm(CUE['pry'] - 0.2, CUE['pry'], t) * (1 - sm(CUE['open_'] + 0.1, CUE['open_'] + 0.4, t))
            P.update(fam='worried', look=(-0.9, 0.4))
            P['hand'] = {0: (cx - 230, 660 + 60 * pry), 1: (cx - 150, 600 + 80 * pry)}; prop = dict(crowbar=1)
            if sh == 'alive': P['fam'] = 'shock'; P['hand'] = {0: (cx - 120, 400), 1: (cx + 120, 400)}; P['hshape'] = {0: 'open', 1: 'open'}; prop = {}
        else:
            s_ = math.sin(t * 3)
            P.update(fam='worried', look=(-0.8, 0.0)); P['hand'] = {0: (cx - 60 + 110 * s_, 640), 1: (cx + 60 + 110 * s_, 650)}; prop = dict(oar=1)
            if sh == 'alive': P['fam'] = 'happy'; P['hand'] = {0: (cx - 220, 320), 1: (cx + 220, 320)}; P['hshape'] = {0: 'open', 1: 'open'}; prop = {}
    if talking(who, t):
        S.TALK['mouth'] = float(OPEN[f - 1]); S.TALK['vis'] = VIS[f - 1]; P['expr_fix'] = 'talk_deadpan'
    return P, prop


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


def hand_prop(c, kind, x, y, t):
    if kind in ('purse_down', 'purse_open'):
        purse()(c, x, y)
        if kind == 'purse_down':                                     # one sad moth flutters out
            u = (t * 0.7) % 1.0; mx, my = x + 40 + 60 * u, y + 20 - 160 * u
            for s in (-1, 1):
                c.new_path(); c.save(); c.translate(mx + s * 12, my); c.scale(14, 9 + 4 * math.sin(t * 30)); c.arc(0, 0, 1, 0, 6.3); c.restore(); S.stroke_fill(c, (0.8, 0.75, 0.65), 3)
    elif kind == 'parasol':
        c.set_source_rgb(*INK); c.set_line_width(7); c.move_to(x, y + 40); c.line_to(x, y - 260); c.stroke()
        c.new_path(); c.arc(x, y - 250, 170, math.pi, 2 * math.pi); c.close_path(); S.stroke_fill(c, (1.0, 0.75, 0.85), 7)
        c.set_source_rgba(*INK, 0.5); c.set_line_width(4)
        for a in (-0.6, -0.2, 0.2, 0.6): c.move_to(x, y - 250); c.line_to(x + 170 * math.sin(a * 2.2), y - 250 - 140 * math.cos(a * 2.2) * 0 - 0); c.stroke()
    elif kind == 'paper':
        c.new_path(); c.rectangle(x - 70, y - 90, 120, 150); S.stroke_fill(c, (0.97, 0.95, 0.88), 5)
        c.set_source_rgba(*INK, 0.6); c.set_line_width(4)
        for k in range(6): c.move_to(x - 58, y - 70 + k * 22); c.line_to(x + 38, y - 70 + k * 22); c.stroke()


def draw_one(who, f, t, P, c):
    P['outfit'] = OUTFIT[who]
    pre = P.pop('pre', []); hprops = P.pop('hprops', {}); post = P.pop('post', [])
    P['head_fx_back'] = P.pop('back', []); P['head_fx'] = P.pop('fx', [])
    if pre:
        import copy
        Q = copy.deepcopy({k: v for k, v in P.items() if not callable(v) and k not in ('head_fx', 'head_fx_back', 'foot_fx')})
        Q['outfit'] = P['outfit']; R.draw(cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 8, 8)), Q)
        hx, hy = Q['_head']; rot = Q['_head_rot']
        c.save(); c.translate(hx, hy); c.rotate(rot); c.translate(-hx, -hy)
        for fx in pre: fx(c, hx, hy, R.R_HEAD)
        c.restore()
    R.draw(c, P)
    for fx in post: fx(c, P)
    for h, kind in hprops.items():
        if h in P.get('_hands', {}): hand_prop(c, kind, *P['_hands'][h], t)
    if who == 'annie' and shot_at(t) in ('alive', 'catfine'): drips(c, *P['_head'], R.R_HEAD, t)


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
        if isinstance(P, tuple):
            draw_cat(c, t, P[1], P[2]); s.write_to_png(path); continue
        hard = any(k in prop for k in ('crowbar', 'oar'))
        for h in list(P['hand']):
            if hard: continue
            if h not in sp: sp[h] = (Spring(P['hand'][h][0], 0.22, 0.6), Spring(P['hand'][h][1], 0.26, 0.58))
            P['hand'][h] = (sp[h][0].step(P['hand'][h][0]), sp[h][1].step(P['hand'][h][1]))
        for h in list(sp):
            if h not in P['hand']: sp.pop(h)
        life(P, who, f, L)
        draw_one(who, f, t, P, c)
        s.write_to_png(path)
        hx, hy = P['_head']; hd = P['_hands']
        info[f] = dict(hands={h: ((x - CX) * MPP, (CH - y) * MPP) for h, (x, y) in hd.items()}, prop=prop,
                       head=((hx - CX) * MPP, (CH - hy) * MPP, P['_head_rot'], R.R_HEAD * MPP))
    json.dump(info, open(os.path.join(d, 'hands.json'), 'w'))


if os.environ.get('SHEET'):
    from PIL import Image
    picks = [('annie', F(7.0)), ('annie', F(8.6)), ('annie', F(10.5)), ('annie', F(13.5)), ('annie', F(21.8)), ('annie', F(29.9)),
             ('annie', F(33.0)), ('annie', F(35.0)), ('cat', F(13.0)), ('cat', F(19.9)), ('friend', F(17.0)), ('manager', F(31.5)),
             ('resc1', F(27.2)), ('resc2', F(27.2)), ('c1', F(23.0)), ('c2', F(10.0)), ('c4', F(29.5)), ('c6', F(29.5))]
    W = Image.new('RGB', (256 * 6, 341 * 3))
    for i, (w, f) in enumerate(picks):
        S.TALK.update(mouth=0.0, vis='X', brow=0.0)
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW, CH); c = cairo.Context(s); c.set_source_rgb(0.6, 0.8, 0.95); c.paint()
        P, prop = pose(w, f); t = (f - 1) / FPS
        if isinstance(P, tuple): draw_cat(c, t, P[1], P[2])
        elif P is not None:
            L = dict(next=0, sacc=(0, 0), fam=None, cur='happy', since=0, hold=30); life(P, w, f, L); draw_one(w, f, t, P, c)
        im = Image.frombuffer('RGBA', (CW, CH), bytes(s.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB').resize((256, 341), Image.LANCZOS)
        W.paste(im, ((i % 6) * 256, (i // 6) * 341))
    W.save(OUT); sys.exit(0)
for w in WHO: run(w)
print('cast done', WHO)
