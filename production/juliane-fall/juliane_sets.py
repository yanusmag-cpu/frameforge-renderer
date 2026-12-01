# Sets for 'She Fell 2 Miles and Lived' (exec'd inside juliane_world.py; shares its globals).
DR = random.Random(1971)
import bmesh as _bm
from mathutils import Quaternion, Euler

# ================================================================ materials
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


RIVERM = watermat('water_river', (0.05, 0.36, 0.34), (0.2, 0.66, 0.55), 0.9)
STREAMM = watermat('water_stream', (0.2, 0.42, 0.38), (0.45, 0.7, 0.6), 1.4)
FLBM = watermat('water_flb', (0.16, 0.38, 0.32), (0.4, 0.68, 0.5), 0.6)

# ================================================================ storm control on the world sky
wnt = wd.node_tree
STORMV = node(wnt, 'ShaderNodeValue'); STORMV.outputs[0].default_value = 0.0
_tc = node(wnt, 'ShaderNodeTexCoord'); _sp = node(wnt, 'ShaderNodeSeparateXYZ'); wnt.links.new(_tc.outputs['Generated'], _sp.inputs[0])
_sr = node(wnt, 'ShaderNodeValToRGB'); wnt.links.new(_sp.outputs[2], _sr.inputs[0])
_sr.color_ramp.elements[0].position = 0.0; _sr.color_ramp.elements[0].color = (0.32, 0.34, 0.42, 1)
_sr.color_ramp.elements[1].position = 0.5; _sr.color_ramp.elements[1].color = (0.12, 0.14, 0.24, 1)
_sn = node(wnt, 'ShaderNodeTexNoise'); _sn.inputs['Scale'].default_value = 3.0; _sn.inputs['Detail'].default_value = 6.0
wnt.links.new(_tc.outputs['Generated'], _sn.inputs['Vector'])
_sm = node(wnt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); _sm.inputs['Factor'].default_value = 0.45
wnt.links.new(_sr.outputs[0], _sm.inputs['A']); wnt.links.new(_sn.outputs['Color'], _sm.inputs['B'])
FLASHV = node(wnt, 'ShaderNodeValue'); FLASHV.outputs[0].default_value = 0.0
_fl = node(wnt, 'ShaderNodeMix', data_type='RGBA', blend_type='ADD'); wnt.links.new(FLASHV.outputs[0], _fl.inputs['Factor'])
wnt.links.new(_sm.outputs['Result'], _fl.inputs['A']); _fl.inputs['B'].default_value = (0.7, 0.8, 1.0, 1)
_fin2 = node(wnt, 'ShaderNodeMix', data_type='RGBA'); wnt.links.new(STORMV.outputs[0], _fin2.inputs['Factor'])
wnt.links.new(fin.outputs['Result'], _fin2.inputs['A']); wnt.links.new(_fl.outputs['Result'], _fin2.inputs['B'])
wnt.links.new(_fin2.outputs['Result'], bg.inputs[0])


# ================================================================ vegetation prototypes (linked duplicates)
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


def kapok_b(seed, h):
    def b(bm):
        rr = random.Random(seed)
        trunk(bm, Vector((0, 0, -0.3)), Vector((0, 0, h)), 0.95, 0.45, 12)
        for k in range(5):                                         # buttress roots
            a = k * 1.2566 + rr.uniform(-0.2, 0.2); dx, dy = math.cos(a), math.sin(a)
            v = [bm.verts.new(q) for q in [(dx * 0.5, dy * 0.5, 3.2), (dx * 2.4, dy * 2.4, -0.2), (dx * 0.5, dy * 0.5, -0.2)]]
            v2 = [bm.verts.new((x - dy * 0.12, y + dx * 0.12, z)) for x, y, z in [p.co for p in v]]
            for x in v: x.co.x += dy * 0.12; x.co.y -= dx * 0.12
            bm.faces.new(v); bm.faces.new(list(reversed(v2)))
            for i in range(3):
                j = (i + 1) % 3; bm.faces.new((v[i], v[j], v2[j], v2[i]))
        for k in range(5):                                         # spreading limbs into the crown
            a = k * 1.2566 + rr.uniform(-0.3, 0.3); L = rr.uniform(4, 7)
            top = Vector((math.cos(a) * L, math.sin(a) * L, h + rr.uniform(1.5, 3.5)))
            trunk(bm, Vector((0, 0, h * 0.85)), top, 0.3, 0.12, 6, ring=2)
            crown(bm, top + Vector((0, 0, 1.0)), rr.uniform(3.0, 4.2), 5, rr)
        crown(bm, Vector((0, 0, h + 3.5)), 4.5, 6, rr)
    return b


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


def palm_b(seed, h):
    def b(bm):
        rr = random.Random(seed); lean = rr.uniform(-0.18, 0.18); n = 6
        pts = [Vector((lean * h * (j / n) ** 2, 0.2 * (j / n) ** 2, h * j / n)) for j in range(n + 1)]
        for a_, b_ in zip(pts, pts[1:]): trunk(bm, a_, b_, 0.2, 0.17, 8, ring=1)
        top = pts[-1]
        for k in range(10):
            a = 2 * math.pi * k / 10 + rr.uniform(-0.2, 0.2); L = rr.uniform(2.6, 3.4); prev = None
            for i in range(9):
                u = i / 8; d = L * u; droop = -1.6 * u * u + 0.6 * u; w = 0.5 * math.sin(math.pi * min(1, u * 1.1))
                c = top + Vector((math.cos(a) * d, math.sin(a) * d, droop)); sdir = Vector((-math.sin(a), math.cos(a), 0)) * w
                row = (bm.verts.new(c - sdir + Vector((0, 0, -0.12 * w))), bm.verts.new(c + Vector((0, 0, 0.05))), bm.verts.new(c + sdir + Vector((0, 0, -0.12 * w))))
                if prev:
                    for f_ in (bm.faces.new((prev[0], row[0], row[1], prev[1])), bm.faces.new((prev[1], row[1], row[2], prev[2]))): f_.material_index = 1
                prev = row
        for k in range(6):
            before = set(bm.faces); ellip(bm, top + Vector((0.22 * math.cos(k), 0.22 * math.sin(k), -0.35)), (0.12, 0.12, 0.12))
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


def heli_b(seed):
    def b(bm):
        rr = random.Random(seed)
        for k in range(4):                                          # paddle leaves on stalks
            a = k * 1.57 + rr.uniform(-0.3, 0.3); L = rr.uniform(1.2, 1.8)
            trunk(bm, Vector((0, 0, 0)), Vector((math.cos(a) * 0.3, math.sin(a) * 0.3, L)), 0.025, 0.02, 5, ring=1)
            c = Vector((math.cos(a) * 0.45, math.sin(a) * 0.45, L + 0.3)); before = set(bm.faces)
            ellip(bm, c, (0.12, 0.32, 0.55), (0.3 * math.cos(a), 0.3 * math.sin(a), a)); [setattr(f_, 'material_index', 0) for f_ in set(bm.faces) - before]
        trunk(bm, Vector((0, 0, 0)), Vector((0, 0, 1.5)), 0.03, 0.025, 5, ring=1)
        for j in range(7):                                          # zig-zag lobster-claw bracts
            s = 1 if j % 2 else -1
            v = [bm.verts.new(q) for q in [(0, 0, 1.45 - j * 0.11), (s * 0.24, 0.0, 1.38 - j * 0.11), (0, 0.04, 1.35 - j * 0.11)]]
            f_ = bm.faces.new(v); f_.material_index = 1
            v = [bm.verts.new(q) for q in [(0, 0, 1.45 - j * 0.11), (s * 0.24, 0.0, 1.38 - j * 0.11), (0, -0.04, 1.35 - j * 0.11)]]
            f_ = bm.faces.new(v); f_.material_index = 2
    return b


def ear_b(seed):
    def b(bm):
        rr = random.Random(seed)
        for k in range(5):
            a = k * 1.2566 + rr.uniform(-0.3, 0.3); L = rr.uniform(0.7, 1.2)
            trunk(bm, Vector((0, 0, 0)), Vector((math.cos(a) * 0.35, math.sin(a) * 0.35, L)), 0.03, 0.025, 5, ring=1)
            c = Vector((math.cos(a) * 0.65, math.sin(a) * 0.65, L + 0.05)); n = 10; rad = rr.uniform(0.45, 0.65)
            cen = bm.verts.new(c); ring = []
            for i in range(n):
                t_ = 2 * math.pi * i / n; r_ = rad * (0.55 if i == 0 else 1.0)
                lp = Vector((math.cos(t_) * r_ * 0.7, math.sin(t_) * r_, 0))
                lp.rotate(Euler((0.0, -0.9, a))); ring.append(bm.verts.new(c + lp + Vector((math.cos(a), math.sin(a), 0)) * rad * 0.6))
            for i in range(n): bm.faces.new((cen, ring[i], ring[(i + 1) % n]))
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


