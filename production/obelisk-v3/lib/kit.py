"""Reusable world pieces written for V3: displaced rock faces, palms, cacti, scrub, boulders, clouds,
mudbrick houses, temples, props, ground meshes and the ground-dressing scatter."""
import bpy, bmesh, math, random
from mathutils import Vector, noise
import config as C
from .util import mat, stone_mat, box, sphere, cyl, between, empty, coll, key, _bm_to_obj, add_outline, hexc

R = random.Random(42)
_M = {}


def M():
    """Shared material set (built once)."""
    if _M: return _M
    _M.update(
        sand=mat("V3Sand", C.PAL["sand"], var=0.0, scale=0.08, ramp=[(0.3, "#D29A55"), (0.55, "#E6AE65"), (0.8, "#F0C27E")], bump=0.15),
        sand_far=mat("V3SandFar", "#E7B26C", var=0.06, scale=0.01),
        granite=stone_mat("V3Granite", [(0.30, "#7E605C"), (0.45, "#B48C86"), (0.62, "#D5AEA4"), (0.78, "#F1DAD0")],
                          scale=26.0, cracks=0.35, violet=0.38, rim=0.16),
        bedrock=stone_mat("V3Bedrock", [(0.28, "#6C5450"), (0.48, "#9A7A72"), (0.66, "#BE9A8E"), (0.8, "#DABBAE")],
                          scale=9.0, cracks=0.5, violet=0.42, rim=0.12),
        dolerite=stone_mat("V3Dolerite", [(0.3, "#1E2226"), (0.6, "#3B4147"), (0.85, "#5C646B")], scale=18, violet=0.3),
        wood=mat("V3Wood", C.PAL["wood"], var=0.2, scale=9, ramp=[(0.3, "#6A4226"), (0.8, "#A87244")]),
        rope=mat("V3Rope", C.PAL["rope"], var=0.15, scale=20, ramp=[(0.3, "#9C7A48"), (0.8, "#E0C08A")]),
        reed=mat("V3Basket", "#C59A55", var=0.2, scale=14, ramp=[(0.3, "#8E6A34"), (0.8, "#DDB775")]),
        rock=mat("V3Rock", "#A9826C", var=0.25, scale=4, ramp=[(0.3, "#7E5C48"), (0.8, "#CDA488")]),
        chip=mat("V3Chip", "#B98E82", var=0.25, scale=6),
        cactus=mat("V3Cactus", "#4E7A3A", var=0.15, scale=8, ramp=[(0.3, "#3A5F2C"), (0.8, "#6E9A48")]),
        scrub=mat("V3Scrub", "#7A8640", var=0.2, scale=5, ramp=[(0.3, "#56622C"), (0.8, "#98A452")]),
        palm=mat("V3Palm", C.PAL["palm"], var=0.2, scale=6, ramp=[(0.3, C.PAL["palm_dark"]), (0.8, "#6FA548")]),
        trunk=mat("V3Trunk", C.PAL["trunk"], var=0.25, scale=12, ramp=[(0.3, "#5C3F24"), (0.8, "#9A7046")]),
        mud=stone_mat("V3Mudbrick", [(0.3, "#A9744A"), (0.6, "#C99464"), (0.85, "#DDB283")], scale=3.0,
                      brick=(0.9, 0.36, 0.06), violet=0.35, rim=0.1),
        plaster=mat("V3Plaster", "#E8D2AE", var=0.08, scale=3),
        dark=mat("V3Doorway", "#2A1C14", var=0.0),
        water=mat("V3Nile", C.PAL["water"], rough=0.06, spec=0.9, var=0.0, emit=0.12,
                  ramp=[(0.3, "#1F7E9E"), (0.7, "#4FC0D6")], scale=0.05, bump=0.25, ripple=0.6),
        grass=mat("V3Bank", "#6E9A3E", var=0.2, scale=0.3, ramp=[(0.3, "#4E7A2C"), (0.8, "#8DB24E")]),
        mesa=stone_mat("V3Mesa", [(0.3, "#9E4D2C"), (0.6, C.PAL["mesa"]), (0.85, "#E39A66")], scale=0.02,
                       wave=dict(scale=0.06, axis="Z", dist=1.5), violet=0.5),
        temple=stone_mat("V3Temple", [(0.3, "#C9A774"), (0.6, "#E2C792"), (0.85, "#F4E3BC")], scale=0.5,
                         brick=(2.0, 1.0, 0.05), violet=0.4),
        cloud=_cloud(),
        cloths=[mat(f"V3Cloth{i}", col, var=0.08, scale=4) for i, col in
                enumerate(("#C8432F", "#2E6FB5", "#F2B33D", "#2A9D8F", "#E8DCC4", "#9B3D7A"))],
    )
    return _M


