# FrameForge Studio — Sticky Rice Wall, TEST A: cook's kitchen corner at the wall site.
# Usage: blender -b --factory-startup -P scripts/rice-wall/test_a.py -- <shot> <start> <end> <outdir>
import bpy, sys, os, math, json, random
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import setlib as L
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['stir', '1', '2', '/tmp/out']
SHOT, START, END, OUT = argv[0], int(argv[1]), int(argv[2]), argv[3]
os.makedirs(OUT, exist_ok=True)

sc = L.reset()
L.setup_render(sc, samples=int(os.environ.get('SAMPLES', '56')))
L.world_sky(sc, sun_elev=24, sun_rot=215, strength=0.5, fog=(0.80, 0.82, 0.86), mist_start=10, mist_depth=120)
sun = L.sun(3.0, (58, 0, 205), (1.0, 0.9, 0.76), 3.0)
sc.frame_start = 1; sc.frame_end = 120

# ---------------- materials
brick = L.mat_brick('Brick')
brick_new = L.mat_brick('BrickNew', ((0.36, 0.33, 0.30), (0.46, 0.42, 0.37), (0.56, 0.50, 0.42)), dirt=0.25)
mortar = L.mat_simple('Mortar', (0.80, 0.78, 0.72), 0.95, bump=0.4, nscale=60)
stove_brick = L.mat_brick('StoveBrick', ((0.34, 0.18, 0.12), (0.45, 0.25, 0.16), (0.52, 0.32, 0.22)), dirt=0.6)
wood = L.mat_wood('Wood'); wood_dark = L.mat_wood('WoodDark', (0.22, 0.13, 0.07))
iron = L.mat_iron(); rice = L.mat_rice(); fire = L.mat_fire(); steam = L.mat_steam()
ground = L.mat_ground(); rockm = L.mat_simple('Rock', (0.36, 0.34, 0.32), 0.9, bump=0.6, nscale=8)
sackm = L.mat_cloth('Sack', (0.62, 0.52, 0.36)); straw = L.mat_cloth('Straw', (0.66, 0.52, 0.26))
bamboo = L.mat_simple('Bamboo', (0.55, 0.46, 0.22), 0.5, bump=0.15, nscale=10)
ceramic = L.mat_simple('Ceramic', (0.85, 0.83, 0.78), 0.25, bump=0.05, nscale=5, var=0.05)
leaf = L.mat_leaves(); bark = L.mat_wood('Bark', (0.20, 0.14, 0.09), 1.0)
mtn = L.mat_simple('Mountain', (0.20, 0.26, 0.22), 0.9, bump=0.5, nscale=0.5, var=0.3)

# ---------------- terrain & scatter
L.terrain('Ground', 90, ground, -0.02, 0.12)
L.scatter_rocks('Pebble', 160, (-5, 6, -4, 4), rockm, (0.015, 0.05), 3)
L.scatter_rocks('Rock', 14, (-8, 9, 3, 9), rockm, (0.12, 0.35), 4)

# ---------------- stove (individual bricks, firebox opening)
def stove_skip(r, k, cx): return abs(cx) < 0.28 and r < 5
L.brick_course_wall('StoveFront', -0.8, 0.8, -0.62, 0, 10, stove_brick, mortar, 0.24, 0.085, 0.12, 1, skip=stove_skip)
L.brick_course_wall('StoveBack', -0.8, 0.8, 0.50, 0, 10, stove_brick, mortar, 0.24, 0.085, 0.12, 1)
for sx in (-1, 1):
    o = L.cube(f'StoveSide{sx}', (0.12, 1.12, 0.85), (sx * 0.74, -0.06, 0.425), stove_brick, 0.01)
L.cube('StoveTop', (1.7, 1.26, 0.07), (0, -0.06, 0.885), L.mat_simple('Slab', (0.42, 0.40, 0.37), 0.85, bump=0.5, nscale=12), 0.015)
L.cube('FireboxBack', (0.6, 0.05, 0.45), (0, 0.3, 0.22), L.mat_simple('Soot', (0.03, 0.025, 0.02), 0.95))
L.cube('FireboxFloor', (0.6, 0.9, 0.04), (0, -0.1, 0.02), L.mat_simple('Ash', (0.12, 0.11, 0.1), 0.95))
logs = []
for i in range(4):
    lg = L.cylinder(f'Log{i}', 0.045, 0.5, (-0.15 + i * 0.1, -0.35, 0.08), wood_dark, 10)
    lg.rotation_euler = (math.radians(85), 0, math.radians(-10 + i * 7)); logs.append(lg)
flames = [L.blob(f'Flame{i}', (-0.12 + i * 0.12, -0.38, 0.2), 0.09, fire, (0.7, 0.7, 1.8), 0.5, 10 + i, 2) for i in range(3)]
for f in flames:
    f.visible_shadow = False
