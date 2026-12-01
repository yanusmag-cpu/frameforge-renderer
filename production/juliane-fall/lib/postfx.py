"""Reusable post effects: bloom, grade, vignette, directional blur, upscale (no sharpening)."""
import numpy as np
from PIL import Image, ImageFilter
W, H = 1080, 1920


def load(p):
    return np.asarray(Image.open(p).convert('RGB'), dtype=np.float32) / 255.0


def blur(a, r):
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r)), dtype=np.float32) / 255.0


def bloom(a, thr, strength, radii=(6, 18, 40), tint=(1, 1, 1)):
    lum = a.max(axis=2, keepdims=True)
    hi = a * np.clip((lum - thr) / (1 - thr + 1e-6), 0, 1)
    g = sum(blur(hi, r) for r in radii) / len(radii)
    return a + g * strength * np.array(tint, np.float32)


def dir_blur(a, amount, axis):
    """box motion blur along an axis (amount in px at working res)."""
    n = int(amount)
    if n < 2: return a
    acc = np.zeros_like(a)
    for k in range(-n // 2, n // 2 + 1):
        acc += np.roll(a, k, axis=axis)
    return acc / (n + 1)


def vignette(a, s=0.28):
    h, w, _ = a.shape
    y, x = np.mgrid[0:h, 0:w]
    d = ((x / w - 0.5) ** 2 * 1.6 + (y / h - 0.5) ** 2) ** 0.5
    return a * (1 - s * np.clip(d - 0.25, 0, 1)[..., None] * 1.6)


def grade(a, sat=1.1, contrast=1.06, lift=(0, 0, 0)):
    l = a.mean(axis=2, keepdims=True)
    a = l + (a - l) * sat
    a = (a - 0.5) * contrast + 0.5 + np.array(lift, np.float32)
    return a


def finish(a, path, sharpen=True):
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))
    im = im.resize((W, H), Image.LANCZOS)
    if sharpen: im = im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=70, threshold=2))
    im.save(path)


