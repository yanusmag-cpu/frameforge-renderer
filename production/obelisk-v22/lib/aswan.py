"""Aswan granite quarry: the Unfinished Obelisk lying in its trench, pounding crews, the crack, mudbrick village,
the Nile with palms, a pyramid block for scale, distant monuments - plus the warm desert world around it."""
import bpy, bmesh, math, random
from mathutils import Vector
import config as C
from .util import mat, emit_mat, stone_mat, box, sphere, cyl, between, empty, coll, key, hexc
from .characters import Worker, FA
from . import environment as E
from . import landmarks as LM

R = random.Random(5)
Z5 = C.PLATEAU_Z
OB_BASE_Y, OB_TIP_Y = -21.8, 21.0
HW_BASE, HW_TIP = 2.1, 1.35          # obelisk half-widths
TOP = Z5 + 0.06                       # obelisk top face (just proud of the rock so it reads)
FLOOR = 0.4

def hw_at(y):
    t = (y - OB_BASE_Y) / (OB_TIP_Y - OB_BASE_Y)
    return HW_BASE + (HW_TIP - HW_BASE) * t

def granite():
    return stone_mat("AswanGranite", [(0.3, "#9A6A60"), (0.42, "#C9918A"), (0.62, "#E0ADA2"), (0.78, "#F4D6CC")],
                     scale=22.0, cracks=0.4, violet=0.35, rim=0.18)

def bedrock_mat():
    return stone_mat("Bedrock", [(0.25, "#4F4038"), (0.5, "#6E5A4E"), (0.75, "#8E7766")], scale=1.2,
                     cracks=0.3, violet=0.4)