def _cloud():
    from .util import _MATS, _new_mat, _finish
    if "V3Cloud" in _MATS: return _MATS["V3Cloud"]
    m_, nt = _new_mat("V3Cloud"); N, L = nt.nodes, nt.links
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sep.inputs[0])
    cr = N.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements
    e[0].position, e[0].color = 0.2, hexc("#EDB394"); e[1].position, e[1].color = 0.75, hexc("#FFF8EE")
    mid = e.new(0.45); mid.color = hexc("#F9DCC4")
    L.new(sep.outputs["Z"], cr.inputs["Fac"])
    em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 0.92
    L.new(cr.outputs["Color"], em.inputs["Color"])
    _finish(m_, em.outputs[0], False); _MATS["V3Cloud"] = m_
    return m_


# ------------------------------------------------------------------ meshes
def grid_mesh(name, x0, x1, y0, y1, nx, ny, zf, m, c, smooth=True):
    """Height-field mesh: zf(x, y) -> z."""
    bm = bmesh.new()
    verts = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx; y = y0 + (y1 - y0) * j / ny
            row.append(bm.verts.new((x, y, zf(x, y))))
        verts.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i]))
    return _bm_to_obj(name, bm, m, c, smooth)


def rock_face(name, origin, u, v, nu, nv, du, dv, depth, m, c, seed=0, outline=0.0):
    """Hand-pounded rock face: a grid spanned by u (length du) and v (length dv) from origin, pushed along
    u x v by scalloped dimples (pounder marks) + noise, so trench walls never read as flat slabs."""
    origin, u, v = Vector(origin), Vector(u).normalized(), Vector(v).normalized()
    n = u.cross(v).normalized()
    bm = bmesh.new()
    rows = []
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            s, t = du * i / nu, dv * j / nv
            edge = min(1.0, t / 0.4, (dv - t) / 0.4) if dv > 1 else 1.0
            dimple = (math.sin(s * 2.1 + seed) * math.sin(t * 2.6 + seed * 0.7)) ** 2
            nz = noise.noise(Vector((s * 0.7 + seed, t * 0.7, seed * 3.1)))
            off = depth * (0.65 * dimple + 0.35 * nz) * max(edge, 0.0)
            row.append(bm.verts.new(origin + u * s + v * t + n * off))
        rows.append(row)
    for j in range(nv):
        for i in range(nu):
            bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    ob = _bm_to_obj(name, bm, m, c, True)
    if outline: add_outline(ob, outline)
    return ob


# ------------------------------------------------------------------ plants & rocks
def palm(name, x, y, z, h, c, sway=False, fronds=8):
    m = M()
    lean = Vector((R.uniform(-0.5, 0.5), R.uniform(-0.5, 0.5), 0)) * (h * 0.06)
    seg = 5; base = Vector((x, y, z)); prev = base
    for k in range(seg):
        t = (k + 1) / seg
        p = base + Vector((0, 0, h * t)) + lean * (t * t)
        between(f"{name}_t{k}", prev, p, 0.2 - 0.07 * t, m["trunk"], c, outline=0.02 if h < 20 else 0, seg=8)
        prev = p
    crown = empty(f"{name}_crown", prev, coll_=c)
    for k in range(fronds):
        a = 360 * k / fronds + R.uniform(-12, 12)
        piv = empty(f"{name}_fp{k}", (0, 0, 0), parent=crown, coll_=c, rot=(0, 0, a))
        sphere(f"{name}_f{k}", (0.28 * h / 8, 1.6 * h / 8, 0.05 * h / 8), (0, 1.4 * h / 8, -0.25 * h / 8), m["palm"],
               rot=(-24, 0, 0), parent=piv, coll_=c, seg=10, rings=6, outline=0.012 if h < 20 else 0)
    sphere(f"{name}_dates", (0.3, 0.3, 0.25), (0, 0, -0.2), m["trunk"], parent=crown, coll_=c, seg=8, rings=5)
    if sway:
        ph = R.randint(0, 39)
        for i, f in enumerate(range(1 + ph, C.FRAME_END + 60, 40)):
            s = 1 if i % 2 else -1
            key(crown, "rotation_euler", f, (math.radians(2.5 * s), math.radians(1.5 * s), 0))
    return crown


