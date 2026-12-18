"""Populated Giza construction site: quarry, hero block, pyramids, camp, palms, desert."""
import bpy, math, random
from mathutils import Vector
import config as C
from .util import mat, emit_mat, stone_mat, box, sphere, cyl, between, empty, coll, key, add_outline, hexc

P = C.PAL
O = C.OUTLINE
R = random.Random(7)

def M():
    """Material library (created once, cached by name)."""
    return dict(
        sand=stone_mat("Sand", [(0.2, "#B86E3A"), (0.42, "#D69250"), (0.6, P["sand"]), (0.82, "#F4C982")], scale=0.12,
                       violet=0.45, rim=0.05, shadow_col="#6A5490"),
        lime=stone_mat("Limestone", [(0.3, "#D3B482"), (0.55, "#E2C795"), (0.85, "#EEDAB0")],
                       wave=dict(scale=0.18, axis="Z", dist=2.0), brick=(3.2, 1.6, 0.025), cracks=0.6),
        lime_blk=stone_mat("LimeBlock", [(0.25, P["limestone_dark"]), (0.6, P["limestone"]), (0.9, "#F7E8C8")],
                           scale=3.0, cracks=1.4),
        casing=stone_mat("Casing", [(0.3, "#E3CC9E"), (0.6, P["casing"]), (0.9, "#FFF3DA")], scale=0.06,
                         brick=(2.6, 1.3, 0.035), cracks=0.25),
        granite=stone_mat("Granite", [(0.36, "#5E4B48"), (0.44, P["granite"]), (0.66, "#B39490"), (0.78, "#EADCD5")],
                          scale=16.0, cracks=0.9, violet=0.42),
        wood=mat("Wood", P["wood"], var=0.18, scale=6, wave=dict(scale=3, axis="X", dist=8),
                 ramp=[(0.2, P["wood_dark"]), (0.7, P["wood"])]),
        rope=mat("Rope", P["rope"], var=0.1, scale=30),
        cloth_red=mat("ClothRed", P["linen"], wave=dict(scale=4.0, axis="X", dist=0.0),
                      ramp=[(0.49, P["cloth_red"]), (0.51, P["linen"])]),
        cloth_blue=mat("ClothBlue", P["linen"], wave=dict(scale=4.0, axis="X", dist=0.0),
                       ramp=[(0.49, P["cloth_blue"]), (0.51, P["linen"])]),
        clay=mat("Clay", "#B5623A", var=0.12, scale=8),
        basket=mat("Basket", "#C99B55", var=0.25, scale=40),
        palm=mat("Palm", P["palm"], var=0.15, scale=3, ramp=[(0.3, P["palm_dark"]), (0.8, P["palm"])]),
        trunk=mat("Trunk", P["trunk"], wave=dict(scale=12, axis="Z", dist=1),
                  ramp=[(0.3, "#5B3E24"), (0.7, P["trunk"])]),
        water=mat("Water", P["water"], rough=0.08, var=0.08, scale=0.5, spec=0.8),
        mesa=stone_mat("Mesa", [(0.2, P["mesa_dark"]), (0.45, P["mesa"]), (0.62, "#E0915E"), (0.8, "#B9573A")],
                       wave=dict(scale=0.06, axis="Z", dist=4), violet=0.5, rim=0.15),
        brick=stone_mat("MudBrick", [(0.3, "#8E6038"), (0.7, "#B98652")], scale=1.0, brick=(1.4, 0.55, 0.04)),
        grass=mat("Grass", "#5E9A3E", var=0.25, scale=0.6, ramp=[(0.3, "#3F7A2C"), (0.7, "#7DB24A")]),
        reed=mat("Reed", "#7FA845", var=0.2, scale=3),
        crate=mat("Crate", "#A87745", wave=dict(scale=6, axis="Z", dist=0.5), ramp=[(0.45, "#7B5230"), (0.55, "#B9874F")]),
        cloud=_cloud_mat(),
        dark=mat("Shadowy", "#3B2A1C", var=0.0),
    )

