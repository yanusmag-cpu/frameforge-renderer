"""Camera-locked bold text (white/colour fill + thick black outline + drop shadow)."""
import bpy, os, math
from mathutils import Vector
import config as C
from .util import emit_mat, coll, key, hide_outside

def _font():
    for p in C.FONT_CANDIDATES:
        if os.path.exists(p):
            try: return bpy.data.fonts.load(p, check_existing=True)
            except Exception: pass
    return None

def _text(name, body, size, m, font, offset=0.0, c=None):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.offset = offset
    if font: cu.font = font
    cu.materials.append(m)
    ob = bpy.data.objects.new(name, cu); c.objects.link(ob)
    return ob

def build(cams):
    c = coll("Overlays")
    font = _font()
    shots = {s["name"]: s for s in C.SHOTS}
    ink = emit_mat("TextInk", "#0B0906", 1.0)
    shadow = emit_mat("TextShadow", "#000000", 1.0)
    for n, ov in enumerate(C.OVERLAYS):
        sh = shots[ov["shot"]]; cam = cams[ov["shot"]]
        K = 0.06                            # pull text right up to the lens so nothing can occlude it
        dist = sh["lens"] / 18.0 * K        # at lens/18 the frame is exactly 2 units tall
        pre = ov.get("name", f"OV{n}")
        grp = bpy.data.objects.new(pre, None); c.objects.link(grp)
        grp.parent = cam; grp.location = (ov["pos"][0] * K, ov["pos"][1] * K, -dist)
        words = []
        for w, col in ov["words"]:
            fill = _text(f"{pre}_{w}", w, ov["size"], emit_mat(f"Txt{col}", col, 1.0), font, c=c)
            words.append(fill)
        bpy.context.view_layer.update()
        gap = ov["size"] * 0.28
        total = sum(o.dimensions.x for o in words) + gap * (len(words) - 1)
        x = -total / 2
        for o in words:
            wdt = o.dimensions.x
            o.parent = grp; o.location = (x + wdt / 2, 0, 0.0); x += wdt + gap
            body = o.data.body
            ol = _text(o.name + "_ink", body, ov["size"], ink, font, offset=ov["size"] * 0.075, c=c)
            ol.parent = o; ol.location = (0, 0, -0.02)
            sd = _text(o.name + "_shadow", body, ov["size"], shadow, font, offset=ov["size"] * 0.075, c=c)
            sd.parent = o; sd.location = (ov["size"] * 0.04, -ov["size"] * 0.06, -0.04)
            for t in (o, ol, sd):
                hide_outside(t, ov["frame"], sh["end"])
        f0 = ov["frame"]
        if ov["anim"] == "slam":
            seq = [(f0, 2.6), (f0 + 3, 0.9), (f0 + 5, 1.06), (f0 + 7, 1.0)]
        else:
            seq = [(f0, 0.2), (f0 + 3, 1.18), (f0 + 5, 0.95), (f0 + 7, 1.0)]
        for f, s in seq:
            key(grp, "scale", f, (s * K, s * K, s * K))
        # gentle breathing so text never sits dead still
        key(grp, "rotation_euler", f0, (0, 0, math.radians(-2.5 if n % 2 else 2.5)))
        key(grp, "rotation_euler", sh["end"], (0, 0, 0))
