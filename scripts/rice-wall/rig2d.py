# FrameForge Studio — reusable 2D cartoon character rig for compositing over Blender plates.
# Two-bone IK limbs with fixed lengths, yaw-dependent views (front / 3-4 / profile), layered near/far limbs,
# articulated cartoon hands, eyes with pupils + lids, independent brows, phoneme mouths, clothing details.
import numpy as np, cv2, math

INK = (24, 20, 26)
SH = 4; SC = 16


def C(c): return tuple(int(max(0, min(255, v))) for v in c[:3])
def P(pts): return (np.asarray(pts, np.float64) * SC).astype(np.int32)
def poly(img, pts, col, ink=None, w=0):
    cv2.fillPoly(img, [P(pts)], C(col), cv2.LINE_AA, SH)
    if ink is not None and w > 0: cv2.polylines(img, [P(pts)], True, C(ink), max(1, int(round(w))), cv2.LINE_AA, SH)
def pline(img, pts, w, col=INK, closed=False):
    cv2.polylines(img, [P(pts)], closed, C(col), max(1, int(round(w))), cv2.LINE_AA, SH)
def circ(img, c, r, col, ink=None, w=0):
    if ink is not None and w > 0: cv2.circle(img, tuple(P([c])[0]), int((r + w / 2) * SC), C(ink), -1, cv2.LINE_AA, SH)
    cv2.circle(img, tuple(P([c])[0]), max(1, int(r * SC)), C(col), -1, cv2.LINE_AA, SH)
def ell(img, c, ax, ang, col, ink=None, w=0, a0=0, a1=360):
    if ink is not None and w > 0:
        cv2.ellipse(img, tuple(P([c])[0]), (int((ax[0] + w / 2) * SC), int((ax[1] + w / 2) * SC)), ang, a0, a1, C(ink), -1, cv2.LINE_AA, SH)
    cv2.ellipse(img, tuple(P([c])[0]), (max(1, int(ax[0] * SC)), max(1, int(ax[1] * SC))), ang, a0, a1, C(col), -1, cv2.LINE_AA, SH)
def arc(img, c, ax, ang, a0, a1, w, col=INK):
    cv2.ellipse(img, tuple(P([c])[0]), (max(1, int(ax[0] * SC)), max(1, int(ax[1] * SC))), ang, a0, a1, C(col), max(1, int(round(w))), cv2.LINE_AA, SH)
def stroke(img, pts, w, col=INK):
    pts = np.asarray(pts, float); pline(img, pts, w, col)
    for p in (pts[0], pts[-1]): cv2.circle(img, tuple(P([p])[0]), max(1, int(w / 2 * SC)), C(col), -1, cv2.LINE_AA, SH)
def shade(c, k): return tuple(min(255, v * k) for v in c[:3])
def bez(p0, p1, p2, n=16):
    t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * np.array(p0) + 2 * (1 - t) * t * np.array(p1) + t * t * np.array(p2)
def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)


def clip_draw(img, outline, fn):
    o = np.asarray(outline); x0, y0 = np.floor(o.min(0)).astype(int) - 2; x1, y1 = np.ceil(o.max(0)).astype(int) + 2
    x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(img.shape[1], x1), min(img.shape[0], y1)
    if x1 <= x0 or y1 <= y0: return
    sub = img[y0:y1, x0:x1]; tmp = sub.copy(); fn(tmp, np.array([x0, y0], float))
    m = np.zeros(sub.shape[:2], np.uint8); cv2.fillPoly(m, [P(o - [x0, y0])], 255, cv2.LINE_AA, SH)
    a = (cv2.erode(m, np.ones((3, 3), np.uint8)).astype(np.float32) / 255)[..., None]
    sub[:] = (sub * (1 - a) + tmp * a).astype(np.uint8)


