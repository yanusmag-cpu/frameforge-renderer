"""Juliane Koepcke cast: skeleton-rig stickmen. Juliane (17, long blonde hair, 70s round glasses, flowered sleeveless
minidress, white sandals), her mother Maria, 1971 passengers + stewardess, her father Hans-Wilhelm (flashback) and three
river loggers. Writes OUT/<who>/NNNN.png + hands.json.   python3 juliane_cast.py OUT [who ...]"""
import sys, os, math, json, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'lib'))
import numpy as np, cairo
import rig as R, stickman as S
from juliane_story import *
from lipsync import analyse

OUT = sys.argv[1]
WHO = sys.argv[2:] or ['juliane', 'jfall', 'mom', 'pass1', 'pass2', 'pass3', 'stew', 'dad', 'logger1', 'logger2', 'logger3']
CW, CH, CX = 768, 1024, 384
MPP = 2.25 / CH
INK = R.INK
OPEN, VIS = analyse(np.frombuffer(open(os.path.join(HERE, 'vo16.raw'), 'rb').read(), np.int16), FPS, NF + 2)
BLONDE = (0.98, 0.8, 0.38)

OUTFIT = {
    'juliane': dict(body=(0.16, 0.72, 0.78), details=['mini'], print_col=(1.0, 0.97, 0.9), hat=None),
    'jfall':   dict(body=(0.16, 0.72, 0.78), details=['mini'], print_col=(1.0, 0.97, 0.9), hat=None),
    'mom':     dict(body=(0.36, 0.6, 0.3), details=['buttons'], button=(0.98, 0.95, 0.85), hat='hair', hair_col=(0.45, 0.3, 0.16)),
    'pass1':   dict(body=(0.62, 0.42, 0.22), details=['suit'], hat='hair', hair_col=(0.12, 0.08, 0.05)),
    'pass2':   dict(body=(0.95, 0.55, 0.15), details=['mini'], print_col=(1.0, 0.9, 0.4), hat='hair', hair_col=(0.1, 0.06, 0.04)),
    'pass3':   dict(body=(0.5, 0.3, 0.6), details=['buttons'], hat='hair', hair_col=(0.55, 0.55, 0.55)),
    'stew':    dict(body=(0.1, 0.42, 0.75), details=['mini', 'buttons'], print_col=(0.1, 0.42, 0.75), robe_col=(0.1, 0.42, 0.75), button=(1, 0.85, 0.3), hat='hair', hair_col=(0.2, 0.1, 0.05), hat3d=True),
    'dad':     dict(body=(0.78, 0.68, 0.45), details=['buttons', 'belt'], button=(0.5, 0.4, 0.25), hat='hair', hat3d=True, hair_col=(0.62, 0.5, 0.35)),
    'logger1': dict(body=(0.9, 0.9, 0.85), details=['belt'], hat='hair', hat3d=True, hair_col=(0.08, 0.05, 0.03)),
    'logger2': dict(body=(0.85, 0.25, 0.18), details=['belt'], hat='hair', hat3d=True, hair_col=(0.08, 0.05, 0.03)),
    'logger3': dict(body=(0.25, 0.5, 0.75), details=['belt'], hat='headband', band_col=(0.95, 0.85, 0.2), hair_col=(0.06, 0.04, 0.03)),
}
BEARD = {'dad': ('short', (0.62, 0.5, 0.35)), 'pass1': None, 'logger3': ('short', (0.06, 0.04, 0.03))}


def sm(a, b, t): t = min(1, max(0, (t - a) / (b - a))); return t * t * (3 - 2 * t)
def talking(who, t): return any(w == who and a <= t <= b for w, a, b in DIALOGUE)


