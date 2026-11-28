# FrameForge Studio — Sticky Rice Wall. Reusable Blender set-building library (Blender 4.2, Cycles).
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

R = random.Random(7)


# ---------------------------------------------------------------- scene setup
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    return sc


def setup_render(sc, w=1080, h=1920, samples=64, fps=30):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.volume_bounces = 1
    sc.cycles.volume_step_rate = 4.0
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.render.resolution_x = w
    sc.render.resolution_y = h
    sc.render.resolution_percentage = 100
    sc.render.fps = fps
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.color_depth = '8'
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        try:
            sc.view_settings.look = 'Medium High Contrast'
        except Exception:
            pass
    sc.view_settings.exposure = 0.0
    sc.render.use_motion_blur = False


def world_sky(sc, sun_elev=28, sun_rot=210, strength=0.55, fog=(0.82, 0.86, 0.92), mist_start=12, mist_depth=140):
    w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'
    sky.sun_elevation = math.radians(sun_elev); sky.sun_rotation = math.radians(sun_rot)
    sky.altitude = 200; sky.air_density = 1.0; sky.dust_density = 1.5
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = strength
    out = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(sky.outputs['Color'], bg.inputs['Color']); nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
    w.mist_settings.start = mist_start; w.mist_settings.depth = mist_depth; w.mist_settings.falloff = 'QUADRATIC'
    sc.view_layers[0].use_pass_mist = True
    sc['fog'] = fog


def sun(energy=3.2, rot=(52, 0, 215), color=(1.0, 0.93, 0.82), angle=2.5):
    d = bpy.data.lights.new('Sun', 'SUN'); d.energy = energy; d.color = color; d.angle = math.radians(angle)
    o = bpy.data.objects.new('Sun', d); bpy.context.collection.objects.link(o)
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


def point_light(name, loc, energy, color, radius=0.15):
    d = bpy.data.lights.new(name, 'POINT'); d.energy = energy; d.color = color; d.shadow_soft_size = radius
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o); o.location = loc
    return o


def compositor(sc, fog=None, glow=0.0):
    sc.use_nodes = True
    nt = sc.node_tree; nt.nodes.clear()
    rl = nt.nodes.new('CompositorNodeRLayers')
    comp = nt.nodes.new('CompositorNodeComposite')
    last = rl.outputs['Image']
    fogc = fog or sc.get('fog', (0.82, 0.86, 0.92))
    mix = nt.nodes.new('CompositorNodeMixRGB'); mix.blend_type = 'MIX'
    mix.inputs[2].default_value = (fogc[0], fogc[1], fogc[2], 1)
    curve = nt.nodes.new('CompositorNodeMath'); curve.operation = 'MULTIPLY'; curve.inputs[1].default_value = 0.85
    nt.links.new(rl.outputs['Mist'], curve.inputs[0])
    nt.links.new(curve.outputs[0], mix.inputs[0]); nt.links.new(last, mix.inputs[1]); last = mix.outputs[0]
    if glow > 0:
        g = nt.nodes.new('CompositorNodeGlare'); g.glare_type = 'FOG_GLOW'; g.quality = 'MEDIUM'; g.mix = -1 + glow; g.threshold = 0.9; g.size = 8
        nt.links.new(last, g.inputs[0]); last = g.outputs[0]
    nt.links.new(last, comp.inputs['Image'])


# ---------------------------------------------------------------- materials
def _mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes['Principled BSDF']
    return m, nt, p


def _noise(nt, scale, detail=6, rough=0.55, coord='Object'):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough
    nt.links.new(tc.outputs[coord], n.inputs['Vector'])
    return n


def _ramp(nt, stops):
    r = nt.nodes.new('ShaderNodeValToRGB'); el = r.color_ramp.elements
    el[0].position, el[0].color = stops[0][0], (*stops[0][1], 1)
    el[1].position, el[1].color = stops[-1][0], (*stops[-1][1], 1)
    for pos, col in stops[1:-1]:
        e = el.new(pos); e.color = (*col, 1)
    return r


