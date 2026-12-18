"""World A - a normal busy modern city construction site: crawler crane trying to lift a raw granite slab,
real glass cab with operator, cones, barriers, mixer, roller, pallets, rebar, toolboxes, crew, streets,
low-to-mid-rise buildings, parked trucks, streetlights."""
import bpy, math, random
from mathutils import Vector, Quaternion
import config as C
from .util import mat, emit_mat, box, sphere, cyl, between, empty, coll, key, _MATS, _new_mat, _finish, hexc
from . import kit, fx, people as P
from .kit import M

R = random.Random(13)
a = C.a
AX, AY = C.A0


def V(x, y, z=0.0): return Vector(a(x, y, z))


def glass_mat():
    if "V3Glass" in _MATS: return _MATS["V3Glass"]
    m_, nt = _new_mat("V3Glass"); N = nt.nodes
    bs = N.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = hexc("#9CC8E0"); bs.inputs["Roughness"].default_value = 0.05
    bs.inputs["Alpha"].default_value = 0.22
    _finish(m_, bs.outputs[0], False)
    for attr, val in (("surface_render_method", "DITHERED"), ("blend_method", "BLEND")):
        try: setattr(m_, attr, val)
        except Exception: pass
    _MATS["V3Glass"] = m_
    return m_


def mats():
    return dict(
        asphalt=mat("A_Asphalt", "#5A5752", var=0.08, scale=0.6),
        concrete=mat("A_Concrete", "#B9B2A6", var=0.08, scale=0.4),
        pad=mat("A_Pad", "#C9BFAE", var=0.1, scale=0.3, ramp=[(0.3, "#B3A893"), (0.8, "#D8CFBF")]),
        line=mat("A_Line", "#F2EFE6", var=0.0),
        yellow=mat("A_CraneYellow", "#F2B21B", rough=0.45, spec=0.5, var=0.05),
        black=mat("A_Black", "#26231F", rough=0.6, var=0.05),
        steel=mat("A_Steel", "#8A9096", rough=0.35, metal=0.7, var=0.05),
        orange=mat("A_Orange", "#F26A1B", rough=0.5),
        white=mat("A_White", "#F1F0EA", rough=0.5),
        red=mat("A_Red", "#C8282C", rough=0.45),
        stripe=mat("A_Stripe", "#F1F0EA", wave=dict(scale=3.0, axis="X", dist=0.0), ramp=[(0.49, "#D3222A"), (0.51, "#F1F0EA")]),
        rust=mat("A_Rebar", "#7A3E22", var=0.15),
        wood=M()["wood"],
        granite=stone_like(),
        facades=[mat(f"A_Fac{i}", base, wave=dict(scale=0.33, axis="Z", dist=0.0), ramp=[(0.42, win), (0.58, base)])
                 for i, (base, win) in enumerate((("#D8CBB5", "#3E5A70"), ("#B98F72", "#2F4A5E"), ("#E3DCCF", "#4A6A80"),
                                                   ("#9AA3A6", "#2A3E4E"), ("#C9A27E", "#36505F")))],
        lamp=emit_mat("A_Lamp", "#FFE7B0", 2.0),
    )


def stone_like():
    from .util import stone_mat
    return stone_mat("A_SlabGranite", [(0.30, "#7E605C"), (0.45, "#B48C86"), (0.62, "#D5AEA4"), (0.78, "#F1DAD0")],
                     scale=22.0, cracks=0.4, violet=0.38, rim=0.16)


