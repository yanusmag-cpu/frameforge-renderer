"""Small Blender helper library (materials, primitives, instancing, camera rigs)."""
import bpy, math, bmesh
from mathutils import Vector, Matrix, Euler

C = bpy.context
D = bpy.data


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def link(ob, col=None):
    (col or C.scene.collection).objects.link(ob)
    return ob


# ------------------------------------------------------------ materials
def mat(name, color=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, emit=None, estr=1.0, alpha=1.0, spec=0.5, coat=0.0):
    m = D.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if 'Specular IOR Level' in b.inputs:
        b.inputs['Specular IOR Level'].default_value = spec
    if coat:
        b.inputs['Coat Weight'].default_value = coat
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = estr
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
    return m


def emission_mat(name, color, strength=5.0):
    m = D.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission')
    e.inputs[0].default_value = (*color, 1); e.inputs[1].default_value = strength
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def node(nt, t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items():
        if k in n.inputs:
            n.inputs[k].default_value = v
        else:
            setattr(n, k, v)
    return n


# ------------------------------------------------------------ geometry
def box(name, x0, x1, y0, y1, z0, z1, material=None, bevel=0.0, segs=2, col=None):
    me = D.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = x0 + (v.co.x + 0.5) * (x1 - x0)
        v.co.y = y0 + (v.co.y + 0.5) * (y1 - y0)
        v.co.z = z0 + (v.co.z + 0.5) * (z1 - z0)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.verts[:] + bm.edges[:], offset=bevel, segments=segs, affect='EDGES', profile=0.5)
    bm.to_mesh(me); bm.free()
    ob = link(D.objects.new(name, me), col)
    if material: me.materials.append(material)
    for p in me.polygons: p.use_smooth = bevel > 0
    return ob


def cyl(name, r, depth, loc, rot=(0, 0, 0), material=None, verts=24, r2=None, col=None, smooth=True, cap=True):
    me = D.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=verts, radius1=r, radius2=(r if r2 is None else r2), depth=depth)
    bm.to_mesh(me); bm.free()
    ob = link(D.objects.new(name, me), col)
    ob.location = loc; ob.rotation_euler = rot
    if material: me.materials.append(material)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return ob


def sphere(name, r, loc, material=None, seg=24, scale=(1, 1, 1), col=None):
    me = D.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    bm.to_mesh(me); bm.free()
    ob = link(D.objects.new(name, me), col)
    ob.location = loc; ob.scale = scale
    if material: me.materials.append(material)
    for p in me.polygons: p.use_smooth = True
    return ob