def cactus(name, x, y, z, c, h=None):
    m = M(); h = h or R.uniform(1.4, 2.8)
    cyl(f"{name}", 0.28, 0.23, h, (x, y, z + h / 2), m["cactus"], outline=0.025, coll_=c, seg=10)
    sphere(f"{name}_top", (0.23, 0.23, 0.18), (x, y, z + h), m["cactus"], coll_=c, seg=10, rings=6)
    for s in (-1, 1):
        if R.random() < 0.75:
            zz = z + R.uniform(0.6, h * 0.6)
            cyl(f"{name}_a{s}", 0.14, 0.12, 0.5, (x + s * 0.42, y, zz), m["cactus"], rot=(0, 90, 0), outline=0.02, coll_=c, seg=8)
            cyl(f"{name}_u{s}", 0.13, 0.11, 0.75, (x + s * 0.66, y, zz + 0.36), m["cactus"], outline=0.02, coll_=c, seg=8)


def scrub(name, x, y, z, c, big=1.0):
    m = M()
    for j in range(R.randint(2, 4)):
        r = R.uniform(0.35, 0.8) * big
        sphere(f"{name}_{j}", (r, r * R.uniform(0.8, 1.1), r * 0.6), (x + R.uniform(-.6, .6) * big, y + R.uniform(-.6, .6) * big, z + r * 0.3),
               m["scrub"], coll_=c, seg=9, rings=5, outline=0.02 if big < 2 else 0)


def boulders(name, x, y, z, c, big=1.0):
    m = M()
    for k in range(R.randint(3, 6)):
        r = R.uniform(0.2, 0.6) * big
        sphere(f"{name}_{k}", (r, r * R.uniform(0.7, 1), r * R.uniform(0.45, 0.7)),
               (x + R.uniform(-0.8, 0.8) * big, y + R.uniform(-0.8, 0.8) * big, z + r * 0.25), m["rock"],
               rot=(0, 0, R.uniform(0, 360)), coll_=c, seg=7, rings=5, outline=0.02 if big < 3 else 0)


def cloud_cluster(name, cx, cy, cz, size, c):
    """Layered cumulus: flat-bottomed, many lumps of different sizes, no outline."""
    m = M()
    for k in range(R.randint(11, 16)):
        r = size * R.uniform(0.35, 1.0)
        dx, dy = R.uniform(-1.6, 1.6) * size, R.uniform(-0.6, 0.6) * size
        dz = abs(R.gauss(0, 0.35)) * size
        sphere(f"{name}_{k}", (r * R.uniform(1.2, 1.8), r * R.uniform(0.9, 1.2), r * R.uniform(0.55, 0.8)),
               (cx + dx, cy + dy, cz + dz + r * 0.3), m["cloud"], coll_=c, seg=18, rings=10)


def sky_clouds(ox, oy, c, n=16, near=(700, 1600)):
    for i in range(n):
        a = math.radians(R.uniform(0, 360)); d = R.uniform(*near)
        cloud_cluster(f"Cl{int(ox)}_{i}", ox + math.cos(a) * d, oy + math.sin(a) * d, R.uniform(260, 560), R.uniform(30, 60), c)
    for i in range(10):
        a = math.radians(R.uniform(0, 360)); d = R.uniform(1400, 2000)
        sphere(f"Strat{int(ox)}_{i}", (R.uniform(200, 360), 28, R.uniform(6, 11)), (ox + math.cos(a) * d, oy + math.sin(a) * d, R.uniform(120, 220)),
               M()["cloud"], rot=(0, 0, math.degrees(a) + 90), coll_=c, seg=24, rings=8)


def cloud_bank(name, cx, cy, cz, c, spread=40):
    """Dense bank the transition camera flies through (the cut between worlds hides inside it)."""
    for k in range(9):
        cloud_cluster(f"{name}{k}", cx + R.uniform(-spread, spread), cy + R.uniform(-spread, spread),
                      cz + R.uniform(-10, 10), R.uniform(14, 24), c)


