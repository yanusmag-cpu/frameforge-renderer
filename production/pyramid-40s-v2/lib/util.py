"""Geometry, material and animation helpers shared by every builder."""
import bpy, bmesh, math
from mathutils import Vector, Matrix, Euler
import config as C

# ------------------------------------------------------------------ colour
def hexc(h, a=1.0):
    h = h.lstrip("#")
    rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return (*lin, a)

def shade(col, f):
    return (col[0] * f, col[1] * f, col[2] * f, 1.0)

# ------------------------------------------------------------------ collections
def coll(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c

# ------------------------------------------------------------------ haze group
def haze_group():
    ng = bpy.data.node_groups.get("Haze")
    if ng:
        return ng
    ng = bpy.data.node_groups.new("Haze", "ShaderNodeTree")
    ng.interface.new_socket("Shader", in_out="INPUT", socket_type="NodeSocketShader")
    ng.interface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    n, l = ng.nodes, ng.links
    gi, go = n.new("NodeGroupInput"), n.new("NodeGroupOutput")
    cam = n.new("ShaderNodeCameraData")
    mr = n.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value = C.HAZE_NEAR
    mr.inputs["From Max"].default_value = C.HAZE_FAR
    mr.inputs["To Max"].default_value = C.HAZE_MAX
    em = n.new("ShaderNodeEmission"); em.inputs["Color"].default_value = hexc(C.PAL["haze"])
    mix = n.new("ShaderNodeMixShader")
    l.new(cam.outputs["View Distance"], mr.inputs["Value"])
    l.new(mr.outputs["Result"], mix.inputs[0])
    l.new(gi.outputs[0], mix.inputs[1]); l.new(em.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], go.inputs[0])
    return ng

def _finish(mat, shader_out, haze=True):
    nt = mat.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    if haze:
        g = nt.nodes.new("ShaderNodeGroup"); g.node_tree = haze_group()
        nt.links.new(shader_out, g.inputs[0]); nt.links.new(g.outputs[0], out.inputs["Surface"])
    else:
        nt.links.new(shader_out, out.inputs["Surface"])

def _new_mat(name):
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    return m, nt

_MATS = {}
def mat(name, color, rough=0.7, var=0.10, scale=3.0, spec=0.2, haze=True, emit=0.0,
        bump=0.0, metal=0.0, ramp=None, wave=None, ripple=0.0):
    """Stylised principled material. ramp = [(pos, hex)] for custom noise ramps,
    wave = dict(scale, axis) for strata / stripes."""
    if name in _MATS:
        return _MATS[name]
    m, nt = _new_mat(name)
    N, L = nt.nodes, nt.links
    bs = N.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    try: bs.inputs["Specular IOR Level"].default_value = spec
    except Exception: pass
    base = hexc(color)
    tc = N.new("ShaderNodeTexCoord")
    tex = None
    if wave:
        tex = N.new("ShaderNodeTexWave"); tex.bands_direction = wave.get("axis", "Z")
        tex.inputs["Scale"].default_value = wave.get("scale", 2.0)
        tex.inputs["Distortion"].default_value = wave.get("dist", 4.0)
        tex.inputs["Detail"].default_value = 2.0
    elif var > 0 or ramp:
        tex = N.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value = scale
        tex.inputs["Detail"].default_value = 4.0
    if tex:
        L.new(tc.outputs["Object"], tex.inputs["Vector"])
        cr = N.new("ShaderNodeValToRGB")
        els = cr.color_ramp.elements
        stops = [(p, hexc(h)) for p, h in ramp] if ramp else [(0.3, shade(base, 1 - var)), (0.7, shade(base, 1 + var))]
        els[0].position, els[0].color = stops[0]
        els[1].position, els[1].color = stops[-1]
        for p, c in stops[1:-1]:
            e = els.new(p); e.color = c
        L.new(tex.outputs["Fac"], cr.inputs["Fac"]); L.new(cr.outputs["Color"], bs.inputs["Base Color"])
        if bump:
            b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump
            src = tex.outputs["Fac"]
            if ripple:
                wv = N.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = ripple
                wv.inputs["Distortion"].default_value = 6.0; wv.bands_direction = "Y"
                L.new(tc.outputs["Object"], wv.inputs["Vector"]); src = wv.outputs["Fac"]
                cm = N.new("ShaderNodeMix"); cm.data_type = "RGBA"; cm.blend_type = "MULTIPLY"
                cm.inputs["Factor"].default_value = 0.35
                L.new(cr.outputs["Color"], cm.inputs["A"]); L.new(wv.outputs["Color"], cm.inputs["B"])
                L.new(cm.outputs["Result"], bs.inputs["Base Color"])
            L.new(src, b.inputs["Height"]); L.new(b.outputs["Normal"], bs.inputs["Normal"])
    else:
        bs.inputs["Base Color"].default_value = base
    if emit:
        bs.inputs["Emission Color"].default_value = base
        bs.inputs["Emission Strength"].default_value = emit
    _finish(m, bs.outputs[0], haze)
    _MATS[name] = m
    return m

