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

# --------------------------------------------------------------- story beats
# Voiceover line starts (frames @30fps, measured from the audio's pauses):
# 1 Eighty tons..1  2 Impossible..129  3 Yet the Great Pyramid..281  4 Here's what..497
# 5 Ancient Egyptian..550 (zero teeth 648)  6 Because copper..718  7 They poured..788
# (quartz is harder 851)  8 Every stroke..918 (grain by grain 962)  9 The massive..996
# 10 Copper was just the handle..1094 (The real blade 1142, was the desert 1174)
STRIKE_PERIOD = 16
STRIKE_FRAMES = list(range(10, 267, 16))          # mallet impacts (shots 1-4)
BENDS = [(202, 16), (250, 30)]                     # copper tip bends a bit more each time

BLOCK_POS = (0.0, 0.0)
BLOCK_SIZE = (3.0, 7.0, 3.0)
BLOCK_LIFT = 0.30
CHISEL_TIP = (-0.05, -3.5, 1.05)
CHISEL_ANGLE_DEG = 35
CHISEL_LEN = 0.42

SAW_POS = (-5.0, -12.0)
SAW_LOWER = 712            # blade drops into the groove just before "Because copper..."
STROKE = 12                # frames per saw stroke
SAND_POUR = (792, 846)
POUND_POS = (7.5, -0.5)
POUND_HITS = [1033, 1061, 1086]
STACK_POS = (24.0, 80.0)
STACK_RANGE = (290, 488)
COUNTER = (290, 380, 2300000)
COUNTER_OBJ = "OVC"

# --------------------------------------------------------------- shots
# keys: (frame, camera_xyz, look_at_xyz). whip keys are linear (cut on motion).
# shake: impact frames that kick the camera.
SAW = (-5.0, -12.0, 1.12)
SHOTS = [
    dict(name="S01_hook_low_push", start=1, end=66, lens=16,
         keys=[(1, (-3.15, -7.0, 0.22), (-0.5, -1.5, 3.7)), (60, (-2.55, -5.6, 0.40), (-0.4, -1.5, 3.2))],
         whip_out=[(66, (-2.5, -5.5, 0.42), (8.0, -4.5, 2.2))]),
    dict(name="S02_strike_close", start=67, end=128, lens=34,
         keys=[(67, (-2.30, -3.80, 1.80), (-0.05, -4.10, 1.25)), (128, (-1.95, -3.72, 1.55), (-0.05, -4.05, 1.20))],
         whip_in=[(67, (-2.30, -3.80, 1.80), (-0.4, -7.0, 1.5))], settle=71, shake=True),
    dict(name="S03_impossible_ots", start=129, end=196, lens=30,
         keys=[(129, (1.05, -5.05, 1.85), (-0.05, -3.55, 1.10)), (196, (0.7, -4.55, 1.6), (-0.05, -3.55, 1.08))],
         shake=True),
    dict(name="S04_copper_loses_macro", start=197, end=280, lens=42,
         keys=[(197, (0.50, -3.88, 0.92), (-0.05, -3.52, 1.07)), (280, (0.22, -4.02, 0.86), (-0.05, -3.52, 1.07))],
         shake=True),
    dict(name="S05_site_sweep", start=281, end=400, lens=20,
         keys=[(281, (-3.2, -9.5, 3.2), (1.0, 6.0, 3.0)), (400, (-12.0, -22.0, 21.0), (14.0, 62.0, 6.0))]),
    dict(name="S06_stack_timelapse", start=401, end=496, lens=24,
         keys=[(401, (16.5, 66.0, 4.2), (24.0, 80.0, 3.0)), (496, (31.0, 67.0, 6.5), (24.0, 80.0, 3.6))]),
    dict(name="S07_nobody_shows", start=497, end=549, lens=24,
         keys=[(503, (-8.6, -16.6, 1.7), SAW), (549, (-7.4, -14.6, 1.55), SAW)],
         whip_in=[(497, (-16.0, -26.0, 4.0), (6.0, -4.0, 2.0))], settle=503),
    dict(name="S08_saw_track", start=550, end=647, lens=30,
         keys=[(550, (-5.75, -13.45, 1.78), (-5.45, -12.0, 1.5)), (647, (-4.3, -13.45, 1.78), (-4.6, -12.0, 1.5))]),
    dict(name="S09_zero_teeth", start=648, end=717, lens=32,
         keys=[(648, (-5.25, -13.05, 1.22), (-5.0, -12.0, 1.55)), (700, (-5.1, -12.9, 1.24), (-5.0, -12.0, 1.55)),
               (717, (-5.1, -12.9, 1.3), (-5.0, -12.0, 1.3))]),
    dict(name="S10_never_cut", start=718, end=787, lens=28,
         keys=[(718, (-3.55, -13.95, 2.15), SAW), (787, (-3.9, -13.6, 1.95), SAW)]),
    dict(name="S11_sand_pour_dive", start=788, end=850, lens=28,
         keys=[(788, (-5.6, -13.7, 3.4), (-4.95, -11.9, 1.25)), (850, (-5.3, -13.05, 2.5), (-4.95, -11.9, 1.25))]),
    dict(name="S12_quartz_macro", start=851, end=917, lens=38,
         keys=[(851, (-4.3, -13.05, 1.7), (-4.9, -11.95, 1.15)), (917, (-4.6, -13.15, 1.62), (-4.95, -11.95, 1.15))]),
    dict(name="S13_grain_by_grain", start=918, end=995, lens=30,
         keys=[(918, (-5.0, -13.85, 2.05), SAW), (995, (-5.0, -13.45, 1.88), SAW)], rhythm=0.07),
    dict(name="S14_pound_reveal", start=996, end=1040, lens=24,
         keys=[(1001, (8.6, 1.95, 2.45), (7.45, -1.5, 1.6)), (1040, (8.35, 1.6, 2.3), (7.45, -1.45, 1.55))],
         whip_in=[(996, (8.6, 1.95, 2.45), (2.0, 0.0, 1.6))], settle=1001, shake=True),
    dict(name="S15_pound_impact", start=1041, end=1093, lens=30,
         keys=[(1041, (10.1, -1.3, 1.4), (7.45, -0.9, 1.45)), (1093, (9.9, -1.15, 1.3), (7.45, -0.9, 1.45))],
         shake=True),
    dict(name="S16_handle", start=1094, end=1141, lens=32,
         keys=[(1094, (-5.55, -13.25, 1.78), (-6.25, -12.0, 1.35)), (1141, (-5.7, -13.0, 1.65), (-6.2, -12.0, 1.3))]),
    dict(name="S17_desert_reveal", start=1142, end=1204, lens=22,
         keys=[(1142, (-6.0, -13.8, 1.7), SAW), (1180, (-16.0, -32.0, 18.0), (2.0, 30.0, 4.0)),
               (1204, (-19.0, -37.0, 23.0), (4.0, 50.0, 6.0))]),
]
SHAKE_FRAMES = STRIKE_FRAMES + POUND_HITS

