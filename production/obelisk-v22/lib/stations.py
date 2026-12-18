"""Story set-pieces for the 40 s Short:
  saw_station()  - toothless copper saw + quartz sand grinding a granite block (beats 5-8, 10)
  pounder()      - worker smashing a rough granite block with a dolerite ball (beat 9)
  stack_site()   - time-lapse step pyramid whose blocks drop + lock into place (beat 3)
  counter()      - frame handler that ticks the 2,300,000 counter overlay
"""
import bpy, math, random
from mathutils import Vector
import config as C
from .util import mat, emit_mat, stone_mat, box, sphere, cyl, between, empty, coll, key
from .characters import Worker, FA

R = random.Random(23)
OP = C.OUTLINE["prop"]

def _granite():
    return bpy.data.materials.get("Granite")

def _copper():
    return mat("Copper", C.PAL["copper"], rough=0.3, metal=0.7, var=0.12, scale=12)

def _dust(name, p, f, c, n=4, spread=0.25, size=0.08, rise=0.25, col="#E9CFA3"):
    m = mat("Dust", col, rough=1, var=0.0, emit=0.15)
    chip = mat("DustChip", "#7E5E54", var=0.2)
    for k in range(n):   # flying rock chips: short ballistic arcs
        ch = box(f"{name}_chip{k}", (size * 0.5, size * 0.4, size * 0.3), p, chip, coll_=c)
        key(ch, "scale", f - 1, (0, 0, 0), "CONSTANT"); key(ch, "scale", f, (1, 1, 1), "CONSTANT")
        a = R.uniform(0, 6.283); v = Vector((math.cos(a) * spread * 0.12, math.sin(a) * spread * 0.12, R.uniform(0.05, 0.12)))
        q = p.copy()
        for j in range(9):
            key(ch, "location", f + j, q.copy(), "LINEAR"); q += v; v.z -= 0.03
            if q.z < p.z - 0.1: q.z = p.z - 0.1; v *= 0.3
        key(ch, "scale", f + 12, (0, 0, 0), "CONSTANT")
    n = n * 2
    for k in range(n):
        sz = size * R.uniform(0.45, 1.15)
        d = sphere(f"{name}_{k}", (sz, sz, sz * 0.75), p + Vector((R.uniform(-.05, .05), R.uniform(-.05, .05), 0)),
                   m, coll_=c, seg=10, rings=6)
        key(d, "scale", f - 1, (0, 0, 0), "CONSTANT")
        key(d, "scale", f, (0.5, 0.5, 0.4), "BEZIER")
        key(d, "scale", f + 9, (1.8, 1.8, 1.3), "BEZIER")
        key(d, "scale", f + R.randint(13, 20), (0, 0, 0), "CONSTANT")
        key(d, "location", f, d.location.copy(), "BEZIER")
        a = R.uniform(0, 6.283)
        key(d, "location", f + 15, d.location + Vector((math.cos(a) * spread, math.sin(a) * spread, rise)), "BEZIER")