KAPOK = [proto('kapok%d' % k, kapok_b(100 + k, 20 + 3 * k), [BARK, LEAF[k % 5]]) for k in range(4)]
MIDT = [proto('midtree%d' % k, midtree_b(200 + k, 9 + 1.5 * (k % 4), k % 3 == 2), [BARKD if k % 2 else BARK, LEAF[(k + 2) % 5], BLOOM[k % 3]]) for k in range(9)]
PALM = [proto('palm%d' % k, palm_b(300 + k, 7 + 1.5 * k), [BARKP, LEAF[k % 3], M['fruit_or']]) for k in range(4)]
FERN = [proto('fern%d' % k, fern_b(400 + k), [LEAF[(k + 1) % 5]]) for k in range(4)]
BUSH = [proto('bush%d' % k, bush_b(500 + k), [LEAF[k % 5], BLOOM[k % 3]]) for k in range(6)]
HELI = [proto('heliconia%d' % k, heli_b(600 + k), [LEAF[0], RED if k % 2 else ORANGE, M['fruit_yel'] if 'fruit_yel' in M else BLOOM[1]]) for k in range(3)]
EAR = [proto('elephantear%d' % k, ear_b(700 + k), [LEAF[k % 3]]) for k in range(3)]
ROCK = [proto('rock%d' % k, rock_b(800 + k), [ROCKM]) for k in range(4)]
LOGS = [proto('log%d' % k, log_b(900 + k), [BARKD, MOSS, M['fruit_or']]) for k in range(3)]
MUSHP = proto('mushroom', mush_b, [MUSH_C, MUSH_R])
SWAY = []


def sway(o, amp=0.05, speed=1.0):
    for i in (0, 1):
        o.keyframe_insert('rotation_euler', index=i, frame=1)
    SWAY.append((o, amp, speed))


def finish_sway():
    for o, amp, sp in SWAY:
        for fc in fcurves(o):
            if fc.data_path == 'rotation_euler':
                m_ = fc.modifiers.new('NOISE'); m_.scale = 40.0 / sp; m_.strength = amp * 2; m_.phase = DR.uniform(0, 100)


def ground_h(x, y):
    """jungle floor height: carved river channel + gentle undulation (stream trench near the crash site)."""
    d = abs(x - river_x(y))
    h = 0.35 * math.sin(x * 0.11 + y * 0.07) + 0.25 * math.sin(x * 0.23 - y * 0.13)
    if d < RW + 3.0:
        u = max(0.0, min(1.0, (d - (RW - 1.5)) / 4.5)); h = h * u + (-1.3) * (1 - u * u * (3 - 2 * u))
    if CRASH[0] + 6 < x < river_x(STREAM_Y) and abs(y - STREAM_Y) < 1.9:
        h = min(h, 0.0) - 0.32 * (1 - abs(y - STREAM_Y) / 1.9)
    for cx, cy, r in ((CRASH[0], CRASH[1], 6.0), (HUT[0], HUT[1], 5.0)):
        dd = math.hypot(x - cx, y - cy)
        if dd < r: h *= (dd / r) ** 2
    return h


JSHOTS = ('lived', 'trees', 'wake', 'stream', 'walk', 'gas', 'loggers', 'end')
SIGHT = []
for i in range(len(CAM) - 1):
    t0, l0, g0, _ = CAM[i]; t1, l1, g1, _ = CAM[i + 1]
    if shot_at(min(t0, DUR - 1e-3)) not in JSHOTS or t1 - t0 < 0.05: continue
    for k in range(6):
        u = k / 5; L_ = Vector(l0).lerp(Vector(l1), u); G_ = Vector(g0).lerp(Vector(g1), u)
        if L_.z < 25: SIGHT.append((L_, G_))
SIGHT.append((Vector((CRASH[0] + 3.5, CRASH[1] - 4.8, 5.0)), Vector((CRASH[0], CRASH[1], 17.0))))
SIGHT.append((Vector((CRASH[0] + 3.5, CRASH[1] - 4.8, 1.3)), Vector((CRASH[0], CRASH[1], 0.0))))


def sight_d(x, y):
    best = 1e9
    for a_, b_ in SIGHT:
        ax, ay, bx, by = a_.x, a_.y, b_.x, b_.y; dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy + 1e-9
        u = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / L2)); best = min(best, math.hypot(x - ax - u * dx, y - ay - u * dy))
    return best


def clear_of(x, y, extra=0.0, sight=1.2):
    if sight and sight_d(x, y) < sight: return False
    if sight >= 3.0 and math.hypot(x - CRASH[0], y - CRASH[1]) < (17.0 if sight >= 6 else 9.0): return False
    if math.hypot(x - CRASH[0] - 3.5, y - CRASH[1] + 4.8) < (7.0 if sight >= 3.0 else 3.0): return False   # keep the looking-up 'trees' camera clean
    if abs(x - river_x(y)) < RW + 2.0 + extra: return False
    for cx, cy, r in ((CRASH[0], CRASH[1], 4.0), (HUT[0], HUT[1], 5.0), (CRASH[0] + 12, STREAM_Y, 3.0)):
        if math.hypot(x - cx, y - cy) < r + extra: return False
    if CRASH[0] + 6 < x < river_x(STREAM_Y) and abs(y - STREAM_Y) < 1.6 + extra: return False
    return True


# ================================================================ 1. JUNGLE: floor, river, crash site, stream, hut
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


GROUND = grid_mesh('jungle_floor', -70, 50, -50, 330, 0.9, ground_h, FLOOR)
BANKS = []
for side in (-1, 1):                                               # muddy/sandy banks along the water
    me = D.meshes.new('river_bank'); bm = bmesh.new(); prev = None
    for j in range(0, 381):
        y = -50 + j; xa = river_x(y) + side * (RW - 1.6); xb = river_x(y) + side * (RW + 1.4)
        row = (bm.verts.new((xa, y, ground_h(xa, y) + 0.04)), bm.verts.new((xb, y, ground_h(xb, y) + 0.04)))
        if prev: bm.faces.new((prev[0], prev[1], row[1], row[0]) if side > 0 else (prev[1], prev[0], row[0], row[1]))
        prev = row
    bm.to_mesh(me); bm.free(); o = link(D.objects.new('river_bank', me)); me.materials.append(MUD); nol(o)
me = D.meshes.new('river_water'); bm = bmesh.new(); prev = None
for j in range(0, 381):
    y = -50 + j; row = [bm.verts.new((river_x(y) + s * (RW + 0.3), y, -0.42)) for s in (-1, -0.5, 0, 0.5, 1)]
    if prev:
        for k in range(4): bm.faces.new((prev[k], prev[k + 1], row[k + 1], row[k]))
    prev = row
bm.to_mesh(me); bm.free(); RIVER = link(D.objects.new('river_water', me)); me.materials.append(RIVERM); nol(RIVER)
wv = RIVER.modifiers.new('ripple', 'WAVE'); wv.height = 0.05; wv.width = 1.2; wv.speed = 0.06; wv.narrowness = 1.2; wv.use_normal = False
sx_ = river_x(STREAM_Y)
STREAMO = box('stream_water', CRASH[0] + 6, sx_ - RW + 1, STREAM_Y - 0.75, STREAM_Y + 0.75, -0.2, -0.16, STREAMM); nol(STREAMO)
for k in range(60):                                                # pebbles along the trickle
    x = DR.uniform(CRASH[0] + 6, sx_ - RW); y = STREAM_Y + DR.choice((-1, 1)) * DR.uniform(0.35, 0.9)
    put_inst(ROCK[k % 4], (x, y, ground_h(x, y) - 0.05), DR.uniform(0, 6), DR.uniform(0.06, 0.16))

# far jungle carpet: one merged mesh of thousands of low-poly crowns so every horizon is solid forest
def carpet_mesh(name, cx, cy, r0, r1, n, z0, seed, avoid_river=True, sub=1):
    rr = random.Random(seed); me = D.meshes.new(name); bm = bmesh.new()
    for i in range(n):
        a = rr.uniform(0, 6.283); r = math.sqrt(rr.uniform(r0 * r0, r1 * r1)); x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        if avoid_river and abs(x - river_x(y)) < RW + 3: continue
        s = rr.uniform(3.0, 7.0); before = set(bm.faces)
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0, matrix=Matrix.Translation((x, y, z0 + rr.uniform(12, 24))) @ Matrix.Diagonal((s, s, s * 0.62, 1)))
        mi = rr.randint(0, 4)
        for f_ in set(bm.faces) - before: f_.material_index = mi
    bm.to_mesh(me); bm.free(); o = link(D.objects.new(name, me))
    for p_ in me.polygons: p_.use_smooth = True
    for m_ in LEAF: me.materials.append(m_)
    return nol(o)


CARPET1 = carpet_mesh('canopy_far', -10, 140, 75, 420, 9000, -2.0, 11)
box('carpet_floor', -450, 450, -300, 600, -1.5, -1.4, LEAF[3])

# near vegetation: dense along every camera path, sparser elsewhere (all instanced)
HOT = [(CRASH[0], CRASH[1], 26), (CRASH[0] + 12, STREAM_Y, 18), (river_x(WALK_Y + 6), WALK_Y + 6, 30), (HUT[0], HUT[1], 32),
       (river_x(HUT_Y + 20), HUT_Y + 20, 40), (river_x(60), 60, 40), (river_x(190), 190, 40)]


