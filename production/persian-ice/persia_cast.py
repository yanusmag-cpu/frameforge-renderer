"""Persian cast: skeleton-rig stickmen (rig.py) with period outfits, beards, poses per shot, life layer.
Writes OUT/<who>/NNNN.png (768x1024) + hands.json (hands / head / shoulders in plane-local metres + prop info).
python3 persia_cast.py OUT [who ...]"""
import sys, os, math, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib'))
import cairo
import rig as R, stickman as S
from persia_story import *

OUT = sys.argv[1]
WHO = sys.argv[2:] or ['darius', 'bahram', 'kaveh', 'king', 'goat']
CW, CH, CX = 768, 1024, 384
MPP = 2.25 / CH
INK = R.INK

OUTFIT = {
    'darius': dict(body=(0.93, 0.64, 0.3), details=['belt', 'hem'], trim=(0.62, 0.26, 0.12), hat='hair', hat3d=True, hair_col=(0.12, 0.08, 0.06)),
    'bahram': dict(body=(0.25, 0.62, 0.66), details=['belt', 'hem'], trim=(0.1, 0.32, 0.4), hat='hair', hat3d=True, hair_col=(0.1, 0.07, 0.05)),
    'kaveh':  dict(body=(0.72, 0.46, 0.28), details=['belt', 'hem'], trim=(0.4, 0.22, 0.1), hat='hair', hat3d=True, hair_col=(0.62, 0.6, 0.6)),
    'king':   dict(body=(0.55, 0.12, 0.42), details=['robe', 'belt', 'buttons'], robe_col=(0.55, 0.12, 0.42), trim=(1.0, 0.78, 0.2),
                   button=(1.0, 0.8, 0.25), hat='hair', hat3d=True, hair_col=(0.08, 0.05, 0.05)),
}
BEARD = {'darius': ('short', (0.12, 0.08, 0.06)), 'bahram': ('curly', (0.1, 0.07, 0.05)), 'kaveh': ('long', (0.7, 0.68, 0.68)),
         'king': ('royal', (0.08, 0.05, 0.05))}


def sm(a, b, t): t = min(1, max(0, (t - a) / (b - a))); return t * t * (3 - 2 * t)
def px(lx, lz): return (CX + lx / MPP, CH - lz / MPP)


def beard_fx(kind, col):
    """chin beard that sits BELOW the mouth (mouth stays readable); royal/long beards hang lower with curls."""
    L = {'short': 0.98, 'curly': 1.18, 'long': 1.42, 'royal': 1.5}[kind]
    def fx(c, hx, hy, r):
        c.new_path(); c.move_to(hx - r * 0.93, hy + r * 0.3)
        c.curve_to(hx - r * 0.86, hy + r * 0.95, hx - r * 0.42, hy + r * L, hx, hy + r * L)
        c.curve_to(hx + r * 0.42, hy + r * L, hx + r * 0.86, hy + r * 0.95, hx + r * 0.93, hy + r * 0.3)
        c.curve_to(hx + r * 0.7, hy + r * 0.62, hx + r * 0.42, hy + r * 0.86, hx, hy + r * 0.86)   # jawline arch under the mouth
        c.curve_to(hx - r * 0.42, hy + r * 0.86, hx - r * 0.7, hy + r * 0.62, hx - r * 0.93, hy + r * 0.3)
        c.close_path(); S.stroke_fill(c, col, 6)
        if kind != 'short':
            c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(4)
            rows = 3 if kind == 'royal' else 2
            for k in range(rows):
                yy = hy + r * (0.98 + k * 0.16)
                for j in range(-2, 3):
                    if abs(j) * 0.2 < (L - (0.98 + k * 0.16)) * 1.4:
                        c.new_sub_path(); c.arc(hx + j * r * 0.18, yy, r * 0.07, 0.2, 2.9)
                c.stroke()
    return fx


