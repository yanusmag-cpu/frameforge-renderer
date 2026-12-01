# Scene assembly for 'She Fell 2 Miles and Lived' (exec'd after juliane_sets.py): seat-row flight path, cameras
# (keyed shots + per-frame fall/flight cameras with roll), light/storm schedule, 2D cast cards, canoe, held props,
# 3D hats, ink on every 3D object, save.
AWAY = Vector((0, 0, -150))


def sm_(a, b, t): t = min(1, max(0, (t - a) / (b - a))); return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- the seat row's journey
def fall_z_hook(t): return 260 - 242 * min(1.0, t / 4.6) ** 1.3
def fall_z_spin(t): return 208 - 84 * (t - 12.5) / 1.85
def seat_rot(t): return 2.4 * t


def seat_pose(t):
    sh = shot_at(t)
    if sh == 'hook':
        return Vector((FALL + 0.6 * math.sin(t * 0.9), 0.0, fall_z_hook(t))), Euler((0.25 * math.sin(t * 1.7), seat_rot(t), 0.15 * math.sin(t * 1.1)))
    if sh == 'spin':
        return Vector((FALL + 0.4 * math.sin(t), 0.0, fall_z_spin(t))), Euler((0.3 * math.sin(t * 1.9), seat_rot(t) * 1.3, 0.2 * math.sin(t * 1.3)))
    if sh == 'trees':
        a = T['trees'][0]; u = min(1.0, (t - a) / (CUE['land'] - a))
        z = 17.0 * (1 - u * u)
        if t > CUE['land']: tt = t - CUE['land']; z = 0.3 * abs(math.sin(tt * 9)) * math.exp(-tt * 5)
        k = 1 - u
        return Vector((CRASH[0] + 0.3 * k * math.sin(t * 3), CRASH[1], z)), Euler((0.3 * k * math.sin(t * 5), 1.8 * k * math.sin(t * 2.5), 0.4 * k))
    if sh in ('lived', 'wake'):
        return Vector((CRASH[0] - 1.3, CRASH[1] + 2.2, 0.32)), Euler((1.35, 0.0, 0.35))
    return AWAY.copy(), Euler((0, 0, 0))


prev = None
for f in range(1, NF + 1):
    t = (f - 1) / FPS; loc, rot = seat_pose(t)
    SEAT.location = loc; SEAT.rotation_euler = rot; SEAT.keyframe_insert('location', frame=f); SEAT.keyframe_insert('rotation_euler', frame=f)

# debris tumbling alongside her in the fall shots
for o, off, spin in DEBRIS:
    for f in range(1, NF + 1, 2):
        t = (f - 1) / FPS; sh = shot_at(t)
        if sh in ('hook', 'spin'):
            loc, _ = seat_pose(t); o.location = loc + off + Vector((math.sin(t + off.x), 0, 2.0 * math.sin(t * 0.7 + off.y))); o.rotation_euler = spin * t
        else: o.location = AWAY
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
# leaves + snapped twigs burst as the seat punches through the canopy, and again on landing
LEAFB = []
for k in range(80):
    o = box('burst_leaf', -0.09, 0.09, -0.05, 0.05, 0, 0.01, LEAF[k % 5]); LEAFB.append(o)
    v = Vector((DR.uniform(-3, 3), DR.uniform(-3, 3), DR.uniform(-1, 3))); sp0 = Vector((DR.uniform(-9, 9), DR.uniform(-9, 9), DR.uniform(-9, 9)))
    t0 = 14.55 + 0.25 * (k % 3) if k < 60 else CUE['land']; z0 = 17.0 * (1 - ((t0 - 14.35) / (CUE['land'] - 14.35)) ** 2) if k < 60 else 0.3
    o.location = AWAY; o.keyframe_insert('location', frame=F(t0) - 1)
    for f in range(F(t0), F(T['trees'][1]) + 1, 2):
        tt = (f - 1) / FPS - t0; o.location = Vector((CRASH[0], CRASH[1], z0)) + v * tt * (2.0 if k >= 60 else 1.0) + Vector((0, 0, -1.2 * tt * tt))
        if o.location.z < 0.05: o.location.z = 0.05
        o.rotation_euler = sp0 * tt; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    o.location = AWAY; o.keyframe_insert('location', frame=F(T['trees'][1]) + 1)

