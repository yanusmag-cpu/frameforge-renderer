"""World B - ancient Aswan: granite quarry with the 1,200-ton Unfinished Obelisk in its trench, crews, mudbrick
village, the Nile with palms and boats, desert scrub/cacti/boulders, cliffs, temples. Strictly ancient."""
import bpy, bmesh, math, random
from mathutils import Vector, noise
import config as C
from .util import mat, emit_mat, box, sphere, cyl, between, empty, coll, key, _bm_to_obj, add_outline
from . import kit, fx, people as P
from .kit import M

R = random.Random(77)
Z5, TX, CX, FZ = C.PLATEAU_Z, C.TRENCH_X, C.CREW_X, C.FLOOR_Z


def river_x(y):
    return 95 + 35 * math.sin(y / 170.0)


def ground():
    c = coll("B_Ground"); m = M()

    def zf(x, y):
        d = math.hypot(x, y)
        mask = min(1.0, max(0.0, (d - 160) / 260))
        rv = abs(x - river_x(y))
        mask *= min(1.0, max(0.0, (rv - 70) / 120))
        if -110 < x < -40 and -70 < y < 70: mask = 0
        n = noise.noise(Vector((x / 160, y / 160, 0.3))) + 0.5 * noise.noise(Vector((x / 60, y / 60, 2.1)))
        return max(0.0, n) * 14 * mask
    kit.grid_mesh("B_Sand", -1800, 1800, -1800, 2200, 180, 200, zf, m["sand"], c)
    # paths of trodden sand (slightly darker) from the quarry to the village and the river
    path = mat("V3Path", "#C9945A", var=0.1, scale=0.5)
    box("B_PathVillage", (60, 5, 0.04), (-62, -5, 0.02), path, coll_=c)
    box("B_PathRiver", (60, 5, 0.04), (62, 8, 0.02), path, coll_=c)


def river():
    c = coll("B_Nile"); m = M()
    for nm, half, z, mt in (("Bank", 52, 0.05, m["grass"]), ("Water", 24, 0.12, m["water"])):
        bm = bmesh.new(); prev = None
        for i in range(0, 161):
            y = -1600 + i * 25; x = river_x(y) + (6 * math.sin(y / 53) if nm == "Bank" else 0)
            a_ = bm.verts.new((x - half, y, z)); b_ = bm.verts.new((x + half, y, z))
            if prev: bm.faces.new((prev[0], prev[1], b_, a_))
            prev = (a_, b_)
        _bm_to_obj(f"B_{nm}", bm, mt, c, True)
    # palms in clusters along both banks
    n = 0
    for y in range(-700, 1150, 21):
        for side in (-1, 1):
            if R.random() < 0.25: continue
            bx = river_x(y) + side * R.uniform(30, 48)
            for k in range(R.randint(1, 3)):
                kit.palm(f"BP{n}", bx + R.uniform(-5, 5), y + R.uniform(-6, 6), 0.05, R.uniform(8, 13), c,
                         sway=abs(y) < 260, fronds=7); n += 1
    # feluccas drifting on the river
    sail = mat("V3Sail", "#F4EBDA", var=0.05, scale=3); hull = M()["wood"]
    for k, (y0, spd) in enumerate(((-260, 0.05), (40, -0.04), (300, 0.035))):
        root = empty(f"Boat{k}", (river_x(y0), y0, 0.15), coll_=c, rot=(0, 0, 0))
        cyl(f"Boat{k}_hull", 1.6, 1.0, 9, (0, 0, 0.5), hull, rot=(90, 0, 0), parent=root, outline=0.03, coll_=c, seg=10, squash=0.5)
        cyl(f"Boat{k}_mast", 0.12, 0.08, 10, (0, 0.5, 5.5), hull, parent=root, coll_=c, seg=6)
        cyl(f"Boat{k}_sail", 3.5, 0.01, 9, (0.2, -0.6, 6), sail, rot=(0, 0, 0), parent=root, seg=3, smooth=False, squash=0.08, outline=0.03, coll_=c)
        key(root, "location", 1, (river_x(y0), y0, 0.15), "LINEAR")
        y1 = y0 + spd * C.FRAME_END * 10
        key(root, "location", C.FRAME_END, (river_x(y1), y1, 0.15), "LINEAR")