def ground(m):
    c = coll("Env_Ground")
    box("Ground", (4000, 4000, 1), (0, 0, -0.5), m["sand"], coll_=c)
    # soft sand mounds (away from the action), chips around the block
    for i in range(26):
        a = R.uniform(0, 6.283); d = R.uniform(22, 160)
        x, y = math.cos(a) * d, math.sin(a) * d
        if -14 < x < 16 and -30 < y < 60: continue
        r = R.uniform(3, 9)
        sphere(f"Mound{i}", (r, r * R.uniform(0.7, 1.3), r * 0.18), (x, y, -0.2), m["sand"], coll_=c, seg=16, rings=8)
    for i in range(70):
        x, y = R.uniform(-6, 7), R.uniform(-9, 5)
        if -1.8 < x < 1.8 and -3.7 < y < 3.7: continue
        s = R.uniform(0.05, 0.16)
        box(f"Chip{i}", (s, s * 1.3, s * 0.7), (x, y, s * 0.3), m["lime_blk"],
            rot=(R.uniform(0, 40), R.uniform(0, 40), R.uniform(0, 90)), coll_=c)

def hero_block(m):
    """The 80-ton granite block on wooden rails, plus levers and the scratch mark."""
    c = coll("Hero_Block")
    sx, sy, sz = C.BLOCK_SIZE; x0, y0 = C.BLOCK_POS; lift = C.BLOCK_LIFT
    blk = box("GraniteBlock", (sx, sy, sz), (x0, y0, lift + sz / 2), m["granite"],
              bevel=0.09, outline=O["big"], coll_=c)
    blk.modifiers["Bevel"].segments = 3
    for side in (-1, 1):  # rails
        box(f"Rail{side}", (0.35, sy + 1.6, lift), (x0 + side * sx * 0.32, y0, lift / 2), m["wood"],
            bevel=0.04, outline=O["prop"], coll_=c)
    for i, yy in enumerate((-2.6, 0, 2.6)):  # cross logs under rails
        cyl(f"Roller{i}", 0.12, 0.12, sx + 0.9, (x0, y0 + yy, 0.12), m["wood"], rot=(0, 90, 0),
            outline=O["prop"], coll_=c)
    # wooden lever wedged under the back-right corner + wedge stones
    between("Lever", (x0 + sx / 2 - 0.2, y0 + 2.6, 0.32), (x0 + sx / 2 + 2.4, y0 + 3.4, 1.55), 0.07,
            m["wood"], coll_=c, outline=O["prop"])
    box("Wedge", (0.4, 0.5, 0.25), (x0 + sx / 2 + 0.1, y0 + 2.5, 0.13), m["lime_blk"], rot=(0, 0, 15),
        bevel=0.03, outline=O["prop"], coll_=c)
    # previous chisel marks: faint grooves on the front face
    yf = y0 - sy / 2 - 0.004
    for i in range(5):
        box(f"OldMark{i}", (R.uniform(0.15, 0.35), 0.01, 0.02),
            (x0 + R.uniform(-1.1, 1.1), yf, R.uniform(0.7, 2.9)), m["dark"],
            rot=(0, R.uniform(-30, 30), 0), coll_=c)
    return blk

def quarry(m):
    """Stepped limestone quarry wall on the left with half-cut blocks + rubble."""
    c = coll("Env_Quarry")
    steps = [(-14, 9, -40, 70), (-22, 15, -50, 80), (-34, 21, -60, 95), (-52, 26, -70, 110)]
    for i, (xin, h, y0, y1) in enumerate(steps):
        w = 12 + i * 4
        box(f"QuarryStep{i}", (w, y1 - y0, h), (xin - w / 2, (y0 + y1) / 2, h / 2), m["lime"],
            bevel=0.3, outline=O["struct"], coll_=c)
    # half-cut blocks standing on the first terrace + channels
    for j in range(8):
        y = -24 + j * 3.4
        if R.random() < 0.3: continue
        hgt = R.uniform(1.6, 2.4)
        box(f"CutBlock{j}", (2.6, 2.9, hgt), (-16.0, y, 9 + hgt / 2 - 0.6), m["lime_blk"],
            bevel=0.05, outline=O["prop"] * 2, coll_=c)
    # big cut blocks stacked at the quarry foot
    stack = [(-9.5, -8, 0), (-9.5, -5.2, 0), (-9.5, -6.6, 1), (-11.5, 6, 0), (-11.5, 8.8, 0),
             (-11.5, 7.4, 1), (-9.0, 18, 0)]
    for k, (x, y, lv) in enumerate(stack):
        box(f"Stack{k}", (2.2, 2.6, 1.6), (x, y, 0.8 + lv * 1.6), m["lime_blk"],
            rot=(0, 0, R.uniform(-6, 6)), bevel=0.05, outline=O["prop"], coll_=c)
    for k in range(40):
        s = R.uniform(0.25, 0.9)
        x, y = R.uniform(-13.5, -8.5), R.uniform(-30, 50)
        if -10 < y < 20 and x > -10.5: continue
        box(f"Rubble{k}", (s, s * 1.2, s * 0.8), (x, y, s * 0.35), m["lime_blk"],
            rot=(R.uniform(0, 30), R.uniform(0, 30), R.uniform(0, 90)), outline=O["prop"], coll_=c)
    for k in range(26):   # cut lines on the terrace faces
        i = k % 3; xin, h = steps[i][0], steps[i][1]
        z = R.uniform(0.6, h - 0.6); y = R.uniform(-35, 60); L_ = R.uniform(3, 12)
        box(f"Groove{k}", (0.12, L_, 0.09), (xin + 0.03, y, z), m["dark"], coll_=c)
    for k in range(12):
        i = k % 3; xin, h = steps[i][0], steps[i][1]
        box(f"VCut{k}", (0.12, 0.09, h * 0.8), (xin + 0.03, R.uniform(-35, 60), h * 0.45), m["dark"], coll_=c)
    # scaffold ladder up the first step
    for k, x in enumerate((-9.0, -8.2)):
        between(f"LadderRail{k}", (x, -12, 0), (x - 1.2, -12, 9.2), 0.05, m["wood"], coll_=c, outline=O["prop"])
    for r in range(11):
        t = r / 11; z = 0.6 + t * 8.2
        between(f"Rung{r}", (-9.0 - t * 1.1, -12, z), (-8.2 - t * 1.1, -12, z), 0.035, m["wood"], coll_=c)

