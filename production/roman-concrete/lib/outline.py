"""Geometry-attached ink outlines (inverted hull) for Cycles.
Each outlined object gets a Solidify shell pushed outward with flipped normals and a black material
that is only visible on back-facing shell polygons. The line therefore moves rigidly with the mesh:
no per-frame contour tracing, no visibility tests, no chaining -> temporally stable.
Thickness is set in world units per object from its distance to the camera path so the on-screen
weight matches the old Freestyle line (~px_width pixels)."""
import bpy, math
from mathutils import Vector

INKC = (0.03, 0.02, 0.04)


def ink_material():
    m = bpy.data.materials.get('INK_HULL')
    if m: return m
    m = bpy.data.materials.new('INK_HULL'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    g = nt.nodes.new('ShaderNodeNewGeometry')
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*INKC, 1); e.inputs[1].default_value = 1.0
    t = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    # ink only for camera rays hitting the far (front-facing after flip) side of the shell;
    # shadow/bounce rays pass straight through so the shell never darkens the object
    lp = nt.nodes.new('ShaderNodeLightPath')
    notcam = nt.nodes.new('ShaderNodeMath'); notcam.operation = 'SUBTRACT'; notcam.inputs[0].default_value = 1.0
    nt.links.new(lp.outputs['Is Camera Ray'], notcam.inputs[1])
    mxf = nt.nodes.new('ShaderNodeMath'); mxf.operation = 'MAXIMUM'
    nt.links.new(g.outputs['Backfacing'], mxf.inputs[0]); nt.links.new(notcam.outputs[0], mxf.inputs[1])
    nt.links.new(mxf.outputs[0], mx.inputs[0]); nt.links.new(e.outputs[0], mx.inputs[1]); nt.links.new(t.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs[0])
    m.use_backface_culling = False
    return m


def cam_samples(scene, cam, step=4):
    pts = []
    for f in range(scene.frame_start, scene.frame_end + 1, step):
        scene.frame_set(f); pts.append(cam.matrix_world.translation.copy())
    return pts


def focal_px(scene, cam):
    r = scene.render
    big = max(r.resolution_x, r.resolution_y)
    return cam.data.lens / cam.data.sensor_width * big


def apply(scene, cam, exclude_collections=(), px_width=2.8, min_t=0.004, max_t=1.5, objects=None):
    mat = ink_material()
    pts = cam_samples(scene, cam)
    fpx = focal_px(scene, cam)
    excl = set()
    for col in exclude_collections:
        excl |= set(col.all_objects)
    import bmesh
    fixed = set()
    n = 0
    pool = list(objects) if objects is not None else list(scene.objects)
    for ob in pool:
        if ob.type == 'MESH' and ob not in excl and ob.data.name not in fixed:
            # the shell needs consistent outward normals (some lofted meshes were wound inward)
            bm = bmesh.new(); bm.from_mesh(ob.data)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            bm.to_mesh(ob.data); bm.free(); fixed.add(ob.data.name)
        if ob in excl or ob.type not in ('MESH', 'CURVE', 'FONT'):
            continue
        if ob.hide_render or not ob.data.materials and ob.type != 'MESH':
            continue
        c = ob.matrix_world @ (sum((Vector(b) for b in ob.bound_box), Vector()) / 8)
        d = min((c - p).length for p in pts)
        if c.z < -50 or (ob.parent and (ob.parent.matrix_world.translation.z < -50)):
            d = 3.0                                   # parked prop: size for a close-up
        t = max(min_t, min(max_t, px_width * d / fpx))
        size = max(ob.dimensions) if ob.type == 'MESH' else 1.0
        t = min(t, max(0.006, 0.1 * size))          # small props: line never larger than the object itself
        sc = max(ob.matrix_world.to_scale())
        mod = ob.modifiers.new('ink', 'SOLIDIFY')
        mod.thickness = t / max(sc, 1e-6)       # positive + offset 1 -> shell grows outward along normals
        mod.offset = 1.0
        mod.use_flip_normals = True
        mod.use_rim = False
        mod.use_even_offset = False      # even-offset spikes on degenerate faces
        if mat.name not in [m.name for m in ob.data.materials if m]:
            ob.data.materials.append(mat)
        mod.material_offset = len(ob.data.materials) - 1
        mod.material_offset_rim = len(ob.data.materials) - 1
        n += 1
    scene.frame_set(scene.frame_start)
    return n


def crease_lines(scene, cam, objects, angle_deg=50.0, px_width=5.5, collection=None):
    """Stable internal lines: take each object's sharp edges (dihedral > angle) and build a thin ink tube
    mesh from them, parented to the object. Lines are geometry, so they never re-trace or toggle."""
    import bmesh
    mat = ink_material()
    pts = cam_samples(scene, cam)
    fpx = focal_px(scene, cam)
    made = 0
    lim = math.radians(angle_deg)
    for ob in objects:
        if ob is None or ob.type != 'MESH':
            continue
        bm = bmesh.new(); bm.from_mesh(ob.data)
        edges = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > lim]
        if not edges:
            bm.free(); continue
        c = ob.matrix_world @ (sum((Vector(b) for b in ob.bound_box), Vector()) / 8)
        d = min((c - p).length for p in pts)
        r = max(0.004, px_width * 0.5 * d / fpx) / max(ob.matrix_world.to_scale())
        tb = bmesh.new()
        for e in edges:
            a, b = e.verts[0].co, e.verts[1].co
            # push the line slightly out along the averaged face normal so it never z-fights the surface
            n = (e.link_faces[0].normal + e.link_faces[1].normal).normalized() * r * 0.5
            v = b - a
            if v.length < 1e-6: continue
            q = v.to_track_quat('Z', 'Y').to_matrix().to_4x4()
            from mathutils import Matrix
            m = Matrix.Translation((a + b) / 2 + n) @ q @ Matrix.Diagonal((r, r, v.length / 2 + r * 0.5, 1))
            bmesh.ops.create_cone(tb, cap_ends=True, segments=6, radius1=1.0, radius2=1.0, depth=2.0, matrix=m)
        bm.free()
        me = bpy.data.meshes.new(ob.name + '_crease'); tb.to_mesh(me); tb.free()
        me.materials.append(mat)
        lo = bpy.data.objects.new(ob.name + '_crease', me)
        (collection or scene.collection).objects.link(lo)
        lo.parent = ob; lo.matrix_parent_inverse.identity()
        lo.visible_shadow = False
        made += 1
    return made