def quarry():
    c = coll("Quarry")
    g, bed = granite(), bedrock_mat()
    o = C.OUTLINE["struct"] * 0.5
    ty0, ty1 = OB_BASE_Y - 0.8, OB_TIP_Y + 2.3
    xo = HW_BASE + 0.8
    # plateau of bedrock with the trench cut into it
    box("RockL", (24 - xo, ty1 - ty0, Z5), (-(24 + xo) / 2, (ty0 + ty1) / 2, Z5 / 2), bed, bevel=0.25, outline=o, coll_=c)
    box("RockR", (24 - xo, ty1 - ty0, Z5), ((24 + xo) / 2, (ty0 + ty1) / 2, Z5 / 2), bed, bevel=0.25, outline=o, coll_=c)
    box("RockBack", (48, ty0 + 34, Z5), (0, (ty0 - 34) / 2, Z5 / 2), bed, bevel=0.6, outline=o, coll_=c)
    box("RockFront", (48, 34 - ty1, Z5), (0, (ty1 + 34) / 2, Z5 / 2), bed, bevel=0.6, outline=o, coll_=c)
    box("TrenchFloor", (2 * xo, ty1 - ty0, FLOOR), (0, (ty0 + ty1) / 2, FLOOR / 2), bed, coll_=c)
    for k in range(10):   # eroded skirts so the plateau meets the sand naturally
        a = k * 0.628
        sphere(f"Skirt{k}", (8, 8, 2.2), (math.cos(a) * 24, math.sin(a) * 34, 0.0), bed, seg=16, rings=8, coll_=c)
    # the obelisk: tapered shaft + pyramidion, top face just below the rock surface
    bm = bmesh.new()
    vs = []
    for y, hw in ((OB_BASE_Y, HW_BASE), (OB_TIP_Y, HW_TIP)):
        for x, z in ((-hw, FLOOR), (hw, FLOOR), (hw, TOP), (-hw, TOP)):
            vs.append(bm.verts.new((x, y, z)))
    for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("Obelisk"); bm.to_mesh(me); bm.free(); me.materials.append(g)
    ob = bpy.data.objects.new("Obelisk", me); c.objects.link(ob)
    b = ob.modifiers.new("Bevel", "BEVEL"); b.width = 0.12; b.segments = 2
    from .util import add_outline
    add_outline(ob, 0.09)
    cyl("Pyramidion", HW_TIP * 1.4142, 0.05, 1.6, (0, OB_TIP_Y + 0.8, (FLOOR + TOP) / 2), g, rot=(-90, 45, 0),
        seg=4, smooth=False, outline=0.09, coll_=c)
    # pounding marks: rows of scoops along the trench walls + rope, baskets, ladders, scaffold at the rim
    dark = mat("PoundMark", "#4E3833", var=0.0)
    for k in range(60):
        side = 1 if k % 2 else -1
        y = R.uniform(ty0 + 1, ty1 - 1)
        sphere(f"Scoop{k}", (0.12, 0.35, 0.25), (side * (xo - 0.02), y, R.uniform(1.0, 4.4)), dark, coll_=c, seg=8, rings=6)
    wood, rope = mat("Wood", C.PAL["wood"]), mat("Rope", C.PAL["rope"])
    bsk = mat("Basket", "#C99B55", var=0.25, scale=40)
    for k, (x, y) in enumerate(((-4.5, -14), (4.2, -6), (-4.0, 9), (4.6, 17), (-6.5, -26), (7.0, 26))):
        cyl(f"RimBasket{k}", 0.3, 0.38, 0.4, (x, y, Z5 + 0.2), bsk, outline=0.02, coll_=c)
        cyl(f"RimRope{k}", 0.4, 0.4, 0.18, (x + 0.9, y + 0.5, Z5 + 0.09), rope, outline=0.02, coll_=c)
    for k, y in enumerate((-17, -1, 13)):
        for s in (-1, 1):
            between(f"Ladder{k}{s}", (s * (xo - 0.15), y - 0.25, FLOOR), (s * (xo + 0.25), y - 0.25, Z5 + 0.8), 0.04, wood, c, 0.012)
            between(f"Ladder{k}{s}b", (s * (xo - 0.15), y + 0.25, FLOOR), (s * (xo + 0.25), y + 0.25, Z5 + 0.8), 0.04, wood, c, 0.012)
    for k in range(4):   # shade frames at the rim
        x, y = (-6.5, -6.5, 6.5, 6.5)[k], (-18, 8, -4, 18)[k]
        for i, (dx, dy) in enumerate(((-1.2, -1), (1.2, -1), (-1.2, 1), (1.2, 1))):
            cyl(f"Shade{k}P{i}", 0.06, 0.06, 2.6, (x + dx, y + dy, Z5 + 1.3), wood, outline=0.015, coll_=c)
        box(f"Shade{k}Roof", (2.9, 2.5, 0.05), (x, y, Z5 + 2.6), mat("ClothRed", C.PAL["linen"]), outline=0.015, coll_=c)
    # a regular pyramid block for scale (≈2.5 t) beside the base end
    box("PyramidBlock", (1.3, 1.3, 1.3), (-6.2, -24.5, Z5 + 0.65), mat("LimeBlock", C.PAL["limestone"]), bevel=0.05,
        outline=C.OUTLINE["prop"], coll_=c, rot=(0, 0, 8))
    for s in (-1, 1):
        box(f"PBSledge{s}", (0.18, 2.0, 0.16), (-6.2 + s * 0.45, -24.5, Z5 + 0.08), wood, outline=0.02, coll_=c, rot=(0, 0, 8))
    crack()

