"""'Grandma Went Over Niagara Falls in a Barrel' (Annie Edson Taylor, 24 Oct 1901) - timeline, staging, cameras.
Locked to vo.wav (35.8 s -> 1074 frames @ 30 fps). Sets: FALLS world at x=0 (rapids flowing +y to a horseshoe brink,
52 m drop into the basin), ROOM (her 1901 lodging, x=ROOM), TOWN night street (x=TOWN), INT barrel interior (x=INT)."""
import math
FPS, DUR, NF = 30, 35.8, 1074
F = lambda t: int(round(t * FPS)) + 1

SHOTS = [
    ('hook', 0.00, 5.94), ('broke', 5.94, 8.85), ('plan', 8.85, 12.20), ('cattest', 12.20, 15.00), ('friend', 15.00, 18.90),
    ('catfine', 18.90, 20.20), ('straps', 20.20, 22.13), ('drift', 22.13, 24.40), ('smash', 24.40, 26.50), ('rescue', 26.50, 28.70),
    ('alive', 28.70, 30.50), ('thief', 30.50, 32.55), ('poor', 32.55, 33.85), ('end', 33.85, DUR)]
T = {n: (a, b) for n, a, b in SHOTS}
DIALOGUE = [('friend', 16.42, 18.85)]          # "Bro... you sent the CAT first?!"
CUE = dict(broke=7.30, plan=8.35, first=9.11, survive=11.55, cat=14.51, catin=14.2, stares=15.76, bro=16.45, catout=19.3,
           straps=20.47, mattress=21.54, drop=24.02, over=24.40, smash=25.05, whirl=25.82, pry=27.07, open_=27.43, alive=28.71,
           cut=29.62, stole=31.63, died=32.85, would=34.00, money=35.32, hookover=5.10)


def shot_at(t):
    for n, a, b in SHOTS:
        if a <= t < b: return n
    return 'end'


ROOM, TOWN, INT = 2000.0, 3000.0, 4000.0
H_DROP = 52.0                                   # 170 ft
G_EFF = 45.0                                    # cartoon gravity so the plunge lands on 'smashes into the whirlpool'
LAND_T = 24.40 + math.sqrt(2 * (H_DROP + 0.15) / G_EFF)
BRINK_W = 58.0
LAND_Z = 0.8                                    # banks stand 0.8 m above the river surface


def brink_y(x):                                 # horseshoe: the centre of the crest is cut back upstream
    u = max(-1.0, min(1.0, x / BRINK_W)); return -18.0 * (1 - u * u)


def bank_x(side): return side * 58.0           # river banks (river is ~116 m wide above the falls)


def gorge_x(y):                                 # |x| of the gorge rim (the top land edge) downstream of the falls
    return 58.0 if y < 0 else 60.0 + 6.0 * math.sin(y / 23.0) * min(1.0, y / 30.0) + 0.05 * y


RAIL = (-gorge_x(40.0) - 2.4, 40.0, 0.8)        # Table Rock lookout: she stands 0.8 m behind the iron railing on solid paving                       # Table Rock lookout (Canadian side) - left bank, beside the falls
CATBANK = (-61.6, -70.0)                        # launch spot on the left bank upstream
BASIN = (6.0, 34.0, -H_DROP)                    # where the barrel bobs up below the falls
ROCKS = (34.0, 22.0, -H_DROP)                   # rocks at the foot where the cat's barrel washed up


def barrel_path(t):
    """Annie's barrel (the 'Queen of the Mist'): (loc, rot) in hook / drift / smash / rescue / alive / end."""
    sh = shot_at(t)
    if sh == 'hook':
        a, b = 0.0, CUE['hookover']
        if t < b:
            u = t / b; y = -62 + 44 * u ** 1.2
            return (2.0 * math.sin(t * 1.3), y + brink_y(0) + 18, 0.15 + 0.12 * math.sin(t * 6)), (0.12 * math.sin(t * 2.1), 0.1 * math.sin(t * 1.7), 0.0)
        tt = t - b
        return (0.0, brink_y(0) + 5.0 * tt, 0.15 - 0.5 * G_EFF * 0.55 * tt * tt), (0.25 * tt, 0.15 * tt, 0.0)
    if sh == 'drift':
        a, b = T['drift']; u = (t - a) / (b - a)
        return (0.6 * math.sin(t), -44 + 22 * u + brink_y(0) + 18, 0.15 + 0.1 * math.sin(t * 5)), (0.25 * math.sin(t * 2.3), 0.2 * math.sin(t * 1.9), 0.4 * t)
    if sh == 'smash':
        tt = max(0.0, t - T['smash'][0]); z = 0.15 - 0.5 * G_EFF * tt * tt
        if z > -H_DROP + 0.3:
            return (0.0, brink_y(0) + 5.5 * tt, z), (1.4 * tt, 0.7 * tt, 0.4 * t)
        tl = LAND_T - T['smash'][0]; t2 = tt - tl
        r = 3.0 + 1.5 * t2; a = t2 * 2.2                         # caught in the whirlpool
        return (r * math.cos(a), brink_y(0) + 5.5 * tl + 6 + r * math.sin(a), -H_DROP + 0.2 - 2.5 * math.exp(-t2 * 3) * math.sin(t2 * 9)), (0.4 * math.sin(t2 * 4), 1.57 * min(1, t2 * 2), a)
    if sh in ('rescue', 'alive'):
        return (BASIN[0], BASIN[1], BASIN[2] + 0.1 + 0.08 * math.sin(t * 2.5)), (0.0, 1.57 if sh == 'rescue' else 0.0, 0.3)
    return None


