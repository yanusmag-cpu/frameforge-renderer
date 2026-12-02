"""Chicago 1861 cast: the tea lady (ringlets, earrings, hoop dress), the guy at the window (mustache, sideburns, waistcoat),
the waiter, a bearded diner, the man sunk in the mud, the carriage driver, the coughing man, the mayor with his gavel,
the foreman with his whistle, the jack crew, street onlookers, council men and diners."""
import sys, os
FILMDIR = os.path.dirname(os.path.abspath(__file__)); COMMON = os.path.join(FILMDIR, '..', 'common')
sys.path[:0] = [FILMDIR, COMMON, os.path.join(COMMON, 'lib')]
exec(open(os.path.join(FILMDIR, 'story.py')).read())
exec(open(os.path.join(COMMON, 'core_cast.py')).read())

WK = ['wk1', 'wk2', 'wk3', 'wk4']; ST = ['st1', 'st2', 'st3', 'st4']; CM = ['cm1', 'cm2']; DN = ['dn1', 'dn2', 'dn3']
ALL = ['lady', 'guy', 'waiter', 'diner2', 'mudman', 'driver', 'sickman', 'mayor', 'foreman', 'w1'] + WK + ST + CM + DN
BROWN, BLACK, BLOND, AUB = (0.38, 0.22, 0.1), (0.1, 0.07, 0.05), (0.92, 0.76, 0.38), (0.6, 0.25, 0.1)
OUTFIT = {
    'lady':    dict(body=(0.25, 0.45, 0.72), details=['robe', 'buttons'], robe_col=(0.2, 0.38, 0.66), trim=(0.98, 0.95, 0.9), button=(0.98, 0.85, 0.4), hat=None),
    'guy':     dict(body=(0.32, 0.22, 0.14), details=['suit', 'buttons'], button=(0.95, 0.82, 0.35), hat='hair', hair_col=BROWN),
    'waiter':  dict(body=(0.97, 0.96, 0.92), details=['suit', 'buttons'], button=(0.1, 0.1, 0.1), hat='hair', hair_col=BLACK),
    'diner2':  dict(body=(0.18, 0.2, 0.3), details=['suit', 'buttons'], button=(0.9, 0.8, 0.4), hat='hair', hair_col=(0.55, 0.55, 0.6)),
    'mudman':  dict(body=(0.55, 0.42, 0.25), details=['belt'], hat='hair', hair_col=AUB),
    'driver':  dict(body=(0.2, 0.3, 0.2), details=['suit'], hat='hair', hair_col=BLACK),
    'sickman': dict(body=(0.6, 0.6, 0.5), details=['belt'], hat='hair', hair_col=BROWN),
    'mayor':   dict(body=(0.12, 0.12, 0.16), details=['suit', 'buttons'], button=(0.95, 0.82, 0.35), hat='hair', hair_col=(0.5, 0.5, 0.55)),
    'foreman': dict(body=(0.45, 0.3, 0.18), details=['suit', 'belt'], hat='hair', hair_col=BROWN),
    'w1':      dict(body=(0.25, 0.4, 0.62), details=['belt'], hat='hair', hair_col=BLACK),
    'wk1': dict(body=(0.62, 0.3, 0.2), details=['belt'], hat='hair', hair_col=BROWN), 'wk2': dict(body=(0.3, 0.45, 0.3), details=['belt'], hat='hair', hair_col=BLOND),
    'wk3': dict(body=(0.5, 0.48, 0.4), details=['belt'], hat='hair', hair_col=BLACK), 'wk4': dict(body=(0.2, 0.3, 0.55), details=['belt'], hat='hair', hair_col=AUB),
    'st1': dict(body=(0.85, 0.4, 0.5), details=['robe'], robe_col=(0.8, 0.32, 0.45), trim=(1, 1, 1), hat=None),
    'st2': dict(body=(0.15, 0.15, 0.2), details=['suit', 'buttons'], button=(0.9, 0.8, 0.4), hat='hair', hair_col=BROWN),
    'st3': dict(body=(0.95, 0.8, 0.45), details=['robe'], robe_col=(0.9, 0.7, 0.3), trim=(0.6, 0.3, 0.2), hat=None),
    'st4': dict(body=(0.45, 0.3, 0.2), details=['suit'], hat='hair', hair_col=BLACK),
    'cm1': dict(body=(0.15, 0.13, 0.12), details=['suit', 'buttons'], button=(0.9, 0.8, 0.4), hat='hair', hair_col=(0.6, 0.6, 0.62)),
    'cm2': dict(body=(0.3, 0.2, 0.15), details=['suit'], hat='hair', hair_col=BROWN),
    'dn1': dict(body=(0.6, 0.15, 0.3), details=['robe', 'buttons'], robe_col=(0.52, 0.12, 0.26), trim=(1, 0.95, 0.85), button=(1, 0.85, 0.4), hat=None),
    'dn2': dict(body=(0.12, 0.12, 0.15), details=['suit', 'buttons'], button=(0.9, 0.8, 0.4), hat='hair', hair_col=AUB),
    'dn3': dict(body=(0.4, 0.62, 0.45), details=['robe'], robe_col=(0.35, 0.55, 0.4), trim=(1, 1, 1), hat=None),
}
FEMALE = {'lady': AUB, 'st1': BROWN, 'st3': BLOND, 'dn1': BLACK, 'dn3': BLOND}


