"""Rick's-Clips-style 2D character rig (cairo). A real skeleton, not a picture:
pelvis -> bendable spine -> neck -> head; each arm shoulder->elbow->hand and each leg hip->knee->foot is its own
2-bone chain solved by IK, so every limb moves independently. Body is a capsule drawn along the bent spine with
cylinder shading. Faces/hats reuse stickman.py (expressions, lip-sync visemes).
Pose units: canvas px (768x1024, ground y=1000)."""
import math, cairo
import stickman as S

INK = (0.05, 0.04, 0.05)
ARM_W, LEG_W = 12.0, 13.0
R_HEAD = 142.0
BODY_H, BODY_W = 245.0, 122.0
UPPER, FORE = 122.0, 118.0
THIGH, SHIN = 140.0, 138.0
GROUND = 1000.0


def lerp(a, b, u): return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)


def ik2(root, target, l1, l2, bend_sign):
    """2-bone IK: returns (joint, end). bend_sign +1/-1 picks which side the elbow/knee goes."""
    dx, dy = target[0] - root[0], target[1] - root[1]
    d = max(1e-3, min(l1 + l2 - 0.01, math.hypot(dx, dy)))
    a = math.atan2(dy, dx)
    cos_ = max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))
    b = math.acos(cos_) * bend_sign
    j = (root[0] + l1 * math.cos(a + b), root[1] + l1 * math.sin(a + b))
    k = (target[0] - j[0], target[1] - j[1]); n = math.hypot(*k) or 1
    end = (j[0] + k[0] / n * l2, j[1] + k[1] / n * l2)
    return j, end


def limb(c, a, j, e, w):
    """smooth limb through the joint (no hard kink, like the reference's rubbery-but-jointed arms)."""
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c1 = lerp(a, j, 0.78); c2 = lerp(e, j, 0.78)
    c.move_to(*a); c.line_to(*c1); c.curve_to(j[0], j[1], j[0], j[1], *c2); c.line_to(*e)
    c.set_source_rgb(*INK); c.set_line_width(w); c.stroke()


def hand(c, p, d, shape='fist'):
    """d = direction of the forearm (unit). fist = round nub; open = mitten palm with thumb; point = finger."""
    x, y = p; ang = math.atan2(d[1], d[0])
    c.save(); c.translate(x, y); c.rotate(ang)
    c.set_source_rgb(*INK)
    if shape == 'open':
        c.save(); c.translate(9, 0); c.scale(15, 11); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.save(); c.translate(4, -11); c.rotate(-0.7); c.scale(8, 4.5); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    elif shape == 'point':
        c.arc(4, 0, 10, 0, 2 * math.pi); c.fill()
        c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(8, -3); c.line_to(26, -3); c.stroke()
    else:
        c.arc(5, 0, 11, 0, 2 * math.pi); c.fill()
    c.restore()


def foot(c, p, facing, lift=0.0):
    """small black shoe; facing -1 left, +1 right, 0 toward camera (splayed)."""
    x, y = p
    c.save(); c.translate(x, y)
    c.set_source_rgb(*INK)
    if facing == 0:
        c.save(); c.scale(17, 9 * (1 - 0.4 * lift)); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    else:
        c.save(); c.translate(facing * 12, 0); c.scale(24, 10); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.restore()


def spine_pts(pelvis, lean, bend, n=14):
    """points from pelvis up to the shoulders; lean rotates the whole torso, bend curves it (px of sag)."""
    top = (pelvis[0] + math.sin(lean) * BODY_H, pelvis[1] - math.cos(lean) * BODY_H)
    mid = lerp(pelvis, top, 0.5)
    nx, ny = math.cos(lean), math.sin(lean)
    ctrl = (mid[0] + nx * bend, mid[1] + ny * bend)
    pts = []
    for i in range(n + 1):
        u = i / n
        pts.append(((1 - u) ** 2 * pelvis[0] + 2 * (1 - u) * u * ctrl[0] + u * u * top[0],
                    (1 - u) ** 2 * pelvis[1] + 2 * (1 - u) * u * ctrl[1] + u * u * top[1]))
    return pts


