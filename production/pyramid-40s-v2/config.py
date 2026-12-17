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
FRAME_END = 1204                  # 40.1 s voiceover
RES = (1080, 1920)
OUTPUT = os.path.join(ROOT, "render", "pyramid_short_40s.mp4")
VOICEOVER = os.path.join(ROOT, "assets", "audio", "voiceover.mp3")
EEVEE_SAMPLES = 32               # GTX 1650: ~4-5 s/frame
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

# --------------------------------------------------------------- story beats (V2)
# All timings come from word-level timestamps of the voiceover (Whisper + pause check):
# Eighty 0.0 | And they cut 2.36 | Impossible 4.28 | Hit stone 5.28 | Every single time 7.74
# Yet the Great Pyramid 9.36 | million 11.62 | stacked 12.62 | for twenty years 14.66
# Here's what nobody 16.54 | Ancient Egyptian 18.34 | had zero teeth 20.06 | because 21.16
# cut the stone 22.72 | They poured 23.88 | and quartz 26.25 | Every stroke 28.36 | grain by grain 30.86
# The massive blocks 32.02 | smashed 32.88 | balls 34.38 | harder stone 35.2 | Copper was 36.74
# The real blade 38.04 | was the desert 38.8-40.1
def F(t):          # seconds -> frame
    return int(round(t * 30)) + 1

STRIKE_PERIOD = 16
STRIKE_FRAMES = list(range(16, 257, 16))          # mallet impacts (shots C-G)
BENDS = [(208, 16), (256, 30)]                     # "copper loses" / "every single time"

BLOCK_POS = (0.0, 0.0)
BLOCK_SIZE = (3.0, 7.0, 3.0)
BLOCK_LIFT = 0.30
CHISEL_TIP = (-0.05, -3.5, 1.05)
CHISEL_ANGLE_DEG = 35
CHISEL_LEN = 0.42

SAW_POS = (-5.0, -12.0)
SAW_LOWER = 640            # blade drops into the groove on "because copper never..."
STROKE = 12
SAND_POUR = (722, 780)     # "They poured quartz sand under the blade"
SAND_SHOT = (716, 786)     # the pourer is only on set for this shot
POUND_POS = (7.5, -0.5)
POUND_HITS = [987, 1035, 1069]                     # smashed / balls / harder stone
STACK_POS = (24.0, 80.0)
STACK_RANGE = (300, 492)
COUNTER = None
COUNTER_OBJ = "OVC"

SPHINX_POS = (-42.0, 150.0)
SPHINX_ROT = 12.0
PHARAOHS = [dict(pos=(14.0, 72.0), facing=125, dais=1.2, crown="nemes"),
            dict(pos=(-5.5, 3.5), facing=90, dais=0.8, crown="pschent")]
# walking crowd lanes: (start, end, count)
CROWD_LANES = [((8.6, 24.0), (8.6, 74.0), 5), ((1.8, 74.0), (1.8, 26.0), 5),
               ((-14.0, -21.0), (30.0, -21.0), 4), ((30.0, -27.0), (-14.0, -27.0), 4)]

