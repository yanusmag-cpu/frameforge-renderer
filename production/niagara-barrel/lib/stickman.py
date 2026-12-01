"""2D ink stickman renderer (pycairo), v2.
Flat 2D drawing that reads as 3D: cylindrical body shading, cel shadow terminators, rim light,
ambient occlusion under the head, weighted ink outlines, fabric detail (fur collar + zip, stitched
pockets, gold buttons, buckle, ribbed hat cuff, candy-stripe bobble hat). Front / turn / back views."""
import math, cairo

INK = (0.04, 0.03, 0.05)
TALK = {}          # set per frame: TALK['mouth'] = 0..1 for lip sync
OUT = 11.0
LIGHT = (-0.55, -0.75)          # 2D light direction (from upper-left)


def _rgb(c):
    return c if len(c) == 4 else (*c, 1.0)


# ---------------------------------------------------------------- patterns
def plaid_pattern(base=(0.8, 0.08, 0.09), dark=(0.24, 0.02, 0.05), light=(1.0, 0.8, 0.62), scale=1.0):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 72, 72)
    c = cairo.Context(s)
    c.set_source_rgb(*base); c.paint()
    c.set_source_rgba(*dark, 0.7)
    c.rectangle(0, 10, 72, 22); c.fill(); c.rectangle(10, 0, 22, 72); c.fill()
    c.set_source_rgba(*dark, 0.4)
    c.rectangle(0, 46, 72, 6); c.fill(); c.rectangle(46, 0, 6, 72); c.fill()
    c.set_source_rgba(*light, 0.5)
    c.rectangle(0, 38, 72, 2); c.fill(); c.rectangle(38, 0, 2, 72); c.fill()
    c.set_source_rgba(0, 0, 0, 0.18)                       # woven texture
    for i in range(0, 72, 3):
        c.move_to(i, 0); c.line_to(i + 72, 72); c.set_line_width(0.8); c.stroke()
    p = cairo.SurfacePattern(s); p.set_extend(cairo.EXTEND_REPEAT)
    m = cairo.Matrix(); m.scale(1 / (0.85 * scale), 1 / (0.85 * scale)); p.set_matrix(m)
    p.set_filter(cairo.FILTER_GOOD)
    return p


def stripe_pattern(a, b, width=26, angle=0.0):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 8, int(width * 2))
    c = cairo.Context(s)
    c.set_source_rgb(*a); c.rectangle(0, 0, 8, width); c.fill()
    c.set_source_rgb(*b); c.rectangle(0, width, 8, width); c.fill()
    p = cairo.SurfacePattern(s); p.set_extend(cairo.EXTEND_REPEAT)
    m = cairo.Matrix(); m.rotate(angle); p.set_matrix(m)
    return p


def dots_pattern(base, dot=(1, 1, 1), spacing=34, r=7):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, spacing, spacing)
    c = cairo.Context(s)
    c.set_source_rgb(*base); c.paint()
    c.set_source_rgb(*dot)
    for (x, y) in [(spacing * .25, spacing * .25), (spacing * .75, spacing * .75)]:
        c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    p = cairo.SurfacePattern(s); p.set_extend(cairo.EXTEND_REPEAT)
    return p


# ---------------------------------------------------------------- helpers
def limb_dir(a):
    return math.sin(math.radians(a)), math.cos(math.radians(a))


def set_src(c, fill):
    if isinstance(fill, cairo.Pattern):
        c.set_source(fill)
    else:
        c.set_source_rgba(*_rgb(fill))


def stroke_fill(c, fill, w=OUT):
    if fill is not None:
        set_src(c, fill); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(w); c.stroke()


def ink(c, w=OUT, weight=0.35):
    """weighted ink: main stroke + heavier offset stroke on the shadow side."""
    path = c.copy_path()
    c.set_source_rgb(*INK); c.set_line_width(w); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    if weight:
        c.save(); c.translate(-LIGHT[0] * w * weight, -LIGHT[1] * w * weight)
        c.append_path(path); c.set_line_width(w * 0.9); c.stroke(); c.restore()


def cyl_shade(c, x0, x1, y0, y1, strength=1.0, warm=False):
    """cylindrical shading across x + vertical falloff; used inside a clip."""
    g = cairo.LinearGradient(x0, 0, x1, 0)
    hl = (1, 0.97, 0.9) if warm else (1, 1, 1)
    g.add_color_stop_rgba(0.0, 0.05, 0.03, 0.15, 0.42 * strength)
    g.add_color_stop_rgba(0.12, 0.05, 0.03, 0.15, 0.12 * strength)
    g.add_color_stop_rgba(0.3, *hl, 0.22 * strength)
    g.add_color_stop_rgba(0.42, *hl, 0.05 * strength)
    g.add_color_stop_rgba(0.62, 0, 0, 0.1, 0.0)
    g.add_color_stop_rgba(0.8, 0.04, 0.02, 0.14, 0.32 * strength)
    g.add_color_stop_rgba(1.0, 0.02, 0.0, 0.1, 0.6 * strength)
    c.set_source(g); c.paint()
    v = cairo.LinearGradient(0, y0, 0, y1)
    v.add_color_stop_rgba(0, 1, 1, 1, 0.08 * strength); v.add_color_stop_rgba(0.55, 0, 0, 0, 0)
    v.add_color_stop_rgba(1, 0.02, 0, 0.1, 0.35 * strength)
    c.set_source(v); c.paint()


def cel_shadow(c, path_fn, dx, dy, alpha=0.3, color=(0.06, 0.03, 0.2)):
    """hard cel shadow: area of the clip that is NOT covered by the shape shifted toward the light."""
    c.save()
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    c.rectangle(-5000, -5000, 10000, 10000)
    c.translate(dx, dy); path_fn(); c.translate(-dx, -dy)
    c.set_source_rgba(*color, alpha); c.fill()
    c.restore()


def bean(c, cx, top, bot, w, sx=1.0):
    hw = w / 2 * sx
    c.new_path()
    c.move_to(cx - hw * 0.84, top + 28)
    c.curve_to(cx - hw * 0.84, top - 6, cx + hw * 0.84, top - 6, cx + hw * 0.84, top + 28)
    c.curve_to(cx + hw * 1.04, top + (bot - top) * 0.45, cx + hw * 1.06, bot - 12, cx + hw * 0.56, bot)
    c.curve_to(cx + hw * 0.2, bot + 12, cx - hw * 0.2, bot + 12, cx - hw * 0.56, bot)
    c.curve_to(cx - hw * 1.06, bot - 12, cx - hw * 1.04, top + (bot - top) * 0.45, cx - hw * 0.84, top + 28)
    c.close_path()


def boot(c, x, y, ang, color, sole=False, lift=0.0, flip=False):
    c.save(); c.translate(x, y); c.rotate(ang)
    if sole:   # seen from behind with the heel up: show the sole + tread
        c.save(); c.scale(1, 0.75 + 0.25 * (1 - lift))
        c.new_path(); c.move_to(-17, -14); c.line_to(17, -14); c.curve_to(22, 4, 18, 26, 0, 28); c.curve_to(-18, 26, -22, 4, -17, -14); c.close_path()
        c.restore()
        stroke_fill(c, (0.22, 0.13, 0.07), 7)
        c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(3)
        for k in range(3):
            c.move_to(-11, -4 + k * 8); c.line_to(11, -4 + k * 8); c.stroke()
    else:
        s = -1 if flip else 1
        c.new_path()
        c.move_to(-15, -22); c.line_to(15, -22); c.line_to(16, 6)
        c.curve_to(16 + 24 * s, 6, 18 + 28 * s, 22, 12 * s + 14 * s, 26)
        c.line_to(-17 * s, 26); c.close_path()
        set_src(c, color); c.fill_preserve(); path = c.copy_path()
        g = cairo.LinearGradient(0, -22, 0, 26); g.add_color_stop_rgba(0, 1, 1, 1, 0.18); g.add_color_stop_rgba(1, 0, 0, 0, 0.35)
        c.set_source(g); c.fill()
        c.append_path(path); ink(c, 7, 0.2)
        c.rectangle(-17, -24, 34, 9); stroke_fill(c, (0.93, 0.86, 0.72), 5)      # wool cuff
        c.set_source_rgba(0, 0, 0, 0.5); c.set_line_width(3); c.move_to(-17 * s, 20); c.line_to(26 * s, 20); c.stroke()
    c.restore()


LIMB = (0.11, 0.07, 0.06)      # Rick-style limbs: very dark warm brown
LIMB_W = 17.0                  # ~8% of head diameter (measured on the reference: head 150px -> limb 12px)


def soft_limb(c, x, y, ex, ey, hx, hy, w=LIMB_W):
    """thick limb that curves smoothly through the joint (quadratic bezier with the joint as a soft control)."""
    # control point pushed past the joint so the curve actually passes near it
    cx_, cy_ = 2 * ex - 0.5 * (x + hx), 2 * ey - 0.5 * (y + hy)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(x, y); c.curve_to(x + (cx_ - x) * 0.66, y + (cy_ - y) * 0.66, hx + (cx_ - hx) * 0.66, hy + (cy_ - hy) * 0.66, hx, hy)
    path = c.copy_path()
    c.set_source_rgb(*LIMB); c.set_line_width(w); c.stroke()
    c.append_path(path); c.set_source_rgba(1, 0.85, 0.7, 0.18); c.set_line_width(w * 0.28)   # faint warm sheen line
    c.save(); c.translate(-w * 0.18, -w * 0.18); c.stroke(); c.restore()
    c.new_path()