def city(m, c):
    box("A_Ground", (3000, 3000, 1), V(0, 0, -0.5), m["asphalt"], coll_=c)
    box("A_SitePad", (70, 64, 0.06), V(0, 12, 0.03), m["pad"], coll_=c)
    for nm, size, loc in (("StreetS", (600, 14, 0.04), (0, -32)), ("StreetN", (600, 14, 0.04), (0, 62)),
                          ("StreetW", (14, 600, 0.04), (-46, 0)), ("StreetE", (14, 600, 0.04), (46, 0))):
        box(f"A_{nm}", size, V(loc[0], loc[1], 0.05), m["asphalt"], coll_=c)
    for k in range(-14, 15):   # lane dashes + sidewalks
        box(f"A_DashS{k}", (3, 0.25, 0.02), V(k * 20, -32, 0.08), m["line"], coll_=c)
        box(f"A_DashN{k}", (3, 0.25, 0.02), V(k * 20, 62, 0.08), m["line"], coll_=c)
    for nm, size, loc in (("WalkS", (600, 4, 0.2), (0, -41)), ("WalkN", (600, 4, 0.2), (0, 71)),
                          ("WalkS2", (600, 4, 0.2), (0, -23)), ("WalkN2", (600, 4, 0.2), (0, 53))):
        box(f"A_{nm}", size, V(loc[0], loc[1], 0.1), m["concrete"], coll_=c)
    # low-to-mid-rise blocks around the site
    n = 0
    for bx in range(-260, 280, 34):
        for by in (-62, -96, 92, 126, 170, 230):
            if R.random() < 0.15: continue
            h = R.uniform(10, 42) if abs(by) < 140 else R.uniform(20, 55)
            w, d = R.uniform(18, 30), R.uniform(16, 26)
            box(f"A_Bld{n}", (w, d, h), V(bx + R.uniform(-3, 3), by, h / 2), R.choice(m["facades"]), outline=0.06, coll_=c)
            box(f"A_Roof{n}", (w * 0.3, d * 0.3, 2), V(bx, by, h + 1), m["concrete"], coll_=c)
            n += 1
    for bx in (-90, -130, 90, 130, 175):
        for by in range(-20, 60, 28):
            h = R.uniform(9, 30)
            box(f"A_Bld{n}", (24, 22, h), V(bx, by, h / 2), R.choice(m["facades"]), outline=0.06, coll_=c); n += 1
    for k in range(-12, 13):   # streetlights
        for y in (-25, 51):
            x = k * 24
            cyl(f"A_LampPole{k}{y}", 0.12, 0.09, 8, V(x, y, 4), m["steel"], outline=0.02, coll_=c, seg=8)
            between(f"A_LampArm{k}{y}", V(x, y, 7.9), V(x, y + (-2 if y > 0 else 2), 8.1), 0.06, m["steel"], c, seg=6)
            box(f"A_LampHead{k}{y}", (0.4, 0.8, 0.15), V(x, y + (-2.2 if y > 0 else 2.2), 8.0), m["lamp"], coll_=c)
    for k in range(14):        # parked work trucks / vans along the curbs
        x = -150 + k * 23 + R.uniform(-3, 3); y = R.choice((-27.5, 57.5))
        truck(f"A_Truck{k}", x, y, 90, m, c)
    for k in range(20):        # street trees
        x = -200 + k * 21; y = R.choice((-41, 71))
        cyl(f"A_TreeT{k}", 0.18, 0.15, 3, V(x, y, 1.5), M()["trunk"], coll_=c, seg=8)
        sphere(f"A_TreeC{k}", (1.8, 1.8, 2.0), V(x, y, 4.2), M()["palm"], coll_=c, seg=12, rings=8, outline=0.03)
    kit.sky_clouds(AX, AY, coll("A_Sky"), n=16)
    kit.cloud_bank("BankA", AX, AY + 45, 128, coll("A_Sky"), spread=30)


def truck(name, x, y, rot, m, c, col=None):
    root = empty(name, V(x, y, 0), coll_=c, rot=(0, 0, rot))
    col = col or R.choice((m["white"], m["orange"], m["red"], mat("A_Blue", "#2E6FB5", rough=0.4)))
    box(f"{name}_cab", (2.2, 2.0, 1.9), (0, -2.4, 1.45), col, parent=root, bevel=0.15, outline=0.03, coll_=c)
    box(f"{name}_win", (2.0, 0.05, 0.8), (0, -3.42, 1.9), mat("A_Win", "#2A3E4E", rough=0.1, spec=0.8), parent=root, coll_=c)
    box(f"{name}_bed", (2.3, 4.2, 1.0), (0, 0.9, 1.1), m["white"], parent=root, bevel=0.05, outline=0.03, coll_=c)
    for wx in (-1.05, 1.05):
        for wy in (-2.4, 1.6):
            cyl(f"{name}_wh{wx}{wy}", 0.45, 0.45, 0.35, (wx, wy, 0.45), m["black"], rot=(0, 90, 0), parent=root, coll_=c, seg=14)
    return root


