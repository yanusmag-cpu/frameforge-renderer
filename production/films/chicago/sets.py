# Chicago 1861 sets (exec'd inside core_world; shares its globals).
CR = random.Random(1861)
from mathutils import Euler

# ================================================================ materials
def mudmat(name):
    m = D.materials.new(name); m.use_nodes = True; nt_ = m.node_tree; b = nt_.nodes['Principled BSDF']
    g = node(nt_, 'ShaderNodeNewGeometry')
    n1 = node(nt_, 'ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 0.6; n1.inputs['Detail'].default_value = 6.0; nt_.links.new(g.outputs['Position'], n1.inputs['Vector'])
    n2 = node(nt_, 'ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 7.0; n2.inputs['Detail'].default_value = 8.0; nt_.links.new(g.outputs['Position'], n2.inputs['Vector'])
    cr = node(nt_, 'ShaderNodeValToRGB'); nt_.links.new(n1.outputs['Fac'], cr.inputs[0])
    cr.color_ramp.elements[0].position = 0.4; cr.color_ramp.elements[0].color = (0.3, 0.2, 0.1, 1)
    cr.color_ramp.elements[1].position = 0.62; cr.color_ramp.elements[1].color = (0.5, 0.36, 0.2, 1)
    mx = node(nt_, 'ShaderNodeMix', data_type='RGBA', blend_type='OVERLAY'); mx.inputs['Factor'].default_value = 0.4
    nt_.links.new(cr.outputs[0], mx.inputs['A']); nt_.links.new(n2.outputs['Color'], mx.inputs['B']); nt_.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    rg = node(nt_, 'ShaderNodeMapRange'); rg.inputs['To Min'].default_value = 0.08; rg.inputs['To Max'].default_value = 0.7
    nt_.links.new(n1.outputs['Fac'], rg.inputs['Value']); nt_.links.new(rg.outputs[0], b.inputs['Roughness'])
    b.inputs['Emission Color'].default_value = (0.4, 0.28, 0.15, 1); b.inputs['Emission Strength'].default_value = 0.1
    bp = node(nt_, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.5; nt_.links.new(n2.outputs['Fac'], bp.inputs['Height']); nt_.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


MUDM = mudmat('mud_street')
PUDDLE = flat('water_puddle', (0.22, 0.17, 0.11), 0.03, 0.0)
PLANKS = stripes('wood_planks', (0.62, 0.45, 0.28), (0.48, 0.33, 0.2), 0.22)
PLANKG = stripes('wood_planks_grey', (0.6, 0.56, 0.5), (0.46, 0.42, 0.37), 0.2)
BRICKR = brickmat('brick_red', (0.7, 0.3, 0.2), (0.86, 0.82, 0.74), 3.0, 0.5)
BRICKY = brickmat('brick_cream', (0.92, 0.82, 0.58), (0.96, 0.92, 0.84), 3.0, 0.5)
BRICKB = brickmat('brick_brown', (0.55, 0.32, 0.22), (0.8, 0.76, 0.7), 3.0, 0.5)
STONEW = brickmat('stone_lime', (0.9, 0.86, 0.76), (0.7, 0.66, 0.58), 1.0, 0.55)
SIDING = [stripes('siding_%d' % k, c, tuple(x * 0.84 for x in c), 0.16) for k, c in enumerate(
    [(0.9, 0.86, 0.74), (0.62, 0.36, 0.26), (0.5, 0.6, 0.66), (0.86, 0.74, 0.46), (0.55, 0.62, 0.45), (0.75, 0.68, 0.6)])]
ROOFS = [toon('roof_slate', (0.32, 0.34, 0.4)), toon('roof_tin', (0.5, 0.52, 0.55)), toon('roof_shingle', (0.45, 0.28, 0.2)), toon('roof_tar', (0.22, 0.2, 0.2))]
TRIMW = toon('paint_trim', (0.97, 0.96, 0.92)); TRIMG = toon('paint_green', (0.15, 0.35, 0.25)); TRIMD = toon('paint_dark', (0.2, 0.15, 0.12))
GLASS = toon('glass_window', (0.45, 0.62, 0.78)); GLASSW = emission_mat('glow_window', (1.0, 0.78, 0.45), 3.0)
AWNC = [stripes('awn_%d' % k, a, b_, 0.3) for k, (a, b_) in enumerate([((0.85, 0.15, 0.12), (0.97, 0.94, 0.86)), ((0.15, 0.4, 0.25), (0.97, 0.94, 0.86)),
                                                                         ((0.2, 0.3, 0.7), (0.97, 0.94, 0.86)), ((0.85, 0.6, 0.15), (0.5, 0.25, 0.12))])]
SIGNC = [toon('sign_%d' % k, c) for k, c in enumerate([(0.15, 0.3, 0.2), (0.5, 0.12, 0.1), (0.1, 0.15, 0.35), (0.12, 0.1, 0.08), (0.85, 0.7, 0.3)])]
GOLDL = toon('gold_letters', (1.0, 0.85, 0.35)); WHITEL = toon('paint_letters', (0.98, 0.97, 0.92))
REED = toon('leaf_reed', (0.55, 0.58, 0.25)); REEDT = toon('wood_cattail', (0.4, 0.22, 0.1)); MARSHG = grassmat('grass_marsh')
LAKEM = watermat('water_lake', (0.02, 0.25, 0.45), (0.15, 0.55, 0.7), 0.5); RIVERM = watermat('water_river', (0.12, 0.25, 0.22), (0.3, 0.42, 0.3), 0.8)
HORSEC = [toon('horse_bay', (0.45, 0.25, 0.12)), toon('horse_black', (0.12, 0.1, 0.1)), toon('horse_grey', (0.75, 0.74, 0.72)), toon('horse_chest', (0.62, 0.35, 0.15))]
LEATHER = toon('leather', (0.25, 0.14, 0.08)); PIGM = toon('pig_pink', (0.95, 0.66, 0.62)); SAILM = toon('cloth_sail', (0.96, 0.94, 0.86))
CASTI = toon('metal_castiron', (0.2, 0.2, 0.22)); SCREW = stripes('metal_screw', (0.55, 0.55, 0.58), (0.3, 0.3, 0.33), 0.04)
TIMBER = stripes('wood_timber', (0.55, 0.38, 0.22), (0.45, 0.3, 0.17), 0.35)
LANTM = emission_mat('glow_lantern', (1.0, 0.7, 0.35), 12)
FLAGUS = stripes('flag_stripes', (0.85, 0.12, 0.15), (0.98, 0.96, 0.92), 0.12)
CLOTHW = toon('cloth_table', (0.98, 0.97, 0.94)); CHINA = toon('china_white', (0.98, 0.98, 1.0)); SILVER = toon('metal_silver', (0.8, 0.82, 0.86))
WALLPD = stripes('wallpaper_dining', (0.62, 0.15, 0.18), (0.75, 0.25, 0.25), 0.15); WAINS = stripes('wood_wainscot', (0.4, 0.22, 0.12), (0.32, 0.17, 0.09), 0.3)
CARPETD = carpet('carpet_dining', (0.15, 0.3, 0.2), (0.1, 0.22, 0.15), (0.85, 0.7, 0.3)); FLOORW = stripes('wood_floor', (0.55, 0.35, 0.18), (0.45, 0.28, 0.14), 0.18)
DRAPE = toon('cloth_drape', (0.55, 0.1, 0.15)); PANEL = stripes('wood_panel', (0.45, 0.26, 0.13), (0.38, 0.21, 0.1), 0.6)
CANDLE = emission_mat('glow_candle', (1.0, 0.75, 0.4), 14); BRASS = toon('metal_brass', (0.9, 0.7, 0.3)); GREENB = toon('cloth_baize', (0.15, 0.4, 0.22))
SKYBK = None


def text_obj(name, s, loc, size, mat, rot=(math.pi / 2, 0, 0), extrude=0.03, align='CENTER'):
    cu = D.curves.new(name, 'FONT'); cu.body = s; cu.size = size; cu.extrude = extrude; cu.align_x = align; cu.align_y = 'CENTER'
    try: cu.font = D.fonts.load(os.path.join(COMMON, 'fonts', 'Poppins-Bold.ttf'), check_existing=True)
    except Exception: pass
    o = link(D.objects.new(name, cu)); o.location = loc; o.rotation_euler = rot; cu.materials.append(mat); return o


def bx(bm, x0, x1, y0, y1, z0, z1, mi=0): boxv(bm, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z0, z1, mi)


def cylb(bm, c, r, h, seg=10, mi=0, r2=None):
    before = set(bm.faces)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h, matrix=Matrix.Translation((c[0], c[1], c[2] + h / 2)))
    for f_ in set(bm.faces) - before: f_.material_index = mi


def ringb(bm, c, R_, r, rot, mi=0, seg=20, sseg=6):
    before = set(bm.faces)
    m_ = Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4()
    vs = []
    for i in range(seg):
        a = 2 * math.pi * i / seg; ring = []
        for j in range(sseg):
            b_ = 2 * math.pi * j / sseg; p = Vector(((R_ + r * math.cos(b_)) * math.cos(a), (R_ + r * math.cos(b_)) * math.sin(a), r * math.sin(b_)))
            ring.append(bm.verts.new(m_ @ p))
        vs.append(ring)
    for i in range(seg):
        for j in range(sseg): bm.faces.new((vs[i][j], vs[(i + 1) % seg][j], vs[(i + 1) % seg][(j + 1) % sseg], vs[i][(j + 1) % sseg])).material_index = mi


# ================================================================ building generators (front faces -y, origin at front-centre on the ground)
def shopblock(seed, w, d, fl, brick):
    """1850s commercial block: shopfront with big windows + awning, upper windows with stone lintels, bracketed cornice.
    mats: 0 wall 1 trim stone 2 glass 3 dark wood 4 awning 5 roof 6 sign"""
    rr = random.Random(seed); fh = 3.6; H = fl * fh + 0.6
    def b(bm):
        bx(bm, -w / 2, w / 2, 0, d, 0, H, 0)
        bx(bm, -w / 2 - 0.05, w / 2 + 0.05, -0.12, 0.02, 0, 3.6, 3)                      # cast-iron/wood shopfront frame
        for i in range(3):
            x = -w / 2 + w * (i + 0.5) / 3
            if i == 1: bx(bm, x - 0.6, x + 0.6, -0.16, -0.1, 0.0, 2.7, 3); continue    # door
            bx(bm, x - w / 7, x + w / 7, -0.16, -0.1, 0.7, 3.0, 2)
            bx(bm, x - w / 7 - 0.05, x + w / 7 + 0.05, -0.3, -0.1, 0.55, 0.7, 3)        # sill
        bx(bm, -w / 2, w / 2, -0.25, 0.0, 3.3, 3.75, 6)                                 # sign board
        if rr.random() < 0.7:                                                            # striped awning on iron rods
            v = [bm.verts.new(q) for q in [(-w / 2 + 0.2, 0.0, 3.25), (w / 2 - 0.2, 0.0, 3.25), (w / 2 - 0.2, -2.0, 2.55), (-w / 2 + 0.2, -2.0, 2.55)]]
            bm.faces.new(v).material_index = 4
            bx(bm, -w / 2 + 0.2, w / 2 - 0.2, -2.05, -1.95, 2.25, 2.56, 4)
        nw = max(2, int(w / 2.2))
        for z in range(1, fl):
            for i in range(nw):
                x = -w / 2 + w * (i + 0.5) / nw; zz = z * fh + 0.9
                bx(bm, x - 0.45, x + 0.45, -0.07, 0.0, zz, zz + 1.8, 2)
                bx(bm, x - 0.6, x + 0.6, -0.16, 0.0, zz + 1.8, zz + 2.1, 1)              # lintel
                bx(bm, x - 0.55, x + 0.55, -0.18, 0.0, zz - 0.15, zz, 1)                 # sill
            bx(bm, -w / 2 - 0.05, w / 2 + 0.05, -0.08, 0.0, z * fh - 0.1, z * fh + 0.05, 1)
        bx(bm, -w / 2 - 0.25, w / 2 + 0.25, -0.55, d, H - 0.25, H + 0.25, 3)              # cornice
        for i in range(int(w / 1.2) + 1): bx(bm, -w / 2 + i * w / int(w / 1.2) - 0.1, -w / 2 + i * w / int(w / 1.2) + 0.1, -0.5, 0.0, H - 0.75, H - 0.25, 3)  # brackets
        bx(bm, -w / 2, w / 2, 0, d, H + 0.25, H + 0.35, 5)
        if rr.random() < 0.5: bx(bm, w * 0.2, w * 0.2 + 0.8, d * 0.6, d * 0.6 + 0.8, H, H + 1.8, 0)   # chimney
    return b


def framehouse(seed, w, d, st):
    """wooden balloon-frame house / false-front store. mats: 0 siding 1 roof 2 trim 3 glass 4 dark 5 sign"""
    rr = random.Random(seed); H = st * 3.1; rh = rr.uniform(1.8, 2.8); false_front = rr.random() < 0.4
    def b(bm):
        bx(bm, -w / 2, w / 2, 0, d, 0, H, 0)
        r = [bm.verts.new(q) for q in [(-w / 2 - 0.4, -0.3, H), (w / 2 + 0.4, -0.3, H), (0, -0.3, H + rh), (-w / 2 - 0.4, d + 0.3, H), (w / 2 + 0.4, d + 0.3, H), (0, d + 0.3, H + rh)]]
        bm.faces.new([r[i] for i in (0, 2, 5, 3)]).material_index = 1; bm.faces.new([r[i] for i in (2, 1, 4, 5)]).material_index = 1
        bm.faces.new([bm.verts.new(q) for q in [(-w / 2, 0, H), (w / 2, 0, H), (0, 0, H + rh - 0.05)]]).material_index = 0
        bm.faces.new([bm.verts.new(q) for q in [(w / 2, d, H), (-w / 2, d, H), (0, d, H + rh - 0.05)]]).material_index = 0
        if false_front:
            bx(bm, -w / 2, w / 2, -0.15, 0.05, H, H + rh + 0.6, 0); bx(bm, -w / 2 - 0.1, w / 2 + 0.1, -0.3, 0.05, H + rh + 0.6, H + rh + 0.8, 2)
            bx(bm, -w / 2 + 0.3, w / 2 - 0.3, -0.22, -0.15, H + 0.3, H + rh, 5)
        for z in range(st):
            for i in range(2):
                x = -w / 2 + w * (i + 0.5) / 2; zz = z * 3.1 + 0.9
                if z == 0 and i == 0: bx(bm, x - 0.5, x + 0.5, -0.08, 0.0, 0.0, 2.3, 4); continue
                bx(bm, x - 0.5, x + 0.5, -0.08, 0.0, zz - 0.1, zz + 1.6, 2); bx(bm, x - 0.4, x + 0.4, -0.1, -0.05, zz, zz + 1.5, 3)
        bx(bm, -w / 2 - 0.08, -w / 2 + 0.08, -0.08, d + 0.08, 0, H, 2); bx(bm, w / 2 - 0.08, w / 2 + 0.08, -0.08, d + 0.08, 0, H, 2)   # corner boards
        bx(bm, rr.uniform(-w / 3, w / 3) - 0.3, rr.uniform(-w / 3, w / 3) + 0.3, d * 0.5, d * 0.5 + 0.6, H, H + rh + 0.9, 4)
    return b


def church_c(bm):
    bx(bm, -6, 6, 0, 24, 0, 11, 0)
    r = [bm.verts.new(q) for q in [(-6.6, -0.4, 11), (6.6, -0.4, 11), (0, -0.4, 17), (-6.6, 24.4, 11), (6.6, 24.4, 11), (0, 24.4, 17)]]
    bm.faces.new([r[i] for i in (0, 2, 5, 3)]).material_index = 1; bm.faces.new([r[i] for i in (2, 1, 4, 5)]).material_index = 1
    bm.faces.new([bm.verts.new(q) for q in [(-6, 0, 11), (6, 0, 11), (0, 0, 16.9)]]).material_index = 0
    bx(bm, -3, 3, -6, 0, 0, 22, 0)                                                         # tower
    for s in (-1, 1): bx(bm, s * 3.02 - 0.05, s * 3.02 + 0.05, -4.5, -1.5, 15, 19, 2)
    bx(bm, -1.4, 1.4, -6.06, -6.0, 15, 19, 2); bx(bm, -1.2, 1.2, -6.06, -6.0, 0, 4.2, 3)
    before = set(bm.faces); bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=3.6, radius2=0.01, depth=16, matrix=Matrix.Translation((0, -3, 30)))
    for f_ in set(bm.faces) - before: f_.material_index = 1
    bx(bm, -0.08, 0.08, -3.08, -2.92, 38, 40.5, 2); bx(bm, -0.8, 0.8, -3.08, -2.92, 39.4, 39.6, 2)
    for i in range(6):
        for s in (-1, 1): bx(bm, s * 6.02 - 0.06, s * 6.02 + 0.06, 2 + i * 3.6, 3.8 + i * 3.6, 3, 8.5, 2)


def courthouse(bm):
    bx(bm, -18, 18, 0, 26, 0, 14, 0); bx(bm, -18.4, 18.4, -0.4, 26.4, 14, 15, 1)
    for i in range(8): cylb(bm, (-10.5 + i * 3, -3.2, 2.0), 0.55, 10.5, 12, 1)            # portico columns
    bx(bm, -12, 12, -4.4, 0, 0, 2.0, 1); bx(bm, -12.5, 12.5, -4.6, 0, 12.5, 14.0, 1)
    bm.faces.new([bm.verts.new(q) for q in [(-12.5, -4.6, 14), (12.5, -4.6, 14), (0, -4.6, 18)]]).material_index = 1
    cylb(bm, (0, 13, 15), 6.0, 5.0, 24, 0); cylb(bm, (0, 13, 20), 6.4, 0.5, 24, 1)
    before = set(bm.faces); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=6.0, matrix=Matrix.Translation((0, 13, 20.5)) @ Matrix.Diagonal((1, 1, 0.9, 1)))
    for f_ in set(bm.faces) - before:
        if f_.calc_center_median().z < 20.4: bm.faces.remove(f_) if False else None
        f_.material_index = 4
    cylb(bm, (0, 13, 25.8), 1.0, 2.5, 12, 1); cylb(bm, (0, 13, 28.3), 1.2, 0.8, 12, 4, 0.1)
    for z in (4, 8.8):
        for i in range(11):
            x = -15 + i * 3
            bx(bm, x - 0.6, x + 0.6, -0.07, 0, z, z + 2.8, 2)


