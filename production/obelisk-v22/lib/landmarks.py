"""V2 world life: the Sphinx, pharaohs on daises with fan bearers, a walking crowd and swaying banners."""
import bpy, math, random
from mathutils import Vector
import config as C
from .util import mat, stone_mat, box, sphere, cyl, between, empty, coll, key
from .characters import Worker

R = random.Random(41)
OF = C.OUTLINE["far"]

def sphinx():
    c = coll("Landmark_Sphinx")
    stone = stone_mat("SphinxStone", [(0.2, "#B88A55"), (0.45, "#D7AE76"), (0.7, "#E9C893"), (0.9, "#F3DBAE")],
                      wave=dict(scale=0.25, axis="Z", dist=6), cracks=0.25, violet=0.5, rim=0.14)
    nem = stone_mat("SphinxNemes", [(0.45, "#B98C58"), (0.55, "#E3BF86")], wave=dict(scale=0.55, axis="Z", dist=0.2),
                    violet=0.5, rim=0.14)
    dark = mat("SphinxShadow", "#5A3F27", var=0.0)
    x, y = C.SPHINX_POS
    root = empty("Sphinx", (x, y, 0), coll_=c, rot=(0, 0, C.SPHINX_ROT))
    o = 0.4
    box("SphinxPlinth", (22, 70, 1.6), (0, 4, 0.8), stone, parent=root, bevel=0.5, outline=o, coll_=c)
    box("SphinxBody", (13, 44, 10), (0, 8, 6.6), stone, parent=root, bevel=2.2, outline=o, coll_=c)
    sphere("SphinxHaunch", (7.5, 11, 7.5), (0, 27, 6.8), stone, parent=root, outline=o, coll_=c)
    box("SphinxChest", (11, 9, 15), (0, -13, 9.5), stone, parent=root, bevel=2.0, outline=o, coll_=c)
    for s in (-1, 1):
        box(f"SphinxPaw{s}", (4.2, 19, 3.4), (s * 3.8, -22, 3.3), stone, parent=root, bevel=1.0, outline=o, coll_=c)
        box(f"SphinxToes{s}", (4.0, 1.2, 1.4), (s * 3.8, -31.2, 2.3), dark, parent=root, bevel=0.3, coll_=c)
    # head with nemes headdress, lappets and a weathered face
    cyl("SphinxNemesTop", 8.6, 5.2, 9.5, (0, -15.5, 21.5), nem, parent=root, seg=4, rot=(0, 0, 45), smooth=False,
        outline=o, coll_=c, squash=0.85)
    for s in (-1, 1):
        box(f"SphinxLappet{s}", (2.6, 2.4, 10), (s * 5.2, -19.0, 14.5), nem, parent=root, bevel=0.6, outline=o, coll_=c)
    box("SphinxFace", (6.2, 4.6, 7.8), (0, -19.6, 19.0), stone, parent=root, bevel=1.2, outline=o, coll_=c)
    for s in (-1, 1):
        box(f"SphinxEye{s}", (1.4, 0.4, 0.55), (s * 1.5, -21.95, 20.6), dark, parent=root, bevel=0.15, coll_=c)
        box(f"SphinxBrow{s}", (1.7, 0.5, 0.35), (s * 1.5, -21.95, 21.5), dark, parent=root, coll_=c)
    box("SphinxNose", (1.1, 1.0, 1.7), (0, -22.2, 19.3), stone, parent=root, bevel=0.3, coll_=c)
    box("SphinxMouth", (2.2, 0.4, 0.3), (0, -21.95, 17.4), dark, parent=root, coll_=c)
    cyl("SphinxUraeus", 0.5, 0.3, 2.2, (0, -21.7, 25.0), stone, parent=root, coll_=c)
    between("SphinxTail", (6.6, 30, 2.2), (6.9, 6, 2.0), 0.6, stone, coll_=c, parent=root, outline=o)
    # small scaffold + workers restoring the paws (scale + life)
    wood = mat("Wood", C.PAL["wood"])
    for k in range(4):
        between(f"SphinxScaf{k}", (-9 + k * 1.6, -26, 0), (-9 + k * 1.6, -26, 6), 0.15, wood, coll_=c, parent=root)

