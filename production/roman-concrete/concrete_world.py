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
from concrete_story import *

CAST, OUTB = sys.argv[1], sys.argv[2]
RND = random.Random(7)
reset()
setup_render((432, 768), 2, frames=(1, NF), mblur=0.0)
SC = C.scene
SC.view_settings.view_transform = 'AgX'
try: SC.view_settings.look = 'AgX - Punchy'
except Exception: pass
SC.view_settings.exposure = -0.2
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


ADOBE = brickmat('stoneblock', (0.86, 0.8, 0.7), (0.62, 0.56, 0.5), 1.4, 0.5)
ADOBE2 = brickmat('brickred', (0.82, 0.42, 0.28), (0.9, 0.82, 0.7), 3.2, 0.42)
DOMEB = brickmat('domebrick', (0.88, 0.56, 0.32), (0.66, 0.42, 0.25), 1.6, 0.5)
TILE_T = brickmat('tile_turq', (0.08, 0.62, 0.72), (0.96, 0.93, 0.84), 9.0, 0.5, emitc=1)
TILE_L = brickmat('tile_lapis', (0.08, 0.2, 0.68), (1.0, 0.78, 0.25), 9.0, 0.5, emitc=1)
ROCK = surface('rock_tunnel', (0.66, 0.48, 0.34), (0.42, 0.29, 0.2), 2.2)
PAVE = surface('pave_stone', (0.82, 0.56, 0.36), (0.55, 0.36, 0.24), 1.6)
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


# ================================================================ Roman-harbour extras
CONC = surface('concrete_roman', (0.74, 0.66, 0.56), (0.52, 0.46, 0.4), 3.5)
MUSH = flat('wet_concrete', (0.55, 0.53, 0.52), 0.25)
MODC = surface('concrete_modern', (0.6, 0.61, 0.63), (0.42, 0.43, 0.45), 0.8)
FOAM = flat('foam', (0.95, 0.98, 1.0), 0.5, 0.25)
ASHM = toon('ash_stone_volc', (0.42, 0.36, 0.34))
SAIL = stripes('sail', (0.95, 0.9, 0.78), (0.8, 0.15, 0.12), 0.9)


