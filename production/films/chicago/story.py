"""'They Lifted a Hotel With the Guests Inside' - raising the Tremont House, Chicago 1861.
Locked to vo.wav (33.74 s -> 1013 frames @ 30 fps). Sets: CITY at x=0 (Lake St x Dearborn St, the 6-storey Tremont House on
the north side of Lake St, the mud street, the river + Lake Michigan + marsh), COUNCIL chamber (x=2000), CELLAR under the
hotel full of jacks (x=3000), DINING room on the 3rd floor with a lowering street outside the windows (x=4000)."""
import math
FPS, DUR, NF = 30, 33.75, 1013
F = lambda t: int(round(t * FPS)) + 1

SHOTS = [
    ('hook', 0.00, 1.80), ('hookin', 1.80, 3.36), ('swamp', 3.36, 5.80), ('mud', 5.80, 8.30), ('sick', 8.30, 10.05),
    ('decision', 10.05, 13.55), ('workers', 13.55, 17.70), ('whistle', 17.70, 18.85), ('turn', 18.85, 21.12),
    ('up', 21.12, 23.30), ('dinner', 23.30, 26.12), ('window', 26.12, 30.32), ('joke', 30.32, 32.50), ('end', 32.50, DUR)]
T = {n: (a, b) for n, a, b in SHOTS}
DIALOGUE = [('guy', 27.60, 29.55)]              # "Bro... why is the street lower?"
CUE = dict(swamp=5.32, mud=6.97, sewage=7.43, sick=9.66, crazy=10.83, raise_=11.93, hundreds=13.63, tremont=15.67, jacks=17.16,
           whistle=17.87, turn=18.93, tiny=19.72, inch=21.17, up=22.97, tea=25.65, look=26.6, bro=27.63, lower=29.08,
           checked=30.46, higher=30.91, would=32.56, inside=33.23)


def shot_at(t):
    for n, a, b in SHOTS:
        if a <= t < b: return n
    return 'end'


COUNCIL, CELLAR, DINING = 2000.0, 3000.0, 4000.0
WALK = 0.6                                      # plank sidewalks stand 0.6 m above the mud
HX0, HX1, HY0, HY1 = 6.0, 46.0, 12.0, 38.0      # Tremont House footprint (front facade faces -y onto Lake St at y = HY0)
FLOORS, FH = 6, 3.6
DOOR = (26.0, HY0)
CARRIAGE = (-22.0, -3.0)                        # the carriage sunk in the mud
SICKDOOR = (-8.0, -12.0)                        # doorway on the south side of Lake St
FLOOR0 = WALK + 0.45                            # hotel ground-floor level before raising
ROOMZ = 10.0                                    # dining room floor height in the DINING set


def hotel_z(t):
    """how far the Tremont House has been jacked up at time t (cartoon-fast in the hook)."""
    sh = shot_at(t)
    if sh == 'hook': u = t / T['hook'][1]; return 2.6 * (u * u * (3 - 2 * u))
    if sh == 'up': a, b = T['up']; u = (t - a) / (b - a); return 0.6 + 1.2 * u
    if sh == 'joke': return 2.4
    if sh in ('turn',): return 0.0
    return 0.0


def street_drop(t):
    """the outside street seen from the dining room windows sinks as the hotel rises."""
    sh = shot_at(t)
    if sh == 'hookin': a, b = T['hookin']; return 2.2 * (t - a) / (b - a)
    if sh == 'dinner': a, b = T['dinner']; return 0.6 + 0.5 * (t - a) / (b - a)
    if sh == 'window': a, b = T['window']; return 1.1 + 1.3 * (t - a) / (b - a)
    if sh == 'end': return 2.4
    return 0.0


def guy_walk(t):
    a, b = T['joke']; u = min(1.0, max(0.0, (t - a) / 1.0))
    return (DOOR[0] - 0.6, DOOR[1] - 0.3 - 0.9 * u, FLOOR0 + 2.4 + 0.02)


