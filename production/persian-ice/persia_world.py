"""Ancient Persia, built for 'How Ancient Persians Made Ice in the Desert'.
Sets: desert village + yakhchal exterior (x=0), qanat tunnel (QAN), night ice pools + shade wall (ICE),
yakhchal interior with ice pit (IN), wall cut-away (CUT), royal palace iwan (PAL).
Textured PBR look + geometry-attached ink on every 3D object. 2D cast on camera-facing cards; 3D props
locked to their hands, 3D headwear (turbans, felt cap, crown) and cape riding their heads/shoulders.
python3 persia_world.py CAST_DIR OUT.blend"""
import sys, os, math, json, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'lib'))
import bpy, bmesh
from mathutils import Vector, Matrix
from blib import *
from trainlook import toon, toon_bands, surface
import outline
from persia_story import *

CAST, OUTB = sys.argv[1], sys.argv[2]
RND = random.Random(7)
reset()
setup_render((432, 768), 2, frames=(1, NF), mblur=0.0)
SC = C.scene
SC.view_settings.view_transform = 'AgX'
try: SC.view_settings.look = 'AgX - Punchy'
except Exception: pass
SC.view_settings.exposure = 0.05
NOL = D.collections.new('NOLINE'); SC.collection.children.link(NOL)


def nol(o):
    for c in list(o.users_collection): c.objects.unlink(o)
    NOL.objects.link(o); return o


# ================================================================ palette: sun-baked earth, turquoise + lapis tile, gold, crimson
M = {k: toon(k, c) for k, c in [
    ('sand', (0.97, 0.78, 0.5)), ('ochre_plaster', (0.95, 0.7, 0.45)), ('cream_plaster', (0.98, 0.88, 0.7)),
    ('terra_plaster', (0.86, 0.5, 0.32)), ('clay', (0.82, 0.5, 0.3)), ('stone', (0.82, 0.72, 0.6)), ('stoned', (0.6, 0.5, 0.42)),
    ('wood', (0.6, 0.36, 0.17)), ('woodd', (0.36, 0.2, 0.1)), ('gold', (1.0, 0.76, 0.2)), ('iron', (0.3, 0.3, 0.34)),
    ('cloth_red', (0.85, 0.15, 0.14)), ('cloth_blue', (0.12, 0.35, 0.8)), ('cloth_teal', (0.1, 0.6, 0.62)),
    ('cloth_yel', (1.0, 0.75, 0.2)), ('cloth_cream', (0.98, 0.94, 0.85)), ('cloth_purple', (0.5, 0.12, 0.45)),
    ('cloth_crimson', (0.72, 0.06, 0.12)), ('leaf', (0.3, 0.58, 0.2)), ('leafd', (0.18, 0.4, 0.15)), ('marble', (0.95, 0.92, 0.86)),
    ('dark', (0.12, 0.07, 0.07)), ('snow_plaster', (0.97, 0.98, 1.0)), ('hill', (0.78, 0.55, 0.32)), ('rock_stone', (0.62, 0.46, 0.34)),
    ('egg_marble', (0.98, 0.95, 0.88)), ('lime_plaster', (0.97, 0.97, 0.94)), ('ash_stone', (0.45, 0.44, 0.44)), ('hair_cloth', (0.9, 0.88, 0.82)),
    ('fruit_red', (0.9, 0.12, 0.15)), ('fruit_or', (1.0, 0.55, 0.1)), ('fruit_gr', (0.45, 0.75, 0.2)), ('pom', (0.75, 0.05, 0.15))]}