# ---------------------------------------------------------------- cameras
cd = D.cameras.new('cam'); cam = link(D.objects.new('cam', cd)); SC.camera = cam
cd.sensor_width = 36; cd.clip_start = 0.05; cd.clip_end = 2500
cd.dof.use_dof = True; cd.dof.aperture_fstop = 5.6
foc = D.objects.new('focus', None); link(foc); cd.dof.focus_object = foc
OVR = ('hook', 'spin', 'trees', 'ext', 'strike')


def cam_frame(t):
    sh = shot_at(t)
    if sh == 'hook':
        S_, R_ = seat_pose(t); k = sm_(3.2, 4.4, t); C_ = S_ + R_.to_matrix() @ Vector((0, 0, 0.75))
        off = Vector((0.6, -2.9, 0.2)).lerp(Vector((0.5, -2.0, 4.4)), k)
        return C_ + off, C_ + Vector((0, 0.3 * k, -2.0 * k)), 24 - 2 * k, 0.75 * seat_rot(t) * (1 - k)
    if sh == 'spin':
        S_, R_ = seat_pose(t); C_ = S_ + R_.to_matrix() @ Vector((0, 0, 0.75))
        return C_ + Vector((0.8, -2.8, -1.2)), C_, 22, 0.75 * seat_rot(t) * 1.3
    if sh == 'trees':
        S_, _ = seat_pose(t); sh_ = 0.08 * math.exp(-max(0, t - CUE['land']) * 6) * (t > CUE['land'])
        u = sm_(T['trees'][0], CUE['land'], t)
        return Vector((CRASH[0] + 3.5, CRASH[1] - 4.8, 5.0 - 3.7 * u)) + Vector((math.sin(t * 60), 0, math.cos(t * 50))) * sh_, S_ + Vector((0, 0, 0.8)), 20, 0.0
    if sh == 'ext':
        u = (t - T['ext'][0]) / (T['ext'][1] - T['ext'][0]); P_ = Vector((plane_x(t), 0, 0))
        off = Vector((-24, -22, -4)).lerp(Vector((-5, -27, 2.5)), sm_(0, 1, u)); return P_ + off, P_ + Vector((5, 0, 0)), 24 + 4 * u, 0.0
    if sh == 'strike':
        P0 = Vector((plane_x(CUE['strike']), 0, 0)); u = t - T['strike'][0]
        shk = 0.35 * math.exp(-max(0, t - CUE['strike']) * 3) * (t > CUE['strike']) + 0.25 * math.exp(-max(0, t - CUE['rips']) * 2) * (t > CUE['rips'])
        loc = P0 + Vector((-3 + 1.5 * u, -30 - 1.5 * u, 4 + 0.6 * u)) + Vector((math.sin(t * 47), math.sin(t * 31), math.cos(t * 53))) * shk
        tgt = Vector((plane_x(min(t, CUE['rips'])) - 1.0, -1.0, -1.2 * max(0, t - CUE['rips'])))
        return loc, tgt, 24, 0.03 * math.sin(t * 3)
    return None


QPREV = [None]


def key_roll(f, loc, tgt, lens, roll):
    cam.location = loc; d = (Vector(tgt) - Vector(loc)).normalized()
    q = d.to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), roll)
    if QPREV[0] is not None and QPREV[0].dot(q) < 0: q = -q                 # shortest-path quaternion keys: no flips
    QPREV[0] = q.copy()
    cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = q
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
    cd.lens = lens; cd.keyframe_insert('lens', frame=f)
    foc.location = tgt; foc.keyframe_insert('location', frame=f)


KEYS = []
for i, (t, loc, tgt, lens) in enumerate(CAM):
    if shot_at(min(t, DUR - 0.001)) in OVR and not (i + 1 < len(CAM) and CAM[i + 1][0] - t < 0.05 and shot_at(CAM[i + 1][0]) not in OVR): continue
    KEYS.append((t, loc, tgt, lens, 0.0))
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    if shot_at(t) in OVR:
        r = cam_frame(t); KEYS.append((t, r[0], r[1], r[2], r[3]))
