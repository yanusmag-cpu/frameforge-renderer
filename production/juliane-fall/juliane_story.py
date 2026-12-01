"""'She Fell 2 Miles and Lived' (Juliane Koepcke, LANSA Flight 508, 24 Dec 1971) - timeline, staging, cameras.
Locked to vo.wav (39.585 s -> 1188 frames @ 30 fps).
Sets: JUNGLE crash site + river + loggers' hut (x=0), FALL sky column above a canopy (x=FALL), SKY storm with
the Electra (x=SKY), CAB cabin interior (x=CAB), FLB Panguana flashback station (x=FLB)."""
import math
FPS, DUR, NF = 30, 39.585, 1188
F = lambda t: int(round(t * FPS)) + 1

SHOTS = [
    ('hook', 0.00, 4.60), ('lived', 4.60, 5.70), ('ext', 5.70, 8.00), ('cabin', 8.00, 10.45), ('strike', 10.45, 12.50),
    ('spin', 12.50, 14.35), ('trees', 14.35, 16.30), ('wake', 16.30, 20.45), ('dad', 20.45, 22.10), ('stream', 22.10, 23.40),
    ('walk', 23.40, 28.40), ('gas', 28.40, 30.00), ('loggers', 30.00, 33.95), ('end', 33.95, DUR)]
T = {n: (a, b) for n, a, b in SHOTS}
DIALOGUE = [('logger1', 32.02, 33.80)]          # "Bro... is that a water spirit?!"
CUE = dict(lived=5.07, strike=10.70, rips=11.18, smash=14.41, land=15.95, wakes=16.47, collar=17.52, shoe=18.75, glasses=19.54,
           rule=21.35, water=22.62, eleven=25.08, leech=26.13, rain=26.80, maggot=27.36, pour=28.75, find=30.72, freak=31.38,
           bro=32.08, ninety=34.30, survivor=36.29, could=37.29)


def shot_at(t):
    for n, a, b in SHOTS:
        if a <= t < b: return n
    return 'end'


FALL, SKY, CAB, FLB = 3000.0, 6000.0, 9000.0, 12000.0


def river_x(y):                                   # river centreline through the jungle (flows toward +y)
    return 9.0 * math.sin(y / 31.0) + 4.0 * math.sin(y / 11.0 + 1.3)


RW = 7.0                                          # river half-width
CRASH = (-34.0, -20.0)                            # where the seat row came down
STREAM_Y = -6.0                                   # a trickle she finds that feeds the river
WALK_Y = 120.0                                    # stretch of river for the walking montage
HUT_Y = 260.0                                     # loggers' shelter on the bank
HUT = (river_x(HUT_Y) - RW - 4.5, HUT_Y)
DAY_EVERY = 4.6 / 10.0                            # walk shot: day counter ticks 1..11


def bank_x(y, side=-1): return river_x(y) + side * (RW + 0.4)


def walk_pos(who, t):
    if who == 'juliane' and shot_at(t) == 'walk':
        a, b = T['walk']; u = (t - a) / (b - a); y = WALK_Y + 8.0 * u
        return (river_x(y) - RW + 1.2, y, 0.05)                    # wading in the shallows along the left bank
    if who == 'juliane' and shot_at(t) == 'stream':
        a, b = T['stream']; u = min(1, (t - a) / (b - a) * 1.4); return (CRASH[0] + 9.0 + 3.0 * u, STREAM_Y - 2.6 + 1.6 * u, 0.0)
    return (0, 0, -90)


STAGE = {
    'juliane': {'lived': (CRASH[0] + 0.9, CRASH[1] + 1.4, 0.0), 'cabin': (CAB - 1.15, 0.0, 0.06), 'wake': (CRASH[0] + 0.2, CRASH[1] + 0.6, 0.0),
                'dad': (FLB + 0.9, 0.0, 0.0), 'stream': 'walk', 'walk': 'walk', 'gas': (HUT[0] + 0.6, HUT_Y - 0.9, 0.35),
                'loggers': (HUT[0] + 0.6, HUT_Y - 0.9, 0.35), 'end': 'canoe'},
    'jfall': {},                                                   # the falling Juliane rides the seat row itself (see world)
    'mom':   {'cabin': (CAB - 0.55, 0.0, 0.06)},
    'pass1': {'cabin': (CAB - 0.55, 1.1, 0.06)}, 'pass2': {'cabin': (CAB + 2.05, 1.1, 0.06)},
    'pass3': {'cabin': (CAB + 1.45, 0.0, 0.06)}, 'stew': {'cabin': (CAB + 0.75, 2.3, 0.0)},
    'dad':   {'dad': (FLB - 0.7, 0.2, 0.0)},
    'logger1': {'loggers': 'canoe', 'end': 'canoe'}, 'logger2': {'loggers': 'canoe', 'end': 'canoe'}, 'logger3': {'loggers': 'canoe'},
}


