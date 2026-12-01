# Scene assembly for the Niagara film (exec'd after niagara_sets.py): barrels, lids, boat, cameras (keyed + per-frame
# barrel-tracking shots), light schedule, 2D cast cards + instanced 1901 crowds, held props, 3D hats, ink, save.
AWAY = Vector((0, 0, -150))


def sm_(a, b, t): t = min(1, max(0, (t - a) / (b - a))); return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- Annie's barrel + lid
for f in range(1, NF + 1):
    t = (f - 1) / FPS; b = barrel_path(t)
    if b: ABARREL.location = b[0]; ABARREL.rotation_euler = b[1]
    else: ABARREL.location = AWAY; ABARREL.rotation_euler = (0, 0, 0)
    ABARREL.keyframe_insert('location', frame=f); ABARREL.keyframe_insert('rotation_euler', frame=f)
    sh = shot_at(t)
    if sh == 'rescue' and t > CUE['open_']:                       # the lid pops off and tumbles away
        tt = t - CUE['open_']; ALID.location = (0.0, -0.9 * tt, 0.78 + 1.6 * tt - 4.9 * tt * tt * 0.5); ALID.rotation_euler = (2.5 * tt, 0.6 * tt, 0)
    elif sh == 'alive': ALID.location = (0.9, -1.2, -0.2); ALID.rotation_euler = (1.5, 0, 0.4)
    elif sh == 'hook': ALID.location = (0, 0, -60); ALID.rotation_euler = (0, 0, 0)
    else: ALID.location = (0, 0, 0.78); ALID.rotation_euler = (0, 0, 0)
    ALID.keyframe_insert('location', frame=f); ALID.keyframe_insert('rotation_euler', frame=f)
    # the cat's barrel
    if sh == 'cattest':
        CBARREL.location = (CATBANK[0] + 0.6, CATBANK[1] + 0.5, LAND_Z + 0.5); CBARREL.rotation_euler = (0, 0, 0.3)
        CLID.location = (0, 0, 0.49) if t > CUE['catin'] + 0.35 else (0.55, -0.1, -0.45); CLID.rotation_euler = (0, 0, 0) if t > CUE['catin'] + 0.35 else (1.4, 0, 0.3)
    elif sh == 'friend':
        u = (t - T['friend'][0]) / (T['friend'][1] - T['friend'][0])
        CBARREL.location = (-55.0 + 5 * u, -66 + 8 * u, 0.0 + 0.08 * math.sin(t * 5)); CBARREL.rotation_euler = (0.3 * math.sin(t * 2), 0.25 * math.sin(t * 1.7), t)
        CLID.location = (0, 0, 0.49); CLID.rotation_euler = (0, 0, 0)
    elif sh == 'catfine':
        CBARREL.location = (ROCKS[0] - 0.7, ROCKS[1], ROCKS[2] + 0.55); CBARREL.rotation_euler = (1.57, 0, 0.5)
        CLID.location = (0, 0, -60); CLID.rotation_euler = (0, 0, 0)
    else: CBARREL.location = AWAY; CLID.location = (0, 0, 0.49); CLID.rotation_euler = (0, 0, 0)
    for o in (CBARREL, CLID): o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    bt = boat_at(t)
    ROW.location = (bt[0], bt[1], bt[2] - 0.1 + 0.05 * math.sin(t * 2)) if bt else AWAY; ROW.rotation_euler = (0.03 * math.sin(t * 1.7), 0.04 * math.sin(t * 2.1), 0.2)
    ROW.keyframe_insert('location', frame=f); ROW.keyframe_insert('rotation_euler', frame=f)
    # inside the barrel: lid swings down, light dies to the air-hole glow
    if t < 21.55: ILID.location = (INT - 1.6, 0.4, 2.75); ILID.rotation_euler = (0, -1.2, 0)
    else:
        u = sm_(21.55, 22.0, t); ILID.location = (INT - 1.6 * (1 - u), 0.4 * (1 - u), 2.72); ILID.rotation_euler = (0, -1.2 * (1 - u), 0)
    ILID.keyframe_insert('location', frame=f); ILID.keyframe_insert('rotation_euler', frame=f)
INTL.data.energy = 120; INTL.data.keyframe_insert('energy', frame=F(21.6)); INTL.data.energy = 6; INTL.data.keyframe_insert('energy', frame=F(22.05))
# the stolen barrel on the handcart
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    if shot_at(t) == 'thief':
        p = stage_pos('manager', t); CART.location = (p[0] + 1.35, -0.6, 0.0)
    else: CART.location = AWAY
    CART.keyframe_insert('location', frame=f)
for o in (ABARREL, ALID, CBARREL, CLID, ROW, ILID, CART): finish_keys(o)