def elevator(bm):                                         # wooden grain elevator on the river bank
    bx(bm, -9, 9, 0, 16, 0, 28, 0)
    r = [bm.verts.new(q) for q in [(-9.4, -0.4, 28), (9.4, -0.4, 28), (0, -0.4, 33), (-9.4, 16.4, 28), (9.4, 16.4, 28), (0, 16.4, 33)]]
    bm.faces.new([r[i] for i in (0, 2, 5, 3)]).material_index = 1; bm.faces.new([r[i] for i in (2, 1, 4, 5)]).material_index = 1
    bx(bm, -3, 3, 4, 10, 28, 38, 0); bx(bm, -3.3, 3.3, 3.7, 10.3, 38, 38.6, 1)
    for z in range(6):
        for i in range(5): bx(bm, -7 + i * 3.5 - 0.4, -7 + i * 3.5 + 0.4, -0.06, 0, 3 + z * 4.2, 4.4 + z * 4.2, 2)
    bx(bm, -2, 2, -0.08, 0, 0, 4.5, 3)
    for k in range(3):                                   # loading spouts out over the river
        x = -6 + k * 6; v1 = Vector((x, 0, 20)); v2 = Vector((x, -8, 6))
        trunk(bm, v1, v2, 0.35, 0.3, 6, 3, 2)


# --- props
def horse_b(bm):
    """stylised draft horse standing facing +x; hooves at z=0. mats: 0 coat 1 mane/tail/hooves 2 harness"""
    ellip(bm, Vector((0, 0, 1.45)), (0.95, 0.42, 0.45))                                   # barrel
    ellip(bm, Vector((0.85, 0, 1.6)), (0.42, 0.38, 0.42)); ellip(bm, Vector((-0.8, 0, 1.55)), (0.4, 0.4, 0.42))
    trunk(bm, Vector((0.95, 0, 1.6)), Vector((1.45, 0, 2.35)), 0.3, 0.2, 8, 0, 2)          # neck
    ellip(bm, Vector((1.62, 0, 2.3)), (0.36, 0.17, 0.2), (0, -0.7, 0))                     # head
    ellip(bm, Vector((1.82, 0, 2.06)), (0.16, 0.14, 0.13))                                 # muzzle
    for s in (-1, 1):
        before = set(bm.faces); bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.07, radius2=0.01, depth=0.22, matrix=Matrix.Translation((1.48, s * 0.09, 2.55)))
        for x, (a, b_) in ((0.7, (0.12, 0.09)), (-0.75, (0.14, 0.1))):
            trunk(bm, Vector((x, s * 0.22, 1.25)), Vector((x + 0.05, s * 0.22, 0.55)), a, b_, 8, 0, 2)
            trunk(bm, Vector((x + 0.05, s * 0.22, 0.55)), Vector((x + 0.02, s * 0.22, 0.12)), b_, 0.08, 8, 0, 1)
            cylb(bm, (x + 0.03, s * 0.22, 0.0), 0.13, 0.14, 8, 1)                           # feathered hooves
    for k in range(6): ellip(bm, Vector((1.0 + k * 0.1, 0, 2.0 + k * 0.08)), (0.1, 0.06, 0.18), (0, -0.6, 0))  # mane
    before = set(bm.faces); trunk(bm, Vector((-1.25, 0, 1.6)), Vector((-1.45, 0, 0.8)), 0.12, 0.05, 6, 1, 2)
    ringb(bm, (0.95, 0, 1.75), 0.38, 0.06, (0, 1.2, 0), 2)                                 # collar
    bx(bm, -0.2, 0.2, -0.46, 0.46, 1.4, 1.95, 2)                                           # saddle pad


def wheel(bm, c, R_, mi=0, axis='y'):
    rot = (math.pi / 2, 0, 0) if axis == 'y' else (0, math.pi / 2, 0)
    ringb(bm, c, R_, 0.045, rot, mi, 24, 5)
    for k in range(10):
        a = k * math.pi / 5; d = Vector((math.cos(a), 0, math.sin(a))) if axis == 'y' else Vector((0, math.cos(a), math.sin(a)))
        trunk(bm, Vector(c), Vector(c) + d * R_, 0.025, 0.02, 4, mi, 1)
    cylb(bm, (c[0], c[1] - 0.08, c[2] - 0.0), 0.0, 0.0, 4, mi) if False else None