KEYS.sort(key=lambda k: k[0])
cuts, used = set(), []
for i, (t, loc, tgt, lens, roll) in enumerate(KEYS):
    f = F(t)
    if i + 1 < len(KEYS) and KEYS[i + 1][0] - t < 0.05: f = F(KEYS[i + 1][0]) - 1; cuts.add(f)
    if used and f <= used[-1]: f = used[-1] + 1
    used.append(f); key_roll(f, loc, tgt, lens, roll)
for ob in (cam, cam.data, foc):
    for fc in fcurves(ob):
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT' if int(round(kp.co[0])) in cuts else 'BEZIER'
            kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
# ---------------------------------------------------------------- light, storm and lightning schedule
DAY = ((0.3, 0.45, -0.85), (1.0, 0.9, 0.72), 4.8, 0.0, 1.3, 1.1)
STORMY = ((0.2, 0.5, -0.8), (0.65, 0.72, 1.0), 1.6, 0.0, 0.6, 0.6)
EXTL = ((-0.6, 0.3, -0.7), (1.0, 0.85, 0.65), 4.2, 0.0, 0.8, 1.2)
CABL_ = ((0.0, 0.0, -1.0), (1.0, 1.0, 1.0), 0.0, 0.0, 0.25, 0.0)
FLBL = ((0.7, 0.5, -0.45), (1.0, 0.75, 0.48), 4.6, 0.0, 0.8, 1.4)
RAINL = ((0.3, 0.45, -0.85), (0.8, 0.85, 0.95), 2.2, 0.0, 0.8, 0.6)
GOLD = ((-0.7, 0.6, -0.32), (1.0, 0.66, 0.38), 4.4, 0.0, 0.8, 1.4)
SCHED = {'hook': (STORMY, 1.0), 'lived': (DAY, 0.0), 'ext': (EXTL, 0.25), 'cabin': (CABL_, 1.0), 'strike': (STORMY, 0.85), 'spin': (STORMY, 1.0),
         'trees': (DAY, 0.15), 'wake': (DAY, 0.0), 'dad': (FLBL, 0.0), 'stream': (DAY, 0.0), 'walk': (DAY, 0.0), 'gas': (DAY, 0.0),
         'loggers': (DAY, 0.0), 'end': (GOLD, 0.0)}


def storm_key(f, v, fl=0.0):
    STORMV.outputs[0].default_value = v; STORMV.outputs[0].keyframe_insert('default_value', frame=f)
    FLASHV.outputs[0].default_value = fl; FLASHV.outputs[0].keyframe_insert('default_value', frame=f)


for n, a, b in SHOTS:
    L_, st = SCHED[n]; key_light(F(a), *L_); key_light(max(F(a), F(b) - 1), *L_); storm_key(F(a), st); storm_key(max(F(a), F(b) - 1), st)
    if n == 'walk':
        key_light(F(CUE['rain']), *RAINL); key_light(F(b) - 1, *RAINL); storm_key(F(CUE['rain']), 0.45); storm_key(F(b) - 1, 0.45)
for t in FALL_FLASH + [6.6, 7.3, 7.75, CUE['strike'], CUE['strike'] + 0.2, 10.95, 11.6, 12.2]:
    sh = shot_at(t); L_, st = SCHED[sh]
    storm_key(F(t), st, 0.9); sun.energy = 9.0; sun.keyframe_insert('energy', frame=F(t))
    storm_key(F(t) + 3, st, 0.0); sun.energy = L_[2]; sun.keyframe_insert('energy', frame=F(t) + 3)
for ob in (SUN, sun, FILL.data, RIM.data, fill, rim):
    for fc in fcurves(ob):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
for fc in fcurves(wd.node_tree):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

