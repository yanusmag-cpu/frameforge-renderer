# Detail pass for the Roman-concrete world (exec'd inside concrete_world.py; shares its globals).
# Ink-outlined 3D cumulus clouds over every open set, a sculpted Vesuvius with forests/vineyards/villas and a
# billowing plume, a real Roman town on the far shore, and dense harbour / beach / underwater / modern clutter.
# Repeated models are linked duplicates (shared meshes) so thousands of details stay cheap to render.
DR = random.Random(77)
VX, VY = -260.0, 330.0


def proto(name, build, mats, hide=True):
    """build a prototype mesh once; inst() it many times. The prototype itself is parked far below."""
    o = mk(name, build, mats); o.location = (0, 0, -500); return o


def put_inst(src, loc, rz=0.0, s=1.0, sz=None):
    o = inst(src, src.name + '_i', loc, (0, 0, rz), (s, s, s if sz is None else sz)); return o


# ---------------------------------------------------------------- materials
CLOUDM = D.materials.new('cloud_white'); CLOUDM.use_nodes = True
_b = CLOUDM.node_tree.nodes['Principled BSDF']; _b.inputs['Base Color'].default_value = (1.0, 0.99, 0.97, 1); _b.inputs['Roughness'].default_value = 0.9
_b.inputs['Emission Color'].default_value = (0.85, 0.88, 1.0, 1); _b.inputs['Emission Strength'].default_value = 0.35
GRASS = toon('leaf_grass', (0.42, 0.62, 0.24)); GRASSD = toon('leaf_dark', (0.22, 0.42, 0.16)); OLIVE = toon('leaf_olive', (0.5, 0.58, 0.36))
VINE = toon('leaf_vine', (0.35, 0.55, 0.18)); TERRA = M['terra_plaster']; CREAM = M['cream_plaster']; OCHRE = M['ochre_plaster']
ROOFT = toon_bands('roof_town', [(-1, (0.82, 0.32, 0.16))] + [(z, (0.66, 0.22, 0.1) if i % 2 else (0.82, 0.32, 0.16)) for i, z in enumerate([j * 0.15 for j in range(1, 200)])], axis=2)
WOODP = M['wood']; WOODD = M['woodd']; ROPE = toon('cloth_rope', (0.6, 0.42, 0.22))
BRONZE = toon('gold_bronze', (0.62, 0.42, 0.18))
WHITEW = toon('cream_wall', (0.97, 0.93, 0.84)); PINKW = toon('rose_wall', (0.95, 0.7, 0.6)); YELW = toon('ochre_wall', (0.98, 0.8, 0.45))

# ---------------------------------------------------------------- 3D cumulus clouds with ink outlines, over every open set
def cloud_b(seed):
    def b(bm):
        rr = random.Random(seed); n = rr.randint(7, 11)
        for i in range(n):
            u = i / (n - 1) - 0.5
            r_ = rr.uniform(2.2, 4.2) * (1.15 - abs(u))
            ellip(bm, Vector((u * 14 + rr.uniform(-1, 1), rr.uniform(-2.5, 2.5), r_ * 0.55 + rr.uniform(0, 1.6))), (r_, r_ * 0.9, r_ * 0.8))
        ellip(bm, Vector((0, 0, 0.6)), (8.5, 4.2, 1.2))                    # flat base
    return b


CLOUDS = [proto('cloud%d' % k, cloud_b(900 + k), [CLOUDM]) for k in range(7)]
for X0, Y0 in ((0, 40), (-35, 0), (CRK, 20), (MOD, 30)):
    for k in range(26):
        a = DR.uniform(0, 2 * math.pi); r = DR.uniform(70, 260)
        o = put_inst(CLOUDS[k % 7], (X0 + r * math.cos(a), Y0 + abs(r * math.sin(a)) + 40, DR.uniform(45, 95)), DR.uniform(0, 3), DR.uniform(1.0, 2.2))
        o.scale.z *= 0.8
        o.keyframe_insert('location', frame=1); o.location.x += 6.0; o.keyframe_insert('location', frame=NF)     # drifting

# ---------------------------------------------------------------- Vesuvius: sculpted, banded, forested, smoking
def volcano_b(bm):
    seg, rings = 72, 40
    rows = []
    for j in range(rings + 1):
        v = j / rings; R_ = 230 * (1 - v) + 30 * v
        z = 115 * (1 - (1 - v) ** 1.6) if v < 0.92 else 115 - (v - 0.92) * 140
        row = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            n = 1 + 0.07 * math.sin(a * 5 + v * 9) + 0.04 * math.sin(a * 13 + v * 21) + 0.03 * math.cos(a * 29)
            gully = 1 - 0.06 * max(0, math.sin(a * 9)) ** 6 * min(1, v * 3)
            row.append(bm.verts.new((R_ * math.cos(a) * n * gully, R_ * math.sin(a) * n * gully, z * (1 + 0.05 * math.sin(a * 7)))))
        rows.append(row)
    for a_, b_ in zip(rows, rows[1:]):
        for i in range(seg): bm.faces.new((a_[i], a_[(i + 1) % seg], b_[(i + 1) % seg], b_[i]))


