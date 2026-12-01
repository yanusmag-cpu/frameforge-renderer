# Sets for 'Grandma Went Over Niagara Falls in a Barrel' (exec'd inside niagara_world.py; shares its globals).
DR = random.Random(1901)
import bmesh as _bm
from mathutils import Quaternion, Euler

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

# ================================================================ protos: autumn trees, barrels, crowd props
AUTT = [proto('autumn%d' % k, midtree_b(1200 + k, 7 + 1.4 * (k % 4)), [BARK if k % 2 else BARKD, AUT[k % 5], AUT[(k + 2) % 5]]) for k in range(8)]
EVER = [proto('pine%d' % k, (lambda s: (lambda bm: [trunk(bm, Vector((0, 0, 0)), Vector((0, 0, 9 + s)), 0.25, 0.1, 8, ring=2)] +
                                         [ellip(bm, Vector((0, 0, 3 + j * 1.8 + s * 0.3)), (2.6 - j * 0.45, 2.6 - j * 0.45, 1.3)) for j in range(5)]))(k), [BARKD, LEAF[3]]) for k in range(3)]
BUSHP = [proto('bush%d' % k, bush_b(500 + k), [AUT[(k + 3) % 5], BLOOM[k % 3]]) for k in range(4)]
ROCK = [proto('rock%d' % k, rock_b(800 + k), [ROCKM]) for k in range(4)]
CLOUDS = [proto('cloud%d' % k, cloud_b(900 + k), [CLOUDM]) for k in range(6)]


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


# ================================================================ 1. THE FALLS (x = 0)
LZ = LAND_Z
me = D.meshes.new('river_rapids'); bm = bmesh.new(); cols = []
NXS = 59
for i in range(NXS):
    x = -58 + 116 * i / (NXS - 1); y1 = brink_y(x); col = []
    for j in range(46):
        u = j / 45; y = -150 + (y1 + 150) * u ** 0.85; col.append(bm.verts.new((x, y, 0.0)))
    cols.append(col)
for i in range(NXS - 1):
    for j in range(45): bm.faces.new((cols[i][j], cols[i + 1][j], cols[i + 1][j + 1], cols[i][j + 1]))
bm.to_mesh(me); bm.free(); RAPIDS = link(D.objects.new('river_rapids', me)); me.materials.append(RAPIDM); nol(RAPIDS)
for k, (h, w, sp) in enumerate(((0.16, 2.2, 0.35), (0.09, 1.1, 0.5))):
    wv = RAPIDS.modifiers.new('wave%d' % k, 'WAVE'); wv.height = h; wv.width = w; wv.speed = sp; wv.narrowness = 1.4; wv.use_x = False; wv.start_position_y = -150
    wv.time_offset = -200 * k
# the curtain: horseshoe sheet bulging out as it drops 52 m
me = D.meshes.new('falls_curtain'); bm = bmesh.new(); grid = []
for i in range(NXS):
    x = -58 + 116 * i / (NXS - 1); y0 = brink_y(x); row = []
    for j in range(25):
        s_ = j / 24; row.append(bm.verts.new((x, y0 + 7.0 * s_ - 2.5 * s_ * s_, -H_DROP * s_ ** 1.15 + 0.02)))
    grid.append(row)
for i in range(NXS - 1):
    for j in range(24): bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
bm.to_mesh(me); bm.free()
for p_ in me.polygons: p_.use_smooth = True
CURTAIN = link(D.objects.new('falls_curtain', me)); me.materials.append(FALLSM); nol(CURTAIN)
lip = box('falls_lip_foam', -58, 58, -0.4, 0.4, -0.05, 0.08, FOAM); nol(lip); lip.hide_render = True
# white churn along the crest + the foot of the falls (inked cloud puffs, churning)
CHURN = []
for k in range(70):
    x = -56 + 112 * k / 69 + DR.uniform(-1, 1); yb = brink_y(x) + 4.5
    o = put_inst(CLOUDS[k % 6], (x, yb + DR.uniform(-1, 2), -H_DROP + DR.uniform(-1.0, 0.8)), DR.uniform(0, 6), DR.uniform(0.25, 0.42)); CHURN.append(o)
    o.keyframe_insert('scale', frame=1)
    for fc in fcurves(o):
        if fc.data_path == 'scale': m_ = fc.modifiers.new('NOISE'); m_.scale = 18; m_.strength = 0.25; m_.phase = k * 7.1
MIST = []
for k in range(22):                                               # mist clouds rising out of the gorge (kept off the barrel's line)
    x = DR.choice((-1, 1)) * DR.uniform(14, 55); y0 = brink_y(x) + DR.uniform(6, 30); o = put_inst(CLOUDS[k % 6], (x, y0, -40), DR.uniform(0, 6), DR.uniform(0.6, 1.1)); MIST.append(o)
    ph = DR.uniform(0, 1)
    for f in range(1, NF + 1, 30):
        u = ((f / FPS) * 0.04 + ph) % 1.0
        o.location = (x + 3 * math.sin(f * 0.01 + k), y0 + 8 * u, -H_DROP + 2 + 40 * u); o.keyframe_insert('location', frame=f)
        s_ = 0.7 + 0.6 * u; o.scale = (s_, s_, s_); o.keyframe_insert('scale', frame=f)
# rocks in the rapids with foam collars, + standing white water
for k in range(70):
    x = DR.uniform(-55, 55); y = DR.uniform(-140, brink_y(x) - 6)
    if abs(x) < 6 and y > -90: continue                           # keep Annie's line clear
    put_inst(ROCK[k % 4], (x, y, -0.3), DR.uniform(0, 6), DR.uniform(0.4, 1.3))
    f_ = put_inst(CLOUDS[k % 6], (x, y + 0.8, -0.05), DR.uniform(0, 6), DR.uniform(0.06, 0.12)); f_.scale.z *= 0.35