# ---------------------------------------------------------------- 2D cast cards
PLANES, HANDS = {}, {}
FLZ = (1024 - 1000) * 2.25 / 1024
for who, places in STAGE.items():
    if who == 'jfall': continue
    pl = sprite_plane('spr_' + who, '%s/%s/0001.png' % (CAST, who), NF, 2.25, 0.75, (0, 0, -90), 0.8, cam)
    nol(pl); PLANES[who] = pl
    for n_ in pl.active_material.node_tree.nodes:
        if n_.type == 'TEX_IMAGE': n_.interpolation = 'Linear'
    hp = '%s/%s/hands.json' % (CAST, who)
    HANDS[who] = {int(k): v for k, v in json.load(open(hp)).items()} if os.path.exists(hp) else {}
    prevl = None
    for f in range(1, NF + 1):
        t = (f - 1) / FPS; sh = shot_at(t); pos = places.get(sh)
        moving = pos in ('walk', 'canoe')
        if pos == 'walk': pos = walk_pos(who, t)
        elif pos == 'canoe': pos = canoe_seat(who, t)
        if pos and places.get(sh) == 'walk':
            pos = (pos[0], pos[1], ground_h(pos[0], pos[1]) if sh == 'stream' else -0.75)          # wading: knee-deep in the river
        if pos and pos[2] is None: pos = (pos[0], pos[1], ground_h(pos[0], pos[1]))               # loggers stepping ashore
        loc = (pos[0], pos[1], pos[2] - FLZ) if pos else (0, 0, -90)
        if loc != prevl or moving:
            pl.location = loc; pl.keyframe_insert('location', frame=f); prevl = loc
    for fc in fcurves(pl):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
# Juliane strapped into the falling seat row: her card rides the seat itself (no camera tracking)
JF = sprite_plane('spr_jfall', '%s/jfall/0001.png' % CAST, NF, 2.25, 0.75, (0, 0, 0), 0.8, None); nol(JF)
for n_ in JF.active_material.node_tree.nodes:
    if n_.type == 'TEX_IMAGE': n_.interpolation = 'Linear'
JF.parent = SEAT; JF.location = (0.0, -0.1, 0.05 - FLZ)
for who, pl in PLANES.items():
    if who in ('mom', 'pass1', 'pass2', 'pass3'): continue
    sm2 = D.materials.new('cshadow'); sm2.use_nodes = True; snt = sm2.node_tree; snt.nodes.clear()
    so_ = node(snt, 'ShaderNodeOutputMaterial'); tr = node(snt, 'ShaderNodeBsdfTransparent'); bk = node(snt, 'ShaderNodeEmission'); bk.inputs[0].default_value = (0.05, 0.03, 0.08, 1)
    gco = node(snt, 'ShaderNodeTexCoord'); gr = node(snt, 'ShaderNodeTexGradient', gradient_type='SPHERICAL'); mp = node(snt, 'ShaderNodeMapping'); mp.inputs['Location'].default_value = (-0.5, -0.5, 0)
    snt.links.new(gco.outputs['Generated'], mp.inputs['Vector']); snt.links.new(mp.outputs['Vector'], gr.inputs['Vector'])
    ml = node(snt, 'ShaderNodeMath', operation='MULTIPLY'); ml.inputs[1].default_value = 0.6; snt.links.new(gr.outputs['Fac'], ml.inputs[0])
    mx = node(snt, 'ShaderNodeMixShader'); snt.links.new(ml.outputs[0], mx.inputs[0]); snt.links.new(tr.outputs[0], mx.inputs[1]); snt.links.new(bk.outputs[0], mx.inputs[2])
    snt.links.new(mx.outputs[0], so_.inputs[0])
    s_ = box('cshadow_' + who, -0.55, 0.55, -0.35, 0.35, 0.0, 0.002, sm2); nol(s_)
    c_ = s_.constraints.new('COPY_LOCATION'); c_.target = pl; c_.use_z = True; c_.use_offset = True
    s_.location.z = FLZ + 0.012


def hand_world(who, f, h, fwd=0.1):
    d = HANDS[who].get(f)
    if not d or str(h) not in d['hands']: return None
    lx, lz = d['hands'][str(h)]
    return PLANES[who].matrix_world @ Vector((lx, -fwd, lz))


def prop_of(who, f): return (HANDS[who].get(f) or {}).get('prop', {})


def card_rot(who): return PLANES[who].matrix_world.to_euler()