VMAT = toon_bands('hill_volcano', [(-5, (0.45, 0.62, 0.25)), (35, (0.5, 0.58, 0.3)), (55, (0.62, 0.5, 0.36)), (80, (0.5, 0.42, 0.38)), (100, (0.38, 0.34, 0.33))], axis=2)
VO = mk('vesuvius', volcano_b, [VMAT]); VO.location = (VX, VY, -1); VO.rotation_euler.z = 0.4
nol(lathe('crater_lip', [(30, 112), (36, 116), (28, 114)], M['rock_stone'], 40, (VX, VY, -1)))
PINE = proto('pine', lambda bm: (lathe_bm(bm, [(0.25, 0), (0.18, 5.0)], 8), ellip(bm, Vector((0, 0, 6.2)), (3.2, 3.2, 1.6))), [WOODD, GRASSD])
for p in PINE.data.polygons: p.material_index = 0 if p.index < 8 else 1
CYPR = proto('cypressp', lambda bm: lathe_bm(bm, [(0.001, 0), (0.9, 0.6), (1.1, 4.0), (0.6, 8.5), (0.001, 10.5)], 10), [GRASSD])
OLV = proto('olive', lambda bm: (lathe_bm(bm, [(0.15, 0), (0.12, 1.4)], 6), ellip(bm, Vector((0, 0, 2.0)), (1.5, 1.5, 1.0))), [WOODD, OLIVE])
for p in OLV.data.polygons: p.material_index = 0 if p.index < 6 else 1
for k in range(420):                                     # forests + groves on the lower slopes
    a = DR.uniform(0, 2 * math.pi); v = DR.uniform(0.02, 0.45); R_ = 230 * (1 - v) + 30 * v
    z = 115 * (1 - (1 - v) ** 1.6) - 1
    put_inst([PINE, CYPR, OLV][k % 3], (VX + R_ * math.cos(a + 0.4) * 0.97, VY + R_ * math.sin(a + 0.4) * 0.97, z), DR.uniform(0, 3), DR.uniform(1.6, 3.0))
VROW = proto('vinerow', lambda bm: bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((14, 0.8, 1.0, 1))), [VINE])
for k in range(60):                                      # vineyards in terraces
    a = -1.9 + (k % 12) * 0.05; v = 0.05 + (k // 12) * 0.025; R_ = 230 * (1 - v) + 30 * v; z = 115 * (1 - (1 - v) ** 1.6)
    put_inst(VROW, (VX + R_ * math.cos(a), VY + R_ * math.sin(a), z), a + math.pi / 2, 1.0)
PLUME = []
pm = flat('plume', (0.78, 0.76, 0.76), 0.95, 0.15)
for k in range(34):                                      # big billowing plume, drifting with the wind
    rr = random.Random(400 + k); z = 118 + k * 5.5; sp_ = 6 + k * 0.9
    o = sphere('smoke', rr.uniform(8, 13) + k * 0.35, (VX + rr.uniform(-sp_, sp_) + k * 2.2, VY + rr.uniform(-6, 6), z), pm, 14)
    o.keyframe_insert('location', frame=1); o.location.x += 12 + k * 0.6; o.location.z += 8; o.keyframe_insert('location', frame=NF); PLUME.append(o)

# ---------------------------------------------------------------- the town on the far shore: houses, temples, villas, walls, trees
def house_b(w, d, h, roof_h):
    def b(bm):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, h / 2)) @ Matrix.Diagonal((w, d, h, 1)))
        v = [bm.verts.new(q) for q in [(-w / 2 - 0.3, -d / 2 - 0.3, h), (w / 2 + 0.3, -d / 2 - 0.3, h), (w / 2 + 0.3, d / 2 + 0.3, h), (-w / 2 - 0.3, d / 2 + 0.3, h), (0, 0, h + roof_h)]]
        for i in range(4): bm.faces.new((v[i], v[(i + 1) % 4], v[4]))
        for i in range(int(w / 1.6)):                    # windows + door on the front
            x = -w / 2 + 0.9 + i * 1.6
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x, -d / 2 - 0.02, h * 0.62)) @ Matrix.Diagonal((0.55, 0.06, 0.8, 1)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, -d / 2 - 0.02, 0.9)) @ Matrix.Diagonal((0.9, 0.06, 1.8, 1)))
    return b


HOUSES = []
for k, (w, d, h, m_) in enumerate([(6, 5, 4.5, WHITEW), (5, 4, 6.5, PINKW), (8, 6, 5.0, YELW), (4, 4, 3.5, WHITEW), (7, 5, 8.0, CREAM)]):
    o = proto('townhouse%d' % k, house_b(w, d, h, 1.8), [m_, ROOFT, M['dark']])
    for p in o.data.polygons:
        p.material_index = 0 if p.index < 6 else (1 if p.index < 10 else 2)
    HOUSES.append(o)