def crack():
    """Jagged crack across the obelisk near its middle: grows in on CRACK with dust and chips."""
    c = coll("Quarry")
    ink = mat("CrackInk", "#1D1414", var=0.0)
    y0 = 4.2
    pts = [(-hw_at(y0) - 0.02, y0 - 0.3)]
    x = -hw_at(y0)
    while x < hw_at(y0):
        x += R.uniform(0.25, 0.45); pts.append((min(x, hw_at(y0) + 0.02), y0 + R.uniform(-0.35, 0.35)))
    root = empty("CrackRoot", (0, 0, TOP + 0.012), coll_=c)
    for i in range(len(pts) - 1):
        a, b = Vector((*pts[i], 0)), Vector((*pts[i + 1], 0))
        seg = between(f"Crack{i}", a, b, 0.035, ink, coll_=c, parent=root, seg=4)
        f = C.CRACK + i
        key(seg, "scale", 1, (0, 0, 0), "CONSTANT")
        key(seg, "scale", f, (0, 0, 0), "CONSTANT")
        key(seg, "scale", f + 2, (1, 1, 1), "LINEAR")
    for s in (-1, 1):   # running down both side faces
        sx = s * (hw_at(y0) + 0.01)
        seg = between(f"CrackSide{s}", (sx, y0, TOP), (sx, y0 + 0.4, TOP - 2.6), 0.035, ink, coll_=c, seg=4)
        key(seg, "scale", C.CRACK + 3, (0, 0, 0), "CONSTANT"); key(seg, "scale", C.CRACK + 7, (1, 1, 1), "LINEAR")
    from .stations import _dust
    _dust("CrackDust", Vector((0, y0, TOP + 0.1)), C.CRACK, c, n=22, spread=2.6, size=0.09, rise=1.1, col="#CDB3AA")
    _dust("CrackChips", Vector((0, y0, TOP + 0.05)), C.CRACK, c, n=14, spread=1.8, size=0.04, rise=0.5, col="#8A5F58")

def pounder(name, pos, facing, hits, c, ground_z, target_dist=0.75, skin=0, gear="band", gc="#F2B33D",
            brows="angry", mouth="grit", stop=None, walk_dir=None):
    """A worker lifting a dolerite ball overhead and slamming it down in front of him on every hit frame."""
    dol = stone_mat("Dolerite", [(0.3, "#1E2226"), (0.6, "#3B4147"), (0.85, "#5C646B")], scale=18, violet=0.3)
    w = Worker(name, (pos[0], pos[1], ground_z), facing_deg=facing, skin=skin, kilt="#EDE3CF", gear=gear,
               gear_col=gc, brows=brows, mouth=mouth, width=R.uniform(1.0, 1.2), beard=R.random() < 0.4, c=c)
    w.legs(1, l=-16, r=12, kl=22, kr=8)
    ball = sphere(f"{name}Ball", (0.17, 0.17, 0.17), (0, 0, 0), dol, coll_=c, outline=0.012, seg=18, rings=10)
    a = math.radians(facing)
    fwd = Vector((math.sin(a), -math.cos(a), 0))
    base = Vector((pos[0], pos[1], ground_z))
    hit = base + fwd * target_dist + Vector((0, 0, 0.2))
    over = base - fwd * 0.15 + Vector((0, 0, 2.35))
    low = base + fwd * 0.35 + Vector((0, 0, 0.95))
    seq = [(1, low, 1, 20)]
    for I in hits:
        seq += [(I - 13, over, 1, 2), (I - 9, over + Vector((0, 0, 0.06)), 1, 0), (I, hit, 0.8, 34),
                (I + 3, hit + Vector((0, 0, 0.1)), 1.08, 30), (I + 7, low, 1, 22)]
    scene = bpy.context.scene
    for f, p, sq, lean in seq:
        if stop and f > stop: break
        interp = "LINEAR" if any(f == I - 9 for I in hits) else "BEZIER"
        key(ball, "location", f, p, interp)
        key(ball, "scale", f, (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq), interp)
        key(w.hips, "rotation_euler", f, (math.radians(lean), 0, 0), interp)
        scene.frame_set(f); bpy.context.view_layer.update()
        side = Vector((math.cos(a), math.sin(a), 0)) * 0.19
        w.ik("L", p + side, f, pole=(0.8, 0.2, -1), interp=interp)
        w.ik("R", p - side, f, pole=(0.8, 0.2, -1), interp=interp)
    from .stations import _dust
    for n, I in enumerate(hits):
        if stop and I > stop: break
        _dust(f"{name}Dust{n}", hit + Vector((0, 0, -0.1)), I, c, n=3, spread=0.4, size=0.1, rise=0.3, col="#C9A79A")
    return w, ball