def nub_hand(c, hx, hy, ang, w=LIMB_W, grip=False):
    """rounded mitten nub, a little wider than the limb (reference hands have no white ball)."""
    c.save(); c.translate(hx, hy); c.rotate(ang)
    c.save(); c.scale(1.0, 1.25 if not grip else 1.0); c.arc(0, w * 0.35, w * 0.78, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*LIMB); c.fill()
    c.arc(-w * 0.62, w * 0.05, w * 0.34, 0, 2 * math.pi); c.fill()     # thumb
    c.restore()


def shoe(c, fx, fy, flip=False, col=(0.2, 0.12, 0.08)):
    s = -1 if flip else 1
    c.save(); c.translate(fx, fy)
    c.new_path(); c.move_to(-LIMB_W * 0.7 * s, -LIMB_W * 0.4)
    c.curve_to(-LIMB_W * 0.9 * s, LIMB_W * 0.9, LIMB_W * 2.4 * s, LIMB_W * 1.0, LIMB_W * 2.2 * s, LIMB_W * 0.1)
    c.curve_to(LIMB_W * 1.9 * s, -LIMB_W * 0.5, LIMB_W * 0.5 * s, -LIMB_W * 0.6, -LIMB_W * 0.7 * s, -LIMB_W * 0.4)
    c.close_path(); c.set_source_rgb(*col); c.fill_preserve()
    c.set_source_rgb(*LIMB); c.set_line_width(4); c.stroke()
    c.restore()


def leg(c, x, y, a, bend, L, color, view, lift=0.0, flip=False):
    seg = L * 0.5
    dx, dy = limb_dir(a)
    kx, ky = x + dx * seg, y + dy * seg
    shin = seg * (1 - 0.55 * lift)
    dx2, dy2 = limb_dir(a + bend)
    fx, fy = kx + dx2 * shin, ky + dy2 * shin
    soft_limb(c, x, y, kx, ky, fx, fy, LIMB_W * 1.08)
    shoe(c, fx, fy, flip if view == 'front' else not flip, (0.45, 0.26, 0.12) if color == 'sandal' else ((0.2, 0.12, 0.08) if isinstance(color, str) else color))


def arm(c, x, y, a1, l1, bend, l2):
    dx, dy = limb_dir(a1)
    ex, ey = x + dx * l1, y + dy * l1
    dx2, dy2 = limb_dir(a1 + bend)
    hx, hy = ex + dx2 * l2, ey + dy2 * l2
    soft_limb(c, x, y, ex, ey, hx, hy)
    nub_hand(c, hx, hy, math.atan2(dy2, dx2) - math.pi / 2)
    return hx, hy


# ---------------------------------------------------------------- faces
def draw_viseme(c, x, y, R, vis, op):
    """mouth shape per phoneme class. vis: X rest, M closed (m/b/p), A open (ah), E wide (ee/eh), O round (oo/oh),
    F teeth-on-lip (f/v/s/t). op 0..1 = how open this frame is (from the voice loudness)."""
    MOUTHC, TEETH, TONG = (0.36, 0.03, 0.07), (1, 1, 1), (0.95, 0.38, 0.45)
    if vis in ('X', 'M') or op < 0.08:
        c.set_source_rgb(*INK); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND)
        w = 0.2 * R if vis != 'M' else 0.17 * R
        c.move_to(x - w, y); c.curve_to(x - w * 0.4, y + (0.04 if vis == 'X' else -0.01) * R, x + w * 0.4, y + 0.04 * R, x + w, y - 0.01 * R); c.stroke()
        if vis == 'M':           # pressed lips bulge
            c.set_line_width(4); c.move_to(x - w * 0.6, y + 0.05 * R); c.curve_to(x, y + 0.09 * R, x, y + 0.09 * R, x + w * 0.6, y + 0.05 * R); c.stroke()
        return
    if vis == 'A':   w, h = (0.22 + 0.06 * op) * R, (0.12 + 0.26 * op) * R
    elif vis == 'E': w, h = (0.3 + 0.05 * op) * R, (0.07 + 0.11 * op) * R
    elif vis == 'O': w, h = (0.12 + 0.04 * op) * R, (0.12 + 0.13 * op) * R
    else:            w, h = (0.25 + 0.03 * op) * R, (0.06 + 0.06 * op) * R          # F
    c.save(); c.translate(x, y); c.scale(w, h)
    if vis == 'E' or vis == 'F':   # squarer shape
        c.move_to(-1, -0.3); c.curve_to(-1, -1.05, 1, -1.05, 1, -0.3); c.curve_to(1, 0.95, -1, 0.95, -1, -0.3)
    else:
        c.arc(0, 0, 1, 0, 2 * math.pi)
    c.restore(); path = c.copy_path()
    stroke_fill(c, MOUTHC, 7)
    c.save(); c.append_path(path); c.clip()
    if vis in ('A', 'E', 'F'):     # upper teeth
        c.rectangle(x - w, y - h, 2 * w, h * (0.45 if vis != 'A' else 0.32)); c.set_source_rgb(*TEETH); c.fill()
    if vis in ('E', 'F'):          # lower teeth
        c.rectangle(x - w, y + h * (0.55 if vis == 'E' else 0.35), 2 * w, h); c.set_source_rgb(*TEETH); c.fill()
    if vis in ('A', 'O'):          # tongue
        c.save(); c.translate(x, y + h * 0.75); c.scale(w * 0.65, h * 0.45); c.arc(0, 0, 1, 0, 6.3); c.restore()
        c.set_source_rgb(*TONG); c.fill()
    c.restore()
    c.append_path(path); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()


