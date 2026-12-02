"""Alcatraz 1962 cast: Frank Morris (dark slick hair), John Anglin (light brown, wavy), Clarence Anglin (black hair, thin
mustache) in prison blues with their numbers; the night guard (peaked cap, torch); the tower guard with his rifle; the
prison barber; inmates and guards for the cell tiers."""
import sys, os
FILMDIR = os.path.dirname(os.path.abspath(__file__)); COMMON = os.path.join(FILMDIR, '..', 'common')
sys.path[:0] = [FILMDIR, COMMON, os.path.join(COMMON, 'lib')]
exec(open(os.path.join(FILMDIR, 'story.py')).read())
exec(open(os.path.join(COMMON, 'core_cast.py')).read())

ALL = ['morris', 'john', 'clarence', 'guard', 'tguard', 'barber', 'in1', 'in2', 'in3', 'gd1']
BLUE = (0.42, 0.55, 0.72); BLUED = (0.3, 0.4, 0.55); GUARDC = (0.28, 0.32, 0.4)
OUTFIT = {
    'morris':   dict(body=BLUE, details=['buttons', 'belt'], button=(0.9, 0.9, 0.95), hat='hair', hair_col=(0.12, 0.08, 0.05)),
    'john':     dict(body=BLUE, details=['buttons', 'belt'], button=(0.9, 0.9, 0.95), hat='hair', hair_col=(0.62, 0.45, 0.25)),
    'clarence': dict(body=BLUED, details=['buttons', 'belt'], button=(0.9, 0.9, 0.95), hat='hair', hair_col=(0.08, 0.06, 0.05)),
    'guard':    dict(body=GUARDC, details=['suit', 'buttons', 'belt'], button=(0.95, 0.82, 0.35), hat='hair', hair_col=(0.3, 0.2, 0.1)),
    'tguard':   dict(body=GUARDC, details=['suit', 'buttons'], button=(0.95, 0.82, 0.35), hat='hair', hair_col=(0.2, 0.15, 0.1)),
    'barber':   dict(body=(0.97, 0.97, 0.95), details=['buttons'], button=(0.3, 0.3, 0.35), hat='hair', hair_col=(0.55, 0.55, 0.6)),
    'in1': dict(body=BLUE, details=['buttons'], button=(0.9, 0.9, 0.95), hat='hair', hair_col=(0.4, 0.25, 0.1)),
    'in2': dict(body=BLUED, details=['belt'], hat='hair', hair_col=(0.85, 0.7, 0.4)),
    'in3': dict(body=BLUE, details=['buttons'], button=(0.9, 0.9, 0.95), hat='hair', hair_col=(0.1, 0.08, 0.06)),
    'gd1': dict(body=GUARDC, details=['suit', 'buttons'], button=(0.95, 0.82, 0.35), hat='hair', hair_col=(0.3, 0.2, 0.1)),
}
NUM = {'morris': '1441', 'john': '1476', 'clarence': '1485', 'in1': '1259', 'in2': '1384', 'in3': '1520'}