# ---------------------------------------------------------------- Juliane's look: long blonde hair, round 70s glasses, dirt, wound
def long_hair_back(col, up=0.0, wind=0.0, messy=0.0):
    """long straight hair behind the head down past the shoulders; up=1 streams it upward (falling)."""
    def fx(c, hx, hy, r):
        c.new_path()
        L = r * (1.55 - 2.9 * up)
        sw = wind * r * 0.25
        c.move_to(hx - r * 1.02, hy - r * 0.2)
        c.curve_to(hx - r * 1.12 + sw, hy + L * 0.45, hx - r * 1.1 + sw * 1.5, hy + L * 0.8, hx - r * 1.04 + sw * 2, hy + L)
        for k in range(7):                                   # uneven tips
            x0 = hx - r * 1.04 + sw * 2 + (2.08 * r) * (k + 1) / 7
            c.line_to(x0 - r * 0.15, hy + L + (r * 0.12 if k % 2 else -r * 0.04) + messy * r * 0.15 * math.sin(k * 2.3))
            c.line_to(x0, hy + L)
        c.curve_to(hx + r * 1.1 + sw * 1.5, hy + L * 0.8, hx + r * 1.12 + sw, hy + L * 0.45, hx + r * 1.02, hy - r * 0.2)
        c.curve_to(hx + r * 0.9, hy - r * 1.3, hx - r * 0.9, hy - r * 1.3, hx - r * 1.02, hy - r * 0.2)
        c.close_path(); S.set_src(c, col); c.fill_preserve(); pth = c.copy_path()
        c.save(); c.clip(); c.set_source_rgba(0.55, 0.35, 0.05, 0.35); c.set_line_width(3)
        for k in range(-6, 7):
            c.move_to(hx + k * r * 0.17, hy - r * 0.6); c.curve_to(hx + k * r * 0.2, hy + L * 0.3, hx + k * r * 0.18 + sw, hy + L * 0.7, hx + k * r * 0.19 + sw * 2, hy + L); c.stroke()
        c.restore(); c.append_path(pth); c.set_source_rgb(*INK); c.set_line_width(8); c.stroke()
    return fx


def hair_top(col, messy=0.0, up=0.0):
    """centre-parted crown with long side curtains framing the face."""
    def fx(c, hx, hy, r):
        c.save(); c.translate(hx, hy)
        for s in (-1, 1):
            c.new_path(); c.move_to(0, -r * 1.02)
            c.curve_to(s * r * 0.55, -r * 1.08, s * r * 1.05, -r * 0.75, s * r * 1.06, -r * 0.05)
            c.curve_to(s * r * 1.1, r * 0.35 - up * r * 0.8, s * r * 1.02, r * 0.75 - up * r * 1.4, s * r * 0.98, r * 1.0 - up * r * 1.9)
            c.line_to(s * r * 0.84, r * 0.9 - up * r * 1.9)
            c.curve_to(s * r * 0.86, r * 0.3, s * r * 0.82, -r * 0.4, s * r * 0.42, -r * 0.62)
            c.curve_to(s * r * 0.2, -r * 0.72, s * r * 0.06, -r * 0.8, 0, -r * 0.86)
            c.close_path(); S.set_src(c, col); c.fill_preserve(); pth = c.copy_path()
            c.save(); c.clip(); c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(5)
            c.arc(s * r * 0.45, -r * 0.55, r * 0.35, -2.6 if s < 0 else -1.6, -1.5 if s < 0 else -0.5); c.stroke()
            c.set_source_rgba(0.55, 0.35, 0.05, 0.4); c.set_line_width(3)
            for k in range(4):
                c.move_to(s * r * (0.15 + 0.2 * k), -r * 0.95); c.curve_to(s * r * (0.5 + 0.15 * k), -r * 0.6, s * r * (0.85 + 0.03 * k), 0, s * r * 0.92, r * 0.7); c.stroke()
            c.restore(); c.append_path(pth); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
        if messy > 0:                                          # stray strands after the crash
            c.set_source_rgb(*INK); c.set_line_width(4)
            for k, (x, a) in enumerate(((-0.3, -1.9), (0.1, -1.4), (0.45, -1.1), (-0.6, -2.3))):
                c.move_to(x * r, -r * 0.98); c.curve_to(x * r + math.cos(a) * r * 0.3, -r * 1.25, x * r + math.cos(a) * r * 0.45, -r * 1.35, x * r + math.cos(a) * r * 0.55, -r * 1.2); c.stroke()
        c.restore()
    return fx