def emit_mat(name, color, strength=1.0, haze=False):
    if name in _MATS:
        return _MATS[name]
    m, nt = _new_mat(name)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = hexc(color); e.inputs["Strength"].default_value = strength
    _finish(m, e.outputs[0], haze)
    _MATS[name] = m
    return m

def ink_mat():
    """Inverted-hull outline: black where the hull faces the camera's back side."""
    if "INK" in _MATS:
        return _MATS["INK"]
    m, nt = _new_mat("INK")
    N, L = nt.nodes, nt.links
    geo = N.new("ShaderNodeNewGeometry")
    tr = N.new("ShaderNodeBsdfTransparent")
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = hexc(C.PAL["ink"])
    g = N.new("ShaderNodeGroup"); g.node_tree = haze_group()
    L.new(em.outputs[0], g.inputs[0])
    mix = N.new("ShaderNodeMixShader")
    L.new(geo.outputs["Backfacing"], mix.inputs[0])
    L.new(g.outputs[0], mix.inputs[1]); L.new(tr.outputs[0], mix.inputs[2])
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
    L.new(mix.outputs[0], out.inputs["Surface"])
    m.use_backface_culling = True
    for attr in ("use_backface_culling_shadow",):
        if hasattr(m, attr): setattr(m, attr, True)
    _MATS["INK"] = m
    return m

# ------------------------------------------------------------------ meshes
def _bm_to_obj(name, bm, material, coll_, smooth):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    if smooth:
        me.shade_smooth()
    if material:
        me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    (coll_ or bpy.context.scene.collection).objects.link(ob)
    return ob

def _place(ob, loc, rot, parent, outline, bevel):
    ob.location = loc
    ob.rotation_euler = Euler([math.radians(a) for a in rot])
    if parent:
        ob.parent = parent
    if bevel:
        b = ob.modifiers.new("Bevel", "BEVEL"); b.width = bevel; b.segments = 2
        b.limit_method = "ANGLE"
    if outline:
        add_outline(ob, outline)
    return ob

def add_outline(ob, t):
    ob.data.materials.append(ink_mat())
    s = ob.modifiers.new("Outline", "SOLIDIFY")
    s.thickness = t; s.offset = 1.0; s.use_flip_normals = True; s.use_rim = False
    s.material_offset = len(ob.data.materials) - 1

def box(name, size, loc=(0, 0, 0), m=None, rot=(0, 0, 0), parent=None, outline=0.0,
        bevel=0.0, coll_=None, smooth=False):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    return _place(_bm_to_obj(name, bm, m, coll_, smooth), loc, rot, parent, outline, bevel)

