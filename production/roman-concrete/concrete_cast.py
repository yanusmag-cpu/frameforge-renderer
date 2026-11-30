"""Roman concrete cast: skeleton-rig stickmen with period outfits, poses per shot, life layer and lip sync on the
apprentice's two quoted lines. Writes OUT/<who>/NNNN.png + hands.json. python3 concrete_cast.py OUT [who ...]"""
import sys, os, math, json, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'lib'))
import numpy as np, cairo
import rig as R, stickman as S
from concrete_story import *
from lipsync import analyse

OUT = sys.argv[1]
WHO = sys.argv[2:] or ['marcus', 'lucius', 'dave', 'porter', 'porter2', 'fisher', 'merchant', 'sailor', 'craner', 'kid', 'netman']
CW, CH, CX = 768, 1024, 384
MPP = 2.25 / CH
INK = R.INK
OPEN, VIS = analyse(np.frombuffer(open(os.path.join(HERE, 'vo16.raw'), 'rb').read(), np.int16), FPS, NF + 2)

OUTFIT = {
    'marcus': dict(body=(0.78, 0.3, 0.2), details=['belt', 'hem'], trim=(0.95, 0.75, 0.3), hat='hair', hat3d=True, hair_col=(0.35, 0.3, 0.28)),
    'lucius': dict(body=(0.35, 0.62, 0.92), details=['belt', 'hem'], trim=(0.95, 0.9, 0.75), hat='hair', hair_col=(0.42, 0.24, 0.1)),
    'dave':   dict(body=(1.0, 0.5, 0.05), details=['hem', 'belt'], trim=(0.85, 0.88, 0.85), hat='hair', hat3d=True, hair_col=(0.2, 0.14, 0.08)),
}
OUTFIT.update(
    porter=dict(body=(0.92, 0.78, 0.5), details=['belt', 'hem'], trim=(0.6, 0.35, 0.15), hat='headband', band_col=(0.9, 0.2, 0.15), hair_col=(0.15, 0.1, 0.06)),
    porter2=dict(body=(0.55, 0.7, 0.4), details=['belt', 'hem'], trim=(0.3, 0.45, 0.2), hat='hair', hair_col=(0.1, 0.07, 0.05)),
    fisher=dict(body=(0.3, 0.45, 0.65), details=['belt'], trim=(0.2, 0.3, 0.5), hat='hair', hair_col=(0.6, 0.6, 0.6)),
    merchant=dict(body=(0.75, 0.2, 0.5), details=['toga'], toga_col=(0.98, 0.95, 0.88), trim=(1.0, 0.75, 0.2), hat='hair', hair_col=(0.2, 0.12, 0.06)),
    sailor=dict(body=(0.95, 0.95, 0.9), details=['belt', 'hem'], trim=(0.2, 0.35, 0.8), hat='headband', band_col=(0.15, 0.35, 0.85), hair_col=(0.3, 0.18, 0.08)),
    craner=dict(body=(0.85, 0.55, 0.3), details=['belt', 'hem'], trim=(0.5, 0.25, 0.1), hat='hair', hair_col=(0.08, 0.05, 0.04)),
    kid=dict(body=(1.0, 0.82, 0.3), details=['belt'], trim=(0.8, 0.4, 0.1), hat='hair', hair_col=(0.5, 0.28, 0.1)),
    netman=dict(body=(0.62, 0.5, 0.38), details=['belt', 'hem'], trim=(0.4, 0.3, 0.2), hat='headband', band_col=(0.95, 0.9, 0.8), hair_col=(0.25, 0.15, 0.08)))
BEARD = {'porter': ('short', (0.15, 0.1, 0.06)), 'porter2': None, 'fisher': ('long', (0.85, 0.85, 0.85)), 'merchant': None, 'sailor': ('curly', (0.3, 0.18, 0.08)),
         'craner': ('short', (0.08, 0.05, 0.04)), 'kid': None, 'netman': ('short', (0.25, 0.15, 0.08)),'marcus': ('short', (0.42, 0.36, 0.33)), 'lucius': None, 'dave': ('short', (0.25, 0.17, 0.1))}