def number_fx(n):
    def fx(c, P):
        sh = P.get('_shoulders', {})
        if 0 in sh and 1 in sh:
            (ax, ay), (bx_, by) = sh[0], sh[1]; x = (ax + bx_) / 2 + 40; y = (ay + by) / 2 + 90
            c.new_path(); c.rectangle(x - 4, y - 26, 96, 40); S.stroke_fill(c, (0.97, 0.97, 0.95), 4)
            c.select_font_face('Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(30); c.set_source_rgb(*INK)
            c.move_to(x + 2, y + 6); c.show_text(n)
    return fx


def slick(col):                                   # 60s slicked-back hair with a quiff
    def fx(c, hx, hy, r):
        c.new_path(); c.move_to(hx - r * 0.98, hy - r * 0.1); c.curve_to(hx - r * 1.05, hy - r * 1.25, hx + r * 0.6, hy - r * 1.45, hx + r * 1.0, hy - r * 0.45)
        c.curve_to(hx + r * 0.7, hy - r * 0.75, hx + r * 0.2, hy - r * 0.8, hx - r * 0.3, hy - r * 0.55); c.curve_to(hx - r * 0.6, hy - r * 0.5, hx - r * 0.85, hy - r * 0.3, hx - r * 0.98, hy - r * 0.1)
        c.close_path(); S.stroke_fill(c, col, 6)
        c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(5); c.move_to(hx - r * 0.5, hy - r * 0.95); c.curve_to(hx, hy - r * 1.15, hx + r * 0.4, hy - r * 1.05, hx + r * 0.7, hy - r * 0.75); c.stroke()
    return fx


def spoon(c, x, y, t):
    c.set_source_rgb(*INK); c.set_line_width(14); c.move_to(x, y + 20); c.line_to(x + 30, y - 110); c.stroke()
    c.set_source_rgb(0.8, 0.8, 0.85); c.set_line_width(8); c.move_to(x, y + 20); c.line_to(x + 30, y - 110); c.stroke()
    c.new_path(); c.save(); c.translate(x + 36, y - 140); c.rotate(0.2); c.scale(22, 34); c.arc(0, 0, 1, 0, 6.3); c.restore(); S.stroke_fill(c, (0.85, 0.85, 0.9), 5)


def brush(c, x, y, t):
    c.set_source_rgb(*INK); c.set_line_width(10); c.move_to(x, y + 20); c.line_to(x + 40, y - 80); c.stroke()
    c.new_path(); c.arc(x + 46, y - 92, 12, 0, 6.3); S.stroke_fill(c, (0.95, 0.75, 0.6), 4)


def torch(c, x, y, t):
    c.save(); c.translate(x, y); c.rotate(-0.25)
    c.new_path(); c.rectangle(-18, -20, 120, 40); S.stroke_fill(c, (0.3, 0.3, 0.32), 5)
    c.new_path(); c.rectangle(100, -30, 30, 60); S.stroke_fill(c, (0.75, 0.75, 0.78), 5)
    c.new_path(); c.arc(130, 0, 26, -1.6, 1.6); c.set_source_rgb(1.0, 0.97, 0.75); c.fill()
    c.restore()


def rifle(c, x, y, t):
    c.set_source_rgb(*INK); c.set_line_width(22); c.move_to(x - 120, y + 60); c.line_to(x + 230, y - 60); c.stroke()
    c.set_source_rgb(0.45, 0.28, 0.12); c.set_line_width(12); c.move_to(x - 120, y + 60); c.line_to(x + 20, y + 12); c.stroke()
    c.set_source_rgb(0.25, 0.25, 0.28); c.move_to(x + 20, y + 12); c.line_to(x + 230, y - 60); c.stroke()


def scissors(c, x, y, t):
    o = 0.3 + 0.25 * abs(math.sin(t * 14))
    for s in (-1, 1):
        c.set_source_rgb(*INK); c.set_line_width(10); c.move_to(x, y); c.line_to(x + 110 * math.cos(-1.2 + s * o), y + 110 * math.sin(-1.2 + s * o)); c.stroke()
        c.new_path(); c.arc(x - 20 * math.cos(-1.2 + s * o), y - 20 * math.sin(-1.2 + s * o), 14, 0, 6.3); c.set_line_width(6); c.stroke()


def hairbag(c, x, y, t):
    c.new_path(); c.move_to(x - 50, y); c.curve_to(x - 70, y + 120, x + 70, y + 120, x + 50, y); c.close_path(); S.stroke_fill(c, (0.85, 0.8, 0.65), 5)
    c.set_source_rgb(0.35, 0.22, 0.1); c.set_line_width(4)
    for k in range(6): c.move_to(x - 30 + k * 12, y + 4); c.curve_to(x - 34 + k * 12, y - 30, x - 20 + k * 12, y - 40, x - 26 + k * 12, y - 60); c.stroke()


def paddle(c, x, y, t):
    c.set_source_rgb(*INK); c.set_line_width(18); c.move_to(x - 40, y - 160); c.line_to(x + 60, y + 200); c.stroke()
    c.set_source_rgb(0.65, 0.5, 0.3); c.set_line_width(9); c.move_to(x - 40, y - 160); c.line_to(x + 60, y + 200); c.stroke()
    c.new_path(); c.save(); c.translate(x + 70, y + 240); c.rotate(-0.28); c.rectangle(-40, -60, 80, 130); c.restore(); S.stroke_fill(c, (0.75, 0.6, 0.38), 6)


def soapblock(c, x, y, t):
    c.new_path(); c.rectangle(x - 45, y - 30, 90, 55); S.stroke_fill(c, (0.98, 0.95, 0.85), 5)


HAND_PROP.update(spoon=spoon, brush=brush, torch=torch, rifle=rifle, scissors=scissors, hairbag=hairbag, paddle=paddle, soap=soapblock)


def dust(c, P):
    t = P.get('_t', 0.0); rr = random.Random(int(t * 30))
    c.set_source_rgba(0.85, 0.82, 0.75, 0.85)
    for k in range(14):
        u = (t * 1.5 + k / 14.0) % 1.0; x = CX + 230 + rr.uniform(-40, 40) + 50 * u; y = 560 + 300 * u * u
        c.new_path(); c.arc(x, y, 7 - 4 * u, 0, 6.3); c.fill()


def wet_fx(c, hx, hy, r):
    c.set_source_rgba(0.6, 0.85, 1.0, 0.8)
    for k in range(4):
        x = hx + (k - 1.5) * r * 0.5; y = hy - r * 0.6 + k * 9
        c.new_path(); c.move_to(x, y - 9); c.curve_to(x + 7, y, x + 6, y + 8, x, y + 8); c.curve_to(x - 6, y + 8, x - 7, y, x, y - 9); c.fill()


def crouch(P, cx, depth=170):
    P['bob'] = depth; P['foot'] = {0: (cx - 110, 1000, 0.0), 1: (cx + 120, 1000, 0.0)}; P['knee'] = {0: 1, 1: -1}


def pose(who, f):
    t = (f - 1) / FPS; sh = shot_at(t)
    P = dict(cx=CX, expr='happy', look=(0, 0), hand={}, hshape={}, fx=[], back=[], pre=[], hprops={}, post=[])
    prop = {}; cx = CX; P['_t'] = t
    if who in NUM: P['post'].append(number_fx(NUM[who]))
    hair = {'morris': (0.12, 0.08, 0.05), 'john': (0.62, 0.45, 0.25), 'clarence': (0.08, 0.06, 0.05)}
    if who in hair:
        P['fx'] += [slick(hair[who]), masc_face(0.3, hair[who])]
        if who == 'clarence': P['fx'].append(mustache(hair[who]))
    elif who in ('guard', 'tguard', 'gd1'): P['fx'] += [masc_face(0.2), cap_fx((0.25, 0.28, 0.36), (0.12, 0.12, 0.15), (0.95, 0.8, 0.3))]
    elif who in ('in1', 'in2', 'in3'): P['fx'] += [masc_face(0.35)]
    elif who == 'barber': P['fx'] += [masc_face(0.1), mustache((0.55, 0.55, 0.6), True)]
    # ---------------- crowds: inmates leaning on their bars, guards on the catwalks
    if who in ('in1', 'in2', 'in3'):
        if sh not in ('block',): return None, {}
        ph = (sum(map(ord, who)) % 7) * 0.5
        P.update(fam='skeptic' if who != 'in2' else 'bored', look=(math.sin(t + ph) * 0.6, 0.0))
        P['hand'] = {0: (cx - 150, 380), 1: (cx + 150, 380)}; P['hshape'] = {0: 'fist', 1: 'fist'}
        return P, prop
    if who == 'gd1':
        if sh not in ('block', 'island'): return None, {}
        P.update(fam='skeptic', look=(-0.6, 0.2)); P['hand'] = {0: (cx - 60, 620), 1: (cx + 60, 620)}
        return P, prop
    if sh not in STAGE.get(who, {}): return None, {}
    if who == 'morris':
        if sh == 'plan':
            P.update(fam='grin', look=(0.7, -0.1)); P['hand'] = {0: (cx - 150, 690), 1: (cx + 60, 560)}; P['hshape'] = {1: 'point'}
        elif sh == 'dig':
            crouch(P, cx); s_ = math.sin(t * 9)
            P.update(fam='tired' if t < 13.2 else 'grin', look=(0.9, 0.3)); P['lean'] = 0.35
            P['hand'] = {0: (cx + 150, 760), 1: (cx + 230 + 40 * s_, 700 + 30 * s_)}; P['hprops'][1] = 'spoon'; P['post'].append(dust)
        elif sh == 'heads':
            P['sit'] = 1; P.update(fam='grin', look=(0.9, 0.5)); dab = math.sin(t * 6)
            P['hand'] = {0: (cx + 110, 720), 1: (cx + 220 + 25 * dab, 680 + 20 * dab)}; P['hprops'][1] = 'brush'; P['hprops'][0] = 'soap'
        elif sh == 'vents':
            crouch(P, cx, 300); P['lean'] = 0.7; P.update(fam='worried', look=(0.9, 0.0))
            ph = t * 6; P['hand'] = {0: (cx + 200 + 40 * math.sin(ph), 880), 1: (cx + 260 + 40 * math.sin(ph + 3), 880)}
        elif sh == 'roof':
            feet, b, hdx, ln, a = R.walk_side(t, cx, 1, 2.6, 120); P.update(foot=feet, bob=b, hip_dx=hdx, lean=0.3, fam='worried', look=(0.9, 0.0))
            P['hand'] = {0: (cx - 160 + 60 * math.sin(t * 16), 600), 1: (cx + 160 - 60 * math.sin(t * 16), 600)}
        elif sh == 'slide':
            P.update(fam='shock', look=(0, 0.7)); P['hand'] = {0: (cx - 40, 220), 1: (cx + 40, 160)}; P['hshape'] = {0: 'fist', 1: 'fist'}
            P['foot'] = {0: (cx - 60, 990, 0.0), 1: (cx + 70, 960, 0.0)}
        else:
            P['sit'] = 1; st = math.sin(t * 2.4)
            P.update(fam='worried' if sh == 'raft' else 'grin', look=(0.8, -0.1)); P['hand'] = {0: (cx + 60 + 80 * st, 560), 1: (cx + 140 + 80 * st, 640)}; P['hprops'][1] = 'paddle'
            P['fx'].append(wet_fx)
    elif who in ('john', 'clarence'):
        if sh == 'plan':
            P.update(fam='grin' if who == 'john' else 'skeptic', look=(-0.6 if who == 'clarence' else 0.0, -0.1))
            P['hand'] = {0: (cx - 60, 620), 1: (cx + 60, 620)}
            if who == 'john': P['hand'] = {0: (cx - 150, 690), 1: (cx + 150, 690)}
        elif sh == 'barber':
            if who == 'clarence':
                P['sit'] = 1; P.update(fam='skeptic', look=(0.6, -0.2)); P['hand'] = {0: (cx - 90, 680), 1: (cx + 90, 680)}
            else:
                crouch(P, cx, 120); P.update(fam='grin', look=(-0.7, 0.4)); P['hand'] = {0: (cx - 170, 760), 1: (cx + 120, 700)}; P['hprops'][1] = 'hairbag'
        elif sh == 'roof':
            feet, b, hdx, ln, a = R.walk_side(t + (0.3 if who == 'john' else 0.6), cx, 1, 2.6, 120); P.update(foot=feet, bob=b, hip_dx=hdx, lean=0.3, fam='worried', look=(0.9, 0.0))
            P['hand'] = {0: (cx - 160 + 60 * math.sin(t * 16 + 1), 600), 1: (cx + 160 - 60 * math.sin(t * 16 + 1), 600)}
        else:
            P['sit'] = 1; st = math.sin(t * 2.4 + (1.0 if who == 'john' else 2.0))
            P.update(fam='worried', look=(0.8, 0.0)); P['hand'] = {0: (cx + 60 + 80 * st, 560), 1: (cx + 140 + 80 * st, 640)}; P['hprops'][1] = 'paddle'
            P['fx'].append(wet_fx)
    elif who == 'guard':
        if sh == 'block':
            P.update(fam='skeptic', look=(-0.8, -0.3)); P['hand'] = {0: (cx - 60, 620), 1: (cx + 60, 620)}
        elif sh == 'guard':
            walking = t < T['guard'][0] + 1.6
            if walking: feet, b, hdx, ln, a = R.walk_side(t, cx, -1, 1.3, 70); P.update(foot=feet, bob=b, hip_dx=hdx)
            P.update(fam='skeptic', look=(0.7, 0.3)); P['hand'] = {0: (cx - 160, 690), 1: (cx + 190, 520)}; P['hprops'][1] = 'torch'
        elif sh == 'baby':
            P.update(fam='skeptic', look=(0, 0)); P['hand'] = {0: (cx - 160, 690), 1: (cx + 170, 560)}; P['hprops'][1] = 'torch'
        else:
            P.update(fam='shock', look=(0, 0)); P['hand'] = {0: (cx - 120, 560), 1: (cx + 120, 560)}; P['hshape'] = {0: 'open', 1: 'open'}
            if t > CUE['make'] + 0.1: P['fam'] = 'confused'
    elif who == 'tguard':
        P.update(fam='skeptic', look=(-0.9, 0.3)); P['hand'] = {0: (cx - 40, 560), 1: (cx + 120, 520)}; P['hprops'][1] = 'rifle'
    elif who == 'barber':
        P.update(fam='happy', look=(0.7, 0.3)); P['hand'] = {0: (cx + 120, 420), 1: (cx + 230, 380)}; P['hprops'][1] = 'scissors'
    return P, prop


main(ALL, [('morris', F(10.4)), ('john', F(10.4)), ('clarence', F(10.4)), ('morris', F(13.0)), ('morris', F(16.0)), ('guard', F(20.0)),
           ('guard', F(22.0)), ('guard', F(32.8)), ('tguard', F(8.7)), ('barber', F(18.0)), ('john', F(18.0)), ('clarence', F(18.0)),
           ('morris', F(23.5)), ('morris', F(24.6)), ('morris', F(26.0)), ('john', F(28.0)), ('in1', F(6.0)), ('gd1', F(6.0))])