def ik2(a, target, l1, l2, bend_sign):
    """two-bone IK in 2D, returns (joint, end). end is clamped to reach."""
    a = np.asarray(a, float); t = np.asarray(target, float); d = t - a; dist = np.linalg.norm(d) + 1e-9
    dist_c = min(dist, (l1 + l2) * 0.999); dist_c = max(dist_c, abs(l1 - l2) + 1e-3)
    e = a + d / dist * dist_c
    cosA = (l1 * l1 + dist_c * dist_c - l2 * l2) / (2 * l1 * dist_c); A = math.acos(max(-1, min(1, cosA)))
    base = math.atan2(d[1], d[0]); ang = base + bend_sign * A
    j = a + l1 * np.array([math.cos(ang), math.sin(ang)])
    return j, e


# ---------------------------------------------------------------- hands
def hand(img, wrist, direction, s, pose='relax', side=1, skin=(255, 255, 255), ink=None):
    """cartoon hand. direction: unit vector of forearm. s: hand length px. side: +1/-1 mirrors thumb."""
    ink = ink or max(2.0, s * .12)
    d = np.asarray(direction, float); d = d / (np.linalg.norm(d) + 1e-9); n = np.array([-d[1], d[0]]) * side
    w = np.asarray(wrist, float)
    palm_c = w + d * s * .42
    def T(u, v): return tuple(palm_c + d * u * s + n * v * s)
    ang = math.degrees(math.atan2(d[1], d[0]))
    if pose == 'point':
        stroke(img, [T(.1, -.05), T(.75, -.05)], s * .2 + ink * 2, INK); stroke(img, [T(.1, -.05), T(.75, -.05)], s * .2, skin)
    if pose == 'open':
        for k, a in enumerate((-.5, -.2, .1, .38)):
            dd = np.array([math.cos(a), math.sin(a)])
            tip = palm_c + (d * dd[0] + n * dd[1]) * s * .72
            base = palm_c + (d * dd[0] + n * dd[1]) * s * .15
            stroke(img, [base, tip], s * .17 + ink * 2, INK); stroke(img, [base, tip], s * .17, skin)
    ell(img, tuple(palm_c), (s * .36, s * .3), ang, skin, INK, ink)
    if pose in ('relax', 'grip', 'hold', 'point', 'fist'):
        # finger creases
        for k in (-1, 0, 1):
            a = T(.18, k * .1); b = T(.3, k * .1)
            pline(img, [a, b], max(1, ink * .55))
    # thumb
    tb = [T(-.05, .22), T(.18, .38) if pose != 'grip' else T(.2, .2)]
    stroke(img, tb, s * .17 + ink * 2, INK); stroke(img, tb, s * .17, skin)
    if pose == 'point':
        stroke(img, [T(.1, -.05), T(.75, -.05)], s * .2, skin)
    # cuff line at wrist
    pline(img, [tuple(w + n * s * .28), tuple(w - n * s * .28)], max(1, ink * .8))


# ---------------------------------------------------------------- face
MOUTH = {}


def eye(img, c, r, look, lid, lower, squint, skin, ink, closed=False, happy=False, angry=0.0, side=1):
    x, y = c
    if happy:
        arc(img, (x, y + r * .25), (r * .85, r * .7), 0, 200, 340, ink * 1.3); return
    if closed:
        arc(img, (x, y - r * .2), (r * .8, r * .5), 0, 20, 160, ink * 1.2); return
    ry = r * (1.0 - .45 * squint)
    ell(img, (x, y), (r * .82, ry), 0, (255, 255, 255), INK, ink)
    px, py = x + look[0] * r * .35, y + look[1] * r * .3
    circ(img, (px, py), r * .42, INK)
    circ(img, (px - r * .14, py - r * .16), r * .13, (255, 255, 255))
    # upper lid: covers top part of eye
    if lid > 0.02:
        top = y - ry; cut = top + 2 * ry * lid
        pts = [(x - r * .95, top - r * .2), (x + r * .95, top - r * .2), (x + r * .95, cut + angry * side * r * .25), (x - r * .95, cut - angry * side * r * .25)]
        clip = [(x + r * .82 * math.cos(a), y + ry * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 30)]
        clip_draw(img, clip, lambda sub, off: poly(sub, np.array(pts) - off, skin))
        pline(img, [(x - r * .85, cut - angry * side * r * .25), (x + r * .85, cut + angry * side * r * .25)], ink * 1.1)
    if lower > 0.02:
        bot = y + ry; cut = bot - 2 * ry * lower
        pts = [(x - r, bot + r * .2), (x + r, bot + r * .2), (x + r, cut), (x - r, cut)]
        clip = [(x + r * .82 * math.cos(a), y + ry * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 30)]
        clip_draw(img, clip, lambda sub, off: poly(sub, np.array(pts) - off, skin))
        pline(img, [(x - r * .8, cut), (x + r * .8, cut)], ink * .8)