def obelisk(c):
    m = M()
    bm = bmesh.new()
    def hw(y): return 2.1 + (1.35 - 2.1) * (y - C.OB_BASE_Y) / (C.OB_TIP_Y - C.OB_BASE_Y)
    ys = [C.OB_BASE_Y + (C.OB_TIP_Y - C.OB_BASE_Y) * i / 12 for i in range(13)]
    rings = []
    for y in ys:
        w = hw(y)
        rings.append([bm.verts.new((-w, y, FZ)), bm.verts.new((w, y, FZ)), bm.verts.new((w, y, C.OB_TOP)), bm.verts.new((-w, y, C.OB_TOP))])
    for i in range(len(rings) - 1):
        a_, b_ = rings[i], rings[i + 1]
        for k in range(4):
            bm.faces.new((a_[k], a_[(k + 1) % 4], b_[(k + 1) % 4], b_[k]))
    bm.faces.new(list(reversed(rings[0])))
    tip = bm.verts.new((0, C.OB_TIP_Y + 2.2, (FZ + C.OB_TOP) / 2 + 0.3))
    last = rings[-1]
    for k in range(4):
        bm.faces.new((last[k], last[(k + 1) % 4], tip))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = _bm_to_obj("Obelisk", bm, m["granite"], c, False)
    b = ob.modifiers.new("Bevel", "BEVEL"); b.width = 0.06; b.segments = 2
    add_outline(ob, C.OUTLINE["big"])
    ochre = mat("V3Ochre", "#B23A22", var=0.1)
    for s in (-1, 1):   # red-ochre guide lines painted by the ancient masons
        between(f"OchreLine{s}", (s * 1.75, -20.5, C.OB_TOP + 0.005), (s * 1.15, 17.5, C.OB_TOP + 0.005), 0.03, ochre, c, seg=4)
    for k in range(7):
        y = -18 + k * 5.5
        between(f"OchreTick{k}", (-hw(y) + 0.3, y, C.OB_TOP + 0.006), (hw(y) - 0.3, y, C.OB_TOP + 0.006), 0.02, ochre, c, seg=4)
    return hw


def crack(hw, c):
    ink = mat("V3Crack", "#120C0A", var=0.0)
    y0 = 4.0; w = hw(y0)
    pts = [Vector((-w, y0 + 0.2, C.OB_TOP + 0.01))]
    for k in range(1, 9):
        pts.append(Vector((-w + 2 * w * k / 9, y0 + R.uniform(-0.45, 0.45), C.OB_TOP + 0.01)))
    pts.append(Vector((w, y0 - 0.15, C.OB_TOP + 0.01)))
    side = [Vector((w + 0.01, y0 - 0.15, C.OB_TOP - 0.6 * k)) + Vector((0, R.uniform(-.2, .2), 0)) for k in range(7)]
    side2 = [Vector((-w - 0.01, y0 + 0.2, C.OB_TOP - 0.6 * k)) + Vector((0, R.uniform(-.2, .2), 0)) for k in range(7)]
    segs = list(zip(pts, pts[1:])) + list(zip(side, side[1:])) + list(zip(side2, side2[1:]))
    order = [5, 4, 6, 3, 7, 2, 8, 1, 9, 0, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21]   # splits out from the middle
    for k, (p0, p1) in enumerate(segs):
        sg = between(f"Crack{k}", p0, p1, 0.035, ink, c, seg=4)
        f = C.CRACK + order.index(k) // 2 if k in order else C.CRACK + 6
        key(sg, "scale", f - 1, (0, 0, 0), "CONSTANT"); key(sg, "scale", f, (1, 1, 1), "CONSTANT")
    for k, p in enumerate(pts[1:-1:2]):
        fx.dust(f"CrackDust{k}", p, C.CRACK + k, c, n=6, spread=0.8, size=0.12, rise=0.6, col="#D9B7AA")
        fx.chips(f"CrackChip{k}", p + Vector((0, 0, 0.02)), C.CRACK + k, c, n=6, speed=0.06)


