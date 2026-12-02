# Chicago animation (exec'd by core_scene after the cast cards exist): the hotel rising, the street sinking outside the
# dining-room windows, the stair/ladder at the raised door, every jack in the cellar turning on the whistle, chandeliers,
# and the hook's per-frame camera that rides up the facade.
for f in range(1, NF + 1):
    t = (f - 1) / FPS; sh = shot_at(t)
    HOTEL.location.z = hotel_z(t); HOTEL.keyframe_insert('location', frame=f)
    OUT.location.z = -street_drop(t); OUT.keyframe_insert('location', frame=f)
    vis = sh == 'joke'
    STAIR.location = (0, 0, 0) if sh in ('up',) else AWAY; STAIR.keyframe_insert('location', frame=f)
    LADDER.location = (DOOR[0] - 0.6, HY0 - 1.45, WALK) if vis else AWAY; LADDER.keyframe_insert('location', frame=f)
for o in (HOTEL, OUT, STAIR, LADDER): finish_keys(o, 'LINEAR')
# stair only makes sense while the hotel is still low: scale it with the lift during 'up'
# jacks: a quarter turn per heave, all together, from the whistle on
a, b = CUE['turn'], T['turn'][1]
for k, o in enumerate(JACKS_TURN):
    z0 = o.rotation_euler.z
    o.rotation_euler.z = z0; o.keyframe_insert('rotation_euler', index=2, frame=F(a))
    n = int((b - a) * 5.0 / (2 * math.pi)) + 1
    for i in range(1, n + 1):
        o.rotation_euler.z = z0 + i * 0.5; o.keyframe_insert('rotation_euler', index=2, frame=min(NF, F(a + i * 2 * math.pi / 5.0)))
# gentle chandelier sway in the dining room (it's going up!)
for o in [o for o in SC.objects if o.name.startswith('chandelier') and o.location.x > DINING - 20]:
    for f in range(1, NF + 1, 3):
        t = (f - 1) / FPS; o.rotation_euler = (0.025 * math.sin(t * 2.1 + o.location.x), 0.02 * math.cos(t * 1.7), 0); o.keyframe_insert('rotation_euler', frame=f)


def cam_frame(t):
    """hook: low on Lake St, the camera rides up the facade with the rising hotel, then tilts down at the gap."""
    u = t / T['hook'][1]; k = u * u * (3 - 2 * u); hz = hotel_z(t)
    loc = Vector((DOOR[0] + 14.0 - 6.0 * k, HY0 - 24.0 + 8.0 * k, 1.6 + 9.0 * k + 0.08 * math.sin(t * 31)))
    tgt = Vector((DOOR[0] + 2.0, HY0, FLOOR0 + hz + 3.0 + 7.0 * k))
    return loc, tgt, 20 + 4 * k
