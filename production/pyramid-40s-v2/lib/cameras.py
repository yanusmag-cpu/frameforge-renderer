"""One camera per shot (look-at target empty), bound to the timeline with markers."""
import bpy, math
from mathutils import Vector
import config as C
from .util import empty, coll, key

def build():
    c = coll("Cameras")
    scene = bpy.context.scene
    scene.timeline_markers.clear()
    cams = {}
    for sh in C.SHOTS:
        cd = bpy.data.cameras.new(sh["name"])
        cd.lens = sh["lens"]; cd.sensor_fit = "AUTO"; cd.sensor_width = 36
        cd.clip_start = 0.03; cd.clip_end = 6000
        cam = bpy.data.objects.new(sh["name"], cd); c.objects.link(cam)
        tgt = empty(sh["name"] + "_target", coll_=c)
        con = cam.constraints.new("TRACK_TO"); con.target = tgt
        con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
        keys = list(sh["keys"])
        for f, loc, look in keys:
            key(cam, "location", f, loc); key(tgt, "location", f, look)
        if "whip_in" in sh:                       # arrive mid-whip, settle on the real target
            f, loc, look = sh["whip_in"][0]
            key(tgt, "location", f, look, "BEZIER")
            k_loc = keys[0][2]
            key(tgt, "location", sh["settle"], Vector(k_loc).lerp(Vector(keys[-1][2]), (sh["settle"] - f) / (keys[-1][0] - f)))
        if "whip_out" in sh:                      # leave on a fast pan (linear = no ease-out)
            last = keys[-1]
            key(cam, "location", last[0], last[1], "LINEAR"); key(tgt, "location", last[0], last[2], "LINEAR")
            for f, loc, look in sh["whip_out"]:
                key(cam, "location", f, loc, "LINEAR"); key(tgt, "location", f, look, "LINEAR")
        if sh.get("dof"):
            cd.dof.use_dof = True; cd.dof.focus_object = tgt; cd.dof.aperture_fstop = sh["dof"]["fstop"]
        if sh.get("shake"):
            scene.frame_set(1)
            for I in C.SHAKE_FRAMES:
                if sh["start"] < I < sh["end"] - 4:
                    for df, dz in ((0, 0.0), (1, -0.022), (3, 0.01), (5, 0.0)):
                        f = I + df
                        scene.frame_set(f)
                        p = cam.location.copy()
                        key(cam, "location", f, (p.x, p.y, p.z + dz))
        if sh.get("rhythm"):     # dolly sideways in time with the saw strokes
            scene.frame_set(sh["start"])
            k = 0
            for f in range(sh["start"] + 6, sh["end"], C.STROKE):
                scene.frame_set(f)
                p = cam.location.copy()
                key(cam, "location", f, (p.x + (sh["rhythm"] if k % 2 else -sh["rhythm"]), p.y, p.z))
                k += 1
        m = scene.timeline_markers.new(sh["name"], frame=sh["start"]); m.camera = cam
        cams[sh["name"]] = cam
    scene.camera = cams[C.SHOTS[0]["name"]]
    return cams