def _bump(nt, p, height_out, strength=0.4, dist=0.02):
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = dist
    nt.links.new(height_out, b.inputs['Height']); nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    return b


def _mul(nt, a, b, blend='MULTIPLY', fac=1.0):
    m = nt.nodes.new('ShaderNodeMixRGB'); m.blend_type = blend; m.inputs[0].default_value = fac
    nt.links.new(a, m.inputs[1])
    if isinstance(b, tuple): m.inputs[2].default_value = (*b, 1)
    else: nt.links.new(b, m.inputs[2])
    return m.outputs[0]


def mat_brick(name='Brick', tones=((0.30, 0.28, 0.26), (0.42, 0.39, 0.35), (0.52, 0.47, 0.40)), dirt=0.5):
    m, nt, p = _mat(name)
    oi = nt.nodes.new('ShaderNodeObjectInfo')
    r = _ramp(nt, [(0.0, tones[0]), (0.5, tones[1]), (1.0, tones[2])])
    nt.links.new(oi.outputs['Random'], r.inputs['Fac'])
    n = _noise(nt, 6.0, 8, .6)
    n2 = _noise(nt, 40.0, 4, .5)
    dr = _ramp(nt, [(0.35, (0.55, 0.52, 0.48)), (0.7, (1, 1, 1))])
    nt.links.new(n.outputs['Fac'], dr.inputs['Fac'])
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.15; ao.samples = 8
    aor = _ramp(nt, [(0.0, (0.35, 0.32, 0.3)), (1.0, (1, 1, 1))]); nt.links.new(ao.outputs['AO'], aor.inputs['Fac'])
    col = _mul(nt, r.outputs['Color'], dr.outputs['Color'], fac=dirt)
    col = _mul(nt, col, aor.outputs['Color'])
    nt.links.new(col, p.inputs['Base Color'])
    rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.72; rr.inputs['To Max'].default_value = 0.95
    nt.links.new(n2.outputs['Fac'], rr.inputs['Value']); nt.links.new(rr.outputs['Result'], p.inputs['Roughness'])
    hm = nt.nodes.new('ShaderNodeMath'); hm.operation = 'ADD'
    nt.links.new(n.outputs['Fac'], hm.inputs[0]); nt.links.new(n2.outputs['Fac'], hm.inputs[1])
    _bump(nt, p, hm.outputs[0], 0.35, 0.01)
    return m


def mat_simple(name, color, rough=0.8, metal=0.0, bump=0.2, nscale=20.0, var=0.15, sss=0.0, emis=None, emis_str=0.0):
    m, nt, p = _mat(name)
    n = _noise(nt, nscale, 6, .55)
    r = _ramp(nt, [(0.2, tuple(c * (1 - var) for c in color)), (0.8, tuple(min(1, c * (1 + var)) for c in color))])
    nt.links.new(n.outputs['Fac'], r.inputs['Fac'])
    nt.links.new(r.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    if sss > 0:
        p.inputs['Subsurface Weight'].default_value = sss
    if emis:
        p.inputs['Emission Color'].default_value = (*emis, 1); p.inputs['Emission Strength'].default_value = emis_str
    if bump > 0: _bump(nt, p, n.outputs['Fac'], bump, 0.01)
    return m


def mat_wood(name='Wood', color=(0.36, 0.22, 0.12), scale=3.0):
    m, nt, p = _mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 8)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'RINGS'; wv.inputs['Scale'].default_value = scale; wv.inputs['Distortion'].default_value = 6; wv.inputs['Detail'].default_value = 3
    nt.links.new(mp.outputs['Vector'], wv.inputs['Vector'])
    r = _ramp(nt, [(0.0, tuple(c * .65 for c in color)), (0.6, color), (1.0, tuple(min(1, c * 1.35) for c in color))])
    nt.links.new(wv.outputs['Fac'], r.inputs['Fac'])
    n = _noise(nt, 8.0, 6, .6)
    col = _mul(nt, r.outputs['Color'], n.outputs['Color'], blend='OVERLAY', fac=0.25)
    nt.links.new(col, p.inputs['Base Color']); p.inputs['Roughness'].default_value = 0.68
    _bump(nt, p, wv.outputs['Fac'], 0.25, 0.005)
    return m