def sphere(name, radii, loc=(0, 0, 0), m=None, rot=(0, 0, 0), parent=None, outline=0.0,
           seg=24, rings=14, coll_=None, offset=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    bmesh.ops.scale(bm, vec=Vector(radii), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(offset), verts=bm.verts)
    return _place(_bm_to_obj(name, bm, m, coll_, True), loc, rot, parent, outline, 0)

def cyl(name, r1, r2, depth, loc=(0, 0, 0), m=None, rot=(0, 0, 0), parent=None, outline=0.0,
        seg=16, coll_=None, offset=(0, 0, 0), smooth=True, squash=1.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg,
                          radius1=r1, radius2=r2, depth=depth)
    if squash != 1.0:
        bmesh.ops.scale(bm, vec=Vector((1, squash, 1)), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(offset), verts=bm.verts)
    ob = _bm_to_obj(name, bm, m, coll_, smooth)
    return _place(ob, loc, rot, parent, outline, 0)

def empty(name, loc=(0, 0, 0), parent=None, coll_=None, rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    (coll_ or bpy.context.scene.collection).objects.link(e)
    e.location = loc; e.rotation_euler = Euler([math.radians(a) for a in rot])
    e.empty_display_size = 0.1
    if parent: e.parent = parent
    return e

def between(name, p0, p1, r, m, coll_=None, outline=0.0, parent=None, seg=10):
    """Cylinder from p0 to p1 (ropes, poles, logs)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    ob = cyl(name, r, r, d.length, m=m, coll_=coll_, outline=outline, seg=seg, parent=parent)
    ob.location = (p0 + p1) / 2
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return ob

# ------------------------------------------------------------------ animation
def key(ob, path, frame, value=None, interp="BEZIER", index=-1):
    prefs = bpy.context.preferences.edit
    prefs.keyframe_new_interpolation_type = interp
    if value is not None:
        setattr(ob, path, value)
    ob.keyframe_insert(data_path=path, frame=frame, index=index)

def hide_outside(ob, start, end):
    """Only renders between start..end (used for camera-locked overlays)."""
    for f, v in ((1, True), (start, False), (end + 1, True)):
        if f < 1: continue
        ob.hide_render = v; ob.hide_viewport = v
        key(ob, "hide_render", f, interp="CONSTANT")
        key(ob, "hide_viewport", f, interp="CONSTANT")

# ------------------------------------------------------------------ stylised stone / sand
def stone_mat(name, stops, scale=2.0, wave=None, brick=None, cracks=0.0, violet=0.55, rim=0.10,
              shadow_col="#4A3E78", grime=0.0):
    """Eevee 'stylised realism' surface: painted noise/strata colour, optional carved block
    seams (brick) and hairline cracks, warm lit faces + cool violet shadows + warm edge rim.
    (Uses Shader-to-RGB, which is Eevee-only - the project renders in Eevee.)"""
    if name in _MATS:
        return _MATS[name]
    m, nt = _new_mat(name)
    N, L = nt.nodes, nt.links
    tc = N.new("ShaderNodeTexCoord")
    if wave:
        tex = N.new("ShaderNodeTexWave"); tex.bands_direction = wave.get("axis", "Z")
        tex.inputs["Scale"].default_value = wave.get("scale", 1.0)
        tex.inputs["Distortion"].default_value = wave.get("dist", 5.0)
        tex.inputs["Detail"].default_value = 3.0
    else:
        tex = N.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value = scale
        tex.inputs["Detail"].default_value = 5.0
    L.new(tc.outputs["Object"], tex.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB"); els = cr.color_ramp.elements
    els[0].position, els[0].color = stops[0][0], hexc(stops[0][1])
    els[1].position, els[1].color = stops[-1][0], hexc(stops[-1][1])
    for p, h in stops[1:-1]:
        e = els.new(p); e.color = hexc(h)
    L.new(tex.outputs["Fac"], cr.inputs["Fac"])
    col = cr.outputs["Color"]
    # large soft colour drift so faces never look flat
    big = N.new("ShaderNodeTexNoise"); big.inputs["Scale"].default_value = scale * 0.15
    L.new(tc.outputs["Object"], big.inputs["Vector"])
    drift = N.new("ShaderNodeMix"); drift.data_type = "RGBA"; drift.blend_type = "OVERLAY"
    drift.inputs["Factor"].default_value = 0.35
    L.new(col, drift.inputs["A"]); L.new(big.outputs["Color"], drift.inputs["B"]); col = drift.outputs["Result"]
    def darken(c, fac_socket, amount):
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
        mx.inputs["B"].default_value = (amount, amount * 0.95, amount * 0.92, 1)
        L.new(fac_socket, mx.inputs["Factor"]); L.new(c, mx.inputs["A"])
        return mx.outputs["Result"]
    if brick:   # carved seams: U = X + Y (wraps around vertical faces), V = Z
        sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
        add = N.new("ShaderNodeMath"); add.operation = "ADD"
        L.new(sep.outputs["X"], add.inputs[0]); L.new(sep.outputs["Y"], add.inputs[1])
        cmb = N.new("ShaderNodeCombineXYZ")
        L.new(add.outputs[0], cmb.inputs["X"]); L.new(sep.outputs["Z"], cmb.inputs["Y"])
        bt = N.new("ShaderNodeTexBrick")
        bt.inputs["Scale"].default_value = 1.0
        bt.inputs["Brick Width"].default_value = brick[0]; bt.inputs["Row Height"].default_value = brick[1]
        bt.inputs["Mortar Size"].default_value = brick[2]; bt.inputs["Mortar Smooth"].default_value = 0.3
        bt.inputs["Color1"].default_value = (1, 1, 1, 1); bt.inputs["Color2"].default_value = (0.86, 0.84, 0.8, 1)
        bt.inputs["Mortar"].default_value = (0.4, 0.36, 0.33, 1)
        L.new(cmb.outputs[0], bt.inputs["Vector"])
        mb = N.new("ShaderNodeMix"); mb.data_type = "RGBA"; mb.blend_type = "MULTIPLY"
        mb.inputs["Factor"].default_value = 1.0
        L.new(col, mb.inputs["A"]); L.new(bt.outputs["Color"], mb.inputs["B"]); col = mb.outputs["Result"]
    if cracks:
        vo = N.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"
        vo.inputs["Scale"].default_value = cracks
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = cracks * 4
        L.new(tc.outputs["Object"], nz.inputs["Vector"])
        warp = N.new("ShaderNodeVectorMath"); warp.operation = "ADD"
        L.new(tc.outputs["Object"], warp.inputs[0]); L.new(nz.outputs["Color"], warp.inputs[1])
        L.new(warp.outputs[0], vo.inputs["Vector"])
        line = N.new("ShaderNodeMapRange"); line.inputs["From Min"].default_value = 0.0
        line.inputs["From Max"].default_value = 0.025; line.inputs["To Min"].default_value = 1.0
        line.inputs["To Max"].default_value = 0.0
        L.new(vo.outputs["Distance"], line.inputs["Value"])
        mask = N.new("ShaderNodeTexNoise"); mask.inputs["Scale"].default_value = cracks * 0.35
        L.new(tc.outputs["Object"], mask.inputs["Vector"])
        mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.52
        mr.inputs["From Max"].default_value = 0.6
        L.new(mask.outputs["Fac"], mr.inputs["Value"])
        mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
        L.new(line.outputs["Result"], mul.inputs[0]); L.new(mr.outputs["Result"], mul.inputs[1])
        col = darken(col, mul.outputs[0], 0.35)
    if grime:   # darker weathering low on surfaces
        sep2 = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep2.inputs[0])
        g = N.new("ShaderNodeMapRange"); g.inputs["From Min"].default_value = -grime
        g.inputs["From Max"].default_value = 0.0; g.inputs["To Min"].default_value = 0.0
        g.inputs["To Max"].default_value = 0.0
        g.inputs["From Min"].default_value = -1.0; g.inputs["From Max"].default_value = -1.0 + grime
        g.inputs["To Min"].default_value = 0.45; g.inputs["To Max"].default_value = 0.0
        L.new(sep2.outputs["Z"], g.inputs["Value"])
        col = darken(col, g.outputs["Result"], 0.7)
    # lighting -> warm lit / violet shadow
    dif = N.new("ShaderNodeBsdfDiffuse"); L.new(col, dif.inputs["Color"])
    s2r = N.new("ShaderNodeShaderToRGB"); L.new(dif.outputs[0], s2r.inputs[0])
    bw = N.new("ShaderNodeRGBToBW"); L.new(s2r.outputs["Color"], bw.inputs[0])
    sf = N.new("ShaderNodeMapRange"); sf.inputs["From Min"].default_value = 0.02
    sf.inputs["From Max"].default_value = 0.35; sf.inputs["To Min"].default_value = violet
    sf.inputs["To Max"].default_value = 0.0
    L.new(bw.outputs[0], sf.inputs["Value"])
    vm = N.new("ShaderNodeMix"); vm.data_type = "RGBA"; vm.blend_type = "SCREEN"
    vm.inputs["B"].default_value = hexc(shadow_col)
    L.new(sf.outputs["Result"], vm.inputs["Factor"]); L.new(s2r.outputs["Color"], vm.inputs["A"])
    out_col = vm.outputs["Result"]
    if rim:
        lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.25
        rm = N.new("ShaderNodeMix"); rm.data_type = "RGBA"; rm.blend_type = "ADD"
        rm.inputs["B"].default_value = hexc("#FFB46A")
        rf = N.new("ShaderNodeMath"); rf.operation = "MULTIPLY"; rf.inputs[1].default_value = rim
        L.new(lw.outputs["Fresnel"], rf.inputs[0]); L.new(rf.outputs[0], rm.inputs["Factor"])
        L.new(out_col, rm.inputs["A"]); out_col = rm.outputs["Result"]
    em = N.new("ShaderNodeEmission"); L.new(out_col, em.inputs["Color"])
    _finish(m, em.outputs[0], True)
    _MATS[name] = m
    return m