for k in range(340):                                              # white-water crests streaking the rapids
    x = DR.uniform(-56, 56); y = DR.uniform(-150, brink_y(x) - 2)
    if abs(x - 2.0 * math.sin(0)) < 3.5 and y > -70: continue
    o = nol(sphere('white_crest', 1.0, (x, y, 0.02), FOAM, 8, (DR.uniform(1.2, 3.5), DR.uniform(0.25, 0.6), 0.08)))
for k in range(16):                                               # spray rising just beyond the lip (sells the drop)
    x = DR.choice((-1, 1)) * DR.uniform(8, 50); put_inst(CLOUDS[k % 6], (x, brink_y(x) + 8, DR.uniform(-6, 2)), DR.uniform(0, 6), DR.uniform(0.35, 0.6))
SPLASH = []
for k in range(26):                                               # the splash when the barrel hits the bottom
    o = put_inst(CLOUDS[k % 6], (0, 0, -300), DR.uniform(0, 6), 0.01); SPLASH.append((o, Vector((DR.uniform(-1, 1), DR.uniform(-1, 1), DR.uniform(0.2, 1.6))).normalized()))
# the basin + gorge
box('basin_water', -130, 130, -30, 320, -H_DROP - 0.3, -H_DROP, BASINM).name = 'basin_water'
wb = SC.objects['basin_water']; nol(wb)


def cliff_h(x, y):
    return 0.0


for side in (-1, 1):                                              # gorge walls, layered limestone over shale
    me = D.meshes.new('gorge_wall'); bm = bmesh.new(); prev = None
    for j in range(0, 66):
        y = -20 + j * 5; xw = side * gorge_x(max(0.0, y))
        row = [bm.verts.new((xw + side * (1.5 * math.sin(z * 0.7 + y * 0.3)), y, z)) for z in [-H_DROP - 1 + (H_DROP + 1 + LZ) * i / 10 for i in range(11)]]
        if prev:
            for i in range(10): bm.faces.new((prev[i], row[i], row[i + 1], prev[i + 1]) if side < 0 else (prev[i], prev[i + 1], row[i + 1], row[i]))
        prev = row
    bm.to_mesh(me); bm.free(); o = link(D.objects.new('gorge_wall', me)); me.materials.append(CLIFF)
    for p_ in me.polygons: p_.use_smooth = True
    me = D.meshes.new('land_top'); bm = bmesh.new(); prev = None                # the top land on each side
    for j in range(0, 95):
        y = -180 + j * 5
        xw = side * gorge_x(y)
        row = [bm.verts.new((xw, y, LZ)), bm.verts.new((side * 260, y, LZ))]
        if prev: bm.faces.new((prev[0], row[0], row[1], prev[1]) if side < 0 else (prev[0], prev[1], row[1], row[0]))
        prev = row
    bm.to_mesh(me); bm.free(); o = link(D.objects.new('land_top', me)); me.materials.append(GRASS)
    box('river_bank', side * 58 - 0.6, side * 58 + 0.6 * 0 + (0.6 if side > 0 else 0.0), -180, 0, -0.6, LZ, LIMEST)
    for k in range(40):                                            # boulders along the foot of each gorge wall
        y = DR.uniform(-10, 300); xw = side * (gorge_x(y) - 3.0)
        put_inst(ROCK[k % 4], (xw, y, -H_DROP - 0.5), DR.uniform(0, 6), DR.uniform(1.5, 4.0))
# rock shelf at the foot (crowd + the cat's rocks)
for k in range(18): put_inst(ROCK[k % 4], (ROCKS[0] + DR.uniform(-4, 10), ROCKS[1] + DR.uniform(-3, 30), -H_DROP - 0.6), DR.uniform(0, 6), DR.uniform(1.2, 2.6))
FLATROCK = mk('flat_rock', lambda bm: ellip(bm, Vector((ROCKS[0], ROCKS[1] - 0.3, ROCKS[2] - 0.15)), (2.6, 2.0, 0.35)), [ROCKM])
SHELF = box('rock_shelf', 40, 58, 26, 70, -H_DROP - 0.6, -H_DROP + 0.4, ROCKM)
# Table Rock lookout: iron railing, lamp posts, flags + bunting, visitors' pavilion
PAVE_W = box('walk_pave', 0, 1, 0, 1, 0, 1, LIMEST); D.objects.remove(PAVE_W)
me = D.meshes.new('lookout_walk'); bm = bmesh.new(); prev = None
for k in range(41):                                               # paved promenade hugging the rim
    y = RAIL[1] - 40 + k * 2.0; xe = -gorge_x(y)
    row = [bm.verts.new((xe - 0.05, y, LZ + 0.06)), bm.verts.new((xe - 7.0, y, LZ + 0.06))]
    if prev: bm.faces.new((prev[0], prev[1], row[1], row[0]))
    prev = row
bm.to_mesh(me); bm.free(); link(D.objects.new('lookout_walk', me)).data.materials.append(surface('pave_walk', (0.7, 0.6, 0.48), (0.48, 0.4, 0.32), 1.2))
prevp = None
for k in range(61):
    y = RAIL[1] - 30 + k * 1.0; xr = -gorge_x(y) - 0.6; p_ = Vector((xr, y, LZ))
    if k % 2 == 0: cyl('rail_post', 0.04, 1.05, (xr, y, LZ + 0.58), material=RAILM, verts=6)
    if prevp is not None:
        for zz in (1.06, 0.6):
            a_, b_ = prevp + Vector((0, 0, zz)), p_ + Vector((0, 0, zz)); d_ = b_ - a_
            o = cyl('rail_bar', 0.03, d_.length + 0.02, tuple((a_ + b_) / 2), material=RAILM, verts=6); o.rotation_euler = d_.to_track_quat('Z', 'Y').to_euler()
    prevp = p_
