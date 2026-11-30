"""Production render (TAA-ready): PNG (colour managed) + multilayer EXR with motion vectors per frame.
Motion blur OFF (vectors valid; blur re-added in post). Skips frames that already exist (resumable chunks).
python3 render_prod.py file.blend outdir w h spp f0 f1"""
import sys, os, bpy
blend, out, W, H, spp, f0, f1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7])
bpy.ops.wm.open_mainfile(filepath=blend)
s = bpy.context.scene; c = s.cycles
s.render.use_persistent_data = True
TH = int(os.environ.get('TH', '0'))
if TH: s.render.threads_mode = 'FIXED'; s.render.threads = TH
STEP = int(os.environ.get('STEP', '1'))
s.render.resolution_x, s.render.resolution_y = W, H
c.samples = spp; c.use_adaptive_sampling = False; c.filter_width = 1.6
c.seed = 7; c.use_animated_seed = False
c.sample_clamp_indirect = 2.0; c.max_bounces = int(os.environ.get('MB', '2')); c.diffuse_bounces = 1; c.glossy_bounces = 0; c.transparent_max_bounces = 8
s.render.use_motion_blur = False
VEC = os.environ.get('VEC', '1') == '1'          # TAA needs motion vectors (default ON: no flicker)
vl = s.view_layers[0]; vl.use_pass_vector = VEC
c.use_denoising = os.environ.get('DN', '1') == '1'; c.denoiser = 'OPENIMAGEDENOISE'
try: c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = os.environ.get('PF', 'ACCURATE')
except Exception: pass
os.makedirs(out, exist_ok=True)
ims = s.render.image_settings
def to_exr():
    try: ims.media_type = 'MULTI_LAYER_IMAGE'
    except Exception: pass
    ims.file_format = 'OPEN_EXR_MULTILAYER'; ims.color_depth = '16'
def to_png():
    try: ims.media_type = 'IMAGE'
    except Exception: pass
    ims.file_format = 'PNG'; ims.color_depth = '8'
for f in range(f0, f1 + 1, STEP):
    if os.path.exists('%s/%04d.png' % (out, f)) and (not VEC or os.path.exists('%s/%04d.exr' % (out, f))): continue
    s.frame_set(f); bpy.ops.render.render()
    rr = bpy.data.images['Render Result']
    if VEC: to_exr(); rr.save_render('%s/%04d.exr' % (out, f), scene=s)
    to_png(); rr.save_render('%s/%04d.png' % (out, f), scene=s)
    print('FRAME', f, flush=True)