fl = L.point_light('FireLight', (0, -0.55, 0.28), 140, (1.0, 0.48, 0.16), 0.2)

# ---------------- cauldron (lathe-modelled iron wok with handles) + sticky rice surface + steam
caul = L.lathe('Cauldron', [(0, 0), (0.22, 0.0), (0.42, 0.06), (0.52, 0.18), (0.57, 0.30), (0.59, 0.33), (0.61, 0.34)], iron, 64, 0.02, (0, -0.06, 0.88))
for sx in (-1, 1):
    hnd = L.lathe(f'CaulHandle{sx}', [(0.05, -0.012), (0.065, 0), (0.05, 0.012), (0.035, 0)], iron, 20, 0, (sx * 0.65, -0.06, 1.16))
    hnd.rotation_euler = (math.radians(90), 0, 0)
surf = L.cylinder('RiceSurface', 0.555, 0.01, (0, -0.06, 1.13), rice, 64)
surf_bm = surf.modifiers.new('sub', 'SUBSURF'); surf_bm.levels = 3; surf_bm.subdivision_type = 'SIMPLE'
tex = bpy.data.textures.new('Bubbles', 'CLOUDS'); tex.noise_scale = 0.12
drv = bpy.data.objects.new('BubbleDriver', None); L.link(drv)
d = surf.modifiers.new('disp', 'DISPLACE'); d.texture = tex; d.strength = 0.018; d.texture_coords = 'OBJECT'; d.texture_coords_object = drv
stm = L.cube('Steam', (1.1, 1.1, 1.3), (0, -0.06, 1.85), steam)
stm_map = steam.node_tree.nodes[steam['map']]
rice_map = rice.node_tree.nodes[rice['map']]

# ---------------- work table, utensils, sacks, baskets, buckets
L.cube('TableTop', (1.3, 0.7, 0.05), (1.75, 0.55, 0.78), wood, 0.01)
for x in (1.2, 2.3):
    for y in (0.3, 0.8): L.cube(f'TL{x}{y}', (0.06, 0.06, 0.76), (x, y, 0.38), wood, 0.005)
for i, (x, y) in enumerate([(1.45, 0.45), (1.7, 0.62), (1.95, 0.42)]):
    L.lathe(f'Bowl{i}', [(0, 0), (0.05, 0), (0.09, 0.04), (0.11, 0.07)], ceramic, 40, 0.006, (x, y, 0.805))
lad = L.cylinder('LadleStick', 0.012, 0.45, (2.15, 0.7, 0.83), wood, 10); lad.rotation_euler = (0, math.radians(88), math.radians(20))
L.lathe('LadleCup', [(0, 0), (0.05, 0.01), (0.07, 0.05)], wood, 24, 0.006, (2.57, 0.85, 0.81))
for i in range(6):
    cs = L.cylinder(f'Chop{i}', 0.005, 0.24, (1.3 + i * 0.012, 0.75, 0.81), wood_dark, 6); cs.rotation_euler = (0, math.radians(90), math.radians(5))
for i, (x, y) in enumerate([(-1.45, 0.75), (-1.95, 0.55), (-1.7, 1.15), (-2.3, 1.0)]):
    L.sack(f'Sack{i}', (x, y, 0), sackm, 0.27 + 0.03 * (i % 2), 20 + i)
for i, (x, y) in enumerate([(2.6, -0.2), (2.95, 0.35)]):
    L.basket(f'Basket{i}', (x, y, 0), straw)
for i in range(4):
    L.bucket(f'Bucket{i}', (1.15 + i * 0.42, -0.55 - (i % 2) * 0.12, 0), wood, iron, rice if i < 3 else None)

# ---------------- wall under construction (individual bricks) + scaffold
def wall_top(cx): return cx > 1.0 and (math.sin(cx * 2.1) > 0.2)
L.brick_course_wall('WallA', -5, 5.5, 2.6, 0, 16, brick_new, mortar, 0.30, 0.09, 0.15, 3, top_missing=wall_top)
L.brick_course_wall('WallLow', 5.5, 9, 2.6, 0, 10, brick_new, mortar, 0.30, 0.09, 0.15, 3)
L.brick_course_wall('WallOld', -12, -5, 2.6, 0, 40, brick, mortar, 0.30, 0.09, 0.15, 2)
for i, x in enumerate([-4.6, -2.4, -0.2, 2.0, 4.2]):
    L.bamboo_pole(f'Pole{i}', (x, 2.25, 0), 4.6, bamboo)
for z in (1.6, 3.1):
    bar = L.cylinder(f'Bar{z}', 0.04, 9.2, (-4.8, 2.25, z), bamboo, 10); bar.rotation_euler = (0, math.radians(90), 0)
    plank = L.cube(f'Plank{z}', (9.0, 0.32, 0.04), (-0.3, 2.42, z + 0.05), wood, 0.005)