for o, d in SPLASH:                                               # inked splash burst at the landing
    o.keyframe_insert('location', frame=F(LAND_T) - 1); o.keyframe_insert('scale', frame=F(LAND_T) - 1)
    for f in range(F(LAND_T), F(T['smash'][1]) + 1, 2):
        tt = (f - 1) / FPS - LAND_T; L_ = barrel_path(LAND_T + 0.001)[0]
        o.location = Vector((L_[0], L_[1], -H_DROP)) + d * (2.0 + 9.0 * tt) + Vector((0, 0, -6.0 * tt * tt)); s_ = max(0.01, 0.45 * (1 - (tt - 0.25) / 0.35)) if tt > 0.25 else 0.1 + 1.4 * tt
        o.scale = (s_, s_, s_); o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
    o.location = (0, 0, -300); o.keyframe_insert('location', frame=F(T['smash'][1]) + 2)

# ---------------------------------------------------------------- cameras (quaternion keys, per-frame barrel-tracking shots)
cd = D.cameras.new('cam'); cam = link(D.objects.new('cam', cd)); SC.camera = cam
cd.sensor_width = 36; cd.clip_start = 0.05; cd.clip_end = 3000
cd.dof.use_dof = True; cd.dof.aperture_fstop = 5.6
foc = D.objects.new('focus', None); link(foc); cd.dof.focus_object = foc
OVR = ('hook', 'drift', 'smash')


def cam_frame(t):
    sh = shot_at(t); B = Vector(barrel_path(t)[0])
    if sh == 'hook':
        if t < CUE['hookover']: return B + Vector((1.6 + 0.12 * math.sin(t * 13), -4.6, 1.9 + 0.1 * math.sin(t * 17))), B + Vector((0, 3.5, 1.0)), 24
        tt = t - CUE['hookover']; k = sm_(0, 0.5, tt)
        return B + Vector((1.6, -4.6, 1.9)).lerp(Vector((2.0, 4.5, 3.0)), k), B + Vector((0, 0, 0.9)), 24
    if sh == 'drift': return B + Vector((-2.2, -7.0, 1.3)), B + Vector((0.4, 10.0, -0.7)), 24
    if sh == 'smash': return B + Vector((4.0, 6.5, 1.5)) if t < LAND_T else Vector((9.0, brink_y(0) + 8.0 + 14.0, -H_DROP + 6.0)) + Vector((math.sin(t * 50), 0, math.cos(t * 43))) * 0.15 * math.exp(-(t - LAND_T) * 4), B, 24
    return None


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
    if shot_at(t) in OVR: r = cam_frame(t); KEYS.append((t, r[0], r[1], r[2]))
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
DAY = ((0.35, 0.5, -0.8), (1.0, 0.92, 0.78), 4.6, 0.0, 1.2, 1.1)
ROOML = ((0.3, 0.5, -0.8), (1.0, 0.8, 0.6), 0.6, 0.0, 0.5, 0.3)
INSIDE = ((0.0, 0.0, -1.0), (1.0, 0.9, 0.7), 0.0, 0.0, 0.25, 0.0)
GOLD = ((-0.75, 0.55, -0.3), (1.0, 0.64, 0.38), 4.4, 0.0, 0.9, 1.4)
SCHED = {'hook': DAY, 'broke': ROOML, 'plan': DAY, 'cattest': DAY, 'friend': DAY, 'catfine': DAY, 'straps': INSIDE, 'drift': DAY, 'smash': DAY,
         'rescue': DAY, 'alive': DAY, 'thief': NIGHTL, 'poor': NIGHTL, 'end': GOLD}
for n, a, b in SHOTS:
    key_light(F(a), *SCHED[n]); key_light(max(F(a), F(b) - 1), *SCHED[n])
for ob in (SUN, sun, FILL.data, RIM.data, fill, rim):
    for fc in fcurves(ob):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
for fc in fcurves(wd.node_tree):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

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
    hp = '%s/%s/hands.json' % (CAST, who)
    HANDS[who] = {int(k): v for k, v in json.load(open(hp)).items()} if os.path.exists(hp) else {}
    prevl = None
    for f in range(1, NF + 1):
        t = (f - 1) / FPS; pos = stage_pos(who, t)
        moving = STAGE[who].get(shot_at(t)) in ('catwalk', 'sneak', 'boat', 'barrel')
        loc = (pos[0], pos[1], pos[2] - FLZ) if pos else (0, 0, -90)
        if loc != prevl or moving: pl.location = loc; pl.keyframe_insert('location', frame=f); prevl = loc
    for fc in fcurves(pl):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