def glasses_fx(dx=0.0):
    def fx(c, hx, hy, r):
        ey = hy + 0.18 * r; ex = 0.36 * r; X = hx + dx * r
        c.set_source_rgb(0.35, 0.18, 0.08); c.set_line_width(9)
        for s in (-1, 1):
            c.new_path(); c.arc(X + s * ex, ey, 0.22 * r, 0, 2 * math.pi); c.stroke()
        c.move_to(X - ex + 0.22 * r, ey - 0.03 * r); c.curve_to(X - 0.05 * r, ey - 0.1 * r, X + 0.05 * r, ey - 0.1 * r, X + ex - 0.22 * r, ey - 0.03 * r); c.stroke()
        c.set_source_rgba(1, 1, 1, 0.55); c.set_line_width(4)
        for s in (-1, 1): c.new_path(); c.arc(X + s * ex, ey, 0.15 * r, 3.6, 4.3); c.stroke()
    return fx


def dirt_fx(k):
    def fx(c, hx, hy, r):
        rr = random.Random(5)
        for i in range(int(4 * k)):
            x = hx + rr.uniform(-0.7, 0.7) * r; y = hy + rr.uniform(-0.3, 0.75) * r
            c.save(); c.translate(x, y); c.scale(rr.uniform(10, 22), rr.uniform(5, 10)); c.arc(0, 0, 1, 0, 6.3); c.restore()
            c.set_source_rgba(0.45, 0.32, 0.18, 0.45); c.fill()
        c.set_source_rgb(0.85, 0.1, 0.1); c.set_line_width(4)               # small cut on the brow
        c.move_to(hx + 0.42 * r, hy - 0.35 * r); c.line_to(hx + 0.58 * r, hy - 0.28 * r); c.stroke()
    return fx


def sandal_fx(c, e):
    x, y = e
    c.save(); c.translate(x, y); c.scale(22, 9); c.arc(0, 0, 1, 0, 6.3); c.restore()
    c.set_source_rgb(0.96, 0.94, 0.88); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    c.set_source_rgb(0.55, 0.32, 0.12); c.set_line_width(6)
    c.move_to(x - 14, y - 2); c.curve_to(x - 6, y - 14, x + 6, y - 14, x + 14, y - 2); c.stroke()


def body_marks(c, P, t, wound=False, leech=False, maggot=False, mud=0.0):
    """drawn on top of the finished figure: mud on the dress/legs, the arm wound, leeches on the shins."""
    sh = P.get('_shoulders', {}); hd = P.get('_hands', {}); ft = P.get('_feet', {})
    if wound and 1 in sh and 1 in hd:
        a, b = sh[1], hd[1]; x = a[0] + (b[0] - a[0]) * 0.3; y = a[1] + (b[1] - a[1]) * 0.3
        c.save(); c.translate(x + 10, y); c.scale(26, 17); c.arc(0, 0, 1, 0, 6.3); c.restore()
        c.set_source_rgb(0.75, 0.12, 0.12); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
        if maggot:
            for k in range(4):
                c.save(); c.translate(x + 2 + k * 6, y - 5 + (k % 2) * 8 + 2 * math.sin(t * 9 + k)); c.scale(4, 2.4); c.arc(0, 0, 1, 0, 6.3); c.restore()
                c.set_source_rgb(0.98, 0.96, 0.86); c.fill()
    if leech:
        for i in (0, 1):
            if i not in ft: continue
            fx_, fy_ = ft[i]; x, y = fx_ + (6 if i else -6), fy_ - 70 - 25 * i
            c.save(); c.translate(x, y); c.rotate(1.2 + 0.3 * math.sin(t * 3 + i)); c.scale(19, 8); c.arc(0, 0, 1, 0, 6.3); c.restore()
            c.set_source_rgb(0.12, 0.1, 0.08); c.fill()
            c.set_source_rgba(0.6, 0.7, 0.4, 0.8); c.arc(x - 3, y - 6, 3, 0, 6.3); c.fill()