def draw_face(c, hx, hy0, R, expr, dx=0.0, blink=0.0, look=(0, 0), sx=1.0):
    hy = hy0 + 0.08 * R
    fx = hx + dx * R
    ex_off = 0.36 * R * sx
    eyey = hy + 0.1 * R
    lx, ly = look
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    def eye_open(x, y, r=0.14 * R, pupil=0.075 * R):
        c.arc(x, y, r, 0, 2 * math.pi); stroke_fill(c, (1, 1, 1), 5)
        c.arc(x + lx * r * .4, y + ly * r * .4, pupil, 0, 2 * math.pi); c.set_source_rgb(*INK); c.fill()
        c.arc(x + lx * r * .4 - pupil * .35, y + ly * r * .4 - pupil * .4, pupil * .32, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill()
    def lid(x, y, w=0.17 * R, curve=0.08 * R, up=False, lw=7):
        c.set_source_rgb(*INK); c.set_line_width(lw)
        k = -curve if up else curve
        c.move_to(x - w, y); c.curve_to(x - w * .3, y + k, x + w * .3, y + k, x + w, y); c.stroke()
    def brow(x, y, tilt, w=0.2 * R, lw=8):
        y = y - TALK.get('brow', 0.0) * R
        c.set_source_rgb(*INK); c.set_line_width(lw)
        c.move_to(x - w, y + tilt); c.curve_to(x - w * 0.3, y + tilt - 4, x + w * 0.3, y - tilt - 4, x + w, y - tilt); c.stroke()
    def blush(alpha=0.25):
        for x in (fx - 0.55 * R * sx, fx + 0.55 * R * sx):
            g = cairo.RadialGradient(x, hy + 0.32 * R, 1, x, hy + 0.32 * R, 0.17 * R)
            g.add_color_stop_rgba(0, 1, 0.45, 0.45, alpha); g.add_color_stop_rgba(1, 1, 0.45, 0.45, 0)
            c.set_source(g); c.arc(x, hy + 0.32 * R, 0.17 * R, 0, 6.3); c.fill()
    L_, Rr = fx - ex_off, fx + ex_off
    if blink > 0.6 and expr not in ('shock', 'shout', 'talk', 'angry', 'disgust', 'tired', 'laugh', 'proud'):
        lid(L_, eyey, up=True); lid(Rr, eyey, up=True)
        c.set_line_width(7); c.move_to(fx - 0.15 * R, hy + 0.42 * R); c.curve_to(fx, hy + 0.48 * R, fx + 0.15 * R, hy + 0.45 * R, fx + 0.22 * R, hy + 0.36 * R); c.stroke()
        return
    if expr == 'smug':
        # heavy drooping lids with lashes, pupils peeking low, raised brow, lopsided smirk
        for i, x in enumerate((L_, Rr)):
            c.set_source_rgb(*INK); c.set_line_width(9)
            c.move_to(x - 0.2 * R, eyey - 0.02 * R); c.curve_to(x - 0.05 * R, eyey - 0.06 * R, x + 0.08 * R, eyey - 0.05 * R, x + 0.21 * R, eyey + 0.01 * R); c.stroke()
            c.set_line_width(5)
            c.move_to(x + 0.2 * R, eyey + 0.0); c.line_to(x + 0.27 * R, eyey - 0.05 * R); c.stroke()      # lash
            c.move_to(x - 0.14 * R, eyey + 0.06 * R); c.curve_to(x - 0.05 * R, eyey + 0.11 * R, x + 0.08 * R, eyey + 0.11 * R, x + 0.15 * R, eyey + 0.06 * R); c.stroke()
            c.arc(x + 0.02 * R, eyey + 0.04 * R, 0.045 * R, 0, 6.3); c.fill()
        c.set_line_width(8)
        c.move_to(L_ - 0.2 * R, eyey - 0.25 * R); c.line_to(L_ + 0.17 * R, eyey - 0.22 * R); c.stroke()
        c.move_to(Rr - 0.18 * R, eyey - 0.3 * R); c.curve_to(Rr - 0.05 * R, eyey - 0.38 * R, Rr + 0.1 * R, eyey - 0.38 * R, Rr + 0.2 * R, eyey - 0.32 * R); c.stroke()
        c.set_line_width(8)
        c.move_to(fx - 0.2 * R, hy + 0.4 * R); c.curve_to(fx - 0.02 * R, hy + 0.52 * R, fx + 0.2 * R, hy + 0.47 * R, fx + 0.3 * R, hy + 0.33 * R); c.stroke()
        c.set_line_width(5); c.move_to(fx + 0.26 * R, hy + 0.41 * R); c.line_to(fx + 0.34 * R, hy + 0.3 * R); c.stroke()
        blush(0.18)
    elif expr == 'bored':
        for x in (L_, Rr):
            c.arc(x, eyey, 0.13 * R, 0, 2 * math.pi); stroke_fill(c, (1, 1, 1), 5)
            c.arc(x + lx * 0.04 * R, eyey + 0.05 * R, 0.065 * R, 0, 2 * math.pi); c.set_source_rgb(*INK); c.fill()
            c.save(); c.arc(x, eyey, 0.13 * R, 0, 2 * math.pi); c.clip()
            c.rectangle(x - 0.2 * R, eyey - 0.2 * R, 0.4 * R, 0.19 * R); c.set_source_rgb(0.85, 0.87, 0.95); c.fill_preserve(); c.restore()
            c.set_source_rgb(*INK); c.set_line_width(7); c.move_to(x - 0.14 * R, eyey - 0.01 * R); c.line_to(x + 0.14 * R, eyey - 0.01 * R); c.stroke()
        c.set_line_width(7); c.move_to(fx - 0.16 * R, hy + 0.42 * R); c.curve_to(fx, hy + 0.39 * R, fx + 0.1 * R, hy + 0.42 * R, fx + 0.17 * R, hy + 0.4 * R); c.stroke()
    elif expr == 'wink':
        eye_open(L_, eyey); lid(Rr, eyey + 0.02 * R, up=True, curve=0.1 * R, lw=8)
        c.move_to(Rr + 0.16 * R, eyey); c.line_to(Rr + 0.25 * R, eyey - 0.04 * R); c.stroke()
        brow(L_, eyey - 0.3 * R, 0.05 * R); brow(Rr, eyey - 0.2 * R, -0.06 * R)
        c.new_path(); c.move_to(fx - 0.26 * R, hy + 0.3 * R); c.curve_to(fx - 0.1 * R, hy + 0.56 * R, fx + 0.18 * R, hy + 0.54 * R, fx + 0.3 * R, hy + 0.26 * R)
        c.curve_to(fx + 0.1 * R, hy + 0.36 * R, fx - 0.1 * R, hy + 0.36 * R, fx - 0.26 * R, hy + 0.3 * R); c.close_path()
        stroke_fill(c, (0.5, 0.06, 0.1), 7)
        blush(0.25)
    elif expr in ('grin', 'happy'):
        if expr == 'grin':
            lid(L_, eyey, up=True, curve=0.13 * R, lw=8); lid(Rr, eyey, up=True, curve=0.13 * R, lw=8)
        else:
            eye_open(L_, eyey); eye_open(Rr, eyey)
        brow(L_, eyey - 0.32 * R, -0.04 * R); brow(Rr, eyey - 0.32 * R, 0.04 * R)
        c.new_path(); c.move_to(fx - 0.38 * R, hy + 0.22 * R)
        c.curve_to(fx - 0.27 * R, hy + 0.7 * R, fx + 0.27 * R, hy + 0.7 * R, fx + 0.38 * R, hy + 0.22 * R)
        c.curve_to(fx + 0.1 * R, hy + 0.27 * R, fx - 0.1 * R, hy + 0.27 * R, fx - 0.38 * R, hy + 0.22 * R)
        c.close_path(); path = c.copy_path(); stroke_fill(c, (0.42, 0.04, 0.08), 7)
        c.save(); c.append_path(path); c.clip()
        c.rectangle(fx - 0.4 * R, hy + 0.15 * R, 0.8 * R, 0.17 * R); c.set_source_rgb(1, 1, 1); c.fill()
        c.arc(fx, hy + 0.66 * R, 0.17 * R, 0, 6.3); c.set_source_rgb(0.95, 0.38, 0.45); c.fill()
        c.restore()
        c.append_path(path); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
        blush(0.3)
    elif expr == 'talk_deadpan':  # lip-sync, unimpressed: heavy half-lidded eyes, one brow up
        for k, x in enumerate((L_, Rr)):
            c.arc(x, eyey, 0.13 * R, 0, 2 * math.pi); stroke_fill(c, (1, 1, 1), 5)
            c.arc(x + lx * 0.04 * R, eyey + 0.03 * R, 0.07 * R, 0, 2 * math.pi); c.set_source_rgb(*INK); c.fill()
            c.new_path(); c.arc(x, eyey, 0.15 * R, math.pi, 2 * math.pi); c.close_path(); stroke_fill(c, SKIN if 'SKIN' in globals() else (1, 1, 1), 5)
        brow(L_, eyey - 0.24 * R, 0.0, lw=9); brow(Rr, eyey - 0.36 * R, -0.08 * R, lw=9)
        draw_viseme(c, fx, hy + 0.45 * R, R, TALK.get('vis', 'X'), max(0.12, min(1.0, TALK.get('mouth', 0.0))))
    elif expr == 'talk_shock':    # lip-sync while freaked out: huge eyes, tiny pupils, brows shot up, sweat
        for x in (L_, Rr):
            c.arc(x, eyey - 0.04 * R, 0.19 * R, 0, 2 * math.pi); stroke_fill(c, (1, 1, 1), 5)
            c.arc(x + lx * 0.05 * R, eyey - 0.04 * R, 0.045 * R, 0, 2 * math.pi); c.set_source_rgb(*INK); c.fill()
        brow(L_, eyey - 0.42 * R, 0.06 * R, lw=10); brow(Rr, eyey - 0.42 * R, -0.06 * R, lw=10)
        draw_viseme(c, fx, hy + 0.45 * R, R, TALK.get('vis', 'X'), max(0.25, min(1.0, TALK.get('mouth', 0.0) * 1.15)))
        c.new_path(); c.move_to(fx + 0.78 * R, hy - 0.35 * R); c.curve_to(fx + 0.9 * R, hy - 0.15 * R, fx + 0.88 * R, hy - 0.05 * R, fx + 0.8 * R, hy - 0.05 * R)
        c.curve_to(fx + 0.72 * R, hy - 0.05 * R, fx + 0.7 * R, hy - 0.15 * R, fx + 0.78 * R, hy - 0.35 * R); c.close_path(); stroke_fill(c, (0.55, 0.85, 1.0), 4)
    elif expr == 'talk':          # lip-sync: P mouth in [0,1], mood angry/neutral
        for x in (L_, Rr):
            c.arc(x, eyey - 0.04 * R, 0.16 * R, 0, 2 * math.pi); stroke_fill(c, (1, 1, 1), 5)
            c.arc(x + lx * 0.05 * R, eyey - 0.04 * R, 0.06 * R, 0, 2 * math.pi); c.set_source_rgb(*INK); c.fill()
        brow(L_, eyey - 0.32 * R, -0.1 * R, lw=10); brow(Rr, eyey - 0.32 * R, 0.1 * R, lw=10)
        draw_viseme(c, fx, hy + 0.45 * R, R, TALK.get('vis', 'X'), max(0.0, min(1.0, TALK.get('mouth', 0.0))))
        c.new_path()
        for k in range(3):          # anger vein
            c.move_to(fx + 0.55 * R, hy - 0.62 * R + k * 6); c.line_to(fx + 0.72 * R, hy - 0.62 * R + k * 6)
        c.set_source_rgb(0.85, 0.1, 0.1); c.set_line_width(5); c.stroke()
    elif expr == 'angry':
        for x in (L_, Rr):
            c.arc(x, eyey, 0.13 * R, 0, 2 * math.pi); stroke_fill(c, (1, 1, 1), 5)
            c.arc(x, eyey + 0.02 * R, 0.06 * R, 0, 2 * math.pi); c.set_source_rgb(*INK); c.fill()
        brow(L_, eyey - 0.24 * R, -0.12 * R, lw=11); brow(Rr, eyey - 0.24 * R, 0.12 * R, lw=11)
        c.rectangle(fx - 0.24 * R, hy + 0.36 * R, 0.48 * R, 0.14 * R); stroke_fill(c, (1, 1, 1), 6)
        c.set_source_rgb(*INK); c.set_line_width(3)
        for k in range(1, 4):
            c.move_to(fx - 0.24 * R + k * 0.12 * R, hy + 0.36 * R); c.line_to(fx - 0.24 * R + k * 0.12 * R, hy + 0.5 * R); c.stroke()
    elif expr == 'disgust':
        c.set_source_rgb(*INK); c.set_line_width(8)
        for x, s_ in ((L_, 1), (Rr, -1)):
            c.move_to(x - 0.15 * R, eyey - 0.04 * R * s_); c.line_to(x + 0.15 * R, eyey + 0.04 * R * s_); c.stroke()
        brow(L_, eyey - 0.24 * R, 0.08 * R); brow(Rr, eyey - 0.24 * R, -0.08 * R)
        c.new_path(); c.move_to(fx - 0.28 * R, hy + 0.45 * R)
        for k in range(1, 7):
            c.line_to(fx - 0.28 * R + k * 0.093 * R, hy + 0.45 * R + (0.05 * R if k % 2 else -0.03 * R))
        c.stroke()
        c.save(); c.translate(fx + 0.05 * R, hy + 0.55 * R); c.scale(0.1 * R, 0.13 * R); c.arc(0, 0, 1, 0, math.pi); c.restore()
        stroke_fill(c, (0.95, 0.4, 0.5), 5)
        g = cairo.LinearGradient(0, hy - R * 0.2, 0, hy + R * 0.9)
        g.add_color_stop_rgba(0, 0.4, 0.75, 0.3, 0.0); g.add_color_stop_rgba(1, 0.4, 0.75, 0.3, 0.3)
        c.set_source(g); c.arc(hx, hy0, R * 0.97, 0, 6.3); c.fill()
    elif expr == 'tired':
        for x in (L_, Rr):
            c.arc(x, eyey + 0.03 * R, 0.13 * R, 0, 2 * math.pi); stroke_fill(c, (1, 1, 1), 5)
            c.arc(x, eyey + 0.08 * R, 0.05 * R, 0, 2 * math.pi); c.set_source_rgb(*INK); c.fill()
            c.save(); c.arc(x, eyey + 0.03 * R, 0.13 * R, 0, 2 * math.pi); c.clip()
            c.rectangle(x - 0.2 * R, eyey - 0.2 * R, 0.4 * R, 0.24 * R); c.set_source_rgb(0.85, 0.87, 0.95); c.fill(); c.restore()
            c.set_source_rgb(*INK); c.set_line_width(7); c.move_to(x - 0.14 * R, eyey + 0.04 * R); c.line_to(x + 0.14 * R, eyey + 0.04 * R); c.stroke()
            c.set_source_rgba(0.45, 0.35, 0.6, 0.7); c.set_line_width(4)
            c.arc(x, eyey + 0.12 * R, 0.13 * R, 0.4, math.pi - 0.4); c.stroke()
        c.save(); c.translate(fx, hy + 0.5 * R); c.scale(0.12 * R, 0.07 * R); c.arc(0, 0, 1, 0, 6.3); c.restore()
        stroke_fill(c, (0.36, 0.03, 0.07), 6)
    elif expr == 'confused':
        eye_open(L_, eyey); eye_open(Rr, eyey, r=0.11 * R)
        brow(L_, eyey - 0.36 * R, 0.1 * R); brow(Rr, eyey - 0.25 * R, 0.0)
        c.arc(fx + 0.06 * R, hy + 0.47 * R, 0.07 * R, 0, 2 * math.pi); stroke_fill(c, (0.36, 0.03, 0.07), 6)
        c.set_source_rgb(*INK); c.set_line_width(6)
        c.move_to(hx + 0.8 * R, hy - 0.9 * R); c.curve_to(hx + 1.05 * R, hy - 1.15 * R, hx + 1.3 * R, hy - 0.85 * R, hx + 1.08 * R, hy - 0.68 * R); c.stroke()
        c.arc(hx + 1.08 * R, hy - 0.5 * R, 5, 0, 6.3); c.fill()
    elif expr == 'laugh':          # eyes squeezed shut, huge open mouth, cheeks up
        for x in (L_, Rr):
            c.set_source_rgb(*INK); c.set_line_width(8)
            c.move_to(x - 0.16 * R, eyey + 0.02 * R); c.line_to(x, eyey - 0.07 * R); c.line_to(x + 0.16 * R, eyey + 0.02 * R); c.stroke()
        brow(L_, eyey - 0.32 * R, -0.05 * R); brow(Rr, eyey - 0.32 * R, 0.05 * R)
        c.new_path(); c.move_to(fx - 0.34 * R, hy + 0.24 * R); c.curve_to(fx - 0.3 * R, hy + 0.78 * R, fx + 0.3 * R, hy + 0.78 * R, fx + 0.34 * R, hy + 0.24 * R); c.close_path()
        path = c.copy_path(); stroke_fill(c, (0.4, 0.03, 0.08), 7)
        c.save(); c.append_path(path); c.clip(); c.rectangle(fx - 0.4 * R, hy + 0.18 * R, 0.8 * R, 0.12 * R); c.set_source_rgb(1, 1, 1); c.fill()
        c.arc(fx, hy + 0.72 * R, 0.18 * R, 0, 6.3); c.set_source_rgb(0.95, 0.38, 0.45); c.fill(); c.restore()
        c.append_path(path); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
        blush(0.4)
    elif expr == 'sly':            # half lids, one brow arched, side smile
        for i_, x in enumerate((L_, Rr)):
            c.arc(x, eyey + 0.02 * R, 0.12 * R, 0, 6.3); stroke_fill(c, (1, 1, 1), 5)
            c.arc(x + 0.05 * R, eyey + 0.04 * R, 0.055 * R, 0, 6.3); c.set_source_rgb(*INK); c.fill()
            c.save(); c.arc(x, eyey + 0.02 * R, 0.12 * R, 0, 6.3); c.clip(); c.rectangle(x - 0.2 * R, eyey - 0.2 * R, 0.4 * R, 0.2 * R); c.set_source_rgb(0.86, 0.88, 0.96); c.fill(); c.restore()
            c.set_source_rgb(*INK); c.set_line_width(7); c.move_to(x - 0.14 * R, eyey); c.line_to(x + 0.14 * R, eyey - 0.02 * R); c.stroke()
        brow(L_, eyey - 0.24 * R, -0.04 * R); brow(Rr, eyey - 0.36 * R, 0.08 * R)
        c.set_line_width(8); c.move_to(fx - 0.1 * R, hy + 0.42 * R); c.curve_to(fx + 0.08 * R, hy + 0.5 * R, fx + 0.22 * R, hy + 0.44 * R, fx + 0.3 * R, hy + 0.3 * R); c.stroke()
        blush(0.15)
    elif expr == 'worried':        # brows up in the middle, wavy mouth
        eye_open(L_, eyey, 0.15 * R, 0.065 * R); eye_open(Rr, eyey, 0.15 * R, 0.065 * R)
        brow(L_, eyey - 0.3 * R, 0.09 * R); brow(Rr, eyey - 0.3 * R, -0.09 * R)
        c.set_source_rgb(*INK); c.set_line_width(7); c.move_to(fx - 0.2 * R, hy + 0.46 * R)
        c.curve_to(fx - 0.1 * R, hy + 0.38 * R, fx - 0.03 * R, hy + 0.52 * R, fx + 0.05 * R, hy + 0.44 * R)
        c.curve_to(fx + 0.12 * R, hy + 0.37 * R, fx + 0.17 * R, hy + 0.5 * R, fx + 0.22 * R, hy + 0.45 * R); c.stroke()
        c.new_path(); sx_ = fx + 0.7 * R; sy_ = hy - 0.3 * R
        c.move_to(sx_, sy_ - 20); c.curve_to(sx_ + 12, sy_, sx_ + 10, sy_ + 12, sx_, sy_ + 12); c.curve_to(sx_ - 10, sy_ + 12, sx_ - 12, sy_, sx_, sy_ - 20)
        stroke_fill(c, (0.6, 0.85, 1.0), 4)
    elif expr == 'eyeroll':        # pupils rolled up, flat unimpressed mouth
        for x in (L_, Rr):
            c.arc(x, eyey, 0.14 * R, 0, 6.3); stroke_fill(c, (1, 1, 1), 5)
            c.arc(x + 0.02 * R, eyey - 0.08 * R, 0.055 * R, 0, 6.3); c.set_source_rgb(*INK); c.fill()
        brow(L_, eyey - 0.34 * R, 0.03 * R); brow(Rr, eyey - 0.34 * R, -0.03 * R)
        c.set_line_width(7); c.move_to(fx - 0.18 * R, hy + 0.44 * R); c.line_to(fx + 0.18 * R, hy + 0.42 * R); c.stroke()
    elif expr == 'proud':          # eyes closed in content arcs, chin-up smile
        for x in (L_, Rr):
            c.set_source_rgb(*INK); c.set_line_width(8); c.arc(x, eyey + 0.05 * R, 0.13 * R, math.pi * 1.1, math.pi * 1.9); c.stroke()
        brow(L_, eyey - 0.32 * R, -0.03 * R); brow(Rr, eyey - 0.32 * R, 0.03 * R)
        c.set_line_width(8); c.arc(fx, hy + 0.3 * R, 0.2 * R, 0.25, math.pi - 0.25); c.stroke()
        blush(0.25)
    elif expr == 'gasp':           # tiny round mouth, huge pupils
        eye_open(L_, eyey - 0.03 * R, 0.17 * R, 0.09 * R); eye_open(Rr, eyey - 0.03 * R, 0.17 * R, 0.09 * R)
        brow(L_, eyey - 0.42 * R, 0.06 * R); brow(Rr, eyey - 0.42 * R, -0.06 * R)
        c.save(); c.translate(fx, hy + 0.47 * R); c.scale(0.09 * R, 0.12 * R); c.arc(0, 0, 1, 0, 6.3); c.restore(); stroke_fill(c, (0.36, 0.03, 0.07), 6)
    elif expr == 'skeptic':        # one eye squinting, crooked mouth
        eye_open(L_, eyey, 0.14 * R, 0.06 * R)
        c.set_source_rgb(*INK); c.set_line_width(8); c.move_to(Rr - 0.15 * R, eyey); c.line_to(Rr + 0.15 * R, eyey - 0.02 * R); c.stroke()
        brow(L_, eyey - 0.36 * R, 0.07 * R); brow(Rr, eyey - 0.2 * R, -0.07 * R)
        c.set_line_width(7); c.move_to(fx - 0.2 * R, hy + 0.48 * R); c.curve_to(fx - 0.05 * R, hy + 0.4 * R, fx + 0.1 * R, hy + 0.46 * R, fx + 0.22 * R, hy + 0.38 * R); c.stroke()
    elif expr == 'pout':           # brows down, pushed-out little mouth
        for x in (L_, Rr):
            c.arc(x, eyey, 0.12 * R, 0, 6.3); stroke_fill(c, (1, 1, 1), 5)
            c.arc(x, eyey + 0.03 * R, 0.055 * R, 0, 6.3); c.set_source_rgb(*INK); c.fill()
        brow(L_, eyey - 0.22 * R, -0.1 * R); brow(Rr, eyey - 0.22 * R, 0.1 * R)
        c.save(); c.translate(fx, hy + 0.47 * R); c.scale(0.12 * R, 0.07 * R); c.arc(0, 0, 1, 0, 6.3); c.restore(); stroke_fill(c, (0.75, 0.25, 0.3), 6)
        blush(0.3)
    elif expr in ('shock', 'shout'):
        for x in (L_, Rr):
            c.arc(x, eyey - 0.05 * R, 0.18 * R, 0, 2 * math.pi); stroke_fill(c, (1, 1, 1), 5)
            c.arc(x + lx * 0.05 * R, eyey - 0.05 * R + ly * .05 * R, 0.05 * R, 0, 2 * math.pi); c.set_source_rgb(*INK); c.fill()
        brow(L_, eyey - 0.4 * R, 0.08 * R if expr == 'shock' else -0.07 * R)
        brow(Rr, eyey - 0.4 * R, -0.08 * R if expr == 'shock' else 0.07 * R)
        mw, mh = (0.2 * R, 0.27 * R) if expr == 'shock' else (0.32 * R, 0.32 * R)
        c.save(); c.translate(fx, hy + 0.44 * R); c.scale(mw, mh); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        path = c.copy_path(); stroke_fill(c, (0.36, 0.03, 0.07), 7)
        c.save(); c.append_path(path); c.clip()
        c.save(); c.translate(fx, hy + 0.44 * R + mh * 0.7); c.scale(mw * 0.7, mh * 0.45); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.95, 0.38, 0.45); c.fill()
        c.rectangle(fx - mw, hy + 0.44 * R - mh, 2 * mw, mh * 0.3); c.set_source_rgb(1, 1, 1); c.fill()
        c.restore(); c.append_path(path); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
        # sweat drop for drama
        c.new_path(); sx_ = fx + 0.72 * R; sy_ = hy - 0.25 * R
        c.move_to(sx_, sy_ - 22); c.curve_to(sx_ + 14, sy_, sx_ + 12, sy_ + 14, sx_, sy_ + 14); c.curve_to(sx_ - 12, sy_ + 14, sx_ - 14, sy_, sx_, sy_ - 22)
        stroke_fill(c, (0.6, 0.85, 1.0), 4)