STAGE = {
    'lady':    {'hookin': (DINING - 2.4, 0.6, ROOMZ), 'dinner': (DINING - 2.4, 0.6, ROOMZ), 'end': (DINING - 2.4, 0.6, ROOMZ)},
    'guy':     {'hookin': (DINING + 3.2, 3.6, ROOMZ), 'window': (DINING + 2.2, 3.9, ROOMZ), 'joke': 'walk'},
    'waiter':  {'hookin': (DINING + 0.6, -1.8, ROOMZ), 'dinner': (DINING + 0.9, -0.2, ROOMZ)},
    'diner2':  {'hookin': (DINING - 0.9, 0.6, ROOMZ), 'dinner': (DINING - 0.9, 0.6, ROOMZ), 'end': (DINING - 0.9, 0.6, ROOMZ)},
    'mudman':  {'mud': (CARRIAGE[0] + 1.9, CARRIAGE[1] - 0.6, -0.55)},
    'driver':  {'mud': (CARRIAGE[0] + 1.25, CARRIAGE[1] + 0.1, 0.45)},
    'sickman': {'sick': (SICKDOOR[0], SICKDOOR[1] + 0.9, WALK)},
    'mayor':   {'decision': (COUNCIL + 0.0, 1.6, 0.55)},
    'foreman': {'whistle': (CELLAR - 2.0, -3.0, 0.0), 'workers': (CELLAR + 6.5, -3.4, 0.0), 'up': (HX0 + 4.0, HY0 - 1.2, WALK)},
    'w1':      {'workers': (CELLAR - 3.4, 0.0, 0.0), 'turn': (CELLAR - 3.4, 0.0, 0.0), 'whistle': (CELLAR - 0.2, -1.2, 0.0)},
}


def stage_pos(who, t):
    sh = shot_at(t); p = STAGE.get(who, {}).get(sh)
    if p is None: return None
    if p == 'walk': return guy_walk(t)
    return p


# crowd types + where they stand (x, y, z, type)
CROWD = ('wk1', 'wk2', 'wk3', 'wk4', 'st1', 'st2', 'st3', 'st4', 'cm1', 'cm2', 'dn1', 'dn2', 'dn3')

