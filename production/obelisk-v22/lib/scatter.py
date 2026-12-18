"""Dense ground dressing (V2.4): no bare quarry floor, test-yard ground or desert plain.
Layered foreground / mid-ground props: chips, rock clusters, skids & levers, rope coils, baskets, crates, tools,
spare pounders, scrub and cacti. Everything sits on the ground so it picks up contact shadows."""
import math, random
from mathutils import Vector
import config as C
from .util import mat, box, sphere, cyl, coll


def _mats():
    return dict(
        chip=mat("Chip", "#B98E82", var=0.25, scale=6),
        dark=mat("ChipDark", "#6E524C", var=0.2, scale=6),
        rock=mat("RockClus", "#A9826C", var=0.25, scale=4, ramp=[(0.3, "#7E5C48"), (0.8, "#CDA488")]),
        wood=mat("Skid", "#8A5A34", var=0.2, scale=9, ramp=[(0.3, "#6A4226"), (0.8, "#A87244")]),
        rope=mat("Rope", "#C9A46A", var=0.15, scale=20, ramp=[(0.3, "#9C7A48"), (0.8, "#E0C08A")]),
        reed=mat("Basket", "#C59A55", var=0.2, scale=14, ramp=[(0.3, "#8E6A34"), (0.8, "#DDB775")]),
        dol=mat("Dolerite", "#3B3A42", var=0.15, scale=8, ramp=[(0.3, "#26252B"), (0.8, "#55535E")]),
        scrub=mat("Scrub", "#7A8640", var=0.2, scale=5, ramp=[(0.3, "#56622C"), (0.8, "#98A452")]),
        cac=mat("Cactus", "#4E7A3A", var=0.15, scale=8, ramp=[(0.3, "#3A5F2C"), (0.8, "#6E9A48")]),
        cloth=mat("CrateCloth", "#B5522E", var=0.1, scale=6),
        copper=mat("CopperTool", "#C46A32", rough=0.35, metal=0.6),
    )


def _rock_cluster(n, x, y, z, m, c, R, big=1.0):
    for k in range(R.randint(3, 6)):
        r = R.uniform(0.15, 0.55) * big
        sphere(f"RC{n}_{k}", (r, r * R.uniform(0.7, 1), r * R.uniform(0.45, 0.7)),
               (x + R.uniform(-0.7, 0.7) * big, y + R.uniform(-0.7, 0.7) * big, z + r * 0.25), m["rock"],
               rot=(0, 0, R.uniform(0, 360)), coll_=c, seg=7, rings=5, outline=0.02)


def _chips(tag, x0, x1, y0, y1, z, n, m, c, R):
    for k in range(n):
        s = R.uniform(0.04, 0.13)
        box(f"{tag}Chip{k}", (s, s * R.uniform(0.6, 1.2), s * 0.5), (R.uniform(x0, x1), R.uniform(y0, y1), z + s * 0.2),
            m["chip"] if k % 3 else m["dark"], rot=(R.uniform(-20, 20), R.uniform(-20, 20), R.uniform(0, 360)), coll_=c)


def _prop(kind, n, x, y, z, m, c, R):
    rz = R.uniform(0, 360)
    if kind == "skid":
        box(f"Skid{n}", (0.25, R.uniform(2.2, 3.6), 0.22), (x, y, z + 0.11), m["wood"], rot=(0, 0, rz), outline=0.02, coll_=c)
    elif kind == "lever":
        L = R.uniform(2.5, 3.5)
        cyl(f"Lever{n}", 0.07, 0.06, L, (x, y, z + 0.08), m["wood"], rot=(90, 0, rz), outline=0.015, coll_=c, seg=8)
    elif kind == "rope":
        for j in range(3):
            cyl(f"Rope{n}_{j}", 0.42 - j * 0.09, 0.42 - j * 0.09, 0.07, (x, y, z + 0.035 + j * 0.07), m["rope"],
                outline=0.015, coll_=c, seg=16)
    elif kind == "basket":
        cyl(f"Bask{n}", 0.32, 0.24, 0.38, (x, y, z + 0.19), m["reed"], outline=0.02, coll_=c, seg=14)
        for j in range(R.randint(1, 3)):
            sphere(f"BaskChip{n}_{j}", (0.08, 0.07, 0.05), (x + R.uniform(-.12, .12), y + R.uniform(-.12, .12), z + 0.4),
                   m["chip"], coll_=c, seg=6, rings=4)
    elif kind == "crate":
        s = R.uniform(0.5, 0.8)
        box(f"Crate{n}", (s, s, s * 0.8), (x, y, z + s * 0.4), m["wood"], rot=(0, 0, rz), bevel=0.03, outline=0.02, coll_=c)
        box(f"CrateCloth{n}", (s * 0.9, s * 0.5, 0.03), (x, y, z + s * 0.8 + 0.015), m["cloth"], rot=(0, 0, rz), coll_=c)
    elif kind == "pounder":
        for j in range(R.randint(1, 3)):
            r = R.uniform(0.14, 0.22)
            sphere(f"Pound{n}_{j}", (r, r, r * 0.9), (x + j * 0.35, y + R.uniform(-.2, .2), z + r * 0.85), m["dol"],
                   coll_=c, seg=10, rings=7, outline=0.02)
    elif kind == "tools":
        for j in range(3):
            cyl(f"Chisel{n}_{j}", 0.025, 0.02, 0.3, (x + j * 0.09, y, z + 0.03), m["copper"], rot=(90, 0, rz + j * 8),
                coll_=c, seg=6)
    elif kind == "scrub":
        r = R.uniform(0.3, 0.6)
        sphere(f"PScrub{n}", (r, r, r * 0.6), (x, y, z + r * 0.3), m["scrub"], coll_=c, seg=9, rings=5, outline=0.02)