def sweat_fx(t, on):
    def fx(c, hx, hy, r):
        if not on: return
        for k in range(3):
            ph = (t * 1.4 + k * 0.37) % 1.0
            x = hx + (-0.7 + 0.7 * k) * r; y = hy - r * 0.2 + ph * r * 0.9
            c.new_path(); c.move_to(x, y - 16); c.curve_to(x + 10, y, x + 9, y + 10, x, y + 10); c.curve_to(x - 9, y + 10, x - 10, y, x, y - 16)
            c.set_source_rgba(0.55, 0.85, 1.0, 0.95 * (1 - ph)); c.fill_preserve(); c.set_source_rgba(0.05, 0.2, 0.4, 0.9 * (1 - ph)); c.set_line_width(3); c.stroke()
    return fx


def zzz(c, t, hx, hy):
    for k in range(3):
        ph = (t * 0.6 + k / 3.0) % 1.0
        x, y = hx + 90 + 60 * ph + 10 * math.sin(ph * 6), hy - 120 - 160 * ph; s = 26 + 22 * ph
        c.set_source_rgba(1, 1, 1, 1 - ph); c.select_font_face('Sans', 0, 1); c.set_font_size(s)
        c.move_to(x, y); c.text_path('Z'); c.fill_preserve(); c.set_source_rgba(0.1, 0.1, 0.3, 1 - ph); c.set_line_width(3); c.stroke()


def breath(c, t, hx, hy, side=1):
    for k in range(4):
        ph = (t * 1.6 + k * 0.25) % 1.0
        x, y = hx + side * (70 + 120 * ph), hy + 50 - 30 * ph; r = 14 + 40 * ph
        c.arc(x, y, r, 0, 6.3); c.set_source_rgba(0.95, 0.98, 1.0, 0.55 * (1 - ph)); c.fill()