def mouth(img, c, r, shape, ink, open_amt=0.0):
    x, y = c
    if shape == 'line': pline(img, [(x - r * .8, y), (x + r * .8, y)], ink)
    elif shape == 'smile': arc(img, (x, y - r * .5), (r, r * .7), 0, 25, 155, ink)
    elif shape == 'smirk': pline(img, [(x - r * .8, y + r * .1), (x + r * .2, y + r * .12), (x + r * .9, y - r * .3)], ink)
    elif shape == 'frown': arc(img, (x, y + r * .6), (r * .9, r * .55), 0, 205, 335, ink)
    elif shape in ('A', 'E', 'O', 'laugh', 'shout'):
        hw = {'A': .7, 'E': .85, 'O': .45, 'laugh': 1.25, 'shout': .9}[shape] * r
        hh = {'A': .65, 'E': .35, 'O': .6, 'laugh': .95, 'shout': .9}[shape] * r * (.6 + .4 * max(open_amt, .3))
        if shape == 'laugh':
            pts = [(x - hw, y - hh * .25), (x + hw, y - hh * .25)] + [(x + hw * math.cos(a), y - hh * .25 + hh * 1.2 * math.sin(a)) for a in np.linspace(0, math.pi, 14)]
            poly(img, pts, (120, 34, 40), INK, ink)
            poly(img, [(x - hw * .9, y - hh * .25), (x + hw * .9, y - hh * .25), (x + hw * .8, y), (x - hw * .8, y)], (255, 255, 255))
            ell(img, (x, y + hh * .6), (hw * .45, hh * .28), 0, (226, 96, 106))
        else:
            ell(img, (x, y), (hw, hh), 0, (120, 34, 40), INK, ink)
            if shape in ('A', 'shout'): ell(img, (x, y + hh * .45), (hw * .5, hh * .3), 0, (226, 96, 106))
            if shape == 'E': pline(img, [(x - hw * .8, y - hh * .35), (x + hw * .8, y - hh * .35)], ink * .6, (255, 255, 255))
    elif shape == 'M': pline(img, [(x - r * .6, y), (x + r * .6, y)], ink * 1.2)
    elif shape == 'grit':
        poly(img, [(x - r, y - r * .35), (x + r, y - r * .35), (x + r, y + r * .35), (x - r, y + r * .35)], (255, 255, 255), INK, ink)
        pline(img, [(x - r, y), (x + r, y)], ink * .6)
        for k in (-.5, 0, .5): pline(img, [(x + k * r, y - r * .35), (x + k * r, y + r * .35)], ink * .5)
    elif shape == 'wobble':
        pline(img, [(x - r * .8 + k * r * .4, y + (r * .12 if k % 2 else -r * .1)) for k in range(5)], ink)