for k in range(6):
    y = RAIL[1] - 25 + k * 10; xl = -gorge_x(y) - 7.6; cyl('lamp_post', 0.06, 3.2, (xl, y, LZ + 1.6), material=IRON, verts=8)
    sphere('lamp_globe', 0.2, (xl, y, LZ + 3.3), toon('glass_globe', (1.0, 0.97, 0.85)), 10)
    if k < 5:
        for j in range(9):                                          # bunting between the lamp posts
            u = (j + 0.5) / 9; yy = y + 10 * u; zz = LZ + 3.0 - 0.9 * math.sin(math.pi * u)
            fl = mk('bunting', lambda bm: [bm.faces.new([bm.verts.new(q) for q in [(0, -0.22, 0), (0, 0.22, 0), (0, 0, -0.45)]])], [FLAGS[2 + j % 3]])
            fl.location = (-gorge_x(yy) - 7.6, yy, zz)
PAV = box('pavilion_floor', RAIL[0] - 16, RAIL[0] - 6, RAIL[1] - 8, RAIL[1] + 8, LZ, LZ + 0.3, LIMEST)
for x in (RAIL[0] - 15.5, RAIL[0] - 6.5):
    for y in (RAIL[1] - 7.5, RAIL[1], RAIL[1] + 7.5): cyl('pavilion_col', 0.22, 4.2, (x, y, LZ + 2.4), material=WHITEC, verts=12)
box('pavilion_roof', RAIL[0] - 16.6, RAIL[0] - 5.4, RAIL[1] - 8.6, RAIL[1] + 8.6, LZ + 4.5, LZ + 5.0, CREAMW)
me = D.meshes.new('pav_top'); bm = bmesh.new()
v = [bm.verts.new(q) for q in [(RAIL[0] - 16.6, RAIL[1] - 8.6, LZ + 5.0), (RAIL[0] - 5.4, RAIL[1] - 8.6, LZ + 5.0), (RAIL[0] - 11.0, RAIL[1] - 8.6, LZ + 7.2),
                               (RAIL[0] - 16.6, RAIL[1] + 8.6, LZ + 5.0), (RAIL[0] - 5.4, RAIL[1] + 8.6, LZ + 5.0), (RAIL[0] - 11.0, RAIL[1] + 8.6, LZ + 7.2)]]
bm.faces.new((v[0], v[2], v[5], v[3])); bm.faces.new((v[2], v[1], v[4], v[5])); bm.to_mesh(me); bm.free()
link(D.objects.new('pav_top', me)).data.materials.append(toon('roof_green', (0.2, 0.5, 0.38)))
FLAGPOLES = []
for k, (x, y) in enumerate(((RAIL[0] - 11, RAIL[1]), (CATBANK[0] - 6, CATBANK[1] + 12), (66, -30), (-66, -10))):
    cyl('flagpole', 0.06, 9.0, (x, y, LZ + 4.5), material=WHITEC, verts=8)
    fl = box('flag_cloth', 0, 2.4, -0.02, 0.02, 0, 1.5, FLAGS[k % 2]); fl.location = (x, y, LZ + 7.3); FLAGPOLES.append(fl)
    fl.keyframe_insert('rotation_euler', index=2, frame=1)
    for fc in fcurves(fl):
        m_ = fc.modifiers.new('NOISE'); m_.scale = 8; m_.strength = 0.5
# 1901 buildings behind the Canadian bank + Goat Island forest on the right
for k in range(10):
    x = DR.uniform(-150, -85); y = DR.uniform(-160, 160); w_ = DR.uniform(8, 14); d_ = DR.uniform(8, 12); h_ = DR.uniform(7, 14)
    bm_ = BRICK if k % 2 else LIMEST
    box('town_bldg', x - w_ / 2, x + w_ / 2, y - d_ / 2, y + d_ / 2, LZ, LZ + h_, bm_)
    box('town_roof', x - w_ / 2 - 0.3, x + w_ / 2 + 0.3, y - d_ / 2 - 0.3, y + d_ / 2 + 0.3, LZ + h_, LZ + h_ + 0.6, IRON)
    for j in range(int(h_ / 3)):
        for i in range(3): box('town_win', x + w_ / 2 + 0.01, x + w_ / 2 + 0.06, y - d_ / 3 + i * d_ / 3 - 0.5, y - d_ / 3 + i * d_ / 3 + 0.5, LZ + 2 + j * 3, LZ + 3.4 + j * 3, GLASSD)
for k in range(900):
    side = -1 if k % 3 == 0 else 1
    x = side * DR.uniform(61, 160); y = DR.uniform(-175, 300)
    if side > 0 and y > 0: x = side * (DR.uniform(68, 160) + 0.05 * y)
    if side < 0 and (abs(x - RAIL[0]) < 22 and abs(y - RAIL[1]) < 40): continue
    if side < 0 and abs(x - CATBANK[0]) < 12 and abs(y - CATBANK[1]) < 16: continue
    if side < 0 and x > -84 and y > -150 and y < 150 and DR.random() < 0.6: continue
    put_inst(DR.choice(AUTT + EVER), (x, y, LZ), DR.uniform(0, 6), DR.uniform(0.8, 1.3))
for k in range(220):
    side = DR.choice((-1, 1)); x = side * DR.uniform(60.5, 90); y = DR.uniform(-170, 120)
    if side < 0 and ((abs(x - RAIL[0]) < 14 and abs(y - RAIL[1]) < 36) or (abs(x - CATBANK[0]) < 8 and abs(y - CATBANK[1]) < 12)): continue
    put_inst(DR.choice(BUSHP), (x, y, LZ), DR.uniform(0, 6), DR.uniform(0.6, 1.2))
# the Steel Arch Bridge across the gorge downstream (opened 1898)
BRG = 210.0
for k in range(41):
    u = k / 40; x = -64 + 128 * u; z = -H_DROP + 6 + (H_DROP - 6 + 6) * math.sin(math.pi * u) * 0.92
    sphere('bridge_arch', 0.7, (x, BRG, z), IRON, 6)
    if 0 < k < 40 and k % 2 == 0: cyl('bridge_hanger', 0.12, max(0.2, LZ + 6 - z), (x, BRG, (z + LZ + 6) / 2), material=IRON, verts=6)