# ---------------------------------------------------------------- poses
FAM = {'happy': ['happy', 'grin', 'happy'], 'shock': ['shock', 'gasp', 'shock'], 'worried': ['worried', 'gasp', 'worried'],
       'tired': ['tired', 'worried', 'tired'], 'pain': ['angry', 'tired', 'angry'], 'confused': ['confused', 'skeptic', 'confused'],
       'disgust': ['disgust', 'angry', 'disgust'], 'proud': ['proud', 'happy'], 'bored': ['bored', 'tired']}
SEAT_BOB = 150.0


def seated(P, cx, spread=86):
    P['bob'] = SEAT_BOB; P['foot'] = {0: (cx - spread, 1000, 0.0), 1: (cx + spread, 1000, 0.0)}; P['knee'] = {0: 1, 1: -1}


def shake(t, k=1.0): return k * (9 * math.sin(t * 37) + 6 * math.sin(t * 53 + 1.0))


def pose(who, f):
    t = (f - 1) / FPS; sh = shot_at(t)
    if who == 'jfall':
        if sh not in ('hook', 'spin', 'trees', 'strike'): return None, {}
    elif sh not in STAGE.get(who, {}): return None, {}
    P = dict(cx=CX, expr='happy', look=(0, 0), hand={}, hshape={}, fx=[], back_fx=[], pre=[], marks={})
    prop = {}; cx = CX
    if who in ('juliane', 'jfall'):
        crashed = t > T['trees'][1] - 0.2 or sh == 'lived'
        P['pre'].append(long_hair_back(BLONDE, up=0.0, messy=0.6 if crashed else 0.0))
        P['fx'].append(hair_top(BLONDE, messy=1.0 if crashed else 0.0))
        if crashed: P['back_fx'].append(dirt_fx(1.0 if sh not in ('end',) else 0.7))
        else: P['fx'].append(glasses_fx())
        P['foot_fx'] = {0: sandal_fx} if crashed else {0: sandal_fx, 1: sandal_fx}
        P['marks'] = dict(wound=crashed and sh not in ('lived',), mud=crashed)
    if who == 'jfall':                                         # strapped in the seat, falling: flailing, hair streaming up
        seated(P, cx, 70)
        P['pre'] = [long_hair_back(BLONDE, up=0.85, wind=math.sin(t * 7))]; P['fx'] = [hair_top(BLONDE, up=0.6)]
        if sh != 'trees': P['fx'].append(glasses_fx()) if t < 1.0 else None
        fl = t * 6.0
        P.update(fam='shock', flare=26 + 10 * math.sin(t * 11), lift_skirt=14)
        P['hand'] = {0: (cx - 230 + 40 * math.sin(fl), 330 + 60 * math.cos(fl * 1.3)), 1: (cx + 230 + 40 * math.sin(fl + 2), 310 + 60 * math.cos(fl * 1.1 + 1))}
        P['hshape'] = {0: 'open', 1: 'open'}
        P['foot'] = {0: (cx - 120 + 30 * math.sin(fl * 1.4), 930 + 40 * math.sin(fl), 0.0), 1: (cx + 120 + 30 * math.sin(fl * 1.2 + 1), 930 + 40 * math.cos(fl), 0.0)}
        if sh == 'trees' and t > CUE['land'] - 0.1: P['fam'] = 'tired'; P['blink'] = 1.0; P['hand'] = {0: (cx - 120, 780), 1: (cx + 120, 780)}
    elif who == 'juliane':
        if sh == 'lived':
            up = sm(CUE['lived'] - 0.35, CUE['lived'] + 0.05, t)
            P.update(fam='shock' if up < 0.5 else 'happy', bob=230 * (1 - up), bend=30 * (1 - up), look=(0.2, 0.1))
            P['hand'] = {0: (cx - 120 - 120 * up, 780 - 520 * up), 1: (cx + 120 + 120 * up, 780 - 520 * up)}; P['hshape'] = {0: 'open', 1: 'open'}
            if up > 0.9: P['bob'] = -40 * abs(math.sin((t - CUE['lived']) * 9)) * math.exp(-(t - CUE['lived']) * 2)
            P['foot'] = {0: (cx - 90, 1000, 0.0), 1: (cx + 90, 1000, 0.0)}
        elif sh == 'cabin':
            seated(P, cx)
            P['bob'] += shake(t, 0.5 + 0.8 * sm(9.0, 10.4, t))
            flash = any(abs(t - x) < 0.25 for x in (8.9, 9.7, 10.2))
            P.update(fam='shock' if flash else 'worried', look=(-0.9, 0) if t < 9.4 else (0.6, -0.2))
            P['hand'] = {0: (cx - 170, 760 + shake(t, 0.3)), 1: (cx + 170, 760)}
            if t > 9.5: P['hand'][1] = (cx + 230, 720)                     # grabs her mother's hand
        elif sh == 'wake':
            P['sit'] = 1; a = T['wake'][0]
            P.update(fam='confused', look=(math.sin(t * 2.2), 0.1), lean=0.0)
            P['hand'] = {0: (cx - 160, 900), 1: (cx + 160, 900)}
            if t < CUE['wakes'] + 0.1: P['blink'] = 1.0; P['fam'] = 'tired'
            if CUE['collar'] - 0.15 < t < CUE['shoe'] - 0.05:
                P['fam'] = 'pain'; P['hand'] = {1: (cx - 70, 560), 0: (cx - 160, 900)}; P['head_tilt'] = 0.15
            elif CUE['shoe'] - 0.05 <= t < CUE['glasses'] - 0.05:
                P['fam'] = 'confused'; P['look'] = (0.3, 1.0); P['head_tilt'] = 0.05
                P['hand'] = {0: (cx - 160, 900), 1: (cx + 100, 930)}; P['hshape'] = {1: 'point'}
            elif t >= CUE['glasses'] - 0.05:
                P['fam'] = 'confused'; P['look'] = (0, 0)
                P['hand'] = {0: (cx - 70, 440), 1: (cx + 70, 440)}; P['hshape'] = {0: 'open', 1: 'open'}   # feeling for glasses that are gone
        elif sh == 'dad':
            P.update(fam='happy', look=(-0.8, -0.1))
            P['hand'] = {0: (cx - 60, 690), 1: (cx + 60, 690)}
            P['fx'] = [hair_top(BLONDE)]; P['fx'].append(glasses_fx()); P['back_fx'] = []; P['marks'] = {}
            P['pre'] = [long_hair_back(BLONDE)]; P['foot_fx'] = {0: sandal_fx, 1: sandal_fx}
            if t > CUE['rule']: P['fam'] = 'proud'; P['look'] = (0.9, 0.3)
        elif sh == 'stream':
            stop = t > CUE['water'] - 0.15
            if not stop:
                feet, b, hdx, ln, a = R.walk_front(t, cx, 1.6)
                P.update(foot=feet, bob=b, hip_dx=hdx, lean=0.05 + ln, fam='tired')
                P['hand'] = {0: (cx - 140, 680 + 30 * math.sin(a)), 1: (cx - 40, 560)}           # cradling the hurt arm
            else:
                P.update(fam='happy', look=(0.6, 0.8), bend=12)
                P['hand'] = {0: (cx + 220, 600), 1: (cx - 40, 560)}; P['hshape'] = {0: 'point'}
        elif sh == 'walk':
            feet, b, hdx, ln, a = R.walk_front(t, cx, 1.5)
            P.update(foot=feet, bob=b + 40, hip_dx=hdx, lean=0.06 + ln, fam='tired')      # knee-deep in the water
            P['hand'] = {0: (cx - 150, 680 + 40 * math.sin(a)), 1: (cx - 40, 560)}
            if t > CUE['leech'] - 0.1: P['marks']['leech'] = True
            if CUE['leech'] < t < CUE['rain']: P['fam'] = 'disgust'; P['look'] = (0.2, 1.0)
            if CUE['rain'] - 0.05 < t < CUE['maggot'] - 0.1:
                P['fam'] = 'tired'; P['hand'] = {0: (cx - 70, 300), 1: (cx - 40, 560)}; P['hshape'] = {0: 'open'}
            if t >= CUE['maggot'] - 0.1:
                P['fam'] = 'disgust'; P['look'] = (0.9, 0.5); P['head_tilt'] = 0.2; P['marks']['maggot'] = True
                P['hand'] = {0: (cx - 150, 700), 1: (cx + 180, 520)}
        elif sh == 'gas':
            k = sm(CUE['pour'] - 0.3, CUE['pour'], t)
            P.update(fam='worried' if k < 0.9 else 'pain', look=(0.8, 0.4))
            P['hand'] = {1: (cx + 190, 620), 0: (cx - 140 + 260 * k, 720 - 130 * k)}
            P['marks']['maggot'] = k < 0.9
            prop = dict(can=1, tilt=k * 110, pour=t > CUE['pour'])
            if t > CUE['pour']: P['bob'] = shake(t, 0.25)
        elif sh == 'loggers':
            P['sit'] = 1
            P.update(fam='tired', look=(0.9, -0.1))
            P['hand'] = {0: (cx - 150, 880), 1: (cx + 150, 880)}
            if t > CUE['find']: P['fam'] = 'happy'; P['look'] = (1.0, -0.3)
            if t > CUE['freak'] + 0.2: P['hand'][1] = (cx + 200, 520 + 30 * math.sin(t * 8)); P['hshape'] = {1: 'open'}
        elif sh == 'end':
            P['sit'] = 1
            P.update(fam='happy' if t < CUE['could'] else 'proud', look=(-0.6, -0.2))
            P['hand'] = {0: (cx - 120, 860), 1: (cx + 120, 860)}
    elif who == 'mom':
        seated(P, cx)
        P['bob'] += shake(t + 0.3, 0.5 + 0.8 * sm(9.0, 10.4, t))
        flash = any(abs(t - x) < 0.25 for x in (8.9, 9.7, 10.2))
        P.update(fam='shock' if flash else 'worried', look=(-0.8, 0.0))
        P['hand'] = {0: (cx - 170, 760), 1: (cx + 170, 760)}
        if t > 9.5: P['hand'][0] = (cx - 230, 720)
    elif who in ('pass1', 'pass2', 'pass3'):
        seated(P, cx)
        ph = {'pass1': 0.1, 'pass2': 0.5, 'pass3': 0.9}[who]
        P['bob'] += shake(t + ph, 0.5 + 0.8 * sm(9.0, 10.4, t))
        flash = any(abs(t - x) < 0.25 for x in (8.9, 9.7, 10.2))
        P.update(fam='shock' if flash else 'worried', look=(0.5 - ph, -0.2))
        if who == 'pass1': P['hand'] = {0: (cx - 30, 520), 1: (cx + 30, 520)}                 # praying hands
        elif who == 'pass2': P['hand'] = {0: (cx - 90, 770), 1: (cx + 90, 770)}; prop = dict(gift=1)   # a Christmas present on her lap
        else: P['hand'] = {0: (cx - 190, 700), 1: (cx + 190, 700)}
    elif who == 'stew':
        g = math.sin(t * 5)
        P.update(fam='worried', lean=0.08 * g + 0.04 * shake(t, 0.01), look=(0.5, 0))
        P['hand'] = {0: (cx - 200, 560 + 30 * g), 1: (cx + 210, 540 - 30 * g)}; P['hshape'] = {0: 'open', 1: 'open'}
    elif who == 'dad':
        P.update(fam='happy', look=(0.7, 0.0))
        P['hand'] = {0: (cx - 110, 640), 1: (cx + 120, 640)}
        if t > CUE['rule'] - 0.4:
            P['hand'] = {0: (cx - 110, 640), 1: (cx - 260, 380)}; P['hshape'] = {1: 'point'}; P['fam'] = 'proud'; P['look'] = (-1, 0)
    elif who.startswith('logger'):
        ashore = (sh == 'loggers' and who in ('logger1', 'logger2') and t > T['loggers'][0] + 2.0)
        if not ashore:                                           # kneeling in the canoe, paddling
            P['sit'] = 1; ph = t * 2.4 + {'logger1': 0, 'logger2': 1.3, 'logger3': 2.6}[who]
            s_ = math.sin(ph)
            P['hand'] = {0: (cx + 40 + 120 * s_, 520 + 120 * s_), 1: (cx + 160 + 120 * s_, 760 + 60 * s_)}
            P.update(fam='happy', look=(0.6, 0.1)); prop = dict(paddle=1)
            if sh == 'loggers' and t > CUE['freak'] - 0.1:
                P['fam'] = 'shock'; P['hand'] = {0: (cx - 160, 300), 1: (cx + 160, 300)}; P['hshape'] = {0: 'open', 1: 'open'}; prop = {}
            if sh == 'end' and who == 'logger1': P['fam'] = 'happy'
        else:
            jump = sm(CUE['freak'] - 0.1, CUE['freak'] + 0.15, t)
            P.update(fam='happy' if jump < 0.5 else 'shock', look=(-1.0, 0.1), lean=-0.14 * jump)
            P['bob'] = -70 * math.sin(math.pi * min(1, max(0, (t - CUE['freak'] + 0.1) / 0.45)))
            P['hand'] = {0: (cx - 120, 640), 1: (cx + 120, 640)}
            if jump > 0.5:
                if who == 'logger1': P['hand'] = {0: (cx - 230, 420), 1: (cx + 240, 330 + 20 * math.sin(t * 9))}; P['hshape'] = {0: 'open', 1: 'point'}
                else: P['hand'] = {0: (cx - 70, 250), 1: (cx + 70, 250)}; P['hshape'] = {0: 'open', 1: 'open'}
    if talking(who, t):
        S.TALK['mouth'] = float(OPEN[f - 1]); S.TALK['vis'] = VIS[f - 1]; P['expr_fix'] = 'talk_shock'; P['fam'] = 'shock'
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