# ---------------------------------------------------------------- heads / hats
def head(c, hx, hy, R, sx, view, hair=(0.38, 0.2, 0.1)):
    def hp():
        c.save(); c.translate(hx, hy); c.scale(max(0.82, sx), 1); c.arc(0, 0, R, 0, 2 * math.pi); c.restore()
    if hair and view == 'front':      # hair tufts peeking out at the sides under the hat
        for s in (-1, 1):
            c.new_path(); c.move_to(hx + s * R * 0.78, hy - R * 0.45)
            c.curve_to(hx + s * R * 1.12, hy - R * 0.3, hx + s * R * 1.08, hy + R * 0.05, hx + s * R * 0.9, hy + R * 0.12)
            c.line_to(hx + s * R * 0.7, hy - R * 0.2); c.close_path(); stroke_fill(c, hair, 6)
    hp(); set_src(c, (1, 1, 1)); c.fill()
    c.save(); hp(); c.clip()
    if False:
        c.rectangle(hx - R * 1.2, hy - R * 0.4, R * 2.4, R * 1.0); set_src(c, hair); c.fill()
        c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(3)
        for k in range(-5, 6):
            c.move_to(hx + k * R * 0.16, hy - R * 0.35); c.curve_to(hx + k * R * 0.18, hy, hx + k * R * 0.16, hy + R * 0.3, hx + k * R * 0.14 + 4, hy + R * 0.62); c.stroke()
        c.set_source_rgb(1, 1, 1); c.rectangle(hx - R, hy + R * 0.55, R * 2, R * 0.6); c.fill()
    g = cairo.RadialGradient(hx - R * .38, hy - R * .42, R * .1, hx, hy, R * 1.05)
    g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(0.62, 0.86, 0.88, 0.97, 0.1); g.add_color_stop_rgba(1, 0.45, 0.5, 0.75, 0.55)
    c.set_source(g); c.paint()
    cel_shadow(c, hp, -R * 0.22, -R * 0.1, 0.2, (0.42, 0.36, 0.55))
    # rim light on the far edge
    c.set_source_rgba(0.75, 0.88, 1.0, 0.65); c.set_line_width(5)
    c.save(); c.translate(hx, hy); c.scale(max(0.82, sx), 1); c.arc(0, 0, R - 7, 0.15, 1.2); c.restore(); c.stroke()
    c.restore()
    hp(); ink(c, OUT, 0.3)
    if view == 'front':   # ear-ish shading under hat & chin shadow
        c.save(); hp(); c.clip()
        g = cairo.LinearGradient(0, hy + R * 0.6, 0, hy + R); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.2, 0.25, 0.55, 0.3)
        c.set_source(g); c.paint(); c.restore()