def temple_b(bm):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, 0.6)) @ Matrix.Diagonal((16, 10, 1.2, 1)))
    for i in range(8):
        for j in (-1, 1):
            lathe_bm(bm, [(0.5, 1.2), (0.42, 9.0)], 10, 0.0)
            for v in bm.verts[-20:]: v.co.x += -7 + i * 2.0; v.co.y += j * 4.0
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, 9.6)) @ Matrix.Diagonal((16.4, 10.4, 1.2, 1)))
    v = [bm.verts.new(q) for q in [(-8.2, -5.2, 10.2), (8.2, -5.2, 10.2), (0, -5.2, 12.6), (-8.2, 5.2, 10.2), (8.2, 5.2, 10.2), (0, 5.2, 12.6)]]
    bm.faces.new((v[0], v[1], v[2])); bm.faces.new((v[3], v[5], v[4])); bm.faces.new((v[0], v[2], v[5], v[3])); bm.faces.new((v[1], v[4], v[5], v[2]))


TEMPLE = proto('temple', temple_b, [M['marble']])
for k in range(110):                                     # streets of houses climbing the far shore
    row = k // 22; x = -170 + (k % 22) * 9.5 + DR.uniform(-2, 2); y = 150 + row * 11 + DR.uniform(-2, 2)
    put_inst(HOUSES[(k * 7) % 5], (x, y, row * 2.2), DR.choice((0, math.pi / 2, math.pi)) + DR.uniform(-0.1, 0.1), DR.uniform(0.9, 1.25))
    if k % 4 == 0: put_inst(CYPR, (x + 4.5, y + 3, row * 2.2), 0, DR.uniform(0.6, 1.0))
for k, (x, y) in enumerate([(-60, 205), (40, 196), (-130, 188)]):
    put_inst(TEMPLE, (x, y, 10 + k * 1.5), 0.1 * k, 1.0)
nol(box('town_hill', -200, 120, 140, 260, -1, 0.5, GRASS))
for k in range(5): box('town_terrace', -190, 110, 158 + k * 11, 170 + k * 11, 0.4, 2.2 * (k + 1), toon('stone_terrace%d' % k, (0.8, 0.7, 0.55)))
for k in range(60): put_inst(DR.choice((PINE, CYPR, OLV)), (DR.uniform(-200, 120), DR.uniform(205, 250), 12), DR.uniform(0, 3), DR.uniform(1.0, 1.8))
for k in range(26): box('city_wall', -190 + k * 11.5, -180 + k * 11.5, 140, 141.5, 0, 5.5 + 1.2 * (k % 2), M['stone'])
# rolling green hills along the horizon (east + west), dotted with trees and villas
def hills_b(x0, x1, y0, y1, seed):
    def b(bm):
        rr = random.Random(seed); nx, ny = 60, 16
        V = [[bm.verts.new((x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny,
                            max(0, (j / ny) * 38 * (0.6 + 0.4 * math.sin(i * 0.31 + seed)) + 6 * math.sin(i * 0.9 + j * 0.7)))) for i in range(nx + 1)] for j in range(ny + 1)]
        for j in range(ny):
            for i in range(nx): bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
    return b


for x0, x1, y0, y1, sd in ((60, 420, 120, 330, 3), (-520, -300, 80, 300, 9)):
    h_ = mk('hills', hills_b(x0, x1, y0, y1, sd), [GRASS]); nol(h_)
    for k in range(160):
        put_inst(DR.choice((PINE, CYPR, OLV, OLV)), (DR.uniform(x0, x1), DR.uniform(y0 + 20, y1 - 30), DR.uniform(4, 18)), DR.uniform(0, 3), DR.uniform(1.2, 2.2))
    for k in range(10): put_inst(HOUSES[k % 5], (DR.uniform(x0 + 10, x1 - 10), DR.uniform(y0 + 30, y1 - 50), DR.uniform(6, 16)), DR.uniform(0, 3), 1.2)

# ---------------------------------------------------------------- harbour clutter: barrels, crates, rope coils, nets, anchors, lamps, flags, statues
BARREL = proto('barrel', lambda bm: (lathe_bm(bm, [(0.001, 0), (0.28, 0), (0.34, 0.4), (0.28, 0.8), (0.001, 0.8)], 16),
                                    lathe_bm(bm, [(0.35, 0.18), (0.35, 0.24)], 16, 0.0, 1), lathe_bm(bm, [(0.35, 0.56), (0.35, 0.62)], 16, 0.0, 1)), [WOODP, M['iron']])
