"""Obelisk Short V3 (full rewrite).
  Preview stills:  python main.py -- --preview 30,120 --scale 50
  Verify a build:  python main.py -- --verify
  Render a range:  python main.py -- --render --frames 1-40
"""
import sys, os, json, argparse, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
from mathutils import Vector
import config as C
from lib import world, world_a, world_b, yard, rig


def args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--preview", default=""); p.add_argument("--scale", type=int, default=100)
    p.add_argument("--samples", type=int, default=0); p.add_argument("--render", action="store_true")
    p.add_argument("--frames", default=""); p.add_argument("--verify", action="store_true")
    p.add_argument("--save", default="")
    return p.parse_args(argv)


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def build(preview=False):
    clear()
    world.render_settings(preview); world.sky(); world.lights()
    t = time.time()
    # animated characters first, while the scene is small (each IK key evaluates the scene), then static worlds
    world_a.build_dynamic(); print(f"A dynamic {time.time() - t:.0f}s", flush=True)
    yard.build_dynamic(); print(f"Y dynamic {time.time() - t:.0f}s", flush=True)
    world_b.build_dynamic(); print(f"B dynamic {time.time() - t:.0f}s", flush=True)
    world_a.build_static(); yard.build_static(); world_b.build_static(); print(f"static {time.time() - t:.0f}s", flush=True)
    cams = rig.build()
    bpy.context.scene.frame_set(1)
    print("objects:", len(bpy.data.objects), "build id:", C.build_id(), flush=True)
    return cams


DRESS = ("Chip", "Bask", "Rope", "Skid", "Lever", "Crate", "Pound", "Jar", "Rubble", "DC", "DS", "DB", "PScrub",
         "PBould", "Shade", "Lad", "HangRope", "Y_", "QF", "V", "House", "BP", "VP", "Tiny")


def verify(cams):
    """Programmatic checks per shot at its preview frames:
    - era isolation: no object of another world inside the camera's clip range
    - ancient/yard density: enough dressing objects in view within 80 m"""
    from bpy_extras.object_utils import world_to_camera_view
    scene = bpy.context.scene
    worlds = {"A": Vector((*C.A0, 0)), "B": Vector((0, 0, 0)), "Y": Vector((*C.Y0, 0))}
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    report = []
    for sh in C.SHOTS:
        cam = cams[sh["name"]]
        for f in C.preview_frames(sh):
            scene.frame_set(f); cp = cam.matrix_world.translation
            leak = [w for w, o in worlds.items() if w != sh["world"] and (o - cp).length < cam.data.clip_end + 400]
            n_in = 0
            if sh["world"] in ("B", "Y"):
                for o in meshes:
                    if not o.name.startswith(DRESS): continue
                    p = o.matrix_world.translation
                    if (p - cp).length > (80 if cp.z < 30 else 400): continue
                    v = world_to_camera_view(scene, cam, p)
                    if 0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0: n_in += 1
            ok = not leak and (sh["world"] == "A" or n_in >= 12)
            report.append(dict(shot=sh["name"], frame=f, world=sh["world"], leak=leak, dressing_in_view=n_in, ok=ok))
            print(("OK  " if ok else "FAIL"), sh["name"], f, "leak", leak, "dressing", n_in, flush=True)
    return report


def main():
    a = args()
    cams = build(preview=bool(a.preview) or a.verify)
    s = bpy.context.scene
    os.makedirs(os.path.join(HERE, "render"), exist_ok=True)
    if a.samples: s.eevee.taa_render_samples = a.samples
    s.render.resolution_percentage = a.scale
    if a.save: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, a.save))
    if a.verify:
        rep = verify(cams)
        json.dump(dict(build_id=C.build_id(), frames=C.FRAME_END, fps=C.FPS, shots=[dict(name=x["name"], world=x["world"],
                  start=x["start"], end=x["end"]) for x in C.SHOTS], checks=rep),
                  open(os.path.join(HERE, "render", "manifest.json"), "w"), indent=1)
        if not all(r["ok"] for r in rep): sys.exit(3)
    if a.preview:
        s.render.image_settings.file_format = "PNG"
        for f in [int(x) for x in a.preview.split(",")]:
            s.frame_set(f); s.render.filepath = os.path.join(HERE, "render", f"preview_{f:04d}.png")
            bpy.ops.render.render(write_still=True)
    if a.render:
        f0, f1 = (int(x) for x in a.frames.split("-")) if a.frames else (1, C.FRAME_END)
        s.frame_start, s.frame_end = f0, f1
        im = s.render.image_settings
        try: im.media_type = "VIDEO"
        except Exception: pass
        im.file_format = "FFMPEG"
        ff = s.render.ffmpeg; ff.format = "MPEG4"; ff.codec = "H264"
        ff.constant_rate_factor = "HIGH"; ff.ffmpeg_preset = "GOOD"; ff.gopsize = 15; ff.audio_codec = "NONE"
        s.render.filepath = os.path.join(HERE, "render", f"chunk_{f0:04d}-{f1:04d}.mp4")
        bpy.ops.render.render(animation=True)
        print("DONE", s.render.filepath)


main()