def canoe_at(t):
    """loggers' dugout: arrives upstream of the hut, beaches; in 'end' carries Juliane away downstream."""
    sh = shot_at(t)
    if sh == 'loggers':
        a = T['loggers'][0]; u = min(1.0, (t - a) / 1.6); u = 1 - (1 - u) ** 2
        y = HUT_Y - 14.0 + 13.0 * u; return (river_x(y) - RW + 1.6 - 0.4 * u, y, 0.0)
    if sh == 'end':
        a = T['end'][0]; y = HUT_Y + 2.0 + 3.2 * (t - a); return (river_x(y) - 1.5, y, 0.0)
    return None


def canoe_seat(who, t):
    c = canoe_at(t)
    if c is None: return (0, 0, -90)
    off = {'logger1': (0.0, -0.9), 'logger2': (0.0, 1.0), 'logger3': (0.0, 2.0), 'juliane': (0.0, 0.0)}[who]
    sh = shot_at(t)
    if sh == 'loggers':
        a = T['loggers'][0]
        if t > a + 2.0 and who == 'logger1': return (HUT[0] + 2.6, HUT_Y - 2.4, None)        # steps ashore
        if t > a + 2.0 and who == 'logger2': return (HUT[0] + 3.6, HUT_Y - 1.0, None)
    return (c[0] + off[0], c[1] + off[1], -0.36)


