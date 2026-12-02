"""'Three Prisoners Left Fake Heads In Their Beds' - the June 1962 Alcatraz escape (Frank Morris, John + Clarence Anglin).
Locked to vo.wav (33.12 s -> 994 frames @ 30 fps). Sets: BAY at x=0 (Alcatraz island with the cellhouse, lighthouse,
water tower, guard towers + dock; San Francisco Bay, the Golden Gate Bridge, the city, Angel Island, fog), CELLHOUSE
interior (x=2000: three tiers of cells on 'Broadway', the hero cells, the utility corridor behind), BARBER shop (x=3000)."""
import math
FPS, DUR, NF = 30, 33.13, 994
F = lambda t: int(round(t * FPS)) + 1

SHOTS = [
    ('hook', 0.00, 1.90), ('vanish', 1.90, 3.18), ('island', 3.18, 5.26), ('block', 5.26, 6.80), ('sharks', 6.80, 8.25),
    ('tower', 8.25, 9.22), ('plan', 9.22, 11.66), ('dig', 11.66, 15.02), ('heads', 15.02, 16.95), ('barber', 16.95, 19.00),
    ('guard', 19.00, 21.52), ('baby', 21.52, 23.00), ('vents', 23.00, 24.20), ('roof', 24.20, 25.30), ('slide', 25.30, 26.66),
    ('raft', 26.66, 29.62), ('dark', 29.62, 32.42), ('end', 32.42, DUR)]
T = {n: (a, b) for n, a, b in SHOTS}
DIALOGUE = [('guard', 21.55, 22.98)]            # "Bro's sleeping like a baby."
CUE = dict(heads=1.43, vanished=2.63, sharks=6.84, freezing=7.36, guards=8.29, plan=11.13, spoons=14.14, soap=16.10, paper=16.98,
           hair=17.74, barber=18.56, torch=20.52, baby=22.48, vents=23.85, roof=24.97, water=26.18, raincoats=28.98, dark=30.47,
           again=31.96, make=32.73)


def shot_at(t):
    for n, a, b in SHOTS:
        if a <= t < b: return n
    return 'end'


CELL, BARB = 2000.0, 3000.0
ISLE_Z = 0.0                                    # bay water level is z = 0; the island plateau is ~28 m up
TOP = 28.0
CH0 = (-30.0, -10.0)                            # cellhouse origin on the island plateau (long axis along x)
# cellhouse interior layout (x = CELL): cell fronts face -y onto Broadway at y = 0; cells 1.5 m wide, 2.7 m deep; tiers every 2.7 m
CW_, CD_, TH_ = 1.52, 2.74, 2.75
HERO = [CELL - 1.52, CELL + 0.0, CELL + 1.52]   # cell centres for Morris, John, Clarence (ground tier)
SHORE = (60.0, 70.0)                            # where they slid down to the water (north-east shore)


def raft_path(t):
    """the raincoat raft: (loc, rot_z)."""
    sh = shot_at(t)
    if sh == 'raft': a, b = T['raft']; u = (t - a) / (b - a); return (SHORE[0] + 10 + 6 * u, SHORE[1] + 16 + 4 * u, 0.12 + 0.05 * math.sin(t * 3)), 0.6 + 0.1 * math.sin(t)
    if sh == 'dark': a, b = T['dark']; u = (t - a) / (b - a); return (SHORE[0] + 16 + 70 * u, SHORE[1] + 20 + 60 * u, 0.12 + 0.06 * math.sin(t * 3)), 0.7 + 0.1 * math.sin(t * 0.8)
    if sh == 'slide': return (SHORE[0] + 6.0, SHORE[1] + 9.0, 0.1), 0.6
    return None


