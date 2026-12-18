"""Chunky modular workers (big heads, clean faces, linen kilts) + pose / IK helpers.

Local axes: a character faces -Y, up +Z. Joints are empties:
root -> hips (torso lean) -> shoulder_L/R -> elbow_L/R (hand at forearm end)
root -> hip_L/R -> knee_L/R
"""
import bpy, math
from mathutils import Vector, Matrix, Quaternion
import config as C
from .util import mat, box, sphere, cyl, empty, coll, key, hexc

O = C.OUTLINE["char"]
UA, FA = 0.30, 0.33          # upper arm, forearm(+hand) lengths
TH, SH = 0.40, 0.38          # thigh, shin
HIP_Z = 0.82

SKINS = ["#8A5A3C", "#9C6644", "#7A4A2E", "#B07A52", "#6E4429", "#A56E47"]

def _m(name, col, **k):
    return mat(name, col, var=k.pop("var", 0.04), scale=k.pop("scale", 6), **k)

class Worker:
    def __init__(self, name, loc, facing_deg=0, skin=0, kilt="#F3EBDD", gear="cap", gear_col="#F3EBDD",
                 brows="neutral", mouth="flat", width=1.0, beard=False, extras=(), lean=0.0, c=None,
                 shirt=None, pants=None):
        self.name = name
        c = c or coll("Characters")
        self.c = c
        sk = _m(f"Skin{skin}", SKINS[skin % len(SKINS)], rough=0.6)
        skin_mat = sk
        skd = _m(f"SkinD{skin}", SKINS[(skin + 4) % len(SKINS)], rough=0.6)
        km = _m(f"Kilt{kilt}", kilt, rough=0.85)
        gm = _m(f"Gear{gear_col}", gear_col, rough=0.8) if gear != "stripe" else mat(
            f"Stripe{gear_col}", "#F3EBDD", wave=dict(scale=9.0, axis="Z", dist=0.0),
            ramp=[(0.49, gear_col), (0.51, "#F3EBDD")])
        ink = _m("FaceInk", "#1A120C", rough=0.5)
        white = _m("EyeWhite", "#FBF7F0", rough=0.3, spec=0.5)
        lip = _m("Mouth", "#4A1F16", rough=0.6)
        belt = _m("Belt", "#7A3B1E", rough=0.7)
        self.root = empty(f"{name}", loc, coll_=c, rot=(0, 0, facing_deg))
        self.hips = empty(f"{name}_hips", (0, 0, HIP_Z), self.root, c, rot=(lean, 0, 0))
        w = width
        # torso + kilt + belt
        top = _m(f"Shirt{shirt}", shirt, rough=0.85) if shirt else sk
        legm = _m(f"Pants{pants}", pants, rough=0.85, var=0.1, scale=20) if pants else sk
        self.top, self.legm = top, legm
        cyl(f"{name}_torso", 0.165 * w, 0.235 * w, 0.50, (0, 0, 0.27), top, parent=self.hips, outline=O,
            coll_=c, seg=24, squash=0.64)
        sphere(f"{name}_shoulders", (0.235 * w, 0.15, 0.085), (0, 0, 0.52), top, parent=self.hips, outline=O, coll_=c)
        for s_ in (-1, 1):
            sphere(f"{name}_pec{s_}", (0.095 * w, 0.05, 0.07), (s_ * 0.085 * w, -0.115, 0.40), top,
                   parent=self.hips, coll_=c)
        if pants:
            cyl(f"{name}_kilt", 0.205 * w, 0.2 * w, 0.2, (0, 0.0, -0.02), legm, parent=self.hips, outline=O,
                coll_=c, seg=24, squash=0.74)
        else:
          cyl(f"{name}_kilt", 0.25 * w, 0.19 * w, 0.27, (0, 0.0, -0.06), km, parent=self.hips, outline=O,
            coll_=c, seg=24, squash=0.78)
        if not pants:
          box(f"{name}_kiltflap", (0.14, 0.02, 0.25), (0.04, -0.19, -0.09), km, parent=self.hips, rot=(-10, 0, 4),
            coll_=c, bevel=0.01, outline=O * 0.6)
        cyl(f"{name}_belt", 0.198 * w, 0.198 * w, 0.06, (0, 0, 0.06), belt, parent=self.hips, outline=O, coll_=c, seg=24, squash=0.74)
        if "vest" in extras:
            vm = _m("HiVis", "#FF7A1A", rough=0.7, emit=0.15)
            cyl(f"{name}_vest", 0.172 * w, 0.243 * w, 0.44, (0, 0, 0.29), vm, parent=self.hips, outline=O, coll_=c,
                seg=24, squash=0.67)
            cyl(f"{name}_stripe", 0.2 * w, 0.21 * w, 0.04, (0, 0, 0.2), _m("Reflect", "#E8F0F0", emit=0.6), parent=self.hips,
                coll_=c, seg=24, squash=0.67)
        if "apron" in extras:
            box(f"{name}_apron", (0.26, 0.03, 0.36), (0, -0.165, -0.06), _m("Leather", "#6B4226"), parent=self.hips,
                bevel=0.02, outline=O, coll_=c)
        if "sash" in extras:
            box(f"{name}_sash", (0.06, 0.27, 0.66), (0, 0, 0.32), _m("SashRed", "#C8432F"), parent=self.hips,
                rot=(0, 38, 0), outline=O, coll_=c)
        # neck + head
        cyl(f"{name}_neck", 0.075, 0.085, 0.16, (0, 0, 0.62), sk, parent=self.hips, coll_=c)
        self.head = empty(f"{name}_head", (0, 0, 0.86), self.hips, c)
        h = self.head
        sphere(f"{name}_skull", (0.25, 0.24, 0.265), (0, 0, 0), sk, parent=h, outline=O, coll_=c)
        sphere(f"{name}_jaw", (0.2, 0.18, 0.12), (0, -0.04, -0.15), sk, parent=h, coll_=c)
        for s in (-1, 1):
            sphere(f"{name}_ear{s}", (0.04, 0.035, 0.065), (s * 0.245, 0.01, 0.0), sk, parent=h, coll_=c, outline=O)
            sphere(f"{name}_eye{s}", (0.06, 0.03, 0.072), (s * 0.088, -0.215, 0.035), white, parent=h, coll_=c,
                   outline=O * 0.6)
            sphere(f"{name}_pupil{s}", (0.03, 0.02, 0.036), (s * 0.085, -0.243, 0.028), ink, parent=h, coll_=c)
            ang = dict(neutral=0, angry=-18, skeptic=(-20 if s > 0 else 14), raised=14)[brows] * s
            dz = 0.02 if brows == "raised" else 0
            box(f"{name}_brow{s}", (0.1, 0.03, 0.028), (s * 0.09, -0.225, 0.125 + dz), ink, parent=h,
                rot=(0, ang, 0), coll_=c, bevel=0.008)
        sphere(f"{name}_nose", (0.04, 0.045, 0.05), (0, -0.255, -0.03), skd, parent=h, coll_=c)
        if mouth == "open":
            sphere(f"{name}_mouth", (0.06, 0.03, 0.04), (0, -0.215, -0.13), lip, parent=h, coll_=c)
        elif mouth == "grit":
            box(f"{name}_mouth", (0.11, 0.03, 0.035), (0, -0.212, -0.125), white, parent=h, coll_=c,
                bevel=0.01, outline=O * 0.5)
        else:
            box(f"{name}_mouth", (0.09, 0.025, 0.02), (0, -0.215, -0.125), lip, parent=h, coll_=c, bevel=0.008)
        if beard:
            sphere(f"{name}_beard", (0.11, 0.08, 0.085), (0, -0.2, -0.205), ink, parent=h, coll_=c, outline=O)
        if gear in ("cap", "stripe"):
            sphere(f"{name}_cap", (0.272, 0.27, 0.21), (0, 0.045, 0.1), gm, parent=h, outline=O, coll_=c)
            for s in (-1, 1):
                box(f"{name}_flap{s}", (0.07, 0.15, 0.30), (s * 0.235, 0.07, -0.13), gm, parent=h,
                    rot=(0, s * 6, 0), bevel=0.02, outline=O, coll_=c)
        elif gear == "band":
            sphere(f"{name}_hair", (0.258, 0.255, 0.21), (0, 0.04, 0.09), ink, parent=h, outline=O, coll_=c)
            cyl(f"{name}_band", 0.262, 0.262, 0.055, (0, 0.005, 0.165), gm, parent=h, coll_=c, seg=24, outline=O * 0.6)
        elif gear in ("hardhat", "safari"):
            hc = gear_col
            hm = _m(f"Hat{hc}", hc, rough=0.35, spec=0.5)
            sphere(f"{name}_hat", (0.27, 0.27, 0.2), (0, 0.02, 0.12), hm, parent=h, outline=O, coll_=c, offset=(0, 0, 0))
            cyl(f"{name}_brim", 0.34 if gear == "safari" else 0.29, 0.34 if gear == "safari" else 0.29, 0.03,
                (0, -0.02 if gear == "safari" else -0.06, 0.1), hm, parent=h, outline=O, coll_=c, seg=24)
            sphere(f"{name}_hair", (0.255, 0.25, 0.2), (0, 0.05, 0.06), ink, parent=h, coll_=c)
        elif gear in ("nemes", "pschent"):
            gold = mat("RoyalGold", "#E8B23A", rough=0.3, metal=0.8, var=0.08, scale=10)
            if gear == "nemes":   # striped gold/blue royal headdress + cobra
                nem = mat("NemesStripe", "#E8B23A", wave=dict(scale=7.0, axis="Z", dist=0.0),
                          ramp=[(0.49, "#1F4FA0"), (0.51, "#E8B23A")])
                sphere(f"{name}_nemes", (0.29, 0.29, 0.23), (0, 0.04, 0.1), nem, parent=h, outline=O, coll_=c)
                for s_ in (-1, 1):
                    box(f"{name}_lappet{s_}", (0.09, 0.08, 0.36), (s_ * 0.2, -0.08, -0.2), nem, parent=h,
                        rot=(0, s_ * 4, 0), bevel=0.02, outline=O, coll_=c)
                box(f"{name}_nemesback", (0.36, 0.1, 0.42), (0, 0.22, -0.2), nem, parent=h, bevel=0.03, outline=O, coll_=c)
            else:                 # tall red & white double crown
                cyl(f"{name}_white", 0.19, 0.08, 0.42, (0, 0.03, 0.34), mat("CrownWhite", "#F4EFE4"), parent=h,
                    outline=O, coll_=c, seg=20)
                cyl(f"{name}_red", 0.26, 0.24, 0.16, (0, 0.03, 0.2), mat("CrownRed", "#B8312A"), parent=h,
                    outline=O, coll_=c, seg=20)
                sphere(f"{name}_bulb", (0.07, 0.07, 0.07), (0, 0.03, 0.57), mat("CrownWhite", "#F4EFE4"), parent=h,
                       coll_=c, outline=O)
            cyl(f"{name}_uraeus", 0.025, 0.012, 0.12, (0, -0.25, 0.2), gold, parent=h, rot=(-20, 0, 0), coll_=c)
            box(f"{name}_godbeard", (0.05, 0.05, 0.16), (0, -0.2, -0.28), gold, parent=h, bevel=0.015, coll_=c,
                outline=O * 0.6)
            cyl(f"{name}_collar", 0.28 * w, 0.2 * w, 0.06, (0, 0, 0.56), mat("RoyalCollar", "#2E8FA6",
                wave=dict(scale=14, axis="Z", dist=0), ramp=[(0.49, "#2E8FA6"), (0.51, "#E8B23A")]),
                parent=self.hips, outline=O, coll_=c, seg=24, squash=0.75)
        elif gear == "hair":
            sphere(f"{name}_hair", (0.258, 0.255, 0.21), (0, 0.04, 0.09), ink, parent=h, outline=O, coll_=c)
        # arms
        self.sh, self.el = {}, {}
        for side, s in (("L", 1), ("R", -1)):
            shp = empty(f"{name}_sh{side}", (s * (0.20 * w + 0.07), 0, 0.50), self.hips, c)
            sphere(f"{name}_delt{side}", (0.09, 0.09, 0.09), (0, 0, 0), sk, parent=shp, coll_=c, outline=O)
            sphere(f"{name}_ua{side}", (0.075, 0.075, UA / 2 + 0.03), (0, 0, -UA / 2), sk, parent=shp, outline=O, coll_=c)
            el = empty(f"{name}_el{side}", (0, 0, -UA), shp, c)
            sphere(f"{name}_fa{side}", (0.068, 0.068, FA / 2 + 0.01), (0, 0, -FA / 2 + 0.03), sk, parent=el, outline=O, coll_=c)
            sphere(f"{name}_hand{side}", (0.075, 0.07, 0.08), (0, 0, -FA + 0.02), sk, parent=el, outline=O, coll_=c)
            if shirt:   # sleeves over the upper arms
                sphere(f"{name}_sleeve{side}", (0.085, 0.085, 0.13), (0, 0, -0.07), top, parent=shp, outline=O, coll_=c)
            if "goggles" in extras and side == "L":
                gm2 = _m("Goggle", "#2B3A4A", rough=0.1, spec=0.9)
                for s_ in (-1, 1):
                    sphere(f"{name}_goggle{s_}", (0.075, 0.03, 0.06), (s_ * 0.088, -0.245, 0.04), gm2, parent=h, coll_=c,
                           outline=O * 0.6)
            if "gloves" in extras:
                sphere(f"{name}_glove{side}", (0.082, 0.077, 0.088), (0, 0, -FA + 0.02), _m("Glove", "#8A5A2B"), parent=el,
                       outline=O, coll_=c)
            if "bracelet" in extras:
                cyl(f"{name}_brace{side}", 0.075, 0.075, 0.05, (0, 0, -FA + 0.1),
                    mat("Copper", C.PAL["copper"], rough=0.35, metal=0.6, var=0.12, scale=12), parent=el, coll_=c)
            for j in (shp, el): j.rotation_mode = "QUATERNION"
            self.sh[side], self.el[side] = shp, el
        # legs
        self.hip, self.knee = {}, {}
        for side, s in (("L", 1), ("R", -1)):
            hp = empty(f"{name}_hip{side}", (s * 0.11, 0, HIP_Z), self.root, c)
            sphere(f"{name}_th{side}", (0.09, 0.09, TH / 2 + 0.02), (0, 0, -TH / 2), legm, parent=hp, outline=O, coll_=c)
            kn = empty(f"{name}_kn{side}", (0, 0, -TH), hp, c)
            sphere(f"{name}_shin{side}", (0.075, 0.075, SH / 2 + 0.02), (0, 0, -SH / 2), legm, parent=kn, outline=O, coll_=c)
            box(f"{name}_foot{side}", (0.13, 0.26, 0.08), (0, -0.06, -SH - 0.02), _m("Boot", "#3A2A1E") if pants else skd, parent=kn, bevel=0.035,
                outline=O, coll_=c)
            self.hip[side], self.knee[side] = hp, kn
        self._prevq = {}

    # ----------------------------------------------------------- posing
    def key_quat(self, joint, frame, q, interp="BEZIER"):
        p = self._prevq.get(joint.name)
        if p is not None and p.dot(q) < 0:
            q = -q
        self._prevq[joint.name] = q.copy()
        key(joint, "rotation_quaternion", frame, q, interp)

    def arm_rest(self, side, frame, fwd_deg=-8, out_deg=8, bend_deg=-15, interp="BEZIER"):
        s = 1 if side == "L" else -1
        q1 = Quaternion((0, 1, 0), math.radians(out_deg * s)) @ Quaternion((1, 0, 0), math.radians(fwd_deg))
        self.key_quat(self.sh[side], frame, q1, interp)
        self.key_quat(self.el[side], frame, Quaternion((1, 0, 0), math.radians(bend_deg)), interp)

    def shoulder_frame(self, side):
        bpy.context.view_layer.update()
        sh = self.sh[side]
        return sh.parent.matrix_world @ Matrix.Translation(sh.location)

    def ik(self, side, target, frame, pole=(0, -0.3, -1), interp="BEZIER"):
        """Analytic 2-bone IK: places the hand point at a world-space target."""
        M = self.shoulder_frame(side)
        t = M.inverted() @ Vector(target)
        d = max(min(t.length, (UA + FA) * 0.995), abs(UA - FA) + 0.02)
        dt = t.normalized()
        cos_a = (UA * UA + d * d - FA * FA) / (2 * UA * d)
        sin_a = math.sqrt(max(0.0, 1 - cos_a * cos_a))
        s = 1 if side == "L" else -1
        p = Vector((pole[0] * s, pole[1], pole[2]))
        n = (p - dt * p.dot(dt)).normalized()
        u = dt * cos_a + n * sin_a
        f = (dt * d - u * UA).normalized()
        q1 = Vector((0, 0, -1)).rotation_difference(u)
        q2 = Vector((0, 0, -1)).rotation_difference(q1.inverted() @ f)
        self.key_quat(self.sh[side], frame, q1, interp)
        self.key_quat(self.el[side], frame, q2, interp)
        return M.to_quaternion() @ f       # forearm direction (world)

    def legs(self, frame, l=0.0, r=0.0, kl=0.0, kr=0.0, interp="BEZIER"):
        for side, a, k in (("L", l, kl), ("R", r, kr)):
            key(self.hip[side], "rotation_euler", frame, (math.radians(a), 0, 0), interp)
            key(self.knee[side], "rotation_euler", frame, (math.radians(k), 0, 0), interp)

    def head_look(self, frame, tilt=0.0, turn=0.0, interp="BEZIER"):
        key(self.head, "rotation_euler", frame, (math.radians(tilt), 0, math.radians(turn)), interp)

    def idle(self, f0, f1, period=48):
        """Breathing + small head drift so a standing worker is never a frozen mannequin."""
        f = f0
        i = 0
        while f <= f1 + period:
            up = i % 2
            key(self.hips, "location", f, (0, 0, HIP_Z + (0.012 if up else 0.0)))
            key(self.head, "rotation_euler", f, (math.radians(6 if up else 3), 0, math.radians(5 if (i // 2) % 2 else -5)))
            f += period // 2; i += 1

    def walk(self, f0, f1, period=24, stride=24, bob=0.03):
        """Leg cycle + hip bob (root translation is animated separately)."""
        f = f0
        while f <= f1 + period:
            for i, ph in enumerate((0, 0.5)):
                fr = f + int(period * ph)
                sgn = 1 if i == 0 else -1
                self.legs(fr, l=-stride * sgn, r=stride * sgn, kl=(stride * 0.9 if sgn < 0 else 4),
                          kr=(stride * 0.9 if sgn > 0 else 4))
                key(self.hips, "location", fr, (0, 0, HIP_Z - bob))
                key(self.hips, "location", fr + period // 4, (0, 0, HIP_Z + bob))
            f += period
