# Alcatraz animation (exec'd by core_scene after the cards): the fake head rolling off the pillow in the hook, the guard's
# torch beam + spot following his drawn hand, the fake head in his hand at the end, sharks circling, searchlights +
# lighthouse sweeping, fog drifting, the raincoat raft, and the per-frame cameras for the hook and the slide.
HEAD0 = HEADS[0]; H0 = HEAD0.location.copy(); R0 = HEAD0.rotation_euler.copy()
for f in range(1, NF + 1):
    t = (f - 1) / FPS; sh = shot_at(t)
    # --- fake head: rolls off the pillow in the hook, sits on the pillow otherwise, in the guard's hand at the end
    if sh == 'hook' and t > 0.9:
        tt = t - 0.9; x = H0.x + 0.55 * tt; z = max(0.12, H0.z + 0.5 * tt - 4.9 * tt * tt * 1.2); y = H0.y - 0.9 * tt
        if z <= 0.12: x = H0.x + 0.55 * tt + 0.2 * (tt - 0.45); y = H0.y - 0.9 * tt
        keyp(HEAD0, f, (x, min(y, CD_ - 0.2), z), (R0.x + 4.0 * tt, R0.y, R0.z + 2.0 * tt))
    elif sh == 'end' and hand_world('guard', f, 1) is not None:
        SC.frame_set(f); p = hand_world('guard', f, 1, 0.14); keyp(HEAD0, f, p + Vector((0, 0, 0.12)), (0.2, 0, 0.0))
    else: keyp(HEAD0, f, H0, R0)
    # --- raft
    r = raft_path(t)
    if r: (x, y, z), rz = r; keyp(RAFT, f, (x, y, z), (0.04 * math.sin(t * 2.3), 0.05 * math.sin(t * 1.9), rz))
    else: keyp(RAFT, f, AWAY, (0, 0, 0))
    # --- the torch: beam + spot from the guard's drawn hand into the cell
    hp = hand_world('guard', f, 1, 0.12) if sh in ('guard', 'baby', 'hook') and 'guard' in PLANES else None
    if sh == 'hook': hp = Vector((HERO[0] + 1.2, -1.5, 1.6))
    if hp is not None:
        tgt = Vector((HERO[0] - 0.25 + (0.15 * math.sin(t * 2) if sh != 'hook' else 0.5 * (t / 1.9)), CD_ - 0.4, 0.8)) if sh != 'baby' else Vector((HERO[0] + 0.4, 1.4, 0.2))
        d = (tgt - hp); q = d.normalized().to_track_quat('Z', 'Y')
        BEAMO.location = hp; BEAMO.rotation_mode = 'QUATERNION'; BEAMO.rotation_quaternion = q; BEAMO.scale = (1, 1, d.length / 4.0)
        TORCH.location = hp; TORCH.rotation_mode = 'QUATERNION'; TORCH.rotation_quaternion = (-d).normalized().to_track_quat('Z', 'Y') if False else d.normalized().to_track_quat('-Z', 'Y'); TORCHL.energy = 260
    else:
        BEAMO.location = AWAY; TORCH.location = AWAY; TORCHL.energy = 0
    for o in (BEAMO, TORCH):
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
    BEAMO.keyframe_insert('scale', frame=f); TORCHL.keyframe_insert('energy', frame=f)
    CELLLAMP.data.energy = 140 if sh in ('dig', 'heads') else 25; CELLLAMP.data.keyframe_insert('energy', frame=f)
for o in (HEAD0, RAFT, BEAMO, TORCH): finish_keys(o, 'LINEAR')
# sharks circling: dorsal fins cutting the surface
for o, ph, rad, (cx_, cy_) in SHARKS:
    for f in range(1, NF + 1, 2):
        t = (f - 1) / FPS; a = ph + t * 0.55
        keyp(o, f, (cx_ + rad * math.cos(a), cy_ + rad * math.sin(a), -0.55 + 0.08 * math.sin(t * 3 + ph)), (0.05 * math.sin(t * 4), 0, a + math.pi / 2))
    finish_keys(o, 'LINEAR')
# searchlights + lighthouse sweep, fog drift
for k, rt in enumerate(SEARCH):
    rt.rotation_euler = (0, 0, k * 2.0); rt.keyframe_insert('rotation_euler', frame=1); rt.rotation_euler = (0, 0, k * 2.0 + 0.35 * NF / FPS); rt.keyframe_insert('rotation_euler', frame=NF); finish_keys(rt)
LBEAM_ROOT.keyframe_insert('rotation_euler', frame=1); LBEAM_ROOT.rotation_euler.z = 0.6 * NF / FPS; LBEAM_ROOT.keyframe_insert('rotation_euler', frame=NF); finish_keys(LBEAM_ROOT)
for o in FOG: o.keyframe_insert('location', frame=1); o.location.x += 25; o.keyframe_insert('location', frame=NF); finish_keys(o)


def cam_frame(t):
    sh = shot_at(t)
    if sh == 'hook':                                        # push in through the bars onto the 'sleeping' prisoner, then whip to the head as it rolls
        u = t / T['hook'][1]; k = u * u * (3 - 2 * u)
        loc = Vector((HERO[0] + 1.2 - 0.9 * k, -2.4 + 2.6 * k, 1.75 - 0.5 * k)); tgt = Vector((HERO[0] - 0.35, CD_ - 0.5 - 0.6 * k, 0.8 - 0.35 * k))
        return loc, tgt, 22 + 8 * k
    if sh == 'slide':                                       # ride down the drainpipe with Morris
        p = Vector(stage_pos('morris', t)); return p + Vector((3.2, -3.4, 2.6)), p + Vector((0.0, 0.4, 1.0)), 24
# the hero cell's bars stay out of the lens when the camera is inside the cell
HF0 = HEROFRONT[0]; HP0 = HF0.location.copy()
for f in range(1, NF + 1):
    t = (f - 1) / FPS; inside = shot_at(t) in ('hook', 'vanish', 'dig', 'heads')
    HF0.location = AWAY if inside else HP0; HF0.keyframe_insert('location', frame=f)
finish_keys(HF0, 'CONSTANT')