box('bridge_deck', -66, 66, BRG - 3, BRG + 3, LZ + 5.6, LZ + 6.2, IRON)
# Maid of the Mist steamboat in the basin
MOM = D.objects.new('maid_of_mist', None); link(MOM)
hull = mk('mom_hull', lambda bm: [ellip(bm, Vector((0, 0, 0.6)), (3.2, 11.0, 1.2))], [WHITEC]); hull.parent = MOM
box('mom_deck', -2.6, 2.6, -8, 8, 1.4, 1.6, PLANK).parent = MOM
box('mom_cabin', -1.8, 1.8, -5, 4, 1.6, 3.6, WHITEC).parent = MOM
box('mom_roof', -2.2, 2.2, -5.4, 4.4, 3.6, 3.85, toon('roof_red', (0.8, 0.15, 0.12))).parent = MOM
cyl('mom_stack', 0.45, 3.2, (0, 1.5, 5.2), material=IRON, verts=12).parent = MOM
MOM.location = (-24, 95, -H_DROP - 0.4); MOM.rotation_euler = (0, 0, 0.25)
SMOKE_MOM = []
for k in range(8):
    s_ = sphere('smoke_puff', 0.5, (0, 0, -300), flat('smokepuff', (0.5, 0.5, 0.55), 0.9), 8); SMOKE_MOM.append(s_)
    for f in range(1, NF + 1, 8):
        u = ((f / FPS) * 0.25 + k / 8) % 1.0
        s_.location = (-24 + 0.4 + 3 * u, 95 + 1.5 + 2 * u, -H_DROP - 0.4 + 7.0 + 9 * u); s_.keyframe_insert('location', frame=f)
        s_.scale = (0.6 + 2.6 * u,) * 3; s_.keyframe_insert('scale', frame=f)
# rainbow in the mist (seen from the lookout)
me = D.meshes.new('rainbow'); bm = bmesh.new(); rings = []
for i in range(7):
    r = 34 - i * 0.9
    rings.append([bm.verts.new((r * math.cos(math.pi * j / 40) * 1.0, 0, r * math.sin(math.pi * j / 40))) for j in range(41)])
for i in range(6):
    for j in range(40): bm.faces.new((rings[i][j], rings[i][j + 1], rings[i + 1][j + 1], rings[i + 1][j])).material_index = i
bm.to_mesh(me); bm.free(); RB = link(D.objects.new('rainbow', me)); nol(RB)
for i, col in enumerate([(1, 0.15, 0.1), (1, 0.55, 0.05), (1, 0.95, 0.15), (0.2, 0.85, 0.25), (0.15, 0.45, 1.0), (0.55, 0.2, 0.9)]):
    me.materials.append(flat('rainbow_glow%d' % i, col, 0.5, 2.0, alpha=0.45))
RB.location = (-8, 46, -H_DROP); RB.rotation_euler = (0, 0, 0.55)
# gulls over the basin
GULLW = toon('cloth_gull', (0.98, 0.98, 0.98))
flyer('gull', GULLW, GULLW, 0.9, 14, [(0, 40), (20, 70), (-15, 25)], (8, 25), (-45, -20), 0.35, 0.5)
# the rowboat (rivermen)
def _hull(bm):
    rings = []
    for j in range(15):
        u = j / 14; y = (u - 0.5) * 4.6; tp = math.sin(math.pi * u) ** 0.5
        rings.append([bm.verts.new((0.78 * tp * math.cos(a), y, 0.62 + 0.15 * abs(2 * u - 1) ** 3 - 0.45 * tp * math.sin(a))) for a in [math.pi * i / 8 for i in range(9)]])
    for a_, b_ in zip(rings, rings[1:]):
        for i in range(8): bm.faces.new((a_[i], a_[i + 1], b_[i + 1], b_[i]))


ROW = mk('rowboat', _hull, [toon('wood_boat', (0.55, 0.3, 0.14))]); ROW.modifiers.new('t', 'SOLIDIFY').thickness = 0.04
for y in (-0.8, 0.8): box('rowboat_seat', -0.7, 0.7, y - 0.12, y + 0.12, 0.35, 0.4, PLANK).parent = ROW
OARS = [mk('oar', lambda bm: (trunk(bm, Vector((0, 0, 0)), Vector((0, 0, 2.4)), 0.03, 0.03, 6, ring=1), ellip(bm, Vector((0, 0, -0.1)), (0.13, 0.025, 0.4))), [PLANK]) for k in range(2)]
CROWBAR = mk('crowbar', lambda bm: trunk(bm, Vector((0, 0, 0)), Vector((0, 0, 1.0)), 0.025, 0.02, 6, ring=1), [IRON])

# ---- the barrels
ABARREL, ALID = make_barrel('annie_barrel', 1.0)
CBARREL, CLID = make_barrel('cat_barrel', 0.62, label=False)

# ================================================================ 2. ROOM: her lodging, 1901 (x = ROOM)
RX0 = ROOM
box('room_floor', RX0 - 3, RX0 + 3, -2.5, 3, -0.05, 0.0, PLANK)
for k in range(12): box('room_board', RX0 - 3, RX0 + 3, -2.5 + k * 0.46, -2.5 + k * 0.46 + 0.012, 0.0, 0.004, PLANKD)
box('room_wall', RX0 - 3, RX0 + 3, 3.0, 3.1, 0, 3.0, WALLP); box('room_wall', RX0 - 3.1, RX0 - 3, -2.5, 3.1, 0, 3.0, WALLP)
box('room_wall', RX0 + 3, RX0 + 3.1, -2.5, 3.1, 0, 3.0, WALLP)
box('room_ceiling', RX0 - 3.1, RX0 + 3.1, -2.5, 3.1, 3.0, 3.1, CREAMW)
box('room_skirting', RX0 - 3, RX0 + 3, 2.95, 3.0, 0, 0.2, PLANKD)
box('room_window', RX0 + 0.6, RX0 + 1.8, 2.98, 3.02, 1.1, 2.3, emission_mat('glow_dusk', (1.0, 0.62, 0.4), 2.5)); nol(SC.objects['room_window'])
box('room_winframe', RX0 + 0.55, RX0 + 1.85, 2.94, 2.98, 1.05, 1.12, PLANK); box('room_winframe', RX0 + 0.55, RX0 + 1.85, 2.94, 2.98, 2.28, 2.35, PLANK)
box('room_winframe', RX0 + 1.17, RX0 + 1.23, 2.94, 2.98, 1.1, 2.3, PLANK)
box('room_curtain', RX0 + 0.35, RX0 + 0.65, 2.85, 2.92, 0.9, 2.5, toon('cloth_lace', (0.98, 0.96, 0.92))); box('room_curtain', RX0 + 1.75, RX0 + 2.05, 2.85, 2.92, 0.9, 2.5, toon('cloth_lace', (0.98, 0.96, 0.92)))
box('room_table', RX0 - 1.0, RX0 + 1.0, 0.4, 1.3, 0.85, 0.92, PLANK)
for x in (RX0 - 0.9, RX0 + 0.9):
    for y in (0.5, 1.2): box('room_tableleg', x - 0.04, x + 0.04, y - 0.04, y + 0.04, 0, 0.85, PLANKD)