def scatter(m):
    """Desert rocks + dry shrubs across the plain (keeps the ground from feeling empty)."""
    c = coll("Env_Scatter")
    shrub = mat("Shrub", "#6F7F3A", var=0.2, scale=5, ramp=[(0.3, "#4F5E28"), (0.8, "#8E9B4A")])
    rock = mat("Rock", "#B98A5A", var=0.2, scale=2, bump=0.3)
    for i in range(140):
        x, y = R.uniform(-40, 45), R.uniform(-30, 160)
        if -9 < x < 17 and -20 < y < 60: continue
        if -1 < x < 10 and y > 60: continue
        if R.random() < 0.55:
            r = R.uniform(0.25, 0.7)
            for k in range(3):
                sphere(f"Shrub{i}_{k}", (r, r, r * 0.7), (x + R.uniform(-.4, .4), y + R.uniform(-.4, .4), r * 0.35),
                       shrub, coll_=c, seg=10, rings=6, outline=(0.03 if y < 60 else 0))
        else:
            s_ = R.uniform(0.3, 1.4)
            box(f"Rock{i}", (s_, s_ * 1.2, s_ * 0.6), (x, y, s_ * 0.2), rock, bevel=0.08,
                rot=(R.uniform(0, 20), R.uniform(0, 20), R.uniform(0, 90)), coll_=c, outline=(0.03 if y < 60 else 0))

