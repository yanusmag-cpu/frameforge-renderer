"""Who is in the scene and what they do: chiseler (hero), foreman, lever man,
basket carrier, hauling convoy + water pourer, strike FX and floating dust."""
import bpy, math, random
from mathutils import Vector, Euler
import config as C
from .util import mat, emit_mat, box, sphere, cyl, between, empty, coll, key, hexc
from .characters import Worker, HIP_Z, FA

R = random.Random(11)
OP = C.OUTLINE["prop"]

def copper():
    return mat("Copper", C.PAL["copper"], rough=0.35, metal=0.6, var=0.12, scale=12)

# ---------------------------------------------------------------- hero
def chiseler():
    c = coll("Hero_Chiseler")
    a = math.radians(C.CHISEL_ANGLE_DEG)
    cdir = Vector((0, math.cos(a), -math.sin(a)))
    tip = Vector(C.CHISEL_TIP)
    butt = tip - cdir * C.CHISEL_LEN
    grip = butt + cdir * 0.27

    w = Worker("Chiseler", (butt.x + 0.16, butt.y - 0.60, -0.025), facing_deg=180, skin=1,
               kilt="#F3EBDD", gear="band", gear_col="#C8432F", brows="angry", mouth="grit",
               width=1.1, extras=("apron", "bracelet"), lean=12, c=c)
    w.legs(1, l=-18, r=12, kl=20, kr=8)
    w.head_look(1, tilt=10)

    # chisel: body + bendable copper tip
    ch = between("Chisel", butt, tip - cdir * 0.07, 0.024, copper(), coll_=c, outline=OP / 2)
    sphere("ChiselButt", (0.032, 0.032, 0.02), butt, copper(), coll_=c, outline=OP / 2,
           rot=(math.degrees(-a) + 90, 0, 0))
    hinge = empty("ChiselHinge", tip - cdir * 0.07, coll_=c)
    hinge.rotation_mode = "QUATERNION"
    hinge.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(cdir)
    cyl("ChiselTip", 0.022, 0.006, 0.075, (0, 0, 0.037), copper(), parent=hinge, coll_=c, outline=OP / 2)
    bend = empty("ChiselBend", (0, 0, 0), hinge, c)
    for o in list(hinge.children):
        if o.name == "ChiselTip": o.parent = bend
    ang = 0.0
    key(bend, "rotation_euler", 1, (0, 0, 0), "CONSTANT")
    for fb, deg in C.BENDS:
        key(bend, "rotation_euler", fb - 1, (math.radians(ang), 0, 0), "LINEAR")
        key(bend, "rotation_euler", fb + 1, (math.radians(deg), 0, 0), "CONSTANT")
        ang = deg

    # mallet: club along the forearm, beyond the fist
    wood = mat("Wood", C.PAL["wood"])
    el = w.el["L"]   # hammer hand = camera side in shot B
    cyl("MalletHandle", 0.024, 0.024, 0.18, (0, 0, -FA - 0.07), wood, parent=el, coll_=c, outline=OP / 2)
    cyl("MalletHead", 0.06, 0.10, 0.22, (0, 0, -FA - 0.25), mat("MalletWood", "#D49A5B", var=0.15, scale=8),
        parent=el, coll_=c, outline=OP / 2)
    reach = 0.34   # hand point -> mallet striking end

    scene = bpy.context.scene
    hit = butt - cdir * 0.02
    def pose(frame, kind, interp):
        lean = dict(cocked=6, raised=8, impact=18, rebound=15)[kind]
        key(w.hips, "rotation_euler", frame, (math.radians(lean), 0, 0), interp)
        key(w.head, "rotation_euler", frame, (math.radians(16 if kind == "impact" else 8), 0, 0), interp)
        scene.frame_set(frame)
        sh = w.shoulder_frame("L").to_translation()
        if kind == "impact":
            f = (hit - sh).normalized()
            for _ in range(6):
                t = hit - f * reach
                f = w.ik("L", t, frame, pole=(0.5, 0.6, -0.6), interp=interp)
        elif kind == "rebound":
            w.ik("L", hit - cdir * 0.05 + Vector((0.02, -0.18, 0.12)) - (hit - sh).normalized() * reach, frame,
                 pole=(0.5, 0.6, -0.6), interp=interp)
        else:
            up = 0.44 if kind == "cocked" else 0.36
            w.ik("L", sh + Vector((-0.08, -0.10 if kind == "cocked" else 0.02, up)), frame,
                 pole=(0.6, 0.4, -0.4), interp=interp)
        w.ik("R", grip, frame, pole=(0.6, 0.2, -1), interp="BEZIER")

    first = C.STRIKE_FRAMES[0]
    pose(1, "raised", "BEZIER")
    pose(first - 6, "cocked", "LINEAR")
    for i, I in enumerate(C.STRIKE_FRAMES):
        pose(I, "impact", "BEZIER")
        pose(I + 2, "rebound", "BEZIER")
        if i + 1 < len(C.STRIKE_FRAMES):
            pose(I + 8, "raised", "BEZIER")
            pose(I + 10, "cocked", "LINEAR")
        else:      # done striking: lower the mallet and breathe
            w.arm_rest("L", I + 16, fwd_deg=-20, out_deg=10, bend_deg=-40)
            w.idle(I + 16, C.FRAME_END)
    strike_fx(tip, cdir)
    return w, tip