def scatter(n, pool, smin, smax, rmin=0.0, extra=0.0, sw=0.0, zoff=0.0, hot_bias=0.75, sight=1.2):
    out = []
    for i in range(n):
        if DR.random() < hot_bias:
            hx, hy, hr = DR.choice(HOT); a = DR.uniform(0, 6.283); r = DR.uniform(rmin, hr); x, y = hx + r * math.cos(a), hy + r * math.sin(a)
        else:
            x, y = DR.uniform(-68, 48), DR.uniform(-48, 328)
        if not clear_of(x, y, extra, sight): continue
        o = put_inst(DR.choice(pool), (x, y, ground_h(x, y) + zoff), DR.uniform(0, 6.283), DR.uniform(smin, smax))
        if sw: sway(o, sw)
        out.append(o)
    return out


scatter(260, KAPOK, 0.8, 1.15, 6.0, 2.5, hot_bias=0.55, sight=6.0)
scatter(520, MIDT, 0.8, 1.25, 3.0, 1.0, hot_bias=0.6, sight=3.5)
scatter(260, PALM, 0.8, 1.2, 2.0, 0.5, sw=0.03, sight=3.2)
scatter(900, FERN, 0.7, 1.4, 0.0, -0.8, sw=0.06, sight=1.8)
scatter(600, BUSH, 0.6, 1.3, 0.0, -0.5, sight=2.4)
scatter(260, HELI, 0.8, 1.3, 0.0, -0.8, sw=0.05, sight=2.0)
scatter(380, EAR, 0.8, 1.4, 0.0, -0.8, sw=0.06, sight=2.2)
scatter(140, ROCK, 0.3, 1.0, 0.0, -1.5)
scatter(70, LOGS, 0.8, 1.2, 2.0, -0.5, sight=2.5)
for k in range(260):                                               # mushroom clusters
    hx, hy, hr = DR.choice(HOT); a = DR.uniform(0, 6.283); r = DR.uniform(0.5, hr); x, y = hx + r * math.cos(a), hy + r * math.sin(a)
    if clear_of(x, y, -1.0): put_inst(MUSHP, (x, y, ground_h(x, y)), DR.uniform(0, 6), DR.uniform(0.8, 1.6))
for k in range(130):                                               # river rocks with foam collars
    y = DR.uniform(-45, 325); x = river_x(y) + DR.choice((-1, 1)) * DR.uniform(RW - 2.5, RW - 0.2)
    put_inst(ROCK[k % 4], (x, y, -0.6), DR.uniform(0, 6), DR.uniform(0.3, 0.9))

# leaf litter + twigs + pebbles: merged per area (real geometry, cheap)
def litter(name, cx, cy, r, n, seed):
    rr = random.Random(seed); me = D.meshes.new(name); bm = bmesh.new()
    for i in range(n):
        a = rr.uniform(0, 6.283); d = math.sqrt(rr.random()) * r; x, y = cx + d * math.cos(a), cy + d * math.sin(a)
        if abs(x - river_x(y)) < RW - 0.8: continue
        z = ground_h(x, y) + 0.015; k = rr.random()
        if k < 0.8:                                                # leaf: pointed oval with a slight fold
            L = rr.uniform(0.07, 0.16); W_ = L * 0.45; th = rr.uniform(0, 6.283); c_, s_ = math.cos(th), math.sin(th)
            pts = [(-L, 0, 0), (0, -W_, 0.01), (L, 0, 0), (0, W_, 0.01)]
            vs = [bm.verts.new((x + px * c_ - py * s_, y + px * s_ + py * c_, z + pz)) for px, py, pz in pts]
            f_ = bm.faces.new(vs); f_.material_index = rr.randint(0, 3)
        elif k < 0.95:                                             # twig
            L = rr.uniform(0.2, 0.6); th = rr.uniform(0, 6.283); w = 0.012
            p0 = Vector((x, y, z + 0.01)); d_ = Vector((math.cos(th), math.sin(th), 0)) * L; s_ = Vector((-math.sin(th), math.cos(th), 0)) * w
            vs = [bm.verts.new(q) for q in (p0 - s_, p0 + d_ - s_, p0 + d_ + s_, p0 + s_)]; f_ = bm.faces.new(vs); f_.material_index = 4
        else:                                                      # pebble
            before = set(bm.faces); s = rr.uniform(0.02, 0.06)
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=s, matrix=Matrix.Translation((x, y, z)))
            for f_ in set(bm.faces) - before: f_.material_index = 5
    bm.to_mesh(me); bm.free(); o = link(D.objects.new(name, me))
    for m_ in (toon('leaf_brown', (0.62, 0.38, 0.16)), toon('leaf_rust', (0.78, 0.42, 0.12)), toon('leaf_yellow', (0.85, 0.7, 0.2)), LEAF[2], BARKD, ROCKM):
        me.materials.append(m_)
    return nol(o)


for i, (hx, hy, hr) in enumerate(HOT): litter('litter%d' % i, hx, hy, hr * 0.7, int(5200 * (hr / 30) ** 2), 50 + i)

