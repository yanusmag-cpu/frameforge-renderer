# Shared materials + mesh helpers (exec'd by core_world before the film's sets).
DR = random.Random(1901)
import bmesh as _bm
from mathutils import Quaternion, Euler
SWAY = []
def leafm(name, col): return toon('leaf_' + name, col)
LEAF = [leafm('a', (0.22, 0.62, 0.18)), leafm('b', (0.12, 0.45, 0.16)), leafm('c', (0.45, 0.72, 0.16)), leafm('d', (0.08, 0.36, 0.2)),
        leafm('e', (0.3, 0.55, 0.12))]
BLOOM = [toon('flower_pink', (1.0, 0.35, 0.6)), toon('flower_yel', (1.0, 0.82, 0.15)), toon('flower_purple', (0.62, 0.3, 0.85))]
BARK = toon('wood_bark', (0.48, 0.36, 0.26)); BARKD = toon('wood_barkd', (0.32, 0.23, 0.16)); BARKP = toon('wood_palm', (0.62, 0.5, 0.36))
MOSS = toon('leaf_moss', (0.32, 0.55, 0.16)); RED = toon('flower_red', (0.92, 0.12, 0.1)); ORANGE = toon('flower_or', (1.0, 0.5, 0.08))
ROCKM = toon('stone_river', (0.52, 0.5, 0.46)); MUD = surface('mud_floor', (0.45, 0.32, 0.2), (0.32, 0.22, 0.13), 3.0)
def floormat(name):
    m = D.materials.new(name); m.use_nodes = True; nt_ = m.node_tree; b = nt_.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.85
    g = node(nt_, 'ShaderNodeNewGeometry')
    n1 = node(nt_, 'ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 0.35; n1.inputs['Detail'].default_value = 6.0; nt_.links.new(g.outputs['Position'], n1.inputs['Vector'])
    n2 = node(nt_, 'ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 3.5; n2.inputs['Detail'].default_value = 8.0; nt_.links.new(g.outputs['Position'], n2.inputs['Vector'])
    cr = node(nt_, 'ShaderNodeValToRGB'); nt_.links.new(n1.outputs['Fac'], cr.inputs[0])
    cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[0].color = (0.42, 0.27, 0.13, 1)
    e = cr.color_ramp.elements.new(0.5); e.color = (0.55, 0.38, 0.18, 1)
    cr.color_ramp.elements[1].position = 0.66; cr.color_ramp.elements[1].color = (0.3, 0.45, 0.14, 1)
    mx = node(nt_, 'ShaderNodeMix', data_type='RGBA', blend_type='OVERLAY'); mx.inputs['Factor'].default_value = 0.35
    nt_.links.new(cr.outputs[0], mx.inputs['A']); nt_.links.new(n2.outputs['Color'], mx.inputs['B'])
    nt_.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Emission Color'].default_value = (0.45, 0.32, 0.18, 1); b.inputs['Emission Strength'].default_value = 0.12
    bp = node(nt_, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; nt_.links.new(n2.outputs['Fac'], bp.inputs['Height']); nt_.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


FLOOR = floormat('leaf_litter')
SAND = toon('sand_bank', (0.78, 0.62, 0.42)); MUSH_C = toon('cloth_mush', (0.95, 0.9, 0.8)); MUSH_R = toon('cloth_mushred', (0.88, 0.2, 0.12))
THATCH = toon('wood_thatch', (0.82, 0.66, 0.36)); PLANK = M['wood']; PLANKD = M['woodd']
METAL = toon('metal_alu', (0.82, 0.84, 0.88)); METALD = toon('metal_dark', (0.25, 0.26, 0.3)); CANRED = toon('metal_red', (0.85, 0.1, 0.08))
FAB = stripes('seat_fabric', (0.85, 0.42, 0.12), (0.6, 0.25, 0.08), 0.09); WHITEC = toon('cloth_white', (0.97, 0.96, 0.92))
CREAMW = toon('plaster_cabin', (0.94, 0.9, 0.82)); CARPET = stripes('cabin_carpet', (0.55, 0.22, 0.12), (0.75, 0.38, 0.12), 0.18)
GIFT = [stripes('gift_r', (0.9, 0.1, 0.12), (1.0, 0.85, 0.2), 0.12), stripes('gift_g', (0.1, 0.6, 0.25), (1.0, 0.95, 0.9), 0.1),
        stripes('gift_b', (0.15, 0.35, 0.9), (1.0, 0.85, 0.2), 0.14), stripes('gift_p', (0.75, 0.2, 0.7), (0.98, 0.95, 0.9), 0.1)]
RIBBON = toon('gold_ribbon', (1.0, 0.8, 0.2)); LIVERY_B = toon('metal_blue', (0.08, 0.3, 0.75)); LIVERY_R = toon('metal_redl', (0.85, 0.12, 0.1))
GLASSD = flat('glass_dark', (0.1, 0.16, 0.25), 0.1)
CLOUDM = D.materials.new('cloud_white'); CLOUDM.use_nodes = True
_b = CLOUDM.node_tree.nodes['Principled BSDF']; _b.inputs['Base Color'].default_value = (1.0, 0.99, 0.97, 1); _b.inputs['Roughness'].default_value = 0.9
_b.inputs['Emission Color'].default_value = (0.85, 0.88, 1.0, 1); _b.inputs['Emission Strength'].default_value = 0.35
STORMM = D.materials.new('cloud_storm'); STORMM.use_nodes = True
_b = STORMM.node_tree.nodes['Principled BSDF']; _b.inputs['Base Color'].default_value = (0.42, 0.45, 0.56, 1); _b.inputs['Roughness'].default_value = 0.95
_b.inputs['Emission Color'].default_value = (0.35, 0.4, 0.6, 1); _b.inputs['Emission Strength'].default_value = 0.12
BOLT = emission_mat('bolt_glow', (0.75, 0.85, 1.0), 60)
FIREM = emission_mat('fire_glow', (1.0, 0.45, 0.1), 25)
SMOKEM = flat('smoke_dark', (0.22, 0.22, 0.25), 0.9)
LAMP = emission_mat('glow_lamp', (1.0, 0.92, 0.75), 6)
FOAM = flat('foam', (0.95, 0.98, 1.0), 0.5, 0.25)


def watermat(name, deep, shallow, speed=0.6):
    m = D.materials.new(name); m.use_nodes = True; nt_ = m.node_tree; b = nt_.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.06
    g = node(nt_, 'ShaderNodeNewGeometry'); mp = node(nt_, 'ShaderNodeMapping'); nt_.links.new(g.outputs['Position'], mp.inputs['Vector'])
    mp.inputs['Scale'].default_value = (1.0, 0.35, 1.0)
    mp.inputs['Location'].default_value = (0, 0, 0); mp.inputs['Location'].keyframe_insert('default_value', frame=1)
    mp.inputs['Location'].default_value = (0, -speed * NF / FPS, 0); mp.inputs['Location'].keyframe_insert('default_value', frame=NF)
    n = node(nt_, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.6; n.inputs['Detail'].default_value = 4.0
    nt_.links.new(mp.outputs['Vector'], n.inputs['Vector'])
    v = node(nt_, 'ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 2.4; nt_.links.new(mp.outputs['Vector'], v.inputs['Vector'])
    fr = node(nt_, 'ShaderNodeMapRange'); fr.inputs['From Min'].default_value = 0.0; fr.inputs['From Max'].default_value = 0.08
    fr.inputs['To Min'].default_value = 1.0; fr.inputs['To Max'].default_value = 0.0; nt_.links.new(v.outputs['Distance'], fr.inputs['Value'])
    cr = node(nt_, 'ShaderNodeMix', data_type='RGBA'); cr.inputs['A'].default_value = (*deep, 1); cr.inputs['B'].default_value = (*shallow, 1)
    nt_.links.new(n.outputs['Fac'], cr.inputs['Factor'])
    fo = node(nt_, 'ShaderNodeMix', data_type='RGBA'); fo.inputs['B'].default_value = (0.92, 0.95, 0.9, 1)
    pw = node(nt_, 'ShaderNodeMath', operation='POWER'); pw.inputs[1].default_value = 3.0; nt_.links.new(fr.outputs[0], pw.inputs[0])
    ml = node(nt_, 'ShaderNodeMath', operation='MULTIPLY'); ml.inputs[1].default_value = 0.55; nt_.links.new(pw.outputs[0], ml.inputs[0])
    nt_.links.new(ml.outputs[0], fo.inputs['Factor']); nt_.links.new(cr.outputs['Result'], fo.inputs['A'])
    nt_.links.new(fo.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Emission Color'].default_value = (*shallow, 1); b.inputs['Emission Strength'].default_value = 0.15
    bp = node(nt_, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; nt_.links.new(n.outputs['Fac'], bp.inputs['Height'])
    nt_.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def crown(bm, c, r, n, rr, mi=1):
    for i in range(n):
        a = rr.uniform(0, 6.283); d = rr.uniform(0.2, 0.75) * r
        rad = rr.uniform(0.45, 0.75) * r
        p = c + Vector((math.cos(a) * d, math.sin(a) * d, rr.uniform(-0.25, 0.35) * r))
        before = set(bm.faces)
        ellip(bm, p, (rad, rad, rad * 0.62))
        for f_ in set(bm.faces) - before: f_.material_index = mi


def trunk(bm, base, top, r0, r1, seg=10, mi=0, ring=6):
    d = top - base; up = d.normalized(); side = up.orthogonal().normalized(); s2 = up.cross(side)
    rings = []
    for j in range(ring + 1):
        u = j / ring; c = base + d * u; r = r0 + (r1 - r0) * u
        rings.append([bm.verts.new(c + (side * math.cos(2 * math.pi * k / seg) + s2 * math.sin(2 * math.pi * k / seg)) * r) for k in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for k in range(seg):
            f_ = bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k])); f_.material_index = mi


def midtree_b(seed, h, flowers=False):
    def b(bm):
        rr = random.Random(seed)
        lean = Vector((rr.uniform(-0.5, 0.5), rr.uniform(-0.5, 0.5), 0))
        trunk(bm, Vector((0, 0, -0.2)), Vector((0, 0, h)) + lean, 0.32, 0.18, 8)
        crown(bm, Vector((0, 0, h + 1.2)) + lean, rr.uniform(2.4, 3.4), rr.randint(5, 8), rr)
        if flowers:
            for k in range(14):
                a = rr.uniform(0, 6.28); d = rr.uniform(0.5, 2.6)
                before = set(bm.faces)
                ellip(bm, Vector((math.cos(a) * d, math.sin(a) * d, h + 1.2 + rr.uniform(0.5, 2.2))) + lean, (0.45, 0.45, 0.35))
                for f_ in set(bm.faces) - before: f_.material_index = 2
    return b


def fern_b(seed):
    def b(bm):
        rr = random.Random(seed)
        for k in range(9):
            a = 2 * math.pi * k / 9 + rr.uniform(-0.25, 0.25); L = rr.uniform(0.9, 1.4); prev = None
            for i in range(8):
                u = i / 7; d = L * u; z = 0.9 * u - 0.75 * u * u; w = 0.16 * math.sin(math.pi * min(1, u * 1.05)) * (1.3 if i % 2 else 0.8)
                c = Vector((math.cos(a) * d, math.sin(a) * d, z)); s = Vector((-math.sin(a), math.cos(a), 0)) * w
                row = (bm.verts.new(c - s), bm.verts.new(c + Vector((0, 0, 0.02))), bm.verts.new(c + s))
                if prev: bm.faces.new((prev[0], row[0], row[1], prev[1])); bm.faces.new((prev[1], row[1], row[2], prev[2]))
                prev = row
    return b


def bush_b(seed):
    def b(bm):
        rr = random.Random(seed)
        for i in range(rr.randint(4, 7)):
            r = rr.uniform(0.35, 0.7); ellip(bm, Vector((rr.uniform(-0.6, 0.6), rr.uniform(-0.6, 0.6), r * 0.8)), (r, r, r * 0.85))
        if seed % 3 == 0:
            for k in range(9):
                before = set(bm.faces); ellip(bm, Vector((rr.uniform(-0.8, 0.8), rr.uniform(-0.8, 0.8), rr.uniform(0.6, 1.2))), (0.09, 0.09, 0.09))
                for f_ in set(bm.faces) - before: f_.material_index = 1
    return b


def rock_b(seed):
    def b(bm):
        rr = random.Random(seed)
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        for v in bm.verts:
            v.co *= rr.uniform(0.85, 1.15); v.co.z *= 0.6
            if v.co.z < 0: v.co.z *= 0.3
    return b


def log_b(seed):
    def b(bm):
        rr = random.Random(seed); L = rr.uniform(3, 6)
        trunk(bm, Vector((-L / 2, 0, 0.3)), Vector((L / 2, 0, 0.28)), 0.32, 0.27, 10, ring=4)
        for k in range(rr.randint(3, 6)):                         # moss and shelf fungus
            before = set(bm.faces); ellip(bm, Vector((rr.uniform(-L / 2, L / 2), 0, 0.55)), (rr.uniform(0.3, 0.7), 0.25, 0.08))
            for f_ in set(bm.faces) - before: f_.material_index = 1
            before = set(bm.faces); ellip(bm, Vector((rr.uniform(-L / 2, L / 2), -0.3, 0.35)), (0.12, 0.07, 0.02))
            for f_ in set(bm.faces) - before: f_.material_index = 2
    return b


def mush_b(bm):
    for k, (x, y, s) in enumerate(((0, 0, 1.0), (0.12, 0.05, 0.7), (-0.08, 0.1, 0.55))):
        trunk(bm, Vector((x, y, 0)), Vector((x, y, 0.14 * s)), 0.018 * s, 0.015 * s, 6, mi=0, ring=1)
        before = set(bm.faces); ellip(bm, Vector((x, y, 0.15 * s)), (0.07 * s, 0.07 * s, 0.035 * s))
        for f_ in set(bm.faces) - before: f_.material_index = 1


def sway(o, amp=0.05, speed=1.0):
    for i in (0, 1):
        o.keyframe_insert('rotation_euler', index=i, frame=1)
    SWAY.append((o, amp, speed))


def finish_sway():
    for o, amp, sp in SWAY:
        for fc in fcurves(o):
            if fc.data_path == 'rotation_euler':
                m_ = fc.modifiers.new('NOISE'); m_.scale = 40.0 / sp; m_.strength = amp * 2; m_.phase = DR.uniform(0, 100)


def grid_mesh(name, x0, x1, y0, y1, step, hfun, mat):
    nx, ny = int((x1 - x0) / step) + 1, int((y1 - y0) / step) + 1
    me = D.meshes.new(name); bm = bmesh.new(); vs = []
    for j in range(ny):
        for i in range(nx):
            x, y = x0 + i * step, y0 + j * step; vs.append(bm.verts.new((x, y, hfun(x, y))))
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = j * nx + i; bm.faces.new((vs[a], vs[a + 1], vs[a + nx + 1], vs[a + nx]))
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = link(D.objects.new(name, me)); me.materials.append(mat); return o


def flyer(name, wingmat, bodymat, span, n, centers, rad, zr, speed, flap):
    out = []
    for k in range(n):
        cx, cy = centers[k % len(centers)]; root = D.objects.new(name, None); link(root)
        bd = sphere(name + '_body', span * 0.12, (0, 0, 0), bodymat, 6, (0.5, 2.2, 0.5)); bd.parent = root
        for s in (-1, 1):
            me = D.meshes.new(name + '_wing'); bm = bmesh.new()
            vs = [bm.verts.new(q) for q in [(0, -span * 0.15, 0), (s * span * 0.5, -span * 0.25, 0), (s * span * 0.55, span * 0.2, 0), (0, span * 0.15, 0)]]
            bm.faces.new(vs if s > 0 else list(reversed(vs))); bm.to_mesh(me); bm.free(); w = link(D.objects.new(name + '_wing', me)); me.materials.append(wingmat)
            w.parent = root
            for f in range(1, NF + 1, 2):
                w.rotation_euler = (0, s * math.sin(f * flap + k) * 0.9, 0); w.keyframe_insert('rotation_euler', frame=f)
        ph = DR.uniform(0, 6.28); r = DR.uniform(*rad); z = DR.uniform(*zr)
        for f in range(1, NF + 1, 4):
            t = f / FPS; a = ph + t * speed
            root.location = (cx + r * math.cos(a) + 0.4 * math.sin(t * 3 + k), cy + r * math.sin(a * 1.3), z + 0.3 * math.sin(t * 2 + k))
            root.rotation_euler = (0, 0, a + math.pi / 2); root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)
        out.append(root)
    return out


def cloud_b(seed):
    def b(bm):
        rr = random.Random(seed); n = rr.randint(7, 11)
        for i in range(n):
            u = i / (n - 1) - 0.5; r_ = rr.uniform(2.2, 4.2) * (1.15 - abs(u))
            ellip(bm, Vector((u * 14 + rr.uniform(-1, 1), rr.uniform(-2.5, 2.5), r_ * 0.55 + rr.uniform(0, 1.6))), (r_, r_ * 0.9, r_ * 0.8))
        ellip(bm, Vector((0, 0, 0.6)), (8.5, 4.2, 1.2))
    return b


# ================================================================ Niagara materials
AUT = [toon('leaf_aut_or', (1.0, 0.5, 0.1)), toon('leaf_aut_red', (0.88, 0.2, 0.12)), toon('leaf_aut_yel', (1.0, 0.8, 0.18)),
       toon('leaf_aut_grn', (0.35, 0.62, 0.18)), toon('leaf_aut_bur', (0.6, 0.18, 0.15))]
def grassmat(name):
    m = D.materials.new(name); m.use_nodes = True; nt_ = m.node_tree; b = nt_.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.9
    g = node(nt_, 'ShaderNodeNewGeometry')
    n1 = node(nt_, 'ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 0.25; n1.inputs['Detail'].default_value = 4.0; nt_.links.new(g.outputs['Position'], n1.inputs['Vector'])
    n2 = node(nt_, 'ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 6.0; n2.inputs['Detail'].default_value = 8.0; nt_.links.new(g.outputs['Position'], n2.inputs['Vector'])
    cr = node(nt_, 'ShaderNodeValToRGB'); nt_.links.new(n1.outputs['Fac'], cr.inputs[0])
    cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[0].color = (0.3, 0.6, 0.16, 1)
    e = cr.color_ramp.elements.new(0.55); e.color = (0.45, 0.7, 0.2, 1)
    cr.color_ramp.elements[1].position = 0.72; cr.color_ramp.elements[1].color = (0.62, 0.62, 0.2, 1)
    mx = node(nt_, 'ShaderNodeMix', data_type='RGBA', blend_type='OVERLAY'); mx.inputs['Factor'].default_value = 0.3
    nt_.links.new(cr.outputs[0], mx.inputs['A']); nt_.links.new(n2.outputs['Color'], mx.inputs['B']); nt_.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Emission Color'].default_value = (0.35, 0.6, 0.2, 1); b.inputs['Emission Strength'].default_value = 0.15
    bp = node(nt_, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.3; nt_.links.new(n2.outputs['Fac'], bp.inputs['Height']); nt_.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


GRASS = grassmat('grass_park')
CLIFF = brickmat('stone_cliff', (0.62, 0.55, 0.48), (0.42, 0.36, 0.32), 0.35, 0.9)
LIMEST = brickmat('stone_lime', (0.82, 0.78, 0.7), (0.6, 0.55, 0.5), 0.8, 0.6)
OAK = stripes('wood_oak', (0.62, 0.38, 0.18), (0.5, 0.3, 0.13), 0.11)
IRON = toon('metal_iron', (0.18, 0.18, 0.22))
RAILM = toon('metal_rail', (0.12, 0.3, 0.2))
WALLP = stripes('wallpaper_rose', (0.92, 0.78, 0.7), (0.78, 0.5, 0.5), 0.12)
QUILT = stripes('cloth_quilt', (0.85, 0.25, 0.25), (0.98, 0.92, 0.8), 0.2)
BRICK = brickmat('brick_town', (0.68, 0.28, 0.2), (0.82, 0.78, 0.7), 3.0, 0.5)
COBBLE = surface('cobble_street', (0.5, 0.48, 0.46), (0.32, 0.3, 0.3), 3.0)
GASLAMP = emission_mat('glow_gas', (1.0, 0.75, 0.4), 18)
WINWARM = emission_mat('glow_window', (1.0, 0.72, 0.38), 3.5)
MOONM = emission_mat('glow_moon', (1.0, 0.98, 0.88), 6)
FLAGS = [stripes('flag_us', (0.85, 0.12, 0.15), (0.98, 0.96, 0.92), 0.12), stripes('flag_bl', (0.12, 0.25, 0.7), (0.98, 0.96, 0.92), 0.2),
         toon('cloth_bunt_r', (0.9, 0.15, 0.15)), toon('cloth_bunt_w', (0.98, 0.96, 0.92)), toon('cloth_bunt_b', (0.15, 0.3, 0.8))]
RAPIDM = watermat('water_rapids', (0.0, 0.22, 0.38), (0.1, 0.52, 0.6), 6.0)
BASINM = watermat('water_basin', (0.0, 0.26, 0.38), (0.12, 0.58, 0.62), 1.2)


def fallsmat(name):
    m = D.materials.new(name); m.use_nodes = True; nt_ = m.node_tree; b = nt_.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.3
    tc = node(nt_, 'ShaderNodeTexCoord'); mp = node(nt_, 'ShaderNodeMapping'); nt_.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    mp.inputs['Scale'].default_value = (0.9, 0.9, 0.05)
    mp.inputs['Location'].default_value = (0, 0, 0); mp.inputs['Location'].keyframe_insert('default_value', frame=1)
    mp.inputs['Location'].default_value = (0, 0, 22.0 * NF / FPS * 0.05); mp.inputs['Location'].keyframe_insert('default_value', frame=NF)
    n = node(nt_, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3.0; n.inputs['Detail'].default_value = 6.0; nt_.links.new(mp.outputs['Vector'], n.inputs['Vector'])
    cr = node(nt_, 'ShaderNodeValToRGB'); nt_.links.new(n.outputs['Fac'], cr.inputs[0])
    cr.color_ramp.elements[0].position = 0.38; cr.color_ramp.elements[0].color = (0.12, 0.52, 0.58, 1)
    cr.color_ramp.elements[1].position = 0.62; cr.color_ramp.elements[1].color = (0.95, 0.99, 1.0, 1)
    nt_.links.new(cr.outputs[0], b.inputs['Base Color']); nt_.links.new(cr.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 0.35
    for f_ in fcurves(nt_):
        for kp in f_.keyframe_points: kp.interpolation = 'LINEAR'
    return m


FALLSM = fallsmat('water_falls')
for m_ in (RAPIDM, BASINM):
    b_ = m_.node_tree.nodes['Principled BSDF']; b_.inputs['Roughness'].default_value = 0.4; b_.inputs['IOR'].default_value = 1.05
    b_.inputs['Emission Strength'].default_value = 0.12
    for f_ in fcurves(m_.node_tree):
        for kp in f_.keyframe_points: kp.interpolation = 'LINEAR'

def barrel_b(R0=0.55, H=1.6):
    def b(bm):
        prof = [(R0 * (0.86 + 0.14 * math.sin(math.pi * j / 10)), -H / 2 + H * j / 10) for j in range(11)]
        lathe_bm(bm, [(0.001, -H / 2)] + prof + [(0.001, H / 2)], 28)
    return b


def make_barrel(name, s=1.0, lid_obj=True, label=True):
    o = mk(name, barrel_b(0.55 * s, 1.6 * s), [OAK])
    for z in (-0.62, -0.3, 0.3, 0.62):
        r = 0.55 * s * (0.86 + 0.14 * math.cos(z / 0.8 * math.pi / 2)) + 0.015
        h = mk(name + '_hoop', lambda bm, r=r, z=z: lathe_bm(bm, [(r, z * s - 0.035 * s), (r + 0.01, z * s), (r, z * s + 0.035 * s)], 28), [IRON]); h.parent = o
    lid = mk(name + '_lid', lambda bm: lathe_bm(bm, [(0.001, 0.0), (0.49 * s, 0.0), (0.49 * s, 0.05 * s), (0.001, 0.05 * s)], 24), [OAK])
    lid.parent = o; lid.location = (0, 0, 0.78 * s)
    if label:
        try:
            tc_ = D.curves.new(name + '_label', 'FONT'); tc_.body = 'QUEEN OF THE MIST'; tc_.size = 0.09 * s; tc_.align_x = 'CENTER'; tc_.extrude = 0.004
            tl = link(D.objects.new(name + '_label', tc_)); tc_.materials.append(toon('paint_white', (0.98, 0.95, 0.85)))
            tl.parent = o; tl.location = (0, -0.555 * s, 0.05); tl.rotation_euler = (math.pi / 2, 0, 0)
        except Exception: pass
    return o, lid




BUSHP = [proto('bush%d' % k, bush_b(500 + k), [LEAF[k % 5], BLOOM[k % 3]]) for k in range(4)]
ROCKP = [proto('rock%d' % k, rock_b(800 + k), [ROCKM]) for k in range(4)]
CLOUDS = [proto('cloud%d' % k, cloud_b(900 + k), [CLOUDM]) for k in range(6)]


def sky_clouds(cx, cy, n, rmin, rmax, zmin, zmax, smin=2.0, smax=5.0, drift=6.0, seed=3):
    """big inked 3D cumulus clouds ringed around (cx, cy), drifting slowly."""
    rr = random.Random(seed); out = []
    for k in range(n):
        a = rr.uniform(0, 6.283); r = rr.uniform(rmin, rmax)
        o = put_inst(CLOUDS[k % 6], (cx + r * math.cos(a), cy + r * math.sin(a), rr.uniform(zmin, zmax)), rr.uniform(0, 6), rr.uniform(smin, smax))
        o.keyframe_insert('location', frame=1); o.location.x += drift; o.keyframe_insert('location', frame=NF); out.append(o)
    return out


def lamp_post(x, y, z, h=3.4, glow=None):
    cyl('street_lamp', 0.07, h, (x, y, z + h / 2), material=IRON, verts=8); cyl('street_lamp_base', 0.16, 0.5, (x, y, z + 0.25), material=IRON, verts=8)
    box('street_lamp_box', x - 0.18, x + 0.18, y - 0.18, y + 0.18, z + h, z + h + 0.5, glow or toon('glass_globe', (1.0, 0.97, 0.85)))
    cyl('street_lamp_cap', 0.26, 0.12, (x, y, z + h + 0.56), material=IRON, verts=4, r2=0.02)


def boxv(bm, x0, x1, y0, y1, z0, z1, mi):
    v = [bm.verts.new(q) for q in [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]]
    for f_ in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): bm.faces.new([v[i] for i in f_]).material_index = mi


def ellm(bm, c, r, rot=(0, 0, 0), mi=0):
    before = set(bm.faces); ellip(bm, c, r, rot)
    for f_ in set(bm.faces) - before: f_.material_index = mi
