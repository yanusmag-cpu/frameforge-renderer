"""Modern construction site: crawler crane straining on a granite slab until the cable snaps (sparks, drop, dust),
sweating operator on the levers, cones, barriers, mixer truck, lumber, rebar, poles, vest workers, city skyline."""
import bpy, math, random
from mathutils import Vector
import config as C
from .util import mat, emit_mat, stone_mat, box, sphere, cyl, between, empty, coll, key
from .characters import Worker

R = random.Random(9)
MX, MY = C.M

def _modern_only(ob):
    """City towers render only in the modern-site shots, never behind the test yard or the ancient quarry."""
    vis = [(1, False), (129, True), (357, False), (427, True), (1288, False), (1371, True)]
    for f, hide in vis:
        ob.hide_render = hide; ob.keyframe_insert("hide_render", frame=f)
    for fc in getattr(ob.animation_data.action, "fcurves", []) or []:
        for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"


def P(x, y, z=0.0): return Vector((MX + x, MY + y, z))

def build():
    c = coll("Modern")
    yel = mat("CraneYellow", "#F2B21B", rough=0.4, var=0.06, scale=6, spec=0.4)
    steel = mat("Steel", "#5C6670", rough=0.35, metal=0.7, var=0.08, scale=8)
    dark = mat("RubberDark", "#23262A", var=0.05)
    glass = mat("CabGlass", "#2F5D7A", rough=0.05, spec=0.9, var=0.0, emit=0.1)
    conc = stone_mat("SiteGround", [(0.3, "#9C8F80"), (0.6, "#B6AA9A"), (0.85, "#C9BEAF")], scale=0.4, violet=0.4)
    box("SiteGround", (900, 900, 1), P(0, 0, -0.49), conc, coll_=c)
    o = C.OUTLINE["prop"]
    # crawler crane
    for s in (-1, 1):
        box(f"Track{s}", (1.4, 9.0, 1.3), P(s * 2.4, 0, 0.65), dark, bevel=0.3, outline=o, coll_=c)
    body = empty("CraneBody", P(0, 0, 1.3), coll_=c)
    box("Superstructure", (4.4, 6.2, 2.2), (0, -0.6, 1.1), yel, parent=body, bevel=0.15, outline=o, coll_=c)
    box("Counterweight", (4.0, 2.0, 2.6), (0, -3.9, 1.3), steel, parent=body, bevel=0.1, outline=o, coll_=c)
    cab = empty("Cab", (-3.0, 1.2, 1.3), parent=body, coll_=c)    # open-sided cab beside the superstructure
    box("CabFloor", (1.6, 2.0, 0.1), (0, 0, -0.5), yel, parent=cab, outline=o, coll_=c)
    box("CabRoof", (1.7, 2.1, 0.12), (0, 0, 1.75), yel, parent=cab, bevel=0.04, outline=o, coll_=c)
    box("CabBack", (1.6, 0.1, 2.25), (0, -1.0, 0.62), yel, parent=cab, outline=o, coll_=c)
    box("CabInner", (0.1, 2.0, 2.25), (0.8, 0, 0.62), yel, parent=cab, outline=o, coll_=c)
    box("CabFrontWin", (1.5, 0.05, 1.1), (0, 1.0, 1.0), glass, parent=cab, coll_=c)
    box("CabDash", (1.5, 0.3, 0.55), (0, 0.85, -0.18), steel, parent=cab, outline=o, coll_=c)
    for yy in (-1.0, 1.0):
        box(f"CabPillar{yy}", (0.1, 0.1, 2.25), (-0.78, yy, 0.62), yel, parent=cab, outline=o, coll_=c)
    box("CabSeat", (0.6, 0.6, 0.12), (0, -0.55, 0.18), dark, parent=cab, outline=o, coll_=c)
    # lattice boom pointing +Y, rising ~62 degrees
    boom = empty("Boom", (0, 2.2, 2.2), parent=body, coll_=c, rot=(61, 0, 0))
    L = 34.0
    for sx in (-0.7, 0.7):
        for sz in (-0.5, 0.5):
            cyl(f"Chord{sx}{sz}", 0.11, 0.11, L, (sx, L / 2, sz), yel, parent=boom, rot=(90, 0, 0), outline=0.03, coll_=c, seg=8)
    for k in range(17):
        y = k * L / 17
        between(f"Lace{k}a", (-0.7, y, -0.5), (0.7, y + L / 34, 0.5), 0.05, yel, c, 0.015, boom, 6)
        between(f"Lace{k}b", (0.7, y, -0.5), (-0.7, y + L / 34, 0.5), 0.05, yel, c, 0.015, boom, 6)
    cyl("BoomSheave", 0.45, 0.45, 0.4, (0, L, 0), steel, parent=boom, rot=(0, 90, 0), outline=0.02, coll_=c)
    bpy.context.view_layer.update()
    tip = boom.matrix_world @ Vector((0, L, 0))
    # boom recoil after the snap
    for f, a in ((1, 61), (C.SNAP, 61), (C.SNAP + 3, 64.5), (C.SNAP + 8, 59.5), (C.SNAP + 14, 61.6), (C.SNAP + 22, 61)):
        key(boom, "rotation_euler", f, (math.radians(a), 0, 0))
    # granite slab ("this"), hook block, slings
    gran = stone_mat("SiteGranite", [(0.32, "#5E4646"), (0.42, "#A67F78"), (0.62, "#C9A096"), (0.76, "#E9D3CB")],
                     scale=14.0, cracks=0.6, violet=0.45)
    slab_pos = P(0, 19.0, 1.5)
    slab = box("SiteSlab", (3.4, 11.0, 3.0), slab_pos, gran, bevel=0.08, outline=C.OUTLINE["big"], coll_=c)
    for f, dz, rx in ((1, 0, 0), (24, 0.05, 0.6), (40, 0.18, -0.5), (56, 0.22, 0.8), (70, 0.26, -0.6), (C.SNAP, 0.3, 0.4),
                      (C.SNAP + 5, -0.05, 0), (C.SNAP + 8, 0.03, 0), (C.SNAP + 11, 0, 0)):
        key(slab, "location", f, slab_pos + Vector((0, 0, dz)), "BEZIER")
        key(slab, "rotation_euler", f, (math.radians(rx), 0, 0), "BEZIER")
    hook = empty("Hook", Vector((tip.x, tip.y, slab_pos.z + 6.5)), coll_=c)
    sphere("HookBlock", (0.5, 0.35, 0.7), (0, 0, 0), yel, parent=hook, outline=0.03, coll_=c)
    cable = mat("Cable", "#2B2B2B", var=0.0)
    hz = slab_pos.z + 1.5
    # main hoist cable: one piece until the snap, then two halves that whip apart
    whole = between("CableWhole", tip, hook.location, 0.06, cable, c, 0.0, None, 8)
    key(whole, "scale", C.SNAP - 1, (1, 1, 1), "CONSTANT"); key(whole, "scale", C.SNAP, (0, 0, 0), "CONSTANT")
    mid = (tip + hook.location) / 2
    upper = empty("CableUpperPivot", tip, coll_=c)
    up = between("CableUpper", Vector((0, 0, 0)), mid - tip, 0.06, cable, c, 0.0, upper, 8)
    lower = empty("CableLowerPivot", hook.location, coll_=c)
    lo = between("CableLower", Vector((0, 0, 0)), mid - hook.location, 0.06, cable, c, 0.0, lower, 8)
    for ob in (up, lo):
        key(ob, "scale", 1, (0, 0, 0), "CONSTANT"); key(ob, "scale", C.SNAP, (1, 1, 1), "CONSTANT")
    for f, a in ((C.SNAP, 0), (C.SNAP + 4, 55), (C.SNAP + 9, 20), (C.SNAP + 16, 35), (C.SNAP + 30, 28)):
        key(upper, "rotation_euler", f, (math.radians(a), math.radians(a * 0.4), 0))
    for f, a in ((C.SNAP, 0), (C.SNAP + 6, -70), (C.SNAP + 12, -88)):
        key(lower, "rotation_euler", f, (math.radians(a), 0, 0))
    key(hook, "location", C.SNAP, hook.location.copy()); key(hook, "location", C.SNAP + 10, Vector((hook.location.x, hook.location.y, hz + 0.4)))
    for k, (dx, dy) in enumerate(((-1.4, -4.5), (1.4, -4.5), (-1.4, 4.5), (1.4, 4.5))):
        sl = between(f"Sling{k}", hook.location, Vector((slab_pos.x + dx, slab_pos.y + dy, hz)), 0.04, cable, c, 0.0, None, 6)
        key(sl, "scale", C.SNAP + 1, (1, 1, 1), "CONSTANT"); key(sl, "scale", C.SNAP + 2, (1, 1, 0.0), "CONSTANT")
    # sparks + dust at the snap
    spark = emit_mat("Spark", "#FFD27A", 12.0)
    for k in range(24):
        v = Vector((R.uniform(-0.25, 0.25), R.uniform(-0.25, 0.25), R.uniform(-0.05, 0.3)))
        sp = sphere(f"SnapSpark{k}", (0.03, 0.03, 0.12), mid, spark, coll_=c, seg=6, rings=4)
        key(sp, "scale", C.SNAP - 1, (0, 0, 0), "CONSTANT")
        p = mid.copy(); vv = v.copy()
        for j in range(10):
            key(sp, "location", C.SNAP + j, p.copy(), "LINEAR"); key(sp, "scale", C.SNAP + j, (1, 1, 1), "LINEAR")
            p += vv; vv.z -= 0.04
        key(sp, "scale", C.SNAP + 10, (0, 0, 0), "CONSTANT")
    from .stations import _dust
    _dust("SlabDust", slab_pos - Vector((0, 0, 1.4)), C.SNAP + 6, c, n=10, spread=3.0, size=0.6, rise=1.2, col="#CFC4B5")
    # operator in the cab
    op = Worker("Operator", P(-3.0, 0.65, 2.05), facing_deg=180, skin=2, gear="hardhat", gear_col="#FFC915",
                brows="raised", mouth="grit", extras=("vest", "gloves"), shirt="#3D5A80", pants="#2E3A55", c=c)
    op.legs(1, l=-80, r=-80, kl=80, kr=80)   # seated
    sweat = mat("Sweat", "#BFE8FF", rough=0.05, spec=1.0, emit=0.3)
    sphere("SweatDrop", (0.02, 0.02, 0.03), (0.12, -0.24, 0.12), sweat, parent=op.head, coll_=c)
    levers = [P(-3.25, 1.3, 2.95), P(-2.75, 1.3, 2.95)]
    for i, lp in enumerate(levers):
        between(f"Lever{i}", lp - Vector((0, 0, 0.45)), lp, 0.02, dark, c, 0.0, None, 6)
    scene = bpy.context.scene
    for f in list(range(1, C.FRAME_END, 12)):
        pull = 0.1 if (f // 12) % 2 else 0.0
        scene.frame_set(f); bpy.context.view_layer.update()
        op.ik("L", levers[0] + Vector((0, -pull, 0)), f, pole=(0.8, 0, -1))
        op.ik("R", levers[1] + Vector((0, -pull * 0.6, 0)), f, pole=(0.8, 0, -1))
        op.head_look(f, tilt=-4 if f < C.SNAP else 10, turn=(-6 if (f // 24) % 2 else 6))
    # site dressing
    orange = mat("ConeOrange", "#FF6A13", rough=0.5)
    white = mat("ConeWhite", "#F2F2F2")
    for k in range(18):
        p = P(R.uniform(-14, 14), R.uniform(-8, 30))
        if abs(p.x - MX) < 5 and -6 < p.y - MY < 27: continue
        cyl(f"Cone{k}", 0.2, 0.03, 0.7, p + Vector((0, 0, 0.35)), orange, outline=0.01, coll_=c)
        cyl(f"ConeBand{k}", 0.13, 0.1, 0.1, p + Vector((0, 0, 0.42)), white, coll_=c)
    stripe = mat("BarrierStripe", "#F2F2F2", wave=dict(scale=3, axis="X", dist=0), ramp=[(0.49, "#E23B2E"), (0.51, "#F2F2F2")])
    for k in range(6):
        box(f"Barrier{k}", (2.0, 0.3, 0.9), P(-9 + k * 2.2, -6.5, 0.45), stripe, bevel=0.05, outline=o, coll_=c)
    # cement mixer truck with a turning drum
    truck = empty("Mixer", P(10, 6, 0), coll_=c, rot=(0, 0, -20))
    box("MixerCab", (2.4, 2.0, 2.2), (0, -3.2, 1.6), mat("TruckWhite", "#E8E8E8", rough=0.4), parent=truck, bevel=0.15, outline=o, coll_=c)
    box("MixerChassis", (2.4, 7.4, 0.6), (0, 0, 0.9), steel, parent=truck, outline=o, coll_=c)
    drum = cyl("MixerDrum", 1.25, 0.6, 4.2, (0, 1.2, 2.4), mat("DrumOrange", "#F07D1A", wave=dict(scale=3, axis="Z", dist=3),
               ramp=[(0.45, "#F07D1A"), (0.55, "#D9D9D9")]), parent=truck, rot=(-80, 0, 0), outline=o, coll_=c)
    key(drum, "rotation_euler", 1, (math.radians(-80), 0, 0), "LINEAR")
    key(drum, "rotation_euler", C.FRAME_END, (math.radians(-80), math.radians(1400), 0), "LINEAR")
    for s in (-1, 1):
        for yy in (-3.0, 1.0, 2.8):
            cyl(f"Wheel{s}{yy}", 0.55, 0.55, 0.4, (s * 1.2, yy, 0.55), dark, parent=truck, rot=(0, 90, 0), outline=0.02, coll_=c)
    wood = mat("Wood", C.PAL["wood"])
    for k in range(3):   # lumber, pallets, rebar, toolboxes
        for j in range(4):
            box(f"Lumber{k}{j}", (4.0, 0.25, 0.2), P(-11 + k * 0.1, 10 + j * 0.3, 0.12 + k * 0.22), wood, outline=0.01, coll_=c)
    for k in range(8):
        between(f"Rebar{k}", P(-12.5, 16 + k * 0.08, 0.15), P(-6.5, 16.2 + k * 0.08, 0.15), 0.025, mat("Rust", "#7A3E22"), c)
    for k, (x, y) in enumerate(((-6, -3), (6.5, -2.5), (-7.5, 24))):
        box(f"Toolbox{k}", (0.6, 0.3, 0.3), P(x, y, 0.15), mat("ToolRed", "#C8282C", rough=0.4), bevel=0.02, outline=0.01, coll_=c)
    for k in range(5):   # utility poles + wires
        x = -20 + k * 12
        cyl(f"Pole{k}", 0.15, 0.12, 9, P(x, 42, 4.5), wood, outline=0.03, coll_=c)
        box(f"PoleArm{k}", (2.0, 0.12, 0.12), P(x, 42, 8.6), wood, coll_=c)
        if k:
            for s in (-0.8, 0.8):
                between(f"Wire{k}{s}", P(x - 12 + s, 42, 8.7), P(x + s, 42, 8.7), 0.015, cable, c)
    cabin = mat("SiteCabin", "#3C7DBF", rough=0.5)
    box("SiteOffice", (6, 2.6, 2.6), P(-13, -2, 1.3), cabin, bevel=0.05, outline=o, coll_=c)
    for k, (x, y, col) in enumerate(((14, -4, "#C8282C"), (16, 18, "#E8E8E8"), (-16, 28, "#2E5E9E"))):
        car = empty(f"Pickup{k}", P(x, y), coll_=c, rot=(0, 0, R.uniform(-30, 30)))
        box(f"Pickup{k}Body", (2.0, 5.0, 1.1), (0, 0, 0.9), mat(f"Car{col}", col, rough=0.3, spec=0.6), parent=car, bevel=0.15, outline=o, coll_=c)
        box(f"Pickup{k}Cab", (1.9, 2.2, 0.9), (0, -0.8, 1.85), mat(f"Car{col}", col), parent=car, bevel=0.12, outline=o, coll_=c)
        for s in (-1, 1):
            for yy in (-1.6, 1.6):
                cyl(f"Pickup{k}W{s}{yy}", 0.42, 0.42, 0.3, (s * 1.0, yy, 0.42), dark, parent=car, rot=(0, 90, 0), coll_=c)
    # city skyline
    win = stone_mat("CityWindows", [(0.3, "#5E7894"), (0.6, "#8FA9C2"), (0.85, "#C9D6E2")], scale=0.2,
                    brick=(2.4, 3.2, 0.25), violet=0.35)
    for k in range(26):
        x = -260 + k * 21 + R.uniform(-6, 6); y = R.uniform(170, 320)
        h = R.uniform(25, 110)
        tw = box(f"Tower{k}", (R.uniform(14, 26), R.uniform(14, 26), h), P(x, y, h / 2), win, outline=0.25, coll_=c)
        _modern_only(tw)
    # vest workers walking + gesturing
    for n in range(7):
        a = P(R.uniform(-12, 12), R.uniform(-4, 4) + (30 if n > 3 else -2)); b = a + Vector((R.choice((-7, 7)), 0, 0))
        d = (b - a).normalized()
        w = Worker(f"SiteW{n}", a, facing_deg=math.degrees(math.atan2(d.x, -d.y)), skin=n % 6, gear="hardhat",
                   gear_col=("#FFC915", "#F2F2F2", "#FF7A1A")[n % 3], brows=("raised", "neutral", "angry")[n % 3],
                   mouth=("open", "flat")[n % 2], extras=("vest",), shirt=("#5B6B7A", "#8C3B2E", "#3D5A80")[n % 3],
                   pants="#2E3A55", c=c)
        key(w.root, "location", 1, a, "LINEAR"); key(w.root, "location", C.FRAME_END, b, "LINEAR")
        w.walk(1 + n * 4, C.FRAME_END, period=30, stride=10, bob=0.02)
    for k in range(6):   # extra clouds over the modern site
        a = math.radians(40 + k * 20); d = R.uniform(700, 1000)
        for j in range(6):
            r = R.uniform(28, 55)
            sphere(f"MCloud{k}_{j}", (r * 1.9, r * 1.1, r * 0.55), P(math.cos(a) * d + R.uniform(-120, 120),
                   math.sin(a) * d + R.uniform(-40, 40), R.uniform(300, 520)), bpy.data.materials.get("Cloud"),
                   outline=C.OUTLINE["far"] * 0.8, seg=20, rings=12, coll_=c)