def quarry():
    c = coll("B_Quarry"); m = M()
    for nm, size, loc in (("L", (32 - TX, 96, Z5), (-(32 + TX) / 2, 0, Z5 / 2)), ("R", (32 - TX, 96, Z5), ((32 + TX) / 2, 0, Z5 / 2)),
                          ("F", (2 * TX, 24, Z5), (0, -36, Z5 / 2)), ("Bk", (2 * TX, 24, Z5), (0, 36, Z5 / 2)),
                          ("Floor", (2 * TX, 48, FZ), (0, 0, FZ / 2))):
        box(f"Bedrock{nm}", size, loc, m["bedrock"], outline=C.OUTLINE["big"] if nm != "Floor" else 0, coll_=c)
    H = Z5 - FZ
    kit.rock_face("WallL", (-TX - 0.12, -24, FZ), (0, 1, 0), (0, 0, 1), 96, 10, 48, H, 0.16, m["bedrock"], c, seed=1)
    kit.rock_face("WallR", (TX + 0.12, 24, FZ), (0, -1, 0), (0, 0, 1), 96, 10, 48, H, 0.16, m["bedrock"], c, seed=2)
    kit.rock_face("WallF", (TX, -24.12, FZ), (-1, 0, 0), (0, 0, 1), 16, 10, 2 * TX, H, 0.16, m["bedrock"], c, seed=3)
    kit.rock_face("WallB", (-TX, 24.12, FZ), (1, 0, 0), (0, 0, 1), 16, 10, 2 * TX, H, 0.16, m["bedrock"], c, seed=4)
    # pounded, uneven trench floor
    kit.rock_face("FloorL", (-TX, -24, FZ + 0.01), (0, 1, 0), (1, 0, 0), 48, 4, 48, TX - 1.9, 0.08, m["bedrock"], c, seed=5)
    kit.rock_face("FloorR", (1.9, -24, FZ + 0.01), (0, 1, 0), (1, 0, 0), 48, 4, 48, TX - 1.9, 0.08, m["bedrock"], c, seed=6)
    hw = obelisk(c)
    crack(hw, c)
    # rubble slopes on the outer plateau edges
    n = 0
    for k in range(90):
        t = R.uniform(-1, 1)
        x, y = R.choice(((32.5, t * 48), (-32.5, t * 48), (t * 32, 48.5), (t * 32, -48.5)))
        kit.boulders(f"Rubble{n}", x + R.uniform(-1.5, 1.5), y + R.uniform(-1.5, 1.5), 0, c, big=R.uniform(1.0, 2.2)); n += 1
    return hw


def dress_quarry():
    """Plateau rims, trench floor: chips, rock clusters, skids, levers, rope coils, baskets, crates, jars, pounders,
    ladders, hanging ropes, shade shelters - leaving the carriers' walking lanes clear."""
    c = coll("B_Dress")
    lanes = (11.0, 19.0)
    kinds = ["skid", "lever", "rope", "basket", "basket", "crate", "pounder", "pounder", "jar", "boulders", "scrub"]
    n = 0
    for side in (-1, 1):
        kit.chips_field(f"Rim{side}", side * (TX + 0.3), side * 10, -46, 46, Z5, 320, c)
        kit.chips_field(f"RimFar{side}", side * 12, side * 31, -46, 46, Z5, 260, c)
        kit.chips_field(f"Fl{side}", side * 2.15, side * (TX - 0.1), -23.5, 23.5, FZ + 0.08, 120, c)
        for k in range(95):
            x = side * R.uniform(TX + 0.6, 31); y = R.uniform(-46, 46)
            if any(abs(abs(x) - L) < 1.1 for L in lanes): continue
            kit.prop(kinds[k % len(kinds)], f"Q{n}", x, y, Z5, c); n += 1
        for k in range(5):    # shade shelters
            x = side * R.uniform(6, 9.5) if k % 2 else side * R.uniform(14, 17); y = -36 + k * 17 + R.uniform(-3, 3)
            for dx in (-1.2, 1.2):
                for dy in (-1.2, 1.2):
                    cyl(f"Shade{side}{k}{dx}{dy}", 0.06, 0.06, 2.3, (x + dx, y + dy, Z5 + 1.15), M()["wood"], outline=0.01, coll_=c, seg=6)
            box(f"ShadeCloth{side}{k}", (2.9, 2.9, 0.05), (x, y, Z5 + 2.32), R.choice(M()["cloths"]), rot=(4, 0, 0), outline=0.015, coll_=c)
        for k in range(4):    # ladders down into the trench
            y = -20 + k * 12 + side * 2
            kit.ladder(f"Lad{side}{k}", (side * (TX - 0.35), y, FZ), (side * (TX + 0.35), y, Z5 + 0.9), c)
        for k in range(6):    # ropes hanging into the trench
            y = -21 + k * 8.4 + side
            p0 = Vector((side * (TX + 0.6), y, Z5 + 0.05)); p1 = Vector((side * (TX - 0.3), y + 0.2, 1.6))
            between(f"HangRope{side}{k}", p0, p0 + Vector((-side * 0.7, 0, 0)), 0.03, M()["rope"], c, seg=6)
            between(f"HangRope{side}{k}b", p0 + Vector((-side * 0.7, 0, 0)), p1, 0.03, M()["rope"], c, seg=6)
    for k in range(14):
        side = (-1, 1)[k % 2]
        kit.prop("pounder" if k % 3 else "basket", f"QF{k}", side * CX + R.uniform(-0.3, 0.3), R.uniform(-22, 22), FZ, c)