def wagon_b(bm):
    """farm wagon facing +x. mats: 0 wood 1 dark/iron 2 load cloth"""
    bx(bm, -1.6, 1.6, -0.7, 0.7, 0.75, 0.85, 0)
    for s in (-1, 1): bx(bm, -1.6, 1.6, s * 0.7 - 0.04, s * 0.7 + 0.04, 0.85, 1.35, 0)
    bx(bm, -1.64, -1.56, -0.7, 0.7, 0.85, 1.35, 0); bx(bm, 1.56, 1.64, -0.7, 0.7, 0.85, 1.35, 0)
    for x, R_ in ((-1.1, 0.62), (1.1, 0.48)):
        for s in (-1, 1): wheel(bm, (x, s * 0.82, R_), R_, 1)
        bx(bm, x - 0.05, x + 0.05, -0.85, 0.85, 0.42, 0.5, 1)
    bx(bm, 1.6, 3.4, -0.04, 0.04, 0.5, 0.58, 0)                                           # tongue
    for k in range(4): ellm(bm, Vector((-1.0 + k * 0.6, 0, 1.4)), (0.35, 0.55, 0.3), mi=2)


def carriage_b(bm):
    """closed carriage (brougham) facing +x. mats: 0 body paint 1 dark/iron 2 trim 3 glass"""
    bx(bm, -1.0, 0.8, -0.65, 0.65, 0.9, 2.2, 0); bx(bm, -1.05, 0.85, -0.7, 0.7, 2.2, 2.35, 1)
    bx(bm, 0.8, 1.6, -0.6, 0.6, 0.9, 1.3, 0); bx(bm, 1.3, 1.7, -0.6, 0.6, 1.3, 1.7, 1)    # driver's box
    for s in (-1, 1): bx(bm, -0.4, 0.3, s * 0.66 - 0.02, s * 0.66 + 0.02, 1.4, 2.0, 3); bx(bm, -0.95, -0.55, s * 0.66 - 0.02, s * 0.66 + 0.02, 1.0, 2.0, 2)
    for x, R_ in ((-0.75, 0.7), (1.15, 0.5)):
        for s in (-1, 1): wheel(bm, (x, s * 0.8, R_), R_, 1)
    bx(bm, 1.6, 3.4, -0.04, 0.04, 0.55, 0.62, 1)
    for s in (-1, 1): cylb(bm, (0.85, s * 0.68, 1.9), 0.07, 0.25, 8, 2)                    # carriage lamps


def pig_b(bm):
    ellip(bm, Vector((0, 0, 0.42)), (0.48, 0.28, 0.27)); ellip(bm, Vector((0.48, 0, 0.5)), (0.2, 0.19, 0.19))
    cylb(bm, (0.64, 0, 0.42), 0.09, 0.07, 10, 0)
    for s in (-1, 1):
        for x in (0.28, -0.28): cylb(bm, (x, s * 0.14, 0.0), 0.05, 0.22, 6, 0)
        before = set(bm.faces); bmesh.ops.create_cone(bm, cap_ends=True, segments=3, radius1=0.08, radius2=0.01, depth=0.14, matrix=Matrix.Translation((0.45, s * 0.12, 0.72)))
    trunk(bm, Vector((-0.48, 0, 0.5)), Vector((-0.6, 0, 0.62)), 0.03, 0.02, 4, 0, 1)


def barrel_c(bm):
    lathe_bm(bm, [(0.001, 0.0), (0.28, 0.0), (0.33, 0.2), (0.35, 0.45), (0.33, 0.7), (0.28, 0.9), (0.001, 0.9)], 14, 0, 0)
    for z in (0.12, 0.78): lathe_bm(bm, [(0.31, z), (0.33, z + 0.05)], 14, 0, 1)


def crate_b(bm):
    bx(bm, -0.4, 0.4, -0.4, 0.4, 0, 0.8, 0)
    for z in (0.02, 0.7): bx(bm, -0.42, 0.42, -0.42, 0.42, z, z + 0.08, 1)


def lamp_b(bm):
    cylb(bm, (0, 0, 0), 0.13, 0.5, 8, 0); cylb(bm, (0, 0, 0.5), 0.06, 3.0, 8, 0)
    bx(bm, -0.42, 0.42, -0.03, 0.03, 3.35, 3.4, 0)
    bx(bm, -0.17, 0.17, -0.17, 0.17, 3.5, 4.0, 1); before = set(bm.faces)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.28, radius2=0.02, depth=0.3, matrix=Matrix.Translation((0, 0, 4.15)) @ Matrix.Rotation(0.785, 4, 'Z'))
    for f_ in set(bm.faces) - before: f_.material_index = 0


def pole_b(bm):
    trunk(bm, Vector((0, 0, -0.3)), Vector((0, 0, 8.5)), 0.13, 0.1, 8, 0, 2)
    bx(bm, -1.0, 1.0, -0.06, 0.06, 7.8, 7.95, 0)
    for x in (-0.8, -0.3, 0.3, 0.8): cylb(bm, (x, 0, 7.95), 0.05, 0.14, 6, 1)


def hitch_b(bm):
    for x in (-0.8, 0.8): bx(bm, x - 0.06, x + 0.06, -0.06, 0.06, 0, 1.0, 0)
    bx(bm, -0.9, 0.9, -0.05, 0.05, 0.92, 1.02, 0)


def reed_b(seed):
    def b(bm):
        rr = random.Random(seed)
        for k in range(16):
            a = rr.uniform(0, 6.28); d = rr.uniform(0, 0.8); h = rr.uniform(1.0, 2.0)
            p = Vector((math.cos(a) * d, math.sin(a) * d, 0)); tip = p + Vector((rr.uniform(-0.3, 0.3), rr.uniform(-0.3, 0.3), h))
            trunk(bm, p, tip, 0.025, 0.006, 4, 0, 1)
            if k % 3 == 0: ellm(bm, p + (tip - p) * 0.8, (0.05, 0.05, 0.16), mi=1)
            if k % 4 == 0:
                for f_ in list(bm.faces)[-80:]:
                    if f_.material_index == 0 and (f_.calc_center_median() - (p + (tip - p) * 0.8)).length < 0.2: f_.material_index = 1
    return b


def schooner_b(bm):
    """two-masted lake schooner, bow +x. mats: 0 hull 1 deck/wood 2 sail 3 dark"""
    prof = [(-8, 0.0), (-7.5, 1.6), (6, 1.6), (9, 0.0)]
    for z0, z1, sc in ((-1.0, 1.4, 1.0),):
        vs = []
        for x, hw in [(-8, 1.6), (-6, 2.0), (0, 2.2), (5, 2.0), (8.5, 0.9), (9.5, 0.1)]:
            vs.append([bm.verts.new((x, -hw, z1)), bm.verts.new((x, -hw * 0.6, z0)), bm.verts.new((x, hw * 0.6, z0)), bm.verts.new((x, hw, z1))])
        for a, b_ in zip(vs, vs[1:]):
            for i in range(3): bm.faces.new((a[i], b_[i], b_[i + 1], a[i + 1]))
        bm.faces.new(list(reversed(vs[0])))
        top = [v[0] for v in vs] + [v[3] for v in reversed(vs)]
        f_ = bm.faces.new(top); f_.material_index = 1
    for x, h in ((3.0, 16), (-3.0, 15)):
        cylb(bm, (x, 0, 1.4), 0.14, h, 8, 1)
        bm.faces.new([bm.verts.new(q) for q in [(x - 0.3, 0.05, 3.0), (x - 0.3, 0.05, h - 1.0), (x - 5.6, 0.05, 2.6)]]).material_index = 2
        bm.faces.new([bm.verts.new(q) for q in [(x - 0.3, -0.05, 3.0), (x - 5.6, -0.05, 2.6), (x - 0.3, -0.05, h - 1.0)]]).material_index = 2
    bm.faces.new([bm.verts.new(q) for q in [(3.2, 0.03, 13.0), (9.5, 0.03, 1.8), (3.2, 0.03, 2.4)]]).material_index = 2
    bm.faces.new([bm.verts.new(q) for q in [(3.2, -0.03, 13.0), (3.2, -0.03, 2.4), (9.5, -0.03, 1.8)]]).material_index = 2
    bx(bm, -6.5, -4.0, -1.0, 1.0, 1.4, 2.6, 3)


def jack_b(bm):
    """jackscrew: cast-iron bell base, threaded screw, capstan head with bar holes. mats: 0 iron 1 screw 2 timber cap"""
    lathe_bm(bm, [(0.001, 0.0), (0.22, 0.0), (0.2, 0.05), (0.12, 0.35), (0.08, 0.42), (0.001, 0.42)], 12, 0, 0)
    cylb(bm, (0, 0, 0.42), 0.055, 0.6, 10, 1)
    cylb(bm, (0, 0, 1.0), 0.1, 0.16, 10, 0)
    for a in (0, 1.5708): bx(bm, -0.16 * math.cos(a) - 0.02, 0.16 * math.cos(a) + 0.02, -0.16 * math.sin(a) - 0.02, 0.16 * math.sin(a) + 0.02, 1.04, 1.12, 0)
    bx(bm, -0.18, 0.18, -0.18, 0.18, 1.16, 1.24, 2)


def crib_b(bm):                                            # timber cribbing stack
    for k in range(6):
        if k % 2: bx(bm, -0.5, 0.5, -0.4, -0.22, k * 0.18, k * 0.18 + 0.18, 0); bx(bm, -0.5, 0.5, 0.22, 0.4, k * 0.18, k * 0.18 + 0.18, 0)
        else: bx(bm, -0.4, -0.22, -0.5, 0.5, k * 0.18, k * 0.18 + 0.18, 0); bx(bm, 0.22, 0.4, -0.5, 0.5, k * 0.18, k * 0.18 + 0.18, 0)


def chair_b(bm):
    bx(bm, -0.22, 0.22, -0.22, 0.22, 0.45, 0.5, 0)
    for x in (-0.19, 0.19):
        for y in (-0.19, 0.19): bx(bm, x - 0.025, x + 0.025, y - 0.025, y + 0.025, 0, 0.45, 0)
    for x in (-0.19, 0.19): bx(bm, x - 0.025, x + 0.025, 0.17, 0.22, 0.5, 1.05, 0)
    bx(bm, -0.2, 0.2, 0.17, 0.22, 0.75, 1.02, 1)


def table_b(bm):
    """round dining table with a floor-length white cloth, plates, cups, candelabra. mats 0 cloth 1 china 2 silver 3 candle 4 flowers"""
    lathe_bm(bm, [(0.001, 0.76), (0.62, 0.76), (0.64, 0.74), (0.7, 0.3), (0.74, 0.0), (0.001, 0.0)], 24, 0, 0)
    for k in range(4):
        a = k * math.pi / 2 + 0.4; x, y = math.cos(a) * 0.45, math.sin(a) * 0.45
        lathe_bm(bm, [(0.001, 0.765), (0.13, 0.765), (0.14, 0.78), (0.001, 0.78)], 14, 0, 1) if False else None
        cylb(bm, (x, y, 0.765), 0.13, 0.015, 14, 1); cylb(bm, (x * 0.85, y * 0.85, 0.78), 0.045, 0.06, 10, 1)
    cylb(bm, (0, 0, 0.765), 0.06, 0.05, 8, 2); cylb(bm, (0, 0, 0.8), 0.015, 0.35, 6, 2)
    bx(bm, -0.2, 0.2, -0.01, 0.01, 1.1, 1.13, 2)
    for x in (-0.2, 0.0, 0.2): cylb(bm, (x, 0, 1.13), 0.015, 0.12, 6, 3)
    for k in range(5): ellm(bm, Vector((0.12 * math.cos(k * 1.25), 0.12 * math.sin(k * 1.25), 0.86)), (0.06, 0.06, 0.05), mi=4)


