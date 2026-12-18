"""
PYRAMID SKEPTIC SHORT - every tweakable number lives here.

Frames are absolute (scene starts at frame 1). 30 fps -> 150 frames = 5.0 s.
To extend to 30-60 s later: add shots to SHOTS, push FRAME_END, and add
overlays / strikes in the same format.
"""
import os

ROOT = os.path.dirname(os.path.abspath(__file__))

# --------------------------------------------------------------- output
FPS = 30
FRAME_START = 1
FRAME_END = 1564                  # 52.1 s voiceover
RES = (1080, 1920)
OUTPUT = os.path.join(ROOT, "render", "obelisk_short.mp4")
VOICEOVER = os.path.join(ROOT, "assets", "audio", "voiceover.mp3")
EEVEE_SAMPLES = 24               # GTX 1650: ~4-5 s/frame
PREVIEW_SAMPLES = 12
MOTION_BLUR = 0.25               # short shutter = crisp whips

# --------------------------------------------------------------- look
# hex colours (sRGB). Haze colour should match the sky horizon.
PAL = dict(
    sky_top="#78AFC0", sky_mid="#B2D6D0", sky_horizon="#F6B26B", sun_glow="#FFB45C",
    haze="#F2C79C",
    sand="#E3A95E", sand_dark="#C27C40",
    limestone="#E9D3A6", limestone_dark="#CDAE7C", casing="#F6E7C6",
    granite="#9C7F7A", granite_dark="#3A302E", granite_light="#E8DAD4",
    wood="#8A5A33", wood_dark="#5E3B20", rope="#C9A469",
    copper="#D9773A", copper_dark="#8F4220",
    linen="#F3EBDD", linen_shadow="#D9CBB4",
    cloth_red="#C8432F", cloth_blue="#2E6FB5", cloth_teal="#2A9D8F", cloth_yellow="#F2B33D",
    palm="#4E8A3A", palm_dark="#2F5E28", trunk="#7A5634",
    water="#2E9CB8", mesa="#C4693F", mesa_dark="#8E4128",
    cloud="#FFF4E6", cloud_shade="#F7C9A8",
    ink="#14100C",
)
HAZE_NEAR, HAZE_FAR, HAZE_MAX = 22.0, 1900.0, 0.72

# sun directions (vector pointing TOWARD the sun)
KEY_SUN_DIR = (0.80, -0.30, 0.45)    # warm side key -> long shadows, readable faces
KEY_SUN = dict(color="#FFCF8A", strength=3.4, angle_deg=3.5)
RIM_SUN_DIR = (0.18, 1.0, 0.16)      # low sun behind the pyramid -> rim + glow
RIM_SUN = dict(color="#FF9A4A", strength=2.4)
BOUNCE = dict(color="#E8A45E", strength=0.45)   # warm light bounced up off the sand
WORLD_STRENGTH = 0.7
EXPOSURE = 0.0

OUTLINE = dict(char=0.011, prop=0.02, big=0.05, struct=0.18, far=2.5)

# --------------------------------------------------------------- story beats (obelisk)
# Word timings (Whisper): cranes snap 1.7 | lift this 2.8 | Yet ancient workers 3.8 | twelve hundred tons 5.2
# Fifteen times 9.6 | best machines 12.3 | Researchers 14.6 | how long it takes 17.7 | With copper chisels 18.9
# took hours 21.8 | So how did they carve 24.0 | zero power tools 27.8 | History says 29.7 | smashed 30.5
# thousands of strikes 32.8 | crack 34.7 | walked away 36.3 | Look up the Unfinished Obelisk 37.4
# still sitting there today 41.6 | Now ask yourself 43.2 | brutal human grind 47.6 | lost technology 49.4
# Pick a side 50.8 - 52.1
M = (4000.0, 0.0)            # modern construction site
T = (3700.0, -400.0)         # researchers' test yard
SNAP = 84                    # crane cable snaps on "lift this"
CRACK = 1042                 # the crack on "crack"
WALK_AWAY = 1090
TEST_STRIKES = list(range(430, 721, 16))
SPHINX_POS = (-40.0, 330.0)
SPHINX_ROT = 0.0
PLATEAU_Z = 5.0

