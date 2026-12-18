"""Sky gradient with sun glow, key/rim suns, render + colour settings."""
import bpy, math
from mathutils import Vector
import config as C
from .util import hexc, sphere, emit_mat, coll

def sky():
    w = bpy.data.worlds.new("Sky"); bpy.context.scene.world = w
    try: w.use_nodes = True
    except Exception: pass
    nt = w.node_tree; N, L = nt.nodes, nt.links
    for n in list(N):
        if n.type != "OUTPUT_WORLD": N.remove(n)
    out = next(n for n in N if n.type == "OUTPUT_WORLD")
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = N.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, hexc(C.PAL["sky_horizon"])
    e[1].position, e[1].color = 0.6, hexc(C.PAL["sky_top"])
    for pos, col in ((0.04, "#FAC98F"), (0.10, "#F7DDB8"), (0.20, "#D4E2CF"), (0.34, C.PAL["sky_mid"])):
        m = e.new(pos); m.color = hexc(col)
    L.new(sep.outputs["Z"], ramp.inputs["Fac"])
    # sun glow: dot(view, sun)^k
    dot = N.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = Vector(C.RIM_SUN_DIR).normalized()
    L.new(tc.outputs["Generated"], dot.inputs[0])
    mx = N.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; mx.inputs[1].default_value = 0
    L.new(dot.outputs["Value"], mx.inputs[0])
    pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 10.0
    L.new(mx.outputs[0], pw.inputs[0])
    hm = N.new("ShaderNodeMapRange"); hm.inputs["From Min"].default_value = 0.4
    hm.inputs["From Max"].default_value = 0.0
    L.new(sep.outputs["Z"], hm.inputs["Value"])
    gm = N.new("ShaderNodeMath"); gm.operation = "MULTIPLY"
    L.new(pw.outputs[0], gm.inputs[0]); L.new(hm.outputs["Result"], gm.inputs[1])
    pw = gm
    mixc = N.new("ShaderNodeMix"); mixc.data_type = "RGBA"; mixc.blend_type = "MIX"
    mixc.inputs["B"].default_value = hexc(C.PAL["sun_glow"])
    L.new(pw.outputs[0], mixc.inputs["Factor"]); L.new(ramp.outputs["Color"], mixc.inputs["A"])
    bg = N.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = C.WORLD_STRENGTH
    L.new(mixc.outputs["Result"], bg.inputs["Color"]); L.new(bg.outputs[0], out.inputs["Surface"])
    # visible sun disc far behind the pyramid
    d = Vector(C.RIM_SUN_DIR).normalized() * 4000
    sphere("SunDisc", (150, 150, 150), d, emit_mat("SunDisc", "#FFF1C9", 6.0), coll_=coll("Sky"))

def _sun(name, direction, color, strength, angle=1.0, shadow=True):
    ld = bpy.data.lights.new(name, "SUN")
    ld.color = hexc(color)[:3]; ld.energy = strength
    ld.angle = math.radians(angle); ld.use_shadow = shadow
    ob = bpy.data.objects.new(name, ld); coll("Lights").objects.link(ob)
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(direction).normalized())
    return ob

def lights():
    k = C.KEY_SUN
    _sun("KeySun", C.KEY_SUN_DIR, k["color"], k["strength"], k["angle_deg"], True)
    _sun("RimSun", C.RIM_SUN_DIR, C.RIM_SUN["color"], C.RIM_SUN["strength"], 2.0, False)
    _sun("BounceSun", (0.1, -0.2, -1.0), C.BOUNCE["color"], C.BOUNCE["strength"], 10.0, False)

def render_settings(preview=False):
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.render.resolution_x, s.render.resolution_y = C.RES
    s.render.resolution_percentage = 100
    s.render.fps = C.FPS
    s.frame_start, s.frame_end = C.FRAME_START, C.FRAME_END
    ee = s.eevee
    ee.taa_render_samples = C.PREVIEW_SAMPLES if preview else C.EEVEE_SAMPLES
    for attr, val in (("use_raytracing", False), ("use_gtao", True), ("use_shadows", True),
                      ("shadow_ray_count", 1), ("shadow_step_count", 6), ("motion_blur_steps", 1)):
        if hasattr(ee, attr):
            try: setattr(ee, attr, val)
            except Exception: pass
    s.render.use_motion_blur = C.MOTION_BLUR > 0
    s.render.motion_blur_shutter = max(C.MOTION_BLUR, 0.01)
    s.render.film_transparent = False
    vs = s.view_settings
    vs.view_transform = "Standard"; vs.look = "None"; vs.exposure = C.EXPOSURE
    s.render.use_simplify = False
