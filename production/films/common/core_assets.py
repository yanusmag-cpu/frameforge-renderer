# Shared background asset generators + on-the-ground placement (exec'd by core_world after the film's terrain exists).
# The film sets GROUND (list of terrain objects) and may define REJECT(x, y) -> True to forbid a spot (water, roads...).
AR = random.Random(77)
GROUND = []
REJECT = lambda x, y: False


def ground_z(x, y, max_slope=0.45):
    """top surface under (x, y) or None; refuses rejected areas and steep faces."""
    if REJECT(x, y): return None
    best = None
    for g in GROUND:
        mi = g.matrix_world.inverted(); o_ = mi @ Vector((x, y, 2000.0)); d_ = (mi.to_3x3() @ Vector((0, 0, -1))).normalized()
        hit, loc, nrm, idx = g.ray_cast(o_, d_)
        if hit:
            wl = g.matrix_world @ loc; wn = (g.matrix_world.to_3x3() @ nrm).normalized()
            if abs(wn.z) < 1 - max_slope: continue
            if best is None or wl.z > best: best = wl.z
    return best


# ---------------------------------------------------------------- tree generator: real branching trunks + fluffy foliage clumps
def fluff(bm, c, r, rr, mi, sub=2):
    before = set(bm.verts)
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r, matrix=Matrix.Translation(c))
    for v in set(bm.verts) - before:
        d = v.co - c; n_ = d.normalized()
        v.co = c + n_ * r * (0.82 + 0.3 * abs(math.sin(n_.x * 5.1 + rr * 1.7) * math.cos(n_.y * 4.3 + n_.z * 3.7)))
        v.co.z = c.z + (v.co.z - c.z) * 0.8
    for f_ in bm.faces:
        if all(v in (set(bm.verts) - before) for v in f_.verts): f_.material_index = mi


def branch(bm, p, d, L, r, depth, rr, tips):
    q = p + d * L; trunk(bm, p, q, r, r * 0.68, 7, ring=2)
    if depth == 0: tips.append((q, r)); return
    for k in range(3 if depth > 1 else 2):
        a = rr.uniform(0, 6.283); tilt = rr.uniform(0.45, 0.85)
        nd = (d * math.cos(tilt) + Vector((math.cos(a), math.sin(a), 0)) * math.sin(tilt)).normalized()
        nd.z = max(nd.z, 0.25); nd.normalize()
        branch(bm, q - d * L * rr.uniform(0.0, 0.25), nd, L * rr.uniform(0.6, 0.75), r * 0.62, depth - 1, rr, tips)


def tree_b(seed, h, kind):
    def b(bm):
        rr = random.Random(seed); tips = []
        for k in range(5):                                        # root flare
            a = k * 1.2566 + rr.uniform(-0.2, 0.2)
            trunk(bm, Vector((0, 0, 0.9)), Vector((math.cos(a) * 0.9, math.sin(a) * 0.9, -0.05)), 0.16 * h / 9, 0.06, 6, ring=1)
        trunk(bm, Vector((0, 0, -0.1)), Vector((rr.uniform(-0.2, 0.2), rr.uniform(-0.2, 0.2), h * 0.45)), 0.36 * h / 9, 0.27 * h / 9, 9, ring=3)
        top = Vector((0, 0, h * 0.45))
        for k in range(4 if kind != 'birch' else 3):
            a = k * 1.5708 + rr.uniform(-0.4, 0.4); tilt = rr.uniform(0.35, 0.7)
            d = Vector((math.cos(a) * math.sin(tilt), math.sin(a) * math.sin(tilt), math.cos(tilt)))
            branch(bm, top, d, h * 0.26, 0.2 * h / 9, 2, rr, tips)
        for q, r in tips:                                         # foliage clumps hugging every branch tip
            for j in range(2):
                fluff(bm, q + Vector((rr.uniform(-0.6, 0.6), rr.uniform(-0.6, 0.6), rr.uniform(0.1, 0.9))), h * rr.uniform(0.13, 0.19), rr.random() * 10, 1 + (j + int(q.x * 3)) % 2)
    return b