def torus(name, R, r, loc, rot=(0, 0, 0), material=None, col=None):
    me = D.meshes.new(name); bm = bmesh.new()
    seg, sides = 40, 12
    verts = []
    for i in range(seg):
        a = i / seg * 2 * math.pi
        row = []
        for j in range(sides):
            b = j / sides * 2 * math.pi
            row.append(bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
        verts.append(row)
    for i in range(seg):
        for j in range(sides):
            bm.faces.new((verts[i][j], verts[(i + 1) % seg][j], verts[(i + 1) % seg][(j + 1) % sides], verts[i][(j + 1) % sides]))
    bm.to_mesh(me); bm.free()
    ob = link(D.objects.new(name, me), col)
    ob.location = loc; ob.rotation_euler = rot
    if material: me.materials.append(material)
    for p in me.polygons: p.use_smooth = True
    return ob


def inst(src, name, loc, rot=(0, 0, 0), scale=(1, 1, 1), col=None):
    ob = D.objects.new(name, src.data)
    link(ob, col)
    ob.location = loc; ob.rotation_euler = rot; ob.scale = scale
    return ob


def boolean_cut(target, cutter, apply=True):
    m = target.modifiers.new('cut', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = cutter
    m.solver = 'FLOAT'    # EXACT silently fails on these cutters in Blender 5.3 (left tunnels blocked)
    if apply:
        C.view_layer.objects.active = target
        bpy.ops.object.modifier_apply(modifier=m.name)
    cutter.hide_render = True; cutter.hide_viewport = True


def arch_cutter(name, cx, z0, half_w, spring_h, y0, y1):
    """tunnel opening: box from z0..z0+spring_h plus half cylinder on top, extruded along Y."""
    me = D.meshes.new(name); bm = bmesh.new()
    prof = [(cx - half_w, z0 - 1), (cx + half_w, z0 - 1), (cx + half_w, z0 + spring_h)]
    for i in range(1, 24):
        a = i / 24 * math.pi
        prof.append((cx + half_w * math.cos(a), z0 + spring_h + half_w * math.sin(a)))
    prof.append((cx - half_w, z0 + spring_h))
    f = [bm.verts.new((x, y0, z)) for x, z in prof]
    b = [bm.verts.new((x, y1, z)) for x, z in prof]
    n = len(prof)
    bm.faces.new(f[::-1]); bm.faces.new(b)
    for i in range(n):
        bm.faces.new((f[i], f[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.to_mesh(me); bm.free()
    return link(D.objects.new(name, me))


def look_at(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def key_cam(cam, f, loc, target, lens=None):
    cam.location = loc
    look_at(cam, target)
    cam.keyframe_insert('location', frame=f)
    cam.keyframe_insert('rotation_euler', frame=f)
    if lens:
        cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=f)


def point_light(name, loc, power, color, radius=0.1, col=None):
    l = D.lights.new(name, 'POINT'); l.energy = power; l.color = color; l.shadow_soft_size = radius
    ob = link(D.objects.new(name, l), col); ob.location = loc
    return ob


def smoothstep(a, b, t):
    t = min(1.0, max(0.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def sprite_plane(name, seq_first_png, nframes, height, aspect=0.5, loc=(0, 0, 0), emit_mix=0.7, cam=None):
    """vertical card (origin at feet) carrying a PNG sequence; locked-tracks the camera."""
    w = height * aspect
    me = D.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new(v) for v in [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, height), (-w / 2, 0, height)]]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new()
    for lp, co in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        lp[uv].uv = co
    bm.to_mesh(me); bm.free()
    ob = link(D.objects.new(name, me)); ob.location = loc
    img = D.images.load(seq_first_png); img.source = 'SEQUENCE'
    m = D.materials.new(name + '_m'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img; tex.interpolation = 'Cubic'
    tex.image_user.frame_duration = nframes; tex.image_user.frame_start = 1
    tex.image_user.use_auto_refresh = True; tex.image_user.use_cyclic = False
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[1].default_value = 1.0
    df = nt.nodes.new('ShaderNodeBsdfDiffuse')
    mix = nt.nodes.new('ShaderNodeMixShader'); mix.inputs[0].default_value = emit_mix
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix2 = nt.nodes.new('ShaderNodeMixShader')
    L = nt.links.new
    L(tex.outputs['Color'], em.inputs[0]); L(tex.outputs['Color'], df.inputs[0])
    L(df.outputs[0], mix.inputs[1]); L(em.outputs[0], mix.inputs[2])
    L(tex.outputs['Alpha'], mix2.inputs[0]); L(tr.outputs[0], mix2.inputs[1]); L(mix.outputs[0], mix2.inputs[2])
    L(mix2.outputs[0], out.inputs[0])
    me.materials.append(m)
    if cam:
        c = ob.constraints.new('LOCKED_TRACK'); c.target = cam
        c.track_axis = 'TRACK_NEGATIVE_Y'; c.lock_axis = 'LOCK_Z'
    return ob


def setup_render(res=(540, 960), samples=24, fps=30, frames=(1, 150), mblur=0.5):
    s = C.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.05
    s.cycles.use_denoising = True
    try:
        s.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 2
    s.cycles.transmission_bounces = 4; s.cycles.transparent_max_bounces = 12
    s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False
    s.cycles.blur_glossy = 1.0
    s.render.resolution_x, s.render.resolution_y = res
    s.render.resolution_percentage = 100
    s.render.fps = fps
    s.frame_start, s.frame_end = frames
    s.render.use_motion_blur = mblur > 0
    s.render.motion_blur_shutter = mblur
    s.render.image_settings.file_format = 'PNG'
    s.render.film_transparent = False
    for vt in ('AgX', 'Filmic', 'Standard'):
        try:
            s.view_settings.view_transform = vt; break
        except Exception:
            continue
    for lk in ('AgX - Medium High Contrast', 'AgX - Punchy', 'Medium High Contrast', 'None'):
        try:
            s.view_settings.look = lk; break
        except Exception:
            continue
    s.render.use_persistent_data = True
