"""'How Ancient Persians Made Ice in the Desert' - timeline, staging and cameras.
Locked to vo.wav (50.589 s -> 1518 frames @ 30 fps). Sets live at different x offsets:
VIL village + yakhchal exterior (x=0), QAN qanat tunnel, ICE night ice pools, IN yakhchal interior,
CUT wall cut-away, PAL palace."""
FPS, DUR, NF = 30, 50.588889, 1518
F = lambda t: int(round(t * FPS)) + 1

SHOTS = [
    ('desert', 0.00, 3.30), ('iceking', 3.30, 4.95), ('summer', 4.95, 6.85), ('reveal', 6.85, 8.15),
    ('water', 8.15, 9.95), ('tunnel', 9.95, 14.00), ('aerial', 14.00, 16.45), ('flood', 16.45, 19.25),
    ('wall', 19.25, 22.85), ('smash', 22.85, 25.45), ('drag', 25.45, 27.05), ('dome', 27.05, 28.20),
    ('walls', 28.20, 30.75), ('recipe', 30.75, 34.55), ('thick', 34.55, 37.30), ('inside', 37.30, 39.85),
    ('towers', 39.85, 41.75), ('chill', 41.75, 43.85), ('hot', 43.85, 45.65), ('king', 45.65, 48.45),
    ('cool', 48.45, DUR)]
T = {n: (a, b) for n, a, b in SHOTS}
NIGHT = ('flood', 'wall')
DAWN = ('smash', 'drag')


def shot_at(t):
    for n, a, b in SHOTS:
        if a <= t < b: return n
    return 'cool'


QAN, ICE, IN, CUT, PAL = 1000.0, -1000.0, 2000.0, 3000.0, 4000.0
DOME = (0.0, 46.0)            # yakhchal centre (village set)
DOME_R, DOME_H = 12.0, 18.0
TROUGH = (-4.2, 31.2)         # mortar trough at the dome's foot
GOAT = (-6.2, 31.9)

# word cues used for actions (seconds)
CUE = dict(people=3.4, summer=5.2, electricity=6.2, needed=8.8, qanats=11.7, mountains=14.6, flood=17.3, sun=20.4,
           froze=21.3, slept=22.3, smashed=24.0, dragged=25.6, yakh=27.4, sand=30.8, clay=31.3, egg=31.9, lime=32.5,
           ash=33.0, goat=33.9, two=34.7, thick=35.3, heat=36.6, buried=38.7, towers=40.6, down=41.8, frozen=42.6,
           forty=44.5, outside=45.1, king=45.8, enjoying=46.2, faloodeh=47.6, honestly=48.9, cool=50.1)

# where each character stands per shot: (x, y, floor_z) or 'walk'
STAGE = {
    'darius': {'desert': 'walk', 'summer': (0.55, -9.0, 0), 'water': (2.3, -3.2, 0), 'flood': (ICE + 1.2, -4.6, 0.0),
               'wall': (ICE - 3.0, -0.35, 0.0), 'smash': (ICE + 0.9, -4.0, 0.0), 'drag': 'walk',
               'inside': (IN + 1.6, -6.3, 0.0), 'hot': (0.6, -8.0, 0)},
    'bahram': {'tunnel': 'walk', 'wall': (ICE - 5.2, -0.35, 0.0), 'smash': (ICE - 1.0, -4.05, 0.0), 'drag': 'walk',
               'chill': (IN - 1.4, -6.6, 0.0)},
    'kaveh':  {'walls': (-3.2, 31.6, 0), 'recipe': (-3.2, 31.6, 0), 'thick': (CUT + 2.3, -1.0, 0)},
    'king':   {'iceking': (PAL + 0.0, 6.2, 0.6), 'king': (PAL + 0.0, 6.2, 0.6), 'cool': (PAL + 0.0, 6.2, 0.6)},
    'goat':   {'recipe': (GOAT[0], GOAT[1], 0)},
}


def walk_pos(who, t):
    if who == 'darius' and t < T['desert'][1]:
        u = t / T['desert'][1]; return (0.4, -5.0 - 3.0 * u, 0.0)           # walks down the street toward camera
    if who == 'bahram' and T['tunnel'][0] <= t < T['tunnel'][1]:
        u = (t - T['tunnel'][0]) / 4.05; return (QAN - 0.45, 9.5 - 4.0 * u, 0.0)
    a, b = T['drag']; u = (t - a) / (b - a)                                  # haul the ice sledge toward the dome
    if who == 'darius': return (ICE + 19.3, -1.2 + 1.0 * u, 0.0)
    return (ICE + 18.6, -1.45 + 1.0 * u, 0.0)


