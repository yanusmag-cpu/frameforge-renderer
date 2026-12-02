import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
for f in bpy.data.fonts:
    try: f.pack()
    except Exception as e: print('font', e)
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2], relative_remap=True)
print('REL OK', [i.filepath for i in bpy.data.images][:3])