STAGE = {
    'annie':   {'hook': 'barrel', 'broke': (ROOM + 0.0, 0.0, 0.0), 'plan': (RAIL[0] + 1.0, RAIL[1], RAIL[2]), 'cattest': (CATBANK[0] + 1.2, CATBANK[1] + 0.3, LAND_Z),
                'friend': (CATBANK[0] + 1.0, CATBANK[1] + 1.2, LAND_Z), 'straps': (INT, 0.0, 0.0), 'alive': 'barrel', 'poor': (TOWN + 2.0, 1.4, 0.0),
                'end': (RAIL[0] + 1.0, RAIL[1], RAIL[2])},
    'cat':     {'cattest': 'catwalk', 'catfine': (ROCKS[0] + 0.3, ROCKS[1] - 0.9, ROCKS[2] + 0.2)},
    'friend':  {'cattest': (CATBANK[0] - 0.4, CATBANK[1] - 0.6, LAND_Z), 'friend': (CATBANK[0] - 0.5, CATBANK[1] - 0.3, LAND_Z)},
    'manager': {'thief': 'sneak'},
    'resc1':   {'rescue': 'boat', 'alive': 'boat'}, 'resc2': {'rescue': 'boat', 'alive': 'boat'},
}
BOAT = (BASIN[0] + 2.2, BASIN[1] - 0.4, BASIN[2])


def stage_pos(who, t):
    sh = shot_at(t); p = STAGE.get(who, {}).get(sh)
    if p is None: return None
    if p == 'catwalk':
        u = min(1.0, (t - T['cattest'][0]) / (CUE['catin'] - T['cattest'][0]))
        return (CATBANK[0] - 1.4 + 2.0 * u, CATBANK[1] - 0.2, LAND_Z) if t < CUE['catin'] + 0.25 else None
    if p == 'sneak':
        a, b = T['thief']; u = (t - a) / (b - a); return (TOWN - 3.0 + 4.5 * u, -0.6, 0.0)
    if p == 'boat':
        bt = boat_at(t); off = {'resc1': (-0.7, 0.0), 'resc2': (0.8, 0.0)}[who]; return (bt[0] + off[0], bt[1] + off[1], bt[2] + 0.25)
    if p == 'barrel':
        b = barrel_path(t); return (b[0][0], b[0][1] - 0.05, b[0][2] - 0.2) if b else None
    return p


def boat_at(t):
    sh = shot_at(t)
    if sh == 'rescue':
        u = min(1.0, (t - T['rescue'][0]) / 0.9); u = 1 - (1 - u) ** 2
        return (BOAT[0] + 6.0 * (1 - u), BOAT[1] + 3.0 * (1 - u), BOAT[2])
    if sh == 'alive': return BOAT
    return None