# lianas hanging from the canopy near the cameras
for k in range(140):
    hx, hy, hr = DR.choice(HOT); a = DR.uniform(0, 6.283); r = DR.uniform(2.5, hr); x, y = hx + r * math.cos(a), hy + r * math.sin(a)
    if not clear_of(x, y, -1.0, 2.0): continue
    cu = D.curves.new('liana', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.035; cu.bevel_resolution = 1
    sp_ = cu.splines.new('BEZIER'); sp_.bezier_points.add(2); top = DR.uniform(14, 22); dx = DR.uniform(-2.5, 2.5)
    for i, p in enumerate(sp_.bezier_points):
        u = i / 2; p.co = (x + dx * u, y + 0.6 * math.sin(u * 3), top * (1 - u) + DR.uniform(0.3, 2.5) * u)
        p.handle_left_type = p.handle_right_type = 'AUTO'
    o = link(D.objects.new('liana', cu)); cu.materials.append(MOSS if k % 3 else BARKD)

# ---- crash site: broken branches, debris, Christmas presents, the seat row comes to rest here
CRS = Vector((CRASH[0], CRASH[1], 0))
for k in range(16):                                                # snapped branches with leaves
    a = DR.uniform(0, 6.283); d = DR.uniform(1.2, 4.5); p = CRS + Vector((math.cos(a) * d, math.sin(a) * d, 0))
    if sight_d(p.x, p.y) < 3.2 or math.hypot(p.x - CRASH[0] - 3.5, p.y - CRASH[1] + 4.8) < 3.0: continue
    me = D.meshes.new('branch'); bm = bmesh.new(); th = DR.uniform(0, 6.283); L = DR.uniform(1.2, 2.6)
    trunk(bm, Vector((0, 0, 0.08)), Vector((math.cos(th) * L, math.sin(th) * L, 0.25)), 0.07, 0.03, 6, ring=2)
    for j in range(4): crown(bm, Vector((math.cos(th) * L * (0.5 + 0.15 * j), math.sin(th) * L * (0.5 + 0.15 * j), 0.35)), 0.4, 2, DR)
    bm.to_mesh(me); bm.free(); o = link(D.objects.new('branch', me)); me.materials.append(BARK); me.materials.append(LEAF[k % 5])
    o.location = (p.x, p.y, ground_h(p.x, p.y))
for k in range(9):                                                 # wrapped Christmas presents scattered from the luggage
    a = DR.uniform(0, 6.283); d = DR.uniform(1.6, 4.0); p = CRS + Vector((math.cos(a) * d + 1.0, math.sin(a) * d, 0))
    if sight_d(p.x, p.y) < 1.6 or math.hypot(p.x - CRASH[0] - 3.5, p.y - CRASH[1] + 4.8) < 3.0: continue
    s = DR.uniform(0.12, 0.25); g = box('gift_box', p.x - s, p.x + s, p.y - s * 0.8, p.y + s * 0.8, ground_h(p.x, p.y), ground_h(p.x, p.y) + s * 1.1, GIFT[k % 4], 0.01)
    g.rotation_euler = (DR.uniform(-0.4, 0.4), DR.uniform(-0.4, 0.4), DR.uniform(0, 6))
    box('gift_ribbon', p.x - s - 0.005, p.x + s + 0.005, p.y - 0.02, p.y + 0.02, ground_h(p.x, p.y), ground_h(p.x, p.y) + s * 1.12, RIBBON).rotation_euler = g.rotation_euler
for k, (dx, dy, rz) in enumerate(((2.6, 2.2, 0.4), (-2.8, 1.8, 1.9), (1.4, 4.0, 2.6))):   # suitcases
    box('suitcase', CRS.x + dx - 0.35, CRS.x + dx + 0.35, CRS.y + dy - 0.12, CRS.y + dy + 0.12, 0, 0.5, [toon('cloth_case%d' % k, c) for c in [(0.55, 0.3, 0.12)]][0], 0.03).rotation_euler = (1.3, 0, rz)
for k in range(5):                                                 # torn aluminium panels
    a = DR.uniform(0, 6.283); d = DR.uniform(3, 6)
    p_ = box('panel_metal', -0.6, 0.6, -0.4, 0.4, 0, 0.03, METAL); p_.location = (CRS.x + math.cos(a) * d, CRS.y + math.sin(a) * d, 0.15)
    p_.rotation_euler = (DR.uniform(-0.5, 0.5), DR.uniform(-0.6, 0.6), DR.uniform(0, 6))


for k in range(9):
    a = 2.2 + (k - 4) * 0.33; d = DR.uniform(1.4, 2.6); z = DR.uniform(7.5, 14.5)
    me = D.meshes.new('bough'); bm = bmesh.new(); base = Vector((CRASH[0] + math.cos(a) * (d + 3.0), CRASH[1] + math.sin(a) * (d + 3.0), z - 1.5))
    tip = Vector((CRASH[0] + math.cos(a) * d * 0.4, CRASH[1] + math.sin(a) * d * 0.4, z))
    trunk(bm, base, tip, 0.12, 0.05, 6, ring=3); crown(bm, tip, 1.6, 4, DR); crown(bm, base.lerp(tip, 0.5) + Vector((0, 0, 0.5)), 1.3, 3, DR)
    bm.to_mesh(me); bm.free(); o = link(D.objects.new('bough', me)); me.materials.append(BARK); me.materials.append(LEAF[k % 5])
# ---- seat row (the actual star of the fall): 3 seats, 70s orange fabric, white headrest covers, belts
def seatrow(name, n=3):
    root = D.objects.new(name, None); link(root)
    parts = []
    for k in range(n):
        x = (k - (n - 1) / 2) * 0.6
        parts.append(box(name + '_cush', x - 0.27, x + 0.27, -0.25, 0.25, 0.22, 0.36, FAB, 0.04))
        b_ = box(name + '_back', x - 0.27, x + 0.27, 0.18, 0.32, 0.3, 1.25, FAB, 0.04); parts.append(b_)
        parts.append(box(name + '_cover', x - 0.22, x + 0.22, 0.17, 0.33, 1.02, 1.27, WHITEC, 0.02))
        parts.append(box(name + '_belt', x - 0.2, x + 0.2, -0.27, -0.24, 0.36, 0.42, METALD, 0.01))
    for k in range(n + 1):
        x = (k - n / 2) * 0.6
        parts.append(box(name + '_arm', x - 0.03, x + 0.03, -0.25, 0.25, 0.36, 0.52, METALD, 0.01))
    for x in (-0.6 * n / 2 + 0.1, 0.6 * n / 2 - 0.1):
        parts.append(box(name + '_leg', x - 0.03, x + 0.03, -0.18, 0.18, 0.0, 0.22, METAL, 0.01))
    parts.append(box(name + '_rail', -0.6 * n / 2, 0.6 * n / 2, -0.03, 0.03, 0.04, 0.08, METAL))
    for p in parts: p.parent = root
    return root, parts


SEAT, SEATP = seatrow('seat_fall')
# hut: palm-thatch shelter on stilts, beached motor-boat, red gasoline can, cook fire, hammock, sacks
HX, HY = HUT
for x in (HX - 1.6, HX + 1.6):
    for y in (HY - 2.2, HY, HY + 2.2): cyl('hut_post', 0.08, 3.2, (x, y, 1.6), material=PLANKD, verts=8)
box('hut_floor', HX - 1.8, HX + 1.8, HY - 2.4, HY + 2.4, 0.22, 0.35, PLANK, 0.02)
for k in range(12): box('hut_plank', HX - 1.8, HX + 1.8, HY - 2.4 + k * 0.4, HY - 2.4 + k * 0.4 + 0.02, 0.35, 0.352, PLANKD)
me = D.meshes.new('hut_roof'); bm = bmesh.new()
v = [bm.verts.new(q) for q in [(HX - 2.4, HY - 3.0, 2.4), (HX + 2.4, HY - 3.0, 2.4), (HX + 0.0, HY - 3.0, 3.6), (HX - 2.4, HY + 3.0, 2.4), (HX + 2.4, HY + 3.0, 2.4), (HX + 0.0, HY + 3.0, 3.6)]]
bm.faces.new((v[0], v[2], v[5], v[3])); bm.faces.new((v[2], v[1], v[4], v[5])); bm.to_mesh(me); bm.free()
ro = link(D.objects.new('hut_roof', me)); me.materials.append(THATCH); ro.modifiers.new('t', 'SOLIDIFY').thickness = 0.18
for k in range(30):                                                # thatch fringe
    y = HY - 3.0 + k * 0.2
    for sx in (-1, 1): box('thatch_tuft', HX + sx * 2.4 - 0.05, HX + sx * 2.4 + 0.05, y, y + 0.16, 2.0 + DR.uniform(0, 0.15), 2.42, THATCH)
can_r = box('gas_can', HX + 1.0, HX + 1.4, HY + 1.2, HY + 1.55, 0.35, 0.85, CANRED, 0.03)
cyl('gas_cap', 0.04, 0.08, (HX + 1.32, HY + 1.45, 0.9), material=METALD, verts=8)
for k in range(4): sphere('hut_sack', 0.3, (HX - 1.2 + k * 0.32, HY + 1.9, 0.6), M['hair_cloth'], 10, (1, 0.8, 1.1))
cu = D.curves.new('hammock', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.12
sp_ = cu.splines.new('BEZIER'); sp_.bezier_points.add(1)
for i, p in enumerate(sp_.bezier_points): p.co = (HX - 1.6, HY - 2.2 + 4.4 * i, 1.9); p.handle_left_type = p.handle_right_type = 'AUTO'
sp_.bezier_points[0].handle_right = (HX - 1.6, HY - 1.0, 0.9); sp_.bezier_points[1].handle_left = (HX - 1.6, HY + 1.0, 0.9)
link(D.objects.new('hammock', cu)); cu.materials.append(stripes('cloth_hammock', (0.9, 0.2, 0.15), (0.98, 0.85, 0.3), 0.15))
FIREX = (HX + 3.2, HY + 1.5)
for k in range(8): put_inst(ROCK[k % 4], (FIREX[0] + 0.45 * math.cos(k * 0.785), FIREX[1] + 0.45 * math.sin(k * 0.785), ground_h(*FIREX)), k, 0.16)
for k in range(5): cyl('fire_log', 0.05, 0.7, (FIREX[0], FIREX[1], ground_h(*FIREX) + 0.1), (1.4, 0, k * 1.25), PLANKD, 6)
FLAMES = [sphere('fire_flame', 0.12 - 0.015 * k, (FIREX[0], FIREX[1], ground_h(*FIREX) + 0.15 + 0.1 * k), FIREM, 8, (1, 1, 1.8)) for k in range(4)]
for k, fl_ in enumerate(FLAMES):
    fl_.keyframe_insert('scale', frame=1)
    for fc in fcurves(fl_):
        m_ = fc.modifiers.new('NOISE'); m_.scale = 3; m_.strength = 0.6; m_.phase = k * 13
SMOKE = []
for k in range(10):
    s_ = sphere('smoke_puff', 0.2, (FIREX[0], FIREX[1], 0.6), flat('smokepuff', (0.82, 0.82, 0.85), 0.9), 8); SMOKE.append(s_)
    for f in range(1, NF + 1, 6):
        u = ((f / FPS) * 0.35 + k / 10) % 1.0
        s_.location = (FIREX[0] + 0.6 * u + 0.1 * math.sin(k + f * 0.1), FIREX[1] + 0.3 * u, ground_h(*FIREX) + 0.4 + 3.2 * u); s_.keyframe_insert('location', frame=f)
        s_.scale = (0.4 + 2.0 * u,) * 3; s_.keyframe_insert('scale', frame=f)


def dugout(name, L=5.6, motor=False):
    def b(bm):
        rings = []
        for j in range(17):
            u = j / 16; y = (u - 0.5) * L; taper = math.sin(math.pi * u) ** 0.45
            w = 0.46 * taper; d = 0.34 * taper ** 0.7; rise = 0.12 * (2 * abs(u - 0.5)) ** 3
            rings.append([bm.verts.new((w * math.cos(a), y, 0.36 + rise - d * math.sin(a))) for a in [math.pi * i / 10 for i in range(11)]])
        for a_, b_ in zip(rings, rings[1:]):
            for i in range(10): bm.faces.new((a_[i], a_[i + 1], b_[i + 1], b_[i]))
    o = mk(name, b, [toon('wood_dugout', (0.52, 0.32, 0.16))]); o.modifiers.new('t', 'SOLIDIFY').thickness = 0.05
    for k in (-1, 0, 1):
        s_ = box(name + '_seat', -0.36, 0.36, k * 1.4 - 0.12, k * 1.4 + 0.12, 0.22, 0.27, PLANK); s_.parent = o
    if motor:
        m1 = box(name + '_motor', -0.18, 0.18, L / 2 - 0.1, L / 2 + 0.3, 0.3, 0.75, METALD, 0.05); m1.parent = o
        m2 = box(name + '_shaft', -0.04, 0.04, L / 2 + 0.15, L / 2 + 0.22, -0.3, 0.35, METAL); m2.parent = o
        cyl(name + '_prop', 0.12, 0.03, (0, L / 2 + 0.25, -0.3), (math.pi / 2, 0, 0), METALD, 10).parent = o
    return o


BOAT = dugout('hut_boat', 5.0, True); BOAT.location = (river_x(HY + 4) - RW + 0.6, HY + 4, -0.32); BOAT.rotation_euler = (0, 0.05, 0.15)
CANOE = dugout('loggers_canoe', 6.0)
PADDLE_P = []
for k in range(3):
    pdl = mk('paddle', lambda bm: (trunk(bm, Vector((0, 0, 0)), Vector((0, 0, 1.3)), 0.02, 0.02, 6, ring=1),
                                     ellip(bm, Vector((0, 0, -0.18)), (0.1, 0.02, 0.28))), [PLANK]); PADDLE_P.append(pdl)

# river life: floating leaves + sticks drifting with the flow, dragonflies, jumping fish
DRIFT = []
for k in range(90):
    o = box('drift_leaf', -0.08, 0.08, -0.04, 0.04, 0, 0.01, LEAF[k % 5] if k % 4 else BARKD); nol(o); y0 = DR.uniform(-40, 320); xo = DR.uniform(-RW + 1, RW - 1)
    for f in (1, NF):
        y = y0 + 0.9 * (f - 1) / FPS; o.location = (river_x(y) + xo, y, -0.4); o.rotation_euler = (0, 0, f * 0.01 + k); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    DRIFT.append(o)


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


MORPHO = flat('wing_morpho', (0.1, 0.45, 1.0), 0.3, 0.6); ORANGEW = flat('wing_orange', (1.0, 0.55, 0.05), 0.4, 0.3)
flyer('butterfly', MORPHO, M['dark'], 0.22, 26, [(h[0], h[1]) for h in HOT], (3.0, 9.0), (1.2, 3.2), 0.8, 0.9)
flyer('butterfly', ORANGEW, M['dark'], 0.18, 20, [(h[0], h[1]) for h in HOT], (3.0, 9.0), (1.0, 3.0), 0.9, 1.1)
flyer('dragonfly', flat('wing_glass', (0.75, 0.9, 1.0), 0.1, 0.5), toon('metal_teal', (0.1, 0.6, 0.6)), 0.16, 22,
      [(river_x(y), y) for y in (WALK_Y + 4, HUT_Y, HUT_Y + 14, STREAM_Y)], (0.5, 4.0), (0.3, 1.2), 1.6, 2.2)
MACAWS = flyer('macaw', RED, toon('flower_blue', (0.1, 0.35, 0.9)), 1.1, 9, [(river_x(y), y) for y in (WALK_Y, HUT_Y + 10, HUT_Y + 30)], (8, 18), (14, 26), 0.35, 0.45)
FISH = []
for k in range(8):
    fo = sphere('river_fish', 0.12, (0, 0, -60), toon('metal_fish', (0.75, 0.75, 0.6)), 8, (0.5, 1.6, 0.6)); nol(fo); FISH.append(fo)
    y0 = DR.choice((WALK_Y + 3, HUT_Y - 6, HUT_Y + 6, HUT_Y + 14)) + DR.uniform(-3, 3); x0 = river_x(y0) + DR.uniform(-3, 3); t0 = DR.uniform(0, DUR)
    for f in range(1, NF + 1, 2):
        u = ((f / FPS - t0) % 3.0) / 0.6
        fo.location = (x0, y0 + 0.6 * u, -0.45 + 0.9 * math.sin(math.pi * u)) if u < 1 else (0, 0, -60)
        fo.rotation_euler = (math.pi * (u - 0.5), 0, 0); fo.keyframe_insert('location', frame=f); fo.keyframe_insert('rotation_euler', frame=f)

# rain: streaks that start on the 'rain' cue of the walk shot (cyclic fall)
RAIN = []
rainm = flat('rain_streak', (0.8, 0.88, 1.0), 0.1, 0.4, alpha=0.6)
for k in range(260):
    o = box('rain_drop', -0.006, 0.006, -0.006, 0.006, 0, 0.32, rainm); nol(o); RAIN.append(o)
    cx_, cy_ = river_x(WALK_Y + 6) - RW + 1.5, WALK_Y + 6
    x = cx_ + DR.uniform(-7, 7); y = cy_ + DR.uniform(-9, 9); ph = DR.uniform(0, 0.4)
    o.location = (x, y, -50); o.keyframe_insert('location', frame=1)
    f0 = F(CUE['rain']); o.keyframe_insert('location', frame=f0 - 1)
    for j, f in enumerate(range(f0, F(T['walk'][1]) + 1, 12)):
        o.location = (x, y, 7.0); o.keyframe_insert('location', frame=f)
        o.location = (x + 0.3, y, -0.4); o.keyframe_insert('location', frame=f + 11)
    o.location = (x, y, -50); o.keyframe_insert('location', frame=F(T['walk'][1]) + 12)

# ================================================================ 2. FALL column: storm clouds over the canopy (x = FALL)
def cloud_b(seed):
    def b(bm):
        rr = random.Random(seed); n = rr.randint(7, 11)
        for i in range(n):
            u = i / (n - 1) - 0.5; r_ = rr.uniform(2.2, 4.2) * (1.15 - abs(u))
            ellip(bm, Vector((u * 14 + rr.uniform(-1, 1), rr.uniform(-2.5, 2.5), r_ * 0.55 + rr.uniform(0, 1.6))), (r_, r_ * 0.9, r_ * 0.8))
        ellip(bm, Vector((0, 0, 0.6)), (8.5, 4.2, 1.2))
    return b


CLOUDS = [proto('cloud%d' % k, cloud_b(900 + k), [CLOUDM]) for k in range(6)]
SCLOUDS = [proto('cloudstorm%d' % k, cloud_b(950 + k), [STORMM]) for k in range(6)]
for k in range(110):                                               # layered cloud shells the camera falls through
    z = DR.uniform(45, 300); a = DR.uniform(0, 6.283); r = DR.uniform(17, 80)
    put_inst((SCLOUDS if z > 150 or k % 3 else CLOUDS)[k % 6], (FALL + r * math.cos(a), r * math.sin(a), z), DR.uniform(0, 6), DR.uniform(0.6, 1.6))
carpet_mesh('canopy_fall', FALL, 0, 0, 140, 3200, -8.0, 21, avoid_river=False, sub=2)
carpet_mesh('canopy_fall2', FALL, 0, 140, 340, 4500, -8.0, 22, avoid_river=False)
box('fall_floor', FALL - 400, FALL + 400, -400, 400, -9, -8.9, LEAF[3])
me = D.meshes.new('fall_river'); bm = bmesh.new(); prev = None                     # a river glinting far below
for j in range(0, 161):
    y = -400 + j * 5; row = [bm.verts.new((FALL + 30 + 40 * math.sin(y / 70) + s * 9, y, 4.0)) for s in (-1, 1)]
    if prev: bm.faces.new((prev[0], prev[1], row[1], row[0]))
    prev = row
bm.to_mesh(me); bm.free(); o = link(D.objects.new('fall_river', me)); me.materials.append(RIVERM); nol(o)
DEBRIS = []
for k in range(28):                                                # tumbling wreckage falling with her
    kind = k % 4
    if kind == 0: o = box('debris_panel', -0.7, 0.7, -0.5, 0.5, 0, 0.04, METAL)
    elif kind == 1: o = box('debris_case', -0.35, 0.35, -0.12, 0.12, 0, 0.5, toon('cloth_case', (0.4, 0.25, 0.12)), 0.03)
    elif kind == 2: o = box('debris_gift', -0.2, 0.2, -0.2, 0.2, 0, 0.3, GIFT[k % 4], 0.02)
    else: o = box('debris_paper', -0.15, 0.15, -0.2, 0.2, 0, 0.002, WHITEC)
    DEBRIS.append((o, Vector((DR.uniform(-9, 9), DR.uniform(-2, 14), DR.uniform(-10, 14))), Vector((DR.uniform(-3, 3), DR.uniform(-3, 3), DR.uniform(-3, 3)))))


def bolt_mesh(name, p0, p1, seed, w=0.35, branches=3):
    rr = random.Random(seed); me = D.meshes.new(name); bm = bmesh.new()
    def seg(a, b_, w_, depth):
        n = 9; pts = [a.lerp(b_, i / n) + (Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-0.3, 0.3))) * (a - b_).length * 0.06 if 0 < i < n else Vector()) for i in range(n + 1)]
        for q0, q1 in zip(pts, pts[1:]): trunk(bm, q0, q1, w_, w_ * 0.8, 5, ring=1)
        if depth > 0:
            for _ in range(branches):
                i = rr.randint(2, n - 2); d = (b_ - a) * rr.uniform(0.25, 0.45); d.rotate(Euler((rr.uniform(-0.8, 0.8), rr.uniform(-0.8, 0.8), 0)))
                seg(pts[i], pts[i] + d, w_ * 0.5, depth - 1)
    seg(Vector(p0), Vector(p1), w, 1); bm.to_mesh(me); bm.free(); o = link(D.objects.new(name, me)); me.materials.append(BOLT); return nol(o)