if 'cat' in PLANES: PLANES['cat'].scale = (0.42, 0.42, 0.42)                      # a cat-sized card
# instanced 1901 crowds on the banks and the rock shelf (linked copies of six drawn types)
CROWD_SPOTS = []
rr = random.Random(5)
for k in range(16):
    y = RAIL[1] - 28 + k * 3.6
    if abs(y - RAIL[1]) < 3.5: continue
    CROWD_SPOTS.append((RAIL[0] - 0.4 + rr.uniform(-1.2, 0.6), y + rr.uniform(-0.6, 0.6), LAND_Z))
for k in range(9): CROWD_SPOTS.append((-60.2 - rr.uniform(0, 3), -36 + k * 3.8, LAND_Z))
for k in range(9): CROWD_SPOTS.append((59.6 + rr.uniform(0, 3), -40 + k * 4.2, LAND_Z))
for k in range(12): CROWD_SPOTS.append((44 + rr.uniform(0, 10), 32 + k * 2.6, -H_DROP + 0.4))
for k in range(4): CROWD_SPOTS.append((CATBANK[0] - 3.5 - rr.uniform(0, 3), CATBANK[1] - 6 + k * 4.0, LAND_Z))
BASE = {c: card(c) for c in ('c1', 'c2', 'c3', 'c4', 'c5', 'c6')}
for i, (x, y, z) in enumerate(CROWD_SPOTS):
    src = BASE['c%d' % (1 + i % 6)]
    o = src if i < 6 else src.copy()
    if i >= 6: link(o); nol(o)
    o.location = (x, y, z - FLZ)
# contact shadows for the main cast
for who, pl in PLANES.items():
    sm2 = D.materials.new('cshadow'); sm2.use_nodes = True; snt = sm2.node_tree; snt.nodes.clear()
    so_ = node(snt, 'ShaderNodeOutputMaterial'); tr = node(snt, 'ShaderNodeBsdfTransparent'); bk = node(snt, 'ShaderNodeEmission'); bk.inputs[0].default_value = (0.05, 0.03, 0.08, 1)
    gco = node(snt, 'ShaderNodeTexCoord'); gr = node(snt, 'ShaderNodeTexGradient', gradient_type='SPHERICAL'); mp = node(snt, 'ShaderNodeMapping'); mp.inputs['Location'].default_value = (-0.5, -0.5, 0)
    snt.links.new(gco.outputs['Generated'], mp.inputs['Vector']); snt.links.new(mp.outputs['Vector'], gr.inputs['Vector'])
    ml = node(snt, 'ShaderNodeMath', operation='MULTIPLY'); ml.inputs[1].default_value = 0.55; snt.links.new(gr.outputs['Fac'], ml.inputs[0])
    mx = node(snt, 'ShaderNodeMixShader'); snt.links.new(ml.outputs[0], mx.inputs[0]); snt.links.new(tr.outputs[0], mx.inputs[1]); snt.links.new(bk.outputs[0], mx.inputs[2])
    snt.links.new(mx.outputs[0], so_.inputs[0])
    sz = 0.25 if who == 'cat' else 0.55
    s_ = box('cshadow_' + who, -sz, sz, -sz * 0.65, sz * 0.65, 0.0, 0.002, sm2); nol(s_)
    c_ = s_.constraints.new('COPY_LOCATION'); c_.target = pl; c_.use_offset = True
    s_.location.z = FLZ + 0.012


def hand_world(who, f, h, fwd=0.1):
    d = HANDS[who].get(f)
    if not d or str(h) not in d['hands']: return None
    lx, lz = d['hands'][str(h)]; return PLANES[who].matrix_world @ Vector((lx, -fwd, lz))


def prop_of(who, f): return (HANDS[who].get(f) or {}).get('prop', {})


# ---------------------------------------------------------------- held props: crowbar into the lid seam, oars on the boat's oarlocks
for k, o in enumerate(OARS): o.parent = ROW
for f in range(1, NF + 1):
    t = (f - 1) / FPS; sh = shot_at(t)
    for k, side in enumerate((-1, 1)):
        ph = t * 3.0 if (sh == 'rescue' and t < T['rescue'][0] + 1.0) else 1.2
        Bl = Vector((side * 1.9, 0.35 + 0.55 * math.sin(ph), 0.0 + 0.3 * max(0.0, math.cos(ph)))); Hd = Vector((side * 0.15, 0.35 - 0.3 * math.sin(ph), 0.95))
        d = Hd - Bl; OARS[k].location = Bl; OARS[k].rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); OARS[k].scale = (1, 1, d.length / 2.4)
        for dp in ('location', 'rotation_euler', 'scale'): OARS[k].keyframe_insert(dp, frame=f)
    if sh == 'rescue' and T['rescue'][0] + 0.95 < t < CUE['open_'] + 0.3:
        SC.frame_set(f)
        a, b = hand_world('resc1', f, 0, 0.12), hand_world('resc1', f, 1, 0.12)
        tip = ABARREL.matrix_world @ Vector((0.0, 0.0, 0.72))
        if a is not None and b is not None:
            m = (a + b) / 2; d = tip - m; keyp(CROWBAR, f, m - d.normalized() * 0.15, d.to_track_quat('Z', 'Y').to_euler()); CROWBAR.scale = (1, 1, (d.length + 0.15) / 1.0); CROWBAR.keyframe_insert('scale', frame=f)
            continue
    keyp(CROWBAR, f, AWAY)