for k in range(3): cyl('room_coin', 0.04, 0.012, (RX0 - 0.3 + k * 0.12, 0.8, 0.93), material=toon('metal_copper', (0.8, 0.45, 0.2)), verts=12)
box('room_newspaper', RX0 + 0.2, RX0 + 0.75, 0.6, 1.0, 0.92, 0.93, toon('paper_news', (0.95, 0.93, 0.85)))
try:
    tc_ = D.curves.new('news_txt', 'FONT'); tc_.body = 'NIAGARA!'; tc_.size = 0.09; tc_.align_x = 'CENTER'
    nt_o = link(D.objects.new('news_txt', tc_)); tc_.materials.append(M['dark']); nt_o.location = (RX0 + 0.47, 0.9, 0.935); nol(nt_o)
except Exception: pass
lathe('room_lamp', [(0.001, 0.0), (0.12, 0.0), (0.14, 0.08), (0.06, 0.16), (0.05, 0.3), (0.1, 0.38), (0.11, 0.5), (0.06, 0.58), (0.001, 0.6)], toon('glass_lamp', (1.0, 0.85, 0.5)), 20, (RX0 - 0.65, 1.0, 0.92))
sphere('lamp_flame_glow', 0.06, (RX0 - 0.65, 1.0, 1.3), GASLAMP, 8)
box('room_bed', RX0 - 2.9, RX0 - 1.5, 0.8, 2.95, 0, 0.55, QUILT); box('room_bedhead', RX0 - 2.9, RX0 - 1.5, 2.85, 2.98, 0, 1.3, IRON)
box('room_pillow', RX0 - 2.8, RX0 - 1.6, 2.3, 2.85, 0.55, 0.72, WHITEC)
box('room_dresser', RX0 + 2.1, RX0 + 2.95, 1.5, 2.9, 0, 1.1, PLANKD)
lathe('room_jug', [(0.001, 0), (0.1, 0), (0.13, 0.12), (0.08, 0.26), (0.1, 0.32), (0.001, 0.32)], WHITEC, 16, (RX0 + 2.5, 2.2, 1.1))
for k in range(3):
    fr = box('room_frame', RX0 - 2.3 + k * 1.0, RX0 - 1.7 + k * 1.0, 2.96, 2.99, 1.8, 2.4, PLANKD)
    box('room_picture', RX0 - 2.25 + k * 1.0, RX0 - 1.75 + k * 1.0, 2.94, 2.96, 1.85, 2.35, [AUT[1], LEAF[2], toon('paint_sky', (0.4, 0.65, 0.95))][k])
box('room_trunk', RX0 + 1.4, RX0 + 2.6, -0.6, 0.2, 0, 0.6, toon('wood_trunk', (0.45, 0.25, 0.12)))
box('room_rug', RX0 - 1.6, RX0 + 1.6, -1.2, 0.3, 0.0, 0.01, stripes('rug_room', (0.6, 0.15, 0.18), (0.9, 0.75, 0.4), 0.2))
ROOMLAMP = point_light('room_lampl', (RX0 - 0.65, 1.0, 1.35), 90, (1.0, 0.75, 0.45), 0.2)
point_light('room_fill', (RX0 + 1.0, -1.5, 2.6), 60, (1.0, 0.85, 0.7), 0.5)

# ================================================================ 3. TOWN at night: the manager steals the barrel (x = TOWN)
TX = TOWN
box('street', TX - 30, TX + 30, -8, 8, -0.05, 0.0, COBBLE)
box('sidewalk', TX - 30, TX + 30, 0.8, 8, 0.0, 0.18, LIMEST)
for k in range(7):
    x0 = TX - 24 + k * 7.0; h_ = DR.uniform(6, 10)
    box('shop_bldg', x0, x0 + 6.8, 3.0, 9.0, 0.18, h_, BRICK if k % 2 else LIMEST)
    box('shop_cornice', x0 - 0.1, x0 + 6.9, 2.8, 3.1, h_ - 0.5, h_, WHITEC)
    nol(box('shop_window', x0 + 0.6, x0 + 3.0, 2.96, 3.0, 0.8, 2.6, WINWARM if k % 3 != 1 else GLASSD))
    box('shop_door', x0 + 3.8, x0 + 5.0, 2.96, 3.0, 0.18, 2.5, PLANKD)
    box('shop_awning', x0 + 0.3, x0 + 6.5, 1.8, 3.0, 2.9, 3.0, AWN[k % 3]).rotation_euler = (0.25, 0, 0)
    for j in range(2):
        for i in range(3): box('upper_win', x0 + 0.8 + i * 2.0, x0 + 1.8 + i * 2.0, 2.96, 3.0, 3.8 + j * 2.4, 5.2 + j * 2.4, WINWARM if (i + j + k) % 3 == 0 else GLASSD)
for k in range(3):                                                # steps where she sits
    box('steps', TX + 1.2, TX + 2.8, 1.6 + k * 0.35, 3.0, 0.18, 0.18 + 0.2 * (3 - k), LIMEST)