# camera keys: (t, loc, target, lens); keys < 0.05 s apart = hard cut. 'roll' handled in world for fall shots.
CR = CRASH
RX = river_x
CAM = [
    # hook: falling WITH her through the storm, seat row spinning, canopy rushing up
    (0.00, (FALL + 0.0, -6.5, 262.0), (FALL, 0, 260.0), 22),
    (2.30, (FALL + 1.8, -6.0, 150.0), (FALL, 0, 148.0), 24),
    (4.59, (FALL + 0.6, -3.4, 30.0), (FALL, 0, 18.0), 18),
    # lived: she pops up in the jungle, dazed, alive
    (4.60, (CR[0] + 1.9, CR[1] - 2.4, 1.05), (CR[0] + 0.9, CR[1] + 1.4, 1.15), 26),
    (5.69, (CR[0] + 1.5, CR[1] - 1.5, 1.05), (CR[0] + 0.9, CR[1] + 1.4, 1.2), 28),
    # ext: the Electra over the jungle, flying into a wall of storm
    (5.70, (SKY - 26.0, -30.0, 4.0), (SKY + 0.0, 0.0, 0.0), 24),
    (7.99, (SKY - 12.0, -24.0, 2.0), (SKY + 8.0, 6.0, 1.0), 26),
    # cabin: inside, turbulence, lightning at the windows
    (8.00, (CAB - 0.45, -1.6, 1.5), (CAB - 0.85, 0.9, 1.15), 18),
    (10.44, (CAB - 0.6, -1.3, 1.45), (CAB - 0.95, 0.6, 1.2), 22),
    # strike: lightning hits the wing, the plane rips apart
    (10.45, (SKY + 30.0, -26.0, 6.0), (SKY + 26.0, 26.0, 2.0), 22),
    (12.49, (SKY + 30.0, -34.0, 9.0), (SKY + 26.0, 26.0, -2.0), 20),
    # spin: from below looking up as she corkscrews down through cloud
    (12.50, (FALL + 4.0, -5.0, 205.0), (FALL, 0, 208.0), 20),
    (14.34, (FALL + 2.5, -4.2, 120.0), (FALL, 0, 124.0), 22),
    # trees: inside the canopy looking up as the seat smashes down through the branches
    (14.35, (CR[0] + 6.0, CR[1] - 7.0, 3.0), (CR[0], CR[1], 22.0), 18),
    (16.29, (CR[0] + 5.0, CR[1] - 6.4, 1.6), (CR[0], CR[1], 1.0), 22),
    # wake: on the forest floor, push-ins on each injury
    (16.30, (CR[0] + 2.4, CR[1] - 4.0, 1.4), (CR[0] + 0.2, CR[1] + 0.6, 0.9), 26),
    (17.40, (CR[0] + 1.6, CR[1] - 2.6, 1.3), (CR[0] + 0.2, CR[1] + 0.6, 1.0), 30),
    (17.45, (CR[0] + 1.1, CR[1] - 1.6, 1.3), (CR[0] + 0.15, CR[1] + 0.6, 1.0), 26),
    (18.65, (CR[0] + 1.0, CR[1] - 1.3, 1.3), (CR[0] + 0.15, CR[1] + 0.6, 1.0), 30),
    (18.70, (CR[0] + 0.5, CR[1] - 1.4, 0.75), (CR[0] + 0.25, CR[1] + 0.6, 0.3), 24),
    (19.45, (CR[0] + 0.48, CR[1] - 1.25, 0.72), (CR[0] + 0.25, CR[1] + 0.6, 0.3), 27),
    (19.50, (CR[0] + 0.45, CR[1] - 1.5, 1.12), (CR[0] + 0.2, CR[1] + 0.6, 0.98), 30),
    (20.44, (CR[0] + 0.4, CR[1] - 1.1, 1.12), (CR[0] + 0.2, CR[1] + 0.6, 1.0), 36),
    # dad: warm flashback at the Panguana station by the river
    (20.45, (FLB + 3.4, -3.2, 1.5), (FLB - 0.1, 1.2, 1.0), 28),
    (22.09, (FLB + 2.9, -2.7, 1.5), (FLB - 0.1, 1.2, 1.05), 30),
    # stream: she hears the trickle, finds the water
    (22.10, (CR[0] + 15.2, STREAM_Y - 5.6, 1.8), (CR[0] + 11.2, STREAM_Y - 0.6, 0.5), 24),
    (23.39, (CR[0] + 14.6, STREAM_Y - 4.6, 1.7), (CR[0] + 11.8, STREAM_Y - 0.4, 0.5), 27),
    # walk: tracking along the river through the days
    (23.40, (RX(WALK_Y + 3.6) - RW + 2.4, WALK_Y + 3.6, 0.95), (RX(WALK_Y) - RW + 1.2, WALK_Y, 0.5), 28),
    (28.39, (RX(WALK_Y + 11.4) - RW + 2.6, WALK_Y + 11.4, 1.0), (RX(WALK_Y + 8) - RW + 1.2, WALK_Y + 8.0, 0.55), 28),
    # gas: at the shelter, the gasoline can
    (28.40, (HUT[0] + 0.9, HUT_Y - 4.8, 1.35), (HUT[0] + 0.6, HUT_Y - 0.9, 1.25), 26),
    (29.99, (HUT[0] + 0.8, HUT_Y - 3.9, 1.35), (HUT[0] + 0.6, HUT_Y - 0.9, 1.3), 30),
    # loggers: canoe glides in, they see her, freak out
    (30.00, (HUT[0] + 2.6, HUT_Y + 2.0, 1.6), (RX(HUT_Y - 10) - RW + 1.6, HUT_Y - 10.0, 0.3), 26),
    (31.95, (HUT[0] + 2.8, HUT_Y + 1.2, 1.6), (RX(HUT_Y - 2) - RW + 1.4, HUT_Y - 2.5, 0.5), 28),
    (32.00, (HUT[0] + 4.6, HUT_Y - 4.6, 1.75), (HUT[0] + 2.6, HUT_Y - 2.4, 1.6), 30),
    (33.94, (HUT[0] + 4.2, HUT_Y - 4.0, 1.75), (HUT[0] + 2.6, HUT_Y - 2.4, 1.65), 36),
    # end: canoe carries her downstream at golden hour, crane up over the endless jungle
    (33.95, (RX(HUT_Y + 6) + 3.0, HUT_Y + 10.0, 1.5), (RX(HUT_Y + 3) - 1.5, HUT_Y + 3.0, 0.8), 26),
    (36.30, (RX(HUT_Y + 16) + 2.0, HUT_Y + 22.0, 9.0), (RX(HUT_Y + 10) - 1.5, HUT_Y + 10.0, 0.0), 24),
    (DUR, (RX(HUT_Y + 26), HUT_Y + 30.0, 75.0), (RX(HUT_Y + 14) - 1.5, HUT_Y + 14.0, 0.0), 22),
]