def pyramids(m):
    c = coll("Env_Pyramids")
    # the one under construction (stepped core, casing on lower tiers, ramp, scaffolds)
    cx, cy, base, th, tiers = 4.0, 300.0, 210.0, 8.0, 15
    shrink = base / (2 * 18)
    for i in range(tiers):
        w = base - 2 * shrink * i
        mm = m["casing"] if i < 3 else m["lime"]
        box(f"PyrTier{i}", (w, w, th), (cx, cy, th * i + th / 2), mm, bevel=0.5, outline=O["struct"] * 1.6, coll_=c)
    top_z = th * tiers
    w_top = base - 2 * shrink * tiers
    for k in range(12):  # scaffold poles on the top platform
        x = cx + R.uniform(-w_top / 2 + 4, w_top / 2 - 4); y = cy + R.uniform(-w_top / 2 + 4, w_top / 2 - 4)
        between(f"TopPole{k}", (x, y, top_z), (x + R.uniform(-1, 1), y, top_z + R.uniform(5, 9)), 0.25,
                m["wood"], coll_=c)
    for k in range(10):
        box(f"TopBlock{k}", (3, 3, 2), (cx + R.uniform(-15, 15), cy + R.uniform(-15, 15), top_z + 1),
            m["lime_blk"], coll_=c)
    # straight construction ramp up the front face
    face_y = cy - base / 2
    z_end = th * 6
    y_start = face_y - 120
    p0, p1 = Vector((cx, y_start, 0)), Vector((cx, face_y + 4, z_end))
    d = p1 - p0
    ramp = box("Ramp", (16, d.length, 3), m=m["brick"], coll_=c, outline=O["struct"])
    ramp.location = (p0 + p1) / 2 + Vector((0, 0, -1.5))
    ramp.rotation_euler = (math.atan2(d.z, d.y), 0, 0)
    for side in (-1, 1):  # side retaining walls
        wall = box(f"RampWall{side}", (1.2, d.length, 4), m=m["brick"], coll_=c)
        wall.location = (p0 + p1) / 2 + Vector((side * 8.6, 0, 0.2))
        wall.rotation_euler = ramp.rotation_euler
    # tiny haulers + a block on the ramp
    for k in range(14):
        t = 0.15 + k * 0.05
        p = p0 + d * t
        x = cx + (-2 if k % 2 else 2)
        sphere(f"RampMan{k}", (0.45, 0.45, 0.9), (x, p.y, p.z + 0.9), m["dark"], coll_=c, seg=8, rings=6)
    pb = p0 + d * 0.85
    box("RampBlock", (5, 6, 4), (cx, pb.y, pb.z + 2.2), m["lime_blk"], rot=(math.degrees(ramp.rotation_euler.x), 0, 0),
        outline=O["struct"], coll_=c)
    # finished pyramids in the distance (smooth casing + gold capstone)
    for name, (x, y, b, h) in dict(PyrFar1=(-330, 820, 230, 150), PyrFar2=(320, 1100, 170, 112),
                                   PyrFar3=(560, 1300, 110, 72)).items():
        pyr = cyl(name, b * 0.7071, 0, h, (x, y, h / 2), m["casing"], rot=(0, 0, 45), seg=4,
                  smooth=False, outline=O["far"], coll_=c)
        cyl(name + "Cap", h * 0.06 * 0.7071 * b / h, 0, h * 0.06, (x, y, h * 0.97), emit_mat("Gold", "#FFC94A", 1.5, True),
            rot=(0, 0, 45), seg=4, smooth=False, coll_=c)
    return face_y, y_start