def dress_quarry():
    """Plateau rims, trench floor and the quarry edge."""
    R = random.Random(24); m = _mats(); c = coll("Dress_Quarry")
    Z = C.PLATEAU_Z
    lanes = (10.5, 16.0)
    kinds = ["skid", "lever", "rope", "basket", "basket", "crate", "pounder", "pounder", "tools", "scrub"]
    n = 0
    for side in (-1, 1):
        _chips(f"Rim{side}", side * 3.6, side * 9.0, -34, 34, Z, 260, m, c, R)
        _chips(f"Fl{side}", side * 2.15, side * 2.85, -21, 21, 0.4, 90, m, c, R)   # trench floor debris
        for k in range(70):
            x = side * R.uniform(4.3, 25.0); y = R.uniform(-35, 35)
            if any(abs(abs(x) - L) < 1.0 for L in lanes): continue
            if abs(abs(x) - 6.5) < 0.9 and k % 2: continue     # leave the shade posts clear
            _prop(kinds[k % len(kinds)], n, x, y, Z, m, c, R); n += 1
        for k in range(18):
            x = side * R.uniform(5, 25); y = R.uniform(-35, 35)
            _rock_cluster(n, x, y, Z, m, c, R); n += 1
    for k in range(10):          # a few pounders and chips on the trench floor itself
        side = (-1, 1)[k % 2]
        _prop("pounder", n, side * 2.45, R.uniform(-20, 20), 0.4, m, c, R); n += 1


def dress_desert():
    """Mid-ground around the quarry: cacti, scrub and boulder clusters out to ~130 m."""
    R = random.Random(31); m = _mats(); c = coll("Dress_Desert")
    n = 0
    while n < 220:
        a = R.uniform(0, 6.283); d = R.uniform(29, 130)
        x, y = math.cos(a) * d, math.sin(a) * d
        if x > 34 and abs(y) < 45: continue          # village
        if abs(x) < 19 and abs(y) > 37 and abs(y) < 70: continue   # walker lanes near the plateau ends
        k = n % 4
        if k == 0:
            h = R.uniform(1.4, 2.8)
            cyl(f"DCac{n}", 0.28, 0.24, h, (x, y, h / 2), m["cac"], outline=0.03, coll_=c, seg=10)
            for s in (-1, 1):
                if R.random() < 0.7:
                    z = R.uniform(0.6, 1.2)
                    cyl(f"DCacA{n}{s}", 0.15, 0.13, 0.5, (x + s * 0.42, y, z), m["cac"], rot=(0, 90, 0), outline=0.02, coll_=c, seg=8)
                    cyl(f"DCacU{n}{s}", 0.14, 0.12, 0.7, (x + s * 0.65, y, z + 0.33), m["cac"], outline=0.02, coll_=c, seg=8)
        elif k == 1:
            for j in range(R.randint(2, 4)):
                r = R.uniform(0.4, 1.0)
                sphere(f"DScrub{n}_{j}", (r, r, r * 0.6), (x + R.uniform(-1, 1), y + R.uniform(-1, 1), r * 0.3), m["scrub"],
                       coll_=c, seg=9, rings=5, outline=0.03)
        else:
            _rock_cluster(f"D{n}", x, y, 0.0, m, c, R, big=R.uniform(1.2, 2.6))
        n += 1


def dress_yard():
    """Researcher test yard: rocks, spare stone, crates, rope, tools, scrub and cacti around the canopy."""
    R = random.Random(7); m = _mats(); c = coll("Dress_Yard")
    tx, ty = C.T
    kinds = ["crate", "rope", "basket", "tools", "skid", "scrub", "pounder"]
    _chips("Yard", tx - 1.6, tx + 1.6, ty - 1.4, ty + 1.4, 0.0, 80, m, c, R)
    n = 0
    for k in range(60):
        a = R.uniform(0, 6.283); d = R.uniform(3.2, 16)
        x, y = tx + math.cos(a) * d, ty + math.sin(a) * d
        _prop(kinds[k % len(kinds)], f"Y{n}", x, y, 0.0, m, c, R); n += 1
    for k in range(25):
        a = R.uniform(0, 6.283); d = R.uniform(6, 30)
        _rock_cluster(f"Y{n}", tx + math.cos(a) * d, ty + math.sin(a) * d, 0.0, m, c, R, big=R.uniform(0.8, 1.6)); n += 1
    for k in range(14):
        a = R.uniform(0, 6.283); d = R.uniform(9, 28); h = R.uniform(1.2, 2.4)
        x, y = tx + math.cos(a) * d, ty + math.sin(a) * d
        cyl(f"YCac{k}", 0.25, 0.22, h, (x, y, h / 2), m["cac"], outline=0.03, coll_=c, seg=10)
