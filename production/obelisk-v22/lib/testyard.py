"""Researchers' outdoor test yard: granite test block on timbers, a researcher striking a copper chisel (it blunts),
an assistant working grit into a groove, tool table with spare chisels, grit bowls and a running hourglass."""
import bpy, math, random
from mathutils import Vector
import config as C
from .util import mat, emit_mat, stone_mat, box, sphere, cyl, between, empty, coll, key
from .characters import Worker, FA

R = random.Random(13)
TX, TY = C.T

def P(x, y, z=0.0): return Vector((TX + x, TY + y, z))

def build():
    c = coll("TestYard")
    o = C.OUTLINE["prop"]
    grass = mat("YardGrass", "#B9A36A", var=0.2, scale=0.3, ramp=[(0.3, "#A68E55"), (0.7, "#CDB97E")])
    box("YardGround", (300, 300, 1), P(0, 0, -0.49), grass, coll_=c)
    wood = mat("Wood", C.PAL["wood"])
    gran = stone_mat("TestGranite", [(0.32, "#5E4646"), (0.42, "#A67F78"), (0.62, "#C9A096"), (0.76, "#E9D3CB")],
                     scale=40.0, cracks=1.5, violet=0.45)
    for s in (-1, 1):
        box(f"Timber{s}", (0.25, 1.3, 0.2), P(s * 0.55, 0, 0.1), wood, bevel=0.02, outline=o, coll_=c)
    box("TestBlock", (1.6, 1.0, 1.0), P(0, 0, 0.7), gran, bevel=0.04, outline=o, coll_=c)
    ink = mat("MarkInk", "#2A1E1A", var=0.0)
    for k in range(4):   # measuring lines on the front face
        box(f"Mark{k}", (0.012, 0.006, 0.5), P(-0.6 + k * 0.4, -0.503, 0.75), ink, coll_=c)
    box("TopGroove", (1.0, 0.045, 0.02), P(0, 0.2, 1.205), ink, coll_=c)
    copper = mat("Copper", C.PAL["copper"], rough=0.35, metal=0.6, var=0.12, scale=12)
    # ---- researcher A: copper chisel + mallet on the front face (copper blunts as he works)
    a = math.radians(30); cdir = Vector((0, math.cos(a), -math.sin(a)))
    tip = P(-0.1, -0.5, 0.88); butt = tip - cdir * 0.36; grip = butt + cdir * 0.24
    ra = Worker("ResearcherA", (butt.x + 0.16, butt.y - 0.6, -0.02), facing_deg=180, skin=1, gear="safari",
                gear_col="#C9B48A", brows="angry", mouth="grit", extras=("goggles", "gloves"), shirt="#6B8F71",
                pants="#4A4F5A", lean=12, c=c)
    ra.legs(1, l=-18, r=12, kl=20, kr=8)
    between("TestChisel", butt, tip - cdir * 0.06, 0.02, copper, coll_=c, outline=o / 2)
    hinge = empty("TestChiselHinge", tip - cdir * 0.06, coll_=c)
    hinge.rotation_mode = "QUATERNION"; hinge.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(cdir)
    bend = empty("TestChiselBend", (0, 0, 0), hinge, c)
    cyl("TestChiselTip", 0.019, 0.008, 0.065, (0, 0, 0.032), copper, parent=bend, coll_=c, outline=o / 2)
    for f, deg in ((1, 0), (560, 0), (562, 9), (690, 9), (692, 18)):
        key(bend, "rotation_euler", f, (math.radians(deg), 0, 0), "CONSTANT")
    cyl("TestMalletHandle", 0.022, 0.022, 0.16, (0, 0, -FA - 0.07), wood, parent=ra.el["L"], coll_=c, outline=o / 2)
    cyl("TestMalletHead", 0.055, 0.09, 0.2, (0, 0, -FA - 0.24), mat("MalletWood", "#D49A5B"), parent=ra.el["L"], coll_=c, outline=o / 2)
    reach, hit = 0.33, butt - cdir * 0.02
    scene = bpy.context.scene
    def pose(frame, kind, interp):
        key(ra.hips, "rotation_euler", frame, (math.radians(dict(cocked=6, raised=8, impact=18, rebound=15)[kind]), 0, 0), interp)
        scene.frame_set(frame)
        sh = ra.shoulder_frame("L").to_translation()
        if kind == "impact":
            f = (hit - sh).normalized()
            for _ in range(6):
                f = ra.ik("L", hit - f * reach, frame, pole=(0.5, 0.6, -0.6), interp=interp)
        elif kind == "rebound":
            ra.ik("L", hit + Vector((0.02, -0.2, 0.12)) - (hit - sh).normalized() * reach, frame, pole=(0.5, 0.6, -0.6), interp=interp)
        else:
            ra.ik("L", sh + Vector((-0.08, -0.1 if kind == "cocked" else 0.02, 0.44 if kind == "cocked" else 0.36)), frame,
                  pole=(0.6, 0.4, -0.4), interp=interp)
        ra.ik("R", grip, frame, pole=(0.6, 0.2, -1))
    S = C.TEST_STRIKES
    pose(1, "raised", "BEZIER"); pose(S[0] - 6, "cocked", "LINEAR")
    for i, I in enumerate(S):
        pose(I, "impact", "BEZIER"); pose(I + 2, "rebound", "BEZIER")
        if i + 1 < len(S):
            pose(I + 8, "raised", "BEZIER"); pose(I + 10, "cocked", "LINEAR")
    from .stations import _dust
    chipm = mat("ChipDark", C.PAL["granite_dark"], var=0.0)
    for n, I in enumerate(S):
        _dust(f"TestDust{n}", tip + Vector((0, -0.02, 0)), I, c, n=2, spread=0.1, size=0.03, rise=0.06, col="#CDB3AA")
        for k in range(3):
            ch = box(f"TestChip{n}_{k}", (0.012, 0.012, 0.012), tip, chipm, coll_=c)
            key(ch, "scale", I - 1, (0, 0, 0), "CONSTANT")
            p = tip.copy(); v = Vector((R.uniform(-0.02, 0.02), R.uniform(-0.04, -0.015), R.uniform(0.0, 0.03)))
            for j in range(0, 10, 2):
                key(ch, "location", I + j, p.copy(), "LINEAR"); key(ch, "scale", I + j, (1, 1, 1), "LINEAR")
                p += v * 2; v.z -= 0.012
            key(ch, "scale", I + 10, (0, 0, 0), "CONSTANT")
    # ---- researcher B: grit into the top groove with a second chisel
    rb = Worker("ResearcherB", P(0.15, 1.02, 0), facing_deg=0, skin=4, gear="hardhat", gear_col="#F2F2F2",
                brows="raised", mouth="flat", extras=("gloves",), shirt="#C98B4A", pants="#4A4F5A", lean=24, c=c)
    rb.legs(1, l=-10, r=8, kl=12, kr=4)
    chB0, chB1 = P(0.05, 0.2, 1.21), P(0.05, 0.34, 1.5)
    between("GrooveChisel", chB0, chB1, 0.018, copper, coll_=c, outline=o / 2)
    sprinkle = P(0.32, 0.24, 1.5)
    quartz = emit_mat("Quartz", "#FFF4DA", 2.2, haze=True)
    for f in range(1, C.FRAME_END + 1, 10):
        scene.frame_set(f)
        rb.ik("L", chB1 + Vector((0, 0.03, 0)), f, pole=(0.8, 0, -1))
        jig = 0.02 if (f // 10) % 2 else -0.02
        rb.ik("R", sprinkle + Vector((jig, 0, jig)), f, pole=(0.8, 0, -1))
    for k in range(90):
        g = sphere(f"Grit{k}", (0.007, 0.007, 0.007), sprinkle, quartz, coll_=c, seg=5, rings=3)
        t0 = 560 + k
        key(g, "scale", t0 - 1, (0, 0, 0), "CONSTANT"); key(g, "scale", t0, (1, 1, 1), "LINEAR")
        key(g, "location", t0, sprinkle + Vector((R.uniform(-0.03, 0.03), R.uniform(-0.03, 0.03), -0.06)), "LINEAR")
        key(g, "location", t0 + 8, P(R.uniform(0.0, 0.45), 0.2 + R.uniform(-0.03, 0.03), 1.215), "LINEAR")
    # ---- tool table: spare chisels, grit bowls, goggles, hourglass
    tbl = P(-1.25, 0.5, 0)
    box("Tabletop", (1.2, 0.7, 0.05), tbl + Vector((0, 0, 0.82)), wood, outline=o, coll_=c)
    for i, (dx, dy) in enumerate(((-0.55, -0.3), (0.55, -0.3), (-0.55, 0.3), (0.55, 0.3))):
        cyl(f"TableLeg{i}", 0.03, 0.03, 0.8, tbl + Vector((dx, dy, 0.4)), wood, coll_=c)
    for i in range(4):
        cyl(f"SpareChisel{i}", 0.016, 0.012, 0.3, tbl + Vector((-0.4 + i * 0.07, -0.15, 0.86)), copper, rot=(90, 0, 10 * i),
            outline=0.004, coll_=c)
    sandm = mat("SandPile", "#E7C48A", var=0.15, scale=40, emit=0.1)
    for i, dx in enumerate((0.1, 0.35)):
        cyl(f"GritBowl{i}", 0.1, 0.07, 0.07, tbl + Vector((dx, 0.12, 0.88)), mat("Clay", "#B5623A"), outline=0.006, coll_=c)
        sphere(f"GritPile{i}", (0.085, 0.085, 0.03), tbl + Vector((dx, 0.12, 0.92)), sandm, coll_=c)
    hg = tbl + Vector((-0.3, 0.15, 0.845))
    glass = mat("HourGlass", "#CFE7F2", rough=0.05, spec=0.9, var=0.0, emit=0.25)
    for s in (-1, 1):
        box(f"HGPlate{s}", (0.16, 0.16, 0.02), hg + Vector((0, 0, 0.01 if s < 0 else 0.33)), wood, outline=0.004, coll_=c)
    cyl("HGBulbTop", 0.02, 0.06, 0.15, hg + Vector((0, 0, 0.25)), glass, coll_=c, outline=0.004, rot=(180, 0, 0))
    cyl("HGBulbBot", 0.02, 0.06, 0.15, hg + Vector((0, 0, 0.095)), glass, coll_=c, outline=0.004, rot=(180, 0, 0))
    top = cyl("HGSandTop", 0.05, 0.01, 0.1, hg + Vector((0, 0, 0.27)), sandm, coll_=c, rot=(180, 0, 0))
    bot = cyl("HGSandBot", 0.05, 0.01, 0.08, hg + Vector((0, 0, 0.06)), sandm, coll_=c)
    cyl("HGStream", 0.004, 0.004, 0.12, hg + Vector((0, 0, 0.12)), sandm, coll_=c)
    key(top, "scale", 427, (1, 1, 1)); key(top, "scale", 721, (0.35, 0.35, 0.3))
    key(bot, "scale", 427, (0.4, 0.4, 0.3)); key(bot, "scale", 721, (1, 1, 1))
    # ---- yard dressing: canopy, fence, trees, van, lab hut
    canvas = mat("Canvas", "#E9E1CF", var=0.05)
    for i, (dx, dy) in enumerate(((-2.2, -1.4), (1.8, -1.4), (-2.2, 2.2), (1.8, 2.2))):
        cyl(f"CanopyPole{i}", 0.04, 0.04, 2.6, P(dx, dy, 1.3), mat("Steel", "#5C6670"), outline=0.01, coll_=c)
    box("Canopy", (4.4, 4.0, 0.06), P(-0.2, 0.4, 2.62), canvas, outline=0.015, coll_=c)
    for k in range(16):
        box(f"Fence{k}", (0.08, 0.08, 1.1), P(-8 + k * 1.1, 6.5, 0.55), wood, coll_=c, outline=0.01)
    between("FenceRail", P(-8, 6.5, 0.9), P(8.5, 6.5, 0.9), 0.04, wood, c, 0.01)
    leaf = mat("TreeLeaf", "#5E8F3A", var=0.2, scale=2, ramp=[(0.3, "#3F6E2A"), (0.8, "#7DAA4A")])
    for k in range(12):
        x, y = R.uniform(-14, 14), R.uniform(8, 22)
        cyl(f"TreeTrunk{k}", 0.18, 0.13, 2.4, P(x, y, 1.2), mat("Trunk", C.PAL["trunk"]), outline=0.02, coll_=c)
        for j in range(3):
            sphere(f"TreeCrown{k}_{j}", (1.4, 1.4, 1.2), P(x + R.uniform(-0.6, 0.6), y + R.uniform(-0.6, 0.6), 3.0 + j * 0.5),
                   leaf, outline=0.03, coll_=c, seg=14, rings=8)
    box("LabHut", (5, 3, 2.8), P(-6.5, 3.5, 1.4), mat("HutWhite", "#EDEDE8", rough=0.6), bevel=0.05, outline=o, coll_=c)
    box("LabHutDoor", (0.9, 0.05, 1.9), P(-6.0, 1.99, 0.95), mat("Doorway", "#2C1D12"), coll_=c)
    van = empty("Van", P(5.5, 3.2), coll_=c, rot=(0, 0, 70))
    box("VanBody", (2.0, 4.6, 2.0), (0, 0, 1.4), mat("VanWhite", "#F0F0F0", rough=0.3, spec=0.6), parent=van, bevel=0.2, outline=o, coll_=c)
    for s in (-1, 1):
        for yy in (-1.5, 1.5):
            cyl(f"VanW{s}{yy}", 0.4, 0.4, 0.3, (s * 1.0, yy, 0.4), mat("RubberDark", "#23262A"), parent=van, rot=(0, 90, 0), coll_=c)