def flash_keys(o, times, dur=0.12):
    o.hide_render = True; o.keyframe_insert('hide_render', frame=1)
    for t in times:
        o.hide_render = False; o.keyframe_insert('hide_render', frame=F(t))
        o.hide_render = True; o.keyframe_insert('hide_render', frame=F(t + dur) + 1)
    for fc in fcurves(o):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'


FALL_FLASH = [0.35, 1.6, 2.9, 3.8, 12.9, 13.7]
for k, t in enumerate(FALL_FLASH):
    z = 260 - 242 * min(1, t / 4.6) ** 1.3 if t < 5 else 208 - 84 * (t - 12.5) / 1.85
    sx = DR.choice((-1, 1)); b_ = bolt_mesh('bolt_fall', (FALL + sx * DR.uniform(30, 60), DR.uniform(45, 90), z + 45), (FALL + sx * DR.uniform(25, 55), DR.uniform(45, 90), z - 55), 40 + k, 0.6)
    flash_keys(b_, [t])

# ================================================================ 3. SKY: the Electra flies into the storm (x = SKY)
def plane_x(t): return SKY + 4.0 * (t - 6.0)


PLANE = D.objects.new('electra', None); link(PLANE)
L_F = 32.0


def fus_b(x0, x1):
    def b(bm):
        prof = []
        for j in range(41):
            u = j / 40; x = (u - 0.5) * L_F
            if x < x0 or x > x1: continue
            r = 1.75
            if u > 0.88: r *= math.sqrt(max(0.0, 1 - ((u - 0.88) / 0.12) ** 2)) * 0.9 + 0.1      # rounded nose
            if u < 0.25: r *= 0.35 + 0.65 * (u / 0.25)                                          # tapered, upswept tail cone
            z = 0.9 * (1 - u / 0.25) if u < 0.25 else 0.0
            prof.append((x, r, z))
        rings = [[bm.verts.new((x, r * math.cos(2 * math.pi * k / 20), z + r * math.sin(2 * math.pi * k / 20))) for k in range(20)] for x, r, z in prof]
        for a_, b_ in zip(rings, rings[1:]):
            for k in range(20):
                f_ = bm.faces.new((a_[k], a_[(k + 1) % 20], b_[(k + 1) % 20], b_[k])); zc = (a_[k].co.z + b_[(k + 1) % 20].co.z) / 2
                f_.material_index = 0 if zc > -0.25 else 1
    return b