# ---------------------------------------------------------------- canoe, held can + gasoline, paddles
for f in range(1, NF + 1):
    t = (f - 1) / FPS; c = canoe_at(t)
    if c is None: CANOE.location = AWAY; CANOE.rotation_euler = (0, 0, 0)
    else:
        dy = 0.5; dx = river_x(c[1] + dy) - river_x(c[1] - dy)
        CANOE.location = (c[0], c[1], -0.52 + 0.03 * math.sin(t * 3)); CANOE.rotation_euler = (0.02 * math.sin(t * 2.3), 0.03 * math.sin(t * 1.7), -math.atan2(dx, 2 * dy))
    CANOE.keyframe_insert('location', frame=f); CANOE.keyframe_insert('rotation_euler', frame=f)
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    if shot_at(t) in ('gas', 'loggers', 'end'): SC.frame_set(f)
    p = prop_of('juliane', f) if 'juliane' in HANDS else {}
    if p.get('can'):
        h = hand_world('juliane', f, 0, 0.15); R_ = card_rot('juliane')
        keyp(HCAN, f, h, (R_.x, R_.y - math.radians(p['tilt']) * 0.8, R_.z))
        tgt = hand_world('juliane', f, 1, 0.12)
        sh_ = HANDS['juliane'][f]['sh'].get('1') if HANDS['juliane'].get(f) else None
        if sh_: tgt = PLANES['juliane'].matrix_world @ Vector((sh_[0] + 0.1, -0.12, sh_[1] - 0.15))
        sp_ = h + Vector((0.15, -0.05, 0.12))
        for i, dpp in enumerate(GASDROP):
            if p.get('pour') and tgt is not None:
                u = ((t * 3.0 + i / 16) % 1.0); keyp(dpp, f, sp_.lerp(tgt, u) + Vector((0, 0, -0.25 * math.sin(math.pi * u))))
            else: keyp(dpp, f, AWAY)
    else:
        keyp(HCAN, f, AWAY)
        for dpp in GASDROP: keyp(dpp, f, AWAY)
    for k, who in enumerate(('logger1', 'logger2', 'logger3')):
        p = prop_of(who, f) if who in HANDS else {}
        if p.get('paddle'):
            a, b = hand_world(who, f, 0, 0.12), hand_world(who, f, 1, 0.12)
            if a is not None and b is not None:
                d = (b - a).normalized(); keyp(PADDLE_P[k], f, a - d * 0.2, (-d).to_track_quat('-Z', 'Y').to_euler()); continue
        keyp(PADDLE_P[k], f, AWAY)
for o in [HCAN] + GASDROP + PADDLE_P: finish_keys(o, 'LINEAR')

# ---------------------------------------------------------------- 3D hats: dad's bush hat, loggers' straw hats, stewardess pillbox
def bushhat(Rh, col):
    def b(bm):
        lathe_bm(bm, [(Rh * 1.02, 0.0), (Rh * 0.98, 0.32 * Rh), (Rh * 0.78, 0.66 * Rh), (Rh * 0.35, 0.8 * Rh), (0.001, 0.82 * Rh)], 32)
        lathe_bm(bm, [(Rh * 1.02, 0.02 * Rh), (Rh * 1.32, -0.08 * Rh), (Rh * 1.35, -0.03 * Rh), (Rh * 1.0, 0.08 * Rh)], 32)
    o = mk('hat_bush', b, [toon('cloth_hat', col)]); return o


def strawhat(Rh):
    def b(bm):
        lathe_bm(bm, [(Rh * 0.95, 0.0), (Rh * 0.9, 0.42 * Rh), (Rh * 0.55, 0.62 * Rh), (0.001, 0.65 * Rh)], 32)
        lathe_bm(bm, [(Rh * 0.95, 0.02 * Rh), (Rh * 1.38, -0.1 * Rh), (Rh * 1.42, -0.05 * Rh), (Rh * 0.98, 0.08 * Rh)], 32)
    return mk('hat_straw', b, [toon('wood_straw', (0.92, 0.78, 0.42))])


def pillbox(Rh):
    def b(bm): lathe_bm(bm, [(Rh * 0.55, 0.0), (Rh * 0.55, 0.32 * Rh), (Rh * 0.5, 0.36 * Rh), (0.001, 0.36 * Rh)], 24)
    return mk('hat_pillbox', b, [toon('cloth_pill', (0.1, 0.42, 0.75))])