for o in [CROWBAR] + OARS: finish_keys(o, 'LINEAR')


# ---------------------------------------------------------------- 3D hats: Annie's big flowered hat, the manager's bowler
def bighat(Rh):
    def b(bm):
        lathe_bm(bm, [(Rh * 0.92, 0.0), (Rh * 0.88, 0.45 * Rh), (Rh * 0.6, 0.62 * Rh), (0.001, 0.66 * Rh)], 32)
        lathe_bm(bm, [(Rh * 0.92, 0.02 * Rh), (Rh * 1.55, -0.06 * Rh), (Rh * 1.6, 0.0), (Rh * 0.95, 0.08 * Rh)], 32)
    o = mk('hat_big', b, [toon('cloth_hatblack', (0.16, 0.12, 0.2))])
    band = mk('hat_band', lambda bm: lathe_bm(bm, [(Rh * 0.93, 0.06 * Rh), (Rh * 0.91, 0.2 * Rh)], 32), [toon('cloth_hatband', (0.62, 0.15, 0.4))]); band.parent = o
    for k in range(7):                                             # silk flowers + a feather on the band
        a = -0.9 + k * 0.28; sphere('hat_flower', Rh * 0.11, (Rh * 0.95 * math.sin(a), -Rh * 0.95 * math.cos(a), 0.18 * Rh), [BLOOM[k % 3], RED, BLOOM[1]][k % 3], 8).parent = o
    fe = mk('hat_feather', lambda bm: ellip(bm, Vector((0, 0, 0)), (Rh * 0.12, Rh * 0.05, Rh * 0.7)), [toon('cloth_feather', (0.98, 0.95, 0.9))])
    fe.parent = o; fe.location = (Rh * 0.6, 0.2 * Rh, Rh * 0.55); fe.rotation_euler = (0, 0.7, 0)
    return o


def bowler(Rh):
    def b(bm):
        lathe_bm(bm, [(Rh * 0.85, 0.0), (Rh * 0.84, 0.3 * Rh), (Rh * 0.6, 0.62 * Rh), (0.001, 0.7 * Rh)], 32)
        lathe_bm(bm, [(Rh * 0.85, 0.02 * Rh), (Rh * 1.12, 0.06 * Rh), (Rh * 1.15, 0.12 * Rh), (Rh * 0.87, 0.08 * Rh)], 32)
    o = mk('hat_bowler', b, [toon('cloth_bowler', (0.22, 0.16, 0.1))])
    mk('hat_band', lambda bm: lathe_bm(bm, [(Rh * 0.86, 0.06 * Rh), (Rh * 0.85, 0.16 * Rh)], 32), [M['dark']]).parent = o
    return o


WARD = {'annie': (bighat, 0.55, -0.32, ('plan', 'cattest', 'friend', 'end')), 'manager': (bowler, 0.5, -0.25, ('thief',))}
for who, (fn, zf, tilt, shots) in WARD.items():
    pl = PLANES[who]; d0 = next((v for v in HANDS[who].values() if v.get('head')), None)
    if not d0: continue
    Rh = d0['head'][3]; o = fn(Rh); zoff = zf * Rh
    o.parent = pl; o.matrix_parent_inverse = Matrix.Identity(4); o.rotation_mode = 'XYZ'; prevk = None
    for f in range(1, NF + 1):
        dd = HANDS[who].get(f) or {}; t = (f - 1) / FPS
        if dd.get('head') and shot_at(t) in shots:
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
    if any(k in o.name for k in ('glow', 'cshadow', 'foam', 'falls_curtain', 'rapids', 'basin_water', 'rainbow', 'land_top', 'smoke', 'gull_wing',
                                 'news_txt', 'label', 'airhole', 'moon', 'mattress_tuft', 'bunting', 'shop_window', 'room_window')):
        for m_ in [m for m in o.modifiers if m.name == 'ink']: o.modifiers.remove(m_)
SC.render.use_persistent_data = True
bpy.ops.wm.save_as_mainfile(filepath=OUTB)
print('WORLD OK', len(SC.objects), 'ink', n_ink)
