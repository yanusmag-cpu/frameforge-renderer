# Alcatraz 1962 sets (exec'd inside core_world; shares its globals).
AR2 = random.Random(1962)
from mathutils import Euler




def bx(bm, x0, x1, y0, y1, z0, z1, mi=0): boxv(bm, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z0, z1, mi)


def cylb(bm, c, r, h, seg=10, mi=0, r2=None):
    before = set(bm.faces)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h, matrix=Matrix.Translation((c[0], c[1], c[2] + h / 2)))
    for f_ in set(bm.faces) - before: f_.material_index = mi


def tubeb(bm, a, b_, r, mi=0, seg=8): trunk(bm, Vector(a), Vector(b_), r, r, seg, mi, 1)


def text_obj(name, s, loc, size, mat, rot=(math.pi / 2, 0, 0), extrude=0.03):
    cu = D.curves.new(name, 'FONT'); cu.body = s; cu.size = size; cu.extrude = extrude; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    try: cu.font = D.fonts.load(os.path.join(COMMON, 'fonts', 'Poppins-Bold.ttf'), check_existing=True)
    except Exception: pass
    o = link(D.objects.new(name, cu)); o.location = loc; o.rotation_euler = rot; cu.materials.append(mat); return o


# ================================================================ materials
CONC = brickmat('concrete_cell', (0.86, 0.84, 0.78), (0.78, 0.76, 0.7), 0.6, 0.8)
CONCW = brickmat('concrete_white', (0.93, 0.92, 0.88), (0.84, 0.82, 0.78), 0.5, 0.9)
FLOORC = surface('concrete_floor', (0.62, 0.6, 0.56), (0.5, 0.48, 0.45), 1.2)
BARS = toon('metal_bars', (0.3, 0.34, 0.33)); STEEL = toon('metal_steel', (0.55, 0.57, 0.6)); CELLGRN = toon('paint_cellgreen', (0.62, 0.7, 0.62))
CHROME = toon('metal_chrome', (0.85, 0.87, 0.9)); REDLEATH = toon('leather_red', (0.65, 0.1, 0.1)); BLANKET = stripes('cloth_blanket', (0.45, 0.42, 0.36), (0.38, 0.35, 0.3), 0.3)
MATTR = stripes('cloth_ticking', (0.92, 0.9, 0.85), (0.55, 0.6, 0.72), 0.05); PILLOW = toon('cloth_pillow', (0.97, 0.96, 0.93))
PORCEL = toon('china_porcelain', (0.97, 0.97, 0.98)); SKIN = toon('paint_flesh', (0.96, 0.78, 0.66)); HAIRM = stripes('hair_real', (0.2, 0.13, 0.07), (0.12, 0.08, 0.04), 0.01)
ROCKA = surface('rock_island', (0.55, 0.5, 0.42), (0.36, 0.32, 0.27), 0.6); SCRUB = grassmat('grass_scrub')
BAY = watermat('water_bay', (0.02, 0.18, 0.28), (0.1, 0.42, 0.5), 0.6); ORANGE_GG = toon('paint_intl_orange', (0.85, 0.28, 0.12))
STUCCO = [toon('stucco_%d' % k, c) for k, c in enumerate([(0.95, 0.9, 0.8), (0.92, 0.8, 0.7), (0.85, 0.88, 0.92), (0.95, 0.85, 0.6), (0.82, 0.9, 0.82), (0.98, 0.96, 0.92)])]
ROOFR = toon('roof_red', (0.7, 0.28, 0.18)); WINDARK = toon('glass_dark2', (0.2, 0.28, 0.38)); WINLIT2 = emission_mat('glow_citywin', (1.0, 0.8, 0.45), 4)
HILLG = grassmat('grass_hills'); RAINC = toon('rubber_raincoat', (0.9, 0.72, 0.18)); RAINCD = toon('rubber_raincoat2', (0.75, 0.55, 0.12))
SHARKM = toon('shark_grey', (0.45, 0.5, 0.56)); SHARKW = toon('shark_belly', (0.9, 0.9, 0.88)); FOGM = CLOUDM
LIGHTB = emission_mat('glow_beam', (1.0, 0.95, 0.8), 3); TOWERW = toon('paint_tower', (0.94, 0.93, 0.88)); BARBERB = toon('glass_barbicide', (0.2, 0.55, 0.85))
TILEW = surface('tile_floor', (0.92, 0.92, 0.9), (0.2, 0.2, 0.22), 2.0, 'checker'); MIRROR = toon('glass_mirror', (0.75, 0.85, 0.9))
GLOWLAMP = emission_mat('glow_bulb', (1.0, 0.92, 0.75), 10); MOONM = emission_mat('glow_moon', (1.0, 0.98, 0.88), 6)

# ================================================================ 1. THE BAY (x = 0): water, the island, cellhouse, lighthouse, towers, dock
A_, B_ = 250.0, 68.0


def isle_h(x, y):
    q = (x / A_) ** 2 + (y / B_) ** 2
    edge = 1.0 + 0.06 * math.sin(math.atan2(y, x) * 7) + 0.04 * math.cos(math.atan2(y, x) * 13)
    d = q - edge
    if d < -0.18: return TOP + 0.6 * math.sin(x / 30.0) * math.cos(y / 22.0)
    if d < 0.0: u = (d + 0.18) / 0.18; return TOP * (1 - u ** 1.5) + 0.6 * (1 - u)
    return -2.0 - 30 * min(1.0, d)


isle = grid_mesh('island_rock', -330, 330, -110, 110, 3.0, isle_h, ROCKA)
top_ = grid_mesh('land_top', -260, 260, -75, 75, 3.0, lambda x, y: isle_h(x, y) + (0.06 if isle_h(x, y) > TOP - 0.7 else -0.35), SCRUB)
bay = box('bay_water', -6000, 1400, -6000, 6000, -0.4, 0.0, BAY); nol(bay)
GROUND = [isle]


def REJECT(x, y):
    if isle_h(x, y) < TOP - 0.8: return True
    if abs(x - CH0[0]) < 82 and abs(y - CH0[1]) < 22: return True
    return False


# --- the cellhouse: long reinforced-concrete block with tall barred windows, roof ventilators + skylights
CHL, CHW, CHH = 150.0, 30.0, 13.0