# ------------------------------------------------------------------ props
def prop(kind, n, x, y, z, c):
    m = M(); rz = R.uniform(0, 360)
    if kind == "skid":
        box(f"Skid{n}", (0.25, R.uniform(2.2, 3.6), 0.22), (x, y, z + 0.11), m["wood"], rot=(0, 0, rz), outline=0.02, coll_=c)
    elif kind == "lever":
        cyl(f"Lever{n}", 0.07, 0.06, R.uniform(2.5, 3.5), (x, y, z + 0.08), m["wood"], rot=(90, 0, rz), outline=0.015, coll_=c, seg=8)
    elif kind == "rope":
        for j in range(3):
            cyl(f"Rope{n}_{j}", 0.42 - j * 0.09, 0.42 - j * 0.09, 0.07, (x, y, z + 0.035 + j * 0.07), m["rope"], outline=0.015, coll_=c, seg=16)
    elif kind == "basket":
        cyl(f"Bask{n}", 0.32, 0.24, 0.38, (x, y, z + 0.19), m["reed"], outline=0.02, coll_=c, seg=14)
        sphere(f"BaskFill{n}", (0.27, 0.27, 0.08), (x, y, z + 0.36), m["chip"], coll_=c, seg=10, rings=5)
    elif kind == "crate":
        s = R.uniform(0.5, 0.8)
        box(f"Crate{n}", (s, s, s * 0.8), (x, y, z + s * 0.4), m["wood"], rot=(0, 0, rz), bevel=0.03, outline=0.02, coll_=c)
    elif kind == "pounder":
        for j in range(R.randint(1, 3)):
            r = R.uniform(0.14, 0.22)
            sphere(f"Pound{n}_{j}", (r, r, r * 0.9), (x + j * 0.35, y + R.uniform(-.2, .2), z + r * 0.85), m["dolerite"], coll_=c, seg=10, rings=7, outline=0.015)
    elif kind == "jar":
        cyl(f"Jar{n}", 0.2, 0.12, 0.5, (x, y, z + 0.25), mat("V3Clay", "#B5653A", var=0.1), outline=0.015, coll_=c, seg=12)
    elif kind == "scrub":
        scrub(f"PScrub{n}", x, y, z, c, big=0.6)
    elif kind == "boulders":
        boulders(f"PBould{n}", x, y, z, c, big=0.8)


def chips_field(tag, x0, x1, y0, y1, z, n, c):
    m = M()
    for k in range(n):
        s = R.uniform(0.04, 0.14)
        box(f"{tag}Chip{k}", (s, s * R.uniform(0.6, 1.2), s * 0.5), (R.uniform(x0, x1), R.uniform(y0, y1), z + s * 0.2),
            m["chip"] if k % 3 else m["dolerite"], rot=(R.uniform(-20, 20), R.uniform(-20, 20), R.uniform(0, 360)), coll_=c)


def ladder(name, p0, p1, c):
    m = M(); p0, p1 = Vector(p0), Vector(p1)
    side = (p1 - p0).cross(Vector((0, 0, 1)))
    side = side.normalized() * 0.22 if side.length > 1e-3 else Vector((0.22, 0, 0))
    for s in (-1, 1):
        between(f"{name}_r{s}", p0 + side * s, p1 + side * s, 0.035, m["wood"], c, outline=0.01, seg=6)
    L = (p1 - p0).length
    for k in range(1, int(L / 0.35)):
        t = k * 0.35 / L
        q = p0.lerp(p1, t)
        between(f"{name}_s{k}", q - side, q + side, 0.025, m["wood"], c, seg=6)


