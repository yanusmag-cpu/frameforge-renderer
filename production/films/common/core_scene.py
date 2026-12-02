# Shared scene assembly (exec'd after the film's sets.py): film animation hook, cameras (quaternion keys + per-frame
# tracking shots), light schedule, 2D cast cards + instanced crowds, contact shadows, held props, 3D hats, ink, save.
# The film defines (in story.py / sets.py): STAGE, stage_pos, MOVING, CAM, OVR, cam_frame, SCHED, CROWD_SPOTS, CROWD,
# WARD, NOINK, CARD_SCALE and optionally ANIM (path of a file exec'd after the cards exist).
AWAY = Vector((0, 0, -150))


def sm_(a, b, t): t = min(1, max(0, (t - a) / (b - a))); return t * t * (3 - 2 * t)


for _n in ('OVR', 'MOVING', 'CROWD_SPOTS', 'CROWD', 'WARD', 'NOINK', 'CARD_SCALE'):
    if _n not in globals(): globals()[_n] = {'OVR': (), 'MOVING': (), 'CROWD_SPOTS': [], 'CROWD': (), 'WARD': {}, 'NOINK': (), 'CARD_SCALE': {}}[_n]

# ---------------------------------------------------------------- camera
cd = D.cameras.new('cam'); cam = link(D.objects.new('cam', cd)); SC.camera = cam
cd.sensor_width = 36; cd.clip_start = 0.05; cd.clip_end = 6000
cd.dof.use_dof = True; cd.dof.aperture_fstop = 5.6
foc = D.objects.new('focus', None); link(foc); cd.dof.focus_object = foc

# ---------------------------------------------------------------- 2D cast cards
PLANES, HANDS = {}, {}
FLZ = (1024 - 1000) * 2.25 / 1024


def card(who):
    pl = sprite_plane('spr_' + who, '%s/%s/0001.png' % (CAST, who), NF, 2.25, 0.75, (0, 0, -90), 0.8, cam); nol(pl)
    for n_ in pl.active_material.node_tree.nodes:
        if n_.type == 'TEX_IMAGE': n_.interpolation = 'Linear'
    return pl


for who in STAGE:
    pl = card(who); PLANES[who] = pl
    if who in CARD_SCALE: s_ = CARD_SCALE[who]; pl.scale = (s_, s_, s_)
    hp = '%s/%s/hands.json' % (CAST, who)
    HANDS[who] = {int(k): v for k, v in json.load(open(hp)).items()} if os.path.exists(hp) else {}
    prevl = None
    for f in range(1, NF + 1):
        t = (f - 1) / FPS; pos = stage_pos(who, t)
        moving = isinstance(STAGE[who].get(shot_at(t)), str) or STAGE[who].get(shot_at(t)) in MOVING
        sc_ = CARD_SCALE.get(who, 1.0)
        loc = (pos[0], pos[1], pos[2] - FLZ * sc_) if pos else (0, 0, -90)
        if loc != prevl or moving: pl.location = loc; pl.keyframe_insert('location', frame=f); prevl = loc
    for fc in fcurves(pl):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
BASE = {c: card(c) for c in CROWD}
for i, sp_ in enumerate(CROWD_SPOTS):
    x, y, z = sp_[:3]; typ = sp_[3] if len(sp_) > 3 else CROWD[i % len(CROWD)]
    src = BASE[typ]
    o = src if not src.get('used') else src.copy()
    if src.get('used'): link(o); nol(o)
    src['used'] = 1; o.location = (x, y, z - FLZ)
for c_, o in BASE.items():
    if not o.get('used'): o.location = (0, 0, -90)
# contact shadows
for who, pl in PLANES.items():
    sm2 = D.materials.new('cshadow'); sm2.use_nodes = True; snt = sm2.node_tree; snt.nodes.clear()
    so_ = node(snt, 'ShaderNodeOutputMaterial'); tr = node(snt, 'ShaderNodeBsdfTransparent'); bk = node(snt, 'ShaderNodeEmission'); bk.inputs[0].default_value = (0.05, 0.03, 0.08, 1)
    gco = node(snt, 'ShaderNodeTexCoord'); gr = node(snt, 'ShaderNodeTexGradient', gradient_type='SPHERICAL'); mp = node(snt, 'ShaderNodeMapping'); mp.inputs['Location'].default_value = (-0.5, -0.5, 0)
    snt.links.new(gco.outputs['Generated'], mp.inputs['Vector']); snt.links.new(mp.outputs['Vector'], gr.inputs['Vector'])
    ml = node(snt, 'ShaderNodeMath', operation='MULTIPLY'); ml.inputs[1].default_value = 0.55; snt.links.new(gr.outputs['Fac'], ml.inputs[0])
    mx = node(snt, 'ShaderNodeMixShader'); snt.links.new(ml.outputs[0], mx.inputs[0]); snt.links.new(tr.outputs[0], mx.inputs[1]); snt.links.new(bk.outputs[0], mx.inputs[2])
    snt.links.new(mx.outputs[0], so_.inputs[0])
    sz = 0.55 * CARD_SCALE.get(who, 1.0)
    s_ = box('cshadow_' + who, -sz, sz, -sz * 0.65, sz * 0.65, 0.0, 0.002, sm2); nol(s_)
    c_ = s_.constraints.new('COPY_LOCATION'); c_.target = pl; c_.use_offset = True
    s_.location.z = FLZ * CARD_SCALE.get(who, 1.0) + 0.012