def chandelier_b(bm):
    """brass gasolier/candle chandelier hanging from z=0 down. mats 0 brass 1 candle glow"""
    cylb(bm, (0, 0, -1.0), 0.02, 1.0, 6, 0); lathe_bm(bm, [(0.001, -1.0), (0.15, -1.05), (0.08, -1.25), (0.001, -1.3)], 12, 0, 0)
    ringb(bm, (0, 0, -1.15), 0.55, 0.025, (0, 0, 0), 0, 24, 5); ringb(bm, (0, 0, -0.85), 0.32, 0.02, (0, 0, 0), 0, 20, 5)
    for k in range(10):
        a = k * math.pi / 5; x, y = math.cos(a) * 0.55, math.sin(a) * 0.55
        cylb(bm, (x, y, -1.15), 0.04, 0.03, 8, 0); cylb(bm, (x, y, -1.12), 0.018, 0.12, 6, 1)
        ellm(bm, Vector((x, y, -0.97)), (0.03, 0.03, 0.05), mi=1)
        for f_ in list(bm.faces)[-80:]:
            if (f_.calc_center_median() - Vector((x, y, -0.97))).length < 0.06: f_.material_index = 1


def palm_b(bm):
    lathe_bm(bm, [(0.001, 0), (0.22, 0.0), (0.28, 0.5), (0.001, 0.5)], 12, 0, 1)
    for k in range(9):
        a = k * 0.7; d = Vector((math.cos(a), math.sin(a), 0))
        p0 = Vector((0, 0, 0.5)); p1 = p0 + d * 0.5 + Vector((0, 0, 0.8)); p2 = p0 + d * 1.0 + Vector((0, 0, 0.6))
        trunk(bm, p0, p1, 0.02, 0.015, 4, 0, 1); trunk(bm, p1, p2, 0.015, 0.01, 4, 0, 1)
        ellm(bm, p1 + (p2 - p1) * 0.5, (0.35, 0.12, 0.03), (0, -0.3, a), mi=0)
        for f_ in list(bm.faces)[-80:]:
            if (f_.calc_center_median() - (p1 + (p2 - p1) * 0.5)).length < 0.4: f_.material_index = 0


HORSES = [proto('horse_%d' % k, horse_b, [HORSEC[k], toon('horse_mane%d' % k, (0.08, 0.06, 0.05) if k != 2 else (0.9, 0.9, 0.88)), LEATHER]) for k in range(4)]
WAGON = proto('wagon', wagon_b, [M['wood'], CASTI, toon('cloth_tarp', (0.85, 0.8, 0.65))])
CARRIAGES = [proto('carriage_%d' % k, carriage_b, [toon('paint_carriage%d' % k, c), CASTI, BRASS, GLASS]) for k, c in enumerate([(0.1, 0.12, 0.25), (0.3, 0.06, 0.08), (0.08, 0.2, 0.12)])]
PIG = proto('pig', pig_b, [PIGM, M['dark']])
BARREL = proto('barrel_w', barrel_c, [M['wood'], CASTI]); CRATE = proto('crate', crate_b, [PLANKG, M['woodd']])
LAMP = proto('gaslamp', lamp_b, [CASTI, toon('glass_lamp', (1.0, 0.95, 0.8))]); POLE = proto('telegraph', pole_b, [M['woodd'], toon('glass_insul', (0.4, 0.7, 0.6))])
HITCH = proto('hitchrail', hitch_b, [M['woodd']])
REEDS = [proto('reeds_%d' % k, reed_b(600 + k), [REED, REEDT]) for k in range(4)]
SCHOONER = proto('schooner', schooner_b, [toon('paint_hull', (0.15, 0.15, 0.18)), M['wood'], SAILM, M['woodd']])
JACK = proto('jackscrew', jack_b, [CASTI, SCREW, TIMBER]); CRIB = proto('cribbing', crib_b, [TIMBER])
CHAIR = proto('chair_bent', chair_b, [M['woodd'], toon('cloth_seat', (0.6, 0.12, 0.15))])
TABLE = proto('table_dining', table_b, [CLOTHW, CHINA, SILVER, CANDLE, BLOOM[0]])
CHAND = proto('chandelier', chandelier_b, [BRASS, CANDLE]); PALM = proto('palm_pot', palm_b, [LEAF[1], toon('china_pot', (0.75, 0.45, 0.3))])
SHOPS = [proto('shop_%d' % k, shopblock(7000 + k, CR.uniform(7, 10), 14, CR.randint(3, 5), 0),
               [[BRICKR, BRICKY, BRICKB][k % 3], STONEW, GLASS, TRIMD, AWNC[k % 4], ROOFS[3], SIGNC[k % 5]]) for k in range(9)]
FRAMES = [proto('frame_%d' % k, framehouse(7100 + k, CR.uniform(5.5, 7.5), 9, CR.randint(1, 2)), [SIDING[k % 6], ROOFS[k % 3], TRIMW, GLASS, TRIMD, SIGNC[k % 5]]) for k in range(10)]
CHURCHP = proto('church_brick', church_c, [BRICKY, ROOFS[0], STONEW, TRIMD])
CHURCHW = proto('church_wood', church_c, [SIDING[0], ROOFS[2], TRIMW, TRIMD])
COURT = proto('courthouse', courthouse, [BRICKY, STONEW, GLASS, TRIMD, toon('metal_dome', (0.45, 0.6, 0.55))])
ELEV = proto('grain_elevator', elevator, [SIDING[1], ROOFS[1], TRIMW, M['woodd']])

# ================================================================ 1. THE CITY (x = 0): ground, mud streets, river, lake, marsh
STREETS_X = [-600, -500, -400, -300, -200, -100, 0, 100, 200, 300]
STREETS_Y = [-600, -500, -400, -300, -200, -100, 0, 100]
RIVER_Y = (140.0, 175.0)
LAKE_X = 420.0
DIRT = surface('dirt_city', (0.6, 0.48, 0.32), (0.42, 0.32, 0.2), 0.8)
ground = grid_mesh('city_ground', -900, LAKE_X, -900, 900, 20, lambda x, y: -0.02 if not (RIVER_Y[0] - 6 < y < RIVER_Y[1] + 6) else -2.5, DIRT)
marsh = grid_mesh('marsh_far', -2600, LAKE_X + 10, -2600, 2600, 80, lambda x, y: 0.4 * math.sin(x / 90.0) * math.cos(y / 70.0) - (0.0 if max(abs(x), abs(y)) < 880 else 0.25), MARSHG)
marsh.location.z = -0.08
lake = box('lake_water', LAKE_X - 6, 6000, -6000, 6000, -0.6, -0.5, LAKEM); nol(lake)
river = box('river_water', -2600, LAKE_X + 2, RIVER_Y[0], RIVER_Y[1], -0.9, -0.8, RIVERM); nol(river)
for s, y in ((-1, RIVER_Y[0]), (1, RIVER_Y[1])):                     # timber dock walls along the river
    box('river_dock', -900, LAKE_X, y - 0.4 if s < 0 else y, y if s < 0 else y + 0.4, -1.2, 0.3, TIMBER)
box('lake_beach', LAKE_X - 6, LAKE_X + 14, -6000, 6000, -0.62, -0.2, toon('sand_beach', (0.86, 0.78, 0.6)))
for (x0, x1) in ((LAKE_X, LAKE_X + 160),):                             # harbour piers + lighthouse at the river mouth
    box('pier', x0, x1, RIVER_Y[0] - 6, RIVER_Y[0] - 1, -0.6, 0.6, TIMBER); box('pier', x0, x1, RIVER_Y[1] + 1, RIVER_Y[1] + 6, -0.6, 0.6, TIMBER)
cyl('lighthouse', 2.2, 16, (LAKE_X + 158, RIVER_Y[1] + 3.5, 8.6), material=TRIMW, verts=16, r2=1.6); cyl('lighthouse_top', 2.0, 2.0, (LAKE_X + 158, RIVER_Y[1] + 3.5, 17.5), material=CASTI, verts=16)
sphere('lighthouse_glow', 1.2, (LAKE_X + 158, RIVER_Y[1] + 3.5, 17.6), emission_mat('glow_light', (1.0, 0.9, 0.6), 6), 12)


def on_street(x, y, pad=0.0):
    for sx in STREETS_X:
        if abs(x - sx) < 10 + pad: return True
    for sy in STREETS_Y:
        if abs(y - sy) < 10 + pad: return True
    return False


def REJECT(x, y):
    if RIVER_Y[0] - 8 < y < RIVER_Y[1] + 8 or x > LAKE_X - 10: return True
    if on_street(x, y, 3.0): return True
    if -70 < x < 80 and -40 < y < 60: return True                     # hand-built hero blocks
    return False


# mud streets: displaced ribbons with ruts + glossy puddles, plank sidewalks raised on posts
def mud_street(x0, y0, x1, y1, w=10.0):
    horiz = abs(y1 - y0) < 1e-3
    L = abs(x1 - x0) if horiz else abs(y1 - y0)
    def h(u, v):
        rut = -0.1 * math.exp(-((abs(v) - 2.2) / 0.35) ** 2)
        return 0.14 + rut + 0.06 * math.sin(u * 0.9) * math.cos(v * 1.7) + 0.04 * math.sin(u * 2.3 + v)
    me = D.meshes.new('mudstreet'); bm = bmesh.new(); nu, nv = int(L / 1.0), 14; vs = []
    for i in range(nu + 1):
        for j in range(nv + 1):
            u = i * L / nu; v = -w + 2 * w * j / nv
            p = (min(x0, x1) + u, y0 + v) if horiz else (x0 + v, min(y0, y1) + u)
            vs.append(bm.verts.new((p[0], p[1], h(u, v))))
    for i in range(nu):
        for j in range(nv):
            a = i * (nv + 1) + j; bm.faces.new((vs[a], vs[a + nv + 1], vs[a + nv + 2], vs[a + 1]))
    bm.to_mesh(me); bm.free(); o = link(D.objects.new('mudstreet', me)); me.materials.append(MUDM)
    for p in me.polygons: p.use_smooth = True
    for k in range(int(L / 9)):                                     # puddles
        u = CR.uniform(0, L); v = CR.uniform(-w * 0.7, w * 0.7); r_ = CR.uniform(0.5, 1.4)
        p = (min(x0, x1) + u, y0 + v) if horiz else (x0 + v, min(y0, y1) + u)
        pd = cyl('puddle', r_, 0.02, (p[0], p[1], 0.17), material=PUDDLE, verts=16); pd.scale = (1.0, CR.uniform(0.5, 1.0), 1.0); pd.rotation_euler.z = CR.uniform(0, 3); nol(pd)
    return o