def camp(m):
    """Tents, jars, baskets, sledges, tools - around the work area (both sides)."""
    c = coll("Env_Camp")
    def tent(name, x, y, w, d, h, cloth, rot=0):
        e = empty(name, (x, y, 0), coll_=c, rot=(0, 0, rot))
        for i, (px, py) in enumerate(((-w / 2, -d / 2), (w / 2, -d / 2), (-w / 2, d / 2), (w / 2, d / 2))):
            cyl(f"{name}Pole{i}", 0.06, 0.06, h, (px, py, h / 2), m["wood"], parent=e, outline=O["prop"], coll_=c)
        roof = box(f"{name}Roof", (w + 0.5, d + 0.5, 0.06), (0, 0, h), cloth, parent=e,
                   outline=O["prop"], coll_=c)
        sd = roof.modifiers.new("Sag", "SIMPLE_DEFORM"); sd.deform_method = "BEND"; sd.angle = math.radians(-14)
        sd.deform_axis = "Y"
        roof.modifiers.move(len(roof.modifiers) - 1, 0)
        return e
    tent("TentA", 11.5, -6.0, 5.0, 3.6, 2.7, m["cloth_red"], 8)
    tent("TentB", 14.5, 4.0, 4.4, 3.4, 2.5, m["cloth_blue"], -12)
    tent("TentC", 9.0, -15.0, 4.0, 3.0, 2.4, m["cloth_blue"], 20)
    tent("TentD", -6.0, -18.0, 4.6, 3.2, 2.6, m["cloth_red"], -5)
    def jar(name, x, y, s=1.0):
        sphere(name, (0.28 * s, 0.28 * s, 0.36 * s), (x, y, 0.36 * s), m["clay"], outline=O["prop"], coll_=c)
        cyl(name + "Neck", 0.12 * s, 0.15 * s, 0.18 * s, (x, y, 0.75 * s), m["clay"], outline=O["prop"], coll_=c)
    for i, (x, y) in enumerate(((10.0, -4.2), (10.6, -4.6), (9.6, -4.9), (13.2, 5.8), (2.6, -7.4),
                                (3.1, -7.9), (-5.2, -16.4), (8.2, -13.6))):
        jar(f"Jar{i}", x, y, R.uniform(0.85, 1.15))
    for i, (x, y) in enumerate(((12.6, -7.4), (3.6, -6.6), (-4.4, -16.0), (15.4, 2.6))):
        cyl(f"Basket{i}", 0.32, 0.4, 0.42, (x, y, 0.21), m["basket"], outline=O["prop"], coll_=c)
        sphere(f"BasketLoad{i}", (0.3, 0.3, 0.12), (x, y, 0.42), m["lime_blk"], coll_=c)
    for i, (x, y) in enumerate(((2.0, -6.0), (12.0, 7.6), (-5.5, -6.0))):
        cyl(f"RopeCoil{i}", 0.45, 0.45, 0.22, (x, y, 0.11), m["rope"], outline=O["prop"], coll_=c)
    # spare sledge + blocks on the right, near the camera lanes
    for i, (x, y, rz) in enumerate(((8.0, -9.0, 10), (16.5, 12.0, -6))):
        e = empty(f"Sledge{i}", (x, y, 0), coll_=c, rot=(0, 0, rz))
        for s in (-1, 1):
            box(f"Sledge{i}Runner{s}", (0.25, 3.6, 0.3), (s * 0.8, 0, 0.15), m["wood"], parent=e,
                bevel=0.05, outline=O["prop"], coll_=c)
        box(f"Sledge{i}Blk", (2.0, 2.6, 1.4), (0, 0, 1.0), m["lime_blk"], parent=e, bevel=0.04,
            outline=O["prop"], coll_=c)
    # copper tools lying on a stone in the foreground (parallax)
    box("ToolStone", (0.55, 0.45, 0.28), (-1.25, -4.9, 0.14), m["granite"], rot=(0, 0, 18), bevel=0.04,
        outline=O["prop"], coll_=c)
    cmat = mat("Copper", P["copper"], rough=0.35, metal=0.6, var=0.12, scale=12)
    for i, a in enumerate((10, 40)):
        cyl(f"LooseChisel{i}", 0.022, 0.018, 0.34, (-1.3 + i * 0.14, -4.9, 0.30), cmat, rot=(90, 0, a),
            outline=O["prop"] / 2, coll_=c)
    # convoy track: wooden sleepers toward the ramp
    for i in range(48):
        y = 8 + i * 2.6
        cyl(f"Sleeper{i}", 0.12, 0.12, 3.2, (5.0, y, 0.06), m["wood"], rot=(0, 90, R.uniform(-4, 4)),
            outline=O["prop"], coll_=c)

def _cloud_mat():
    from .util import _MATS, _new_mat, _finish
    if "Cloud" in _MATS: return _MATS["Cloud"]
    m_, nt = _new_mat("Cloud"); N, L = nt.nodes, nt.links
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sep.inputs[0])
    cr = N.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements
    e[0].position, e[0].color = 0.25, hexc("#F2B48C"); e[1].position, e[1].color = 0.7, hexc("#FFF6E8")
    L.new(sep.outputs["Z"], cr.inputs["Fac"])
    em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 0.95
    L.new(cr.outputs["Color"], em.inputs["Color"])
    _finish(m_, em.outputs[0], False); _MATS["Cloud"] = m_
    return m_

def _palm(m, name, x, y, h, c, leaves=9, outline=0.05, lean=None):
    lean = R.uniform(-8, 8) if lean is None else lean
    root = empty(name, (x, y, 0), coll_=c, rot=(lean, R.uniform(-6, 6), R.uniform(0, 360)))
    segs = 7
    for s in range(segs):
        r = 0.32 - s * 0.025
        cyl(f"{name}T{s}", r, r * 0.85, h / segs * 1.05, (0, 0, h / segs * (s + 0.5)), m["trunk"],
            parent=root, outline=outline, coll_=c, seg=10)
    top = empty(f"{name}Top", (0, 0, h), parent=root, coll_=c)
    for k in range(leaves):
        a = k * (360 / leaves) + R.uniform(-8, 8)
        leaf = sphere(f"{name}L{k}", (0.45, 2.4, 0.08), (0, 0, 0), m["palm"], parent=top, seg=12, rings=8,
                      offset=(0, 2.2, 0), outline=outline * 0.8, coll_=c)
        leaf.rotation_euler = (math.radians(-R.uniform(25, 45)), 0, math.radians(a))
        sd = leaf.modifiers.new("Droop", "SIMPLE_DEFORM"); sd.deform_method = "BEND"
        sd.angle = math.radians(-60); sd.deform_axis = "X"
        leaf.modifiers.move(len(leaf.modifiers) - 1, 0)
    sphere(f"{name}Dates", (0.35, 0.35, 0.3), (0, 0, -0.3), m["clay"], parent=top, coll_=c, seg=10, rings=6)