# --------------------------------------------------------------- shots
# keys: (frame, camera_xyz, look_at_xyz). whip_in/whip_out keys are linear (cut on motion).
SAW = (-5.0, -12.0, 1.12)
SHOTS = [
    dict(name="A_hook_low", start=1, end=36, lens=16,
         keys=[(1, (-3.15, -7.0, 0.22), (-0.5, -1.5, 3.7)), (36, (-2.8, -6.2, 0.32), (-0.45, -1.5, 3.4))]),
    dict(name="B_block_orbit", start=37, end=70, lens=20,
         keys=[(37, (-4.6, -6.6, 5.0), (0.0, -1.5, 2.6)), (70, (-1.2, -7.6, 5.6), (0.2, -1.5, 2.6))]),
    dict(name="C_strike_close", start=71, end=103, lens=34,
         keys=[(75, (-2.30, -3.80, 1.80), (-0.05, -4.10, 1.25)), (103, (-2.12, -3.76, 1.68), (-0.05, -4.08, 1.22))],
         whip_in=[(71, (-2.30, -3.80, 1.80), (-0.4, -7.0, 1.5))], settle=75, shake=True),
    dict(name="D_copper_macro", start=104, end=128, lens=40,
         keys=[(104, (-0.95, -3.72, 0.80), (-0.05, -3.55, 1.10)), (128, (-0.85, -3.66, 0.86), (-0.05, -3.55, 1.10))],
         shake=True),
    dict(name="E_impossible", start=129, end=158, lens=30,
         keys=[(129, (-0.4, -5.2, 2.4), (0.5, -2.4, 4.6)), (158, (-0.25, -4.95, 2.55), (0.5, -2.4, 4.6))]),
    dict(name="F_strike_profile", start=159, end=232, lens=30,
         keys=[(159, (-3.0, -4.6, 1.45), (-0.1, -4.0, 1.2)), (232, (-2.7, -4.35, 1.40), (-0.1, -4.0, 1.2))],
         shake=True),
    dict(name="G_bent_tip", start=233, end=280, lens=38,
         keys=[(233, (-0.15, -3.95, 0.62), (-0.05, -3.52, 1.07)), (280, (0.05, -3.92, 0.66), (-0.05, -3.52, 1.07))],
         shake=True),
    dict(name="H_site_sweep", start=281, end=347, lens=20,
         keys=[(285, (-3.2, -9.5, 3.2), (-2.0, 40.0, 6.0)), (347, (-12.0, -22.0, 21.0), (-14.0, 140.0, 12.0))],
         whip_in=[(281, (-3.2, -9.5, 3.2), (8.0, 0.0, 2.0))], settle=285),
    dict(name="I_stack_close", start=348, end=377, lens=24,
         keys=[(348, (16.5, 66.0, 4.2), (24.0, 80.0, 3.0)), (377, (19.0, 64.5, 4.6), (24.0, 80.0, 3.2))]),
    dict(name="J_stack_low", start=378, end=437, lens=18,
         keys=[(378, (21.0, 70.6, 0.6), (24.0, 80.0, 4.0)), (437, (27.2, 70.9, 0.8), (24.0, 80.0, 4.2))]),
    dict(name="K_pharaoh", start=438, end=496, lens=22,
         keys=[(438, (11.4, 70.3, 3.3), (24.0, 80.0, 3.5)), (496, (12.1, 70.9, 3.0), (24.0, 82.0, 4.5))]),
    dict(name="L_crowd_whip", start=497, end=550, lens=22,
         keys=[(501, (-14.0, -24.0, 2.2), SAW), (550, (-8.0, -15.8, 1.6), SAW)],
         whip_in=[(497, (-14.0, -24.0, 2.2), (6.0, -20.0, 2.0))], settle=501),
    dict(name="M_saw_track", start=551, end=601, lens=24,
         keys=[(551, (-5.9, -14.2, 1.9), (-5.3, -12.0, 1.45)), (601, (-4.1, -14.2, 1.9), (-4.7, -12.0, 1.45))]),
    dict(name="N_zero_teeth", start=602, end=634, lens=32,
         keys=[(602, (-5.25, -13.05, 1.22), (-5.0, -12.0, 1.55)), (634, (-5.1, -12.9, 1.24), (-5.0, -12.0, 1.55))]),
    dict(name="O_no_bite", start=635, end=679, lens=28,
         keys=[(635, (-3.6, -13.95, 2.15), SAW), (679, (-3.9, -13.6, 1.95), SAW)]),
    dict(name="P_polished_stone", start=680, end=715, lens=32,
         keys=[(680, (-4.6, -12.75, 2.3), (-4.9, -12.0, 1.15)), (715, (-4.75, -12.6, 2.1), (-4.9, -12.0, 1.15))]),
    dict(name="Q_sand_pour", start=716, end=786, lens=28,
         keys=[(716, (-5.6, -13.7, 3.4), (-4.95, -11.9, 1.25)), (786, (-5.3, -13.05, 2.5), (-4.95, -11.9, 1.25))]),
    dict(name="R_quartz_macro", start=787, end=841, lens=38,
         keys=[(787, (-4.3, -13.05, 1.7), (-4.9, -11.95, 1.15)), (841, (-4.6, -13.15, 1.62), (-4.95, -11.95, 1.15))]),
    dict(name="S_strokes", start=842, end=912, lens=30,
         keys=[(842, (-5.0, -13.85, 2.05), SAW), (912, (-5.0, -13.45, 1.88), SAW)], rhythm=0.07),
    dict(name="T_grain_close", start=913, end=961, lens=40,
         keys=[(913, (-4.6, -12.55, 1.32), (-4.25, -12.0, 1.12)), (961, (-4.7, -12.5, 1.28), (-4.25, -12.0, 1.12))]),
    dict(name="U_pound_reveal", start=962, end=1001, lens=24,
         keys=[(966, (8.6, 1.95, 2.45), (7.45, -1.5, 1.6)), (1001, (8.35, 1.6, 2.3), (7.45, -1.45, 1.55))],
         whip_in=[(962, (8.6, 1.95, 2.45), (2.0, 0.0, 1.6))], settle=966, shake=True),
    dict(name="V_pound_side", start=1002, end=1040, lens=30,
         keys=[(1002, (10.1, -1.3, 1.4), (7.45, -0.9, 1.45)), (1040, (9.9, -1.15, 1.3), (7.45, -0.9, 1.45))],
         shake=True),
    dict(name="W_pound_low", start=1041, end=1101, lens=22,
         keys=[(1041, (5.6, -0.2, 0.6), (7.45, -1.3, 1.7)), (1101, (5.75, -0.45, 0.65), (7.45, -1.3, 1.6))],
         shake=True),
    dict(name="X_handle", start=1102, end=1140, lens=32,
         keys=[(1102, (-5.55, -13.25, 1.78), (-6.25, -12.0, 1.35)), (1140, (-5.7, -13.0, 1.65), (-6.2, -12.0, 1.3))]),
    dict(name="Y_desert_reveal", start=1141, end=1204, lens=22,
         keys=[(1141, (-6.0, -13.8, 1.7), SAW), (1180, (-16.0, -32.0, 18.0), (-6.0, 60.0, 6.0)),
               (1204, (-19.0, -37.0, 23.0), (-10.0, 130.0, 10.0))]),
]
SHAKE_FRAMES = STRIKE_FRAMES + POUND_HITS
# whooshes go only on cuts that move to a new place with a fast camera move
WHOOSH_FRAMES = [71, 281, 497, 962]

# --------------------------------------------------------------- overlays
OVERLAYS = []        # V2: no text in the 3D render - captions are burned in at the bottom afterwards
FONT_CANDIDATES = [os.path.join(ROOT, "assets", "fonts", "Poppins-Bold.ttf")]