CRATE = proto('crate', lambda bm: ([bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, 0.35)) @ Matrix.Diagonal((0.7, 0.7, 0.7, 1)))] +
                                    [bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, 0.12 + 0.23 * i)) @ Matrix.Diagonal((0.74, 0.74, 0.05, 1))) for i in range(3)]), [WOODP])
COIL = proto('ropecoil', lambda bm: [lathe_bm(bm, [(0.3 - 0.0 * i, 0.03 * i), (0.3, 0.03 * i + 0.03)], 14) for i in range(5)], [ROPE])
SACK = proto('sack', lambda bm: ellip(bm, Vector((0, 0, 0.3)), (0.28, 0.22, 0.32)), [ROPE])
ANCH = proto('anchor', lambda bm: (bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((0.12, 0.12, 1.4, 1))),
                                   bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, -0.6)) @ Matrix.Diagonal((1.0, 0.12, 0.14, 1))),
                                   bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, 0.55)) @ Matrix.Diagonal((0.7, 0.15, 0.12, 1)))), [M['iron']])
LAMPP = proto('lamppost', lambda bm: (lathe_bm(bm, [(0.08, 0), (0.06, 3.0)], 8), lathe_bm(bm, [(0.001, 2.95), (0.22, 3.0), (0.25, 3.3), (0.12, 3.45), (0.001, 3.5)], 10, 0.0, 1)), [M['iron'], BRONZE])
FISHB = proto('fishbasket', lambda bm: (lathe_bm(bm, [(0.001, 0), (0.32, 0), (0.38, 0.3), (0.001, 0.3)], 14), ellip(bm, Vector((0.05, 0, 0.3)), (0.2, 0.07, 0.05)), ellip(bm, Vector((-0.1, 0.06, 0.31)), (0.18, 0.06, 0.05))), [WOODP, M['iron']])
OARS = proto('oarstack', lambda bm: [bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, -0.2 + 0.1 * i, 0.06 + 0.02 * (i % 2))) @ Matrix.Rotation(0.05 * i, 4, 'Z') @ Matrix.Diagonal((3.0, 0.07, 0.05, 1))) for i in range(5)], [WOODP])
for k in range(36):                                      # along both edges of the pier
    s_ = (-1) ** k; y = 1.5 + k * 1.05
    if 31.5 < y < 36.5 and s_ < 0: continue              # keep the ash station clear
    obj = [BARREL, CRATE, COIL, SACK, FISHB, BARREL, COIL][k % 7]
    put_inst(obj, (s_ * DR.uniform(2.2, 2.6), y + DR.uniform(-0.2, 0.2), PZ + 0.05), DR.uniform(0, 3), DR.uniform(0.85, 1.1))