# --------------------------------------------------------------- overlays
# pos = (x, y) screen units: x -0.56..0.56, y -1..1 (top = 1). Keep total width < 1.0.
OVERLAYS = [
    dict(shot="S01_hook_low_push", frame=1, pos=(0.0, 0.64), size=0.20, anim="pop",
         words=[("80", "#FFD23F"), ("TONS", "#FFFFFF")]),
    dict(shot="S01_hook_low_push", frame=10, pos=(0.0, 0.49), size=0.085, anim="pop",
         words=[("OF SOLID GRANITE", "#FFFFFF")]),
    dict(shot="S02_strike_close", frame=86, pos=(0.0, 0.70), size=0.11, anim="pop",
         words=[("SOFT", "#FFFFFF"), ("COPPER?", "#FF8A3D")]),
    dict(shot="S03_impossible_ots", frame=130, pos=(0.0, 0.62), size=0.14, anim="slam",
         words=[("IMPOSSIBLE", "#FFFFFF")]),
    dict(shot="S04_copper_loses_macro", frame=233, pos=(0.0, 0.64), size=0.09, anim="pop",
         words=[("EVERY.", "#FFFFFF"), ("SINGLE.", "#FFFFFF"), ("TIME.", "#FF5A4B")]),
    dict(shot="S05_site_sweep", frame=290, pos=(0.0, 0.66), size=0.16, anim="pop", name="OVC",
         words=[("0", "#FFD23F")]),
    dict(shot="S05_site_sweep", frame=300, pos=(0.0, 0.52), size=0.085, anim="pop",
         words=[("BLOCKS", "#FFFFFF")]),
    dict(shot="S06_stack_timelapse", frame=405, pos=(0.0, 0.66), size=0.085, anim="pop",
         words=[("1", "#FFD23F"), ("EVERY FEW MINUTES", "#FFFFFF")]),
    dict(shot="S06_stack_timelapse", frame=458, pos=(0.0, 0.52), size=0.13, anim="slam",
         words=[("20", "#FFD23F"), ("YEARS", "#FFFFFF")]),
    dict(shot="S09_zero_teeth", frame=650, pos=(0.0, 0.62), size=0.13, anim="slam",
         words=[("ZERO", "#FF8A3D"), ("TEETH", "#FFFFFF")]),
    dict(shot="S10_never_cut", frame=724, pos=(0.0, 0.64), size=0.10, anim="pop",
         words=[("COPPER", "#FF8A3D"), ("NEVER CUT", "#FFFFFF")]),
    dict(shot="S12_quartz_macro", frame=853, pos=(0.0, 0.64), size=0.12, anim="slam",
         words=[("QUARTZ", "#BFF3FF"), (">", "#FFD23F"), ("GRANITE", "#D9C9C4")]),
    dict(shot="S13_grain_by_grain", frame=962, pos=(0.0, 0.64), size=0.10, anim="pop",
         words=[("GRAIN", "#FFD23F"), ("BY", "#FFFFFF"), ("GRAIN", "#FFD23F")]),
    dict(shot="S15_pound_impact", frame=1050, pos=(0.0, 0.66), size=0.095, anim="pop",
         words=[("EVEN", "#FFFFFF"), ("HARDER STONE", "#FFD23F")]),
    dict(shot="S16_handle", frame=1096, pos=(0.0, 0.64), size=0.095, anim="pop",
         words=[("JUST", "#FFFFFF"), ("THE HANDLE", "#FF8A3D")]),
    dict(shot="S17_desert_reveal", frame=1143, pos=(0.0, 0.66), size=0.10, anim="pop",
         words=[("THE REAL BLADE", "#FFFFFF")]),
    dict(shot="S17_desert_reveal", frame=1175, pos=(0.0, 0.50), size=0.15, anim="slam",
         words=[("THE", "#FFFFFF"), ("DESERT", "#FFD23F")]),
]
FONT_CANDIDATES = [
    os.path.join(ROOT, "assets", "fonts", "Poppins-Bold.ttf"),
    "C:/Windows/Fonts/impact.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]