def seamat(name, deep=(0.02, 0.3, 0.45), shallow=(0.1, 0.62, 0.7), speed=0.35):
    m = D.materials.new(name); m.use_nodes = True; nt_ = m.node_tree; b = nt_.nodes['Principled BSDF']
    g = node(nt_, 'ShaderNodeNewGeometry'); lw = node(nt_, 'ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    cr = node(nt_, 'ShaderNodeValToRGB'); nt_.links.new(lw.outputs['Facing'], cr.inputs[0])
    cr.color_ramp.elements[0].color = (*shallow, 1); cr.color_ramp.elements[1].color = (*deep, 1)
    tc_ = node(nt_, 'ShaderNodeTexCoord'); mp = node(nt_, 'ShaderNodeMapping'); nt_.links.new(tc_.outputs['Object'], mp.inputs['Vector'])
    mp.inputs['Location'].default_value = (0, 0, 0); mp.inputs['Location'].keyframe_insert('default_value', frame=1)
    mp.inputs['Location'].default_value = (NF / FPS * speed, NF / FPS * speed * 0.6, NF / FPS * 0.3); mp.inputs['Location'].keyframe_insert('default_value', frame=NF)
    n1 = node(nt_, 'ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 1.2; n1.inputs['Detail'].default_value = 6.0
    nt_.links.new(mp.outputs['Vector'], n1.inputs['Vector'])
    bp = node(nt_, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.3; nt_.links.new(n1.outputs['Fac'], bp.inputs['Height'])
    nt_.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    # white foam streaks on crests
    vr = node(nt_, 'ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); vr.inputs['Scale'].default_value = 0.9
    nt_.links.new(mp.outputs['Vector'], vr.inputs['Vector'])
    fr = node(nt_, 'ShaderNodeMapRange'); fr.inputs['From Min'].default_value = 0.04; fr.inputs['From Max'].default_value = 0.0
    nt_.links.new(vr.outputs['Distance'], fr.inputs['Value'])
    fm = node(nt_, 'ShaderNodeMix', data_type='RGBA'); fm.inputs['B'].default_value = (0.9, 0.97, 1.0, 1)
    ml = node(nt_, 'ShaderNodeMath', operation='MULTIPLY'); ml.inputs[1].default_value = 0.55
    nt_.links.new(fr.outputs[0], ml.inputs[0]); nt_.links.new(ml.outputs[0], fm.inputs['Factor'])
    nt_.links.new(cr.outputs[0], fm.inputs['A']); nt_.links.new(fm.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.08; b.inputs['Coat Weight'].default_value = 0.5
    return m


SEA = seamat('sea')


def sea_plane(name, x0, x1, y0, y1, nx, ny, z=0.0, waves=True):
    me = D.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=nx, y_segments=ny, size=0.5)
    bm.to_mesh(me); bm.free()
    o = link(D.objects.new(name, me)); me.materials.append(SEA)
    o.scale = (x1 - x0, y1 - y0, 1); o.location = ((x0 + x1) / 2, (y0 + y1) / 2, z)
    for p in me.polygons: p.use_smooth = True
    if waves:
        for k, (h, w, sp, ox, oy) in enumerate([(0.12, 5.0, 0.06, 0.0, -60), (0.07, 2.6, 0.09, 30, -40), (0.04, 1.3, 0.12, -20, -70)]):
            m_ = o.modifiers.new('wave%d' % k, 'WAVE'); m_.height = h; m_.width = w; m_.speed = sp; m_.narrowness = 1.2
            m_.use_x = True; m_.use_y = True; m_.start_position_x = ox / (x1 - x0); m_.start_position_y = oy / (y1 - y0); m_.falloff_radius = 0
    nol(o); return o


def column_c(x, y, z0, h, r=0.25, mat=None):
    cyl('col', r, h, (x, y, z0 + h / 2), material=mat or M['marble'], verts=16)
    box('colcap', x - r * 1.4, x + r * 1.4, y - r * 1.4, y + r * 1.4, z0 + h, z0 + h + 0.2, M['marble'])


def amphora(x, y, z, s=1.0, rz=0.0, lay=False):
    o = lathe('amphora', [(0.001, 0.0), (0.05 * s, 0.02 * s), (0.17 * s, 0.25 * s), (0.2 * s, 0.5 * s), (0.12 * s, 0.75 * s), (0.06 * s, 0.85 * s),
                          (0.07 * s, 0.95 * s), (0.001, 0.95 * s)], M['terra_plaster'], 16, (x, y, z))
    o.rotation_euler = (math.pi / 2 if lay else 0, 0, rz); return o


def galley(x, y, rz, seed):
    """moored Roman merchant ship: lathed hull, deck, mast, striped square sail, oars, steering oar, stern curl."""
    rr = random.Random(seed); L, W, H = 14.0, 3.6, 1.8
    prof = []
    me = D.meshes.new('hull'); bm = bmesh.new(); rows = []
    for j in range(13):
        v = j / 12; yy = (v - 0.5) * L; w = W / 2 * (1 - (2 * v - 1) ** 4) ** 0.6 + 0.05
        zr = 0.9 * (2 * v - 1) ** 6
        rows.append([bm.verts.new((u * w, yy, -H + (1 - u * u) * 0 + zr + H * (abs(u) ** 2.2))) for u in [-1 + 2 * i / 10 for i in range(11)]])
    for a, b in zip(rows, rows[1:]):
        for i in range(10): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    hull = link(D.objects.new('hull', me)); me.materials.append(M['wood']); hull.modifiers.new('t', 'SOLIDIFY').thickness = 0.08
    for p in me.polygons: p.use_smooth = True
    box('deck', -W / 2 + 0.25, W / 2 - 0.25, -L / 2 + 1.5, L / 2 - 1.5, 0.0, 0.08, M['woodd']).parent = hull
    box('stripe', -W / 2 - 0.02, W / 2 + 0.02, -L / 2 + 1.2, L / 2 - 1.2, -0.45, -0.25, M['cloth_blue']).parent = hull
    c_ = cyl('mast', 0.12, 9.0, (0, 0.5, 4.5), material=M['wood'], verts=10); c_.parent = hull
    c_ = cyl('yard', 0.08, 7.0, (0, 0.5, 8.4), (0, math.pi / 2, 0), M['wood'], 8); c_.parent = hull
    me = D.meshes.new('sail'); bm = bmesh.new(); vs = []
    for j in range(7):
        for i in range(9):
            u = i / 8 - 0.5; v = j / 6
            vs.append(bm.verts.new((u * 6.6, 0.5 + 0.7 * math.sin(math.pi * (u + 0.5)) * math.sin(math.pi * v * 0.9), 8.3 - 5.5 * v)))
    for j in range(6):
        for i in range(8): bm.faces.new((vs[j * 9 + i], vs[j * 9 + i + 1], vs[(j + 1) * 9 + i + 1], vs[(j + 1) * 9 + i]))
    bm.to_mesh(me); bm.free(); so = link(D.objects.new('sail', me)); me.materials.append(SAIL); so.parent = hull
    so.modifiers.new('t', 'SOLIDIFY').thickness = 0.03
    sw = so.modifiers.new('billow', 'WAVE'); sw.height = 0.06; sw.width = 2.5; sw.speed = 0.04
    cu = D.curves.new('sterncurl', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.12
    spn = cu.splines.new('POLY'); spn.points.add(9)
    for i in range(10):
        a = i / 9 * 4.2; spn.points[i].co = (0, -L / 2 + 0.3 - 0.6 * math.sin(a) * (1 - i / 12), 0.3 + 1.6 * (i / 9) + 0.5 * math.cos(a) * i / 9, 1)
    ct = link(D.objects.new('sterncurl', cu)); cu.materials.append(M['wood']); ct.parent = hull
    for s in (-1, 1):
        for k in range(7):
            o = cyl('oar', 0.04, 4.0, (s * (W / 2 + 1.4), -3.0 + k * 1.0, -0.4), (0, s * 1.2, 0), M['wood'], 6); o.parent = hull
    o = cyl('steer', 0.08, 3.6, (W / 2 + 0.3, -L / 2 + 1.4, -0.6), (0.3, 0.4, 0), M['woodd'], 8); o.parent = hull
    for k in range(rr.randint(4, 7)): amphora(rr.uniform(-1, 1), rr.uniform(-4, 4), 0.08, 0.8, rr.uniform(0, 3)).parent = hull
    hull.location = (x, y, 0.15); hull.rotation_euler.z = rz
    for f_ in range(1, NF + 1, 30):                         # gentle bobbing
        hull.location.z = 0.15 + 0.08 * math.sin(f_ * 0.11 + seed); hull.rotation_euler.y = 0.025 * math.sin(f_ * 0.09 + seed)
        hull.keyframe_insert('location', frame=f_); hull.keyframe_insert('rotation_euler', frame=f_)
    return hull


# ================================================================ 1. THE ROMAN HARBOUR (x = 0)
sea_plane('sea_near', -60, 60, -2, 90, 240, 184)
sea_plane('sea_far', -700, 700, -300, 900, 2, 2, -0.05, waves=False)
nol(box('seabed', -700, 700, -300, 900, -8.0, -7.9, M['sand']))
# quay + beach
box('quay', -18, 60, -40, 0, -1.0, PZ, ADOBE)
box('quay_top', -18, 60, -40, 0.4, PZ, PZ + 0.06, PAVE)
for k in range(30): box('quay_coping', -18 + k * 2.6, -18 + k * 2.6 + 2.5, 0.0, 0.5, PZ, PZ + 0.3, M['marble'])
me = D.meshes.new('beach'); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=40, y_segments=20, size=0.5)
for v in bm.verts:
    x_, y_ = v.co.x * 46 - 41, v.co.y * 30 - 13
    v.co = Vector((x_, y_, 0.55 - (y_ + 6) / 10 - 0.03 * math.sin(x_ * 1.3)))
bm.to_mesh(me); bm.free(); be = link(D.objects.new('beach', me)); me.materials.append(M['sand']); nol(be)
for k in range(14):
    rr = random.Random(30 + k)
    sphere('beach_rock', rr.uniform(0.15, 0.4), (rr.uniform(-60, -22), rr.uniform(-8, 0), 0.2), M['rock_stone'], 10, (1.3, 1, 0.7))
for k in range(6): palm(-58 + k * 6.5, -12 + random.Random(k).uniform(-2, 2), random.Random(k + 3).uniform(6, 8), 40 + k)
# the pier: arched concrete piers (opus pilarum) carrying a paved deck out to END_Y
box('pier_deck', -3.0, 3.0, 0.0, END_Y, PZ - 0.6, PZ, CONC)
box('pier_pave', -2.9, 2.9, 0.0, END_Y, PZ, PZ + 0.05, PAVE)
for k in range(9):
    y = 2.5 + k * 4.5
    box('pier_pila', -3.0, 3.0, y - 1.1, y + 1.1, -8.0, PZ - 0.6, CONC)
for k in range(8):
    y = 4.75 + k * 4.5
    for s in (-1, 1): arch_wall('pier_arch', y - 2.25, y + 2.25, s * 3.0 - 0.2 * (s > 0), s * 3.0 + 0.2 * (s < 0), PZ - 0.6, y, 2.3, -0.6, CONC, axis='x', pointed=False)
for s in (-1, 1):
    for k in range(7):
        y = 2.5 + k * 4.5
        box('bollard', s * 2.6 - 0.18, s * 2.6 + 0.18, y - 0.18, y + 0.18, PZ, PZ + 0.6, M['stone'], 0.04)
        torus('foam_ring', 1.6, 0.18, (s * 0.0, y, 0.05), (0, 0, 0), FOAM).scale = (2.4, 0.9, 0.4)
box('pier_head', -4.0, 4.0, END_Y - 3.0, END_Y + 0.4, -8.0, PZ, CONC)
box('pier_head_cap', -4.1, 4.1, END_Y - 3.1, END_Y + 0.5, PZ, PZ + 0.08, PAVE)
# wooden formwork box in the sea where fresh concrete is poured (the cofferdam)
bx, by = BOX
for s in (-1, 1):
    box('form_wall', bx - 2.6, bx + 2.6, by + s * 2.5 - 0.08, by + s * 2.5 + 0.08, -1.0, 1.0, M['wood'])
    box('form_wall', bx + s * 2.5 - 0.08, bx + s * 2.5 + 0.08, by - 2.6, by + 2.6, -1.0, 1.0, M['wood'])
for a in (-1, 0, 1):
    for b in (-1, 1):
        cyl('form_post', 0.12, 3.0, (bx + a * 2.55, by + b * 2.55, 0.0), material=M['woodd'], verts=8)
        cyl('form_post', 0.12, 3.0, (bx + b * 2.55, by + a * 2.55, 0.0), material=M['woodd'], verts=8)
for k in range(6): box('form_plank', bx - 2.6, bx + 2.6, by - 2.62 + k * 1.04, by - 2.52 + k * 1.04, 1.0, 1.06, M['wood'])
CPOOL = box('form_concrete', bx - 2.42, bx + 2.42, by - 2.42, by + 2.42, -0.6, 0.35, MUSH)
# treadwheel crane, ash station, crates, amphorae, ropes
cx_, cy_ = -1.9, 28.0
for s in (-1, 1): box('crane_leg', cx_ - 0.1 + s * 0.6, cx_ + 0.1 + s * 0.6, cy_ - 0.1, cy_ + 0.1, PZ, PZ + 6.0, M['wood'])
cyl('crane_beam', 0.12, 7.0, (cx_, cy_ + 2.4, PZ + 6.2), (math.radians(65), 0, 0), M['wood'], 8)
torus('treadwheel', 1.6, 0.08, (cx_ - 1.1, cy_, PZ + 1.8), (0, math.pi / 2, 0), M['wood'])
torus('treadwheel', 1.6, 0.08, (cx_ - 1.6, cy_, PZ + 1.8), (0, math.pi / 2, 0), M['wood'])
for k in range(8): cyl('wheel_spoke', 0.04, 3.2, (cx_ - 1.35, cy_, PZ + 1.8), (k * math.pi / 8, 0, 0), M['woodd'], 6)
cyl('crane_rope', 0.02, 4.0, (cx_, cy_ + 5.3, PZ + 6.0), material=M['hair_cloth'], verts=6)
box('crane_load', cx_ - 0.4, cx_ + 0.4, cy_ + 4.9, cy_ + 5.7, PZ + 3.2, PZ + 3.9, CONC)
TRO = (-1.2, 34.4)
box('ash_trough', TRO[0] - 0.9, TRO[0] + 0.9, TRO[1] - 0.5, TRO[1] + 0.5, PZ, PZ + 0.55, M['wood'])
box('ash_mix', TRO[0] - 0.8, TRO[0] + 0.8, TRO[1] - 0.4, TRO[1] + 0.4, PZ + 0.3, PZ + 0.5, MUSH)
for k in range(4):
    box('ash_sack', -2.7, -2.0, 31.0 + k * 0.8, 31.7 + k * 0.8, PZ, PZ + 0.75 - 0.08 * k, M['hair_cloth'], 0.12)
lathe('ash_pile', [(0.001, 0), (1.0, 0), (0.001, 0.7)], ASHM, 20, (-2.2, 33.5, PZ))
for k in range(10):
    rr = random.Random(60 + k); amphora(rr.choice((-2.4, 2.3)), rr.uniform(4, 26), PZ, rr.uniform(0.9, 1.2), rr.uniform(0, 3), k % 3 == 0)
for k in range(5): box('crate', 1.6, 2.4, 10 + k * 3.3, 10.8 + k * 3.3, PZ, PZ + 0.7 + 0.2 * (k % 2), M['wood'], 0.03)
# ships moored along the pier
galley(-8.5, 22.0, 0.04, 1); galley(8.6, 16.0, -0.05, 2); galley(16.0, 52.0, 1.2, 3)
for s, y in ((-1, 22.0), (1, 16.0)):
    cu = D.curves.new('mooring', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.025
    sp_ = cu.splines.new('POLY'); sp_.points.add(4)
    for i in range(5):
        u = i / 4; sp_.points[i].co = (s * (2.6 + 3.6 * u), y - 2 + 0.5 * u, PZ + 0.5 - 0.9 * math.sin(math.pi * u) + 0.3 * u, 1)
    link(D.objects.new('mooring', cu)); cu.materials.append(M['hair_cloth'])
# warehouses (horrea) along the quay: arcaded fronts with stocked interiors
for k in range(5):
    x0 = -14 + k * 14.0
    arch_wall('horrea_front', x0, x0 + 12.0, -10.0, -9.4, 7.0, x0 + 6.0, 3.2, 2.6, ADOBE2, pointed=False)
    box('horrea_back', x0, x0 + 12, -22.0, -21.4, PZ, 7.0, ADOBE2)
    for s in (0, 12): box('horrea_side', x0 + s - 0.3, x0 + s, -22, -9.4, PZ, 7.0, ADOBE2)
    me = D.meshes.new('roof'); bm = bmesh.new()
    v = [bm.verts.new(q) for q in [(x0 - 0.5, -8.6, 7.0), (x0 + 12.5, -8.6, 7.0), (x0 + 12.5, -15.7, 9.2), (x0 - 0.5, -15.7, 9.2)]]
    bm.faces.new(v); v2 = [bm.verts.new(q) for q in [(x0 - 0.5, -15.7, 9.2), (x0 + 12.5, -15.7, 9.2), (x0 + 12.5, -22.8, 7.0), (x0 - 0.5, -22.8, 7.0)]]
    bm.faces.new(v2); bm.to_mesh(me); bm.free(); ro = link(D.objects.new('roof_tile', me))
    me.materials.append(toon_bands('roof_t%d' % k, [(-1, (0.86, 0.36, 0.18))] + [(z, (0.7, 0.26, 0.12) if i % 2 else (0.86, 0.36, 0.18)) for i, z in enumerate([j * 0.18 for j in range(1, 60)])], axis=2))
    ro.modifiers.new('t', 'SOLIDIFY').thickness = 0.12
    box('horrea_floor', x0, x0 + 12, -21.4, -9.4, PZ, PZ + 0.04, M['terra_plaster'])
    for j in range(16):
        rr = random.Random(200 + k * 20 + j)
        amphora(x0 + 1.0 + (j % 8) * 1.3, -19.5 + (j // 8) * 1.2, PZ + 0.04, 1.0, rr.uniform(0, 3), j % 5 == 0)
    sphere('horrea_lamp', 0.12, (x0 + 6, -12, 5.2), FLAME, 8)
    point_light('horrea_light', (x0 + 6, -12.5, 5.0), 140, (1.0, 0.62, 0.3), 0.3)
    for s in (-1, 1): box('banner', x0 + 6 + s * 4.0 - 0.6, x0 + 6 + s * 4.0 + 0.6, -9.36, -9.3, 3.4, 6.2, M['cloth_crimson'])
# lighthouse (pharos) on the breakwater
LHX, LHY = 26.0, 70.0
box('breakwater', 14, 60, 66, 74, -8.0, 1.2, CONC)
for k, (w, h) in enumerate([(9.0, 10.0), (7.0, 8.0), (5.2, 7.0)]):
    z0 = 1.2 + sum(hh for _, hh in [(9.0, 10.0), (7.0, 8.0), (5.2, 7.0)][:k])
    box('pharos', LHX - w / 2, LHX + w / 2, LHY - w / 2, LHY + w / 2, z0, z0 + h, ADOBE if k != 1 else M['marble'])
    for j in range(4):
        for s in (-1, 1): box('pharos_win', LHX + s * w / 2 - 0.05 * s, LHX + s * w / 2 + 0.05 * s, LHY - 1.5 + j * 1.0, LHY - 1.0 + j * 1.0, z0 + h * 0.5, z0 + h * 0.7, M['dark'])
sphere('pharos_fire', 1.4, (LHX, LHY, 27.6), FLAME, 16, (1, 1, 1.4))
point_light('pharos_light', (LHX, LHY, 28.5), 4000, (1.0, 0.6, 0.25), 1.0)
# Vesuvius smoking on the horizon + distant hills/town
VX, VY = -260.0, 330.0
o = lathe('vesuvius', [(0.001, 0), (200, 0), (120, 40), (45, 95), (32, 110), (20, 104), (0.001, 104)], M['rock_stone'], 40, (VX, VY, -1)); nol(o)
o = lathe('vesuvius_green', [(0.001, 0), (202, 0), (150, 25), (0.001, 25)], M['leafd'], 40, (VX, VY, -1)); nol(o)
SMOKE = []
for k in range(14):
    rr = random.Random(400 + k)
    o = sphere('smoke', rr.uniform(10, 18), (VX + rr.uniform(-6, 6), VY, 112 + k * 9), flat('smoke%d' % k, (0.75, 0.72, 0.72), 0.9), 12); nol(o)
    o.keyframe_insert('location', frame=1); o.location.x += 30 + k * 2; o.location.z += 25; o.keyframe_insert('location', frame=NF); SMOKE.append(o)
for k in range(12):
    rr = random.Random(500 + k)
    o = sphere('hill', 1.0, (rr.uniform(-400, 300), rr.uniform(250, 420), -2), M['hill'], 16, (rr.uniform(40, 90), rr.uniform(20, 40), rr.uniform(15, 35))); nol(o)
for k in range(30):                                       # white town on the far shore
    rr = random.Random(600 + k); x = rr.uniform(-160, 60); y = rr.uniform(160, 200)
    box('town', x, x + rr.uniform(4, 9), y, y + rr.uniform(4, 8), 0, rr.uniform(3, 9), M['cream_plaster'])
    box('town_roof', x - 0.2, x + 9.2, y - 0.2, y + 8.2, 9, 9.3, M['terra_plaster']).scale = (1, 1, 1)
GULLS = []
for k in range(6):                                        # seagulls circling
    me = D.meshes.new('gull'); bm = bmesh.new()
    v = [bm.verts.new(q) for q in [(-0.6, 0, 0.15), (0, 0.1, 0), (0.6, 0, 0.15), (0, -0.25, 0)]]; bm.faces.new(v); bm.to_mesh(me); bm.free()
    g_ = link(D.objects.new('gull', me)); me.materials.append(M['cloth_cream']); g_.modifiers.new('t', 'SOLIDIFY').thickness = 0.04
    r_ = 8 + k * 3
    for f_ in range(1, NF + 1, 6):
        a = f_ * 0.02 + k
        g_.location = (r_ * math.cos(a), 30 + r_ * math.sin(a), 12 + k * 1.5 + math.sin(f_ * 0.1)); g_.rotation_euler = (0, 0.3 * math.sin(f_ * 0.4), a + math.pi / 2)
        g_.keyframe_insert('location', frame=f_); g_.keyframe_insert('rotation_euler', frame=f_)
    GULLS.append(g_)

# ================================================================ 2. UNDERWATER (x = UND)
uw = lathe('uw_dome', [(0.001, -12), (80, -12), (80, 60), (0.001, 60)], emission_mat('uw_blue', (0.04, 0.35, 0.45), 1.0), 32, (UND, 0, 0)); nol(uw)
bm = bmesh.new(); bm.from_mesh(uw.data); bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.to_mesh(uw.data); bm.free()
nol(box('uw_bed', UND - 60, UND + 60, -60, 60, -6.2, -6.0, M['sand']))
surf = sea_plane('uw_surface', UND - 40, UND + 40, -40, 40, 80, 80, 6.5)
for k in range(30):
    rr = random.Random(700 + k)
    sphere('uw_rock', rr.uniform(0.3, 1.2), (UND + rr.uniform(-20, 20), rr.uniform(-10, 25), -6.0), M['rock_stone'], 10, (1.4, 1.1, 0.7))
for k in range(25):                                       # seaweed
    rr = random.Random(800 + k); x, y = UND + rr.uniform(-15, 15), rr.uniform(-6, 20)
    o = cyl('weed', 0.06, rr.uniform(1.2, 3.0), (x, y, -5.0), material=M['leaf'], verts=6, r2=0.02)
    w_ = o.modifiers.new('sway', 'WAVE'); w_.height = 0.15; w_.width = 0.8; w_.speed = 0.04
for a_ in (-1, 1):
    for b_ in (-1, 1): box('uw_post', UND + a_ * 2.55 - 0.12, UND + a_ * 2.55 + 0.12, b_ * 2.55 - 0.12, b_ * 2.55 + 0.12, -6.0, 6.5, M['woodd'])
UBLOB = [sphere('uw_concrete', 0.7 - 0.04 * k, (UND, 0, 0), MUSH, 14) for k in range(9)]
UPILE = lathe('uw_pile', [(0.001, 0), (2.4, 0), (2.0, 0.6), (0.001, 0.9)], MUSH, 24, (UND, 0, -6.0))
FISH = []
for k in range(10):
    rr = random.Random(900 + k)
    o = sphere('fish', 0.25, (0, 0, 0), M[rr.choice(['cloth_yel', 'cloth_red', 'cloth_teal'])], 10, (1.6, 0.5, 0.7))
    t_ = cyl('fishtail', 0.18, 0.05, (-0.42, 0, 0), (math.pi / 2, 0, 0), o.data.materials[0], 3); t_.parent = o
    for f_ in range(1, NF + 1, 5):
        a = f_ * 0.03 * (1 + k % 3) + k; r_ = 3 + k * 0.6
        o.location = (UND + r_ * math.cos(a), 4 + r_ * math.sin(a), -3 + k * 0.4); o.rotation_euler.z = a + math.pi / 2
        o.keyframe_insert('location', frame=f_); o.keyframe_insert('rotation_euler', frame=f_)
    FISH.append(o)
spl = D.lights.new('uw_sun', 'SPOT'); spl.energy = 9000; spl.spot_size = 1.2; spl.color = (0.7, 0.95, 1.0)
so = link(D.objects.new('uw_sun', spl)); so.location = (UND + 2, -2, 20)
for k in range(6): cyl('uw_ray', 0.5, 14, (UND - 6 + k * 2.4, 2 + k, 0), (0.3, 0.1, 0), shaft_mat('uw_raym', (0.7, 0.95, 1.0), 0.06), 10)

# ================================================================ 3. X-RAY: crystals growing inside the rock (x = XR)
xr_bg = lathe('xr_bg', [(0.001, -20), (60, -20), (60, 40), (0.001, 40)], emission_mat('xr_navy', (0.02, 0.05, 0.14), 1.0), 24, (XR, 0, 0)); nol(xr_bg)
bm = bmesh.new(); bm.from_mesh(xr_bg.data); bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.to_mesh(xr_bg.data); bm.free()
xm = flat('xray_rock', (0.35, 0.6, 0.95), 0.2, 0.6, trans=0.6)
box('xr_block', XR - 2.4, XR + 2.4, -1.2, 1.2, 0.0, 3.2, xm, 0.08)
for k in range(40):                                       # volcanic-ash grains
    rr = random.Random(1000 + k)
    sphere('xr_grain', rr.uniform(0.06, 0.14), (XR + rr.uniform(-2.2, 2.2), rr.uniform(-1.1, 1.1), rr.uniform(0.2, 3.0)), emission_mat('xr_ash', (1.0, 0.45, 0.2), 2.0), 8)
CRYS = []
cm_ = emission_mat('crystal', (0.6, 1.0, 1.0), 4.0)
for k in range(26):
    rr = random.Random(1100 + k)
    o = cyl('crystal', 0.07, 0.9, (XR + rr.uniform(-2.0, 2.0), rr.uniform(-1.0, 1.0), rr.uniform(0.3, 2.8)), (rr.uniform(0, 3), rr.uniform(0, 3), 0), cm_, 6, r2=0.001)
    t0 = CUE['crystals'] - 0.2 + k * 0.05
    o.scale = (0.01, 0.01, 0.01); o.keyframe_insert('scale', frame=1); o.keyframe_insert('scale', frame=F(t0))
    o.scale = (1, 1, 1.4); o.keyframe_insert('scale', frame=F(t0 + 0.5)); CRYS.append(o)
for k in range(12):                                       # seawater drops seeping in
    rr = random.Random(1200 + k); o = sphere('xr_drop', 0.1, (0, 0, 0), emission_mat('xr_water', (0.2, 0.6, 1.0), 3.0), 8, (1, 1, 1.4))
    x_ = XR + rr.uniform(-2, 2)
    for f_ in range(F(12.3), F(14.15) + 1, 3):
        u = ((f_ - F(12.3)) / 40.0 + k / 12) % 1.0
        o.location = (x_, rr.uniform(-1, 1) * 0 - 1.3, 3.6 - 3.0 * u); o.keyframe_insert('location', frame=f_)

# ================================================================ 4. CRACK HEALS (x = CRK)
nol(box('crk_ground', CRK - 200, CRK + 200, -50, 300, -0.3, 0.0, M['sand']))
sea_plane('crk_sea', CRK - 60, CRK + 60, 6, 120, 60, 60, 0.0)
box('crk_block', CRK - 1.8, CRK + 1.8, -0.6, 0.6, 0.0, 2.6, CONC, 0.06)
for k in range(30):
    rr = random.Random(1300 + k)
    sphere('crk_pebble', rr.uniform(0.03, 0.07), (CRK + rr.uniform(-1.7, 1.7), -0.61, rr.uniform(0.1, 2.5)), M['stoned'], 6, (1, 0.4, 1))
me = D.meshes.new('crack'); bm = bmesh.new(); pts = []
rr = random.Random(5)
for i in range(14):
    u = i / 13; pts.append((CRK - 1.5 + 3.0 * u, 1.6 + 0.35 * math.sin(u * 7) + rr.uniform(-0.08, 0.08)))
for (x0_, z0_), (x1_, z1_) in zip(pts, pts[1:]):
    w0 = 0.035
    v = [bm.verts.new(q) for q in [(x0_, -0.62, z0_ - w0), (x1_, -0.62, z1_ - w0), (x1_, -0.62, z1_ + w0), (x0_, -0.62, z0_ + w0)]]; bm.faces.new(v)
bm.to_mesh(me); bm.free(); CRACK = link(D.objects.new('crack', me)); me.materials.append(M['dark']); nol(CRACK)
CRACK.data.vertices.foreach_get
for v in CRACK.data.vertices: pass
CRACK.location = (0, 0, 0)
# crack grows from the left then zips shut from the left: animate with a scale about its left end
piv = D.objects.new('crack_pivot', None); link(piv); piv.location = (CRK - 1.5, -0.62, 1.6); CRACK.parent = piv; CRACK.location = (-(CRK - 1.5), 0.62, -1.6)
for f_, sx in ((1, 0.001), (F(CUE['cracks'] - 0.1), 0.001), (F(CUE['cracks'] + 0.5), 1.0), (F(CUE['seal'] - 0.2), 1.0), (F(CUE['seal'] + 0.6), 0.001)):
    piv.scale = (sx, 1, 1); piv.keyframe_insert('scale', frame=f_)
LIME = []
for k in range(8):
    x_, z_ = pts[1 + k][0], pts[1 + k][1]
    o = sphere('lime_lump', 0.09, (x_, -0.66, z_), emission_mat('lime_glow', (1.0, 1.0, 0.9), 3.0), 10)
    o.scale = (0.01,) * 3; o.keyframe_insert('scale', frame=1); o.keyframe_insert('scale', frame=F(CUE['seal'] - 0.5 + k * 0.05))
    o.scale = (1.3,) * 3; o.keyframe_insert('scale', frame=F(CUE['seal'] - 0.25 + k * 0.05)); o.scale = (0.7,) * 3; o.keyframe_insert('scale', frame=F(CUE['seal'] + 0.5 + k * 0.06))
    LIME.append(o)
point_light('crk_key', (CRK + 1.5, -3.0, 3.0), 300, (1.0, 0.9, 0.8), 0.5)

# ================================================================ 5. MODERN PIER CRUMBLING BESIDE A ROMAN ONE (x = MOD)
sea_plane('mod_sea', MOD - 80, MOD + 80, -1, 120, 120, 90, 0.0)
box('mod_quay', MOD - 30, MOD + 30, -30, 0, -1.0, 1.2, MODC)
box('mod_pier', MOD - 2.5, MOD + 2.5, 0, 26, 0.6, 1.2, MODC)
for k in range(6): box('mod_leg', MOD - 2.0, MOD + 2.0, 2 + k * 4.5 - 0.3, 2 + k * 4.5 + 0.3, -8, 0.6, MODC)
DEBRIS = []
for k in range(22):                                       # chunks of the modern pier break off and fall
    rr = random.Random(1400 + k)
    x_, y_ = MOD + rr.uniform(-2.3, 2.3), rr.uniform(8, 25)
    o = box('mod_chunk', -0.3, 0.3, -0.3, 0.3, -0.2, 0.2, MODC, 0.03); o.location = (x_, y_, 1.0)
    t0 = CUE['crumbling'] - 0.1 + rr.uniform(0, 1.2)
    o.keyframe_insert('location', frame=1); o.keyframe_insert('location', frame=F(t0))
    for j in range(1, 8):
        tt = j * 0.12; o.location = (x_ + rr.uniform(-0.2, 0.2) * j, y_, max(-1.0, 1.0 - 4.9 * tt * tt)); o.rotation_euler = (j * 0.4, j * 0.3, 0)
        o.keyframe_insert('location', frame=F(t0 + tt)); o.keyframe_insert('rotation_euler', frame=F(t0 + tt))
    DEBRIS.append(o)
for k in range(12):                                       # rusty rebar sticking out
    rr = random.Random(1500 + k); cyl('rebar', 0.03, rr.uniform(0.6, 1.4), (MOD + rr.uniform(-2.4, 2.4), rr.uniform(10, 25), 1.2), (rr.uniform(-0.6, 0.6), rr.uniform(-0.6, 0.6), 0), toon('iron_rust', (0.55, 0.25, 0.12)), 6)
box('mod_crackplane', MOD - 2.5, MOD + 2.5, 14.0, 14.2, 0.6, 1.21, M['dark'])
for k in range(4): box('mod_roman_pila', MOD + 9.0, MOD + 15.0, 2 + k * 6 - 1.0, 2 + k * 6 + 1.0, -8, 1.2, CONC)
box('mod_roman_deck', MOD + 9.0, MOD + 15.0, 0, 22, 0.6, 1.2, CONC)
for k in range(3): arch_wall('mod_roman_arch', 2 + k * 6 + 1.0, 2 + k * 6 + 5.0, MOD + 8.8, MOD + 9.2, 0.6, 2 + k * 6 + 3.0, 3.6, -1.0, CONC, axis='x', pointed=False)
fnt = D.curves.new('rlbl', 'FONT'); fnt.body = 'ROMAN'; fnt.size = 1.0; fnt.align_x = 'CENTER'; fnt.extrude = 0.08
lo = link(D.objects.new('label_roman', fnt)); lo.location = (MOD + 12.0, 6.0, 2.2); lo.rotation_euler = (math.pi / 2, 0, 0); fnt.materials.append(M['gold'])
fnt = D.curves.new('mlbl', 'FONT'); fnt.body = 'MODERN'; fnt.size = 0.8; fnt.align_x = 'CENTER'; fnt.extrude = 0.08
lo = link(D.objects.new('label_modern', fnt)); lo.location = (MOD + 0.0, 6.0, 2.2); lo.rotation_euler = (math.pi / 2, 0, 0); fnt.materials.append(M['cloth_red'])
for k in range(4): lathe('traffic_cone', [(0.001, 0), (0.2, 0), (0.04, 0.7), (0.001, 0.7)], M['cloth_yel'] if k % 2 else M['cloth_red'], 12, (MOD - 5 + k * 0.8, -1.5, 1.2))
box('mod_sign', MOD - 6.2, MOD - 5.0, -2.4, -2.3, 1.2, 2.4, M['cloth_yel'])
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
NOONL = ((0.35, 0.45, -0.82), (1.0, 0.9, 0.72), 4.0, 0.0, 0.9, 1.0)
GOLDL = ((-0.75, 0.55, -0.3), (1.0, 0.68, 0.4), 4.4, 0.0, 0.8, 1.3)
for n, a, b in SHOTS:
    if n == 'years':                                       # time-lapse: the sun races round, days and nights flash by
        for f_ in range(F(a), F(b), 3):
            u = (f_ - F(a)) / (F(b) - F(a)); ang = u * 2 * math.pi * 2.5
            d = (math.cos(ang) * 0.6, 0.4, -math.sin(ang) * 0.9 - 0.05); el = math.sin(ang)
            key_light(f_, d, (1.0, 0.85 - 0.25 * (1 - abs(el)), 0.6), max(0.4, 4.6 * el), max(0.0, min(1.0, -el * 2.5)), 0.5, 0.8)
        continue
    L = GOLDL if n == 'end' else NOONL
    key_light(F(a), *L); key_light(max(F(a), F(b) - 1), *L)
for ob in (SUN, sun, FILL.data, RIM.data, fill, rim):
    for fc in fcurves(ob):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
for fc in fcurves(wd.node_tree):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

# ================================================================ characters (2D cards) + hand-locked props + 3D wardrobe
PLANES, HANDS = {}, {}
FLZ = (1024 - 1000) * 2.25 / 1024
for who, places in STAGE.items():
    pl = sprite_plane('spr_' + who, '%s/%s/0001.png' % (CAST, who), NF, 2.25, 0.75, (0, 0, -90), 0.8, cam)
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
    s_ = box('cshadow_' + who, -0.55, 0.55, -0.35, 0.35, 0.0, 0.002, sm_); nol(s_)
    c_ = s_.constraints.new('COPY_LOCATION'); c_.target = pl; c_.use_z = True; c_.use_offset = True
    s_.location.z = FLZ + 0.012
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
WICKER = toon('wood_wicker', (0.78, 0.55, 0.28))
def basket_b(bm):
    lathe_bm(bm, [(0.001, -0.18), (0.2, -0.18), (0.27, 0.0), (0.3, 0.14), (0.28, 0.16)], 20)
    for k in range(2): ellip(bm, Vector((0.3 * (1 if k else -1), 0, 0.16)), (0.03, 0.08, 0.06))
BASKET = mk('prop_basket', basket_b, [WICKER]); BASKET.scale = (0.8, 0.8, 0.8)
BFILL_ = mk('prop_basket_mush', lambda bm: ellip(bm, Vector((0, 0, 0.08)), (0.25, 0.25, 0.07)), [MUSH]); BFILL_.parent = BASKET
BASKET2 = mk('prop_basket2', basket_b, [WICKER])
POUR = [sphere('pour_blob', 0.11 - 0.004 * k, (0, 0, -150), MUSH, 10) for k in range(12)]
SHOVEL = mk('prop_shovel', lambda bm: (lathe_bm(bm, [(0.022, 0.0), (0.022, 1.1)], 8),
                                        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, -0.12)) @ Matrix.Diagonal((0.26, 0.04, 0.3, 1)))), [M['wood']])
SASH = mk('prop_shovel_ash', lambda bm: ellip(bm, Vector((0, -0.05, -0.1)), (0.13, 0.05, 0.12)), [ASHM]); SASH.parent = SHOVEL
PUFF = [sphere('ash_puff', 0.18, (0, 0, -150), flat('ashpuff', (0.55, 0.5, 0.48), 0.9), 8) for k in range(8)]
CUP = mk('prop_cup', lambda bm: lathe_bm(bm, [(0.001, 0), (0.03, 0.0), (0.02, 0.05), (0.07, 0.08), (0.08, 0.15), (0.075, 0.15)], 16), [M['gold']])
CHUNK = box('prop_chunk', -0.12, 0.12, -0.1, 0.1, -0.09, 0.09, MODC, 0.02)
CBITS = [box('chunk_bit', -0.05, 0.05, -0.05, 0.05, -0.04, 0.04, MODC, 0.01) for k in range(9)]
SPLASH = [sphere('splash', random.Random(k).uniform(0.04, 0.11), (0, 0, -150), FOAM if k % 4 == 0 else WATER, 8, (1, 1, 1.6)) for k in range(70)]
for f in range(1, NF + 1):
    SC.frame_set(f)
    t = (f - 1) / FPS; sh = shot_at(t)
    pouring = None
    for who in ('marcus', 'lucius'):
        p = prop_of(who, f)
        if p.get('basket') and who in HANDS:
            a, b = hand_world(who, f, 0, 0.15), hand_world(who, f, 1, 0.15)
            c = (a + b) / 2; R_ = card_rot(who)
            keyp(BASKET, f, c + Vector((0, 0, 0.05)), (R_.x - math.radians(p['tilt']) * 0.9, R_.y, R_.z))
            BFILL_.hide_render = False
            if p.get('pour'): pouring = c + Vector((0, 0.35, 0.0))
            break
    else:
        keyp(BASKET, f, AWAY)
    for i, bl in enumerate(POUR):
        if pouring is not None:
            u = ((t * 2.2 + i / 12) % 1.0); tgt = Vector((BOX[0] + 0.3 * math.sin(i), BOX[1] - 0.6, 0.35))
            pos = pouring.lerp(tgt, u) + Vector((0, 0, 0.6 * math.sin(math.pi * u) * (1 - u)))
            keyp(bl, f, pos)
        else: keyp(bl, f, AWAY)
    held = None
    for who in ('marcus', 'lucius'):
        p = prop_of(who, f)
        if p.get('basket2'): held = (who, p)
    if held:
        a, b = hand_world(held[0], f, 0, 0.15), hand_world(held[0], f, 1, 0.15); keyp(BASKET2, f, (a + b) / 2, card_rot(held[0]))
    else: keyp(BASKET2, f, AWAY)
    p = prop_of('marcus', f)
    if p.get('shovel'):
        a, b = hand_world('marcus', f, 0, 0.12), hand_world('marcus', f, 1, 0.12)
        d = (b - a).normalized(); keyp(SHOVEL, f, a - d * 0.25, (-d).to_track_quat('-Z', 'Y').to_euler())
        SASH.hide_render = False
        ph = p['ph']
        for i, pf in enumerate(PUFF):
            if ph > 0.7:
                u = (ph - 0.7) / 0.3; c_ = Vector((TRO[0] + 0.2 * math.cos(i * 0.8), TRO[1] + 0.2 * math.sin(i * 0.8), PZ + 0.6 + 0.6 * u))
                keyp(pf, f, c_); pf.scale = (0.4 + 1.6 * u,) * 3; pf.keyframe_insert('scale', frame=f)
            else: keyp(pf, f, AWAY)
    else:
        keyp(SHOVEL, f, AWAY)
        for pf in PUFF: keyp(pf, f, AWAY)
    if p.get('cup'):
        h = hand_world('marcus', f, 1, 0.14); keyp(CUP, f, h + Vector((0, 0, -0.02)), (0, 0, 0))
    else: keyp(CUP, f, AWAY)
    p = prop_of('lucius', f)
    if p.get('chunk'):
        h = hand_world('lucius', f, 1, 0.14); k = p['crumble']
        keyp(CHUNK, f, h + Vector((0, 0, 0.06)) if k < 0.5 else AWAY, (0.2, 0.3, 0))
        for i, cb in enumerate(CBITS):
            if k < 0.5: keyp(cb, f, AWAY); continue
            tt = t - (CUE['wrecks'] + 0.1); rr = random.Random(i)
            pos = h + Vector((rr.uniform(-0.2, 0.2) * tt * 3, rr.uniform(-0.1, 0.1), 0.05 - 4.9 * tt * tt))
            keyp(cb, f, pos if pos.z > 0.05 else Vector((pos.x, pos.y, 0.12)), (tt * 8 + i, tt * 5, 0))
    else:
        keyp(CHUNK, f, AWAY)
        for cb in CBITS: keyp(cb, f, AWAY)
    if sh == 'stronger' and t > CUE['stronger'] - 0.25:      # the wave explodes over the pier head
        tt = t - (CUE['stronger'] - 0.25)
        for i, s_ in enumerate(SPLASH):
            rr = random.Random(i * 7)
            v = Vector((rr.uniform(-3.5, 3.5), rr.uniform(-4.5, -1.0), rr.uniform(3.5, 7.0)))
            pos = Vector((rr.uniform(-3.5, 3.5), END_Y + 0.6, 0.5)) + v * tt + Vector((0, 0, -4.9 * tt * tt))
            keyp(s_, f, pos if pos.z > PZ - 0.2 or tt < 0.4 else AWAY)
    else:
        for s_ in SPLASH: keyp(s_, f, AWAY)
    if sh == 'except':                                    # concrete sinking through the water onto the pile
        u = (t - T['except'][0]) / (T['except'][1] - T['except'][0])
        for i, bl in enumerate(UBLOB):
            z = 6.0 - 11.0 * min(1, max(0, u * 1.4 - i * 0.06)) ** 1.3
            keyp(bl, f, Vector((UND + 0.4 * math.sin(i * 1.7 + u * 4), 0.3 * math.cos(i * 2.3), max(-5.3, z))))
    else:
        for bl in UBLOB: keyp(bl, f, AWAY)
for o in [BASKET, BASKET2, SHOVEL, CUP, CHUNK] + POUR + PUFF + CBITS + SPLASH + UBLOB:
    finish_keys(o, 'LINEAR')
for o in SPLASH + PUFF + CBITS: finish_keys(o, 'CONSTANT')
# the poured concrete level rises in the formwork
CPOOL.scale = (1, 1, 1); CPOOL.keyframe_insert('scale', frame=1)


# --- 3D wardrobe: Marcus' felt pileus cap, Dave's hard hat
def pileus(Rh):
    def b(bm): lathe_bm(bm, [(Rh * 1.0, -0.05 * Rh), (Rh * 0.98, 0.3 * Rh), (Rh * 0.7, 0.8 * Rh), (Rh * 0.3, 1.15 * Rh), (0.001, 1.25 * Rh)], 32)
    return mk('pileus', b, [toon('cloth_felt', (0.55, 0.36, 0.2))])


def hardhat(Rh):
    def b(bm):
        lathe_bm(bm, [(Rh * 1.02, 0.0), (Rh * 1.0, 0.35 * Rh), (Rh * 0.8, 0.75 * Rh), (Rh * 0.45, 0.95 * Rh), (0.001, 1.0 * Rh)], 32)
        lathe_bm(bm, [(Rh * 1.02, 0.0), (Rh * 1.25, -0.02 * Rh), (Rh * 1.25, 0.04 * Rh), (Rh * 1.0, 0.06 * Rh)], 32)
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, 0.6 * Rh)) @ Matrix.Diagonal((0.18 * Rh, 2.0 * Rh, 0.7 * Rh, 1)))
    o = mk('hardhat', b, [flat('hat_yellow', (1.0, 0.8, 0.05), 0.35)]); return o


WARD = {'marcus': [('cap',)], 'dave': [('hard',)]}
for who, items in WARD.items():
    pl = PLANES[who]
    d0 = next((v for v in HANDS[who].values() if v.get('head')), None)
    if not d0: continue
    Rh = d0['head'][3]
    for it in items:
        o = pileus(Rh) if it[0] == 'cap' else hardhat(Rh); zoff = 0.42 * Rh
        o.parent = pl; o.matrix_parent_inverse = Matrix.Identity(4); o.rotation_mode = 'XYZ'
        prev = None
        for f in range(1, NF + 1):
            dd = HANDS[who].get(f) or {}
            if dd.get('head'):
                lx, lz, rot, _ = dd['head']; loc = (lx + zoff * math.sin(rot), 0.0, lz + zoff * math.cos(rot)); rr_ = (-0.15, rot, 0)
            else: loc, rr_ = (0, 0, -100), (0, 0, 0)
            key = (tuple(round(x, 4) for x in loc), tuple(round(x, 4) for x in rr_))
            if key != prev:
                o.location = loc; o.rotation_euler = rr_; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); prev = key
        finish_keys(o)

# ================================================================ ink on every 3D object + save
SC.frame_set(1)
n_ink = outline.apply(SC, cam, [NOL], px_width=4.0 * 768 / 1280.0, max_t=0.3)
for o in SC.objects:
    if any(k in o.name for k in ('glow', 'flame', 'fire', 'beam', 'ray', 'smoke', 'cshadow', 'crystal', 'xr_', 'lime_lump', 'splash', 'pour_blob', 'ash_puff', 'uw_dome', 'foam', 'gull')):
        for m_ in [m for m in o.modifiers if m.name == 'ink']: o.modifiers.remove(m_)
SC.render.use_persistent_data = True
bpy.ops.wm.save_as_mainfile(filepath=OUTB)
print('WORLD OK', len(SC.objects), 'ink', n_ink)