for k in range(5): put_inst(CRATE, (1.9 + 0.75 * (k % 2), 8.0 + 0.8 * (k // 2), PZ + 0.05 + 0.7 * (k == 4)), 0.1 * k, 1.0)
for k in range(4): put_inst(OARS, (2.1, 26.0 + k * 0.5, PZ + 0.05 + 0.1 * k), 1.57, 1.0)
for y in (6.0, 15.0, 24.0, 33.0):
    for s_ in (-1, 1):
        put_inst(LAMPP, (s_ * 2.8, y, PZ), 0, 1.0)
        sphere('lamp_glow', 0.12, (s_ * 2.8, y, PZ + 3.2), GLOWW, 8)
put_inst(ANCH, (-2.3, 37.2, PZ + 0.75), 0.3, 1.0); put_inst(ANCH, (2.3, 3.5, PZ + 0.75), -0.4, 1.0)
for k in range(30):                                      # quay: rows of goods, carts, stalls
    x = -16 + k * 1.3; obj = [BARREL, CRATE, SACK, SACK, BARREL, FISHB][k % 6]
    put_inst(obj, (x, -1.2 - 0.6 * (k % 3), PZ + 0.05), DR.uniform(0, 3), DR.uniform(0.9, 1.15))
for k in range(40): amphora(-16 + (k % 20) * 0.45, -5.4 - 0.5 * (k // 20), PZ + 0.05, 0.9, k * 0.3)
def cart_b(bm):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, 0.8)) @ Matrix.Diagonal((1.4, 2.2, 0.15, 1)))
    for s_ in (-1, 1):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((s_ * 0.7, 0, 1.05)) @ Matrix.Diagonal((0.06, 2.2, 0.4, 1)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((s_ * 0.8, 0, 0.5)) @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Diagonal((1.0, 1.0, 0.08, 1)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 2.2, 0.75)) @ Matrix.Diagonal((0.08, 2.0, 0.08, 1)))
CART = proto('cart', cart_b, [WOODP])
put_inst(CART, (12.0, -3.0, PZ + 0.05), 0.3); put_inst(CART, (-12.0, -7.5, PZ + 0.05), -0.2)
for k in range(4): put_inst(BARREL, (12.0 + 0.4 * (k % 2) - 0.2, -3.0 + 0.4 * (k // 2) - 0.2, PZ + 0.95), 0, 0.7)
for k, x in enumerate((-9.0, 6.0, 20.0)):                # market stalls with striped awnings on the quay
    box('stall', x - 1.2, x + 1.2, -7.4, -6.4, PZ, PZ + 0.9, WOODP)
    for j in range(8): sphere('produce', 0.11, (x - 0.9 + 0.26 * j, -6.9, PZ + 1.0), M[['fruit_red', 'fruit_or', 'fruit_gr', 'pom'][(j + k) % 4]], 8)
    me = D.meshes.new('awn'); bm = bmesh.new(); v = [bm.verts.new(q) for q in [(x - 1.5, -6.0, PZ + 2.4), (x + 1.5, -6.0, PZ + 2.4), (x + 1.5, -7.9, PZ + 2.0), (x - 1.5, -7.9, PZ + 2.0)]]
    bm.faces.new(v); bm.to_mesh(me); bm.free(); ao = link(D.objects.new('awning', me)); me.materials.append(AWN[k % 3]); ao.modifiers.new('t', 'SOLIDIFY').thickness = 0.03
    for a_, b_ in ((-1.4, -6.1), (1.4, -6.1), (-1.4, -7.8), (1.4, -7.8)): cyl('stall_pole', 0.04, 2.3, (x + a_, b_, PZ + 1.15), material=WOODD, verts=6)
for k, (x, y) in enumerate([(-15.5, -2.0), (24.0, -2.0)]):  # statue of Neptune on plinths + fountain
    box('plinth', x - 0.8, x + 0.8, y - 0.8, y + 0.8, PZ, PZ + 1.6, M['marble'], 0.05)
    sphere('statue_body', 0.5, (x, y, PZ + 2.6), BRONZE, 14, (0.6, 0.45, 1.6)); sphere('statue_head', 0.32, (x, y, PZ + 3.7), BRONZE, 12)
    cyl('trident', 0.04, 3.0, (x + 0.5, y, PZ + 3.2), material=BRONZE, verts=6)
    for j in (-1, 0, 1): cyl('trident_tine', 0.03, 0.5, (x + 0.5 + 0.12 * j, y, PZ + 4.9), material=BRONZE, verts=6)
lathe('fountain', [(0.001, 0), (1.5, 0.0), (1.5, 0.5), (1.3, 0.5), (1.3, 0.15), (0.001, 0.15)], M['marble'], 28, (4.0, -5.5, PZ))
cyl('fountain_w', 1.32, 0.02, (4.0, -5.5, PZ + 0.42), material=WATER, verts=24)
for k in range(10):                                      # flags flapping along the quay + on the pier head
    x = -15 + k * 4.0 if k < 8 else (-3.6 if k == 8 else 3.6); y = 0.6 if k < 8 else END_Y - 1.0
    cyl('flagpole', 0.05, 5.0, (x, y, PZ + 2.5), material=WOODD, verts=6)
    me = D.meshes.new('flag'); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=8, y_segments=4, size=0.5); bm.to_mesh(me); bm.free()
    fo = link(D.objects.new('flag', me)); me.materials.append([M['cloth_crimson'], M['cloth_yel'], M['cloth_purple']][k % 3])
    fo.location = (x + 0.75, y, PZ + 4.3); fo.rotation_euler = (math.pi / 2, 0, 0); fo.scale = (1.5, 0.9, 1)
    fw = fo.modifiers.new('flap', 'WAVE'); fw.height = 0.12; fw.width = 0.5; fw.speed = 0.15; fw.use_y = False
    fo.modifiers.new('t', 'SOLIDIFY').thickness = 0.02
# ---------------------------------------------------------------- water life: rowing boats, fishing boats, buoys, floating barrels, foam
def rowboat_b(bm):
    rows = []
    for j in range(9):
        v = j / 8; yy = (v - 0.5) * 4.2; w = 0.75 * (1 - (2 * v - 1) ** 4) ** 0.6 + 0.04
        rows.append([bm.verts.new((u * w, yy, -0.45 + 0.45 * abs(u) ** 2 + 0.25 * (2 * v - 1) ** 6)) for u in [-1 + 2 * i / 6 for i in range(7)]])
    for a_, b_ in zip(rows, rows[1:]):
        for i in range(6): bm.faces.new((a_[i], a_[i + 1], b_[i + 1], b_[i]))
    for k in range(2): bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, -0.6 + 1.2 * k, -0.15)) @ Matrix.Diagonal((1.3, 0.25, 0.05, 1)))
