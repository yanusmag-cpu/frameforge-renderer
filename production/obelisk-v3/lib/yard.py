"""World Y - sunlit outdoor archaeological test yard: granite test block on timbers, researcher striking a copper
chisel with a mallet (tip blunting/bending, chips, dust), assistant sprinkling grit, tool table, canopy, safety
tape + cones, fence, trees, shed, props. No city anywhere near it."""
import bpy, math, random
from mathutils import Vector, noise
import config as C
from .util import mat, emit_mat, box, sphere, cyl, between, empty, coll, key
from . import kit, fx, people as P
from .kit import M

R = random.Random(21)
yd = C.yd
TIP = Vector(yd(-0.2, -0.04, 1.16))          # chisel tip in the groove
TOP = TIP + Vector((0.0, -0.1, 0.26))        # chisel head (where the mallet lands)


def V(x, y, z=0.0): return Vector(yd(x, y, z))


def ground(c):
    dirt = mat("Y_Dirt", "#B98A5C", var=0.0, ramp=[(0.3, "#9E7248"), (0.55, "#BF9363"), (0.8, "#8F9A55")], scale=0.12, bump=0.1)
    def zf(x, y):
        d = math.hypot(x - C.Y0[0], y - C.Y0[1])
        m_ = min(1.0, max(0.0, (d - 40) / 120))
        return max(0.0, noise.noise(Vector((x / 90, y / 90, 4.0)))) * 16 * m_
    kit.grid_mesh("Y_Ground", C.Y0[0] - 1200, C.Y0[0] + 1200, -1200, 1200, 120, 120, zf, dirt, c)
    box("Y_Pad", (9, 8, 0.05), V(0, 0, 0.025), mat("Y_Packed", "#C7A275", var=0.1, scale=1), coll_=c)


def block(c):
    m = M()
    for s in (-1, 1):
        box(f"Y_Timber{s}", (2.0, 0.28, 0.25), V(0, s * 0.3, 0.125), m["wood"], outline=0.015, coll_=c)
    box("Y_Block", (1.6, 1.0, 0.9), V(0, 0, 0.7), m["granite"], bevel=0.03, outline=0.025, coll_=c)
    dark = mat("Y_Groove", "#3A2A28", var=0.0)
    gr = box("Y_Groove", (1.0, 0.06, 0.03), V(-0.05, -0.04, 1.143), dark, coll_=c)
    key(gr, "scale", 340, (0.5, 1, 1)); key(gr, "scale", 720, (1.0, 1.2, 1))
    for k in range(4):    # earlier test cuts on the front face + chalk marks
        box(f"Y_Cut{k}", (0.03, 0.02, 0.5), V(-0.55 + k * 0.3, -0.51, 0.85), dark, coll_=c)
        box(f"Y_Chalk{k}", (0.22, 0.01, 0.02), V(-0.55 + k * 0.3, -0.512, 1.05), mat("Y_Chalk", "#F4F1E8"), coll_=c)
    grit = mat("Y_Grit", "#E9DFC6", var=0.2, scale=20)
    for k in range(60):
        sphere(f"Y_Grain{k}", (0.008, 0.008, 0.006), V(-0.5 + R.uniform(0, 0.95), -0.04 + R.uniform(-.02, .02), 1.152), grit, coll_=c, seg=5, rings=3)
    return grit