def goat_draw(c, t):
    """side-on cartoon goat (2D like the cast), angry hop when Kaveh plucks its hair."""
    yank = sm(CUE['goat'], CUE['goat'] + 0.15, t) * (1 - sm(CUE['goat'] + 0.7, CUE['goat'] + 1.0, t))
    hop = -90 * math.sin(math.pi * min(1, max(0, (t - CUE['goat']) / 0.45))) if t > CUE['goat'] else 0.0
    chew = math.sin(t * 9) * (1 - yank)
    gx, gy = CX + 40, 760 + hop
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k, lx in enumerate((-110, -70, 60, 100)):              # legs
        sw = 10 * math.sin(t * 3 + k) * 0.2
        c.move_to(gx + lx, gy + 40); c.line_to(gx + lx + sw, 990 + hop * 0.2); c.set_source_rgb(*INK); c.set_line_width(14); c.stroke()
        c.save(); c.translate(gx + lx + sw, 992 + hop * 0.2); c.scale(14, 8); c.arc(0, 0, 1, 0, 6.3); c.restore(); c.set_source_rgb(0.25, 0.2, 0.18); c.fill()
    c.save(); c.translate(gx, gy); c.scale(175, 92); c.arc(0, 0, 1, 0, 6.3); c.restore(); S.stroke_fill(c, (0.97, 0.95, 0.9), 9)
    c.save(); c.translate(gx - 10, gy - 20); c.scale(120, 40); c.arc(0, 0, 1, 0, 6.3); c.restore(); c.set_source_rgba(0.55, 0.38, 0.25, 0.55); c.fill()
    if yank > 0.05:                                             # bald patch where the hair was plucked
        c.save(); c.translate(gx + 70, gy - 40); c.scale(34, 20); c.arc(0, 0, 1, 0, 6.3); c.restore(); S.stroke_fill(c, (1.0, 0.72, 0.7), 4)
    c.move_to(gx - 170, gy - 20); c.curve_to(gx - 210, gy - 40, gx - 230, gy - 10, gx - 215, gy + 15); c.set_source_rgb(*INK); c.set_line_width(10); c.stroke()  # tail
    hx, hy = gx + 190, gy - 120
    c.move_to(gx + 120, gy - 30); c.line_to(hx - 20, hy + 30); c.set_line_width(70); c.set_source_rgb(*INK); c.stroke()
    c.move_to(gx + 120, gy - 30); c.line_to(hx - 20, hy + 30); c.set_line_width(56); c.set_source_rgb(0.97, 0.95, 0.9); c.stroke()
    for sg in (-1, 1):                                          # horns
        c.new_path(); c.move_to(hx - 10 + sg * 18, hy - 50); c.curve_to(hx - 60 + sg * 10, hy - 130, hx - 120, hy - 110, hx - 110, hy - 70)
        c.set_source_rgb(*INK); c.set_line_width(22); c.stroke_preserve(); c.set_source_rgb(0.75, 0.66, 0.5); c.set_line_width(12); c.stroke()
    c.save(); c.translate(hx, hy); c.rotate(0.35 - 0.25 * yank); c.scale(100, 76); c.arc(0, 0, 1, 0, 6.3); c.restore(); S.stroke_fill(c, (0.97, 0.95, 0.9), 8)
    c.save(); c.translate(hx - 60, hy - 30); c.rotate(-0.6 - 0.5 * yank); c.scale(42, 16); c.arc(0, 0, 1, 0, 6.3); c.restore(); S.stroke_fill(c, (0.95, 0.85, 0.8), 6)  # ear
    c.save(); c.translate(hx + 62, hy + 30); c.scale(26, 20); c.arc(0, 0, 1, 0, 6.3); c.restore(); S.stroke_fill(c, (0.95, 0.82, 0.78), 5)                     # muzzle
    c.new_path(); c.move_to(hx + 40, hy + 50); c.line_to(hx + 34 + 4 * chew, hy + 110); c.line_to(hx + 60, hy + 52); c.close_path(); S.stroke_fill(c, (0.85, 0.82, 0.76), 5)  # beard
    ex, ey = hx + 18, hy - 12
    if yank > 0.2:                                              # furious: brow down, mouth open "MEHH"
        c.arc(ex, ey, 17, 0, 6.3); S.stroke_fill(c, (1, 1, 1), 4); c.arc(ex + 4, ey + 2, 8, 0, 6.3); c.set_source_rgb(*INK); c.fill()
        c.move_to(ex - 24, ey - 30); c.line_to(ex + 26, ey - 14); c.set_line_width(9); c.stroke()
        c.save(); c.translate(hx + 66, hy + 42); c.scale(18, 16 * yank + 4); c.arc(0, 0, 1, 0, 6.3); c.restore(); S.stroke_fill(c, (0.5, 0.05, 0.08), 4)
    else:
        c.arc(ex, ey, 16, 0, 6.3); S.stroke_fill(c, (1, 0.9, 0.35), 4)
        c.rectangle(ex - 9, ey - 4, 18, 8); c.set_source_rgb(*INK); c.fill()                   # goat's sideways pupil
        c.move_to(hx + 50, hy + 44 + 3 * chew); c.line_to(hx + 80, hy + 40); c.set_line_width(4); c.stroke()


FAM = {'tired': ['tired', 'worried', 'tired', 'bored'], 'happy': ['happy', 'grin', 'laugh', 'happy'], 'smug': ['smug', 'proud', 'sly', 'smug'],
       'shock': ['shock', 'gasp', 'shock'], 'confused': ['confused', 'skeptic', 'confused'], 'worried': ['worried', 'shock', 'worried'],
       'bliss': ['happy', 'laugh', 'happy'], 'angry': ['angry', 'angry']}