def crews():
    c = coll("Crews")
    # trench crew A (both sides of the obelisk), staggered rhythms; they stop and walk away after the crack
    spots = [(1, -17), (1, -3), (1, 9), (1, 17), (-1, -12), (-1, 2), (-1, 14)]
    for i, (s, y) in enumerate(spots):
        x = s * (hw_at(y) + 0.45)
        off = (i * 7) % 30
        hits = list(range(30 + off, C.CRACK - 6, 30))
        if (s, y) == (1, 9):
            hits = sorted(set(hits + [915, 945]))
        lead = (s, y) == (-1, 2)
        w, ball = pounder(f"TrenchW{i}", (x, y), 180, hits, c, FLOOR, target_dist=0.7, skin=i, gear=("band", "hair", "cap")[i % 3],
                          gc=("#F2B33D", "#000000", "#F3EBDD")[i % 3], mouth="open" if lead else "grit",
                          brows="raised" if lead else "angry", stop=C.CRACK)
        if lead:   # head snaps toward the crack, jaw drops
            w.head_look(C.CRACK + 2, tilt=-6, turn=-25)
            w.head_look(C.CRACK + 10, tilt=-14, turn=-35)
        if (s, y) == (1, -3):   # the sweaty one in the low trench shot wipes his brow
            for f in (812, 850):
                w.arm_rest("R", f, fwd_deg=-150, out_deg=30, bend_deg=-130)
                w.arm_rest("R", f + 18, fwd_deg=-20, out_deg=10, bend_deg=-30)
        # after the crack: drop the ball, turn around and walk out along the trench
        key(ball, "location", C.CRACK + 12, (x + s * 0.2, y - 0.3, FLOOR + 0.17))
        key(w.root, "rotation_euler", C.WALK_AWAY, (0, 0, math.radians(180)))
        key(w.root, "rotation_euler", C.WALK_AWAY + 6, (0, 0, 0))
        key(w.root, "location", C.WALK_AWAY + 6, (x, y, FLOOR), "LINEAR")
        key(w.root, "location", C.FRAME_END, (x, y - 14, FLOOR), "LINEAR")
        w.walk(C.WALK_AWAY + 6, C.FRAME_END, period=26, stride=14)
        w.arm_rest("L", C.WALK_AWAY, fwd_deg=8, out_deg=8, bend_deg=-15)
        w.arm_rest("R", C.WALK_AWAY, fwd_deg=-8, out_deg=8, bend_deg=-15)
    # rim crew B keeps pounding the rock at the tip end for the whole film
    for i, x in enumerate((-3.2, -1.0, 1.2, 3.4)):
        hits = list(range(20 + i * 8, C.FRAME_END, 32))
        pounder(f"RimW{i}", (x, 27.0), 180, hits, c, Z5, target_dist=0.8, skin=i + 3,
                gear=("cap", "band", "hair", "cap")[i], gc=("#2A9D8F", "#C8432F", "#000000", "#F2B33D")[i])
    # overseers + walkers on the rock and the sand
    for i, (x, y, fd) in enumerate(((-7.5, -8, -90), (7.5, 4, 90), (-9, 20, -60))):
        o = Worker(f"Overseer{i}", (x, y, Z5), facing_deg=fd, skin=i + 1, gear="stripe", gear_col="#1F4FA0",
                   brows="skeptic", mouth="open", beard=True, extras=("sash",), c=c)
        o.arm_rest("L", 1, fwd_deg=-70, out_deg=20, bend_deg=-20); o.arm_rest("R", 1, fwd_deg=-10, out_deg=35, bend_deg=-95)
        o.idle(1, C.FRAME_END, period=50)