def draw_one(who, f, t, P, c):
    P['outfit'] = OUTFIT[who]
    P['pre_head_fx'] = P.pop('pre', [])
    P['head_fx_back'] = P.pop('back_fx', []) + ([S_beard(*BEARD[who])] if BEARD.get(who) else [])
    if who in ('mom', 'pass2', 'stew', 'pass3'):
        col = OUTFIT[who]['hair_col']; P['pre_head_fx'].append(bob_hair(col, 1.15 if who != 'pass3' else 0.9))
    P['head_fx'] = P.pop('fx', [])
    marks = P.pop('marks', {})
    pre = P.pop('pre_head_fx', [])
    if pre:                                    # long hair hangs BEHIND the body: dry-run to find the head, draw hair first
        import copy
        Q = copy.deepcopy({k: v for k, v in P.items() if not callable(v) and k not in ('head_fx', 'head_fx_back', 'foot_fx')})
        Q['outfit'] = P['outfit']; scratch = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 8, 8)); R.draw(scratch, Q)
        hx, hy = Q['_head']; rot = Q['_head_rot']
        c.save(); c.translate(hx, hy); c.rotate(rot); c.translate(-hx, -hy)
        for fx in pre: fx(c, hx, hy, R.R_HEAD)
        c.restore()
    R.draw(c, P)
    if marks: body_marks(c, P, t, **marks)