BOAT = proto('rowboat', rowboat_b, [toon('wood_boat', (0.55, 0.3, 0.15))])
BOAT.modifiers.new('t', 'SOLIDIFY').thickness = 0.05
for k in range(9):                                       # boats crossing / bobbing in the harbour
    rr = random.Random(1600 + k); x0 = rr.uniform(-30, 30); y0 = rr.uniform(10, 70)
    if abs(x0) < 5: x0 += 10 * (1 if x0 >= 0 else -1)
    o = put_inst(BOAT, (x0, y0, 0.15), rr.uniform(0, 3), 1.0)
    for f_ in range(1, NF + 1, 20):
        o.location = (x0 + (0.04 * f_ if k % 2 else 0.0), y0 + (0.02 * f_ if k % 3 == 0 else 0.0), 0.12 + 0.07 * math.sin(f_ * 0.12 + k))
        o.rotation_euler.y = 0.05 * math.sin(f_ * 0.1 + k); o.keyframe_insert('location', frame=f_); o.keyframe_insert('rotation_euler', frame=f_)
    for s_ in (-1, 1): cyl('boat_oar', 0.025, 2.4, (x0 + s_ * 1.0, y0, 0.05), (0, s_ * 1.2, 0), WOODP, 6).parent = o
BUOY = proto('buoy', lambda bm: (ellip(bm, Vector((0, 0, 0)), (0.35, 0.35, 0.3)), lathe_bm(bm, [(0.05, 0.25), (0.05, 1.0)], 6, 0.0, 1)), [M['cloth_red'], WOODD])
for k in range(14):
    rr = random.Random(1700 + k); x0, y0 = rr.uniform(-25, 25), rr.uniform(5, 65)
    if abs(x0) < 4.5: continue
    o = put_inst(BUOY if k % 2 else BARREL, (x0, y0, 0.05), 0, 1.0 if k % 2 else 0.8)
    for f_ in range(1, NF + 1, 15):
        o.location.z = 0.0 + 0.1 * math.sin(f_ * 0.2 + k); o.rotation_euler = (0.1 * math.sin(f_ * 0.17 + k), 0.1 * math.cos(f_ * 0.13 + k), 0)
        o.keyframe_insert('location', frame=f_); o.keyframe_insert('rotation_euler', frame=f_)
for k in range(5): galley(DR.choice((-1, 1)) * DR.uniform(14, 40), DR.uniform(30, 90), DR.uniform(0, 3), 20 + k)
FOAMP = proto('foampatch', lambda bm: [ellip(bm, Vector((i * 0.7 - 1.4, random.Random(i).uniform(-0.4, 0.4), 0)), (0.6, 0.3, 0.04)) for i in range(5)], [FOAM])
for k in range(40):
    put_inst(FOAMP, (DR.choice((-1, 1)) * DR.uniform(3.2, 4.5), DR.uniform(0, 44), 0.12), DR.uniform(0, 3), DR.uniform(0.6, 1.2))
for k in range(30): put_inst(FOAMP, (bx + DR.uniform(-3.2, 3.2), by + DR.choice((-1, 1)) * DR.uniform(2.6, 3.2), 0.12), DR.uniform(0, 3), 0.6)

# ---------------------------------------------------------------- the beach: huts, nets on poles, pulled-up boats, shells, crabs, driftwood
for k in range(6):
    x = -56 + k * 7.0; y = -9.5
    box('hut', x - 1.6, x + 1.6, y - 1.4, y + 1.4, 0.2, 2.4, toon('wood_hut%d' % k, (0.66, 0.46, 0.28)))
    lathe('hut_thatch', [(2.4, 2.3), (0.001, 4.0)], toon('cloth_thatch', (0.85, 0.7, 0.35)), 12, (x, y, 0))
    box('hut_door', x - 0.4, x + 0.4, y - 1.43, y - 1.39, 0.2, 1.8, M['dark'])
for k in range(4):                                       # nets drying on pole frames
    x = -50 + k * 5.5
    for s_ in (-1, 1): cyl('net_pole', 0.05, 2.4, (x + s_ * 1.2, -6.5, 1.4), material=WOODD, verts=6)
    nm = D.materials.new('net%d' % k); nm.use_nodes = True; nnt = nm.node_tree; nb = nnt.nodes['Principled BSDF']
    ck = node(nnt, 'ShaderNodeTexBrick'); ck.inputs['Scale'].default_value = 18.0; ck.inputs['Mortar Size'].default_value = 0.08
    ck.inputs['Color1'].default_value = (0, 0, 0, 1); ck.inputs['Color2'].default_value = (0, 0, 0, 1); ck.inputs['Mortar'].default_value = (1, 1, 1, 1)
    tcn = node(nnt, 'ShaderNodeTexCoord'); nnt.links.new(tcn.outputs['UV'], ck.inputs['Vector'])
    nnt.links.new(ck.outputs['Color'], nb.inputs['Alpha']); nb.inputs['Base Color'].default_value = (0.55, 0.42, 0.25, 1)
    me = D.meshes.new('net'); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=6, y_segments=6, size=1.2, calc_uvs=True); bm.to_mesh(me); bm.free()
    no = link(D.objects.new('fishnet', me)); me.materials.append(nm); no.location = (x, -6.5, 1.6); no.rotation_euler = (math.pi / 2, 0, 0); nol(no)
    nw = no.modifiers.new('sag', 'WAVE'); nw.height = 0.08; nw.width = 0.8; nw.speed = 0.05