GLAMPS = []
for k in range(5):
    x = TX - 20 + k * 10; cyl('gaslamp_post', 0.07, 3.4, (x, 1.1, 1.85), material=IRON, verts=8)
    box('gaslamp_head', x - 0.2, x + 0.2, 0.9, 1.3, 3.5, 3.95, IRON); g_ = box('gaslamp_glass', x - 0.15, x + 0.15, 0.95, 1.25, 3.55, 3.9, GASLAMP); nol(g_)
    GLAMPS.append(point_light('gaslamp_l', (x, 1.1, 3.6), 140, (1.0, 0.72, 0.38), 0.15))
for k in range(8): box('town_crate', TX - 26 + k * 6.5, TX - 25.4 + k * 6.5, 1.0, 1.6, 0.18, 0.8, PLANK)
MOON = sphere('moon', 6.0, (TX + 40, 160, 70), MOONM, 24); nol(MOON)
CART = D.objects.new('handcart', None); link(CART)
box('cart_bed', -0.5, 0.75, -0.5, 0.5, 0.45, 0.55, PLANK).parent = CART
for s in (-1, 1): box('cart_rail', -0.5, 0.75, s * 0.5 - 0.03, s * 0.5 + 0.03, 0.55, 0.75, PLANK).parent = CART
for s in (-1, 1):
    w_ = cyl('cart_wheel', 0.42, 0.06, (0, s * 0.55, 0.42), (math.pi / 2, 0, 0), PLANKD, 14); w_.parent = CART
    h_ = box('cart_handle', -0.95, -0.4, s * 0.32 - 0.03, s * 0.32 + 0.03, -0.03, 0.03, PLANK); h_.parent = CART; h_.location = (0, 0, 0.82)
    h_.rotation_euler = (0, -0.12, 0)
SBARREL, _ = make_barrel('stolen_barrel', 0.85)
SBARREL.parent = CART; SBARREL.location = (0.15, 0, 0.55 + 0.68); SBARREL.rotation_euler = (0, 0, 0.4)

# ================================================================ 4. INSIDE the barrel (x = INT)
IR = 1.45
def ibarrel(bm):
    prof = [(IR * (0.9 + 0.1 * math.sin(math.pi * j / 10)), 2.7 * j / 10) for j in range(11)]
    lathe_bm(bm, prof, 36)
IB = mk('barrel_inside', ibarrel, [OAK]); IB.location = (INT, 0, 0)
for k in range(12):                                               # stave seams
    a = 2 * math.pi * k / 12
    box('stave_seam', -0.012, 0.012, -0.012, 0.012, 0.0, 2.7, PLANKD).location = (INT + IR * 0.98 * math.cos(a), IR * 0.98 * math.sin(a), 0)
MATT = mk('mattress_pad', lambda bm: lathe_bm(bm, [(IR * 0.88, 0.05), (IR * 0.86, 1.8)], 36), [stripes('cloth_ticking', (0.96, 0.93, 0.85), (0.4, 0.5, 0.75), 0.07)])
MATT.location = (INT, 0.12, 0)
for z in (0.5, 1.0, 1.5):
    for k in range(10):
        a = 2 * math.pi * k / 10; sphere('mattress_tuft', 0.035, (INT + IR * 0.86 * math.cos(a), 0.12 + IR * 0.86 * math.sin(a), z), M['dark'], 6)
box('barrel_floor_cushion', INT - 1.2, INT + 1.2, -1.2, 1.2, 0.0, 0.25, stripes('cloth_ticking2', (0.96, 0.93, 0.85), (0.4, 0.5, 0.75), 0.07))
for s in (-1, 1): box('harness_anchor', INT + s * 0.55 - 0.05, INT + s * 0.55 + 0.05, 1.1, 1.2, 1.2, 1.35, IRON)
ILID = mk('inside_lid', lambda bm: lathe_bm(bm, [(0.001, 0.0), (IR * 1.0, 0.0), (IR * 1.0, 0.08), (0.001, 0.08)], 36), [OAK])
AIRHOLE = sphere('airhole_glow', 0.05, (INT + 0.5, 1.28, 2.0), emission_mat('glow_airhole', (1.0, 0.95, 0.8), 30), 8); nol(AIRHOLE)
INTL = point_light('barrel_light', (INT, -0.4, 2.6), 120, (1.0, 0.88, 0.7), 0.6)


# ================================================================ detail pass: inked 3D clouds in a blue sky + set dressing everywhere
for k in range(90):                                               # big fluffy inked clouds all round the falls
    a = DR.uniform(0, 6.283); r = DR.uniform(140, 520)
    put_inst(CLOUDS[k % 6], (r * math.cos(a), 40 + r * math.sin(a), DR.uniform(45, 130)), DR.uniform(0, 6), DR.uniform(2.0, 5.0))
for k in range(14):
    put_inst(CLOUDS[k % 6], (TOWN + DR.uniform(-120, 120), DR.uniform(90, 260), DR.uniform(40, 90)), DR.uniform(0, 6), DR.uniform(2.0, 4.0))
SKYCL = [o for o in SC.objects if o.name.startswith('cloud') and o.location.z > 30]
for o in SKYCL:                                                   # slow drift
    o.keyframe_insert('location', frame=1); o.location.x += 6.0; o.keyframe_insert('location', frame=NF)


def bench(x, y, rz):
    root = D.objects.new('bench', None); link(root)
    for k in range(3): box('bench_slat', -0.9, 0.9, -0.25 + k * 0.17, -0.12 + k * 0.17, 0.45, 0.5, PLANK).parent = root
    for k in range(2): box('bench_back', -0.9, 0.9, 0.24, 0.28, 0.62 + k * 0.2, 0.74 + k * 0.2, PLANK).parent = root
    for sx in (-0.8, 0.8): box('bench_leg', sx - 0.04, sx + 0.04, -0.25, 0.28, 0.0, 0.9, IRON).parent = root
    root.location = (x, y, LZ); root.rotation_euler = (0, 0, rz)