def bob_hair(col, L):
    def fx(c, hx, hy, r):
        c.new_path(); c.move_to(hx - r * 1.05, hy - r * 0.1)
        c.curve_to(hx - r * 1.2, hy + r * L * 0.6, hx - r * 1.0, hy + r * L, hx - r * 0.6, hy + r * L)
        c.line_to(hx + r * 0.6, hy + r * L); c.curve_to(hx + r * 1.0, hy + r * L, hx + r * 1.2, hy + r * L * 0.6, hx + r * 1.05, hy - r * 0.1)
        c.curve_to(hx + r * 0.9, hy - r * 1.3, hx - r * 0.9, hy - r * 1.3, hx - r * 1.05, hy - r * 0.1)
        c.close_path(); S.stroke_fill(c, col, 7)
    return fx


def S_beard(kind, col):
    L = {'short': 1.0, 'long': 1.4}[kind]
    def fx(c, hx, hy, r):
        c.new_path(); c.move_to(hx - r * 0.93, hy + r * 0.3)
        c.curve_to(hx - r * 0.86, hy + r * 0.95, hx - r * 0.42, hy + r * L, hx, hy + r * L)
        c.curve_to(hx + r * 0.42, hy + r * L, hx + r * 0.86, hy + r * 0.95, hx + r * 0.93, hy + r * 0.3)
        c.curve_to(hx + r * 0.7, hy + r * 0.62, hx + r * 0.42, hy + r * 0.86, hx, hy + r * 0.86)
        c.curve_to(hx - r * 0.42, hy + r * 0.86, hx - r * 0.7, hy + r * 0.62, hx - r * 0.93, hy + r * 0.3)
        c.close_path(); S.stroke_fill(c, col, 6)
    return fx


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
        hard = any(k in prop for k in ('can', 'paddle')) or who == 'jfall'
        for h in list(P['hand']):
            if hard: continue
            if h not in sp: sp[h] = (Spring(P['hand'][h][0], 0.22, 0.6), Spring(P['hand'][h][1], 0.26, 0.58))
            P['hand'][h] = (sp[h][0].step(P['hand'][h][0]), sp[h][1].step(P['hand'][h][1]))
        for h in list(sp):
            if h not in P['hand']: sp.pop(h)
        life(P, who, f, L)
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW, CH); c = cairo.Context(s)
        draw_one(who, f, t, P, c)
        s.write_to_png(path)
        hx, hy = P['_head']; hd = P['_hands']; sh_ = P['_shoulders']
        info[f] = dict(hands={h: ((x - CX) * MPP, (CH - y) * MPP) for h, (x, y) in hd.items()}, prop=prop,
                       head=((hx - CX) * MPP, (CH - hy) * MPP, P['_head_rot'], R.R_HEAD * MPP),
                       sh={h: ((x - CX) * MPP, (CH - y) * MPP) for h, (x, y) in sh_.items()})
    json.dump(info, open(os.path.join(d, 'hands.json'), 'w'))


