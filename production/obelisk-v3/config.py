"""Obelisk Short V3 - full rewrite. 1080x1920, 9:16, 30 fps, 1,564 frames (existing 52.1 s voiceover).

Three worlds, kept apart by distance + camera clip range so nothing can leak between eras:
  World A  modern city construction site   origin (0, -30000)   shot 1 + start of shot 2
  World B  ancient Aswan quarry + Nile      origin (0, 0)        shot 2 landing -> shot 8
  World Y  researchers' outdoor test yard   origin (30000, 0)    shots 3-4
"""
import os, hashlib

ROOT = os.path.dirname(os.path.abspath(__file__))

# --------------------------------------------------------------- output
FPS = 30
FRAME_START = 1
FRAME_END = 1564                 # 52.1 s voiceover
RES = (1080, 1920)
OUTPUT = os.path.join(ROOT, "render", "obelisk_v3.mp4")
VOICEOVER = os.path.join(ROOT, "assets", "audio", "voiceover.mp3")
EEVEE_SAMPLES = 20
PREVIEW_SAMPLES = 12
MOTION_BLUR = 0.2
EXPOSURE = 0.0

# --------------------------------------------------------------- look (shared toolkit expects these)
PAL = dict(
    sky_top="#6FA9C4", sky_mid="#B4D7D6", sky_horizon="#F6B26B", sun_glow="#FFB45C",
    haze="#F2C79C", sand="#E3A95E", sand_dark="#C27C40",
    granite="#A88580", granite_dark="#4A3A38", granite_light="#F0DCD4",
    wood="#8A5A33", rope="#C9A469", copper="#D9773A", linen="#F3EBDD",
    palm="#4E8A3A", palm_dark="#2F5E28", trunk="#7A5634", water="#2E9CB8",
    mesa="#C4693F", mesa_dark="#8E4128", cloud="#FFF4E6", cloud_shade="#F7C9A8", ink="#14100C",
)
HAZE_NEAR, HAZE_FAR, HAZE_MAX = 30.0, 2200.0, 0.7
KEY_SUN_DIR = (0.80, -0.30, 0.45)
KEY_SUN = dict(color="#FFCF8A", strength=3.4, angle_deg=3.0)
RIM_SUN_DIR = (0.18, 1.0, 0.16)
RIM_SUN = dict(color="#FF9A4A", strength=2.2)
BOUNCE = dict(color="#E8A45E", strength=0.45)
WORLD_STRENGTH = 0.72
OUTLINE = dict(char=0.011, prop=0.02, big=0.05, struct=0.15, far=2.0)

# --------------------------------------------------------------- worlds
A0 = (0.0, -30000.0)
Y0 = (30000.0, 0.0)
def a(x, y, z): return (A0[0] + x, A0[1] + y, z)
def yd(x, y, z): return (Y0[0] + x, Y0[1] + y, z)
CLIP = dict(A=2500.0, B=6000.0, Y=2500.0)

# quarry geometry (World B)
PLATEAU_Z = 5.0
TRENCH_X = 4.1                   # inner face of the trench walls (|x|)
CREW_X = 3.1                     # where trench workers stand (|x|)
FLOOR_Z = 0.4
OB_BASE_Y, OB_TIP_Y = -22.0, 19.0
OB_TOP = 4.8

# --------------------------------------------------------------- story events (frames, from the Whisper word timings)
SNAP = 112                       # "...lift this" -> cable gives
TEST_STRIKES = list(range(342, 566, 14))          # researcher mallet blows (shot 3)
TAP_STRIKES = list(range(584, 716, 22))           # lighter taps under the close-ups (shot 4)
GRIT_START = 640
CRACK = 1046                     # "crack"
WALK_AWAY = 1128                 # "walked away"
POUND_PERIOD = 26

# --------------------------------------------------------------- shots
# keys: (frame, camera location, look-at point). shakes: impact frames for a 4-frame camera kick.
S = []
def shot(name, world, start, end, lens, keys, shakes=(), roll=0.0):
    S.append(dict(name=name, world=world, start=start, end=end, lens=lens, keys=keys, shakes=list(shakes), roll=roll))

# 1  modern crane (World A)
shot("S1a_site_wide", "A", 1, 50, 18,
     [(1, a(-24, -10, 2.0), a(0, 12, 13)), (50, a(-18.5, -5.5, 3.2), a(0, 13, 12))])
shot("S1b_operator", "A", 51, 92, 26,
     [(51, a(-1.9, 5.6, 3.7), a(-2.6, 1.7, 3.25)), (92, a(-3.1, 4.7, 3.45), a(-2.6, 1.7, 3.3))])
shot("S1c_cable_snap", "A", 93, 140, 20,
     [(93, a(-13, 7, 6), a(0, 19, 17)), (140, a(-11, 10, 7.5), a(0, 19, 11))], shakes=[SNAP, SNAP + 6])
shot("S1d_slab_slams", "A", 141, 180, 18,
     [(141, a(9, 5, 1.3), a(0, 19, 3)), (180, a(6, 3, 2.6), a(0, 19, 9))])
# 2  sky arc: rise past the snapped boom into the cloud bank, cut inside the cloud, dive into Aswan (World B)
shot("S2a_rise_past_boom", "A", 181, 232, 20,
     [(181, a(-6, 10, 6), a(0, 19, 22)), (205, a(-5, 13, 40), a(0, 30, 60)), (232, a(-3, 22, 122), a(0, 70, 132))])