EXPR = {  # brows: (inner raise, outer raise) in [-1,1]; lid: upper lid closure; lower: lower lid; squint
    'neutral': dict(brow=(0, 0), lid=.15, lower=0, mouth='line'),
    'focus': dict(brow=(-.35, 0), lid=.35, lower=.15, mouth='line'),
    'content': dict(brow=(.1, 0), lid=.3, lower=.2, mouth='smile'),
    'smug': dict(brow=(-.2, .3), lid=.5, lower=.1, mouth='smirk'),
    'deadpan': dict(brow=(0, 0), lid=.55, lower=0, mouth='line'),
    'laugh': dict(brow=(.5, .1), happy=True, mouth='laugh'),
    'mock': dict(brow=(.4, .2), lid=.2, lower=.25, mouth='laugh'),
    'surprise': dict(brow=(.9, .6), lid=0, lower=0, mouth='O'),
    'worried': dict(brow=(.8, -.3), lid=.1, lower=0, mouth='wobble'),
    'angry': dict(brow=(-.9, .3), lid=.3, lower=.1, mouth='grit', angry=1.0),
    'sad': dict(brow=(.7, -.4), lid=.35, lower=0, mouth='frown'),
    'proud': dict(brow=(.2, .2), lid=.45, lower=.15, mouth='smirk'),
}


def head(img, c, hr, yaw_s, expr, t, look=(0, 0), talk=None, D=None, blink_ph=0.0):
    """yaw_s = sin(yaw): -1 left profile .. 0 front .. +1 right profile."""
    D = D or {}
    skin = D.get('skin', (252, 246, 236)); ink = max(2.0, hr * .085)
    x, y = c
    if D.get('hair_back'): D['hair_back'](img, c, hr, ink, yaw_s, t)
    # head silhouette: slightly egg-shaped, jaw shifts toward facing direction
    pts = []
    for a in np.linspace(0, 2 * math.pi, 64, endpoint=False):
        ca, sa = math.cos(a), math.sin(a)
        rx = hr * (1.0 + .05 * max(0, sa)) * D.get('hx', 1.0); ry = hr * .97 * D.get('hy', 1.0)
        px = x + rx * ca + yaw_s * hr * .06 * max(0, sa)
        pts.append((px, y + ry * sa))
    poly(img, pts, skin)
    clip_draw(img, pts, lambda sub, off: ell(sub, (x - yaw_s * hr * .55 - off[0], y + hr * .45 - off[1]), (hr * .95, hr * .7), 0, shade(skin, .9)))
    # nose (3/4 and profile)
    if abs(yaw_s) > .25:
        nx = x + yaw_s * hr * (.62 + .38 * min(1, abs(yaw_s))); ny = y + hr * .12
        sgn = 1 if yaw_s > 0 else -1
        npts = [(nx - sgn * hr * .05, ny - hr * .16), (nx + sgn * hr * .16 * abs(yaw_s), ny + hr * .02), (nx - sgn * hr * .04, ny + hr * .12)]
        if abs(yaw_s) > .8:
            poly(img, [(x + sgn * hr * .95, ny - hr * .18)] + npts + [(x + sgn * hr * .95, ny + hr * .14)], skin)
        pline(img, npts, ink * .8)
    pline(img, pts + [pts[0]], ink)
    # ears
    if abs(yaw_s) > .35:
        ex_ = x - yaw_s * hr * .55; ey_ = y + hr * .02
        ell(img, (ex_, ey_), (hr * .12, hr * .2), 0, skin, INK, ink * .8); arc(img, (ex_, ey_), (hr * .06, hr * .1), 0, 90, 270, ink * .5)
    else:
        for s in (-1, 1):
            ell(img, (x + s * hr * 1.0, y + hr * .05), (hr * .1, hr * .17), 0, skin, INK, ink * .8)
        pline(img, pts + [pts[0]], ink)
    E = dict(EXPR[expr]) if isinstance(expr, str) else dict(expr)
    fx = x + yaw_s * hr * .45; spc = hr * .36 * (1 - .55 * abs(yaw_s))
    er = hr * .2
    blink = ((t + blink_ph) % 3.9) < .12
    eyes = [(-1, fx - spc), (1, fx + spc)]
    if abs(yaw_s) > .8: eyes = [(1 if yaw_s > 0 else -1, fx + (spc if yaw_s > 0 else -spc) * .4)]
    for side, ex_ in eyes:
        far = (side < 0 and yaw_s > .3) or (side > 0 and yaw_s < -.3)
        r_ = er * (.82 if far else 1.0)
        eye(img, (ex_, y - hr * .05), r_, look, 1.0 if blink else E.get('lid', .15), E.get('lower', 0), E.get('squint', 0), skin, ink,
            closed=False, happy=E.get('happy', False) and not blink, angry=E.get('angry', 0), side=side)
        bi, bo = E.get('brow', (0, 0))
        inner = (ex_ - side * er * .9, y - hr * .36 - bi * hr * .14); outer = (ex_ + side * er * 1.1, y - hr * .36 - bo * hr * .14 + hr * .03)
        stroke(img, [inner, ((inner[0] + outer[0]) / 2, min(inner[1], outer[1]) - hr * .03), outer], max(2, hr * .075))
    if D.get('face_pre'): D['face_pre'](img, c, hr, ink, yaw_s, fx)
    mshape = talk if talk else E.get('mouth', 'line')
    mouth(img, (fx + yaw_s * hr * .08, y + hr * .42), hr * .2, mshape, ink * .9, 1.0)
    if D.get('face_post'): D['face_post'](img, c, hr, ink, yaw_s, fx)
    if E.get('sweat'):
        sx, sy = x - yaw_s * hr * .6 + hr * .55, y - hr * .45 + ((t * .7) % 1) * hr * .3
        poly(img, [(sx, sy - hr * .14), (sx + hr * .08, sy + hr * .02), (sx, sy + hr * .1), (sx - hr * .08, sy + hr * .02)], (130, 200, 255), INK, 2)
    if D.get('hat'): D['hat'](img, c, hr, ink, yaw_s, t)
    return fx