def bobble_hat(c, hx, hy, R, sx, pom_off=(0, 0), back=False, tilt=0.0):
    c.save(); c.translate(hx, hy); c.rotate(tilt)
    W_ = R * 1.04 * sx
    def dome():
        c.new_path(); c.move_to(-W_, -R * 0.28)
        c.curve_to(-W_ * 1.04, -R * 1.5, W_ * 1.04, -R * 1.5, W_, -R * 0.28); c.close_path()
    # pompom behind/above
    px, py = pom_off[0], -R * 1.25 + pom_off[1]
    pr = R * 0.36
    c.new_path()
    for i in range(16):
        a = i / 16 * 2 * math.pi
        c.arc(px + math.cos(a) * pr * 0.8, py + math.sin(a) * pr * 0.8, pr * 0.42, 0, 2 * math.pi); c.new_sub_path()
    c.set_source_rgb(*INK); c.set_line_width(14); c.stroke()
    c.new_path()
    for i in range(16):
        a = i / 16 * 2 * math.pi
        c.arc(px + math.cos(a) * pr * 0.8, py + math.sin(a) * pr * 0.8, pr * 0.42, 0, 2 * math.pi); c.new_sub_path()
    c.arc(px, py, pr * 0.9, 0, 6.3)
    c.set_source_rgb(0.97, 0.88, 0.66); c.fill()
    g = cairo.RadialGradient(px - pr * .35, py - pr * .35, 2, px, py, pr * 1.3)
    g.add_color_stop_rgba(0, 1, 1, 0.95, 0.5); g.add_color_stop_rgba(0.6, 1, 1, 1, 0); g.add_color_stop_rgba(1, 0.45, 0.3, 0.15, 0.55)
    c.set_source(g); c.arc(px, py, pr * 1.3, 0, 6.3); c.fill()
    c.set_source_rgba(0.6, 0.42, 0.22, 0.85); c.set_line_width(3)
    for i in range(7):
        a = i * 0.9
        c.arc(px + math.cos(a) * pr * 0.35, py + math.sin(a) * pr * 0.35, pr * 0.28, a, a + 2.2); c.new_sub_path()
    c.stroke()
    # dome with diagonal candy stripes
    dome(); c.save(); c.clip()
    set_src(c, (0.97, 0.9, 0.78)); c.paint()
    c.set_source_rgb(0.82, 0.08, 0.1)
    for k in range(-8, 9):
        x0 = k * R * 0.34
        c.move_to(x0, -R * 1.6); c.line_to(x0 + R * 0.17, -R * 1.6); c.line_to(x0 + R * 0.17 + R * 0.9, 0); c.line_to(x0 + R * 0.9, 0); c.close_path(); c.fill()
    cyl_shade(c, -W_, W_, -R * 1.5, -R * 0.2, 1.1)
    c.restore()
    dome(); ink(c, OUT, 0.3)
    # side knot (folded flap) on the viewer-left like the reference
    if not back:
        kx, ky = -W_ * 0.86, -R * 0.55
        c.new_path(); c.move_to(kx - 6, ky - 30); c.curve_to(kx - 34, ky - 10, kx - 30, ky + 26, kx + 4, ky + 30)
        c.curve_to(kx + 16, ky + 8, kx + 14, ky - 18, kx - 6, ky - 30); c.close_path()
        stroke_fill(c, plaid_pattern(scale=0.5), 7)
        c.set_source_rgba(*INK, 0.8); c.set_line_width(4); c.move_to(kx - 14, ky - 6); c.curve_to(kx - 4, ky + 2, kx - 2, ky + 10, kx - 10, ky + 20); c.stroke()
    # ribbed cuff
    def cuff():
        c.new_path()
        c.move_to(-W_ * 1.06, -R * 0.08); c.curve_to(-W_ * 0.6, R * 0.02, W_ * 0.6, R * 0.02, W_ * 1.06, -R * 0.08)
        c.line_to(W_ * 1.05, -R * 0.5); c.curve_to(W_ * 0.6, -R * 0.58, -W_ * 0.6, -R * 0.58, -W_ * 1.05, -R * 0.5); c.close_path()
    cuff(); c.save(); c.clip(); set_src(c, (0.78, 0.06, 0.08)); c.paint()
    c.set_source_rgba(0.35, 0.0, 0.03, 0.55); c.set_line_width(4)
    for k in range(-14, 15):
        x = k * W_ * 0.075
        c.move_to(x, -R * 0.6); c.line_to(x * 1.02, R * 0.05); c.stroke()
    cyl_shade(c, -W_ * 1.06, W_ * 1.06, -R * 0.55, 0, 1.0)
    c.restore(); cuff(); ink(c, OUT, 0.3)
    if not back:   # little brown button on the cuff
        c.arc(W_ * 0.62, -R * 0.12, R * 0.09, 0, 6.3); stroke_fill(c, (0.45, 0.25, 0.1), 5)
        c.set_source_rgba(1, 1, 1, 0.5); c.arc(W_ * 0.6, -R * 0.15, R * 0.03, 0, 6.3); c.fill()
    c.restore()