def tools(c):
    m = M()
    copper = mat("Y_Copper", C.PAL["copper"], rough=0.3, metal=0.7, spec=0.6)
    # chisel held in the groove: shaft + bending tip on a pivot
    piv = empty("Y_ChiselPiv", TIP + Vector((0, -0.02, 0.06)), coll_=c)
    between("Y_ChiselShaft", piv.location, TOP, 0.018, copper, c, outline=0.006, seg=8)
    tipob = between("Y_ChiselTip", Vector((0, 0, 0)), TIP - piv.location, 0.016, copper, c, parent=piv, seg=8)
    for k, f in enumerate(C.TEST_STRIKES + C.TAP_STRIKES):
        key(piv, "rotation_euler", f, (math.radians(min(30, k * 1.2)), 0, 0), "CONSTANT")
    # mallet: grip pivot, handle along +Z, head across the top
    mal = empty("Y_Mallet", TOP, coll_=c); mal.rotation_mode = "QUATERNION"
    cyl("Y_MalletHandle", 0.025, 0.022, 0.36, (0, 0, 0.16), m["wood"], parent=mal, outline=0.006, coll_=c, seg=8)
    cyl("Y_MalletHead", 0.07, 0.07, 0.22, (0, 0, 0.36), mat("Y_MalletWood", "#7A4A28", var=0.15), parent=mal, rot=(0, 90, 0), outline=0.01, coll_=c, seg=12)
    # tool table
    tx, ty = -1.7, 0.9
    box("Y_TableTop", (1.6, 0.8, 0.06), V(tx, ty, 0.82), m["wood"], outline=0.012, coll_=c)
    for dx in (-0.72, 0.72):
        for dy in (-0.33, 0.33):
            box(f"Y_Leg{dx}{dy}", (0.06, 0.06, 0.8), V(tx + dx, ty + dy, 0.4), m["wood"], coll_=c)
    for k in range(4):
        cyl(f"Y_Spare{k}", 0.016, 0.016, 0.3, V(tx - 0.5 + k * 0.1, ty - 0.15, 0.87), copper, rot=(90, 0, 10 * k), coll_=c, seg=8)
    for k in range(2):
        cyl(f"Y_SpareMal{k}", 0.06, 0.06, 0.2, V(tx + 0.1 + k * 0.25, ty + 0.15, 0.91), mat("Y_MalletWood", "#7A4A28"), rot=(0, 90, 0), outline=0.008, coll_=c, seg=10)
    for k in range(3):
        cyl(f"Y_Bowl{k}", 0.13, 0.09, 0.08, V(tx + 0.35 + k * 0.28, ty - 0.18, 0.89), mat("Y_Clay", "#B5653A"), outline=0.008, coll_=c, seg=14)
        sphere(f"Y_BowlGrit{k}", (0.11, 0.11, 0.03), V(tx + 0.35 + k * 0.28, ty - 0.18, 0.93), mat("Y_Grit", "#E9DFC6"), coll_=c, seg=10, rings=5)
    box("Y_Notebook", (0.25, 0.32, 0.02), V(tx - 0.2, ty + 0.18, 0.86), mat("Y_Note", "#F3EBDD"), coll_=c)
    # hourglass (sand drains through shots 3-4)
    hg = V(tx + 0.6, ty + 0.2, 0.85)
    glass = mat("Y_HG", "#DDEEF5", rough=0.05, spec=0.9, emit=0.2)
    cyl("Y_HGtop", 0.09, 0.015, 0.16, hg + Vector((0, 0, 0.26)), glass, coll_=c, seg=14)
    cyl("Y_HGbot", 0.015, 0.09, 0.16, hg + Vector((0, 0, 0.1)), glass, coll_=c, seg=14)
    for dz in (0.01, 0.35):
        box(f"Y_HGcap{dz}", (0.22, 0.22, 0.03), hg + Vector((0, 0, dz)), m["wood"], coll_=c)
    sand = mat("Y_HGsand", "#E6B86A", emit=0.2)
    top = cyl("Y_HGsandT", 0.07, 0.01, 0.1, hg + Vector((0, 0, 0.255)), sand, coll_=c, seg=12)
    bot = cyl("Y_HGsandB", 0.01, 0.075, 0.1, hg + Vector((0, 0, 0.07)), sand, coll_=c, seg=12)
    key(top, "scale", 331, (1, 1, 1)); key(top, "scale", 720, (0.3, 0.3, 0.15))
    key(bot, "scale", 331, (0.3, 0.3, 0.15)); key(bot, "scale", 720, (1, 1, 1))
    return mal, piv