def palms(m):
    c = coll("Env_Palms")
    spots = [(R.uniform(34, 52), 30 + i * 16 + R.uniform(-4, 4)) for i in range(16)]
    spots += [(R.uniform(-80, -60), 60 + i * 22) for i in range(8)]
    spots += [(24, -14), (29, -2), (27, 10), (-26, -22), (26, -10), (31, 4), (30, 16), (22, 22)]
    for i, (x, y) in enumerate(spots):
        _palm(m, f"Palm{i}", x, y, R.uniform(7, 12), c)

def far_world(m):
    c = coll("Env_Far")
    box("Canal", (18, 2400, 0.2), (60, 600, 0.03), m["water"], coll_=c)
    for i in range(14):  # dunes
        a = math.radians(R.uniform(-80, 260)); d = R.uniform(380, 900)
        r = R.uniform(90, 200)
        sphere(f"Dune{i}", (r, r * 0.6, r * 0.16), (math.cos(a) * d, math.sin(a) * d + 300, -6), m["sand"],
               rot=(0, 0, R.uniform(0, 180)), coll_=c, seg=20, rings=10)
    # layered red-rock cliffs / mesas: near band + far band
    for i in range(14):
        far = i >= 6
        x = (-1700 + (i - 6) * 300 if far else (-1 if i % 2 else 1) * R.uniform(260, 640)) + R.uniform(-60, 60)
        y = R.uniform(1500, 1900) if far else R.uniform(380, 820)
        w = R.uniform(180, 340) if far else R.uniform(110, 210)
        h = R.uniform(110, 190) if far else R.uniform(60, 110)
        z = -4
        for t in range(3):   # stacked eroded tiers
            tw = w * (1.0 - t * 0.22) * R.uniform(0.9, 1.05); th = h * (0.42, 0.33, 0.25)[t]
            box(f"Mesa{i}_{t}", (tw, tw * 0.55, th), (x + R.uniform(-8, 8), y + R.uniform(-6, 6), z + th / 2),
                m["mesa"], bevel=min(6, th * 0.12), rot=(0, 0, R.uniform(-8, 8)),
                outline=O["far"] * (1.6 if far else 1.0), coll_=c)
            z += th * 0.96
        cyl(f"MesaTalus{i}", w * 0.62, w * 0.42, h * 0.28, (x, y, h * 0.13 - 4), m["mesa"], seg=12, coll_=c)
        if not far and R.random() < 0.6:   # spire
            sh = h * R.uniform(0.6, 1.1)
            cyl(f"Spire{i}", w * 0.07, w * 0.045, sh, (x + w * 0.6, y - 30, sh / 2 - 3), m["mesa"], seg=8,
                outline=O["far"], coll_=c)
    # soft painterly clouds (peach undersides)
    for i in range(14):
        a = math.radians(25 + i * 9.5 + R.uniform(-3, 3)); d = R.uniform(1000, 1500)
        cx, cy, cz = math.cos(a) * d, math.sin(a) * d, R.uniform(300, 620)
        for k in range(R.randint(10, 15)):
            r = R.uniform(18, 62) * (1.0 - abs(k - 6) * 0.04)
            sphere(f"Cloud{i}_{k}", (r * R.uniform(1.5, 2.4), r * R.uniform(0.9, 1.3), r * R.uniform(0.35, 0.7)),
                   (cx + R.uniform(-170, 170), cy + R.uniform(-50, 50), cz + R.uniform(-6, 26) + r * 0.2),
                   m["cloud"], outline=0.0, seg=20, rings=12, coll_=c)
    for i in range(10):   # long thin stratus bands low over the horizon
        a = math.radians(20 + i * 14 + R.uniform(-4, 4)); d = R.uniform(1300, 1800)
        sphere(f"Stratus{i}", (R.uniform(220, 380), 30, R.uniform(6, 12)), (math.cos(a) * d, math.sin(a) * d, R.uniform(120, 220)),
               m["cloud"], rot=(0, 0, math.degrees(a) + 90), outline=0.0, seg=24, rings=8, coll_=c)