def bandana(c, hx, hy, R, sx, color, back=False, tail_swing=0.0):
    pat = dots_pattern(color, (1, 1, 1), 36, 6)
    W_ = R * 1.06 * max(0.82, sx)
    c.save(); c.translate(hx, hy)
    tx = -R * 0.95 * sx if not back else 0
    for k, (a, b) in enumerate(((0.35, 0.5), (0.2, 0.15))):
        c.new_path(); c.move_to(tx, -R * 0.35)
        c.curve_to(tx - R * a, -R * 0.15 + tail_swing * 10, tx - R * (a + 0.12), R * 0.15 + tail_swing * 20, tx - R * b + tail_swing * 8, R * 0.42 + tail_swing * 12)
        c.line_to(tx + R * 0.05 * (k * 2 - 1) + 6, R * 0.05); c.close_path()
        stroke_fill(c, pat, 8)
        c.save(); c.new_path(); c.move_to(tx, -R * 0.35); c.line_to(tx - R * b, R * 0.42); c.line_to(tx + 6, R * 0.05); c.close_path(); c.clip()
        c.set_source_rgba(0, 0, 0.15, 0.25); c.paint(); c.restore()
    def cap():
        c.new_path(); c.move_to(-W_, -R * 0.12)
        c.curve_to(-W_ * 1.06, -R * 1.3, W_ * 1.06, -R * 1.3, W_, -R * 0.12)
        c.curve_to(W_ * 0.5, -R * 0.32, -W_ * 0.5, -R * 0.32, -W_, -R * 0.12); c.close_path()
    cap(); c.save(); c.clip(); set_src(c, pat); c.paint()
    cyl_shade(c, -W_, W_, -R * 1.3, -R * 0.1, 1.0)
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(4)          # cloth folds
    for k in (-0.5, -0.1, 0.35):
        c.move_to(k * W_, -R * 1.0); c.curve_to(k * W_ + 10, -R * 0.7, k * W_ - 6, -R * 0.45, k * W_ + 4, -R * 0.25); c.stroke()
    c.restore(); cap(); ink(c, OUT, 0.3)
    c.arc(tx, -R * 0.32, R * 0.14, 0, 2 * math.pi); stroke_fill(c, pat, 7)
    c.restore()


def parrot(c, x, y, s=1.0, flap=0.0, back=False):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.new_path(); c.move_to(-10, 30); c.line_to(-40, 98); c.line_to(-14, 94); c.line_to(8, 35); c.close_path(); stroke_fill(c, (0.08, 0.45, 0.85), 7)
    c.new_path(); c.move_to(-4, 34); c.line_to(-24, 100); c.line_to(-6, 96); c.close_path(); stroke_fill(c, (0.9, 0.15, 0.1), 5)
    def bod():
        c.save(); c.scale(1, 1.35); c.arc(0, 10, 34, 0, 2 * math.pi); c.restore()
    bod(); set_src(c, (0.2, 0.78, 0.26)); c.fill()
    c.save(); bod(); c.clip(); cyl_shade(c, -36, 36, -40, 60, 0.9); c.restore()
    bod(); ink(c, OUT, 0.3)
    c.save(); c.translate(-8, 20); c.rotate(-0.3 - flap * 0.7); c.scale(1, 1.7); c.arc(0, 0, 18, 0, 2 * math.pi); c.restore()
    stroke_fill(c, (0.06, 0.52, 0.22), 7)
    c.arc(8, -38, 27, 0, 2 * math.pi); stroke_fill(c, (0.22, 0.82, 0.3))
    c.new_path(); c.move_to(-18, -45); c.curve_to(-16, -80, 34, -80, 34, -45); c.curve_to(20, -52, -4, -52, -18, -45); c.close_path()
    stroke_fill(c, dots_pattern((0.88, 0.1, 0.1), (1, 1, 1), 18, 3), 6)
    c.new_path(); c.move_to(-18, -50); c.line_to(-36, -40); c.line_to(-22, -36); c.close_path(); stroke_fill(c, (0.88, 0.1, 0.1), 5)
    if not back:
        c.arc(16, -40, 9, 0, 2 * math.pi); stroke_fill(c, (1, 1, 1), 4)
        c.arc(18, -40, 4.5, 0, 2 * math.pi); c.set_source_rgb(*INK); c.fill()
        c.new_path(); c.move_to(30, -44); c.curve_to(54, -46, 54, -20, 38, -14); c.line_to(30, -26); c.close_path(); stroke_fill(c, (1, 0.72, 0.1), 6)
    c.restore()


def hair_cap(c, hx, hy, R, sx, col, back=False, bald=False):
    """short Roman crop: hair cap with fringe strands (bald=True -> receding, sides only)."""
    c.save(); c.translate(hx, hy)
    W_ = R * 1.03 * sx
    c.new_path()
    if bald:
        for s_ in (-1, 1):
            c.new_path(); c.move_to(s_ * W_, -R * 0.05); c.curve_to(s_ * W_ * 1.05, -R * 0.45, s_ * W_ * 0.8, -R * 0.75, s_ * W_ * 0.55, -R * 0.8)
            c.line_to(s_ * W_ * 0.62, -R * 0.4); c.close_path(); stroke_fill(c, col, 6)
    else:
        c.move_to(-W_, -R * 0.05 if back else -R * 0.25)
        c.curve_to(-W_ * 1.08, -R * 1.25, W_ * 1.08, -R * 1.25, W_, -R * 0.05 if back else -R * 0.25)
        if back:
            c.curve_to(W_ * 0.5, R * 0.35, -W_ * 0.5, R * 0.35, -W_, -R * 0.05)
        else:
            for k in range(7, -1, -1):   # comb-forward fringe (classic Roman)
                x = -W_ + k * (2 * W_ / 7)
                c.line_to(x + W_ / 14, -R * (0.42 + 0.06 * (k % 2)))
        c.close_path(); set_src(c, col); c.fill_preserve(); path = c.copy_path()
        c.save(); c.clip(); cyl_shade(c, -W_, W_, -R * 1.2, -R * 0.2, 0.9)
        c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(3)
        for k in range(-5, 6):
            c.move_to(k * W_ * 0.17, -R * 1.0); c.curve_to(k * W_ * 0.2, -R * 0.75, k * W_ * 0.18 - 4, -R * 0.55, k * W_ * 0.18, -R * 0.4); c.stroke()
        c.restore(); c.append_path(path); ink(c, 8, 0.25)
    c.restore()


def laurel(c, hx, hy, R, sx):
    c.save(); c.translate(hx, hy)
    for s_ in (-1, 1):
        for k in range(7):
            a = math.pi * (0.95 - 0.1 * k) if s_ < 0 else math.pi * (0.05 + 0.1 * k)
            x, y = math.cos(a) * R * 0.98 * sx, -math.sin(a) * R * 0.55 - R * 0.42
            c.save(); c.translate(x, y); c.rotate(-a + s_ * 0.6)
            c.save(); c.scale(R * 0.2, R * 0.08); c.arc(0, 0, 1, 0, 6.3); c.restore()
            stroke_fill(c, (0.35, 0.68, 0.2) if k % 2 else (0.25, 0.55, 0.15), 4)
            c.restore()
    c.restore()


def toga(c, cx, top, bot, bw, sx, view, col, trim):
    """diagonal toga drape over the left shoulder with folds + coloured border."""
    hw = bw / 2 * sx
    c.new_path()
    if view == 'front':
        c.move_to(cx - hw * 1.1, top + 10); c.line_to(cx - hw * 0.25, top - 10)
        c.curve_to(cx + hw * 0.3, top + (bot - top) * 0.35, cx + hw * 0.7, top + (bot - top) * 0.6, cx + hw * 1.2, bot - 20)
        c.line_to(cx + hw * 1.2, bot + 20); c.line_to(cx + hw * 0.3, bot + 20)
        c.curve_to(cx - hw * 0.1, top + (bot - top) * 0.6, cx - hw * 0.5, top + (bot - top) * 0.35, cx - hw * 1.1, top + (bot - top) * 0.25)
    else:
        c.move_to(cx + hw * 1.1, top + 10); c.line_to(cx + hw * 0.25, top - 10)
        c.curve_to(cx - hw * 0.3, top + (bot - top) * 0.4, cx - hw * 0.7, top + (bot - top) * 0.6, cx - hw * 1.2, bot - 20)
        c.line_to(cx - hw * 1.2, bot + 20); c.line_to(cx - hw * 0.3, bot + 20)
        c.curve_to(cx + hw * 0.1, top + (bot - top) * 0.6, cx + hw * 0.5, top + (bot - top) * 0.4, cx + hw * 1.1, top + (bot - top) * 0.25)
    c.close_path(); path = c.copy_path()
    set_src(c, col); c.fill()
    c.save(); c.append_path(path); c.clip()
    c.set_source_rgba(0.1, 0.05, 0.15, 0.28); c.set_line_width(5)
    for k in range(4):                         # folds
        o = k * 18 - 20
        c.move_to(cx - hw * 0.5 + o, top + 20); c.curve_to(cx + o, top + (bot - top) * 0.4, cx + hw * 0.3 + o, top + (bot - top) * 0.6, cx + hw * 0.8 + o, bot)
        c.stroke()
    c.restore()
    c.append_path(path); c.set_source_rgb(*trim); c.set_line_width(14); c.stroke()
    c.append_path(path); ink(c, 7, 0.2)