def _pharaoh(i, spec):
    c = coll("Pharaohs")
    x, y = spec["pos"]; h = spec["dais"]
    lime = bpy.data.materials.get("LimeBlock")
    box(f"Dais{i}", (3.2, 3.2, h), (x, y, h / 2), lime, bevel=0.06, outline=C.OUTLINE["prop"], coll_=c)
    box(f"DaisStep{i}", (3.2, 1.0, h / 2), (x, y - 2.1, h / 4), lime, bevel=0.04, outline=C.OUTLINE["prop"], coll_=c,
        rot=(0, 0, 0))
    rug = mat("RoyalRug", "#B8312A", wave=dict(scale=3, axis="X", dist=0), ramp=[(0.49, "#B8312A"), (0.51, "#E8B23A")])
    box(f"DaisRug{i}", (2.4, 2.4, 0.03), (x, y, h + 0.015), rug, coll_=c)
    p = Worker(f"Pharaoh{i}", (x, y, h), facing_deg=spec["facing"], skin=3 + i, kilt="#F8F2E4", gear=spec["crown"],
               brows="skeptic", mouth="flat", width=1.1, extras=("bracelet",), c=c)
    p.legs(1, l=-4, r=4, kl=3, kr=3)
    gold = mat("RoyalGold", "#E8B23A")
    # crook held across the chest, other arm on the hip
    crook = cyl(f"Crook{i}", 0.025, 0.025, 0.7, (0, 0, -0.62), gold, parent=p.el["R"], coll_=c, outline=0.006)
    p.arm_rest("R", 1, fwd_deg=-55, out_deg=-25, bend_deg=-95)
    p.arm_rest("L", 1, fwd_deg=-10, out_deg=35, bend_deg=-95)
    p.idle(1, C.FRAME_END, period=56)
    for f in range(1, C.FRAME_END + 1, 70):     # slow, regal gestures
        p.arm_rest("L", f + 35, fwd_deg=-50, out_deg=30, bend_deg=-40)
        p.arm_rest("L", f + 70, fwd_deg=-10, out_deg=35, bend_deg=-95)
    # two fan bearers with ostrich-feather fans
    fan = mat("FanFeather", "#F6F1E6", var=0.1, scale=8)
    for s in (-1, 1):
        a = math.radians(spec["facing"])
        off = Vector((math.cos(a), math.sin(a), 0)) * 2.3 * s
        fb = Worker(f"FanBearer{i}{s}", (x + off.x, y + off.y - 0.3, 0), facing_deg=spec["facing"], skin=(i + s) % 6,
                    kilt="#EDE3CF", gear="cap", gear_col="#2A9D8F", brows="neutral", mouth="flat", c=c)
        pole_top = Vector((x + off.x * 0.7, y + off.y * 0.7 - 0.1, h + 2.6))
        base = Vector((x + off.x, y + off.y - 0.5, 0.9))
        between(f"FanPole{i}{s}", base, pole_top, 0.03, mat("Wood", C.PAL["wood"]), coll_=c)
        disc = cyl(f"Fan{i}{s}", 0.55, 0.55, 0.04, pole_top, fan, coll_=c, rot=(70, 0, spec["facing"]), outline=0.01)
        for f in range(1, C.FRAME_END + 1, 40):
            key(disc, "rotation_euler", f, (math.radians(70 + (8 if (f // 40) % 2 else -8)), 0, math.radians(spec["facing"])))
        bpy.context.view_layer.update()
        fb.ik("L", base + Vector((0, 0, 0.35)), 1, pole=(0.8, 0, -1))
        fb.ik("R", base + Vector((0, 0, 0.65)), 1, pole=(0.8, 0, -1))
        fb.idle(1, C.FRAME_END, period=44)
    # banners on either side of the dais
    for s in (-1, 1):
        a = math.radians(spec["facing"])
        bx, by = x + math.cos(a) * 3.5 * s, y + math.sin(a) * 3.5 * s
        banner(f"Banner{i}{s}", bx, by, 5.5, ("#B8312A", "#1F4FA0")[(i + (s > 0)) % 2], c)

def banner(name, x, y, h, col, c):
    wood = mat("Wood", C.PAL["wood"])
    cyl(f"{name}Pole", 0.07, 0.06, h, (x, y, h / 2), wood, coll_=c, outline=0.02)
    hinge = empty(f"{name}Hinge", (x, y, h - 0.2), coll_=c)
    cloth = mat(f"Banner{col}", col, wave=dict(scale=2.5, axis="Z", dist=0), ramp=[(0.47, col), (0.5, "#E8B23A"), (0.53, col)])
    box(f"{name}Cloth", (0.05, 0.9, 2.2), (0, 0.5, -1.1), cloth, parent=hinge, bevel=0.01, outline=0.012, coll_=c)
    ph = R.uniform(0, 30)
    for f in range(1, C.FRAME_END + 31, 30):
        key(hinge, "rotation_euler", f, (math.radians(6 if ((f + ph) // 30) % 2 else -6), 0, math.radians(R.uniform(-15, 15))))

def crowd():
    c = coll("Crowd")
    kilts = ["#F3EBDD", "#E8DCC4", "#DCC9A5", "#C9DDE8", "#F6F0E4"]
    gears = [("cap", "#F3EBDD"), ("hair", "#000000"), ("band", "#C8432F"), ("stripe", "#2E6FB5"),
             ("cap", "#F2B33D"), ("band", "#2A9D8F")]
    clay = mat("Clay", "#B5623A", var=0.12, scale=8)
    bsk = mat("Basket", "#C99B55", var=0.25, scale=40)
    n = 0
    for (a, b, count) in C.CROWD_LANES:
        A, B = Vector((*a, 0)), Vector((*b, 0))
        d = (B - A); L = d.length; dirn = d.normalized()
        facing = math.degrees(math.atan2(dirn.x, -dirn.y))
        walk_len = min(20.0, L * 0.45)
        for k in range(count):
            start = A + dirn * (k * (L - walk_len) / max(1, count - 1)) + Vector((R.uniform(-0.3, 0.3), 0, 0))
            g, gc = gears[n % len(gears)]
            w = Worker(f"Walker{n}", start, facing_deg=facing, skin=n % 6, kilt=kilts[n % 5], gear=g, gear_col=gc,
                       brows=("neutral", "raised", "angry")[n % 3], mouth=("flat", "open")[n % 2],
                       width=R.uniform(0.92, 1.15), c=c)
            key(w.root, "location", 1, start, "LINEAR")
            key(w.root, "location", C.FRAME_END, start + dirn * walk_len, "LINEAR")
            w.walk(1 + (n * 5) % 24, C.FRAME_END, period=28, stride=12, bob=0.025)
            load = n % 3
            if load == 0:      # basket on the head, one arm up
                cyl(f"Walker{n}Basket", 0.26, 0.32, 0.24, (0, 0, 0.4), bsk, parent=w.head, coll_=c, outline=0.01)
                w.arm_rest("L", 1, fwd_deg=-170, out_deg=15, bend_deg=-60)
                w.arm_rest("R", 1, fwd_deg=8, out_deg=8, bend_deg=-15)
            elif load == 1:    # water jar on the shoulder
                sphere(f"Walker{n}Jar", (0.17, 0.17, 0.22), (0.27, 0, 0.62), clay, parent=w.hips, coll_=c, outline=0.01)
                w.arm_rest("L", 1, fwd_deg=-150, out_deg=40, bend_deg=-120)
                w.arm_rest("R", 1, fwd_deg=10, out_deg=8, bend_deg=-15)
            else:              # arms swinging
                for i, f in enumerate(range(1, C.FRAME_END + 1, 14)):
                    sw = 18 if i % 2 else -18
                    w.arm_rest("L", f, fwd_deg=sw, out_deg=8, bend_deg=-20)
                    w.arm_rest("R", f, fwd_deg=-sw, out_deg=8, bend_deg=-20)
            n += 1
    # extra banners around the camp and site
    for i, (x, y, col) in enumerate(((12.0, -10.5, "#B8312A"), (-9.5, -21.5, "#1F4FA0"), (18.5, 8.0, "#2A9D8F"),
                                     (-3.0, 24.0, "#B8312A"), (12.5, 38.0, "#1F4FA0"))):
        banner(f"CampBanner{i}", x, y, 5.0, col, c)

def build():
    sphinx()
    for i, sp in enumerate(C.PHARAOHS):
        _pharaoh(i, sp)
    crowd()