def body_outline(pts, width, breath=0.0):
    left, right = [], []
    n = len(pts) - 1
    for i, p in enumerate(pts):
        a = pts[max(0, i - 1)]; b = pts[min(n, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]; L = math.hypot(tx, ty) or 1
        nx, ny = -ty / L, tx / L
        u = i / n
        w = width * (0.5 + 0.1 * math.sin(math.pi * u * 0.9)) * (1 + breath) * (0.9 if u > 0.85 else 1.0)
        left.append((p[0] + nx * w, p[1] + ny * w)); right.append((p[0] - nx * w, p[1] - ny * w))
    return left, right


def draw(c, P):
    """P: cx, bob, lean, bend, yaw(-1..1), head_tilt, breath, outfit, expr, look, blink, legs/arms targets...
       P['hand'] = {0:(x,y),1:(x,y)}   hand targets (px)      P['hshape'] = {0:'open',...}
       P['foot'] = {0:(x,y,lift),1:..} foot targets            P['elbow'] = {0:+1,1:-1} bend sides"""
    cx = P.get('cx', 384.0)
    yaw = P.get('yaw', 0.0)
    pelvis = (cx + P.get('hip_dx', 0.0), GROUND - (THIGH + SHIN) * 0.97 - 22 + P.get('bob', 0.0))
    if P.get('sit'):                                   # sitting on the street floor: knees up and splayed
        pelvis = (pelvis[0], GROUND - 48 + P.get('bob', 0.0) * 0.3)
        P.setdefault('foot', {0: (cx - 70, GROUND - 4, 0.0), 1: (cx + 70, GROUND - 4, 0.0)})
        P.setdefault('knee', {0: 1, 1: -1})
    pts = spine_pts(pelvis, P.get('lean', 0.0), P.get('bend', 0.0))
    top = pts[-1]
    tdir = (top[0] - pts[-3][0], top[1] - pts[-3][1]); tl = math.hypot(*tdir) or 1; tdir = (tdir[0] / tl, tdir[1] / tl)
    side = (-tdir[1], tdir[0])                          # points to character's left on screen? (screen right when upright)
    side = (math.cos(P.get('lean', 0.0)), math.sin(P.get('lean', 0.0)))
    sh_y = 0.86
    shp = pts[int(len(pts) * sh_y)]
    half = BODY_W * 0.38
    shoulders = {0: (shp[0] - side[0] * half * (1 - 0.25 * yaw), shp[1] - side[1] * half),
                 1: (shp[0] + side[0] * half * (1 + 0.25 * yaw), shp[1] + side[1] * half)}
    hips = {0: (pelvis[0] - BODY_W * 0.2, pelvis[1] + 10), 1: (pelvis[0] + BODY_W * 0.2, pelvis[1] + 10)}
    ft = P.get('foot', {})
    # ---- legs (always behind the body)
    for i in (0, 1):
        f = ft.get(i, (hips[i][0] + (-1 if i == 0 else 1) * 14, GROUND, 0.0))
        if P.get('sit'): f = (f[0], f[1], 0.0)
        knee_side = P.get('knee', {}).get(i, -1 if i == 1 else 1)
        j, e = ik2(hips[i], (f[0], f[1]), THIGH, SHIN, knee_side)
        limb(c, hips[i], j, e, LEG_W)
        foot(c, e, P.get('foot_facing', {}).get(i, (-1 if i == 0 else 1) * (1 if abs(yaw) < 0.5 else 0) if False else (0 if abs(yaw) < 0.5 else (1 if yaw > 0 else -1))), f[2] if len(f) > 2 else 0.0)
        if i in P.get('foot_fx', {}): P['foot_fx'][i](c, e)
        P.setdefault('_feet', {})[i] = e
    # ---- arms: the far arm (by yaw) goes behind the body
    hd = P.get('hand', {}); hs = P.get('hshape', {}); eb = P.get('elbow', {})
    def do_arm(i):
        out = -1 if i == 0 else 1
        tgt = hd.get(i)
        if tgt is None and i in P.get('arm_ang', {}):     # legacy (shoulder angle, elbow bend) in degrees, + = outward
            a, b = P['arm_ang'][i]; a, b = math.radians(a), math.radians(b)
            tgt = (shoulders[i][0] + out * (math.sin(a) * UPPER + math.sin(a + b) * FORE * 0.98),
                   shoulders[i][1] + math.cos(a) * UPPER + math.cos(a + b) * FORE * 0.98)
        if tgt is None: tgt = (shoulders[i][0] + out * 26, shoulders[i][1] + UPPER + FORE - 30)
        if i in eb: sg = eb[i]
        else:                                            # elbow goes outward/down, never folds back into the body
            best = None
            for sg_ in (1, -1):
                jj, _ = ik2(shoulders[i], tgt, UPPER, FORE, sg_)
                sc = (jj[0] - shoulders[i][0]) * out + 0.3 * (jj[1] - shoulders[i][1])
                if best is None or sc > best[0]: best = (sc, sg_)
            sg = best[1]
        j, e = ik2(shoulders[i], tgt, UPPER, FORE, sg)
        limb(c, shoulders[i], j, e, ARM_W)
        d = (e[0] - j[0], e[1] - j[1]); dl = math.hypot(*d) or 1
        hand(c, e, (d[0] / dl, d[1] / dl), hs.get(i, 'fist'))
        P.setdefault('_hands', {})[i] = e
        P.setdefault('_hdir', {})[i] = (d[0] / dl, d[1] / dl)
    raised = [i for i in (0, 1) if i in hd and hd[i][1] < shoulders[i][1] - 60 and abs(hd[i][0] - shoulders[i][0]) < 170]   # hand up by the head: arm goes behind the head, hand on top
    behind = [i for i in (0, 1) if (i == 0 and yaw > 0.35) or (i == 1 and yaw < -0.35) or P.get('arm_behind', {}).get(i)]
    for i in behind: do_arm(i)
    # ---- body capsule with cylinder shading
    left, right = body_outline(pts, BODY_W, P.get('breath', 0.0))
    def bpath():
        c.new_path(); c.move_to(*left[0])
        for p in left[1:]: c.line_to(*p)
        tp = top; r = math.hypot(left[-1][0] - right[-1][0], left[-1][1] - right[-1][1]) / 2
        c.curve_to(left[-1][0] + tdir[0] * r * 1.1, left[-1][1] + tdir[1] * r * 1.1, right[-1][0] + tdir[0] * r * 1.1, right[-1][1] + tdir[1] * r * 1.1, *right[-1])
        for p in reversed(right[:-1]): c.line_to(*p)
        r0 = math.hypot(left[0][0] - right[0][0], left[0][1] - right[0][1]) / 2
        c.curve_to(right[0][0] - tdir[0] * r0 * 0.9, right[0][1] - tdir[1] * r0 * 0.9, left[0][0] - tdir[0] * r0 * 0.9, left[0][1] - tdir[1] * r0 * 0.9, *left[0])
        c.close_path()
    o = P['outfit']
    if 'robe' in o.get('details', []):          # ankle-length robe skirt flaring from the hips (legs show below)
        sk = o.get('robe_col', o['body'])
        hw0, hw1, yb = BODY_W * 0.46, BODY_W * 0.78, GROUND - 46
        c.new_path(); c.move_to(pelvis[0] - hw0, pelvis[1] - 30)
        c.curve_to(pelvis[0] - hw0 - 10, pelvis[1] + 120, pelvis[0] - hw1, yb - 60, pelvis[0] - hw1 - 4, yb)
        c.curve_to(pelvis[0] - 30, yb + 14, pelvis[0] + 30, yb + 14, pelvis[0] + hw1 + 4, yb)
        c.curve_to(pelvis[0] + hw1, yb - 60, pelvis[0] + hw0 + 10, pelvis[1] + 120, pelvis[0] + hw0, pelvis[1] - 30)
        c.close_path(); S.stroke_fill(c, sk, 8)
        c.save(); c.new_path(); c.move_to(pelvis[0] - hw1 - 4, yb - 26); c.curve_to(pelvis[0] - 30, yb - 12, pelvis[0] + 30, yb - 12, pelvis[0] + hw1 + 4, yb - 26)
        c.set_source_rgb(*o.get('trim', (1.0, 0.78, 0.2))); c.set_line_width(14); c.stroke(); c.restore()
        c.set_source_rgba(0.1, 0.05, 0.2, 0.22); c.set_line_width(4)
        for k in (-0.45, 0.0, 0.45):
            c.move_to(pelvis[0] + k * hw0, pelvis[1] + 20); c.line_to(pelvis[0] + k * hw1 * 1.1, yb - 34); c.stroke()
    if 'mini' in o.get('details', []):          # short flared dress skirt, hem above the knee, with a print
        sk = o.get('robe_col', o['body'])
        hw0, hw1, yb = BODY_W * 0.46, BODY_W * 0.74 + P.get('flare', 0.0), pelvis[1] + 132 - P.get('lift_skirt', 0.0)
        def spath():
            c.new_path(); c.move_to(pelvis[0] - hw0, pelvis[1] - 34)
            c.curve_to(pelvis[0] - hw0 - 12, pelvis[1] + 50, pelvis[0] - hw1, yb - 40, pelvis[0] - hw1 - 6, yb)
            for k in range(6):                       # scalloped hem
                xa = pelvis[0] - hw1 - 6 + (2 * hw1 + 12) * (k + 0.5) / 6; xb = pelvis[0] - hw1 - 6 + (2 * hw1 + 12) * (k + 1) / 6
                c.curve_to(xa - 10, yb + 14, xa + 10, yb + 14, xb, yb)
            c.curve_to(pelvis[0] + hw1, yb - 40, pelvis[0] + hw0 + 12, pelvis[1] + 50, pelvis[0] + hw0, pelvis[1] - 34)
            c.close_path()
        spath(); S.set_src(c, sk); c.fill()
        c.save(); spath(); c.clip()
        pc = o.get('print_col', (1, 1, 1))
        rr_ = 0
        for yy in range(int(pelvis[1] - 30), int(yb + 20), 38):
            rr_ += 1
            for xx in range(int(pelvis[0] - hw1 - 30), int(pelvis[0] + hw1 + 30), 44):
                fx_, fy_ = xx + (22 if rr_ % 2 else 0), yy
                for a in range(5):
                    c.arc(fx_ + 7 * math.cos(a * 1.2566), fy_ + 7 * math.sin(a * 1.2566), 5, 0, 6.3); c.set_source_rgba(*pc, 0.9); c.fill()
                c.arc(fx_, fy_, 3.5, 0, 6.3); c.set_source_rgb(1.0, 0.8, 0.2); c.fill()
        g_ = cairo.LinearGradient(pelvis[0] - hw1, 0, pelvis[0] + hw1, 0)
        g_.add_color_stop_rgba(0, 1, 1, 1, 0.18); g_.add_color_stop_rgba(0.45, 1, 1, 1, 0.0); g_.add_color_stop_rgba(1, 0.1, 0.05, 0.25, 0.35)
        c.set_source(g_); c.paint()
        c.set_source_rgba(0.1, 0.05, 0.2, 0.25); c.set_line_width(4)
        for k in (-0.5, 0.0, 0.5):
            c.move_to(pelvis[0] + k * hw0, pelvis[1] + 10); c.line_to(pelvis[0] + k * hw1 * 1.15, yb - 6); c.stroke()
        c.restore(); spath(); c.set_source_rgb(*INK); c.set_line_width(8); c.stroke()
    bpath(); S.set_src(c, o['body']); c.fill()
    c.save(); bpath(); c.clip()
    det = o.get('details', [])
    mid = pts[len(pts) // 2]
    if 'toga' in det:                       # diagonal toga sash with border
        c.set_source_rgb(*o.get('trim', (0.6, 0.1, 0.5))); c.set_line_width(22)
        c.move_to(shoulders[0][0], shoulders[0][1] - 10); c.line_to(hips[1][0] + 30, hips[1][1] - 20); c.stroke()
        c.set_source_rgb(*o.get('toga_col', (1, 1, 1))); c.set_line_width(12)
        c.move_to(shoulders[0][0], shoulders[0][1] - 10); c.line_to(hips[1][0] + 30, hips[1][1] - 20); c.stroke()
        c.set_source_rgba(0.1, 0.05, 0.15, 0.25); c.set_line_width(4)
        for k in range(3):
            c.move_to(shoulders[0][0] + 20 + k * 22, shoulders[0][1] + 20); c.line_to(hips[1][0] + 10 + k * 18 - 40, hips[1][1]); c.stroke()
    if 'belt' in det:
        bp = pts[3]; c.set_source_rgb(0.12, 0.07, 0.04); c.set_line_width(20)
        c.move_to(bp[0] - 100, bp[1]); c.line_to(bp[0] + 100, bp[1]); c.stroke()
        c.rectangle(bp[0] - 13 + yaw * 30, bp[1] - 12, 26, 24); S.stroke_fill(c, (1.0, 0.78, 0.2), 4)
    if 'buttons' in det or 'belt' in det:
        for k in (6, 8, 10):
            p = pts[k]; c.arc(p[0] + yaw * 30, p[1], 6, 0, 2 * math.pi); S.stroke_fill(c, o.get('button', (1, 0.8, 0.3)), 3)
    if 'suit' in det:                       # double-breasted jacket: V lapels, collar, 2x3 buttons, rose
        sp = pts[int(len(pts) * 0.93)]; vp = pts[int(len(pts) * 0.55)]
        c.set_source_rgb(*INK); c.set_line_width(4)
        for sg in (-1, 1):
            c.move_to(sp[0] + sg * 18, sp[1] - 6); c.line_to(vp[0] + sg * 4, vp[1]); c.line_to(sp[0] + sg * 44, sp[1] + 10); c.stroke()
        c.move_to(sp[0] - 20, sp[1] - 8); c.line_to(sp[0], sp[1] + 18); c.line_to(sp[0] + 20, sp[1] - 8); c.stroke()
        for k in (0.42, 0.3, 0.18):
            p = pts[int(len(pts) * k)]
            for sg in (-1, 1):
                c.arc(p[0] + sg * 17 + yaw * 20, p[1], 6.5, 0, 2 * math.pi); c.set_source_rgb(*INK); c.fill()
        hp = pts[1]; c.set_source_rgb(*INK); c.set_line_width(4)
        c.move_to(vp[0], vp[1]); c.line_to(hp[0], hp[1] + 4); c.stroke()
        rp = (pts[int(len(pts) * 0.66)][0] + 34, pts[int(len(pts) * 0.66)][1])
        for a in (2.3, 3.6):
            c.save(); c.translate(rp[0] + 12 * math.cos(a), rp[1] - 12 * math.sin(a)); c.rotate(-a); c.scale(11, 5); c.arc(0, 0, 1, 0, 6.3); c.restore()
            S.stroke_fill(c, (0.2, 0.55, 0.2), 2.5)
        c.arc(rp[0], rp[1], 11, 0, 6.3); S.stroke_fill(c, (0.85, 0.08, 0.1), 3)
        c.set_source_rgb(0.5, 0.0, 0.05); c.set_line_width(2.5); c.arc(rp[0], rp[1], 5, 0.5, 5.0); c.stroke()
    if 'hem' in det:
        c.set_source_rgb(*o.get('trim', (0.6, 0.3, 0.1))); c.set_line_width(26)
        c.move_to(left[0][0] - 10, left[0][1] + 6); c.line_to(right[0][0] + 10, right[0][1] + 6); c.stroke()
    # cylinder shading across the body (light from upper-left) + rim on the right
    g = cairo.LinearGradient(mid[0] - BODY_W * 0.6, 0, mid[0] + BODY_W * 0.6, 0)
    g.add_color_stop_rgba(0.0, 1, 1, 1, 0.0); g.add_color_stop_rgba(0.25, 1, 1, 1, 0.22)
    g.add_color_stop_rgba(0.5, 1, 1, 1, 0.0); g.add_color_stop_rgba(0.78, 0.15, 0.1, 0.3, 0.28)
    g.add_color_stop_rgba(0.95, 0.1, 0.06, 0.25, 0.45); g.add_color_stop_rgba(1.0, 0.6, 0.6, 0.9, 0.35)
    c.set_source(g); c.paint()
    v = cairo.LinearGradient(0, top[1], 0, pelvis[1] + 30)
    v.add_color_stop_rgba(0, 0.1, 0.05, 0.2, 0.25); v.add_color_stop_rgba(0.25, 0, 0, 0, 0); v.add_color_stop_rgba(1, 0.1, 0.05, 0.2, 0.22)
    c.set_source(v); c.paint()
    c.restore()
    bpath(); c.set_source_rgb(*INK); c.set_line_width(9); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    for i in raised:
        if i not in behind: do_arm(i)
    # ---- head on a short neck, following the spine + tilt
    neck = 0.78 * R_HEAD
    hx, hy = top[0] + tdir[0] * neck, top[1] + tdir[1] * neck
    c.save(); c.translate(hx, hy); c.rotate(P.get('lean', 0.0) * 0.6 + P.get('head_tilt', 0.0)); c.translate(-hx, -hy)
    hat = o.get('hat')
    for fx in P.get('pre_head_fx', []): fx(c, hx, hy, R_HEAD)
    S.head(c, hx, hy, R_HEAD, 1.0, 'front', o.get('hair_col') if hat in ('hair', 'headband', 'laurel') else None)
    for fx in P.get('head_fx_back', []): fx(c, hx, hy, R_HEAD)
    if P.get('expr'):
        S.draw_face(c, hx, hy, R_HEAD, P['expr'], yaw * 0.45, P.get('blink', 0), P.get('look', (yaw, 0)), 1.0)
    if hat == 'hair': S.hair_cap(c, hx, hy, R_HEAD, 1.0, o.get('hair_col', (0.2, 0.12, 0.06)))
    elif hat == 'laurel':
        S.hair_cap(c, hx, hy, R_HEAD, 1.0, o.get('hair_col', (0.6, 0.6, 0.6)), bald=True)
        if not o.get('hat3d'): S.laurel(c, hx, hy, R_HEAD, 1.0)
    elif hat == 'headband' and o.get('hat3d'):
        S.hair_cap(c, hx, hy, R_HEAD, 1.0, o.get('hair_col', (0.2, 0.12, 0.06)))
    elif hat == 'headband':
        S.hair_cap(c, hx, hy, R_HEAD, 1.0, o.get('hair_col', (0.2, 0.12, 0.06)))
        c.save(); c.translate(hx, hy); c.new_path(); R = R_HEAD
        c.move_to(-R, -R * 0.42); c.curve_to(-R * 0.4, -R * 0.52, R * 0.4, -R * 0.52, R, -R * 0.42)
        c.line_to(R * 0.98, -R * 0.28); c.curve_to(R * 0.4, -R * 0.38, -R * 0.4, -R * 0.38, -R * 0.98, -R * 0.28); c.close_path()
        S.stroke_fill(c, o.get('band_col', (0.85, 0.2, 0.15)), 6); c.restore()
    for fx in P.get('head_fx', []): fx(c, hx, hy, R_HEAD)
    c.restore()
    P['_head'] = (hx, hy); P['_head_rot'] = P.get('lean', 0.0) * 0.6 + P.get('head_tilt', 0.0)
    P['_shoulders'] = shoulders
    for i in raised:
        if i not in behind: hand(c, P['_hands'][i], P['_hdir'][i], hs.get(i, 'fist'))
    # ---- near arms in front of the body
    for i in (0, 1):
        if i not in behind and i not in raised: do_arm(i)
    return P


# =============================================================== motion library
def sm(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)


def stand(cx=384.0, spread=36):
    return {0: (cx - spread, GROUND, 0.0), 1: (cx + spread, GROUND, 0.0)}


def walk_front(t, cx=384.0, rate=1.8):
    """walking toward camera: each foot plants (stays still on the ground) then lifts in its own swing arc;
    hips bob down at contact/up at passing, sway over the planted foot, torso counter-twists."""
    ph = (t * rate) % 1.0
    feet = {}
    for i in (0, 1):
        p = (ph + 0.5 * i) % 1.0
        x = cx + (-1 if i == 0 else 1) * 30
        if p < 0.6:                                   # stance: planted
            feet[i] = (x, GROUND, 0.0)
        else:                                         # swing: lift knee toward camera (foot rises, comes forward)
            s = (p - 0.6) / 0.4
            feet[i] = (x + (-1 if i == 0 else 1) * 6 * math.sin(math.pi * s), GROUND - 70 * math.sin(math.pi * s), math.sin(math.pi * s))
    a = 2 * math.pi * ph
    bob = -12 * abs(math.sin(a))
    hip_dx = 10 * math.cos(a)
    return feet, bob, hip_dx, 0.03 * math.cos(a), a


def walk_side(t, cx=384.0, dirx=1, rate=1.7, stride=95):
    """profile walk: legs scissor, planted foot slides back relative to the hip, swing foot arcs forward."""
    ph = (t * rate) % 1.0
    feet = {}
    for i in (0, 1):
        p = (ph + 0.5 * i) % 1.0
        if p < 0.55:
            u = p / 0.55; x = cx + dirx * stride * (0.5 - u); y = GROUND; lift = 0.0
        else:
            u = (p - 0.55) / 0.45; x = cx + dirx * stride * (-0.5 + sm(u)); y = GROUND - 55 * math.sin(math.pi * u); lift = math.sin(math.pi * u)
        feet[i] = (x, y, lift)
    a = 2 * math.pi * ph
    return feet, -10 * abs(math.cos(a)), 0.0, dirx * 0.06, a


def from_legacy(P):
    """map rome_cast's legacy pose dict onto the skeleton rig (feet, IK hands, angles, expressions)."""
    Q = dict(cx=P['cx'], bob=P.get('bob', 0.0), lean=P.get('lean', 0.0), hip_dx=P.get('hip_dx', 0.0), outfit=P['outfit'],
             expr=P.get('expr'), blink=P.get('blink', 0.0), look=P.get('look', (0, 0)), head_tilt=P.get('head_tilt', 0.0),
             sit=P.get('sit'), yaw=max(-1, min(1, P.get('face_dx', 0.0) * 2.2)), breath=0.03 * (P.get('body_h', 330) / 330 - 1) * 10,
             bend=P.get('bend', 0.0))
    Q['hand'] = dict(P.get('ik', {}))
    Q['arm_ang'] = {i: P['arms'][i] for i in (0, 1) if i not in Q['hand'] and P.get('arms')}
    if 'feet' in P: Q['foot'] = P['feet']
    elif not P.get('sit'):
        cx = P['cx'] + P.get('hip_dx', 0.0); Q['foot'] = {}
        for i, (a, b) in enumerate(P.get('legs', [(3, 0), (-4, 0)])):
            lift = P.get('leg_lift', [0, 0])[i]
            x = cx + (-1 if i == 0 else 1) * (BODY_W * 0.2 + 16) + (-1 if i == 0 else 1) * math.sin(math.radians(a)) * 120
            Q['foot'][i] = (x, GROUND - 85 * lift, lift)
    hs = {}
    for i in (0, 1):
        held = P.get('_held', set())
        hs[i] = 'fist' if i in held else ('open' if i in Q['hand'] else 'fist')
    Q['hshape'] = hs
    return Q