def pose(who, f):
    """returns rig pose dict P (without outfit) + prop info; None when the character is off set."""
    t = (f - 1) / FPS; sh = shot_at(t)
    if sh not in STAGE.get(who, {}): return None, {}
    P = dict(cx=CX, expr='happy', look=(0, 0), hand={}, hshape={}, fx=[], fxb=[], over=[])
    prop = {}
    cx = CX
    if who == 'darius':
        if sh == 'desert':
            feet, b, hdx, ln, a = R.walk_front(t, cx, 1.35)
            P.update(foot=feet, bob=b, hip_dx=hdx, lean=0.05 + ln, fam='tired', sweat=True, bend=12)
            sw = math.sin(a)
            P['hand'] = {0: (cx - 120 + 30 * sw, 720 - 20 * abs(sw)), 1: (cx + 120 + 30 * sw, 720 - 20 * abs(sw))}
            if 1.3 < t < 2.4:                                       # drags his sleeve across his brow
                k = sm(1.3, 1.55, t) * (1 - sm(2.15, 2.4, t))
                P['hand'][1] = (cx + 40 - 120 * sm(1.55, 2.15, t) * k, 270 + (1 - k) * 450)
        elif sh == 'summer':
            P.update(fam='tired', sweat=True, bend=14, lean=0.04)
            fan = math.sin(t * 22)
            P['hand'] = {1: (cx + 150 + 20 * fan, 300 + 10 * fan), 0: (cx - 110, 640)}; P['hshape'] = {1: 'open'}
            if t > CUE['electricity'] - 0.2:                      # throws both arms out: "no electricity?!"
                k = sm(CUE['electricity'] - 0.2, CUE['electricity'] + 0.1, t)
                P['hand'] = {0: (cx - 120 - 120 * k, 640 - 200 * k), 1: (cx + 150 + 90 * k, 300 + 140 * k)}; P['hshape'] = {0: 'open', 1: 'open'}
                P['fam'] = 'shock'
        elif sh == 'water':
            tip = sm(CUE['needed'] - 0.3, CUE['needed'] + 0.15, t)
            P.update(fam='confused' if tip > 0.5 else 'happy', look=(0.4, -0.6 * tip))
            P['hand'] = {0: (cx - 75, 470 - 120 * tip), 1: (cx + 75, 470 - 120 * tip)}
            prop = dict(jar=1, tip=tip)
            if tip > 0.9: P['head_tilt'] = 0.12 * math.sin(t * 8)       # shakes the jar, nothing comes out
        elif sh == 'flood':
            lift = sm(CUE['flood'] - 0.2, CUE['flood'] + 0.6, t)
            P.update(fam='happy' if lift > 0.9 else 'smug', lean=0.12 - 0.16 * lift, bend=-14 * lift, look=(-0.5, 0.6))
            y = 640 - 330 * lift
            P['hand'] = {0: (cx - 70, y), 1: (cx + 70, y)}
            prop = dict(sluice=1, lift=lift)
            P['foot'] = {0: (cx - 80, 1000, 0.0), 1: (cx + 80, 1000, 0.0)}
        elif sh == 'wall':
            P.update(sit=1, expr='tired', blink=1.0, head_tilt=0.3, zz=True)
            P['hand'] = {0: (cx - 70, 830), 1: (cx + 90, 840)}
        elif sh == 'smash':
            ph = max(0.0, (t - (CUE['smashed'] - 0.45)) / 0.62)
            a = -2.6 + 2.9 * (0.5 - 0.5 * math.cos(math.pi * min(1, (ph % 1.0) / 0.55))) if t > CUE['smashed'] - 0.45 else -2.6 + 0.15 * math.sin(t * 3)
            if t > CUE['smashed'] - 0.45 and (ph % 1.0) > 0.55: a = 0.3 - 2.9 * sm(0.55, 1.0, ph % 1.0)
            piv = (cx + 10, 470)
            P['hand'] = {0: (piv[0] + 110 * math.cos(a), piv[1] + 110 * math.sin(a)), 1: (piv[0] + 160 * math.cos(a), piv[1] + 160 * math.sin(a))}
            P.update(fam='angry' if t < CUE['smashed'] else 'happy', lean=0.1 * math.sin(a + 1.0), bend=10 * math.sin(a))
            P['foot'] = {0: (cx - 90, 1000, 0.0), 1: (cx + 85, 1000, 0.0)}
            prop = dict(mallet=1, ang=a)
        elif sh == 'drag':
            feet, b, hdx, ln, aa = R.walk_side(t, cx, 1, 1.5, 80)
            P.update(foot=feet, bob=b, hip_dx=hdx, lean=0.22 + ln, yaw=0.6, fam='tired', knee={0: -1, 1: -1}, sweat=True)
            P['hand'] = {0: (cx + 140, 640), 1: (cx + 170, 610)}
            prop = dict(rope=1)
        elif sh == 'inside':
            low = sm(CUE['buried'] - 0.4, CUE['buried'] + 0.6, t)
            P.update(fam='happy', lean=0.35 * low, bend=-20 * low, look=(0, 0.8))
            y = 600 + 260 * low
            P['hand'] = {0: (cx - 80, y), 1: (cx + 80, y)}
            P['foot'] = {0: (cx - 85, 1000, 0.0), 1: (cx + 85, 1000, 0.0)}
            prop = dict(block=1, low=low)
        elif sh == 'hot':
            melt = sm(T['hot'][0], T['hot'][1], t)
            fan = math.sin(t * 26)
            P.update(fam='tired', sweat=True, bend=20 + 30 * melt, lean=0.06, bob=40 * melt)
            P['hand'] = {1: (cx + 140 + 25 * fan, 320 + 12 * fan), 0: (cx - 130, 760 + 40 * melt)}; P['hshape'] = {1: 'open'}
    elif who == 'bahram':
        if sh == 'tunnel':
            feet, b, hdx, ln, a = R.walk_front(t, cx, 1.5)
            P.update(foot=feet, bob=b, hip_dx=hdx, lean=0.08 + ln, bend=18, fam='happy', look=(0, -0.2))
            P['hand'] = {1: (cx + 120, 400 + 8 * math.sin(a)), 0: (cx - 170, 560 + 20 * math.sin(a))}
            P['hshape'] = {0: 'open'}
            prop = dict(lamp=1)
        elif sh == 'wall':
            P.update(sit=1, expr='tired', blink=1.0, head_tilt=-0.28, zz=True)
            P['hand'] = {0: (cx - 90, 840), 1: (cx + 70, 830)}
        elif sh == 'smash':
            tt = t - 0.31
            ph = max(0.0, (tt - (CUE['smashed'] - 0.45)) / 0.62)
            a = -2.6 + 0.15 * math.sin(t * 3)
            if tt > CUE['smashed'] - 0.45:
                a = -2.6 + 2.9 * (0.5 - 0.5 * math.cos(math.pi * min(1, (ph % 1.0) / 0.55)))
                if (ph % 1.0) > 0.55: a = 0.3 - 2.9 * sm(0.55, 1.0, ph % 1.0)
            piv = (cx + 10, 470)
            P['hand'] = {0: (piv[0] + 110 * math.cos(a), piv[1] + 110 * math.sin(a)), 1: (piv[0] + 160 * math.cos(a), piv[1] + 160 * math.sin(a))}
            P.update(fam='happy', lean=0.1 * math.sin(a + 1.0), bend=10 * math.sin(a))
            P['foot'] = {0: (cx - 90, 1000, 0.0), 1: (cx + 85, 1000, 0.0)}
            prop = dict(mallet=1, ang=a)
        elif sh == 'drag':
            feet, b, hdx, ln, aa = R.walk_side(t + 0.33, cx, 1, 1.5, 80)
            P.update(foot=feet, bob=b, hip_dx=hdx, lean=0.22 + ln, yaw=0.6, fam='tired', knee={0: -1, 1: -1})
            P['hand'] = {0: (cx + 140, 640), 1: (cx + 170, 610)}
            prop = dict(rope=1)
        elif sh == 'chill':
            j = 5 * math.sin(t * 70)
            P.update(cx=cx + j, fam='worried', steam=True, bend=8, look=(0.3, 0))
            P['hand'] = {0: (cx + 60 + j, 560), 1: (cx - 60 + j, 560)}            # arms hugging himself
            P['elbow'] = {0: 1, 1: -1}
    elif who == 'kaveh':
        if sh == 'walls':
            P.update(fam='smug', look=(-0.8, 0.1), lean=-0.04)
            g = math.sin(t * 5)
            P['hand'] = {0: (cx - 230, 520 + 25 * g), 1: (cx + 100, 620)}; P['hshape'] = {0: 'open'}; P['elbow'] = {1: -1}
        elif sh == 'recipe':
            P.update(fam='happy', look=(-0.8, 0.5), lean=0.05)
            beats = [CUE['sand'], CUE['clay'], CUE['egg'], CUE['lime'], CUE['ash']]
            last = max([b for b in beats if b - 0.2 <= t] or [None]) if any(b - 0.2 <= t for b in beats) else None
            if t < CUE['goat'] - 0.35:
                k = 0.0 if last is None else math.sin(math.pi * min(1, max(0, (t - last + 0.2) / 0.45)))
                P['hand'] = {0: (cx - 120 - 120 * k, 600 - 200 * k + 160 * k * k), 1: (cx + 110, 640)}
                P['hshape'] = {0: 'open' if k > 0.6 else 'fist'}
                if last == CUE['egg'] and t < CUE['egg'] + 0.45: prop = dict(egg=0, crack=sm(CUE['egg'] + 0.1, CUE['egg'] + 0.3, t))
                if last is not None and t < last + 0.4: prop = dict(prop, toss=beats.index(last), toss_t=t - last + 0.2)
            else:                                                            # reaches over and plucks the goat
                k = sm(CUE['goat'] - 0.35, CUE['goat'] - 0.05, t); up = sm(CUE['goat'] + 0.05, CUE['goat'] + 0.4, t)
                P['hand'] = {0: (cx - 120 - 230 * k + 60 * up, 620 - 30 * k - 330 * up), 1: (cx + 110, 640)}
                P['lean'] = -0.12 * k; P['fam'] = 'proud' if up > 0.5 else 'happy'
                if up > 0.2: P['tuft'] = True
        elif sh == 'thick':
            P.update(fam='proud', look=(-1, 0), lean=-0.03)
            knock = sum(math.exp(-((t - c_) / 0.08) ** 2) for c_ in (CUE['thick'] - 0.1, CUE['thick'] + 0.2, CUE['heat']))
            P['hand'] = {0: (cx - 190 - 40 * knock, 520), 1: (cx + 100, 620)}; P['elbow'] = {1: -1}
            if t > CUE['heat'] + 0.2: P['fam'] = 'smug'
    elif who == 'king':
        bowl = (cx - 110, 610)
        P['hand'][0] = bowl
        lick = (t * 1.3) % 1.0
        up = math.sin(math.pi * min(1, lick / 0.6)) if lick < 0.6 else 0.0
        P['hand'][1] = (cx + 40 - 150 * (1 - up) * 0 - 60 * (1 - up), 610 - 230 * up)
        P['elbow'] = {1: -1}
        P.update(fam='bliss' if up > 0.4 else 'smug', look=(0.2, 0.1), lean=-0.03)
        P['blink'] = 1.0 if up > 0.75 else None
        prop = dict(bowl=0, spoon=1, fill=('ice' if sh == 'iceking' else 'faloodeh'))
        if sh == 'cool':
            k = sm(CUE['honestly'] - 0.2, CUE['honestly'] + 0.3, t)
            P['hand'][1] = (cx + 140, 560 - 40 * k)
            P['fam'] = 'smug'
            if t > CUE['cool'] - 0.25: P['expr_fix'] = 'wink'
    return P, prop