def cellhouse(bm):
    x0, x1, y0, y1 = -CHL / 2, CHL / 2, -CHW / 2, CHW / 2
    bx(bm, x0, x1, y0, y1, 0, CHH, 0)
    bx(bm, x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.3, CHH, CHH + 0.6, 1)
    bx(bm, x0 - 0.2, x1 + 0.2, y0 - 0.2, y1 + 0.2, 0, 0.9, 1)
    for i in range(30):
        x = x0 + 3 + i * (CHL - 6) / 29
        for s in (-1, 1):
            y = s * (CHW / 2 + 0.01)
            bx(bm, x - 0.9, x + 0.9, y - 0.06, y + 0.06, 2.2, 10.8, 2)
            for k in range(7): bx(bm, x - 0.9 + k * 0.3 - 0.025, x - 0.9 + k * 0.3 + 0.025, y - 0.12 * s - 0.03, y - 0.12 * s + 0.03, 2.2, 10.8, 3)
            for z in (4.4, 6.6, 8.8): bx(bm, x - 0.9, x + 0.9, y - 0.12 * s - 0.03, y - 0.12 * s + 0.03, z - 0.03, z + 0.03, 3)
            bx(bm, x - 1.15, x + 1.15, y - 0.25 * s - 0.1, y + 0.1, 10.8, 11.3, 1)
    for i in range(8):                                                   # roof ventilators (domed caps) + long skylights
        x = x0 + 10 + i * (CHL - 20) / 7
        cylb(bm, (x, 0, CHH + 0.6), 0.65, 1.3, 12, 1); cylb(bm, (x, 0, CHH + 1.9), 0.9, 0.25, 12, 1)
        before = set(bm.faces); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=6, radius=0.75, matrix=Matrix.Translation((x, 0, CHH + 2.1)) @ Matrix.Diagonal((1, 1, 0.5, 1)))
        for f_ in set(bm.faces) - before: f_.material_index = 1
        for s in (-1, 1):
            bx(bm, x - 6, x + 6, s * 7 - 1.4, s * 7 + 1.4, CHH + 0.6, CHH + 1.5, 1)
            bm.faces.new([bm.verts.new(q) for q in [(x - 6, s * 7 - 1.4, CHH + 1.5), (x + 6, s * 7 - 1.4, CHH + 1.5), (x + 6, s * 7, CHH + 2.2), (x - 6, s * 7, CHH + 2.2)]]).material_index = 2
            bm.faces.new([bm.verts.new(q) for q in [(x - 6, s * 7, CHH + 2.2), (x + 6, s * 7, CHH + 2.2), (x + 6, s * 7 + 1.4, CHH + 1.5), (x - 6, s * 7 + 1.4, CHH + 1.5)]]).material_index = 2
    bx(bm, x1 - 8, x1 - 4, y1 - 4, y1, CHH, CHH + 9, 0)                    # bakery smokestack shaft
    cylb(bm, (x1 - 6, y1 - 2, CHH + 9), 1.1, 6, 12, 1)
    bx(bm, -4, 4, y0 - 0.1, y0 + 0.01, 0, 4.2, 4)                          # main entrance
    bx(bm, -5, 5, y0 - 1.6, y0, 4.2, 4.6, 1)


CELLH = mk('cellhouse', cellhouse, [CONCW, CONC, WINDARK, BARS, M['dark']]); CELLH.location = (CH0[0], CH0[1], TOP)
for p in CELLH.data.polygons: p.use_smooth = False
text_obj('label_usp', 'UNITED STATES PENITENTIARY', (CH0[0], CH0[1] - CHW / 2 - 0.15, TOP + 11.9), 1.0, M['dark'])
# lighthouse + keeper's house (east end), water tower (north-west), guard towers, power house chimney, recreation yard walls
LH = (CH0[0] + CHL / 2 + 12, CH0[1] + 4)
cyl('lighthouse_tower', 2.4, 24, (LH[0], LH[1], TOP + 12), material=CONCW, verts=8, r2=1.8)
cyl('lighthouse_gallery', 2.6, 0.3, (LH[0], LH[1], TOP + 24.2), material=STEEL, verts=16)
cyl('lighthouse_lantern', 1.5, 2.4, (LH[0], LH[1], TOP + 25.5), material=flat('glass_lantern', (1.0, 0.95, 0.75), 0.1, 2.0), verts=12)
cyl('lighthouse_cap', 1.9, 1.4, (LH[0], LH[1], TOP + 27.4), material=M['dark'], verts=12, r2=0.2)
LBEAM = cyl('beam_lighthouse', 0.5, 220, (LH[0] + 110, LH[1], TOP + 25.5), (0, math.pi / 2, 0), shaft_mat('beam_lh', (1.0, 0.95, 0.75), 0.08), 12, r2=14); nol(LBEAM)
LBEAM_ROOT = D.objects.new('lh_rot', None); link(LBEAM_ROOT); LBEAM_ROOT.location = (LH[0], LH[1], TOP + 25.5); LBEAM.parent = LBEAM_ROOT; LBEAM.location = (110, 0, 0)
box('keeper_house', LH[0] - 9, LH[0] - 3, LH[1] - 4, LH[1] + 4, TOP, TOP + 6, CONCW); box('keeper_roof', LH[0] - 9.3, LH[0] - 2.7, LH[1] - 4.3, LH[1] + 4.3, TOP + 6, TOP + 6.6, ROOFR)
WT = (CH0[0] - 95, CH0[1] + 34)
for dx in (-4, 4):
    for dy in (-4, 4):
        tubeb(None, (0, 0, 0), (0, 0, 1), 0.1) if False else cyl('watertower_leg', 0.35, 22, (WT[0] + dx, WT[1] + dy, TOP + 11), material=STEEL, verts=8)
for z in (TOP + 6, TOP + 13, TOP + 19):
    for (a, b_) in (((-4, -4), (4, -4)), ((4, -4), (4, 4)), ((4, 4), (-4, 4)), ((-4, 4), (-4, -4))):
        o = cyl('watertower_brace', 0.12, 8.0, (WT[0] + (a[0] + b_[0]) / 2, WT[1] + (a[1] + b_[1]) / 2, z), (0, math.pi / 2, math.atan2(b_[1] - a[1], b_[0] - a[0])), STEEL, 6)
cyl('watertower_tank', 6.5, 9, (WT[0], WT[1], TOP + 26.5), material=CONCW, verts=24); cyl('watertower_roof', 6.9, 2.5, (WT[0], WT[1], TOP + 32.2), material=STEEL, verts=24, r2=0.4)
GT = [(34.0, -46.0), (-140.0, 30.0), (CH0[0] + 20, CH0[1] + 50)]