def mat_iron(name='Iron'):
    m, nt, p = _mat(name)
    n = _noise(nt, 5.0, 8, .65)
    rust = _ramp(nt, [(0.55, (0.05, 0.05, 0.055)), (0.7, (0.22, 0.09, 0.04))])
    nt.links.new(n.outputs['Fac'], rust.inputs['Fac'])
    nt.links.new(rust.outputs['Color'], p.inputs['Base Color'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .55; mr.inputs['From Max'].default_value = .7
    mr.inputs['To Min'].default_value = .85; mr.inputs['To Max'].default_value = .1
    nt.links.new(n.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], p.inputs['Metallic'])
    p.inputs['Roughness'].default_value = 0.42
    _bump(nt, p, n.outputs['Fac'], 0.3, 0.01)
    return m


def mat_rice(name='RiceSoup'):
    m, nt, p = _mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping'); nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 55
    nt.links.new(mp.outputs['Vector'], vo.inputs['Vector'])
    r = _ramp(nt, [(0.0, (0.95, 0.94, 0.90)), (0.6, (0.86, 0.84, 0.78)), (1.0, (0.98, 0.97, 0.93))])
    nt.links.new(vo.outputs['Distance'], r.inputs['Fac'])
    nt.links.new(r.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.28; p.inputs['Subsurface Weight'].default_value = 0.25
    p.inputs['Subsurface Radius'].default_value = (0.05, 0.04, 0.03)
    _bump(nt, p, vo.outputs['Distance'], 0.45, 0.004)
    m['map'] = mp.name
    return m


def mat_fire(name='Fire'):
    m, nt, p = _mat(name)
    p.inputs['Base Color'].default_value = (1, .4, .1, 1)
    p.inputs['Emission Color'].default_value = (1.0, 0.45, 0.12, 1); p.inputs['Emission Strength'].default_value = 18
    return m


def mat_steam(name='Steam'):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    vp = nt.nodes.new('ShaderNodeVolumePrincipled'); vp.inputs['Color'].default_value = (.95, .95, .97, 1)
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.2; n.inputs['Detail'].default_value = 4
    nt.links.new(mp.outputs['Vector'], n.inputs['Vector'])
    gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    nt.links.new(tc.outputs['Object'], gr.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .5; mr.inputs['From Max'].default_value = .75; mr.inputs['To Max'].default_value = 1.2
    nt.links.new(n.outputs['Fac'], mr.inputs['Value'])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    nt.links.new(mr.outputs['Result'], mul.inputs[0]); nt.links.new(gr.outputs['Fac'], mul.inputs[1])
    nt.links.new(mul.outputs[0], vp.inputs['Density'])
    nt.links.new(vp.outputs['Volume'], out.inputs['Volume'])
    m['map'] = mp.name
    return m


def mat_ground(name='Ground'):
    m, nt, p = _mat(name)
    n = _noise(nt, 0.6, 8, .6, 'Generated' if False else 'Object')
    n2 = _noise(nt, 9.0, 8, .7)
    r = _ramp(nt, [(0.3, (0.20, 0.14, 0.09)), (0.55, (0.33, 0.25, 0.17)), (0.75, (0.40, 0.33, 0.24))])
    nt.links.new(n.outputs['Fac'], r.inputs['Fac'])
    g = _ramp(nt, [(0.45, (1, 1, 1)), (0.62, (0.55, 0.62, 0.35))])
    nt.links.new(n2.outputs['Fac'], g.inputs['Fac'])
    col = _mul(nt, r.outputs['Color'], g.outputs['Color'], fac=0.6)
    nt.links.new(col, p.inputs['Base Color']); p.inputs['Roughness'].default_value = 0.95
    hm = nt.nodes.new('ShaderNodeMath'); hm.operation = 'ADD'
    nt.links.new(n.outputs['Fac'], hm.inputs[0]); nt.links.new(n2.outputs['Fac'], hm.inputs[1])
    _bump(nt, p, hm.outputs[0], 0.5, 0.03)
    return m


def mat_cloth(name, color):
    m, nt, p = _mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    w1 = nt.nodes.new('ShaderNodeTexWave'); w1.inputs['Scale'].default_value = 120; w1.wave_type = 'BANDS'; w1.bands_direction = 'X'
    w2 = nt.nodes.new('ShaderNodeTexWave'); w2.inputs['Scale'].default_value = 120; w2.wave_type = 'BANDS'; w2.bands_direction = 'Y'
    nt.links.new(tc.outputs['Object'], w1.inputs['Vector']); nt.links.new(tc.outputs['Object'], w2.inputs['Vector'])
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY'
    nt.links.new(w1.outputs['Fac'], mx.inputs[0]); nt.links.new(w2.outputs['Fac'], mx.inputs[1])
    n = _noise(nt, 4, 5, .6)
    r = _ramp(nt, [(0.2, tuple(c * .75 for c in color)), (0.8, color)])
    nt.links.new(n.outputs['Fac'], r.inputs['Fac'])
    nt.links.new(r.outputs['Color'], p.inputs['Base Color']); p.inputs['Roughness'].default_value = 0.92
    p.inputs['Sheen Weight'].default_value = 0.3
    _bump(nt, p, mx.outputs[0], 0.25, 0.003)
    return m


def mat_roof(name='RoofTile', color=(0.10, 0.11, 0.14)):
    return mat_simple(name, color, rough=0.55, bump=0.3, nscale=30, var=0.25)


def mat_leaves(name='Leaves', color=(0.10, 0.22, 0.06)):
    m = mat_simple(name, color, rough=0.6, bump=0.5, nscale=30, var=0.35)
    p = m.node_tree.nodes['Principled BSDF']; p.inputs['Subsurface Weight'].default_value = 0.2
    return m


# ---------------------------------------------------------------- mesh helpers
def link(o, col=None):
    (col or bpy.context.collection).objects.link(o); return o


def mesh_obj(name, bm, mat=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    if mat: me.materials.append(mat)
    return link(o)


def cube(name, size, loc, mat=None, bevel=0.0, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    o = mesh_obj(name, bm, mat); o.location = loc; o.rotation_euler = rot
    if bevel > 0:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'NONE'
    return o


def shade_smooth(o):
    for p in o.data.polygons: p.use_smooth = True


def lathe(name, profile, mat=None, segs=48, thickness=0.0, loc=(0, 0, 0)):
    """profile: list of (r, z) from bottom center outward/up"""
    bm = bmesh.new()
    rings = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in profile])
    for i in range(segs):
        A, B = rings[i], rings[(i + 1) % segs]
        for j in range(len(profile) - 1):
            bm.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
    o = mesh_obj(name, bm, mat); o.location = loc; shade_smooth(o)
    if thickness > 0:
        s = o.modifiers.new('sol', 'SOLIDIFY'); s.thickness = thickness
    return o


def cylinder(name, r, h, loc, mat=None, segs=24, rot=(0, 0, 0), r2=None):
    r2 = r if r2 is None else r2
    return lathe(name, [(0, 0), (r, 0), (r2, h), (0, h)], mat, segs, 0, loc) if True else None


def blob(name, loc, r, mat, sq=(1, 1, 1), noise=0.25, seed=0, subdiv=3):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r)
    o = mesh_obj(name, bm, mat); o.location = loc; o.scale = sq; shade_smooth(o)
    tex = bpy.data.textures.new(name + 'T', 'CLOUDS'); tex.noise_scale = r * 0.6; tex.noise_depth = 2
    d = o.modifiers.new('disp', 'DISPLACE'); d.texture = tex; d.strength = r * noise; d.mid_level = 0.5
    o.modifiers.new('sub', 'SUBSURF').levels = 1
    return o


# ---------------------------------------------------------------- set pieces
def brick_course_wall(name, x0, x1, y, z0, rows, mat, mortar_mat, bl=0.30, bh=0.085, bd=0.15, depth=2, gap=0.012, skip=None, jitter=0.006, top_missing=None):
    """individually modelled bricks (instanced mesh), z up. y = front face plane. Returns list of objects."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * (bl - gap), v.co.y * (bd - gap), v.co.z * (bh - gap)))
    me = bpy.data.meshes.new(name + '_brick'); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    objs = []
    col = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(col)
    # mortar core
    L = x1 - x0; Ht = rows * bh
    mc = cube(name + '_mortar', (L - 0.01, bd * depth - 0.03, Ht - 0.004), ((x0 + x1) / 2, y + bd * depth / 2, z0 + Ht / 2), mortar_mat)
    bpy.context.collection.objects.unlink(mc); col.objects.link(mc)
    bev = None
    for r in range(rows):
        off = (bl / 2) * (r % 2)
        n = int(L / bl) + 2
        for d in range(depth):
            for k in range(n):
                cx = x0 - off + bl / 2 + k * bl
                if cx - bl / 2 < x0 - 1e-6 or cx + bl / 2 > x1 + 1e-6: continue
                if d > 0 and r < rows - 1: continue  # only front + top layer for back depth
                if skip and skip(r, k, cx): continue
                if top_missing and r == rows - 1 and top_missing(cx): continue
                o = bpy.data.objects.new(f'{name}_{r}_{k}_{d}', me)
                o.location = (cx + R.uniform(-jitter, jitter), y + bd / 2 + d * bd + R.uniform(-jitter, jitter) * 1.5, z0 + bh / 2 + r * bh + R.uniform(-jitter, jitter) * .5)
                o.rotation_euler = (R.uniform(-.01, .01), R.uniform(-.01, .01), R.uniform(-.02, .02))
                s = R.uniform(.97, 1.01); o.scale = (R.uniform(.96, 1.01), 1, s)
                col.objects.link(o); objs.append(o)
    me_b = me
    return objs, me_b


def add_bevel_to_mesh(me, width=0.008):
    # bevel via bmesh on shared mesh data (applies to all instances)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=width, segments=2, affect='EDGES', profile=0.5)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True


def bucket(name, loc, mat_wood, mat_iron, mat_fill=None, r=0.17, h=0.30, staves=16):
    objs = []
    for i in range(staves):
        a = 2 * math.pi * i / staves
        w = 2 * math.pi * r / staves * 0.96
        o = cube(f'{name}_st{i}', (w, 0.018, h), (loc[0] + r * math.cos(a), loc[1] + r * math.sin(a), loc[2] + h / 2), mat_wood, 0.003, (0, 0, a + math.pi / 2))
        o.scale = (1, 1, 1 + R.uniform(-.02, .02)); objs.append(o)
    objs.append(cylinder(name + '_bot', r - 0.005, 0.02, (loc[0], loc[1], loc[2] + 0.01), mat_wood))
    for zz in (0.06, h - 0.07):
        objs.append(lathe(name + f'_hoop{zz:.2f}', [(r + 0.012, 0), (r + 0.014, 0.022)], mat_iron, 40, 0.006, (loc[0], loc[1], loc[2] + zz)))
    if mat_fill:
        objs.append(cylinder(name + '_fill', r - 0.01, 0.01, (loc[0], loc[1], loc[2] + h - 0.06), mat_fill, 32))
    return objs


def sack(name, loc, mat, size=0.32, seed=0):
    o = blob(name, (loc[0], loc[1], loc[2] + size * .9), size, mat, (1, .9, 1.25), 0.18, seed)
    t = cylinder(name + '_neck', size * .25, size * .5, (loc[0], loc[1], loc[2] + size * 2.0), mat)
    return [o, t]


def basket(name, loc, mat, r=0.28, h=0.22):
    b = lathe(name, [(0, 0), (r * .8, 0), (r, h), (r * 1.03, h + .01)], mat, 40, 0.012, loc)
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=False, radius=r * 1.03, segments=40)
    rim = mesh_obj(name + '_rim', bm, mat); rim.location = (loc[0], loc[1], loc[2] + h)
    rim.modifiers.new('sk', 'SKIN')
    return [b, rim]


def bamboo_pole(name, base, height, mat, r=0.045, rot=(0, 0, 0)):
    o = cylinder(name, r, height, base, mat, 12)
    o.rotation_euler = rot
    rings = []
    k = 0.4
    while k < height:
        bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=False, radius=r * 1.12, segments=12)
        t = mesh_obj(f'{name}_n{k:.1f}', bm, mat); t.location = (0, 0, k); t.parent = o
        t.modifiers.new('s', 'SKIN'); rings.append(t)
        k += R.uniform(.38, .5)
    return o


def tree(name, loc, h, mat_bark, mat_leaf, seed=0):
    rr = random.Random(seed)
    t = cylinder(name + '_trunk', h * .04, h * .55, loc, mat_bark, 10, r2=h * .025)
    objs = [t]
    for i in range(6):
        objs.append(blob(f'{name}_lf{i}', (loc[0] + rr.uniform(-.25, .25) * h, loc[1] + rr.uniform(-.25, .25) * h, loc[2] + h * rr.uniform(.55, .85)), h * rr.uniform(.18, .26), mat_leaf, (1, 1, .8), .45, seed + i, 3))
    return objs


def terrain(name, size, mat, z=0.0, strength=0.25, subdiv=64):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=subdiv, y_segments=subdiv, size=size / 2)
    o = mesh_obj(name, bm, mat); o.location = (0, 0, z)
    tex = bpy.data.textures.new(name + 'T', 'CLOUDS'); tex.noise_scale = 6
    d = o.modifiers.new('disp', 'DISPLACE'); d.texture = tex; d.strength = strength
    shade_smooth(o)
    return o


def scatter_rocks(name, n, area, mat, zr=(0.02, 0.08), seed=1):
    rr = random.Random(seed); objs = []
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
    me = bpy.data.meshes.new(name + '_rock'); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    for i in range(n):
        o = bpy.data.objects.new(f'{name}{i}', me); link(o)
        s = rr.uniform(*zr)
        o.location = (rr.uniform(area[0], area[1]), rr.uniform(area[2], area[3]), s * .3)
        o.scale = (s * rr.uniform(.8, 1.5), s * rr.uniform(.8, 1.3), s * rr.uniform(.4, .8))
        o.rotation_euler = (rr.uniform(0, 3), rr.uniform(0, 3), rr.uniform(0, 3)); objs.append(o)
    return objs


def mountain(name, loc, r, h, mat, seed=0):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=32, radius1=r, radius2=r * .05, depth=h)
    o = mesh_obj(name, bm, mat); o.location = (loc[0], loc[1], loc[2] + h / 2)
    o.modifiers.new('sub', 'SUBSURF').levels = 2
    tex = bpy.data.textures.new(name + 'T', 'CLOUDS'); tex.noise_scale = r * .25
    d = o.modifiers.new('disp', 'DISPLACE'); d.texture = tex; d.strength = r * .35
    shade_smooth(o)
    return o


def proxy_shadow(name, loc, height=1.7, r=0.22):
    """invisible-to-camera capsule that casts the 2D character's shadow."""
    o = cylinder(name, r, height * .75, loc, None, 12)
    h = blob(name + '_h', (loc[0], loc[1], loc[2] + height * .82), r * 1.25, None, (1, 1, 1), 0, 0, 2)
    for ob in (o, h):
        ob.visible_camera = False; ob.visible_diffuse = False; ob.visible_glossy = False; ob.visible_transmission = False
    return [o, h]


def camera(name, loc, target, lens=32, fstop=4.0, focus=None):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36
    o = bpy.data.objects.new(name, cd); link(o); o.location = loc
    tgt = bpy.data.objects.new(name + '_tgt', None); link(tgt); tgt.location = target
    c = o.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    if focus is not None:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
        f = bpy.data.objects.new(name + '_focus', None); link(f); f.location = focus; cd.dof.focus_object = f
    bpy.context.scene.camera = o
    return o, tgt