def sandal(c, x, y, ang, flip=False, sole_view=False):
    c.save(); c.translate(x, y); c.rotate(ang)
    s = -1 if flip else 1
    c.new_path(); c.move_to(-12, -6); c.curve_to(-12, 14, 4 * s + 12 * s, 18, 26 * s, 14); c.line_to(26 * s, 22); c.line_to(-14, 22); c.close_path()
    stroke_fill(c, (1, 1, 1), 6)                       # foot
    c.rectangle(-16 if s > 0 else -30, 20, 46, 7); stroke_fill(c, (0.45, 0.26, 0.1), 4)   # sole
    c.set_source_rgb(0.45, 0.26, 0.1); c.set_line_width(5)
    for k in range(3):
        c.move_to(-12, -2 + k * 7); c.line_to(12 * s + 4, 6 + k * 6); c.stroke()
    c.restore()


def bucket(c, x, y, tilt=0.0, liquid=0.7, s=1.0, stream=0.0):
    """wooden bucket held at its rim (hand at x,y). tilt in radians; stream>0 draws a pee stream."""
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s)
    c.new_path(); c.move_to(-44, 10); c.line_to(44, 10); c.line_to(36, 100); c.line_to(-36, 100); c.close_path()
    path = c.copy_path(); set_src(c, (0.62, 0.38, 0.16)); c.fill()
    c.save(); c.append_path(path); c.clip()
    c.set_source_rgba(0.35, 0.18, 0.06, 0.6); c.set_line_width(3)
    for k in range(-4, 5):
        c.move_to(k * 10, 10); c.line_to(k * 8.5, 100); c.stroke()
    cyl_shade(c, -44, 44, 10, 100, 0.9, warm=True); c.restore()
    for yy in (30, 80):
        c.rectangle(-44 + (yy - 10) * 0.09, yy - 4, 88 - (yy - 10) * 0.18, 9); stroke_fill(c, (0.35, 0.36, 0.4), 4)
    c.append_path(path); ink(c, 7, 0.2)
    c.save(); c.translate(0, 10); c.scale(44, 9); c.arc(0, 0, 1, 0, 6.3); c.restore()
    stroke_fill(c, (0.98, 0.82, 0.2) if liquid > 0 else (0.3, 0.18, 0.08), 6)
    c.set_source_rgb(*INK); c.set_line_width(5); c.arc(0, 10, 48, math.pi * 1.1, math.pi * 1.9); c.stroke()   # handle
    c.restore()
    if stream > 0:   # stream falls from the rim lip in screen space
        lipx = x + math.cos(tilt) * 44 * s - math.sin(tilt) * 10 * s
        lipy = y + math.sin(tilt) * 44 * s + math.cos(tilt) * 10 * s
        c.new_path(); c.move_to(lipx - 6, lipy)
        c.curve_to(lipx + 30, lipy + 40, lipx + 30, lipy + 160 * stream, lipx + 18, lipy + 420 * stream)
        c.line_to(lipx + 2, lipy + 420 * stream)
        c.curve_to(lipx + 12, lipy + 160 * stream, lipx + 6, lipy + 50, lipx - 6, lipy)
        stroke_fill(c, (1.0, 0.85, 0.15), 5)
        c.set_source_rgba(1, 1, 0.8, 0.8); c.set_line_width(3); c.move_to(lipx + 8, lipy + 30); c.curve_to(lipx + 20, lipy + 90, lipx + 18, lipy + 200 * stream, lipx + 14, lipy + 380 * stream); c.stroke()


def coin(c, x, y, r=16, spin=0.0):
    c.save(); c.translate(x, y); c.scale(max(0.15, abs(math.cos(spin))), 1)
    c.arc(0, 0, r, 0, 6.3); stroke_fill(c, (1.0, 0.78, 0.15), 4)
    c.arc(0, 0, r * 0.6, 0, 6.3); c.set_source_rgba(0.6, 0.4, 0.05, 0.8); c.set_line_width(2.5); c.stroke()
    c.set_source_rgba(1, 1, 0.9, 0.9); c.arc(-r * 0.35, -r * 0.35, r * 0.2, 0, 6.3); c.fill()
    c.restore()


# ---------------------------------------------------------------- body
def body(c, P, cx, top, bot, bw, sx, view, outfit):
    def bp():
        bean(c, cx, top, bot, bw, sx)
    bp(); set_src(c, outfit['body']); c.fill()
    det = outfit.get('details', [])
    fdx = P.get('face_dx', 0) * 40
    c.save(); bp(); c.clip()
    if 'vest' in det:
        if view == 'front':
            for s in (-1, 1):
                c.new_path(); c.move_to(cx + s * bw * 0.62 * sx, top - 10); c.line_to(cx + s * bw * 0.12 * sx + fdx, top + 20)
                c.line_to(cx + s * bw * 0.2 * sx + fdx, bot - 62); c.line_to(cx + s * bw * 0.62 * sx, bot - 50); c.close_path()
                stroke_fill(c, (0.48, 0.27, 0.11), 8)
                c.set_source_rgba(1, 0.9, 0.7, 0.6); c.set_line_width(3); c.set_dash([8, 6])
                c.move_to(cx + s * bw * 0.16 * sx + fdx, top + 30); c.line_to(cx + s * bw * 0.23 * sx + fdx, bot - 70); c.stroke(); c.set_dash([])
        else:
            c.rectangle(cx - bw, top - 10, bw * 2, bot - top - 50); stroke_fill(c, (0.48, 0.27, 0.11), 8)
    if 'hem' in det:
        c.rectangle(cx - bw, bot - 26, bw * 2, 30); stroke_fill(c, outfit.get('trim', (0.6, 0.15, 0.1)), 5)
    if 'belt' in det:
        by = bot - 0.32 * (bot - top)
        c.rectangle(cx - bw, by - 14, bw * 2, 28); stroke_fill(c, (0.18, 0.1, 0.06), 7)
        if view == 'front':
            if outfit.get('ring'):
                c.arc(cx + fdx, by, 26, 0, 2 * math.pi); stroke_fill(c, (1.0, 0.78, 0.18), 7)
                c.arc(cx + fdx, by, 14, 0, 2 * math.pi); stroke_fill(c, (0.18, 0.1, 0.06), 5)
                c.set_source_rgba(1, 1, 0.85, 0.8); c.arc(cx + fdx - 9, by - 10, 5, 0, 6.3); c.fill()
            else:
                c.rectangle(cx + fdx - 18, by - 16, 36, 32); stroke_fill(c, (1.0, 0.78, 0.2), 6)
                c.rectangle(cx + fdx - 8, by - 7, 16, 14); stroke_fill(c, (0.18, 0.1, 0.06), 4)
    if 'pockets' in det and view == 'front':
        for s in (-1, 1):
            px = cx + s * bw * 0.25 * sx + fdx * 0.5 - 30; py = bot - 0.22 * (bot - top)
            c.rectangle(px, py, 60, 46); set_src(c, outfit['body']); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
            c.set_source_rgba(1, 0.9, 0.75, 0.8); c.set_line_width(2.5); c.set_dash([6, 5])
            c.rectangle(px + 6, py + 6, 48, 34); c.stroke(); c.set_dash([])
            c.new_path(); c.move_to(px - 2, py); c.line_to(px + 62, py); c.line_to(px + 56, py + 16); c.line_to(px + 4, py + 16); c.close_path()
            stroke_fill(c, outfit['body'], 5)
            c.arc(px + 30, py + 12, 5, 0, 6.3); stroke_fill(c, (1.0, 0.78, 0.2), 3)
    if 'buttons' in det and view == 'front':
        for k in range(4):
            yy = top + 0.3 * (bot - top) + k * 0.12 * (bot - top)
            c.save(); c.translate(cx + fdx, yy); c.scale(1.45, 0.75); c.arc(0, 0, 9, 0, 2 * math.pi); c.restore()
            stroke_fill(c, outfit.get('button', (1.0, 0.75, 0.2)), 4)
            c.set_source_rgba(1, 1, 0.9, 0.85); c.arc(cx + fdx - 4, yy - 2, 2.5, 0, 6.3); c.fill()
    if 'seam' in det and view == 'back':
        c.set_source_rgba(*INK, 0.75); c.set_line_width(5)
        c.move_to(cx, top + 0.5 * (bot - top)); c.line_to(cx, bot - 4); c.stroke()
        c.set_source_rgba(1, 0.9, 0.75, 0.6); c.set_line_width(2.5); c.set_dash([6, 5])
        c.move_to(cx - bw * 0.45, top + 0.42 * (bot - top)); c.curve_to(cx - bw * 0.2, top + 0.45 * (bot - top), cx + bw * 0.2, top + 0.45 * (bot - top), cx + bw * 0.45, top + 0.42 * (bot - top)); c.stroke(); c.set_dash([])
    # fabric folds
    c.set_source_rgba(0.05, 0.0, 0.1, 0.35); c.set_line_width(4)
    for s in (-1, 1):
        x = cx + s * bw * 0.36 * sx
        c.move_to(x, bot - 0.42 * (bot - top)); c.curve_to(x + s * 10, bot - 0.3 * (bot - top), x - s * 4, bot - 0.18 * (bot - top), x + s * 6, bot - 0.05 * (bot - top)); c.stroke()
    cyl_shade(c, cx - bw / 2 * sx, cx + bw / 2 * sx, top, bot, outfit.get('shade', 1.0))
    cel_shadow(c, bp, -bw * 0.1, -6, 0.22 * outfit.get('shade', 1.0))
    # ambient occlusion from the head + collar
    g = cairo.RadialGradient(cx, top - 10, 5, cx, top, bw * 0.55)
    g.add_color_stop_rgba(0, 0.05, 0, 0.12, 0.5); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g); c.paint()
    if 'collar' in det:
        def col():
            c.new_path(); c.move_to(cx - bw * 0.5 * sx, top + 6)
            c.curve_to(cx - bw * 0.32 * sx, top + 92, cx + bw * 0.32 * sx, top + 92, cx + bw * 0.5 * sx, top + 6)
            c.line_to(cx + bw * 0.42 * sx, top - 14); c.line_to(cx - bw * 0.42 * sx, top - 14); c.close_path()
        col(); set_src(c, (0.97, 0.9, 0.76)); c.fill()
        c.save(); col(); c.clip()
        c.set_source_rgba(0.62, 0.48, 0.32, 0.7); c.set_line_width(2.5)
        for k in range(26):
            xx = cx - bw * 0.48 * sx + k * bw * 0.038 * sx
            c.move_to(xx, top - 8); c.curve_to(xx + 3, top + 10, xx - 2, top + 25, xx + 2, top + 44); c.stroke()
        cyl_shade(c, cx - bw * 0.5 * sx, cx + bw * 0.5 * sx, top - 14, top + 70, 0.8, warm=True)
        c.restore()
        col(); ink(c, 7, 0.25)
        if view == 'front':     # zip
            c.set_source_rgb(*INK); c.set_line_width(4); c.move_to(cx + fdx, top + 10); c.line_to(cx + fdx, top + 58); c.stroke()
            c.set_source_rgb(0.75, 0.6, 0.3); c.rectangle(cx + fdx - 4, top + 14, 8, 12); c.fill()
    c.restore()
    # rim light on the shadow edge
    c.save(); bp(); c.clip()
    c.save(); c.translate(6, 0); bean(c, cx, top, bot, bw, sx); c.restore()
    c.set_source_rgba(0.6, 0.78, 1.0, 0.35); c.set_line_width(7); c.stroke()
    c.restore()
    bp(); ink(c, OUT, 0.35)
    if 'toga' in det:
        c.save(); bp(); c.clip(); toga(c, cx, top, bot, bw, sx, view, outfit.get('toga_col', (0.97, 0.95, 0.9)), outfit.get('trim', (0.55, 0.1, 0.5))); c.restore()
        bp(); ink(c, OUT, 0.35)
        if view == 'front' and outfit.get('brooch'):
            c.arc(cx - bw * 0.2 * sx, top + 22, 13, 0, 6.3); stroke_fill(c, (1.0, 0.78, 0.15), 5)