for k in range(6):
    y = RAIL[1] - 26 + k * 10 + 5; bench(-gorge_x(y) - 6.2, y, math.pi / 2)
# photographer's tripod box camera at the lookout + souvenir stand
TRI = D.objects.new('tripod_cam', None); link(TRI)
for a in (0, 2.1, 4.2):
    o = cyl('tripod_leg', 0.02, 1.5, (0.25 * math.cos(a), 0.25 * math.sin(a), 0.7), (0.18 * math.sin(a), -0.18 * math.cos(a), 0), PLANKD, 6); o.parent = TRI
box('camera_box', -0.22, 0.22, -0.2, 0.25, 1.4, 1.75, toon('wood_camera', (0.35, 0.2, 0.1))).parent = TRI
cyl('camera_lens', 0.08, 0.15, (0.0, -0.27, 1.57), (math.pi / 2, 0, 0), IRON, 12).parent = TRI
box('camera_cloth', -0.2, 0.2, 0.25, 0.5, 1.35, 1.75, M['dark']).parent = TRI
TRI.location = (-gorge_x(52) - 2.6, 52, LZ); TRI.rotation_euler = (0, 0, -0.9)
SST = (RAIL[0] - 5.0, RAIL[1] + 16.0)
box('stand_counter', SST[0] - 1.2, SST[0] + 1.2, SST[1] - 0.6, SST[1] + 0.6, LZ, LZ + 1.0, PLANK)
for x in (SST[0] - 1.15, SST[0] + 1.15): cyl('stand_pole', 0.04, 2.4, (x, SST[1] - 0.55, LZ + 1.2), material=PLANKD, verts=6)
box('stand_awning', SST[0] - 1.4, SST[0] + 1.4, SST[1] - 1.0, SST[1] + 0.7, LZ + 2.4, LZ + 2.5, AWN[0]).rotation_euler = (0.2, 0, 0)
for k in range(6): put_inst(ROCK[k % 4], (SST[0] - 1.0 + k * 0.4, SST[1] - 0.1, LZ + 1.08), k, 0.08)
for k in range(5): box('stand_postcard', SST[0] - 1.0 + k * 0.42, SST[0] - 0.7 + k * 0.42, SST[1] - 0.62, SST[1] - 0.6, LZ + 1.2, LZ + 1.6, [AUT[0], LEAF[2], FLAGS[1], AUT[2], BLOOM[0]][k])
for k in range(14):                                               # flower beds along the promenade
    y = RAIL[1] - 30 + k * 4.5; put_inst(BUSHP[k % 4], (-gorge_x(y) - 8.6, y, LZ), DR.uniform(0, 6), 0.55)


def buggy(x, y, rz):
    root = D.objects.new('buggy', None); link(root)
    box('buggy_body', -0.7, 0.7, -1.0, 0.8, 0.7, 1.3, toon('paint_buggy', (0.12, 0.12, 0.14)), 0.05).parent = root
    box('buggy_seat', -0.7, 0.7, 0.2, 0.8, 1.3, 1.9, toon('cloth_seat', (0.6, 0.12, 0.12))).parent = root
    for sx in (-0.8, 0.8):
        for sy in (-0.7, 0.6): cyl('buggy_wheel', 0.5 if sy > 0 else 0.42, 0.06, (sx, sy, 0.5 if sy > 0 else 0.42), (0, math.pi / 2, 0), PLANKD, 16).parent = root
    for sx in (-0.4, 0.4): box('buggy_shaft', sx - 0.03, sx + 0.03, -3.4, -1.0, 0.9, 0.96, PLANKD).parent = root
    hb = toon('cloth_horse', (0.55, 0.32, 0.16))                    # the horse
    sphere('horse_body', 0.55, (0, -2.4, 1.35), hb, 14, (0.75, 1.5, 0.75)).parent = root
    sphere('horse_neck', 0.25, (0, -3.15, 1.9), hb, 10, (0.8, 0.9, 1.6)).parent = root
    sphere('horse_head', 0.22, (0, -3.45, 2.3), hb, 10, (0.8, 1.6, 0.8)).parent = root
    for sx in (-0.25, 0.25):
        for sy in (-2.9, -1.9): cyl('horse_leg', 0.07, 1.1, (sx, sy, 0.55), material=hb, verts=8).parent = root
    sphere('horse_mane', 0.12, (0, -3.0, 2.2), M['dark'], 8, (0.6, 2.2, 1.0)).parent = root
    root.location = (x, y, LZ); root.rotation_euler = (0, 0, rz)


buggy(CATBANK[0] - 9.0, CATBANK[1] + 4.0, 0.3); buggy(RAIL[0] - 12.0, RAIL[1] - 22.0, 1.4); buggy(-70, -20, -0.4)
for k in range(5): bench(CATBANK[0] - 4.5 - (k % 2) * 6, CATBANK[1] - 12 + k * 6, math.pi / 2)
PIC = box('picnic_blanket', CATBANK[0] - 7.0, CATBANK[0] - 5.4, CATBANK[1] - 4.0, CATBANK[1] - 2.6, LZ, LZ + 0.02, stripes('cloth_picnic', (0.9, 0.15, 0.15), (0.98, 0.96, 0.9), 0.15))
box('picnic_basket', CATBANK[0] - 6.4, CATBANK[0] - 6.0, CATBANK[1] - 3.5, CATBANK[1] - 3.2, LZ, LZ + 0.25, toon('wood_basket', (0.8, 0.6, 0.3)))
for k in range(3): sphere('picnic_apple', 0.06, (CATBANK[0] - 5.8 + k * 0.12, CATBANK[1] - 3.1, LZ + 0.06), RED, 8)
DOCK = box('dock', CATBANK[0] + 2.6, CATBANK[0] + 6.0, CATBANK[1] + 6.0, CATBANK[1] + 7.4, LZ - 0.25, LZ - 0.1, PLANK)
for x in (CATBANK[0] + 3.0, CATBANK[0] + 5.8):
    for y in (CATBANK[1] + 6.1, CATBANK[1] + 7.3): cyl('dock_post', 0.07, 1.6, (x, y, LZ - 0.6), material=PLANKD, verts=8)
