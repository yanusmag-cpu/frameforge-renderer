"""On-screen captions composited in post (crisp at 1080x1920): bold white/yellow words with a thick black outline and
a springy pop-in. overlay(t) -> float RGBA array (H, W, 4) or None."""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H = 1080, 1920
FONT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'fonts', 'Poppins-Bold.ttf')
_cache = {}


def font(sz):
    if sz not in _cache: _cache[sz] = ImageFont.truetype(FONT, sz)
    return _cache[sz]


# (start, end, lines[(text, colour)], y, size)
WHITE, YEL, RED = (255, 255, 255), (255, 214, 40), (255, 70, 60)
CAPS = [
    (0.05, 2.6, [('SHE FELL', WHITE), ('2 MILES', YEL)], 330, 118),
    (4.62, 5.68, [('...AND', WHITE), ('LIVED', YEL)], 330, 130),
    (5.75, 7.9, [('DEC 24, 1971', WHITE)], 300, 76),
    (34.25, 36.25, [('92 ON BOARD', WHITE)], 330, 96),
    (36.25, 37.25, [('1 SURVIVOR', YEL)], 330, 110),
    (37.29, 39.6, [('COULD YOU', WHITE), ('LAST 11 DAYS?', YEL)], 330, 100),
]


def day_cap(t):
    a, b = 23.45, 28.35
    if not (a <= t < b): return None
    d = min(11, 1 + int((t - a) / ((b - a - 0.4) / 10)))
    return (a + (d - 1) * ((b - a - 0.4) / 10), b, [('DAY %d' % d, YEL if d == 11 else WHITE)], 300, 104)


def pop(u):
    if u >= 1: return 1.0
    return 1 + 0.35 * math.sin(u * math.pi * 1.5) * (1 - u) if u > 0 else 0.0


def overlay(t):
    caps = [c for c in CAPS if c[0] <= t < c[1]]
    dc = day_cap(t)
    if dc: caps.append(dc)
    if not caps: return None
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for a, b, lines, y0, sz in caps:
        u = (t - a) / 0.22; s = pop(min(1.0, u)) if u < 1 else 1.0
        fade = min(1.0, (b - t) / 0.12)
        y = y0
        for txt, col in lines:
            fs = max(8, int(sz * s)); f = font(fs)
            layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
            w = d.textlength(txt, font=f)
            d.text(((W - w) / 2 + 6, y + 8), txt, font=f, fill=(0, 0, 0, 150), stroke_width=max(2, fs // 9), stroke_fill=(0, 0, 0, 150))
            d.text(((W - w) / 2, y), txt, font=f, fill=col + (255,), stroke_width=max(2, fs // 9), stroke_fill=(10, 8, 12, 255))
            if fade < 1: layer.putalpha(Image.eval(layer.getchannel('A'), lambda v: int(v * max(0, fade))))
            im = Image.alpha_composite(im, layer); y += int(sz * 1.12)
    return np.asarray(im, np.float32) / 255.0
