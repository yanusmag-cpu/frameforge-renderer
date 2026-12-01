"""Christmas-Train-2 look for any scene: soft physically-based materials with texture (no toon bands, no
environment outlines). Drop-in replacements for toonlib.toon / toon_bands with the same signatures, picking a
surface type from the material name (plaster, stone, marble, wood, terracotta tile, metal, cloth, liquid)."""
import bpy
from blib import node, D


def _noise_color(nt, base, scale=4.0, amt=0.12, detail=6):
    g = node(nt, 'ShaderNodeNewGeometry')
    n = node(nt, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
    nt.links.new(g.outputs['Position'], n.inputs['Vector'])
    mx = node(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='OVERLAY'); mx.inputs['Factor'].default_value = amt
    mx.inputs['A'].default_value = (*base, 1); nt.links.new(n.outputs['Color'], mx.inputs['B'])
    return mx.outputs['Result'], n.outputs['Fac'], g


def _bump(nt, height, strength, dist=0.02):
    b = node(nt, 'ShaderNodeBump'); b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = dist
    nt.links.new(height, b.inputs['Height']); return b.outputs['Normal']


KIND = [('marble', 'marble'), ('stone', 'stone'), ('step', 'stone'), ('wood', 'wood'), ('stave', 'wood'), ('crate', 'wood'),
        ('roof', 'tile'), ('clay', 'clay'), ('iron', 'metal'), ('hoop', 'metal'), ('gold', 'gold'), ('urine', 'liquid'),
        ('pee', 'liquid'), ('water', 'water'), ('cloth', 'cloth'), ('toga', 'cloth'), ('purple', 'cloth'), ('leaf', 'foliage'),
        ('cypress', 'foliage'), ('hill', 'foliage'), ('ochre', 'plaster'), ('terra', 'plaster'), ('cream', 'plaster'),
        ('pred', 'plaster'), ('pyel', 'plaster')]


def kind_of(name):
    n = name.lower()
    for k, v in KIND:
        if k in n: return v
    return 'plain'


def toon(name, color, emit=0.32, size=0.62, gloss=0.0):
    k = kind_of(name)
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    rough = {'marble': 0.25, 'metal': 0.35, 'gold': 0.25, 'liquid': 0.08, 'water': 0.04, 'cloth': 0.85, 'foliage': 0.8,
             'wood': 0.65, 'tile': 0.6, 'clay': 0.7, 'stone': 0.75, 'plaster': 0.85}.get(k, 0.6 if not gloss else 0.3)
    b.inputs['Roughness'].default_value = rough
    if k in ('metal', 'gold'): b.inputs['Metallic'].default_value = 0.85
    col, fac, g = _noise_color(nt, color, {'plaster': 2.5, 'stone': 5.0, 'wood': 1.5, 'cloth': 30.0}.get(k, 4.0),
                               {'plaster': 0.18, 'stone': 0.22, 'clay': 0.15, 'foliage': 0.2}.get(k, 0.1))
    if k == 'wood':               # wood grain
        w = node(nt, 'ShaderNodeTexWave', wave_type='BANDS'); w.inputs['Scale'].default_value = 6.0
        w.inputs['Distortion'].default_value = 6.0; w.inputs['Detail'].default_value = 3.0
        nt.links.new(g.outputs['Position'], w.inputs['Vector'])
        mx = node(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs['Factor'].default_value = 0.25
        nt.links.new(col, mx.inputs['A']); nt.links.new(w.outputs['Color'], mx.inputs['B']); col = mx.outputs['Result']
        nt.links.new(_bump(nt, w.outputs['Fac'], 0.25), b.inputs['Normal'])
    elif k in ('plaster', 'stone', 'clay', 'foliage'):
        nt.links.new(_bump(nt, fac, {'plaster': 0.25, 'stone': 0.45, 'clay': 0.2, 'foliage': 0.5}[k]), b.inputs['Normal'])
    elif k == 'marble':
        v = node(nt, 'ShaderNodeTexWave'); v.inputs['Scale'].default_value = 2.0; v.inputs['Distortion'].default_value = 12.0
        nt.links.new(g.outputs['Position'], v.inputs['Vector'])
        mx = node(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs['Factor'].default_value = 0.08
        nt.links.new(col, mx.inputs['A']); nt.links.new(v.outputs['Color'], mx.inputs['B']); col = mx.outputs['Result']
        b.inputs['Coat Weight'].default_value = 0.3
    elif k in ('liquid', 'water'):
        b.inputs['Coat Weight'].default_value = 0.6
        if k == 'water': b.inputs['Transmission Weight'].default_value = 0.4
    elif k == 'cloth':
        b.inputs['Sheen Weight'].default_value = 0.6
    nt.links.new(col, b.inputs['Base Color'])
    if emit and k in ('gold',):
        pass
    return m


def toon_bands(name, bands, axis=2, emit=0.32):
    """position-banded colours (roof tile rows, awning stripes) as a soft PBR material."""
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    g = node(nt, 'ShaderNodeNewGeometry'); sp = node(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'], sp.inputs[0])
    prev = None
    for k, (p, c) in enumerate(bands):
        if k == 0:
            rgb = node(nt, 'ShaderNodeRGB'); rgb.outputs[0].default_value = (*c, 1); prev = rgb.outputs[0]; continue
        gt = node(nt, 'ShaderNodeMath', operation='GREATER_THAN'); nt.links.new(sp.outputs[axis], gt.inputs[0]); gt.inputs[1].default_value = p
        mx = node(nt, 'ShaderNodeMix', data_type='RGBA'); mx.inputs['B'].default_value = (*c, 1)
        nt.links.new(gt.outputs[0], mx.inputs['Factor']); nt.links.new(prev, mx.inputs['A']); prev = mx.outputs['Result']
    nt.links.new(prev, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.65
    n = node(nt, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 8.0
    nt.links.new(g.outputs['Position'], n.inputs['Vector'])
    nt.links.new(_bump(nt, n.outputs['Fac'], 0.3), b.inputs['Normal'])
    if 'roof' in name.lower():         # tile ridges along the slope
        br = node(nt, 'ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 3.0; br.inputs['Mortar Size'].default_value = 0.04
        nt.links.new(g.outputs['Position'], br.inputs['Vector'])
        nt.links.new(_bump(nt, br.outputs['Fac'], 0.6, 0.05), b.inputs['Normal'])
    return m


def surface(name, base, dark, scale, kind='voronoi'):
    """paving stones / floor tiles / marble checker in the train look (cf. train cobble_mat)."""
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    g = node(nt, 'ShaderNodeNewGeometry')
    if kind == 'checker':
        v = node(nt, 'ShaderNodeTexChecker'); v.inputs['Scale'].default_value = scale
        v.inputs['Color1'].default_value = (*base, 1); v.inputs['Color2'].default_value = (*dark, 1)
        nt.links.new(g.outputs['Position'], v.inputs['Vector']); nt.links.new(v.outputs['Color'], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = 0.2; b.inputs['Coat Weight'].default_value = 0.4
        return m
    v = node(nt, 'ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); v.inputs['Scale'].default_value = scale
    v2 = node(nt, 'ShaderNodeTexVoronoi'); v2.inputs['Scale'].default_value = scale
    nt.links.new(g.outputs['Position'], v.inputs['Vector']); nt.links.new(g.outputs['Position'], v2.inputs['Vector'])
    r = node(nt, 'ShaderNodeValToRGB')
    r.color_ramp.elements[0].position = 0.0; r.color_ramp.elements[0].color = (*dark, 1)
    r.color_ramp.elements[1].position = 0.1; r.color_ramp.elements[1].color = (*base, 1)
    nt.links.new(v.outputs['Distance'], r.inputs[0])
    tint = node(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='OVERLAY'); tint.inputs['Factor'].default_value = 0.07
    nt.links.new(r.outputs[0], tint.inputs['A']); nt.links.new(v2.outputs['Color'], tint.inputs['B'])
    nt.links.new(tint.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.55
    pw = node(nt, 'ShaderNodeMath', operation='POWER'); pw.inputs[1].default_value = 0.4
    nt.links.new(v.outputs['Distance'], pw.inputs[0])
    nt.links.new(_bump(nt, pw.outputs[0], 0.5, 0.05), b.inputs['Normal'])
    return m