def awning_house(name, x, y, z, rot, c, w=None, d=None, h=None, hat=False):
    """Mudbrick house: plastered walls, parapet, flat roof, dark doorway + windows, cloth awning on poles,
    roof clutter (jars, baskets, drying cloth)."""
    m = M()
    w = w or R.uniform(4.5, 7.5); d = d or R.uniform(4, 6); h = h or R.uniform(2.8, 4.2)
    root = empty(name, (x, y, z), coll_=c, rot=(0, 0, rot))
    box(f"{name}_w", (w, d, h), (0, 0, h / 2), m["mud"] if R.random() < 0.6 else m["plaster"], parent=root, bevel=0.06, outline=0.03, coll_=c)
    for s in (-1, 1):
        box(f"{name}_px{s}", (w + 0.1, 0.25, 0.45), (0, s * d / 2, h + 0.2), m["mud"], parent=root, outline=0.02, coll_=c)
        box(f"{name}_py{s}", (0.25, d, 0.45), (s * w / 2, 0, h + 0.2), m["mud"], parent=root, outline=0.02, coll_=c)
    box(f"{name}_door", (1.0, 0.1, 1.9), (R.uniform(-w / 4, w / 4), -d / 2 - 0.02, 0.95), m["dark"], parent=root, coll_=c)
    for k in range(R.randint(1, 3)):
        box(f"{name}_win{k}", (0.5, 0.1, 0.45), (R.uniform(-w / 2.5, w / 2.5), -d / 2 - 0.02, h * 0.72), m["dark"], parent=root, coll_=c)
    cl = R.choice(m["cloths"])
    aw = box(f"{name}_awn", (w * 0.7, 1.9, 0.05), (0, -d / 2 - 0.9, h * 0.62), cl, parent=root, rot=(-14, 0, 0), outline=0.015, coll_=c)
    for s in (-1, 1):
        cyl(f"{name}_pole{s}", 0.05, 0.05, h * 0.6, (s * w * 0.33, -d / 2 - 1.75, h * 0.3), m["wood"], parent=root, outline=0.01, coll_=c, seg=6)
    for k in range(R.randint(1, 3)):
        cyl(f"{name}_jar{k}", 0.18, 0.11, 0.45, (R.uniform(-w / 3, w / 3), R.uniform(-d / 3, d / 3), h + 0.22),
            mat("V3Clay", "#B5653A", var=0.1), parent=root, outline=0.012, coll_=c, seg=10)
    if R.random() < 0.5:
        box(f"{name}_dry", (1.6, 0.04, 0.8), (R.uniform(-w / 4, w / 4), d / 4, h + 0.8), R.choice(m["cloths"]), parent=root, coll_=c)
    if hat:   # Easter egg: a modern yellow hard hat left on the parapet
        hm = mat("EggHardHat", "#FFC915", rough=0.35, spec=0.6)
        sphere(f"{name}_HardHat", (0.17, 0.2, 0.12), (w / 2 - 0.4, -d / 2, h + 0.5), hm, parent=root, coll_=c, seg=14, rings=8,
               offset=(0, 0, 0.0), outline=0.01)
        cyl(f"{name}_HardHatBrim", 0.22, 0.22, 0.02, (w / 2 - 0.4, -d / 2 - 0.04, h + 0.44), hm, parent=root, coll_=c, seg=16)
    return root


def pylon_temple(name, x, y, rot, c, s=1.0):
    m = M()
    root = empty(name, (x, y, 0), coll_=c, rot=(0, 0, rot))
    for side in (-1, 1):
        cyl(f"{name}_py{side}", 9 * s, 6.5 * s, 22 * s, (side * 10 * s, 0, 11 * s), m["temple"], rot=(0, 0, 45), parent=root,
            seg=4, smooth=False, outline=0.1, coll_=c)
    box(f"{name}_gate", (6 * s, 5 * s, 14 * s), (0, 0, 7 * s), m["temple"], parent=root, outline=0.08, coll_=c)
    box(f"{name}_door", (3 * s, 5.2 * s, 8 * s), (0, 0, 4 * s), m["dark"], parent=root, coll_=c)
    for k in range(6):
        for side in (-1, 1):
            cyl(f"{name}_col{k}{side}", 1.1 * s, 1.0 * s, 12 * s, (side * 6 * s, 8 * s + k * 5 * s, 6 * s), m["temple"], parent=root, outline=0.05, coll_=c, seg=12)
    box(f"{name}_roof", (14 * s, 30 * s, 1.5 * s), (0, 20 * s, 12.7 * s), m["temple"], parent=root, outline=0.06, coll_=c)
    for side in (-1, 1):
        cyl(f"{name}_ob{side}", 1.0 * s, 0.6 * s, 18 * s, (side * 4 * s, -8 * s, 9 * s), m["granite"], parent=root, seg=4, smooth=False, outline=0.04, coll_=c)
    return root


def mesa(name, x, y, w, h, c):
    m = M()
    z = 0; tiers = R.randint(2, 4); ww = w
    for t in range(tiers):
        th = h / tiers
        cyl(f"{name}_{t}", ww, ww * 0.92, th, (x, y, z + th / 2), m["mesa"], seg=R.randint(6, 9), smooth=False, outline=C.OUTLINE["far"], coll_=c)
        z += th; ww *= R.uniform(0.7, 0.85)
    cyl(f"{name}_talus", w * 1.25, w * 0.9, h * 0.25, (x, y, h * 0.12), m["mesa"], seg=10, coll_=c)