# --------------------------------------------------------------- shots
def _m(x, y, z): return (M[0] + x, M[1] + y, z)
def _t(x, y, z): return (T[0] + x, T[1] + y, z)
SHOTS = [
    dict(name="S01_crane_wide", start=1, end=40, lens=18,
         keys=[(1, _m(-21, -9, 2.2), _m(0, 12, 14)), (40, _m(-15, -5, 3.4), _m(0, 14, 13))]),
    dict(name="S02_operator", start=41, end=70, lens=24,
         keys=[(41, _m(-0.9, 4.4, 3.9), _m(-3.0, 0.8, 3.15)), (70, _m(-2.1, 3.7, 3.5), _m(-3.0, 0.75, 3.2))]),
    dict(name="S03_cable_snap", start=71, end=102, lens=18,
         keys=[(71, _m(-14, 3, 2.5), _m(0, 19, 13)), (102, _m(-12, 6, 4.0), _m(0, 19, 16))], shake=True),
    dict(name="S04_tilt_to_sky", start=103, end=128, lens=20,
         keys=[(103, _m(-9, 8, 10), _m(0, 18, 24)), (128, _m(-7, 9, 42), _m(0, 19, 31))]),
    dict(name="S05_arc_into_quarry", start=129, end=200, lens=20,
         keys=[(129, (-30, -70, 40), (0, 120, 30)), (200, (-22, -48, 22), (0, 0, 4))]),
    dict(name="S06_bedrock_track", start=201, end=276, lens=20,
         keys=[(201, (-7.5, -24, 8.4), (0, -8, 4.4)), (276, (-5.0, 6, 7.0), (0, 18, 4.4))]),
    dict(name="S07_vs_pyramid_block", start=277, end=356, lens=20,
         keys=[(277, (-14, -36, 8.5), (-4, -20, 5.0)), (356, (-8.5, -31, 7.5), (-2.5, -14, 5.0))]),
    dict(name="S08_machines_struggle", start=357, end=426, lens=22,
         keys=[(361, _m(-9.5, 2.5, 1.4), _m(0, 18, 6)), (426, _m(-6.0, 7.5, 2.2), _m(0, 19, 12))],
         whip_in=[(357, _m(-7.5, 3.5, 1.4), _m(-20, 18, 2))], settle=361),
    dict(name="S09_test_yard", start=427, end=496, lens=24,
         keys=[(431, _t(-4.2, -3.8, 1.8), _t(0, -0.4, 0.9)), (496, _t(-2.9, -2.6, 1.5), _t(0, -0.4, 1.0))],
         whip_in=[(427, _t(-3.6, -3.4, 1.7), _t(-8, 2, 1))], settle=431, shake=True),
    dict(name="S10_researcher_strike", start=497, end=566, lens=24,
         keys=[(497, _t(-2.8, -1.4, 1.7), _t(0, -0.8, 1.1)), (566, _t(-2.0, 0.6, 1.5), _t(0, -0.7, 1.05))],
         shake=True),
    dict(name="S11_grit_groove", start=567, end=640, lens=30,
         keys=[(567, _t(1.5, -1.2, 2.0), _t(0.1, 0.1, 1.05)), (640, _t(1.0, -0.4, 1.8), _t(0.1, 0.2, 1.05))]),
    dict(name="S12_hourglass", start=641, end=721, lens=30,
         keys=[(641, _t(-2.3, -0.95, 1.4), _t(-1.25, 0.5, 1.0)), (721, _t(-1.6, -0.3, 1.15), _t(-1.25, 0.5, 1.0))]),
    dict(name="S13_zoom_into_trench", start=722, end=800, lens=22,
         keys=[(726, (16, -24, 26), (0, -4, 3)), (800, (7.5, -12, 9.0), (2.4, -2, 1.5))],
         whip_in=[(722, (16, -24, 26), (40, -4, 5))], settle=726),
    dict(name="S14_inside_trench", start=801, end=883, lens=18,
         keys=[(801, (3.4, -17, 4.2), (2.3, 0, 1.4)), (883, (3.3, -8, 3.6), (2.3, 6, 1.3))]),
    dict(name="S15_pound_low", start=884, end=960, lens=18,
         keys=[(884, (3.3, 2.0, 3.0), (2.45, 9.5, 1.3)), (960, (3.0, 4.0, 2.4), (2.45, 9.5, 1.5))], shake=True),
    dict(name="S16_crew_rhythm", start=961, end=1030, lens=22,
         keys=[(961, (-9, -6, 10), (-2.4, 6, 1.2)), (1030, (-4.5, 4.0, 8.0), (-2.4, 13, 1.0))]),
    dict(name="S17_crack", start=1031, end=1081, lens=28,
         keys=[(1031, (1.4, 0.8, 6.5), (0, 4.2, 4.8)), (1081, (1.2, 1.4, 6.3), (0, 4.2, 4.8))], shake=True),
    dict(name="S18_jaw_drop", start=1082, end=1121, lens=20,
         keys=[(1082, (-2.6, -0.8, 1.7), (-2.45, 2.4, 1.55)), (1121, (-2.6, -3.6, 1.9), (-2.45, 1.0, 1.5))]),
    dict(name="S19_rise_over_obelisk", start=1122, end=1200, lens=24,
         keys=[(1122, (5, 10, 8), (0, 0, 4)), (1200, (16, 42, 34), (0, -2, 4))]),
    dict(name="S20_aswan_today", start=1201, end=1287, lens=22,
         keys=[(1201, (-42, -36, 20), (18, 2, 2)), (1287, (-46, -6, 30), (24, 10, 2))]),
    dict(name="S21_crane_callback", start=1288, end=1370, lens=20,
         keys=[(1292, _m(-9, -8, 1.4), _m(0, 18, 6)), (1370, _m(-7, -4, 2.2), _m(0, 18, 5))],
         whip_in=[(1288, _m(-9, -8, 1.4), _m(-30, 18, 6))], settle=1292),
    dict(name="S22_brutal_grind", start=1371, end=1440, lens=24,
         keys=[(1375, (7.5, 35.5, 7.4), (0, 27.5, 5.8)), (1440, (4.0, 33.0, 6.6), (0, 27.0, 5.9))],
         whip_in=[(1371, (7.5, 35.5, 7.4), (20, 30, 6))], settle=1375, shake=True),
    dict(name="S23_lost_technology", start=1441, end=1510, lens=20,
         keys=[(1441, (3.5, -32, 11.0), (0, 6, 4.5)), (1510, (-2.5, -26, 9.0), (0, 14, 4.5))]),
    dict(name="S24_pick_a_side", start=1511, end=1564, lens=22,
         keys=[(1511, (-8, -40, 12), (0, 0, 4)), (1564, (-14, -62, 30), (0, 30, 12))]),
]
SHAKE_FRAMES = [SNAP, CRACK] + TEST_STRIKES
WHOOSH_FRAMES = [129, 357, 427, 722, 1288, 1371]

# --------------------------------------------------------------- overlays
OVERLAYS = []
COUNTER = None
FONT_CANDIDATES = [os.path.join(ROOT, "assets", "fonts", "Poppins-Bold.ttf")]