def pine_b(seed, h):
    def b(bm):
        rr = random.Random(seed)
        trunk(bm, Vector((0, 0, -0.1)), Vector((0, 0, h)), 0.28 * h / 12, 0.05, 8, ring=3)
        for t in range(8):                                        # drooping tiers of boughs with jagged tips
            u = t / 8; z = h * (0.18 + 0.78 * u); R = h * 0.32 * (1 - u) + 0.4; n = 14
            ring = []
            for i in range(n):
                a = 2 * math.pi * i / n + t * 0.3; rad = R * (1.0 if i % 2 == 0 else 0.62)
                ring.append(bm.verts.new((rad * math.cos(a), rad * math.sin(a), z - R * 0.45 * (1.0 if i % 2 == 0 else 0.7))))
            cap = bm.verts.new((0, 0, z + R * 0.35))
            for i in range(n):
                f_ = bm.faces.new((cap, ring[i], ring[(i + 1) % n])); f_.material_index = 1
    return b


TREEMATS = {'maple_r': [BARK, AUT[1], AUT[4]], 'maple_o': [BARK, AUT[0], AUT[2]], 'oak': [BARKD, AUT[3], toon('leaf_oak2', (0.5, 0.65, 0.2))],
            'birch': [toon('wood_birch', (0.95, 0.94, 0.9)), AUT[2], toon('leaf_birch2', (0.95, 0.88, 0.35))], 'elm': [BARKD, toon('leaf_elm', (0.25, 0.55, 0.22)), AUT[0]]}
TREES = []
for k, kind in enumerate(['maple_r', 'maple_o', 'oak', 'birch', 'elm', 'maple_o', 'oak', 'maple_r']):
    TREES.append(proto('tree_%s_%d' % (kind, k), tree_b(3000 + k, AR.uniform(8, 12), kind), TREEMATS[kind]))
PINES = [proto('fir_%d' % k, pine_b(3100 + k, AR.uniform(10, 15)), [BARKD, toon('leaf_fir', (0.1, 0.36, 0.22))]) for k in range(3)]

# ---------------------------------------------------------------- Victorian house generator (clapboard, gables, porch, windows, chimney)
CLAP = [stripes('clap_%d' % k, c, tuple(x * 0.85 for x in c), 0.18) for k, c in enumerate(
    [(0.95, 0.92, 0.82), (0.78, 0.3, 0.22), (0.55, 0.7, 0.85), (0.95, 0.85, 0.5), (0.6, 0.75, 0.55), (0.85, 0.62, 0.7)])]
TRIM = toon('paint_trim', (0.98, 0.97, 0.94)); SHUT = [toon('paint_shut%d' % k, c) for k, c in enumerate([(0.15, 0.35, 0.25), (0.1, 0.2, 0.45), (0.45, 0.12, 0.1)])]
SHINGLE = [stripes('roof_shingle%d' % k, c, tuple(x * 0.75 for x in c), 0.25) for k, c in enumerate([(0.45, 0.2, 0.15), (0.3, 0.32, 0.38), (0.35, 0.42, 0.3)])]
WINLIT = toon('glass_window', (0.55, 0.72, 0.85))


def boxv(bm, x0, x1, y0, y1, z0, z1, mi):
    v = [bm.verts.new(q) for q in [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]]
    for f_ in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): bm.faces.new([v[i] for i in f_]).material_index = mi