for k in range(3): put_inst(BOAT, (-57 + k * 4, -3.0 + 0.5 * k, 0.6), 0.4 + k * 0.3, 1.0).rotation_euler.y = 0.25
for k in range(60):
    x, y = DR.uniform(-58, -22), DR.uniform(-7, 0.5); z = 0.55 - (y + 6) / 10
    if k % 3 == 0: sphere('shell', 0.06, (x, y, z), M['cloth_cream'], 6, (1, 0.8, 0.4))
    elif k % 3 == 1: sphere('pebble', DR.uniform(0.05, 0.12), (x, y, z), M['stoned'], 6, (1, 1, 0.6))
    else: cyl('driftwood', 0.05, DR.uniform(0.6, 1.6), (x, y, z + 0.04), (math.pi / 2, 0, DR.uniform(0, 3)), WOODD, 6)
CRABS = []
for k in range(4):
    cr_ = sphere('crab', 0.12, (0, 0, 0), M['cloth_red'], 10, (1.4, 1, 0.5))
    for s_ in (-1, 1): sphere('crab_claw', 0.05, (s_ * 0.18, -0.12, 0.02), M['cloth_red'], 6).parent = cr_
    x0, y0 = -40 + k * 3.5, -2.0 - k * 0.6
    for f_ in range(1, NF + 1, 6):
        cr_.location = (x0 + 0.6 * math.sin(f_ * 0.08 + k), y0, 0.55 - (y0 + 6) / 10 + 0.06); cr_.keyframe_insert('location', frame=f_)
    CRABS.append(cr_)
for k in range(8): put_inst(PINE, (-58 + k * 4.5, -14 - (k % 2) * 3, 0.5), DR.uniform(0, 3), DR.uniform(0.8, 1.2))

# ---------------------------------------------------------------- underwater life: corals, starfish, urchins, an amphora wreck, bubbles, fish school
for k in range(40):
    rr = random.Random(2000 + k); x, y = UND + rr.uniform(-14, 14), rr.uniform(-4, 20)
    kind = k % 4
    if kind == 0: lathe('coral', [(0.001, 0), (0.25, 0.1), (0.5, 0.6), (0.2, 1.0), (0.001, 1.1)], M[rr.choice(['cloth_red', 'cloth_purple', 'cloth_yel'])], 10, (x, y, -6.0))
    elif kind == 1: sphere('urchin', 0.18, (x, y, -5.9), M['dark'], 8)
    elif kind == 2:
        for j in range(5): cyl('star_arm', 0.06, 0.4, (x + 0.15 * math.cos(j * 1.256), y + 0.15 * math.sin(j * 1.256), -5.95), (math.pi / 2, 0, j * 1.256 + math.pi / 2), M['fruit_or'], 6, r2=0.02)
    else: sphere('sponge', 0.3, (x, y, -5.8), M['cloth_yel'], 8, (1, 1, 0.7))
for k in range(10): amphora(UND - 8 + k * 0.9, 12 + (k % 3) * 0.7, -5.9, 1.2, k * 0.7, True)
box('wreck_keel', UND - 9, UND + 1, 13.2, 13.6, -6.0, -5.6, WOODD)
for k in range(6): cyl('wreck_rib', 0.08, 2.4, (UND - 8 + k * 1.6, 13.4, -5.0), (0, 0.9 * (1 if k % 2 else -1), 0), WOODD, 6)
BUB = [sphere('bubble', 0.05 + 0.02 * (k % 3), (0, 0, -150), flat('bubble', (0.9, 1.0, 1.0), 0.05, 0.5, trans=0.8), 8) for k in range(24)]
for i, bl in enumerate(BUB):
    rr = random.Random(2100 + i); x0, y0 = UND + rr.uniform(-4, 4), rr.uniform(-2, 6)
    for f_ in range(F(T['except'][0]) - 1, F(T['except'][1]) + 2, 2):
        u = ((f_ / 30.0) * 0.6 + i / 24) % 1.0
        bl.location = (x0 + 0.2 * math.sin(f_ * 0.3 + i), y0, -6 + 12 * u); bl.keyframe_insert('location', frame=f_)
FSCH = proto('fishs', lambda bm: (ellip(bm, Vector((0, 0, 0)), (0.22, 0.07, 0.1)), ellip(bm, Vector((-0.24, 0, 0)), (0.06, 0.02, 0.09))), [toon('cloth_fishsilver', (0.7, 0.78, 0.85))])
for k in range(40):
    o = put_inst(FSCH, (0, 0, -150), 0, 1.0)
    rr = random.Random(2200 + k); off = Vector((rr.uniform(-1.5, 1.5), rr.uniform(-1, 1), rr.uniform(-1, 1)))
    for f_ in range(F(T['except'][0]) - 2, F(T['except'][1]) + 3, 3):
        a = f_ * 0.03; c_ = Vector((UND - 4 + 3 * math.cos(a), 6 + 3 * math.sin(a), -2.5))
        o.location = c_ + off; o.rotation_euler.z = a + math.pi / 2; o.keyframe_insert('location', frame=f_); o.keyframe_insert('rotation_euler', frame=f_)

