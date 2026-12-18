"""Character actions written for V3 on top of the kept Worker rig: pounding, sweat-wiping, crouch work,
walking paths, basket carrying, rope hauling, signalling, seated lever work."""
import bpy, math, random
from mathutils import Vector
import config as C
from .util import key, sphere, cyl, empty, coll, mat
from .characters import Worker, HIP_Z
from . import fx
from .kit import M

R = random.Random(9)


def fwd(deg):
    a = math.radians(deg); return Vector((math.sin(a), -math.cos(a), 0))


def right(deg):
    a = math.radians(deg); return Vector((math.cos(a), math.sin(a), 0))


def _eval(f):
    bpy.context.scene.frame_set(f); bpy.context.view_layer.update()


def _pose(w, lean=None, hips_loc=None):
    """Cheap pose evaluation for IK: set the hips directly instead of re-evaluating the whole scene's animation."""
    if lean is not None: w.hips.rotation_euler = (math.radians(lean), 0, 0)
    if hips_loc is not None: w.hips.location = hips_loc
    bpy.context.view_layer.update()


def worker(name, pos, facing, c, **k):
    k.setdefault("skin", R.randint(0, 5)); k.setdefault("width", R.uniform(0.95, 1.2))
    k.setdefault("beard", R.random() < 0.35)
    return Worker(name, pos, facing_deg=facing, c=c, **k)


def pound(w, pos, facing, hits, c, freeze=None, dust_col="#CDB0A2", reach=0.75, ball_r=0.17, pre=1):
    """Lift a dolerite ball overhead and slam it down in front on every hit frame (squash on impact),
    with layered dust + chips. Stops (holding the ball low) at `freeze`."""
    ball = sphere(f"{w.name}_ball", (ball_r, ball_r, ball_r), (0, 0, 0), M()["dolerite"], coll_=c, outline=0.012, seg=18, rings=10)
    base = Vector(pos); F = fwd(facing); Rt = right(facing) * 0.19
    hit = base + F * reach + Vector((0, 0, ball_r + 0.02))
    over = base - F * 0.12 + Vector((0, 0, 2.3))
    low = base + F * 0.35 + Vector((0, 0, 0.95))
    seq = [(pre, low, 1.0, 18, (-14, 10, 20, 6))]
    for I in hits:
        if freeze and I > freeze: break
        seq += [(I - 13, over, 1.0, -4, (-6, 6, 10, 4)), (I - 9, over + Vector((0, 0, 0.07)), 1.0, -6, (-6, 6, 10, 4)),
                (I, hit, 0.72, 34, (-22, 16, 34, 10)), (I + 3, hit + Vector((0, 0, 0.06)), 1.12, 30, (-22, 16, 34, 10)),
                (I + 8, low, 1.0, 20, (-14, 10, 20, 6))]
    for f, p, sq, lean, lg in seq:
        interp = "LINEAR" if sq == 1.0 and lean == -6 else "BEZIER"
        key(ball, "location", f, p, interp)
        key(ball, "scale", f, (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq), interp)
        key(w.hips, "rotation_euler", f, (math.radians(lean), 0, 0), interp)
        w.legs(f, l=lg[0], r=lg[1], kl=lg[2], kr=lg[3], interp=interp)
        _pose(w, lean)
        w.ik("L", p + Rt, f, pole=(0.8, 0.2, -1), interp=interp)
        w.ik("R", p - Rt, f, pole=(0.8, 0.2, -1), interp=interp)
    for n, I in enumerate(hits):
        if freeze and I > freeze: break
        fx.dust(f"{w.name}_d{n}", hit - Vector((0, 0, ball_r)), I, c, n=7, spread=0.7, size=0.13, rise=0.45, col=dust_col)
        fx.chips(f"{w.name}_k{n}", hit - Vector((0, 0, ball_r * 0.8)), I, c, n=5, speed=0.05)
    return ball