def boardwalk(x0, x1, y0, y1, z=WALK, posts=True):
    box('boardwalk', x0, x1, y0, y1, z - 0.08, z, PLANKS)
    if posts:
        horiz = (x1 - x0) > (y1 - y0)
        n = int(((x1 - x0) if horiz else (y1 - y0)) / 2.0)
        for i in range(n + 1):
            for e in ((y0 + 0.1, y1 - 0.1) if horiz else (x0 + 0.1, x1 - 0.1)):
                px, py = (x0 + (x1 - x0) * i / n, e) if horiz else (e, y0 + (y1 - y0) * i / n)
                box('boardwalk_post', px - 0.1, px + 0.1, py - 0.1, py + 0.1, -0.3, z - 0.08, M['woodd'])
        if horiz: box('boardwalk_curb', x0, x1, min(abs(y0), abs(y1)) * (1 if y0 > 0 else -1) - 0.12, min(abs(y0), abs(y1)) * (1 if y0 > 0 else -1) + 0.12, -0.1, z - 0.08, TIMBER)


for sy in STREETS_Y: mud_street(-900, sy, LAKE_X - 12, sy)
for sx in STREETS_X: mud_street(sx, -900, sx, RIVER_Y[0] - 8)
for sx in STREETS_X: mud_street(sx, RIVER_Y[1] + 8, sx, 900)
# Lake Street hero blocks: boardwalks both sides (at slightly different heights, as they really were - with steps)
for (x0, x1, z) in ((-70, -1.2, WALK), (1.2, 80, WALK)):
    boardwalk(x0, x1, 10.0, 13.0, z); boardwalk(x0, x1, -13.0, -10.0, z)
for x in (-34.0, 60.0):                                                    # step-downs where the sidewalk height changes
    for k in range(3): box('walk_step', x - 0.5, x + 0.5, -13 + 0.0, -10.0, WALK - 0.2 * (k + 1) - 0.06, WALK - 0.2 * (k + 1), PLANKS).location.x += k * 1.0
boardwalk(-13.0, -10.0, -70, -13.2, WALK); boardwalk(10.0, 13.0, -70, -13.2, WALK); boardwalk(-13.0, -10.0, 13.2, 60, WALK); boardwalk(10.0, 13.0, 13.2, 60, WALK)
for (x0, x1) in ((-10, 10),):                                              # plank crossings over the mud
    box('crossing', x0, x1, 9.4, 10.0, 0.0, 0.25, PLANKG); box('crossing', -0.6, 0.6, -10, 10, 0.02, 0.2, PLANKG)

# ================================================================ the Tremont House (north side of Lake St, west front on Dearborn)
HOTEL = D.objects.new('hotel_root', None); link(HOTEL)
HW, HD = HX1 - HX0, HY1 - HY0; HH = FLOORS * FH


def hotel_b(bm):
    """mats: 0 brick 1 stone trim 2 glass 3 dark wood 4 roof 5 sign 6 lit glass"""
    z0 = 0.0
    bx(bm, HX0, HX1, HY0, HY1, z0, z0 + HH, 0)
    bx(bm, HX0 - 0.15, HX1 + 0.15, HY0 - 0.15, HY1 + 0.15, z0, z0 + 0.6, 1)                 # stone water table
    for fl in range(1, FLOORS + 1): bx(bm, HX0 - 0.1, HX1 + 0.1, HY0 - 0.12, HY1 + 0.1, z0 + fl * FH - 0.15, z0 + fl * FH + 0.05, 1)
    # ground floor: arcade of shop windows + grand central entrance with portico
    for i in range(10):
        x = HX0 + 1.5 + i * (HW - 3) / 9
        if abs(x - DOOR[0]) < 2.6: continue
        bx(bm, x - 1.2, x + 1.2, HY0 - 0.08, HY0 + 0.02, z0 + 0.8, z0 + 3.1, 2); bx(bm, x - 1.35, x + 1.35, HY0 - 0.25, HY0, z0 + 3.1, z0 + 3.35, 1)
    bx(bm, DOOR[0] - 1.1, DOOR[0] + 1.1, HY0 - 0.06, HY0 + 0.02, z0, z0 + 3.0, 3)
    bx(bm, DOOR[0] - 0.05, DOOR[0] + 0.05, HY0 - 0.09, HY0, z0, z0 + 3.0, 1)
    for s in (-1, 1): cylb(bm, (DOOR[0] + s * 2.0, HY0 - 2.2, z0), 0.28, 4.2, 12, 1)
    bx(bm, DOOR[0] - 2.6, DOOR[0] + 2.6, HY0 - 2.7, HY0, z0 + 4.2, z0 + 4.6, 1)                 # balcony / portico roof
    for k in range(14): bx(bm, DOOR[0] - 2.5 + k * 0.38, DOOR[0] - 2.46 + k * 0.38, HY0 - 2.65, HY0 - 2.6, z0 + 4.6, z0 + 5.5, 3)
    bx(bm, DOOR[0] - 2.6, DOOR[0] + 2.6, HY0 - 2.68, HY0 - 2.58, z0 + 5.45, z0 + 5.55, 3)
    bx(bm, HX0 + 2, HX1 - 2, HY0 - 0.35, HY0, z0 + 3.4, z0 + 4.15, 5)                           # TREMONT HOUSE sign band
    # upper floors: windows with stone lintels and sills on the front and the Dearborn side, some lit
    for fl in range(1, FLOORS):
        zz = z0 + fl * FH + 0.8
        for i in range(14):
            x = HX0 + 1.4 + i * (HW - 2.8) / 13
            bx(bm, x - 0.55, x + 0.55, HY0 - 0.07, HY0 + 0.01, zz, zz + 2.0, 2 if (i * 7 + fl * 3) % 5 else 6)
            bx(bm, x - 0.72, x + 0.72, HY0 - 0.2, HY0, zz + 2.0, zz + 2.32, 1); bx(bm, x - 0.66, x + 0.66, HY0 - 0.22, HY0, zz - 0.16, zz, 1)
        for i in range(9):
            y = HY0 + 1.4 + i * (HD - 2.8) / 8
            for xs in (HX0, HX1):
                d_ = -1 if xs == HX0 else 1
                bx(bm, xs + d_ * 0.07, xs - d_ * 0.01, y - 0.55, y + 0.55, zz, zz + 2.0, 2 if (i * 5 + fl) % 6 else 6)
                bx(bm, xs + d_ * 0.2, xs, y - 0.72, y + 0.72, zz + 2.0, zz + 2.32, 1)
    bx(bm, HX0 - 0.6, HX1 + 0.6, HY0 - 0.9, HY1 + 0.6, z0 + HH - 0.1, z0 + HH + 0.9, 1)            # heavy cornice
    for i in range(40): bx(bm, HX0 - 0.3 + i * (HW + 0.6) / 39 - 0.12, HX0 - 0.3 + i * (HW + 0.6) / 39 + 0.12, HY0 - 0.85, HY0, z0 + HH - 0.6, z0 + HH - 0.1, 1)
    bx(bm, HX0 - 0.4, HX1 + 0.4, HY0 - 0.5, HY1 + 0.4, z0 + HH + 0.9, z0 + HH + 1.6, 0)            # parapet
    bx(bm, HX0, HX1, HY0, HY1, z0 + HH + 0.9, z0 + HH + 1.0, 4)
    cx_, cy_ = (HX0 + HX1) / 2, (HY0 + HY1) / 2                                                       # rooftop cupola
    bx(bm, cx_ - 2.2, cx_ + 2.2, cy_ - 2.2, cy_ + 2.2, z0 + HH + 1.0, z0 + HH + 4.0, 3)
    for s in (-1, 1): bx(bm, cx_ - 1.2, cx_ + 1.2, cy_ + s * 2.21 - 0.03, cy_ + s * 2.21 + 0.03, z0 + HH + 1.8, z0 + HH + 3.5, 2)
    before = set(bm.faces); bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=3.2, radius2=0.2, depth=2.2, matrix=Matrix.Translation((cx_, cy_, z0 + HH + 5.1)))
    for f_ in set(bm.faces) - before: f_.material_index = 4
    cylb(bm, (cx_, cy_, z0 + HH + 6.1), 0.07, 5.0, 6, 3)
    for k in range(5):                                                                                # chimneys
        x = HX0 + 4 + k * (HW - 8) / 4; bx(bm, x - 0.6, x + 0.6, HY1 - 4, HY1 - 2.8, z0 + HH + 0.9, z0 + HH + 3.2, 0); bx(bm, x - 0.75, x + 0.75, HY1 - 4.15, HY1 - 2.65, z0 + HH + 3.2, z0 + HH + 3.45, 1)


HOTELB = mk('hotel_tremont', hotel_b, [BRICKR, STONEW, GLASS, TRIMD, ROOFS[1], toon('sign_hotel', (0.1, 0.18, 0.12)), GLASSW])
HOTELB.parent = HOTEL; HOTELB.location.z = FLOOR0
for p in HOTELB.data.polygons: p.use_smooth = False
sign = text_obj('label_tremont', 'TREMONT HOUSE', (DOOR[0], HY0 - 0.38, FLOOR0 + 3.78), 0.62, GOLDL); sign.parent = HOTEL
flag = box('hotel_flag', 0.0, 2.6, -0.02, 0.02, 0.0, 1.5, FLAGUS); flag.location = ((HX0 + HX1) / 2 + 0.1, (HY0 + HY1) / 2, FLOOR0 + HH + 9.6); flag.parent = HOTEL; nol(flag)
box('hotel_flag_union', 0.0, 1.1, -0.03, 0.03, 0.7, 1.5, toon('cloth_union', (0.1, 0.15, 0.5))).parent = flag
for k in range(4):                                                         # gas lamps either side of the portico
    LP = put_inst(LAMP, (DOOR[0] - 4.5 + k * 3.0 if k < 2 else DOOR[0] + 1.5 + (k - 2) * 3.0, HY0 - 2.6, WALK), 0, 0.9) if False else None
# the foundation it sits on (stays put) + what gets revealed underneath as it rises
box('hotel_foundation', HX0 - 0.2, HX1 + 0.2, HY0 - 0.2, HY1 + 0.2, -0.4, FLOOR0 - 0.02, STONEW)
for i in range(16):
    for j in range(3):
        x = HX0 + 1.0 + i * (HW - 2.0) / 15; y = HY0 + 0.9 + j * 1.3
        put_inst(CRIB, (x, y, FLOOR0 - 0.02), 0, 1.0); put_inst(JACK, (x + 0.55, y + 0.4, FLOOR0 + 1.06), CR.uniform(0, 3), 1.0)
for i in range(4):                                                         # the temporary stair up to the raised door
    pass
STAIR = D.objects.new('stair_root', None); link(STAIR)


def stair_b(bm):
    for k in range(9): bx(bm, -1.0, 1.0, -0.32 * (k + 1), -0.32 * k, 0.0, 0.3 * (9 - k), 0)
    for s in (-1, 1):
        bx(bm, s * 1.05 - 0.05, s * 1.05 + 0.05, -2.9, -0.02, 0.0, 3.6, 1)
        for k in range(4): bx(bm, s * 1.05 - 0.05, s * 1.05 + 0.05, -2.8 + k * 0.7, -2.7 + k * 0.7, 0.0, 3.6 - k * 0.6, 1)