shot("S2b_dive_into_aswan", "B", 233, 330, 20,
     [(233, (70, -170, 132), (20, -60, 90)), (262, (48, -110, 70), (0, 0, 10)), (298, (20, -52, 28), (0, 0, 4)),
      (330, (9, -31, 11), (0, -4, 3))])
# 3  researcher test yard (World Y)
shot("S3a_researcher_34", "Y", 331, 410, 30,
     [(331, yd(-2.5, -3.5, 1.75), yd(0, -0.6, 1.2)), (410, yd(-1.9, -3.0, 1.6), yd(0, -0.6, 1.2))], shakes=[342, 384])
shot("S3b_low_side", "Y", 411, 490, 26,
     [(411, yd(2.7, -1.9, 0.7), yd(0, -0.5, 1.25)), (490, yd(2.3, -0.7, 0.85), yd(0, -0.4, 1.25))], shakes=[426, 468])
shot("S3c_yard_wide", "Y", 491, 570, 22,
     [(491, yd(-6.0, -5.5, 3.3), yd(0, 0, 0.9)), (570, yd(-3.8, -6.5, 2.6), yd(0.3, 0, 0.9))])
# 4  groove, chisel, grit
shot("S4a_groove_close", "Y", 571, 645, 35,
     [(571, yd(0.95, -0.95, 1.8), yd(-0.1, 0, 1.15)), (645, yd(0.55, -0.62, 1.58), yd(-0.1, 0, 1.15))])
shot("S4b_grit_top", "Y", 646, 720, 32,
     [(646, yd(-0.75, 0.95, 2.05), yd(-0.05, 0, 1.15)), (720, yd(-0.4, 0.6, 1.78), yd(-0.05, 0, 1.15))])
# 5  inside the trench (World B, right-hand trench)
shot("S5a_trench_glide", "B", 721, 800, 16,
     [(721, (3.1, -27, 1.5), (3.1, -8, 1.2)), (800, (3.1, -13, 1.4), (3.1, 6, 1.2))])
shot("S5b_trench_from_rim", "B", 801, 870, 20,
     [(801, (7.0, 1, 6.6), (3.1, 7, 1.0)), (870, (7.0, 9, 6.3), (3.1, 15, 1.0))])
# 6  pounders, crack, reaction, walk-away (left-hand trench + back rim crew)
shot("S6a_pounder_low", "B", 871, 930, 18,
     [(871, (-3.1, -10.5, 0.8), (-3.1, -5, 1.7)), (930, (-3.1, -9.2, 0.95), (-3.1, -5, 1.6))],
     shakes=[880, 906])
shot("S6b_pounders_side", "B", 931, 990, 22,
     [(931, (-8.0, -3, 7.2), (-3.1, 0, 1.0)), (990, (-7.4, 4, 7.0), (-3.1, 7, 1.0))])
shot("S6c_rim_crew", "B", 991, 1040, 22,
     [(991, (8, 21, 6.6), (0, 30, 6.0)), (1040, (4.5, 23, 6.4), (0, 30, 5.9))], shakes=[1010, 1034])
shot("S6d_crack", "B", 1041, 1085, 24,
     [(1041, (2.8, 0.8, 6.8), (0, 4.0, 4.8)), (1085, (2.0, 1.8, 6.2), (0, 4.0, 4.8))], shakes=[CRACK])
shot("S6e_jaw_drop", "B", 1086, 1125, 24,
     [(1086, (-3.1, -1.2, 1.75), (-3.1, 2.5, 1.55)), (1125, (-3.1, -0.4, 1.65), (-3.1, 2.5, 1.55))])
shot("S6f_walk_away", "B", 1126, 1170, 20,
     [(1126, (-11, -36, 12), (-3, -10, 1.0)), (1170, (-9, -32, 10), (-3, -15, 1.0))])
# 7  Aswan today
shot("S7a_rise_pull_back", "B", 1171, 1260, 22,
     [(1171, (6, 13, 9), (0, 0, 4)), (1215, (22, 40, 34), (0, -2, 3)), (1260, (40, 70, 68), (0, -6, 2))])
shot("S7b_village_nile_arc", "B", 1261, 1350, 22,
     [(1261, (-112, -62, 38), (-25, 0, 3)), (1350, (-122, 8, 46), (0, 10, 3))])
# 8  debate + loop
shot("S8a_hero_arc", "B", 1351, 1440, 20,
     [(1351, (13, -38, 7), (0, -5, 3.5)), (1440, (-12, -37, 8), (0, -4, 3.5))])
shot("S8b_final_dolly", "B", 1441, 1564, 20,
     [(1441, (-26, -70, 22), (0, 0, 4)), (1564, (24, -80, 30), (0, 10, 4))])
SHOTS = S

# preview stills: 2 per shot, 20% and 80% of the way through (they must differ visibly)
def preview_frames(sh):
    a_, b_ = sh["start"], sh["end"]
    return [a_ + (b_ - a_) // 5, a_ + 4 * (b_ - a_) // 5]

WHOOSH_FRAMES = [s["start"] for s in S[1:]]

def build_id():
    h = hashlib.sha1(repr(S).encode() + open(__file__, "rb").read()).hexdigest()[:8]
    return f"OBX3-{h}"