STAGE = {
    'morris':   {'plan': (CELL - 1.7, -1.6, 0.0), 'dig': (HERO[0] - 0.1, 2.0, 0.0), 'heads': (HERO[0] + 0.15, 1.6, 0.0), 'vents': 'crawl',
                 'roof': 'roofrun', 'slide': 'slide', 'raft': 'raft0', 'dark': 'raft0'},
    'john':     {'plan': (CELL + 0.0, -1.85, 0.0), 'barber': (BARB + 1.2, 0.6, 0.0), 'roof': 'roofrun', 'raft': 'raft1', 'dark': 'raft1'},
    'clarence': {'plan': (CELL + 1.7, -1.6, 0.0), 'barber': (BARB - 0.2, 0.0, 0.0), 'roof': 'roofrun', 'raft': 'raft2', 'dark': 'raft2'},
    'guard':    {'block': (CELL + 4.0, -2.4, 0.0), 'guard': 'patrol', 'baby': (HERO[0] + 0.3, -1.25, 0.0), 'end': (HERO[0] + 0.3, -1.25, 0.0)},
    'tguard':   {'tower': (34.0 + 1.2, -46.0 - 2.05, TOP + 8.6)},
    'barber':   {'barber': (BARB - 1.2, 0.2, 0.0)},
}


def stage_pos(who, t):
    sh = shot_at(t); p = STAGE.get(who, {}).get(sh)
    if p is None: return None
    if p == 'patrol':
        a, b = T['guard']; u = min(1.0, (t - a) / 1.6); return (HERO[0] + 5.0 - 4.7 * u, -1.35, 0.0)
    if p == 'crawl':
        a, b = T['vents']; u = (t - a) / (b - a); return (HERO[0] - 1.6 + 3.2 * u, 3.6, 0.0)
    if p == 'roofrun':
        a, b = T['roof']; u = (t - a) / (b - a); k = {'morris': 0.0, 'john': -1.2, 'clarence': -2.4}[who]
        return (CH0[0] + 40 + k + 18 * u, CH0[1] + 6.0 + 0.4 * k, TOP + 13.05)
    if p == 'slide':
        a, b = T['slide']; u = (t - a) / (b - a); return (SHORE[0] - 1.0, SHORE[1] - 3.0 + 3.6 * u, TOP * (1 - u) ** 1.6 + 0.6 * u)
    if isinstance(p, str) and p.startswith('raft'):
        r = raft_path(t)
        if r is None: return None
        (x, y, z), rz = r; i = int(p[-1]); off = (-0.9, 0.0, 0.9)[i]
        return (x + off * math.cos(rz), y + off * math.sin(rz), z + 0.25)
    return p