# ---------------------------------------------------------------- body
def draw(img, foot, ppm, D, yaw=0.0, expr='neutral', t=0.0, hands=None, hand_pose=('relax', 'relax'), look=(0, 0), talk=None,
         lean=0.0, bob=0.0, legs=None, sit=None, light=1.0, props_behind=None, props_front=None, head_tilt=0.0, breathe=True):
    """foot: screen point between feet. ppm: pixels per meter at the character. yaw: radians (0 = facing camera, + = turned to screen right).
    hands: [target_near, target_far] screen points or None (rest pose). props_*: callables(img) drawn behind/in front of the body."""
    ys = math.sin(yaw); yc = math.cos(yaw)
    s = ppm
    hr = .25 * s * D.get('head', 1.0)
    ink = max(2.0, hr * .085)
    br = (.012 * math.sin(t * 2.3 + D.get('ph', 0))) if breathe else 0
    leg_l = .78 * s * D.get('leg', 1.0); thigh = leg_l * .52; shin = leg_l * .52
    tw = .44 * s * D.get('w', 1.0); th = .58 * s * D.get('h', 1.0)
    x, y = foot
    hip = np.array([x + lean * s * .1, y - (leg_l * .98 if sit is None else sit * s) + bob * s])
    def B(dx, dy):  # body local with lean
        return hip + np.array([dx * math.cos(lean) - dy * math.sin(lean), dx * math.sin(lean) + dy * math.cos(lean)])
    torso_c = B(0, -th * (.5 + br))
    neck = B(ys * tw * .05, -th * (1 + br))
    hc = (neck[0] + ys * hr * .05 + math.sin(head_tilt) * hr * .3, neck[1] - hr * .82)
    robe = D['robe']; trim = D.get('trim', (230, 220, 200))
    near_is_left = ys >= 0  # character's left side faces camera when turned to screen right
    # ---------------- legs (far leg first)
    lg = legs or [(0, 0), (0, 0)]
    hipw = tw * .28 * max(.35, abs(yc))
    leg_pts = []
    for i, sgn in enumerate((-1, 1)):
        hp_ = B(sgn * hipw, -th * .02)
        if sit is None:
            ft = np.array([x + sgn * hipw * 1.1 + lg[i][0] * s, y - lg[i][1] * s])
            knee, ft = ik2(hp_, ft, thigh, shin, 1 if ys >= 0 else -1)
            if abs(ys) < .3: knee, ft = ik2(hp_, ft, thigh, shin, -sgn)
        else:
            knee = hp_ + np.array([(1 if ys >= 0 else -1) * thigh * max(.25, abs(ys)) + sgn * hipw * .3, thigh * (1 - abs(ys)) * .3 + 2])
            ft = np.array([knee[0] + lg[i][0] * s, y - lg[i][1] * s])
        leg_pts.append((hp_, knee, ft))
    order = [0, 1] if ys >= 0 else [1, 0]
    for i in order:
        hp_, knee, ft = leg_pts[i]
        stroke(img, [hp_, knee, ft], ink * 1.15)
        fdir = 1 if ys >= 0 else -1
        shoe = D.get('shoe', (40, 32, 30))
        if abs(ys) < .3:
            ell(img, (ft[0], ft[1] - s * .025), (s * .07, s * .035), 0, shoe, INK, ink * .5)
        else:
            poly(img, [(ft[0] - fdir * s * .04, ft[1] - s * .06), (ft[0] + fdir * s * .11, ft[1] - s * .035), (ft[0] + fdir * s * .12, ft[1]), (ft[0] - fdir * s * .05, ft[1])], shoe, INK, ink * .5)
    # ---------------- arms setup
    shy = -th * (.9 + br)
    sh_off = tw * .5 * max(.18, abs(yc))
    sh_L = B(sh_off + ys * tw * .08, shy); sh_R = B(-sh_off + ys * tw * .08, shy)
    upper = .30 * s * D.get('arm', 1.0); fore = .30 * s * D.get('arm', 1.0)
    rest_L = sh_L + np.array([tw * .2, upper + fore * .95]); rest_R = sh_R + np.array([-tw * .2, upper + fore * .95])
    tg = hands or [None, None]
    near_sh, far_sh = (sh_L, sh_R) if near_is_left else (sh_R, sh_L)
    near_rest, far_rest = (rest_L, rest_R) if near_is_left else (rest_R, rest_L)
    nt = tg[0] if tg[0] is not None else near_rest
    ft_ = tg[1] if tg[1] is not None else far_rest
    def arm(sh, target, bend, pose, side, stage):
        el, wr = ik2(sh, target, upper, fore, bend)
        d = wr - el
        stroke(img, [sh, el, wr], ink * 1.0)
        hand(img, wr, d, s * .11, pose, side, D.get('skin', (252, 246, 236)), ink * .85)
        return el, wr
    # elbows bend down/out: choose sign so elbow is below the shoulder-hand line
    def bend_for(sh, tgt):
        d = np.asarray(tgt) - sh
        return 1 if d[0] < 0 else -1
    far_pose, near_pose = hand_pose[1], hand_pose[0]
    if props_behind: props_behind(img)
    # far arm behind body
    far_el, far_wr = arm(far_sh, ft_, bend_for(far_sh, ft_), far_pose, -1, 'far')
    # ---------------- torso / clothing
    outline = []
    for a in np.linspace(0, 2 * math.pi, 48, endpoint=False):
        ca, sa = math.cos(a), math.sin(a)
        rx = tw * .5 * (.62 + .38 * abs(yc)) * (1 + .12 * max(0, sa)); ry = th * .52
        bulge = ys * tw * .1 * max(0, sa) * max(0, ca * np.sign(ys) if ys else 0)
        outline.append(tuple(B(rx * np.sign(ca) * abs(ca) ** .65 + bulge, -th * (.5 + br) + ry * np.sign(sa) * abs(sa) ** .6)))
    poly(img, outline, robe)
    def cloth(sub, off):
        o = lambda p: (p[0] - off[0], p[1] - off[1])
        # shading on far side
        sd = -1 if ys >= 0 else 1
        poly(sub, [o(B(sd * tw * .05, -th * 1.2)), o(B(sd * tw * .7, -th * 1.2)), o(B(sd * tw * .7, th * .2)), o(B(sd * tw * .12, th * .2))], shade(robe, .82))
        if D.get('pattern'): D['pattern'](sub, off, B, tw, th, s, ys, robe, trim, ink)
        # fold lines at waist and sides
        for k in (-1, 1):
            pline(sub, [o(B(k * tw * .32, -th * .62)), o(B(k * tw * .24, -th * .45)), o(B(k * tw * .3, -th * .3))], max(1, ink * .45), shade(robe, .7))
        pline(sub, [o(B(-tw * .1 + ys * tw * .1, -th * .2)), o(B(tw * .05 + ys * tw * .1, -th * .08))], max(1, ink * .4), shade(robe, .72))
    clip_draw(img, outline, cloth)
    pline(img, outline + [outline[0]], ink)
    # cross collar + seam + frog buttons (shift with yaw)
    cx_ = ys * tw * .18
    nk = B(cx_, -th * (1 + br) + 2)
    poly(img, [tuple(nk + [-tw * .16, 0]), tuple(nk + [tw * .16, 0]), tuple(B(cx_ + tw * .05, -th * .55))], trim, INK, ink * .6)
    pline(img, [tuple(nk + [-tw * .12 - ys * tw * .05, th * .02]), tuple(B(cx_ + tw * .14, -th * .52)), tuple(B(cx_ + tw * .14, -th * .05))], ink * .7)
    for k in range(3):
        p = B(cx_ + tw * .19, -th * (.72 - k * .18)); pline(img, [(p[0] - s * .025, p[1]), (p[0] + s * .025, p[1])], ink * .7, D.get('button', (200, 160, 70)))
    # sash / belt with knot
    belt = D.get('belt', (110, 74, 44))
    poly(img, [tuple(B(-tw * .52, -th * .33)), tuple(B(tw * .52, -th * .33)), tuple(B(tw * .52, -th * .22)), tuple(B(-tw * .52, -th * .22))], belt, INK, ink * .5)
    kx = B(cx_ - tw * .1, -th * .27)
    ell(img, tuple(kx), (s * .03, s * .025), 0, shade(belt, 1.15), INK, ink * .4)
    for k in (-1, 1):
        sw = .01 * math.sin(t * 3 + k)
        pline(img, [tuple(kx), (kx[0] + k * s * .02, kx[1] + s * .1), (kx[0] + k * s * .03 + sw * s, kx[1] + s * .16)], ink * 1.6, shade(belt, 1.1))
    if D.get('front'): D['front'](img, B, tw, th, s, ys, ink, t)
    # ---------------- head
    head(img, hc, hr, ys, expr, t, look, talk, D, D.get('ph', 0))
    # near arm in front
    near_el, near_wr = arm(near_sh, nt, bend_for(near_sh, nt), near_pose, 1, 'near')
    if props_front: props_front(img)
    return dict(hc=hc, hr=hr, near_hand=near_wr, far_hand=far_wr, near_sh=near_sh, far_sh=far_sh, hip=hip, ink=ink)