def life(P, who, f, L):
    """breathing, head drift, blinks, saccades and expression variety so nobody ever freezes like a cut-out."""
    t = f / FPS; ph = (sum(map(ord, who)) % 97) / 15.0
    P['bob'] = P.get('bob', 0.0) + 3.0 * math.sin(2 * math.pi * 0.32 * t + ph)
    P['breath'] = 0.012 * math.sin(2 * math.pi * 0.32 * t + ph)
    P['head_tilt'] = P.get('head_tilt', 0.0) + 0.04 * math.sin(0.7 * t + ph) + 0.02 * math.sin(1.9 * t)
    if f >= L['next']:
        rr = random.Random(f * 13 + len(who)); L['sacc'] = (rr.uniform(-0.35, 0.35), rr.uniform(-0.2, 0.2)); L['next'] = f + rr.randint(14, 40)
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


def run(who):
    d = os.path.join(OUT, who); os.makedirs(d, exist_ok=True)
    blank = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW, CH)
    info, sp = {}, {}
    L = dict(next=0, sacc=(0, 0), fam=None, cur='happy', since=0, hold=30)
    for f in range(1, NF + 1):
        t = (f - 1) / FPS
        path = os.path.join(d, '%04d.png' % f)
        if who == 'goat':
            if shot_at(t) != 'recipe': blank.write_to_png(path); continue
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW, CH); c = cairo.Context(s); goat_draw(c, t); s.write_to_png(path)
            info[f] = dict(hands={}, prop={})
            continue
        S.TALK.update(mouth=0.0, vis='X', brow=0.0)
        P, prop = pose(who, f)
        if P is None:
            blank.write_to_png(path); sp.clear(); continue
        hard = any(k in prop for k in ('jar', 'sluice', 'mallet', 'block', 'bowl'))
        for h in list(P['hand']):
            if hard: continue
            if h not in sp: sp[h] = (Spring(P['hand'][h][0], 0.22, 0.6), Spring(P['hand'][h][1], 0.26, 0.58))
            P['hand'][h] = (sp[h][0].step(P['hand'][h][0]), sp[h][1].step(P['hand'][h][1]))
        for h in list(sp):
            if h not in P['hand']: sp.pop(h)
        life(P, who, f, L)
        P['outfit'] = OUTFIT[who]
        P['head_fx_back'] = [beard_fx(*BEARD[who])]
        P['head_fx'] = [sweat_fx(t, P.get('sweat', False))]
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW, CH); c = cairo.Context(s)
        if P.get('sit') and 'foot' not in P: pass
        R.draw(c, P)
        hx, hy = P['_head']
        if P.get('zz'): zzz(c, t, hx, hy)
        if P.get('steam'): breath(c, t, hx, hy + 20, 1)
        if P.get('tuft'):                                               # tuft of goat hair held up proudly
            x, y = P['_hands'][0]
            for k in range(7):
                c.move_to(x, y - 6); c.curve_to(x - 20 + 7 * k, y - 40, x - 30 + 10 * k, y - 50, x - 26 + 9 * k, y - 70)
            c.set_source_rgb(*INK); c.set_line_width(7); c.stroke_preserve(); c.set_source_rgb(0.92, 0.9, 0.84); c.set_line_width(3.5); c.stroke()
        s.write_to_png(path)
        hd = P['_hands']; sh_ = P['_shoulders']
        info[f] = dict(hands={h: ((x - CX) * MPP, (CH - y) * MPP) for h, (x, y) in hd.items()}, prop=prop,
                       head=((hx - CX) * MPP, (CH - hy) * MPP, P['_head_rot'], R.R_HEAD * MPP),
                       sh={h: ((x - CX) * MPP, (CH - y) * MPP) for h, (x, y) in sh_.items()})
    json.dump(info, open(os.path.join(d, 'hands.json'), 'w'))