CROWD = ('in1', 'in2', 'in3', 'gd1')
CAM = [
    # vanish: the vent hole behind the bed, three empty beds - whip along the tier
    (1.90, (HERO[0] + 0.35, 0.22, 1.25), (HERO[0] - 0.05, 2.7, 0.4), 15),
    (3.17, (HERO[0] + 0.3, 0.3, 1.1), (HERO[0] - 0.05, 2.7, 0.38), 17),
    # island: the Rock in the bay, the Golden Gate behind, fog rolling
    (3.18, (-260.0, -320.0, 90.0), (0.0, 0.0, 20.0), 26),
    (5.25, (-190.0, -240.0, 60.0), (0.0, 0.0, 26.0), 30),
    # block: three tiers of cells, guard on Broadway
    (5.26, (CELL + 10.0, -4.0, 1.7), (CELL - 6.0, 1.2, 3.6), 20),
    (6.79, (CELL + 7.0, -3.6, 2.2), (CELL - 8.0, 1.2, 4.2), 20),
    # sharks: low on the freezing water, fins circling, the island behind
    (6.80, (40.0, -150.0, 1.6), (30.0, -110.0, 0.6), 24),
    (8.24, (44.0, -142.0, 1.2), (30.0, -110.0, 0.5), 26),
    # tower: guard tower with rifle + searchlight
    (8.25, (40.0, -52.0, TOP + 11.0), (34.0, -46.0, TOP + 10.6), 26),
    (9.21, (39.0, -50.5, TOP + 10.9), (34.0, -46.0, TOP + 10.7), 30),
    # plan: the three of them on Broadway, names up
    (9.22, (CELL + 0.6, -5.4, 1.7), (CELL + 0.0, -1.7, 1.3), 18),
    (11.65, (CELL + 0.3, -5.0, 1.6), (CELL + 0.0, -1.7, 1.4), 20),
    # dig: inside Morris' cell, spoon at the vent grille
    (11.66, (HERO[0] + 0.4, 0.2, 1.45), (HERO[0] - 0.15, 2.6, 0.55), 14),
    (15.01, (HERO[0] + 0.38, 0.3, 1.3), (HERO[0] - 0.15, 2.6, 0.5), 15),
    # heads: the soap-and-paper head taking shape on the bunk
    (15.02, (HERO[0] + 0.45, 0.15, 1.5), (HERO[0] - 0.2, 2.0, 0.75), 14),
    (16.94, (HERO[0] + 0.42, 0.25, 1.4), (HERO[0] - 0.2, 2.0, 0.75), 15),
    # barber: the prison barbershop, hair on the floor going into a bag
    (16.95, (BARB + 0.0, -4.5, 1.7), (BARB + 0.0, 0.3, 1.2), 24),
    (18.99, (BARB + 0.6, -3.4, 1.6), (BARB + 0.4, 0.3, 1.2), 28),
    # guard: night, his torch beam crosses the bars onto the bed
    (19.00, (HERO[0] + 3.4, -3.0, 1.8), (HERO[0] + 0.6, -0.9, 1.3), 22),
    (21.51, (HERO[0] + 1.8, -2.6, 1.7), (HERO[0] + 0.2, 0.5, 0.8), 24),
    # baby: the guard, deadpan, to camera
    (21.52, (HERO[0] + 0.3, -3.3, 1.75), (HERO[0] + 0.3, -1.25, 1.7), 32),
    (22.99, (HERO[0] + 0.3, -2.9, 1.75), (HERO[0] + 0.3, -1.25, 1.72), 36),
    # vents: the utility corridor behind the cells, pipes everywhere
    (23.00, (HERO[0] - 3.0, 4.6, 1.0), (HERO[0] + 1.0, 3.6, 0.6), 22),
    (24.19, (HERO[0] - 1.0, 4.6, 0.9), (HERO[0] + 2.5, 3.6, 0.6), 22),
    # roof: running across the cellhouse roof under the searchlight
    (24.20, (CH0[0] + 62.0, CH0[1] - 12.0, TOP + 16.0), (CH0[0] + 44.0, CH0[1] + 6.0, TOP + 13.6), 26),
    (25.29, (CH0[0] + 66.0, CH0[1] - 9.0, TOP + 15.5), (CH0[0] + 54.0, CH0[1] + 6.0, TOP + 13.6), 26),
    # raft: the raincoat raft on the black water, fog, the city lights
    (26.66, (SHORE[0] + 18.0, SHORE[1] + 8.0, 2.6), (SHORE[0] + 12.0, SHORE[1] + 17.0, 0.6), 24),
    (29.61, (SHORE[0] + 20.0, SHORE[1] + 12.0, 2.2), (SHORE[0] + 17.0, SHORE[1] + 21.0, 0.6), 26),
    # dark: wide - the raft shrinking into the fog toward the Golden Gate
    (29.62, (SHORE[0] + 10.0, SHORE[1] + 14.0, 5.0), (SHORE[0] + 40.0, SHORE[1] + 50.0, 0.0), 24),
    (32.41, (SHORE[0] + 8.0, SHORE[1] + 12.0, 6.0), (SHORE[0] + 75.0, SHORE[1] + 75.0, 0.0), 26),
    # end: the guard holding the fake head
    (32.42, (HERO[0] + 0.3, -3.1, 1.75), (HERO[0] + 0.3, -1.25, 1.65), 32),
    (DUR, (HERO[0] + 0.3, -2.8, 1.75), (HERO[0] + 0.3, -1.25, 1.66), 36),
]
OVR = ('hook', 'slide')

CAPS = [
    (0.10, 1.85, [('FAKE', 'white'), ('HEADS', 'yellow')], 330, 118),
    (3.25, 5.20, [('ALCATRAZ', 'white'), ('1962', 'yellow')], 330, 104),
    (9.30, 11.6, [('MORRIS +', 'white'), ('THE ANGLINS', 'yellow')], 330, 92),
    (11.75, 15.0, [('SPOONS', 'yellow')], 330, 118),
    (26.75, 29.5, [('50', 'yellow'), ('RAINCOATS', 'white')], 330, 104),
    (32.45, DUR, [('DID THEY', 'white'), ('MAKE IT?', 'yellow')], 330, 110),
]