def site(m, c):
    # fence along the pad edge with a gate gap
    for k in range(-17, 18):
        for y in (-20, 44):
            if y == -20 and abs(k) < 3: continue
            x = k * 2
            cyl(f"A_Fence{k}{y}", 0.04, 0.04, 2.0, V(x, y, 1.0), m["steel"], coll_=c, seg=6)
            box(f"A_FenceP{k}{y}", (2.0, 0.02, 1.7), V(x + 1, y, 1.05), mat("A_Mesh", "#6E7378", var=0.0, spec=0.6), coll_=c)
    for k in range(18):        # cones
        x, y = R.uniform(-18, 18), R.choice((R.uniform(-18, -6), R.uniform(28, 40)))
        cone(f"A_Cone{k}", x, y, m, c)
    for k in range(9):         # striped barriers
        x = -14 + k * 3.4; y = R.choice((-8.0, 30.5))
        root = empty(f"A_Bar{k}", V(x, y, 0), coll_=c, rot=(0, 0, R.uniform(-8, 8)))
        box(f"A_Bar{k}_b", (3.0, 0.25, 0.7), (0, 0, 0.85), m["stripe"], parent=root, bevel=0.03, outline=0.02, coll_=c)
        for s in (-1, 1):
            box(f"A_Bar{k}_f{s}", (0.2, 0.9, 0.12), (s * 1.2, 0, 0.06), m["black"], parent=root, coll_=c)
            box(f"A_Bar{k}_l{s}", (0.12, 0.12, 0.6), (s * 1.2, 0, 0.4), m["black"], parent=root, coll_=c)
    # cement mixer truck with a turning drum
    mix = truck("A_Mixer", 15, 6, -20, m, c, col=m["white"])
    drum = empty("A_Drum", (0, 1.0, 2.2), parent=mix, coll_=c, rot=(-12, 0, 0))
    cyl("A_DrumBody", 1.25, 0.6, 4.2, (0, 0, 0), m["orange"], rot=(90, 0, 0), parent=drum, outline=0.03, coll_=c, seg=16)
    for k in range(4):
        box(f"A_DrumFin{k}", (0.08, 3.6, 0.1), (math.cos(k * 1.57) * 1.0, 0, math.sin(k * 1.57) * 1.0), m["white"], parent=drum, coll_=c)
    key(drum, "rotation_euler", 1, (math.radians(-12), 0, 0), "LINEAR")
    key(drum, "rotation_euler", C.FRAME_END, (math.radians(-12), math.radians(1600), 0), "LINEAR")
    # road roller
    rr = empty("A_Roller", V(-15, 33, 0), coll_=c, rot=(0, 0, 70))
    for y_ in (-1.4, 1.4):
        cyl(f"A_Drum{y_}", 0.7, 0.7, 1.9, (0, y_, 0.7), m["steel"], rot=(0, 90, 0), parent=rr, outline=0.03, coll_=c, seg=16)
    box("A_RollerBody", (1.7, 2.2, 1.0), (0, 0, 1.4), m["yellow"], parent=rr, bevel=0.1, outline=0.03, coll_=c)
    box("A_RollerSeat", (1.0, 0.8, 0.9), (0, 0.3, 2.3), m["black"], parent=rr, coll_=c)
    # pallets, rebar, timber, toolboxes, generator, cabin, toilet, hoses
    for k in range(5):
        x, y = -17 + R.uniform(-1, 1), 8 + k * 2.6
        for j in range(R.randint(2, 5)):
            box(f"A_Pal{k}_{j}", (1.2, 1.0, 0.14), V(x, y, 0.07 + j * 0.16), m["wood"], outline=0.01, coll_=c)
        box(f"A_PalLoad{k}", (1.1, 0.9, 0.6), V(x, y, 0.9 + j * 0.16), mat("A_Bags", "#D9D2C2", var=0.1), outline=0.015, coll_=c)
    for k in range(3):
        for j in range(12):
            between(f"A_Rebar{k}_{j}", V(-12, 20 + k * 1.2 + j * 0.06, 0.12 + (j % 3) * 0.06), V(-4, 20.2 + k * 1.2 + j * 0.06, 0.12 + (j % 3) * 0.06), 0.025, m["rust"], c, seg=5)
    for j in range(6):
        box(f"A_Timber{j}", (4.0, 0.25, 0.2), V(12, 24 + (j % 3) * 0.3, 0.12 + (j // 3) * 0.22), m["wood"], outline=0.01, coll_=c)
    for k, (x, y) in enumerate(((-6, -4), (5, -3), (8, 30), (-9, 27))):
        box(f"A_Tool{k}", (0.6, 0.3, 0.32), V(x, y, 0.16), m["red"], bevel=0.02, outline=0.01, coll_=c)
    box("A_Cabin", (6, 2.6, 2.7), V(-24, 30, 1.35), mat("A_CabinBlue", "#3C7DBF", rough=0.5), bevel=0.05, outline=0.03, coll_=c)
    box("A_Gen", (1.6, 1.0, 1.1), V(20, -6, 0.55), m["yellow"], bevel=0.05, outline=0.02, coll_=c)
    box("A_Loo", (1.2, 1.2, 2.3), V(-25, 36, 1.15), mat("A_LooBlue", "#2E5FB5"), bevel=0.05, outline=0.02, coll_=c)
    prev = V(20, -6, 0.1)
    for k in range(10):       # hose snaking across the pad
        nxt = prev + Vector((-2.2, 1.3 * math.sin(k), 0))
        between(f"A_Hose{k}", prev, nxt, 0.05, m["black"], c, seg=6); prev = nxt


def cone(name, x, y, m, c):
    cyl(f"{name}", 0.22, 0.03, 0.75, V(x, y, 0.4), m["orange"], outline=0.012, coll_=c, seg=12)
    cyl(f"{name}_s", 0.13, 0.11, 0.12, V(x, y, 0.5), m["white"], coll_=c, seg=12)
    box(f"{name}_b", (0.5, 0.5, 0.05), V(x, y, 0.025), m["orange"], coll_=c)


def crane(m, c):
    """Crawler crane: tracks, superstructure, counterweight, A-frame + pendants, 34 m lattice boom at 61 deg,
    real cab (floor, roof, back, frame, tinted glass, dash, levers, seat), hoist cable, hook, slings, granite slab."""
    for s in (-1, 1):
        box(f"A_Track{s}", (1.4, 9.5, 1.3), V(s * 2.4, 0, 0.65), m["black"], bevel=0.3, outline=0.04, coll_=c)
        for k in range(9):
            box(f"A_TrackPad{s}{k}", (1.45, 0.25, 0.1), V(s * 2.4, -4.2 + k * 1.05, 1.32), m["steel"], coll_=c)
    box("A_Body", (3.8, 6.4, 2.4), V(0.4, -0.6, 2.5), m["yellow"], bevel=0.1, outline=0.05, coll_=c)
    box("A_Counter", (4.2, 1.6, 2.0), V(0.4, -4.2, 2.6), m["black"], bevel=0.08, outline=0.05, coll_=c)
    box("A_Engine", (2.2, 2.6, 1.2), V(1.0, -2.2, 4.3), m["yellow"], bevel=0.08, outline=0.04, coll_=c)
    for k in range(6):
        box(f"A_Grill{k}", (0.05, 2.0, 0.6), V(2.12, -3.2 + k * 0.35, 3.0), m["black"], coll_=c)
    cyl("A_Exhaust", 0.12, 0.12, 1.4, V(1.6, -3.0, 5.4), m["steel"], coll_=c, seg=8)
    for s in (-1, 1):
        between(f"A_AFrame{s}", V(s * 1.2, -1.5, 3.7), V(0, -2.4, 8.0), 0.12, m["yellow"], c, outline=0.02, seg=8)
    # cab
    cx, cy0, cy1, z0, z1 = -2.6, 1.0, 2.9, 1.85, 4.15
    gl = glass_mat()
    box("A_CabFloor", (1.75, cy1 - cy0, 0.12), V(cx, (cy0 + cy1) / 2, z0), m["yellow"], outline=0.02, coll_=c)
    box("A_CabRoof", (1.85, cy1 - cy0 + 0.1, 0.14), V(cx, (cy0 + cy1) / 2, z1), m["yellow"], bevel=0.04, outline=0.03, coll_=c)
    box("A_CabBack", (1.75, 0.1, z1 - z0), V(cx, cy0, (z0 + z1) / 2), m["yellow"], outline=0.02, coll_=c)
    box("A_CabInner", (0.1, cy1 - cy0, z1 - z0), V(cx + 0.87, (cy0 + cy1) / 2, (z0 + z1) / 2), m["yellow"], outline=0.02, coll_=c)
    for nm, p0, p1 in (("FL", (cx - 0.87, cy1, z0), (cx - 0.87, cy1, z1)), ("FR", (cx + 0.87, cy1, z0), (cx + 0.87, cy1, z1)),
                       ("FT", (cx - 0.87, cy1, z1 - 0.05), (cx + 0.87, cy1, z1 - 0.05)), ("FB", (cx - 0.87, cy1, z0 + 0.95), (cx + 0.87, cy1, z0 + 0.95)),
                       ("SL", (cx - 0.87, cy0, z0), (cx - 0.87, cy0, z1)), ("ST", (cx - 0.87, cy0, z1 - 0.05), (cx - 0.87, cy1, z1 - 0.05)),
                       ("SB", (cx - 0.87, cy0, z0 + 0.95), (cx - 0.87, cy1, z0 + 0.95)), ("SM", (cx - 0.87, (cy0 + cy1) / 2, z0 + 0.95), (cx - 0.87, (cy0 + cy1) / 2, z1))):
        between(f"A_CabFrame{nm}", V(*p0), V(*p1), 0.045, m["black"], c, seg=6)
    box("A_CabGlassF", (1.7, 0.02, z1 - z0 - 1.0), V(cx, cy1, z0 + 0.95 + (z1 - z0 - 0.95) / 2), gl, coll_=c)
    box("A_CabGlassS", (0.02, cy1 - cy0, z1 - z0 - 1.0), V(cx - 0.87, (cy0 + cy1) / 2, z0 + 0.95 + (z1 - z0 - 0.95) / 2), gl, coll_=c)
    box("A_CabLowerF", (1.75, 0.08, 0.9), V(cx, cy1, z0 + 0.5), m["yellow"], outline=0.015, coll_=c)
    box("A_CabDash", (1.6, 0.35, 0.5), V(cx, cy1 - 0.3, z0 + 0.75), m["black"], outline=0.015, coll_=c)
    for k, col in enumerate(("#E8E8D8", "#FF4A2A", "#2AFF6A", "#FFC915")):
        box(f"A_Gauge{k}", (0.14, 0.03, 0.12), V(cx - 0.5 + k * 0.33, cy1 - 0.48, z0 + 0.92), mat(f"A_Gauge{k}", col, emit=0.8), coll_=c)
    box("A_Seat", (0.6, 0.6, 0.12), V(cx, 1.55, z0 + 0.48), m["black"], outline=0.012, coll_=c)
    box("A_SeatBack", (0.6, 0.12, 0.8), V(cx, 1.22, z0 + 0.9), m["black"], outline=0.012, coll_=c)
    levers = []
    for k, x in enumerate((cx - 0.26, cx + 0.26)):
        piv = empty(f"A_LeverPiv{k}", V(x, 2.3, z0 + 0.45), coll_=c)
        cyl(f"A_Lever{k}", 0.025, 0.025, 0.5, (0, 0, 0.25), m["steel"], parent=piv, coll_=c, seg=6)
        sphere(f"A_Knob{k}", (0.05, 0.05, 0.06), (0, 0, 0.52), m["red"], parent=piv, coll_=c, seg=10, rings=6)
        levers.append(piv)
    # boom
    pivot = V(0, 2.2, 3.5)
    boom = empty("A_Boom", pivot, coll_=c, rot=(61, 0, 0))
    L = 34.0
    for sx in (-0.7, 0.7):
        for sz in (-0.5, 0.5):
            cyl(f"A_Chord{sx}{sz}", 0.11, 0.11, L, (sx, L / 2, sz), m["yellow"], parent=boom, rot=(90, 0, 0), outline=0.03, coll_=c, seg=8)
    for k in range(17):
        y = k * L / 17
        between(f"A_Lace{k}a", (-0.7, y, -0.5), (0.7, y + L / 34, 0.5), 0.05, m["yellow"], c, parent=boom, seg=6)
        between(f"A_Lace{k}b", (0.7, y, -0.5), (-0.7, y + L / 34, 0.5), 0.05, m["yellow"], c, parent=boom, seg=6)
    cyl("A_Sheave", 0.45, 0.45, 0.4, (0, L, 0), m["steel"], parent=boom, rot=(0, 90, 0), outline=0.02, coll_=c)
    bpy.context.view_layer.update()
    tip = boom.matrix_world @ Vector((0, L, 0))
    for s in (-1, 1):
        between(f"A_Pendant{s}", V(0, -2.4, 8.0), tip + Vector((s * 0.5, 0, 0)), 0.04, m["black"], c, seg=6)
    for f, ang in ((1, 61), (C.SNAP, 61), (C.SNAP + 3, 64.5), (C.SNAP + 8, 59.5), (C.SNAP + 14, 61.6), (C.SNAP + 22, 61)):
        key(boom, "rotation_euler", f, (math.radians(ang), 0, 0))
    # slab, hook, cables
    slab_p = V(0, 19.0, 1.5)
    slab = box("A_Slab", (3.4, 9.0, 3.0), slab_p, m["granite"], bevel=0.08, outline=C.OUTLINE["big"], coll_=c)
    strain = [(1, 0, 0), (30, 0.04, 0.5), (50, 0.12, -0.6), (70, 0.2, 0.7), (90, 0.25, -0.5), (C.SNAP, 0.3, 0.4),
              (C.SNAP + 5, -0.06, 0), (C.SNAP + 8, 0.05, 0), (C.SNAP + 11, 0, 0)]
    for f, dz, rx in strain:
        key(slab, "location", f, slab_p + Vector((0, 0, dz))); key(slab, "rotation_euler", f, (math.radians(rx), 0, 0))
    hz = slab_p.z + 1.5
    hook = empty("A_Hook", Vector((tip.x, tip.y, hz + 6.5)), coll_=c)
    sphere("A_HookBlock", (0.5, 0.35, 0.7), (0, 0, 0), m["yellow"], parent=hook, outline=0.03, coll_=c)
    cable = mat("A_Cable", "#2B2B2B", var=0.0)
    whole = between("A_CableWhole", tip, hook.location, 0.06, cable, c, seg=8)
    key(whole, "scale", C.SNAP - 1, (1, 1, 1), "CONSTANT"); key(whole, "scale", C.SNAP, (0, 0, 0), "CONSTANT")
    for k in range(8):   # strain vibration: the taut cable thrums (tiny sideways shimmy)
        f = 40 + k * 9
        key(whole, "location", f, whole.location + Vector((0.04 if k % 2 else -0.04, 0, 0)), "LINEAR")
    mid = (tip + hook.location) / 2
    up = empty("A_CableUpPiv", tip, coll_=c)
    between("A_CableUp", Vector((0, 0, 0)), mid - tip, 0.06, cable, c, parent=up, seg=8)
    lo = empty("A_CableLoPiv", hook.location.copy(), coll_=c)
    between("A_CableLo", Vector((0, 0, 0)), mid - hook.location, 0.06, cable, c, parent=lo, seg=8)
    for ob in (up, lo):
        for ch in ob.children:
            key(ch, "scale", 1, (0, 0, 0), "CONSTANT"); key(ch, "scale", C.SNAP, (1, 1, 1), "CONSTANT")
    for f, ang in ((C.SNAP, 0), (C.SNAP + 4, 55), (C.SNAP + 9, 20), (C.SNAP + 16, 35), (C.SNAP + 30, 28)):
        key(up, "rotation_euler", f, (math.radians(ang), math.radians(ang * 0.4), 0))
    for f, ang in ((C.SNAP, 0), (C.SNAP + 6, -70), (C.SNAP + 12, -88)):
        key(lo, "rotation_euler", f, (math.radians(ang), 0, 0))
    key(hook, "location", C.SNAP, hook.location.copy()); key(hook, "location", C.SNAP + 10, Vector((hook.location.x, hook.location.y, hz + 0.4)))
    key(lo, "location", C.SNAP, lo.location.copy()); key(lo, "location", C.SNAP + 10, Vector((lo.location.x, lo.location.y, hz + 0.4)))
    for k, (dx, dy) in enumerate(((-1.4, -3.8), (1.4, -3.8), (-1.4, 3.8), (1.4, 3.8))):
        sl = between(f"A_Sling{k}", hook.location, Vector((slab_p.x + dx, slab_p.y + dy, hz)), 0.04, cable, c, seg=6)
        key(sl, "scale", C.SNAP + 1, (1, 1, 1), "CONSTANT"); key(sl, "scale", C.SNAP + 2, (1, 1, 0), "CONSTANT")
    fx.sparks("A_Snap", mid, C.SNAP, c, n=34)
    fx.sparks("A_Snap2", mid + Vector((0, 0, -0.5)), C.SNAP + 1, c, n=16, speed=0.25)
    for k in range(6):
        p = slab_p + Vector((R.uniform(-1.8, 1.8), R.choice((-4.6, 4.6)), -1.45))
        fx.dust(f"A_SlabDust{k}", p, C.SNAP + 5, c, n=8, spread=2.2, size=0.45, rise=1.4, col="#CFC4B5")
        fx.chips(f"A_SlabChip{k}", p + Vector((0, 0, 0.3)), C.SNAP + 5, c, n=6, speed=0.09, size=0.08)
    return levers


def operator(levers, c):
    seat_z = 1.85 + 0.48 + 0.06
    w = P.worker("Operator", V(-2.6, 1.6, seat_z - 0.82), 180, c, skin=2, gear="hardhat", gear_col="#FFC915",
                 brows="angry", mouth="grit", extras=("vest",), shirt="#3A6EA5", pants="#2B3A55")
    w.legs(1, l=-88, r=-84, kl=88, kr=84)
    for f, ang in ((1, 0), (30, -10), (52, -26), (70, -30), (90, -34), (C.SNAP, -36), (C.SNAP + 6, 8), (C.SNAP + 30, 0)):
        for k, lv in enumerate(levers):
            key(lv, "rotation_euler", f, (math.radians(-ang if k else ang * 0.8), 0, 0))
    for f in range(1, 190, 6):
        P._eval(f)
        for k, side in enumerate(("R", "L")):
            knob = levers[k].matrix_world @ Vector((0, 0, 0.5))
            w.ik(side, knob, f, pole=(0.6, 0.4, -1))
    for f, t, tr in ((1, 0, 0), (40, -4, 6), (60, 5, -8), (75, -6, 10), (90, 6, -6), (C.SNAP, -12, 0), (C.SNAP + 8, 10, 18), (170, 0, 0)):
        w.head_look(f, tilt=t, turn=tr)
    for f, lean in ((1, 0), (60, -12), (C.SNAP, -18), (C.SNAP + 6, 10), (C.SNAP + 20, 0)):
        key(w.hips, "rotation_euler", f, (math.radians(lean), 0, 0))
    fx.sweat("Op", w.head, 20, 180, c, every=18)
    fx.sweat("Op2", w.head, 32, 180, c, every=22, off=(-0.12, -0.17, 0.1))
    return w


def crew(c):
    vests = [dict(extras=("vest",), gear="hardhat", gear_col=g, shirt=s, pants="#2B3A55")
             for g, s in (("#FFC915", "#5A7FA8"), ("#F1F0EA", "#7A8B5A"), ("#F26A1B", "#A85A3A"), ("#FFC915", "#3A6EA5"))]
    banks = P.worker("A_Banksman", V(5.5, 12.5, 0.08), 200, c, brows="raised", mouth="open", **vests[0])
    P.signal(banks, 1, C.SNAP, period=24)
    banks.arm_rest("R", C.SNAP + 4, -60, 30, -60); banks.arm_rest("L", C.SNAP + 4, -60, 30, -60)
    key(banks.root, "location", C.SNAP + 2, banks.root.location.copy())
    key(banks.root, "location", C.SNAP + 16, banks.root.location + Vector((1.5, -1.6, 0)))
    for i, (p0, p1) in enumerate((((-12, -6), (12, -6)), ((14, 30), (-10, 34)), ((-20, 12), (-20, 30)), ((10, -14), (10, 4)), ((-5, 36), (8, 36)))):
        w = P.worker(f"A_Crew{i}", V(*p0, 0.08), 0, c, **vests[i % 4])
        P.loop_walk(w, V(*p0, 0.08), V(*p1, 0.08), c, f0=1 + i * 7)
    for i, (x, y, fc) in enumerate(((-8, 8, -60), (9, 28, 150))):
        w = P.worker(f"A_Watch{i}", V(x, y, 0.08), fc, c, brows="raised", mouth="flat", **vests[(i + 1) % 4])
        P.breathe(w, 1, 200); w.arm_rest("L", 1, -25, 10, -70); w.arm_rest("R", 1, -25, 10, -70)
        w.head_look(C.SNAP + 2, tilt=-20); w.arm_rest("R", C.SNAP + 6, -120, 20, -40)


def build_dynamic():
    c = coll("A_World"); m = mats()
    levers = crane(m, c); operator(levers, c); crew(c)


def build_static():
    c = coll("A_World"); m = mats()
    city(m, c); site(m, c)