FUS_F = mk('electra_front', fus_b(-3.2, 16.1), [WHITEC, METAL]); FUS_F.parent = PLANE
FUS_R = mk('electra_rear', fus_b(-16.1, -3.0), [WHITEC, METAL]); FUS_R.parent = PLANE
for part, x0, x1 in ((FUS_F, -3.2, 13.5), (FUS_R, -12.0, -3.0)):          # blue cheatline + window row
    b_ = box('electra_stripe', x0, x1, -1.79, 1.79, 0.25, 0.55, LIVERY_B); b_.parent = part
    for k in range(int((x1 - x0) / 0.9)):
        for s in (-1, 1):
            w_ = cyl('electra_win', 0.17, 0.06, (x0 + 0.4 + k * 0.9, s * 1.76, 0.75), (math.pi / 2, 0, 0), GLASSD, 10); w_.parent = part
for s in (-1, 1):
    cw = box('electra_cockpit', 13.2, 14.2, s * 0.9 - 0.25, s * 0.9 + 0.25, 0.55, 1.05, GLASSD); cw.parent = FUS_F; cw.rotation_euler = (0, -0.35, 0)


def wing_b(side):
    def b(bm):
        root, tip = (0.0, side * 1.5), (-2.2, side * 15.0)
        v = [bm.verts.new(q) for q in [(2.2, side * 1.5, -0.95), (-2.6, side * 1.5, -0.95), (-3.6, side * 15.0, -0.55), (-1.2, side * 15.0, -0.55)]]
        v2 = [bm.verts.new((x, y, z + (0.35 if i in (0, 1) else 0.16))) for i, (x, y, z) in enumerate([p.co for p in v])]
        bm.faces.new(v); bm.faces.new(list(reversed(v2)))
        for i in range(4): j = (i + 1) % 4; bm.faces.new((v[i], v[j], v2[j], v2[i]))
    return b


WINGS, PROPS = {}, []
for side in (-1, 1):
    w = mk('electra_wing', wing_b(side), [METAL]); w.parent = PLANE; WINGS[side] = w
    for e in (5.0, 9.8):
        y = side * e
        n = mk('electra_nacelle', lambda bm: lathe_bm(bm, [(0.001, -2.8), (0.45, -2.4), (0.62, -0.5), (0.55, 1.2), (0.3, 1.9), (0.001, 2.1)], 14), [WHITEC])
        n.rotation_euler = (0, math.pi / 2, 0); n.location = (1.2 - 0.07 * e, y, -0.7); n.parent = w
        hub = D.objects.new('electra_hub', None); link(hub); hub.location = (3.4 - 0.07 * e, y, -0.7); hub.parent = w
        sp = sphere('electra_spinner', 0.28, (0, 0, 0), METALD, 10, (1.6, 1, 1)); sp.parent = hub
        for k in range(4):
            bl = box('electra_blade', -0.03, 0.03, -0.12, 0.12, 0.1, 2.0, METALD); bl.parent = hub; bl.rotation_euler = (k * math.pi / 2, 0, 0)
        PROPS.append(hub)
fin_ = mk('electra_fin', lambda bm: [bm.faces.new([bm.verts.new(q) for q in [(-11.0, 0, 1.2), (-15.8, 0, 1.6), (-16.6, 0, 7.0), (-14.6, 0, 7.0)]])], [LIVERY_R])
fin_.modifiers.new('t', 'SOLIDIFY').thickness = 0.25; fin_.parent = FUS_R
for s in (-1, 1):
    st = mk('electra_stab', lambda bm, s=s: [bm.faces.new([bm.verts.new(q) for q in [(-12.8, s * 0.6, 1.5), (-16.0, s * 0.6, 1.6), (-16.4, s * 6.2, 1.8), (-15.0, s * 6.2, 1.8)]])], [WHITEC])
    st.modifiers.new('t', 'SOLIDIFY').thickness = 0.16; st.parent = FUS_R
try:
    fc_ = D.curves.new('lansa_txt', 'FONT'); fc_.body = 'LANSA'; fc_.extrude = 0.02; fc_.size = 1.1; fc_.align_x = 'CENTER'
    to = link(D.objects.new('lansa_txt', fc_)); fc_.materials.append(LIVERY_B); to.location = (5.0, -1.8, 1.05); to.rotation_euler = (math.pi / 2, 0, 0); to.parent = FUS_F
    to2 = link(D.objects.new('lansa_txt', fc_)); to2.location = (5.0, 1.8, 1.05); to2.rotation_euler = (math.pi / 2, 0, math.pi); to2.parent = FUS_F
except Exception as e: print('text fail', e)
for k, h in enumerate(PROPS):                                      # props spin
    for f in (1, NF): h.rotation_euler = (f * 1.1 + k, 0, 0); h.keyframe_insert('rotation_euler', frame=f)
    for fc in fcurves(h):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
for f in range(F(5.6), F(12.6) + 1):
    t = (f - 1) / FPS; PLANE.location = (plane_x(t), 0.4 * math.sin(t * 1.3), 0.25 * math.sin(t * 2.1))
    PLANE.rotation_euler = (0.05 * math.sin(t * 1.1) + (0.12 * math.sin(t * 17) if t > 10.0 else 0), 0.02 * math.sin(t * 0.9), 0)
    PLANE.keyframe_insert('location', frame=f); PLANE.keyframe_insert('rotation_euler', frame=f)
PLANE.location = (SKY, 0, -400); PLANE.keyframe_insert('location', frame=F(5.6) - 1); PLANE.keyframe_insert('location', frame=F(12.6) + 1)
# the break-up: right wing (side -1, nearest the strike camera) tears away, rear fuselage snaps off, debris + fire burst
for o_, rot_v, vel in ((WINGS[-1], Vector((1.6, -0.6, 2.2)), Vector((-3.0, -6.0, -3.0))), (FUS_R, Vector((0.0, 1.4, -0.9)), Vector((-4.0, 1.0, -5.0)))):
    o_.keyframe_insert('location', frame=F(CUE['rips'])); o_.keyframe_insert('rotation_euler', frame=F(CUE['rips']))
    for f in range(F(CUE['rips']) + 1, F(12.6) + 1):
        tt = (f - F(CUE['rips'])) / FPS; o_.location = vel * tt + Vector((0, 0, -4.9 * tt * tt)); o_.rotation_euler = rot_v * tt
        o_.keyframe_insert('location', frame=f); o_.keyframe_insert('rotation_euler', frame=f)