# ---------------- background: finished city wall, trees, mountains
L.cube('CityWall', (40, 3, 6), (0, 14, 3), brick, 0.0)
for i in range(18):
    L.cube(f'Merlon{i}', (1.0, 0.6, 0.8), (-19 + i * 2.2, 12.7, 6.4), brick, 0.02)
for i, (x, y) in enumerate([(-7, 7), (6.5, 8), (9, 5), (-9.5, 9)]):
    L.tree(f'Tree{i}', (x, y, 0), 4.5 + i * 0.4, bark, leaf, 30 + i)
for i, (x, y, r, h) in enumerate([(-60, 220, 40, 110), (10, 260, 55, 150), (70, 230, 45, 120), (-20, 320, 70, 170)]):
    L.mountain(f'Mtn{i}', (x, y, 0), r, h, mtn, 40 + i)

# ---------------- character proxies (shadows for the 2D characters composited later) + track points
COOK_STIR = (0.95, -0.62, 0.0)
COOK_POUR = (4.35, 1.95, 0.0)
L.proxy_shadow('CookProxy', COOK_STIR if SHOT == 'stir' else COOK_POUR)
GAP = (3.55, 2.6 + 0.05, 16 * 0.09)

# ---------------- cameras
if SHOT == 'stir':
    cam, tgt = L.camera('Cam', (2.3, -3.4, 1.6), (0.2, 0.0, 1.0), 30, 3.2, focus=(0.95, -0.62, 1.1))
    def move(f):
        u = (f - 1) / 59.0; e = 0.5 - 0.5 * math.cos(math.pi * min(1, u))
        cam.location = (2.3 - 0.5 * e, -3.4 + 0.55 * e, 1.6 - 0.08 * e)
else:
    cam, tgt = L.camera('Cam', (2.7, -0.4, 1.75), (3.9, 2.4, 1.15), 30, 3.2, focus=(4.1, 2.1, 1.2))
    def move(f):
        u = (f - 1) / 59.0; e = 0.5 - 0.5 * math.cos(math.pi * min(1, u))
        cam.location = (2.7 + 0.25 * e, -0.4 + 0.5 * e, 1.75 - 0.1 * e)

# ---------------- per-frame animation (keyframes, no python drivers)
rnd = random.Random(5)
for f in range(1, 121):
    sc.frame_set(f)
    move(f); cam.keyframe_insert('location', frame=f)
    fl.data.energy = 120 + 50 * math.sin(f * 1.7) + 30 * math.sin(f * 4.1) + rnd.uniform(-15, 15); fl.data.keyframe_insert('energy', frame=f)
    for i, fo in enumerate(flames):
        fo.scale = (0.7 + 0.08 * math.sin(f * .9 + i), 0.7, 1.8 + 0.35 * math.sin(f * 1.3 + i * 2)); fo.keyframe_insert('scale', frame=f)
    drv.location = (0.003 * f, 0.002 * f, 0.004 * f); drv.keyframe_insert('location', frame=f)
    stm_map.inputs['Location'].default_value = (0.0, 0.0, -0.035 * f); stm_map.inputs['Location'].keyframe_insert('default_value', frame=f)
    rice_map.inputs['Location'].default_value = (0.0006 * f, 0.0, 0.0); rice_map.inputs['Location'].keyframe_insert('default_value', frame=f)

L.compositor(sc, glow=0.35)

# ---------------- export screen-space tracks for the 2D character compositor
pts = {'cook_foot': COOK_STIR if SHOT == 'stir' else COOK_POUR, 'caul_center': (0, -0.06, 1.13), 'gap': GAP,
       'stove_mouth': (0, -0.62, 0.25)}
W, H = sc.render.resolution_x, sc.render.resolution_y
track = {'shot': SHOT, 'w': W, 'h': H, 'frames': {}}
for f in range(1, 121):
    sc.frame_set(f)
    fr = {}
    for k, p in pts.items():
        v = world_to_camera_view(sc, cam, Vector(p))
        v2 = world_to_camera_view(sc, cam, Vector((p[0], p[1], p[2] + 1.0)))
        fr[k] = [v.x * W, (1 - v.y) * H, v.z, abs(v2.y - v.y) * H]
    # rim circle of cauldron rice surface for 2D paddle occlusion
    ring = []
    for a in range(24):
        aa = 2 * math.pi * a / 24
        v = world_to_camera_view(sc, cam, Vector((0.52 * math.cos(aa), -0.06 + 0.52 * math.sin(aa), 1.13)))
        ring.append([v.x * W, (1 - v.y) * H])
    fr['rice_ring'] = ring
    track['frames'][f] = fr
with open(os.path.join(OUT, f'track_{SHOT}.json'), 'w') as fh:
    json.dump(track, fh)

for f in range(START, END + 1):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT, f'{SHOT}_{f:04d}.png')
    bpy.ops.render.render(write_still=True)
    print('RENDERED', f, flush=True)
print('ALL FRAMES DONE', flush=True)