# ---------------------------------------------------------------- crack macro: moss, barnacles, a curious crab, the harbour behind
for k in range(14):
    rr = random.Random(2300 + k)
    sphere('moss', rr.uniform(0.08, 0.18), (CRK + rr.uniform(-1.7, 1.7), -0.62, rr.uniform(0.05, 0.4)), GRASSD, 8, (1.4, 0.3, 0.8))
    sphere('barnacle', 0.04, (CRK + rr.uniform(-1.7, 1.7), -0.62, rr.uniform(0.1, 0.8)), M['cloth_cream'], 6, (1, 0.5, 1))
crb = sphere('crab_macro', 0.18, (0, 0, 0), M['cloth_red'], 12, (1.4, 1, 0.5))
for f_ in range(F(T['cracks'][0]) - 1, F(T['cracks'][1]) + 2, 3):
    crb.location = (CRK - 2.4 + 0.05 * (f_ - F(T['cracks'][0])), -0.9, 0.1); crb.keyframe_insert('location', frame=f_)
galley(CRK + 18, 60, 0.7, 40); galley(CRK - 25, 80, 2.2, 41)
for k in range(30): put_inst(HOUSES[k % 5], (CRK - 90 + k * 6.5, 150 + (k % 3) * 9, (k % 3) * 2), DR.uniform(0, 3), 1.1)
for k in range(30): put_inst(DR.choice((PINE, CYPR, OLV)), (CRK - 90 + k * 6.2, 175 + DR.uniform(0, 20), 4), DR.uniform(0, 3), 1.5)
nol(box('crk_hill', CRK - 120, CRK + 120, 140, 260, -1, 6.0, GRASS))

# ---------------------------------------------------------------- modern harbour: lamp posts, railings, bins, containers, crane, signs, boats
for k in range(8):
    x = MOD - 26 + k * 7.0
    cyl('mod_lamp', 0.07, 5.0, (x, -0.8, 3.7), material=M['iron'], verts=8)
    box('mod_lamphead', x - 0.5, x + 0.1, -0.95, -0.65, 6.1, 6.25, M['iron'])
    box('mod_rail', x - 3.5, x + 3.5, -0.3, -0.25, 2.1, 2.15, M['iron'])
    for j in range(6): cyl('mod_rail_post', 0.03, 0.9, (x - 3.0 + j * 1.2, -0.28, 1.65), material=M['iron'], verts=6)
for k in range(9):
    x = MOD - 22 + (k % 3) * 6.3; z = 1.2 + (k // 3) * 2.6
    box('container', x - 3.0, x + 3.0, -18, -15.6, z, z + 2.5, toon('container%d' % k, [(0.75, 0.2, 0.15), (0.15, 0.4, 0.75), (0.2, 0.6, 0.35), (0.9, 0.6, 0.1)][k % 4]), 0.04)
for j in range(3): box('crane_leg', MOD + 18 + 4 * j - 0.3, MOD + 18 + 4 * j + 0.3, -14.3, -13.7, 1.2, 22, toon('cloth_crane', (0.95, 0.55, 0.1)))
box('crane_boom', MOD + 10, MOD + 30, -14.5, -13.5, 22, 23, toon('cloth_crane2', (0.95, 0.55, 0.1)))
for k in range(4): box('mod_bin', MOD - 9 + k * 1.2, MOD - 8.4 + k * 1.2, -4.5, -3.9, 1.2, 2.2, toon('bin%d' % k, (0.2, 0.5, 0.3)))
box('mod_tape', MOD - 2.6, MOD + 2.6, -0.6, -0.55, 1.9, 2.0, stripes('tape', (1.0, 0.8, 0.05), (0.08, 0.08, 0.08), 0.3))
galley(MOD + 30, 40, 1.0, 50)
for k in range(5): put_inst(BOAT, (MOD - 20 + k * 6, 14 + (k % 2) * 4, 0.12), DR.uniform(0, 3), 1.0)
for k in range(40): put_inst(HOUSES[k % 5], (MOD - 120 + k * 6.5, 150 + (k % 4) * 9, (k % 4) * 2), DR.uniform(0, 3), 1.1)
nol(box('mod_hill', MOD - 150, MOD + 150, 140, 260, -1, 6.0, GRASS))
for k in range(40): put_inst(DR.choice((PINE, CYPR, OLV)), (MOD - 130 + k * 6.5, 185 + DR.uniform(0, 30), 6), DR.uniform(0, 3), 1.6)