def house_v(seed):
    """front faces -y. materials: 0 walls 1 roof 2 trim 3 glass 4 shutters 5 door/chimney brick."""
    rr = random.Random(seed); w = rr.uniform(3.2, 4.4); d = rr.uniform(3.6, 5.0); st = rr.choice((1, 2)); hf = 3.0
    H = st * hf; rh = rr.uniform(2.4, 3.4)
    def b(bm):
        boxv(bm, -w, w, -d, d, 0, H, 0)
        boxv(bm, -w - 0.08, w + 0.08, -d - 0.08, d + 0.08, 0, 0.45, 2)                       # foundation/skirt
        for z in range(st): boxv(bm, -w - 0.05, w + 0.05, -d - 0.05, d + 0.05, (z + 1) * hf - 0.12, (z + 1) * hf, 2)
        r = [bm.verts.new(q) for q in [(-w - 0.5, -d - 0.4, H), (w + 0.5, -d - 0.4, H), (0, -d - 0.4, H + rh), (-w - 0.5, d + 0.4, H), (w + 0.5, d + 0.4, H), (0, d + 0.4, H + rh)]]
        for f_ in ((0, 2, 5, 3), (2, 1, 4, 5)): bm.faces.new([r[i] for i in f_]).material_index = 1
        g = [bm.verts.new(q) for q in [(-w, -d, H), (w, -d, H), (0, -d, H + rh - 0.1)]]; bm.faces.new(g).material_index = 0      # gable ends
        g = [bm.verts.new(q) for q in [(w, d, H), (-w, d, H), (0, d, H + rh - 0.1)]]; bm.faces.new(g).material_index = 0
        boxv(bm, -0.05, 0.05, -d - 0.45, d + 0.45, H + rh - 0.05, H + rh + 0.12, 2)            # ridge
        cx = rr.choice((-1, 1)) * w * 0.5; boxv(bm, cx - 0.35, cx + 0.35, d * 0.2, d * 0.2 + 0.7, H, H + rh + 1.2, 5)  # chimney
        nwin = 3 if w > 3.8 else 2
        for z in range(st):                                        # windows with frames + shutters, front and back
            for i in range(nwin):
                x = -w + (2 * w) * (i + 0.5) / nwin
                if z == 0 and i == nwin // 2: continue
                for sy in (-1, 1):
                    y = sy * (d + 0.02); zz = z * hf + 1.1
                    boxv(bm, x - 0.5, x + 0.5, y - 0.04, y + 0.04, zz - 0.1, zz + 1.5, 2)
                    boxv(bm, x - 0.4, x + 0.4, y - 0.06 * sy - 0.03, y - 0.06 * sy + 0.03, zz, zz + 1.4, 3)
                    for s in (-1, 1): boxv(bm, x + s * 0.72 - 0.17, x + s * 0.72 + 0.17, y - 0.05, y + 0.05, zz, zz + 1.4, 4)
            for sx in (-1, 1):                                     # side windows
                for i in range(2):
                    y = -d + 2 * d * (i + 0.5) / 2; x = sx * (w + 0.02); zz = z * hf + 1.1
                    boxv(bm, x - 0.04, x + 0.04, y - 0.5, y + 0.5, zz - 0.1, zz + 1.5, 2)
                    boxv(bm, x - 0.06, x + 0.06, y - 0.4, y + 0.4, zz, zz + 1.4, 3)
        boxv(bm, -0.55, 0.55, -d - 0.06, -d + 0.02, 0.45, 2.6, 5)                               # front door
        boxv(bm, -w * 0.75, w * 0.75, -d - 1.8, -d, 0.0, 0.45, 2)                               # porch deck
        for x in (-w * 0.7, 0.0 - 0.9, 0.9, w * 0.7):
            boxv(bm, x - 0.09, x + 0.09, -d - 1.7, -d - 1.52, 0.45, 2.9, 2)                     # porch columns
        boxv(bm, -w * 0.8, w * 0.8, -d - 1.95, -d, 2.9, 3.1, 1)                                  # porch roof
        for k in range(3): boxv(bm, -0.8, 0.8, -d - 2.2 - k * 0.3, -d - 1.9 - k * 0.3, 0, 0.45 - k * 0.15, 2)  # steps
    return b


HOUSES2 = [proto('vhouse_%d' % k, house_v(4000 + k), [CLAP[k % 6], SHINGLE[k % 3], TRIM, WINLIT, SHUT[k % 3], BRICK]) for k in range(10)]


