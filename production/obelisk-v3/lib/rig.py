"""Camera rig: one camera per shot (track-to a look-at empty), bound to timeline markers. Impact kicks live on a
parent 'shaker' so they never disturb the camera path. Clip range is set per world (era isolation)."""
import bpy, math
from mathutils import Vector
import config as C
from .util import key, empty, coll


def build():
    c = coll("Cameras"); scene = bpy.context.scene
    cams = {}
    for sh in C.SHOTS:
        shaker = empty(f"{sh['name']}_shake", (0, 0, 0), coll_=c)
        cd = bpy.data.cameras.new(sh["name"]); cd.lens = sh["lens"]
        cd.clip_start = 0.05; cd.clip_end = C.CLIP[sh["world"]]
        cam = bpy.data.objects.new(sh["name"], cd); c.objects.link(cam); cam.parent = shaker
        tgt = empty(f"{sh['name']}_tgt", sh["keys"][0][2], coll_=c)
        con = cam.constraints.new("TRACK_TO"); con.target = tgt
        con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
        for f, loc, look in sh["keys"]:
            key(cam, "location", f, loc); key(tgt, "location", f, look)
        for I in sh["shakes"]:
            for df, off in ((0, (0, 0, 0)), (1, (0.02, 0, -0.035)), (2, (-0.015, 0, 0.02)), (4, (0, 0, 0))):
                key(shaker, "location", I + df, off)
        m = scene.timeline_markers.new(sh["name"], frame=sh["start"]); m.camera = cam
        cams[sh["name"]] = cam
    scene.camera = cams[C.SHOTS[0]["name"]]
    return cams
