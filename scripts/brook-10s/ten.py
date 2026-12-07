exec(open(__file__.replace('ten.py','set_part.py')).read())
SETOBJS=list(bpy.data.objects)
exec(open(os.path.join(D0,'ep1_main.py')).read())
exec(open(os.path.join(D0,'ten_main.py')).read())
if os.environ.get('TEST'):
    for t in [float(x) for x in os.environ['TEST'].split(',')]: frame2(t)
    print('TEST OK'); raise SystemExit
# ================= RENDER SETTINGS
sc.render.engine=os.environ.get('ENG','BLENDER_EEVEE'); sc.eevee.taa_render_samples=int(os.environ.get('SAMP','8'))
if sc.render.engine=='CYCLES':  sc.cycles.device='CPU'; sc.cycles.samples=int(os.environ.get("SAMP","5")); sc.cycles.use_denoising=True
sc.cycles.max_bounces=4; sc.cycles.diffuse_bounces=2; sc.cycles.glossy_bounces=2; sc.cycles.transparent_max_bounces=8; sc.cycles.use_adaptive_sampling=False
sc.render.use_persistent_data=True
try:
    sc.eevee.shadow_ray_count=1; sc.eevee.shadow_step_count=2; sc.eevee.shadow_resolution_scale=0.5
except Exception as e: print(e)
sc.render.resolution_x=int(os.environ.get('RX','720')); sc.render.resolution_y=int(os.environ.get('RY','1280')); sc.render.resolution_percentage=int(os.environ.get("PCT","100"))
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
sc.render.image_settings.file_format='PNG'
out=os.environ.get("OUT","frames/f_")
sc.render.filepath=os.path.join(D,out)
sc.frame_end=295
fr=os.environ.get("FRAMES")
if fr:
    for x in fr.split(","): sc.frame_set(int(x)); sc.render.filepath=os.path.join(D,out+"%04d"%int(x)); bpy.ops.render.render(write_still=True)
else:
    sc.frame_start=int(os.environ.get("FS","1")); sc.frame_end=int(os.environ.get("FE",str(NF)))
    bpy.ops.render.render(animation=True)
print("done")