def village(m):
    """Mudbrick houses with flat roofs, awnings and ladders between the quarry and the Nile (+ the hard hat)."""
    c = coll("Village")
    mud = stone_mat("Mudbrick", [(0.3, "#9A6B42"), (0.6, "#B8875A"), (0.85, "#CFA272")], scale=1.5,
                    brick=(0.6, 0.25, 0.02), violet=0.45)
    dark = mat("Doorway", "#2C1D12", var=0.0)
    wood = mat("Wood", C.PAL["wood"])
    for i in range(16):
        x, y = 39 + (i % 3) * 4.4 + R.uniform(-0.6, 0.6), -42 + (i // 3) * 13 + R.uniform(-2, 2)
        w, d, h = R.uniform(3.2, 4.2), R.uniform(3.2, 4.6), R.uniform(2.6, 3.8)
        e = empty(f"House{i}", (x, y, 0), coll_=c, rot=(0, 0, R.choice((0, 90, 180, 270)) + R.uniform(-4, 4)))
        box(f"House{i}Body", (w, d, h), (0, 0, h / 2), mud, parent=e, bevel=0.1, outline=0.04, coll_=c)
        box(f"House{i}Parapet", (w + 0.15, d + 0.15, 0.25), (0, 0, h + 0.12), mud, parent=e, outline=0.03, coll_=c)
        box(f"House{i}Door", (0.8, 0.05, 1.6), (R.uniform(-0.6, 0.6), -d / 2 - 0.01, 0.8), dark, parent=e, coll_=c)
        box(f"House{i}Win", (0.45, 0.05, 0.4), (R.uniform(-1, 1), -d / 2 - 0.01, h * 0.7), dark, parent=e, coll_=c)
        if i % 2 == 0:
            cloth = mat(("ClothRed", "ClothBlue")[i % 4 // 2], C.PAL["linen"])
            box(f"House{i}Awning", (1.8, 1.2, 0.04), (0, -d / 2 - 0.6, 2.1), cloth, parent=e, rot=(-12, 0, 0),
                outline=0.02, coll_=c)
            for s in (-1, 1):
                cyl(f"House{i}AwP{s}", 0.04, 0.04, 2.0, (s * 0.85, -d / 2 - 1.15, 1.0), wood, parent=e, coll_=c)
        if i % 3 == 1:
            between(f"House{i}Ladder", (w / 2 + 0.3, -0.5, 0), (w / 2 + 0.05, -0.5, h + 0.3), 0.04, wood, c, 0.01, e)
        if i == 7:   # hidden easter egg: a modern yellow hard hat on a roof ledge
            hat = mat("HatEgg", "#FFC915", rough=0.35, spec=0.5)
            sphere("EggHardHat", (0.17, 0.17, 0.12), (w / 2 - 0.15, -d / 2 + 0.15, h + 0.3), hat, parent=e, coll_=c,
                   outline=0.01)
            cyl("EggHardHatBrim", 0.2, 0.2, 0.02, (w / 2 - 0.15, -d / 2 + 0.11, h + 0.26), hat, parent=e, coll_=c)
    for i in range(14):   # village palms + jars
        E._palm(m, f"VPalm{i}", R.uniform(36, 54), R.uniform(-50, 30), R.uniform(7, 12), c, leaves=8, outline=0.03)

def walkers():
    c = coll("QuarryWalkers")
    kilts = ["#F3EBDD", "#E8DCC4", "#DCC9A5", "#C9DDE8"]
    for n in range(14):
        x0 = (-16, -10.5, 10.5, 16)[n % 4]; y0 = -31 + (n // 4) * 9 + (n % 2) * 3
        a, b = Vector((x0, y0, Z5)), Vector((x0, y0 + 26, Z5))
        if n % 3 == 2: a, b = b, a
        d = (b - a).normalized()
        w = Worker(f"QW{n}", a, facing_deg=math.degrees(math.atan2(d.x, -d.y)), skin=n % 6, kilt=kilts[n % 4],
                   gear=("cap", "hair", "band", "stripe")[n % 4], gear_col=("#F3EBDD", "#000000", "#C8432F", "#2E6FB5")[n % 4],
                   brows="neutral", mouth=("flat", "open")[n % 2], c=c)
        key(w.root, "location", 1, a, "LINEAR"); key(w.root, "location", C.FRAME_END, b, "LINEAR")
        w.walk(1 + n * 3, C.FRAME_END, period=30, stride=10, bob=0.02)
        if n % 2:
            cyl(f"QW{n}Basket", 0.26, 0.32, 0.24, (0, 0, 0.4), mat("Basket", "#C99B55"), parent=w.head, coll_=c, outline=0.01)
            w.arm_rest("L", 1, fwd_deg=-170, out_deg=15, bend_deg=-60)
    for i, (x, y, col) in enumerate(((-12, -28, "#B8312A"), (12, -28, "#1F4FA0"), (-12, 30, "#2A9D8F"), (12, 30, "#B8312A"))):
        LM.banner(f"QBanner{i}", x, y, 5.0, col, c)

def far_monuments(m):
    c = coll("Far_Monuments")
    for name, (x, y, b, h) in dict(PyrFar1=(-330, 820, 230, 150), PyrFar2=(320, 1100, 170, 112)).items():
        cyl(name, b * 0.7071, 0, h, (x, y, h / 2), m["casing"], rot=(0, 0, 45), seg=4, smooth=False,
            outline=C.OUTLINE["far"], coll_=c)
    LM.sphinx()

def _clear_plateau():
    """Remove scattered palms/rocks/shrubs that landed inside or on top of the quarry plateau."""
    kill = set()
    for ob in bpy.data.objects:
        root = ob
        while root.parent: root = root.parent
        n = root.name
        if n.startswith(("Palm", "Shrub", "Rock", "Mound", "Chip")) and abs(root.location.x) < 27 and abs(root.location.y) < 38:
            kill.add(ob)
    for ob in kill:
        bpy.data.objects.remove(ob, do_unlink=True)

def midground():
    """Cacti, scrub and boulders around the quarry so the mid-ground is never an empty plain."""
    import random
    from .util import cyl, sphere, mat
    R = random.Random(11); c = coll("Midground")
    cac = mat("Cactus", "#4E7A3A", var=0.15, scale=8, ramp=[(0.3, "#3A5F2C"), (0.8, "#6E9A48")])
    scrub = mat("Scrub", "#7A8640", var=0.2, scale=5, ramp=[(0.3, "#56622C"), (0.8, "#98A452")])
    rock = mat("Boulder", "#B0886E", var=0.2, scale=4, ramp=[(0.3, "#8A644E"), (0.8, "#CFA486")])
    n = 0
    while n < 70:
        a = R.uniform(0, 6.283); d = R.uniform(30, 75)
        x, y = math.cos(a) * d, math.sin(a) * d
        if x > 34 and abs(y) < 45: continue          # village
        if abs(x) < 20 and abs(y) > 38: continue     # walker lanes / camera paths
        kind = n % 3
        if kind == 0:
            h = R.uniform(1.4, 2.6)
            cyl(f"Cactus{n}", 0.28, 0.24, h, (x, y, h / 2), cac, outline=0.03, coll_=c, seg=10)
            for side in (-1, 1):
                if R.random() < 0.7:
                    z = R.uniform(0.6, 1.1)
                    cyl(f"CacArm{n}{side}", 0.15, 0.13, 0.5, (x + side * 0.42, y, z), cac, rot=(0, 90, 0), outline=0.02, coll_=c, seg=8)
                    cyl(f"CacUp{n}{side}", 0.14, 0.12, 0.7, (x + side * 0.65, y, z + 0.33), cac, outline=0.02, coll_=c, seg=8)
        elif kind == 1:
            r = R.uniform(0.5, 1.1)
            sphere(f"Scrub{n}", (r, r, r * 0.6), (x, y, r * 0.3), scrub, coll_=c, seg=10, rings=6, outline=0.03)
        else:
            r = R.uniform(0.8, 2.2)
            sphere(f"Boulder{n}", (r, r * 0.8, r * 0.6), (x, y, r * 0.2), rock, coll_=c, seg=8, rings=5, outline=0.04)
        n += 1


def build():
    m = E.M()
    E.ground(m); E.dunes(m); E.scatter(m); E.palms(m); E.far_world(m); E.oasis(m)
    _clear_plateau()
    far_monuments(m); quarry(); crews(); village(m); walkers()
    from . import scatter
    scatter.dress_quarry(); scatter.dress_desert(); scatter.dress_yard()