def hand_world(who, f, h, fwd=0.1):
    d = HANDS[who].get(f)
    if not d or str(h) not in d['hands']: return None
    lx, lz = d['hands'][str(h)]; return PLANES[who].matrix_world @ Vector((lx, -fwd, lz))


def head_world(who, f):
    d = HANDS[who].get(f)
    if not d or not d.get('head'): return None
    return PLANES[who].matrix_world @ Vector((d['head'][0], -0.05, d['head'][1]))


def prop_of(who, f): return (HANDS[who].get(f) or {}).get('prop', {})


def hold(o, who, f, h=0, fwd=0.1, off=(0, 0, 0), rot=None):
    """key prop o at the drawn hand h of `who` on frame f (stays in the card plane, in front of the body)."""
    p = hand_world(who, f, h, fwd)
    if p is None: keyp(o, f, AWAY); return False
    keyp(o, f, p + Vector(off), rot if rot is not None else card_rot(who)); return True


# ---------------------------------------------------------------- film-specific animation (props, vehicles, cameras that follow them)
if 'ANIM' in globals(): exec(open(ANIM).read())

# ---------------------------------------------------------------- cameras
QPREV = [None]


def key_cam(f, loc, tgt, lens):
    cam.location = loc; q = (Vector(tgt) - Vector(loc)).normalized().to_track_quat('-Z', 'Y')
    if QPREV[0] is not None and QPREV[0].dot(q) < 0: q = -q
    QPREV[0] = q.copy(); cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = q
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
    cd.lens = lens; cd.keyframe_insert('lens', frame=f); foc.location = tgt; foc.keyframe_insert('location', frame=f)


KEYS = [(t, l, g, ln) for t, l, g, ln in CAM if shot_at(min(t, DUR - 1e-3)) not in OVR]
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    if shot_at(t) in OVR:
        r = cam_frame(t); KEYS.append((t, r[0], r[1], r[2]))
KEYS.sort(key=lambda k: k[0])
cuts, used = set(), []
for i, (t, loc, tgt, lens) in enumerate(KEYS):
    f = F(t)
    if i + 1 < len(KEYS) and KEYS[i + 1][0] - t < 0.05: f = F(KEYS[i + 1][0]) - 1; cuts.add(f)
    if used and f <= used[-1]: f = used[-1] + 1
    used.append(f); key_cam(f, loc, tgt, lens)
for ob in (cam, cam.data, foc):
    for fc in fcurves(ob):
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT' if int(round(kp.co[0])) in cuts else 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'

# ---------------------------------------------------------------- light schedule
for n, a, b in SHOTS:
    key_light(F(a), *SCHED[n]); key_light(max(F(a), F(b) - 1), *SCHED[n])
for ob in (SUN, sun, FILL.data, RIM.data, fill, rim):
    for fc in fcurves(ob):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
for fc in fcurves(wd.node_tree):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
if SWAY: finish_sway()

# ---------------------------------------------------------------- 3D hats on the drawn heads
for who, (fn, zf, tilt, shots) in WARD.items():
    if who not in PLANES: continue
    pl = PLANES[who]; d0 = next((v for v in HANDS[who].values() if v.get('head')), None)
    if not d0: continue
    Rh = d0['head'][3]; o = fn(Rh); zoff = zf * Rh; nol_ok = False
    o.parent = pl; o.matrix_parent_inverse = Matrix.Identity(4); o.rotation_mode = 'XYZ'; prevk = None
    for f in range(1, NF + 1):
        dd = HANDS[who].get(f) or {}; t = (f - 1) / FPS
        if dd.get('head') and (shots is None or shot_at(t) in shots):
            lx, lz, rot, _ = dd['head']; loc = (lx + zoff * math.sin(rot), 0.0, lz + zoff * math.cos(rot)); rr_ = (tilt, rot, 0)
        else: loc, rr_ = (0, 0, -100), (0, 0, 0)
        key = (tuple(round(x, 4) for x in loc), tuple(round(x, 4) for x in rr_))
        if key != prevk:
            o.location = loc; o.rotation_euler = rr_; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); prevk = key
    finish_keys(o, 'CONSTANT')

# ---------------------------------------------------------------- ink + save
SC.frame_set(1)
n_ink = outline.apply(SC, cam, [NOL], px_width=4.0 * 768 / 1280.0, max_t=0.3)
for o in SC.objects:
    if any(k in o.name for k in ('glow', 'cshadow', 'smoke', 'label', 'window_glass', 'beam') + tuple(NOINK)):
        for m_ in [m for m in o.modifiers if m.name == 'ink']: o.modifiers.remove(m_)
SC.render.use_persistent_data = True
bpy.ops.wm.save_as_mainfile(filepath=OUTB)
print('WORLD OK', len(SC.objects), 'ink', n_ink)