# ---------------------------------------------------------------- designs
def hat_topknot_band(img, c, hr, ink, ys, t, band=(240, 238, 228), hair=(30, 26, 30)):
    x, y = c
    pts = [(x + hr * 1.02 * math.cos(a), y + hr * .97 * math.sin(a)) for a in np.linspace(math.pi * 1.0, math.pi * 2.0, 24)]
    hl = [(x - hr * 1.0, y - hr * .05)] + pts + [(x + hr * 1.0, y - hr * .05), (x + hr * .7 + ys * hr * .1, y - hr * .32), (x + ys * hr * .3, y - hr * .42), (x - hr * .7 + ys * hr * .1, y - hr * .32)]
    poly(img, hl, hair, INK, ink)
    for k in range(-3, 4):
        pline(img, [(x + k * hr * .22 - ys * hr * .1, y - hr * .92), (x + k * hr * .25, y - hr * .42)], max(1, ink * .35), (70, 64, 72))
    bx = x - ys * hr * .25
    circ(img, (bx, y - hr * 1.1), hr * .24, hair, INK, ink * .8)
    pline(img, [(bx - hr * .35, y - hr * 1.15), (bx + hr * .3, y - hr * 1.02)], ink * 1.1, (200, 160, 60))
    poly(img, [(x - hr * 1.03, y - hr * .28), (x + hr * 1.03, y - hr * .28), (x + hr * 1.0, y - hr * .5), (x - hr * 1.0, y - hr * .5)], band, INK, ink * .7)
    tx = x - (1 if ys >= 0 else -1) * hr * 1.0; sg = -1 if ys >= 0 else 1
    for k in range(2):
        poly(img, [(tx, y - hr * .4), (tx + sg * hr * (.48 + .1 * k), y - hr * (.2 - .25 * k) + hr * .05 * math.sin(t * 5 + k)), (tx + sg * hr * (.36 + .1 * k), y - hr * (.05 - .25 * k)), (tx, y - hr * .3)], band, INK, ink * .5)


