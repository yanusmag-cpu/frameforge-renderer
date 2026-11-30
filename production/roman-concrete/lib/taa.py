"""Temporal anti-aliasing + vector motion blur for Cycles frames (no extra samples needed).
Inputs per frame: NNNN.png (colour-managed beauty) + NNNN.exr (multilayer with ViewLayer.Vector).
history = previous TAA output reprojected along the motion vectors, clamped to the current frame's 3x3
neighbourhood colour range (prevents ghosting), then blended with the current frame. Edge shimmer from
low-sample denoising averages out over frames instead of popping.
python3 taa.py SRC F0 F1 OUT_RAW OUT_TAA [alpha] [shutter]"""
import sys, os, numpy as np
import OpenEXR
from PIL import Image
from scipy import ndimage


def load_png(p):
    return np.asarray(Image.open(p).convert('RGB'), np.float32) / 255.0


def load_vec(p):
    P = {pt.name(): pt for pt in OpenEXR.File(p).parts}
    v = P['ViewLayer.Vector'].channels
    g = lambda k: np.asarray(v['ViewLayer.Vector.' + k].pixels, np.float32)
    return g('X'), g('Y'), g('Z'), g('W')


def warp(img, dx, dy):
    """sample img at (x+dx, y+dy) with bilinear filtering (image rows = y)."""
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    coords = [yy + dy, xx + dx]
    return np.stack([ndimage.map_coordinates(img[..., c], coords, order=1, mode='nearest') for c in range(img.shape[2])], -1)


def calibrate(a, b, vec):
    """find the sign convention of the vector pass: which (sx, sy) best maps frame b back onto frame a."""
    X, Y = vec[0], vec[1]
    best = None
    for sx in (1, -1):
        for sy in (1, -1):
            err = np.mean(np.abs(warp(a, sx * X, sy * Y) - b))
            if best is None or err < best[0]: best = (err, sx, sy)
    base = np.mean(np.abs(a - b))
    return best[1], best[2], base, best[0]


def vector_blur(img, X, Y, sx, sy, shutter=0.5, taps=7):
    acc = np.zeros_like(img)
    for k in np.linspace(-shutter / 2, shutter / 2, taps):      # sample along the per-pixel motion path
        acc += warp(img, sx * X * k, sy * Y * k) if k else img
    return acc / taps


def run(src, f0, f1, out_raw, out_taa, alpha=0.35, shutter=0.5):
    os.makedirs(out_raw, exist_ok=True); os.makedirs(out_taa, exist_ok=True)
    a = load_png('%s/%04d.png' % (src, f0)); b = load_png('%s/%04d.png' % (src, f0 + 1))
    sx, sy, e0, e1 = calibrate(a, b, load_vec('%s/%04d.exr' % (src, f0 + 1)))
    print('vector convention sx=%d sy=%d  (reprojection error %.4f vs no-reprojection %.4f)' % (sx, sy, e1, e0))
    hist = None
    for f in range(f0, f1 + 1):
        cur = load_png('%s/%04d.png' % (src, f))
        X, Y, Z, Wv = load_vec('%s/%04d.exr' % (src, f))
        if hist is None:
            res = cur
        else:
            rep = warp(hist, sx * X, sy * Y)
            lo = np.stack([ndimage.minimum_filter(cur[..., c], 3) for c in range(3)], -1)
            hi = np.stack([ndimage.maximum_filter(cur[..., c], 3) for c in range(3)], -1)
            rep = np.clip(rep, lo, hi)                      # neighbourhood clamp: no ghosting
            res = alpha * cur + (1 - alpha) * rep
        hist = res
        Image.fromarray((np.clip(vector_blur(cur, X, Y, sx, sy, shutter), 0, 1) * 255 + .5).astype(np.uint8)).save('%s/%04d.png' % (out_raw, f))
        Image.fromarray((np.clip(vector_blur(res, X, Y, sx, sy, shutter), 0, 1) * 255 + .5).astype(np.uint8)).save('%s/%04d.png' % (out_taa, f))
    return sx, sy


if __name__ == '__main__':
    al = float(sys.argv[6]) if len(sys.argv) > 6 else 0.35
    sh = float(sys.argv[7]) if len(sys.argv) > 7 else 0.5
    run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5], al, sh)