def yard_set(c):
    m = M()
    canvas = mat("Y_Canvas", "#E2C38A", var=0.08, scale=3)
    for dx in (-2.4, 2.4):
        for dy in (-2.0, 2.4):
            cyl(f"Y_Post{dx}{dy}", 0.05, 0.05, 2.6, V(dx, dy, 1.3), mat("Y_Pole", "#5E6266", metal=0.6, rough=0.4), coll_=c, seg=8)
    can = box("Y_Canopy", (5.2, 4.8, 0.05), V(0, 0.2, 2.62), canvas, rot=(3, 0, 0), outline=0.02, coll_=c)
    key(can, "rotation_euler", 1, (math.radians(3), 0, 0))
    for f in range(1, C.FRAME_END, 36):   # canvas ripples in the breeze
        key(can, "rotation_euler", f, (math.radians(3 + (1.2 if (f // 36) % 2 else -1.2)), 0, 0))
    cone_m = mat("Y_Cone", "#F26A1B", rough=0.5)
    tape = mat("Y_Tape", "#F1F0EA", wave=dict(scale=6.0, axis="X", dist=0.0), ramp=[(0.49, "#D3222A"), (0.51, "#F1F0EA")])
    corners = [V(-3.2, -3.0), V(3.2, -3.0), V(3.2, 3.3), V(-3.2, 3.3)]
    for k, p in enumerate(corners):
        cyl(f"Y_Cone{k}", 0.2, 0.03, 0.7, p + Vector((0, 0, 0.37)), cone_m, outline=0.01, coll_=c, seg=12)
        q = corners[(k + 1) % 4]
        if k != 0:
            between(f"Y_Tape{k}", p + Vector((0, 0, 0.68)), q + Vector((0, 0, 0.62)), 0.02, tape, c, seg=4)
    # fence, shed, pickup, spare blocks, buckets, rack
    for k in range(-6, 7):
        for y in (-10, 10):
            cyl(f"Y_FP{k}{y}", 0.06, 0.06, 1.3, V(k * 2, y, 0.65), m["wood"], coll_=c, seg=6)
        for x in (-12, 12):
            cyl(f"Y_FPs{k}{x}", 0.06, 0.06, 1.3, V(x, k * 1.6, 0.65), m["wood"], coll_=c, seg=6)
    for h in (0.5, 1.05):
        for y in (-10, 10):
            box(f"Y_Rail{y}{h}", (24, 0.06, 0.08), V(0, y, h), m["wood"], coll_=c)
        for x in (-12, 12):
            box(f"Y_RailS{x}{h}", (0.06, 20, 0.08), V(x, 0, h), m["wood"], coll_=c)
    box("Y_Shed", (4, 3, 2.6), V(8, 6, 1.3), mat("Y_ShedBoard", "#8E6E4E", wave=dict(scale=2.5, axis="X", dist=0.5), ramp=[(0.4, "#7A5A3C"), (0.6, "#A07E5A")]),
        outline=0.03, coll_=c)
    box("Y_ShedRoof", (4.4, 3.4, 0.12), V(8, 6, 2.68), mat("Y_Tin", "#9AA0A4", metal=0.6, rough=0.4), rot=(6, 0, 0), outline=0.02, coll_=c)
    from .world_a import truck, mats as amats
    truck("Y_Pickup", 5.5, -6.5, 70, amats(), c, col=mat("Y_Green", "#4E7A5A", rough=0.4))
    for k in range(4):
        s = R.uniform(0.5, 0.9)
        box(f"Y_Spare{k}", (s * 1.4, s, s * 0.8), V(-6 + k * 1.6, -4.2, s * 0.4), m["granite"], rot=(0, 0, R.uniform(-15, 15)), bevel=0.03, outline=0.02, coll_=c)
    for k in range(3):
        cyl(f"Y_Bucket{k}", 0.17, 0.14, 0.32, V(2.2 + k * 0.45, -1.8, 0.16), mat("Y_Bucket", "#3A6EA5", rough=0.4), outline=0.01, coll_=c, seg=12)
    # trees + bushes + scatter
    for k in range(14):
        a_ = R.uniform(0, 2 * math.pi); d = R.uniform(13, 30)
        p = V(math.cos(a_) * d, math.sin(a_) * d)
        cyl(f"Y_TreeT{k}", 0.2, 0.16, 2.6, p + Vector((0, 0, 1.3)), M()["trunk"], coll_=c, seg=8)
        for j in range(3):
            sphere(f"Y_TreeC{k}_{j}", (1.4, 1.4, 1.2), p + Vector((R.uniform(-.7, .7), R.uniform(-.7, .7), 3.0 + j * 0.5)), M()["palm"], coll_=c, seg=12, rings=8, outline=0.025)
    for k in range(60):
        a_ = R.uniform(0, 2 * math.pi); d = R.uniform(4.5, 40)
        p = V(math.cos(a_) * d, math.sin(a_) * d)
        kind = ("boulders", "scrub", "crate", "basket", "jar", "skid", "rope")[k % 7]
        if d > 11 and kind in ("crate", "basket", "jar", "skid", "rope"): kind = "scrub"
        kit.prop(kind, f"Y{k}", p.x, p.y, 0.0, c)
    kit.chips_field("Yard", C.Y0[0] - 1.5, C.Y0[0] + 1.5, -1.3, 1.3, 0.0, 70, c)
    for i in range(10):    # hills with tree lines on the horizon
        a_ = math.radians(i * 36 + R.uniform(-10, 10)); d = R.uniform(300, 700)
        p = V(math.cos(a_) * d, math.sin(a_) * d)
        sphere(f"Y_Hill{i}", (R.uniform(120, 220), R.uniform(80, 140), R.uniform(25, 45)), p, mat("Y_HillGrass", "#8C9A58", var=0.15, scale=0.02), coll_=c, seg=16, rings=8)
    kit.sky_clouds(C.Y0[0], C.Y0[1], coll("Y_Sky"), n=14)


def researchers(mal, piv, grit, c):
    a_ = P.worker("Y_Researcher", V(0.08, -0.72, 0), 180, c, skin=3, gear="safari", gear_col="#D9C9A0",
                  brows="angry", mouth="grit", extras=("goggles", "gloves"), shirt="#6E8B5A", pants="#4A4A52")
    a_.legs(1, l=-14, r=10, kl=18, kr=6)
    key(a_.hips, "rotation_euler", 1, (math.radians(16), 0, 0))
    L_hold = TIP + Vector((0, -0.06, 0.16))
    strikes = [(f, 1.0) for f in C.TEST_STRIKES] + [(f, 0.55) for f in C.TAP_STRIKES]
    def mal_key(f, grip, head):
        d = (Vector(head) - Vector(grip)).normalized()
        key(mal, "location", f, grip); key(mal, "rotation_quaternion", f, Vector((0, 0, 1)).rotation_difference(d))
        P._eval(f); a_.ik("R", grip, f, pole=(-0.8, 0.2, -1))
    hit_head = TOP + Vector((0.0, 0.0, 0.045))
    for f, power in strikes:
        up = 0.5 * power
        mal_key(f - 8, TOP + Vector((0.3, -0.3, 0.22 + up)), TOP + Vector((0.12, -0.1, 0.5 + up)))
        mal_key(f - 1, TOP + Vector((0.3, -0.12, 0.12)), TOP + Vector((0.05, 0, 0.14)))
        mal_key(f, TOP + Vector((0.31, -0.06, 0.06)), hit_head)
        mal_key(f + 5, TOP + Vector((0.3, -0.2, 0.2)), TOP + Vector((0.1, -0.08, 0.35)))
        key(a_.hips, "rotation_euler", f - 8, (math.radians(12), 0, math.radians(-6)))
        key(a_.hips, "rotation_euler", f, (math.radians(20), 0, math.radians(4)))
        a_.head_look(f - 2, tilt=-18, turn=0); a_.head_look(f + 6, tilt=-12, turn=4)
        fx.chips(f"Y_Chip{f}", TIP + Vector((0, 0, 0.02)), f, c, n=5 if power > 0.8 else 3, speed=0.045, size=0.018, col="#8C6A62")
        fx.dust(f"Y_Dust{f}", TIP + Vector((0, 0, 0.01)), f, c, n=5, spread=0.25, size=0.035, rise=0.18, col="#D8C6BC")
        P._eval(f); a_.ik("L", L_hold, f, pole=(0.8, 0.2, -1))
    for f in range(330, 722, 12):
        P._eval(f); a_.ik("L", L_hold, f, pole=(0.8, 0.2, -1))
    P.wipe_sweat(a_, [455, 535], "L")
    for f in range(455, 485, 6):
        pass
    fx.sweat("Y_Res", a_.head, 340, 720, c, every=30)
    # assistant: notes first, then sprinkles grit into the groove
    b = P.worker("Y_Assistant", V(0.55, 0.95, 0), 0, c, skin=1, gear="cap", gear_col="#2E6FB5",
                 brows="neutral", mouth="flat", extras=("gloves",), shirt="#C9B48A", pants="#3E4A5E")
    P.breathe(b, 1, C.FRAME_END)
    board = box("Y_Clipboard", (0.25, 0.02, 0.32), (0, 0, -0.3), mat("Y_Board", "#8E6E4E"), parent=b.el["L"], coll_=c)
    b.arm_rest("L", 1, -70, 10, -80); b.arm_rest("R", 1, -60, -10, -90); b.head_look(1, tilt=-20)
    for f in range(30, C.GRIT_START, 40):
        b.arm_rest("R", f, -62, -12, -92); b.arm_rest("R", f + 20, -55, -8, -86)
        b.head_look(f, tilt=-22, turn=(-15 if (f // 40) % 2 else 5))
    key(board, "scale", C.GRIT_START - 10, (1, 1, 1), "CONSTANT"); key(board, "scale", C.GRIT_START - 9, (0, 0, 0), "CONSTANT")
    bowl = cyl("Y_HandBowl", 0.11, 0.08, 0.07, (0, 0, -0.33), mat("Y_Clay", "#B5653A"), parent=b.el["L"], coll_=c, seg=12)
    key(bowl, "scale", C.GRIT_START - 10, (0, 0, 0), "CONSTANT"); key(bowl, "scale", C.GRIT_START - 9, (1, 1, 1), "CONSTANT")
    gx = [-0.4, -0.2, 0.0, 0.2, -0.3, -0.1, 0.1]
    for k, f in enumerate(range(C.GRIT_START, 722, 12)):
        hp = Vector(yd(gx[k % len(gx)], 0.12, 1.42))
        P._eval(f); b.ik("R", hp, f, pole=(0.5, 0.3, -1)); b.ik("L", hp + Vector((0.18, 0.12, -0.05)), f, pole=(0.5, 0.3, -1))
        b.head_look(f, tilt=-30, turn=0)
        for j in range(7):
            g = sphere(f"Y_Fall{k}_{j}", (0.009, 0.009, 0.007), hp, grit, coll_=c, seg=5, rings=3)
            st = hp + Vector((R.uniform(-.03, .03), R.uniform(-.03, .03), -0.03))
            en = Vector((hp.x + R.uniform(-.05, .05), yd(0, -0.04, 0)[1] + R.uniform(-.015, .015), 1.152))
            key(g, "scale", f + j - 1, (0, 0, 0), "CONSTANT"); key(g, "scale", f + j, (1, 1, 1), "CONSTANT")
            key(g, "location", f + j, st, "LINEAR"); key(g, "location", f + j + 7, en, "LINEAR")


def build_dynamic():
    c = coll("Y_World")
    grit = block(c); mal, piv = tools(c); researchers(mal, piv, grit, c)


def build_static():
    c = coll("Y_World")
    ground(c); yard_set(c)