def ringlets(col):
    def fx(c, hx, hy, r):
        for s in (-1, 1):
            for k in range(3):
                c.new_path(); c.arc(hx + s * r * 1.02, hy + r * (0.05 + 0.32 * k), r * 0.16, 0, 6.3); S.stroke_fill(c, col, 5)
    return fx


def lady_head(P, who):
    col = FEMALE[who]; P['pre'] += [bun_hair(col)]; P['fx'] += [fringe(col), ringlets(col), fem_face()]


def whistle_fx(c, hx, hy, r):
    c.new_path(); c.rectangle(hx - r * 0.1, hy + r * 0.55, r * 0.55, r * 0.2); S.stroke_fill(c, (0.85, 0.8, 0.3), 5)
    c.set_source_rgba(*INK, 0.6); c.set_line_width(4)
    for k in range(3): c.move_to(hx + r * (0.6 + 0.2 * k), hy + r * (0.5 - 0.15 * k)); c.line_to(hx + r * (0.75 + 0.25 * k), hy + r * (0.42 - 0.2 * k)); c.stroke()


def green_fx(c, hx, hy, r):
    g = cairo.RadialGradient(hx, hy + 0.3 * r, 0, hx, hy + 0.3 * r, r)
    g.add_color_stop_rgba(0, 0.45, 0.75, 0.3, 0.45); g.add_color_stop_rgba(1, 0.45, 0.75, 0.3, 0.0)
    c.set_source(g); c.arc(hx, hy, r * 0.95, 0, 6.3); c.fill()


def mud_fx(c, P):
    c.set_source_rgba(0.4, 0.27, 0.14, 0.9)
    for x, y, rr in ((CX - 120, 900, 40), (CX + 90, 860, 30), (CX - 40, 700, 22), (CX + 150, 640, 18)):
        c.new_path(); c.arc(x, y, rr, 0, 6.3); c.fill()


def teacup(c, x, y, t):
    c.new_path(); c.move_to(x - 50, y - 40); c.curve_to(x - 46, y + 10, x + 46, y + 10, x + 50, y - 40); c.close_path(); S.stroke_fill(c, (0.98, 0.97, 0.95), 5)
    c.new_path(); c.save(); c.translate(x, y - 40); c.scale(50, 10); c.arc(0, 0, 1, 0, 6.3); c.restore(); S.stroke_fill(c, (0.55, 0.32, 0.12), 4)
    c.new_path(); c.arc(x + 58, y - 22, 14, -1.6, 1.6); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.new_path(); c.save(); c.translate(x, y + 8); c.scale(70, 12); c.arc(0, 0, 1, 0, 6.3); c.restore(); S.stroke_fill(c, (0.98, 0.97, 0.95), 5)
    c.set_source_rgb(0.3, 0.45, 0.8); c.set_line_width(4); c.move_to(x - 40, y - 20); c.line_to(x + 40, y - 20); c.stroke()