ST_O = mk('temp_stair', stair_b, [PLANKG, M['woodd']]); ST_O.parent = STAIR; ST_O.location = (DOOR[0] + 1.6, HY0 - 2.8, WALK)
LADDER = mk('ladder', lambda bm: [bx(bm, s * 0.25 - 0.04, s * 0.25 + 0.04, -0.04, 0.04, 0, 3.2, 0) for s in (-1, 1)] + [bx(bm, -0.25, 0.25, -0.03, 0.03, 0.3 + k * 0.32, 0.36 + k * 0.32, 0) for k in range(9)], [PLANKG])
LADDER.location = (DOOR[0] - 0.6, HY0 - 1.45, WALK); LADDER.rotation_euler = (-0.18, 0, 0)

# hero blocks either side + across the street (built individually, all on real ground)
def row(xa, xb, y, face, z, pool, gap=0.3):
    x = xa
    while x < xb - 6:
        src = CR.choice(pool); w = src.dimensions.x if src.dimensions.x > 0.1 else 8.0
        w = min(w, 10.5)
        put_inst(src, (x + w / 2, y, z), 0.0 if face < 0 else math.pi, 1.0); x += w + gap
row(-70, -14, 13.2, -1, 0.0, SHOPS); row(48.5, 82, 13.2, -1, 0.0, SHOPS)
row(-70, -14, -13.2, 1, 0.0, SHOPS + FRAMES[:3]); row(14, 82, -13.2, 1, 0.0, SHOPS)
row(-70, -14, 62.0, -1, 0.0, FRAMES); row(14, 82, 62.0, -1, 0.0, SHOPS)
for (y0, y1, x, face) in ((-70, -14, -13.2, 1), (-70, -14, 13.2, -1), (14, 60, -13.2, 1)):
    yy = y0
    while yy < y1 - 6:
        src = CR.choice(SHOPS + FRAMES); w = 8.5; put_inst(src, (x, yy + w / 2, 0.0), (-math.pi / 2 if face > 0 else math.pi / 2), 1.0); yy += w + 0.4
# sick man's doorway: a narrow frame tenement on the south side of Lake St
put_inst(FRAMES[1], (SICKDOOR[0] + 1.8, SICKDOOR[1] - 1.3, WALK - 0.05), math.pi, 1.0)
box('sewage_gutter', -40, 30, -9.9, -9.2, -0.02, 0.06, flat('water_sewage', (0.32, 0.36, 0.18), 0.05, 0.05))

# ================================================================ the rest of the city: commercial core, frame-house neighbourhoods
def place_front(src, fx, fy, rz, depth, r, s_=1.0):
    """building whose origin is its front-centre: check the footprint centre, not the origin."""
    inward = Vector((-math.sin(rz), math.cos(rz)))
    cx_, cy_ = fx + inward.x * depth / 2, fy + inward.y * depth / 2
    if not free(cx_, cy_, r) or REJECT(cx_, cy_) or not keep_clear(cx_, cy_): return None
    for dx, dy in ((r * 0.7, 0), (-r * 0.7, 0), (0, r * 0.7), (0, -r * 0.7)):
        if ground_z(cx_ + dx, cy_ + dy) is None: return None
    o = put_inst(src, (fx, fy, 0.0), rz, s_); PLACED.append((cx_, cy_, r)); return o


def fill_block(x0, x1, y0, y1, core):
    pool = SHOPS if core else FRAMES
    dep = 14.0 if core else 9.0
    for side_y, rz in ((y0 + 13.2, math.pi), (y1 - 13.2, 0.0)):            # frontages on both streets
        x = x0 + 14
        while x < x1 - 14:
            w = 9.6 if core else 8.0
            place_front(CR.choice(pool), x + w / 2, side_y, rz, dep, w * 0.45, CR.uniform(0.96, 1.06)); x += w + (0.15 if core else CR.uniform(1.5, 4))
    for side_x, rz in ((x0 + 13.2, -math.pi / 2), (x1 - 13.2, math.pi / 2)):
        y = y0 + 14 + dep
        while y < y1 - 14 - dep:
            w = 9.6 if core else 8.0
            place_front(CR.choice(pool), side_x, y + w / 2, rz, dep, w * 0.45, CR.uniform(0.96, 1.06)); y += w + (0.15 if core else CR.uniform(1.5, 4))
    for k in range(10 if core else 6):                                    # back lots: warehouses, sheds, stables, trees
        x = CR.uniform(x0 + 30, x1 - 30); y = CR.uniform(y0 + 30, y1 - 30)
        if core or CR.random() < 0.6: place(CR.choice(SHOPS if core else FRAMES), x, y, 5.0, CR.choice((0, math.pi / 2, math.pi)), CR.uniform(0.9, 1.0))
        else: place(CR.choice(TREES + TREES + PINES), x, y, 3.5, None, CR.uniform(0.7, 1.0))


_rej = REJECT
exec(open(os.path.join(COMMON, 'core_assets.py')).read())
GROUND = [ground]; REJECT = _rej
KEEP += [(SICKDOOR[0], SICKDOOR[1], 6, 4)]
xs = [-900] + STREETS_X + [LAKE_X]; ys = [-900] + STREETS_Y + [RIVER_Y[0]]
for i in range(len(xs) - 1):
    for j in range(len(ys) - 1):
        x0, x1, y0, y1 = xs[i], xs[i + 1], ys[j], ys[j + 1]
        if x1 - x0 > 250 or y1 - y0 > 250: continue
        core = abs((x0 + x1) / 2) < 260 and -220 < (y0 + y1) / 2 < 140
        fill_block(x0, x1, y0, y1, core)
for (x0, x1) in ((-300, -200), (-200, -100), (-100, 0), (0, 100), (100, 200), (200, 300)):   # north side across the river
    fill_block(x0, x1, RIVER_Y[1] + 8, RIVER_Y[1] + 140, False); fill_block(x0, x1, RIVER_Y[1] + 140, RIVER_Y[1] + 260, False)
place(COURT, -150, -150 + 15, 22, 0.0, 1.0); place(CHURCHP, 150, -50, 14, math.pi, 1.0); place(CHURCHW, -250, 60, 14, 0.0, 1.0)
place(CHURCHP, 40, RIVER_Y[1] + 60, 14, 0.0, 1.0); place(CHURCHW, 250, -250, 14, 0.0, 1.0); place(CHURCHP, -60, -250, 14, math.pi, 1.0)
for x in (-260, -130, 60, 190, 330):                                    # grain elevators + warehouses along the river
    put_inst(ELEV, (x, RIVER_Y[0] - 6, 0.0), 0.0, 1.0)
for x in range(-880, 400, 60):
    if CR.random() < 0.6: put_inst(SCHOONER, (x + CR.uniform(-10, 10), CR.uniform(RIVER_Y[0] + 8, RIVER_Y[1] - 8), -0.9), CR.choice((0, math.pi)), 0.9)
for k in range(14): put_inst(SCHOONER, (LAKE_X + CR.uniform(60, 900), CR.uniform(-700, 700), -0.6), CR.uniform(0, 6), 1.0)
for sx in STREETS_X:                                                    # swing bridges over the river
    box('bridge_deck', sx - 6, sx + 6, RIVER_Y[0] - 2, RIVER_Y[1] + 2, 0.4, 0.9, PLANKG)
    for s in (-1, 1): box('bridge_rail', sx + s * 6 - 0.1, sx + s * 6 + 0.1, RIVER_Y[0] - 2, RIVER_Y[1] + 2, 0.9, 2.0, CASTI)
    for t_ in range(6):
        yy = RIVER_Y[0] + t_ * (RIVER_Y[1] - RIVER_Y[0]) / 5
        for s in (-1, 1): box('bridge_truss', sx + s * 6 - 0.08, sx + s * 6 + 0.08, yy - 0.08, yy + 0.08, 0.9, 3.0, CASTI)
    cyl('bridge_pivot', 3.0, 2.0, (sx, (RIVER_Y[0] + RIVER_Y[1]) / 2, -0.6), material=STONEW, verts=16)
# the marsh/prairie beyond: reed beds, pools, farms with windmills
for k in range(260):
    a = CR.uniform(0, 6.283); r = CR.uniform(950, 2400); x, y = r * math.cos(a), r * math.sin(a)
    if x > LAKE_X - 20: continue
    put_inst(CR.choice(REEDS), (x, y, -0.1), CR.uniform(0, 6), CR.uniform(2.0, 4.0))
for k in range(60):
    a = CR.uniform(0, 6.283); r = CR.uniform(950, 2300); x, y = r * math.cos(a), r * math.sin(a)
    if x > LAKE_X - 40: continue
    pd = cyl('marsh_pool', CR.uniform(12, 40), 0.05, (x, y, 0.02), material=RIVERM, verts=20); pd.scale.y = CR.uniform(0.4, 0.9); pd.rotation_euler.z = CR.uniform(0, 3); nol(pd)
WMILL = []
for k in range(14):
    a = CR.uniform(1.4, 4.9); r = CR.uniform(1000, 2200); x, y = r * math.cos(a), r * math.sin(a)
    put_inst(FRAMES[k % 10], (x, y, 0.0), CR.uniform(0, 6), 1.0)
    cyl('windmill_tower', 0.9, 12, (x + 14, y, 6), material=M['woodd'], verts=4, r2=0.3)
    hub = D.objects.new('windmill_hub', None); link(hub); hub.location = (x + 14, y - 0.6, 12)
    for b_ in range(6):
        bl = box('windmill_blade', -0.4, 0.4, -0.05, 0.05, 0.5, 4.5, SAILM); bl.parent = hub; bl.rotation_euler = (0, b_ * math.pi / 3, 0)
    hub.keyframe_insert('rotation_euler', frame=1); hub.rotation_euler.y = 6.0 * NF / FPS; hub.keyframe_insert('rotation_euler', frame=NF); finish_keys(hub)
for k in range(40): grove(CR.uniform(-2000, 300), CR.uniform(-2000, 2000), 30, 8, TREES + PINES, 4.0, 1.2, 1.8) if False else None
for k in range(120):                                                     # tree lines along the prairie fences
    a = CR.uniform(0, 6.283); r = CR.uniform(920, 2000); x, y = r * math.cos(a), r * math.sin(a)
    if x > LAKE_X - 30: continue
    put_inst(CR.choice(TREES + PINES), (x, y, 0.0), CR.uniform(0, 6), CR.uniform(1.2, 1.7))