FUS_F.keyframe_insert('rotation_euler', frame=F(CUE['rips']))
for f in range(F(CUE['rips']) + 1, F(12.6) + 1):
    tt = (f - F(CUE['rips'])) / FPS; FUS_F.rotation_euler = (0.5 * tt, 0.45 * tt, 0.0); FUS_F.keyframe_insert('rotation_euler', frame=f)
BURST = []
for k in range(46):
    kind = k % 5
    o = (box('burst_panel', -0.5, 0.5, -0.4, 0.4, 0, 0.03, METAL) if kind < 2 else box('burst_case', -0.3, 0.3, -0.1, 0.1, 0, 0.4, GIFT[k % 4] if kind == 2 else toon('cloth_case', (0.4, 0.25, 0.12)), 0.02) if kind < 4
         else seatrow('burst_seat', 2)[0])
    v0 = Vector((DR.uniform(-4, 4), DR.uniform(-7, 3), DR.uniform(-1, 6))); sp0 = Vector((DR.uniform(-5, 5), DR.uniform(-5, 5), DR.uniform(-5, 5)))
    o.location = (0, 0, -500); o.keyframe_insert('location', frame=F(CUE['rips']) - 1)
    for f in range(F(CUE['rips']), F(12.6) + 1):
        tt = (f - F(CUE['rips'])) / FPS; base = Vector((plane_x(CUE['rips']) - 2.0, -0.5, 0)) + Vector((4.0 * tt, 0, 0))
        o.location = base + v0 * tt + Vector((0, 0, -4.9 * tt * tt)); o.rotation_euler = sp0 * tt
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    BURST.append(o)
FIREBALL = [sphere('fire_ball', 1.0, (0, 0, -500), FIREM if k % 3 else SMOKEM, 12) for k in range(14)]
for k, o in enumerate(FIREBALL):
    o.keyframe_insert('location', frame=F(CUE['rips']) - 1)
    for f in range(F(CUE['rips']), F(12.6) + 1):
        tt = (f - F(CUE['rips'])) / FPS
        rr_ = random.Random(k); d_ = Vector((rr_.uniform(-1, 1), rr_.uniform(-1, 0.3), rr_.uniform(-0.6, 1)))
        o.location = Vector((plane_x(CUE['rips']) - 2.0 + 2.4 * tt, -1.6, 0.2)) + d_ * (0.6 + 4.0 * tt)
        s = (0.35 + 1.4 * tt) * (rr_.uniform(0.6, 1.2)) * (1.0 if k % 3 == 0 else max(0.05, 1 - tt * 0.8)); o.scale = (s, s, s)
        o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
STRIKE_BOLT = bolt_mesh('bolt_strike', (plane_x(CUE['strike']) - 2.0, -9.0, 40.0), (plane_x(CUE['strike']) - 2.6, -9.0, -0.5), 77, 0.4)
flash_keys(STRIKE_BOLT, [CUE['strike'], CUE['strike'] + 0.2], 0.1)
for k, t in enumerate([6.6, 7.3, 7.75, 10.95, 11.6, 12.2]):
    flash_keys(bolt_mesh('bolt_sky', (SKY + DR.uniform(40, 110), DR.uniform(-20, 60), 70), (SKY + DR.uniform(40, 110), DR.uniform(-20, 60), -60), 60 + k, 0.8), [t])
for k in range(70):                                                # the storm wall ahead (kept clear of the camera lines)
    x = SKY + DR.uniform(72, 200); y = DR.uniform(-60, 140); z = DR.uniform(-40, 70)
    put_inst(SCLOUDS[k % 6], (x, y, z), DR.uniform(0, 6), DR.uniform(2.5, 4.5))
for k in range(30):                                                # towering storm clouds behind the plane, far side
    put_inst(SCLOUDS[k % 6], (SKY + DR.uniform(-60, 70), DR.uniform(45, 150), DR.uniform(-30, 50)), DR.uniform(0, 6), DR.uniform(2.5, 4.0))
for k in range(80):
    a = DR.uniform(0, 6.283); r = DR.uniform(30, 220)
    put_inst(CLOUDS[k % 6], (SKY + r * math.cos(a), r * math.sin(a), DR.uniform(-75, -32)), DR.uniform(0, 6), DR.uniform(1.5, 3.2))
carpet_mesh('canopy_sky', SKY, 0, 0, 520, 9000, -170.0, 31, avoid_river=False)
box('sky_floor', SKY - 700, SKY + 700, -700, 700, -171, -170.9, LEAF[3])
me = D.meshes.new('sky_river'); bm = bmesh.new(); prev = None
for j in range(0, 141):
    y = -700 + j * 10; row = [bm.verts.new((SKY + 60 + 70 * math.sin(y / 120) + s * 14, y, -156.0)) for s in (-1, 1)]
    if prev: bm.faces.new((prev[0], prev[1], row[1], row[0]))
    prev = row
bm.to_mesh(me); bm.free(); o = link(D.objects.new('sky_river', me)); me.materials.append(RIVERM); nol(o)

# ================================================================ 4. CABIN of the Electra, Christmas Eve 1971 (x = CAB)
CX0 = CAB + 0.45                                                    # fuselage axis (aisle side of centre)
def cabin_shell(bm):
    for j in range(15):
        y = -7.0 + j
        ring = [(CX0 + 2.05 * math.cos(a), y, 1.0 + 1.75 * math.sin(a)) for a in [math.radians(-30 + 240 * i / 24) for i in range(25)]]
    rings = [[bm.verts.new((CX0 + 2.05 * math.cos(math.radians(-35 + 250 * i / 26)), -7.0 + j, 1.0 + 1.75 * math.sin(math.radians(-35 + 250 * i / 26)))) for i in range(27)] for j in range(15)]
    for a_, b_ in zip(rings, rings[1:]):
        for i in range(26): bm.faces.new((a_[i + 1], a_[i], b_[i], b_[i + 1]))


SHELL = mk('cabin_shell', cabin_shell, [CREAMW])
box('cabin_floor', CX0 - 1.95, CX0 + 1.95, -7, 7, -0.06, 0.0, PLANKD)
box('cabin_aisle', CAB + 0.42, CAB + 1.12, -7, 7, 0.0, 0.012, CARPET)
for side_x in (-1, 1):                                              # overhead bins with gold Christmas tinsel
    bx = CX0 + side_x * 1.45
    box('cabin_bin', bx - 0.5, bx + 0.5, -7, 7, 2.05, 2.5, CREAMW, 0.04)
    box('cabin_binlip', bx - side_x * 0.5 - 0.02, bx - side_x * 0.5 + 0.02, -7, 7, 2.02, 2.08, METALD)
    for j in range(28):
        y = -7 + j * 0.5; sphere('tinsel', 0.04, (bx - side_x * 0.52, y, 2.0 - 0.05 * abs(math.sin(j * 1.57))), RIBBON if j % 3 else RED, 6)
    for j in range(13):
        box('reading_light', bx - side_x * 0.3 - 0.06, bx - side_x * 0.3 + 0.06, -6 + j * 1.1 - 0.06, -6 + j * 1.1 + 0.06, 2.03, 2.05, LAMP if j % 2 else METALD)
CEIL = box('cabin_lightstrip', CX0 - 0.12, CX0 + 0.12, -7, 7, 2.68, 2.7, LAMP)
WINDOW_GLOW = emission_mat('glow_window', (0.55, 0.62, 0.8), 1.2)
WGN = WINDOW_GLOW.node_tree.nodes; WEM = [n for n in WGN if n.type == 'EMISSION'][0]
WIN_TIMES = [8.9, 9.7, 10.2]
for t in [8.0] + WIN_TIMES:
    WEM.inputs[1].default_value = 1.2; WEM.inputs[1].keyframe_insert('default_value', frame=max(1, F(t) - 1))
    if t > 8.0:
        WEM.inputs[1].default_value = 30.0; WEM.inputs[1].keyframe_insert('default_value', frame=F(t))
        WEM.inputs[1].default_value = 1.2; WEM.inputs[1].keyframe_insert('default_value', frame=F(t) + 3)
for j in range(14):                                                 # oval windows with sky behind, half-drawn shades
    y = -6.5 + j
    for wx in (CX0 - 1.98, CX0 + 1.98):
        wo = sphere('cabin_window', 0.2, (wx, y, 1.3), WINDOW_GLOW, 12, (0.05, 0.75, 1.0)); nol(wo)
        box('window_frame', wx - 0.04, wx + 0.04, y - 0.2, y + 0.2, 1.0, 1.06, CREAMW)
        if j % 3 == 1: box('window_shade', wx - 0.03, wx + 0.03, y - 0.17, y + 0.17, 1.35, 1.6, CREAMW)
ROWS = []
for j in range(0, 7):
    y = j * 1.1
    for xs, n in ((CAB - 0.55, 3), (CAB + 1.75, 2)):
        r_, parts = seatrow('cabin_seat', n); r_.location = (xs, y, 0); ROWS.append(r_)
        tray = box('seat_pocket', xs - 0.3 * n + 0.05, xs + 0.3 * n - 0.05, y + 0.32, y + 0.35, 0.45, 0.85, PLANKD)