def guard_tower(bm):
    for dx in (-1.6, 1.6):
        for dy in (-1.6, 1.6): tubeb(bm, (dx, dy, 0), (dx * 0.7, dy * 0.7, 8.6), 0.15, 0)
    for z in (3, 6):
        for (a, b_) in (((-1.4, -1.4), (1.4, -1.4)), ((1.4, -1.4), (1.4, 1.4)), ((1.4, 1.4), (-1.4, 1.4)), ((-1.4, 1.4), (-1.4, -1.4))):
            tubeb(bm, (a[0] * (1 - z / 30), a[1] * (1 - z / 30), z), (b_[0] * (1 - z / 30), b_[1] * (1 - z / 30), z), 0.08, 0)
    bx(bm, -2.4, 2.4, -2.4, 2.4, 8.6, 8.8, 0)                               # catwalk deck
    for k in range(13):
        for (x, y) in ((-2.4 + k * 0.4, -2.4), (-2.4 + k * 0.4, 2.4), (-2.4, -2.4 + k * 0.4), (2.4, -2.4 + k * 0.4)): bx(bm, x - 0.03, x + 0.03, y - 0.03, y + 0.03, 8.8, 9.8, 0)
    for (a, b_) in (((-2.4, -2.4), (2.4, -2.4)), ((2.4, -2.4), (2.4, 2.4)), ((2.4, 2.4), (-2.4, 2.4)), ((-2.4, 2.4), (-2.4, -2.4))): tubeb(bm, (a[0], a[1], 9.8), (b_[0], b_[1], 9.8), 0.05, 0)
    bx(bm, -1.6, 1.6, -1.6, 1.6, 8.8, 11.4, 1)
    for s in (-1, 1): bx(bm, -1.3, 1.3, s * 1.61 - 0.02, s * 1.61 + 0.02, 9.8, 11.0, 2); bx(bm, s * 1.61 - 0.02, s * 1.61 + 0.02, -1.3, 1.3, 9.8, 11.0, 2)
    before = set(bm.faces); bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=2.6, radius2=0.1, depth=1.4, matrix=Matrix.Translation((0, 0, 12.1)) @ Matrix.Rotation(0.785, 4, 'Z'))
    for f_ in set(bm.faces) - before: f_.material_index = 3
    cylb(bm, (0, 0, 12.8), 0.35, 0.5, 10, 0)


GTP = proto('guard_tower', guard_tower, [STEEL, TOWERW, WINDARK, ROOFR])
SEARCH = []
for (x, y) in GT:
    put_inst(GTP, (x, y, TOP - 0.2), AR2.uniform(0, 1.5), 1.0)
    sb = cyl('beam_search', 0.3, 120, (0, 0, 0), (0, 0, 0), shaft_mat('beam_sl', (0.95, 0.97, 1.0), 0.07), 10, r2=7); nol(sb)
    rt = D.objects.new('search_rot', None); link(rt); rt.location = (x, y, TOP + 13.3); sb.parent = rt; sb.location = (0, 0, 0); sb.rotation_euler = (math.radians(70), 0, 0)
    sb.data.transform(Matrix.Translation((0, 0, 60))); SEARCH.append(rt)
# the dock: barracks building 64 with its sign, pier, prison launch, switchback road with retaining walls
DK = (150.0, -62.0)
box('dock_pier', DK[0] - 30, DK[0] + 30, DK[1] - 20, DK[1] - 8, -0.6, 2.0, CONC)
box('barracks64', DK[0] - 26, DK[0] + 26, DK[1] - 8, DK[1] + 6, 0.0, 16.0, CONCW)
for z in range(4):
    for i in range(16): box('barracks_win', DK[0] - 24 + i * 3.2, DK[0] - 22.8 + i * 3.2, DK[1] - 8.06, DK[1] - 8.0, 2.0 + z * 3.6, 4.0 + z * 3.6, WINDARK)
text_obj('label_ind', 'UNITED STATES PENITENTIARY', (DK[0], DK[1] - 8.2, 14.5), 1.1, M['dark'])
text_obj('label_ind2', 'INDIANS WELCOME' if False else 'WARNING  PERSONS PROCURING OR CONCEALING ESCAPE OF PRISONERS ARE SUBJECT TO PROSECUTION', (DK[0] - 40, DK[1] - 20.2, 3.2), 0.38, M['dark'])
box('dock_sign', DK[0] - 58, DK[0] - 22, DK[1] - 20.15, DK[1] - 20.05, 2.6, 3.8, CONCW)
for k in range(5):                                                         # switchback road up the slope
    z0, z1 = 2 + k * 5.2, 2 + (k + 1) * 5.2; y = DK[1] + 8 + k * 2.4
    rd = box('road', DK[0] - 60 + (k % 2) * 30, DK[0] + 10 + (k % 2) * 30, y, y + 2.4, z1 - 0.3, z1, toon('asphalt', (0.3, 0.3, 0.32)))
    box('road_wall', DK[0] - 60 + (k % 2) * 30, DK[0] + 10 + (k % 2) * 30, y - 0.3, y, 0, z1 + 0.9, CONC)
LAUNCH = mk('launch_boat', lambda bm: (bx(bm, -5, 5, -1.6, 1.6, -0.6, 1.2, 0), bx(bm, -2, 2.5, -1.3, 1.3, 1.2, 3.0, 1), bx(bm, -2, 2.5, -1.35, 1.35, 2.2, 2.8, 2)), [TOWERW, CONCW, WINDARK])
LAUNCH.location = (DK[0] + 10, DK[1] - 24, 0.0)
# warden's house, chapel, officers' club, power house with chimney, rec yard walls
for (x, y, w, d, h) in ((CH0[0] + 48, CH0[1] - 32, 10, 8, 8), (CH0[0] - 30, CH0[1] - 40, 14, 9, 6), (CH0[0] + 100, CH0[1] - 40, 8, 8, 7), (CH0[0] - 70, CH0[1] - 34, 12, 8, 6)):
    z = ground_z(x, y) if 'ground_z' in globals() else TOP
    box('isle_building', x - w / 2, x + w / 2, y - d / 2, y + d / 2, TOP - 0.3, TOP + h, CONCW); box('isle_roof', x - w / 2 - 0.4, x + w / 2 + 0.4, y - d / 2 - 0.4, y + d / 2 + 0.4, TOP + h, TOP + h + 0.5, ROOFR)
    for i in range(int(w / 2)): box('isle_win', x - w / 2 + 1 + i * 2, x - w / 2 + 1.9 + i * 2, y - d / 2 - 0.05, y - d / 2, TOP + 2, TOP + 3.6, WINDARK)
cyl('power_chimney', 1.6, 30, (CH0[0] + 110, CH0[1] + 34, TOP + 12), material=CONC, verts=12, r2=1.2)
RY = (CH0[0] - 10, CH0[1] + 40)
for (x0, x1, y0, y1) in ((RY[0] - 40, RY[0] + 40, RY[1] - 0.4, RY[1] + 0.4), (RY[0] - 40, RY[0] + 40, RY[1] + 24, RY[1] + 24.8), (RY[0] - 40.4, RY[0] - 39.6, RY[1], RY[1] + 24.8), (RY[0] + 39.6, RY[0] + 40.4, RY[1], RY[1] + 24.8)):
    box('yard_wall', x0, x1, y0, y1, TOP - 0.3, TOP + 6.0, CONC)