def tray(c, x, y, t):
    c.new_path(); c.save(); c.translate(x, y - 10); c.scale(120, 18); c.arc(0, 0, 1, 0, 6.3); c.restore(); S.stroke_fill(c, (0.85, 0.85, 0.88), 5)
    c.new_path(); c.move_to(x - 40, y - 20); c.curve_to(x - 50, y - 120, x + 50, y - 120, x + 40, y - 20); c.close_path(); S.stroke_fill(c, (0.95, 0.95, 0.98), 5)
    c.new_path(); c.move_to(x + 40, y - 70); c.line_to(x + 90, y - 100); c.set_line_width(12); c.set_source_rgb(*INK); c.stroke()


def fork(c, x, y, t):
    c.set_source_rgb(0.8, 0.8, 0.85); c.set_line_width(8); c.move_to(x, y + 20); c.line_to(x + 10, y - 80); c.stroke()
    c.new_path(); c.arc(x + 12, y - 92, 16, 0, 6.3); S.stroke_fill(c, (0.75, 0.45, 0.2), 4)


def gavel(c, x, y, t):
    c.set_source_rgb(*INK); c.set_line_width(14); c.move_to(x, y + 30); c.line_to(x, y - 100); c.stroke()
    c.set_source_rgb(0.5, 0.3, 0.12); c.set_line_width(8); c.move_to(x, y + 30); c.line_to(x, y - 100); c.stroke()
    c.new_path(); c.rectangle(x - 55, y - 140, 110, 50); S.stroke_fill(c, (0.5, 0.3, 0.12), 6)


def lever(c, x, y, t):                      # the jack bar the crew heaves on (runs off toward the jack beside them)
    c.set_source_rgb(*INK); c.set_line_width(26); c.move_to(x - 30, y); c.line_to(x + 330, y + 40); c.stroke()
    c.set_source_rgb(0.42, 0.42, 0.46); c.set_line_width(14); c.move_to(x - 30, y); c.line_to(x + 330, y + 40); c.stroke()


def suitcase(c, x, y, t):
    c.new_path(); c.rectangle(x - 70, y + 10, 140, 100); S.stroke_fill(c, (0.55, 0.3, 0.15), 6)
    c.new_path(); c.arc(x, y + 10, 22, math.pi, 2 * math.pi); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()


def hanky(c, x, y, t):
    c.new_path(); c.move_to(x - 40, y - 50); c.line_to(x + 40, y - 60); c.line_to(x + 30, y + 30); c.line_to(x - 35, y + 25); c.close_path(); S.stroke_fill(c, (0.98, 0.98, 0.95), 4)


def whip(c, x, y, t):
    c.set_source_rgb(*INK); c.set_line_width(6); c.move_to(x, y); c.curve_to(x + 60, y - 200, x + 160, y - 240 + 30 * math.sin(t * 8), x + 230, y - 160); c.stroke()


HAND_PROP.update(teacup=teacup, tray=tray, fork=fork, gavel=gavel, lever=lever, suitcase=suitcase, hanky=hanky, whip=whip)


def crouch(P, cx, depth=170):
    P['bob'] = depth; P['foot'] = {0: (cx - 110, 1000, 0.0), 1: (cx + 120, 1000, 0.0)}; P['knee'] = {0: 1, 1: -1}