# street life on the hero stretch of Lake St
for x in range(-66, 80, 9):
    for (y, rz) in ((10.6, 0.0), (-10.6, math.pi)):
        if abs(x - CARRIAGE[0]) < 4 and y < 0: continue
        put_inst(LAMP if (x // 9) % 2 == 0 else HITCH, (x, y + (0.9 if y > 0 else -0.9), WALK), rz, 0.95)
for x in range(-66, 80, 22):
    put_inst(POLE, (x + 4, -9.6, 0.0), 0.0, 1.0)
for k in range(len(range(-66, 80, 22)) - 1):                              # telegraph wires
    x = -62 + k * 22
    for dz in (8.0, 7.95):
        for off in (-0.8, -0.3, 0.3, 0.8):
            w_ = cyl('telegraph_wire', 0.012, 22.0, (x + 11, -9.6 + 0.0, dz + 0.05 - 0.25), (0, math.pi / 2, 0), CASTI, 4); w_.location.y += off * 0 ; w_.location.x += 0; w_.location.y = -9.6 + off * 0.02; w_.location.z = 8.05; w_.location.y += 0
for (x, y, rz, k) in ((-48, 4.5, 0.2, 0), (30, -5.0, math.pi - 0.1, 1), (58, 3.5, 0.05, 2), (-5, -4.5, math.pi, 3)):
    put_inst(WAGON if k % 2 else CARRIAGES[k % 3], (x, y, -0.1), rz, 1.0); put_inst(HORSES[k], (x + 3.6 * math.cos(rz), y + 3.6 * math.sin(rz), -0.08), rz, 1.0)
for (x, y) in ((-30, -3.0), (-28.6, -2.2), (12, 6.0), (44, -6.5)): put_inst(PIG, (x, y, -0.05), CR.uniform(0, 6), 1.0)
for x in range(-64, 78, 5):
    if CR.random() < 0.35: put_inst(CR.choice((BARREL, CRATE)), (x + CR.uniform(-1, 1), CR.choice((11.6, 12.4, -11.6, -12.4)), WALK), CR.uniform(0, 6), CR.uniform(0.9, 1.1))
# the stuck carriage + its horse, sunk to the axles
put_inst(CARRIAGES[1], (CARRIAGE[0], CARRIAGE[1], -0.45), 0.08, 1.0).rotation_euler = (0.06, -0.05, 0.08)
put_inst(HORSES[3], (CARRIAGE[0] + 3.7, CARRIAGE[1] + 0.3, -0.35), 0.1, 1.0)
s_ = text_obj('label_china', 'SHORTEST ROAD\nTO CHINA', (CARRIAGE[0] - 4.0, CARRIAGE[1] + 2.8, 1.6), 0.28, M['dark']); s_.rotation_euler = (math.pi / 2, 0, 0.2)
box('sign_board', -1.1, 1.1, -0.04, 0.04, -0.35, 0.35, TRIMW).location = (CARRIAGE[0] - 4.0, CARRIAGE[1] + 2.86, 1.6)
SC.objects['sign_board'].rotation_euler.z = 0.2
cyl('sign_post', 0.05, 2.0, (CARRIAGE[0] - 4.0, CARRIAGE[1] + 2.95, 0.6), material=M['woodd'], verts=6)
SHOPSIGNS = ['DRY GOODS', 'SALOON', 'HATS & CAPS', 'DRUGS', 'HARDWARE', 'BOOTS', 'GROCER', 'TOBACCO', 'BANK', 'BAKERY']
for k, o in enumerate([o for o in SC.objects if o.name.startswith('shop_') and o.name.endswith(('_i',)) or (o.name.startswith('shop_') and '_i' in o.name)]):
    if abs(o.location.x) > 90 or abs(o.location.y) > 70: continue
    ang = o.rotation_euler.z; fwd = Vector((math.sin(ang), -math.cos(ang), 0))
    tl = text_obj('label_shop', SHOPSIGNS[k % len(SHOPSIGNS)], o.location + fwd * 0.27 + Vector((0, 0, 3.52)), 0.34, [WHITEL, GOLDL][k % 2], (math.pi / 2, 0, ang))

# ================================================================ 2. COUNCIL chamber (x = COUNCIL)
CX0 = COUNCIL
box('council_floor', CX0 - 11, CX0 + 11, -10, 8, -0.1, 0.0, FLOORW); box('council_carpet', CX0 - 8, CX0 + 8, -8, 5, 0.0, 0.02, RUG1); nol(SC.objects['council_carpet'])
for (x0, x1, y0, y1) in ((CX0 - 11.3, CX0 - 11, -10, 8), (CX0 + 11, CX0 + 11.3, -10, 8), (CX0 - 11, CX0 + 11, 8, 8.3)):
    box('council_wall', x0, x1, y0, y1, 0.0, 7.5, PANEL)
box('council_ceiling', CX0 - 11.3, CX0 + 11.3, -10, 8.3, 7.5, 7.8, toon('plaster_ceiling', (0.95, 0.92, 0.85)))
box('council_dais', CX0 - 6, CX0 + 6, 0.5, 4, 0.0, 0.55, PANEL); box('council_bench', CX0 - 5, CX0 + 5, 0.6, 1.1, 0.55, 1.3, PANEL)
box('council_bench_top', CX0 - 5.2, CX0 + 5.2, 0.5, 1.2, 1.3, 1.4, M['woodd'])
for s in (-1, 1):
    for k in range(3):                                                       # tall windows with drapes on the side walls
        y = -7 + k * 4.5; x = CX0 + s * 11.0
        box('council_window_glass', x - 0.05, x + 0.05, y - 0.9, y + 0.9, 1.4, 5.8, GLASS)
        for d_ in (-1, 1): box('council_drape', x - s * 0.3 - 0.08, x - s * 0.3 + 0.08, y + d_ * 1.15 - 0.3, y + d_ * 1.15 + 0.3, 0.2, 6.4, DRAPE)
        box('council_pelmet', x - s * 0.35 - 0.1, x - s * 0.35 + 0.1, y - 1.6, y + 1.6, 6.2, 6.6, BRASS)
for k, x in enumerate((-8, -4.2, 4.2, 8)):                                  # portraits in gold frames
    box('council_frame', CX0 + x - 1.0, CX0 + x + 1.0, 8.0, 8.1, 3.2, 5.6, BRASS); box('council_portrait', CX0 + x - 0.8, CX0 + x + 0.8, 7.98, 8.0, 3.4, 5.4, toon('paint_portrait%d' % k, [(0.25, 0.18, 0.12), (0.18, 0.2, 0.28), (0.3, 0.15, 0.1), (0.2, 0.25, 0.2)][k]))
for s in (-1, 1):
    fp = box('council_flagpole', CX0 + s * 2.8 - 0.04, CX0 + s * 2.8 + 0.04, 3.4, 3.48, 0.55, 4.8, BRASS)
    fl = box('council_flag', CX0 + s * 2.8, CX0 + s * 2.8 + s * 1.4, 3.42, 3.46, 3.2, 4.6, FLAGUS)
box('council_map_frame', CX0 - 1.8, CX0 + 1.8, 7.9, 8.0, 2.2, 5.0, M['woodd'])
mp_ = box('council_map', CX0 - 1.6, CX0 + 1.6, 7.88, 7.9, 2.4, 4.8, toon('paper_map', (0.92, 0.86, 0.68)))
for k in range(6):                                                           # street grid on the city map
    box('council_map_line', CX0 - 1.5 + k * 0.6, CX0 - 1.46 + k * 0.6, 7.86, 7.88, 2.5, 4.7, M['dark']); box('council_map_line', CX0 - 1.5, CX0 + 1.5, 7.86, 7.88, 2.6 + k * 0.4, 2.64 + k * 0.4, M['dark'])
box('council_map_lake', CX0 + 1.0, CX0 + 1.6, 7.85, 7.87, 2.4, 4.8, toon('paper_lake', (0.4, 0.6, 0.85)))
for row_ in range(2):                                                         # councillors' desks in rows
    for k in range(5):
        x = CX0 - 7 + k * 3.5; y = -2.5 - row_ * 3.0
        box('council_desk', x - 1.2, x + 1.2, y - 0.4, y + 0.4, 0.0, 0.78, PANEL); box('council_desk_top', x - 1.3, x + 1.3, y - 0.5, y + 0.5, 0.78, 0.84, GREENB)
        box('council_paper', x - 0.3, x + 0.3, y - 0.2, y + 0.2, 0.84, 0.85, toon('paper_white', (0.98, 0.96, 0.9))); cyl('council_inkwell', 0.06, 0.1, (x + 0.6, y, 0.89), material=M['dark'], verts=8)
        put_inst(CHAIR, (x, y + 0.75, 0.0), math.pi, 1.0)
put_inst(CHAND, (CX0, -1.0, 7.5), 0, 1.3); put_inst(CHAND, (CX0, -6.0, 7.5), 0, 1.1)
for s in (-1, 1): put_inst(PALM, (CX0 + s * 8.5, 5.8, 0.0), 0, 1.3)
cyl('council_spittoon', 0.2, 0.3, (CX0 - 3.2, -1.2, 0.15), material=BRASS, verts=12)
point_light('council_lamp', (CX0, -2.0, 5.5), 1800, (1.0, 0.8, 0.55), 1.0)

# ================================================================ 3. CELLAR under the hotel (x = CELLAR): thousands of jacks
CL = CELLAR
box('cellar_floor', CL - 26, CL + 26, -10, 16, -0.15, 0.0, MUDM)
box('cellar_wall', CL - 26.5, CL - 26, -10, 16, -0.1, 3.2, STONEW); box('cellar_wall', CL + 26, CL + 26.5, -10, 16, -0.1, 3.2, STONEW)
box('cellar_wall', CL - 26.5, CL + 26.5, 16, 16.5, -0.1, 3.2, STONEW)
box('cellar_floorbeams', CL - 26.5, CL + 26.5, -10, 16.5, 2.6, 3.4, TIMBER)          # the hotel's underside
for i in range(26): box('cellar_joist', CL - 26 + i * 2.0 - 0.18, CL - 26 + i * 2.0 + 0.18, -10, 16, 2.25, 2.6, TIMBER)
for j in range(6): box('cellar_girder', CL - 26, CL + 26, -8 + j * 4.4 - 0.25, -8 + j * 4.4 + 0.25, 1.95, 2.25, TIMBER)
for i in range(34):
    for j in range(16):
        x = CL - 24.5 + i * 1.5; y = -6.5 + j * 1.4
        if abs(x - (CL - 2.0)) < 1.4 and y < -2.0: continue
        if CR.random() < 0.08: continue
        put_inst(JACK, (x, y, 0.0), CR.uniform(0, 1.5), 1.0).scale.z = 1.6
        if (i + j) % 3 == 0: put_inst(CRIB, (x + 0.7, y + 0.3, 0.0), 0.0, 0.9)
LANTS = []
for i in range(9):
    for j in range(3):
        x = CL - 22 + i * 5.5; y = -5 + j * 7
        cyl('cellar_lantern_wire', 0.01, 0.5, (x, y, 2.0), material=CASTI, verts=4)
        sphere('cellar_lantern_glow', 0.12, (x, y, 1.7), LANTM, 8); cyl('cellar_lantern_cage', 0.14, 0.3, (x, y, 1.7), material=CASTI, verts=6)
        if (i + j) % 2 == 0: point_light('cellar_lamp', (x, y, 1.6), 260, (1.0, 0.7, 0.4), 0.2)
for k in range(30):                                                       # tools, buckets, coils of rope, spare jack bars
    x = CL + CR.uniform(-24, 24); y = CR.uniform(-9, -7)
    put_inst(CR.choice((BARREL, CRATE)), (x, y, 0.0), CR.uniform(0, 6), CR.uniform(0.7, 1.0))
    box('cellar_bar', x - 0.9, x + 0.9, y + 0.6, y + 0.64, 0.02, 0.06, CASTI).rotation_euler.z = CR.uniform(-0.4, 0.4)
JACKS_TURN = [o for o in SC.objects if o.name.startswith('jackscrew') and o.location.x > CL - 30]
point_light('cellar_fill', (CL, -8, 2.0), 3000, (1.0, 0.72, 0.45), 2.0)

# ================================================================ 4. DINING room on the 3rd floor (x = DINING) + the street outside the windows
DX = DINING; RZ = ROOMZ
box('dining_floor', DX - 9, DX + 9, -6, 5.2, RZ - 0.2, RZ, FLOORW); box('dining_carpet', DX - 7.5, DX + 7.5, -5, 4, RZ, RZ + 0.02, CARPETD); nol(SC.objects['dining_carpet'])
box('dining_ceiling', DX - 9.3, DX + 9.3, -6.3, 5.5, RZ + 4.6, RZ + 4.9, toon('plaster_ceiling2', (0.97, 0.93, 0.84)))
for x in range(-8, 9, 4): box('dining_beam', DX + x - 0.15, DX + x + 0.15, -6, 5.2, RZ + 4.35, RZ + 4.6, toon('plaster_cornice', (0.95, 0.88, 0.7)))
WIN_X = (-6.0, -2.0, 2.0, 6.0)


def wall_with_windows(bm):                                     # back wall (y = 5) with four tall windows cut out
    xs_ = [-9.3] + sum([[x - 1.0, x + 1.0] for x in WIN_X], []) + [9.3]
    for i in range(0, len(xs_), 2): bx(bm, xs_[i], xs_[i + 1], 5.0, 5.3, 0, 4.6, 0)
    for x in WIN_X:
        bx(bm, x - 1.0, x + 1.0, 5.0, 5.3, 0, 0.9, 0); bx(bm, x - 1.0, x + 1.0, 5.0, 5.3, 3.9, 4.6, 0)
        bx(bm, x - 1.15, x + 1.15, 4.85, 5.0, 3.9, 4.2, 1); bx(bm, x - 1.1, x + 1.1, 4.8, 5.0, 0.8, 0.95, 1)
        for mx_ in (-0.5, 0.0, 0.5): bx(bm, x + mx_ - 0.03, x + mx_ + 0.03, 5.1, 5.16, 0.9, 3.9, 1)
        for mz in (1.9, 2.9): bx(bm, x - 1.0, x + 1.0, 5.1, 5.16, mz - 0.03, mz + 0.03, 1)
    bx(bm, -9.3, 9.3, 4.9, 5.0, 0, 1.0, 2)


WW = mk('dining_backwall', wall_with_windows, [WALLPD, TRIMW, WAINS]); WW.location = (DX, 0, RZ)
for p in WW.data.polygons: p.use_smooth = False
box('dining_wall', DX - 9.3, DX - 9.0, -6.3, 5.3, RZ, RZ + 4.6, WALLPD); box('dining_wall', DX + 9.0, DX + 9.3, -6.3, 5.3, RZ, RZ + 4.6, WALLPD)
box('dining_wall', DX - 9.3, DX + 9.3, -6.6, -6.3, RZ, RZ + 4.6, WALLPD)
for (x0, x1, y0, y1) in ((DX - 9.0, DX - 8.9, -6.3, 4.9), (DX + 8.9, DX + 9.0, -6.3, 4.9), (DX - 9, DX + 9, -6.3, -6.2)):
    box('dining_wainscot', x0, x1, y0, y1, RZ, RZ + 1.0, WAINS)
for x in WIN_X:
    for d_ in (-1, 1): box('dining_drape', DX + x + d_ * 1.25 - 0.3, DX + x + d_ * 1.25 + 0.3, 4.6, 4.85, RZ + 0.05, RZ + 4.3, DRAPE)
    box('dining_pelmet', DX + x - 1.7, DX + x + 1.7, 4.5, 4.85, RZ + 4.1, RZ + 4.45, BRASS)
box('dining_fireplace', DX - 8.9, DX - 8.3, -2.0, 0.6, RZ, RZ + 1.5, STONEW); box('dining_hearth_fire', DX - 8.85, DX - 8.75, -1.3, -0.1, RZ + 0.1, RZ + 0.8, FIREM)
box('dining_mantel', DX - 8.95, DX - 8.15, -2.3, 0.9, RZ + 1.5, RZ + 1.65, M['woodd']); box('dining_mirror', DX - 8.95, DX - 8.9, -1.6, 0.2, RZ + 1.8, RZ + 3.6, toon('glass_mirror', (0.75, 0.85, 0.9)))
box('dining_sideboard', DX + 7.2, DX + 8.9, -4.5, -1.0, RZ, RZ + 1.0, PANEL)
for k in range(4): cyl('dining_decanter', 0.09, 0.32, (DX + 8.0, -4.0 + k * 0.8, RZ + 1.16), material=flat('glass_wine', (0.5, 0.1, 0.12), 0.05, trans=0.4), verts=10)
for k, x in enumerate((-6.0, 0.0, 6.0)):
    box('dining_frame', DX + x - 1.2, DX + x + 1.2, -6.2, -6.1, RZ + 1.8, RZ + 3.6, BRASS)
    box('dining_painting', DX + x - 1.0, DX + x + 1.0, -6.12, -6.1, RZ + 2.0, RZ + 3.4, toon('paint_land%d' % k, [(0.35, 0.5, 0.3), (0.5, 0.4, 0.3), (0.3, 0.4, 0.55)][k]))
TABLES = [(-2.4 + 0.6, 1.4), (-0.9 + 0.0, 1.4), (3.2, 2.8), (-5.5, -2.5), (2.0, -3.0), (6.0, 0.5)]
for (x, y) in ((-1.65, 1.35), (3.6, 2.7), (-5.5, -2.5), (2.0, -3.0), (6.0, 0.2), (-4.8, 2.5)):
    put_inst(TABLE, (DX + x, y, RZ), CR.uniform(0, 6), 1.0)
    for k in range(4):
        a = k * math.pi / 2 + 0.4; put_inst(CHAIR, (DX + x + math.cos(a) * 1.0, y + math.sin(a) * 1.0, RZ), a + math.pi / 2, 1.0)
for x in (-5.0, 0.0, 5.0): put_inst(CHAND, (DX + x, -0.5, RZ + 4.6), 0, 1.0)
for x in (-8.3, 8.3): put_inst(PALM, (DX + x, 4.2, RZ), 0, 1.0)
point_light('dining_lamp', (DX, -1.0, RZ + 3.2), 1500, (1.0, 0.82, 0.6), 1.0); point_light('dining_lamp2', (DX - 5, 1.0, RZ + 3.2), 500, (1.0, 0.8, 0.55), 0.6)
# outside the windows: the street 3 floors down, which sinks away as the hotel is jacked up
OUT = D.objects.new('dining_outside', None); link(OUT)
def oadd(o): o.parent = OUT; return o
oadd(box('out_ground', DX - 80, DX + 80, 5.5, 120, -0.1, 0.0, MUDM))
oadd(box('out_walk', DX - 80, DX + 80, 5.5, 8.5, 0.0, WALK, PLANKS)); oadd(box('out_walk2', DX - 80, DX + 80, 27.0, 30.0, 0.0, WALK, PLANKS))
x = DX - 70
while x < DX + 70:
    src = CR.choice(SHOPS); oadd(put_inst(src, (x + 5, 30.2, 0.0), math.pi, 1.0)); x += 10.4
for k, x in enumerate(range(-60, 70, 14)):
    oadd(put_inst(LAMP, (DX + x, 8.0, WALK), 0, 0.95)); oadd(put_inst(LAMP, (DX + x + 7, 27.5, WALK), 0, 0.95))
for (x, y, rz, k) in ((-20, 16, 0.0, 0), (12, 20, math.pi, 1), (35, 14, 0.0, 2)):
    oadd(put_inst(WAGON if k == 1 else CARRIAGES[k], (DX + x, y, -0.05), rz, 1.0)); oadd(put_inst(HORSES[k], (DX + x + 3.6 * math.cos(rz), y, -0.03), rz, 1.0))
oadd(put_inst(PIG, (DX + 2.0, 18.0, 0.0), 0.6, 1.0))
for k in range(8): oadd(put_inst(CHURCHP if k == 3 else CR.choice(SHOPS), (DX - 120 + k * 34, 70 + CR.uniform(0, 20), 0.0), math.pi, 1.4))
OUT.location.z = 0.0

# ================================================================ sky: big inked clouds over every set
sky_clouds(0, 0, 70, 250, 1400, 90, 220, 3.0, 7.0)
sky_clouds(DX, 60, 16, 120, 300, 40, 90, 2.0, 4.0, seed=8)
flyer('gull', toon('bird_white', (0.97, 0.97, 0.95)), toon('bird_grey', (0.6, 0.62, 0.66)), 1.0, 10, [(0, 0), (LAKE_X, 100)], (20, 80), (25, 50), 0.25, 0.5)

# ================================================================ crowd placement + scene globals for core_scene
CROWD_SPOTS = []
for k in range(14):                                                       # onlookers in the street for 'up'
    CROWD_SPOTS.append((8.0 + k * 2.4 + CR.uniform(-0.4, 0.4), -5.5 + CR.uniform(-1.5, 1.5) + (k % 2) * 1.2, 0.1, ('st1', 'st2', 'st3', 'st4')[k % 4]))
for (x, y, t_) in ((CX0 - 7, -1.75, 'cm1'), (CX0 - 3.5, -1.75, 'cm2'), (CX0 + 3.5, -1.75, 'cm1'), (CX0 + 7, -1.75, 'cm2'), (CX0 - 5.3, -4.75, 'cm2'), (CX0 + 5.3, -4.75, 'cm1')):
    CROWD_SPOTS.append((x, y, 0.0, t_))
for i in range(1, 34, 2):                                                 # the jack crew: a worker beside a jack, row after row
    for j in (2, 5, 8, 11):
        x = CL - 24.5 + i * 1.5 - 0.72; y = -6.5 + j * 1.4 - 0.3
        if abs(x - (CL - 3.4)) < 0.8 and abs(y) < 0.6: continue
        if CR.random() < 0.25: continue
        CROWD_SPOTS.append((x - 0.75, y - 0.25, 0.0, ('wk1', 'wk2', 'wk3', 'wk4')[(i + j) % 4]))
for (x, y, t_) in ((DX + 3.0, 1.95, 'dn1'), (DX + 4.3, 2.0, 'dn2'), (DX - 5.5, -1.75, 'dn3'), (DX + 2.0, -2.25, 'dn2'), (DX + 6.0, 0.95, 'dn1'), (DX - 4.8, 3.2, 'dn3')):
    CROWD_SPOTS.append((x, y, RZ, t_))
SCHED = {}
DAYL = ((0.35, 0.5, -0.8), (1.0, 0.92, 0.78), 4.4, 0.0, 1.1, 1.1)
INDOOR = ((0.4, 0.6, -0.7), (1.0, 0.88, 0.7), 2.6, 0.0, 0.7, 0.6)
CELLARL = ((0.0, 0.2, -1.0), (1.0, 0.85, 0.65), 0.0, 0.0, 0.25, 0.0)
for n, a, b in SHOTS: SCHED[n] = {'decision': INDOOR, 'workers': CELLARL, 'whistle': CELLARL, 'turn': CELLARL, 'hookin': INDOOR, 'dinner': INDOOR, 'window': INDOOR, 'end': INDOOR}.get(n, DAYL)
NOINK = ('puddle', 'water', 'telegraph_wire', 'lantern', 'flag', 'drape', 'reeds', 'marsh', 'mudstreet', 'carpet', 'out_ground', 'city_ground', 'gull', 'windmill')
ANIM = os.path.join(FILMDIR, 'anim.py')