def strike_fx(tip, cdir):
    """Sparks + granite chips + dust puff on every impact, and a tiny scratch."""
    c = coll("FX")
    spark = emit_mat("Spark", "#FFD27A", 12.0)
    chipm = mat("ChipDark", C.PAL["granite_dark"], var=0.0)
    dust = mat("Dust", "#E9CFA3", rough=1, var=0.0, emit=0.15)
    g = Vector((0, 0, -0.012))
    for n, I in enumerate(C.STRIKE_FRAMES):
        o = tip + Vector((0, -0.01, 0))
        for k in range(9):
            v = Vector((R.uniform(-0.05, 0.05), R.uniform(-0.07, -0.02), R.uniform(0.0, 0.06)))
            sp = sphere(f"Spark{n}_{k}", (0.006, 0.006, 0.03), o, spark, coll_=c, seg=6, rings=4)
            sp.rotation_mode = "QUATERNION"
            sp.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(v.normalized())
            key(sp, "scale", I - 1, (0, 0, 0), "CONSTANT")
            p = o.copy(); vv = v.copy()
            for f in range(0, 8):
                key(sp, "location", I + f, p.copy(), "LINEAR")
                key(sp, "scale", I + f, (1, 1, 1) if f < 5 else (0.5, 0.5, 0.5), "LINEAR")
                p += vv; vv += g
            key(sp, "scale", I + 8, (0, 0, 0), "CONSTANT")
        for k in range(4):
            v = Vector((R.uniform(-0.035, 0.035), R.uniform(-0.05, -0.02), R.uniform(0.0, 0.04)))
            s = R.uniform(0.012, 0.022)
            ch = box(f"Chip{n}_{k}", (s, s, s), o, chipm, coll_=c)
            key(ch, "scale", I - 1, (0, 0, 0), "CONSTANT")
            p = o.copy(); vv = v.copy()
            for f in range(0, 14, 2):
                if p.z < 0.02: p.z = 0.02; vv = Vector((0, 0, 0))
                key(ch, "location", I + f, p.copy(), "LINEAR")
                key(ch, "rotation_euler", I + f, (f * 0.6, f * 0.4, 0), "LINEAR")
                key(ch, "scale", I + f, (1, 1, 1), "LINEAR")
                p += vv * 2; vv += g * 2
            key(ch, "scale", I + 14, (0, 0, 0), "CONSTANT")
        for k in range(3):
            d = sphere(f"Dust{n}_{k}", (0.05, 0.05, 0.05), o + Vector((R.uniform(-0.04, 0.04), -0.03, 0)), dust,
                       coll_=c, seg=10, rings=6)
            key(d, "scale", I - 1, (0, 0, 0), "CONSTANT")
            key(d, "scale", I, (0.4, 0.4, 0.4), "BEZIER")
            key(d, "scale", I + 10, (1.6, 1.6, 1.4), "BEZIER")
            key(d, "scale", I + 15, (0, 0, 0), "CONSTANT")
            key(d, "location", I, d.location.copy(), "BEZIER")
            key(d, "location", I + 14, d.location + Vector((R.uniform(-0.1, 0.1), -0.12, 0.1)), "BEZIER")
    flash = emit_mat("Flash", "#FFF3C4", 8.0)
    for n, I in enumerate(C.STRIKE_FRAMES):
        st = cyl(f"Flash{n}", 0.11, 0.0, 0.005, tip + Vector((0, -0.03, 0.0)), flash, seg=8, smooth=False,
                 coll_=c, rot=(90, 0, n * 17))
        key(st, "scale", I - 1, (0, 0, 0), "CONSTANT")
        key(st, "scale", I, (1.0, 1.0, 1.0), "LINEAR")
        key(st, "scale", I + 2, (1.6, 1.6, 1.0), "LINEAR")
        key(st, "scale", I + 3, (0, 0, 0), "CONSTANT")
    sc = box("Scratch", (0.07, 0.008, 0.012), tip + Vector((0, -0.002, 0.004)), chipm, coll_=c)
    key(sc, "scale", 1, (0.3, 1, 1), "CONSTANT")
    key(sc, "scale", C.STRIKE_FRAMES[-1], (1.0, 1, 1), "BEZIER")