# camera keys (time, location, look-at, lens). Keys < 0.05 s apart = hard cut.
CAM = [
    # desert: low street shot, blazing noon, Darius trudges toward us, dome at the end of the street
    (0.00, (0.9, -14.8, 0.9), (0.2, 6.0, 3.0), 24),
    (3.29, (0.8, -13.2, 1.05), (0.3, -6.0, 1.6), 30),
    # iceking: palace terrace, push in on the king licking ice
    (3.30, (PAL + 1.6, 2.6, 1.95), (PAL + 0.0, 6.2, 1.95), 30),
    (4.94, (PAL + 1.0, 3.6, 1.95), (PAL + 0.0, 6.2, 2.0), 36),
    # summer: close on Darius sweating, heat haze, slow orbit
    (4.95, (-0.6, -11.8, 1.55), (0.55, -9.0, 1.55), 32),
    (6.84, (0.3, -12.0, 1.5), (0.55, -9.0, 1.6), 36),
    # reveal: whip up the street to the yakhchal
    (6.85, (0.3, -12.0, 1.5), (0.0, -2.0, 4.0), 24),
    (7.15, (2.0, 14.0, 2.0), (0.0, 46.0, 10.0), 22),
    (8.14, (3.0, 18.0, 1.6), (0.0, 46.0, 11.0), 22),
    # water: Darius at the well tipping an empty jar
    (8.15, (0.2, -6.8, 1.4), (2.2, -3.0, 1.25), 28),
    (9.94, (0.5, -6.3, 1.4), (2.2, -3.0, 1.3), 32),
    # tunnel: qanat, dolly backwards ahead of Bahram and his lamp
    (9.95, (QAN - 0.2, 6.2, 1.0), (QAN - 0.4, 12.0, 0.9), 22),
    (13.99, (QAN - 0.2, 1.2, 1.0), (QAN - 0.4, 6.0, 0.9), 22),
    # aerial: snowy mountains, the line of qanat shafts racing to the village
    (14.00, (30.0, 260.0, 60.0), (0.0, 330.0, 25.0), 22),
    (16.44, (14.0, 60.0, 30.0), (0.0, 0.0, 2.0), 24),
    # flood (night): Darius lifts the sluice, water floods the pool
    (16.45, (ICE + 3.6, -7.6, 1.2), (ICE + 0.8, -3.4, 0.6), 24),
    (19.24, (ICE + 3.0, -8.4, 1.6), (ICE + 0.0, -2.0, 0.6), 24),
    # wall (night): tilt up the giant shade wall, everyone asleep, frost spreads
    (19.25, (ICE - 2.0, -9.0, 0.9), (ICE - 2.5, 3.0, 0.8), 22),
    (20.90, (ICE - 2.0, -10.0, 1.2), (ICE - 2.5, 3.0, 9.0), 22),
    (22.84, (ICE - 4.4, -5.0, 1.4), (ICE - 4.0, -1.0, 0.6), 26),
    # smash (dawn): mallets, ice chips flying
    (22.85, (ICE - 0.1, -7.6, 1.3), (ICE + 0.0, -3.6, 0.7), 26),
    (25.44, (ICE + 0.6, -7.0, 1.2), (ICE + 0.0, -3.6, 0.8), 30),
    # drag (dawn): side tracking as they haul the sledge
    (25.45, (ICE + 24.6, -2.4, 1.25), (ICE + 18.6, -1.6, 0.95), 24),
    (27.04, (ICE + 24.6, -1.0, 1.3), (ICE + 18.6, -0.6, 0.95), 24),
    # dome: low hero angle on the yakhchal
    (27.05, (1.2, 10.0, 0.6), (0.0, 46.0, 9.5), 20),
    (28.19, (0.8, 13.0, 0.8), (0.0, 46.0, 10.5), 21),
    # walls: glide along the base of the dome to Kaveh at the trough
    (28.20, (2.4, 28.0, 1.4), (-2.0, 33.0, 2.6), 24),
    (30.74, (-0.6, 27.6, 1.45), (-3.6, 31.6, 1.2), 28),
    # recipe: tight on the trough, ingredients rain in, goat gag
    (30.75, (-2.4, 28.4, 1.6), (-4.0, 31.5, 0.9), 24),
    (33.50, (-2.5, 28.3, 1.55), (-4.5, 31.6, 0.95), 24),
    (34.54, (-2.6, 28.4, 1.45), (-5.2, 31.8, 0.95), 26),
    # thick: wall cut-away, slow push along the 2 m section
    (34.55, (CUT + 7.4, -4.4, 2.6), (CUT + 2.0, 0.6, 2.0), 22),
    (37.29, (CUT + 6.4, -3.4, 2.3), (CUT + 2.2, 0.8, 1.9), 24),
    # inside: from the doorway, crane up and dive into the ice pit
    (37.30, (IN + 4.0, -9.6, 2.2), (IN + 0.0, 0.0, 1.0), 22),
    (38.60, (IN + 2.2, -6.0, 3.4), (IN + 0.0, 0.0, -2.0), 22),
    (39.84, (IN + 0.8, -3.2, 2.0), (IN + 0.0, 0.5, -4.5), 22),
    # towers: wind towers against the sky, wind swoops down
    (39.85, (14.0, 30.0, 2.0), (8.0, 46.0, 14.0), 22),
    (41.74, (12.0, 33.0, 4.0), (8.0, 46.0, 9.0), 24),
    # chill: inside, Bahram shivers beside the ice, breath steaming
    (41.75, (IN - 2.6, -9.4, 1.6), (IN - 1.4, -6.6, 1.45), 30),
    (43.84, (IN - 2.2, -9.0, 1.6), (IN - 1.4, -6.6, 1.5), 34),
    # hot: back outside, Darius melting in 40 degrees
    (43.85, (1.9, -11.6, 1.0), (0.6, -8.0, 1.5), 28),
    (45.64, (1.4, -11.0, 1.2), (0.6, -8.0, 1.6), 34),
    # king: the palace, slow push past the fountain to the king with his faloodeh
    (45.65, (PAL + 0.0, -2.5, 2.2), (PAL + 0.0, 6.2, 1.9), 24),
    (48.44, (PAL + 0.3, 2.0, 1.95), (PAL + 0.0, 6.2, 1.95), 30),
    # cool: punch in for the wink
    (48.45, (PAL + 0.5, 3.6, 2.0), (PAL + 0.0, 6.2, 2.05), 38),
    (DUR, (PAL + 0.35, 4.1, 2.02), (PAL + 0.0, 6.2, 2.08), 44),
]
