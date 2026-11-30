"""'Romans Threw Concrete in the Sea' - timeline, staging and cameras. Locked to vo.wav (31.819 s -> 955 frames @ 30 fps).
Sets: HAR Roman harbour + pier (x=0), UND underwater (x=1000), XR crystal x-ray macro (x=2000),
CRK crack-healing macro (x=3000), MOD modern pier crumbling beside a Roman one (x=4000)."""
FPS, DUR, NF = 30, 31.819070, 955
F = lambda t: int(round(t * FPS)) + 1

SHOTS = [
    ('dump', 0.00, 2.85), ('bro', 2.85, 5.30), ('wrecks', 5.30, 7.90), ('except', 7.90, 9.30), ('ash', 9.30, 12.30),
    ('crystals', 12.30, 14.15), ('stronger', 14.15, 16.35), ('cracks', 16.35, 19.50), ('years', 19.50, 22.60),
    ('modern', 22.60, 25.90), ('basket', 25.90, 28.00), ('end', 28.00, DUR)]
T = {n: (a, b) for n, a, b in SHOTS}
DIALOGUE = [('lucius', 3.50, 5.25), ('lucius', 26.00, 27.85)]       # the apprentice's two quoted lines


def shot_at(t):
    for n, a, b in SHOTS:
        if a <= t < b: return n
    return 'end'


UND, XR, CRK, MOD = 1000.0, 2000.0, 3000.0, 4000.0
PZ = 2.0                     # pier deck height
END_Y = 40.0                 # the pier head; the wooden formwork (cofferdam) sits just beyond it
BOX = (0.0, 43.2)            # centre of the formwork box in the sea
CUE = dict(sea=2.27, bro=3.56, wrecks=6.91, except_=7.96, ash=10.44, soaks=11.69, crystals=12.55, stronger=15.73,
           cracks=16.69, seal=18.58, two=19.57, standing=22.15, modern=22.91, crumbling=24.14, fifty=24.98,
           okay=26.07, basket=27.23, romans=28.83, empire=31.17)

STAGE = {
    'marcus': {'dump': (0.55, END_Y - 0.4, PZ + 0.05), 'bro': (1.4, END_Y - 0.7, PZ + 0.05), 'ash': (-1.2, 33.0, PZ + 0.05), 'stronger': (0.9, END_Y - 0.6, PZ + 0.05),
               'basket': (0.9, 37.2, PZ + 0.05), 'end': (1.1, 37.4, PZ + 0.05)},
    'lucius': {'bro': 'walk', 'wrecks': (-35.0, -1.6, 0.1), 'stronger': (-1.6, END_Y - 1.2, PZ + 0.05), 'basket': (-0.6, 37.0, PZ + 0.05),
               'end': (-0.3, 38.6, PZ + 0.05)},
    'dave':   {'modern': (MOD + 5.0, -3.6, 1.2)},
}


HAR_SHOTS = ('dump', 'bro', 'ash', 'stronger', 'years', 'basket', 'end')
NPC = {'porter': 'walk', 'fisher': (2.75, 20.0, PZ + 0.05), 'merchant': (-6.0, -6.5, PZ + 0.05), 'sailor': (-8.3, 21.0, 0.3),
       'craner': (-3.25, 28.0, PZ + 0.05), 'porter2': (1.9, 12.0, PZ + 0.05)}
for _n, _p in NPC.items(): STAGE[_n] = {sh: _p for sh in HAR_SHOTS}
STAGE['kid'] = {'wrecks': (-38.5, -3.4, 0.3)}
STAGE['netman'] = {'wrecks': (-31.2, -4.6, 0.42)}


def walk_pos(who, t):          # Lucius runs down the pier toward Marcus; the porter carries amphorae along the quay
    if who == 'porter':
        u = (t / 9.0) % 2.0; u = u if u < 1 else 2 - u
        return (-10.0 + 20.0 * u, -3.2, PZ + 0.05)
    a = T['bro'][0]; u = min(1.0, (t - a) / 1.2)
    return (-1.7, 33.0 + 4.6 * (1 - (1 - u) ** 2), PZ + 0.05)


CAM = [
    # dump: low over the pier edge, Marcus tips the basket, the grey mush falls into the formwork box
    (0.00, (1.9, 37.3, 3.0), (0.2, 42.6, 2.0), 24),
    (2.84, (1.6, 37.8, 3.1), (0.2, 42.8, 1.8), 26),
    # bro: Lucius sprints in from behind, camera on the pier looking back along it
    (2.85, (3.2, 42.4, 3.5), (-0.2, 37.0, 3.1), 22),
    (5.29, (2.8, 41.8, 3.5), (-0.1, 37.6, 3.2), 26),
    # wrecks: on the beach, Lucius dunks ordinary concrete in a wave and it crumbles in his hand
    (5.30, (-33.4, -4.9, 1.3), (-34.6, -1.4, 1.3), 30),
    (7.89, (-33.7, -4.5, 1.35), (-34.6, -1.4, 1.4), 36),
    # except: plunge underwater following the sinking concrete
    (7.90, (UND + 2.5, -7.0, 4.0), (UND + 0.0, 0.0, 1.5), 24),
    (9.29, (UND + 1.6, -5.0, 1.2), (UND + 0.0, 0.0, 0.6), 24),
    # ash: Vesuvius smoking on the horizon, Marcus shovels volcanic ash into the mix
    (9.30, (2.6, 28.4, 3.0), (-1.4, 34.0, 3.2), 22),
    (12.29, (1.5, 29.6, 3.1), (-1.2, 33.4, 2.9), 26),
    # crystals: x-ray inside the rock, crystals sprouting
    (12.30, (XR + 3.6, -5.5, 2.4), (XR + 0.0, 0.0, 1.6), 24),
    (14.14, (XR + 1.6, -3.6, 2.0), (XR + 0.0, 0.0, 1.5), 30),
    # stronger: a wave smashes the pier head, Marcus sips wine, Lucius gets soaked
    (14.15, (4.6, 35.8, 3.0), (0.0, 40.0, 3.0), 24),
    (16.34, (4.0, 36.6, 3.1), (0.0, 40.0, 3.0), 28),
    # cracks: macro on the concrete, a crack runs then zips shut
    (16.35, (CRK + 0.0, -3.2, 1.6), (CRK + 0.0, 0.0, 1.2), 32),
    (19.49, (CRK + 0.0, -2.4, 1.4), (CRK + 0.0, 0.0, 1.2), 40),
    # years: time-lapse, crane up and round the whole harbour as the sun races
    (19.50, (26.0, 4.0, 14.0), (0.0, 30.0, 2.0), 20),
    (22.59, (-22.0, 6.0, 16.0), (0.0, 32.0, 2.0), 20),
    # modern: a modern pier crumbles next to the Roman one
    (22.60, (MOD + 5.0, -8.6, 2.5), (MOD + 5.6, 8.0, 1.4), 16),
    (25.89, (MOD + 4.8, -7.8, 2.5), (MOD + 5.0, 8.0, 1.5), 17),
    # basket: Lucius gives in, Marcus hands him a basket
    (25.90, (0.4, 33.6, 3.3), (0.1, 37.2, 3.25), 28),
    (27.99, (0.3, 34.2, 3.3), (0.1, 37.2, 3.3), 34),
    # end: Lucius dumps his basket, pull back and up over the whole harbour at golden hour
    (28.00, (2.2, 35.2, 3.2), (-0.2, 40.0, 2.6), 24),
    (DUR, (28.0, 6.0, 26.0), (0.0, 40.0, 2.0), 22),
]