def dunes(m):
    """Sculpted dune field: rises softly outside the work areas (flat where people stand)."""
    import bmesh
    c = coll("Env_Dunes")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=150, y_segments=150, size=650)
    def ss(e0, e1, v):
        t = max(0.0, min(1.0, (v - e0) / (e1 - e0))); return t * t * (3 - 2 * t)
    for v in bm.verts:
        x, y = v.co.x, v.co.y + 300
        d_work = max(abs(x - 5) - 22, abs(y - 40) - 70, 0)          # hero + convoy area
        d_pyr = max(abs(x - 4) - 125, abs(y - 300) - 125, 0)        # pyramid footprint
        d_ramp = max(abs(x - 4) - 16, abs(y - 135) - 70, 0)
        d_ramp = min(d_ramp, max(abs(x - C.SPHINX_POS[0]) - 42, abs(y - C.SPHINX_POS[1]) - 55, 0))
        d_canal = max(abs(x - 60) - 22, 0)
        mask = ss(4, 45, min(d_work, d_pyr, d_ramp)) * ss(2, 18, d_canal)
        h = (math.sin(x * 0.021 + y * 0.008) * 0.5 + 0.5) * 9 + (math.sin(x * 0.05 - y * 0.037 + 1.3) * 0.5 + 0.5) * 4 \
            + (math.sin(x * 0.11 + y * 0.09) * 0.5 + 0.5) * 1.2
        h *= 0.35 + 0.65 * ss(40, 400, math.hypot(x - 5, y - 60))
        v.co.x, v.co.y, v.co.z = x, y, h * mask - 0.08
    me = bpy.data.meshes.new("DuneField"); bm.to_mesh(me); bm.free(); me.shade_smooth()
    me.materials.append(m["sand"])
    ob = bpy.data.objects.new("DuneField", me); c.objects.link(ob)

def oasis(m):
    """Lush green Nile strip: grass banks, reeds and dense palm clusters along the canal."""
    c = coll("Env_Oasis")
    for side, x in ((-1, 45.5), (1, 75.0)):
        box(f"Bank{side}", (14 if side > 0 else 9, 2400, 0.5), (x, 600, 0.12), m["grass"], bevel=0.2, coll_=c)
    for i in range(70):   # reed tufts on both waterlines
        x = R.choice((51.5, 68.5)) + R.uniform(-1, 1); y = R.uniform(-20, 700)
        for k in range(4):
            h = R.uniform(1.0, 2.2)
            cyl(f"Reed{i}_{k}", 0.05, 0.0, h, (x + R.uniform(-.4, .4), y + R.uniform(-.4, .4), h / 2), m["reed"],
                rot=(R.uniform(-12, 12), R.uniform(-12, 12), 0), seg=5, coll_=c)
    for i in range(24):   # far palm clusters (lighter build)
        x = R.choice((44, 47, 72, 76, 80)) + R.uniform(-3, 3); y = 120 + i * 24 + R.uniform(-6, 6)
        for k in range(R.randint(2, 4)):
            _palm(m, f"OPalm{i}_{k}", x + R.uniform(-4, 4), y + R.uniform(-4, 4), R.uniform(8, 14), c, leaves=8,
                  outline=0.0)