if os.environ.get('SHEET'):
    from PIL import Image
    picks = [('juliane', F(5.4)), ('juliane', F(9.6)), ('juliane', F(17.9)), ('juliane', F(19.0)), ('juliane', F(19.9)), ('juliane', F(21.6)),
             ('juliane', F(27.7)), ('juliane', F(29.2)), ('jfall', F(1.5)), ('mom', F(9.0)), ('pass1', F(9.0)), ('pass2', F(9.0)),
             ('stew', F(9.0)), ('dad', F(21.6)), ('logger1', F(32.5)), ('logger2', F(32.5)), ('logger3', F(31.0)), ('logger1', F(34.5))]
    W = Image.new('RGB', (256 * 6, 341 * 3))
    for i, (w, f) in enumerate(picks):
        S.TALK.update(mouth=0.0, vis='X', brow=0.0)
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW, CH); c = cairo.Context(s); c.set_source_rgb(0.6, 0.8, 0.95); c.paint()
        P, prop = pose(w, f); L = dict(next=0, sacc=(0, 0), fam=None, cur='happy', since=0, hold=30); life(P, w, f, L)
        draw_one(w, f, (f - 1) / FPS, P, c)
        im = Image.frombuffer('RGBA', (CW, CH), bytes(s.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB').resize((256, 341), Image.LANCZOS)
        W.paste(im, ((i % 6) * 256, (i // 6) * 341))
    W.save(OUT); sys.exit(0)
for w in WHO: run(w)
print('cast done', WHO)