box('yard_floor', RY[0] - 40, RY[0] + 40, RY[1], RY[1] + 24.8, TOP - 0.1, TOP + 0.05, FLOORC)
for k in range(9): box('yard_step', RY[0] - 30, RY[0] + 30, RY[1] + 0.4 + k * 0.6, RY[1] + 1.0 + k * 0.6, TOP, TOP + 0.3 * (9 - k), CONC)
# the drainpipe they slid down + the fence at the bottom
tub = cyl('drain_pipe', 0.22, TOP + 2.0, (SHORE[0] - 1.0, SHORE[1] - 1.2, TOP / 2 - 0.5), (0.12, 0, 0), STEEL, 10)
for k in range(10): cyl('fence_post', 0.05, 3.0, (SHORE[0] - 14 + k * 3.0, SHORE[1] - 4.0, TOP + 1.4), material=STEEL, verts=6)
box('fence_mesh', SHORE[0] - 14, SHORE[0] + 13, SHORE[1] - 4.03, SHORE[1] - 3.97, TOP, TOP + 2.9, flat('fence_wire', (0.5, 0.5, 0.52), 0.4, alpha=0.4))
# shore rocks + gulls + scrub and gardens on the plateau
_rej = REJECT
exec(open(os.path.join(COMMON, 'core_assets.py')).read())
GROUND = [isle]; REJECT = _rej
for k in range(260):
    a = AR2.uniform(0, 6.283); x = A_ * 1.07 * math.cos(a) + AR2.uniform(-8, 8); y = B_ * 1.1 * math.sin(a) + AR2.uniform(-5, 5)
    put_inst(AR2.choice(ROCKP), (x, y, AR2.uniform(-1.0, 0.4)), AR2.uniform(0, 6), AR2.uniform(1.5, 4.0))
for k in range(220):
    x, y = AR2.uniform(-240, 240), AR2.uniform(-66, 66)
    z = ground_z(x, y)
    if z is None or REJECT(x, y): continue
    if abs(x - RY[0]) < 42 and RY[1] - 2 < y < RY[1] + 27: continue
    put_inst(AR2.choice(BUSHP), (x, y, z - 0.1), AR2.uniform(0, 6), AR2.uniform(0.8, 1.6))
for k in range(40):
    x, y = AR2.uniform(-240, 240), AR2.uniform(-66, 66); z = ground_z(x, y)
    if z is None or REJECT(x, y) or (abs(x - RY[0]) < 42 and RY[1] - 2 < y < RY[1] + 27): continue
    put_inst(AR2.choice(TREES + PINES), (x, y, z - 0.15), AR2.uniform(0, 6), AR2.uniform(0.5, 0.8))
flyer('gull', toon('bird_white', (0.97, 0.97, 0.95)), toon('bird_grey', (0.6, 0.62, 0.66)), 1.0, 14, [(0, 0), (100, -60), (SHORE[0], SHORE[1])], (20, 70), (6, 40), 0.25, 0.5)