def sm(a, b, t): t = min(1, max(0, (t - a) / (b - a))); return t * t * (3 - 2 * t)
def talking(who, t): return any(w == who and a <= t <= b for w, a, b in DIALOGUE)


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


FAM = {'tired': ['tired', 'worried', 'tired', 'bored'], 'happy': ['happy', 'grin', 'laugh', 'happy'], 'smug': ['smug', 'proud', 'sly', 'smug'],
       'shock': ['shock', 'gasp', 'shock'], 'confused': ['confused', 'skeptic', 'confused'], 'worried': ['worried', 'shock', 'worried'],
       'bliss': ['happy', 'laugh', 'happy'], 'angry': ['angry', 'angry'], 'proud': ['proud', 'smug', 'grin']}




def pose(who, f):
    t = (f - 1) / FPS; sh = shot_at(t)
    if sh not in STAGE.get(who, {}): return None, {}
    P = dict(cx=CX, expr='happy', look=(0, 0), hand={}, hshape={})
    prop = {}
    cx = CX
    if who == 'marcus':
        if sh in ('dump', 'bro'):
            tip = sm(0.2, 1.1, t) if sh == 'dump' else 1.0 - sm(4.4, 4.9, t)
            P.update(fam='smug', lean=0.06 + 0.06 * tip, look=(0.6, 0.5))
            P['hand'] = {0: (cx - 80, 660 - 40 * tip), 1: (cx + 110, 640 - 30 * tip)}
            prop = dict(basket=1, tilt=tip * 115, pour=tip > 0.6 and sh == 'dump')
            if sh == 'bro':
                P['look'] = (-1, 0.1); P['fam'] = 'smug'
                if t > 4.6: P['hand'] = {0: (cx - 150, 520), 1: (cx + 150, 520)}; P['hshape'] = {0: 'open', 1: 'open'}; prop = {}
                if t > 4.6: P['head_tilt'] = 0.1                      # shrug: "what?"
        elif sh == 'ash':
            ph = ((t - T['ash'][0]) / 0.95) % 1.0
            u = math.sin(math.pi * ph)
            P['hand'] = {0: (cx - 90 + 140 * ph, 680 - 140 * u), 1: (cx + 10 + 160 * ph, 560 - 180 * u)}
            P.update(fam='happy', lean=0.12 * (1 - u), bend=10 * (1 - u), look=(0.4, 0.5))
            P['foot'] = {0: (cx - 85, 1000, 0.0), 1: (cx + 85, 1000, 0.0)}
            prop = dict(shovel=1, ph=ph)
        elif sh == 'stronger':
            sip = math.sin(math.pi * min(1, ((t - T['stronger'][0]) % 1.1) / 0.7)) if ((t - T['stronger'][0]) % 1.1) < 0.7 else 0.0
            P['hand'] = {1: (cx + 70 - 20 * sip, 520 - 200 * sip), 0: (cx - 100, 610)}; P['elbow'] = {0: 1}
            P.update(fam='smug', look=(0.8, 0.0))
            P['blink'] = 1.0 if sip > 0.6 else None
            prop = dict(cup=1)
        elif sh == 'basket':
            give = sm(CUE['basket'] - 0.3, CUE['basket'] + 0.1, t)
            P.update(fam='smug', look=(-1, 0))
            if t < CUE['basket'] + 0.15:
                P['hand'] = {0: (cx - 120 - 80 * give, 560), 1: (cx - 40 - 80 * give, 560)}
                prop = dict(basket2=1)
            else:
                P['hand'] = {0: (cx - 80, 610), 1: (cx + 100, 620)}; P['elbow'] = {0: 1, 1: -1}; P['fam'] = 'proud'
        elif sh == 'end':
            P['hand'] = {0: (cx + 60, 560), 1: (cx - 60, 560)}; P['elbow'] = {0: 1, 1: -1}     # arms crossed
            P.update(fam='proud' if t < CUE['empire'] - 0.4 else 'happy', look=(-0.6, 0.3))
    elif who == 'lucius':
        if sh == 'bro':
            run = t < T['bro'][0] + 1.2
            if run:
                feet, b, hdx, ln, a = R.walk_front(t, cx, 2.6)
                P.update(foot=feet, bob=b * 1.4, hip_dx=hdx, lean=0.12 + ln, fam='shock')
                sw = math.sin(a); P['hand'] = {0: (cx - 150 + 60 * sw, 600 - 60 * abs(sw)), 1: (cx + 150 + 60 * sw, 600 - 60 * abs(sw))}
            else:
                g = math.sin(t * 9)
                P.update(fam='shock', lean=-0.04 + 0.03 * g, look=(1, 0.3))
                P['hand'] = {0: (cx - 230 + 15 * g, 470 + 20 * g), 1: (cx + 250, 400 + 25 * math.sin(t * 7))}
                P['hshape'] = {0: 'open', 1: 'point'}
        elif sh == 'wrecks':
            k = sm(CUE['wrecks'] - 0.1, CUE['wrecks'] + 0.4, t)
            P.update(fam='smug' if k < 0.3 else 'shock', look=(0.6, 0.6 * k))
            P['hand'] = {1: (cx + 190, 600 - 20 * math.sin(t * 3)), 0: (cx - 110, 640)}
            P['hshape'] = {1: 'open' if k > 0.5 else 'fist'}
            prop = dict(chunk=1, crumble=k)
        elif sh == 'stronger':
            hit = sm(CUE['stronger'] - 0.05, CUE['stronger'] + 0.1, t)
            P.update(fam='happy' if hit < 0.5 else 'shock', look=(0.7, 0.2))
            P['hand'] = {0: (cx - 110, 640), 1: (cx + 110, 640)}
            if hit > 0.5:
                P['hand'] = {0: (cx - 160, 420), 1: (cx + 160, 420)}; P['hshape'] = {0: 'open', 1: 'open'}; P['wet'] = True
                P['bob'] = -14 * math.exp(-(t - CUE['stronger']) * 6)
        elif sh == 'basket':
            P.update(fam='tired' if t < CUE['okay'] - 0.1 else 'tired', look=(1, 0))
            P['hand'] = {0: (cx - 100, 640), 1: (cx + 100, 640)}
            if t > CUE['okay'] + 0.5: P['hand'][1] = (cx + 210, 560); P['hshape'] = {1: 'open'}
            if t > CUE['basket'] + 0.15:
                P['hand'] = {0: (cx + 60, 540), 1: (cx + 190, 540)}; prop = dict(basket2=1); P['fam'] = 'happy'
        elif sh == 'end':
            tip = sm(28.3, 29.0, t)
            P.update(fam='laugh', lean=0.08 * tip, look=(0.6, 0.5))
            P['hand'] = {0: (cx - 80, 660 - 40 * tip), 1: (cx + 110, 640 - 30 * tip)}
            prop = dict(basket=1, tilt=tip * 115, pour=tip > 0.6)
            P['bob'] = -20 * abs(math.sin(t * 6)) * sm(29.0, 29.3, t)
    elif who == 'dave':
        k = sm(CUE['crumbling'] - 0.2, CUE['crumbling'] + 0.3, t); fp = sm(CUE['fifty'] - 0.1, CUE['fifty'] + 0.25, t)
        P.update(fam='happy' if k < 0.5 else 'shock', look=(0.8, 0))
        P['hand'] = {0: (cx - 100, 620), 1: (cx + 100, 620)}
        if k > 0.3: P['hand'] = {0: (cx - 120, 250), 1: (cx + 120, 250)}           # hands on his head
        if fp > 0.3: P['hand'] = {1: (cx + 30, 300), 0: (cx - 110, 640)}; P['fam'] = 'tired'   # facepalm
    elif who in ('porter', 'porter2'):
        feet, b, hdx, ln, a = R.walk_front(t + (0.4 if who == 'porter2' else 0), cx, 1.5)
        if who == 'porter2':
            ph = (t * 0.5) % 1.0; lift = math.sin(math.pi * ph)
            P.update(fam='tired', bend=10 + 20 * lift, lean=0.15 * lift)
            P['hand'] = {0: (cx - 90, 700 - 220 * lift), 1: (cx + 90, 700 - 220 * lift)}; prop = dict(sack=1)
        else:
            P.update(foot=feet, bob=b, hip_dx=hdx, lean=0.04 + ln, fam='happy')
            P['hand'] = {1: (cx + 70, 300), 0: (cx - 120 + 30 * math.sin(a), 680)}; prop = dict(amph=1)
    elif who == 'fisher':
        jerk = max(0.0, math.sin(t * 1.7)) ** 8
        P.update(sit=1, fam='bored' if jerk < 0.5 else 'shock', look=(0.6, 0.4))
        P['hand'] = {0: (cx + 60, 760 - 60 * jerk), 1: (cx + 140, 700 - 90 * jerk)}; prop = dict(rod=1, jerk=jerk)
    elif who == 'merchant':
        w_ = math.sin(t * 8)
        P.update(fam='happy', look=(0.5, 0))
        P['hand'] = {1: (cx + 200 + 40 * w_, 260), 0: (cx - 100, 620)}; P['hshape'] = {1: 'open'}
    elif who == 'sailor':
        ph = math.sin(t * 4)
        P.update(fam='angry' if ph > 0.6 else 'tired', lean=0.1 * ph)
        P['hand'] = {0: (cx + 60, 420 + 120 * ph), 1: (cx + 70, 560 - 120 * ph)}; prop = dict(rope=1)
    elif who == 'craner':
        feet, b, hdx, ln, a = R.walk_front(t, cx, 1.2)
        P.update(foot=feet, bob=b, hip_dx=hdx, lean=0.15, fam='tired')
        P['hand'] = {0: (cx - 150, 420), 1: (cx + 150, 420)}
    elif who == 'kid':
        j = abs(math.sin(t * 6))
        P.update(fam='laugh', bob=-60 * j, look=(-0.5, 0))
        P['hand'] = {0: (cx - 180, 300 - 60 * j), 1: (cx + 180, 300 - 60 * j)}; P['hshape'] = {0: 'open', 1: 'open'}
    elif who == 'netman':
        sh_ = math.sin(t * 5)
        P.update(fam='happy', look=(0.3, 0.4))
        P['hand'] = {0: (cx - 180, 560 + 40 * sh_), 1: (cx + 180, 560 - 40 * sh_)}; prop = dict(net=1)
    if talking(who, t):
        S.TALK['mouth'] = float(OPEN[f - 1]); S.TALK['vis'] = VIS[f - 1]; P['expr_fix'] = 'talk'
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


def draw_one(who, f, t, P, c):
    P['outfit'] = OUTFIT[who]
    P['head_fx_back'] = [beard_fx(*BEARD[who])] if BEARD[who] else []
    P['head_fx'] = [sweat_fx(t, P.get('wet', False))]
    R.draw(c, P)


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
        hard = any(k in prop for k in ('basket', 'basket2', 'shovel', 'chunk', 'rod'))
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
    picks = [('marcus', 20), ('marcus', 130), ('marcus', 320), ('marcus', 460), ('marcus', 860), ('lucius', 125), ('lucius', 200),
             ('lucius', 470), ('lucius', 790), ('lucius', 900), ('dave', 735), ('dave', 760)]
    W = Image.new('RGB', (256 * 6, 341 * 2))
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