def hotel_b(seed):
    rr = random.Random(seed); w = rr.uniform(6, 8); d = rr.uniform(5, 7); fl = rr.randint(4, 6); fh = 3.4; H = fl * fh
    def b(bm):
        boxv(bm, -w, w, -d, d, 0, H, 0)
        for z in range(fl + 1): boxv(bm, -w - 0.15, w + 0.15, -d - 0.15, d + 0.15, z * fh - 0.15, z * fh + 0.1, 2)
        for z in range(fl):
            for i in range(int(w * 2 / 1.6)):
                x = -w + 0.8 + i * 1.6
                for sy in (-1, 1):
                    y = sy * (d + 0.03); boxv(bm, x - 0.45, x + 0.45, y - 0.05, y + 0.05, z * fh + 0.9, z * fh + 2.7, 2)
                    boxv(bm, x - 0.35, x + 0.35, y + sy * 0.04 - 0.03, y + sy * 0.04 + 0.03, z * fh + 1.0, z * fh + 2.6, 3)
            for i in range(int(d * 2 / 1.6)):
                y = -d + 0.8 + i * 1.6
                for sx in (-1, 1):
                    x = sx * (w + 0.03); boxv(bm, x - 0.05, x + 0.05, y - 0.45, y + 0.45, z * fh + 0.9, z * fh + 2.7, 2)
                    boxv(bm, x + sx * 0.04 - 0.03, x + sx * 0.04 + 0.03, y - 0.35, y + 0.35, z * fh + 1.0, z * fh + 2.6, 3)
        r = [bm.verts.new(q) for q in [(-w - 0.3, -d - 0.3, H), (w + 0.3, -d - 0.3, H), (w + 0.3, d + 0.3, H), (-w - 0.3, d + 0.3, H),
                                        (-w + 1.5, -d + 1.5, H + 3.5), (w - 1.5, -d + 1.5, H + 3.5), (w - 1.5, d - 1.5, H + 3.5), (-w + 1.5, d - 1.5, H + 3.5)]]
        for f_ in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)): bm.faces.new([r[i] for i in f_]).material_index = 1   # mansard
        for i in range(3):                                         # dormers
            x = -w + 2.5 + i * (2 * w - 5) / 2; boxv(bm, x - 0.6, x + 0.6, -d - 0.1, -d + 1.2, H + 0.4, H + 2.2, 2)
        tx, ty = w - 0.5, -d + 0.5                                 # corner turret with a cone roof
        bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=1.8, radius2=1.8, depth=H + 3, matrix=Matrix.Translation((tx, ty, (H + 3) / 2)))
        before = set(bm.faces); bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=2.3, radius2=0.01, depth=4.5, matrix=Matrix.Translation((tx, ty, H + 3 + 2.25)))
        for f_ in set(bm.faces) - before: f_.material_index = 1
        boxv(bm, -1.4, 1.4, -d - 0.1, -d + 0.05, 0, 3.0, 5)
    return b


HOTELS = [proto('hotel_%d' % k, hotel_b(5000 + k), [CLAP[(k * 2) % 6], SHINGLE[(k + 1) % 3], TRIM, WINLIT, TRIM, PLANKD]) for k in range(4)]


def church_b(bm):
    boxv(bm, -4, 4, -9, 9, 0, 8, 0)
    r = [bm.verts.new(q) for q in [(-4.6, -9.4, 8), (4.6, -9.4, 8), (0, -9.4, 12.5), (-4.6, 9.4, 8), (4.6, 9.4, 8), (0, 9.4, 12.5)]]
    for f_ in ((0, 2, 5, 3), (2, 1, 4, 5)): bm.faces.new([r[i] for i in f_]).material_index = 1
    for g in ([(-4, -9, 8), (4, -9, 8), (0, -9, 12.4)], [(4, 9, 8), (-4, 9, 8), (0, 9, 12.4)]): bm.faces.new([bm.verts.new(q) for q in g])
    boxv(bm, -2.4, 2.4, -13.8, -9, 0, 18, 0)                       # bell tower
    for sx in (-1, 1): boxv(bm, sx * 2.42 - 0.05, sx * 2.42 + 0.05, -12.4, -10.4, 13, 16, 2)
    boxv(bm, -1.0, 1.0, -13.86, -13.8, 13, 16, 2)
    before = set(bm.faces); bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=2.9, radius2=0.01, depth=12, matrix=Matrix.Translation((0, -11.4, 24)))
    for f_ in set(bm.faces) - before: f_.material_index = 1
    boxv(bm, -0.08, 0.08, -11.48, -11.32, 30, 32.4, 2); boxv(bm, -0.7, 0.7, -11.48, -11.32, 31.4, 31.6, 2)
    for i in range(5):
        for sx in (-1, 1): boxv(bm, sx * 4.02 - 0.06, sx * 4.02 + 0.06, -7 + i * 3.4, -5.6 + i * 3.4, 2.5, 6.4, 3)
    boxv(bm, -1.0, 1.0, -13.86, -13.8, 0, 3.4, 5)