def face_stubble(img, c, hr, ink, ys, fx):
    rs = np.random.RandomState(3)
    for _ in range(40):
        a = rs.uniform(.15 * math.pi, .85 * math.pi); r = rs.uniform(.5, .9)
        circ(img, (c[0] + ys * hr * .2 + math.cos(a) * hr * r, c[1] + math.sin(a) * hr * r), max(1, hr * .018), (150, 140, 136))


def face_mustache(col=(30, 26, 28)):
    def f(img, c, hr, ink, ys, fx):
        x, y = fx + ys * hr * .08, c[1] + hr * .3
        for s in (-1, 1):
            pts = [(x, y), (x + s * hr * .18, y - hr * .02), (x + s * hr * .34, y + hr * .06), (x + s * hr * .4, y + hr * .16), (x + s * hr * .26, y + hr * .1), (x + s * hr * .1, y + hr * .08)]
            poly(img, pts, col, INK, max(1, ink * .5))
    return f


def pat_patch(sub, off, B, tw, th, s, ys, robe, trim, ink):
    p = B(-tw * .25 + ys * tw * .1, -th * .14) - off
    poly(sub, [p, p + [tw * .2, -2], p + [tw * .22, th * .16], p + [2, th * .17]], shade(robe, 1.22), INK, max(1, ink * .4))
    for k in range(5): pline(sub, [p + [-3, k * th * .035 + 3], p + [4, k * th * .035 + 5]], max(1, ink * .3), (235, 228, 210))


def front_apron(img, B, tw, th, s, ys, ink, t):
    sx = ys * tw * .12
    pts = [tuple(B(-tw * .3 + sx, -th * .3)), tuple(B(tw * .3 + sx, -th * .3)), tuple(B(tw * .36 + sx, th * .02)), tuple(B(-tw * .36 + sx, th * .02))]
    poly(img, pts, (236, 228, 208), INK, ink * .5)
    for k in (-1, 1): pline(img, [tuple(B(k * tw * .14 + sx, -th * .25)), tuple(B(k * tw * .16 + sx, -th * .02))], max(1, ink * .35), (200, 190, 168))
    circ(img, tuple(B(tw * .1 + sx, -th * .12)), s * .012, (200, 186, 160))


COOK = dict(robe=(56, 84, 146), trim=(226, 218, 196), belt=(120, 84, 50), skin=(250, 240, 226), hat=hat_topknot_band, face_pre=face_stubble,
            pattern=pat_patch, front=front_apron, ph=0.0)