def render_one(who, f, bgcol=(0.93, 0.78, 0.55)):
    S.TALK.update(mouth=0.0, vis='X', brow=0.0)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW, CH); c = cairo.Context(s); c.set_source_rgb(*bgcol); c.paint()
    t = (f - 1) / FPS
    if who == 'goat': goat_draw(c, t); return s
    P, prop = pose(who, f); L = dict(next=0, sacc=(0, 0), fam=None, cur='happy', since=0, hold=30); life(P, who, f, L)
    P['outfit'] = OUTFIT[who]; P['head_fx_back'] = [beard_fx(*BEARD[who])]; P['head_fx'] = [sweat_fx(t, P.get('sweat', False))]
    R.draw(c, P)
    if P.get('zz'): zzz(c, t, *P['_head'])
    if P.get('steam'): breath(c, t, P['_head'][0], P['_head'][1] + 20, 1)
    return s


if os.environ.get('SHEET'):
    from PIL import Image
    picks = [('darius', 30), ('darius', 180), ('darius', 262), ('darius', 540), ('darius', 735), ('bahram', 360), ('bahram', 1290),
             ('kaveh', 900), ('kaveh', 1010), ('kaveh', 1080), ('goat', 1045), ('king', 120), ('king', 1440), ('king', 1508)]
    W = Image.new('RGB', (256 * 7, 341 * 2))
    for i, (w, f) in enumerate(picks):
        s = render_one(w, f)
        im = Image.frombuffer('RGBA', (CW, CH), bytes(s.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB').resize((256, 341), Image.LANCZOS)
        W.paste(im, ((i % 7) * 256, (i // 7) * 341))
    W.save(OUT); sys.exit(0)
for w in WHO: run(w)
print('cast done', WHO)