# ---------------------------------------------------------------- main
def draw_character(c, P):
    cx = P['cx'] + P.get('hip_dx', 0.0); ground = P['ground']; R = P['R']
    sx = max(0.28, P.get('sx', 1.0)); view = P.get('view', 'front')
    leg_len = P['leg_len']; bh = P['body_h']; bw = P['body_w']
    bob = P.get('bob', 0.0); lean = P.get('lean', 0.0)
    hip_y = ground - leg_len * 0.96 + bob
    if P.get('sit'): hip_y = ground - 40 + bob
    bot = hip_y + 22; top = bot - bh
    outfit = P['outfit']
    legs = P.get('legs', [(0, 0), (0, 0)])
    lifts = P.get('leg_lift', [0, 0])
    arms = P.get('arms', [(10, 0), (-10, 0)])
    # contact shadow on the ground
    if not P.get('no_contact'):
        g = cairo.RadialGradient(P['cx'], ground + 8, 4, P['cx'], ground + 8, bw * 0.7)
        g.add_color_stop_rgba(0, 0.05, 0.05, 0.2, 0.35); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.save(); c.translate(P['cx'], ground + 8); c.scale(1, 0.18); c.translate(-P['cx'], -(ground + 8))
        c.set_source(g); c.arc(P['cx'], ground + 8, bw * 0.7, 0, 6.3); c.fill(); c.restore()
    c.save()
    c.translate(cx, hip_y); c.rotate(lean); c.translate(-cx, -hip_y)
    hipx = 0.2 * bw * sx
    if P.get('sit'):
        for i, s_ in enumerate((-1, 1)):
            hx0 = cx + s_ * 0.22 * bw
            kx, ky = cx + s_ * (0.62 * bw + P['sit'] * 10), hip_y - 70
            fx, fy = cx + s_ * 0.18 * bw, ground - 10
            soft_limb(c, hx0, hip_y, kx, ky, fx, fy, LIMB_W * 1.08)
            shoe(c, fx, fy, s_ < 0, (0.45, 0.26, 0.12))
        legs = []
    for i, (a, b) in enumerate(legs):
        s = 1 if i == 0 else -1
        x = cx - s * hipx if view == 'front' else cx + s * hipx
        # legs plant on the ground: undo body bob for the feet
        leg(c, x, hip_y, a, b, leg_len + (-bob if lifts[i] < 0.05 else 0) * 0.0, outfit.get('boot', (0.42, 0.24, 0.12)), view,
            lifts[i], flip=(s < 0) == (view == 'front'))
    shoulder_y = top + 0.22 * bh
    shx = 0.44 * bw * sx
    hands = {}
    P['_hands'] = hands
    P['_hands'] = hands
    def do_arms(which=(0, 1)):
        for i in which:
            a, b = arms[i]
            s = 1 if i == 0 else -1
            x = cx - s * shx if view == 'front' else cx + s * shx
            ss = -s if view == 'front' else s
            l1, l2 = 0.36 * bh, 0.34 * bh
            tgt = P.get('ik', {}).get(i)
            outw = 1 if x > cx else -1
            if tgt is not None:
                ty_l = c.device_to_user(*tgt)[1]
                k = max(0.0, min(1.0, (shoulder_y + 20 - ty_l) / 160.0))
            else:
                k = max(0.0, min(1.0, (abs(a) - 80) / 90.0))
            sy = shoulder_y - 16 * k; x = x + outw * 7 * k          # shoulder rises + rolls out as the arm lifts
            if k > 0.05:
                c.save(); c.arc(x - outw * 4, sy + 6, 10 + 6 * k, 0, 6.3); c.set_source_rgb(*INK); c.fill(); c.restore()
            if tgt is not None:
                tx, ty = c.device_to_user(*tgt)
                dx, dy = tx - x, ty - sy
                d = max(1e-3, min(l1 + l2 - 0.5, math.hypot(dx, dy)))
                th = math.atan2(dx, dy)
                al = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
                best = None
                for sg in (1, -1):                                    # elbow bends outward/down, never backwards
                    a1 = th + sg * al
                    ex, ey = x + math.sin(a1) * l1, sy + math.cos(a1) * l1
                    score = (ex - cx) * outw + 0.3 * (ey - sy)
                    if best is None or score > best[0]: best = (score, a1, ex, ey)
                _, a1, ex, ey = best
                a2_ = math.atan2(tx - ex, ty - ey)
                hands[i] = arm(c, x, sy, math.degrees(a1), l1, math.degrees(a2_ - a1), l2)
                P.setdefault('_hands_dev', {})[i] = c.user_to_device(*hands[i])
            else:
                b = max(-160.0, min(8.0, b))
                hands[i] = arm(c, x, sy, a * ss, l1, b * ss, l2)
            P.setdefault('_hands_dev', {})[i] = c.user_to_device(*hands[i])
            if P.get('prop') and P['prop'][0] == i:
                P['prop'][1](c, *hands[i])
            for pr in P.get('props', []):
                if pr[0] == i: pr[1](c, *hands[i])
        P['_hands'] = hands
    layer = P.get('arms_layer', 'front')
    if layer == 'behind_body':
        do_arms()
    body(c, P, cx, top, bot, bw, sx, view, outfit)
    if layer == 'behind_head':
        do_arms()
    hx = cx + P.get('head_dx', 0.0)
    hy = top - R * 0.78 + P.get('head_lag', 0.0)
    c.save(); c.translate(hx, hy); c.rotate(P.get('head_tilt', 0.0)); c.translate(-hx, -hy)
    hat = outfit.get('hat')
    head(c, hx, hy, R, sx, view, outfit.get('hair', (0.38, 0.2, 0.1) if hat == 'bobble' else None))
    if view == 'front' and P.get('expr'):
        draw_face(c, hx, hy, R, P['expr'], P.get('face_dx', 0.0), P.get('blink', 0), P.get('look', (0, 0)), sx)
    if hat == 'bobble':
        bobble_hat(c, hx, hy, R, max(0.82, sx), P.get('pom_off', (0, 0)), view == 'back')
    elif hat == 'hair':
        hair_cap(c, hx, hy, R, max(0.82, sx), outfit.get('hair_col', (0.25, 0.14, 0.07)), view == 'back')
    elif hat == 'laurel':
        hair_cap(c, hx, hy, R, max(0.82, sx), outfit.get('hair_col', (0.55, 0.55, 0.58)), view == 'back', bald=True)
        laurel(c, hx, hy, R, max(0.82, sx))
    elif hat == 'headband':
        hair_cap(c, hx, hy, R, max(0.82, sx), outfit.get('hair_col', (0.2, 0.12, 0.06)), view == 'back')
        c.save(); c.translate(hx, hy); c.new_path()
        c.move_to(-R * 1.0, -R * 0.42); c.curve_to(-R * 0.4, -R * 0.52, R * 0.4, -R * 0.52, R * 1.0, -R * 0.42)
        c.line_to(R * 0.98, -R * 0.28); c.curve_to(R * 0.4, -R * 0.38, -R * 0.4, -R * 0.38, -R * 0.98, -R * 0.28); c.close_path()
        stroke_fill(c, outfit.get('band_col', (0.85, 0.2, 0.15)), 6); c.restore()
    elif hat == 'bandana':
        bandana(c, hx, hy, R, max(0.82, sx), outfit['bandana'], view == 'back', P.get('tail_swing', 0.0))
    if outfit.get('parrot'):
        parrot(c, hx + 10, hy - R * 1.25, 0.95, P.get('flap', 0.0), view == 'back')
    c.restore()
    if layer == 'front':
        do_arms()
    c.restore()


def render_png(path, P, W=512, H=1024):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    draw_character(c, P)
    s.write_to_png(path)