CHURCH = proto('church_white', church_b, [TRIM, SHINGLE[1], TRIM, toon('glass_stained', (0.35, 0.45, 0.9)), TRIM, PLANKD])

# ---------------------------------------------------------------- placement helpers (every object on real ground)
PLACED = []


def free(x, y, r):
    for px, py, pr in PLACED:
        if (px - x) ** 2 + (py - y) ** 2 < (pr + r) ** 2: return False
    return True


KEEP = []                                                         # film adds (cx, cy, half_x, half_y) zones that must stay clear


def keep_clear(x, y):
    for zx, zy, hx, hy in KEEP:
        if abs(x - zx) < hx and abs(y - zy) < hy: return False
    return True


def place(src, x, y, r, rz=None, s=1.0, sink=0.15):
    if not free(x, y, r) or not keep_clear(x, y): return None
    z = ground_z(x, y)
    for dx, dy in ((r, 0), (-r, 0), (0, r), (0, -r)):              # the whole footprint must be on ground
        zz = ground_z(x + dx * 0.8, y + dy * 0.8)
        if zz is None or z is None or abs(zz - z) > 1.2 + 0.25 * r: return None
    o = put_inst(src, (x, y, z - sink), AR.uniform(0, 6.283) if rz is None else rz, s); PLACED.append((x, y, r)); return o


# ---------------------------------------------------------------- towns laid out along streets
ROADM = surface('road_dirt', (0.62, 0.52, 0.4), (0.5, 0.42, 0.32), 1.5)


def street(x0, y0, x1, y1, side_houses=True, lamps=True, seed=0):
    a = Vector((x0, y0)); b_ = Vector((x1, y1)); d = (b_ - a); L = d.length; d.normalize(); n = Vector((-d.y, d.x))
    steps = int(L / 6)
    pts = []
    for i in range(steps + 1):
        p = a + d * (L * i / steps); z = ground_z(p.x, p.y)
        if z is None: pts.append(None); continue
        pts.append((p, z))
    for i in range(steps):                                         # road ribbon draped on the ground
        if pts[i] is None or pts[i + 1] is None: continue
        (p0, z0), (p1, z1) = pts[i], pts[i + 1]
        me = D.meshes.new('street'); bm = bmesh.new()
        v = [bm.verts.new((p0.x + n.x * s, p0.y + n.y * s, z0 + 0.06)) for s in (-3, 3)] + [bm.verts.new((p1.x + n.x * s, p1.y + n.y * s, z1 + 0.06)) for s in (3, -3)]
        bm.faces.new(v); bm.to_mesh(me); bm.free(); so_ = link(D.objects.new('street', me)); me.materials.append(ROADM); nol(so_)
        PLACED.append(((p0.x + p1.x) / 2, (p0.y + p1.y) / 2, 3.2))
    rot = math.atan2(d.y, d.x)
    for i in range(0, steps, 2):
        if pts[i] is None: continue
        p, z = pts[i]
        for side in (-1, 1):
            if lamps and i % 4 == 0:
                lp = p + n * side * 4.0; zz = ground_z(lp.x, lp.y)
                if zz is not None: cyl('street_lamp', 0.06, 3.4, (lp.x, lp.y, zz + 1.7), material=IRON, verts=6); sphere('street_lamp_g', 0.2, (lp.x, lp.y, zz + 3.5), toon('glass_globe', (1.0, 0.97, 0.85)), 8)
            if side_houses:
                hp = p + n * side * (10.5 + AR.uniform(-0.5, 1.0))
                src = AR.choice(HOUSES2); place(src, hp.x, hp.y, 6.2, rot + (math.pi / 2 if side > 0 else -math.pi / 2) + math.pi, AR.uniform(0.95, 1.1))
                tp = p + n * side * 18.5 + d * AR.uniform(-2, 2)                                     # back-garden tree
                place(AR.choice(TREES), tp.x, tp.y, 3.0)



def grove(cx, cy, R, n, pool, rmin=3.2, smin=0.85, smax=1.25):
    for i in range(n):
        a = AR.uniform(0, 6.283); r = math.sqrt(AR.random()) * R; place(AR.choice(pool), cx + r * math.cos(a), cy + r * math.sin(a), rmin, None, AR.uniform(smin, smax))
