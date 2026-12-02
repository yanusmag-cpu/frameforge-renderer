import sys, os, math, json, random
HERE = COMMON
sys.path.insert(0, FILMDIR); sys.path.insert(0, COMMON); sys.path.insert(0, os.path.join(COMMON, 'lib'))
import bpy, bmesh
from mathutils import Vector, Matrix
from blib import *
from trainlook import toon, toon_bands, surface
import outline
import outline
exec(open(os.path.join(FILMDIR, 'story.py')).read())
CAST, OUTB = sys.argv[1], sys.argv[2]
RND = random.Random(7)
reset()
setup_render((432, 768), 2, frames=(1, NF), mblur=0.0)
SC = C.scene
SC.view_settings.view_transform = 'AgX'
try: SC.view_settings.look = 'AgX - Punchy'
except Exception: pass
SC.view_settings.exposure = 0.0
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

SKYGAIN = float(os.environ.get('SKYGAIN', '0.06'))
# ================================================================ sky: painted day sky with clouds + starry night, keyed by NIGHT
wd = D.worlds.new('w'); SC.world = wd; wd.use_nodes = True; nt = wd.node_tree; bg = nt.nodes['Background']
tc = node(nt, 'ShaderNodeTexCoord'); spx = node(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], spx.inputs[0])
rmp = node(nt, 'ShaderNodeValToRGB'); nt.links.new(spx.outputs[2], rmp.inputs[0])
rmp.color_ramp.elements[0].position = 0.0; rmp.color_ramp.elements[0].color = (0.72, 0.88, 1.0, 1)
e2 = rmp.color_ramp.elements.new(0.05); e2.color = (0.42, 0.7, 1.0, 1)
e3 = rmp.color_ramp.elements.new(0.22); e3.color = (0.12, 0.45, 1.0, 1)
rmp.color_ramp.elements[1].position = 0.6; rmp.color_ramp.elements[1].color = (0.03, 0.22, 0.85, 1)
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
skyt = node(nt, 'ShaderNodeTexSky'); skyt.sky_type = 'HOSEK_WILKIE'; skyt.turbidity = 2.2; skyt.ground_albedo = 0.3
skyt.sun_direction = Vector((-0.45, -0.55, 0.7)).normalized()
hsv = node(nt, 'ShaderNodeHueSaturation'); hsv.inputs['Saturation'].default_value = 1.35; hsv.inputs['Value'].default_value = 1.0
nt.links.new(skyt.outputs['Color'], hsv.inputs['Color'])
skm = node(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); skm.inputs['Factor'].default_value = 1.0; skm.inputs['B'].default_value = (SKYGAIN, SKYGAIN, SKYGAIN, 1)
nt.links.new(hsv.outputs['Color'], skm.inputs['A'])
nt.links.new(rmp.outputs[0], glc.inputs['A']); glc.inputs['B'].default_value = (1.0, 0.8, 0.45, 1)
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
nt.links.new(fin.outputs['Result'], bg.inputs[0]); bg.inputs[1].default_value = 1.0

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
NIGHTL = ((0.5, -0.4, -0.75), (0.55, 0.68, 1.0), 1.6, 1.0, 0.6, 0.7)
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
def proto(name, build, mats, hide=True):
    """build a prototype mesh once; inst() it many times. The prototype itself is parked far below."""
    o = mk(name, build, mats); o.location = (0, 0, -500); return o


def put_inst(src, loc, rz=0.0, s=1.0, sz=None):
    o = inst(src, src.name + '_i', loc, (0, 0, rz), (s, s, s if sz is None else sz)); return o


exec(open(os.path.join(COMMON, 'core_helpers.py')).read())
exec(open(os.path.join(FILMDIR, 'sets.py')).read())
exec(open(os.path.join(COMMON, 'core_scene.py')).read())