# ================================================================ the far shores: San Francisco, Marin hills, Angel Island, the Golden Gate Bridge
def hill_h(x, y): return 0.0
far = []
for (cx, cy, rx, ry, h) in ((0, -2200, 2600, 900, 120), (-600, 2000, 1600, 700, 380), (1800, 1500, 900, 600, 260), (-2600, 400, 900, 1200, 300), (2600, -1400, 1200, 700, 160)):
    o = grid_mesh('far_land', cx - rx, cx + rx, cy - ry, cy + ry, max(rx, ry) / 30, lambda x, y, cx=cx, cy=cy, rx=rx, ry=ry, h=h: h * max(0.0, 1 - ((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2) ** 0.7 + 8 * math.sin(x / 90) * math.cos(y / 70) - 6, HILLG)
    far.append(o)
GROUND = far; REJECT = lambda x, y: False
CITYB = [proto('sf_bldg_%d' % k, (lambda k: (lambda bm: (bx(bm, -6, 6, -6, 6, 0, [12, 18, 26, 40, 60, 90, 14, 22][k], 0),
                                              [bx(bm, -6.05, 6.05, -6.05, 6.05, z, z + 1.0, 1) for z in range(3, [12, 18, 26, 40, 60, 90, 14, 22][k], 4)],
                                              bx(bm, -6.2, 6.2, -6.2, 6.2, [12, 18, 26, 40, 60, 90, 14, 22][k], [12, 18, 26, 40, 60, 90, 14, 22][k] + 1, 2))))(k),
                 [STUCCO[k % 6], WINDARK if k % 3 else WINLIT2, ROOFR]) for k in range(8)]
for k in range(900):                                                     # San Francisco: dense blocks climbing the hills
    x = AR2.uniform(-2400, 2400); y = AR2.uniform(-2900, -1500)
    z = ground_z(x, y)
    if z is None: continue
    dense = abs(x - 600) < 700 and y > -2000
    put_inst(CITYB[AR2.randint(0, 7) if dense else AR2.choice((0, 1, 6, 7))], (x, y, z - 1), AR2.uniform(0, 0.3), AR2.uniform(0.8, 1.3))
for k in range(220):                                                     # Sausalito / Tiburon houses on the north shore, trees on the hills
    x = AR2.uniform(-2100, 900); y = AR2.uniform(1400, 2600); z = ground_z(x, y)
    if z is None: continue
    put_inst(CITYB[AR2.choice((0, 6))] if k % 3 == 0 else AR2.choice(TREES + PINES), (x, y, z - 0.5), AR2.uniform(0, 6), AR2.uniform(1.5, 3.0))
for k in range(140):
    x = AR2.uniform(1000, 2600); y = AR2.uniform(1000, 2000); z = ground_z(x, y)
    if z is not None: put_inst(AR2.choice(TREES + PINES), (x, y, z - 0.5), AR2.uniform(0, 6), AR2.uniform(2.0, 3.5))
# the Golden Gate Bridge (towers on piers, main cables anchored ashore, suspenders, deck truss), spanning NW->SE beyond the island
GGC = Vector((-2600.0, 900.0)); GGD = Vector((0.45, 0.89)).normalized(); GGN = Vector((-GGD.y, GGD.x)); SPAN = 1300.0; TOWH = 230.0; DECKZ = 70.0


def gg_bridge(bm):
    for s in (-1, 1):                                                      # two towers, each two legs + four portal braces
        c = GGD * (s * SPAN / 2)
        for side in (-1, 1):
            p = c + GGN * side * 16
            bx(bm, p.x - 6, p.x + 6, p.y - 6, p.y + 6, -2, 10, 1)                                   # pier
            bx(bm, p.x - 3.5, p.x + 3.5, p.y - 3.5, p.y + 3.5, 10, TOWH, 0)
        for z in (DECKZ + 20, 120, 165, 205, TOWH - 4):
            a = c - GGN * 16; b_ = c + GGN * 16; bx(bm, min(a.x, b_.x) - 2.5, max(a.x, b_.x) + 2.5, min(a.y, b_.y) - 2.5, max(a.y, b_.y) + 2.5, z - 4, z, 0)
    for side in (-1, 1):                                                   # main cables: anchorage - tower - catenary - tower - anchorage
        pts = []
        for i in range(81):
            u = -0.5 + i / 80.0; d = u * SPAN; z = DECKZ + 6 + (TOWH - DECKZ - 8) * (2 * u) ** 2
            pts.append((GGD * d + GGN * side * 16).to_3d() + Vector((0, 0, z)))
        anc0 = (GGD * (-SPAN / 2 - 340) + GGN * side * 16).to_3d() + Vector((0, 0, 20)); anc1 = (GGD * (SPAN / 2 + 340) + GGN * side * 16).to_3d() + Vector((0, 0, 20))
        tubeb(bm, anc0, pts[0], 1.2, 0); tubeb(bm, pts[-1], anc1, 1.2, 0)
        for a, b_ in zip(pts, pts[1:]): tubeb(bm, a, b_, 1.2, 0)
        for i in range(2, 79, 2):                                          # vertical suspenders
            p = pts[i]; tubeb(bm, p, Vector((p.x, p.y, DECKZ)), 0.25, 0, 4)
        for a in (anc0, anc1): bx(bm, a.x - 12, a.x + 12, a.y - 12, a.y + 12, -2, 26, 1)
    L0 = GGD * (-SPAN / 2 - 420); L1 = GGD * (SPAN / 2 + 420)               # deck with its stiffening truss
    for side in (-1, 1):
        a = (L0 + GGN * side * 14).to_3d() + Vector((0, 0, DECKZ - 8)); b_ = (L1 + GGN * side * 14).to_3d() + Vector((0, 0, DECKZ - 8))
        tubeb(bm, a, b_, 1.6, 0, 4); tubeb(bm, a + Vector((0, 0, 7.5)), b_ + Vector((0, 0, 7.5)), 1.4, 0, 4)
        for i in range(120):
            u0, u1 = i / 120, (i + 1) / 120; pa = a.lerp(b_, u0); pb = b_.lerp(a, 1 - u1)
            tubeb(bm, pa, pb + Vector((0, 0, 7.5)), 0.4, 0, 4)
    me_pts = [L0 + GGN * 15, L1 + GGN * 15, L1 - GGN * 15, L0 - GGN * 15]
    bm.faces.new([bm.verts.new((p.x, p.y, DECKZ)) for p in me_pts]).material_index = 2


GGB = mk('gg_bridge', gg_bridge, [ORANGE_GG, CONC, toon('asphalt2', (0.25, 0.25, 0.27))]); GGB.location = (GGC.x, GGC.y, 0)
for k in range(60):                                                      # bridge lights for the night shots
    u = -0.5 + k / 59; p = GGC + GGD * (u * (SPAN + 800))
    sphere('glow_bridge', 2.4, (p.x, p.y, DECKZ + 3), GASLAMP, 6)
for k in range(400):                                                     # city lights at night
    x = AR2.uniform(-2400, 2400); y = AR2.uniform(-2600, -1500); z = ground_z(x, y)
    if z is not None: sphere('glow_city', 2.0, (x, y, z + AR2.uniform(4, 30)), WINLIT2, 4)
# fog banks low on the water + inked clouds high
FOG = []
for k in range(60):
    a = AR2.uniform(0, 6.283); r = AR2.uniform(320, 1400)
    o = put_inst(CLOUDS[k % 6], (r * math.cos(a), r * math.sin(a), AR2.uniform(4, 20)), AR2.uniform(0, 6), AR2.uniform(4.0, 8.0)); o.scale.z *= 0.45; FOG.append(o)
sky_clouds(0, 0, 50, 600, 2600, 180, 420, 5.0, 10.0)
MOON = sphere('glow_moon', 40, (900, 2600, 700), MOONM, 16); nol(MOON)
# sharks circling off the south shore
SHARKS = []


def shark_b(bm):
    ellip(bm, Vector((0, 0, 0)), (1.5, 0.35, 0.4)); ellip(bm, Vector((1.4, 0, -0.02)), (0.4, 0.25, 0.25))
    bm.faces.new([bm.verts.new(q) for q in [(-0.2, 0, 0.3), (0.4, 0, 0.35), (-0.35, 0, 1.25)]]).material_index = 0
    bm.faces.new([bm.verts.new(q) for q in [(-1.4, 0, 0), (-2.1, 0, 0.8), (-1.85, 0, 0.0), (-2.1, 0, -0.6)]])
    for s in (-1, 1): bm.faces.new([bm.verts.new(q) for q in [(0.5, s * 0.3, -0.15), (0.1, s * 1.1, -0.45), (-0.1, s * 0.3, -0.15)]])
    ellm(bm, Vector((0.1, 0, -0.18)), (1.2, 0.3, 0.2), mi=1)


SHP = proto('shark', shark_b, [SHARKM, SHARKW])
for k in range(5):
    o = put_inst(SHP, (0, 0, 0), 0, AR2.uniform(1.4, 2.0)); SHARKS.append((o, AR2.uniform(0, 6.28), AR2.uniform(5, 12), (30 + AR2.uniform(-10, 10), -110 + AR2.uniform(-8, 8))))

# ================================================================ 2. CELLHOUSE interior (x = CELL): B-block faces Broadway, C-block across, utility corridor behind B
CX_ = CELL
box('cell_floor', CX_ - 34, CX_ + 34, -12, 6.0, -0.1, 0.0, FLOORC)
box('cell_ceiling', CX_ - 34, CX_ + 34, -12, 6.0, 12.4, 12.8, CONCW)
for x in range(-30, 31, 10):
    box('cell_skylight', CX_ + x - 3, CX_ + x + 3, -7, -3, 12.38, 12.4, emission_mat('glow_skylight', (0.85, 0.92, 1.0), 2.5))
box('cell_endwall', CX_ - 34.4, CX_ - 34, -12, 6, 0, 12.8, CONCW); box('cell_endwall', CX_ + 34, CX_ + 34.4, -12, 6, 0, 12.8, CONCW)
box('cell_backwall', CX_ - 34, CX_ + 34, 4.9, 5.3, 0, 12.8, CONC)                               # far side of the utility corridor
NC = 40


def cell_front(bm):
    """bars across one cell front (x from -CW_/2..CW_/2 at y=0), door + crossbars. mats 0 bars 1 frame"""
    for k in range(13): bx(bm, -CW_ / 2 + 0.06 + k * 0.11 - 0.012, -CW_ / 2 + 0.06 + k * 0.11 + 0.012, -0.03, 0.03, 0.0, 2.45, 0)
    for z in (0.05, 1.1, 2.4): bx(bm, -CW_ / 2, CW_ / 2, -0.04, 0.04, z, z + 0.08, 1)
    bx(bm, -CW_ / 2, -CW_ / 2 + 0.07, -0.05, 0.05, 0, 2.5, 1); bx(bm, CW_ / 2 - 0.07, CW_ / 2, -0.05, 0.05, 0, 2.5, 1)
    bx(bm, -CW_ / 2, CW_ / 2, -0.06, 0.06, 2.45, 2.75, 1)


def cell_box(bm):
    """the cell itself: side walls, back wall with vent grille, bunk, sink, toilet, shelf. origin centre-front."""
    bx(bm, -CW_ / 2 - 0.08, -CW_ / 2, 0, CD_, 0, TH_, 0); bx(bm, CW_ / 2, CW_ / 2 + 0.08, 0, CD_, 0, TH_, 0)
    bx(bm, -CW_ / 2, CW_ / 2, CD_, CD_ + 0.12, 0, TH_, 0); bx(bm, -CW_ / 2, CW_ / 2, 0, CD_, TH_ - 0.1, TH_, 0)
    bx(bm, -0.18, 0.18, CD_ - 0.02, CD_, 0.18, 0.52, 2)                    # vent grille
    for k in range(5): bx(bm, -0.18, 0.18, CD_ - 0.04, CD_ - 0.02, 0.2 + k * 0.07, 0.22 + k * 0.07, 3)
    bx(bm, -CW_ / 2, -CW_ / 2 + 0.75, 0.3, CD_ - 0.1, 0.42, 0.48, 3)                  # bunk frame + mattress + blanket + pillow
    for (y_) in (0.32, CD_ - 0.12): bx(bm, -CW_ / 2 + 0.02, -CW_ / 2 + 0.06, y_ - 0.02, y_ + 0.02, 0.0, 0.45, 3)
    bx(bm, -CW_ / 2 + 0.02, -CW_ / 2 + 0.72, 0.32, CD_ - 0.12, 0.48, 0.6, 4)
    bx(bm, -CW_ / 2 + 0.06, -CW_ / 2 + 0.7, 0.32, CD_ - 0.55, 0.6, 0.68, 5)
    bx(bm, -CW_ / 2 + 0.1, -CW_ / 2 + 0.66, CD_ - 0.52, CD_ - 0.16, 0.6, 0.74, 6)
    bx(bm, CW_ / 2 - 0.4, CW_ / 2, CD_ - 0.5, CD_ - 0.05, 0.75, 0.88, 7)              # sink
    bx(bm, CW_ / 2 - 0.35, CW_ / 2 - 0.05, CD_ - 0.95, CD_ - 0.55, 0.0, 0.42, 7)        # toilet
    bx(bm, CW_ / 2 - 0.3, CW_ / 2, 0.6, CD_ - 0.1, 1.7, 1.74, 3)                       # shelf + books + cup
    for k in range(5): bx(bm, CW_ / 2 - 0.25, CW_ / 2 - 0.05, 0.8 + k * 0.06, 0.85 + k * 0.06, 1.74, 1.98 - (k % 2) * 0.05, 8)
    bx(bm, CW_ / 2 - 0.45, CW_ / 2, 0.5, 1.0, 0.75, 0.79, 3)                           # fold-down table


CELLMATS = [CELLGRN, BARS, M['dark'], STEEL, MATTR, BLANKET, PILLOW, PORCEL, toon('cloth_books', (0.6, 0.15, 0.12))]
CELLP = proto('cellbox', cell_box, CELLMATS); FRONTP = proto('cellfront', cell_front, [BARS, STEEL])
for tier in range(3):
    z = tier * TH_
    for i in range(NC):
        x = CX_ - NC / 2 * CW_ + (i + 0.5) * CW_
        hero = tier == 0 and min(abs(x - h) for h in HERO) < 0.2
        put_inst(CELLP, (x, 0, z), 0, 1.0)
        if not hero: put_inst(FRONTP, (x, -0.02, z), 0, 1.0)
        put_inst(CELLP, (x, -6.0, z), math.pi, 1.0); put_inst(FRONTP, (x, -5.98, z), math.pi, 1.0)
    if tier > 0:
        for (y0, y1) in ((-1.05, -0.05), (-5.95, -4.95)):
            box('catwalk', CX_ - NC / 2 * CW_, CX_ + NC / 2 * CW_, y0, y1, z - 0.06, z, STEEL)
            yr = y0 if y0 < -3 or y0 > -2 else y0
            ye = y0 if abs(y0) < 3 else y1
            box('catwalk_rail', CX_ - NC / 2 * CW_, CX_ + NC / 2 * CW_, ye - 0.03, ye + 0.03, z + 1.0, z + 1.05, STEEL)
            for k in range(int(NC * CW_ / 1.5)): box('catwalk_post', CX_ - NC / 2 * CW_ + k * 1.5 - 0.02, CX_ - NC / 2 * CW_ + k * 1.5 + 0.02, ye - 0.02, ye + 0.02, z, z + 1.0, STEEL)
box('cell_top', CX_ - NC / 2 * CW_, CX_ + NC / 2 * CW_, -0.1, CD_ + 0.12, 3 * TH_, 3 * TH_ + 0.3, CONC)
box('cell_top', CX_ - NC / 2 * CW_, CX_ + NC / 2 * CW_, -6 - CD_ - 0.12, -5.9, 3 * TH_, 3 * TH_ + 0.3, CONC)
for s in (-1, 1):                                                       # stairs at the block ends
    for k in range(14): box('cell_stair', CX_ + s * (NC / 2 * CW_ + 0.2) + (0 if s > 0 else -1.2), CX_ + s * (NC / 2 * CW_ + 0.2) + (1.2 if s > 0 else 0), -1.0 + k * 0.2 - 2.8, -0.8 + k * 0.2 - 2.8, 0, (k + 1) * TH_ / 14, STEEL)
# the hero cells: Morris' grille dug out (dark hole), cardboard grille cover leaning on the wall, plaster dust
for k, h in enumerate(HERO):
    box('hero_hole', h - 0.16, h + 0.16, CD_ - 0.04, CD_ + 0.13, 0.2, 0.5, M['dark'])
    if k == 0: box('hero_cover', h + 0.2, h + 0.5, CD_ - 0.2, CD_ - 0.15, 0.0, 0.34, toon('paper_card', (0.62, 0.66, 0.6))).rotation_euler.x = -0.15
    for j in range(8): sphere('hero_dust', 0.03, (h + AR2.uniform(-0.3, 0.3), CD_ - AR2.uniform(0.05, 0.4), 0.02), toon('dust_plaster', (0.9, 0.88, 0.82)), 4)
HEROFRONT = [put_inst(FRONTP, (h, -0.02, 0.0), 0, 1.0) for h in HERO]
# the fake heads on the pillows (soap + toilet paper + paint + real hair)


def fake_head(bm):
    ellip(bm, Vector((0, 0, 0)), (0.11, 0.13, 0.12))
    ellip(bm, Vector((0, -0.12, 0.0)), (0.025, 0.03, 0.035))                        # nose
    for s in (-1, 1): ellip(bm, Vector((s * 0.11, 0.0, 0.0)), (0.02, 0.035, 0.045))
    for s in (-1, 1): bx(bm, s * 0.045 - 0.025, s * 0.045 + 0.025, -0.118, -0.11, 0.03, 0.038, 1)  # closed painted eyes
    bx(bm, -0.03, 0.03, -0.118, -0.11, -0.05, -0.045, 1)
    for k in range(40):                                                              # real hair: strands combed back
        a = -1.2 + k * 0.06; r_ = 0.125
        p0 = Vector((math.sin(a) * r_, -0.05 + (k % 5) * 0.02, 0.06 + math.cos(a) * 0.06)); p1 = p0 + Vector((math.sin(a) * 0.02, 0.12, 0.02))
        trunk(bm, p0, p1, 0.012, 0.006, 4, 2, 1)
    ellm(bm, Vector((0, 0.02, 0.08)), (0.115, 0.13, 0.07), mi=2)
    for f_ in list(bm.faces)[-200:]:
        if f_.calc_center_median().z > 0.05 and f_.calc_center_median().y > -0.08: f_.material_index = 2


HEADS = []
for k, h in enumerate(HERO):
    o = mk('fakehead_%d' % k, fake_head, [SKIN, M['dark'], HAIRM]); o.location = (h - CW_ / 2 + 0.38, CD_ - 0.36, 0.86); o.rotation_euler = (0.3, 0, 0.15); HEADS.append(o)
    bump = sphere('fakebody_lump', 0.3, (h - CW_ / 2 + 0.38, CD_ - 1.2, 0.72), BLANKET, 12, (0.9, 2.6, 0.5))
# the utility corridor behind B block: pipes, conduits, valves, a ladder up to the roof vent
for k, (z, r_, m_) in enumerate(((0.4, 0.09, STEEL), (0.7, 0.06, toon('paint_pipe_red', (0.65, 0.15, 0.12))), (1.3, 0.12, STEEL), (2.1, 0.05, CHROME), (3.6, 0.1, STEEL), (5.2, 0.07, toon('paint_pipe_grn', (0.2, 0.45, 0.3))), (7.0, 0.11, STEEL))):
    for y_ in (CD_ + 0.4, 4.6):
        cyl('util_pipe', r_, NC * CW_, (CX_, y_ + (0.0 if y_ < 4 else -0.05), z), (0, math.pi / 2, 0), m_, 10)
for i in range(0, NC, 3):
    x = CX_ - NC / 2 * CW_ + i * CW_; cyl('util_valve', 0.12, 0.05, (x, CD_ + 0.4, 1.45), (math.pi / 2, 0, 0), toon('paint_valve', (0.8, 0.15, 0.1)), 10)
    box('util_bracket', x - 0.05, x + 0.05, CD_ + 0.12, 4.9, 3.75, 3.82, STEEL)
for k in range(12): cyl('util_bulb', 0.06, 0.12, (CX_ - 28 + k * 5, 3.8, 9.0), material=GLOWLAMP, verts=8);
for k in range(40): box('util_rung', HERO[2] + 2.0 - 0.25, HERO[2] + 2.0 + 0.25, 4.55, 4.6, 0.3 + k * 0.3, 0.34 + k * 0.3, STEEL)
for s in (-1, 1): box('util_ladder', HERO[2] + 2.0 + s * 0.25 - 0.03, HERO[2] + 2.0 + s * 0.25 + 0.03, 4.55, 4.62, 0, 12.4, STEEL)
point_light('util_lamp', (HERO[0] + 1.0, 3.8, 2.4), 60, (1.0, 0.85, 0.6), 0.3)
# Broadway dressing: clock, the 'cut-off' gun gallery at the far end, light bulbs, mop bucket, guard desk
cyl('cell_clock', 0.6, 0.12, (CX_ + 33.9, -3.0, 8.0), (0, math.pi / 2, 0), PORCEL, 24)
box('gungallery', CX_ - 34, CX_ - 30, -11, 5, 5.5, 5.7, STEEL)
for k in range(30): box('gungallery_bar', CX_ - 30.05, CX_ - 29.95, -11 + k * 0.53, -10.96 + k * 0.53, 5.7, 7.8, BARS)
for k in range(14): sphere('glow_bulb_bway', 0.14, (CX_ - 30 + k * 4.6, -3.0, 11.6), GLOWLAMP, 8)
box('guard_desk', CX_ + 26, CX_ + 28, -4.2, -2.2, 0, 0.9, M['woodd']); cyl('mop_bucket', 0.25, 0.45, (CX_ - 12, -4.6, 0.22), material=toon('paint_bucket', (0.6, 0.5, 0.2)), verts=12)
point_light('bway_lamp', (CX_, -3.0, 9.0), 4000, (1.0, 0.95, 0.85), 3.0); point_light('bway_lamp2', (HERO[0], -3.0, 4.0), 600, (1.0, 0.9, 0.75), 1.0)
CELLLAMP = point_light('cell_lamp', (HERO[0], 1.5, 2.3), 120, (1.0, 0.85, 0.6), 0.2)
BEAMO = cyl('beam_torch', 0.03, 4.0, (0, 0, 0), (0, 0, 0), shaft_mat('beam_tr', (1.0, 0.97, 0.8), 0.18), 12, r2=0.55); nol(BEAMO)
BEAMO.data.transform(Matrix.Translation((0, 0, 2.0)))
TORCHL = D.lights.new('torch_spot', 'SPOT'); TORCHL.energy = 0; TORCHL.spot_size = 0.45; TORCHL.color = (1.0, 0.95, 0.8)
TORCH = link(D.objects.new('torch_spot', TORCHL))

# ================================================================ 3. BARBER shop (x = BARB)
BX = BARB
box('barb_floor', BX - 4, BX + 4, -5, 3, -0.1, 0.0, TILEW)
box('barb_wall', BX - 4, BX + 4, 3, 3.3, 0, 3.6, CELLGRN); box('barb_wall', BX - 4.3, BX - 4, -5, 3.3, 0, 3.6, CELLGRN); box('barb_wall', BX + 4, BX + 4.3, -5, 3.3, 0, 3.6, CELLGRN)
box('barb_ceiling', BX - 4.3, BX + 4.3, -5, 3.3, 3.6, 3.8, CONCW)
box('barb_counter', BX - 3.5, BX + 3.5, 2.4, 3.0, 0, 0.95, toon('wood_counter', (0.45, 0.3, 0.18))); box('barb_mirror', BX - 3.3, BX + 3.3, 2.98, 3.0, 1.2, 2.6, MIRROR)
for k in range(4): cyl('barb_jar', 0.1, 0.35, (BX - 2.8 + k * 0.45, 2.7, 1.12), material=flat('glass_barbicide', (0.2, 0.55, 0.85), 0.05, trans=0.5), verts=10)
for k in range(6): cyl('barb_bottle', 0.05, 0.22, (BX + 0.8 + k * 0.3, 2.75, 1.06), material=[CHROME, BARBERB, REDLEATH][k % 3], verts=8)


def barber_chair(bm):
    cylb(bm, (0, 0, 0), 0.35, 0.08, 16, 0); cylb(bm, (0, 0, 0.08), 0.12, 0.35, 12, 0)
    bx(bm, -0.3, 0.3, -0.3, 0.3, 0.43, 0.6, 1); bx(bm, -0.3, 0.3, 0.22, 0.32, 0.6, 1.35, 1); bx(bm, -0.18, 0.18, 0.25, 0.3, 1.35, 1.55, 1)
    for s in (-1, 1): bx(bm, s * 0.32 - 0.05, s * 0.32 + 0.05, -0.3, 0.25, 0.75, 0.82, 0); bx(bm, s * 0.32 - 0.04, s * 0.32 + 0.04, -0.28, -0.22, 0.6, 0.75, 0)
    bx(bm, -0.2, 0.2, -0.65, -0.4, 0.2, 0.26, 0)


put_inst(proto('barberchair', barber_chair, [CHROME, REDLEATH]), (BX - 0.2, 0.25, 0.0), math.pi, 1.0)
for k in range(60):                                                     # hair clippings on the floor
    sphere('hair_clip', 0.04, (BX + AR2.uniform(-1.2, 1.2), AR2.uniform(-0.8, 1.2), 0.01), HAIRM, 4).scale = (1.6, 0.5, 0.3)
box('barb_window', BX - 4.05, BX - 3.98, -2, -0.4, 1.4, 2.8, emission_mat('glow_daylight', (0.85, 0.92, 1.0), 3))
for k in range(8): box('barb_winbar', BX - 4.08, BX - 4.0, -2 + k * 0.2, -1.97 + k * 0.2, 1.4, 2.8, BARS)
box('barb_poster', BX + 1.5, BX + 2.6, -0.0 + 2.97, 2.99, 2.7, 3.4, toon('paper_poster', (0.95, 0.9, 0.7)))
point_light('barb_lamp', (BX, -0.5, 3.2), 500, (1.0, 0.95, 0.85), 0.8)

# ================================================================ the raincoat raft (50 coats glued into a pontoon) + paddles
def raft_b(bm):
    R1, r1 = 1.55, 0.28
    for i in range(28):
        a0, a1 = 2 * math.pi * i / 28, 2 * math.pi * (i + 1) / 28
        p0 = Vector((math.cos(a0) * R1 * 1.25, math.sin(a0) * R1 * 0.75, 0)); p1 = Vector((math.cos(a1) * R1 * 1.25, math.sin(a1) * R1 * 0.75, 0))
        trunk(bm, p0, p1, r1, r1, 10, i % 2, 1)
    bx(bm, -1.6, 1.6, -0.7, 0.7, -0.05, 0.02, 2)                                     # plywood floor
    for k in range(6): bx(bm, -1.7 + k * 0.62, -1.62 + k * 0.62, -1.15, 1.15, 0.15, 0.2, 3)  # glued seams / patches


RAFT = mk('raft_raincoat', raft_b, [RAINC, RAINCD, toon('wood_plywood', (0.78, 0.62, 0.4)), toon('rubber_seam', (0.35, 0.3, 0.2))])
WAKE = box('wake_foam', -3, 0, -1.2, 1.2, 0.01, 0.02, FOAM); WAKE.parent = RAFT; nol(WAKE)

# ================================================================ crowd spots + lighting schedule
CROWD_SPOTS = []
for tier in range(3):
    for i in range(3, NC, 6):
        x = CX_ - NC / 2 * CW_ + (i + 0.5) * CW_
        if abs(x - HERO[1]) < 3 and tier == 0: continue
        CROWD_SPOTS.append((x, -6.0 - 0.45, tier * TH_, ('in1', 'in2', 'in3')[(i + tier) % 3]))
CROWD_SPOTS.append((CX_ - 6.0, -0.55, TH_, 'gd1')); CROWD_SPOTS.append((CX_ + 12.0, -5.5, 2 * TH_, 'gd1'))
CROWD_SPOTS.append((GT[0][0] + 0.0, GT[0][1] - 2.2, TOP + 8.8 - 0.2, 'gd1')) if False else None
DUSK = ((-0.6, 0.4, -0.35), (1.0, 0.62, 0.4), 3.8, 0.0, 0.8, 1.3)
DAYL = ((0.35, 0.5, -0.8), (1.0, 0.94, 0.82), 4.2, 0.0, 1.0, 1.0)
NIGHTB = ((0.4, -0.5, -0.75), (0.55, 0.68, 1.0), 1.8, 1.0, 0.7, 0.9)
INDOORD = ((0.3, 0.4, -0.85), (1.0, 0.94, 0.85), 1.5, 0.0, 0.7, 0.5)
INDOORN = ((0.3, 0.4, -0.85), (0.5, 0.6, 0.9), 0.15, 1.0, 0.25, 0.1)
SCHED = {'hook': INDOORN, 'vanish': INDOORN, 'island': DUSK, 'block': INDOORD, 'sharks': DAYL, 'tower': DUSK, 'plan': INDOORD, 'dig': INDOORN,
         'heads': INDOORN, 'barber': INDOORD, 'guard': INDOORN, 'baby': INDOORN, 'vents': INDOORN, 'roof': NIGHTB, 'slide': NIGHTB, 'raft': NIGHTB,
         'dark': NIGHTB, 'end': INDOORN}
NOINK = ('water', 'beam', 'fog', 'glow', 'hair_clip', 'hero_dust', 'fence_mesh', 'far_land', 'gull', 'wake', 'util_pipe', 'catwalk_post', 'cellfront', 'label', 'bay')
CARD_SCALE = {}
ANIM = os.path.join(FILMDIR, 'anim.py')