def pose(who, f):
    t = (f - 1) / FPS; sh = shot_at(t)
    P = dict(cx=CX, expr='happy', look=(0, 0), hand={}, hshape={}, fx=[], back=[], pre=[], hprops={}, post=[])
    prop = {}; cx = CX
    if who in FEMALE: lady_head(P, who)
    elif who not in ('mudman',): P['fx'].append(masc_face(0.3 if who not in ('waiter', 'guy') else 0.15))
    # ---------------- crowds
    if who in WK:
        if sh not in ('workers', 'turn', 'whistle'): return None, {}
        ph = (sum(map(ord, who)) % 7) * 0.4; crouch(P, cx)
        push = 0.0
        if sh == 'turn' or (sh == 'whistle' and t > CUE['whistle']): push = 0.5 + 0.5 * math.sin((t - CUE['turn']) * 5.0)
        elif sh == 'workers': push = 0.5 + 0.5 * math.sin(t * 1.5 + ph)
        P.update(fam='worried' if sh != 'workers' else 'tired', look=(0.6, 0.1)); P['lean'] = 0.25 + 0.12 * push
        P['hand'] = {0: (cx + 40 + 50 * push, 520), 1: (cx + 120 + 50 * push, 540)}; P['hprops'][1] = 'lever'; prop['hard'] = 1
        P['fx'].append(flatcap([(0.3, 0.28, 0.25), (0.45, 0.35, 0.2), (0.2, 0.22, 0.3), (0.35, 0.2, 0.15)][WK.index(who)]))
        if who in ('wk1', 'wk3'): P['fx'].append(mustache((0.25, 0.15, 0.07)))
        return P, prop
    if who in ST:
        if sh not in ('up',): return None, {}
        ph = (sum(map(ord, who)) % 17) / 3.0; j = abs(math.sin(t * 6 + ph))
        P.update(fam='shock' if t < CUE['up'] else 'happy', look=(0.4, -0.7))
        P['hand'] = {0: (cx - 120, 470), 1: (cx + 230, 260)}; P['hshape'] = {0: 'open', 1: 'point'}
        if t > CUE['up']: P['bob'] = -40 * j; P['hand'] = {0: (cx - 220, 280), 1: (cx + 220, 280)}; P['hshape'] = {0: 'open', 1: 'open'}
        if who == 'st1': P['fx'].append(bonnet((0.98, 0.9, 0.95), (0.95, 0.45, 0.6)))
        if who == 'st3': P['fx'].append(bonnet((0.95, 0.92, 0.7), (0.3, 0.5, 0.9)))
        if who == 'st2': P['fx'].append(tophat((0.12, 0.12, 0.15), (0.5, 0.1, 0.1))); P['fx'].append(mustache((0.25, 0.15, 0.07), True))
        if who == 'st4': P['fx'].append(bowler_fx((0.25, 0.18, 0.1))); P['fx'].append(beard((0.12, 0.08, 0.05)))
        return P, prop
    if who in CM:
        if sh != 'decision': return None, {}
        P['sit'] = 1; P.update(fam='shock' if t > CUE['raise_'] else 'skeptic', look=(0.7 if who == 'cm1' else -0.7, -0.2))
        P['hand'] = {0: (cx - 90, 700), 1: (cx + 90, 700)}
        if t > CUE['raise_']: P['hand'] = {0: (cx - 80, 440), 1: (cx + 80, 440)}; P['hshape'] = {0: 'open', 1: 'open'}
        P['fx'].append(beard((0.6, 0.6, 0.62)) if who == 'cm1' else mustache((0.35, 0.2, 0.1), True))
        return P, prop
    if who in DN:
        if sh not in ('dinner', 'hookin', 'end', 'window'): return None, {}
        P['sit'] = 1; ph = (sum(map(ord, who)) % 11) / 2.0; ch = math.sin(t * 4 + ph)
        P.update(fam='happy', look=(0.6 * math.sin(t * 0.5 + ph), 0.3))
        P['hand'] = {0: (cx - 120, 650), 1: (cx + 70 + 20 * ch, 610 + 30 * ch)}; P['hprops'][1] = 'fork' if who != 'dn3' else 'teacup'
        if who == 'dn2': P['fx'].append(mustache((0.6, 0.25, 0.1), True))
        return P, prop
    if sh not in STAGE.get(who, {}): return None, {}
    # ---------------- leads
    if who == 'lady':
        P['sit'] = 1; P['look'] = (0.5, 0.2)
        if sh in ('hookin', 'dinner'):
            sip = sm(CUE['tea'] - 0.8, CUE['tea'] - 0.3, t) * (1 - sm(CUE['tea'] + 0.2, CUE['tea'] + 0.6, t))
            P.update(fam='happy'); P['hand'] = {0: (cx - 120, 650), 1: (cx + 40, 600 - 230 * sip)}; P['hprops'][1] = 'teacup'
            if sh == 'hookin': P['look'] = (0.9, -0.2)
        else:
            P.update(fam='skeptic', look=(0, 0)); P['hand'] = {0: (cx - 120, 650), 1: (cx + 60, 560)}; P['hprops'][1] = 'teacup'
            if t > CUE['inside']: P['fam'] = 'grin'
    elif who == 'guy':
        P['fx'] += [mustache(BROWN, True), masc_face(0.15, BROWN)]
        if sh == 'hookin':
            P['sit'] = 1; P.update(fam='happy', look=(-0.6, 0.3)); P['hand'] = {0: (cx - 100, 640), 1: (cx + 90, 620)}; P['hprops'][1] = 'fork'
        elif sh == 'window':
            turn = sm(CUE['bro'] - 0.35, CUE['bro'], t)
            P.update(fam='confused', look=(0.2, 0.6) if turn < 0.5 else (0, 0)); P['talk_expr'] = 'talk_deadpan'
            P['hand'] = {0: (cx - 230, 380), 1: (cx + 140, 640)}; P['hshape'] = {0: 'open'}
            if turn > 0.5: P['hand'] = {0: (cx - 200, 690), 1: (cx + 220, 420)}; P['hshape'] = {1: 'point'}
        elif sh == 'joke':
            look_down = t > T['joke'][0] + 1.0
            P.update(fam='shock' if look_down else 'happy', look=(0, 0.9) if look_down else (-0.2, 0))
            if not look_down:
                feet, b, hdx, ln, a = R.walk_side(t, cx, -1, 1.6, 70); P.update(foot=feet, bob=b, hip_dx=hdx)
            P['hand'] = {0: (cx - 160, 700), 1: (cx + 160, 690)}; P['hprops'][1] = 'suitcase'
            if look_down: P['hand'][0] = (cx - 230, 320); P['hshape'] = {0: 'open'}
    elif who == 'waiter':
        P['fx'] += [mustache(BLACK)]; P.update(fam='happy', look=(-0.7, 0.0))
        P['hand'] = {0: (cx - 160, 700), 1: (cx + 170, 470)}; P['hprops'][1] = 'tray'
    elif who == 'diner2':
        P['sit'] = 1; P['fx'].append(beard((0.6, 0.6, 0.65))); ch = math.sin(t * 5)
        P.update(fam='happy', look=(-0.6, 0.2)); P['hand'] = {0: (cx - 120, 650), 1: (cx + 60, 610 + 40 * ch)}; P['hprops'][1] = 'fork'
    elif who == 'mudman':
        P['fx'] += [masc_face(0.45, AUB), mustache(AUB)]
        fl = t * 7; P['bob'] = 30 * math.sin(t * 3); P['post'].append(mud_fx)
        P.update(fam='shock', look=(0.5, -0.3))
        P['hand'] = {0: (cx - 230 + 30 * math.sin(fl), 300 + 60 * math.cos(fl)), 1: (cx + 230 + 30 * math.sin(fl + 2), 280 + 60 * math.cos(fl * 1.1))}; P['hshape'] = {0: 'open', 1: 'open'}
        P['fx'].append(flatcap((0.4, 0.3, 0.2)))
    elif who == 'driver':
        P['sit'] = 1; P['fx'] += [tophat((0.15, 0.12, 0.1), (0.4, 0.1, 0.1), 0.7), mustache(BLACK, True)]
        P.update(fam='worried', look=(0.7, 0.3)); P['hand'] = {0: (cx + 60, 600), 1: (cx + 150, 480)}; P['hprops'][1] = 'whip'
    elif who == 'sickman':
        P['fx'] += [green_fx, masc_face(0.5, BROWN), flatcap((0.3, 0.3, 0.32))]
        cough = abs(math.sin((t - CUE['sick']) * 9)) if t > CUE['sick'] - 0.4 else 0.0
        P.update(fam='sad', look=(0.3, 0.4)); P['lean'] = 0.2 * cough; P['bob'] = 30 * cough
        P['hand'] = {0: (cx - 60, 470 + 30 * cough), 1: (cx + 120, 700)}; P['hprops'][0] = 'hanky'
    elif who == 'mayor':
        P['fx'] += [beard((0.55, 0.55, 0.6)), masc_face(0.0, (0.55, 0.55, 0.6))]
        slam = t > CUE['raise_'] - 0.15
        P.update(fam='grin' if slam else 'proud', look=(0, 0) if slam else (0.5, 0.0))
        up = sm(CUE['raise_'] - 0.6, CUE['raise_'] - 0.2, t) * (1 - sm(CUE['raise_'] - 0.15, CUE['raise_'], t))
        P['hand'] = {0: (cx - 160, 700), 1: (cx + 150, 560 - 330 * up + (60 if slam and t < CUE['raise_'] + 0.3 else 0))}; P['hprops'][1] = 'gavel'
        if t > CUE['raise_'] + 0.5: P['hand'][0] = (cx - 260, 300); P['hshape'] = {0: 'point'}
    elif who == 'foreman':
        P['fx'] += [mustache(BROWN, True), bowler_fx((0.22, 0.16, 0.1))]
        if sh == 'whistle':
            P.update(fam='grin', look=(0, 0)); P['hand'] = {0: (cx - 40, 470), 1: (cx + 170, 700)}
            if t > CUE['whistle'] - 0.1: P['fx'].append(whistle_fx); P['fam'] = 'shock'
        elif sh == 'workers':
            P.update(fam='proud', look=(-0.8, 0.0)); P['hand'] = {0: (cx - 260, 360), 1: (cx + 140, 690)}; P['hshape'] = {0: 'point'}
        else:
            P.update(fam='proud', look=(0.4, -0.6)); P['hand'] = {0: (cx - 70, 600), 1: (cx + 70, 600)}
    elif who == 'w1':
        P['fx'] += [flatcap((0.25, 0.25, 0.3)), beard((0.1, 0.07, 0.05), False)]
        crouch(P, cx); push = 0.5 + 0.5 * math.sin((t - CUE['turn']) * 5.0) if sh == 'turn' else 0.5 + 0.5 * math.sin(t * 1.7)
        if sh == 'whistle': push = 0.0; P.update(fam='skeptic', look=(-0.6, -0.3))
        else: P.update(fam='worried', look=(0.6, 0.1))
        P['lean'] = 0.25 + 0.12 * push; P['hand'] = {0: (cx + 40 + 50 * push, 520), 1: (cx + 120 + 50 * push, 540)}; P['hprops'][1] = 'lever'; prop['hard'] = 1
    return P, prop


main(ALL, [('lady', F(24.8)), ('lady', F(33.3)), ('guy', F(28.0)), ('guy', F(31.6)), ('waiter', F(24.0)), ('diner2', F(24.0)),
           ('mudman', F(7.0)), ('driver', F(7.0)), ('sickman', F(9.8)), ('mayor', F(12.2)), ('foreman', F(18.2)), ('w1', F(20.0)),
           ('wk2', F(20.0)), ('st1', F(22.0)), ('st2', F(23.2)), ('cm1', F(12.5)), ('dn1', F(24.0)), ('dn3', F(24.0))])