TIED = ROW.copy(); TIED.data = ROW.data; link(TIED); TIED.animation_data_clear(); TIED.location = (CATBANK[0] + 4.4, CATBANK[1] + 9.0, -0.35); TIED.rotation_euler = (0, 0, 1.45)
for k in range(10):                                               # ducks paddling near the bank
    d_ = sphere('duck', 0.12, (CATBANK[0] + 3.5 + DR.uniform(0, 6), CATBANK[1] + DR.uniform(-8, 14), 0.06), toon('cloth_duck', (0.98, 0.98, 0.95)), 8, (0.8, 1.3, 0.7))
    sphere('duck_head', 0.07, (0, -0.12, 0.12), toon('cloth_duckh', (0.15, 0.45, 0.2)), 8).parent = d_
    d_.keyframe_insert('location', frame=1); d_.location.y += DR.uniform(-3, 3); d_.location.x += DR.uniform(-1, 1); d_.keyframe_insert('location', frame=NF)
for k in range(30):                                               # fence along the upstream bank
    y = CATBANK[1] - 40 + k * 2.5
    if abs(y - CATBANK[1]) < 4: continue
    cyl('fence_post', 0.04, 0.9, (-58.6, y, LZ + 0.45), material=PLANKD, verts=6)
    box('fence_rail', -58.63, -58.57, y, y + 2.5, LZ + 0.6, LZ + 0.66, PLANK)
for k in range(8):                                               # sightseeing rowboats + buoys in the basin
    b_ = ROW.copy(); b_.data = ROW.data; link(b_); b_.animation_data_clear()
    b_.location = (DR.uniform(-40, 30), DR.uniform(70, 180), -H_DROP - 0.35); b_.rotation_euler = (0, 0, DR.uniform(0, 6))
    b_.keyframe_insert('location', frame=1); b_.location.y += DR.uniform(2, 6); b_.keyframe_insert('location', frame=NF)
for k in range(12):
    o = sphere('buoy', 0.3, (DR.uniform(-40, 40), DR.uniform(50, 160), -H_DROP - 0.05), [RED, WHITEC][k % 2], 10)
for side in (-1, 1):                                              # shrubs clinging to the gorge ledges
    for k in range(70):
        y = DR.uniform(0, 300); z = DR.uniform(-H_DROP + 5, -2)
        put_inst(BUSHP[k % 4], (side * (gorge_x(y) + 0.5), y, z), DR.uniform(0, 6), DR.uniform(0.4, 0.8))
# night street dressing: posters, hanging signs, telegraph poles + wires, puddles, barrels
POSTER = stripes('paper_poster', (0.96, 0.9, 0.7), (0.92, 0.82, 0.6), 0.3)
for k in range(6):
    x = TX - 22 + k * 7.5
    box('street_poster', x, x + 0.9, 2.97, 2.99, 1.2, 2.4, POSTER)
    try:
        tc_ = D.curves.new('poster_txt', 'FONT'); tc_.body = 'QUEEN OF\nTHE MIST' if k % 2 == 0 else 'SEE THE\nBARREL!'; tc_.size = 0.13; tc_.align_x = 'CENTER'
        po = link(D.objects.new('poster_txt', tc_)); tc_.materials.append(toon('paint_red', (0.8, 0.1, 0.1))); po.location = (x + 0.45, 2.96, 2.05); po.rotation_euler = (math.pi / 2, 0, 0); nol(po)
    except Exception: pass
for k, word in enumerate(('HOTEL', 'SALOON', 'GENERAL STORE', 'BARBER', 'POST OFFICE', 'BAKERY', 'TAILOR')):
    x0 = TX - 24 + k * 7.0 + 3.4
    box('sign_board', x0 - 1.4, x0 + 1.4, 2.92, 2.96, 3.1, 3.6, toon('paint_sign', (0.15, 0.25, 0.2) if k % 2 else (0.35, 0.12, 0.1)))
    try:
        tc_ = D.curves.new('sign_txt', 'FONT'); tc_.body = word; tc_.size = 0.26 if len(word) < 9 else 0.18; tc_.align_x = 'CENTER'
        so_ = link(D.objects.new('sign_txt', tc_)); tc_.materials.append(RIBBON); so_.location = (x0, 2.91, 3.25); so_.rotation_euler = (math.pi / 2, 0, 0); nol(so_)
    except Exception: pass
for k in range(4):
    x = TX - 25 + k * 16; cyl('telegraph_pole', 0.1, 7.5, (x, -7.5, 3.75), material=PLANKD, verts=8); box('telegraph_bar', x - 0.8, x + 0.8, -7.55, -7.45, 6.9, 7.0, PLANKD)
    if k < 3:
        for dx in (-0.6, 0.6):
            cu = D.curves.new('wire', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.012; sp_ = cu.splines.new('BEZIER'); sp_.bezier_points.add(1)
            for i, p in enumerate(sp_.bezier_points): p.co = (x + dx + 16 * i, -7.5, 7.0); p.handle_left_type = p.handle_right_type = 'FREE'
            sp_.bezier_points[0].handle_right = (x + dx + 5, -7.5, 6.3); sp_.bezier_points[1].handle_left = (x + dx + 11, -7.5, 6.3)
            sp_.bezier_points[0].handle_left = (x + dx - 1, -7.5, 7.0); sp_.bezier_points[1].handle_right = (x + dx + 17, -7.5, 7.0)
            link(D.objects.new('wire', cu)).data.materials.append(M['dark'])
for k in range(7): nol(cyl('street_puddle', DR.uniform(0.4, 0.9), 0.005, (TX + DR.uniform(-20, 20), DR.uniform(-6, 0), 0.006), material=flat('puddle', (0.12, 0.16, 0.3), 0.05), verts=18))
for k in range(5):
    b_, _ = make_barrel('street_barrel', 0.55, label=False); b_.location = (TX - 18 + k * 9.3, 1.6, 0.18 + 0.45)