WARD = {'dad': ('bush', 0.5, (-0.3, 0)), 'logger1': ('straw', 0.55, (-0.38, 0)), 'logger2': ('straw', 0.55, (-0.38, 0)), 'stew': ('pill', 0.78, (-0.3, 0.25))}
for who, (kind, zf, tilt) in WARD.items():
    if who not in PLANES: continue
    pl = PLANES[who]; d0 = next((v for v in HANDS[who].values() if v.get('head')), None)
    if not d0: continue
    Rh = d0['head'][3]
    o = bushhat(Rh, (0.72, 0.6, 0.38)) if kind == 'bush' else strawhat(Rh) if kind == 'straw' else pillbox(Rh)
    zoff = zf * Rh; o.parent = pl; o.matrix_parent_inverse = Matrix.Identity(4); o.rotation_mode = 'XYZ'
    if kind == 'straw':
        band = mk('hat_band', lambda bm: lathe_bm(bm, [(Rh * 0.97, 0.05 * Rh), (Rh * 0.96, 0.18 * Rh)], 32), [RED if who == 'logger1' else LIVERY_B]); band.parent = o
    prevk = None
    for f in range(1, NF + 1):
        dd = HANDS[who].get(f) or {}
        if dd.get('head'):
            lx, lz, rot, _ = dd['head']; loc = (lx + zoff * math.sin(rot) + tilt[1] * Rh, 0.0, lz + zoff * math.cos(rot)); rr_ = (tilt[0], rot, 0)
        else: loc, rr_ = (0, 0, -100), (0, 0, 0)
        key = (tuple(round(x, 4) for x in loc), tuple(round(x, 4) for x in rr_))
        if key != prevk:
            o.location = loc; o.rotation_euler = rr_; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); prevk = key
    finish_keys(o)

finish_sway()


def cam_at(t):
    for i in range(len(KEYS) - 1):
        if KEYS[i][0] <= t <= KEYS[i + 1][0] and KEYS[i + 1][0] - KEYS[i][0] > 0.05:
            u = (t - KEYS[i][0]) / (KEYS[i + 1][0] - KEYS[i][0]); return Vector(KEYS[i][1]).lerp(Vector(KEYS[i + 1][1]), u)
        if KEYS[i][0] <= t < KEYS[i + 1][0]: return Vector(KEYS[i][1])
    return Vector(KEYS[-1][1])


for o in [o for o in SC.objects if o.name.startswith(('butterfly', 'dragonfly', 'macaw')) and o.type == 'EMPTY']:
    for fc in fcurves(o):
        if fc.data_path != 'location' or fc.array_index != 2: continue
        xs = {c.array_index: c for c in fcurves(o) if c.data_path == 'location'}
        for kp in fc.keyframe_points:
            f = kp.co[0]; p = Vector((xs[0].evaluate(f), xs[1].evaluate(f), kp.co[1]))
            if (p - cam_at((f - 1) / FPS)).length < 1.8: kp.co[1] += 6.0
# ---------------------------------------------------------------- ink on every 3D object + save
SC.frame_set(1)
n_ink = outline.apply(SC, cam, [NOL], px_width=4.0 * 768 / 1280.0, max_t=0.3)
for o in SC.objects:
    if any(k in o.name for k in ('glow', 'bolt', 'fire', 'smoke', 'cshadow', 'rain', 'foam', 'cabin_window', 'gas_drop', 'burst_leaf', 'drift',
                                 'tinsel', 'reading_light', 'fly_wing', 'canopy_', 'cabin_shell', 'jungle_floor', 'flb_ground', 'flb_farbank', 'flb_river', 'stream_water', 'carpet_floor', 'fall_floor', 'sky_floor', 'lansa_txt', 'salida')):
        for m_ in [m for m in o.modifiers if m.name == 'ink']: o.modifiers.remove(m_)
SC.render.use_persistent_data = True
bpy.ops.wm.save_as_mainfile(filepath=OUTB)
print('WORLD OK', len(SC.objects), 'ink', n_ink)