def scaffolds(m):
    """Wooden scaffold towers with plank decks, braces, ropes and pulleys + scaffolding up the ramp."""
    c = coll("Env_Scaffold")
    pulley = mat("PulleyWood", "#6E4526", var=0.1, scale=10)
    def tower(name, x, y, w, d, h, levels, rot=0):
        e = empty(name, (x, y, 0), coll_=c, rot=(0, 0, rot))
        corners = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
        for i, (px, py) in enumerate(corners):
            cyl(f"{name}P{i}", 0.09, 0.08, h, (px, py, h / 2), m["wood"], parent=e, outline=0.02, coll_=c, seg=8)
        for L_ in range(1, levels + 1):
            z = h * L_ / levels
            for i in range(4):
                a_, b_ = corners[i], corners[(i + 1) % 4]
                between(f"{name}B{L_}_{i}", (a_[0], a_[1], z), (b_[0], b_[1], z), 0.06, m["wood"], c, 0.02, e, 6)
                between(f"{name}X{L_}_{i}", (a_[0], a_[1], z - h / levels), (b_[0], b_[1], z), 0.04, m["wood"], c, 0.015, e, 6)
            box(f"{name}Deck{L_}", (w, d, 0.08), (0, 0, z + 0.05), m["crate"], parent=e, outline=0.02, coll_=c)
        # boom + pulley + rope + hanging load
        between(f"{name}Boom", (0, 0, h + 0.1), (w / 2 + 2.2, 0, h + 0.6), 0.08, m["wood"], c, 0.02, e, 8)
        cyl(f"{name}Pulley", 0.28, 0.28, 0.1, (w / 2 + 2.0, 0, h + 0.3), pulley, rot=(90, 0, 0), parent=e,
            outline=0.02, coll_=c, seg=16)
        between(f"{name}Rope", (w / 2 + 2.2, 0, h + 0.05), (w / 2 + 2.2, 0, h * 0.35 + 0.9), 0.025, m["rope"], c, 0.01, e, 6)
        box(f"{name}Load", (1.0, 1.0, 0.8), (w / 2 + 2.2, 0, h * 0.35 + 0.4), m["lime_blk"], parent=e,
            bevel=0.04, outline=0.02, coll_=c)
        between(f"{name}Guy", (w / 2 + 2.2, 0, h + 0.6), (w / 2 + 6, 0, 0), 0.02, m["rope"], c, 0, e, 6)
        return e
    tower("ScaffoldA", 11.0, 21.0, 2.6, 2.6, 8.0, 3, 12)
    tower("ScaffoldB", -6.5, 34.0, 2.4, 2.4, 6.0, 2, -20)
    tower("ScaffoldC", 20.0, 44.0, 3.0, 3.0, 10.0, 4, 5)
    tower("ScaffoldD", 16.0, -24.0, 2.4, 2.4, 6.5, 2, 30)
    # posts + rails along both sides of the construction ramp
    face_y, y0 = 300.0 - 105.0, 300.0 - 105.0 - 120.0
    for k in range(16):
        t = k / 15; y = y0 + (face_y + 4 - y0) * t; z = 48 * t
        for sx in (-10.2, 10.2):
            between(f"RampPost{k}{sx}", (4 + sx, y, z - 1), (4 + sx, y, z + 5), 0.18, m["wood"], c, 0.08)
        if k:
            for sx in (-10.2, 10.2):
                between(f"RampRail{k}{sx}", (4 + sx, yp, zp + 4.6), (4 + sx, y, z + 4.6), 0.12, m["wood"], c)
        yp, zp = y, z
    for k in range(6):   # tall frames on the pyramid's upper tiers
        x = 4 + (-36 + k * 14); z = 48 + (k % 3) * 8
        tower(f"PyrScaf{k}", x, 195 + 16 + (k % 3) * 11.7, 4, 4, 9, 3, 0)

def stacks_and_crates(m):
    c = coll("Env_Stacks")
    for g, (gx, gy) in enumerate(((14, 30), (24, 52), (-4, 50), (28, 26), (-7, 22))):
        for i in range(3):
            for j in range(2):
                for lv in range(R.randint(1, 3)):
                    box(f"Stk{g}_{i}{j}{lv}", (1.8, 2.2, 1.3), (gx + i * 2.0, gy + j * 2.4, 0.65 + lv * 1.32),
                        m["lime_blk"], rot=(0, 0, R.uniform(-3, 3)), bevel=0.06, outline=O["prop"], coll_=c)
    for i, (x, y) in enumerate(((13.6, -8.2), (14.4, -7.4), (13.9, -7.6), (16.8, 6.2), (17.6, 5.6), (10.8, -17.0),
                                (-8.4, -19.6), (-8.9, -18.7), (18.0, 14.0), (9.6, 9.0))):
        s_ = R.uniform(0.6, 0.9); stackz = 0.0 if i % 3 else 0.0
        box(f"Crate{i}", (s_, s_, s_), (x, y, s_ / 2 + stackz), m["crate"], rot=(0, 0, R.uniform(0, 40)),
            bevel=0.03, outline=O["prop"], coll_=c)
        if i % 3 == 0:
            box(f"CrateTop{i}", (s_ * 0.8, s_ * 0.8, s_ * 0.8), (x, y, s_ + s_ * 0.4), m["crate"],
                rot=(0, 0, R.uniform(0, 40)), bevel=0.03, outline=O["prop"], coll_=c)

def build():
    m = M()
    ground(m); dunes(m); scatter(m); quarry(m); pyramids(m); camp(m); palms(m); far_world(m)
    oasis(m); scaffolds(m); stacks_and_crates(m)
    hero_block(m)
    return m