# ------------------------------------------------------------------ saw station
def saw_station():
    c = coll("Set_Saw")
    sx, sy = C.SAW_POS
    top = 1.1
    fine = stone_mat("GraniteFine", [(0.36, "#5E4B48"), (0.44, C.PAL["granite"]), (0.66, "#B39490"), (0.78, "#EADCD5")],
                     scale=55.0, cracks=2.2, violet=0.42)
    blk = box("SawBlock", (2.2, 1.4, top), (sx, sy, top / 2), fine, bevel=0.06,
              outline=C.OUTLINE["big"] * 0.6, coll_=c)
    # groove that deepens as the sand grinds
    dark = mat("Groove", "#2A2120", var=0.0)
    groove = box("SawGroove", (1.5, 0.035, 1.0), (sx, sy, top), dark, coll_=c)
    key(groove, "scale", 1, (1, 1, 0.03), "CONSTANT")
    key(groove, "scale", C.SAND_POUR[0], (1, 1, 0.03), "LINEAR")
    key(groove, "scale", C.FRAME_END, (1, 1, 0.22), "LINEAR")
    # toothless copper blade + wooden handles
    rig = empty("SawRig", (sx, sy, top + 0.08), coll_=c)
    patina = mat("SawCopper", C.PAL["copper"], rough=0.35, metal=0.65, scale=9,
                 ramp=[(0.3, "#7A3A1C"), (0.55, "#C0662F"), (0.8, "#E59A5E")])
    blade = box("SawBlade", (1.8, 0.006, 0.12), (0, 0, 0.02), patina, parent=rig, bevel=0.002,
                outline=0.004, coll_=c)
    edge = mat("SawEdge", "#FFD0A0", rough=0.2, metal=0.8, var=0.0, emit=0.35)
    box("SawEdgeShine", (1.78, 0.008, 0.012), (0, 0, -0.04), edge, parent=rig, coll_=c)
    wood = mat("Wood", C.PAL["wood"])
    for s in (-1, 1):
        cyl(f"SawHandle{s}", 0.03, 0.03, 0.34, (s * 0.98, 0, 0.02), wood, parent=rig, rot=(90, 0, 0),
            outline=0.006, coll_=c)
    # lifted for the 'zero teeth' reveal, lowered into the groove, then stroking
    lift = Vector((sx, sy, top + 0.45)); rest = Vector((sx, sy, top + 0.08))
    f_low = C.SAW_LOWER
    key(rig, "location", 1, lift, "BEZIER")
    key(rig, "rotation_euler", 1, (0, math.radians(-6), 0), "BEZIER")
    key(rig, "rotation_euler", f_low - 30, (0, math.radians(4), 0), "BEZIER")
    key(rig, "location", f_low - 8, lift, "BEZIER")
    key(rig, "location", f_low, rest, "BEZIER")
    key(rig, "rotation_euler", f_low, (0, 0, 0), "BEZIER")
    strokes = list(range(f_low + 4, C.FRAME_END + 1, C.STROKE))
    for i, f in enumerate(strokes):
        dx = 0.24 if i % 2 else -0.24
        key(rig, "location", f, rest + Vector((dx, 0, 0)), "BEZIER")
    # two sawyers + the sand pourer
    a = Worker("SawyerA", (sx - 1.55, sy + 0.05, 0), facing_deg=90, skin=0, kilt="#F3EBDD", gear="band",
               gear_col="#C8432F", brows="angry", mouth="grit", lean=10, c=c)
    b = Worker("SawyerB", (sx + 1.55, sy - 0.05, 0), facing_deg=-90, skin=2, kilt="#EDE3CF", gear="hair",
               brows="raised", mouth="open", lean=10, extras=("bracelet",), c=c)
    for w in (a, b):
        w.legs(1, l=-14, r=10, kl=14, kr=6)
    scene = bpy.context.scene
    keyframes = sorted(set([1, f_low - 30, f_low - 8, f_low] + strokes + list(range(1, f_low, 24))))
    for f in keyframes:
        scene.frame_set(f)
        bpy.context.view_layer.update()
        for w, s in ((a, -1), (b, 1)):
            h = rig.matrix_world @ Vector((s * 0.98, 0, 0.02))
            w.ik("L", h + Vector((0, 0.09, 0)), f, pole=(0.7, 0.3, -1))
            w.ik("R", h + Vector((0, -0.09, 0)), f, pole=(0.7, 0.3, -1))
    for w in (a, b):
        for i, f in enumerate(range(1, C.FRAME_END + 1, 24)):
            key(w.hips, "rotation_euler", f, (math.radians(10 + (4 if i % 2 else 0)), 0, 0))
            w.head_look(f, tilt=18 + (4 if i % 2 else 0), turn=(6 if (i // 2) % 2 else -6))
    pourer(c, sx, sy, top)
    grind_fx(c, sx, sy, top, strokes)
    return rig

def pourer(c, sx, sy, top):
    p = Worker("SandPourer", (sx + 0.25, sy + 1.0, 0), facing_deg=6, skin=3, kilt="#F3EBDD", gear="hair",
               gear_col="#000000", brows="raised", mouth="flat", lean=28, c=c)
    p.legs(1, l=-10, r=8, kl=10, kr=4)
    jar = sphere("SandJar", (0.15, 0.15, 0.19), (0, 0, 0), mat("Clay", "#B5623A", var=0.12, scale=8), coll_=c,
                 outline=OP)
    f0, f1 = C.SAND_POUR
    mouth_hi = Vector((sx + 0.12, sy + 0.30, top + 0.55))
    key(jar, "location", 1, mouth_hi + Vector((0.1, 0.3, -0.35)), "BEZIER")
    key(jar, "location", f0 - 20, mouth_hi + Vector((0.1, 0.3, -0.35)), "BEZIER")
    key(jar, "location", f0 - 4, mouth_hi, "BEZIER")
    key(jar, "rotation_euler", f0 - 4, (math.radians(20), 0, 0), "BEZIER")
    key(jar, "rotation_euler", f0 + 6, (math.radians(95), 0, 0), "BEZIER")
    key(jar, "rotation_euler", f1, (math.radians(110), 0, 0), "BEZIER")
    key(jar, "rotation_euler", f1 + 14, (math.radians(10), 0, 0), "BEZIER")
    key(jar, "location", f1 + 20, mouth_hi + Vector((0.1, 0.3, -0.35)), "BEZIER")
    scene = bpy.context.scene
    for f in (1, f0 - 20, f0 - 4, f0 + 6, f1, f1 + 14, f1 + 20, C.FRAME_END):
        scene.frame_set(f); bpy.context.view_layer.update()
        jp = jar.matrix_world.to_translation()
        p.ik("L", jp + Vector((0.14, 0, 0)), f, pole=(0.8, 0, -1))
        p.ik("R", jp + Vector((-0.14, 0, 0)), f, pole=(0.8, 0, -1))
    p.idle(1, C.FRAME_END, period=60)
    from .util import hide_outside
    for ob in list(bpy.data.objects):     # he is only on set for his pour shot
        if ob.name.startswith("SandPourer") or ob.name == "SandJar":
            hide_outside(ob, *C.SAND_SHOT)
    # quartz grains: falling stream that piles along the groove and glints
    quartz = emit_mat("Quartz", "#FFF4DA", 2.2, haze=True)
    pile = mat("SandPile", "#E7C48A", var=0.15, scale=40, emit=0.1)
    mound = sphere("SandMound", (0.55, 0.12, 0.05), (sx, sy + 0.12, top), pile, coll_=c, seg=16, rings=8)
    key(mound, "scale", 1, (0.05, 0.05, 0.05), "CONSTANT")
    key(mound, "scale", f0 + 4, (0.05, 0.05, 0.05), "BEZIER")
    key(mound, "scale", f1, (1, 1, 1), "BEZIER")
    for k in range(110):
        g = sphere(f"Grain{k}", (0.011, 0.011, 0.011), mouth_hi, quartz, coll_=c, seg=6, rings=4)
        t0 = f0 + 4 + int(k * (f1 - f0 - 10) / 110)
        land = Vector((sx + R.uniform(-0.5, 0.5), sy + R.uniform(-0.05, 0.12), top + 0.012))
        start = mouth_hi + Vector((R.uniform(-0.02, 0.02), R.uniform(-0.04, 0.0), -0.12))
        key(g, "scale", t0 - 1, (0, 0, 0), "CONSTANT")
        key(g, "scale", t0, (1, 1, 1), "LINEAR")
        key(g, "location", t0, start, "LINEAR")
        key(g, "location", t0 + 10, land, "LINEAR")
        if k % 3:   # most grains stay and sparkle on the block (flicker by scale pulses)
            for j, f in enumerate(range(t0 + 14, C.FRAME_END, 18)):
                key(g, "scale", f, (1.4, 1.4, 1.4) if (j + k) % 2 else (0.7, 0.7, 0.7), "BEZIER")
        else:
            key(g, "scale", t0 + 12, (0, 0, 0), "CONSTANT")

def grind_fx(c, sx, sy, top, strokes):
    """Each sanded stroke spits granite dust + grains from the groove ends."""
    m = mat("GraniteDust", "#CDB3AA", rough=1, var=0.0, emit=0.12)
    after = [f for f in strokes if f > C.SAND_POUR[0] + 10]
    for i, f in enumerate(after):
        side = 1 if i % 2 else -1
        p = Vector((sx + side * 0.78, sy, top + 0.03))
        _dust(f"Grind{i}", p, f, c, n=2, spread=0.12, size=0.018, rise=0.08, col="#CDB3AA")
        for k in range(4):
            s = sphere(f"GrindGrain{i}_{k}", (0.008, 0.008, 0.008), p, m, coll_=c, seg=5, rings=3)
            v = Vector((side * R.uniform(0.01, 0.025), R.uniform(-0.01, 0.01), R.uniform(0.008, 0.02)))
            key(s, "scale", f - 1, (0, 0, 0), "CONSTANT")
            q = p.copy()
            for j in range(0, 10, 2):
                key(s, "location", f + j, q.copy(), "LINEAR"); key(s, "scale", f + j, (1, 1, 1), "LINEAR")
                q += v * 2; v.z -= 0.006
            key(s, "scale", f + 10, (0, 0, 0), "CONSTANT")

# ------------------------------------------------------------------ pounder
def pounder():
    c = coll("Set_Pounder")
    bx, by = C.POUND_POS
    rough = stone_mat("RoughGranite", [(0.32, "#5A4643"), (0.45, "#9C7F7A"), (0.7, "#C2A5A0")], scale=40,
                      cracks=1.6, violet=0.45)
    box("PoundBlock", (1.9, 1.6, 1.25), (bx, by, 0.625), rough, bevel=0.12, outline=C.OUTLINE["big"] * 0.6,
        coll_=c, rot=(0, 0, 8))
    for k in range(7):   # knobbly unfinished lumps on top
        s = R.uniform(0.18, 0.32)
        sphere(f"Lump{k}", (s, s * 0.9, s * 0.5), (bx + R.uniform(-0.6, 0.6), by + R.uniform(-0.5, 0.5), 1.25),
               rough, coll_=c, seg=10, rings=6, outline=0.012)
    dol = stone_mat("Dolerite", [(0.3, "#1E2226"), (0.6, "#3B4147"), (0.85, "#5C646B")], scale=18, violet=0.3)
    w = Worker("Pounder", (bx - 0.05, by - 1.45, 0), facing_deg=180, skin=4, kilt="#EDE3CF", gear="band",
               gear_col="#F2B33D", brows="angry", mouth="grit", width=1.2, beard=True, c=c)
    w.legs(1, l=-16, r=12, kl=18, kr=6)
    ball = sphere("DoleriteBall", (0.19, 0.19, 0.19), (0, 0, 0), dol, coll_=c, outline=OP, seg=20, rings=12)
    hit = Vector((bx - 0.05, by - 0.45, 1.25 + 0.19))
    over = Vector((bx - 0.05, by - 1.25, 2.45))
    low = Vector((bx - 0.05, by - 1.0, 1.15))
    seq = [(1, low, 1), (C.POUND_HITS[0] - 26, low, 1)]
    for I in C.POUND_HITS:
        seq += [(I - 14, over, 1), (I - 10, over + Vector((0, -0.05, 0.08)), 1), (I, hit, 0.82), (I + 3, hit + Vector((0, -0.08, 0.12)), 1.06),
                (I + 6, hit + Vector((0, -0.12, 0.2)), 1)]
    seq.append((C.FRAME_END, low, 1))
    scene = bpy.context.scene
    for f, p, sq in seq:
        interp = "LINEAR" if any(f == I - 10 for I in C.POUND_HITS) else "BEZIER"
        key(ball, "location", f, p, interp)
        key(ball, "scale", f, (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq), interp)
        lean = 2 if p is over or (p - over).length < 0.2 else 22
        key(w.hips, "rotation_euler", f, (math.radians(lean), 0, 0), interp)
        scene.frame_set(f); bpy.context.view_layer.update()
        w.ik("L", p + Vector((-0.2, -0.04, 0)), f, pole=(0.8, 0.2, -1), interp=interp)
        w.ik("R", p + Vector((0.2, -0.04, 0)), f, pole=(0.8, 0.2, -1), interp=interp)
    spark = emit_mat("Spark", "#FFD27A", 12.0)
    chip = mat("ChipDark", C.PAL["granite_dark"], var=0.0)
    for n, I in enumerate(C.POUND_HITS):
        _dust(f"PoundDust{n}", hit + Vector((0, 0, -0.15)), I, c, n=7, spread=0.6, size=0.12, rise=0.35)
        for k in range(10):
            o = hit + Vector((0, 0, -0.15))
            ch = box(f"PoundChip{n}_{k}", (0.04, 0.035, 0.03), o, chip, coll_=c)
            v = Vector((R.uniform(-0.06, 0.06), R.uniform(-0.07, 0.02), R.uniform(0.03, 0.08)))
            key(ch, "scale", I - 1, (0, 0, 0), "CONSTANT")
            q = o.copy()
            for j in range(0, 16, 2):
                if q.z < 0.03: q.z = 0.03; v = Vector((0, 0, 0))
                key(ch, "location", I + j, q.copy(), "LINEAR"); key(ch, "scale", I + j, (1, 1, 1), "LINEAR")
                key(ch, "rotation_euler", I + j, (j * 0.5, j * 0.3, 0), "LINEAR")
                q += v * 2; v.z -= 0.02
            key(ch, "scale", I + 26, (0, 0, 0), "CONSTANT")

# ------------------------------------------------------------------ stack site
def stack_site():
    """Time-lapse: a step pyramid builds itself block by block (drop, squash, settle, dust)."""
    c = coll("Set_Stack")
    cx, cy = C.STACK_POS
    lb = bpy.data.materials.get("LimeBlock")
    bs, bh = 2.0, 1.2
    order = []
    for t, n in enumerate((5, 4, 3, 2, 1)):
        off = (n - 1) * bs / 2
        for i in range(n):
            for j in range(n):
                order.append((t, cx - off + i * bs, cy - off + j * bs, bh * t + bh / 2))
    f0, f1 = C.STACK_RANGE
    pre = 18          # bottom-tier blocks already laid before the beat starts
    step = (f1 - f0) / max(1, len(order) - pre)
    for k, (t, x, y, z) in enumerate(order):
        b = box(f"StackBlk{k}", (bs * 0.97, bs * 0.97, bh * 0.97), (x, y, z), lb, bevel=0.05,
                outline=OP * 1.5, coll_=c, rot=(0, 0, R.uniform(-1.5, 1.5)))
        if k < pre:
            continue
        land = int(f0 + (k - pre) * step)
        key(b, "scale", 1, (0, 0, 0), "CONSTANT")          # hidden until its drop starts
        key(b, "scale", land - 8, (0, 0, 0), "CONSTANT")
        key(b, "scale", land - 7, (1, 1, 1), "LINEAR")
        key(b, "location", 1, (x, y, z + 7), "CONSTANT")
        key(b, "location", land - 7, (x, y, z + 7), "LINEAR")
        key(b, "location", land, (x, y, z), "BEZIER")
        key(b, "scale", land - 1, (0.92, 0.92, 1.12), "BEZIER")
        key(b, "scale", land, (1.12, 1.12, 0.8), "BEZIER")
        key(b, "scale", land + 3, (0.97, 0.97, 1.05), "BEZIER")
        key(b, "scale", land + 6, (1, 1, 1), "BEZIER")
        _dust(f"StackDust{k}", Vector((x, y, z - bh / 2 + 0.1)), land, c, n=3, spread=1.2, size=0.35, rise=0.6)
    # small crew + scaffold poles around it
    for i, (dx, dy, fd) in enumerate(((-6.5, -2, -60), (6.5, 1.5, 70), (-1, -6.8, 5))):
        w = Worker(f"StackCrew{i}", (cx + dx, cy + dy, 0), facing_deg=fd, skin=i + 2, gear=("cap", "hair", "band")[i],
                   gear_col=("#F2B33D", "#000000", "#C8432F")[i], brows="neutral", mouth="open", lean=8, c=c)
        w.arm_rest("L", 1, fwd_deg=-60, out_deg=20, bend_deg=-30)
        w.arm_rest("R", 1, fwd_deg=-20, out_deg=10, bend_deg=-20)
        w.idle(1, C.FRAME_END, period=40)
    wood = mat("Wood", C.PAL["wood"])
    for k in range(6):
        a = k * 1.047
        between(f"StackPole{k}", (cx + math.cos(a) * 7, cy + math.sin(a) * 7, 0),
                (cx + math.cos(a) * 6.2, cy + math.sin(a) * 6.2, 7.5), 0.07, wood, c, 0.02)

# ------------------------------------------------------------------ counter
def _tick(scene, depsgraph=None):
    f0, f1, target = C.COUNTER
    t = max(0.0, min(1.0, (scene.frame_current - f0) / (f1 - f0)))
    t = 1 - (1 - t) ** 3
    txt = f"{int(target * t):,}"
    for ob in bpy.data.objects:
        if ob.type == "FONT" and ob.name.startswith(C.COUNTER_OBJ):
            ob.data.body = txt

def counter():
    if not C.COUNTER:
        return
    for h in list(bpy.app.handlers.frame_change_pre):
        if getattr(h, "__name__", "") == "_tick":
            bpy.app.handlers.frame_change_pre.remove(h)
    bpy.app.handlers.frame_change_pre.append(_tick)

def build():
    saw_station(); pounder(); stack_site(); counter()