for k, (x, y) in enumerate(((CAB + 0.05, 0.0), (CAB - 1.15, 2.2), (CAB + 1.45, 3.3), (CAB + 1.45, 2.2))):   # presents on seats
    g = box('cabin_gift', x - 0.15, x + 0.15, y - 0.12, y + 0.12, 0.36, 0.62, GIFT[k % 4], 0.02)
    box('cabin_ribbon', x - 0.155, x + 0.155, y - 0.02, y + 0.02, 0.36, 0.63, RIBBON)
sign = box('exit_sign', CX0 - 0.35, CX0 + 0.35, 6.95, 7.0, 2.25, 2.45, emission_mat('glow_exit', (0.2, 1.0, 0.3), 5))
try:
    tc_ = D.curves.new('salida', 'FONT'); tc_.body = 'SALIDA'; tc_.size = 0.14; tc_.align_x = 'CENTER'; tc_.extrude = 0.005
    so_ = link(D.objects.new('salida_txt', tc_)); tc_.materials.append(M['dark']); so_.location = (CX0, 6.94, 2.3); so_.rotation_euler = (math.pi / 2, 0, math.pi)
except Exception: pass
box('galley_curtain', CX0 - 1.9, CX0 + 1.9, 6.9, 6.95, 0.0, 2.2, stripes('cloth_curtain', (0.1, 0.42, 0.75), (0.08, 0.32, 0.6), 0.2))
FALLGIFTS = []
for k in range(4):                                                  # presents tumbling out of a bin that pops open
    g = box('falling_gift', -0.13, 0.13, -0.1, 0.1, -0.1, 0.1, GIFT[(k + 1) % 4], 0.02); FALLGIFTS.append(g)
    x0, y0 = CX0 - 1.2 + 0.2 * k, 1.6 + 0.4 * k; t0 = 9.75 + 0.08 * k
    for f in range(F(8.0), F(10.45) + 1):
        tt = max(0.0, (f - 1) / FPS - t0); z = 2.2 - 4.9 * tt * tt
        g.location = (x0 + 0.5 * tt, y0, max(0.1, z)); g.rotation_euler = (tt * 7, tt * 5, k); g.keyframe_insert('location', frame=f); g.keyframe_insert('rotation_euler', frame=f)
CABL = [point_light('cabin_lamp', (CX0, y, 2.5), 60, (1.0, 0.9, 0.75), 0.3) for y in (-4, -1, 2, 5)]
for L_ in CABL:
    for f in range(F(8.0), F(10.45) + 1, 2):
        t = (f - 1) / FPS; flick = 1.0 if t < 9.2 else (0.25 if (int(t * 13) % 4 == 0) else 1.0)
        L_.data.energy = 60 * flick; L_.data.keyframe_insert('energy', frame=f)
OUTFLASH = D.lights.new('window_flash', 'AREA'); OF = link(D.objects.new('window_flash', OUTFLASH)); OUTFLASH.size = 6; OUTFLASH.color = (0.7, 0.8, 1.0)
OF.location = (CX0 - 2.6, 0.5, 1.4); OF.rotation_euler = (0, -math.pi / 2, 0)
OUTFLASH.energy = 0; OUTFLASH.keyframe_insert('energy', frame=1)
for t in WIN_TIMES:
    OUTFLASH.energy = 0; OUTFLASH.keyframe_insert('energy', frame=F(t) - 1); OUTFLASH.energy = 2500; OUTFLASH.keyframe_insert('energy', frame=F(t))
    OUTFLASH.energy = 0; OUTFLASH.keyframe_insert('energy', frame=F(t) + 3)

# ================================================================ 5. FLASHBACK: Panguana station, father teaching her (x = FLB)
box('flb_ground', FLB - 40, FLB + 40, -30, 6.0, -0.05, 0.0, toon('leaf_grassflb', (0.45, 0.68, 0.22)))
FLBW = box('flb_river', FLB - 60, FLB + 60, 6.0, 30, -0.35, -0.3, FLBM); nol(FLBW)
box('flb_bank', FLB - 60, FLB + 60, 5.0, 7.0, -0.32, -0.02, SAND)
for x in (FLB - 4.6, FLB - 1.4):                                    # stilt house
    for y in (-4.5, -1.5): cyl('flb_post', 0.1, 2.2, (x, y, 1.1), material=PLANKD, verts=8)
box('flb_floor', FLB - 5.0, FLB - 1.0, -5.0, -1.0, 1.2, 1.35, PLANK)
box('flb_wall', FLB - 5.0, FLB - 4.85, -5.0, -1.0, 1.35, 3.0, PLANK); box('flb_wall', FLB - 5.0, FLB - 1.0, -5.0, -4.85, 1.35, 3.0, PLANK)
me = D.meshes.new('flb_roof'); bm = bmesh.new()
v = [bm.verts.new(q) for q in [(FLB - 5.6, -5.6, 3.0), (FLB - 0.4, -5.6, 3.0), (FLB - 3.0, -5.6, 4.6), (FLB - 5.6, -0.4, 3.0), (FLB - 0.4, -0.4, 3.0), (FLB - 3.0, -0.4, 4.6)]]
bm.faces.new((v[0], v[2], v[5], v[3])); bm.faces.new((v[2], v[1], v[4], v[5])); bm.to_mesh(me); bm.free()
fr_ = link(D.objects.new('flb_roof', me)); me.materials.append(THATCH); fr_.modifiers.new('t', 'SOLIDIFY').thickness = 0.2
for k in range(5): box('flb_step', FLB - 1.0 + 0.0, FLB - 0.4, -2.8, -2.0, 0.25 * k, 0.25 * k + 0.06, PLANK)
box('flb_table', FLB - 3.6, FLB - 2.4, -3.0, -2.4, 1.85, 1.9, PLANK)
for k in range(3): box('flb_book', FLB - 3.5 + k * 0.3, FLB - 3.3 + k * 0.3, -2.9, -2.6, 1.9, 1.95 + 0.02 * k, GIFT[k])
box('flb_dock', FLB - 0.8, FLB + 0.8, 5.0, 9.0, 0.05, 0.15, PLANK)
for y in (6.0, 7.5, 9.0): cyl('flb_dockpost', 0.07, 0.8, (FLB - 0.8, y, -0.2), material=PLANKD, verts=8); cyl('flb_dockpost', 0.07, 0.8, (FLB + 0.8, y, -0.2), material=PLANKD, verts=8)
for k in range(90):
    a = DR.uniform(0, 6.283); r = DR.uniform(9, 38); x, y = FLB + r * math.cos(a), -abs(r * math.sin(a)) - 2 if k % 3 else r * math.sin(a)
    if y > 4.0: continue
    put_inst(DR.choice(MIDT + PALM + KAPOK[:2]), (x, y, 0), DR.uniform(0, 6), DR.uniform(0.7, 1.1))
for k in range(120):
    a = DR.uniform(0, 6.283); r = DR.uniform(2.5, 14); x, y = FLB + r * math.cos(a), r * math.sin(a) * 0.6 - 2
    if y > 4.5 or (abs(x - FLB) < 2.4 and -1 < y < 4.5): continue
    ax_, ay_, bx_, by_ = FLB + 3.4, -3.2, FLB - 0.4, 2.0; dx_, dy_ = bx_ - ax_, by_ - ay_; u_ = max(0, min(1, ((x - ax_) * dx_ + (y - ay_) * dy_) / (dx_ * dx_ + dy_ * dy_)))
    if math.hypot(x - ax_ - u_ * dx_, y - ay_ - u_ * dy_) < 2.6: continue
    o = put_inst(DR.choice(FERN + BUSH + HELI + EAR), (x, y, 0), DR.uniform(0, 6), DR.uniform(0.7, 1.3))
for k in range(30):                                                 # far bank forest
    put_inst(DR.choice(KAPOK + MIDT), (FLB + DR.uniform(-60, 60), DR.uniform(30, 45), 0), DR.uniform(0, 6), DR.uniform(0.8, 1.2))
box('flb_farbank', FLB - 80, FLB + 80, 30, 60, -0.3, 0.0, toon('leaf_grassflb2', (0.35, 0.6, 0.2)))
carpet_mesh('canopy_flb', FLB, 60, 20, 200, 2500, -1.0, 41, avoid_river=False)
flyer('butterfly', MORPHO, M['dark'], 0.22, 12, [(FLB + 1, 1), (FLB - 2, 3)], (1.0, 3.0), (0.8, 2.0), 0.8, 0.9)

# ================================================================ held props: gasoline can (Juliane), paddles (loggers), gift (passenger)
HCAN = box('held_can', -0.13, 0.13, -0.07, 0.07, -0.18, 0.18, CANRED, 0.02)
cyl('held_can_spout', 0.025, 0.16, (0.12, 0, 0.2), (0, 0.8, 0), METALD, 8).parent = HCAN
GASDROP = [sphere('gas_drop', 0.025, (0, 0, -150), flat('gas_liquid', (0.95, 0.85, 0.45), 0.05, 0.3, trans=0.4), 6) for k in range(16)]