# ---------------------------------------------------------------- crew
def foreman():
    c = coll("Crew")
    top = C.BLOCK_LIFT + C.BLOCK_SIZE[2]
    w = Worker("Foreman", (0.55, -2.35, top), facing_deg=-12, skin=2, kilt="#E9DCC2", gear="stripe",
               gear_col="#2E6FB5", brows="skeptic", mouth="open", beard=True, width=1.15,
               extras=("sash",), c=c)
    w.legs(1, l=-6, r=8, kl=6, kr=4)
    w.arm_rest("L", 1, fwd_deg=-10, out_deg=35, bend_deg=-95)   # hand on hip
    for f, dz in [(f, (0.0, 0.08, -0.02, 0.06)[(f // 30) % 4]) for f in range(1, C.FRAME_END + 1, 30)]:
        bpy.context.scene.frame_set(f)
        sh = w.shoulder_frame("R").to_translation()
        w.ik("R", sh + Vector((-0.25, -0.5, -0.12 + dz)), f, pole=(0.4, 0.3, -1))
        w.head_look(f, tilt=14 + dz * 40, turn=8)
    return w

def lever_man():
    c = coll("Crew")
    sx = C.BLOCK_SIZE[0]
    w = Worker("LeverMan", (sx / 2 + 2.95, 3.7, 0), facing_deg=-80, skin=4, kilt="#F3EBDD", gear="hair",
               brows="angry", mouth="grit", width=1.0, lean=28, c=c)
    w.legs(1, l=-24, r=16, kl=26, kr=6)
    end = Vector((sx / 2 + 2.4, 3.4, 1.55))
    for f, push in [(f, 0.05 * ((f // 30) % 2)) for f in range(1, C.FRAME_END + 1, 30)]:
        key(w.hips, "rotation_euler", f, (math.radians(26 + push * 120), 0, 0))
        bpy.context.scene.frame_set(f)
        for side, dx in (("L", -0.12), ("R", 0.12)):
            w.ik(side, end + Vector((0, dx, 0.04)), f, pole=(0.6, 0.4, -1))
    return w

def basket_carrier():
    c = coll("Crew")
    w = Worker("Carrier", (2.0, -11.8, 0), facing_deg=90, skin=3, kilt="#EDE3CF", gear="cap",
               gear_col="#F2B33D", brows="neutral", mouth="flat", width=0.95, c=c)
    key(w.root, "location", 1, (-1.5, -11.8, 0), "LINEAR")
    key(w.root, "location", C.FRAME_END, (24.0, -11.8, 0), "LINEAR")
    w.walk(1, C.FRAME_END, period=30, stride=12)
    bm = mat("Basket", "#C99B55", var=0.25, scale=40)
    cyl("CarrierBasket", 0.3, 0.38, 0.28, (0, 0, 0.42), bm, parent=w.head, coll_=c, outline=OP)
    sphere("CarrierLoad", (0.32, 0.32, 0.14), (0, 0, 0.58), mat("LimeBlock", C.PAL["limestone"]), parent=w.head, coll_=c)
    bpy.context.scene.frame_set(1)
    hz = w.head.matrix_world.to_translation()
    w.ik("L", hz + Vector((0, 0.36, 0.44)), 1, pole=(1, 0, 0))
    w.arm_rest("R", 1, fwd_deg=-12, out_deg=6, bend_deg=-20)
    for f in range(1, C.FRAME_END + 1, 15):
        w.arm_rest("R", f, fwd_deg=(-16 if (f // 15) % 2 else 10), out_deg=6, bend_deg=-20)
    return w

def convoy():
    """Second (limestone) block hauled on a sledge toward the ramp by 8 men."""
    c = coll("Convoy")
    root = empty("Convoy", (5.0, 13.0, 0), coll_=c)
    key(root, "location", 1, (5.0, 13.0, 0), "LINEAR")
    key(root, "location", C.FRAME_END, (5.0, 21.0, 0), "LINEAR")
    wood = mat("Wood", C.PAL["wood"])
    for s in (-1, 1):
        box(f"ConvoyRunner{s}", (0.28, 4.0, 0.32), (s * 0.85, 0, 0.16), wood, parent=root, bevel=0.06,
            outline=OP, coll_=c)
    for k in range(3):
        box(f"ConvoyBar{k}", (2.1, 0.2, 0.14), (0, -1.3 + k * 1.3, 0.38), wood, parent=root, outline=OP, coll_=c)
    box("ConvoyBlock", (2.2, 3.2, 1.8), (0, 0, 1.36), mat("LimeBlock", C.PAL["limestone"]), parent=root,
        bevel=0.05, outline=C.OUTLINE["big"] * 0.8, coll_=c)
    ropem = mat("Rope", C.PAL["rope"])
    bpy.context.scene.frame_set(1)
    crew = []
    i = 0
    for s in (-1, 1):
        a = Vector((s * 0.6, 1.95, 0.45)); b = Vector((s * 0.75, 13.5, 1.05))
        between(f"ConvoyRope{s}", a, b, 0.03, ropem, coll_=c, parent=root, outline=OP / 2)
        for k in range(4):
            y = 4.0 + k * 2.4
            t = (y - a.y) / (b.y - a.y)
            rp = a.lerp(b, t)
            w = Worker(f"Hauler{i}", (rp.x + s * 0.42, y - 0.15, 0), facing_deg=180, skin=i, kilt=
                       ("#F3EBDD", "#E8DCC4", "#F6F0E4")[i % 3], gear=("cap", "hair", "band", "cap")[i % 4],
                       gear_col=("#F3EBDD", "#000000", "#2A9D8F", "#F2B33D")[i % 4],
                       brows=("angry", "neutral", "angry", "skeptic")[i % 4], mouth=("grit", "open", "grit", "flat")[i % 4],
                       width=R.uniform(0.95, 1.15), lean=24, c=c)
            w.root.parent = root
            w.walk(1 + i * 3, C.FRAME_END, period=40, stride=8, bob=0.02)
            key(w.hips, "rotation_euler", 1, (math.radians(24), 0, 0))
            bpy.context.view_layer.update()
            rw = root.matrix_world @ rp
            for side, dy in (("L", 0.18), ("R", -0.12)):
                w.ik(side, rw + Vector((0, dy, 0)), 1, pole=(0.8, 0.0, -1))
            crew.append(w); i += 1
    # water pourer walking ahead of the sledge, wetting the sand
    wp = Worker("Pourer", (1.35, 2.6, 0), facing_deg=120, skin=5, kilt="#F3EBDD", gear="cap",
                gear_col="#2A9D8F", brows="raised", mouth="flat", c=c)
    wp.root.parent = root
    wp.walk(1, C.FRAME_END, period=40, stride=7, bob=0.015)
    bpy.context.view_layer.update()
    jp = wp.root.matrix_world @ Vector((0.0, -0.55, 1.15))
    jar = sphere("PourJar", (0.2, 0.2, 0.26), (0, 0, 0), mat("Clay", "#B5623A", var=0.12, scale=8), coll_=c,
                 outline=OP)
    jar.parent = wp.root; jar.location = (0.0, -0.55, 1.15); jar.rotation_euler = (math.radians(-55), 0, 0)
    for side, dx in (("L", 0.16), ("R", -0.16)):
        wp.ik(side, jp + Vector((dx, 0, 0)), 1, pole=(1, 0, -1))
    water = mat("PourWater", "#6FD3EA", rough=0.05, var=0.0, spec=0.9, emit=0.4)
    cyl("PourStream", 0.03, 0.05, 0.95, (0.0, -0.78, 0.55), water, parent=wp.root, coll_=c)
    cyl("WetSand", 0.6, 0.6, 0.01, (0.0, -0.9, 0.006), mat("WetSand", "#A9763E", var=0.0), parent=wp.root, coll_=c)
    return crew

def motes():
    """Floating warm dust specks around the hero area (parallax depth)."""
    c = coll("FX")
    m = emit_mat("Mote", "#FFE2A8", 1.8)
    for k in range(40):
        p = Vector((R.uniform(-5, 4), R.uniform(-9, 1), R.uniform(0.3, 2.4)))
        s = R.uniform(0.004, 0.01)
        o = sphere(f"Mote{k}", (s, s, s), p, m, coll_=c, seg=6, rings=4)
        key(o, "location", 1, p, "LINEAR")
        key(o, "location", C.FRAME_END, p + 3 * Vector((R.uniform(0.2, 0.6), R.uniform(-0.2, 0.2), R.uniform(0.1, 0.4))), "LINEAR")
    for k in range(160):   # wider sunlit dust drifting through the mid-ground
        p = Vector((R.uniform(-14, 22), R.uniform(-14, 40), R.uniform(0.4, 9)))
        if -2 < p.x < 2 and -4.8 < p.y < -3.2 and p.z < 2.2: continue   # keep the strike clean
        if min((p - Vector(q)).length for q in ((-2.2, -3.85, 1.7), (-2.9, -6.4, 0.4), (-1.9, -7.0, 3.1))) < 2.2:
            continue                                                       # never blob in front of a lens
        s = R.uniform(0.012, 0.035)
        o = sphere(f"MidMote{k}", (s, s, s), p, m, coll_=c, seg=6, rings=4)
        key(o, "location", 1, p, "LINEAR")
        key(o, "location", C.FRAME_END, p + 3 * Vector((R.uniform(0.2, 0.6), R.uniform(-0.2, 0.2), R.uniform(0.1, 0.4))), "LINEAR")

def sway_palms():
    """Gentle wind sway on every near palm crown (nothing sits frozen)."""
    for ob in bpy.data.objects:
        if ob.name.startswith("Palm") and ob.name.endswith("Top"):
            ph = R.uniform(0, 40)
            for f in range(1, C.FRAME_END + 41, 40):
                a = 4 if ((f + ph) // 40) % 2 else -4
                key(ob, "rotation_euler", f, (math.radians(a * 0.5), math.radians(a), 0))

def build():
    hero = chiseler()
    foreman(); lever_man(); basket_carrier(); convoy(); motes(); sway_palms()
    bpy.context.scene.frame_set(1)
    return hero