def brickmat(name, base, mortar, scale=4.0, rows=0.45, emitc=None):
    """sun-dried mud brick / glazed tile: brick texture colour + bump."""
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    g = node(nt, 'ShaderNodeNewGeometry')
    br = node(nt, 'ShaderNodeTexBrick'); br.inputs['Scale'].default_value = scale; br.inputs['Mortar Size'].default_value = 0.025
    br.inputs['Color1'].default_value = (*base, 1); br.inputs['Color2'].default_value = (*[c * 0.88 for c in base], 1)
    br.inputs['Mortar'].default_value = (*mortar, 1); br.inputs['Row Height'].default_value = rows
    sp_ = node(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'], sp_.inputs[0])
    ad_ = node(nt, 'ShaderNodeMath', operation='ADD'); nt.links.new(sp_.outputs[0], ad_.inputs[0]); nt.links.new(sp_.outputs[1], ad_.inputs[1])
    cmb = node(nt, 'ShaderNodeCombineXYZ'); nt.links.new(ad_.outputs[0], cmb.inputs[0]); nt.links.new(sp_.outputs[2], cmb.inputs[1])
    nt.links.new(cmb.outputs[0], br.inputs['Vector'])               # bricks run horizontally on every wall
    n = node(nt, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 6.0
    nt.links.new(g.outputs['Position'], n.inputs['Vector'])
    mx = node(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='OVERLAY'); mx.inputs['Factor'].default_value = 0.15
    nt.links.new(br.outputs['Color'], mx.inputs['A']); nt.links.new(n.outputs['Color'], mx.inputs['B'])
    nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    bp = node(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.45; bp.inputs['Distance'].default_value = 0.03
    nt.links.new(br.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.85 if emitc is None else 0.25
    if emitc is not None: b.inputs['Coat Weight'].default_value = 0.5
    return m


ADOBE = brickmat('adobe', (0.9, 0.6, 0.36), (0.74, 0.5, 0.32), 2.4, 0.42)
ADOBE2 = brickmat('adobe2', (0.95, 0.74, 0.46), (0.8, 0.58, 0.38), 2.4, 0.42)
DOMEB = brickmat('domebrick', (0.88, 0.56, 0.32), (0.66, 0.42, 0.25), 1.6, 0.5)
TILE_T = brickmat('tile_turq', (0.08, 0.62, 0.72), (0.96, 0.93, 0.84), 9.0, 0.5, emitc=1)
TILE_L = brickmat('tile_lapis', (0.08, 0.2, 0.68), (1.0, 0.78, 0.25), 9.0, 0.5, emitc=1)
ROCK = surface('rock_tunnel', (0.66, 0.48, 0.34), (0.42, 0.29, 0.2), 2.2)
PAVE = surface('pave_stone', (0.9, 0.76, 0.56), (0.66, 0.52, 0.36), 1.6)
MARBLE_FL = surface('marble_floor', (0.95, 0.93, 0.88), (0.12, 0.38, 0.55), 1.0, 'checker')


def flat(name, col, rough=0.4, emit=0.0, alpha=1.0, trans=0.0):
    m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    if alpha < 1: b.inputs['Alpha'].default_value = alpha
    if trans: b.inputs['Transmission Weight'].default_value = trans
    return m


ICEM = flat('ice', (0.72, 0.9, 1.0), 0.08, 0.18, trans=0.35)
ICEM.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = 1.0
WATER = flat('water', (0.25, 0.6, 0.85), 0.05, 0.0, trans=0.5)
FLAME = emission_mat('flame', (1.0, 0.55, 0.15), 30)


def shaft_mat(name, col, a):
    m = D.materials.new(name); m.use_nodes = True; nt_ = m.node_tree; nt_.nodes.clear()
    o_ = node(nt_, 'ShaderNodeOutputMaterial'); e_ = node(nt_, 'ShaderNodeEmission'); e_.inputs[0].default_value = (*col, 1); e_.inputs[1].default_value = 1.5
    t_ = node(nt_, 'ShaderNodeBsdfTransparent'); mx_ = node(nt_, 'ShaderNodeMixShader'); mx_.inputs[0].default_value = a
    nt_.links.new(t_.outputs[0], mx_.inputs[1]); nt_.links.new(e_.outputs[0], mx_.inputs[2]); nt_.links.new(mx_.outputs[0], o_.inputs[0])
    return m
GLOWW = emission_mat('glow_warm', (1.0, 0.7, 0.35), 8)


def carpet(name, a, b_, c_):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = node(nt, 'ShaderNodeTexCoord')
    w = node(nt, 'ShaderNodeTexWave', wave_type='RINGS'); w.inputs['Scale'].default_value = 3.0; w.inputs['Distortion'].default_value = 2.0
    nt.links.new(tc.outputs['UV'], w.inputs['Vector'])
    ck = node(nt, 'ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = 14.0
    ck.inputs['Color1'].default_value = (*a, 1); ck.inputs['Color2'].default_value = (*b_, 1)
    nt.links.new(tc.outputs['UV'], ck.inputs['Vector'])
    mx = node(nt, 'ShaderNodeMix', data_type='RGBA'); mx.inputs['B'].default_value = (*c_, 1)
    gt = node(nt, 'ShaderNodeMath', operation='GREATER_THAN'); gt.inputs[1].default_value = 0.72
    nt.links.new(w.outputs['Fac'], gt.inputs[0]); nt.links.new(gt.outputs[0], mx.inputs['Factor']); nt.links.new(ck.outputs['Color'], mx.inputs['A'])
    nt.links.new(mx.outputs['Result'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.9
    b.inputs['Sheen Weight'].default_value = 0.6
    return m


RUG1 = carpet('rug1', (0.72, 0.06, 0.1), (0.55, 0.04, 0.08), (1.0, 0.75, 0.25))
RUG2 = carpet('rug2', (0.1, 0.22, 0.6), (0.06, 0.14, 0.45), (0.95, 0.85, 0.6))
RUG3 = carpet('rug3', (0.85, 0.45, 0.1), (0.6, 0.25, 0.06), (0.15, 0.4, 0.75))
RUGS = [RUG1, RUG2, RUG3]
CLOTHS = [M[k] for k in ('cloth_red', 'cloth_blue', 'cloth_teal', 'cloth_yel', 'cloth_cream', 'cloth_purple')]


def stripes(name, a, b_, w=0.25):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    g = node(nt, 'ShaderNodeNewGeometry'); sp = node(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'], sp.inputs[0])
    md = node(nt, 'ShaderNodeMath', operation='PINGPONG'); md.inputs[1].default_value = w
    ad = node(nt, 'ShaderNodeMath', operation='ADD'); nt.links.new(sp.outputs[0], ad.inputs[0]); nt.links.new(sp.outputs[1], ad.inputs[1])
    nt.links.new(ad.outputs[0], md.inputs[0])
    gt = node(nt, 'ShaderNodeMath', operation='GREATER_THAN'); gt.inputs[1].default_value = w / 2
    nt.links.new(md.outputs[0], gt.inputs[0])
    mx = node(nt, 'ShaderNodeMix', data_type='RGBA'); mx.inputs['A'].default_value = (*a, 1); mx.inputs['B'].default_value = (*b_, 1)
    nt.links.new(gt.outputs[0], mx.inputs['Factor']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.85; b.inputs['Sheen Weight'].default_value = 0.5
    return m


AWN = [stripes('awn_rw', (0.88, 0.14, 0.12), (0.98, 0.94, 0.85)), stripes('awn_bw', (0.1, 0.4, 0.82), (0.98, 0.94, 0.85)),
       stripes('awn_yt', (1.0, 0.72, 0.15), (0.1, 0.6, 0.62))]

# ================================================================ sky: painted day sky with clouds + starry night, keyed by NIGHT
wd = D.worlds.new('w'); SC.world = wd; wd.use_nodes = True; nt = wd.node_tree; bg = nt.nodes['Background']
tc = node(nt, 'ShaderNodeTexCoord'); spx = node(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], spx.inputs[0])
rmp = node(nt, 'ShaderNodeValToRGB'); nt.links.new(spx.outputs[2], rmp.inputs[0])
rmp.color_ramp.elements[0].position = 0.0; rmp.color_ramp.elements[0].color = (1.0, 0.82, 0.58, 1)
e2 = rmp.color_ramp.elements.new(0.06); e2.color = (0.6, 0.82, 1.0, 1)
e3 = rmp.color_ramp.elements.new(0.25); e3.color = (0.2, 0.55, 1.0, 1)
rmp.color_ramp.elements[1].position = 0.65; rmp.color_ramp.elements[1].color = (0.04, 0.24, 0.8, 1)
dirn = node(nt, 'ShaderNodeVectorMath', operation='MULTIPLY'); dirn.inputs[1].default_value = (1.0, 1.0, 3.2)
nt.links.new(tc.outputs['Generated'], dirn.inputs[0])
cn = node(nt, 'ShaderNodeTexNoise'); cn.inputs['Scale'].default_value = 2.2; cn.inputs['Detail'].default_value = 5.0; cn.inputs['Roughness'].default_value = 0.55
nt.links.new(dirn.outputs[0], cn.inputs['Vector'])
cr = node(nt, 'ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.58; cr.color_ramp.elements[1].position = 0.66
nt.links.new(cn.outputs['Fac'], cr.inputs[0])
band = node(nt, 'ShaderNodeMapRange'); band.inputs['From Min'].default_value = 0.04; band.inputs['From Max'].default_value = 0.16
nt.links.new(spx.outputs[2], band.inputs['Value'])
cm = node(nt, 'ShaderNodeMath', operation='MULTIPLY'); nt.links.new(cr.outputs[0], cm.inputs[0]); nt.links.new(band.outputs[0], cm.inputs[1])
ccol = node(nt, 'ShaderNodeMix', data_type='RGBA'); ccol.inputs['A'].default_value = (0.85, 0.8, 0.95, 1); ccol.inputs['B'].default_value = (1.0, 0.98, 0.94, 1)
nt.links.new(cn.outputs['Fac'], ccol.inputs['Factor'])
day = node(nt, 'ShaderNodeMix', data_type='RGBA'); nt.links.new(cm.outputs[0], day.inputs['Factor'])
nt.links.new(rmp.outputs[0], day.inputs['A']); nt.links.new(ccol.outputs['Result'], day.inputs['B'])
dotn = node(nt, 'ShaderNodeVectorMath', operation='DOT_PRODUCT'); dotn.inputs[1].default_value = (-0.45, -0.55, 0.7)
nt.links.new(tc.outputs['Generated'], dotn.inputs[0])
gl = node(nt, 'ShaderNodeMath', operation='POWER'); nt.links.new(dotn.outputs['Value'], gl.inputs[0]); gl.inputs[1].default_value = 14.0
glc = node(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='ADD'); nt.links.new(gl.outputs[0], glc.inputs['Factor'])
nt.links.new(day.outputs['Result'], glc.inputs['A']); glc.inputs['B'].default_value = (1.0, 0.8, 0.45, 1)
# night: deep blue gradient + twinkling stars + milky band
nr = node(nt, 'ShaderNodeValToRGB'); nt.links.new(spx.outputs[2], nr.inputs[0])
nr.color_ramp.elements[0].position = 0.0; nr.color_ramp.elements[0].color = (0.12, 0.1, 0.3, 1)
nr.color_ramp.elements[1].position = 0.5; nr.color_ramp.elements[1].color = (0.01, 0.02, 0.09, 1)
st = node(nt, 'ShaderNodeTexVoronoi'); st.inputs['Scale'].default_value = 260.0
nt.links.new(tc.outputs['Generated'], st.inputs['Vector'])
sr = node(nt, 'ShaderNodeMapRange'); sr.inputs['From Min'].default_value = 0.08; sr.inputs['From Max'].default_value = 0.0
nt.links.new(st.outputs['Distance'], sr.inputs['Value'])
sp2 = node(nt, 'ShaderNodeMath', operation='POWER'); sp2.inputs[1].default_value = 6.0; nt.links.new(sr.outputs[0], sp2.inputs[0])
sm_ = node(nt, 'ShaderNodeMath', operation='MULTIPLY'); sm_.inputs[1].default_value = 3.0; nt.links.new(sp2.outputs[0], sm_.inputs[0])
nmix = node(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='ADD'); nt.links.new(sm_.outputs[0], nmix.inputs['Factor'])
nt.links.new(nr.outputs[0], nmix.inputs['A']); nmix.inputs['B'].default_value = (1.0, 0.95, 0.85, 1)
NIGHTV = node(nt, 'ShaderNodeValue'); NIGHTV.outputs[0].default_value = 0.0
fin = node(nt, 'ShaderNodeMix', data_type='RGBA'); nt.links.new(NIGHTV.outputs[0], fin.inputs['Factor'])
nt.links.new(glc.outputs['Result'], fin.inputs['A']); nt.links.new(nmix.outputs['Result'], fin.inputs['B'])
nt.links.new(fin.outputs['Result'], bg.inputs[0]); bg.inputs[1].default_value = 0.8

sun = D.lights.new('sun', 'SUN'); SUN = link(D.objects.new('sun', sun)); sun.angle = math.radians(2.5)
fill = D.lights.new('fill', 'SUN'); FILL = link(D.objects.new('fill', fill)); fill.energy = 0.8; fill.color = (0.55, 0.6, 1.0); fill.use_shadow = False
FILL.rotation_euler = Vector((-0.5, -0.6, -0.6)).normalized().to_track_quat('-Z', 'Y').to_euler()
rim = D.lights.new('rim', 'SUN'); RIM = link(D.objects.new('rim', rim)); rim.energy = 1.0; rim.color = (1.0, 0.8, 0.55); rim.use_shadow = False
RIM.rotation_euler = Vector((-0.3, 0.85, -0.45)).normalized().to_track_quat('-Z', 'Y').to_euler()


def key_light(f, d, col, en, nightv, fill_e, rim_e):
    SUN.rotation_euler = Vector(d).normalized().to_track_quat('-Z', 'Y').to_euler(); SUN.keyframe_insert('rotation_euler', frame=f)
    sun.color = col; sun.energy = en; sun.keyframe_insert('color', frame=f); sun.keyframe_insert('energy', frame=f)
    NIGHTV.outputs[0].default_value = nightv; NIGHTV.outputs[0].keyframe_insert('default_value', frame=f)
    fill.energy = fill_e; fill.keyframe_insert('energy', frame=f); rim.energy = rim_e; rim.keyframe_insert('energy', frame=f)


NOON = ((0.35, 0.45, -0.82), (1.0, 0.88, 0.68), 4.6, 0.0, 0.9, 1.0)
NIGHTL = ((0.5, -0.4, -0.75), (0.55, 0.68, 1.0), 1.1, 1.0, 0.35, 0.5)
DAWNL = ((0.85, 0.2, -0.3), (1.0, 0.6, 0.4), 4.2, 0.0, 0.7, 1.2)

# ================================================================ geometry helpers
def ext(name, prof, y0, y1, mat, axis='y'):
    me = D.meshes.new(name); bm = bmesh.new()
    P = (lambda u, z, w: (u, w, z)) if axis == 'y' else (lambda u, z, w: (w, u, z))
    A = [bm.verts.new(P(u, z, y0)) for u, z in prof]; B = [bm.verts.new(P(u, z, y1)) for u, z in prof]
    n = len(prof)
    for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=[e for e in bm.edges if all(v in A for v in e.verts)])
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=[e for e in bm.edges if all(v in B for v in e.verts)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free(); o = link(D.objects.new(name, me)); me.materials.append(mat); return o


def arch_wall(name, x0, x1, y0, y1, z1, cx, w, spring, mat, axis='y', pointed=True, seg=12):
    """wall slab with one (pointed Persian) arch opening, built from quads; axis='y': wall spans x, thickness in y."""
    r = w / 2; prof_o = [(x0, 0), (x1, 0), (x1, z1), (x0, z1)]
    me = D.meshes.new(name); bm = bmesh.new()
    P = (lambda u, z, d: (u, d, z)) if axis == 'y' else (lambda u, z, d: (d, u, z))
    def ap(i):
        a = math.pi * i / seg
        if pointed:
            u = cx - r * math.cos(a); z = spring + r * math.sin(a) * (1 + 0.45 * math.sin(a) ** 6 * (1 - abs(math.cos(a))))
            if i == seg // 2: z = spring + r * 1.45
            return (u, z)
        return (cx - r * math.cos(a), spring + r * math.sin(a))
    arc = [(cx - r, 0)] + [ap(i) for i in range(seg + 1)] + [(cx + r, 0)]
    for d in (y0, y1):
        q = lambda u, z: bm.verts.new(P(u, z, d))
        bm.faces.new([q(x0, 0), q(cx - r, 0), q(cx - r, z1), q(x0, z1)])
        bm.faces.new([q(cx + r, 0), q(x1, 0), q(x1, z1), q(cx + r, z1)])
        for i in range(1, len(arc) - 2):
            (u0, z0), (u1, z1_) = arc[i], arc[i + 1]
            bm.faces.new([q(u0, z0), q(u1, z1_), q(u1, z1), q(u0, z1)])
    for i in range(len(arc) - 1):
        (u0, z0), (u1, z1_) = arc[i], arc[i + 1]
        bm.faces.new([bm.verts.new(P(u0, z0, y0)), bm.verts.new(P(u1, z1_, y0)), bm.verts.new(P(u1, z1_, y1)), bm.verts.new(P(u0, z0, y1))])
    for (a, b) in ((x0, x0), (x1, x1)):
        bm.faces.new([bm.verts.new(P(a, 0, y0)), bm.verts.new(P(a, z1, y0)), bm.verts.new(P(a, z1, y1)), bm.verts.new(P(a, 0, y1))])
    bm.faces.new([bm.verts.new(P(x0, z1, y0)), bm.verts.new(P(x1, z1, y0)), bm.verts.new(P(x1, z1, y1)), bm.verts.new(P(x0, z1, y1))])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free(); o = link(D.objects.new(name, me)); me.materials.append(mat); return o


def lathe(name, prof, mat, seg=48, loc=(0, 0, 0)):
    """revolve (r, z) profile around z."""
    me = D.meshes.new(name); bm = bmesh.new()
    rings = [[bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)] for r, z in prof]
    for a, b in zip(rings, rings[1:]):
        for k in range(seg): bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free(); o = link(D.objects.new(name, me)); o.location = loc; me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    return o


def jar(x, y, z, s=1.0, mat=None, rz=0.0):
    o = lathe('jar', [(0.001, 0), (0.12 * s, 0.01), (0.2 * s, 0.12 * s), (0.23 * s, 0.3 * s), (0.18 * s, 0.48 * s), (0.08 * s, 0.56 * s),
                      (0.09 * s, 0.64 * s), (0.001, 0.64 * s)], mat or M['clay'], 20, (x, y, z)); o.rotation_euler.z = rz; return o


def palm(x, y, h=6.0, seed=0):
    rr = random.Random(seed); lean = rr.uniform(-0.15, 0.15)
    cu = D.curves.new('trunk', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.16; cu.bevel_resolution = 3
    spn = cu.splines.new('BEZIER'); spn.bezier_points.add(2)
    for i, p in enumerate(spn.bezier_points):
        u = i / 2; p.co = (x + lean * h * u * u, y + 0.3 * u * u, h * u); p.handle_left_type = p.handle_right_type = 'AUTO'
        p.radius = 1.1 - 0.4 * u
    o = link(D.objects.new('palm_trunk', cu)); cu.materials.append(M['wood'])
    top = Vector((x + lean * h, y + 0.3, h))
    for k in range(9):
        a = 2 * math.pi * k / 9 + rr.uniform(-0.2, 0.2)
        me = D.meshes.new('frond'); bm = bmesh.new(); n = 8; L = rr.uniform(2.2, 2.9)
        prev = None
        for i in range(n + 1):
            u = i / n; d = L * u; droop = -1.4 * u * u + 0.5 * u; w = 0.42 * math.sin(math.pi * min(1, u * 1.1))
            c = top + Vector((math.cos(a) * d, math.sin(a) * d, droop))
            sdir = Vector((-math.sin(a), math.cos(a), 0)) * w
            row = (bm.verts.new(c - sdir), bm.verts.new(c + Vector((0, 0, 0.05))), bm.verts.new(c + sdir))
            if prev: bm.faces.new((prev[0], row[0], row[1], prev[1])); bm.faces.new((prev[1], row[1], row[2], prev[2]))
            prev = row
        bm.to_mesh(me); bm.free(); fo = link(D.objects.new('palm_frond', me)); me.materials.append(M['leaf'] if k % 2 else M['leafd'])
        fo.modifiers.new('sw', 'SOLIDIFY').thickness = 0.03
    for k in range(5): sphere('date', 0.11, top + Vector((0.25 * math.cos(k), 0.25 * math.sin(k), -0.35)), M['fruit_or'], 8)


def cypress(x, y, h):
    lathe('cypress', [(0.001, 0), (0.45, 0.4), (0.62, h * 0.35), (0.45, h * 0.75), (0.001, h)], M['leafd'], 14, (x, y, 0))


def windcatcher(x, y, z0, h=6.0, w=1.6, mat=None):
    """badgir tower: square shaft with vertical slot openings at the top and a flat cap."""
    mat = mat or ADOBE2
    box('wc_shaft', x - w / 2, x + w / 2, y - w / 2, y + w / 2, z0, z0 + h - 1.6, mat)
    for k in range(4):                      # slot piers on each face
        for s in (-1, 1):
            u = -w / 2 + (k + 0.5) * w / 4
            box('wc_pier', x + u - 0.07, x + u + 0.07, y + s * w / 2 - 0.12, y + s * w / 2 + 0.12, z0 + h - 1.6, z0 + h - 0.2, mat)
            box('wc_pier', x + s * w / 2 - 0.12, x + s * w / 2 + 0.12, y + u - 0.07, y + u + 0.07, z0 + h - 1.6, z0 + h - 0.2, mat)
    box('wc_dark', x - w / 2 + 0.1, x + w / 2 - 0.1, y - w / 2 + 0.1, y + w / 2 - 0.1, z0 + h - 1.6, z0 + h - 0.2, M['dark'])
    box('wc_cap', x - w / 2 - 0.15, x + w / 2 + 0.15, y - w / 2 - 0.15, y + w / 2 + 0.15, z0 + h - 0.2, z0 + h + 0.1, mat)
    for k in range(4):
        a = k * math.pi / 2
        cyl('wc_beam', 0.05, 0.5, (x + math.cos(a) * (w / 2 + 0.2), y + math.sin(a) * (w / 2 + 0.2), z0 + h - 1.75), (math.pi / 2, 0, a + math.pi / 2), M['woodd'], 8)


def house(x0, x1, y0, y1, h, face_x, seed, mat=None):
    """flat-roofed mud-brick house: parapet, protruding roof beams, pointed doorway with a lit interior,
    lattice window, awning, rug on the wall, pots on the roof."""
    rr = random.Random(seed); mat = mat or [ADOBE, ADOBE2][seed % 2]
    side = 1 if face_x > (x0 + x1) / 2 else -1                # street side
    fx = x1 if side > 0 else x0
    th = 0.35
    # street wall with a pointed doorway, back + sides
    cy = (y0 + y1) / 2 + rr.uniform(-0.6, 0.6)
    arch_wall('hs_front', y0, y1, fx - th if side > 0 else fx, fx if side > 0 else fx + th, h, cy, 1.3, 1.5, mat, axis='x')
    xb = x0 if side > 0 else x1
    box('hs_back', min(xb, xb + side * th), max(xb, xb + side * th), y0, y1, 0, h, mat)
    box('hs_side', x0, x1, y0, y0 + th, 0, h, mat); box('hs_side', x0, x1, y1 - th, y1, 0, h, mat)
    box('hs_roof', x0, x1, y0, y1, h, h + 0.22, M['terra_plaster'])
    for s in (y0, y1 - 0.18): box('hs_par', x0, x1, s, s + 0.18, h + 0.22, h + 0.65, mat)
    box('hs_par', fx - 0.18 if side > 0 else fx, fx if side > 0 else fx + 0.18, y0, y1, h + 0.22, h + 0.65, mat)
    for k in range(int((y1 - y0) / 0.7)):
        cyl('hs_beam', 0.08, 0.5, (fx + side * 0.15, y0 + 0.4 + k * 0.7, h - 0.1), (0, math.pi / 2, 0), M['woodd'], 8)
    # interior behind the door: rug floor, lamp, shelves, pots, cushions
    xi0, xi1 = (fx - 3.0, fx - th) if side > 0 else (fx + th, fx + 3.0)
    box('in_floor', xi0, xi1, y0 + th, y1 - th, 0.0, 0.03, RUGS[seed % 3])
    box('in_shelf', xi0 + 0.1 if side > 0 else xi1 - 0.5, xi0 + 0.5 if side > 0 else xi1 - 0.1, cy - 1.0, cy + 1.0, 1.3, 1.36, M['wood'])
    for k in range(4):
        jar(xi0 + 0.3 if side > 0 else xi1 - 0.3, cy - 0.8 + k * 0.5, 1.36, 0.45 + 0.15 * (k % 2), M['clay'] if k % 2 else TILE_T)
    for k in range(3): box('in_cush', (xi0 + xi1) / 2 - 0.3 + k * 0.05, (xi0 + xi1) / 2 + 0.3, cy - 1.2 + k * 0.8, cy - 0.7 + k * 0.8, 0.03, 0.2, CLOTHS[(seed + k) % 6], 0.05)
    sphere('in_lamp', 0.1, ((xi0 + xi1) / 2, cy, 2.1), M['gold'], 10)
    sphere('in_glow', 0.13, ((xi0 + xi1) / 2, cy, 1.98), FLAME, 10)
    pl = point_light('in_light', ((xi0 + xi1) / 2, cy, 1.9), 25, (1.0, 0.62, 0.3), 0.15)
    box('in_hang', xi0 + 0.05 if side > 0 else xi1 - 0.1, xi0 + 0.1 if side > 0 else xi1 - 0.05, cy + 1.0, cy + 2.0, 0.6, 2.2, RUGS[(seed + 1) % 3])
    # lattice window
    wy = y0 + 0.8 if cy - y0 > 2.0 else y1 - 1.6
    box('hs_win', fx - 0.02 if side > 0 else fx - 0.03, fx + 0.03 if side > 0 else fx + 0.02, wy, wy + 0.8, 1.6, 2.5, M['dark'])
    for k in range(5):
        box('hs_lat', fx, fx + side * 0.06, wy + k * 0.2 - 0.02, wy + k * 0.2 + 0.02, 1.6, 2.5, M['wood'])
        box('hs_lat', fx, fx + side * 0.06, wy, wy + 0.8, 1.6 + k * 0.22 - 0.02, 1.6 + k * 0.22 + 0.02, M['wood'])
    # awning over the door
    aw = AWN[seed % 3]; ay = cy
    me = D.meshes.new('awning'); bm = bmesh.new()
    v = [bm.verts.new(q) for q in [(fx, ay - 1.1, 2.75), (fx, ay + 1.1, 2.75), (fx + side * 1.2, ay + 1.1, 2.25), (fx + side * 1.2, ay - 1.1, 2.25)]]
    bm.faces.new(v); bm.to_mesh(me); bm.free(); ao = link(D.objects.new('awning', me)); me.materials.append(aw)
    ao.modifiers.new('t', 'SOLIDIFY').thickness = 0.03
    for s in (-1, 1): cyl('aw_pole', 0.035, 2.25, (fx + side * 1.15, ay + s * 1.05, 1.12), material=M['woodd'], verts=8)
    if rr.random() < 0.6:                                 # rug hung over the parapet
        box('hs_rug', fx + side * 0.02, fx + side * 0.06, y0 + 0.4, y0 + 1.6, h - 1.4, h + 0.5, RUGS[(seed + 2) % 3])
    for k in range(rr.randint(1, 3)): jar(rr.uniform(x0 + 0.5, x1 - 0.5), rr.uniform(y0 + 0.5, y1 - 0.5), h + 0.22, rr.uniform(0.6, 0.9))
    return cy


# ================================================================ 1. VILLAGE + YAKHCHAL EXTERIOR (x = 0)
gp = box('ground', -280, 280, -120, 420, -0.3, 0.0, M['sand']); nol(gp)
street = box('street', -3.0, 3.0, -40, 30, 0.0, 0.02, PAVE)
for k in range(40):                                        # dunes around the village
    rr = random.Random(100 + k)
    a = rr.uniform(0, 2 * math.pi); r = rr.uniform(45, 160)
    x, y = r * math.cos(a), 10 + r * math.sin(a)
    if abs(x) < 25 and -45 < y < 70: continue
    o = sphere('dune', 1.0, (x, y, -0.2), M['sand'], 20, (rr.uniform(10, 26), rr.uniform(6, 14), rr.uniform(2.0, 5.0))); nol(o)
    o.rotation_euler.z = rr.uniform(0, 3)
for k in range(10):                                        # mountains far north with snow caps (qanat source)
    rr = random.Random(300 + k)
    x = -260 + k * 58 + rr.uniform(-15, 15); h = rr.uniform(70, 120)
    o = lathe('mountain', [(0.001, 0), (80, 0.0), (48, h * 0.45), (20, h * 0.85), (0.001, h)], M['rock_stone'], 16, (x, 380 + rr.uniform(-20, 20), -1)); nol(o)
    o.scale = (1.0, 0.7, 1.0)
    s_ = lathe('snowcap', [(0.001, h * 0.62), (21, h * 0.8), (11, h * 0.91), (0.001, h + 0.4)], M['snow_plaster'], 16, (x, 380, -1)); nol(s_)
    s_.location = o.location; s_.scale = (1.06, 0.74, 1.0)
for k in range(30):                                        # qanat access shafts: a dotted line of mounds to the mountains
    y = 52 + k * 11.0; x = 3.0 * math.sin(k * 0.35)
    lathe('shaft_mound', [(0.001, 0.0), (2.0, 0.0), (1.4, 0.55), (0.75, 0.65), (0.55, 0.3), (0.001, 0.3)], M['hill'], 18, (x, y, 0))
    if k < 6: cyl('shaft_hole', 0.5, 0.02, (x, y, 0.31), material=M['dark'], verts=14)
    if k % 5 == 1:                                        # windlass over some shafts
        for s in (-1, 1): box('wl_post', x + s * 0.9 - 0.06, x + s * 0.9 + 0.06, y - 0.06, y + 0.06, 0.3, 1.5, M['woodd'])
        cyl('wl_axle', 0.07, 1.9, (x, y, 1.45), (0, math.pi / 2, 0), M['wood'], 8)

# houses down both sides of the street
HS = []
for side, xa, xb in ((-1, -9.0, -3.0), (1, 3.0, 9.0)):
    y = -36.0; k = 0
    while y < 26:
        L = random.Random(k * 7 + side).uniform(5.0, 7.5); h = random.Random(k * 3 + side).uniform(3.8, 5.6)
        cy = house(xa, xb, y, y + L, h, 0.0, k * 2 + (side > 0), None)
        HS.append((side, y, y + L, h, cy))
        if k % 3 == 1: windcatcher((xa + xb) / 2 + side * 1.0, y + L / 2, h + 0.22, 4.5 + (k % 2) * 1.5, 1.4)
        y += L + 0.15; k += 1
for s in (-1, 1):                                         # palms + cypress behind the roofs and at the village end
    for k in range(7): palm(s * random.Random(k).uniform(11, 18), -30 + k * 9, random.Random(k + 5).uniform(5.5, 8.0), k + (s > 0) * 20)
    for k in range(5): cypress(s * random.Random(k + 40).uniform(12, 20), -26 + k * 12, random.Random(k + 9).uniform(6, 9))
# street dressing: well, market stall, baskets, jars, rug piles, hanging lanterns, banners across the street
lathe('well', [(0.001, 0), (0.75, 0.0), (0.75, 0.75), (0.6, 0.78), (0.6, 0.1), (0.001, 0.1)], M['stone'], 24, (2.3, -1.9, 0))
cyl('well_water', 0.58, 0.02, (2.3, -1.9, 0.35), material=WATER, verts=20)
for s in (-1, 1): box('well_post', 2.3 + s * 0.72 - 0.06, 2.3 + s * 0.72 + 0.06, -1.96, -1.84, 0.75, 2.0, M['woodd'])
cyl('well_bar', 0.06, 1.6, (2.3, -1.9, 1.95), (0, math.pi / 2, 0), M['wood'], 8)
cyl('well_rope', 0.015, 0.9, (2.3, -1.9, 1.5), material=M['hair_cloth'], verts=6)
lathe('well_bucket', [(0.001, 0), (0.13, 0), (0.16, 0.22), (0.001, 0.22)], M['wood'], 14, (2.3, -1.9, 0.92))
for k, (sx, sy) in enumerate([(-2.4, -10.5), (2.4, -16.0), (-2.4, 4.0), (2.5, 12.0)]):         # market stalls
    box('stall_tbl', sx - 0.5, sx + 0.5, sy - 1.0, sy + 1.0, 0.0, 0.8, M['wood'])
    for j in range(6):
        sphere('produce', 0.1, (sx - 0.25 + (j % 2) * 0.5, sy - 0.7 + (j // 2) * 0.6, 0.88), M[['fruit_red', 'fruit_or', 'fruit_gr', 'pom'][(j + k) % 4]], 8)
    lathe('basket', [(0.001, 0), (0.32, 0.0), (0.4, 0.35), (0.001, 0.35)], M['wood'], 16, (sx, sy + 1.4, 0))
    for j in range(5): sphere('pomg', 0.09, (sx - 0.12 + 0.06 * j, sy + 1.4, 0.4), M['pom'], 8)
    me = D.meshes.new('stall_cover'); bm = bmesh.new(); s_ = 1 if sx > 0 else -1
    v = [bm.verts.new(q) for q in [(sx - s_ * 0.6, sy - 1.2, 2.2), (sx - s_ * 0.6, sy + 1.2, 2.2), (sx + s_ * 0.7, sy + 1.2, 1.9), (sx + s_ * 0.7, sy - 1.2, 1.9)]]
    bm.faces.new(v); bm.to_mesh(me); bm.free(); o = link(D.objects.new('stall_cover', me)); me.materials.append(AWN[k % 3]); o.modifiers.new('t', 'SOLIDIFY').thickness = 0.03
    for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1)): cyl('stall_pole', 0.035, 2.0, (sx + a * 0.6, sy + b * 1.15, 1.0), material=M['woodd'], verts=8)
for k in range(14):
    rr = random.Random(500 + k); s = rr.choice((-1, 1))
    jar(s * rr.uniform(2.3, 2.8), rr.uniform(-34, 24), 0.0, rr.uniform(0.7, 1.2), rr.choice([M['clay'], TILE_T, M['terra_plaster']]), rr.uniform(0, 3))
for k in range(6):                                        # bunting / banners strung across the street
    y = -30 + k * 9.5
    for j in range(9):
        u = j / 8; x = -3.0 + 6.0 * u; z = 4.0 - 0.7 * math.sin(math.pi * u)
        me = D.meshes.new('flag'); bm = bmesh.new()
        v = [bm.verts.new(q) for q in [(x - 0.22, y, z), (x + 0.22, y, z), (x, y, z - 0.5)]]; bm.faces.new(v); bm.to_mesh(me); bm.free()
        o = link(D.objects.new('flag', me)); me.materials.append(CLOTHS[(j + k) % 6]); o.modifiers.new('t', 'SOLIDIFY').thickness = 0.01
    cu = D.curves.new('rope', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.012
    sp_ = cu.splines.new('POLY'); sp_.points.add(8)
    for j in range(9): u = j / 8; sp_.points[j].co = (-3.0 + 6.0 * u, y, 4.0 - 0.7 * math.sin(math.pi * u), 1)
    link(D.objects.new('rope', cu)); cu.materials.append(M['woodd'])
    if k % 2 == 0:
        lathe('lantern', [(0.001, 0), (0.12, 0.05), (0.15, 0.25), (0.07, 0.4), (0.001, 0.45)], M['gold'], 12, (0.0, y, 3.0))
        sphere('lantern_glow', 0.09, (0.0, y, 3.18), GLOWW, 8)

# --- the yakhchal: stepped mud-brick cone over a circular base wall, entrance iwan, shade wall, wind towers
dx, dy = DOME
prof = [(DOME_R + 0.8, 0.0), (DOME_R + 0.8, 0.4), (DOME_R, 0.4), (DOME_R, 3.2)]
z = 3.2; r = DOME_R
for k in range(14):
    u = (k + 1) / 14
    r2 = DOME_R * (1 - u ** 1.25) * 0.96 + 0.9; z2 = 3.2 + (DOME_H - 3.2) * u
    prof += [(r - 0.18, z), (r - 0.18, z + 0.06), (r2, z2)]
    r, z = r2, z2
prof += [(0.9, DOME_H + 0.25), (0.6, DOME_H + 0.25), (0.6, DOME_H - 0.6), (0.001, DOME_H - 0.6)]
DOMEO = lathe('yakhchal', prof, DOMEB, 72, (dx, dy, 0))
lathe('yk_ring', [(DOME_R + 0.05, 3.0), (DOME_R + 0.35, 3.0), (DOME_R + 0.35, 3.35), (DOME_R + 0.05, 3.35)], M['terra_plaster'], 72, (dx, dy, 0))
# entrance iwan facing the street (-y)
ey = dy - DOME_R - 0.2
arch_wall('yk_iwan', dx - 3.2, dx + 3.2, ey - 1.2, ey, 6.2, dx, 2.4, 2.4, ADOBE2)
box('yk_iwan_frame', dx - 3.4, dx + 3.4, ey - 1.3, ey - 1.15, 6.0, 6.5, TILE_T)
box('yk_door_dark', dx - 1.25, dx + 1.25, ey + 0.1, ey + 0.2, 0, 4.8, M['dark'])
for s in (-1, 1):
    box('yk_tilepanel', dx + s * 2.0 - 0.6, dx + s * 2.0 + 0.6, ey - 1.26, ey - 1.2, 1.0, 4.6, TILE_L)
# shade wall west of the dome and two wind towers
box('yk_shadewall', dx - 40, dx - 14, dy - 2.0, dy + 0.0, 0, 11.0, ADOBE)
for k in range(9): box('yk_butt', dx - 39 + k * 3.2, dx - 38.2 + k * 3.2, dy - 2.6, dy - 2.0, 0, 9.5, ADOBE)
for s in (-1, 1): windcatcher(dx + s * 8.5, dy - 6.0, 0, 13.0, 2.2)
# mortar works at the dome foot: trough, ingredient piles/baskets/sacks, egg basket, ladder, brick stacks
tx, ty = TROUGH
box('trough', tx - 0.9, tx + 0.9, ty - 0.45, ty + 0.45, 0, 0.55, M['wood'])
box('trough_mud', tx - 0.8, tx + 0.8, ty - 0.35, ty + 0.35, 0.3, 0.5, M['terra_plaster'])
ING = {}
for k, (nm, mt, px_, py_) in enumerate([('sand', M['sand'], tx - 1.7, ty + 0.9), ('clay', M['clay'], tx - 0.6, ty + 1.2),
                                         ('lime', M['lime_plaster'], tx + 0.6, ty + 1.2), ('ash', M['ash_stone'], tx + 1.6, ty + 0.9)]):
    lathe('ing_basket', [(0.001, 0), (0.35, 0.0), (0.42, 0.42), (0.001, 0.42)], M['wood'] if k % 2 else M['woodd'], 18, (px_, py_, 0))
    o = sphere('ing_' + nm, 0.38, (px_, py_, 0.4), mt, 16, (1, 1, 0.45)); ING[nm] = Vector((px_, py_, 0.55))
lathe('egg_basket', [(0.001, 0), (0.3, 0.0), (0.34, 0.25), (0.001, 0.25)], M['wood'], 16, (tx + 1.2, ty - 0.8, 0))
for k in range(8): sphere('egg_pile', 0.06, (tx + 1.2 + 0.15 * math.cos(k), ty - 0.8 + 0.15 * math.sin(k), 0.28), M['egg_marble'], 10, (1, 1, 1.3))
for k in range(12):
    rr = random.Random(700 + k)
    box('brickstack', tx + 3.0 + (k % 4) * 0.42, tx + 3.38 + (k % 4) * 0.42, ty - 0.2 + (k // 4) * 0.02, ty + 0.2, (k // 4) * 0.16, (k // 4) * 0.16 + 0.15, ADOBE2)
for s in (-1, 1): box('ladder_rail', dx + 5.0 + s * 0.3 - 0.04, dx + 5.0 + s * 0.3 + 0.04, ty + 2.0, ty + 2.08, 0, 5.0, M['wood'])
for k in range(12): box('ladder_rung', dx + 4.7, dx + 5.3, ty + 2.0, ty + 2.08, 0.35 + k * 0.4, 0.4 + k * 0.4, M['wood'])
box('goat_post', GOAT[0] - 1.2, GOAT[0] - 1.1, GOAT[1] + 0.35, GOAT[1] + 0.45, 0, 1.0, M['woodd'])
for k in range(5): sphere('hay', 0.25, (GOAT[0] - 1.4 + 0.15 * k, GOAT[1] + 0.8, 0.1), M['cloth_yel'], 8, (1.4, 1, 0.5))

for X0 in (ICE, CUT, PAL):
    for k in range(26):
        rr = random.Random(int(abs(X0)) + k); a = rr.uniform(0, 2 * math.pi); r = rr.uniform(50, 200)
        o = sphere('dune', 1.0, (X0 + r * math.cos(a), 20 + r * math.sin(a), -0.2), M['sand'], 20, (rr.uniform(10, 26), rr.uniform(6, 14), rr.uniform(2.0, 6.0))); nol(o)
        o.rotation_euler.z = rr.uniform(0, 3)
# ================================================================ 2. QANAT TUNNEL (x = QAN)
tun = []
seg = 16
for k in range(seg + 1):
    a = math.pi * k / seg
    tun.append((QAN - 0.95 * math.cos(a) * 1.0, 0.25 + 1.95 * math.sin(a) ** 0.85))
me = D.meshes.new('qanat_vault'); bm = bmesh.new()
rows = []
for j in range(40):
    y = -6.0 + j * 0.75; wob = 0.08 * math.sin(j * 1.3)
    rows.append([bm.verts.new((u + wob * (1 if u > QAN else -1), y, z + 0.06 * math.sin(j * 2.1 + u))) for u, z in tun])
for a, b in zip(rows, rows[1:]):
    for k in range(seg): bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
QV = link(D.objects.new('qanat_vault', me)); me.materials.append(ROCK)
for p in me.polygons: p.use_smooth = True
box('qanat_ledge', QAN - 0.95, QAN - 0.05, -6, 24, 0.0, 0.25, ROCK)
box('qanat_ledge2', QAN + 0.55, QAN + 0.95, -6, 24, 0.0, 0.25, ROCK)
box('qanat_bed', QAN - 0.05, QAN + 0.55, -6, 24, -0.25, -0.2, M['stoned'])
box('qanat_end', QAN - 1.2, QAN + 1.2, 23.0, 23.5, -0.3, 2.6, ROCK); box('qanat_floor', QAN - 1.2, QAN + 1.2, -6, 24, -0.6, -0.25, ROCK)
QW = box('qanat_water', QAN - 0.05, QAN + 0.55, -6, 24, -0.2, 0.08, WATER)
# flowing water: animated noise ripples on the surface
wm = flat('flow', (0.3, 0.68, 0.9), 0.04, 0.0, trans=0.3); wnt = wm.node_tree; wb = wnt.nodes['Principled BSDF']
wtc = node(wnt, 'ShaderNodeTexCoord'); wmap = node(wnt, 'ShaderNodeMapping'); wnt.links.new(wtc.outputs['Object'], wmap.inputs['Vector'])
wn = node(wnt, 'ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 3.0; wnt.links.new(wmap.outputs['Vector'], wn.inputs['Vector'])
wbp = node(wnt, 'ShaderNodeBump'); wbp.inputs['Strength'].default_value = 0.35; wnt.links.new(wn.outputs['Fac'], wbp.inputs['Height']); wnt.links.new(wbp.outputs['Normal'], wb.inputs['Normal'])
wmap.inputs['Location'].default_value = (0, 0, 0); wmap.inputs['Location'].keyframe_insert('default_value', frame=1)
wmap.inputs['Location'].default_value = (0, -NF / FPS * 1.6, 0); wmap.inputs['Location'].keyframe_insert('default_value', frame=NF)
QW.data.materials[0] = wm
for y in (2.0, 15.0):                                     # access shafts with daylight beams
    cyl('shaft_beam', 0.45, 3.0, (QAN + 0.1, y, 3.6), material=shaft_mat('beam', (1.0, 0.92, 0.7), 0.18), verts=16)
    sp_l = D.lights.new('shaftlight', 'SPOT'); sp_l.energy = 900; sp_l.spot_size = 0.6; sp_l.color = (1.0, 0.9, 0.7)
    so = link(D.objects.new('shaftlight', sp_l)); so.location = (QAN + 0.1, y, 4.5)
for k in range(10):                                       # pick marks, niches, roots, stones
    rr = random.Random(900 + k); y = -4 + k * 2.6; s = rr.choice((-1, 1))
    box('niche', QAN + s * 0.88 - 0.05, QAN + s * 0.88 + 0.05, y, y + 0.35, 1.1, 1.4, M['dark'])
    sphere('rock', rr.uniform(0.08, 0.16), (QAN + s * rr.uniform(0.6, 0.85), y + 0.9, 0.3), M['rock_stone'], 8)
point_light('tunnel_fill', (QAN, 0.0, 1.6), 30, (1.0, 0.6, 0.3), 0.3)

# ================================================================ 3. NIGHT ICE POOLS + GIANT SHADE WALL (x = ICE)
nol(box('ice_ground', ICE - 280, ICE + 280, -120, 300, -0.3, 0.0, M['sand']))
WALL = box('shade_wall', ICE - 24, ICE + 12, 0.2, 1.4, 0, 12.0, ADOBE)
for k in range(12): box('sw_butt', ICE - 23 + k * 3.0, ICE - 22.3 + k * 3.0, -0.4, 0.2, 0, 10.5, ADOBE)
box('sw_cap', ICE - 24.2, ICE + 12.2, 0.0, 1.6, 12.0, 12.35, M['terra_plaster'])
POOLS = []
for k, (y0, y1) in enumerate([(-3.6, -1.6), (-7.4, -5.4)]):
    box('pool_rim', ICE - 20, ICE + 10, y0 - 0.25, y0, 0.0, 0.2, M['stone']); box('pool_rim', ICE - 20, ICE + 10, y1, y1 + 0.25, 0.0, 0.2, M['stone'])
    box('pool_bed', ICE - 20, ICE + 10, y0, y1, 0.0, 0.03, M['stoned'])
    w = box('pool_water', ICE - 20, ICE + 10, y0, y1, 0.03, 0.13, WATER); POOLS.append((w, y0, y1))
box('sluice_chan', ICE + 10, ICE + 14, -4.9, -4.3, 0.03, 0.12, WATER)
for s in (-1, 1): box('sluice_post', ICE + 1.2 - 0.06 + s * 0.0, ICE + 1.2 + 0.06, -4.6 + s * 0.38 - 0.06, -4.6 + s * 0.38 + 0.06, 0, 1.4, M['woodd'])
moon = sphere('moon', 4.0, (ICE + 30, 140, 70), emission_mat('moonm', (0.95, 0.95, 1.0), 6), 24); nol(moon)
for k in range(7): palm(ICE - 30 + k * 9, 14 + random.Random(k).uniform(0, 6), 7.0, 60 + k)
for k in range(6):
    rr = random.Random(1200 + k)
    lathe('ice_mallet_rest', [(0.001, 0), (0.12, 0), (0.12, 0.22), (0.001, 0.22)], M['wood'], 10, (ICE + 4 + k * 0.6, -0.4, 0))
for k in range(4):                                        # sleeping mats + water jars by the wall
    box('mat', ICE - 7 + k * 1.6, ICE - 5.8 + k * 1.6, -0.9, -0.1, 0.0, 0.03, RUGS[k % 3])
    jar(ICE + 2 + k * 0.7, -0.2, 0, 0.8)
torch = D.lights.new('night_lamp', 'POINT'); torch.energy = 60; torch.color = (1.0, 0.55, 0.25); torch.shadow_soft_size = 0.2
to = link(D.objects.new('night_lamp', torch)); to.location = (ICE - 4.0, -0.6, 1.0)
lathe('oil_lamp_n', [(0.001, 0), (0.1, 0.02), (0.07, 0.08), (0.001, 0.08)], M['clay'], 10, (ICE - 4.0, -0.6, 0.0))
sphere('oil_flame_n', 0.05, (ICE - 4.0, -0.6, 0.15), FLAME, 8, (1, 1, 1.8))
# ice drag path (east end): a second dome far away + the sledge track
lathe('far_dome', [(0.001, 0), (10, 0), (10, 3), (5, 13), (0.001, 16)], DOMEB, 32, (ICE + 20, 60, 0))
for k in range(20): box('track', ICE + 19.0, ICE + 19.6, -4 + k * 2.0, -4 + k * 2.0 + 1.2, 0.0, 0.01, M['stoned'])

# ================================================================ 4. YAKHCHAL INTERIOR + ICE PIT (x = IN)
R_IN = 11.5
iprof = [(R_IN, 0.0), (R_IN, 2.8)]
for k in range(1, 15):
    u = k / 14; iprof.append((R_IN * (1 - u ** 1.25) * 0.96 + 0.6, 2.8 + 14.0 * u))
iprof.append((0.6, 17.3))
inner = lathe('yk_inner', iprof, DOMEB, 64, (IN, 0, 0))
me = inner.data
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
lathe('yk_floor', [(5.2, 0.0), (R_IN, 0.0), (R_IN, 0.02), (5.2, 0.02)], PAVE, 64, (IN, 0, 0))
pit = lathe('yk_pit', [(5.2, 0.02), (5.0, -0.4), (5.0, -2.0), (4.6, -2.2), (4.6, -4.2), (4.2, -4.4), (4.2, -7.0), (0.001, -7.0)], M['stone'], 48, (IN, 0, 0))
bm = bmesh.new(); bm.from_mesh(pit.data); bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.to_mesh(pit.data); bm.free()
lathe('yk_pitrim', [(5.2, 0.0), (5.55, 0.0), (5.55, 0.45), (5.2, 0.45)], M['stone'], 48, (IN, 0, 0))
for k in range(70):                                       # stacked ice blocks filling the pit
    rr = random.Random(1500 + k)
    a = rr.uniform(0, 2 * math.pi); r = rr.uniform(0, 3.6); z = -6.6 + (k // 14) * 0.8 + rr.uniform(-0.05, 0.05)
    o = box('ice_block', -0.45, 0.45, -0.3, 0.3, -0.25, 0.25, ICEM, 0.04)
    o.location = (IN + r * math.cos(a), r * math.sin(a), z); o.rotation_euler = (0, 0, rr.uniform(0, 3))
for k in range(10):                                       # straw insulation tufts between blocks
    rr = random.Random(1600 + k)
    sphere('straw', 0.4, (IN + rr.uniform(-3, 3), rr.uniform(-3, 3), -3.5 + rr.uniform(-0.3, 0.3)), M['hill'], 8, (1.5, 1.2, 0.3))
for k in range(16):                                       # steps spiralling down into the pit
    a = -1.2 + k * 0.17; r = 4.85
    box('pit_step', -0.35, 0.35, -0.3, 0.3, -0.15, 0.0, M['stone']).location = (IN + r * math.cos(a), r * math.sin(a), -0.3 - k * 0.42)
sp_l = D.lights.new('oculus', 'SPOT'); sp_l.energy = 2200; sp_l.spot_size = 0.5; sp_l.color = (0.85, 0.93, 1.0)
so = link(D.objects.new('oculus', sp_l)); so.location = (IN, 0, 17.0)
cyl('oculus_beam', 1.6, 16.0, (IN, 0, 9.0), material=shaft_mat('beam2', (0.8, 0.9, 1.0), 0.08), verts=24, r2=0.5)
pitl = D.lights.new('pit_glow', 'POINT'); pitl.energy = 260; pitl.color = (0.5, 0.8, 1.0); pitl.shadow_soft_size = 2.0
po = link(D.objects.new('pit_glow', pitl)); po.location = (IN, 0, -2.0)
for k in range(6):                                        # wall torches (warm vs the cold pit)
    a = -math.pi / 2 + (k - 2.5) * 0.55
    p = Vector((IN + (R_IN - 0.4) * math.cos(a), (R_IN - 0.4) * math.sin(a), 2.2))
    box('torch_hold', -0.08, 0.08, -0.08, 0.08, -0.3, 0.0, M['iron']).location = p
    sphere('torch_flame', 0.12, p + Vector((0, 0, 0.12)), FLAME, 8, (1, 1, 1.7))
    point_light('torch', p + Vector((0, 0, 0.2)) - Vector((math.cos(a), math.sin(a), 0)) * 0.4, 55, (1.0, 0.55, 0.25), 0.15)
for k in range(5):                                        # tools, ropes, baskets on the walkway
    a = -math.pi / 2 + 0.5 + k * 0.35
    lathe('yk_basket', [(0.001, 0), (0.3, 0), (0.35, 0.4), (0.001, 0.4)], M['wood'], 14, (IN + 7.5 * math.cos(a), 7.5 * math.sin(a), 0))
    box('yk_sack', -0.25, 0.25, -0.2, 0.2, 0, 0.55, M['hair_cloth'], 0.08).location = (IN + 8.6 * math.cos(a + 0.15), 8.6 * math.sin(a + 0.15), 0)

# ================================================================ 5. WALL CUT-AWAY (x = CUT): 2 m of sarooj, hot face vs cold face
cutm = D.materials.new('sarooj_cut'); cutm.use_nodes = True; cnt = cutm.node_tree; cb = cnt.nodes['Principled BSDF']
cg = node(cnt, 'ShaderNodeNewGeometry'); csp = node(cnt, 'ShaderNodeSeparateXYZ'); cnt.links.new(cg.outputs['Position'], csp.inputs[0])
cw = node(cnt, 'ShaderNodeTexWave', bands_direction='Z'); cw.inputs['Scale'].default_value = 1.2; cw.inputs['Distortion'].default_value = 4.0
cnt.links.new(cg.outputs['Position'], cw.inputs['Vector'])
cr_ = node(cnt, 'ShaderNodeValToRGB'); cnt.links.new(cw.outputs['Fac'], cr_.inputs[0])
cr_.color_ramp.elements[0].color = (0.7, 0.48, 0.3, 1); cr_.color_ramp.elements[1].color = (0.9, 0.82, 0.68, 1)
ce = cr_.color_ramp.elements.new(0.5); ce.color = (0.55, 0.52, 0.5, 1)
mr = node(cnt, 'ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 2.0
cnt.links.new(csp.outputs[1], mr.inputs['Value'])
tint = node(cnt, 'ShaderNodeValToRGB'); cnt.links.new(mr.outputs[0], tint.inputs[0])
tint.color_ramp.elements[0].color = (1.0, 0.45, 0.15, 1); tint.color_ramp.elements[1].color = (0.35, 0.7, 1.0, 1)
ct = node(cnt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); ct.inputs['Factor'].default_value = 0.45
cnt.links.new(cr_.outputs[0], ct.inputs['A']); cnt.links.new(tint.outputs[0], ct.inputs['B']); cnt.links.new(ct.outputs['Result'], cb.inputs['Base Color'])
for k in range(30):                                       # flecks: goat hair + ash in the mix
    pass
cb.inputs['Roughness'].default_value = 0.9
nol(box('cut_ground', CUT - 280, CUT + 280, -120, 300, -0.3, 0.0, M['sand']))
box('cut_wall', CUT - 6.0, CUT + 3.0, 0.0, 2.0, 0.0, 4.6, ADOBE)
CUTF = box('cut_face', CUT + 3.0, CUT + 3.06, 0.0, 2.0, 0.0, 4.6, cutm)
for k in range(40):                                       # goat-hair fibres + ash grit visible in the section
    rr = random.Random(1800 + k)
    o = box('fibre', -0.002, 0.002, -0.06, 0.06, -0.003, 0.003, M['hair_cloth'] if k % 2 else M['ash_stone'])
    o.location = (CUT + 3.07, rr.uniform(0.1, 1.9), rr.uniform(0.2, 4.4)); o.rotation_euler.x = rr.uniform(0, 3)
for k in range(9): box('rod_mark', CUT + 3.07, CUT + 3.12, k * 0.25 - 0.01, k * 0.25 + 0.01, 4.62, 4.78 if k % 4 == 0 else 4.7, M['dark'])
box('rod', CUT + 3.0, CUT + 3.15, -0.05, 2.05, 4.6, 4.66, M['gold'])
fnt = D.curves.new('lbl', 'FONT'); fnt.body = '2 m'; fnt.size = 0.6; fnt.align_x = 'CENTER'; fnt.extrude = 0.04
lo = link(D.objects.new('label_2m', fnt)); lo.location = (CUT + 3.2, 1.0, 5.0); lo.rotation_euler = (math.pi / 2, 0, math.pi / 2); fnt.materials.append(M['cream_plaster'])
for s, col in ((-1, (1.0, 0.5, 0.15)), (1, (0.4, 0.75, 1.0))):
    point_light('cut_side', (CUT + 4.0, 1.0 + s * 2.5, 2.5), 140, col, 0.8)
lathe('sunglare', [(0.001, 0), (1.2, 0), (0.001, 0.02)], emission_mat('sglare', (1.0, 0.7, 0.3), 4), 24, (CUT + 1.0, -9.0, 9.0))
for k in range(6): palm(CUT - 12 + k * 4.5, 10 + (k % 2) * 3, 6.5, 80 + k)
for k in range(5):                                        # icicles + frost on the cold (inner) side
    cyl('icicle', 0.06, 0.5, (CUT - 1.0 + k * 0.8, 2.08, 4.2), material=ICEM, verts=8, r2=0.001)
box('cut_inner_frost', CUT - 6.0, CUT + 3.0, 2.0, 2.04, 0.0, 4.6, ICEM)

# ================================================================ 6. ROYAL PALACE IWAN (x = PAL)
box('pal_floor', PAL - 14, PAL + 14, -10, 16, 0.0, 0.01, MARBLE_FL)
nol(box('pal_ground', PAL - 280, PAL + 280, -120, 300, -0.3, 0.0, M['sand']))
box('pal_dais', PAL - 3.0, PAL + 3.0, 4.6, 9.5, 0.0, 0.6, M['marble'])
for k in range(3): box('pal_step', PAL - 2.0, PAL + 2.0, 4.0 - k * 0.0 + 0.2 * k - 0.6, 4.6, 0.0, 0.2 * (k + 1), M['marble'])
box('pal_carpet', PAL - 2.6, PAL + 2.6, 4.8, 9.2, 0.6, 0.63, RUG1)
box('pal_runner', PAL - 1.0, PAL + 1.0, -6.0, 4.6, 0.0, 0.025, RUG2)
arch_wall('pal_iwan', PAL - 9, PAL + 9, 10.0, 11.5, 13.0, PAL, 8.0, 5.2, TILE_L)
box('pal_iwan_back', PAL - 4.2, PAL + 4.2, 15.0, 15.4, 0, 12.0, TILE_T)
for s in (-1, 1):
    box('pal_iwan_side', PAL + s * 4.1 - 0.2, PAL + s * 4.1 + 0.2, 11.5, 15.0, 0, 12.0, TILE_T)
    box('pal_frame', PAL + s * 5.0 - 0.25, PAL + s * 5.0 + 0.25, 9.9, 10.0, 0.0, 11.5, M['gold'])
box('pal_frame_top', PAL - 5.25, PAL + 5.25, 9.9, 10.0, 11.3, 11.7, M['gold'])
for k in range(2):
    for s in (-1, 1):                                     # Persepolis-style columns with double-bull capitals
        x = PAL + s * (6.0 + k * 3.5); y = 3.0 - k * 4.0
        box('col_base', x - 0.6, x + 0.6, y - 0.6, y + 0.6, 0.0, 0.5, M['marble'], 0.05)
        cyl('col_shaft', 0.36, 8.5, (x, y, 4.75), material=M['marble'], verts=20, r2=0.32)
        for j in range(12): box('col_flute', -0.02, 0.02, -0.02, 0.02, -4.2, 4.2, M['stoned']).location = (x + 0.35 * math.cos(j * 0.52), y + 0.35 * math.sin(j * 0.52), 4.75)
        box('col_cap', x - 1.2, x + 1.2, y - 0.35, y + 0.35, 9.0, 9.7, M['gold'], 0.05)
        for b in (-1, 1):
            sphere('bull_head', 0.35, (x + b * 1.05, y, 9.35), M['gold'], 12, (1.3, 0.8, 1.0))
            cyl('bull_horn', 0.06, 0.5, (x + b * 1.25, y, 9.8), (0, b * 0.6, 0), M['gold'], 8, r2=0.01)
        box('col_beam', x - 1.4, x + 1.4, y - 0.5, y + 0.5, 9.7, 10.2, M['woodd'])
box('pal_throne', PAL - 0.9, PAL + 0.9, 8.5, 9.0, 0.6, 2.9, M['cloth_crimson'], 0.05)
box('pal_throne_top', PAL - 1.0, PAL + 1.0, 8.45, 9.05, 2.9, 3.1, M['gold'], 0.03)
box('pal_throne_seat', PAL - 0.9, PAL + 0.9, 7.4, 9.0, 0.6, 1.25, M['cloth_crimson'], 0.08)
for s in (-1, 1):
    box('cushion', PAL + s * 1.8 - 0.4, PAL + s * 1.8 + 0.4, 6.0, 6.8, 0.63, 0.9, CLOTHS[(s > 0) + 2], 0.1)
    box('pal_table', PAL + s * 1.7 - 0.45, PAL + s * 1.7 + 0.45, 7.2, 7.9, 0.63, 1.05, M['gold'])
    for j in range(5): sphere('pal_fruit', 0.09, (PAL + s * 1.7 - 0.2 + 0.1 * j, 7.55, 1.13), M[['fruit_red', 'pom', 'fruit_or', 'fruit_gr', 'pom'][j]], 8)
    jar(PAL + s * 2.6, 8.6, 0.63, 1.3, TILE_T)
    lathe('pal_lantern', [(0.001, 0), (0.2, 0.06), (0.26, 0.4), (0.12, 0.62), (0.001, 0.7)], M['gold'], 16, (PAL + s * 2.2, 5.2, 4.2))
    sphere('pal_lglow', 0.15, (PAL + s * 2.2, 5.2, 4.5), GLOWW, 8)
    point_light('pal_lamp', (PAL + s * 2.2, 4.8, 4.2), 120, (1.0, 0.7, 0.4), 0.3)
    cyl('pal_chain', 0.01, 3.0, (PAL + s * 2.2, 5.2, 6.4), material=M['gold'], verts=6)
    for k in range(4): cypress(PAL + s * (3.0 + k * 1.6), 22.0 + k * 1.5, 7.0)
    box('pal_wing', PAL + s * 9.0 - 0.6 * (s > 0), PAL + s * 14 + 0.6 * (s < 0), 10.0, 11.5, 0.0, 9.0, ADOBE2)
lathe('fountain', [(0.001, 0), (1.6, 0.0), (1.6, 0.45), (1.4, 0.45), (1.4, 0.15), (0.001, 0.15)], M['marble'], 32, (PAL, 0.8, 0))
cyl('fountain_w', 1.42, 0.02, (PAL, 0.8, 0.38), material=WATER, verts=28)
lathe('fountain_spout', [(0.001, 0), (0.25, 0), (0.12, 0.7), (0.3, 0.9), (0.001, 1.0)], M['marble'], 16, (PAL, 0.8, 0.15))
cyl('fountain_jet', 0.04, 0.6, (PAL, 0.8, 1.45), material=WATER, verts=8)
box('pal_sky_wall', PAL - 30, PAL + 30, 40, 41, 0, 3, ADOBE2)
point_light('pal_key', (PAL + 2.5, 2.5, 4.0), 260, (1.0, 0.85, 0.65), 1.0)
point_light('pal_fill', (PAL - 3.0, 3.5, 3.0), 120, (0.65, 0.75, 1.0), 1.0)

# ================================================================ camera (exact cuts) + light schedule
def fcurves(ob):
    ad = getattr(ob, 'animation_data', None)
    if not ad or not ad.action: return []
    a = ad.action
    if hasattr(a, 'fcurves') and len(a.fcurves): return list(a.fcurves)
    out = []
    for L in getattr(a, 'layers', []):
        for st in L.strips:
            for cb_ in getattr(st, 'channelbags', []): out += list(cb_.fcurves)
    return out


cd = D.cameras.new('cam'); cam = link(D.objects.new('cam', cd)); SC.camera = cam
cd.sensor_width = 36; cd.clip_start = 0.05; cd.clip_end = 900
cd.dof.use_dof = True; cd.dof.aperture_fstop = 5.6
foc = D.objects.new('focus', None); link(foc); cd.dof.focus_object = foc
KF, cuts = [], []
for i, (t, loc, tgt, lens) in enumerate(CAM):
    f = F(t)
    if i + 1 < len(CAM) and CAM[i + 1][0] - t < 0.05: f = F(CAM[i + 1][0]) - 1; cuts.append(f)
    if KF and f <= KF[-1]: f = KF[-1] + 1
    KF.append(f); key_cam(cam, f, loc, tgt, lens)
    foc.location = tgt; foc.keyframe_insert('location', frame=f)
for ob in (cam, cam.data, foc):
    for fc in fcurves(ob):
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT' if int(round(kp.co[0])) in cuts else 'BEZIER'
            kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
LK = []
for n, a, b in SHOTS:
    L = NIGHTL if n in NIGHT else DAWNL if n in DAWN else NOON
    key_light(F(a), *L); key_light(max(F(a), F(b) - 1), *L); LK.append(F(b) - 1)
for ob in (SUN, sun, FILL.data, RIM.data, fill, rim):
    for fc in fcurves(ob):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
ad = wd.node_tree.animation_data
if ad and ad.action:
    for fc in fcurves(wd.node_tree):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

# ================================================================ characters (2D cards) + hand-locked props + 3D wardrobe
PLANES, HANDS = {}, {}
FLZ = (1024 - 1000) * 2.25 / 1024
for who, places in STAGE.items():
    pl = sprite_plane('spr_' + who, '%s/%s/0001.png' % (CAST, who), NF, 2.25, 0.75, (0, 0, -90), 0.62, cam)
    nol(pl); PLANES[who] = pl
    for n in pl.active_material.node_tree.nodes:
        if n.type == 'TEX_IMAGE': n.interpolation = 'Linear'
    hp = '%s/%s/hands.json' % (CAST, who)
    HANDS[who] = {int(k): v for k, v in json.load(open(hp)).items()} if os.path.exists(hp) else {}
    prev = None
    for f in range(1, NF + 1):
        t = (f - 1) / FPS; sh = shot_at(t); pos = places.get(sh)
        if pos == 'walk': pos = walk_pos(who, t)
        loc = (pos[0], pos[1], pos[2] - FLZ) if pos else (0, 0, -90)
        if loc != prev or places.get(sh) == 'walk':
            pl.location = loc; pl.keyframe_insert('location', frame=f); prev = loc
    for fc in fcurves(pl):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
SHADOWS = {}
for who, pl in PLANES.items():                            # soft contact shadow on the ground under each card
    sm_ = D.materials.new('cshadow'); sm_.use_nodes = True; snt = sm_.node_tree; snt.nodes.clear()
    so_ = node(snt, 'ShaderNodeOutputMaterial'); tr = node(snt, 'ShaderNodeBsdfTransparent'); bk = node(snt, 'ShaderNodeEmission'); bk.inputs[0].default_value = (0.05, 0.03, 0.08, 1)
    gco = node(snt, 'ShaderNodeTexCoord'); gr = node(snt, 'ShaderNodeTexGradient', gradient_type='SPHERICAL'); mp = node(snt, 'ShaderNodeMapping'); mp.inputs['Location'].default_value = (-0.5, -0.5, 0)
    snt.links.new(gco.outputs['Generated'], mp.inputs['Vector']); snt.links.new(mp.outputs['Vector'], gr.inputs['Vector'])
    ml = node(snt, 'ShaderNodeMath', operation='MULTIPLY'); ml.inputs[1].default_value = 0.6; snt.links.new(gr.outputs['Fac'], ml.inputs[0])
    mx = node(snt, 'ShaderNodeMixShader'); snt.links.new(ml.outputs[0], mx.inputs[0]); snt.links.new(tr.outputs[0], mx.inputs[1]); snt.links.new(bk.outputs[0], mx.inputs[2])
    snt.links.new(mx.outputs[0], so_.inputs[0])
    s_ = box('cshadow_' + who, -0.55 if who != 'goat' else -0.9, 0.55 if who != 'goat' else 0.9, -0.35, 0.35, 0.0, 0.002, sm_); nol(s_)
    c_ = s_.constraints.new('COPY_LOCATION'); c_.target = pl; c_.use_z = False
    s_.location.z = 0.012
    SHADOWS[who] = s_


def hand_world(who, f, h, fwd=0.1):
    d = HANDS[who].get(f)
    if not d or str(h) not in d['hands']: return None
    lx, lz = d['hands'][str(h)]
    return PLANES[who].matrix_world @ Vector((lx, -fwd, lz))


def prop_of(who, f): return (HANDS[who].get(f) or {}).get('prop', {})


AWAY = Vector((0, 0, -150))


def keyp(o, f, loc, rot=None):
    o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)


def finish_keys(o, mode='LINEAR'):
    for fc in fcurves(o):
        for kp in fc.keyframe_points: kp.interpolation = mode


def card_rot(who):
    """rotation that lays a prop in the card's plane (x right, z up) facing the camera."""
    return PLANES[who].matrix_world.to_euler()


def mk(name, build, mats):
    me = D.meshes.new(name); bm = bmesh.new(); build(bm); bm.to_mesh(me); bm.free()
    for m_ in mats: me.materials.append(m_)
    for p in me.polygons: p.use_smooth = True
    o = link(D.objects.new(name, me)); o.rotation_mode = 'XYZ'; return o


def lathe_bm(bm, prof, seg=20, z0=0.0, mat_index=0):
    rings = [[bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z + z0)) for k in range(seg)] for r, z in prof]
    for a, b in zip(rings, rings[1:]):
        for k in range(seg):
            f_ = bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k])); f_.material_index = mat_index


def ellip(bm, c, r, rot=(0, 0, 0)):
    m = Matrix.Translation(c) @ Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X') @ Matrix.Diagonal((r[0], r[1], r[2], 1))
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=m)


SC.frame_set(1)
# --- Darius' water jar (tips upside down, empty)
JAR = mk('prop_jar', lambda bm: lathe_bm(bm, [(0.001, -0.3), (0.12, -0.29), (0.2, -0.18), (0.22, 0.0), (0.16, 0.15), (0.07, 0.22), (0.08, 0.28), (0.001, 0.28)]), [M['clay']])
# --- Bahram's oil lamp (+ real light)
LAMP = mk('prop_lamp', lambda bm: (lathe_bm(bm, [(0.001, 0), (0.1, 0.02), (0.13, 0.06), (0.06, 0.1), (0.001, 0.1)]),
                                   ellip(bm, Vector((0.13, 0, 0.08)), (0.06, 0.03, 0.02))), [M['clay']])
LFL = sphere('prop_lamp_flame', 0.045, (0, 0, 0), FLAME, 10, (1, 1, 1.9)); LFL.parent = LAMP; LFL.location = (0.16, 0, 0.14)
ll = D.lights.new('lamp_light', 'POINT'); ll.energy = 70; ll.color = (1.0, 0.58, 0.25); ll.shadow_soft_size = 0.1
LLO = link(D.objects.new('lamp_light', ll)); LLO.parent = LAMP; LLO.location = (0.16, -0.1, 0.3)
# --- sluice board, mallets, sledge + block + ropes, egg, ingredient throws, ice block, royal bowl + spoon
SLU = box('prop_sluice', -0.32, 0.32, -0.04, 0.04, -0.75, -0.4, M['wood'], 0.01)
def mallet_b(bm):
    lathe_bm(bm, [(0.025, 0.0), (0.025, 0.85)], 10)
    for p in ((0.0, 0.0, 0.9),):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(p) @ Matrix.Diagonal((0.32, 0.17, 0.17, 1)))
MALLETS = {w: mk('prop_mallet_' + w, mallet_b, [M['wood']]) for w in ('darius', 'bahram')}
SLED = box('prop_sled', -0.55, 0.55, -0.7, 0.7, 0.0, 0.12, M['wood'])
for s in (-1, 1): box('sled_run', s * 0.5 - 0.04, s * 0.5 + 0.04, -0.75, 0.75, -0.04, 0.04, M['woodd']).parent = SLED
SBLK = box('sled_block', -0.42, 0.42, -0.5, 0.5, 0.12, 0.8, ICEM, 0.05); SBLK.parent = SLED
ROPES = {}
for w in ('darius', 'bahram'):
    cu = D.curves.new('rope_' + w, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.018
    sp_ = cu.splines.new('POLY'); sp_.points.add(1)
    ro = link(D.objects.new('rope_' + w, cu)); cu.materials.append(M['hair_cloth']); ROPES[w] = (ro, sp_)
    hk_a = D.objects.new('hook_a_' + w, None); link(hk_a); hk_b = D.objects.new('hook_b_' + w, None); link(hk_b)
    ROPES[w] = (ro, hk_a, hk_b)
EGG = sphere('prop_egg', 0.05, (0, 0, 0), M['egg_marble'], 12, (1, 1, 1.3))
YOLK = sphere('prop_yolk', 0.035, (0, 0, 0), flat('yolk', (1.0, 0.7, 0.05), 0.2), 10)
TOSS = {}
for nm, mt in (('sand', M['sand']), ('clay', M['clay']), ('egg', M['egg_marble']), ('lime', M['lime_plaster']), ('ash', M['ash_stone'])):
    TOSS[nm] = [sphere('toss_' + nm, 0.045, (0, 0, -150), mt, 6) for _ in range(6)]
IBLK = box('prop_iceblock', -0.32, 0.32, -0.2, 0.2, -0.22, 0.22, ICEM, 0.04)
BOWL = mk('prop_bowl', lambda bm: lathe_bm(bm, [(0.001, -0.06), (0.06, -0.06), (0.14, 0.0), (0.16, 0.05), (0.15, 0.055)], 24), [M['gold']])
BFILL = mk('prop_bowlfill', lambda bm: (ellip(bm, Vector((0, 0, 0.05)), (0.13, 0.13, 0.06)),), [ICEM])
BFILL.parent = BOWL
FALM = flat('faloodeh', (1.0, 0.95, 0.88), 0.3, 0.05)
for k in range(10):                                        # rice-noodle strands + rosewater + pomegranate
    o = cyl('noodle', 0.008, 0.18, (0.08 * math.cos(k), 0.08 * math.sin(k), 0.1), (1.2, 0, k), FALM, 6); o.parent = BOWL
for k in range(4): sphere('pomseed', 0.015, (0.05 * math.cos(k * 1.6), 0.05 * math.sin(k * 1.6), 0.12), M['pom'], 6).parent = BOWL
SPOON = mk('prop_spoon', lambda bm: (lathe_bm(bm, [(0.008, 0.0), (0.008, 0.2)], 8), ellip(bm, Vector((0, 0, 0.23)), (0.03, 0.012, 0.045))), [M['gold']])
CHIPS = [box('ice_chip', -0.04, 0.04, -0.04, 0.04, -0.04, 0.04, ICEM, 0.01) for _ in range(18)]

for f in range(1, NF + 1):
    SC.frame_set(f)
    t = (f - 1) / FPS; sh = shot_at(t)
    # jar
    p = prop_of('darius', f)
    if p.get('jar'):
        a, b = hand_world('darius', f, 0), hand_world('darius', f, 1)
        c = (a + b) / 2; R_ = card_rot('darius')
        keyp(JAR, f, c + Vector((0, 0, -0.05)), (R_.x + math.pi * p['tip'], R_.y, R_.z))
    else: keyp(JAR, f, AWAY)
    # lamp
    p = prop_of('bahram', f)
    if p.get('lamp'):
        h = hand_world('bahram', f, 1, 0.14); keyp(LAMP, f, h + Vector((0, 0, -0.04)), card_rot('bahram'))
    else: keyp(LAMP, f, AWAY)
    # sluice board
    p = prop_of('darius', f)
    if p.get('sluice'):
        a, b = hand_world('darius', f, 0), hand_world('darius', f, 1); keyp(SLU, f, (a + b) / 2 + Vector((0, 0.05, -0.02)), card_rot('darius'))
    else: keyp(SLU, f, AWAY)
    # mallets + ice chips on impact
    for w in ('darius', 'bahram'):
        p = prop_of(w, f)
        if p.get('mallet'):
            a, b = hand_world(w, f, 0, 0.12), hand_world(w, f, 1, 0.12)
            d = (b - a).normalized()
            keyp(MALLETS[w], f, a - d * 0.1, d.to_track_quat('Z', 'Y').to_euler())
        else: keyp(MALLETS[w], f, AWAY)
    # chips burst at each strike (darius strikes every 0.62 s from CUE smashed)
    if sh == 'smash':
        for i, ch in enumerate(CHIPS):
            w = 'darius' if i < 9 else 'bahram'; off = 0.0 if w == 'darius' else 0.31
            tt = t - CUE['smashed'] - off
            if tt < 0: keyp(ch, f, AWAY); continue
            ph = tt % 0.62; rr = random.Random(i * 31 + int(tt / 0.62))
            base = PLANES[w].matrix_world @ Vector((0.45, -0.25, 0.05))
            v = Vector((rr.uniform(-1.5, 1.5), rr.uniform(-1.2, 0.3), rr.uniform(1.5, 3.0)))
            pos = base + v * ph + Vector((0, 0, -4.9 * ph * ph))
            keyp(ch, f, pos if pos.z > -0.05 else AWAY, (ph * 9 + i, ph * 7, i))
    else:
        for ch in CHIPS: keyp(ch, f, AWAY)
    # sledge + ropes
    if sh == 'drag':
        a = PLANES['darius'].matrix_world.translation; b = PLANES['bahram'].matrix_world.translation
        sl = (a + b) / 2 + Vector((0, -2.0, FLZ)); keyp(SLED, f, sl, (0, 0, 0))
        for w in ('darius', 'bahram'):
            ro, ha, hb = ROPES[w]
            h = hand_world(w, f, 1) or a
            keyp(ha, f, h); keyp(hb, f, sl + Vector((0.3 if w == 'darius' else -0.3, 0.7, 0.15)))
            ro.data.splines[0].points[0].co = (*h, 1); ro.data.splines[0].points[1].co = (*(sl + Vector((0.3 if w == 'darius' else -0.3, 0.7, 0.15))), 1)
            for i_, pt in enumerate(ro.data.splines[0].points): pt.keyframe_insert('co', frame=f)
    else:
        keyp(SLED, f, AWAY)
        for w in ('darius', 'bahram'):
            ro = ROPES[w][0]
            for pt in ro.data.splines[0].points: pt.co = (0, 0, -150, 1); pt.keyframe_insert('co', frame=f)
    # egg crack + ingredient tosses
    p = prop_of('kaveh', f)
    if 'egg' in p:
        h = hand_world('kaveh', f, 0, 0.14); k = p.get('crack', 0)
        keyp(EGG, f, h if k < 0.5 else AWAY); keyp(YOLK, f, (h + Vector((0, 0, -0.3 * k * 2))) if k > 0.3 else AWAY)
    else: keyp(EGG, f, AWAY); keyp(YOLK, f, AWAY)
    tossing = p.get('toss') if 'toss' in p else None
    for j, nm in enumerate(('sand', 'clay', 'egg', 'lime', 'ash')):
        for i, bl in enumerate(TOSS[nm]):
            if tossing == j:
                tt = p['toss_t']; h = hand_world('kaveh', f, 0, 0.14) or Vector(TROUGH + (1.0,))
                tgt = Vector((TROUGH[0] + 0.2 * math.cos(i), TROUGH[1] + 0.15 * math.sin(i), 0.5))
                u = min(1, tt / 0.4); pos = h.lerp(tgt, u) + Vector((0.05 * math.cos(i * 2), 0.05 * math.sin(i * 3), 0.5 * math.sin(math.pi * u)))
                keyp(bl, f, pos)
            else: keyp(bl, f, AWAY)
    # ice block into the pit
    p = prop_of('darius', f)
    if p.get('block'):
        a, b = hand_world('darius', f, 0, 0.15), hand_world('darius', f, 1, 0.15); keyp(IBLK, f, (a + b) / 2, card_rot('darius'))
    else: keyp(IBLK, f, AWAY)
    # king's bowl + spoon
    p = prop_of('king', f)
    if p.get('bowl') is not None and 'bowl' in p:
        h0 = hand_world('king', f, 0, 0.16); h1 = hand_world('king', f, 1, 0.16)
        keyp(BOWL, f, h0 + Vector((0, 0, 0.02)), (0, 0, 0)); keyp(SPOON, f, h1 + Vector((0, 0, -0.06)), card_rot('king'))
        BFILL.hide_render = False
    else: keyp(BOWL, f, AWAY); keyp(SPOON, f, AWAY)
for o in [JAR, LAMP, SLU, SLED, EGG, YOLK, IBLK, BOWL, SPOON] + list(MALLETS.values()) + CHIPS + [x for v in TOSS.values() for x in v] + [r[1] for r in ROPES.values()] + [r[2] for r in ROPES.values()]:
    finish_keys(o, 'CONSTANT' if o in CHIPS else 'LINEAR')
for w in ('darius', 'bahram'):
    for fc in fcurves(ROPES[w][0].data):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

# pools: flood spreads from the sluice, frost forms on 'froze'
for w, y0, y1 in POOLS:
    w.scale = (1, 1, 0.2); w.keyframe_insert('scale', frame=1); w.keyframe_insert('scale', frame=F(CUE['flood']))
    w.scale = (1, 1, 1.0); w.keyframe_insert('scale', frame=F(CUE['flood'] + 1.6)); finish_keys(w)
    fm = w.data.materials[0].copy(); w.data.materials[0] = fm
    b_ = fm.node_tree.nodes['Principled BSDF']
    for f_, col, rough in ((1, (0.25, 0.6, 0.85), 0.05), (F(CUE['froze'] - 0.2), (0.25, 0.6, 0.85), 0.05), (F(CUE['slept']), (0.82, 0.94, 1.0), 0.35)):
        b_.inputs['Base Color'].default_value = (*col, 1); b_.inputs['Base Color'].keyframe_insert('default_value', frame=f_)
        b_.inputs['Roughness'].default_value = rough; b_.inputs['Roughness'].keyframe_insert('default_value', frame=f_)

# --- 3D wardrobe: turbans, felt cap, crenellated crown, royal cape
def turban(Rh, col, stripe):
    def b(bm):
        for k in range(5):                                  # wound layers, each a squashed ring, slightly twisted
            z = -0.02 * Rh + k * 0.13 * Rh; rr_ = Rh * (1.04 - 0.06 * k)
            n = 28
            for i in range(n):
                a = 2 * math.pi * i / n
                ellip(bm, Vector((rr_ * math.cos(a), rr_ * math.sin(a), z + 0.04 * Rh * math.sin(a * 2 + k))), (0.12 * Rh, 0.07 * Rh, 0.1 * Rh), (0.3 * (k % 2 * 2 - 1), 0, a + math.pi / 2))
        ellip(bm, Vector((0, 0, 0.55 * Rh)), (0.8 * Rh, 0.8 * Rh, 0.42 * Rh))
        ellip(bm, Vector((0.25 * Rh, -0.9 * Rh, 0.25 * Rh)), (0.16 * Rh, 0.1 * Rh, 0.2 * Rh))      # knot at the front
    o = mk('turban', b, [toon('cloth_turban', col)])
    return o


def felt_cap(Rh):
    def b(bm): lathe_bm(bm, [(Rh * 1.0, -0.05 * Rh), (Rh * 1.02, 0.25 * Rh), (Rh * 0.8, 0.75 * Rh), (Rh * 0.5, 0.95 * Rh), (0.001, 1.0 * Rh)], 32)
    return mk('feltcap', b, [M['cloth_cream']])


def crown(Rh):
    def b(bm):
        lathe_bm(bm, [(Rh * 0.92, -0.05 * Rh), (Rh * 0.95, 0.4 * Rh), (Rh * 0.9, 0.42 * Rh), (Rh * 0.87, -0.03 * Rh)], 40)
        n = 12
        for i in range(n):                                # crenellations: stepped Achaemenid teeth
            a = 2 * math.pi * i / n; c_ = Vector((Rh * 0.92 * math.cos(a), Rh * 0.92 * math.sin(a), 0.5 * Rh))
            m_ = Matrix.Translation(c_) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z') @ Matrix.Diagonal((0.24 * Rh, 0.06 * Rh, 0.22 * Rh, 1))
            bmesh.ops.create_cube(bm, size=1.0, matrix=m_)
            m2 = Matrix.Translation(c_ + Vector((0, 0, 0.16 * Rh))) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z') @ Matrix.Diagonal((0.12 * Rh, 0.06 * Rh, 0.12 * Rh, 1))
            bmesh.ops.create_cube(bm, size=1.0, matrix=m2)
        for i in range(8):                                # jewels around the band
            a = 2 * math.pi * i / 8 - math.pi / 2
            ellip(bm, Vector((Rh * 0.97 * math.cos(a), Rh * 0.97 * math.sin(a), 0.2 * Rh)), (0.07 * Rh, 0.04 * Rh, 0.07 * Rh), (0, 0, a))
    o = mk('crown', b, [M['gold'], flat('jewel_r', (0.9, 0.05, 0.12), 0.1, 0.3)])
    nv = len(o.data.polygons)
    for k, p in enumerate(o.data.polygons):
        if k >= nv - 8 * 80: p.material_index = 1
    return o


def cape3d(Rh, mat):
    me = D.meshes.new('cape'); bm = bmesh.new()
    nu, nv = 14, 16; H, W0, W1 = 1.05, 0.24, 0.5
    V = [[None] * (nu + 1) for _ in range(nv + 1)]
    for j in range(nv + 1):
        v = j / nv
        for i in range(nu + 1):
            u = i / nu - 0.5; w = W0 + (W1 - W0) * v
            V[j][i] = bm.verts.new((u * 2 * w, 0.07 + 0.16 * (1 - (2 * u) ** 2) + 0.07 * v + 0.025 * math.sin(i * 1.7) * v, -H * v))
    for j in range(nv):
        for i in range(nu):
            f_ = bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i])); f_.material_index = 1 if j >= nv - 1 or i in (0, nu - 1) else 0
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat); me.materials.append(M['gold'])
    o = link(D.objects.new('cape', me)); o.modifiers.new('thick', 'SOLIDIFY').thickness = 0.02
    w = o.modifiers.new('billow', 'WAVE'); w.height = 0.02; w.width = 0.35; w.speed = 0.03; w.use_normal = True
    return o


WARD = {'darius': [('turban', (0.85, 0.15, 0.12))], 'bahram': [('turban', (0.12, 0.35, 0.82))], 'kaveh': [('cap',)],
        'king': [('crown',), ('cape',)]}
for who, items in WARD.items():
    pl = PLANES[who]
    d0 = next((v for v in HANDS[who].values() if v.get('head')), None)
    if not d0: continue
    Rh = d0['head'][3]
    for it in items:
        if it[0] == 'turban': o = turban(Rh, it[1], None); zoff = 0.42 * Rh; kind = 'head'
        elif it[0] == 'cap': o = felt_cap(Rh); zoff = 0.42 * Rh; kind = 'head'
        elif it[0] == 'crown': o = crown(Rh); zoff = 0.5 * Rh; kind = 'head'
        else: o = cape3d(Rh, M['cloth_crimson']); kind = 'sh'
        o.parent = pl; o.matrix_parent_inverse = Matrix.Identity(4); o.rotation_mode = 'XYZ'
        prev = None
        for f in range(1, NF + 1):
            dd = HANDS[who].get(f) or {}
            if kind == 'head' and dd.get('head'):
                lx, lz, rot, _ = dd['head']
                loc = (lx + zoff * math.sin(rot), 0.0, lz + zoff * math.cos(rot)); rr_ = (-0.15, rot, 0)
            elif kind == 'sh' and dd.get('sh'):
                a, b = dd['sh']['0'], dd['sh']['1']
                loc = ((a[0] + b[0]) / 2, 0.0, (a[1] + b[1]) / 2 + 0.02); rr_ = (0, 0, 0)
            else: loc, rr_ = (0, 0, -100), (0, 0, 0)
            key = (tuple(round(x, 4) for x in loc), tuple(round(x, 4) for x in rr_))
            if key != prev:
                o.location = loc; o.rotation_euler = rr_; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); prev = key
        finish_keys(o)

# ================================================================ ink on every 3D object + save
SC.frame_set(1)
n_ink = outline.apply(SC, cam, [NOL], px_width=4.0 * 768 / 1280.0, max_t=0.3)
for o in SC.objects:                                      # emissive glows / beams / mist never get shells
    if any(k in o.name for k in ('glow', 'flame', 'beam', 'mist', 'moon', 'sunglare', 'cshadow', 'fibre')):
        for m_ in [m for m in o.modifiers if m.name == 'ink']: o.modifiers.remove(m_)
SC.render.use_persistent_data = True
bpy.ops.wm.save_as_mainfile(filepath=OUTB)
print('WORLD OK', len(SC.objects), 'ink', n_ink)