CAM = [
    # hook: chasing the barrel down the rapids, over the brink, diving after it into the mist

    # broke: her bare little room, counting what's left
    (5.94, (ROOM + 1.6, -2.6, 1.55), (ROOM + 0.0, 0.0, 1.05), 26),
    (8.84, (ROOM + 1.0, -1.8, 1.45), (ROOM + 0.0, 0.0, 1.15), 32),
    # plan: behind her at the Table Rock railing, the whole Horseshoe Falls in front of her
    (8.85, (RAIL[0] - 0.7, RAIL[1] + 1.6, 1.6 + LAND_Z), (RAIL[0] + 4.0, RAIL[1] - 5.0, LAND_Z + 0.2), 26),
    (12.19, (RAIL[0] - 1.8, RAIL[1] + 3.0, 2.4 + LAND_Z), (RAIL[0] + 6.0, RAIL[1] - 8.0, -1.0), 22),
    # cattest: on the bank, cat hops into the barrel
    (12.20, (CATBANK[0] + 3.2, CATBANK[1] - 3.6, 1.3 + LAND_Z), (CATBANK[0] + 0.2, CATBANK[1] + 0.2, 0.8 + LAND_Z), 26),
    (14.99, (CATBANK[0] + 2.4, CATBANK[1] - 2.6, 1.2 + LAND_Z), (CATBANK[0] + 0.3, CATBANK[1] + 0.2, 0.75 + LAND_Z), 30),
    # friend: the friend's face, the cat barrel bobbing away toward the brink behind
    (15.00, (CATBANK[0] - 2.8, CATBANK[1] - 3.6, 1.6 + LAND_Z), (CATBANK[0] + 0.6, CATBANK[1] + 1.6, 1.3 + LAND_Z), 26),
    (18.89, (CATBANK[0] - 2.2, CATBANK[1] - 2.8, 1.6 + LAND_Z), (CATBANK[0] + 0.3, CATBANK[1] + 1.0, 1.4 + LAND_Z), 30),
    # catfine: at the foot of the falls the cat climbs out, soaked
    (18.90, (ROCKS[0] + 0.9, ROCKS[1] - 2.6, ROCKS[2] + 0.9), (ROCKS[0] + 0.1, ROCKS[1] - 0.6, ROCKS[2] + 0.55), 28),
    (20.19, (ROCKS[0] + 0.7, ROCKS[1] - 2.1, ROCKS[2] + 0.85), (ROCKS[0] + 0.1, ROCKS[1] - 0.6, ROCKS[2] + 0.55), 32),
    # straps: inside the barrel, mattress and harness, lid coming down
    (20.20, (INT + 0.0, -1.15, 1.55), (INT + 0.0, 0.2, 1.05), 18),
    (22.12, (INT + 0.0, -0.75, 1.75), (INT + 0.0, 0.2, 1.0), 18),
    # drift: low on the water behind the barrel, the edge and the mist ahead, crowds on the banks
    (22.13, (-3.0, -70.0, 1.3), (0.0, -40.0, 0.3), 24),
    (24.39, (-2.2, -52.0, 1.1), (0.0, -18.0, -1.0), 24),
    # smash: from the basin, looking up at the falls as it plunges into the whirlpool

    # rescue: rowboat comes alongside, crowbar on the lid
    (26.50, (BASIN[0] + 4.0, BASIN[1] - 5.0, BASIN[2] + 1.8), (BASIN[0] + 0.8, BASIN[1], BASIN[2] + 0.6), 26),
    (28.69, (BASIN[0] + 3.0, BASIN[1] - 3.8, BASIN[2] + 1.6), (BASIN[0] + 0.6, BASIN[1], BASIN[2] + 0.7), 30),
    # alive: she pops out of the barrel, crowd on the rocks behind goes wild
    (28.70, (BASIN[0] + 0.4, BASIN[1] - 4.0, BASIN[2] + 1.3), (BASIN[0], BASIN[1], BASIN[2] + 1.6), 26),
    (30.49, (BASIN[0] + 0.3, BASIN[1] - 3.0, BASIN[2] + 1.4), (BASIN[0], BASIN[1], BASIN[2] + 1.7), 32),
    # thief: night street, the manager sneaks off with her barrel on a cart
    (30.50, (TOWN + 1.2, -3.8, 1.4), (TOWN - 1.0, -0.6, 1.0), 24),
    (32.54, (TOWN + 2.6, -3.6, 1.4), (TOWN + 1.2, -0.6, 1.0), 26),
    # poor: alone on the steps, empty purse, gas lamp
    (32.55, (TOWN + 3.4, -1.6, 1.25), (TOWN + 2.0, 1.4, 0.95), 28),
    (33.84, (TOWN + 3.1, -0.9, 1.25), (TOWN + 2.0, 1.4, 1.0), 32),
    # end: back at the railing at sunset - she turns to camera
    (33.85, (RAIL[0] + 2.6, RAIL[1] - 2.2, 1.7 + LAND_Z), (RAIL[0] + 1.0, RAIL[1], 1.55 + LAND_Z), 30),
    (DUR, (RAIL[0] + 2.1, RAIL[1] - 1.6, 1.7 + LAND_Z), (RAIL[0] + 1.0, RAIL[1], 1.6 + LAND_Z), 36),
]

CAPS = [
    (0.10, 2.25, [('63 YEARS OLD', 'white')], 330, 104),
    (2.25, 5.90, [('IN A', 'white'), ('BARREL', 'yellow')], 330, 118),
    (5.98, 7.80, [('1901', 'white')], 300, 96),
    (9.05, 12.1, [('FIRST', 'white'), ('EVER?', 'yellow')], 330, 110),
    (22.9, 24.4, [('170 FT', 'yellow')], 330, 118),
    (33.95, 35.8, [('WOULD YOU', 'white'), ('DO IT FOR $?', 'yellow')], 330, 100),
]