def dress_desert():
    c = coll("B_Desert")
    n = 0
    while n < 330:
        a_ = R.uniform(0, 2 * math.pi); d = R.uniform(36, 260)
        x, y = math.cos(a_) * d, math.sin(a_) * d
        if abs(x) < 36 and abs(y) < 52: continue                    # plateau
        if -105 < x < -42 and -62 < y < 62 and R.random() < 0.8: continue   # village (some scrub allowed)
        if abs(x - river_x(y)) < 60: continue                         # river + banks
        k = n % 5
        if k in (0, 3): kit.cactus(f"DC{n}", x, y, 0, c)
        elif k == 1: kit.scrub(f"DS{n}", x, y, 0, c, big=R.uniform(0.8, 1.6))
        else: kit.boulders(f"DB{n}", x, y, 0, c, big=R.uniform(1.0, 2.6))
        n += 1


def village():
    c = coll("B_Village")
    n = 0
    for row, x0 in enumerate((-52, -66, -82, -96)):
        for k in range(5):
            y = -44 + k * 21 + R.uniform(-4, 4) + (8 if row % 2 else 0)
            hat = (row == 1 and k == 2)
            kit.awning_house(f"House{n}", x0 + R.uniform(-2, 2), y, 0, -90 if row % 2 == 0 else 90, c, hat=hat); n += 1
    for k in range(40):   # village clutter
        kit.prop(R.choice(("jar", "basket", "crate", "scrub", "boulders")), f"V{k}", R.uniform(-100, -48), R.uniform(-55, 60), 0, c)
    for k in range(10):
        kit.palm(f"VP{k}", R.uniform(-104, -46), R.uniform(-60, 60), 0, R.uniform(7, 10), c, sway=True, fronds=7)


def far():
    c = coll("B_Far")
    for i in range(26):
        a_ = math.radians(R.uniform(100, 440)); d = R.uniform(650, 1500)
        x, y = math.cos(a_) * d, math.sin(a_) * d
        if abs(x - river_x(y)) < 200: continue
        kit.mesa(f"Mesa{i}", x, y, R.uniform(60, 140), R.uniform(40, 110), c)
    kit.pylon_temple("TempleE", river_x(320) + 120, 320, 90, c, 1.0)
    kit.pylon_temple("TempleS", river_x(-380) + 110, -380, 80, c, 0.8)
    pyr = kit.M()["temple"]
    cyl("FarPyramid", 120, 0.5, 110, (-380, 1500, 55), pyr, rot=(0, 0, 45), seg=4, smooth=False, outline=C.OUTLINE["far"], coll_=c)
    kit.sky_clouds(0, 0, coll("B_Sky"), n=18)
    kit.cloud_bank("BankB", 70, -160, 132, coll("B_Sky"))


