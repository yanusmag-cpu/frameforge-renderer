"""Impact effects: layered dust (rolling ground puffs + rising wisps), ballistic rock chips, sparks, sweat drops."""
import math, random
from mathutils import Vector
from .util import mat, emit_mat, sphere, box, key, coll

R = random.Random(5)


def _pop(ob, f, life):
    key(ob, "scale", f - 1, (0, 0, 0), "CONSTANT")
    key(ob, "scale", f, (1, 1, 1), "CONSTANT")
    key(ob, "scale", f + life, (0, 0, 0), "CONSTANT")


def dust(name, p, f, c=None, n=8, spread=0.8, size=0.16, rise=0.5, col="#D8B9A6"):
    """Layered dust: a flat ring of rolling puffs that grow and drift outwards, plus a few slower rising wisps.
    Puffs are flattened, vary in size and die at different times, so they read as a cloud, not a ball cluster."""
    c = c or coll("FX")
    p = Vector(p)
    lo = mat(f"DustLo{col}", col, rough=1, var=0.08, scale=3, emit=0.12)
    hi = mat(f"DustHi{col}", col, rough=1, var=0.05, scale=2, emit=0.22)
    for k in range(n):
        a = 2 * math.pi * k / n + R.uniform(-0.3, 0.3)
        r = size * R.uniform(0.6, 1.3)
        d = sphere(f"{name}_lo{k}", (r, r, r * 0.5), p, lo, coll_=c, seg=10, rings=6)
        life = R.randint(16, 26)
        key(d, "scale", f - 1, (0, 0, 0), "CONSTANT")
        key(d, "scale", f, (0.4, 0.4, 0.4), "BEZIER")
        key(d, "scale", f + life // 2, (2.2, 2.2, 1.6), "BEZIER")
        key(d, "scale", f + life, (0, 0, 0), "BEZIER")
        key(d, "location", f, p.copy(), "BEZIER")
        key(d, "location", f + life, p + Vector((math.cos(a) * spread, math.sin(a) * spread, rise * 0.25)), "BEZIER")
    for k in range(max(2, n // 3)):
        r = size * R.uniform(0.5, 0.9)
        d = sphere(f"{name}_hi{k}", (r, r, r * 0.8), p, hi, coll_=c, seg=10, rings=6)
        life = R.randint(24, 34)
        key(d, "scale", f + 1, (0, 0, 0), "CONSTANT")
        key(d, "scale", f + 2, (0.5, 0.5, 0.5), "BEZIER")
        key(d, "scale", f + life // 2, (1.6, 1.6, 1.6), "BEZIER")
        key(d, "scale", f + life, (0, 0, 0), "BEZIER")
        key(d, "location", f + 2, p.copy(), "BEZIER")
        key(d, "location", f + life, p + Vector((R.uniform(-.3, .3) * spread, R.uniform(-.3, .3) * spread, rise)), "BEZIER")


def chips(name, p, f, c=None, n=8, speed=0.08, size=0.05, col="#8C6A62"):
    """Small angular chips on short ballistic arcs that bounce once and settle."""
    c = c or coll("FX")
    m = mat(f"Chip{col}", col, var=0.2, scale=8)
    p = Vector(p)
    for k in range(n):
        s = size * R.uniform(0.5, 1.2)
        ch = box(f"{name}_c{k}", (s, s * 0.8, s * 0.6), p, m, coll_=c, rot=(R.uniform(0, 90), R.uniform(0, 90), 0))
        a = R.uniform(0, 2 * math.pi)
        v = Vector((math.cos(a) * speed, math.sin(a) * speed, R.uniform(0.05, 0.11)))
        q = p.copy(); floor = p.z - 0.02
        key(ch, "scale", f - 1, (0, 0, 0), "CONSTANT"); key(ch, "scale", f, (1, 1, 1), "CONSTANT")
        for j in range(12):
            key(ch, "location", f + j, q.copy(), "LINEAR")
            key(ch, "rotation_euler", f + j, (j * 0.6, j * 0.4, 0), "LINEAR")
            q += v; v.z -= 0.025
            if q.z < floor:
                q.z = floor; v = Vector((v.x * 0.4, v.y * 0.4, abs(v.z) * 0.3))
        key(ch, "scale", f + 40, (1, 1, 1), "CONSTANT"); key(ch, "scale", f + 41, (0, 0, 0), "CONSTANT")


def sparks(name, p, f, c=None, n=26, speed=0.35):
    c = c or coll("FX")
    m = emit_mat("Spark", "#FFD27A", 14.0)
    p = Vector(p)
    for k in range(n):
        sp = sphere(f"{name}_s{k}", (0.035, 0.035, 0.14), p, m, coll_=c, seg=6, rings=4)
        v = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-0.3, 1))).normalized() * speed * R.uniform(0.5, 1.2)
        q = p.copy()
        key(sp, "scale", f - 1, (0, 0, 0), "CONSTANT")
        for j in range(12):
            key(sp, "location", f + j, q.copy(), "LINEAR")
            key(sp, "scale", f + j, (1, 1, max(0.2, 1 - j / 12)), "LINEAR")
            q += v; v.z -= 0.05
        key(sp, "scale", f + 12, (0, 0, 0), "CONSTANT")


def sweat(name, head, f0, f1, c=None, every=40, off=(0.12, -0.17, 0.12)):
    """Drops that bead on the temple and run down the cheek, again and again (parented to the head)."""
    c = c or coll("FX")
    m = mat("Sweat", "#BFE6FF", rough=0.05, spec=1.0, emit=0.3, var=0.0)
    k = 0
    for f in range(f0, f1, every):
        d = sphere(f"{name}_sw{k}", (0.018, 0.016, 0.026), off, m, parent=head, coll_=c, seg=8, rings=6)
        key(d, "scale", f - 1, (0, 0, 0), "CONSTANT"); key(d, "scale", f, (1, 1, 1), "BEZIER")
        key(d, "location", f, off, "BEZIER")
        key(d, "location", f + 22, (off[0] + 0.01, off[1] + 0.01, off[2] - 0.16), "BEZIER")
        key(d, "scale", f + 23, (0, 0, 0), "CONSTANT")
        k += 1
