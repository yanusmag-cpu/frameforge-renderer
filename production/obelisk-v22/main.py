"""
Pyramid skeptic short - 5 s test.  Blender 5.3+.

  Build + open in Blender UI:     blender --python main.py
  Preview stills (half size):     blender -b --python main.py -- --preview 20,70,92,135 --scale 50
  Final render (GPU / Eevee):     blender -b --python main.py -- --render
  One shot only, quick check:     blender -b --python main.py -- --render --frames 52-102 --scale 50 --samples 16
  Also save the .blend:           add  --save pyramid_test.blend
"""
import bpy, sys, os, importlib, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import config
from lib import util, world, environment, characters, cast, stations, landmarks, aswan, modern, testyard, cameras, overlays
for mod in (config, util, world, environment, characters, cast, stations, landmarks, aswan, modern, testyard, cameras, overlays):
    importlib.reload(mod)

def args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--preview", default="")
    p.add_argument("--scale", type=int, default=50)
    p.add_argument("--render", action="store_true")
    p.add_argument("--save", default="")
    p.add_argument("--samples", type=int, default=0)
    p.add_argument("--frames", default="", help="e.g. 52-102 to render one shot")
    p.add_argument("--chunks", type=int, default=0, help="render in resumable N-frame pieces (silent)")
    return p.parse_args(argv)

def clear():
    for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
    for coll in list(bpy.data.collections): bpy.data.collections.remove(coll)
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.lights,
                  bpy.data.curves, bpy.data.node_groups, bpy.data.worlds, bpy.data.actions):
        for b in list(block): block.remove(b)
    util._MATS.clear()

def build(preview=False):
    clear()
    world.render_settings(preview)
    world.sky(); world.lights()
    aswan.build()
    modern.build()
    testyard.build()
    cams = cameras.build()
    overlays.build(cams)
    bpy.context.scene.frame_set(1)
    return cams

def add_voiceover():
    s = bpy.context.scene
    if not os.path.exists(config.VOICEOVER):
        print("No voiceover found at", config.VOICEOVER); return False
    se = s.sequence_editor_create()
    strips = se.strips if hasattr(se, "strips") else se.sequences
    strips.new_sound("Voiceover", config.VOICEOVER, channel=1, frame_start=1)
    return True

def video_output(path):
    s = bpy.context.scene; im = s.render.image_settings
    try: im.media_type = "VIDEO"
    except Exception: pass
    im.file_format = "FFMPEG"
    ff = s.render.ffmpeg
    ff.format = "MPEG4"; ff.codec = "H264"
    ff.constant_rate_factor = "HIGH"; ff.ffmpeg_preset = "GOOD"
    ff.gopsize = 15
    if add_voiceover():
        ff.audio_codec = "AAC"; ff.audio_bitrate = 192
    s.render.filepath = path

def main():
    a = args()
    build(preview=bool(a.preview))
    s = bpy.context.scene
    if a.samples: s.eevee.taa_render_samples = a.samples
    out_dir = os.path.join(HERE, "render"); os.makedirs(out_dir, exist_ok=True)
    if a.save:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, a.save))
    if a.preview:
        s.render.resolution_percentage = a.scale
        s.render.image_settings.file_format = "PNG"
        for f in [int(x) for x in a.preview.split(",")]:
            s.frame_set(f)
            s.render.filepath = os.path.join(out_dir, f"preview_{f:04d}.png")
            bpy.ops.render.render(write_still=True)
    if a.render and a.chunks:
        s.render.resolution_percentage = 100
        d = os.path.join(HERE, "render", "chunks"); os.makedirs(d, exist_ok=True)
        video_output(os.path.join(d, "x.mp4"))
        s.render.ffmpeg.audio_codec = "NONE"
        for f0 in range(1, config.FRAME_END + 1, a.chunks):
            f1 = min(f0 + a.chunks - 1, config.FRAME_END)
            fin = os.path.join(d, f"c_{f0:04d}.mp4")
            if os.path.exists(fin):
                continue
            tmp = os.path.join(d, f"tmp_{f0:04d}.mp4")
            s.frame_start, s.frame_end = f0, f1
            s.render.filepath = tmp
            bpy.ops.render.render(animation=True)
            os.replace(tmp, fin)
            print("CHUNK", f0, f1, flush=True)
        print("DONE ALL CHUNKS")
        return
    if a.render:
        out = config.OUTPUT
        if a.frames:
            f0, f1 = (int(x) for x in a.frames.split("-"))
            s.frame_start, s.frame_end = f0, f1
            out = out.replace(".mp4", f"_{f0}-{f1}.mp4")
        if a.scale != 50 or a.frames:
            s.render.resolution_percentage = a.scale if a.scale != 50 else 100
        video_output(out)
        bpy.ops.render.render(animation=True)
        print("DONE ->", out)

main()
