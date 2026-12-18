"""Reject bad preview stills before anything is stitched:
  - blank panels: more than 45% of the frame in flat tiles (no texture/detail)
  - near-duplicate pairs: the two stills of one shot differ by less than 6/255 on average
Writes previews/checks.json and exits 1 if any still fails."""
import sys, os, glob, json
import numpy as np
from PIL import Image

d = sys.argv[1] if len(sys.argv) > 1 else "stills"
fs = sorted(glob.glob(os.path.join(d, "*.png")), key=lambda p: int(p[-8:-4]))
res, bad = [], False
def load(p): return np.asarray(Image.open(p).convert("L").resize((180, 320)), dtype=np.float32)
by_shot = {}
for p in fs:
    g = load(p); H, W = g.shape
    tiles = [g[y:y + 20, x:x + 20].std() for y in range(0, H, 20) for x in range(0, W, 20)]
    flat = float(np.mean(np.array(tiles) < 2.5))
    name = os.path.basename(p)[:-4]
    by_shot.setdefault(name.split("__")[0], []).append((name, g))
    ok = flat <= 0.45
    bad |= not ok
    res.append(dict(still=name, flat_fraction=round(flat, 3), blank_ok=ok))
for shot, ims in by_shot.items():
    if len(ims) == 2:
        diff = float(np.abs(ims[0][1] - ims[1][1]).mean())
        ok = diff >= 6.0; bad |= not ok
        res.append(dict(shot=shot, pair_diff=round(diff, 2), motion_ok=ok))
os.makedirs("previews", exist_ok=True)
json.dump(res, open("previews/checks.json", "w"), indent=1)
for r in res: print(r)
sys.exit(1 if bad else 0)