def crews():
    c = coll("B_Crews")
    # left trench: pounding crew; the lead (y 2.5) sees the crack
    Lys = [-18, -12, -6, 2.5, 9, 15]
    offs = [5, 14, 22, 9, 18, 1]
    for i, (y, off) in enumerate(zip(Lys, offs)):
        lead = (y == 2.5)
        w = P.worker(f"TL{i}", (-CX, y, FZ), 0, c, kilt="#EDE3CF", gear="band" if i % 2 else "cap",
                     gear_col=("#F2B33D", "#C8432F", "#2A9D8F")[i % 3], brows="angry", mouth="open" if lead else "grit")
        hits = list(range(off + 26 * 2, C.CRACK, C.POUND_PERIOD))
        ball = P.pound(w, (-CX, y, FZ), 0, hits, c, freeze=C.CRACK)
        if lead:
            mouth = bpy.data.objects.get(f"{w.name}_mouth")
            if mouth:
                key(mouth, "scale", 1, (0.6, 1, 0.35), "CONSTANT")
                key(mouth, "scale", C.CRACK + 4, (0.6, 1, 0.35), "BEZIER")
                key(mouth, "scale", C.CRACK + 12, (1.25, 1, 2.4), "BEZIER")
            fx.sweat(f"{w.name}", w.head, 880, 1120, c, every=34)
            # freeze, look up at the crack, arms fall, ball drops
            w.head_look(C.CRACK + 4, tilt=-4, turn=0); w.head_look(C.CRACK + 14, tilt=-22, turn=12)
            w.arm_rest("L", C.CRACK + 30, -4, 10, -8); w.arm_rest("R", C.CRACK + 30, -4, 10, -8)
            key(ball, "location", C.CRACK + 30, ball.location.copy())
            P._eval(C.CRACK + 30)
            key(ball, "location", C.CRACK + 38, (-CX + 0.2, y - 0.55, FZ + 0.17))
        else:
            w.head_look(C.CRACK + 8, tilt=-15, turn=(20 if y < 2.5 else -20))
        # walk away along the trench toward the front end
        end = Vector((-CX + R.uniform(-0.25, 0.25), -23.0 + 1.25 * i, FZ))
        start = Vector((-CX, y, FZ))
        f0 = C.WALK_AWAY + i * 3
        dist = (start - end).length
        key(w.hips, "rotation_euler", f0, (0, 0, 0))
        if not lead:
            P._eval(f0); key(ball, "location", f0, ball.location.copy())
            key(ball, "location", f0 + 8, (-CX + 0.25, y - 0.6, FZ + 0.17))
        P.walk_path(w, [start, end], f0, f0 + max(40, int(dist / 1.05 * C.FPS)))
    # right trench: mixed work for the glide shot
    Rys = [-16, -10, -4, 3, 10, 16]
    for i, y in enumerate(Rys):
        face = 0 if i % 2 == 0 else -90
        w = P.worker(f"TR{i}", (CX, y, FZ), face, c, gear=("cap", "band", "hair")[i % 3], gear_col="#E8DCC4",
                     brows="angry" if i % 2 else "neutral", mouth="grit" if i % 3 == 0 else "flat")
        fx.sweat(w.name, w.head, 700 + i * 7, 900, c, every=38)
        if i in (1, 4):
            P.pound(w, (CX, y, FZ), face, list(range(24 + i * 5, C.FRAME_END, 30)), c, reach=0.6, ball_r=0.14)
        elif i in (2, 5):
            P.crouch(w, 1); w.arm_rest("L", 1, -40, 10, -60); w.arm_rest("R", 1, -40, -5, -60)
            for f in range(10, C.FRAME_END, 20):   # chip at the wall foot with a hand pick
                w.arm_rest("R", f, -70, -5, -40); w.arm_rest("R", f + 8, -20, -5, -90)
            P.wipe_sweat(w, [745 + i * 4, 830 + i * 4], "L")
        else:
            P.breathe(w, 1, C.FRAME_END, period=30, amp=0.02)
            w.arm_rest("L", 1, -10, 8, -20); w.arm_rest("R", 1, -10, 8, -20)
            P.wipe_sweat(w, [728 + i * 6, 790 + i * 6, 850], "R")
    # back rim crew pounding the rock top (continuous)
    for i, x in enumerate((-3.0, -1.5, 0.0, 1.5, 3.0)):
        w = P.worker(f"RC{i}", (x, 26.6, Z5), 0, c, gear="band", gear_col=("#C8432F", "#2E6FB5", "#F2B33D")[i % 3],
                     brows="angry", mouth="grit", width=R.uniform(1.05, 1.25))
        off = (2 + i * 5) % 24
        P.pound(w, (x, 26.6, Z5), 0, list(range(off + 24, C.FRAME_END, 24)), c, dust_col="#D6B6A6")
        fx.sweat(w.name, w.head, 960 + i * 5, 1060, c, every=30)
    # basket carriers on the rim lanes
    for i, (x, ya, yb) in enumerate(((-11, -42, 40), (11, 40, -42), (-19, -38, 42), (19, -40, 38), (-11, 30, -30), (11, -25, 25))):
        w = P.worker(f"Car{i}", (x, ya, Z5), 0, c, gear="hair" if i % 2 else "cap", gear_col="#E8DCC4")
        P.loop_walk(w, (x, ya, Z5), (x, yb, Z5), c, f0=1 + i * 9, carry=True)
    # hoist team: tripod over the right trench lifting dust baskets
    tri = Vector((TX + 0.6, -7.0, Z5))
    for k, d in enumerate(((0, -1.2), (1.2, 0.6), (-0.2, 1.2))):
        between(f"Tripod{k}", tri + Vector((d[0], d[1], 0)), tri + Vector((-0.4, 0, 3.6)), 0.07, M()["wood"], c, outline=0.012, seg=6)
    top = tri + Vector((-0.4, 0, 3.6))
    bas = cyl("HoistBasket", 0.3, 0.24, 0.36, (0, 0, 0), M()["reed"], coll_=c, outline=0.015, seg=12)
    rope = None
    for f in range(1, C.FRAME_END + 120, 120):
        key(bas, "location", f, (top.x, top.y, FZ + 0.3)); key(bas, "location", f + 55, (top.x, top.y, Z5 + 0.8))
        key(bas, "location", f + 65, (top.x, top.y, Z5 + 0.8)); key(bas, "location", f + 110, (top.x, top.y, FZ + 0.3))
    between("HoistRope", top, Vector((top.x, top.y, FZ + 0.5)), 0.025, M()["rope"], c, seg=6)
    for k in range(3):
        p = Vector((TX + 2.6 + k * 1.0, -7.0 + (k - 1) * 0.3, Z5))
        w = P.worker(f"Haul{k}", p, -90, c, gear="cap", gear_col="#F3EBDD", brows="angry", mouth="grit")
        P.haul(w, 1 + k * 5, C.FRAME_END, period=60,
               hand_pts=(top + Vector((2.0 + k, 0, -2.4)), top + Vector((1.6 + k, 0, -2.2))))
    between("HaulRope", top, top + Vector((5.5, 0, -2.6)), 0.03, M()["rope"], c, seg=6)
    # overseer with staff on the left rim
    o = P.worker("Overseer", (-6.5, 5.5, Z5), 90, c, gear="stripe", gear_col="#1F4FA0", extras=("sash",), brows="skeptic")
    cyl("Staff", 0.035, 0.035, 2.0, (0, 0, -0.3), M()["wood"], coll_=c, parent=o.el["L"], seg=6)
    P.signal(o, 1, C.FRAME_END, period=46)
    # villagers + tiny far figures
    for k in range(6):
        x = (-59, -74, -89)[k % 3]
        w = P.worker(f"Vil{k}", (x, -50, 0), 0, c, gear="hair", kilt=("#E8DCC4", "#C8432F", "#2E6FB5")[k % 3])
        P.loop_walk(w, (x, -50 + k * 6, 0), (x, 48 - k * 5, 0), c, f0=1 + k * 11)
    body = mat("TinyLinen", "#F1E7D4", var=0.05); skin = mat("TinySkin", "#8A5A3C", var=0.05)
    for k in range(40):
        a_ = R.uniform(0, 2 * math.pi); d = R.uniform(40, 160)
        x, y = math.cos(a_) * d, math.sin(a_) * d
        if abs(x) < 36 and abs(y) < 52: continue
        root = empty(f"Tiny{k}", (x, y, 0), coll_=c)
        cyl(f"Tiny{k}_b", 0.22, 0.17, 1.1, (0, 0, 0.55), body, parent=root, coll_=c, seg=8)
        sphere(f"Tiny{k}_h", (0.15, 0.15, 0.17), (0, 0, 1.28), skin, parent=root, coll_=c, seg=8, rings=6)
        d2 = Vector((R.uniform(-1, 1), R.uniform(-1, 1), 0)).normalized() * R.uniform(20, 45)
        key(root, "location", 1, (x, y, 0), "LINEAR"); key(root, "location", C.FRAME_END, (x + d2.x, y + d2.y, 0), "LINEAR")


def build_dynamic():
    crews()


def build_static():
    ground(); river(); quarry(); dress_quarry(); dress_desert(); village(); far()