CAM = [
    # hookin: inside the dining room as the street drops past the windows, guests calmly eating
    (1.80, (DINING - 0.8, -3.6, ROOMZ + 1.7), (DINING + 0.6, 2.4, ROOMZ + 1.3), 22),
    (3.35, (DINING - 1.2, -2.9, ROOMZ + 1.6), (DINING + 0.4, 2.4, ROOMZ + 1.6), 24),
    # swamp: high over the 1850s city, the marsh and Lake Michigan, sinking toward Lake St
    (3.36, (-260.0, -330.0, 150.0), (40.0, 40.0, 0.0), 24),
    (5.79, (-150.0, -190.0, 70.0), (20.0, 20.0, 4.0), 26),
    # mud: carriage up to its axles, a man sunk to his knees
    (5.80, (CARRIAGE[0] + 6.0, CARRIAGE[1] - 7.0, 1.7), (CARRIAGE[0] + 1.2, CARRIAGE[1] - 0.3, 0.8), 24),
    (8.29, (CARRIAGE[0] + 4.6, CARRIAGE[1] - 5.0, 1.3), (CARRIAGE[0] + 1.6, CARRIAGE[1] - 0.5, 0.7), 28),
    # sick: the coughing man in his doorway, sewage in the gutter
    (8.30, (SICKDOOR[0] + 2.4, SICKDOOR[1] + 5.0, WALK + 1.6), (SICKDOOR[0], SICKDOOR[1] + 0.8, WALK + 1.3), 28),
    (10.04, (SICKDOOR[0] + 1.8, SICKDOOR[1] + 3.9, WALK + 1.55), (SICKDOOR[0], SICKDOOR[1] + 0.8, WALK + 1.35), 32),
    # decision: the council chamber, the mayor slams the gavel
    (10.05, (COUNCIL + 1.5, -7.0, 2.0), (COUNCIL + 0.0, 1.6, 1.6), 24),
    (11.90, (COUNCIL + 0.4, -3.9, 1.9), (COUNCIL + 0.0, 1.6, 1.75), 28),
    (13.54, (COUNCIL + 0.2, -3.3, 1.9), (COUNCIL + 0.0, 1.6, 1.8), 32),
    # workers: dolly along the rows of jacks in the cellar under the hotel
    (13.55, (CELLAR - 12.0, -6.5, 1.2), (CELLAR - 4.0, 0.0, 0.8), 22),
    (17.69, (CELLAR + 4.0, -6.0, 1.1), (CELLAR + 8.0, 1.0, 0.9), 22),
    # whistle: the foreman blows it
    (17.70, (CELLAR - 2.0, -5.6, 1.85), (CELLAR - 2.0, -3.0, 1.75), 30),
    (18.84, (CELLAR - 2.0, -5.1, 1.85), (CELLAR - 2.0, -3.0, 1.8), 34),
    # turn: low along a row - every jack turns at once
    (18.85, (CELLAR - 5.6, -1.9, 1.5), (CELLAR - 1.0, 0.8, 0.8), 24),
    (21.11, (CELLAR - 5.2, -1.5, 1.4), (CELLAR + 0.5, 0.9, 0.8), 24),
    # up: across Lake St, the whole hotel rising, crowd on the boardwalk
    (21.12, (16.0, -9.2, 1.7), (24.0, HY0 + 4.0, 7.5), 16),
    (23.29, (14.0, -9.4, 1.5), (24.0, HY0 + 4.0, 9.5), 16),
    # dinner: tables, chandeliers, tea that doesn't spill
    (23.30, (DINING - 4.5, -3.2, ROOMZ + 1.9), (DINING - 1.5, 0.8, ROOMZ + 1.1), 24),
    (24.60, (DINING - 3.6, -1.4, ROOMZ + 1.5), (DINING - 2.4, 0.6, ROOMZ + 1.35), 30),
    (26.11, (DINING - 3.4, -1.1, ROOMZ + 1.5), (DINING - 2.4, 0.6, ROOMZ + 1.4), 34),
    # window: the guy at the window, the street far lower than it should be
    (26.12, (DINING + 0.0, 0.4, ROOMZ + 1.7), (DINING + 2.4, 4.2, ROOMZ + 1.3), 26),
    (27.55, (DINING + 1.2, 1.6, ROOMZ + 1.75), (DINING + 2.2, 3.9, ROOMZ + 1.65), 30),
    (28.95, (DINING + 1.15, 1.75, ROOMZ + 1.75), (DINING + 2.2, 3.9, ROOMZ + 1.7), 32),
    (29.10, (DINING + 2.4, 3.2, ROOMZ + 2.0), (DINING + 2.9, 9.0, ROOMZ - 3.0), 22),
    (30.31, (DINING + 2.5, 3.4, ROOMZ + 2.2), (DINING + 3.0, 9.0, ROOMZ - 4.0), 22),
    # joke: he steps out the front door - straight onto a ladder, the street way below
    (30.32, (DOOR[0] + 4.6, DOOR[1] - 7.2, 2.6), (DOOR[0] - 0.4, DOOR[1] - 1.0, 4.0), 24),
    (32.49, (DOOR[0] + 3.4, DOOR[1] - 5.6, 3.0), (DOOR[0] - 0.6, DOOR[1] - 1.3, 4.3), 28),
    # end: the tea lady turns to camera
    (32.50, (DINING - 2.4, -3.0, ROOMZ + 1.45), (DINING - 2.4, 0.6, ROOMZ + 1.2), 30),
    (DUR, (DINING - 2.4, -2.5, ROOMZ + 1.45), (DINING - 2.4, 0.6, ROOMZ + 1.25), 32),
]
OVR = ('hook',)

CAPS = [
    (0.10, 1.75, [('6 STOREYS', 'yellow')], 330, 110),
    (1.85, 3.30, [('GUESTS', 'white'), ('INSIDE', 'yellow')], 330, 110),
    (3.45, 5.70, [('CHICAGO', 'white'), ('1850s', 'yellow')], 330, 104),
    (13.7, 17.6, [('THOUSANDS', 'white'), ('OF JACKS', 'yellow')], 330, 100),
    (21.2, 23.2, [('INCH', 'white'), ('BY INCH', 'yellow')], 330, 110),
    (32.55, DUR, [('WOULD YOU', 'white'), ('STAY INSIDE?', 'yellow')], 330, 100),
]