def wipe_sweat(w, frames, side="R"):
    """Back of the hand across the brow, then back down."""
    for f in frames:
        _eval(f + 6)
        h = w.head.matrix_world.translation
        F = (w.head.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
        s = 1 if side == "L" else -1
        Rv = (w.head.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
        w.arm_rest(side, f, -10, 10, -20)
        w.ik(side, h + F * 0.27 + Rv * 0.12 * s + Vector((0, 0, 0.1)), f + 7, pole=(0.5, 0.0, -1))
        w.ik(side, h + F * 0.27 - Rv * 0.12 * s + Vector((0, 0, 0.12)), f + 14, pole=(0.5, 0.0, -1))
        w.arm_rest(side, f + 24, -10, 10, -20)
        w.head_look(f + 7, tilt=-8, turn=6 * s); w.head_look(f + 20, tilt=4, turn=0)


def breathe(w, f0, f1, period=34, amp=0.012, base=HIP_Z):
    i = 0
    for f in range(f0, f1 + period, period // 2):
        key(w.hips, "location", f, (0, 0, base + (amp if i % 2 else 0)))
        i += 1


def crouch(w, f, depth=0.22):
    key(w.hips, "location", f, (0, 0, HIP_Z - depth))
    w.legs(f, l=-55, r=-40, kl=95, kr=75)


def walk_path(w, pts, f0, f1, period=26, stride=22, swing=True):
    """Walk through world points pts between f0 and f1, turning to face each leg."""
    pts = [Vector(p) for p in pts]
    L = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]
    tot = sum(L) or 1.0
    f = f0
    key(w.root, "location", f0, pts[0], "LINEAR")
    for i, l in enumerate(L):
        d = pts[i + 1] - pts[i]
        yaw = math.degrees(math.atan2(d.x, -d.y))
        key(w.root, "rotation_euler", int(f), (0, 0, math.radians(yaw)), "CONSTANT")
        f += (f1 - f0) * l / tot
        key(w.root, "location", int(f), pts[i + 1], "LINEAR")
    w.walk(f0, f1, period=period, stride=stride)
    if not swing: return
    w.arm_rest("L", f0, -12, 6, -25); w.arm_rest("R", f0, 12, 6, -25)
    for k, ff in enumerate(range(f0, f1, period // 2)):   # arm swing
        s = 1 if k % 2 else -1
        w.arm_rest("L", ff, 14 * s, 6, -25); w.arm_rest("R", ff, -14 * s, 6, -25)


def loop_walk(w, a_, b_, c, f0=1, f1=None, speed=1.1, carry=None):
    """Back-and-forth walk between two points for the whole film (optionally carrying a basket on the head)."""
    f1 = f1 or C.FRAME_END + 30
    a_, b_ = Vector(a_), Vector(b_)
    leg = max(30, int((b_ - a_).length / speed * C.FPS))
    f = f0; i = 0
    while f < f1:
        p, q = (a_, b_) if i % 2 == 0 else (b_, a_)
        walk_path(w, [p, q], f, f + leg, swing=not carry)
        f += leg; i += 1
    if carry:
        b = cyl(f"{w.name}_load", 0.25, 0.2, 0.28, (0, 0, 0.42), M()["reed"], parent=w.head, coll_=c, outline=0.012, seg=12)
        sphere(f"{w.name}_loadfill", (0.21, 0.21, 0.07), (0, 0, 0.57), M()["chip"], parent=w.head, coll_=c, seg=8, rings=5)
        for side in ("L", "R"):    # both hands up steadying the load
            w.arm_rest(side, f0, -165, 22, -95)


def haul(w, f0, f1, period=40, hand_pts=None):
    """Rope pull: lean back and forward with both hands on the rope line."""
    i = 0
    for f in range(f0, f1 + period, period // 2):
        back = i % 2 == 0
        key(w.hips, "rotation_euler", f, (math.radians(-18 if back else 8), 0, 0))
        w.legs(f, l=-25 if back else -10, r=20 if back else 5, kl=20, kr=10)
        if hand_pts:
            _pose(w, -18 if back else 8)
            a_, b_ = hand_pts
            w.ik("L", a_ if back else a_.lerp(b_, 0.5), f, pole=(0.6, 0.3, -1))
            w.ik("R", a_.lerp(b_, 0.25) if back else b_, f, pole=(0.6, 0.3, -1))
        i += 1


def signal(w, f0, f1, period=30, side="R"):
    """Raised arm waving (site banksman / overseer)."""
    for k, f in enumerate(range(f0, f1, period // 2)):
        w.arm_rest(side, f, -150, 25 if k % 2 else 5, -20)
        w.head_look(f, tilt=-10, turn=5 if k % 2 else -5)
